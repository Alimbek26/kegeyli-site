-- 64: meetings with the school counsellor. Invented people only. Everything is rolled back at the end.
-- a1 admin (also the counsellor) · a2 second admin · c1 teacher · s1, s2 students in 11-Y · s3 graduated pupil
begin;
reset role;
grant select on public.notifications to authenticated;   -- the local stand-in has no rules; lets the checks look at notices
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000061a1', 'a61@x', '{"full_name":"Maslahatshı Mısal"}'),
  ('00000000-0000-0000-0000-0000000061a2', 'b61@x', '{"full_name":"Ekinshi Admin"}'),
  ('00000000-0000-0000-0000-0000000061c1', 'c61@x', '{"full_name":"Muǵallim Mısal"}'),
  ('00000000-0000-0000-0000-0000000061d1', 's61a@x', '{"full_name":"Birinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000061d2', 's61b@x', '{"full_name":"Ekinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000061d3', 's61c@x', '{"full_name":"Pitkergen Oqıwshı"}');
update public.profiles set role = 'admin' where id in ('00000000-0000-0000-0000-0000000061a1', '00000000-0000-0000-0000-0000000061a2');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000061c1';
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000061d1', '00000000-0000-0000-0000-0000000061d2', '00000000-0000-0000-0000-0000000061d3');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2061/2062', '2061-09-02', '2062-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2061/2062', '11-Y', 11, 'Y');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key, status) values
  ('Birinshi Oqıwshı', 2055, (select id from public.classes where name = '11-Y'), '00000000-0000-0000-0000-0000000061d1', 't61:1', 'studying'),
  ('Ekinshi Oqıwshı', 2055, (select id from public.classes where name = '11-Y'), '00000000-0000-0000-0000-0000000061d2', 't61:2', 'studying'),
  ('Pitkergen Oqıwshı', 2050, null, '00000000-0000-0000-0000-0000000061d3', 't61:3', 'graduated');

-- naming the counsellor: only an admin; teachers and admins can be one, students cannot
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061c1', true);
select public.test_fails($$insert into public.cns_staff (profile_id) values ('00000000-0000-0000-0000-0000000061c1')$$, 'counsel: a teacher cannot make themself the counsellor');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061a1', true);
select public.test_fails($$insert into public.cns_staff (profile_id) values ('00000000-0000-0000-0000-0000000061d1')$$, 'counsel: a student cannot be the counsellor');
insert into public.cns_staff (profile_id, room) values ('00000000-0000-0000-0000-0000000061a1', 'Room 7');
select public.test_ok(public.cns_is(), 'counsel: the admin named as counsellor is the counsellor');

-- free times for 2 weeks
select public.test_ok(public.cns_slot_add(now() + interval '2 days', 20, 'Room 7', 2) = 2, 'counsel: times for 2 weeks are made');
select public.test_ok(public.cns_slot_add(now() + interval '2 days', 20, null, 1) = 0, 'counsel: the same time is not made twice');
select public.test_fails($$select public.cns_slot_add(now() - interval '1 hour')$$, 'counsel: a time in the past is refused');
select set_config('t.s1', (select min(id)::text from public.cns_slots), true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061c1', true);
select public.test_fails($$select public.cns_slot_add(now() + interval '3 days')$$, 'counsel: a teacher who is not the counsellor cannot open times');

-- a student books; the time leaves the list; another student cannot take it
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d1', true);
select public.test_ok((select count(*) = 2 from public.cns_open_slots()), 'counsel: a student sees the free times');
select public.test_ok((select count(*) = 0 from public.cns_slots), 'counsel: a student cannot read the table (who booked)');
select public.test_fails($$select public.cns_book(current_setting('t.s1')::bigint, 'weird')$$, 'counsel: an unknown topic is refused');
select public.cns_book(current_setting('t.s1')::bigint, 'uni', 'SAT hám grant');
select public.test_ok((select count(*) = 1 and min(status) = 'booked' and min(kind) = 'uni' from public.cns_my_meetings()), 'counsel: the booking is in "my meetings"');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d2', true);
select public.test_fails($$select public.cns_book(current_setting('t.s1')::bigint)$$, 'counsel: a booked time cannot be booked again');
select public.test_ok((select count(*) = 1 from public.cns_open_slots()), 'counsel: the booked time is no longer free');
select public.test_ok((select count(*) = 0 from public.cns_my_meetings()), 'counsel: another student does not see the booking');
select public.test_fails($$select public.cns_cancel(current_setting('t.s1')::bigint)$$, 'counsel: a student cannot cancel someone else''s meeting');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d3', true);
select public.test_fails($$select public.cns_book((select min(id) from public.cns_open_slots()))$$, 'counsel: a graduated pupil does not book (no studying record)');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061c1', true);
select public.test_fails($$select public.cns_book((select min(id) from public.cns_open_slots()))$$, 'counsel: teachers do not book');

-- the counsellor and other admins see who booked; the notice carries a time only
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061a1', true);
select public.test_ok((select student_name = 'Birinshi Oqıwshı' and student_class = '11-Y' and topic = 'SAT hám grant'
  from public.cns_slots where id = current_setting('t.s1')::bigint), 'counsel: the counsellor sees name, class and topic');
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000061a1' and kind = 'cs_booked'
  and title not like '%Oqıwshı%' and body is null), 'counsel: the booking notice has a time, no name');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061a2', true);
