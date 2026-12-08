-- 43: school psychologist. Invented people only. Everything is rolled back at the end.
-- a1 admin · p1 psychologist (teacher) · p2 second psychologist · c2 another teacher · s1, s2 students in 9-X, s3 in 5-X
begin;
reset role;
grant select on public.notifications to authenticated;   -- the local stand-in has no rules; lets the checks look at notices
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000043a1', 'a43@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000043b1', 'p43@x', '{"full_name":"Psixolog Mısal"}'),
  ('00000000-0000-0000-0000-0000000043b2', 'q43@x', '{"full_name":"Ekinshi Psixolog"}'),
  ('00000000-0000-0000-0000-0000000043c2', 'c43@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000043d1', 's43a@x', '{"full_name":"Birinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000043d2', 's43b@x', '{"full_name":"Ekinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000043d3', 's43c@x', '{"full_name":"Kishi Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000043a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000043b1', '00000000-0000-0000-0000-0000000043b2', '00000000-0000-0000-0000-0000000043c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000043d1', '00000000-0000-0000-0000-0000000043d2', '00000000-0000-0000-0000-0000000043d3');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2043/2044', '2043-09-02', '2044-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2043/2044', '9-X', 9, 'X'), ('2043/2044', '5-X', 5, 'X');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Birinshi Oqıwshı', 2040, (select id from public.classes where name = '9-X'), '00000000-0000-0000-0000-0000000043d1', 't43:1'),
  ('Ekinshi Oqıwshı', 2040, (select id from public.classes where name = '9-X'), '00000000-0000-0000-0000-0000000043d2', 't43:2'),
  ('Kishi Oqıwshı', 2042, (select id from public.classes where name = '5-X'), '00000000-0000-0000-0000-0000000043d3', 't43:3');

-- naming the psychologist: only the admin, only teacher accounts (an admin account can never be one)
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043c2', true);
select public.test_fails($$insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000043c2')$$, 'psych: a teacher cannot make themself the psychologist');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043a1', true);
select public.test_fails($$insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000043a1')$$, 'psych: an admin account cannot be the psychologist');
select public.test_fails($$insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000043d1')$$, 'psych: a student cannot be the psychologist');
insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000043b1'), ('00000000-0000-0000-0000-0000000043b2');

-- the psychologist opens times (3 weeks in a row)
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b1', true);
select public.test_ok(public.psy_is_psy(), 'psych: the named teacher is the psychologist');
select public.test_ok(public.psy_slot_add(now() + interval '2 days', 30, 'Room 12', 3) = 3, 'psych: slots for 3 weeks are made');
select public.test_ok(public.psy_slot_add(now() + interval '2 days', 30, 'Room 12', 1) = 0, 'psych: the same time is not made twice');
select public.test_fails($$select public.psy_slot_add(now() - interval '1 hour')$$, 'psych: a time in the past is refused');
select set_config('t.s1', (select min(id)::text from public.psy_slots where psy_id = '00000000-0000-0000-0000-0000000043b1'), true);

-- a student sees free times without names, books one; another student cannot take the same time
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d1', true);
select public.test_ok((select count(*) = 3 from public.psy_open_slots()), 'psych: a student sees the free times');
select public.test_ok((select count(*) = 0 from public.psy_slots), 'psych: a student cannot read the slots table (who booked)');
select public.psy_book(current_setting('t.s1')::bigint, 'Imtixan qorqınıshı');
select public.test_ok((select count(*) = 1 and min(status) = 'booked' from public.psy_my_talks()), 'psych: the booking is in "my talks"');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d2', true);
select public.test_fails($$select public.psy_book(current_setting('t.s1')::bigint)$$, 'psych: a booked time cannot be booked again');
select public.test_ok((select count(*) = 2 from public.psy_open_slots()), 'psych: the booked time is no longer free');
select public.test_ok((select count(*) = 0 from public.psy_my_talks()), 'psych: another student does not see the booking');
select public.test_fails($$select public.psy_cancel(current_setting('t.s1')::bigint)$$, 'psych: a student cannot cancel someone else''s talk');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043c2', true);
select public.test_fails($$select public.psy_book((select min(id) from public.psy_open_slots()))$$, 'psych: teachers do not book talks');

-- the psychologist sees who booked; the notice carries no name
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b1', true);
select public.test_ok((select student_name = 'Birinshi Oqıwshı' and student_class = '9-X' and topic = 'Imtixan qorqınıshı'
  from public.psy_slots where id = current_setting('t.s1')::bigint), 'psych: the psychologist sees the name, class and topic');
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000043b1' and kind = 'psy_booked'
  and title not like '%Oqıwshı%' and body is null), 'psych: the booking notice has a time, no name');
select public.test_fails($$select public.psy_slot_set(current_setting('t.s1')::bigint, 'done')$$, 'psych: a talk cannot be marked done before its time');
reset role;
update public.psy_slots set starts_at = now() - interval '1 hour' where id = current_setting('t.s1')::bigint;   -- the day of the talk has come
set role authenticated;
select public.psy_slot_set(current_setting('t.s1')::bigint, 'done');

-- notes: only the writer reads them; not the admin, not the second psychologist, not a teacher
insert into public.psy_notes (student_id, body, topic) values ((select id from public.students where import_key = 't43:1'), 'Mısal jazıw', 'stress');
select public.test_ok((select student_name = 'Birinshi Oqıwshı' and student_class = '9-X' and psy_id = '00000000-0000-0000-0000-0000000043b1'
  from public.psy_notes), 'psych: a note keeps the pupil and its writer');
