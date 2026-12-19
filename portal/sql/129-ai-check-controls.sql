-- 129: AI check, step 2: controls from the portal (Dec 2026). Needs 128. Safe to run twice.
-- REPLACES qb_ai_claim, qb_ai_overview and qb_ai_list of 128: re-run 129 after 128.
--  * Admins add work (qb_ai_queue), retry (qb_ai_retry), empty the queue (qb_ai_cancel).
--  * Computers: added from the portal with a one-time code (qb_ai_worker_add → the bridge calls qb_ai_enrol with the code and the
--    sha256 of a password it made itself; the password never leaves the computer), paused / given settings (qb_ai_worker_set),
--    switched off (qb_ai_worker_off), sent a few fixed commands (qb_ai_command: pull | remove a model, restart the bridge).
--    The bridge calls qb_ai_hello every ~20 s: it reports its models, memory and version and gets its settings and commands.
--    There is no command that runs anything else on a computer, on purpose.
--  * Review: admins and the subject teachers (qb_can) go through the questions where the AI differs or gave no answer:
--    "fine" or "needs fixing" (the question goes to status fix with a note starting "JI:", like the answer check of 126).

alter table public.qb_ai_workers add column if not exists paused boolean not null default false;
alter table public.qb_ai_workers add column if not exists settings jsonb not null default '{}'::jsonb;
alter table public.qb_ai_workers add column if not exists info jsonb;
alter table public.qb_ai_workers add column if not exists enrol_hash text;
alter table public.qb_ai_workers add column if not exists enrol_until timestamptz;

alter table public.qb_ai_checks add column if not exists review text;
alter table public.qb_ai_checks add column if not exists reviewed_by uuid;
alter table public.qb_ai_checks add column if not exists reviewed_at timestamptz;
do $$ begin
  alter table public.qb_ai_checks add constraint qb_ai_checks_review_chk check (review in ('ok', 'fix'));
exception when duplicate_object then null; end $$;

create table if not exists public.qb_ai_commands (
  id bigint generated always as identity primary key,
  worker text not null references public.qb_ai_workers(name) on delete cascade,
  cmd text not null check (cmd in ('pull', 'remove', 'restart')),
  arg text,
  status text not null default 'waiting' check (status in ('waiting', 'sent', 'done', 'failed')),
  result text,
  created_by uuid,
  created_at timestamptz not null default now(),
  done_at timestamptz
);
alter table public.qb_ai_commands enable row level security;
revoke all on public.qb_ai_commands from anon, authenticated;
revoke all on public.qb_ai_workers, public.qb_ai_jobs, public.qb_ai_checks from anon, authenticated;

-- settings a bridge understands; anything else is dropped
create or replace function public.qb_ai_clean_settings(s jsonb) returns jsonb language sql immutable as $$
  select jsonb_strip_nulls(jsonb_build_object(
    'workers', case when (s->>'workers') ~ '^[1-8]$' then (s->>'workers')::int end,
    'claim_batch', case when (s->>'claim_batch') ~ '^[0-9]{1,4}$' and (s->>'claim_batch')::int between 1 and 2000 then (s->>'claim_batch')::int end,
    'lease_hours', case when (s->>'lease_hours') ~ '^[0-9]{1,2}$' and (s->>'lease_hours')::int between 1 and 72 then (s->>'lease_hours')::int end,
    'hours', case when (s->>'hours') ~ '^([01][0-9]|2[0-3])-([01][0-9]|2[0-3])$' then s->>'hours' end))
$$;

-- ---------- bridge side ----------
create or replace function public.qb_ai_claim(p_token text, p_n int default 10, p_lease_hours int default 6)
returns table (job_id bigint, question_id bigint, model text, max_tokens int, lang text, prompt text, options jsonb)
language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers set last_seen = now() where name = w returning paused into pz;
  if pz then return; end if;                       -- paused from the portal: no new work
  return query
  with picked as (
    select j.id from public.qb_ai_jobs j
    where j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())
    order by j.id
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

