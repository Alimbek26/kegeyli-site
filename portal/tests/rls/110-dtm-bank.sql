-- 110: DTM question bank. Invented people and questions only. Everything is rolled back at the end.
-- a1 admin · c1 maths teacher · c2 teacher without a subject · c3 mother tongue, Karakalpak only · d1 student
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000001100' || k)::uuid, k || '110@x', json_build_object('full_name', 'Person ' || k)::jsonb
  from unnest(array['a1','c1','c2','c3','d1']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000001100a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000001100c1','00000000-0000-0000-0000-0000001100c2','00000000-0000-0000-0000-0000001100c3');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000001100d1';
delete from public.qb_questions; delete from public.qb_topics; delete from public.qb_people;   -- inside the transaction only
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100a1', true);
select public.test_ok((select count(*) = 11 from public.qb_access()), 'bank: an admin has all 11 subjects');
select set_config('t.ma', public.qb_topic_save(null, 'ma', 'm', '', 1, 'Topic one')::text, true);
select set_config('t.ma2', public.qb_topic_save(null, 'ma', 'm', '', 2, 'Topic two')::text, true);
select set_config('t.fiz', public.qb_topic_save(null, 'fiz', 'b', '', 1, 'Physics topic')::text, true);
select set_config('t.kaa', public.qb_topic_save(null, 'ona', 'm', 'kaa', 1, 'Kaa topic')::text, true);
select set_config('t.uz', public.qb_topic_save(null, 'ona', 'm', 'uz', 1, 'Uz topic')::text, true);
select public.test_fails($$select public.qb_topic_save(null, 'fiz', 'm', '', 1, 'No such block')$$, 'bank: physics is not a compulsory subject');
select public.test_fails($$select public.qb_people_set('00000000-0000-0000-0000-0000001100d1', 'ma')$$, 'bank: a student cannot be named');
select public.qb_people_set('00000000-0000-0000-0000-0000001100c1', 'ma');
select public.qb_people_set('00000000-0000-0000-0000-0000001100c3', 'ona', 'kaa');
select set_config('t.f1', public.qb_save(null, current_setting('t.fiz')::bigint, 'uz', 'Physics question', '["a","b","c","d"]', 0)::text, true);
select set_config('t.u1', public.qb_save(null, current_setting('t.uz')::bigint, 'uz', 'Uzbek question', '["a","b","c","d"]', 0)::text, true);

-- the maths teacher: only maths
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100c1', true);
select public.test_ok((select array_agg(subject) = array['ma'] from public.qb_access()), 'bank: the maths teacher has maths only');
select set_config('t.q1', public.qb_save(null, current_setting('t.ma')::bigint, 'uz', ' 2 + 2 = ? ', '["3"," 4 ","5","6"]', 1, 'Count')::text, true);
select public.test_ok((select count(*) = 1 and min(prompt) = '2 + 2 = ?' and min(options->>1) = '4' and min(status) = 'draft' and min(total) = 1 from public.qb_list('ma', 'm')), 'bank: a saved question is trimmed, keeps the option order and waits for a check');
select public.test_ok((select count(*) = 0 from public.qb_list('fiz', 'b')), 'bank: the maths teacher reads no physics');
select public.test_ok((select count(*) = 0 from public.qb_overview('fiz', 'b')), 'bank: not even the physics plan');
select public.test_fails($$select public.qb_set(array[current_setting('t.f1')::bigint], 'ok')$$, 'bank: the maths teacher cannot approve physics');
select public.test_fails($$select public.qb_set(array[current_setting('t.q1')::bigint, current_setting('t.f1')::bigint], 'ok')$$, 'bank: not in a mixed list either');
select public.test_fails($$select public.qb_save(current_setting('t.f1')::bigint, current_setting('t.ma')::bigint, 'uz', 'Stolen', '["a","b","c","d"]', 0)$$, 'bank: a physics question cannot be pulled into maths');
select public.test_fails($$select public.qb_save(null, current_setting('t.fiz')::bigint, 'uz', 'Mine', '["a","b","c","d"]', 0)$$, 'bank: the maths teacher cannot write physics');
select public.test_fails($$select public.qb_topic_save(null, 'ma', 'm', '', 3, 'Own topic')$$, 'bank: a teacher cannot change the plan');
select public.test_fails($$select public.qb_people_set('00000000-0000-0000-0000-0000001100c1', 'fiz')$$, 'bank: a teacher cannot give themself a subject');
select public.test_ok((select count(*) = 0 from public.qb_people_list()), 'bank: a teacher does not read the list of teachers');
select public.test_fails($$select count(*) from public.qb_questions$$, 'bank: no direct reading of the questions table');
select public.test_fails($$update public.qb_questions set status = 'ok'$$, 'bank: no direct change of the questions table');
select public.test_fails($$insert into public.qb_people (profile_id, subject) values ('00000000-0000-0000-0000-0000001100c1', 'fiz')$$, 'bank: no direct writing of rights');
-- bad questions
select public.test_fails($$select public.qb_save(null, current_setting('t.ma')::bigint, 'uz', 'Three', '["a","b","c",""]', 0)$$, 'bank: four options are needed');
select public.test_fails($$select public.qb_save(null, current_setting('t.ma')::bigint, 'uz', 'Same', '["a","a","c","d"]', 0)$$, 'bank: two equal options are refused');
select public.test_fails($$select public.qb_save(null, current_setting('t.ma')::bigint, 'uz', 'Bad key', '["a","b","c","d"]', 5)$$, 'bank: a key outside A-D is refused (no key = null is allowed since 139)');
select public.test_fails($$select public.qb_save(null, current_setting('t.ma')::bigint, 'en', 'Wrong language', '["a","b","c","d"]', 0)$$, 'bank: maths is not written in English');
select public.test_fails($$select public.qb_save(null, current_setting('t.ma')::bigint, 'uz', '2 + 2 = ?', '["3","4","5","6"]', 1)$$, 'bank: the same question twice is refused');
-- checking
select public.test_fails($$select public.qb_set(array[current_setting('t.q1')::bigint], 'fix')$$, 'bank: "needs fixing" wants a note');
select public.test_ok(public.qb_set(array[current_setting('t.q1')::bigint], 'fix', 'Typo') = 1, 'bank: one question sent back');
select public.test_ok((select min(note) = 'Typo' from public.qb_list('ma', 'm', null, 'fix')), 'bank: the note is kept');
select public.test_ok(public.qb_set(array[current_setting('t.q1')::bigint], 'ok') = 1, 'bank: one question approved');
select public.test_ok((select min(checker) = 'Person c1' and min(note) is null from public.qb_list('ma', 'm', 'uz', 'ok')), 'bank: approved, with the name of the checker');
select public.test_ok((select ok = 1 and draft = 0 from public.qb_overview('ma', 'm') where pos = 1), 'bank: the plan counts it');
select public.qb_save(current_setting('t.q1')::bigint, current_setting('t.ma2')::bigint, 'uz', '2 + 3 = ?', '["3","4","5","6"]', 2);
select public.test_ok((select count(*) = 1 and min(pos) = 2 and min(checker) is null from public.qb_list('ma', 'm', null, 'draft')), 'bank: a changed question must be approved again');
select public.test_ok((select count(*) = 1 from public.qb_list('ma', 'm', null, null, null, '+ 3')) and (select count(*) = 0 from public.qb_list('ma', 'm', null, null, null, '%')), 'bank: search takes the words as they are');
select public.test_ok((select count(*) = 1 from public.qb_list('ma', 'm', null, null, null, '№ ' || current_setting('t.q1'))), 'bank: a question is found by its number');

-- mother tongue, Karakalpak only
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100c3', true);
select public.test_ok((select count(*) = 1 and min(plan_lang) = 'kaa' from public.qb_overview('ona', 'm')), 'bank: the Karakalpak teacher sees the Karakalpak plan only');
select public.test_ok((select count(*) = 0 from public.qb_list('ona', 'm')), 'bank: and no Uzbek question');
select public.test_fails($$select public.qb_set(array[current_setting('t.u1')::bigint], 'ok')$$, 'bank: and cannot approve one');
select public.test_fails($$select public.qb_save(null, current_setting('t.kaa')::bigint, 'uz', 'Mixed', '["a","b","c","d"]', 0)$$, 'bank: a Karakalpak topic takes Karakalpak questions');

-- teacher without a subject, student, visitor
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100c2', true);
select public.test_ok((select count(*) = 0 from public.qb_access()) and (select count(*) = 0 from public.qb_list('ma', 'm')), 'bank: a teacher without a subject sees nothing');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100d1', true);
select public.test_ok((select count(*) = 0 from public.qb_access()) and (select count(*) = 0 from public.qb_list('ma', 'm')) and (select count(*) = 0 from public.qb_overview('ma', 'm')), 'bank: a student sees nothing');
select public.test_fails($$select public.qb_set(array[current_setting('t.q1')::bigint], 'ok')$$, 'bank: a student cannot approve');
set role anon;
select public.test_fails($$select * from public.qb_list('ma', 'm')$$, 'bank: a visitor cannot even ask');
-- plan and rights taken away
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100a1', true);
select public.test_fails($$select public.qb_topic_delete(current_setting('t.ma2')::bigint)$$, 'bank: a topic with questions is not deleted');
select public.qb_topic_delete(current_setting('t.ma')::bigint);
select public.qb_people_set('00000000-0000-0000-0000-0000001100c1', 'ma', '', false);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001100c1', true);
select public.test_ok((select count(*) = 0 from public.qb_list('ma', 'm')), 'bank: without the subject the teacher sees nothing again');
rollback;
