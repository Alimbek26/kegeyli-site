-- 130: automatic AI check of new and changed questions. Invented data only. Everything is rolled back at the end.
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
  ('00000000-0000-0000-0000-000000130a01', 'a130@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000130b01', 't130@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000130a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000130b01';
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 57, 'Sample topic');
create temp table n130 (n int) on commit drop;

-- off by default: a new question is not queued
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
values ((select id from public.qb_topics where subject = 'ma' and pos = 57), 'uz', 'Sample one', '["1","2","3","4"]', 1, 'draft', 't130:1');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key = 't130:1'), 'auto: off = nothing queued');

-- only an admin switches it on
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000130b01', true);
select public.test_fails($$select public.qb_ai_auto_set('m:1', 12000)$$, 'auto: a teacher cannot switch it on');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000130a01', true);
select public.test_fails($$select public.qb_ai_auto_set('bad model;', 12000)$$, 'auto: a strange model name is refused');
select public.test_ok((public.qb_ai_auto_set('m:1', 9000) ->> 'model') = 'm:1', 'auto: the admin switches it on');
select public.test_ok((public.qb_ai_overview() -> 'auto' ->> 'tokens')::int = 9000, 'auto: the overview shows the setting');
reset role;

-- on: new questions are queued, ones with a picture or rejected ones are not
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key, image) values
  ((select id from public.qb_topics where subject = 'ma' and pos = 57), 'uz', 'Sample two', '["1","2","3","4"]', 1, 'draft', 't130:2', null),
  ((select id from public.qb_topics where subject = 'ma' and pos = 57), 'uz', 'Sample three', '["1","2","3","4"]', 1, 'draft', 't130:3', 'data:image/png;base64,AA'),
  ((select id from public.qb_topics where subject = 'ma' and pos = 57), 'uz', 'Sample four', '["1","2","3","4"]', 1, 'out', 't130:4', null);
select public.test_ok((select count(*) = 1 and bool_and(j.batch = 'auto' and j.max_tokens = 9000 and j.model = 'm:1') from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id
  where q.import_key like 't130:%'), 'auto: only the readable new question is queued, with the chosen limit');

-- a finished check; a status change alone does not queue again; a text change does and opens the review again
update public.qb_ai_jobs set status = 'done' where question_id = (select id from public.qb_questions where import_key = 't130:2');
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees, review)
  values ((select id from public.qb_questions where import_key = 't130:2'), 'm:1', 2, 1, false, 'fix');
update public.qb_questions set status = 'fix' where import_key = 't130:2';
select public.test_ok((select status = 'done' from public.qb_ai_jobs where question_id = (select id from public.qb_questions where import_key = 't130:2')), 'auto: a status change alone does not queue again');
update public.qb_questions set options = '["1","2","3","5"]' where import_key = 't130:2';
select public.test_ok((select status = 'waiting' and tries = 0 from public.qb_ai_jobs where question_id = (select id from public.qb_questions where import_key = 't130:2')), 'auto: a fixed question is checked again');
select public.test_ok((select review is null from public.qb_ai_checks where question_id = (select id from public.qb_questions where import_key = 't130:2')), 'auto: its old decision is opened again');

-- off again: nothing more is queued
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000130a01', true);
select public.test_ok((public.qb_ai_auto_set(null, null) ->> 'model') is null, 'auto: the admin switches it off');
reset role;
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
values ((select id from public.qb_topics where subject = 'ma' and pos = 57), 'uz', 'Sample five', '["1","2","3","4"]', 1, 'draft', 't130:5');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id where q.import_key = 't130:5'), 'auto: switched off = nothing queued');
rollback;