-- heartbeat: the bridge says what it has, gets its settings and the commands waiting for it
create or replace function public.qb_ai_hello(p_token text, p_info jsonb default '{}'::jsonb)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare w public.qb_ai_workers; cmds jsonb;
begin
  select * into w from public.qb_ai_workers where name = public.qb_ai_worker_name(p_token);
  if w.id is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers set last_seen = now(), info = case when length(coalesce(p_info, '{}'::jsonb)::text) <= 4000 then p_info else jsonb_build_object('too_big', true) end where id = w.id;
  with c as (update public.qb_ai_commands set status = 'sent' where worker = w.name and status = 'waiting' returning id, cmd, arg)
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'cmd', cmd, 'arg', arg) order by id), '[]'::jsonb) into cmds from c;
  return jsonb_build_object('name', w.name, 'paused', w.paused, 'settings', w.settings, 'commands', cmds);
end $$;

create or replace function public.qb_ai_cmd_done(p_token text, p_id bigint, p_ok boolean, p_result text default null)
returns void language plpgsql security definer set search_path = public, extensions as $$
declare w text;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  update public.qb_ai_commands set status = case when p_ok then 'done' else 'failed' end, result = left(p_result, 1000), done_at = now()
   where id = p_id and worker = w;
end $$;

-- a new computer: the bridge sends the one-time code shown in the portal and the sha256 of a password it made itself
create or replace function public.qb_ai_enrol(p_code text, p_hash text)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare w text;
begin
  if p_hash !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  update public.qb_ai_workers set token_hash = p_hash, enrol_hash = null, enrol_until = null, active = true, last_seen = now()
   where enrol_hash = encode(digest(upper(trim(p_code)), 'sha256'), 'hex') and enrol_until > now()
   returning name into w;
  if w is null then raise exception 'code not valid'; end if;
  return w;
end $$;

revoke all on function public.qb_ai_claim(text, int, int) from public;
revoke all on function public.qb_ai_hello(text, jsonb) from public;
revoke all on function public.qb_ai_cmd_done(text, bigint, boolean, text) from public;
revoke all on function public.qb_ai_enrol(text, text) from public;
grant execute on function public.qb_ai_claim(text, int, int), public.qb_ai_hello(text, jsonb),
  public.qb_ai_cmd_done(text, bigint, boolean, text), public.qb_ai_enrol(text, text) to anon, authenticated;

-- ---------- page side (admins) ----------
create or replace function public.qb_ai_overview()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'now', now(),
    'workers', coalesce((select jsonb_agg(jsonb_build_object(
        'name', w.name, 'active', w.active, 'paused', w.paused, 'settings', w.settings, 'info', w.info, 'last_seen', w.last_seen,
        'online', w.active and w.last_seen > now() - interval '3 minutes',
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
        'open', count(*) filter (where c.agrees is not true and c.review is null),
        'fixed', count(*) filter (where c.review = 'fix'), 'secs', round(avg(c.seconds))) x
      from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
      group by t.subject) s), '[]'::jsonb),
    'bank', coalesce((select jsonb_object_agg(subject, n) from (select t.subject, count(*) n from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
      where q.status in ('ok', 'draft') and q.image is null and q.passage_id is null group by t.subject) b), '{}'::jsonb),
    'last_hour', (select count(*) from public.qb_ai_checks where checked_at > now() - interval '1 hour')
  );
end $$;

-- checked questions; admins see all subjects, a subject teacher only theirs. p_kind: open (differ + no answer, not reviewed yet) |
-- differ | none | agree | reviewed | all
create or replace function public.qb_ai_list(p_kind text default 'open', p_subject text default null, p_limit int default 30, p_offset int default 0)
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not (public.is_admin() or public.is_staff()) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(r) from (
    select c.question_id as id, c.model, c.worker, c.model_answer, c.bank_answer, c.agrees, c.seconds, c.tokens, c.checked_at, c.review, c.reviewed_at,
           q.answer as answer_now, q.status, q.note, q.lang, q.prompt, q.options, q.image, t.subject, t.pos, t.name as topic, right(c.reply, 4000) as reply
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
    where (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)
      and case p_kind when 'open' then c.agrees is not true and c.review is null
                      when 'differ' then c.agrees = false when 'none' then c.agrees is null when 'agree' then c.agrees
                      when 'reviewed' then c.review is not null else true end
    order by case when p_kind = 'open' then (c.agrees is null)::int end, c.checked_at desc
    limit least(greatest(p_limit, 1), 100) offset greatest(p_offset, 0)) r), '[]'::jsonb);
