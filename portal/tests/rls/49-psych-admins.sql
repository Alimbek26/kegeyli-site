-- 49: psychologist section, admins read everything; an admin account may be the psychologist. Invented people only.
-- a1 admin (looks only) · a2 admin who is also the psychologist · c2 teacher · s1 student in 8-X
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000048a1', 'a48@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000048a2', 'b48@x', '{"full_name":"Admin Psixolog"}'),
  ('00000000-0000-0000-0000-0000000048c2', 'c48@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000048d1', 's48@x', '{"full_name":"Segizinshi Oqıwshı"}');
update public.profiles set role = 'admin' where id in ('00000000-0000-0000-0000-0000000048a1', '00000000-0000-0000-0000-0000000048a2');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000048c2';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000048d1';
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2048/2049', '2048-09-02', '2049-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2048/2049', '8-X', 8, 'X');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Segizinshi Oqıwshı', 2045, (select id from public.classes where name = '8-X'), '00000000-0000-0000-0000-0000000048d1', 't48:1');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000048a1', true);
insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000048a2');
select public.test_fails($$insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000048d1')$$, 'psych49: a student still cannot be the psychologist');

-- the admin who is the psychologist works like any psychologist
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000048a2', true);
select public.test_ok(public.psy_is_psy(), 'psych49: an admin account can be the psychologist');
select set_config('t.s', public.psy_slot_add(now() + interval '3 days', 30, 'Xana 1', 1)::text, true);
select set_config('t.slot', (select id::text from public.psy_slots where psy_id = '00000000-0000-0000-0000-0000000048a2' order by id desc limit 1), true);
insert into public.psy_notes (student_id, body) values ((select id from public.students where import_key = 't48:1'), 'Admin-psixolog jazıwı');
insert into public.psy_surveys (title, questions) values ('Sınaq 48', '[{"q":"Qalay?","t":"scale"}]');

-- a student books and asks anonymously
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000048d1', true);
select public.psy_book(current_setting('t.slot')::bigint, 'Sınaq tema');
select set_config('t.q', public.psy_ask('Atsız soraw 48 ushın', false)::text, true);

-- the other admin reads everything, writes nothing
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000048a1', true);
select public.test_ok(not public.psy_is_psy(), 'psych49: an admin not named is not the psychologist');
select public.test_ok((select student_name = 'Segizinshi Oqıwshı' and topic = 'Sınaq tema' from public.psy_slots where id = current_setting('t.slot')::bigint), 'psych49: the admin sees who booked');
select public.test_ok(exists (select 1 from public.psy_notes where body = 'Admin-psixolog jazıwı'), 'psych49: the admin reads notes');
select public.test_ok(exists (select 1 from public.psy_surveys where title = 'Sınaq 48'), 'psych49: the admin sees surveys');
select public.test_ok((select asker_name is null from public.psy_questions where id = current_setting('t.q')::bigint), 'psych49: an anonymous question stays anonymous for admins');
select public.test_fails($$select * from public.psy_question_owner$$, 'psych49: nobody can read who asked');
select public.test_fails($$insert into public.psy_notes (student_id, body) values ((select id from public.students where import_key = 't48:1'), 'x')$$, 'psych49: the admin cannot write notes');
update public.psy_notes set body = 'ózgertildi' where body = 'Admin-psixolog jazıwı';
delete from public.psy_notes where body = 'Admin-psixolog jazıwı';
select public.test_ok(exists (select 1 from public.psy_notes where body = 'Admin-psixolog jazıwı'), 'psych49: the admin cannot change or delete notes');
select public.test_fails($$select public.psy_answer(current_setting('t.q')::bigint, 'juwap')$$, 'psych49: the admin cannot answer questions');
select public.test_fails($$select public.psy_slot_add(now() + interval '5 days')$$, 'psych49: the admin cannot add times');
select public.test_fails($$insert into public.psy_surveys (title) values ('Admin sorawnaması')$$, 'psych49: the admin cannot make surveys');

-- teachers and students still see nothing
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000048c2', true);
select public.test_ok((select count(*) = 0 from public.psy_notes) and (select count(*) = 0 from public.psy_slots) and (select count(*) = 0 from public.psy_questions),
  'psych49: a teacher sees no notes, bookings or questions');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000048d1', true);
select public.test_ok((select count(*) = 0 from public.psy_notes) and (select count(*) = 0 from public.psy_slots), 'psych49: a student sees no notes or bookings');
reset role;
rollback;
