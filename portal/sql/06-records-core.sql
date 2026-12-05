-- =====================================================================
-- Kegeyli portal · 06 · SCHOOL RECORDS CORE
-- Academic years, classes, student records (+ private details), class
-- history, class teachers, audit log, and tighter rules for profiles.
-- Run after 01–05. Safe to run more than once; never deletes data.
-- =====================================================================

-- ===== 1. NAME SEARCH KEY =====
-- Lower case (capital Á, Ǵ, Cyrillic too, whatever the server's language setting), Karakalpak/Cyrillic letters -> plain Latin, q=k, kh=x, ye=e, yo=o, yu=u.
-- "Allamuratov", "allamuratov", "Аллямуратов" all give the same key.
-- The SAME rules live in portal/records.js (normName); tests/rls/06 checks they agree.
create or replace function public.norm_name(s text)
returns text language sql immutable parallel safe set search_path = '' as $$
  select trim(regexp_replace(
    replace(replace(replace(replace(
      translate(
        replace(replace(replace(replace(replace(replace(replace(replace(
          regexp_replace(translate(lower(coalesce(s, '')),
            'ÁÄÓÖÚÜÍŃÑǴĞÉАБВГҒДЕЁЖЗИЙКҚЛМНҢОӨПРСТУЎҮФХҲЦЧШЩЪЫЬЭЮЯӘІ',
            'áäóöúüíńñǵğéабвгғдеёжзийкқлмнңоөпрстуўүфхҳцчшщъыьэюяәі'),
            '[\u0300-\u036f]', '', 'g'),
          'ш', 'sh'), 'ч', 'ch'), 'щ', 'sh'), 'ю', 'yu'), 'я', 'ya'), 'ё', 'yo'), 'ц', 'ts'), 'ж', 'j'),
        'áäóöúüıíńñǵğéqабвгғдезийкқлмнңоөпрстуўүфхҳыэәіъьʻʼ’‘`''',
        'aaoouuiinnggekabvggdeziykklmnnooprstuwufxhieai'),
      'kh', 'x'), 'ye', 'e'), 'yo', 'o'), 'yu', 'u'),
    '[^a-z0-9]+', ' ', 'g'));
$$;

-- ===== 2. TABLES =====
create table if not exists public.academic_years (
  id text primary key check (id ~ '^\d{4}/\d{4}$'),          -- '2026/2027'
  starts_on date not null,
  ends_on date not null,
  is_current boolean not null default false,
  created_at timestamptz not null default now()
);
create unique index if not exists academic_years_one_current on public.academic_years (is_current) where is_current;

create table if not exists public.classes (
  id bigint generated always as identity primary key,
  year_id text not null references public.academic_years(id),
  name text not null,                                         -- '9-A'
  grade int not null check (grade between 1 and 11),
  letter text not null,
  created_at timestamptz not null default now(),
  unique (year_id, name)
);

create table if not exists public.teacher_classes (
  profile_id uuid not null references public.profiles(id) on delete cascade,
  class_id bigint not null references public.classes(id) on delete cascade,
  role text not null default 'head' check (role in ('head', 'subject')),
  subject text,
  primary key (profile_id, class_id, role)
);

create sequence if not exists public.student_code_seq;

create table if not exists public.students (
  id uuid primary key default gen_random_uuid(),
  student_code text unique,                                   -- KQM-2026-0153, set automatically, never changes
  full_name text not null check (char_length(trim(full_name)) between 3 and 120),
  search_key text generated always as (public.norm_name(full_name)) stored,
  status text not null default 'studying'
    check (status in ('studying', 'transferred', 'graduated', 'expelled', 'on_leave')),
  admission_year int check (admission_year between 1990 and 2100),
  admitted_on date,
  current_class_id bigint references public.classes(id) on delete set null,
  profile_id uuid unique references public.profiles(id) on delete set null,
  photo_path text,
  left_on date,
  left_reason text,
  import_key text unique,                                     -- lets import files run twice safely
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists students_class on public.students (current_class_id);

-- Sensitive details live in their own table: only admin, the class's head teacher
-- and the student themself (read-only) can open it.
create table if not exists public.student_private (
  student_id uuid primary key references public.students(id) on delete cascade,
  birth_date date,
  phone text,
  address text,
  guardian1_name text, guardian1_relation text, guardian1_phone text,
  guardian2_name text, guardian2_relation text, guardian2_phone text,
  previous_school text,
  notes text,
  consent_on date,                                            -- when the parent signed the consent form
  consent_by text,                                            -- who signed it
  updated_at timestamptz not null default now()
);

create table if not exists public.enrollments (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  class_id bigint not null references public.classes(id),
  from_date date not null default current_date,
  to_date date,
  reason text not null default 'admitted'
    check (reason in ('admitted', 'imported', 'promoted', 'moved', 'transferred_in', 'returned')),
  end_reason text
    check (end_reason in ('promoted', 'moved', 'transferred', 'graduated', 'expelled', 'on_leave')),
  created_at timestamptz not null default now(),
  unique (student_id, class_id, from_date)
);
create index if not exists enrollments_student on public.enrollments (student_id);

create table if not exists public.audit_log (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  actor uuid,
  actor_name text,
  table_name text not null,
  row_id text,
  action text not null check (action in ('insert', 'update', 'delete')),
  changed jsonb
);
create index if not exists audit_log_row on public.audit_log (table_name, row_id);

-- ===== 3. HELPER CHECKS (used by the rules below) =====
create or replace function public.is_head_of(cid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.teacher_classes tc join public.profiles p on p.id = tc.profile_id
    where tc.class_id = cid and tc.role = 'head' and tc.profile_id = (select auth.uid())
      and p.role in ('teacher', 'admin'));
$$;
create or replace function public.teaches(cid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.teacher_classes tc join public.profiles p on p.id = tc.profile_id
    where tc.class_id = cid and tc.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin'));
$$;
create or replace function public.student_class(sid uuid)
returns bigint language sql stable security definer set search_path = '' as $$
  select current_class_id from public.students where id = sid;
$$;
create or replace function public.is_own_student(sid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_member() and exists (select 1 from public.students
    where id = sid and profile_id = (select auth.uid()));
$$;
-- The student record linked to the logged-in user (null for staff / unlinked)
create or replace function public.my_student_id()
returns uuid language sql stable security definer set search_path = '' as $$
  select s.id from public.students s where s.profile_id = (select auth.uid()) and public.is_member();
$$;

-- ===== 4. AUTOMATIC FIELDS AND GUARDS =====
create or replace function public.students_before()
returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_op = 'INSERT' then
    if coalesce(new.student_code, '') = '' then
      new.student_code := 'KQM-' || coalesce(new.admission_year, extract(year from now())::int)
        || '-' || lpad(nextval('public.student_code_seq')::text, 4, '0');
    end if;
  else
    if new.student_code is distinct from old.student_code then
      raise exception 'The student ID cannot be changed';
    end if;
    -- Head teachers may fix the name and photo; everything else is admin-only.
    -- (Not checked for the database owner, i.e. the Supabase SQL Editor and the admin functions below.)
    if current_user in ('authenticated', 'anon') and not public.is_admin() and (
         new.current_class_id is distinct from old.current_class_id or new.status is distinct from old.status
      or new.profile_id is distinct from old.profile_id or new.import_key is distinct from old.import_key
      or new.admission_year is distinct from old.admission_year or new.admitted_on is distinct from old.admitted_on
      or new.left_on is distinct from old.left_on or new.left_reason is distinct from old.left_reason) then
      raise exception 'Only the administrator can change class, status, account link or admission details';
    end if;
    new.updated_at := now();
  end if;
  return new;
end;
$$;
drop trigger if exists students_before on public.students;
create trigger students_before before insert or update on public.students
  for each row execute function public.students_before();

create or replace function public.touch_updated_at()
returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at := now(); return new; end;
$$;
drop trigger if exists student_private_touch on public.student_private;
create trigger student_private_touch before update on public.student_private
  for each row execute function public.touch_updated_at();

-- Audit log: who changed which official record, and what changed (old -> new)
create or replace function public.audit_row()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  o jsonb := case when tg_op <> 'INSERT' then to_jsonb(old) end;
  n jsonb := case when tg_op <> 'DELETE' then to_jsonb(new) end;
  diff jsonb;
  k text;
  rid text;
begin
  if tg_op = 'UPDATE' then
    diff := '{}'::jsonb;
    for k in select jsonb_object_keys(n) loop
      if k not in ('updated_at', 'search_key') and (o -> k) is distinct from (n -> k) then
        diff := diff || jsonb_build_object(k, jsonb_build_array(o -> k, n -> k));
      end if;
    end loop;
    if diff = '{}'::jsonb then return new; end if;
  else
    diff := coalesce(n, o);
  end if;
  rid := coalesce(n, o) ->> coalesce(tg_argv[0], 'id');
  insert into public.audit_log (actor, actor_name, table_name, row_id, action, changed)
  values ((select auth.uid()),
          coalesce((select full_name from public.profiles where id = (select auth.uid())),
                   case when (select auth.uid()) is null then 'SQL Editor' end),
          tg_table_name, rid, lower(tg_op), diff);
  return coalesce(new, old);
end;
$$;

do $$
declare r record;
begin
  for r in select * from (values
      ('students', 'id'), ('student_private', 'student_id'), ('enrollments', 'id'),
      ('classes', 'id'), ('academic_years', 'id'), ('teacher_classes', 'class_id')) v(t, k)
  loop
    execute format('drop trigger if exists audit on public.%I', r.t);
    execute format('create trigger audit after insert or update or delete on public.%I
      for each row execute function public.audit_row(%L)', r.t, r.k);
  end loop;
end $$;
-- Profiles: log only approvals / role and class changes (not photos or bios)
drop trigger if exists audit on public.profiles;
create trigger audit after update on public.profiles for each row
  when (old.role is distinct from new.role or old.class_name is distinct from new.class_name)
  execute function public.audit_row('id');

-- ===== 5. ROW LEVEL SECURITY =====
alter table public.academic_years  enable row level security;
alter table public.classes         enable row level security;
alter table public.teacher_classes enable row level security;
alter table public.students        enable row level security;
alter table public.student_private enable row level security;
alter table public.enrollments     enable row level security;
alter table public.audit_log       enable row level security;

revoke all on public.academic_years, public.classes, public.teacher_classes, public.students,
  public.student_private, public.enrollments, public.audit_log from anon;
grant select, insert, update, delete on public.academic_years, public.classes, public.teacher_classes,
  public.students, public.student_private, public.enrollments to authenticated;
revoke insert, update, delete on public.audit_log from authenticated;
grant select on public.audit_log to authenticated;
revoke all on sequence public.student_code_seq from anon, authenticated;

-- Years, classes, class teachers: every approved member reads; admin edits
drop policy if exists "members read years" on public.academic_years;
create policy "members read years" on public.academic_years for select to authenticated using (public.is_member());
drop policy if exists "admin manages years" on public.academic_years;
create policy "admin manages years" on public.academic_years for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

drop policy if exists "members read classes" on public.classes;
create policy "members read classes" on public.classes for select to authenticated using (public.is_member());
drop policy if exists "admin manages classes" on public.classes;
create policy "admin manages classes" on public.classes for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

drop policy if exists "members read class teachers" on public.teacher_classes;
create policy "members read class teachers" on public.teacher_classes for select to authenticated using (public.is_member());
drop policy if exists "admin manages class teachers" on public.teacher_classes;
create policy "admin manages class teachers" on public.teacher_classes for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

-- Students (basic card): staff read all (to pick participants), a student reads only their own
drop policy if exists "staff or own student reads" on public.students;
create policy "staff or own student reads" on public.students for select to authenticated
  using (public.is_staff() or (profile_id = (select auth.uid()) and public.is_member()));
drop policy if exists "admin adds students" on public.students;
create policy "admin adds students" on public.students for insert to authenticated with check (public.is_admin());
drop policy if exists "admin or head teacher edits student" on public.students;
create policy "admin or head teacher edits student" on public.students for update to authenticated
  using (public.is_admin() or public.is_head_of(current_class_id))
  with check (public.is_admin() or public.is_head_of(current_class_id));
drop policy if exists "admin deletes student" on public.students;
create policy "admin deletes student" on public.students for delete to authenticated using (public.is_admin());

-- Private details: admin, head teacher of the student's class, the student (read-only)
drop policy if exists "private details readers" on public.student_private;
create policy "private details readers" on public.student_private for select to authenticated
  using (public.is_admin() or public.is_head_of(public.student_class(student_id)) or public.is_own_student(student_id));
drop policy if exists "private details add" on public.student_private;
create policy "private details add" on public.student_private for insert to authenticated
  with check (public.is_admin() or public.is_head_of(public.student_class(student_id)));
drop policy if exists "private details edit" on public.student_private;
create policy "private details edit" on public.student_private for update to authenticated
  using (public.is_admin() or public.is_head_of(public.student_class(student_id)))
  with check (public.is_admin() or public.is_head_of(public.student_class(student_id)));
drop policy if exists "private details delete" on public.student_private;
create policy "private details delete" on public.student_private for delete to authenticated using (public.is_admin());

-- Class history: staff and the student read; changes only through the admin functions below
drop policy if exists "staff or own student reads history" on public.enrollments;
create policy "staff or own student reads history" on public.enrollments for select to authenticated
  using (public.is_staff() or public.is_own_student(student_id));
drop policy if exists "admin manages history" on public.enrollments;
create policy "admin manages history" on public.enrollments for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

drop policy if exists "admin reads audit log" on public.audit_log;
create policy "admin reads audit log" on public.audit_log for select to authenticated using (public.is_admin());

-- ===== 6. TIGHTER RULES FOR EXISTING TABLES (decision D6) =====
-- Before: every teacher could read every profile, including phone numbers.
-- Now: you read your own profile; the admin reads all. Teachers get names via people() (no phone).
drop policy if exists "own profile or staff" on public.profiles;
drop policy if exists "own profile or admin" on public.profiles;
create policy "own profile or admin" on public.profiles for select to authenticated
  using (id = (select auth.uid()) or public.is_admin());

drop view if exists public.people;    -- an earlier draft was a view; a function is the safer form
create or replace function public.people()
returns table (id uuid, full_name text, class_name text, role text, requested_role text, avatar_path text,
               bio text, muted_until timestamptz, sat_score int, ielts_score numeric, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select p.id, p.full_name, p.class_name, p.role, p.requested_role, p.avatar_path, p.bio, p.muted_until,
         p.sat_score, p.ielts_score, p.created_at
  from public.profiles p
  where public.is_staff() or p.id = (select auth.uid());
$$;
revoke execute on function public.people() from public, anon;
grant execute on function public.people() to authenticated;

-- Before: every teacher could create/edit/delete any student's university applications.
-- Now: the admin (counselor) manages them; a student still reads their own.
drop policy if exists "staff manage applications" on public.applications;
drop policy if exists "admin manages applications" on public.applications;
create policy "admin manages applications" on public.applications for all to authenticated
  using (public.is_admin()) with check (public.is_admin());
drop policy if exists "own applications or staff" on public.applications;
drop policy if exists "own applications or admin" on public.applications;
create policy "own applications or admin" on public.applications for select to authenticated
  using (student_id = (select auth.uid()) or public.is_admin());

-- ===== 7. ADMIN ACTIONS (each one checks the caller is admin) =====
create or replace function public.require_admin()
returns void language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Only the administrator can do this'; end if;
end;
$$;

-- Move students to another class (bulk). Keeps the old class in the history.
create or replace function public.move_students(p_ids uuid[], p_class bigint,
  p_reason text default 'moved', p_date date default current_date)
returns int language plpgsql security definer set search_path = '' as $$
declare n int := 0; sid uuid;
begin
  perform public.require_admin();
  if not exists (select 1 from public.classes where id = p_class) then raise exception 'Class not found'; end if;
  foreach sid in array p_ids loop
    if exists (select 1 from public.students where id = sid and current_class_id is not distinct from p_class
               and status = 'studying') then continue; end if;
    update public.enrollments set to_date = p_date, end_reason = case when p_reason = 'promoted' then 'promoted' else 'moved' end
      where student_id = sid and to_date is null;
    insert into public.enrollments (student_id, class_id, from_date, reason)
      values (sid, p_class, p_date, case when p_reason in ('promoted', 'returned', 'transferred_in') then p_reason else 'moved' end)
      on conflict (student_id, class_id, from_date) do update set to_date = null;
    update public.students set current_class_id = p_class, status = 'studying', left_on = null, left_reason = null
      where id = sid;
    n := n + 1;
  end loop;
  return n;
end;
$$;

-- Change status (bulk): graduated / transferred / expelled close the class history; on_leave keeps it open
create or replace function public.set_students_status(p_ids uuid[], p_status text,
  p_date date default current_date, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  perform public.require_admin();
  if p_status not in ('studying', 'transferred', 'graduated', 'expelled', 'on_leave') then
    raise exception 'Unknown status %', p_status;
  end if;
  if p_status in ('transferred', 'graduated', 'expelled') then
    update public.enrollments set to_date = p_date, end_reason = p_status
      where student_id = any(p_ids) and to_date is null;
  end if;
  update public.students set status = p_status,
      left_on = case when p_status in ('transferred', 'graduated', 'expelled') then p_date end,
      left_reason = case when p_status in ('transferred', 'graduated', 'expelled', 'on_leave') then p_note end
    where id = any(p_ids) and status is distinct from p_status;
  get diagnostics n = row_count;
  return n;
end;
$$;

-- New academic year. p_apply = false only shows what would happen.
-- Every class moves up one grade (5-A -> 6-A …), 11th graders become "graduated",
-- new empty 5th-grade classes are created with the same letters. Nothing is deleted.
create or replace function public.new_academic_year(p_year text, p_starts date, p_ends date, p_apply boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  cur public.academic_years;
  c record;
  new_cid bigint;
  plan jsonb := '[]'::jsonb;
  grads int := 0;
  moved int := 0;
  ids uuid[];
begin
  perform public.require_admin();
  select * into cur from public.academic_years where is_current;
  if not found then raise exception 'There is no current academic year'; end if;
  if p_year !~ '^\d{4}/\d{4}$' or left(p_year, 4)::int <> left(cur.id, 4)::int + 1 then
    raise exception 'The new year must be the one after % (e.g. %)', cur.id,
      (left(cur.id, 4)::int + 1) || '/' || (left(cur.id, 4)::int + 2);
  end if;
  if exists (select 1 from public.academic_years where id = p_year) then
    raise exception 'Academic year % already exists', p_year;
  end if;
  if p_starts is null or p_ends is null or p_ends <= p_starts then raise exception 'Check the start and end dates'; end if;

  if p_apply then
    insert into public.academic_years (id, starts_on, ends_on) values (p_year, p_starts, p_ends);
  end if;

  for c in select cl.*, (select count(*) from public.students s
                         where s.current_class_id = cl.id and s.status in ('studying', 'on_leave')) as n
           from public.classes cl where cl.year_id = cur.id order by cl.grade, cl.letter loop
    if c.grade >= 11 then
      grads := grads + c.n;
      plan := plan || jsonb_build_object('from', c.name, 'to', null, 'students', c.n);
      if p_apply then
        select array_agg(id) into ids from public.students where current_class_id = c.id and status in ('studying', 'on_leave');
        if ids is not null then
          update public.enrollments set to_date = cur.ends_on, end_reason = 'graduated'
            where student_id = any(ids) and to_date is null;
          update public.students set status = 'graduated', left_on = cur.ends_on, left_reason = null where id = any(ids);
        end if;
      end if;
    else
      plan := plan || jsonb_build_object('from', c.name, 'to', (c.grade + 1) || '-' || c.letter, 'students', c.n);
      if p_apply then
        insert into public.classes (year_id, name, grade, letter)
          values (p_year, (c.grade + 1) || '-' || c.letter, c.grade + 1, c.letter)
          on conflict (year_id, name) do update set grade = excluded.grade
          returning id into new_cid;
        update public.enrollments e set to_date = p_starts - 1, end_reason = 'promoted'
          from public.students s
          where s.id = e.student_id and s.current_class_id = c.id and s.status in ('studying', 'on_leave') and e.to_date is null;
        insert into public.enrollments (student_id, class_id, from_date, reason)
          select s.id, new_cid, p_starts, 'promoted' from public.students s
          where s.current_class_id = c.id and s.status in ('studying', 'on_leave')
          on conflict do nothing;
        update public.students set current_class_id = new_cid
          where current_class_id = c.id and status in ('studying', 'on_leave');
        get diagnostics moved = row_count;
      end if;
    end if;
  end loop;

  -- New, empty 5th-grade classes with the same letters as this year's 5th grade
  for c in select letter from public.classes where year_id = cur.id and grade = 5 order by letter loop
    plan := plan || jsonb_build_object('from', null, 'to', '5-' || c.letter, 'students', 0);
    if p_apply then
      insert into public.classes (year_id, name, grade, letter) values (p_year, '5-' || c.letter, 5, c.letter)
        on conflict (year_id, name) do nothing;
    end if;
  end loop;

  if p_apply then
    -- Class teachers do not carry over automatically; the admin assigns them for the new year.
    update public.academic_years set is_current = false where id = cur.id;
    update public.academic_years set is_current = true where id = p_year;
  end if;
  return jsonb_build_object('from_year', cur.id, 'to_year', p_year, 'applied', p_apply,
    'classes', plan, 'graduates', grads);
end;
$$;

-- Admit new students from a CSV/Excel file (rows already parsed in the browser).
-- Each row: {full_name, class_name, admission_year, admitted_on, birth_date, phone, address,
--            guardian1_name, guardian1_relation, guardian1_phone, previous_school}
-- A row is skipped if a student with the same name is already studying in that class.
create or replace function public.admit_students(p_rows jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  r jsonb; cid bigint; sid uuid; code text; nm text; i int := 0;
  added jsonb := '[]'::jsonb; skipped jsonb := '[]'::jsonb; errors jsonb := '[]'::jsonb;
  yr text := (select id from public.academic_years where is_current);
begin
  perform public.require_admin();
  if yr is null then raise exception 'There is no current academic year'; end if;
  for r in select * from jsonb_array_elements(p_rows) loop
    i := i + 1;
    nm := regexp_replace(trim(coalesce(r ->> 'full_name', '')), '\s+', ' ', 'g');
    select id into cid from public.classes where year_id = yr and upper(name) = upper(trim(coalesce(r ->> 'class_name', '')));
    if char_length(nm) < 3 then errors := errors || jsonb_build_object('row', i, 'error', 'name'); continue; end if;
    if cid is null then errors := errors || jsonb_build_object('row', i, 'name', nm, 'error', 'class'); continue; end if;
    if exists (select 1 from public.students where current_class_id = cid and status = 'studying'
               and search_key = public.norm_name(nm)) then
      skipped := skipped || jsonb_build_object('row', i, 'name', nm); continue;
    end if;
    begin
      insert into public.students (full_name, admission_year, admitted_on, current_class_id)
        values (nm, coalesce(nullif(r ->> 'admission_year', '')::int, extract(year from now())::int),
                coalesce(nullif(r ->> 'admitted_on', '')::date, current_date), cid)
        returning id, student_code into sid, code;
      insert into public.enrollments (student_id, class_id, from_date, reason)
        values (sid, cid, coalesce(nullif(r ->> 'admitted_on', '')::date, current_date), 'admitted');
      if coalesce(r ->> 'birth_date', r ->> 'phone', r ->> 'address', r ->> 'guardian1_name',
                  r ->> 'guardian1_phone', r ->> 'previous_school', '') <> '' then
        insert into public.student_private (student_id, birth_date, phone, address, guardian1_name,
            guardian1_relation, guardian1_phone, previous_school)
          values (sid, nullif(r ->> 'birth_date', '')::date, nullif(r ->> 'phone', ''), nullif(r ->> 'address', ''),
            nullif(r ->> 'guardian1_name', ''), nullif(r ->> 'guardian1_relation', ''),
            nullif(r ->> 'guardian1_phone', ''), nullif(r ->> 'previous_school', ''));
      end if;
      added := added || jsonb_build_object('row', i, 'name', nm, 'code', code);
    exception when others then
      errors := errors || jsonb_build_object('row', i, 'name', nm, 'error', sqlerrm);
    end;
  end loop;
  return jsonb_build_object('added', added, 'skipped', skipped, 'errors', errors);
end;
$$;

-- Link a portal account to a student record (admin), e.g. after approving a student's sign-up
create or replace function public.link_student_account(p_student uuid, p_profile uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.require_admin();
  if p_profile is not null and not exists (select 1 from public.profiles where id = p_profile and role = 'student') then
    raise exception 'That account is not an approved student';
  end if;
  update public.students set profile_id = null where profile_id = p_profile and id <> p_student;
  update public.students set profile_id = p_profile where id = p_student;
end;
$$;

-- Set (or clear, with null) the head teacher of a class
create or replace function public.set_class_head(p_class bigint, p_teacher uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.require_admin();
  delete from public.teacher_classes where class_id = p_class and role = 'head';
  if p_teacher is not null then
    if not exists (select 1 from public.profiles where id = p_teacher and role in ('teacher', 'admin')) then
      raise exception 'That account is not a teacher';
    end if;
    insert into public.teacher_classes (profile_id, class_id, role) values (p_teacher, p_class, 'head');
  end if;
end;
$$;

revoke execute on function public.move_students(uuid[], bigint, text, date), public.set_students_status(uuid[], text, date, text),
  public.new_academic_year(text, date, date, boolean), public.admit_students(jsonb),
  public.link_student_account(uuid, uuid), public.set_class_head(bigint, uuid), public.require_admin(),
  public.is_head_of(bigint), public.teaches(bigint), public.student_class(uuid), public.is_own_student(uuid),
  public.my_student_id() from public, anon;
grant execute on function public.move_students(uuid[], bigint, text, date), public.set_students_status(uuid[], text, date, text),
  public.new_academic_year(text, date, date, boolean), public.admit_students(jsonb),
  public.link_student_account(uuid, uuid), public.set_class_head(bigint, uuid), public.require_admin(),
  public.is_head_of(bigint), public.teaches(bigint), public.student_class(uuid), public.is_own_student(uuid),
  public.my_student_id() to authenticated;
revoke execute on function public.audit_row() from public, anon, authenticated;
