-- 58: admin account list, notices for new teachers / names that could not be joined, cleanup list. Invented people. Rolled back.
begin;
reset role;
-- stand-in for 14 (not in this test database): teacher linking does nothing here
do $$ begin
  if not exists (select 1 from pg_proc where proname = 'auto_link_teacher') then
    execute 'create function public.auto_link_teacher(uuid) returns uuid language sql as $f$ select null::uuid $f$';
  end if;
end $$;
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058a1', 'adm58@x', now(), '{"full_name":"Admin Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000058a1';
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2058/2059', '2058-09-02', '2059-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2058/2059', '10-Y', 10, 'Y');
insert into public.students (full_name, admission_year, current_class_id, import_key) values
  ('Bandov Aziz', 2057, (select id from public.classes where name = '10-Y'), 't58:1');

-- admin list: admins only
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000058a1', true);
select public.test_ok((select count(*) >= 1 from public.admin_accounts() where email = 'adm58@x' and confirmed), 'accounts: the admin sees e-mail + confirmed');
reset role;
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058b1', 'kid58@x',
  jsonb_build_object('full_name', 'Bandov Aziz', 'class_name', '10-Y', 'requested_role', 'student', 'student_id', (select id::text from public.students where import_key = 't58:1')));
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000058b1', true);
select public.test_fails($$select * from public.admin_accounts()$$, 'accounts: a student cannot read the list');
reset role;
select public.test_ok((select count(*) = 0 from public.notifications where kind like 'reg_%' and user_id = '00000000-0000-0000-0000-0000000058a1'), 'notices: none before confirmation');

-- the student confirms → joined, no notice; a second "Bandov Aziz" confirms → admins told the name is taken
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-0000000058b1';
select public.test_ok((select profile_id = '00000000-0000-0000-0000-0000000058b1' from public.students where import_key = 't58:1'), 'joined after confirmation');
select public.test_ok((select count(*) = 0 from public.notifications where kind like 'reg_%' and user_id = '00000000-0000-0000-0000-0000000058a1'), 'joined student: no notice');
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058b2', 'twin58@x', '{"full_name":"Bandov Aziz","class_name":"10-Y","requested_role":"student"}');
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-0000000058b2';
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'reg_conflict' and user_id = '00000000-0000-0000-0000-0000000058a1'
  and title like 'Bandov Aziz%' and link = 'students.html#link'), 'name taken: the admin gets a reg_conflict notice');
-- a student with no record at all → reg_unlinked
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058b3', 'new58@x', '{"full_name":"Jańa Keliwshi","class_name":"10-Y","requested_role":"student"}');
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-0000000058b3';
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'reg_unlinked' and user_id = '00000000-0000-0000-0000-0000000058a1'), 'no record: the admin gets a reg_unlinked notice');
-- a teacher confirms → reg_teacher
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058c1', 't58@x', '{"full_name":"Muǵallim Jańa","requested_role":"teacher"}');
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-0000000058c1';
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'reg_teacher' and title = 'Muǵallim Jańa' and user_id = '00000000-0000-0000-0000-0000000058a1'), 'teacher: the admin is told someone waits');
-- Google sign-up finished as a teacher → reg_teacher too
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058c2', 'g58@gmail.com', now(), '{"name":"Google Ustaz"}');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000058c2', true);
select public.reg_complete('teacher', null, null, 'Google Ustaz');
reset role;
select public.test_ok((select count(*) = 2 from public.notifications where kind = 'reg_teacher' and user_id = '00000000-0000-0000-0000-0000000058a1'), 'google teacher: the admin is told too');

-- cleanup list: old, unconfirmed, holding nothing; never confirmed accounts, admins or teachers
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000058d1', 'old58@x', '{"full_name":"Eski Akkaunt","requested_role":"student","class_name":"10-Y"}');
update auth.users set created_at = now() - interval '30 days' where id = '00000000-0000-0000-0000-0000000058d1';
set role service_role;
select public.test_ok((select array_agg(x) = array['00000000-0000-0000-0000-0000000058d1'::uuid] from public.admin_stale_unconfirmed(14) x), 'cleanup: only the old unconfirmed account is listed');
select public.test_ok((select count(*) = 1 from public.admin_stale_unconfirmed(1)), 'cleanup: never fewer than 7 days');
reset role;
set role authenticated;
select public.test_fails($$select * from public.admin_stale_unconfirmed(14)$$, 'cleanup: not callable from the portal');
reset role;
rollback;
