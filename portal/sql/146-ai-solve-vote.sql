-- 146: the AI's proposed key needs the SAME answer several times (majority check, 19 Dec 2026, owner's decision).
-- How it works:
--   * qb_ai_settings.solve_runs (default 3, 1–5): how many times each solving model solves a question without a key.
--   * The bridge is unchanged. When a "solve" job is finished (taken → done), the BEFORE trigger qb_ai_solve_vote copies the answer
--     into qb_ai_solve_runs (one row per run) and sends the job back to the queue while every run so far gave the SAME letter and
--     fewer than solve_runs were made. It stops early as soon as two runs differ or a run finds no answer: agreement is impossible then.
--   * qb_ai_suggest (replaced from 143) gives each model's runs; the page calls a key "agreed" only when every run of every model
--     chose the same letter. The teacher can still mark any letter; nothing changes without a person.
--   * The runs go when the AI's answer goes (trigger on qb_ai_checks), e.g. when a key is written or the question text changes.
-- Needs 143. Replaces qb_ai_suggest and qb_ai_solve_info of 143: re-run 146 after 143. Safe to run twice.

alter table public.qb_ai_settings add column if not exists solve_runs int not null default 3;
do $$ begin
  alter table public.qb_ai_settings add constraint qb_ai_settings_solve_runs_chk check (solve_runs between 1 and 5);
exception when duplicate_object then null; end $$;

create table if not exists public.qb_ai_solve_runs (
  question_id bigint not null references public.qb_questions(id) on delete cascade,
  model text not null,
  run smallint not null check (run between 1 and 5),
  answer int,
  tokens int,
  seconds numeric,
  worker text,
  at timestamptz not null default now(),
  primary key (question_id, model, run)
);
alter table public.qb_ai_solve_runs enable row level security;
revoke all on public.qb_ai_solve_runs from public, anon, authenticated;

-- the answers of one model for one question, in run order (null = no answer in that run)
create or replace function public.qb_ai_solve_answers(p_question bigint, p_model text) returns int[]
language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(r.answer order by r.run), '{}') from public.qb_ai_solve_runs r where r.question_id = p_question and r.model = p_model;
$$;
revoke all on function public.qb_ai_solve_answers(bigint, text) from public, anon, authenticated;

-- a finished "solve" job: keep the run, and solve once more while the runs agree
create or replace function public.qb_ai_solve_vote() returns trigger
language plpgsql security definer set search_path = '' as $$
declare c public.qb_ai_checks; need int; r int; a int[];
begin
  if new.batch is distinct from 'solve' or old.status <> 'taken' or new.status <> 'done' then return new; end if;
  if exists (select 1 from public.qb_questions q where q.id = new.question_id and q.answer is not null) then return new; end if;
  select * into c from public.qb_ai_checks where question_id = new.question_id and model = new.model and bank_answer is null;
  if c.question_id is null then return new; end if;
  select coalesce(max(run), 0) + 1 into r from public.qb_ai_solve_runs where question_id = new.question_id and model = new.model;
  if r > 5 then return new; end if;
  insert into public.qb_ai_solve_runs (question_id, model, run, answer, tokens, seconds, worker)
  values (new.question_id, new.model, r, c.model_answer, c.tokens, c.seconds, c.worker);
  select coalesce(s.solve_runs, 3) into need from public.qb_ai_settings s where s.id;
  a := public.qb_ai_solve_answers(new.question_id, new.model);
  if r < coalesce(need, 3) and array_position(a, null) is null
     and (select count(distinct x) from unnest(a) x) = 1 then
    new.status := 'waiting'; new.worker := null; new.lease_until := null; new.tries := 0;
  end if;
  return new;
end $$;
revoke all on function public.qb_ai_solve_vote() from public, anon, authenticated;
drop trigger if exists qb_ai_solve_vote on public.qb_ai_jobs;   -- name sorts after qb_ai_auto_retry and qb_ai_prio_set
create trigger qb_ai_solve_vote before update of status on public.qb_ai_jobs
  for each row execute function public.qb_ai_solve_vote();

-- the AI's answer is removed (key written, text changed, results removed): its runs go too
create or replace function public.qb_ai_solve_runs_gone() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if old.bank_answer is null then
    delete from public.qb_ai_solve_runs where question_id = old.question_id and model = old.model;
  end if;
  return old;
