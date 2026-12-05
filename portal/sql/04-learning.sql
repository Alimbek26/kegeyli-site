-- =====================================================================
-- Kegeyli portal · LEARNING 2: LESSON LIBRARY + HOMEWORK
-- Run after 01, 02 and 03. Safe to run again.
-- Files live in a PRIVATE storage bucket "portal":
--   lessons/<lesson id>/<file>            teachers upload, members read
--   assignments/<assignment id>/<file>    teachers upload, members read
--   submissions/<assignment id>/<student id>/<file>
--                                         the student uploads, only they and the teacher read
-- =====================================================================

-- ===== 1. TABLES =====
create table if not exists public.lessons (
  id bigint generated always as identity primary key,
  title text not null,
  subject text,
  class_name text,                                   -- null = all classes
  body text,
  video_url text,
  files jsonb not null default '[]'::jsonb,          -- [{path, name, size, type}]
  published boolean not null default false,
  created_by uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.assignments (
  id bigint generated always as identity primary key,
  title text not null,
  instructions text,
  subject text,
  class_name text,
  due_at timestamptz,
  max_points int not null default 10 check (max_points between 1 and 1000),
  allow_late boolean not null default true,
  files jsonb not null default '[]'::jsonb,
  published boolean not null default false,
  created_by uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now()
);

create table if not exists public.submissions (
  id bigint generated always as identity primary key,
  assignment_id bigint not null references public.assignments(id) on delete cascade,
  student_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  text_answer text,
  files jsonb not null default '[]'::jsonb,
  submitted_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  points int,
  feedback text,
  graded_at timestamptz,
  graded_by uuid references public.profiles(id) on delete set null,
  unique (assignment_id, student_id)
);
create index if not exists submissions_assignment_idx on public.submissions (assignment_id);

-- ===== 2. HELPERS =====
create or replace function public.can_manage_assignment(aid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_staff() and exists (
    select 1 from public.assignments a
    where a.id = aid and (a.created_by = (select auth.uid()) or public.is_admin()));
$$;

-- Can the logged-in student hand in (or change) work for this assignment right now?
create or replace function public.can_submit(aid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (
    select 1 from public.assignments a
    where a.id = aid and a.published and public.is_member()
      and (a.class_name is null or a.class_name = public.my_class())
      and (a.due_at is null or a.allow_late or now() <= a.due_at));
$$;

-- Turns a storage folder name into a number without failing on bad input
create or replace function public.to_bigint_or_null(t text)
returns bigint language sql immutable as $$
  select case when t ~ '^[0-9]{1,18}$' then t::bigint end;
$$;

-- Students can never grade themselves; teachers' grading is stamped automatically
create or replace function public.guard_submission()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if public.can_manage_assignment(new.assignment_id) then
    if tg_op = 'UPDATE' and (new.points is distinct from old.points or new.feedback is distinct from old.feedback) then
      new.graded_at := case when new.points is null and new.feedback is null then null else now() end;
      new.graded_by := auth.uid();
    end if;
    if tg_op = 'UPDATE' then
      new.text_answer := old.text_answer; new.files := old.files; new.submitted_at := old.submitted_at;
    end if;
  else
    new.student_id := auth.uid();
    new.points := case when tg_op = 'UPDATE' then old.points end;
    new.feedback := case when tg_op = 'UPDATE' then old.feedback end;
    new.graded_at := case when tg_op = 'UPDATE' then old.graded_at end;
    new.graded_by := case when tg_op = 'UPDATE' then old.graded_by end;
    if tg_op = 'UPDATE' then new.assignment_id := old.assignment_id; new.submitted_at := now(); end if;
    if tg_op = 'INSERT' then new.submitted_at := now(); end if;
  end if;
  new.updated_at := now();
  return new;
end;
$$;
drop trigger if exists guard_submission on public.submissions;
create trigger guard_submission before insert or update on public.submissions
  for each row execute function public.guard_submission();

-- ===== 3. TABLE SECURITY =====
alter table public.lessons     enable row level security;
alter table public.assignments enable row level security;
alter table public.submissions enable row level security;
grant select, insert, update, delete on public.lessons, public.assignments, public.submissions to authenticated;

-- Lessons
drop policy if exists "staff read lessons" on public.lessons;
create policy "staff read lessons" on public.lessons for select to authenticated using (public.is_staff());
drop policy if exists "members read lessons" on public.lessons;
create policy "members read lessons" on public.lessons for select to authenticated
  using (public.is_member() and published and (class_name is null or class_name = public.my_class()));
drop policy if exists "staff add lessons" on public.lessons;
create policy "staff add lessons" on public.lessons for insert to authenticated
  with check (public.is_staff() and created_by = (select auth.uid()));
drop policy if exists "owner edits lesson" on public.lessons;
create policy "owner edits lesson" on public.lessons for update to authenticated
  using (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()))
  with check (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()));
drop policy if exists "owner deletes lesson" on public.lessons;
create policy "owner deletes lesson" on public.lessons for delete to authenticated
  using (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()));

