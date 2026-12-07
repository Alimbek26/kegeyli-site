-- 32 · Certificate tracker: change history also for certificates (Dec 2026)
-- The tracker's "Change history" (admins) already shows fields and preparation changes (cert_plans, cert_tracks).
-- This adds certificates added, changed or deleted in the portal to the same audit log, keyed by the student.
-- Safe to run more than once.
drop trigger if exists exam_certs_audit on public.student_exam_certificates;
create trigger exam_certs_audit after insert or update or delete on public.student_exam_certificates
  for each row execute function public.audit_row('student_id');
