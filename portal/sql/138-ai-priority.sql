-- 138: AI check — the important questions first (19 Dec 2026). Needs 128-136, 111 (qx_*), 116 (gx_*), 119 (qx_exams.archived).
-- REPLACES qb_ai_claim of 135: re-run 138 after 135. Safe to run twice.
-- Every job gets a priority (qb_ai_jobs.prio, smaller = sooner), worked out from its question:
--   1 = in a paper test that is still to be sat: a school test (qx_exams, not archived, held_on today or later) or a test of
--       another school (gx_tests, held_on today or later). A mistake there reaches students first.
--   2 = approved (status ok), compulsory part (qb_topics.level = 'm': every student sits it)
--   3 = approved, block subjects
--   4 = draft, compulsory part
--   5 = everything else
-- Questions of a coming test that no computer has answered yet are added to the queue by themselves (see qb_ai_prio_refresh).
-- The priority is set when a job starts waiting (trigger qb_ai_prio_set, after the retry trigger of 134), worked out again for all
-- waiting jobs when a test is made (statement triggers on qx_booklets / gx_booklets) and every 15 minutes (pg_cron qb-ai-prio:
-- tests that were sat, questions that were approved). The computers take, inside the model they work on, the second-opinion work
-- first (as in 135), then by priority, then the oldest. Choosing WHICH model a computer runs is unchanged.
-- qb_ai_upcoming_stats(): admins, for the page: how many questions of the coming tests were checked, and what waits per priority.

alter table public.qb_ai_jobs add column if not exists prio smallint not null default 5;
create index if not exists qb_ai_jobs_prio_idx on public.qb_ai_jobs (model, status, prio, id);

-- question ids of the tests still to be sat
create or replace function public.qb_ai_upcoming() returns table (question_id bigint)
language sql stable security definer set search_path = public as $$
  select distinct (it->>'q')::bigint
  from public.qx_booklets b join public.qx_exams e on e.id = b.exam_id, jsonb_array_elements(b.items) it
  where not e.archived and e.held_on >= (now() at time zone 'Asia/Tashkent')::date and it->>'q' ~ '^[0-9]+$'
  union
  select distinct (it->>'q')::bigint
  from public.gx_booklets b join public.gx_tests t on t.id = b.test_id, jsonb_array_elements(b.items) it
  where t.held_on >= (now() at time zone 'Asia/Tashkent')::date and it->>'q' ~ '^[0-9]+$'
$$;
revoke all on function public.qb_ai_upcoming() from public, anon, authenticated;

-- the priority of one question (p_test = it is in a coming test)
create or replace function public.qb_ai_prio_of(p_question bigint, p_test boolean) returns smallint
language sql stable security definer set search_path = public as $$
  select case when p_test then 1
              when q.status = 'ok' and t.level = 'm' then 2
              when q.status = 'ok' then 3
              when t.level = 'm' then 4
              else 5 end::smallint
  from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_question
$$;
revoke all on function public.qb_ai_prio_of(bigint, boolean) from public, anon, authenticated;

create or replace function public.qb_ai_in_test(p_question bigint) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.qx_booklets b join public.qx_exams e on e.id = b.exam_id
                 where not e.archived and e.held_on >= (now() at time zone 'Asia/Tashkent')::date
                   and b.items @> jsonb_build_array(jsonb_build_object('q', p_question)))
      or exists (select 1 from public.gx_booklets b join public.gx_tests t on t.id = b.test_id
                 where t.held_on >= (now() at time zone 'Asia/Tashkent')::date
                   and b.items @> jsonb_build_array(jsonb_build_object('q', p_question)))
$$;
revoke all on function public.qb_ai_in_test(bigint) from public, anon, authenticated;

-- a job starts waiting (new, or sent back): give it its priority. Named so it runs AFTER qb_ai_auto_retry (134).
create or replace function public.qb_ai_prio_set() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.status = 'waiting' and (tg_op = 'INSERT' or old.status is distinct from 'waiting') then
    new.prio := coalesce(public.qb_ai_prio_of(new.question_id, public.qb_ai_in_test(new.question_id)), 5);
  end if;
  return new;
end $$;
revoke all on function public.qb_ai_prio_set() from public, anon, authenticated;
drop trigger if exists qb_ai_prio_set on public.qb_ai_jobs;
create trigger qb_ai_prio_set before insert or update of status on public.qb_ai_jobs
  for each row execute function public.qb_ai_prio_set();

-- all waiting jobs again (tests made or sat, questions approved); returns how many changed.
-- First, every question of a coming test that no computer model has answered yet and that is not in the queue is ADDED to the
-- queue (batch 'test'): with the automatic-check model when one is set, else the computer model used most recently. Questions with
-- a picture or a reading text are left out (the model cannot see them).
create or replace function public.qb_ai_prio_refresh() returns int
language plpgsql security definer set search_path = public as $$
declare n int; m text; tk int;
begin
  select auto_model, auto_tokens into m, tk from public.qb_ai_settings where id;
  if m is null then
    select c.model into m from public.qb_ai_checks c where c.model not like 'web:%' order by c.checked_at desc limit 1;
  end if;
  if m is not null then
    insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
    select u.question_id, m, coalesce(tk, 12000), 'test'
    from public.qb_ai_upcoming() u join public.qb_questions q on q.id = u.question_id
    where q.image is null and q.passage_id is null and q.status <> 'out'
      and not exists (select 1 from public.qb_ai_checks c where c.question_id = u.question_id and c.model not like 'web:%' and c.agrees is not null)
      and not exists (select 1 from public.qb_ai_jobs j where j.question_id = u.question_id and j.model not like 'web:%' and j.status in ('waiting', 'taken'))
    on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0, batch = 'test'
      where public.qb_ai_jobs.status in ('done', 'failed');
  end if;
  with up as (select question_id from public.qb_ai_upcoming()),
  calc as (
    select j.id, case when up.question_id is not null then 1
                      when q.status = 'ok' and t.level = 'm' then 2
                      when q.status = 'ok' then 3
                      when t.level = 'm' then 4
                      else 5 end::smallint as p
    from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id join public.qb_topics t on t.id = q.topic_id
    left join up on up.question_id = j.question_id
    where j.status = 'waiting')
  update public.qb_ai_jobs j set prio = calc.p from calc where j.id = calc.id and j.prio is distinct from calc.p;
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.qb_ai_prio_refresh() from public, anon, authenticated;