end $$;

-- numbers for a subject teacher's tab (their subjects only)
create or replace function public.qb_ai_mine()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_staff() then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(x order by x->>'subject') from (select jsonb_build_object('subject', t.subject,
      'open', count(*) filter (where c.agrees is not true and c.review is null), 'checked', count(*),
      'agree', count(*) filter (where c.agrees), 'fixed', count(*) filter (where c.review = 'fix')) x
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
    where public.qb_can(t.subject, q.lang) group by t.subject) s), '[]'::jsonb);
end $$;

-- "fine" (nothing changes in the bank) or "needs fixing" (status fix, note "JI: …"); one decision per question and model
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
    update public.qb_ai_checks set review = null, reviewed_by = null, reviewed_at = null where question_id = p_id and model = p_model;
    return jsonb_build_object('review', null);
  end if;
  if r.review is not null then return jsonb_build_object('review', r.review, 'done', true); end if;
  update public.qb_ai_checks set review = p_action, reviewed_by = (select auth.uid()), reviewed_at = now() where question_id = p_id and model = p_model;
  if p_action = 'fix' then
    update public.qb_questions set status = 'fix', checked_by = (select auth.uid()), checked_at = now(), updated_at = now(),
      note = left('JI: ' || case when r.model_answer is not null then 'JI juwabı ' || substr('ABCD', r.model_answer + 1, 1) || ' (bankte ' || substr('ABCD', r.bank_answer + 1, 1) || ')' else 'JI juwap tabalmadı' end
                  || coalesce('. ' || nt, ''), 500)
     where id = p_id and status <> 'out';
  end if;
  return jsonb_build_object('review', p_action);
end $$;

