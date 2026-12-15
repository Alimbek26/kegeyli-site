-- 82: absence requests. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 class teacher of 7-Y · c2 teacher without a class · s1 student
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000082a1', 'a82@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000082c1', 'c82@x', '{"full_name":"Klass Basshısı"}'),
  ('00000000-0000-0000-0000-0000000082c2', 'd82@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000082d1', 's82@x', '{"full_name":"Birinshi Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000082a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000082c1', '00000000-0000-0000-0000-0000000082c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000082d1';
update public.academic_years set is_current = false;
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2082/2083', '2082-09-02', '2083-05-25', true);
insert into public.classes (year_id, name, grade, letter) values ('2082/2083', '7-Y', 7, 'Y'), ('2082/2083', '8-Y', 8, 'Y');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000082c1', (select id from public.classes where name = '7-Y'), 'head');
delete from public.abs_requests; delete from public.abs_tries;

-- a parent (no account) sends requests
select set_config('t.d', public.abs_today()::text, true);
set role anon;
select set_config('request.jwt.claim.sub', '', true);
select set_config('t.r1', public.abs_report(jsonb_build_object('cls', '7-Y', 'student', 'Sınaqov Bekzat', 'parent', 'Sınaqova Gúlnara', 'relation', 'Anası',
  'phone', '+998 90 000 00 01', 'type', 'family', 'from', current_setting('t.d')::date::text, 'reason', 'Toyǵa baramız'))::text, true);
select public.test_ok((current_setting('t.r1')::jsonb ->> 'ok')::boolean and current_setting('t.r1')::jsonb ->> 'ref' ~ '^AB-\d{4}-0001$', 'absence: a parent sends a request and gets a number');
select set_config('t.r2', public.abs_report(jsonb_build_object('cls', '8-Y', 'student', 'Testova Aygúl', 'parent', 'Testov Marat', 'phone', '+998900000002',
  'type', 'late', 'from', current_setting('t.d')::date::text, 'time', '10:30', 'reason', 'Shıpakerge baradı'), '{"source":"Teacher","pchat":"5"}'::jsonb)::text, true);
select public.test_ok(current_setting('t.r2')::jsonb ->> 'ref' ~ '0002$', 'absence: numbers go up');
select public.test_ok(public.abs_report(jsonb_build_object('cls', '7-Y', 'student', 'Sınaqov Bekzat', 'parent', 'Sınaqova Gúlnara', 'phone', '+998900000003',
  'type', 'sick', 'from', (current_setting('t.d')::date - 1)::text, 'to', (current_setting('t.d')::date + 6)::text, 'reason', 'Temperaturası bar')) ->> 'error' = 'note', 'absence: 3+ sick days need a doctor''s note');
select public.test_ok(public.abs_report(jsonb_build_object('cls', '7-Y', 'student', 'Sınaqov Bekzat', 'parent', 'Sınaqova Gúlnara', 'phone', '+998900000003',
  'type', 'sick', 'from', (current_setting('t.d')::date - 1)::text, 'to', (current_setting('t.d')::date + 6)::text, 'reason', 'Temperaturası bar',
  'photo', 'data:image/png;base64,iVBORw0KGgo=')) ->> 'ok' = 'true', 'absence: with a note it is accepted');
select public.test_ok(public.abs_report('{"cls":"7Y","student":"Abc Def","parent":"Abc","phone":"+998900000004","type":"family","from":"2082-01-01","reason":"abc"}'::jsonb) ->> 'error' = 'class', 'absence: a wrong class is refused');
select public.test_ok((public.abs_status(current_setting('t.r1')::jsonb ->> 'ref', current_setting('t.r1')::jsonb ->> 'key') ->> 'found')::boolean, 'absence: the parent follows the request with the key');
select public.test_ok(not (public.abs_status(current_setting('t.r1')::jsonb ->> 'ref', 'WRONGKEY') ->> 'found')::boolean, 'absence: a wrong key shows nothing');
select public.test_fails($$select * from public.abs_requests$$, 'absence: visitors cannot read the table');
select public.test_fails($$select * from public.abs_notes$$, 'absence: visitors cannot read doctor''s notes');
select public.test_fails($$select public.abs_desk('list')$$, 'absence: visitors cannot open the desk');
reset role;
select public.test_ok((select source = 'Website' and parent_chat is null from public.abs_requests where ref = current_setting('t.r2')::jsonb ->> 'ref'), 'absence: a visitor cannot pretend to be the bot');
select public.test_ok((select count(*) = 2 from public.notifications where kind = 'abs_new' and user_id = '00000000-0000-0000-0000-0000000082c1'), 'absence: the class teacher gets a notice for each 7-Y request');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'abs_new' and user_id = '00000000-0000-0000-0000-0000000082a1'), 'absence: a class without a class teacher goes to the admin');
select public.test_ok((select bool_and(title not like '%Sınaqov%' and title not like '%Testova%') from public.notifications where kind = 'abs_new'), 'absence: notices carry no names');

