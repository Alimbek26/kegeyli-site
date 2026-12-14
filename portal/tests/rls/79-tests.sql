-- 79: test practice. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 teacher named reviewer · c2 teacher (not a reviewer) · s1, s2 students in 7-Y
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000079a1', 'a79@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000079c1', 'c79@x', '{"full_name":"Inglis Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000079c2', 'd79@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000079d1', 's79a@x', '{"full_name":"Birinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000079d2', 's79b@x', '{"full_name":"Ekinshi Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000079a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000079c1', '00000000-0000-0000-0000-0000000079c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000079d1', '00000000-0000-0000-0000-0000000079d2');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2079/2080', '2079-09-02', '2080-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2079/2080', '7-Y', 7, 'Y');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key, status) values
  ('Birinshi Oqıwshı', 2077, (select id from public.classes where name = '7-Y'), '00000000-0000-0000-0000-0000000079d1', 't79:1', 'studying'),
  ('Ekinshi Oqıwshı', 2077, (select id from public.classes where name = '7-Y'), '00000000-0000-0000-0000-0000000079d2', 't79:2', 'studying');
delete from public.tp_questions;   -- inside the transaction only: the checks count questions
-- a batch arrives as drafts: 4 questions on one topic, 2 on another, right answer always option 1
insert into public.tp_questions (grade, term, topic, prompt, options, answer, explanation, source, import_key)
select 7, 2, case when i <= 4 then 'Topic A' else 'Topic B' end, 'Question ' || i, '["no", "yes", "maybe", "never"]'::jsonb, 1, 'Because ' || i, 'ai', 't79:q' || i
  from generate_series(1, 6) i;

-- naming a reviewer: only an admin; never a student
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079c1', true);
select public.test_fails($$insert into public.tp_reviewers (profile_id) values ('00000000-0000-0000-0000-0000000079c1')$$, 'tests: a teacher cannot make themself a reviewer');
select public.test_ok(not public.tp_can_review(), 'tests: a teacher is not a reviewer until named');
select public.test_ok((select count(*) = 0 from public.tp_review_list(null)), 'tests: a teacher who is not a reviewer reads no questions');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079a1', true);
select public.test_fails($$insert into public.tp_reviewers (profile_id) values ('00000000-0000-0000-0000-0000000079d1')$$, 'tests: a student cannot be a reviewer');
insert into public.tp_reviewers (profile_id) values ('00000000-0000-0000-0000-0000000079c1');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079c1', true);
select public.test_ok(public.tp_can_review(), 'tests: the named teacher is a reviewer');
select public.test_ok((select count(*) = 6 and bool_and(status = 'draft') from public.tp_review_list('draft')), 'tests: the reviewer sees the 6 drafts');

-- nothing is shown to students before a reviewer approves it
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079d1', true);
select public.test_ok((select count(*) = 0 from public.tp_overview()), 'tests: drafts are not offered to students');
select public.test_fails($$select public.tp_start(7, 2)$$, 'tests: a round cannot start from drafts');
select public.test_fails($$select count(*) from public.tp_questions$$, 'tests: a student cannot read the questions table (answers)');
select public.test_fails($$select count(*) from public.tp_answers$$, 'tests: a student cannot read the answers table');
select public.test_ok((select count(*) = 0 from public.tp_review_list(null)), 'tests: a student reads nothing from the review list');
select public.test_fails($$select public.tp_review_set(array(select id from public.tp_review_list(null)), 'approve')$$, 'tests: a student cannot approve');
select public.test_fails($$select public.tp_review_save(null, 7, 2, 'Topic A', 'Mine', '["a", "b"]'::jsonb, 0)$$, 'tests: a student cannot write a question');

-- the reviewer approves 5 of the 6
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079c1', true);
select public.test_ok(public.tp_review_set(array(select id from public.tp_review_list('draft') order by id limit 5), 'approve') = 5, 'tests: the reviewer approves 5 questions');
select public.test_ok((select drafts = 1 and live = 5 from public.tp_review_counts()), 'tests: counts show 1 draft and 5 live');
select public.test_fails($$select public.tp_review_set(array[1]::bigint[], 'delete')$$, 'tests: an unknown review action is refused');
select public.test_fails($$update public.tp_questions set status = 'live'$$, 'tests: no direct update of questions, even for a reviewer');

-- a student practises
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079d1', true);
select public.test_ok((select count(*) = 1 and min(grade) = 7 and min(term) = 2 and min(topics) = 2 and min(questions) = 5 from public.tp_overview()),
  'tests: the overview shows grade 7, term 2 with 5 live questions');
select public.test_ok((select count(*) = 2 and sum(questions) = 5 from public.tp_topics(7, 2)), 'tests: two topics, the draft is not counted');
select set_config('t.r', public.tp_start(7, 2, 'Topic A', 10)::text, true);
select public.test_ok((current_setting('t.r')::jsonb -> 'questions') is not null and jsonb_array_length(current_setting('t.r')::jsonb -> 'questions') = 4,
  'tests: a topic round has the 4 live questions of the topic');
select public.test_ok(current_setting('t.r') not like '%"answer"%' and current_setting('t.r') not like '%Because%',
  'tests: a new round carries no answers and no explanations');
select set_config('t.s', (current_setting('t.r')::jsonb ->> 'session'), true);
select set_config('t.q1', (current_setting('t.r')::jsonb -> 'questions' -> 0 ->> 'id'), true);
select set_config('t.q2', (current_setting('t.r')::jsonb -> 'questions' -> 1 ->> 'id'), true);
select set_config('t.q3', (current_setting('t.r')::jsonb -> 'questions' -> 2 ->> 'id'), true);
select set_config('t.q4', (current_setting('t.r')::jsonb -> 'questions' -> 3 ->> 'id'), true);
select public.test_fails($$select public.tp_report(current_setting('t.q1')::bigint)$$, 'tests: a question cannot be reported before it is answered');
select public.test_fails($$select public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q1')::bigint, 9)$$, 'tests: a pick outside the options is refused');
select public.test_ok((select (r ->> 'correct')::boolean and (r ->> 'answer')::int = 1 and r ->> 'explanation' like 'Because%' and not (r ->> 'done')::boolean
  from public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q1')::bigint, 1) r), 'tests: a right answer is marked right and explained');
select public.test_ok((select not (r ->> 'correct')::boolean and (r ->> 'answer')::int = 1
  from public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q2')::bigint, 0) r), 'tests: a wrong answer is marked wrong and shows the right option');
select public.test_ok((select not (r ->> 'correct')::boolean and (r ->> 'answered')::int = 2
  from public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q2')::bigint, 1) r), 'tests: answering again does not change the first answer');
select public.test_fails($$select public.tp_answer(current_setting('t.s')::bigint, (select max(id) + 1000 from public.tp_review_list(null)), 1)$$, 'tests: a question outside the round is refused');
select public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q3')::bigint, 1);
select public.test_ok((select (r ->> 'done')::boolean and (r ->> 'score')::int = 3 and (r ->> 'total')::int = 4
  from public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q4')::bigint, 1) r), 'tests: the last answer finishes the round with 3 of 4');
select public.test_ok((select count(*) = 1 and min(correct) = 3 and min(total) = 4 and bool_and(finished_at is not null) from public.tp_my_sessions()), 'tests: the round is in "my results"');
select public.test_ok((select best = 75 and rounds = 1 and answered = 4 and right_n = 3 from public.tp_topics(7, 2) where topic = 'Topic A'), 'tests: the topic shows best 75 % and 3 of 4 right');
select public.test_ok((select jsonb_array_length(r -> 'items') = 4 and (r -> 'items' -> 1 ->> 'pick')::int = 0 from public.tp_session(current_setting('t.s')::bigint) r),
  'tests: the finished round can be read again with my picks');
select public.test_ok((select count(*) = 1 and min(answered) = 4 and min(right_n) = 3 from public.tp_my_topics()), 'tests: my numbers by topic');
-- the next round starts with the question I got wrong
select public.test_ok((select (r -> 'questions' -> 0 ->> 'id') = current_setting('t.q2') from public.tp_start(7, 2, 'Topic A', 3) r), 'tests: the next round begins with the question I got wrong');
select public.tp_report(current_setting('t.q2')::bigint, 'Two right options?');
select public.tp_report(current_setting('t.q2')::bigint, 'again');

-- another student sees none of it
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079d2', true);
select public.test_ok((select count(*) = 0 from public.tp_my_sessions()), 'tests: another student does not see my rounds');
select public.test_ok(public.tp_session(current_setting('t.s')::bigint) is null, 'tests: another student cannot open my round');
select public.test_fails($$select public.tp_answer(current_setting('t.s')::bigint, current_setting('t.q1')::bigint, 1)$$, 'tests: another student cannot answer in my round');
select public.test_ok((select best is null and answered = 0 from public.tp_topics(7, 2) where topic = 'Topic A'), 'tests: another student starts with empty numbers');
select public.test_ok((select count(*) = 0 from public.tp_reports_list()), 'tests: a student does not read reports');

-- the reviewer sees the report once, corrects the question, closes the report, retires another, writes a new one
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079c1', true);
select public.test_ok((select count(*) = 1 and min(note) = 'Two right options?' from public.tp_reports_list()), 'tests: one report per person and question reaches the reviewer');
select public.test_ok((select times = 1 and right_n = 0 and open_reports = 1 from public.tp_review_list('live') where id = current_setting('t.q2')::bigint), 'tests: the review list shows how a question was answered');
select public.test_fails($$select public.tp_review_save(current_setting('t.q2')::bigint, 7, 2, 'Topic A', 'Fixed', '["a", "a"]'::jsonb, 0)$$, 'tests: two equal options are refused');
select public.test_fails($$select public.tp_review_save(current_setting('t.q2')::bigint, 7, 2, 'Topic A', 'Fixed', '["a", "b"]'::jsonb, 2)$$, 'tests: a right option outside the list is refused');
select public.tp_review_save(current_setting('t.q2')::bigint, 7, 2, 'Topic A', 'Fixed question', '["no", "yes", "perhaps", "never"]'::jsonb, 1, 'Clearer now');
select public.test_ok((select prompt = 'Fixed question' and status = 'live' from public.tp_review_list('live') where id = current_setting('t.q2')::bigint), 'tests: a corrected question stays live');
select public.test_ok(public.tp_reports_close(current_setting('t.q2')::bigint) = 1, 'tests: the reviewer closes the report');
select public.test_ok((select count(*) = 0 from public.tp_reports_list()), 'tests: a closed report leaves the list');
select public.test_ok(public.tp_review_set(array[current_setting('t.q4')::bigint], 'retire') = 1, 'tests: a question is retired');
select public.test_ok((select id is not null from public.tp_review_save(null, 7, 2, 'Topic B', 'A new one', '["x", "y"]'::jsonb, 0) id), 'tests: the reviewer writes a new question');
select public.test_ok((select status = 'draft' and source = 'teacher' from public.tp_review_list('draft') where prompt = 'A new one'), 'tests: a new question starts as a draft');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000079d2', true);
select public.test_ok((select questions = 3 from public.tp_topics(7, 2) where topic = 'Topic A'), 'tests: the retired question is no longer offered');

-- anonymous visitors get nothing
set role anon;
select public.test_fails($$select public.tp_overview()$$, 'tests: no access without an account');
reset role;
rollback;
