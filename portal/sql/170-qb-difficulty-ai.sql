-- 170: DTM question bank — difficulty rated by the local AI (20 Dec 2026). Needs 160 (tag queue model), 165, 166. Safe to run twice.
-- Replaces nothing (only widens the check on qb_questions.diff_by).
--
-- Most questions only have the "rule" level of 165: a guess from the LOOK of the question (length, numbers, lists), and inside each
-- subject the 30 % lowest are called easy and the 20 % highest hard. This file adds a better guess before real answers exist:
--   * a rating queue qb_rate_jobs, worked by the local-AI computers (bridge 2.9) in the same "short jobs" lane as topic tagging;
--   * the model reads the question and its options (NEVER the key) and answers LEVEL 1–5 against a fixed DTM checklist
--     (steps to solve, grade of the knowledge, format, how close the wrong options are); no thinking, a few seconds a question;
--   * 1–2 = easy, 3 = medium, 4–5 = hard → qb_questions.difficulty with diff_by = 'ai'.
-- Order of trust (highest first): teacher > data (real answers, 166) > claude > ai > rule. So qb_rate_finish only changes a question
-- whose level is 'rule' or 'ai'; 166 still overwrites 'ai' once 20+ students have answered; the weekly rule refresh (165) only
-- touches 'rule'. Questions with a picture are skipped (the model cannot see it); a reading text is sent with its question.
-- Admin: qb_rate_add(subject | null, n | null) queues questions still at 'rule', qb_rate_pause(on), qb_rate_clear(), qb_rate_stats().

do $$ begin
  alter table public.qb_questions drop constraint if exists qb_questions_diff_by_ok;
  alter table public.qb_questions add constraint qb_questions_diff_by_ok check (diff_by is null or diff_by in ('rule', 'ai', 'claude', 'data', 'teacher'));
end $$;

create table if not exists public.qb_rate_jobs (
  id bigint generated always as identity primary key,
  question_id bigint not null unique references public.qb_questions(id) on delete cascade,
  model text not null,
  status text not null default 'waiting' check (status in ('waiting', 'taken', 'done', 'failed')),
  worker text, taken_at timestamptz, lease_until timestamptz, tries int not null default 0,
  score smallint, reply text, seconds numeric, tokens int, error text,
  created_at timestamptz not null default now(), done_at timestamptz
);
create index if not exists qb_rate_jobs_wait on public.qb_rate_jobs (status, id);
create table if not exists public.qb_rate_settings (
  id int primary key default 1 check (id = 1),
  on_ boolean not null default false,
  model text not null default 'qwen3.5:9b' check (model ~ '^[A-Za-z0-9._:/-]{1,80}$')
);
insert into public.qb_rate_settings (id) values (1) on conflict do nothing;
alter table public.qb_rate_jobs enable row level security;
alter table public.qb_rate_settings enable row level security;
revoke all on public.qb_rate_jobs, public.qb_rate_settings from anon, authenticated;

-- the 1–5 answer of the model → the level used by the test builder
create or replace function public.qb_rate_level(p_score int)
returns smallint language sql immutable set search_path = '' as $$
  select case when p_score between 1 and 2 then 1 when p_score = 3 then 2 when p_score between 4 and 5 then 3 end::smallint
$$;