-- add work: approved/draft questions of the chosen subjects that the model can read (no picture, no reading text)
create or replace function public.qb_ai_queue(p_model text, p_subjects text[], p_status text[] default array['ok'], p_lang text default null,
  p_limit int default 500, p_max_tokens int default 12000, p_redo boolean default false)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_model !~ '^[A-Za-z0-9._:/-]{1,80}$' then raise exception 'bad model name'; end if;
  insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
  select q.id, p_model, least(greatest(coalesce(p_max_tokens, 12000), 1000), 32000), 'portal ' || to_char(now() at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI')
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = any(p_subjects) and q.status = any(coalesce(p_status, array['ok'])) and q.status <> 'out'
     and (p_lang is null or q.lang = p_lang) and q.image is null and q.passage_id is null
     and (p_redo or not exists (select 1 from public.qb_ai_checks c where c.question_id = q.id and c.model = p_model))
   order by random()
   limit least(greatest(coalesce(p_limit, 500), 1), 25000)
  on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0,
     max_tokens = excluded.max_tokens, batch = excluded.batch
   where public.qb_ai_jobs.status in ('done', 'failed');
  get diagnostics n = row_count;
  return n;
end $$;

-- again: "none" = questions without an answer get a bigger limit; "failed" = jobs that failed 3 times
create or replace function public.qb_ai_retry(p_kind text, p_model text, p_max_tokens int default 20000)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_kind = 'none' then
    update public.qb_ai_jobs j set status = 'waiting', worker = null, lease_until = null, tries = 0,
           max_tokens = least(greatest(coalesce(p_max_tokens, 20000), 1000), 32000)
     where j.model = p_model and j.status = 'done'
       and exists (select 1 from public.qb_ai_checks c where c.question_id = j.question_id and c.model = j.model and c.agrees is null and c.review is null);
  elsif p_kind = 'failed' then
    update public.qb_ai_jobs set status = 'waiting', worker = null, lease_until = null, tries = 0 where model = p_model and status = 'failed';
  else raise exception 'unknown kind'; end if;
  get diagnostics n = row_count;
  return n;
end $$;

-- empty the queue of one model: only jobs nobody has taken yet; results stay
create or replace function public.qb_ai_cancel(p_model text)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  delete from public.qb_ai_jobs where model = p_model and status = 'waiting';
  get diagnostics n = row_count;
  return n;
end $$;

-- a new computer (or a new password for an old one): returns a one-time code, valid 30 minutes
create or replace function public.qb_ai_worker_add(p_name text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare code text := upper(substr(translate(encode(gen_random_bytes(12), 'base64'), '+/=0O1IL', ''), 1, 10));
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_name !~ '^[a-z0-9-]{2,30}$' then raise exception 'bad name'; end if;
  insert into public.qb_ai_workers (name, token_hash, enrol_hash, enrol_until)
  values (p_name, 'pending:' || gen_random_uuid(), encode(digest(code, 'sha256'), 'hex'), now() + interval '30 minutes')
  on conflict (name) do update set enrol_hash = excluded.enrol_hash, enrol_until = excluded.enrol_until;
  return jsonb_build_object('name', p_name, 'code', code, 'until', now() + interval '30 minutes');
end $$;

create or replace function public.qb_ai_worker_set(p_name text, p_paused boolean default null, p_settings jsonb default null)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  update public.qb_ai_workers set paused = coalesce(p_paused, paused),
         settings = case when p_settings is null then settings else public.qb_ai_clean_settings(p_settings) end
   where name = p_name;
  if not found then raise exception 'not found'; end if;
end $$;

-- switch a computer off for good (its password stops working); add it again to give it a new one
create or replace function public.qb_ai_worker_off(p_name text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  update public.qb_ai_workers set active = false, token_hash = 'off:' || gen_random_uuid(), enrol_hash = null, enrol_until = null where name = p_name;
  update public.qb_ai_jobs set status = 'waiting', worker = null, lease_until = null where worker = p_name and status = 'taken';
end $$;

create or replace function public.qb_ai_command(p_worker text, p_cmd text, p_arg text default null)
returns bigint language plpgsql security definer set search_path = public as $$
declare i bigint;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_cmd not in ('pull', 'remove', 'restart') then raise exception 'unknown command'; end if;
  if p_cmd in ('pull', 'remove') and coalesce(p_arg, '') !~ '^[A-Za-z0-9._:/-]{1,80}$' then raise exception 'bad model name'; end if;
  if not exists (select 1 from public.qb_ai_workers where name = p_worker and active) then raise exception 'not found'; end if;
  insert into public.qb_ai_commands (worker, cmd, arg, created_by) values (p_worker, p_cmd, case when p_cmd = 'restart' then null else p_arg end, (select auth.uid()))
  returning id into i;
  return i;
end $$;

revoke all on function public.qb_ai_clean_settings(jsonb) from public, anon, authenticated;
revoke all on function public.qb_ai_overview(), public.qb_ai_list(text, text, int, int), public.qb_ai_mine(), public.qb_ai_review(bigint, text, text, text),
  public.qb_ai_queue(text, text[], text[], text, int, int, boolean), public.qb_ai_retry(text, text, int), public.qb_ai_cancel(text),
  public.qb_ai_worker_add(text), public.qb_ai_worker_set(text, boolean, jsonb), public.qb_ai_worker_off(text), public.qb_ai_command(text, text, text) from public, anon;
grant execute on function public.qb_ai_overview(), public.qb_ai_list(text, text, int, int), public.qb_ai_mine(), public.qb_ai_review(bigint, text, text, text),
  public.qb_ai_queue(text, text[], text[], text, int, int, boolean), public.qb_ai_retry(text, text, int), public.qb_ai_cancel(text),
  public.qb_ai_worker_add(text), public.qb_ai_worker_set(text, boolean, jsonb), public.qb_ai_worker_off(text), public.qb_ai_command(text, text, text) to authenticated;
