-- 27: University applications tracker (counseling).
--   universities          shared list of universities (grows as people add them)
--   uni_applications      one row per student × university: stage, deadline, documents checklist, result, scholarship
--   uni_letters           recommendation letter requests: student → teacher; the teacher uploads the letter (students never see it)
--   uni_school_history()  how our students did at a university before (counts only, no names)
--   uni_deadline_reminders()  daily: bell (+ Telegram) reminders 14, 7 and 1 day before a deadline
-- Who: the student (own list: adds and updates), the class's head teacher and admins (see and edit all, "checked" mark);
--      a teacher sees the letter requests addressed to them. Safe to run twice.

-- ---------- universities ----------
create table if not exists public.universities (
  id bigint generated always as identity primary key,
  name text not null check (char_length(trim(name)) between 2 and 200),
  country text not null check (char_length(trim(country)) between 2 and 80),
  city text check (char_length(city) <= 80),
  website text check (website is null or website ~* '^https?://[^\s]+$'),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create unique index if not exists universities_unique on public.universities (lower(public.norm_name(name)), lower(country));
alter table public.universities enable row level security;
drop policy if exists "universities: members read" on public.universities;
create policy "universities: members read" on public.universities for select to authenticated using (public.is_member());
drop policy if exists "universities: members add" on public.universities;
create policy "universities: members add" on public.universities for insert to authenticated
  with check (public.is_member() and created_by = (select auth.uid()));
drop policy if exists "universities: admins edit" on public.universities;
create policy "universities: admins edit" on public.universities for update to authenticated using (public.is_admin()) with check (public.is_admin());
drop policy if exists "universities: admins delete" on public.universities;
create policy "universities: admins delete" on public.universities for delete to authenticated using (public.is_admin());
grant select, insert, update, delete on public.universities to authenticated;

-- ---------- applications ----------
create table if not exists public.uni_applications (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  university_id bigint not null references public.universities(id) on delete restrict,
  program text check (char_length(program) <= 200),
  intake_year int check (intake_year between 2020 and 2100),
  round text not null default 'regular' check (round in ('early', 'regular', 'rolling', 'scholarship', 'other')),
  category text check (category in ('reach', 'match', 'safety')),
  stage text not null default 'considering' check (stage in
    ('considering', 'preparing', 'submitted', 'interview', 'offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled')),
  deadline date,
  submitted_on date,
  decision_on date,
  scholarship_amount numeric(14, 2) check (scholarship_amount is null or scholarship_amount >= 0),
  scholarship_currency text check (scholarship_currency is null or scholarship_currency ~ '^[A-Z]{3}$'),
  scholarship_note text check (char_length(scholarship_note) <= 300),
  portal_url text check (portal_url is null or portal_url ~* '^https?://[^\s]+$'),
  checklist jsonb not null default '[]'::jsonb check (jsonb_typeof(checklist) = 'array' and jsonb_array_length(checklist) <= 30),
  notes text check (char_length(notes) <= 2000),
  checked_at timestamptz,           -- counselor/class teacher reviewed it (cleared when the student changes something)
  checked_by uuid references public.profiles(id) on delete set null,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_by uuid references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now()
);
create unique index if not exists uni_applications_once on public.uni_applications (student_id, university_id, coalesce(program, ''), coalesce(intake_year, 0));
create index if not exists uni_applications_student on public.uni_applications (student_id);
create index if not exists uni_applications_deadline on public.uni_applications (deadline) where deadline is not null;
alter table public.uni_applications enable row level security;

create or replace function public.can_counsel(sid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or public.is_head_of(public.student_class(sid));
$$;
revoke all on function public.can_counsel(uuid) from public, anon;
grant execute on function public.can_counsel(uuid) to authenticated;

drop policy if exists "applications: read" on public.uni_applications;
create policy "applications: read" on public.uni_applications for select to authenticated
  using (public.can_counsel(student_id) or public.is_own_student(student_id));
drop policy if exists "applications: add" on public.uni_applications;
create policy "applications: add" on public.uni_applications for insert to authenticated
  with check (public.can_counsel(student_id) or public.is_own_student(student_id));
drop policy if exists "applications: edit" on public.uni_applications;
create policy "applications: edit" on public.uni_applications for update to authenticated
  using (public.can_counsel(student_id) or public.is_own_student(student_id))
  with check (public.can_counsel(student_id) or public.is_own_student(student_id));
drop policy if exists "applications: delete" on public.uni_applications;
create policy "applications: delete" on public.uni_applications for delete to authenticated
  using (public.can_counsel(student_id) or (public.is_own_student(student_id) and stage in ('considering', 'preparing')));
grant select, insert, update, delete on public.uni_applications to authenticated;

-- Stamps; a student's change clears the "checked" mark; only staff can set it; a student cannot mark "enrolled" twice
create or replace function public.uni_app_guard()
returns trigger language plpgsql security definer set search_path = '' as $$
declare staff boolean := public.can_counsel(new.student_id);
begin
  if tg_op = 'UPDATE' and (new.student_id <> old.student_id or new.created_by is distinct from old.created_by or new.created_at <> old.created_at) then
    raise exception 'An application stays with its student';
  end if;
  new.updated_at := now(); new.updated_by := (select auth.uid());
  if staff then
    if tg_op = 'INSERT' or new.checked_at is distinct from old.checked_at then
      new.checked_by := case when new.checked_at is null then null else (select auth.uid()) end;
    end if;
  else
    new.checked_at := null; new.checked_by := null;
  end if;
  if new.stage = 'submitted' and new.submitted_on is null then new.submitted_on := current_date; end if;
  if new.stage in ('offer', 'conditional', 'rejected', 'waitlist') and new.decision_on is null then new.decision_on := current_date; end if;
  if new.stage = 'enrolled' and exists (select 1 from public.uni_applications a where a.student_id = new.student_id and a.stage = 'enrolled' and a.id <> coalesce(new.id, -1)) then
    raise exception 'This student is already enrolled at another university';
  end if;
  return new;
end $$;
drop trigger if exists uni_app_guard on public.uni_applications;
create trigger uni_app_guard before insert or update on public.uni_applications for each row execute function public.uni_app_guard();
drop trigger if exists audit on public.uni_applications;
create trigger audit after insert or update or delete on public.uni_applications for each row execute function public.audit_row('id');

-- ---------- recommendation letters ----------
create table if not exists public.uni_letters (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  teacher_id uuid not null references public.profiles(id) on delete cascade,
  universities text check (char_length(universities) <= 600),     -- which applications it is for (free text)
  due_date date,
  message text check (char_length(message) <= 3000),               -- the student's "brag sheet": achievements, goals, why this teacher
  status text not null default 'requested' check (status in ('requested', 'accepted', 'declined', 'written', 'sent')),
  teacher_note text check (char_length(teacher_note) <= 1000),
  letter_file text check (letter_file is null or letter_file ~ '^r2:[0-9a-f-]{36}$'),   -- staff-only file; the student never reads it
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists uni_letters_teacher on public.uni_letters (teacher_id, status);
alter table public.uni_letters enable row level security;
drop policy if exists "letters: read" on public.uni_letters;
create policy "letters: read" on public.uni_letters for select to authenticated
  using (teacher_id = (select auth.uid()) or public.can_counsel(student_id) or public.is_own_student(student_id));
create or replace function public.is_staff_profile(uid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles p where p.id = uid and p.role in ('teacher', 'admin'));
$$;
revoke all on function public.is_staff_profile(uuid) from public, anon;
grant execute on function public.is_staff_profile(uuid) to authenticated;
drop policy if exists "letters: request" on public.uni_letters;
create policy "letters: request" on public.uni_letters for insert to authenticated
  with check ((public.can_counsel(student_id) or public.is_own_student(student_id))
    and public.is_staff_profile(teacher_id));
drop policy if exists "letters: update" on public.uni_letters;
create policy "letters: update" on public.uni_letters for update to authenticated
  using (teacher_id = (select auth.uid()) or public.can_counsel(student_id) or public.is_own_student(student_id))
  with check (teacher_id = (select auth.uid()) or public.can_counsel(student_id) or public.is_own_student(student_id));
drop policy if exists "letters: delete" on public.uni_letters;
create policy "letters: delete" on public.uni_letters for delete to authenticated
  using (public.can_counsel(student_id) or (public.is_own_student(student_id) and status in ('requested', 'declined')));
grant select, insert, update, delete on public.uni_letters to authenticated;

-- Who may change what: the student only the request (while it is still "requested"), the teacher only the answer
create or replace function public.uni_letter_guard()
returns trigger language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); counsel boolean := public.can_counsel(new.student_id); is_teacher boolean := new.teacher_id = me;
begin
  if tg_op = 'INSERT' then
    new.status := 'requested'; new.letter_file := null; new.teacher_note := null;
    perform public.task_notify(new.teacher_id, 'uni_letter_new',
      'Usınıs xatı soralmaqta · Tavsiyanoma so‘ralmoqda: ' || coalesce((select full_name from public.students where id = new.student_id), ''),
      new.universities, 'universities.html#letters');
    return new;
  end if;
  if new.student_id <> old.student_id or new.teacher_id <> old.teacher_id or new.created_at <> old.created_at then
    raise exception 'A request stays with its student and teacher';
  end if;
  if not is_teacher and not counsel then
    -- the student
    if old.status <> 'requested' or new.status <> old.status or new.letter_file is distinct from old.letter_file
       or new.teacher_note is distinct from old.teacher_note then
      raise exception 'Only the teacher can answer this request';
    end if;
  elsif is_teacher and not counsel then
    if new.universities is distinct from old.universities or new.message is distinct from old.message or new.due_date is distinct from old.due_date then
      raise exception 'The teacher cannot change the student''s request';
    end if;
  end if;
  if new.status <> old.status then
    perform public.task_notify(p.id, 'uni_letter_' || new.status,
      'Usınıs xatı · Tavsiyanoma: ' || coalesce((select coalesce(t.full_name, pr.full_name) from public.profiles pr left join public.teachers t on t.profile_id = pr.id where pr.id = new.teacher_id), ''),
      new.teacher_note, 'universities.html#letters')
      from public.students s join public.profiles p on p.id = s.profile_id where s.id = new.student_id;
  end if;
  new.updated_at := now();
  return new;
end $$;
drop trigger if exists uni_letter_guard on public.uni_letters;
create trigger uni_letter_guard before insert or update on public.uni_letters for each row execute function public.uni_letter_guard();

-- Teachers a student can ask for a letter (names and job only)
create or replace function public.uni_recommenders()
returns table (id uuid, full_name text, job_title text, subject text)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(t.full_name, p.full_name), t.position, t.subject
    from public.profiles p left join public.teachers t on t.profile_id = p.id
   where p.role in ('teacher', 'admin') and public.is_member()
   order by 2;
$$;
revoke all on function public.uni_recommenders() from public, anon;
grant execute on function public.uni_recommenders() to authenticated;

-- How our school's students did at this university (all years; counts only, no names)
create or replace function public.uni_school_history(p_university bigint)
returns table (applied int, offers int, enrolled int, last_year int)
language sql stable security definer set search_path = '' as $$
  select count(*)::int,
         count(*) filter (where stage in ('offer', 'conditional', 'enrolled'))::int,
         count(*) filter (where stage = 'enrolled')::int,
         max(intake_year)
    from public.uni_applications where university_id = p_university and stage not in ('considering', 'preparing') and public.is_member();
$$;
revoke all on function public.uni_school_history(bigint) from public, anon;
grant execute on function public.uni_school_history(bigint) to authenticated;

-- Daily reminders: 14, 7 and 1 day before a deadline, to the student (if linked) and the class's head teacher(s)
create or replace function public.uni_deadline_reminders()
returns int language plpgsql security definer set search_path = '' as $$
declare n int := 0; r record; days int;
begin
  for r in
    select a.id, a.deadline, a.student_id, s.full_name, s.profile_id, u.name uni, s.current_class_id
      from public.uni_applications a join public.students s on s.id = a.student_id join public.universities u on u.id = a.university_id
     where a.stage in ('considering', 'preparing') and a.deadline - current_date in (14, 7, 1)
  loop
    days := r.deadline - current_date;
    insert into public.notifications (user_id, kind, title, body, link)
    select x.uid, 'uni_deadline', '⏰ ' || r.uni || ' — ' || days || ' kún · kun',
           r.full_name || ' · ' || to_char(r.deadline, 'DD.MM.YYYY'), 'universities.html#a' || r.id
      from (select r.profile_id uid where r.profile_id is not null
            union select tc.profile_id from public.teacher_classes tc where tc.class_id = r.current_class_id and tc.role = 'head') x
     where not exists (select 1 from public.notifications o where o.user_id = x.uid and o.kind = 'uni_deadline'
                         and o.link = 'universities.html#a' || r.id and o.created_at > now() - interval '20 hours');
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.uni_deadline_reminders() from public, anon, authenticated;

-- Run it every morning at 09:00 Uzbekistan time (04:00 UTC) where pg_cron is available (Supabase: yes)
do $$
begin
  begin
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_cron not available here: reminders not scheduled';
  end;
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'uni-deadline-reminders';
    perform cron.schedule('uni-deadline-reminders', '0 4 * * *', 'select public.uni_deadline_reminders()');
  end if;
end $$;