-- ===== admin =====
create or replace function public.qb_rate_add(p_subject text default null, p_n int default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare b int; l int; m text;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_n is not null and p_n < 1 then raise exception 'bad number'; end if;
  select model into m from public.qb_rate_settings where id = 1;
  insert into public.qb_rate_jobs (question_id, model)
  select q.id, m from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where q.status <> 'out' and q.image is null and coalesce(q.diff_by, 'rule') = 'rule'
     and (p_subject is null or t.subject = p_subject)
     and not exists (select 1 from public.qb_rate_jobs j where j.question_id = q.id and j.status in ('waiting', 'taken', 'done'))
   order by (q.status = 'ok') desc, md5(q.id::text)          -- approved questions first: they are the ones tests use
   limit p_n
  on conflict (question_id) do update set model = excluded.model, status = 'waiting', worker = null, lease_until = null, error = null, tries = 0;
  get diagnostics b = row_count;
  select count(*) into l from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where q.status <> 'out' and q.image is null and coalesce(q.diff_by, 'rule') = 'rule' and (p_subject is null or t.subject = p_subject)
     and not exists (select 1 from public.qb_rate_jobs j where j.question_id = q.id and j.status in ('waiting', 'taken', 'done'));
  return jsonb_build_object('queued', b, 'left', l, 'model', m);
end $$;

create or replace function public.qb_rate_pause(p_on boolean)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  update public.qb_rate_settings set on_ = p_on where id = 1;
  if not p_on then update public.qb_rate_jobs set status = 'waiting', worker = null, lease_until = null where status = 'taken'; end if;
  return p_on;
end $$;

create or replace function public.qb_rate_clear()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  delete from public.qb_rate_jobs where status in ('waiting', 'taken');
  get diagnostics n = row_count;
  return n;
end $$;

-- per subject: how many questions have each kind of level, and the queue
create or replace function public.qb_rate_stats()
returns table (subject text, total int, rule int, ai int, better int, waiting int, failed int, easy int, medium int, hard int, on_ boolean, model text)
language sql stable security definer set search_path = '' as $$
  select t.subject, count(*)::int,
         count(*) filter (where coalesce(q.diff_by, 'rule') = 'rule')::int, count(*) filter (where q.diff_by = 'ai')::int,
         count(*) filter (where q.diff_by in ('claude', 'data', 'teacher'))::int,
         count(j.id) filter (where j.status in ('waiting', 'taken'))::int, count(j.id) filter (where j.status = 'failed')::int,
         count(*) filter (where q.diff_by = 'ai' and q.difficulty = 1)::int, count(*) filter (where q.diff_by = 'ai' and q.difficulty = 2)::int,
         count(*) filter (where q.diff_by = 'ai' and q.difficulty = 3)::int,
         (select on_ from public.qb_rate_settings where id = 1), (select model from public.qb_rate_settings where id = 1)
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id left join public.qb_rate_jobs j on j.question_id = q.id
   where q.status <> 'out' and coalesce(public.is_admin(), false)
   group by t.subject;
$$;

-- ===== bridge: take and give back rating jobs (the bridge's own password, like qb_tag_claim). The key is never sent. =====
create or replace function public.qb_rate_claim(p_token text, p_n int default 30, p_lease_hours int default 6)
returns table (job_id bigint, question_id bigint, model text, subject text, lang text, prompt text, options jsonb, passage text)
language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean; inf jsonb; m text; have text[];
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select paused, info into pz, inf from public.qb_ai_workers where name = w;
  if pz or not (select on_ from public.qb_rate_settings where id = 1) then return; end if;
  select s.model into m from public.qb_rate_settings s where id = 1;
  if jsonb_typeof(inf->'models') = 'array' then
    select array_agg(x->>'name') into have from jsonb_array_elements(inf->'models') x where x->>'name' is not null;
    if have is not null and not (m = any(have) or m || ':latest' = any(have)) then return; end if;
  end if;
  return query
  with picked as (
    select j.id from public.qb_rate_jobs j
     where (j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())) and j.tries < 3
     order by j.id limit least(greatest(p_n, 1), 500) for update skip locked
  ), upd as (
    update public.qb_rate_jobs j set status = 'taken', worker = w, taken_at = now(), tries = j.tries + 1, model = m,
           lease_until = now() + make_interval(hours => least(greatest(p_lease_hours, 1), 72))
      from picked where j.id = picked.id returning j.id, j.question_id
  )
  select u.id, u.question_id, m, t.subject, q.lang, q.prompt, q.options, (select left(g.body, 6000) from public.qb_passages g where g.id = q.passage_id)
    from upd u join public.qb_questions q on q.id = u.question_id join public.qb_topics t on t.id = q.topic_id order by u.id;
end $$;

create or replace function public.qb_rate_finish(p_token text, p_job_id bigint, p_score int default null, p_reply text default null,
                                                 p_seconds numeric default null, p_tokens int default null, p_error text default null)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
declare w text; j record; lv smallint;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select * into j from public.qb_rate_jobs where id = p_job_id for update;
  if j.id is null or j.worker is distinct from w or j.status <> 'taken' then raise exception 'not taken by this worker'; end if;
  lv := public.qb_rate_level(p_score);
  update public.qb_rate_jobs set status = case when lv is null then 'failed' else 'done' end, score = case when lv is null then null else p_score end,
         reply = left(p_reply, 2000), seconds = p_seconds, tokens = p_tokens,
         error = left(coalesce(p_error, case when lv is null then 'no level 1-5' end), 500), done_at = now()
   where id = p_job_id;
  if lv is not null then
    update public.qb_questions set difficulty = lv, diff_by = 'ai'
     where id = j.question_id and coalesce(diff_by, 'rule') in ('rule', 'ai');
  end if;
  update public.qb_ai_workers set last_seen = now() where name = w;
  return lv is not null;
end $$;

revoke all on function public.qb_rate_level(int) from public, anon, authenticated;
revoke all on function public.qb_rate_claim(text, int, int), public.qb_rate_finish(text, bigint, int, text, numeric, int, text) from public;
grant execute on function public.qb_rate_claim(text, int, int), public.qb_rate_finish(text, bigint, int, text, numeric, int, text) to anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['qb_rate_add(text, int)', 'qb_rate_pause(boolean)', 'qb_rate_clear()', 'qb_rate_stats()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
