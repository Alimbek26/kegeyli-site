-- 143: the local AI proposes the key of questions WITHOUT an answer key (139); a subject teacher confirms it (19 Dec 2026, owner's decision).
-- How it works:
--   * An admin chooses 1–2 computer models for solving (qb_ai_solve_set; never a phone "web:" model). Every question without a key
--     (not rejected, no picture, no reading text: the bridge sends only the question and its 4 options) gets a "solve" job for each model,
--     when it is saved and, with p_backlog, the ones already in the bank.
--   * The bridge is unchanged: it never knew the key anyway. qb_ai_finish saves the answer with bank_answer null.
--   * The bank page asks qb_ai_suggest(ids): what each model chose, its reasoning, and whether work is still waiting. Two models with the
--     same letter = strong suggestion; one model = weak. A teacher presses "Use B" → qb_key_from_ai(id, 1): the key is written, the
--     question stays a draft (it still has to be approved), and the solve answers of that question are cleared (they are now old).
--   * Questions without a key never appear in the AI check "Open" list, the daily notice or the "No answer" filter (qb_ai_open and
--     qb_ai_list are changed in place, like 136), because there is no key to disagree with.
-- Needs 135, 136, 138 and 139. Changes qb_ai_jobs_need_key and qb_key_gone of 139. Re-run 143 after 135, 136 or 139. Safe to run twice.

alter table public.qb_ai_settings add column if not exists solve_models text[];
alter table public.qb_ai_settings add column if not exists solve_tokens int not null default 12000;
do $$ begin
  alter table public.qb_ai_settings add constraint qb_ai_settings_solve_tok_chk check (solve_tokens between 1000 and 32000);
exception when duplicate_object then null; end $$;

-- ===== which questions may be solved, and queueing them =====
create or replace function public.qb_ai_solvable(p_question bigint) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.qb_questions q where q.id = p_question and q.answer is null and q.status <> 'out'
                   and q.image is null and q.passage_id is null);
$$;
revoke all on function public.qb_ai_solvable(bigint) from public, anon, authenticated;

drop function if exists public.qb_ai_solve_queue(bigint);
create or replace function public.qb_ai_solve_queue(p_question bigint, p_again boolean default false) returns int
language plpgsql security definer set search_path = '' as $$
declare ms text[]; tk int; n int;
begin
  select solve_models, solve_tokens into ms, tk from public.qb_ai_settings where id;
  if coalesce(cardinality(ms), 0) = 0 or not public.qb_ai_solvable(p_question) then return 0; end if;
  if p_again then        -- the question changed: solve it again
    insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
    select p_question, m, tk, 'solve' from unnest(ms) m
    on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0,
       max_tokens = excluded.max_tokens, batch = 'solve', created_at = now()
     where public.qb_ai_jobs.status in ('done', 'failed', 'waiting');
  else                   -- only models that have not looked at it yet
    insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
    select p_question, m, tk, 'solve' from unnest(ms) m
     where not exists (select 1 from public.qb_ai_checks c where c.question_id = p_question and c.model = m and c.bank_answer is null)
    on conflict (question_id, model) do nothing;
  end if;
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.qb_ai_solve_queue(bigint, boolean) from public, anon, authenticated;

-- a question without a key is queued when it is added, and again when its text or options change or its key is taken away
create or replace function public.qb_ai_solve_auto() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if new.answer is not null then
    if tg_op = 'UPDATE' and old.answer is null then          -- a key was written (in the editor or from the AI): the proposals are done
      delete from public.qb_ai_checks where question_id = new.id and bank_answer is null;
      delete from public.qb_ai_jobs where question_id = new.id and batch = 'solve' and status = 'waiting';
    end if;
    return new;
  end if;
  if tg_op = 'INSERT' then perform public.qb_ai_solve_queue(new.id, false); return new; end if;
  if (new.prompt, new.options) is distinct from (old.prompt, old.options) then
    delete from public.qb_ai_checks where question_id = new.id and bank_answer is null;   -- answers about the old text
    perform public.qb_ai_solve_queue(new.id, true);
  elsif old.answer is not null or (old.status = 'out' and new.status <> 'out') then
    perform public.qb_ai_solve_queue(new.id, false);
  end if;
  return new;
end $$;
revoke all on function public.qb_ai_solve_auto() from public, anon, authenticated;
drop trigger if exists qb_ai_solve_auto on public.qb_questions;
create trigger qb_ai_solve_auto after insert or update of prompt, options, answer, status on public.qb_questions
  for each row execute function public.qb_ai_solve_auto();

-- 139's guard: a question without a key only gets "solve" work (the check/judge/test batches compare with a key)
create or replace function public.qb_ai_jobs_need_key() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if exists (select 1 from public.qb_questions where id = new.question_id and answer is null) then
    if new.batch = 'solve' then return new; end if;
    return null;                                              -- skip quietly
  end if;
  return new;
end $$;
-- 139's cleanup when a key is taken away: keep the new "solve" work (qb_ai_solve_auto runs before it)
create or replace function public.qb_key_gone() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  delete from public.qb_ai_jobs where question_id = new.id and status = 'waiting' and batch is distinct from 'solve';
  return new;
end $$;
revoke all on function public.qb_ai_jobs_need_key(), public.qb_key_gone() from public, anon, authenticated;

