-- 55: registration — name from the class list, finishing a Google sign-up, ending sessions. Invented people only.
-- Everything is rolled back. Needs 10 and 13 (run.sh loads them on a copy).
begin;
reset role;
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2055/2056', '2055-09-02', '2056-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2055/2056', '7-Q', 7, 'Q'), ('2055/2056', '8-Q', 8, 'Q');
insert into public.students (full_name, admission_year, current_class_id, import_key) values
  ('Sınaqova Aygúl', 2054, (select id from public.classes where name = '7-Q'), 't55:1'),
  ('Úlgiev Bekbol', 2054, (select id from public.classes where name = '7-Q'), 't55:2'),
  ('Mısalov Dáwran', 2054, (select id from public.classes where name = '8-Q'), 't55:3');
select set_config('t.s1', (select id::text from public.students where import_key = 't55:1'), true);
select set_config('t.s2', (select id::text from public.students where import_key = 't55:2'), true);
select set_config('t.s3', (select id::text from public.students where import_key = 't55:3'), true);

-- the list: visitors (anon) see only free students of the class asked for
set role anon;
select public.test_ok((select count(*) = 2 from public.reg_class_students('7-Q')), 'list: anon sees the 2 students of 7-Q');
select public.test_fails($$select public.reg_pick_ok(current_setting('t.s1')::uuid, '7-Q')$$, 'list: helper functions are not callable');
reset role;

-- sign-up with a picked name: exact record name + linked at once (typed name ignored)
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005501', 'p55@x',
  jsonb_build_object('full_name', 'aygul', 'class_name', '7-Q', 'requested_role', 'student', 'student_id', current_setting('t.s1')));
select public.test_ok((select full_name = 'Sınaqova Aygúl' and role = 'student' from public.profiles where id = '00000000-0000-0000-0000-000000005501'), 'pick: profile takes the record name, student at once');
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005501' from public.students where id = current_setting('t.s1')::uuid), 'pick: record linked to the new account');
select public.test_ok((select count(*) = 1 from public.reg_class_students('7-Q')), 'pick: a linked student leaves the list');

-- a picked record of ANOTHER class is ignored (typed name kept, nothing linked)
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005502', 'q55@x',
  jsonb_build_object('full_name', 'Basqa Bala', 'class_name', '7-Q', 'requested_role', 'student', 'student_id', current_setting('t.s3')));
select public.test_ok((select full_name = 'Basqa Bala' from public.profiles where id = '00000000-0000-0000-0000-000000005502')
  and (select profile_id is null from public.students where id = current_setting('t.s3')::uuid), 'pick: a record from another class is not taken');
-- an already linked record cannot be taken again
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005503', 'r55@x',
  jsonb_build_object('full_name', 'Ekinshi Aygúl', 'class_name', '7-Q', 'requested_role', 'student', 'student_id', current_setting('t.s1')));
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005501' from public.students where id = current_setting('t.s1')::uuid), 'pick: a linked record stays with its first owner');
-- teachers: still pending, a student_id is ignored
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005504', 't55@x',
  jsonb_build_object('full_name', 'Muǵallim Mısal', 'requested_role', 'teacher', 'student_id', current_setting('t.s2')));
select public.test_ok((select role = 'pending' from public.profiles where id = '00000000-0000-0000-0000-000000005504')
  and (select profile_id is null from public.students where id = current_setting('t.s2')::uuid), 'teacher: pending, no student link');

-- Google sign-up: name from Google ("name"), pending, no role asked → finishes once with reg_complete
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005505', 'g55@gmail.com', '{"name":"Bekbol U"}');
select public.test_ok((select role = 'pending' and requested_role is null and full_name = 'Bekbol U' from public.profiles where id = '00000000-0000-0000-0000-000000005505'), 'google: starts pending with the Google name');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000005505', true);
select public.test_ok(public.reg_complete('student', '7-Q', current_setting('t.s2')::uuid, 'ignored') = 'student', 'google: finishing as a student of 7-Q');
reset role;
select public.test_ok((select role = 'student' and class_name = '7-Q' and full_name = 'Úlgiev Bekbol' and requested_role = 'student'
  from public.profiles where id = '00000000-0000-0000-0000-000000005505'), 'google: profile has class, record name, student role');
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005505' from public.students where id = current_setting('t.s2')::uuid), 'google: linked to the picked record');
set role authenticated;
select public.test_fails($$select public.reg_complete('teacher', null, null, 'Basqasha')$$, 'google: cannot run a second time');
-- someone who registered normally cannot use reg_complete to change role
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000005504', true);
select public.test_fails($$select public.reg_complete('student', '7-Q', null, 'Men Oqıwshı')$$, 'complete: refused for an account that already asked for a role');
-- a Google teacher stays pending
reset role;
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005506', 'h55@gmail.com', '{"full_name":"Jańa Muǵallim"}');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000005506', true);
select public.test_ok(public.reg_complete('teacher', '7-Q', null, 'Jańa Muǵallim') = 'pending', 'google teacher: waits for approval');
select public.test_fails($$select public.admin_end_sessions('00000000-0000-0000-0000-000000005501')$$, 'sessions: normal users cannot end sessions');
set role anon;
select public.test_fails($$select public.reg_complete('student', '7-Q', null, 'Anon')$$, 'complete: not for visitors');
reset role;
insert into auth.sessions (user_id) values ('00000000-0000-0000-0000-000000005501'), ('00000000-0000-0000-0000-000000005501');
set role service_role;
select public.admin_end_sessions('00000000-0000-0000-0000-000000005501');
reset role;
select public.test_ok((select count(*) = 0 from auth.sessions where user_id = '00000000-0000-0000-0000-000000005501'), 'sessions: the server key ends all logins of an account');
rollback;