-- the class teacher sees and answers only the own class
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000082c1', true);
select public.test_ok(jsonb_array_length(public.abs_desk('list') -> 'items') = 2 and public.abs_desk('list') ->> 'role' = 'teacher', 'absence: the class teacher sees the own class only');
select public.test_ok(public.abs_desk('list') -> 'items' -> 0 ->> 'key' is null, 'absence: the parent''s key never reaches the desk');
select public.test_ok(public.abs_desk('decide', jsonb_build_object('ref', current_setting('t.r2')::jsonb ->> 'ref', 'status', 'Approved')) ->> 'ok' = 'false', 'absence: a class teacher cannot answer another class');
select public.test_ok(public.abs_desk('decide', jsonb_build_object('ref', current_setting('t.r1')::jsonb ->> 'ref', 'status', 'Rejected')) ->> 'error' = 'comment', 'absence: not accepting needs a reason');
select public.test_ok(public.abs_desk('decide', jsonb_build_object('ref', current_setting('t.r1')::jsonb ->> 'ref', 'status', 'Approved', 'comment', 'Jaqsı')) ->> 'status' = 'Approved', 'absence: the class teacher accepts');
select public.test_ok(public.abs_desk('note', jsonb_build_object('ref', 'AB-' || to_char(now() at time zone 'Asia/Tashkent', 'YYMM') || '-0003')) ->> 'data' like 'data:image/png;base64,iVBOR%', 'absence: the class teacher opens the doctor''s note');
select public.test_ok(public.abs_desk('setup') ->> 'ok' = 'false', 'absence: settings are for administrators');
select public.test_fails($$select * from public.abs_requests$$, 'absence: staff cannot read the table directly');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000082c2', true);
select public.test_ok(jsonb_array_length(public.abs_desk('list') -> 'items') = 0, 'absence: a teacher without a class sees nothing');
select public.test_ok(public.abs_desk('note', jsonb_build_object('ref', 'AB-' || to_char(now() at time zone 'Asia/Tashkent', 'YYMM') || '-0003')) ->> 'ok' = 'false', 'absence: and cannot open a note');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000082d1', true);
select public.test_ok(public.abs_desk('list') ->> 'error' = 'signed_out', 'absence: students cannot open the desk');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000082a1', true);
select public.test_ok(jsonb_array_length(public.abs_desk('list') -> 'items') = 3 and public.abs_desk('list') ->> 'role' = 'admin', 'absence: the admin sees every class');
select public.test_ok(public.abs_desk('setup') -> 'heads' ? '7-Y', 'absence: the admin sees which class has a class teacher');
reset role;
select public.test_ok((select count(*) = 1 from public.abs_log where action = 'Opened doctor''s note'), 'absence: opening a note is written down');
rollback;
