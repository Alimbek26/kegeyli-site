-- 55: watch list, group sessions, parents' requests. Invented people only. Everything is rolled back.
-- a1 admin · p1 psychologist · c2 teacher · s1 (9-Y), s2 (9-Y), s3 (5-Y) students
begin;
reset role;
grant select on public.notifications to authenticated;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000054a1', 'a54@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000054b1', 'p54@x', '{"full_name":"Psixolog Mısal"}'),
  ('00000000-0000-0000-0000-0000000054c2', 'c54@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000054d1', 's54a@x', '{"full_name":"Toǵızınshı Bir"}'),
  ('00000000-0000-0000-0000-0000000054d2', 's54b@x', '{"full_name":"Toǵızınshı Eki"}'),
  ('00000000-0000-0000-0000-0000000054d3', 's54c@x', '{"full_name":"Besinshi Bir"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000054a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000054b1', '00000000-0000-0000-0000-0000000054c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000054d1', '00000000-0000-0000-0000-0000000054d2', '00000000-0000-0000-0000-0000000054d3');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2054/2055', '2054-09-02', '2055-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2054/2055', '9-Y', 9, 'Y'), ('2054/2055', '5-Y', 5, 'Y');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Toǵızınshı Bir', 2050, (select id from public.classes where name = '9-Y'), '00000000-0000-0000-0000-0000000054d1', 't54:1'),
  ('Toǵızınshı Eki', 2050, (select id from public.classes where name = '9-Y'), '00000000-0000-0000-0000-0000000054d2', 't54:2'),
  ('Besinshi Bir', 2053, (select id from public.classes where name = '5-Y'), '00000000-0000-0000-0000-0000000054d3', 't54:3');
insert into public.psy_staff (profile_id) values ('00000000-0000-0000-0000-0000000054b1');
select set_config('t.s1', (select id::text from public.students where import_key = 't54:1'), true);
select set_config('t.s2', (select id::text from public.students where import_key = 't54:2'), true);
select set_config('t.s3', (select id::text from public.students where import_key = 't54:3'), true);

-- ===== watch list =====
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b1', true);
select set_config('t.w1', public.psy_watch_set(current_setting('t.s1')::uuid, 'support', 'Imtixan aldında qáweter', public.psy_today() + 7)::text, true);
select public.test_ok(public.psy_watch_set(current_setting('t.s1')::uuid, 'priority', 'Kúsheydi', public.psy_today())::text = current_setting('t.w1'),
  'watch: setting the same pupil again changes the one row');
select public.test_ok((select level = 'priority' and student_class = '9-Y' from public.psy_watch where id = current_setting('t.w1')::bigint), 'watch: level and class saved');
select public.test_fails($$select public.psy_watch_set(current_setting('t.s2')::uuid, 'panic')$$, 'watch: unknown level refused');
select public.test_fails($$select public.psy_watch_set(current_setting('t.s2')::uuid, 'watch', null, public.psy_today() - 1)$$, 'watch: date in the past refused');
reset role;
select set_config('t.due', public.psy_watch_remind()::text, true);
select public.test_ok(current_setting('t.due')::int >= 1 and exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000054b1' and kind = 'psy_watch_due' and body is null),
  'watch: the daily notice counts due checks, no names');
set role authenticated;
select public.psy_watch_checked(current_setting('t.w1')::bigint, public.psy_today() + 14);
select public.test_ok((select last_check = public.psy_today() and check_on = public.psy_today() + 14 from public.psy_watch where id = current_setting('t.w1')::bigint), 'watch: check saved, next date set');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054c2', true);
select public.test_ok((select count(*) = 0 from public.psy_watch), 'watch: a teacher sees nothing');
select public.test_fails($$select public.psy_watch_set(current_setting('t.s2')::uuid)$$, 'watch: a teacher cannot add');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054d1', true);
select public.test_ok((select count(*) = 0 from public.psy_watch), 'watch: the pupil does not see that they are on the list');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054a1', true);
select public.test_ok((select count(*) = 1 from public.psy_watch), 'watch: the admin reads the list');
select public.test_fails($$select public.psy_watch_close(current_setting('t.w1')::bigint)$$, 'watch: the admin cannot close');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b1', true);
select public.psy_watch_close(current_setting('t.w1')::bigint, 'Jaqsılandı');
select set_config('t.w2', public.psy_watch_set(current_setting('t.s1')::uuid)::text, true);
select public.test_ok(current_setting('t.w2') <> current_setting('t.w1'), 'watch: after closing, a new row starts (history kept)');

