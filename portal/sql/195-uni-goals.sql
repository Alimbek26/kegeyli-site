-- =====================================================================
-- Kegeyli portal · 195: university goals of a student (page: student-goals.js, tab "Keyingi qádem")
-- Run after 27, 96 and 97. Safe to run again. Replaces nothing, changes no other table.
--
-- uni_goals = up to three universities a student is aiming at, in order, with an own target score when one is wanted.
--   ielts_goal / sat_goal: the student's OWN target; empty = the minimum saved for the university (universities.ielts_min / sat_min).
--   It is a wish, not an application: applications stay in uni_applications.
-- Read: the student, the class teacher, admins (the same people as for applications). Written only through ug_save().
-- =====================================================================
create table if not exists public.uni_goals (
  student_id uuid not null references public.students(id) on delete cascade,
  university_id bigint not null references public.universities(id) on delete cascade,
  place smallint not null check (place between 1 and 3),
  ielts_goal numeric(2,1) check (ielts_goal between 4 and 9 and ielts_goal * 2 = floor(ielts_goal * 2)),
  sat_goal int check (sat_goal between 400 and 1600 and sat_goal % 10 = 0),
  updated_by uuid references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now(),
  primary key (student_id, university_id),
  unique (student_id, place)
);
create index if not exists uni_goals_uni_idx on public.uni_goals (university_id);
create index if not exists uni_goals_by_idx on public.uni_goals (updated_by);
alter table public.uni_goals enable row level security;
revoke all on public.uni_goals from public, anon, authenticated;
grant select on public.uni_goals to authenticated;
drop policy if exists "goals: read" on public.uni_goals;
create policy "goals: read" on public.uni_goals for select to authenticated
  using (public.can_counsel(student_id) or public.is_own_student(student_id));

-- p_list = [{u: university id, ielts: 7 | null, sat: 1450 | null}], at most 3, first = most wanted. Replaces the whole list; [] empties it.
create or replace function public.ug_save(p_student uuid, p_list jsonb)
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if (public.can_counsel(p_student) or public.is_own_student(p_student)) is not true then raise exception 'not allowed' using errcode = '42501'; end if;
  if jsonb_typeof(p_list) is distinct from 'array' or jsonb_array_length(p_list) > 3 then raise exception 'at most 3 universities'; end if;
  perform 1 from public.students where id = p_student for update;   -- two people saving at once: one after the other
  if not found then raise exception 'not found'; end if;
  delete from public.uni_goals where student_id = p_student;
  insert into public.uni_goals (student_id, university_id, place, ielts_goal, sat_goal, updated_by)
    select p_student, (x ->> 'u')::bigint, i, (x ->> 'ielts')::numeric, (x ->> 'sat')::int, (select auth.uid())
    from jsonb_array_elements(p_list) with ordinality a(x, i);
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.ug_save(uuid, jsonb) from public, anon;
grant execute on function public.ug_save(uuid, jsonb) to authenticated;
