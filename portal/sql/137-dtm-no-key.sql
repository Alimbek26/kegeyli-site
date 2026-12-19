-- 137: DTM question bank — questions WITHOUT an answer key (19 Dec 2026, owner's decision).
-- Why: booklets often come with A/B/C/D options but no key. They can now go into the bank first; the key is added later
-- (by a teacher, or proposed by the local AI in a later step and confirmed by a teacher).
-- Rules:
--   * qb_questions.answer may be null = "no answer key". Such a question can never be approved (status 'ok'):
--     qb_set refuses it and a check on the table stops it too, so it can never reach a test (tests only take 'ok').
--   * qb_save accepts p_answer null (the page sends it only when "No answer key yet" is ticked).
--   * qb_list: p_status 'nokey' = questions without a key (not rejected). qb_nokey_count(subject, level) gives the number.
--   * the AI check (128–136) only compares with a key, so questions without one are kept out of its queue
--     (trigger qb_ai_jobs_need_key); waiting jobs of a question whose key is taken away are removed.
-- Replaces qb_set of 110 and qb_save + qb_list of 127: re-run 137 after 110 or 127. Safe to run twice.

alter table public.qb_questions alter column answer drop not null;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_ok_needs_key check (status <> 'ok' or answer is not null);
exception when duplicate_object then null; end $$;
comment on column public.qb_questions.answer is 'Place of the right option, from 0. Null = no answer key yet (cannot be approved).';

-- ===== approving needs a key =====
create or replace function public.qb_set(p_ids bigint[], p_status text, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare n int; nt text := nullif(trim(coalesce(p_note, '')), '');
begin
  if p_status is null or p_status not in ('draft', 'fix', 'ok', 'out') then raise exception 'unknown status'; end if;
  if coalesce(array_length(p_ids, 1), 0) not between 1 and 200 then raise exception 'choose 1 to 200 questions'; end if;
  if p_status = 'fix' and nt is null then raise exception 'write what to fix'; end if;
  if exists (select 1 from unnest(p_ids) i left join public.qb_questions q on q.id = i left join public.qb_topics t on t.id = q.topic_id
              where q.id is null or not public.qb_can(t.subject, q.lang)) then raise exception 'no rights for this subject'; end if;
  if p_status = 'ok' and exists (select 1 from public.qb_questions where id = any (p_ids) and answer is null) then
    raise exception 'no answer key yet'; end if;
  update public.qb_questions set status = p_status, note = case when p_status = 'fix' then left(nt, 500) when p_status = 'out' then left(nt, 500) else null end,
    checked_by = case when p_status = 'draft' then null else (select auth.uid()) end,
    checked_at = case when p_status = 'draft' then null else now() end, updated_at = now()
   where id = any (p_ids);
  get diagnostics n = row_count;
  return n;
end $$;

-- ===== saving: p_answer null = no key yet (everything else as in 127) =====
drop function if exists public.qb_save(bigint, bigint, text, text, jsonb, int, text);   -- the 7-field version of 110 (127 removed it too)
create or replace function public.qb_save(p_id bigint, p_topic bigint, p_lang text, p_prompt text, p_options jsonb, p_answer int, p_solution text default null,
                                          p_image text default null, p_passage bigint default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint; opts jsonb; sj text; pl text; old record; pg record;
begin
  select subject, lang into sj, pl from public.qb_topics where id = p_topic;
  if sj is null then raise exception 'choose a topic'; end if;
  if not public.qb_can(sj, p_lang) then raise exception 'no rights for this subject'; end if;
  if (sj = 'en') <> (p_lang = 'en') or (pl <> '' and pl <> p_lang) then raise exception 'wrong language for this topic'; end if;
  if jsonb_typeof(p_options) is distinct from 'array' then raise exception 'fill in all 4 options'; end if;
  select jsonb_agg(trim(x) order by n) into opts from jsonb_array_elements_text(p_options) with ordinality e(x, n) where trim(x) <> '';
  if coalesce(jsonb_array_length(opts), 0) <> 4 then raise exception 'fill in all 4 options'; end if;
  if (select count(distinct x) from jsonb_array_elements_text(opts) x) <> 4 then raise exception 'two options are the same'; end if;
  if p_answer is not null and p_answer not between 0 and 3 then raise exception 'mark the right option'; end if;
  if p_image is not null and p_image <> '' and (p_image !~ '^data:image/(png|jpeg|webp);base64,' or char_length(p_image) > 120000) then raise exception 'the picture is too big'; end if;
  if coalesce(p_passage, 0) > 0 then
    select subject, lang into pg from public.qb_passages where id = p_passage;
    if pg.subject is distinct from sj or pg.lang is distinct from p_lang then raise exception 'the text belongs to another subject or language'; end if;
  end if;
  if exists (select 1 from public.qb_questions q where q.topic_id = p_topic and q.lang = p_lang and q.prompt = trim(p_prompt) and q.options = opts and q.id is distinct from p_id
               and q.passage_id is not distinct from nullif(p_passage, 0)) then
    raise exception 'this question is already in the bank'; end if;
  if p_id is null then
    insert into public.qb_questions (topic_id, lang, prompt, options, answer, solution, source, created_by, image, passage_id)
    values (p_topic, p_lang, trim(p_prompt), opts, p_answer, nullif(trim(coalesce(p_solution, '')), ''), 'teacher', (select auth.uid()), nullif(p_image, ''), nullif(p_passage, 0)) returning id into rid;
  else
    select q.lang, t.subject into old from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_id;
    if old.subject is null then raise exception 'not found'; end if;
    if not public.qb_can(old.subject, old.lang) then raise exception 'no rights for this subject'; end if;
    update public.qb_questions set topic_id = p_topic, lang = p_lang, prompt = trim(p_prompt), options = opts, answer = p_answer,
      solution = nullif(trim(coalesce(p_solution, '')), ''), status = 'draft', note = null, checked_by = null, checked_at = null, updated_at = now(),
      image = case when p_image is null then image else nullif(p_image, '') end, passage_id = case when p_passage is null then passage_id else nullif(p_passage, 0) end
     where id = p_id returning id into rid;
  end if;
  return rid;
end $$;

-- ===== list: status 'nokey' = without a key (as in 127 otherwise) =====
drop function if exists public.qb_list(text, text, text, text, bigint, text, int);
create function public.qb_list(p_subject text, p_level text, p_lang text default null, p_status text default null,
                               p_topic bigint default null, p_search text default null, p_from int default 0)
returns table (id bigint, topic_id bigint, pos int, topic text, lang text, prompt text, options jsonb, answer int, solution text, status text, note text,
               source text, author text, checker text, checked_at timestamptz, updated_at timestamptz, total int, image text, passage_id bigint, passage text, passage_body text)
language sql stable security definer set search_path = '' as $$
  select q.id, t.id, t.pos, t.name, q.lang, q.prompt, q.options, q.answer, q.solution, q.status, q.note, q.source, a.full_name, c.full_name,
         q.checked_at, q.updated_at, count(*) over ()::int, q.image, q.passage_id, g.title, g.body
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
    left join public.profiles a on a.id = q.created_by left join public.profiles c on c.id = q.checked_by left join public.qb_passages g on g.id = q.passage_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and (p_topic is null or t.id = p_topic)
     and (p_status is null or (p_status = 'nokey' and q.answer is null and q.status <> 'out') or q.status = p_status)
     and (coalesce(trim(p_search), '') = '' or q.id::text = ltrim(trim(p_search), '№# ') or strpos(lower(q.prompt || ' ' || q.options::text), lower(trim(p_search))) > 0)
   order by t.pos, q.id limit 50 offset greatest(coalesce(p_from, 0), 0);
$$;

create or replace function public.qb_nokey_count(p_subject text, p_level text, p_lang text default null)
returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and q.answer is null and q.status <> 'out';
$$;

-- ===== AI check: only questions with a key go into its queue =====
create or replace function public.qb_ai_jobs_need_key() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if exists (select 1 from public.qb_questions where id = new.question_id and answer is null) then return null; end if;   -- skip quietly
  return new;
end $$;
drop trigger if exists qb_ai_jobs_need_key on public.qb_ai_jobs;
create trigger qb_ai_jobs_need_key before insert on public.qb_ai_jobs for each row execute function public.qb_ai_jobs_need_key();

create or replace function public.qb_key_gone() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  delete from public.qb_ai_jobs where question_id = new.id and status = 'waiting';
  return new;
end $$;
drop trigger if exists qb_key_gone on public.qb_questions;
create trigger qb_key_gone after update of answer on public.qb_questions
  for each row when (old.answer is not null and new.answer is null) execute function public.qb_key_gone();

revoke all on function public.qb_ai_jobs_need_key(), public.qb_key_gone() from public, anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['qb_set(bigint[], text, text)', 'qb_save(bigint, bigint, text, text, jsonb, int, text, text, bigint)',
                           'qb_list(text, text, text, text, bigint, text, int)', 'qb_nokey_count(text, text, text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
