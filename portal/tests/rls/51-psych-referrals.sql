-- 51: teacher referrals to the psychologist + invitations. Invented people only. Everything is rolled back.
-- a1 admin · p1 psychologist (teacher) · c1 class teacher of 6-X · c2 another teacher · s1, s2 students in 6-X
begin;
reset role;
grant select on public.notifications to authenticated;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000050a1', 'a50@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000050b1', 'p50@x', '{"full_name":"Psixolog Mısal"}'),
  ('00000000-0000-0000-0000-0000000050c1', 'c50@x', '{"full_name":"Klass Basshısı"}'),
  ('00000000-0000-0000-0000-0000000050c2', 'd50@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000050d1', 's50a@x', '{"full_name":"Altınshı Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000050d2', 's50b@x', '{"full_name":"Basqa Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000050a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000050b1', '00000000-0000-0000-0000-0000000050c1', '00000000-0000-0000-0000-0000000050c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000050d1', '00000000-0000-0000-0000-0000000050d2');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2050/2051', '2050-09-02', '2051-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2050/2051', '6-X', 6, 'X');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000050c1', (select id from public.classes where name = '6-X'), 'head');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Altınshı Oqıwshı', 2048, (select id from public.classes where name = '6-X'), '00000000-0000-0000-0000-0000000050d1', 't50:1'),
  ('Basqa Oqıwshı', 2048, (select id from public.classes where name = '6-X'), '00000000-0000-0000-0000-0000000050d2', 't50:2');
insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000050b1');
select set_config('t.st1', (select id::text from public.students where import_key = 't50:1'), true);

-- the class teacher sees their class with an empty search, and refers a pupil
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050c1', true);
select public.test_ok((select count(*) = 2 and bool_and(mine) from public.psy_ref_students('')), 'ref: an empty search lists the teacher''s own class');
select public.test_ok((select count(*) >= 1 from public.psy_ref_students('altınshı')), 'ref: a teacher finds a pupil by name');
select set_config('t.r1', public.psy_refer(current_setting('t.st1')::uuid, array['mood', 'grades', 'mood'], 'urgent', 'Sońǵı hápte kewilsiz', true)::text, true);
select public.test_ok((select student_name = 'Altınshı Oqıwshı' and student_class = '6-X' and concerns = array['grades', 'mood'] and urgency = 'urgent' and student_knows
  from public.psy_referrals where id = current_setting('t.r1')::bigint), 'ref: the referral keeps the pupil, class, concerns (no doubles), urgency');
select public.test_fails($$select public.psy_refer(current_setting('t.st1')::uuid, array['mood'])$$, 'ref: the same teacher cannot refer the same pupil twice while it is open');
select public.test_fails($$select public.psy_refer((select id from public.students where import_key = 't50:2'), array['dragons'])$$, 'ref: unknown concerns are refused');
select public.test_fails($$select public.psy_refer((select id from public.students where import_key = 't50:2'), array[]::text[])$$, 'ref: at least one concern');
select public.test_fails($$insert into public.psy_referrals (student_id, concerns) values (current_setting('t.st1')::uuid, array['mood'])$$, 'ref: no writing past the functions');
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000050b1' and kind = 'psy_referral'
  and body is null and title not like '%Oqıwshı%'), 'ref: the psychologist is told, without the name or the text');
set role authenticated;

-- another teacher sees nothing of it; students cannot refer and see nothing
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050c2', true);
select public.test_ok((select count(*) = 0 from public.psy_referrals), 'ref: another teacher does not see the referral');
select public.test_fails($$select public.psy_ref_set(current_setting('t.r1')::bigint, 'closed')$$, 'ref: a teacher cannot handle referrals');
select public.psy_refer(current_setting('t.st1')::uuid, array['conflict'], 'normal', null, false);   -- a second teacher may refer the same pupil
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050d2', true);
select public.test_ok((select count(*) = 0 from public.psy_referrals), 'ref: a student sees no referrals');
select public.test_fails($$select public.psy_refer(current_setting('t.st1')::uuid, array['mood'])$$, 'ref: a student cannot refer');
select public.test_ok((select count(*) = 0 from public.psy_ref_students('oqıwshı')), 'ref: a student cannot search pupils');

-- the psychologist sees both, opens one, invites the pupil, closes it with a reply
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050b1', true);
select public.test_ok((select count(*) = 2 from public.psy_referrals), 'ref: the psychologist sees every referral');
select public.psy_ref_set(current_setting('t.r1')::bigint, 'seen');
select set_config('t.slot', public.psy_invite(current_setting('t.st1')::uuid, now() + interval '1 day', 40, 'Xana 3', current_setting('t.r1')::bigint)::text, true);
select public.test_ok((select status = 'booked' and student_name = 'Altınshı Oqıwshı' and minutes = 40 from public.psy_slots where id = current_setting('t.slot')::bigint),
  'ref: the invitation is a booked talk');
select public.test_ok((select status = 'working' and slot_id = current_setting('t.slot')::bigint from public.psy_referrals where id = current_setting('t.r1')::bigint),
  'ref: the referral moves to "working" and remembers the talk');
select public.test_fails($$select public.psy_invite(current_setting('t.st1')::uuid, now() - interval '1 hour')$$, 'ref: an invitation in the past is refused');
select public.psy_ref_set(current_setting('t.r1')::bigint, 'closed', 'Sóylestik, hámmesi jaqsı. Rahmet!');
reset role;
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000050d1' and kind = 'psy_invite'), 'ref: the pupil gets the invitation');
select public.test_ok((select count(*) >= 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000050c1' and kind = 'psy_referral_update' and body is null),
  'ref: the teacher is told about progress, without text');
set role authenticated;

-- the pupil sees the invitation in "my talks"
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050d1', true);
select public.test_ok((select count(*) = 1 from public.psy_my_talks() where status = 'booked'), 'ref: the invitation is in the pupil''s talks');

-- the teacher reads status and reply; cannot withdraw any more
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050c1', true);
select public.test_ok((select status = 'closed' and reply like 'Sóylestik%' from public.psy_referrals where id = current_setting('t.r1')::bigint), 'ref: the teacher sees status and reply');
select public.test_fails($$select public.psy_ref_withdraw(current_setting('t.r1')::bigint)$$, 'ref: a referral already handled cannot be withdrawn');
select set_config('t.r2', public.psy_refer(current_setting('t.st1')::uuid, array['absence'])::text, true);   -- closed one does not block a new one
select public.psy_ref_withdraw(current_setting('t.r2')::bigint);
select public.test_ok((select status = 'withdrawn' from public.psy_referrals where id = current_setting('t.r2')::bigint), 'ref: a new referral can be withdrawn');

-- the admin reads everything, cannot handle, totals count referrals
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050a1', true);
select public.test_ok((select count(*) = 3 from public.psy_referrals), 'ref: the admin reads every referral');
select public.test_fails($$select public.psy_ref_set(current_setting('t.r1')::bigint, 'new')$$, 'ref: the admin cannot handle referrals');
select public.test_ok((public.psy_stats()->>'referrals_open')::int = 1, 'ref: totals count open referrals');
reset role;
rollback;