select public.test_ok((select count(*) = 2 from public.cns_slots), 'counsel: another admin reads the meetings');
select public.test_fails($$select public.cns_slot_set(current_setting('t.s1')::bigint, 'done')$$, 'counsel: an admin who is not the counsellor cannot mark meetings');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061c1', true);
select public.test_ok((select count(*) = 0 from public.cns_slots), 'counsel: a teacher reads no meetings');

-- no direct writes, even for the counsellor
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061a1', true);
select public.test_fails($$update public.cns_slots set status = 'done' where id = current_setting('t.s1')::bigint$$, 'counsel: no direct update of a meeting');
select public.test_fails($$insert into public.cns_slots (cns_id, starts_at) values ('00000000-0000-0000-0000-0000000061a1', now() + interval '9 days')$$, 'counsel: no direct insert');
select public.test_fails($$select public.cns_slot_set(current_setting('t.s1')::bigint, 'done')$$, 'counsel: a meeting cannot be marked done before its time');
select public.test_fails($$select public.cns_set_steps(current_setting('t.s1')::bigint, 'x')$$, 'counsel: next steps only after a meeting that took place');
select public.test_fails($$select public.cns_slot_set(current_setting('t.s1')::bigint, 'delete')$$, 'counsel: a booked time cannot be deleted');

-- at most 2 upcoming bookings per student
select public.cns_slot_add(now() + interval '4 days', 20, null, 1);
select public.cns_slot_add(now() + interval '5 days', 20, null, 1);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d1', true);
select public.cns_book((select min(id) from public.cns_open_slots()), 'career');
select public.test_fails($$select public.cns_book((select min(id) from public.cns_open_slots()), 'exams')$$, 'counsel: a third upcoming booking is refused');

-- the student cancels their own: the time is free again and the counsellor is told
select set_config('t.s2', (select max(id)::text from public.cns_my_meetings() where status = 'booked'), true);
select public.cns_cancel(current_setting('t.s2')::bigint);
select public.test_ok((select count(*) = 0 from public.cns_my_meetings() where id = current_setting('t.s2')::bigint),
  'counsel: after cancelling, the meeting is no longer in the student''s list');
reset role;
select public.test_ok((select status = 'open' and student_profile is null and topic is null from public.cns_slots where id = current_setting('t.s2')::bigint),
  'counsel: a cancelled booking becomes a free time with no name left');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'cs_cancelled' and user_id = '00000000-0000-0000-0000-0000000061a1'),
  'counsel: the counsellor is told about the cancellation');

-- the counsellor cancels a booking with a reason: the student is told, the time opens again
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d2', true);
select public.cns_book((select min(id) from public.cns_open_slots() where starts_at > now() + interval '3 days'), 'docs');
select set_config('t.s3', (select max(id)::text from public.cns_my_meetings()), true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061a1', true);
select public.cns_cancel(current_setting('t.s3')::bigint, 'Seminar', true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d2', true);
select public.test_ok((select status = 'cancelled' and cancel_note = 'Seminar' from public.cns_my_meetings() where id = current_setting('t.s3')::bigint),
  'counsel: the student sees the cancellation and the reason');
select public.test_ok((select count(*) >= 1 from public.cns_open_slots() where starts_at = (select starts_at from public.cns_my_meetings() where id = current_setting('t.s3')::bigint)),
  'counsel: the same time is free again');
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'cs_cancelled' and user_id = '00000000-0000-0000-0000-0000000061d2' and body = 'Seminar'),
  'counsel: the student gets a notice with the reason');

-- after the time: done, then next steps the student reads
update public.cns_slots set starts_at = now() - interval '1 hour' where id = current_setting('t.s1')::bigint;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061a1', true);
select public.cns_slot_set(current_setting('t.s1')::bigint, 'done');
select public.cns_set_steps(current_setting('t.s1')::bigint, 'IELTS 6.5 ushın Mart sınaǵına jazıl');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d1', true);
select public.test_ok((select status = 'done' and next_steps like 'IELTS%' from public.cns_my_meetings() where id = current_setting('t.s1')::bigint),
  'counsel: the student reads the next steps');
select public.test_fails($$select public.cns_cancel(current_setting('t.s1')::bigint)$$, 'counsel: a past meeting cannot be cancelled by the student');
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'cs_steps' and user_id = '00000000-0000-0000-0000-0000000061d1'),
  'counsel: the student gets a notice about the next steps');

-- a removed counsellor's free times disappear for students
delete from public.cns_staff where profile_id = '00000000-0000-0000-0000-0000000061a1';
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000061d2', true);
select public.test_ok((select count(*) = 0 from public.cns_open_slots()), 'counsel: no free times without a counsellor');

-- visitors: nothing
set role anon;
select public.test_fails($$select * from public.cns_slots$$, 'counsel: visitors cannot read meetings');
select public.test_fails($$select public.cns_open_slots()$$, 'counsel: visitors cannot list free times');
reset role;
rollback;
