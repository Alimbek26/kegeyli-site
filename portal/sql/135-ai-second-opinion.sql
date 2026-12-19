-- 135: AI check: second opinion (Dec 2026). Needs 128-134. Safe to run twice.
-- REPLACES qb_ai_claim and qb_ai_digest of 133, qb_ai_overview of 134, and qb_ai_list, qb_ai_mine, qb_ai_review of 129: re-run 135 after 129, 130, 131, 133 or 134.
-- Keeps the phone rules of 133: computers never take "web:" jobs, "web:" flags alone do not start the daily notice,
-- and the second model can not be a "web:" model (a phone only takes compulsory-part questions).
-- An admin names a second model (the "judge", qb_ai_judge_set). Whenever any other model disagrees with the key or finds no
-- answer, the same question goes to the judge by itself (batch 'judge'). Then, per question:
--   · the judge agrees with the key            → "cleared": out of the open list and the daily notice (still visible under "Cleared")
--   · the judge also disagrees / finds nothing → stays open, both answers shown on the card
--   · the judge has not answered yet           → stays in the list with "second opinion coming", not in the daily notice yet
-- A question shows ONCE in the open list, whatever number of models looked at it, and one decision ("fine" / "needs fixing")
-- closes it for every model. Bridges now get only models they have installed, and one model per claim, so a computer does not
-- keep swapping two big models in and out of memory.

alter table public.qb_ai_settings add column if not exists judge_model text;
alter table public.qb_ai_settings add column if not exists judge_tokens int not null default 16000;
do $$ begin
  alter table public.qb_ai_settings add constraint qb_ai_settings_judge_chk check (judge_model ~ '^[A-Za-z0-9._:/-]{1,80}$');
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.qb_ai_settings add constraint qb_ai_settings_judge_tok_chk check (judge_tokens between 1000 and 32000);
exception when duplicate_object then null; end $$;

-- one row per question that still needs a person: a model disagreed or found no answer, nobody decided yet,
-- and no model agrees with the CURRENT key. fresh_at = the newest answer of any model; pending = the judge is still working.
create or replace function public.qb_ai_open()
returns table (question_id bigint, model text, fresh_at timestamptz, pending boolean)
language sql stable security definer set search_path = public as $$
  select distinct on (c.question_id) c.question_id, c.model,
         (select max(c3.checked_at) from public.qb_ai_checks c3 where c3.question_id = c.question_id),
         exists (select 1 from public.qb_ai_jobs j where j.question_id = c.question_id and j.batch = 'judge' and j.status in ('waiting', 'taken'))
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id
   where c.agrees is not true and c.review is null and q.status <> 'out'
     and not exists (select 1 from public.qb_ai_checks c2 where c2.question_id = c.question_id and c2.agrees and c2.bank_answer = q.answer)
   order by c.question_id, (c.model_answer is null), c.checked_at
$$;
revoke all on function public.qb_ai_open() from public, anon, authenticated;

-- ---------- the judge ----------
create or replace function public.qb_ai_judge_queue() returns trigger
language plpgsql security definer set search_path = public as $$
declare m text; tk int;
begin
  select judge_model, judge_tokens into m, tk from public.qb_ai_settings where id;
  if m is null or new.model = m or new.agrees is true then return new; end if;
  if exists (select 1 from public.qb_questions q where q.id = new.question_id and (q.status = 'out' or q.image is not null or q.passage_id is not null)) then return new; end if;
  insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
  values (new.question_id, m, tk, 'judge')
  on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0,
     max_tokens = excluded.max_tokens, batch = 'judge', created_at = now()
   where public.qb_ai_jobs.status in ('done', 'failed');
  return new;
end $$;
revoke all on function public.qb_ai_judge_queue() from public, anon, authenticated;
drop trigger if exists qb_ai_judge on public.qb_ai_checks;
create trigger qb_ai_judge after insert or update of checked_at on public.qb_ai_checks
  for each row execute function public.qb_ai_judge_queue();