insert into public.psy_notes (psy_id, student_id, body) values ('00000000-0000-0000-0000-0000000043b2', (select id from public.students where import_key = 't43:2'), 'x');
select public.test_ok((select count(*) = 2 and bool_and(psy_id = '00000000-0000-0000-0000-0000000043b1') from public.psy_notes), 'psych: a note cannot be written in another name');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b2', true);
select public.test_ok((select count(*) = 0 from public.psy_notes), 'psych: the second psychologist does not see the first one''s notes');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043a1', true);
select public.test_ok((select count(*) = 0 from public.psy_notes), 'psych: the admin does not see notes');
select public.test_ok((select count(*) = 0 from public.psy_slots), 'psych: the admin does not see who booked');
select public.test_ok((public.psy_stats()->>'talks_done')::int = 1 and public.psy_stats()::text not like '%Oqıwshı%', 'psych: the admin sees totals without names');
update public.psy_notes set body = 'changed';
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043c2', true);
select public.test_ok((select count(*) = 0 from public.psy_notes), 'psych: a teacher does not see notes');
select public.test_fails($$select public.psy_stats()$$, 'psych: a teacher cannot read the totals');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b1', true);
select public.test_ok((select count(*) = 1 from public.psy_notes where body = 'Mısal jazıw'), 'psych: nobody else could change the note');

-- question box: anonymous questions carry no name; the answer comes back to the asker only
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d2', true);
select set_config('t.q1', public.psy_ask('Men ushın bul jasırın soraw', false)::text, true);
select set_config('t.q2', public.psy_ask('Atım menen soraw beremen', true)::text, true);
select public.test_fails($$select * from public.psy_question_owner$$, 'psych: nobody can read who asked');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b1', true);
select public.test_ok((select asker_name is null and asker_class is null from public.psy_questions where id = current_setting('t.q1')::bigint),
  'psych: an anonymous question shows no name to the psychologist');
select public.test_ok((select asker_name = 'Ekinshi Oqıwshı' and asker_class = '9-X' from public.psy_questions where id = current_setting('t.q2')::bigint),
  'psych: a named question shows the name and class');
select public.test_ok((select count(*) = 2 from public.notifications where kind = 'psy_question' and user_id = '00000000-0000-0000-0000-0000000043b1' and body is null),
  'psych: the psychologist is told, without the text');
select public.psy_answer(current_setting('t.q1')::bigint, 'Jawap mısalı');
reset role;
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000043d2' and kind = 'psy_answer' and body is null),
  'psych: the anonymous asker is told an answer came');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d1', true);
select public.test_ok((select count(*) = 0 from public.psy_my_questions()) and (select count(*) = 0 from public.psy_questions),
  'psych: another student sees neither the questions nor the answers');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d2', true);
select public.test_ok((select answer = 'Jawap mısalı' and not seen from public.psy_my_questions() where id = current_setting('t.q1')::bigint),
  'psych: the asker reads the answer');
select public.psy_seen();
select public.test_ok((select bool_and(seen) from public.psy_my_questions() where answer is not null), 'psych: answers are marked as read');

-- surveys: only the grades chosen, one answer each, anonymous answers keep no name
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b1', true);
select public.test_fails($$insert into public.psy_surveys (title, questions) values ('Jaman', '[{"q":"?","t":"choice","o":["a"]}]')$$, 'psych: a choice question needs 2+ options');
insert into public.psy_surveys (title, questions, grades) values ('Stress 9', '[{"q":"Sabaqlar awır ma?","t":"scale"},{"q":"Ne járdem beredi?","t":"choice","o":["Sport","Kitap","Dos"]},{"q":"Pikiriń","t":"text"}]', '{9}');
select set_config('t.v1', (select id::text from public.psy_surveys where title = 'Stress 9'), true);
select public.test_ok(public.psy_survey_open(current_setting('t.v1')::bigint) = 2, 'psych: opening a survey tells the 2 students of grade 9');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d3', true);
select public.test_ok((select count(*) = 0 from public.psy_survey_list()), 'psych: a grade-5 pupil does not see a grade-9 survey');
select public.test_fails($$select public.psy_survey_submit(current_setting('t.v1')::bigint, '[3, 0, null]')$$, 'psych: and cannot answer it');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d1', true);
select public.test_ok((select count(*) = 1 from public.psy_survey_list()), 'psych: a grade-9 pupil sees the survey');
select public.test_fails($$select public.psy_survey_submit(current_setting('t.v1')::bigint, '[7, 0, null]')$$, 'psych: a scale answer must be 1 to 5');
select public.test_fails($$select public.psy_survey_submit(current_setting('t.v1')::bigint, '[3, 5, null]')$$, 'psych: an unknown option is refused');
select public.test_fails($$select public.psy_survey_submit(current_setting('t.v1')::bigint, '[null, null, null]')$$, 'psych: an empty answer is refused');
select public.psy_survey_submit(current_setting('t.v1')::bigint, '[4, 1, "Jaqsı"]');
select public.test_fails($$select public.psy_survey_submit(current_setting('t.v1')::bigint, '[2, 0, null]')$$, 'psych: a second answer is refused');
select public.test_ok((select count(*) = 0 from public.psy_survey_list()), 'psych: an answered survey leaves the list');
select public.test_ok((select count(*) = 0 from public.psy_answers), 'psych: students cannot read answers');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043b1', true);
select public.test_ok((select student_id is null and student_name is null and class_name = '9-X' and grade = 9 from public.psy_answers),
  'psych: an anonymous answer keeps only the class');
select public.test_fails($$update public.psy_surveys set questions = '[{"q":"Basqa","t":"text"}]' where id = current_setting('t.v1')::bigint$$, 'psych: questions cannot change after answers');

-- visitors: nothing
set role anon;
select public.test_fails($$select * from public.psy_slots$$, 'psych: visitors cannot read slots');
select public.test_fails($$select public.psy_open_slots()$$, 'psych: visitors cannot list free times');
reset role;
rollback;
