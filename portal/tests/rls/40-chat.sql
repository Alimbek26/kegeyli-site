-- 40: student chat. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 class teacher of 9-X · c2 another teacher · s1, s2 students in 9-X · s3 student in 9-Y
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000040a1', 'a40@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000040c1', 'c40@x', '{"full_name":"Klass Basshı Mısal"}'),
  ('00000000-0000-0000-0000-0000000040c2', 'c40b@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000040d1', 's40a@x', '{"full_name":"Birinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000040d2', 's40b@x', '{"full_name":"Ekinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000040d3', 's40c@x', '{"full_name":"Basqa Klass Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000040a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000040c1', '00000000-0000-0000-0000-0000000040c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000040d1', '00000000-0000-0000-0000-0000000040d2', '00000000-0000-0000-0000-0000000040d3');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2040/2041', '2040-09-02', '2041-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2040/2041', '9-X', 9, 'X'), ('2040/2041', '9-Y', 9, 'Y');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Birinshi Oqıwshı', 2038, (select id from public.classes where name = '9-X'), '00000000-0000-0000-0000-0000000040d1', 't40:1'),
  ('Ekinshi Oqıwshı', 2038, (select id from public.classes where name = '9-X'), '00000000-0000-0000-0000-0000000040d2', 't40:2'),
  ('Basqa Klass Oqıwshı', 2038, (select id from public.classes where name = '9-Y'), '00000000-0000-0000-0000-0000000040d3', 't40:3');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000040c1', (select id from public.classes where name = '9-X'), 'head');

-- a student sees topic rooms and their own class room (made the first time)
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d1', true);
select public.test_ok((select jsonb_array_length(public.chat_rooms_list()) = 6 and public.chat_rooms_list() @> '[{"kind":"class","name":"9-X"}]'::jsonb),
  'a student sees 5 topic rooms and their class room');
select set_config('t.cx', (select (x ->> 'id') from jsonb_array_elements(public.chat_rooms_list()) x where x ->> 'kind' = 'class'), true);
select set_config('t.free', (select (x ->> 'id') from jsonb_array_elements(public.chat_rooms_list()) x where x ->> 'slug' = 'free'), true);
select public.chat_send(current_setting('t.cx')::bigint, 'Sálem, 9-X!');
select public.chat_send(current_setting('t.free')::bigint, 'Hámmege sálem');
select public.test_fails($$insert into public.chat_messages (room_id, author_id, body) values (current_setting('t.free')::bigint, '00000000-0000-0000-0000-0000000040d1', 'tuwrı')$$, 'messages cannot be written past chat_send()');
select public.test_fails($$select public.chat_send(current_setting('t.free')::bigint, 'nomerim +998 90 123 45 67')$$, 'phone numbers are blocked');
select public.test_fails($$select public.chat_send(current_setting('t.free')::bigint, '   ')$$, 'empty messages are refused');

-- another class does not see the 9-X room
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d3', true);
select public.test_ok(not public.chat_can_read(current_setting('t.cx')::bigint) and jsonb_array_length(public.chat_messages_list(current_setting('t.cx')::bigint)) = 0
  and (select count(*) = 0 from public.chat_messages where room_id = current_setting('t.cx')::bigint), 'a student of another class cannot read the 9-X room');
select public.test_fails($$select public.chat_send(current_setting('t.cx')::bigint, 'kirdim')$$, 'and cannot write in it');
select public.test_ok((select public.chat_messages_list(current_setting('t.free')::bigint) -> 0 ->> 'name') = 'Birinshi Oqıwshı'
  and (select public.chat_messages_list(current_setting('t.free')::bigint) -> 0 ->> 'cls') = '9-X', 'topic rooms show the name and class');

-- class teacher reads and moderates the class room; another teacher cannot see it
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040c1', true);
select public.test_ok(public.chat_can_read(current_setting('t.cx')::bigint) and public.chat_can_moderate(current_setting('t.cx')::bigint), 'the class teacher reads and moderates the class room');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040c2', true);
select public.test_ok(not public.chat_can_read(current_setting('t.cx')::bigint), 'another teacher cannot read the class room');
select public.test_ok(public.chat_can_moderate(current_setting('t.free')::bigint), 'any teacher moderates topic rooms');

