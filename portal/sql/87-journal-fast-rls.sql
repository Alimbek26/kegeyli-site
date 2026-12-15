-- 87: PIIMA journal — faster read rules for grades and lessons (16 Dec 2026). Safe to run twice. Run after 86.
-- Problem: opening one journal timed out (8 s). The old rule on pj_marks called pj_can_journal() for EVERY grade row
-- (65,000+), and each call looked up the journal, the class and the teacher again.
-- Fix: work out once per request which journals / lessons the person may read (pj_my_journal_ids, pj_my_lesson_ids)
-- and compare against that list. Who sees what is unchanged: student own grades (pj_my_piima_ids) + lessons of their class,
-- class teacher their class (pj_can_class), subject teacher own journals (pj_my_slugs), admin everything.
-- Applied in Supabase as migration pj_fast_read_policies; checked with an admin, a teacher and a student account:
-- same rows as before, one journal's grades in under 0.5 s.

create or replace function public.pj_my_journal_ids() returns setof bigint
language sql stable security definer set search_path = '' as $$
  select j.id from public.pj_journals j
   where (select public.is_admin())
      or j.class_id in (select c.id from public.classes c where public.pj_can_class(c.id))
      or j.teacher_slug in (select public.pj_my_slugs())
$$;

create or replace function public.pj_my_lesson_ids() returns setof bigint
language sql stable security definer set search_path = '' as $$
  select l.id from public.pj_lessons l where l.journal_id in (select public.pj_my_journal_ids())
$$;

revoke all on function public.pj_my_journal_ids() from public, anon;
revoke all on function public.pj_my_lesson_ids() from public, anon;
grant execute on function public.pj_my_journal_ids() to authenticated;
grant execute on function public.pj_my_lesson_ids() to authenticated;

alter policy pj_marks_read on public.pj_marks using (
  piima_student_id in (select public.pj_my_piima_ids())
  or lesson_id in (select public.pj_my_lesson_ids()));

alter policy pj_lessons_read on public.pj_lessons using (
  journal_id in (select public.pj_my_journal_ids())
  or exists (select 1 from public.pj_journals j
              where j.id = pj_lessons.journal_id and j.class_id = public.pj_my_class()));
