-- 17 · Technical staff ("Tex xızmetkerleri") on the Teachers page (6 Dec 2026).
-- Everyone in Eduerp's staff list (staff_records) who has no website profile (teacher_slug is null) is shown on
-- teachers.html in its own section and has a profile page (worker.html?id=<Eduerp person id>).
-- Members see ONLY the name and position. The full Eduerp record (ID numbers, documents, phone...) stays
-- administrator-only through the table's own rules (staff_records has no member policy).
create or replace function public.tech_staff()
returns table (id bigint, full_name text, positions jsonb)
language sql stable security definer set search_path to ''
as $$
  select s.eduerp_person_id, s.full_name,
         coalesce((select jsonb_agg(jsonb_strip_nulls(jsonb_build_object(
                     'position', p->>'position', 'subject', p->>'subject', 'employment', p->>'employment')))
                   from jsonb_array_elements(coalesce(s.positions, '[]'::jsonb)) p
                   where coalesce(p->>'position', p->>'subject') is not null), '[]'::jsonb)
  from public.staff_records s
  where s.teacher_slug is null and public.is_member()
  order by s.full_name;
$$;
revoke all on function public.tech_staff() from public, anon;
grant execute on function public.tech_staff() to authenticated;
