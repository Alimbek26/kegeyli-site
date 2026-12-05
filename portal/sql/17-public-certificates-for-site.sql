-- 17. Public certificate list for the website (kegeyliqm.uz student pages)
-- The website build and the hourly "Check portal certificates" workflow read this list, so a certificate
-- added in the portal appears on the student's page automatically (within about an hour).
-- Only the fields the site already publishes: name, subject, type, level, date, score.
-- No certificate numbers, file keys, IDs or personal codes. Current (studying) students only.
-- Run once in Supabase → SQL Editor.
create or replace function public.public_exam_certificates()
returns table(full_name text, subject text, cert_type text, level text, valid_from date, result text)
language sql stable security definer set search_path = public as $$
  select s.full_name::text, c.subject::text, c.cert_type::text, c.level::text, c.valid_from, c.result::text
  from public.student_exam_certificates c
  join public.students s on s.id = c.student_id
  where s.status = 'studying'
  order by s.full_name, c.valid_from;
$$;
revoke all on function public.public_exam_certificates() from public;
grant execute on function public.public_exam_certificates() to anon, authenticated;
comment on function public.public_exam_certificates() is
  'Public fields of current students'' exam certificates for the website build (subject, type, level, date, score). No numbers, files or IDs.';
