-- 77. cert_count() — how many student certificates the portal holds (Dec 2026).
-- The public website reads this when it is built (nightly and on every push) and shows the total
-- on the home page, About, Achievements and Director pages instead of a number typed by hand.
-- Only counts leave the database: no names, numbers or results. Safe to run twice.

create or replace function public.cert_count()
returns json
language sql
stable
security definer
set search_path = public
as $$
  select json_build_object(
    'total',         count(*),
    'national',      count(*) filter (where scope = 'national'),
    'international', count(*) filter (where scope = 'international')
  )
  from public.student_exam_certificates;
$$;

revoke execute on function public.cert_count() from public;
grant execute on function public.cert_count() to anon, authenticated;
