-- 91: Journal → "Overview" tab for admins (portal/journal-overview.js). One call, totals only, computed here so the
-- browser never downloads the 65,000 marks. Safe to run twice. Needs 86.
--   cells  — class × subject: average on the 10-point scale (grade × 10 / lesson max), number of grades
--   weeks  — teacher × week (last 8 weeks, Monday-based): lessons, lessons with a topic, graded-type lessons (code 1/2 of
--            assessed journals) and how many of those have at least one grade
--   spread — teacher: grades in the four bands (<5, 5–7, 7–8.5, ≥8.5 on the 10-point scale), average, count
-- p_term: 1–4 = that term only (weeks ignore it), 0/null = whole year.
create or replace function public.pj_overview(p_term int default 0) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  t int := coalesce(p_term, 0);
  today date := (now() at time zone 'Asia/Tashkent')::date;
  w0 date := date_trunc('week', (now() at time zone 'Asia/Tashkent')::date)::date - 7 * 7;
  cells jsonb; weeks jsonb; spread jsonb;
begin
  if not public.is_admin() then raise exception 'admin_only'; end if;

  with g as (
    select j.class_name cls, j.subject, j.teacher_slug, j.teacher_name,
           replace(m.grade, ',', '.')::numeric * 10 / greatest(coalesce(l.max_score, 10), 1) v
      from public.pj_marks m
      join public.pj_lessons l on l.id = m.lesson_id
      join public.pj_journals j on j.id = l.journal_id
     where j.assessed and not m.absent and m.grade ~ '^[0-9]+([.,][0-9]+)?$' and (t = 0 or l.term = t)
  )
  select (select coalesce(jsonb_agg(jsonb_build_object('cls', cls, 'subject', subject, 'avg', round(a, 2), 'n', n)), '[]')
            from (select cls, subject, avg(v) a, count(*) n from g group by 1, 2) x),
         (select coalesce(jsonb_agg(jsonb_build_object('slug', s, 'name', nm, 'b', jsonb_build_array(b1, b2, b3, b4),
                                                      'avg', round(a, 2), 'n', n) order by nm), '[]')
            from (select coalesce(teacher_slug, teacher_name) s, min(teacher_name) nm,
                         count(*) filter (where v < 5) b1, count(*) filter (where v >= 5 and v < 7) b2,
                         count(*) filter (where v >= 7 and v < 8.5) b3, count(*) filter (where v >= 8.5) b4,
                         avg(v) a, count(*) n
                    from g group by 1) x)
    into cells, spread;

  select coalesce(jsonb_agg(jsonb_build_object('slug', s, 'name', nm, 'week', wk, 'lessons', n, 'topic', nt,
                                               'gradable', ng, 'graded', ngd) order by nm, wk), '[]') into weeks
    from (select coalesce(j.teacher_slug, j.teacher_name) s, min(j.teacher_name) nm, date_trunc('week', l.date)::date wk,
                 count(*) n, count(*) filter (where nullif(trim(l.topic), '') is not null) nt,
                 count(*) filter (where j.assessed and l.type_code in ('1', '2')) ng,
                 count(*) filter (where j.assessed and l.type_code in ('1', '2')
                                    and exists (select 1 from public.pj_marks m where m.lesson_id = l.id
                                                 and m.grade ~ '^[0-9]+([.,][0-9]+)?$')) ngd
            from public.pj_lessons l join public.pj_journals j on j.id = l.journal_id
           where l.date between w0 and today
           group by 1, 3) x;

  return jsonb_build_object('term', t, 'from', w0, 'today', today, 'cells', cells, 'spread', spread, 'weeks', weeks);
end $$;
revoke all on function public.pj_overview(int) from public, anon;
grant execute on function public.pj_overview(int) to authenticated;