-- private chats: only between students; teachers cannot start one
select public.test_fails($$select public.chat_dm('00000000-0000-0000-0000-0000000040d1')$$, 'a teacher cannot start a private chat with a student');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d1', true);
select public.test_fails($$select public.chat_dm('00000000-0000-0000-0000-0000000040c1')$$, 'a student cannot start a private chat with a teacher');
select set_config('t.dm', public.chat_dm('00000000-0000-0000-0000-0000000040d3')::text, true);
select public.test_ok(public.chat_dm('00000000-0000-0000-0000-0000000040d3') = current_setting('t.dm')::bigint, 'opening the same private chat again finds it');
select public.chat_send(current_setting('t.dm')::bigint, 'Sálem, qalaysań?');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d2', true);
select public.test_ok(not public.chat_can_read(current_setting('t.dm')::bigint) and (select count(*) = 0 from public.chat_messages where room_id = current_setting('t.dm')::bigint),
  'a third student cannot read a private chat');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040c1', true);
select public.test_ok(not public.chat_can_read(current_setting('t.dm')::bigint), 'a teacher cannot read a private chat');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040a1', true);
select public.test_ok(public.chat_can_read(current_setting('t.dm')::bigint) and not public.chat_can_write(current_setting('t.dm')::bigint), 'the admin can read a private chat (safety) but not write in it');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d3', true);
select public.test_ok((select (x ->> 'unread')::int = 1 from jsonb_array_elements(public.chat_rooms_list()) x where (x ->> 'id')::bigint = current_setting('t.dm')::bigint), 'the other student sees 1 unread');
select public.chat_read(current_setting('t.dm')::bigint, 999999999);
select public.test_ok((select (x ->> 'unread')::int = 0 from jsonb_array_elements(public.chat_rooms_list()) x where (x ->> 'id')::bigint = current_setting('t.dm')::bigint), 'after reading, 0 unread');
select public.chat_block('00000000-0000-0000-0000-0000000040d1', true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d1', true);
select public.test_fails($$select public.chat_send(current_setting('t.dm')::bigint, 'jáne')$$, 'after a block, no more private messages');

-- reports: 3 hide the message and tell the admin
select set_config('t.m', (select (x ->> 'id') from jsonb_array_elements(public.chat_messages_list(current_setting('t.free')::bigint)) x limit 1), true);
select public.chat_report(current_setting('t.m')::bigint, 'spam');
select public.test_ok((select not hidden from public.chat_messages where id = current_setting('t.m')::bigint), 'the author reporting their own message changes nothing');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d2', true);
select public.chat_report(current_setting('t.m')::bigint, 'spam');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d3', true);
select public.chat_report(current_setting('t.m')::bigint, 'qopal');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040c2', true);
select public.chat_report(current_setting('t.m')::bigint, null);
reset role;
select public.test_ok((select hidden from public.chat_messages where id = current_setting('t.m')::bigint), '3 reports hide the message');
select public.test_ok((select count(*) >= 1 from public.notifications where kind = 'chat_report' and user_id = '00000000-0000-0000-0000-0000000040a1'), 'the admin is told about reports');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d2', true);
select public.test_ok((select count(*) = 0 from public.chat_messages where id = current_setting('t.m')::bigint), 'other students no longer see a hidden message');

-- mute and delete
select public.test_fails($$select public.chat_mute('00000000-0000-0000-0000-0000000040d1', 60)$$, 'a student cannot mute');
select public.test_fails($$select public.chat_delete(current_setting('t.m')::bigint)$$, 'a student cannot delete someone else''s message');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040c2', true);
select public.chat_mute('00000000-0000-0000-0000-0000000040d1', 60, 'Tınıshlanıń');
select public.chat_delete(current_setting('t.m')::bigint);
select public.test_ok((select deleted_at is not null and body = '…' from public.chat_messages where id = current_setting('t.m')::bigint), 'a teacher deletes a message in a topic room (text cleared)');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000040d1', true);
select public.test_fails($$select public.chat_send(current_setting('t.free')::bigint, 'men qaytıp keldim')$$, 'a muted student cannot write');

-- visitors: nothing
set role anon;
select public.test_fails($$select * from public.chat_messages$$, 'visitors cannot read messages');
select public.test_fails($$select public.chat_rooms_list()$$, 'visitors cannot list rooms');
reset role;
rollback;