-- ===== groups =====
insert into public.psy_groups (title, grades, starts_at, minutes, place, seats) values ('  Imtixan stressi  ', '{9}', now() + interval '2 days', 45, 'Zal', 1);
select set_config('t.g', (select id::text from public.psy_groups where title = 'Imtixan stressi'), true);
select public.test_fails($$insert into public.psy_groups (title, starts_at) values ('Ótken', now() - interval '1 day')$$, 'groups: a time in the past refused');
select public.test_ok(public.psy_group_announce(current_setting('t.g')::bigint) = 2, 'groups: announcing tells the 2 pupils of grade 9');
select public.test_fails($$select public.psy_group_announce(current_setting('t.g')::bigint)$$, 'groups: announce only once');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054d3', true);
select public.test_ok((select count(*) = 0 from public.psy_groups_open()), 'groups: a grade-5 pupil does not see a grade-9 session');
select public.test_fails($$select public.psy_group_join(current_setting('t.g')::bigint)$$, 'groups: and cannot join it');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054d1', true);
select public.test_ok((select taken = 0 and seats = 1 and not joined from public.psy_groups_open()), 'groups: a grade-9 pupil sees free seats');
select public.psy_group_join(current_setting('t.g')::bigint);
select public.test_ok((select joined and taken = 1 from public.psy_groups_open()), 'groups: joined');
select public.test_ok((select count(*) = 0 from public.psy_group_members), 'groups: pupils cannot read the member list');
update public.psy_groups set seats = 50;   -- the rules hide the rows: nothing changes (checked below)
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054d2', true);
select public.test_fails($$select public.psy_group_join(current_setting('t.g')::bigint)$$, 'groups: no free seats');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054d1', true);
select public.psy_group_leave(current_setting('t.g')::bigint);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b1', true);
select public.test_ok((select count(*) = 0 from public.psy_group_members), 'groups: leaving frees the seat');
select public.test_ok((select seats = 1 from public.psy_groups where id = current_setting('t.g')::bigint), 'groups: pupils cannot change sessions');
update public.psy_groups set seats = 3 where id = current_setting('t.g')::bigint;
select public.psy_group_add(current_setting('t.g')::bigint, current_setting('t.s2')::uuid);
select public.test_ok((select added_by_psy and student_class = '9-Y' from public.psy_group_members where student_id = current_setting('t.s2')::uuid), 'groups: the psychologist adds a pupil');
select public.test_fails($$select public.psy_group_mark(current_setting('t.g')::bigint, current_setting('t.s2')::uuid, true)$$, 'groups: attendance only when it starts');
select public.test_fails($$update public.psy_groups set seats = 0 where id = current_setting('t.g')::bigint$$, 'groups: seats cannot drop below members');
reset role;
update public.psy_groups set starts_at = now() - interval '10 minutes' where id = current_setting('t.g')::bigint;
set role authenticated;
select public.psy_group_mark(current_setting('t.g')::bigint, current_setting('t.s2')::uuid, true);
select public.test_ok((public.psy_stats()->>'group_attended')::int = 1, 'groups: attendance counted in totals');
select public.test_fails($$delete from public.psy_groups where id = current_setting('t.g')::bigint$$ || $$; select 1/(select count(*) - 1 from public.psy_groups where id = current_setting('t.g')::bigint)$$,
  'groups: a session with pupils cannot be deleted (cancel it)');
select public.psy_group_cancel(current_setting('t.g')::bigint, 'Keyinge kóshirildi');
reset role;
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000054d2' and kind = 'psy_group_cancelled'), 'groups: members are told about the cancel');
set role authenticated;

-- ===== parents =====
set role anon;
select set_config('request.jwt.claim.sub', '', true);
select set_config('t.pr', public.psy_parent_request('Toǵızınshı Bir', '9-y', 'Ana Mısal', 'mother', '+998 90 000 00 00', array['mood', 'dragons'], 'soon',
  'Úyde kóp jılaydı', 'call', 'tokentokentoken12345', true)::text, true);
select public.test_fails($$select public.psy_parent_request('Bala', '9', 'Ana', 'mother', '900000000', array['mood'], 'normal', null, 'call', 'tokentokentoken12345', false)$$, 'parents: consent required');
select public.test_fails($$select public.psy_parent_request('Bala Mısal', '9', 'Ana', 'mother', '12', array['mood'], 'normal', null, 'call', 'tokentokentoken12345', true)$$, 'parents: a phone number is required');
select public.psy_parent_request('Bala Eki', '9', 'Ana', 'mother', '+998900000000', array['mood'], 'normal', null, 'call', 'tokentokentoken12345', true);
select public.psy_parent_request('Bala Úsh', '9', 'Ana', 'mother', '+998900000000', array['mood'], 'normal', null, 'call', 'tokentokentoken12345', true);
select public.test_fails($$select public.psy_parent_request('Bala Tórt', '9', 'Ana', 'mother', '+998911111111', array['mood'], 'normal', null, 'call', 'tokentokentoken12345', true)$$, 'parents: 3 a day per device');
select public.test_fails($$select public.psy_parent_request('Bala Bes', '9', 'Ana', 'mother', '+998900000000', array['mood'], 'normal', null, 'call', 'othertokenothertoken', true)$$, 'parents: 3 a day per phone');
select public.test_fails($$select * from public.psy_referrals$$, 'parents: visitors cannot read requests');
reset role;
select public.test_ok((select source = 'parent' and student_id is null and student_class = '9-Y' and concerns = array['mood'] and parent_phone = '+998900000000' and status = 'new'
  from public.psy_referrals where id = current_setting('t.pr')::bigint), 'parents: saved as a parent request, unknown concern dropped, class in capitals');
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000054b1' and kind = 'psy_referral' and title like '%Ata-ana%' and body is null),
  'parents: the psychologist is told, no names');
select public.test_fails($$insert into public.psy_referrals (source, concerns) values ('teacher', array['mood'])$$, 'parents: a teacher referral still needs a pupil');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054c2', true);
select public.test_ok((select count(*) = 0 from public.psy_referrals where source = 'parent'), 'parents: teachers do not see parents'' requests');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b1', true);
select public.test_fails($$select public.psy_invite(null, now() + interval '1 day')$$, 'parents: no invitation before the child is linked');
select public.psy_ref_link(current_setting('t.pr')::bigint, current_setting('t.s1')::uuid);
select public.test_ok((select student_id = current_setting('t.s1')::uuid and student_name = 'Toǵızınshı Bir' and status = 'seen' from public.psy_referrals where id = current_setting('t.pr')::bigint),
  'parents: linking the child fills the school record');
select public.test_ok((public.psy_stats()->>'parent_requests')::int = 3, 'parents: counted in totals');
reset role;
rollback;