end $$;
revoke all on function public.qb_ai_solve_runs_gone() from public, anon, authenticated;
drop trigger if exists qb_ai_solve_runs_gone on public.qb_ai_checks;
create trigger qb_ai_solve_runs_gone after delete on public.qb_ai_checks
  for each row execute function public.qb_ai_solve_runs_gone();

-- admin: how many runs (1 = the old way, one answer per model)
create or replace function public.qb_ai_solve_runs_set(p_runs int) returns int
language plpgsql security definer set search_path = '' as $$
declare n int := least(greatest(coalesce(p_runs, 3), 1), 5);
begin
  if not coalesce(public.is_admin(), false) then raise exception 'not allowed'; end if;
  update public.qb_ai_settings set solve_runs = n, changed_by = (select auth.uid()), changed_at = now() where id;
  return n;
end $$;

-- 143's numbers + the runs setting and how many questions have an agreed proposal
create or replace function public.qb_ai_solve_info(p_subject text default null)
returns jsonb language sql stable security definer set search_path = '' as $$
  with mine as (
    select q.id from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
     where q.answer is null and q.status <> 'out' and (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)
  ), s as (select * from public.qb_ai_settings where id)
  select jsonb_build_object(
    'models', coalesce(to_jsonb(s.solve_models), '[]'::jsonb), 'tokens', s.solve_tokens, 'runs', s.solve_runs,
    'used', coalesce((select jsonb_agg(distinct c.model) from public.qb_ai_checks c where c.model not like 'web:%'), '[]'::jsonb),
    'nokey', (select count(*) from mine),
    'cannot', (select count(*) from mine join public.qb_questions q on q.id = mine.id where q.image is not null or q.passage_id is not null),
    'waiting', (select count(*) from public.qb_ai_jobs j join mine on mine.id = j.question_id where j.batch = 'solve' and j.status in ('waiting', 'taken')),
    'answered', (select count(distinct c.question_id) from public.qb_ai_checks c join mine on mine.id = c.question_id
                  where c.bank_answer is null and c.model_answer is not null),
    'agreed', (select count(*) from mine where
                  not exists (select 1 from public.qb_ai_jobs j where j.question_id = mine.id and j.batch = 'solve' and j.status in ('waiting', 'taken'))
                  and exists (select 1 from public.qb_ai_solve_runs r where r.question_id = mine.id)
                  and (select bool_and(r.answer is not null) and count(distinct r.answer) = 1 from public.qb_ai_solve_runs r where r.question_id = mine.id)
                  and not exists (select 1 from public.qb_ai_checks c where c.question_id = mine.id and c.bank_answer is null and c.model not like 'web:%'
                                    and (select count(*) from public.qb_ai_solve_runs r where r.question_id = mine.id and r.model = c.model) < coalesce(s.solve_runs, 3))))
  from s where exists (select 1 from public.qb_access());
$$;

-- 143's proposals + each model's runs; "need" = the runs setting
create or replace function public.qb_ai_suggest(p_ids bigint[])
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', q.id,
      'can', public.qb_ai_solvable(q.id),
      'need', (select coalesce(s.solve_runs, 3) from public.qb_ai_settings s where s.id),
      'waiting', (select count(*) from public.qb_ai_jobs j where j.question_id = q.id and j.batch = 'solve' and j.status in ('waiting', 'taken')),
      'models', coalesce((select jsonb_agg(jsonb_build_object('model', c.model, 'a', c.model_answer, 'at', c.checked_at, 'reply', right(c.reply, 2500),
                                  'runs', to_jsonb(public.qb_ai_solve_answers(q.id, c.model))) order by c.checked_at)
                   from public.qb_ai_checks c where c.question_id = q.id and c.bank_answer is null and c.model not like 'web:%'), '[]'::jsonb))), '[]'::jsonb)
  from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
  where q.id = any (coalesce(p_ids, '{}')) and q.answer is null and public.qb_can(t.subject, q.lang) and cardinality(p_ids) <= 60;
$$;

do $$ declare f text; begin
  foreach f in array array['qb_ai_solve_runs_set(int)', 'qb_ai_solve_info(text)', 'qb_ai_suggest(bigint[])'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
