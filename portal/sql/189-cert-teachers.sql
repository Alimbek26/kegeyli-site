-- =====================================================================
-- Kegeyli portal · 189: the teacher who prepared the student, on each certificate (Dec 2026)
-- Run after 31, 86 and 188. Safe to run again. Fills in NO names: every name is chosen or confirmed by a person.
--
-- 1. student_exam_certificates.teacher_slug  = one of our teachers (shown on the website)
--    student_exam_certificates.teacher_other = a tutor or a former teacher, typed (portal only, never on the website)
-- 2. cert_teacher_hints(students) = suggestions for staff, never saved by themselves:
--      j = teachers in whose journal the student has marks this school year, g = teachers of the student's preparation groups.
--      `from`: only certificates issued from this day on get a suggestion (45 days after the school year began);
--      an older certificate was prepared for in another year, with teachers the portal does not know.
-- 3. cert_public() (188) and cert_matrix() (31) also return the teacher. Replaces both: re-run 189 after 31 or 188.
-- =====================================================================
alter table public.student_exam_certificates add column if not exists teacher_slug text references public.teachers(slug) on delete set null on update cascade;
alter table public.student_exam_certificates add column if not exists teacher_other text;
alter table public.student_exam_certificates drop constraint if exists exam_cert_teacher_ok;
alter table public.student_exam_certificates add constraint exam_cert_teacher_ok
  check (teacher_other is null or (teacher_slug is null and char_length(btrim(teacher_other)) between 2 and 80));
create index if not exists exam_cert_teacher_idx on public.student_exam_certificates (teacher_slug);
-- rows stay protected by the rules of 19: admins, and the class teacher for certificates added in the portal
grant insert (teacher_slug, teacher_other), update (teacher_slug, teacher_other) on public.student_exam_certificates to authenticated;

create or replace function public.cert_teacher_hints(p_students uuid[] default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if public.is_staff() is not true then raise exception 'staff only' using errcode = '42501'; end if;
  return jsonb_build_object(
    'from', (select (y.starts_on + 45)::text from public.academic_years y where y.is_current limit 1),
    'j', coalesce((select jsonb_agg(distinct jsonb_build_array(p.student_id, q.k, q.teacher_slug))
      from public.pj_students p
      join public.students s on s.id = p.student_id and s.status = 'studying'
      join (select j.id, j.class_id, j.teacher_slug, case
              when j.subject in ('Algebra', 'Geometriya', 'Matematika') then 'ma'
              when j.subject = 'Fizika' then 'fiz'
              when j.subject = 'Kimyo' then 'kim'
              when j.subject = 'Biologiya' then 'bio'
              when j.subject = 'Geografiya' then 'geo'
              when j.subject = 'Ingliz tili' then 'en'
              when j.subject in ('Jahon tarixi', 'O''zbekiston tarixi') then 'tar'
              when j.subject in ('Ona tili', 'Adabiyot') then 'kaa'
              when j.subject like 'O_zbek tili%' then 'uz'
              when j.subject = 'Rus tili' then 'ru' end as k
            from public.pj_journals j where j.teacher_slug is not null) q on q.class_id = p.class_id and q.k is not null
      where (p_students is null or p.student_id = any (p_students))
        and exists (select 1 from public.pj_lessons l join public.pj_marks m on m.lesson_id = l.id
                    where l.journal_id = q.id and m.piima_student_id = p.piima_id)), '[]'::jsonb),
    'g', coalesce((select jsonb_agg(distinct jsonb_build_array(m.student_id, g.subject, g.teacher_slug))
      from public.cert_group_members m join public.cert_groups g on g.id = m.group_id
      where g.teacher_slug is not null and (p_students is null or m.student_id = any (p_students))), '[]'::jsonb));
end $$;
revoke execute on function public.cert_teacher_hints(uuid[]) from public, anon;
grant execute on function public.cert_teacher_hints(uuid[]) to authenticated;

-- as in 188, plus the teacher at the end of each row
create or replace function public.cert_public()
returns jsonb language sql stable security definer set search_path = '' as $$
  with st as (
    select s.id, s.full_name, 'c'::text as grp, c.name as cls
    from public.students s join public.classes c on c.id = s.current_class_id
    where s.status = 'studying'
    union all
    select s.id, s.full_name, 'g', substring(s.left_reason from '(\d{4})-jılı pitkergen')
    from public.students s
    where s.status = 'graduated' and s.left_reason ~ '\d{4}-jılı pitkergen'
  )
  select coalesce(jsonb_agg(jsonb_build_array(st.full_name, st.grp, st.cls, e.subject, e.cert_type, e.level, e.result, e.valid_from, e.valid_to, e.teacher_slug)
                            order by st.grp, st.full_name, e.valid_from, e.id), '[]'::jsonb)
  from public.student_exam_certificates e join st on st.id = e.student_id
  where e.file_id is not null or e.file_key is not null
     or not exists (select 1 from public.student_exam_certificates o
                    where o.student_id = e.student_id and o.subject = e.subject and o.cert_type = e.cert_type
                      and (o.file_id is not null or o.file_key is not null));
$$;
revoke execute on function public.cert_public() from public;
grant execute on function public.cert_public() to anon, authenticated;

-- as in 31, plus the teacher as item 10 of each certificate (8 and 9 are used by the portal page: record, file)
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
    'c', coalesce((select jsonb_agg(jsonb_build_array(st.i, e.subject, e.scope, e.cert_type, e.level, e.result, e.valid_to, e.valid_from, null, null, e.teacher_slug))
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
