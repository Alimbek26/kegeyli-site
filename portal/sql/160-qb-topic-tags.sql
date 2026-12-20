-- 160: DTM question bank — a curriculum topic on every question (20 Dec 2026). Needs 110, 128, 129, 158, 159. Safe to run twice. Replaces nothing.
--
-- Step 3 of "Topics": each question gets ONE topic of qb_curriculum, chosen among the topics linked to its place (qb_topic_mz, sql/159).
--   * qb_questions.mz_id + mz_by: 'auto' = its place has only one topic, 'ai' = chosen by a local model, 'ok' = set by a person;
--   * a question whose place has one topic is filled at once (no AI); the others go to the tag queue qb_tag_jobs;
--   * the local-AI bridge (_src/tools/ai-bridge/qb_bridge.py 2.5+) takes tag jobs through qb_tag_claim / qb_tag_finish with its
--     own password (qb_ai_worker_name), only while the tag queue is switched on (qb_tag_settings.on) and the computer is not paused;
--     the answer is a topic NUMBER from the list it was sent, the database turns it into the topic id;
--   * the existing answer-check queue (qb_ai_jobs / qb_ai_checks) is not touched: different table, different functions;
--   * moving a question to another place, or removing the topic from its place, clears a topic that no longer fits.

alter table public.qb_questions add column if not exists mz_id bigint references public.qb_curriculum(id) on delete set null;
alter table public.qb_questions add column if not exists mz_by text;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_mz_by check (mz_by is null or mz_by in ('auto', 'ai', 'ok'));
exception when duplicate_object then null; end $$;
create index if not exists qb_questions_mz on public.qb_questions (mz_id);

-- ===== a topic that no longer fits its place is cleared =====
create or replace function public.qb_mz_fit() returns trigger
language plpgsql set search_path = '' as $$
begin
  if new.mz_id is not null and (tg_op = 'INSERT' or new.topic_id is distinct from old.topic_id or new.mz_id is distinct from old.mz_id)
     and not exists (select 1 from public.qb_topic_mz l where l.topic_id = new.topic_id and l.mz_id = new.mz_id) then
    new.mz_id := null; new.mz_by := null;
  end if;
  if new.mz_id is null then new.mz_by := null; end if;
  return new;
end $$;
drop trigger if exists qb_mz_fit on public.qb_questions;
create trigger qb_mz_fit before insert or update of topic_id, mz_id on public.qb_questions for each row execute function public.qb_mz_fit();

create or replace function public.qb_mz_unlinked() returns trigger
language plpgsql set search_path = '' as $$
begin
  update public.qb_questions set mz_id = null, mz_by = null where topic_id = old.topic_id and mz_id = old.mz_id;
  return old;
end $$;
drop trigger if exists qb_mz_unlinked on public.qb_topic_mz;
create trigger qb_mz_unlinked after delete on public.qb_topic_mz for each row execute function public.qb_mz_unlinked();

-- ===== the tag queue =====
create table if not exists public.qb_tag_jobs (
  id bigint generated always as identity primary key,
  question_id bigint not null unique references public.qb_questions(id) on delete cascade,
  model text not null,
  status text not null default 'waiting' check (status in ('waiting', 'taken', 'done', 'failed')),
  worker text, taken_at timestamptz, lease_until timestamptz, tries int not null default 0,
  pick int, reply text, seconds numeric, tokens int, error text,
  created_at timestamptz not null default now(), done_at timestamptz
);
create index if not exists qb_tag_jobs_wait on public.qb_tag_jobs (status, id);
create table if not exists public.qb_tag_settings (
  id int primary key default 1 check (id = 1),
  on_ boolean not null default false,
  model text not null default 'qwen3.5:9b' check (model ~ '^[A-Za-z0-9._:/-]{1,80}$')
);
insert into public.qb_tag_settings (id) values (1) on conflict do nothing;
alter table public.qb_tag_jobs enable row level security;
alter table public.qb_tag_settings enable row level security;
revoke all on public.qb_tag_jobs, public.qb_tag_settings from anon, authenticated;

-- topics a question may get: the topics of its place, in tree order (the number the model answers is the position in this list)
create or replace function public.qb_tag_topics(p_question bigint)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'name', c.name, 'sec', coalesce(p.name, '')) order by coalesce(p.pos, 0), c.pos, c.id), '[]')
    from public.qb_questions q join public.qb_topic_mz l on l.topic_id = q.topic_id
    join public.qb_curriculum c on c.id = l.mz_id left join public.qb_curriculum p on p.id = c.parent_id
   where q.id = p_question;
$$;

