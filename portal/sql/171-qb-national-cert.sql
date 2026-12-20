-- 171: question bank — National certificate (Milliy sertifikat) questions, step 1 (20 Dec 2026, owner's decision).
-- Why: the national certificate tests have 45 tasks of four kinds, the DTM tests only A–D. The owner wants both in the
-- portal, with the DTM part left exactly as it is.
-- Rules:
--   * National certificate places are qb_topics with level 'c' (DTM uses 'm' and 'b'). Tests (qx_/gx_) only ever take
--     places of level m/b, so a certificate question can never reach a DTM booklet.
--   * qb_questions.kind: 'abcd' (as before, 4 options) | 'match' (6 options A–F, one right) | 'write' (no options, the student
--     writes answers a and b; key in key_text = {"a": "...", "b": "..."}, b may be missing) | 'essay' (marked by a teacher, no key).
--     Only 'abcd' may stand on an m/b place (trigger qb_kind_guard).
--   * For 'write' and 'essay' answer is ALWAYS null; "has a key" = qb_has_key(kind, answer, key_text) (an essay never needs one).
--   * qb_questions.points = the points of the task in the certificate test (null = not set yet).
--   * New questions of level c are saved only through qb_save_kind; qb_save (DTM) stays as it was.
--   * The AI check, the key spot-check and the AI key proposals take only 'abcd' questions.
-- Replaces qb_set, qb_list, qb_nokey_count, qb_ai_jobs_need_key of 139 and qb_spot_next of 127:
-- re-run 171 after 127 or 139. Safe to run twice. Real questions never go into this file (public repository).

-- ===== columns =====
alter table public.qb_questions add column if not exists kind text not null default 'abcd';
alter table public.qb_questions add column if not exists key_text jsonb;
alter table public.qb_questions add column if not exists points numeric(4,1);
comment on column public.qb_questions.kind is 'abcd (4 options) | match (6 options A–F) | write (written answers a/b, key in key_text) | essay (teacher marks). Only abcd on DTM places.';
comment on column public.qb_questions.key_text is 'Key of a written task: {"a": "...", "b": "..."} (b may be missing). Null for every other kind.';
comment on column public.qb_questions.points is 'Points of the task in a national certificate test (null = not set).';

do $$ begin
  alter table public.qb_questions add constraint qb_questions_kind_ok check (kind in ('abcd', 'match', 'write', 'essay'));
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_points_ok check (points is null or points between 0.1 and 30);
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_key_text_ok check (
    key_text is null or (kind = 'write' and jsonb_typeof(key_text) = 'object' and jsonb_typeof(key_text -> 'a') = 'string'
                          and char_length(key_text ->> 'a') between 1 and 80 and char_length(coalesce(key_text ->> 'b', 'x')) between 1 and 80
                          and key_text - 'a' - 'b' = '{}'::jsonb));
exception when duplicate_object then null; end $$;

-- options and answer now depend on the kind
alter table public.qb_questions drop constraint if exists qb_questions_options_check;
alter table public.qb_questions drop constraint if exists qb_questions_answer_check;
alter table public.qb_questions drop constraint if exists qb_questions_options_kind;
alter table public.qb_questions add constraint qb_questions_options_kind check (jsonb_typeof(options) = 'array' and jsonb_array_length(options) =
  case kind when 'abcd' then 4 when 'match' then 6 else 0 end);
alter table public.qb_questions drop constraint if exists qb_questions_answer_kind;
alter table public.qb_questions add constraint qb_questions_answer_kind check (answer is null or
  (kind = 'abcd' and answer between 0 and 3) or (kind = 'match' and answer between 0 and 5));

-- "has a key", the one rule for approving and for the "no key" lists
create or replace function public.qb_has_key(p_kind text, p_answer int, p_key jsonb) returns boolean
language sql immutable set search_path = '' as $$
  select case coalesce(p_kind, 'abcd') when 'essay' then true when 'write' then p_key is not null else p_answer is not null end;
$$;
alter table public.qb_questions drop constraint if exists qb_questions_ok_needs_key;
alter table public.qb_questions add constraint qb_questions_ok_needs_key check (status <> 'ok' or public.qb_has_key(kind, answer, key_text));

-- places of the national certificate: level 'c', any subject, up to 45 places
alter table public.qb_topics drop constraint if exists qb_topics_level_check;
alter table public.qb_topics add constraint qb_topics_level_check check (level in ('m', 'b', 'c'));
alter table public.qb_topics drop constraint if exists qb_topics_check;
alter table public.qb_topics add constraint qb_topics_check check (level in ('b', 'c') or subject in ('ma', 'tar', 'ona'));
alter table public.qb_topics drop constraint if exists qb_topics_c_pos;
alter table public.qb_topics add constraint qb_topics_c_pos check (level <> 'c' or pos between 1 and 45);

-- only A–D questions on DTM places
create or replace function public.qb_kind_guard() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if new.kind <> 'abcd' and (select level from public.qb_topics where id = new.topic_id) is distinct from 'c' then
    raise exception 'this kind of question is only for the national certificate';
  end if;
  return new;
end $$;
drop trigger if exists qb_kind_guard on public.qb_questions;
create trigger qb_kind_guard before insert or update of kind, topic_id on public.qb_questions
  for each row execute function public.qb_kind_guard();

-- ===== saving a national certificate question =====
create or replace function public.qb_save_kind(p_id bigint, p_topic bigint, p_lang text, p_prompt text, p_kind text, p_options jsonb, p_answer int,
  p_key jsonb, p_points numeric, p_solution text default null, p_image text default null, p_passage bigint default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint; opts jsonb := '[]'::jsonb; sj text; pl text; lv text; old record; pg record; need int; ka text; kb text; k jsonb;
begin
  select subject, lang, level into sj, pl, lv from public.qb_topics where id = p_topic;
  if sj is null then raise exception 'choose a topic'; end if;
  if lv <> 'c' then raise exception 'this is not a national certificate place'; end if;
  if not public.qb_can(sj, p_lang) then raise exception 'no rights for this subject'; end if;
  if (sj = 'en') <> (p_lang = 'en') or (pl <> '' and pl <> p_lang) then raise exception 'wrong language for this topic'; end if;
  if p_kind is null or p_kind not in ('abcd', 'match', 'write', 'essay') then raise exception 'unknown kind of question'; end if;
  if char_length(trim(coalesce(p_prompt, ''))) < 3 then raise exception 'choose a topic'; end if;
  need := case p_kind when 'abcd' then 4 when 'match' then 6 else 0 end;
  if need > 0 then
    if jsonb_typeof(p_options) is distinct from 'array' then raise exception 'fill in all options'; end if;
    select coalesce(jsonb_agg(trim(x) order by n), '[]'::jsonb) into opts from jsonb_array_elements_text(p_options) with ordinality e(x, n) where trim(x) <> '';
    if jsonb_array_length(opts) <> need then raise exception 'fill in all options'; end if;
    if (select count(distinct x) from jsonb_array_elements_text(opts) x) <> need then raise exception 'two options are the same'; end if;
    if p_answer is not null and p_answer not between 0 and need - 1 then raise exception 'mark the right option'; end if;
  elsif p_answer is not null then raise exception 'mark the right option';
  end if;
  if p_kind = 'write' and p_key is not null then
    ka := nullif(trim(coalesce(p_key ->> 'a', '')), ''); kb := nullif(trim(coalesce(p_key ->> 'b', '')), '');
    if ka is null then raise exception 'write the answer of part a'; end if;
    if char_length(ka) > 80 or char_length(coalesce(kb, '')) > 80 then raise exception 'the answer is too long'; end if;
    k := jsonb_strip_nulls(jsonb_build_object('a', ka, 'b', kb));
  end if;
  if p_points is not null and p_points not between 0.1 and 30 then raise exception 'points must be between 0.1 and 30'; end if;
  if p_image is not null and p_image <> '' and (p_image !~ '^data:image/(png|jpeg|webp);base64,' or char_length(p_image) > 120000) then raise exception 'the picture is too big'; end if;
  if coalesce(p_passage, 0) > 0 then
    select subject, lang into pg from public.qb_passages where id = p_passage;
    if pg.subject is distinct from sj or pg.lang is distinct from p_lang then raise exception 'the text belongs to another subject or language'; end if;
  end if;
  if exists (select 1 from public.qb_questions q where q.topic_id = p_topic and q.lang = p_lang and q.prompt = trim(p_prompt) and q.options = opts and q.id is distinct from p_id
               and q.passage_id is not distinct from nullif(p_passage, 0)) then
    raise exception 'this question is already in the bank'; end if;
  if p_id is null then
    insert into public.qb_questions (topic_id, lang, prompt, options, answer, solution, source, created_by, image, passage_id, kind, key_text, points)
    values (p_topic, p_lang, trim(p_prompt), opts, p_answer, nullif(trim(coalesce(p_solution, '')), ''), 'teacher', (select auth.uid()), nullif(p_image, ''), nullif(p_passage, 0),
            p_kind, k, p_points) returning id into rid;
  else
    select q.lang, t.subject into old from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_id;
    if old.subject is null then raise exception 'not found'; end if;
    if not public.qb_can(old.subject, old.lang) then raise exception 'no rights for this subject'; end if;
    update public.qb_questions set topic_id = p_topic, lang = p_lang, prompt = trim(p_prompt), options = opts, answer = p_answer, kind = p_kind, key_text = k, points = p_points,
      solution = nullif(trim(coalesce(p_solution, '')), ''), status = 'draft', note = null, checked_by = null, checked_at = null, updated_at = now(),
      image = case when p_image is null then image else nullif(p_image, '') end, passage_id = case when p_passage is null then passage_id else nullif(p_passage, 0) end
     where id = p_id returning id into rid;
  end if;
  return rid;
end $$;

-- kind, key and points of listed questions (the page asks after qb_list, only on certificate places)
create or replace function public.qb_kinds(p_ids bigint[])
returns table (id bigint, kind text, key_text jsonb, points numeric)
language sql stable security definer set search_path = '' as $$
  select q.id, q.kind, q.key_text, q.points from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where q.id = any (p_ids[1:200]) and public.qb_can(t.subject, q.lang);
$$;

-- ===== approving needs a key (replaces qb_set of 139) =====
create or replace function public.qb_set(p_ids bigint[], p_status text, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare n int; nt text := nullif(trim(coalesce(p_note, '')), '');
begin
  if p_status is null or p_status not in ('draft', 'fix', 'ok', 'out') then raise exception 'unknown status'; end if;
  if coalesce(array_length(p_ids, 1), 0) not between 1 and 200 then raise exception 'choose 1 to 200 questions'; end if;
  if p_status = 'fix' and nt is null then raise exception 'write what to fix'; end if;
  if exists (select 1 from unnest(p_ids) i left join public.qb_questions q on q.id = i left join public.qb_topics t on t.id = q.topic_id
              where q.id is null or not public.qb_can(t.subject, q.lang)) then raise exception 'no rights for this subject'; end if;
  if p_status = 'ok' and exists (select 1 from public.qb_questions where id = any (p_ids) and not public.qb_has_key(kind, answer, key_text)) then
    raise exception 'no answer key yet'; end if;
  update public.qb_questions set status = p_status, note = case when p_status = 'fix' then left(nt, 500) when p_status = 'out' then left(nt, 500) else null end,
    checked_by = case when p_status = 'draft' then null else (select auth.uid()) end,
    checked_at = case when p_status = 'draft' then null else now() end, updated_at = now()
   where id = any (p_ids);
  get diagnostics n = row_count;
  return n;
end $$;

-- ===== list (replaces qb_list of 139: + kind, key_text, points at the end; 'nokey' uses qb_has_key) =====
drop function if exists public.qb_list(text, text, text, text, bigint, text, int);
create function public.qb_list(p_subject text, p_level text, p_lang text default null, p_status text default null,
  p_topic bigint default null, p_search text default null, p_from int default 0)
returns table (id bigint, topic_id bigint, pos int, topic text, lang text, prompt text, options jsonb, answer int, solution text, status text, note text, source text,
  author text, checker text, checked_at timestamptz, updated_at timestamptz, total int, image text, passage_id bigint, passage text, passage_body text,
  kind text, key_text jsonb, points numeric)
language sql stable security definer set search_path = '' as $$
  select q.id, t.id, t.pos, t.name, q.lang, q.prompt, q.options, q.answer, q.solution, q.status, q.note, q.source, a.full_name, c.full_name,
         q.checked_at, q.updated_at, count(*) over ()::int, q.image, q.passage_id, g.title, g.body, q.kind, q.key_text, q.points
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
    left join public.profiles a on a.id = q.created_by left join public.profiles c on c.id = q.checked_by left join public.qb_passages g on g.id = q.passage_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and (p_topic is null or t.id = p_topic)
     and (p_status is null or (p_status = 'nokey' and not public.qb_has_key(q.kind, q.answer, q.key_text) and q.status <> 'out') or q.status = p_status)
     and (coalesce(trim(p_search), '') = '' or q.id::text = ltrim(trim(p_search), '№# ') or strpos(lower(q.prompt || ' ' || q.options::text), lower(trim(p_search))) > 0)
   order by t.pos, q.id limit 50 offset greatest(coalesce(p_from, 0), 0);
$$;

create or replace function public.qb_nokey_count(p_subject text, p_level text, p_lang text default null)
returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and not public.qb_has_key(q.kind, q.answer, q.key_text) and q.status <> 'out';
$$;

-- ===== the AI only gets A–D questions (replaces qb_ai_jobs_need_key of 139/143) =====
create or replace function public.qb_ai_jobs_need_key() returns trigger
language plpgsql security definer set search_path = '' as $$
declare q record;
begin
  select kind, answer into q from public.qb_questions where id = new.question_id;
  if q.kind is distinct from 'abcd' then return null; end if;   -- match / write / essay: skip quietly
  if q.answer is null then
    if new.batch = 'solve' then return new; end if;
    return null;
  end if;
  return new;
end $$;

-- ===== key spot-check: A–D only (replaces qb_spot_next of 127) =====
create or replace function public.qb_spot_next(p_subject text, p_n int default 10)
returns table (id bigint, level text, pos int, topic text, lang text, prompt text, options jsonb, image text, passage_body text)
language sql security definer set search_path = '' as $$
  with me as materialized (
    select coalesce(public.is_admin(), false) as adm,
           array(select b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id
                  where b.profile_id = (select auth.uid()) and p.role = 'teacher' and b.subject = p_subject) as langs)
  select q.id, t.level, t.pos, t.name, q.lang, q.prompt, q.options, q.image, (select g.body from public.qb_passages g where g.id = q.passage_id)
    from me m, public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and q.status = 'ok' and q.kind = 'abcd' and (m.adm or '' = any (m.langs) or q.lang = any (m.langs))
     and q.created_by is distinct from (select auth.uid())
     and not exists (select 1 from public.qb_spot s where s.question_id = q.id)
   order by random() limit least(greatest(coalesce(p_n, 10), 1), 30);
$$;

revoke all on function public.qb_kind_guard(), public.qb_ai_jobs_need_key() from public, anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['qb_set(bigint[], text, text)', 'qb_list(text, text, text, text, bigint, text, int)', 'qb_nokey_count(text, text, text)',
                           'qb_save_kind(bigint, bigint, text, text, text, jsonb, int, jsonb, numeric, text, text, bigint)', 'qb_kinds(bigint[])',
                           'qb_spot_next(text, int)', 'qb_has_key(text, int, jsonb)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
