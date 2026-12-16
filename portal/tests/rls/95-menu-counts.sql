-- 95: numbers in the menu. Invented people only. Everything is rolled back at the end.
-- a1 admin · b1 class teacher of 7-N · c1 other teacher (confirmer, reviewer of one report) · d1 pupil of 7-N
begin;
reset role;
delete from public.abs_requests; delete from public.portfolio_items; delete from public.issued_certs; delete from public.staff_reports; delete from public.tp_reviewers;
update public.profiles set role = 'student' where role = 'pending';
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000095a1', 'a95@x', '{"full_name":"Admin Mısal"}'), ('00000000-0000-0000-0000-0000000095b1', 'b95@x', '{"full_name":"Basshı Mısal"}'),
  ('00000000-0000-0000-0000-0000000095c1', 'c95@x', '{"full_name":"Muǵallim Mısal"}'), ('00000000-0000-0000-0000-0000000095d1', 'd95@x', '{"full_name":"Testova Aygúl"}'),
  ('00000000-0000-0000-0000-0000000095e1', 'e95@x', '{"full_name":"Jańa Adam"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000095a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000095b1', '00000000-0000-0000-0000-0000000095c1');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000095d1';
update public.profiles set role = 'pending' where id = '00000000-0000-0000-0000-0000000095e1';
update public.academic_years set is_current = false;
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2095/2096', '2095-09-02', '2096-05-25', true);
insert into public.classes (year_id, name, grade, letter) values ('2095/2096', '7-N', 7, 'N'), ('2095/2096', '8-N', 8, 'N');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000095b1', (select id from public.classes where name = '7-N'), 'head');
insert into public.students (id, full_name, admission_year, current_class_id, profile_id, import_key, status) values
  ('00000000-0000-0000-0000-000000009501', 'Sanova Testgúl', 2055, (select id from public.classes where name = '7-N'), '00000000-0000-0000-0000-0000000095d1', 't95:1', 'studying'),
  ('00000000-0000-0000-0000-000000009502', 'Sanov Testbek', 2055, (select id from public.classes where name = '8-N'), null, 't95:2', 'studying');
set role anon;
select public.abs_report(jsonb_build_object('cls', c, 'student', 'Sınaqov Bekzat', 'parent', 'Sınaqova Gúlnara', 'phone', '+9989000000' || n, 'type', 'family',
  'from', ((now() at time zone 'Asia/Tashkent')::date)::text, 'reason', 'Toyǵa baramız')) from (values ('7-N', '11'), ('8-N', '12')) v(c, n);
reset role;
insert into public.portfolio_items (student_id, kind, title, status, confirmer_id) values
  ('00000000-0000-0000-0000-000000009501', 'project', 'Birinshi', 'waiting', null), ('00000000-0000-0000-0000-000000009502', 'project', 'Ekinshi', 'waiting', '00000000-0000-0000-0000-0000000095c1'),
  ('00000000-0000-0000-0000-000000009502', 'project', 'Úshinshi', 'confirmed', null);
insert into public.issued_certs (id, name, type, reason, issue_date, status, stamp_req_at) values
  ('T95-1', 'X', 'Olympiad', 'a', '2026-03-01', 'Draft', now()), ('T95-2', 'X', 'Olympiad', 'b', '2026-03-01', 'Draft', null), ('T95-3', 'X', 'Olympiad', 'c', '2026-03-01', 'Valid', now());
insert into public.staff_reports (author_id, reviewer_id, status) values
  ('00000000-0000-0000-0000-0000000095b1', '00000000-0000-0000-0000-0000000095c1', 'submitted'), ('00000000-0000-0000-0000-0000000095a1', '00000000-0000-0000-0000-0000000095c1', 'submitted'),
  ('00000000-0000-0000-0000-0000000095b1', '00000000-0000-0000-0000-0000000095c1', 'draft');
insert into public.tp_reviewers (profile_id, subject) values ('00000000-0000-0000-0000-0000000095b1', 'english');
select set_config('t.q', (select count(*) from public.tp_questions where status = 'draft')::text, true);
select public.test_ok((select count(*) from public.abs_requests) = 2, 'menu numbers: sample requests are there');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000095a1', true);
select public.test_ok(public.menu_counts() = jsonb_build_object('absence', 2, 'portfolio', 2, 'certs', 1, 'tests', current_setting('t.q')::int, 'reports', 1, 'accounts', 1), 'menu numbers: an admin sees the whole school, not the own report');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000095b1', true);
select public.test_ok(public.menu_counts() = jsonb_build_object('absence', 1, 'portfolio', 1, 'certs', 0, 'tests', current_setting('t.q')::int, 'reports', 0, 'accounts', 0), 'menu numbers: a class teacher sees the own class, a reviewer the questions');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000095c1', true);
select public.test_ok(public.menu_counts() = jsonb_build_object('absence', 0, 'portfolio', 1, 'certs', 0, 'tests', 0, 'reports', 2, 'accounts', 0), 'menu numbers: another teacher sees only what was sent to them');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000095d1', true);
select public.test_ok(public.menu_counts() = '{}'::jsonb, 'menu numbers: a pupil gets nothing');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000095e1', true);
select public.test_ok(public.menu_counts() = '{}'::jsonb, 'menu numbers: a waiting account gets nothing');
set role anon;
select public.test_fails($$select public.menu_counts()$$, 'menu numbers: visitors cannot ask');
rollback;