-- ===== admin: choose the solving models (null / empty = off); p_backlog = also send the questions without a key now =====
create or replace function public.qb_ai_solve_set(p_models text[], p_tokens int default 12000, p_backlog boolean default true)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare ms text[]; tk int := least(greatest(coalesce(p_tokens, 12000), 1000), 32000); n int := 0; q bigint;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'not allowed'; end if;
  select array_agg(distinct m) into ms from unnest(coalesce(p_models, '{}')) x, lateral (select nullif(trim(x), '') m) y where m is not null;
  if coalesce(cardinality(ms), 0) > 2 then raise exception 'choose 1 or 2 models'; end if;
  if exists (select 1 from unnest(coalesce(ms, '{}')) m where m !~ '^[A-Za-z0-9._:/-]{1,80}$' or m like 'web:%') then raise exception 'bad model name'; end if;
  update public.qb_ai_settings set solve_models = ms, solve_tokens = tk, changed_by = (select auth.uid()), changed_at = now() where id;
  -- a model taken off the list: its waiting solve work goes
  delete from public.qb_ai_jobs where batch = 'solve' and status = 'waiting' and not (model = any (coalesce(ms, '{}')));
  if coalesce(cardinality(ms), 0) > 0 and p_backlog then
    for q in select x.id from public.qb_questions x where x.answer is null and x.status <> 'out' and x.image is null and x.passage_id is null loop
      n := n + public.qb_ai_solve_queue(q, false);
    end loop;
  end if;
  return jsonb_build_object('models', coalesce(to_jsonb(ms), '[]'::jsonb), 'tokens', tk, 'queued', n);
end $$;

-- the settings and numbers for the "No key" view (any bank user; numbers only for their own subjects)
create or replace function public.qb_ai_solve_info(p_subject text default null)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'models', coalesce(to_jsonb(s.solve_models), '[]'::jsonb), 'tokens', s.solve_tokens,
    'used', coalesce((select jsonb_agg(distinct c.model) from public.qb_ai_checks c where c.model not like 'web:%'), '[]'::jsonb),
    'nokey', (select count(*) from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
               where q.answer is null and q.status <> 'out' and (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)),
    'cannot', (select count(*) from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
               where q.answer is null and q.status <> 'out' and (q.image is not null or q.passage_id is not null)
                 and (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)),
    'waiting', (select count(*) from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id join public.qb_topics t on t.id = q.topic_id
               where j.batch = 'solve' and j.status in ('waiting', 'taken') and (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)),
    'answered', (select count(distinct c.question_id) from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
               where c.bank_answer is null and q.answer is null and c.model_answer is not null and (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)))
  from public.qb_ai_settings s where s.id and exists (select 1 from public.qb_access());
$$;

-- what the models said about these questions (only questions the caller may see, only while they have no key)
create or replace function public.qb_ai_suggest(p_ids bigint[])
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object(
      'id', q.id,
      'can', public.qb_ai_solvable(q.id),
      'waiting', (select count(*) from public.qb_ai_jobs j where j.question_id = q.id and j.batch = 'solve' and j.status in ('waiting', 'taken')),
      'models', coalesce((select jsonb_agg(jsonb_build_object('model', c.model, 'a', c.model_answer, 'at', c.checked_at, 'reply', right(c.reply, 2500)) order by c.checked_at)
                   from public.qb_ai_checks c where c.question_id = q.id and c.bank_answer is null and c.model not like 'web:%'), '[]'::jsonb))), '[]'::jsonb)
  from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
  where q.id = any (coalesce(p_ids, '{}')) and q.answer is null and public.qb_can(t.subject, q.lang) and cardinality(p_ids) <= 60;
$$;

-- a teacher takes the AI's letter (or any letter) as the key: the question stays a draft and must still be approved
create or replace function public.qb_key_from_ai(p_id bigint, p_answer int)
returns int language plpgsql security definer set search_path = '' as $$
declare sj text; lg text; a int; n int;
begin
  select t.subject, q.lang, q.answer into sj, lg, a from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_id for update of q;
  if sj is null then raise exception 'not found'; end if;
  if not public.qb_can(sj, lg) then raise exception 'no rights for this subject'; end if;
  if p_answer is null or p_answer not between 0 and 3 then raise exception 'mark the right option'; end if;
  if a is not null then raise exception 'the question already has a key'; end if;
  update public.qb_questions set answer = p_answer, status = case when status = 'out' then status else 'draft' end, updated_at = now() where id = p_id;
  get diagnostics n = row_count;
  delete from public.qb_ai_checks where question_id = p_id and bank_answer is null;
  delete from public.qb_ai_jobs where question_id = p_id and batch = 'solve' and status = 'waiting';
  return n;
end $$;

-- ===== AI check lists: a question without a key is not "open" and not "no answer" (in place, like 136) =====
do $mig$
declare d text;
begin
  d := pg_get_functiondef('public.qb_ai_open()'::regprocedure);
  if position('q.answer is not null' in d) = 0 then
    execute replace(d, 'where c.agrees is not true and c.review is null and q.status <> ''out''',
                       'where c.agrees is not true and c.review is null and q.status <> ''out'' and q.answer is not null');
  end if;
  d := pg_get_functiondef('public.qb_ai_list(text, text, int, int)'::regprocedure);
  if position('when ''none'' then c.agrees is null and q.answer is not null' in d) = 0 then
    execute replace(d, 'when ''none'' then c.agrees is null', 'when ''none'' then c.agrees is null and q.answer is not null');
  end if;
end $mig$;
revoke all on function public.qb_ai_open() from public, anon, authenticated;

do $$ declare f text; begin
  foreach f in array array['qb_ai_solve_set(text[], int, boolean)', 'qb_ai_solve_info(text)', 'qb_ai_suggest(bigint[])', 'qb_key_from_ai(bigint, int)',
                           'qb_ai_list(text, text, int, int)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
