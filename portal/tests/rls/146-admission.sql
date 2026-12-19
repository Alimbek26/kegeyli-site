-- 146: admission requests. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 teacher · d1 student
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000146a1', 'a146@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000146c1', 'c146@x', '{"full_name":"Muǵallim Mısal"}'),
  ('00000000-0000-0000-0000-0000000146d1', 'd146@x', '{"full_name":"Oqıwshı Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000146a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000146c1';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000146d1';
delete from public.ik_requests; delete from public.ik_tries;

-- a parent (no account)
set role anon;
select set_config('request.jwt.claim.sub', '', true);
select set_config('t.r1', public.ik_send('{"student":"Sınaqov Bekzat","phone":"+998 90 000 00 01","grade":"5","message":"Sálem","lang":"uz"}')::text, true);
select public.test_ok(current_setting('t.r1')::jsonb ->> 'code' ~ '^[2-9A-Z]{8}$' and current_setting('t.r1')::jsonb ->> 'id' is null, 'admission: a parent sends the form and gets only a code');
select public.test_ok(public.ik_send('{"student":"A","phone":"+998900000001","grade":"5"}') ->> 'error' = 'student', 'admission: a name is needed');
select public.test_ok(public.ik_send('{"student":"Sınaqov Bekzat","phone":"123","grade":"5"}') ->> 'error' = 'phone', 'admission: a phone number is needed');
select public.test_ok(public.ik_send('{"student":"Sınaqov Bekzat","phone":"+998900000001","grade":"12"}') ->> 'error' = 'grade', 'admission: only grades 5 to 11');
select public.test_ok(public.ik_send('{}') ->> 'ok' = 'false' and public.ik_send(null) ->> 'ok' = 'false', 'admission: an empty form is refused');
select public.test_ok(public.ik_send('{"website":"x","student":"Robot Robot","phone":"+998900000009","grade":"5"}') ->> 'code' = 'XXXXXXXX', 'admission: robots get a pretend answer');
select public.test_ok((select bool_and((public.ik_send(jsonb_build_object('student', 'Sınaqov Bala', 'phone', '90 000 00 01', 'grade', 7)) ->> 'ok')::boolean) from generate_series(1, 4)), 'admission: five children from one phone are fine');
select public.test_ok(public.ik_send('{"student":"Sınaqov Bala","phone":"+998900000001","grade":"7"}') ->> 'error' = 'limit', 'admission: the sixth on one day is stopped, however the number is written');
select public.test_fails($$select * from public.ik_requests$$, 'admission: visitors cannot read the table');
select public.test_fails($$select public.ik_desk('list')$$, 'admission: visitors cannot open the list');
select public.test_fails($$select public.ik_insert('{}'::jsonb, 'website', null, '')$$, 'admission: visitors cannot skip the limits');
reset role;
select public.test_ok((select count(*) from public.ik_requests) = 5, 'admission: the robot and the refused ones were not saved');
select public.test_ok((select count(*) from public.notifications where kind = 'reg_adm_new' and user_id = '00000000-0000-0000-0000-0000000146a1') = 5
  and not exists (select 1 from public.notifications where kind = 'reg_adm_new' and (user_id in ('00000000-0000-0000-0000-0000000146c1', '00000000-0000-0000-0000-0000000146d1') or title ~ 'Sınaqov' or title ~ '9000' or body is not null)),
  'admission: only administrators are told, without a name or a phone number');

-- teachers and students
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000146c1', true);
select public.test_fails($$select public.ik_desk('list')$$, 'admission: a teacher cannot open the list');
select public.test_fails($$select * from public.ik_log$$, 'admission: a teacher cannot read the history');
select public.test_ok(coalesce((public.menu_counts() ->> 'admission')::int, 0) = 0, 'admission: a teacher sees no number in the menu');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000146d1', true);
select public.test_fails($$select public.ik_desk('list')$$, 'admission: a student cannot open the list');

-- an administrator
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000146a1', true);
select public.test_fails($$select * from public.ik_requests$$, 'admission: even an administrator goes through the function');
select public.test_ok((public.menu_counts() ->> 'admission')::int = 5, 'admission: five new ones in the menu');
select set_config('t.id', (select x ->> 'id' from jsonb_array_elements(public.ik_desk('list') -> 'items') x where x ->> 'student' = 'Sınaqov Bekzat'), true);
select set_config('t.s', public.ik_desk('status', jsonb_build_object('id', current_setting('t.id'), 'status', 'contacted'))::text, true);
select public.test_ok(current_setting('t.s')::jsonb -> 'item' ->> 'status' = 'contacted' and current_setting('t.s')::jsonb -> 'log' -> 0 ->> 'details' = 'new>contacted'
  and current_setting('t.s')::jsonb -> 'log' -> 0 ->> 'who' = 'Admin Mısal', 'admission: a new status is saved with the name of the person');
select public.test_ok(jsonb_array_length(public.ik_desk('status', jsonb_build_object('id', current_setting('t.id'), 'status', 'contacted')) -> 'log') = 2, 'admission: the same status again adds nothing');
select public.test_ok(public.ik_desk('status', jsonb_build_object('id', current_setting('t.id'), 'status', 'x')) ->> 'error' = 'status', 'admission: an unknown status is refused');
select public.test_ok(public.ik_desk('note', jsonb_build_object('id', current_setting('t.id'), 'text', '  ')) ->> 'error' = 'note', 'admission: an empty note is refused');
select public.test_ok((public.ik_desk('note', jsonb_build_object('id', current_setting('t.id'), 'text', 'Anası menen sóylestik')) -> 'item' ->> 'notes')::int = 1, 'admission: a note is saved');
select public.test_ok(public.ik_desk('add', '{"student":"Testova Aygúl","phone":"+998900000077","grade":"7"}') ->> 'ok' = 'true', 'admission: added by hand');
select public.test_ok(public.ik_desk('get', '{"id":"0"}') ->> 'error' = 'found' and public.ik_desk('get', '{"id":"1;x"}') ->> 'error' = 'found', 'admission: a wrong number finds nothing');
select public.test_ok(public.ik_desk('delete', jsonb_build_object('id', current_setting('t.id'))) ->> 'ok' = 'true', 'admission: deleted');
select public.test_fails($$select * from public.ik_deleted$$, 'admission: the trace of deletions is closed too');
reset role;
select public.test_ok(not exists (select 1 from public.ik_log where request_id = current_setting('t.id')::bigint)
  and not exists (select 1 from public.notifications where link = 'admission.html#a' || current_setting('t.id')), 'admission: its history and notices went with it');
select public.test_ok((select count(*) from public.ik_deleted where code = current_setting('t.r1')::jsonb ->> 'code' and who_name = 'Admin Mısal' and grade = 5) = 1, 'admission: who deleted it and when is kept');
rollback;
