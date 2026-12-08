-- 54: lesson observations part 2. Invented people only.
-- a1 admin · o1 named observer · o2 second observer · t1 observed teacher · t2 other teacher
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000054a1', 'a54@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000054b1', 'o54@x', '{"full_name":"Birinshi Baqlawshı"}'),
  ('00000000-0000-0000-0000-0000000054b2', 'p54@x', '{"full_name":"Ekinshi Baqlawshı"}'),
  ('00000000-0000-0000-0000-0000000054c1', 't54@x', '{"full_name":"Bir Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000054c2', 'u54@x', '{"full_name":"Eki Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000054a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000054b1', '00000000-0000-0000-0000-0000000054b2',
  '00000000-0000-0000-0000-0000000054c1', '00000000-0000-0000-0000-0000000054c2');
insert into public.teachers (slug, full_name, subject) values ('bir-mugallim-54', 'Bir Muǵallim', 'Fizika'), ('eki-mugallim-54', 'Eki Muǵallim', 'Ximiya')
  on conflict (slug) do nothing;
update public.teachers set profile_id = '00000000-0000-0000-0000-0000000054c1' where slug = 'bir-mugallim-54';
update public.teachers set profile_id = '00000000-0000-0000-0000-0000000054c2' where slug = 'eki-mugallim-54';
insert into public.obs_staff (profile_id) values ('00000000-0000-0000-0000-0000000054b1'), ('00000000-0000-0000-0000-0000000054b2');

set role authenticated;
-- observer 1: notes, photos, lesson number, offline key
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b1', true);
insert into public.lesson_observations (teacher_slug, scores, notes, photos, lesson_no, next_step, client_key, follow_up)
  values ('bir-mugallim-54', '{"A1":3,"C2":2}', '{"C2":"Tek 3 oqıwshı juwap berdi"}', '{f1,f2}', 3, 'Ashıq sorawlar', 'k54-1', (now() at time zone 'Asia/Tashkent')::date);
select set_config('t.o', (select id::text from public.lesson_observations where client_key = 'k54-1'), true);
select public.test_fails($$insert into public.lesson_observations (teacher_slug, scores, client_key) values ('bir-mugallim-54', '{"A1":3}', 'k54-1')$$, 'obs54: the same offline save twice is refused');
select public.test_fails($$insert into public.lesson_observations (teacher_slug, notes) values ('bir-mugallim-54', '{"Z1":"x"}')$$, 'obs54: note on an unknown indicator refused');
select public.test_fails($$insert into public.lesson_observations (teacher_slug, photos) values ('bir-mugallim-54', '{1,2,3,4,5,6,7}')$$, 'obs54: more than 6 photos refused');
select public.test_fails($$insert into public.lesson_observations (teacher_slug, lesson_no) values ('bir-mugallim-54', 9)$$, 'obs54: lesson 9 refused');
-- plan: own plan yes, for someone else no (not admin)
insert into public.obs_plan (teacher_slug, planned_on, lesson_no) values ('eki-mugallim-54', (now() at time zone 'Asia/Tashkent')::date, 2);
select public.test_fails($$insert into public.obs_plan (observer_id, teacher_slug, planned_on) values ('00000000-0000-0000-0000-0000000054b2', 'eki-mugallim-54', current_date)$$, 'obs54: an observer cannot plan for another observer');

-- observer 2: pairs with the same lesson and checks observer 1's next step
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b2', true);
insert into public.lesson_observations (teacher_slug, scores, pair_of, client_key) values ('bir-mugallim-54', '{"A1":2,"C2":2}', current_setting('t.o')::bigint, 'k54-2');
select public.test_ok(exists (select 1 from public.lesson_observations where pair_of = current_setting('t.o')::bigint), 'obs54: a second observer can pair a record');
select public.test_ok(exists (select 1 from public.obs_plan where teacher_slug = 'eki-mugallim-54'), 'obs54: observers see the plan');
select public.obs_check_step(current_setting('t.o')::bigint, 'partly', (select id from public.lesson_observations where client_key = 'k54-2'));
select public.test_ok((select next_status = 'partly' and next_checked_on is not null from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs54: another observer marks the next step');
select public.test_fails($$select public.obs_check_step(current_setting('t.o')::bigint, 'great')$$, 'obs54: unknown step status refused');

-- the teacher: self-rating, cannot check steps or see the plan
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054c1', true);
select public.test_fails($$select public.obs_check_step(current_setting('t.o')::bigint, 'done')$$, 'obs54: a teacher cannot mark their own next step');
select public.test_ok(not exists (select 1 from public.obs_plan), 'obs54: teachers do not see the plan');
select public.test_fails($$select public.obs_self_save(current_setting('t.o')::bigint, '{"A1":7}', null)$$, 'obs54: a self score above 4 is refused');
select public.obs_self_save(current_setting('t.o')::bigint, '{"A1":4,"C2":3}', 'Men ózimdi jaqsı dep oyladım');
select public.obs_self_save(current_setting('t.o')::bigint, '{"A1":3,"C2":3}', 'Ózgerttim');
select public.test_ok((select scores->>'A1' = '3' and reflection = 'Ózgerttim' from public.obs_self where observation_id = current_setting('t.o')::bigint), 'obs54: the teacher saves and changes a self-rating');
select public.test_fails($$insert into public.obs_self (observation_id, scores) values (current_setting('t.o')::bigint, '{}')$$, 'obs54: obs_self is written only through the function');

-- another teacher cannot self-rate or read it
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054c2', true);
select public.test_fails($$select public.obs_self_save(current_setting('t.o')::bigint, '{"A1":4}', null)$$, 'obs54: another teacher cannot self-rate');
select public.test_ok(not exists (select 1 from public.obs_self), 'obs54: another teacher cannot read the self-rating');

-- observer 1 reads the self-rating and got one notice (only the first save notifies)
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000054b1', true);
select public.test_ok(exists (select 1 from public.obs_self where observation_id = current_setting('t.o')::bigint), 'obs54: observers read the self-rating');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'obs_self' and user_id = '00000000-0000-0000-0000-0000000054b1'), 'obs54: one self-rating notice');
update public.lesson_observations set client_key = 'changed' where id = current_setting('t.o')::bigint;
select public.test_ok((select client_key = 'k54-1' from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs54: the offline key cannot be changed');

-- reminder: planned visit today + follow-up due today
reset role;
select public.test_ok(public.obs_remind() >= 2, 'obs54: daily reminder writes notices');
select public.test_ok(exists (select 1 from public.notifications where kind = 'obs_follow_due' and user_id = '00000000-0000-0000-0000-0000000054b1')
  and exists (select 1 from public.notifications where kind = 'obs_plan_today' and user_id = '00000000-0000-0000-0000-0000000054b1'), 'obs54: plan and follow-up notices reach observer 1');
rollback;
