-- 110: question bank for the DTM paper tests (bank.html). Safe to run twice. Needs 01, 06, 14 (profiles, is_admin, is_member).
-- THE QUESTIONS THEMSELVES NEVER GO INTO THIS REPOSITORY: it is public. They are written in the portal or loaded straight into the database.
-- Pages read no table here: everything goes through the qb_* functions, and every function asks qb_can() first.
-- Admins see every subject; a teacher sees only the subjects an admin gave them (and, if set, only one language). Students see nothing.

-- ===== 1. TABLES =====
create table if not exists public.qb_people (
  profile_id uuid not null references public.profiles(id) on delete cascade,
  subject text not null check (subject in ('ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq')),
  lang text not null default '' check (lang in ('', 'kaa', 'uz', 'ru')),      -- '' = every language
  added_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now(),
  primary key (profile_id, subject, lang)
);
-- the topic plan: places of a test. level m = compulsory block (10 questions), b = block I / II (30 questions)
create table if not exists public.qb_topics (
  id bigint generated always as identity primary key,
  subject text not null check (subject in ('ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq')),
  level text not null check (level in ('m', 'b')),
  lang text not null default '' check (lang in ('', 'kaa', 'uz', 'ru')),      -- only mother tongue has its own plan for each language
  pos int not null check (pos between 1 and 60),
  name text not null check (char_length(name) between 2 and 120),
  created_at timestamptz not null default now(),
  unique (subject, level, lang, pos),
  check (level = 'b' or subject in ('ma', 'tar', 'ona'))
);
create table if not exists public.qb_questions (
  id bigint generated always as identity primary key,
  topic_id bigint not null references public.qb_topics(id) on delete restrict,
  lang text not null check (lang in ('kaa', 'uz', 'ru', 'en')),
  prompt text not null check (char_length(prompt) between 3 and 2000),
  options jsonb not null check (jsonb_typeof(options) = 'array' and jsonb_array_length(options) = 4),
  answer int not null check (answer between 0 and 3),                          -- place of the right option, from 0
  solution text check (char_length(solution) <= 2000),
  status text not null default 'draft' check (status in ('draft', 'fix', 'ok', 'out')),   -- waiting · needs fixing · approved · rejected
  note text check (char_length(note) <= 500),                                  -- what the checking teacher wrote
  source text not null default 'teacher' check (source in ('ai', 'teacher')),
  import_key text unique,
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  checked_by uuid references public.profiles(id) on delete set null,
  checked_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists qb_questions_topic on public.qb_questions (topic_id, lang, status);

-- ===== 2. WHO MAY =====
create or replace function public.qb_can(p_subject text, p_lang text default null)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(public.is_admin(), false) or exists (select 1 from public.qb_people b join public.profiles p on p.id = b.profile_id
    where b.profile_id = (select auth.uid()) and p.role = 'teacher' and b.subject = p_subject
      and (b.lang = '' or p_lang is null or p_lang = '' or b.lang = p_lang));
$$;
-- my subjects (empty: no access, the menu item stays hidden)
create or replace function public.qb_access()
returns table (subject text, lang text) language sql stable security definer set search_path = '' as $$
  select s, '' from unnest(array['ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq']) s where public.is_admin()
  union
  select b.subject, b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id
   where b.profile_id = (select auth.uid()) and p.role = 'teacher' and not coalesce(public.is_admin(), false);
$$;

alter table public.qb_people enable row level security;
alter table public.qb_topics enable row level security;
alter table public.qb_questions enable row level security;
revoke all on public.qb_people, public.qb_topics, public.qb_questions from anon, authenticated;

-- ===== 3. READING =====
-- one line for each topic and language: how many questions in each status
create or replace function public.qb_overview(p_subject text, p_level text)
returns table (topic_id bigint, plan_lang text, pos int, name text, lang text, draft int, fix int, ok int, gone int)
language sql stable security definer set search_path = '' as $$
  select t.id, t.lang, t.pos, t.name, q.lang, count(q.id) filter (where q.status = 'draft')::int, count(q.id) filter (where q.status = 'fix')::int,
         count(q.id) filter (where q.status = 'ok')::int, count(q.id) filter (where q.status = 'out')::int
    from public.qb_topics t left join public.qb_questions q on q.topic_id = t.id and public.qb_can(t.subject, q.lang)
   where public.qb_can(p_subject, t.lang) and t.subject = p_subject and t.level = p_level
   group by t.id, q.lang order by t.lang, t.pos;
$$;
create or replace function public.qb_list(p_subject text, p_level text, p_lang text default null, p_status text default null,
                                          p_topic bigint default null, p_search text default null, p_from int default 0)
returns table (id bigint, topic_id bigint, pos int, topic text, lang text, prompt text, options jsonb, answer int, solution text, status text, note text,
               source text, author text, checker text, checked_at timestamptz, updated_at timestamptz, total int)
language sql stable security definer set search_path = '' as $$
  select q.id, t.id, t.pos, t.name, q.lang, q.prompt, q.options, q.answer, q.solution, q.status, q.note, q.source, a.full_name, c.full_name,
         q.checked_at, q.updated_at, count(*) over ()::int
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
    left join public.profiles a on a.id = q.created_by left join public.profiles c on c.id = q.checked_by
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and (p_status is null or q.status = p_status) and (p_topic is null or t.id = p_topic)
     and (coalesce(trim(p_search), '') = '' or q.id::text = ltrim(trim(p_search), '№# ') or strpos(lower(q.prompt || ' ' || q.options::text), lower(trim(p_search))) > 0)
   order by t.pos, q.id limit 50 offset greatest(coalesce(p_from, 0), 0);
$$;

-- ===== 4. CHECKING AND WRITING =====
create or replace function public.qb_set(p_ids bigint[], p_status text, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare n int; nt text := nullif(trim(coalesce(p_note, '')), '');
begin
  if p_status is null or p_status not in ('draft', 'fix', 'ok', 'out') then raise exception 'unknown status'; end if;
  if coalesce(array_length(p_ids, 1), 0) not between 1 and 200 then raise exception 'choose 1 to 200 questions'; end if;
  if p_status = 'fix' and nt is null then raise exception 'write what to fix'; end if;
  if exists (select 1 from unnest(p_ids) i left join public.qb_questions q on q.id = i left join public.qb_topics t on t.id = q.topic_id
              where q.id is null or not public.qb_can(t.subject, q.lang)) then raise exception 'no rights for this subject'; end if;
  update public.qb_questions set status = p_status, note = case when p_status = 'fix' then left(nt, 500) when p_status = 'out' then left(nt, 500) else null end,
    checked_by = case when p_status = 'draft' then null else (select auth.uid()) end,
    checked_at = case when p_status = 'draft' then null else now() end, updated_at = now()
   where id = any (p_ids);
  get diagnostics n = row_count;
  return n;
end $$;

-- new question (p_id null) or a correction. Either way it waits for a check: an approved question that was changed must be approved again
create or replace function public.qb_save(p_id bigint, p_topic bigint, p_lang text, p_prompt text, p_options jsonb, p_answer int, p_solution text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint; opts jsonb; sj text; pl text; old record;
begin
  select subject, lang into sj, pl from public.qb_topics where id = p_topic;
  if sj is null then raise exception 'choose a topic'; end if;
  if not public.qb_can(sj, p_lang) then raise exception 'no rights for this subject'; end if;
  if (sj = 'en') <> (p_lang = 'en') or (pl <> '' and pl <> p_lang) then raise exception 'wrong language for this topic'; end if;
  if jsonb_typeof(p_options) is distinct from 'array' then raise exception 'fill in all 4 options'; end if;
  select jsonb_agg(trim(x) order by n) into opts from jsonb_array_elements_text(p_options) with ordinality e(x, n) where trim(x) <> '';
  if coalesce(jsonb_array_length(opts), 0) <> 4 then raise exception 'fill in all 4 options'; end if;
  if (select count(distinct x) from jsonb_array_elements_text(opts) x) <> 4 then raise exception 'two options are the same'; end if;
  if p_answer is null or p_answer not between 0 and 3 then raise exception 'mark the right option'; end if;
  if exists (select 1 from public.qb_questions q where q.topic_id = p_topic and q.lang = p_lang and q.prompt = trim(p_prompt) and q.options = opts and q.id is distinct from p_id) then
    raise exception 'this question is already in the bank'; end if;
  if p_id is null then
    insert into public.qb_questions (topic_id, lang, prompt, options, answer, solution, source, created_by)
    values (p_topic, p_lang, trim(p_prompt), opts, p_answer, nullif(trim(coalesce(p_solution, '')), ''), 'teacher', (select auth.uid())) returning id into rid;
  else
    select q.lang, t.subject into old from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_id;
    if old.subject is null then raise exception 'not found'; end if;
    if not public.qb_can(old.subject, old.lang) then raise exception 'no rights for this subject'; end if;
    update public.qb_questions set topic_id = p_topic, lang = p_lang, prompt = trim(p_prompt), options = opts, answer = p_answer,
      solution = nullif(trim(coalesce(p_solution, '')), ''), status = 'draft', note = null, checked_by = null, checked_at = null, updated_at = now()
     where id = p_id returning id into rid;
  end if;
  return rid;
end $$;

-- the topic plan: admins only (it decides what a test looks like)
create or replace function public.qb_topic_save(p_id bigint, p_subject text, p_level text, p_lang text, p_pos int, p_name text)
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin changes the plan'; end if;
  if p_id is null then
    insert into public.qb_topics (subject, level, lang, pos, name) values (p_subject, p_level, coalesce(p_lang, ''), p_pos, trim(p_name)) returning id into rid;
  else
    update public.qb_topics set name = trim(p_name), pos = p_pos where id = p_id returning id into rid;
    if rid is null then raise exception 'not found'; end if;
  end if;
  return rid;
end $$;
create or replace function public.qb_topic_delete(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin changes the plan'; end if;
  if exists (select 1 from public.qb_questions where topic_id = p_id) then raise exception 'the topic has questions'; end if;
  delete from public.qb_topics where id = p_id;
end $$;

-- ===== 5. TEACHERS OF A SUBJECT (admins name them) =====
create or replace function public.qb_people_list()
returns table (profile_id uuid, full_name text, subject text, lang text, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select b.profile_id, p.full_name, b.subject, b.lang, b.created_at from public.qb_people b join public.profiles p on p.id = b.profile_id
   where public.is_admin() order by b.subject, p.full_name;
$$;
create or replace function public.qb_people_set(p_profile uuid, p_subject text, p_lang text default '', p_on boolean default true)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin names teachers'; end if;
  if p_on then
    if not exists (select 1 from public.profiles where id = p_profile and role = 'teacher') then raise exception 'choose a teacher account'; end if;
    insert into public.qb_people (profile_id, subject, lang) values (p_profile, p_subject, coalesce(p_lang, '')) on conflict do nothing;
  else delete from public.qb_people where profile_id = p_profile and subject = p_subject and lang = coalesce(p_lang, ''); end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['qb_can(text,text)','qb_access()','qb_overview(text,text)','qb_list(text,text,text,text,bigint,text,int)','qb_set(bigint[],text,text)',
    'qb_save(bigint,bigint,text,text,jsonb,int,text)','qb_topic_save(bigint,text,text,text,int,text)','qb_topic_delete(bigint)','qb_people_list()','qb_people_set(uuid,text,text,boolean)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
