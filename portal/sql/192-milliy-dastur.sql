-- =====================================================================
-- Kegeyli portal · 192: Milliy dastur, part 1: students, meetings, tasks, announcements (26 Dec 2026)
-- Run after 06 (is_admin, touch_updated_at). Safe to run again. Replaces nothing, changes no old table.
--
-- Students of the national programme "Prezident iqtidorli farzandlari" (PF-86) come from OTHER schools: they are never in public.students,
-- so the school's own numbers do not change. Only admins see anything here (portal/milliy.html).
-- Never store ID numbers, document numbers, addresses or the platform's own number of a student in these tables.
--   md_students  one row per student          md_scores  IELTS / SAT / average mark over time (mock = practice test)
--   md_meetings  a meeting, md_attend = who came, with a private note per student
--   md_tasks     one row per student and task; tasks given together share "batch"; meeting_id = agreed in that meeting
--   md_progress  copy of the programme platform's dashboard, one row per student and day (lessons, tests, last login)
--   md_news      announcements for the programme students (part 1: only admins see them and copy them for Telegram)
-- md_meeting_save() writes a meeting, its list and its next steps in one go (all or nothing); md_task_save() does the same for one task and its students.
-- =====================================================================
create table if not exists public.md_students (
  id bigint generated always as identity primary key,
  full_name text not null check (char_length(trim(full_name)) between 3 and 120),
  grade int check (grade between 9 and 11),
  home_school text check (char_length(home_school) <= 160),
  district text check (char_length(district) <= 80),
  joined_year int check (joined_year between 2025 and 2060),
  status text not null default 'active' check (status in ('active', 'paused', 'finished', 'left')),
  ielts_target numeric(2,1) check (ielts_target between 1 and 9 and ielts_target * 2 = trunc(ielts_target * 2)),
  sat_target int check (sat_target between 400 and 1600 and sat_target % 10 = 0),
  ielts_on date, sat_on date,
  platform_name text check (char_length(platform_name) <= 120),   -- the name as advisor.milliydastur.uz writes it, only when it differs
  goal text check (char_length(goal) <= 500),
  note text check (char_length(note) <= 2000),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create unique index if not exists md_students_name_uq on public.md_students (lower(trim(full_name)));

create table if not exists public.md_scores (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.md_students(id) on delete cascade,
  kind text not null check (kind in ('ielts', 'sat', 'gpa')),
  score numeric(6,2) not null,
  mock boolean not null default false,
  on_date date,                                   -- empty = the day is not known
  note text check (char_length(note) <= 200),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  constraint md_scores_range check (case kind when 'ielts' then score between 0 and 9 and score * 2 = trunc(score * 2)
    when 'sat' then score between 400 and 1600 and score = trunc(score) and score::int % 10 = 0 else score between 1 and 5 and not mock end)
);
create index if not exists md_scores_student_idx on public.md_scores (student_id, kind);

create table if not exists public.md_meetings (
  id bigint generated always as identity primary key,
  held_on date not null,
  starts_at time,
  form text not null default 'group' check (form in ('group', 'one', 'online', 'parents')),
  topic text not null check (char_length(trim(topic)) between 2 and 200),
  notes text check (char_length(notes) <= 4000),
  status text not null default 'planned' check (status in ('planned', 'held', 'cancelled')),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create index if not exists md_meetings_day_idx on public.md_meetings (held_on desc);

create table if not exists public.md_attend (
  meeting_id bigint not null references public.md_meetings(id) on delete cascade,
  student_id bigint not null references public.md_students(id) on delete cascade,
  mark text check (mark in ('came', 'late', 'excused', 'absent')),   -- empty = not marked yet
  note text check (char_length(note) <= 1000),
  primary key (meeting_id, student_id)
);
create index if not exists md_attend_student_idx on public.md_attend (student_id);

create table if not exists public.md_tasks (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.md_students(id) on delete cascade,
  meeting_id bigint references public.md_meetings(id) on delete set null,
  batch uuid not null default gen_random_uuid(),
  title text not null check (char_length(trim(title)) between 2 and 200),
  details text check (char_length(details) <= 2000),
  due_on date,
  done_on date,                                   -- empty = still open
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  unique (batch, student_id)
);
create index if not exists md_tasks_student_idx on public.md_tasks (student_id);
create index if not exists md_tasks_meeting_idx on public.md_tasks (meeting_id);

create table if not exists public.md_progress (
  student_id bigint not null references public.md_students(id) on delete cascade,
  taken_on date not null default (now() at time zone 'Asia/Tashkent')::date,
  last_on date,                                   -- last login on the platform
  tests int check (tests >= 0), accuracy numeric(4,1) check (accuracy between 0 and 100), avg_score numeric(4,1) check (avg_score between 0 and 100),
  courses jsonb not null default '[]'::jsonb check (jsonb_typeof(courses) = 'array' and pg_column_size(courses) < 8000),   -- [{n: name, d: done, t: total, all: finished, r: result}]
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now(),
  primary key (student_id, taken_on)
);

create table if not exists public.md_news (
  id bigint generated always as identity primary key,
  title text not null check (char_length(trim(title)) between 2 and 200),
  body text check (char_length(body) <= 4000),
  pinned boolean not null default false,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);

do $$ declare tb text; begin
  foreach tb in array array['md_students', 'md_scores', 'md_meetings', 'md_attend', 'md_tasks', 'md_news', 'md_progress'] loop
    execute format('alter table public.%I enable row level security', tb);
    execute format('revoke all on public.%I from public, anon, authenticated', tb);
    execute format('grant select, insert, update, delete on public.%I to authenticated', tb);
    execute format('drop policy if exists "milliy dastur: admins" on public.%I', tb);
    execute format('create policy "milliy dastur: admins" on public.%I for all to authenticated using ((select public.is_admin())) with check ((select public.is_admin()))', tb);
  end loop;
  foreach tb in array array['md_students', 'md_meetings', 'md_tasks', 'md_news', 'md_progress'] loop
    execute format('drop trigger if exists %I on public.%I', tb || '_touch', tb);
    execute format('create trigger %I before update on public.%I for each row execute function public.touch_updated_at()', tb || '_touch', tb);
  end loop;
end $$;

-- p = {held_on, starts_at, form, topic, notes, status, people: [{id, mark, note, next, due}]}
-- people = the whole list: who is not in it is taken off. next = a new task for that student. Runs with the caller's own rights (admins only by the rules above).
create or replace function public.md_meeting_save(p_id bigint, p jsonb)
returns bigint language plpgsql security invoker set search_path = '' as $$
declare mid bigint := p_id; ppl jsonb := coalesce(p -> 'people', '[]'::jsonb);
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  if jsonb_typeof(ppl) is distinct from 'array' or jsonb_array_length(ppl) = 0 then raise exception 'choose a student'; end if;
  if mid is null then
    insert into public.md_meetings (held_on, starts_at, form, topic, notes, status)
      values ((p ->> 'held_on')::date, nullif(p ->> 'starts_at', '')::time, p ->> 'form', trim(p ->> 'topic'), nullif(trim(p ->> 'notes'), ''), p ->> 'status') returning id into mid;
  else
    update public.md_meetings set held_on = (p ->> 'held_on')::date, starts_at = nullif(p ->> 'starts_at', '')::time, form = p ->> 'form',
      topic = trim(p ->> 'topic'), notes = nullif(trim(p ->> 'notes'), ''), status = p ->> 'status' where id = mid;
    if not found then raise exception 'no such meeting'; end if;
  end if;
  delete from public.md_attend a where a.meeting_id = mid and not exists (select 1 from jsonb_array_elements(ppl) x where (x ->> 'id')::bigint = a.student_id);
  insert into public.md_attend as a (meeting_id, student_id, mark, note)
    select mid, (x ->> 'id')::bigint, nullif(x ->> 'mark', ''), nullif(trim(x ->> 'note'), '') from jsonb_array_elements(ppl) x
    on conflict (meeting_id, student_id) do update set mark = excluded.mark, note = excluded.note;
  insert into public.md_tasks (student_id, meeting_id, title, due_on)
    select (x ->> 'id')::bigint, mid, trim(x ->> 'next'), nullif(x ->> 'due', '')::date from jsonb_array_elements(ppl) x where nullif(trim(x ->> 'next'), '') is not null;
  return mid;
end $$;
-- p = {title, details, due_on, ids: [student ids]}; p_batch empty = a new task. Who stays in the list keeps the done mark; who is not in it loses the task.
create or replace function public.md_task_save(p_batch uuid, p jsonb)
returns uuid language plpgsql security invoker set search_path = '' as $$
declare b uuid := coalesce(p_batch, gen_random_uuid()); ids bigint[]; mid bigint;
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  select array_agg(distinct x::bigint) into ids from jsonb_array_elements_text(coalesce(p -> 'ids', '[]'::jsonb)) x;
  if ids is null then raise exception 'choose a student'; end if;
  if p_batch is not null then
    select max(meeting_id) into mid from public.md_tasks where batch = b;
    if not found or not exists (select 1 from public.md_tasks where batch = b) then raise exception 'no such task'; end if;
    delete from public.md_tasks where batch = b and not (student_id = any (ids));
  end if;
  insert into public.md_tasks (batch, student_id, meeting_id, title, details, due_on)
    select b, i, mid, trim(p ->> 'title'), nullif(trim(p ->> 'details'), ''), nullif(p ->> 'due_on', '')::date from unnest(ids) i
    on conflict (batch, student_id) do update set title = excluded.title, details = excluded.details, due_on = excluded.due_on;
  return b;
end $$;
revoke all on function public.md_task_save(uuid, jsonb) from public, anon;
grant execute on function public.md_task_save(uuid, jsonb) to authenticated;
revoke all on function public.md_meeting_save(bigint, jsonb) from public, anon;
grant execute on function public.md_meeting_save(bigint, jsonb) to authenticated;