-- admins: name the judge (null = off); p_backlog = also send the questions open right now
create or replace function public.qb_ai_judge_set(p_model text, p_tokens int default 16000, p_backlog boolean default false)
returns jsonb language plpgsql security definer set search_path = public as $$
declare m text := nullif(trim(coalesce(p_model, '')), ''); tk int := least(greatest(coalesce(p_tokens, 16000), 1000), 32000); n int := 0;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if m is not null and (m !~ '^[A-Za-z0-9._:/-]{1,80}$' or m like 'web:%') then raise exception 'bad model name'; end if;
  if m is not null and m = (select auto_model from public.qb_ai_settings where id) then raise exception 'same model'; end if;
  update public.qb_ai_settings set judge_model = m, judge_tokens = tk, changed_by = (select auth.uid()), changed_at = now() where id;
  if m is not null and p_backlog then
    with ins as (
      insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
      select o.question_id, m, tk, 'judge' from public.qb_ai_open() o
       where o.model <> m and not o.pending
         and not exists (select 1 from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id
                          where c.question_id = o.question_id and c.model = m and c.bank_answer = q.answer)
      on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0,
         max_tokens = excluded.max_tokens, batch = 'judge', created_at = now()
       where public.qb_ai_jobs.status in ('done', 'failed')
      returning 1)
    select count(*) into n from ins;
  end if;
  return jsonb_build_object('model', m, 'tokens', tk, 'queued', n);
end $$;
revoke all on function public.qb_ai_judge_set(text, int, boolean) from public, anon;
grant execute on function public.qb_ai_judge_set(text, int, boolean) to authenticated;

-- ---------- bridge: only installed models, one model per claim ----------
-- Which model: the judge's work first when 10+ of its jobs wait or the oldest waits 2 hours; otherwise the model this
-- computer used last (it is still in memory); otherwise the oldest job. A computer that reports no model list takes any
-- model, never a phone's ("web:") model.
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
    order by (j.batch = 'judge') desc, j.id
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

-- ---------- page ----------
-- p_kind: open (one card per question, see qb_ai_open) | cleared (another model agrees with the key) | differ | none | agree | reviewed | all
-- others = what the other models said about the same question (ok = agrees with the key of today)
create or replace function public.qb_ai_list(p_kind text default 'open', p_subject text default null, p_limit int default 30, p_offset int default 0)
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not (public.is_admin() or public.is_staff()) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(r) from (
    select c.question_id as id, c.model, c.worker, c.model_answer, c.bank_answer, c.agrees, c.seconds, c.tokens, c.checked_at, c.review, c.reviewed_at,
           q.answer as answer_now, q.status, q.note, q.lang, q.prompt, q.options, q.image, t.subject, t.pos, t.name as topic, right(c.reply, 4000) as reply,
           coalesce((select jsonb_agg(jsonb_build_object('model', c2.model, 'a', c2.model_answer, 'ok', coalesce(c2.agrees, false) and c2.bank_answer = q.answer,
                       'old', c2.bank_answer <> q.answer, 'reply', right(c2.reply, 2500)) order by c2.checked_at)
                     from public.qb_ai_checks c2 where c2.question_id = c.question_id and c2.model <> c.model), '[]'::jsonb) as others,
           o.pending
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
    left join public.qb_ai_open() o on o.question_id = c.question_id and o.model = c.model
    where (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)
      and case p_kind when 'open' then o.question_id is not null
                      when 'cleared' then c.agrees is not true and c.review is null and q.status <> 'out'
                        and exists (select 1 from public.qb_ai_checks c2 where c2.question_id = c.question_id and c2.agrees and c2.bank_answer = q.answer)
                      when 'differ' then c.agrees = false when 'none' then c.agrees is null when 'agree' then c.agrees
                      when 'reviewed' then c.review is not null else true end
    order by case when p_kind = 'open' then (o.pending)::int end, case when p_kind = 'open' then (c.agrees is null)::int end, c.checked_at desc
    limit least(greatest(p_limit, 1), 100) offset greatest(p_offset, 0)) r), '[]'::jsonb);
end $$;

