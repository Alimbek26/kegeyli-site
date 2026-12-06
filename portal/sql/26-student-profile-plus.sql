-- 26: more about each student: goals & career, interests & activities, photo & contacts (student_profile_extra),
-- and dated staff notes (student_notes). Safe to run twice.
-- Who: profile extras  — read: admin, the class's head teacher, the student (read-only) · edit: admin, head teacher
--      notes           — read: admin, head teacher, the note's author · write: admin, head teacher · never the student
create table if not exists public.student_profile_extra (
  student_id uuid primary key references public.students(id) on delete cascade,
  photo_path text check (photo_path is null or photo_path ~ '^r2:[0-9a-f-]{36}$'),
  goal_countries text[] not null default '{}' check (cardinality(goal_countries) <= 10),
  goal_universities text check (char_length(goal_universities) <= 600),
  goal_major text check (char_length(goal_major) <= 300),
  goal_career text check (char_length(goal_career) <= 300),
  exam_plans text check (char_length(exam_plans) <= 600),
  olympiad_subjects text[] not null default '{}' check (cardinality(olympiad_subjects) <= 12),
  clubs text check (char_length(clubs) <= 600),
  sports text check (char_length(sports) <= 300),
  hobbies text check (char_length(hobbies) <= 600),
  languages text check (char_length(languages) <= 300),
  volunteering text check (char_length(volunteering) <= 600),
  student_telegram text check (char_length(student_telegram) <= 64),
  student_email text check (student_email is null or student_email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  parent_telegram text check (char_length(parent_telegram) <= 64),
  updated_at timestamptz not null default now(),
  updated_by uuid default auth.uid() references public.profiles(id) on delete set null
);
alter table public.student_profile_extra enable row level security;

create or replace function public.student_extra_touch()
returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at := now(); new.updated_by := (select auth.uid()); return new; end $$;
drop trigger if exists student_extra_touch on public.student_profile_extra;
create trigger student_extra_touch before insert or update on public.student_profile_extra
  for each row execute function public.student_extra_touch();
drop trigger if exists audit on public.student_profile_extra;
create trigger audit after insert or update or delete on public.student_profile_extra
  for each row execute function public.audit_row('student_id');

drop policy if exists "extra: read" on public.student_profile_extra;
create policy "extra: read" on public.student_profile_extra for select to authenticated
  using (public.is_admin() or public.is_head_of(public.student_class(student_id)) or public.is_own_student(student_id));
drop policy if exists "extra: add" on public.student_profile_extra;
create policy "extra: add" on public.student_profile_extra for insert to authenticated
  with check (public.is_admin() or public.is_head_of(public.student_class(student_id)));
drop policy if exists "extra: edit" on public.student_profile_extra;
create policy "extra: edit" on public.student_profile_extra for update to authenticated
  using (public.is_admin() or public.is_head_of(public.student_class(student_id)))
  with check (public.is_admin() or public.is_head_of(public.student_class(student_id)));
drop policy if exists "extra: delete" on public.student_profile_extra;
create policy "extra: delete" on public.student_profile_extra for delete to authenticated using (public.is_admin());
grant select, insert, update, delete on public.student_profile_extra to authenticated;

create table if not exists public.student_notes (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  author_id uuid not null default auth.uid() references public.profiles(id),
  kind text not null default 'note' check (kind in ('meeting', 'advice', 'concern', 'achievement', 'note')),
  body text not null check (char_length(trim(body)) between 2 and 3000),
  created_at timestamptz not null default now(),
  updated_at timestamptz
);
create index if not exists student_notes_student on public.student_notes (student_id, created_at desc);
alter table public.student_notes enable row level security;
drop policy if exists "notes: read" on public.student_notes;
create policy "notes: read" on public.student_notes for select to authenticated
  using (public.is_admin() or public.is_head_of(public.student_class(student_id)) or (author_id = (select auth.uid()) and public.is_staff()));
drop policy if exists "notes: add" on public.student_notes;
create policy "notes: add" on public.student_notes for insert to authenticated
  with check (author_id = (select auth.uid()) and (public.is_admin() or public.is_head_of(public.student_class(student_id))));
drop policy if exists "notes: edit own" on public.student_notes;
create policy "notes: edit own" on public.student_notes for update to authenticated
  using (author_id = (select auth.uid()) and public.is_staff()) with check (author_id = (select auth.uid()));
drop policy if exists "notes: delete own or admin" on public.student_notes;
create policy "notes: delete own or admin" on public.student_notes for delete to authenticated
  using ((author_id = (select auth.uid()) and public.is_staff()) or public.is_admin());
grant select, insert, update, delete on public.student_notes to authenticated;
-- a note cannot be moved to another student or another author
create or replace function public.student_notes_guard()
returns trigger language plpgsql set search_path = '' as $$
begin
  if new.student_id <> old.student_id or new.author_id <> old.author_id or new.created_at <> old.created_at then
    raise exception 'A note stays with its student and author';
  end if;
  new.updated_at := now(); return new;
end $$;
drop trigger if exists student_notes_guard on public.student_notes;
create trigger student_notes_guard before update on public.student_notes for each row execute function public.student_notes_guard();