-- ===== admin: fill the one-topic questions, queue the rest, switch on / off =====
create or replace function public.qb_tag_start(p_model text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare a int; b int; m text;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_model is not null and p_model !~ '^[A-Za-z0-9._:/-]{1,80}$' then raise exception 'bad model name'; end if;
  update public.qb_tag_settings set on_ = true, model = coalesce(p_model, model) where id = 1 returning model into m;
  with one as (select topic_id, min(mz_id) mz from public.qb_topic_mz group by topic_id having count(*) = 1)
  update public.qb_questions q set mz_id = one.mz, mz_by = 'auto' from one
   where q.topic_id = one.topic_id and q.mz_id is null and q.status <> 'out';
  get diagnostics a = row_count;
  insert into public.qb_tag_jobs (question_id, model)
  select q.id, m from public.qb_questions q
   where q.mz_id is null and q.status <> 'out'
     and (select count(*) from public.qb_topic_mz l where l.topic_id = q.topic_id) >= 2
  on conflict (question_id) do update set model = excluded.model, status = 'waiting', worker = null, lease_until = null, error = null
    where public.qb_tag_jobs.status in ('failed', 'done') and (select mz_id from public.qb_questions where id = excluded.question_id) is null;
  get diagnostics b = row_count;
  return jsonb_build_object('auto', a, 'queued', b, 'model', m);
end $$;

create or replace function public.qb_tag_pause(p_on boolean)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  update public.qb_tag_settings set on_ = p_on where id = 1;
  if not p_on then update public.qb_tag_jobs set status = 'waiting', worker = null, lease_until = null where status = 'taken'; end if;
  return p_on;
end $$;

-- ===== bridge: take and give back tag jobs (the bridge's own password, like qb_ai_claim) =====
create or replace function public.qb_tag_claim(p_token text, p_n int default 30, p_lease_hours int default 6)
returns table (job_id bigint, question_id bigint, model text, lang text, prompt text, options jsonb, topics jsonb)
language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean; inf jsonb; m text; have text[];
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select paused, info into pz, inf from public.qb_ai_workers where name = w;
  if pz or not (select on_ from public.qb_tag_settings where id = 1) then return; end if;
  select s.model into m from public.qb_tag_settings s where id = 1;
  if jsonb_typeof(inf->'models') = 'array' then
    select array_agg(x->>'name') into have from jsonb_array_elements(inf->'models') x where x->>'name' is not null;
    if have is not null and not (m = any(have) or m || ':latest' = any(have)) then return; end if;
  end if;
  return query
  with picked as (
    select j.id from public.qb_tag_jobs j
     where (j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())) and j.tries < 3
     order by j.id limit least(greatest(p_n, 1), 500) for update skip locked
  ), upd as (
    update public.qb_tag_jobs j set status = 'taken', worker = w, taken_at = now(), tries = j.tries + 1, model = m,
           lease_until = now() + make_interval(hours => least(greatest(p_lease_hours, 1), 72))
      from picked where j.id = picked.id returning j.id, j.question_id
  )
  select u.id, u.question_id, m, q.lang, q.prompt, q.options, public.qb_tag_topics(q.id)
    from upd u join public.qb_questions q on q.id = u.question_id order by u.id;
end $$;

create or replace function public.qb_tag_finish(p_token text, p_job_id bigint, p_pick int default null, p_reply text default null,
                                                p_seconds numeric default null, p_tokens int default null, p_error text default null)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
declare w text; j record; t jsonb; mz bigint;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select * into j from public.qb_tag_jobs where id = p_job_id for update;
  if j.id is null or j.worker is distinct from w or j.status <> 'taken' then raise exception 'not taken by this worker'; end if;
  t := public.qb_tag_topics(j.question_id);
  if p_pick between 1 and jsonb_array_length(t) then mz := (t -> (p_pick - 1) ->> 'id')::bigint; end if;
  update public.qb_tag_jobs set status = case when mz is null then 'failed' else 'done' end, pick = p_pick, reply = left(p_reply, 2000),
         seconds = p_seconds, tokens = p_tokens, error = left(coalesce(p_error, case when mz is null then 'no topic number' end), 500), done_at = now()
   where id = p_job_id;
  if mz is not null then
    update public.qb_questions set mz_id = mz, mz_by = 'ai' where id = j.question_id and (mz_id is null or mz_by = 'ai');
  end if;
  update public.qb_ai_workers set last_seen = now() where name = w;
  return mz is not null;
end $$;

-- ===== reading: progress and the number of questions on each topic =====
create or replace function public.qb_tag_stats()
returns table (subject text, total int, auto int, ai int, ok int, waiting int, failed int, on_ boolean, model text)
language sql stable security definer set search_path = '' as $$
  select t.subject, count(*)::int, count(*) filter (where q.mz_by = 'auto')::int, count(*) filter (where q.mz_by = 'ai')::int,
         count(*) filter (where q.mz_by = 'ok')::int,
         count(j.id) filter (where j.status in ('waiting', 'taken'))::int, count(j.id) filter (where j.status = 'failed')::int,
         (select on_ from public.qb_tag_settings where id = 1), (select model from public.qb_tag_settings where id = 1)
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id left join public.qb_tag_jobs j on j.question_id = q.id
   where q.status <> 'out' and public.qb_can(t.subject, q.lang)
   group by t.subject;
$$;

create or replace function public.qb_mz_qcounts(p_subject text)
returns table (mz_id bigint, n int, ok int)
language sql stable security definer set search_path = '' as $$
  select q.mz_id, count(*)::int, count(*) filter (where q.status = 'ok')::int
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and q.mz_id is not null and q.status <> 'out' and public.qb_can(p_subject, q.lang)
   group by q.mz_id;
$$;

revoke all on function public.qb_mz_fit(), public.qb_mz_unlinked(), public.qb_tag_topics(bigint) from public, anon, authenticated;
revoke all on function public.qb_tag_claim(text, int, int), public.qb_tag_finish(text, bigint, int, text, numeric, int, text) from public;
grant execute on function public.qb_tag_claim(text, int, int), public.qb_tag_finish(text, bigint, int, text, numeric, int, text) to anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['qb_tag_start(text)', 'qb_tag_pause(boolean)', 'qb_tag_stats()', 'qb_mz_qcounts(text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
