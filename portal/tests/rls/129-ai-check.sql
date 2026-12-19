-- 128 + 129: AI check of the question bank. Invented people and questions only. Everything is rolled back at the end.
-- a1 admin · t1 teacher with Maths · t2 teacher without a subject · s1 student · a computer "box-a" added with a code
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
  ('00000000-0000-0000-0000-000000129a01', 'a129@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000129b01', 't129@x', '{"full_name":"Matematika Muǵallim"}'),
  ('00000000-0000-0000-0000-000000129b02', 'u129@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-000000129c01', 's129@x', '{"full_name":"Oqıwshı Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000129a01';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-000000129b01', '00000000-0000-0000-0000-000000129b02');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-000000129c01';
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000129b01', 'ma', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 58, 'Sample topic'), ('en', 'b', '', 58, 'Sample topic');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key, image)
select (select id from public.qb_topics where subject = s and pos = 58), l, 'Sample question ' || i, '["1","2","3","4"]'::jsonb, 1, st, 't129:' || i, img
  from (values (1, 'ma', 'uz', 'ok', null), (2, 'ma', 'uz', 'ok', null), (3, 'ma', 'uz', 'draft', null), (4, 'ma', 'uz', 'ok', 'data:image/png;base64,AA'),
               (5, 'en', 'en', 'ok', null)) v(i, s, l, st, img);

-- nobody without an account reads or changes anything
set role anon;
select public.test_fails($$select public.qb_ai_overview()$$, 'ai: a visitor cannot read the overview');
select public.test_fails($$select * from public.qb_ai_jobs$$, 'ai: a visitor cannot read the queue table');
select public.test_fails($$select public.qb_ai_claim('nothing', 5, 1)$$, 'ai: a wrong machine password takes no work');

-- adding a computer: only an admin; the code works once
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129b01', true);
select public.test_fails($$select public.qb_ai_worker_add('box-a')$$, 'ai: a teacher cannot add a computer');
select public.test_fails($$select public.qb_ai_queue('m:1', array['ma'])$$, 'ai: a teacher cannot add work');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129a01', true);
create temp table t129 on commit drop as select public.qb_ai_worker_add('box-a') ->> 'code' as code;
grant select on t129 to anon, authenticated;
select public.test_fails($$select public.qb_ai_worker_add('Box A!')$$, 'ai: a computer name must be simple');
set role anon;
select public.test_fails($$select public.qb_ai_enrol('WRONGCODE1', repeat('a', 64))$$, 'ai: a wrong code does not add a computer');
select public.test_ok(public.qb_ai_enrol((select code from t129), encode(digest('box-secret', 'sha256'), 'hex')) = 'box-a', 'ai: the right code adds the computer');
select public.test_fails($$select public.qb_ai_enrol((select code from t129), repeat('b', 64))$$, 'ai: the code works only once');

-- work: only questions the model can read (no picture), drafts only when asked
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129a01', true);
select public.test_ok(public.qb_ai_queue('m:1', array['ma']) = 2, 'ai: approved Maths questions without a picture are queued');
select public.test_ok(public.qb_ai_queue('m:1', array['ma'], array['ok', 'draft']) = 1, 'ai: asking for drafts adds only the draft (no doubles)');
select public.test_fails($$select public.qb_ai_queue('bad model;', array['ma'])$$, 'ai: a strange model name is refused');

-- the computer: settings and commands come with the heartbeat; pausing stops new work
set role anon;
select public.test_ok((public.qb_ai_hello('box-secret', '{"models":["m:1"]}') ->> 'name') = 'box-a', 'ai: heartbeat with the right password');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129a01', true);
select public.qb_ai_worker_set('box-a', true, '{"workers": 3, "hours": "18-07", "evil": "rm -rf"}');
reset role;
select public.test_ok((select settings = '{"workers": 3, "hours": "18-07"}'::jsonb from public.qb_ai_workers where name = 'box-a'), 'ai: only known settings are kept');
set role authenticated;
select public.qb_ai_command('box-a', 'pull', 'm:2');
select public.test_fails($$select public.qb_ai_command('box-a', 'shell', 'ls')$$, 'ai: there is no command that runs anything else');
select public.test_fails($$select public.qb_ai_command('box-a', 'pull', 'm2; rm -rf /')$$, 'ai: a model name with signs is refused');
set role anon;
select public.test_ok((select count(*) = 0 from public.qb_ai_claim('box-secret', 10, 1)), 'ai: a paused computer gets no work');
select public.test_ok((public.qb_ai_hello('box-secret', '{}') -> 'commands' -> 0 ->> 'arg') = 'm:2', 'ai: the command arrives with the heartbeat');
select public.test_ok(jsonb_array_length(public.qb_ai_hello('box-secret', '{}') -> 'commands') = 0, 'ai: a command arrives only once');
reset role;
update public.qb_ai_workers set paused = false where name = 'box-a';
set role anon;
create temp table j129 on commit drop as select * from public.qb_ai_claim('box-secret', 10, 1);
select public.test_ok((select count(*) = 3 from j129), 'ai: the computer takes the 3 jobs');
select public.test_ok(not exists (select 1 from pg_attribute where attrelid = 'j129'::regclass and attname = 'answer'), 'ai: the key is never sent to the computer');
select public.qb_ai_finish('box-secret', (select job_id from j129 order by job_id limit 1), 2, 'ANSWER: C', 10, 100);   -- different from the key (1)
select public.qb_ai_finish('box-secret', (select job_id from j129 order by job_id limit 1 offset 1), null, '…', 10, 100);   -- no answer
select public.qb_ai_finish('box-secret', (select job_id from j129 order by job_id limit 1 offset 2), 1, 'ANSWER: B', 10, 100);   -- same

-- review: the subject teacher sees and decides; others do not
reset role;
create temp table k129 on commit drop as select question_id, agrees from public.qb_ai_checks;
grant select on k129 to authenticated;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129b02', true);
select public.test_ok(jsonb_array_length(public.qb_ai_list('open')) = 0, 'ai: a teacher without the subject sees no questions');
select public.test_fails($$select public.qb_ai_review((select min(question_id) from k129), 'm:1', 'fix', 'x')$$, 'ai: a teacher without the subject cannot decide');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129c01', true);
select public.test_fails($$select public.qb_ai_list('open')$$, 'ai: a student sees nothing');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129b01', true);
select public.test_ok(jsonb_array_length(public.qb_ai_list('open')) = 2, 'ai: the Maths teacher sees the 2 open questions (different + no answer)');
select public.test_ok((select (x -> 'open')::int = 2 from jsonb_array_elements(public.qb_ai_mine()) x where x ->> 'subject' = 'ma'), 'ai: the teacher''s numbers');
select public.qb_ai_review((select question_id from k129 where agrees = false), 'm:1', 'fix', 'two right options');
reset role;
select public.test_ok((select status = 'fix' and note like 'JI: JI juwabı C (bankte B). two right options' from public.qb_questions
  where id = (select question_id from k129 where agrees = false)), 'ai: "needs fixing" sends the question to fix with a note');
set role authenticated;
select public.qb_ai_review((select question_id from k129 where agrees is null), 'm:1', 'ok');
select public.test_ok(jsonb_array_length(public.qb_ai_list('open')) = 0 and jsonb_array_length(public.qb_ai_list('reviewed')) = 2, 'ai: decided questions leave the open list');

-- admin: retry, cancel, overview, switch a computer off
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000129a01', true);
select public.qb_ai_review((select question_id from k129 where agrees is null), 'm:1', 'undo');
select public.test_ok(public.qb_ai_retry('none', 'm:1', 20000) = 1, 'ai: a question without an answer goes back with a bigger limit');
reset role;
select public.test_ok((select max_tokens = 20000 from public.qb_ai_jobs where status = 'waiting'), 'ai: the new limit is saved');
set role authenticated;
select public.test_ok(public.qb_ai_cancel('m:1') = 1, 'ai: emptying the queue removes only waiting jobs');
reset role;
select public.test_ok((select count(*) = 3 from public.qb_ai_checks), 'ai: results stay when the queue is emptied');
set role authenticated;
select public.test_ok((public.qb_ai_overview() -> 'workers' -> 0 ->> 'name') = 'box-a', 'ai: the admin overview lists the computer');
select public.qb_ai_worker_off('box-a');
set role anon;
select public.test_fails($$select public.qb_ai_hello('box-secret', '{}')$$, 'ai: a switched-off computer''s password stops working');
rollback;
