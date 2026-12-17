-- 108: the files function (portal/functions/files) may read the tables that decide who opens a file. Safe to run twice.
-- The function uses the server key (service_role). It had no right to read these tables, so its checks always answered "no":
--   teachers could not open files of their own tasks, photos of their own lesson observations, or portfolio proofs of their class,
--   and the check "this file is part of a handed-in report" (no deleting) never worked.
-- Only reading, only the columns the function uses. Nothing changes for anon and authenticated: they never had this key.
-- A new table or column read by the function = a new grant here.
grant select (slug, profile_id, can_assign_tasks) on public.teachers to service_role;
grant select (id, files) on public.staff_tasks to service_role;
grant select (id, task_id, assignee, status, report_files) on public.staff_task_assignees to service_role;
grant select (profile_id) on public.obs_staff to service_role;
grant select (teacher_slug, photos) on public.lesson_observations to service_role;
grant select (student_id, confirmer_id, proof_file) on public.portfolio_items to service_role;
grant select (profile_id) on public.cns_staff to service_role;
grant select (class_id, profile_id, role) on public.teacher_classes to service_role;
