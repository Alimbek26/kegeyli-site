-- =====================================================================
-- Kegeyli portal · 188: every certificate number on the website comes from the portal (Dec 2026)
-- Run after 31. Safe to run again. Replaces nothing, changes no data.
--
-- cert_public() is read by the website while it is being built (_src/certlive.py). One row per certificate:
--   [name, 'c' (studies here) | 'g' (graduate), class or year of graduation, subject, type, level, result, issued, valid until]
-- It never returns certificate numbers, file ids, birth dates or ids. Pupils who moved to another school are left out.
-- A record without a file is left out when the same student has the same subject WITH a file
-- (the file is right, the record was typed). Without such a file it counts.
-- =====================================================================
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
  select coalesce(jsonb_agg(jsonb_build_array(st.full_name, st.grp, st.cls, e.subject, e.cert_type, e.level, e.result, e.valid_from, e.valid_to)
                            order by st.grp, st.full_name, e.valid_from, e.id), '[]'::jsonb)
  from public.student_exam_certificates e join st on st.id = e.student_id
  where e.file_id is not null or e.file_key is not null
     or not exists (select 1 from public.student_exam_certificates o
                    where o.student_id = e.student_id and o.subject = e.subject and o.cert_type = e.cert_type
                      and (o.file_id is not null or o.file_key is not null));
$$;
revoke execute on function public.cert_public() from public;
grant execute on function public.cert_public() to anon, authenticated;
