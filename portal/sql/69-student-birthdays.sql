-- 69: students' birthdays on the public website (Dec 2026; parents agreed).
-- The website (home page, classes/ and class pages) reads upcoming birthdays of current students through ONE function.
-- It gives only: full name, class, day and month, and days left. Never the year of birth, age, or any other private field.
-- Only students with status 'studying' and a birth date in student_private. Window: today .. today + p_days (max 31),
-- counted in Tashkent time. 29 February birthdays are shown on 28 February in other years.
-- Safe to run twice.

create or replace function public.student_birthdays_public(p_days int default 31)
returns table (full_name text, class_name text, m int, d int, days_left int)
language sql
stable
security definer
set search_path = public
as $$
  with t as (select (now() at time zone 'Asia/Tashkent')::date as today,
                    greatest(0, least(coalesce(p_days, 31), 31)) as span),
  b as (
    select s.full_name, c.name as class_name, p.birth_date,
           (p.birth_date + make_interval(years => extract(year from t.today)::int - extract(year from p.birth_date)::int))::date as this_year,
           t.today, t.span
    from public.students s
    join public.classes c on c.id = s.current_class_id
    join public.student_private p on p.student_id = s.id
    cross join t
    where s.status = 'studying' and p.birth_date is not null
  ),
  n as (
    select full_name, class_name, birth_date, today, span,
           case when this_year < today
                then (birth_date + make_interval(years => extract(year from today)::int + 1 - extract(year from birth_date)::int))::date
                else this_year end as next_day
    from b
  )
  select full_name, class_name, extract(month from birth_date)::int, extract(day from birth_date)::int,
         (next_day - today)::int
  from n
  where next_day - today <= span
  order by next_day - today, class_name, full_name
$$;

revoke all on function public.student_birthdays_public(int) from public;
grant execute on function public.student_birthdays_public(int) to anon, authenticated;
