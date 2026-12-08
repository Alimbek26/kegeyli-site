-- 48: psychologist section, admins see everything (owner's decision, Dec 2026). Safe to run twice. Needs 43.
-- Changes from 43:
--   * an ADMIN account can now be named psychologist (before: teacher accounts only);
--   * every admin can READ the whole section: bookings, questions, private notes, survey answers;
--   * writing stays with the psychologist (only the psychologist adds times, answers questions, writes notes, makes surveys);
--   * anonymous questions stay anonymous for everyone: who asked is kept only to deliver the answer and is never shown.

-- the psychologist: a teacher OR admin account in psy_staff
create or replace function public.psy_is_psy()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.psy_staff s join public.profiles p on p.id = s.profile_id
    where s.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin'));
$$;
-- who may read the section: the psychologist and every admin
create or replace function public.psy_can_see()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.psy_is_psy() or public.is_admin();
$$;
revoke all on function public.psy_can_see() from public, anon;
grant execute on function public.psy_can_see() to authenticated;

drop policy if exists "psy staff: admin adds" on public.psy_staff;
create policy "psy staff: admin adds" on public.psy_staff for insert to authenticated
  with check (public.is_admin() and exists (select 1 from public.profiles p where p.id = profile_id and p.role in ('teacher', 'admin')));

drop policy if exists "psy slots: psychologist" on public.psy_slots;
create policy "psy slots: psychologist" on public.psy_slots for select to authenticated using (public.psy_can_see());
drop policy if exists "psy questions: psychologist" on public.psy_questions;
create policy "psy questions: psychologist" on public.psy_questions for select to authenticated using (public.psy_can_see());
drop policy if exists "psy answers: psychologist" on public.psy_answers;
create policy "psy answers: psychologist" on public.psy_answers for select to authenticated using (public.psy_can_see());

-- notes: the writer and the admins read; only the writer (a psychologist) writes
drop policy if exists "psy notes: only the writer" on public.psy_notes;
drop policy if exists "psy notes: writer and admins read" on public.psy_notes;
create policy "psy notes: writer and admins read" on public.psy_notes for select to authenticated
  using (public.is_admin() or (public.psy_is_psy() and psy_id = (select auth.uid())));
drop policy if exists "psy notes: writer adds" on public.psy_notes;
create policy "psy notes: writer adds" on public.psy_notes for insert to authenticated
  with check (public.psy_is_psy() and psy_id = (select auth.uid()));
drop policy if exists "psy notes: writer edits" on public.psy_notes;
create policy "psy notes: writer edits" on public.psy_notes for update to authenticated
  using (public.psy_is_psy() and psy_id = (select auth.uid())) with check (public.psy_is_psy() and psy_id = (select auth.uid()));
drop policy if exists "psy notes: writer deletes" on public.psy_notes;
create policy "psy notes: writer deletes" on public.psy_notes for delete to authenticated
  using (public.psy_is_psy() and psy_id = (select auth.uid()));

-- surveys: admins read; only the psychologist makes and changes them
drop policy if exists "psy surveys: psychologist" on public.psy_surveys;
drop policy if exists "psy surveys: read" on public.psy_surveys;
create policy "psy surveys: read" on public.psy_surveys for select to authenticated using (public.psy_can_see());
drop policy if exists "psy surveys: psychologist adds" on public.psy_surveys;
create policy "psy surveys: psychologist adds" on public.psy_surveys for insert to authenticated with check (public.psy_is_psy());
drop policy if exists "psy surveys: psychologist edits" on public.psy_surveys;
create policy "psy surveys: psychologist edits" on public.psy_surveys for update to authenticated
  using (public.psy_is_psy()) with check (public.psy_is_psy());
drop policy if exists "psy surveys: psychologist deletes" on public.psy_surveys;
create policy "psy surveys: psychologist deletes" on public.psy_surveys for delete to authenticated using (public.psy_is_psy());
