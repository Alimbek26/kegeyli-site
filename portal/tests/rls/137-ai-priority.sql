-- 137: AI check, the important questions first. Invented data only. Everything is rolled back at the end.
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin
  begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label;
end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000137a01', 'a137@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000137b01', 't137@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000137a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000137b01';
update public.qb_ai_settings set auto_model = null, judge_model = null where id;   -- nothing queued by itself in this test
delete from public.qb_ai_jobs;
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 59, 'Sample compulsory'), ('fiz', 'b', '', 59, 'Sample block');
-- 1: draft block, 2: draft compulsory, 3: approved block, 4: approved compulsory, 5: draft block that is in a coming test,
-- 6: draft block in a test that was already sat
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where pos = 59 and subject = x.sj), 'uz', 'Sample ' || x.k, '["1","2","3","4"]', 1, x.st, 't137:' || x.k
from (values (1, 'fiz', 'draft'), (2, 'ma', 'draft'), (3, 'fiz', 'ok'), (4, 'ma', 'ok'), (5, 'fiz', 'draft'), (6, 'fiz', 'draft')) x(k, sj, st);
insert into public.qx_exams (title, held_on, parts, versions, class_ids) values
  ('Sample coming test', (now() at time zone 'Asia/Tashkent')::date + 3, array['b1'], 1, '{}'),
  ('Sample old test', (now() at time zone 'Asia/Tashkent')::date - 3, array['b1'], 1, '{}');
insert into public.qx_booklets (no, exam_id, lang, version, items) values
  (9137, (select id from public.qx_exams where title = 'Sample old test'), 'uz', 1,
   jsonb_build_array(jsonb_build_object('n', 31, 'q', (select id from public.qb_questions where import_key = 't137:6'))));
insert into public.qb_ai_workers (name, token_hash) values ('box-137', encode(digest('secret-137', 'sha256'), 'hex'));
insert into public.qb_ai_jobs (question_id, model, batch)
select id, 'm:137', 'test' from public.qb_questions where import_key like 't137:%' order by id;
create temp table p137 on commit drop as select q.import_key k, j.prio from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key like 't137:%';
select public.test_ok((select string_agg(k || '=' || prio, ',' order by k) from p137) = 't137:1=5,t137:2=4,t137:3=3,t137:4=2,t137:5=5,t137:6=5',
  'prio: a new job gets its priority (approved compulsory 2, approved 3, draft compulsory 4, rest 5; a sat test does not count)');

-- a test is made: its questions jump to 1 at once
insert into public.qx_booklets (no, exam_id, lang, version, items) values
  (9138, (select id from public.qx_exams where title = 'Sample coming test'), 'uz', 1,
   jsonb_build_array(jsonb_build_object('n', 31, 'q', (select id from public.qb_questions where import_key = 't137:5'))));
select public.test_ok((select j.prio = 1 from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key = 't137:5'),
  'prio: a question in a coming test moves to 1 when the test is made');

-- a coming-test question that is not in the queue at all is added by itself (with the model used last)
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
values ((select id from public.qb_topics where pos = 59 and subject = 'fiz'), 'uz', 'Sample 7', '["1","2","3","4"]', 1, 'ok', 't137:7');
insert into public.qb_ai_checks (question_id, model, worker, model_answer, bank_answer, agrees, seconds, tokens)
values ((select id from public.qb_questions where import_key = 't137:6'), 'm:137', 'box-137', 1, 1, true, 10, 100);
insert into public.qx_booklets (no, exam_id, lang, version, items) values
  (9139, (select id from public.qx_exams where title = 'Sample coming test'), 'uz', 1,
   jsonb_build_array(jsonb_build_object('n', 32, 'q', (select id from public.qb_questions where import_key = 't137:7'))));
select public.test_ok((select j.prio = 1 and j.batch = 'test' and j.model = 'm:137' and j.status = 'waiting'
  from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key = 't137:7'),
  'queue: a coming-test question that was never queued is added at the front');

-- the computer takes the most important first
create temp table c137 on commit drop as select * from public.qb_ai_claim('secret-137', 2, 6);
select public.test_ok((select array_agg(q.import_key order by q.import_key) from c137 c join public.qb_questions q on q.id = c.question_id) = array['t137:5', 't137:7'],
  'claim: the computer takes the coming-test questions first');

-- approving a question raises it at the next refresh
update public.qb_questions set status = 'ok' where import_key = 't137:2';
select public.qb_ai_prio_refresh();
select public.test_ok((select j.prio = 2 from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key = 't137:2'),
  'prio: an approved question moves up at the refresh');

-- a job sent back to the queue gets its priority again
update public.qb_ai_jobs set status = 'done' where question_id = (select id from public.qb_questions where import_key = 't137:4');
update public.qb_ai_jobs set prio = 5 where question_id = (select id from public.qb_questions where import_key = 't137:4');
update public.qb_ai_jobs set status = 'waiting' where question_id = (select id from public.qb_questions where import_key = 't137:4');
select public.test_ok((select j.prio = 2 from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key = 't137:4'),
  'prio: a job put back to waiting is given its priority again');

-- numbers for the page: admins only
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137b01', true);
select public.test_fails($$select public.qb_ai_upcoming_stats()$$, 'stats: a teacher cannot read the priority numbers');
set role anon;
select public.test_fails($$select public.qb_ai_upcoming_stats()$$, 'stats: a visitor cannot read them');
select public.test_fails($$select public.qb_ai_prio_refresh()$$, 'refresh: a visitor cannot run it');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137a01', true);
create temp table s137 on commit drop as select public.qb_ai_upcoming_stats() s;
reset role;
select public.test_ok((select (s->>'tests')::int >= 1 and (s->>'questions')::int >= 1 and (s->>'checked')::int = 0 and s->'waiting' ? '2' from s137),
  'stats: the admin sees the coming tests, their questions and the queue by priority');
rollback;