-- numbers for a subject teacher's tab (their subjects only); counts questions, not model answers
create or replace function public.qb_ai_mine()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_staff() then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(x order by x->>'subject') from (select jsonb_build_object('subject', t.subject,
      'open', count(distinct c.question_id) filter (where o.question_id is not null),
      'checked', count(distinct c.question_id),
      'agree', count(distinct c.question_id) filter (where c.agrees and c.bank_answer = q.answer),
      'cleared', count(distinct c.question_id) filter (where c.agrees is not true and c.review is null and q.status <> 'out'
                  and exists (select 1 from public.qb_ai_checks c2 where c2.question_id = c.question_id and c2.agrees and c2.bank_answer = q.answer)),
      'fixed', count(distinct c.question_id) filter (where c.review = 'fix')) x
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
    left join public.qb_ai_open() o on o.question_id = c.question_id and o.model = c.model
    where public.qb_can(t.subject, q.lang) group by t.subject) s), '[]'::jsonb);
end $$;

-- one decision closes the question for every model; undo opens it again for every model
create or replace function public.qb_ai_review(p_id bigint, p_model text, p_action text, p_note text default null)
returns jsonb language plpgsql security definer set search_path = public as $$
declare r record; nt text := nullif(trim(coalesce(p_note, '')), '');
begin
  select c.model_answer, c.bank_answer, c.review, q.status, q.lang, t.subject into r
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
   where c.question_id = p_id and c.model = p_model;
  if r.subject is null then raise exception 'not found'; end if;
  if not public.qb_can(r.subject, r.lang) then raise exception 'no rights for this subject'; end if;
  if p_action not in ('ok', 'fix', 'undo') then raise exception 'unknown verdict'; end if;
  if p_action = 'undo' then
    update public.qb_ai_checks set review = null, reviewed_by = null, reviewed_at = null where question_id = p_id;
    return jsonb_build_object('review', null);
  end if;
  if r.review is not null then return jsonb_build_object('review', r.review, 'done', true); end if;
  update public.qb_ai_checks set review = p_action, reviewed_by = (select auth.uid()), reviewed_at = now()
   where question_id = p_id and review is null and (model = p_model or agrees is not true);
  if p_action = 'fix' then
    update public.qb_questions set status = 'fix', checked_by = (select auth.uid()), checked_at = now(), updated_at = now(),
      note = left('JI: ' || case when r.model_answer is not null then 'JI juwabı ' || substr('ABCD', r.model_answer + 1, 1) || ' (bankte ' || substr('ABCD', r.bank_answer + 1, 1) || ')' else 'JI juwap tabalmadı' end
                  || coalesce('. ' || nt, ''), 500)
     where id = p_id and status <> 'out';
  end if;
  return jsonb_build_object('review', p_action);
end $$;

-- 133's daily notice, counting questions from qb_ai_open(); a question waiting for the judge is announced when the judge has spoken;
-- a question flagged only by a phone's small model ("web:") is not announced (admins see it in the tab)
create or replace function public.qb_ai_digest(p_force boolean default false)
returns int language plpgsql security definer set search_path = public as $$
declare st public.qb_ai_settings; made int := 0;
begin
  select * into st from public.qb_ai_settings where id;
  if not (st.digest or p_force) then return 0; end if;
  with people as (
    select p.id as pid, null::text as subject, '' as lang from public.profiles p where p.role = 'admin'
    union all
    select b.profile_id, b.subject, b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id where p.role = 'teacher'
  ), open as (
    select pe.pid, t.subject, count(*) as n, count(*) filter (where o.fresh_at > coalesce(st.digest_at, '-infinity')) as fresh
      from people pe
      join public.qb_ai_open() o on not o.pending
        and exists (select 1 from public.qb_ai_checks cw where cw.question_id = o.question_id and cw.model not like 'web:%'
                     and cw.agrees is not true and cw.review is null)
      join public.qb_questions q on q.id = o.question_id
      join public.qb_topics t on t.id = q.topic_id
     where (pe.subject is null or pe.subject = t.subject) and (pe.lang = '' or pe.lang = q.lang)
     group by pe.pid, t.subject
  ), per as (
    select pid, sum(n)::int as n, sum(fresh)::int as fresh,
           string_agg(public.qb_ai_sname(subject) || ' ' || n, ', ' order by n desc) as list
      from open group by pid having sum(fresh) > 0
  ), ins as (
    insert into public.notifications (user_id, kind, title, body, link)
    select pid, 'qb_ai_open',
           'JI tekseriwi: ' || fresh || ' jańa soraw · SI tekshiruvi: ' || fresh || ' ta yangi savol',
           'Qaraw kútip tur · Ko‘rib chiqishni kutmoqda: ' || n || ' (' || list || ')', 'bank.html#ai'
      from per
    returning 1
  )
  select count(*) into made from ins;
  update public.qb_ai_settings set digest_at = now() where id;
  return made;
