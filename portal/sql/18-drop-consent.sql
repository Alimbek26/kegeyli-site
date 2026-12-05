-- 18: Remove the parental consent feature (consent form date / signer) from student records.
alter table public.student_private drop column if exists consent_on, drop column if exists consent_by;
