-- 53: lesson observations. Invented people only.
-- a1 admin · o1 teacher named observer · t1 observed teacher · t2 other teacher · s1 student
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000050a1', 'a50@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000050b1', 'o50@x', '{"full_name":"Baqlawshı Orınbasar"}'),
  ('00000000-0000-0000-0000-0000000050c1', 't50@x', '{"full_name":"Bir Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000050c2', 'u50@x', '{"full_name":"Eki Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000050d1', 's50@x', '{"full_name":"Oqıwshı Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000050a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000050b1', '00000000-0000-0000-0000-0000000050c1', '00000000-0000-0000-0000-0000000050c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000050d1';
insert into public.teachers (slug, full_name, subject) values ('bir-mugallim-50', 'Bir Muǵallim', 'Fizika'), ('eki-mugallim-50', 'Eki Muǵallim', 'Ximiya')
  on conflict (slug) do nothing;
update public.teachers set profile_id = '00000000-0000-0000-0000-0000000050c1' where slug = 'bir-mugallim-50';
update public.teachers set profile_id = '00000000-0000-0000-0000-0000000050c2' where slug = 'eki-mugallim-50';

set role authenticated;
-- the admin names an observer; nobody else can
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050c2', true);
select public.test_fails($$insert into public.obs_staff (profile_id) values ('00000000-0000-0000-0000-0000000050c2')$$, 'obs53: a teacher cannot make themselves an observer');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050a1', true);
insert into public.obs_staff (profile_id) values ('00000000-0000-0000-0000-0000000050b1');
select public.test_fails($$insert into public.obs_staff (profile_id) values ('00000000-0000-0000-0000-0000000050d1')$$, 'obs53: a student cannot be an observer');
select public.test_ok(public.obs_is_observer(), 'obs53: the admin is an observer');

-- the observer records an observation of t1
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050b1', true);
select public.test_ok(public.obs_is_observer(), 'obs53: a named teacher is an observer');
insert into public.lesson_observations (teacher_slug, class_name, subject, scores, on_task, strengths)
  values ('bir-mugallim-50', '9-X', 'Fizika', '{"A1":3,"C4":0}', '{80,90}', 'Jaqsı sabaq');
select public.test_fails($$insert into public.lesson_observations (teacher_slug, scores) values ('bir-mugallim-50', '{"Z9":3}')$$, 'obs53: unknown indicator refused');
select public.test_fails($$insert into public.lesson_observations (teacher_slug, scores) values ('bir-mugallim-50', '{"A1":5}')$$, 'obs53: score above 4 refused');
select public.test_fails($$insert into public.lesson_observations (teacher_slug, on_task) values ('bir-mugallim-50', '{120}')$$, 'obs53: time on task above 100 refused');
select set_config('t.o', (select id::text from public.lesson_observations where strengths = 'Jaqsı sabaq'), true);

-- the observed teacher sees it at once, got a notice, can reply but not edit
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050c1', true);
select public.test_ok(exists (select 1 from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: the teacher sees their own observation');
select public.test_ok(exists (select 1 from public.notifications where kind = 'obs_new' and user_id = '00000000-0000-0000-0000-0000000050c1'), 'obs53: the teacher got a notice');
select public.test_fails($$insert into public.lesson_observations (teacher_slug) values ('eki-mugallim-50')$$, 'obs53: a teacher who is not an observer cannot add');
update public.lesson_observations set strengths = 'ózim jazdım' where id = current_setting('t.o')::bigint;
select public.test_ok((select strengths = 'Jaqsı sabaq' from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: the teacher cannot change the observation');
select public.obs_seen(current_setting('t.o')::bigint);
select public.obs_reply(current_setting('t.o')::bigint, 'Raxmet, keyingi sabaqta sınap kóremen');
select public.test_ok((select teacher_reply is not null and seen_at is not null from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: the teacher replied');

-- another teacher sees nothing and cannot reply
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050c2', true);
select public.test_ok(not exists (select 1 from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: another teacher cannot see it');
select public.test_fails($$select public.obs_reply(current_setting('t.o')::bigint, 'men de')$$, 'obs53: another teacher cannot reply');

-- a student sees nothing
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050d1', true);
select public.test_ok(not exists (select 1 from public.lesson_observations), 'obs53: a student sees nothing');

-- the observer got the reply notice; editing keeps the reply; the observer cannot write the reply
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050b1', true);
select public.test_ok(exists (select 1 from public.notifications where kind = 'obs_reply' and user_id = '00000000-0000-0000-0000-0000000050b1'), 'obs53: the observer got the reply notice');
update public.lesson_observations set discussed = true, teacher_reply = 'soxta' where id = current_setting('t.o')::bigint;
select public.test_ok((select discussed and teacher_reply like 'Raxmet%' from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: observer edits, the reply stays the teacher''s');

-- the admin reads and can delete
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000050a1', true);
select public.test_ok(exists (select 1 from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: the admin reads every observation');
delete from public.lesson_observations where id = current_setting('t.o')::bigint;
select public.test_ok(not exists (select 1 from public.lesson_observations where id = current_setting('t.o')::bigint), 'obs53: the admin can delete');
rollback;