end $$;
revoke all on function public.qb_ai_digest(boolean) from public, anon, authenticated;

-- 134's overview (watch and retry switches, "web" per computer) + open per question, cleared, and the judge setting
create or replace function public.qb_ai_overview()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'now', now(),
    'workers', coalesce((select jsonb_agg(jsonb_build_object(
        'name', w.name, 'active', w.active, 'paused', w.paused, 'settings', w.settings, 'info', w.info, 'last_seen', w.last_seen,
        'online', w.active and w.last_seen > now() - interval '3 minutes',
        'web', coalesce(w.info->>'kind', '') = 'web',
        'enrol', w.enrol_until > now(),
        'taken', (select count(*) from public.qb_ai_jobs j where j.worker = w.name and j.status = 'taken'),
        'done_24h', (select count(*) from public.qb_ai_checks c where c.worker = w.name and c.checked_at > now() - interval '24 hours'),
        'tok_s', (select round(sum(c.tokens) / nullif(sum(c.seconds), 0), 1) from (select tokens, seconds from public.qb_ai_checks c
                   where c.worker = w.name and c.seconds > 0 order by c.checked_at desc limit 30) c),
        'commands', coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'cmd', m.cmd, 'arg', m.arg, 'status', m.status, 'result', m.result, 'at', m.created_at) order by m.id desc)
                   from (select * from public.qb_ai_commands m where m.worker = w.name order by m.id desc limit 5) m), '[]'::jsonb)
      ) order by w.active desc, w.name) from public.qb_ai_workers w), '[]'::jsonb),
    'queue', coalesce((select jsonb_agg(x order by x->>'model') from (select jsonb_build_object('model', model,
        'waiting', count(*) filter (where status = 'waiting'), 'taken', count(*) filter (where status = 'taken'),
        'done', count(*) filter (where status = 'done'), 'failed', count(*) filter (where status = 'failed')) x
      from public.qb_ai_jobs group by model) s), '[]'::jsonb),
    'subjects', coalesce((select jsonb_agg(x order by x->>'subject') from (select jsonb_build_object('subject', t.subject,
        'agree', count(*) filter (where c.agrees), 'differ', count(*) filter (where c.agrees = false),
        'none', count(*) filter (where c.agrees is null),
        'open', count(distinct c.question_id) filter (where o.question_id is not null),
        'cleared', count(distinct c.question_id) filter (where c.agrees is not true and c.review is null and q.status <> 'out'
                    and exists (select 1 from public.qb_ai_checks c2 where c2.question_id = c.question_id and c2.agrees and c2.bank_answer = q.answer)),
        'fixed', count(distinct c.question_id) filter (where c.review = 'fix'), 'secs', round(avg(c.seconds))) x
      from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
      left join public.qb_ai_open() o on o.question_id = c.question_id and o.model = c.model
      group by t.subject) s), '[]'::jsonb),
    'bank', coalesce((select jsonb_object_agg(subject, n) from (select t.subject, count(*) n from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
      where q.status in ('ok', 'draft') and q.image is null and q.passage_id is null group by t.subject) b), '{}'::jsonb),
    'last_hour', (select count(*) from public.qb_ai_checks where checked_at > now() - interval '1 hour'),
    'auto', (select jsonb_build_object('model', auto_model, 'tokens', auto_tokens, 'at', changed_at,
        'day', (select count(*) from public.qb_ai_jobs j where j.batch = 'auto' and j.created_at > now() - interval '24 hours'),
        'digest', digest, 'digest_at', digest_at, 'watch', watch,
        'retry', retry, 'retry_day', (select count(*) from public.qb_ai_jobs j where j.retried_at >= now() - interval '24 hours'),
        'judge', judge_model, 'judge_tokens', judge_tokens,
        'judge_wait', (select count(*) from public.qb_ai_jobs j where j.batch = 'judge' and j.status in ('waiting', 'taken'))) from public.qb_ai_settings where id)
  );
end $$;
revoke all on function public.qb_ai_overview() from public, anon;
grant execute on function public.qb_ai_overview() to authenticated;
