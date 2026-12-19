-- 128: local-AI check of the question bank (Dec 2026, step 1 = queue + read-only page).
-- Computers running Ollama (the owner's MacBook, the school PC) solve bank questions and the answer is compared with the
-- saved key. The bridge program on each computer (qb_bridge.py, NOT in this repository) takes jobs with qb_ai_claim and
-- returns answers with qb_ai_finish, using its own machine password; only the sha256 of that password is stored here.
-- The answer key never leaves the database: the comparison happens in qb_ai_finish. qb_questions is never changed.
-- Admins read everything through qb_ai_overview() and qb_ai_list() (bank.html#ai). Jobs are added by Claude for now.
-- Safe to run twice. Needs 110 (qb_questions, qb_topics) and is_admin() from 01.

create table if not exists public.qb_ai_workers (
  id bigint generated always as identity primary key,
  name text not null unique,
  token_hash text not null unique,
  active boolean not null default true,
  last_seen timestamptz,
  created_at timestamptz not null default now()
);
comment on table public.qb_ai_workers is 'Machines running the local-AI bridge for question checks. Token stored as sha256 hash only.';

create table if not exists public.qb_ai_jobs (
  id bigint generated always as identity primary key,
  question_id bigint not null references public.qb_questions(id) on delete cascade,
  model text not null,
  status text not null default 'waiting' check (status in ('waiting','taken','done','failed')),
  worker text,
  taken_at timestamptz,
  lease_until timestamptz,
  tries int not null default 0,
  max_tokens int not null default 12000,
  batch text,
  created_at timestamptz not null default now(),
  unique (question_id, model)
);
create index if not exists qb_ai_jobs_status_idx on public.qb_ai_jobs (status, id);
comment on table public.qb_ai_jobs is 'Queue of local-AI checks of question-bank questions. Claimed by bridges via qb_ai_claim().';

create table if not exists public.qb_ai_checks (
  question_id bigint not null references public.qb_questions(id) on delete cascade,
  model text not null,
  worker text,
  model_answer int,
  bank_answer int,
  agrees boolean,
  seconds numeric,
  tokens int,
  reply text,
  error text,
  checked_at timestamptz not null default now(),
  primary key (question_id, model)
);
comment on table public.qb_ai_checks is 'Local-AI answers to question-bank questions, compared with the bank key. Never changes qb_questions.';

alter table public.qb_ai_workers enable row level security;
alter table public.qb_ai_jobs enable row level security;
alter table public.qb_ai_checks enable row level security;
-- No policies and no grants: pages and bridges only use the functions below.
revoke all on public.qb_ai_workers, public.qb_ai_jobs, public.qb_ai_checks from anon, authenticated;

create or replace function public.qb_ai_worker_name(p_token text)
returns text language sql security definer set search_path = public, extensions stable as $$
  select name from public.qb_ai_workers
  where active and token_hash = encode(extensions.digest(p_token, 'sha256'), 'hex');
$$;
revoke all on function public.qb_ai_worker_name(text) from public, anon, authenticated;

-- Bridge: take up to p_n jobs. Question text and options only, never the key.
create or replace function public.qb_ai_claim(p_token text, p_n int default 10, p_lease_hours int default 6)
returns table (job_id bigint, question_id bigint, model text, max_tokens int, lang text, prompt text, options jsonb)
language plpgsql security definer set search_path = public, extensions as $$
declare w text;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers set last_seen = now() where name = w;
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

-- Bridge: return an answer. The comparison with the key happens here.
create or replace function public.qb_ai_finish(p_token text, p_job_id bigint, p_answer int,
  p_reply text, p_seconds numeric, p_tokens int, p_error text default null)
returns void language plpgsql security definer set search_path = public, extensions as $$
declare w text; j public.qb_ai_jobs; k int;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select * into j from public.qb_ai_jobs where id = p_job_id for update;
  if j.id is null or j.status <> 'taken' or j.worker <> w then raise exception 'job not taken by this worker'; end if;
  update public.qb_ai_workers set last_seen = now() where name = w;
  if p_error is not null then
    update public.qb_ai_jobs set status = case when tries >= 3 then 'failed' else 'waiting' end,
      worker = null, lease_until = null where id = p_job_id;
    return;
  end if;
  select answer into k from public.qb_questions where id = j.question_id;
  insert into public.qb_ai_checks (question_id, model, worker, model_answer, bank_answer, agrees, seconds, tokens, reply, error, checked_at)
  values (j.question_id, j.model, w, p_answer, k, case when p_answer is null then null else p_answer = k end,
          p_seconds, p_tokens, left(p_reply, 60000), null, now())
  on conflict (question_id, model) do update set worker = excluded.worker, model_answer = excluded.model_answer,
    bank_answer = excluded.bank_answer, agrees = excluded.agrees, seconds = excluded.seconds,
    tokens = excluded.tokens, reply = excluded.reply, error = null, checked_at = now();
  update public.qb_ai_jobs set status = 'done', lease_until = null where id = p_job_id;
end $$;

revoke all on function public.qb_ai_claim(text, int, int) from public;
revoke all on function public.qb_ai_finish(text, bigint, int, text, numeric, int, text) from public;
grant execute on function public.qb_ai_claim(text, int, int) to anon, authenticated;
grant execute on function public.qb_ai_finish(text, bigint, int, text, numeric, int, text) to anon, authenticated;

-- Page (admins): machines, queue and results in one call. "online" = the bridge called in the last 3 minutes
-- (it calls every 20 s while it runs). bank_answer is the key at the time of the check; agrees compares with that.
create or replace function public.qb_ai_overview()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'now', now(),
    'workers', coalesce((select jsonb_agg(jsonb_build_object(
        'name', w.name, 'active', w.active, 'last_seen', w.last_seen,
        'online', w.active and w.last_seen > now() - interval '3 minutes',
        'taken', (select count(*) from public.qb_ai_jobs j where j.worker = w.name and j.status = 'taken'),
        'done_24h', (select count(*) from public.qb_ai_checks c where c.worker = w.name and c.checked_at > now() - interval '24 hours'),
        'tok_s', (select round(sum(c.tokens) / nullif(sum(c.seconds), 0), 1) from (select tokens, seconds from public.qb_ai_checks c
                   where c.worker = w.name and c.seconds > 0 order by c.checked_at desc limit 30) c)
      ) order by w.name) from public.qb_ai_workers w), '[]'::jsonb),
    'queue', coalesce((select jsonb_agg(x order by x->>'model') from (select jsonb_build_object('model', model,
        'waiting', count(*) filter (where status = 'waiting'), 'taken', count(*) filter (where status = 'taken'),
        'done', count(*) filter (where status = 'done'), 'failed', count(*) filter (where status = 'failed')) x
      from public.qb_ai_jobs group by model) s), '[]'::jsonb),
    'subjects', coalesce((select jsonb_agg(x order by x->>'subject') from (select jsonb_build_object('subject', t.subject,
        'agree', count(*) filter (where c.agrees), 'differ', count(*) filter (where c.agrees = false),
        'none', count(*) filter (where c.agrees is null), 'secs', round(avg(c.seconds))) x
      from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
      group by t.subject) s), '[]'::jsonb),
    'last_hour', (select count(*) from public.qb_ai_checks where checked_at > now() - interval '1 hour'),
    'bank', (select count(*) from public.qb_questions where status in ('ok', 'draft'))
  );
end $$;

-- Page (admins): the checked questions of one kind, newest first. p_kind: differ | none | agree | all.
create or replace function public.qb_ai_list(p_kind text default 'differ', p_subject text default null, p_limit int default 30, p_offset int default 0)
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(r) from (
    select c.question_id as id, c.model, c.worker, c.model_answer, c.bank_answer, c.agrees, c.seconds, c.tokens, c.checked_at,
           q.answer as answer_now, q.status, q.lang, q.prompt, q.options, q.image, t.subject, t.pos, t.name as topic, right(c.reply, 4000) as reply
    from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
    where (p_subject is null or t.subject = p_subject)
      and case p_kind when 'differ' then c.agrees = false when 'none' then c.agrees is null when 'agree' then c.agrees else true end
    order by c.checked_at desc
    limit least(greatest(p_limit, 1), 100) offset greatest(p_offset, 0)) r), '[]'::jsonb);
end $$;

revoke all on function public.qb_ai_overview() from public, anon;
revoke all on function public.qb_ai_list(text, text, int, int) from public, anon;
grant execute on function public.qb_ai_overview() to authenticated;
grant execute on function public.qb_ai_list(text, text, int, int) to authenticated;
