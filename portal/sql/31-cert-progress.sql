-- =====================================================================
-- Kegeyli portal · 31: progress over time for the website page certificates/
-- Run after 30-cert-groups.sql. Safe to run again. Changes no data and no rights.
--
-- cert_matrix() now also returns:
--   · each current student's certificate issue date (valid_from), for "certificates per month";
--   · the date each student joined a preparation group, to measure group results;
--   · 'h' — certificates of former students (graduates, transfers) WITHOUT names or ids,
--     so the school's history counts too: [subject, scope, type, level, issue date].
-- =====================================================================
create or replace function public.cert_matrix()
returns jsonb language sql stable security definer set search_path = '' as $$
  with st as (
    select s.id, s.full_name, c.name as cls,
           (row_number() over (order by c.grade, c.letter, s.full_name) - 1)::int as i
    from public.students s join public.classes c on c.id = s.current_class_id
    where s.status = 'studying'
  ), gr as (
    select g.*, (row_number() over (order by g.subject, g.title, g.id) - 1)::int as gi
    from public.cert_groups g where g.active
  )
  select jsonb_build_object(
    's', coalesce((select jsonb_agg(jsonb_build_array(st.full_name, st.cls, p.block1, p.block2, p.native) order by st.i)
                   from st left join public.cert_plans p on p.student_id = st.id), '[]'::jsonb),
    'c', coalesce((select jsonb_agg(jsonb_build_array(st.i, e.subject, e.scope, e.cert_type, e.level, e.result, e.valid_to, e.valid_from))
                   from public.student_exam_certificates e join st on st.id = e.student_id), '[]'::jsonb),
    't', coalesce((select jsonb_agg(jsonb_build_array(st.i, k.subject, k.status, k.exam_date, k.teacher_slug, k.helped_slug))
                   from public.cert_tracks k join st on st.id = k.student_id
                   where k.status <> 'none' or k.teacher_slug is not null or k.helped_slug is not null), '[]'::jsonb),
    'g', coalesce((select jsonb_agg(jsonb_build_array(gr.subject, gr.title, gr.teacher_slug, gr.tutor, gr.days, gr.start_time, gr.end_time,
                                                      gr.place, gr.room, gr.centre, gr.address, gr.map_url, gr.starts_on, gr.ends_on, gr.exam_date, gr.note)
                                    order by gr.gi) from gr), '[]'::jsonb),
    'm', coalesce((select jsonb_agg(jsonb_build_array(st.i, gr.gi, m.added_at::date))
                   from public.cert_group_members m join gr on gr.id = m.group_id join st on st.id = m.student_id), '[]'::jsonb),
    'h', coalesce((select jsonb_agg(jsonb_build_array(e.subject, e.scope, e.cert_type, e.level, e.valid_from) order by e.valid_from)
                   from public.student_exam_certificates e
                   where not exists (select 1 from st where st.id = e.student_id)), '[]'::jsonb),
    'at', now()
  );
$$;
revoke execute on function public.cert_matrix() from public;
grant execute on function public.cert_matrix() to anon, authenticated;
