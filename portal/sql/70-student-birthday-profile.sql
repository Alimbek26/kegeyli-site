-- 70: one student's birthday for their public profile page on the website (Dec 2026; parents agreed).
-- Gives only day, month and days until the next birthday (Tashkent time). Never the year of birth or age.
-- Only current students (status 'studying'). Matched by class name + full name, as on the website's class lists.
-- Safe to run twice.

create or replace function public.student_birthday_public(p_class text, p_name text)
returns table (m int, d int, days_left int)
language sql
stable
security definer
set search_path = public
as $$
  with t as (select (now() at time zone 'Asia/Tashkent')::date as today),
  b as (
    select p.birth_date, t.today,
           (p.birth_date + make_interval(years => extract(year from t.today)::int - extract(year from p.birth_date)::int))::date as this_year
    from public.students s
    join public.classes c on c.id = s.current_class_id
    join public.student_private p on p.student_id = s.id
    cross join t
    where s.status = 'studying' and p.birth_date is not null and c.name = p_class and s.full_name = p_name
    limit 1
  )
  select extract(month from birth_date)::int, extract(day from birth_date)::int,
         ((case when this_year < today
                then (birth_date + make_interval(years => extract(year from today)::int + 1 - extract(year from birth_date)::int))::date
                else this_year end) - today)::int
  from b
$$;

revoke all on function public.student_birthday_public(text, text) from public;
grant execute on function public.student_birthday_public(text, text) to anon, authenticated;
