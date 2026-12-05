-- 16 · Exam certificate downloads (applied to kegeyli-portal on 5 Dec 2026)
-- The "files" Edge Function ("cert-download" action) reads student_exam_certificates and students with the
-- server key (service_role). That role had no SELECT on these two tables, so every lookup failed and the portal
-- showed "not found" for every certificate PDF. service_role is used only by server code, never by visitors,
-- so this gives students and the public no new access; the function still checks who may open each file.
-- Safe to run more than once.
grant select on table public.student_exam_certificates to service_role;
grant select on table public.students to service_role;
