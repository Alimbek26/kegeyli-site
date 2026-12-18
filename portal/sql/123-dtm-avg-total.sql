-- 123: the average on the student's "Paper tests" tab counts the same total as the student's own number. Safe to run twice.
-- Needs 119. Replaces qx_student_results of 119: re-run 123 after 119.
-- Before: 'total' and 'rank' were test points + the points of certificates for skipped parts, but 'avg' was test points only,
-- so a student with a certificate looked further above the average than they were. Now all three use the same total.

create or replace function public.qx_student_results(p_student uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare adm boolean := coalesce(public.is_admin(), false);
begin
  if not (adm or public.is_own_student(p_student) or public.portfolio_staff(p_student)) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(x order by x->>'held_on' desc, (x->>'id')::bigint desc) from (
    select jsonb_build_object('id', e.id, 'title', e.title, 'held_on', e.held_on, 'published', e.published_at is not null,
      'parts', s.parts, 'certs', s.certs, 'booklet', b.no, 'lang', b.lang, 'b1', b.b1, 'b2', b.b2,
      'points', r.points, 'rights', r.rights, 'saved_at', r.saved_at,
      'total', r.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s.certs) c where coalesce((c.value->>'s')::boolean, false)), 0),
      'rank', 1 + (select count(*) from public.qx_results r2 join public.qx_sheets s2 on s2.code = r2.code where r2.exam_id = e.id
                     and r2.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s2.certs) c where coalesce((c.value->>'s')::boolean, false)), 0)
                       > r.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s.certs) c where coalesce((c.value->>'s')::boolean, false)), 0)),
      'of', (select count(*) from public.qx_results r2 where r2.exam_id = e.id),
      'avg', (select round(avg(r2.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s2.certs) c where coalesce((c.value->>'s')::boolean, false)), 0)), 1)
                from public.qx_results r2 join public.qx_sheets s2 on s2.code = r2.code where r2.exam_id = e.id),
      -- every question of the booklet with the student's letter and the topic of the bank question
      'items', (select jsonb_agg(jsonb_build_object('n', (y->>'n')::int, 'part', y->>'part', 'p', y->>'p', 'o', y->'o', 'a', (y->>'a')::int, 'v', coalesce((y->>'v')::boolean, false),
                   'my', nullif(substr(r.answers, (y->>'n')::int, 1), '-'), 'topic', tp.name, 'tpos', tp.pos) order by (y->>'n')::int)
                  from jsonb_array_elements(b.items) y left join public.qb_questions q on q.id = (y->>'q')::bigint left join public.qb_topics tp on tp.id = q.topic_id)) x
      from public.qx_sheets s join public.qx_exams e on e.id = s.exam_id join public.qx_results r on r.code = s.code join public.qx_booklets b on b.id = s.booklet_id
     where s.student_id = p_student and (adm or e.published_at is not null)) z), '[]');
end $$;
revoke all on function public.qx_student_results(uuid) from public, anon;
grant execute on function public.qx_student_results(uuid) to authenticated;