create or replace function public.qb_ai_prio_after_test() returns trigger
language plpgsql security definer set search_path = public as $$
begin perform public.qb_ai_prio_refresh(); return null; end $$;
revoke all on function public.qb_ai_prio_after_test() from public, anon, authenticated;
drop trigger if exists qb_ai_prio_qx on public.qx_booklets;
create trigger qb_ai_prio_qx after insert on public.qx_booklets for each statement execute function public.qb_ai_prio_after_test();
drop trigger if exists qb_ai_prio_gx on public.gx_booklets;
create trigger qb_ai_prio_gx after insert on public.gx_booklets for each statement execute function public.qb_ai_prio_after_test();

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'qb-ai-prio';
    perform cron.schedule('qb-ai-prio', '*/15 * * * *', 'select public.qb_ai_prio_refresh()');
  end if;
end $$;

-- 135's claim, with the jobs of the chosen model taken by priority
create or replace function public.qb_ai_claim(p_token text, p_n int default 10, p_lease_hours int default 6)
returns table (job_id bigint, question_id bigint, model text, max_tokens int, lang text, prompt text, options jsonb)
language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean; inf jsonb; have text[]; last text; m text;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers set last_seen = now() where name = w returning paused, info into pz, inf;
  if pz then return; end if;                       -- paused from the portal: no new work
  if jsonb_typeof(inf->'models') = 'array' then
    select array_agg(x->>'name') into have from jsonb_array_elements(inf->'models') x where x->>'name' is not null;
  end if;
  select c.model into last from public.qb_ai_checks c where c.worker = w order by c.checked_at desc limit 1;
  select e.model into m from (
    select j.model, count(*) filter (where j.batch = 'judge') as nj, min(j.created_at) filter (where j.batch = 'judge') as fj, min(j.id) as mid
      from public.qb_ai_jobs j
     where (j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())) and j.model not like 'web:%'
       and (have is null or j.model = any(have) or j.model || ':latest' = any(have))
     group by j.model) e
   order by (e.nj >= 10 or e.fj < now() - interval '2 hours') desc, (e.model = last) desc, e.mid
   limit 1;
  if m is null then return; end if;
  return query
  with picked as (
    select j.id from public.qb_ai_jobs j
    where (j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())) and j.model = m
    order by (j.batch = 'judge') desc, j.prio, j.id
    limit least(greatest(p_n, 1), 2000)
    for update skip locked
  ), upd as (
    update public.qb_ai_jobs j
    set status = 'taken', worker = w, taken_at = now(), tries = j.tries + 1,
        lease_until = now() + make_interval(hours => least(greatest(p_lease_hours, 1), 72))
    from picked where j.id = picked.id
    returning j.id, j.question_id, j.model, j.max_tokens
  )
  select u.id, u.question_id, u.model, u.max_tokens, q.lang, q.prompt, q.options
  from upd u join public.qb_questions q on q.id = u.question_id
  order by u.id;
end $$;
revoke all on function public.qb_ai_claim(text, int, int) from public;
grant execute on function public.qb_ai_claim(text, int, int) to anon, authenticated;

-- page (admins): the coming tests and the queue by priority
create or replace function public.qb_ai_upcoming_stats() returns jsonb
language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return (with up as (select question_id from public.qb_ai_upcoming())
    select jsonb_build_object(
      'tests', (select count(*) from public.qx_exams e where not e.archived and e.held_on >= (now() at time zone 'Asia/Tashkent')::date
                  and exists (select 1 from public.qx_booklets b where b.exam_id = e.id))
             + (select count(*) from public.gx_tests t where t.held_on >= (now() at time zone 'Asia/Tashkent')::date
                  and exists (select 1 from public.gx_booklets b where b.test_id = t.id)),
      'questions', (select count(*) from up),
      'checked', (select count(*) from up where exists (select 1 from public.qb_ai_checks c where c.question_id = up.question_id
                    and c.model not like 'web:%' and c.agrees is not null)),
      'open', (select count(*) from up join public.qb_ai_open() o on o.question_id = up.question_id),
      'waiting', coalesce((select jsonb_object_agg(prio, n) from (select prio, count(*) n from public.qb_ai_jobs
                    where status = 'waiting' and model not like 'web:%' group by prio) x), '{}'::jsonb)));
end $$;
revoke all on function public.qb_ai_upcoming_stats() from public, anon;
grant execute on function public.qb_ai_upcoming_stats() to authenticated;

select public.qb_ai_prio_refresh();