-- Assignments
drop policy if exists "staff read assignments" on public.assignments;
create policy "staff read assignments" on public.assignments for select to authenticated using (public.is_staff());
drop policy if exists "members read assignments" on public.assignments;
create policy "members read assignments" on public.assignments for select to authenticated
  using (public.is_member() and published and (class_name is null or class_name = public.my_class()));
drop policy if exists "staff add assignments" on public.assignments;
create policy "staff add assignments" on public.assignments for insert to authenticated
  with check (public.is_staff() and created_by = (select auth.uid()));
drop policy if exists "owner edits assignment" on public.assignments;
create policy "owner edits assignment" on public.assignments for update to authenticated
  using (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()))
  with check (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()));
drop policy if exists "owner deletes assignment" on public.assignments;
create policy "owner deletes assignment" on public.assignments for delete to authenticated
  using (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()));

-- Submissions
drop policy if exists "own or teacher reads submission" on public.submissions;
create policy "own or teacher reads submission" on public.submissions for select to authenticated
  using (student_id = (select auth.uid()) or public.can_manage_assignment(assignment_id));
drop policy if exists "student hands in" on public.submissions;
create policy "student hands in" on public.submissions for insert to authenticated
  with check (student_id = (select auth.uid()) and public.can_submit(assignment_id));
drop policy if exists "student edits ungraded, teacher grades" on public.submissions;
create policy "student edits ungraded, teacher grades" on public.submissions for update to authenticated
  using ((student_id = (select auth.uid()) and graded_at is null and public.can_submit(assignment_id))
         or public.can_manage_assignment(assignment_id))
  with check ((student_id = (select auth.uid()) and public.can_submit(assignment_id))
              or public.can_manage_assignment(assignment_id));
drop policy if exists "student withdraws ungraded or teacher deletes" on public.submissions;
create policy "student withdraws ungraded or teacher deletes" on public.submissions for delete to authenticated
  using ((student_id = (select auth.uid()) and graded_at is null) or public.can_manage_assignment(assignment_id));

-- ===== 4. FILE STORAGE (private bucket, 10 MB per file) =====
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('portal', 'portal', false, 10485760, array[
  'image/jpeg','image/png','image/webp','image/heic','image/gif','application/pdf',
  'application/msword','application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'application/vnd.ms-powerpoint','application/vnd.openxmlformats-officedocument.presentationml.presentation',
  'application/vnd.ms-excel','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  'text/plain','audio/mpeg','audio/mp4','audio/x-m4a'])
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "portal read files" on storage.objects;
create policy "portal read files" on storage.objects for select to authenticated
  using (bucket_id = 'portal' and (
    ((storage.foldername(name))[1] in ('lessons', 'assignments') and public.is_member())
    or ((storage.foldername(name))[1] = 'submissions' and (
         (storage.foldername(name))[3] = (select auth.uid())::text
         or public.can_manage_assignment(public.to_bigint_or_null((storage.foldername(name))[2]))))));

drop policy if exists "portal upload files" on storage.objects;
create policy "portal upload files" on storage.objects for insert to authenticated
  with check (bucket_id = 'portal' and (
    ((storage.foldername(name))[1] in ('lessons', 'assignments') and public.is_staff())
    or ((storage.foldername(name))[1] = 'submissions'
        and (storage.foldername(name))[3] = (select auth.uid())::text
        and public.can_submit(public.to_bigint_or_null((storage.foldername(name))[2])))));

drop policy if exists "portal delete files" on storage.objects;
create policy "portal delete files" on storage.objects for delete to authenticated
  using (bucket_id = 'portal' and (
    ((storage.foldername(name))[1] in ('lessons', 'assignments') and public.is_staff())
    or ((storage.foldername(name))[1] = 'submissions' and (storage.foldername(name))[3] = (select auth.uid())::text)));

revoke execute on function public.can_manage_assignment(bigint), public.can_submit(bigint) from public, anon;
grant execute on function public.can_manage_assignment(bigint), public.can_submit(bigint) to authenticated;
