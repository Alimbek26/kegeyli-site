-- 148 page use + 149 parent Telegram. Invented people only. Everything is rolled back at the end.
-- Runs on the 147 copy (kq_par) after 147, 148, 149 and a stand-in telegram_link_codes (run.sh makes them).
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000149a01', 'a149@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000149d01', 's149@x', '{"full_name":"Sınaq Oqıwshı"}'),
  ('00000000-0000-0000-0000-000000149e01', 'p149@x', '{"full_name":"Sınaq Ata"}'),
  ('00000000-0000-0000-0000-000000149e02', 'q149@x', '{"full_name":"Basqa Ata"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000149a01';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-000000149d01';
update public.profiles set role = 'parent' where id in ('00000000-0000-0000-0000-000000149e01', '00000000-0000-0000-0000-000000149e02');
update public.academic_years set is_current = false;
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2149/2150', '2149-09-02', '2150-05-25', true);
insert into public.classes (year_id, name, grade, letter) values ('2149/2150', '7-Q', 7, 'Q');
insert into public.students (id, full_name, current_class_id) values
  ('00000000-0000-0000-0000-000000149b01', 'Sınaqov Aziz', (select id from public.classes where name = '7-Q')),
  ('00000000-0000-0000-0000-000000149b02', 'Sınaqova Lola', (select id from public.classes where name = '7-Q'));
insert into public.pj_journals (id, class_id, class_name, subject) values (914901, (select id from public.classes where name = '7-Q'), '7-Q', 'Matematika');
insert into public.pj_lessons (id, journal_id, date, max_score) values (914911, 914901, current_date, 10), (914912, 914901, current_date - 10, 10);
insert into public.pj_students (piima_id, class_id, full_name, student_id) values
  (914921, (select id from public.classes where name = '7-Q'), 'Sınaqov Aziz', '00000000-0000-0000-0000-000000149b01'),
  (914922, (select id from public.classes where name = '7-Q'), 'Sınaqova Lola', '00000000-0000-0000-0000-000000149b02');
insert into public.pj_marks (lesson_id, piima_student_id, grade, absent) values (914911, 914921, '9', false), (914912, 914921, '3', false), (914911, 914922, null, true);
insert into public.parent_links (parent_id, student_id) values
  ('00000000-0000-0000-0000-000000149e01', '00000000-0000-0000-0000-000000149b01'),
  ('00000000-0000-0000-0000-000000149e02', '00000000-0000-0000-0000-000000149b02');
update public.parent_settings set "on" = true, tg = false;
insert into public.telegram_links (profile_id, chat_id) values ('00000000-0000-0000-0000-000000149e01', 914901);

-- 149: switch off = no messages
select public.test_ok(public.parent_day_notices() = 0, 'parent telegram: switch off = no messages');
update public.parent_settings set tg = true;
-- only the parent with Telegram gets one message, about their own child, with today's grade and not the 10-day-old one
select public.test_ok(public.parent_day_notices() = 1, 'parent telegram: one message for the parent with Telegram');
select public.test_ok((select count(*) from public.notifications where user_id = '00000000-0000-0000-0000-000000149e02') = 0, 'parent telegram: no Telegram = no message');
select public.test_ok((select body from public.notifications where user_id = '00000000-0000-0000-0000-000000149e01' and kind = 'par_day') like '%Matematika: 9%', 'parent telegram: the message has the subject and grade');
select public.test_ok((select body from public.notifications where user_id = '00000000-0000-0000-0000-000000149e01' and kind = 'par_day') not like '%: 3%', 'parent telegram: old lessons are not sent');
select public.test_ok((select title || body from public.notifications where user_id = '00000000-0000-0000-0000-000000149e01' and kind = 'par_day') not like '%Lola%', 'parent telegram: never another pupil');
select public.test_ok(public.parent_day_notices() = 0, 'parent telegram: the same day is never sent twice');
-- the job and the switch are not for anyone else
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000149e01', true);
select public.test_fails($$select public.parent_day_notices()$$, 'parent telegram: a parent cannot run the daily job');
select public.test_fails($$select public.parent_tg_set_on(false)$$, 'parent telegram: a parent cannot change the switch');
select public.test_ok((public.parent_tg_state() ->> 'linked')::boolean, 'parent telegram: the parent sees that Telegram is linked');
select public.parent_tg_off();
select public.test_ok(not (public.parent_tg_state() ->> 'linked')::boolean, 'parent telegram: the parent can stop the messages');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000149d01', true);
select public.test_fails($$select public.parent_tg_code()$$, 'parent telegram: a pupil cannot get a parent code');

-- 148: page use stores no person, pupils cannot read it, admins can
select public.pu_hit('dashboard'); select public.pu_hit('dashboard'); select public.pu_hit('../bad');
select public.test_fails($$select * from public.pu_counts$$, 'page use: nobody reads the table');
select public.test_fails($$select * from public.pu_stats(30)$$, 'page use: a pupil cannot read the numbers');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000149a01', true);
select public.test_ok((select opens from public.pu_stats(30) where page = 'dashboard' and role = 'student') = 2, 'page use: admin sees 2 opens by students');
select public.test_ok(not exists (select 1 from public.pu_stats(30) where page like '%bad%'), 'page use: a strange page name is not saved');
reset role;
select public.test_ok((select count(*) from information_schema.columns where table_name = 'pu_counts' and column_name in ('user_id', 'profile_id')) = 0, 'page use: no person column');
rollback;
