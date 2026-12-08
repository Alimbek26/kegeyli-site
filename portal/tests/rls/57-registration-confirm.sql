-- 57: a picked school record is joined only after the e-mail is confirmed. Invented people only. Rolled back.
begin;
reset role;
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2057/2058', '2057-09-02', '2058-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2057/2058', '9-Z', 9, 'Z');
insert into public.students (full_name, admission_year, current_class_id, import_key) values
  ('Tastıyıqova Gúlnaz', 2056, (select id from public.classes where name = '9-Z'), 't57:1'),
  ('Sınaqov Islam', 2056, (select id from public.classes where name = '9-Z'), 't57:2');
select set_config('t.s1', (select id::text from public.students where import_key = 't57:1'), true);
select set_config('t.s2', (select id::text from public.students where import_key = 't57:2'), true);

-- e-mail sign-up, not confirmed: profile made, record NOT taken, name stays in the list
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005701', 'a57@x',
  jsonb_build_object('full_name', 'x', 'class_name', '9-Z', 'requested_role', 'student', 'student_id', current_setting('t.s1')));
select public.test_ok((select full_name = 'Tastıyıqova Gúlnaz' and role = 'student' from public.profiles where id = '00000000-0000-0000-0000-000000005701'), 'unconfirmed: profile made with the record name');
select public.test_ok((select profile_id is null from public.students where id = current_setting('t.s1')::uuid), 'unconfirmed: record not joined yet');
select public.test_ok((select count(*) = 2 from public.reg_class_students('9-Z')), 'unconfirmed: the name stays in the class list');
-- confirming the e-mail joins it
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-000000005701';
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005701' from public.students where id = current_setting('t.s1')::uuid), 'confirmed: record joined');
select public.test_ok((select count(*) = 1 from public.reg_class_students('9-Z')), 'confirmed: the name leaves the list');

-- two unconfirmed sign-ups pick the same name: whoever confirms first gets it, the other keeps waiting
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000005702', 'b57@x', jsonb_build_object('full_name', 'y', 'class_name', '9-Z', 'requested_role', 'student', 'student_id', current_setting('t.s2'))),
  ('00000000-0000-0000-0000-000000005703', 'c57@x', jsonb_build_object('full_name', 'Prank Bala', 'class_name', '9-Z', 'requested_role', 'student', 'student_id', current_setting('t.s2')));
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-000000005702';
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005702' from public.students where id = current_setting('t.s2')::uuid), 'race: first to confirm gets the record');
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-000000005703';
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005702' from public.students where id = current_setting('t.s2')::uuid), 'race: a later confirm does not take it away');

-- typed name, unconfirmed: the name match (13) also waits for confirmation
insert into public.students (full_name, admission_year, current_class_id, import_key) values ('Kútiwshi Dana', 2056, (select id from public.classes where name = '9-Z'), 't57:3');
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005704', 'd57@x', '{"full_name":"Kútiwshi Dana","class_name":"9-Z","requested_role":"student"}');
select public.test_ok((select profile_id is null from public.students where import_key = 't57:3'), 'typed name: no link before confirmation');
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-000000005704';
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005704' from public.students where import_key = 't57:3'), 'typed name: linked by name after confirmation');

-- already confirmed at sign-up (like Google): joined at once
insert into public.students (full_name, admission_year, current_class_id, import_key) values ('Google Bala', 2056, (select id from public.classes where name = '9-Z'), 't57:4');
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values ('00000000-0000-0000-0000-000000005705', 'e57@gmail.com', now(),
  jsonb_build_object('class_name', '9-Z', 'requested_role', 'student', 'student_id', (select id::text from public.students where import_key = 't57:4')));
select public.test_ok((select profile_id = '00000000-0000-0000-0000-000000005705' from public.students where import_key = 't57:4'), 'confirmed at sign-up: joined at once');
rollback;
