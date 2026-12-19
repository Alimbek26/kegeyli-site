-- 141: the local AI proposes keys for questions without one; a teacher takes one. Invented data only. Rolled back at the end.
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
  ('00000000-0000-0000-0000-000000141a01', 'a141@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000141b01', 'm141@x', '{"full_name":"Matematika Muǵallim"}'),
  ('00000000-0000-0000-0000-000000141b02', 'f141@x', '{"full_name":"Fizika Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000141a01';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-000000141b01', '00000000-0000-0000-0000-000000141b02');
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000141b01', 'ma', ''), ('00000000-0000-0000-0000-000000141b02', 'fiz', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 55, 'Sample topic');
delete from public.qb_ai_checks; delete from public.qb_ai_jobs;   -- only inside this transaction
update public.qb_ai_settings set auto_model = null, judge_model = 'judge-x:1', solve_models = null;
insert into public.qb_questions (topic_id, lang, prompt, options, answer, import_key)
values ((select id from public.qb_topics where subject = 'ma' and pos = 55), 'uz', 'Sample keyless old', '["1","2","3","4"]', null, 't141:old');
create temp table k141 as select (select id from public.qb_questions where import_key = 't141:old') old;
grant select on k141 to authenticated;

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000141b01', true);
select public.test_fails($$select public.qb_ai_solve_set(array['m-a:1'])$$, 'solve: a teacher cannot choose the models');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000141a01', true);
select public.test_fails($$select public.qb_ai_solve_set(array['web:qwen2.5-1.5b'])$$, 'solve: a phone model cannot solve');
select public.test_fails($$select public.qb_ai_solve_set(array['a:1', 'b:1', 'c:1'])$$, 'solve: at most 2 models');
select public.test_ok((public.qb_ai_solve_set(array['m-a:1', 'm-b:1'], 8000, true) ->> 'queued')::int >= 2, 'solve: the questions already without a key are sent');
reset role;
select public.test_ok((select count(*) = 2 from public.qb_ai_jobs where question_id = (select old from k141) and batch = 'solve'), 'solve: one job per model');
-- new questions: plain one is queued, one with a picture is not
insert into public.qb_questions (topic_id, lang, prompt, options, answer, import_key, image) values
  ((select id from public.qb_topics where subject = 'ma' and pos = 55), 'uz', 'Sample keyless new', '["5","6","7","8"]', null, 't141:new', null),
  ((select id from public.qb_topics where subject = 'ma' and pos = 55), 'uz', 'Sample keyless picture', '["5","6","7","8"]', null, 't141:pic', 'data:image/png;base64,AA');
alter table k141 add column nw bigint, add column pic bigint;
update k141 set nw = (select id from public.qb_questions where import_key = 't141:new'), pic = (select id from public.qb_questions where import_key = 't141:pic');
select public.test_ok((select count(*) = 2 from public.qb_ai_jobs where question_id = (select nw from k141) and batch = 'solve'), 'solve: a new question without a key is sent at once');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where question_id = (select pic from k141)), 'solve: a question with a picture is not sent');
-- other batches still stay away from a question without a key
insert into public.qb_ai_jobs (question_id, model, batch) values ((select nw from k141), 'judge-x:1', 'judge');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where question_id = (select nw from k141) and batch = 'judge'), 'solve: the second-opinion batch skips a question without a key');
-- the models answer (as the bridge would: bank_answer null)
insert into public.qb_ai_checks (question_id, model, worker, model_answer, bank_answer, agrees, seconds, tokens, reply, checked_at)
values ((select nw from k141), 'm-a:1', 'box', 2, null, null, 30, 500, 'Sample reasoning A. ANSWER: C', now()),
       ((select nw from k141), 'm-b:1', 'box', 2, null, null, 40, 600, 'Sample reasoning B. ANSWER: C', now());
update public.qb_ai_jobs set status = 'done' where question_id = (select nw from k141);
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where question_id = (select nw from k141) and batch = 'judge'), 'solve: no second opinion is asked about a proposal');
select public.test_ok(not exists (select 1 from public.qb_ai_open() where question_id = (select nw from k141)), 'solve: a proposal is not an open AI-check card');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000141b01', true);
select public.test_ok(not exists (select 1 from jsonb_array_elements(public.qb_ai_list('none', 'ma', 100, 0)) x where (x->>'id')::bigint = (select nw from k141)), 'solve: not in the "No answer" filter');
select public.test_ok((select jsonb_array_length(x->'models') = 2 and (x->>'can')::boolean from jsonb_array_elements(public.qb_ai_suggest(array[(select nw from k141)])) x), 'solve: the maths teacher sees both proposals');
select public.test_ok((public.qb_ai_solve_info('ma') ->> 'nokey')::int >= 3 and (public.qb_ai_solve_info('ma') ->> 'cannot')::int >= 1, 'solve: numbers for the No key view');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000141b02', true);
select public.test_ok(jsonb_array_length(public.qb_ai_suggest(array[(select nw from k141)])) = 0, 'solve: a physics teacher sees nothing of maths');
select public.test_fails($$select public.qb_key_from_ai((select nw from k141), 2)$$, 'solve: a physics teacher cannot write a maths key');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000141b01', true);
select public.test_fails($$select public.qb_key_from_ai((select nw from k141), 4)$$, 'solve: the key must be A-D');
select public.test_ok(public.qb_key_from_ai((select nw from k141), 2) = 1, 'solve: the teacher takes C');
select public.test_fails($$select public.qb_key_from_ai((select nw from k141), 1)$$, 'solve: a question with a key is not overwritten here');
select public.test_ok(public.qb_set(array[(select nw from k141)], 'ok') = 1, 'solve: then it can be approved');
reset role;
select public.test_ok((select answer = 2 from public.qb_questions where id = (select nw from k141)), 'solve: the key is C');
select public.test_ok(not exists (select 1 from public.qb_ai_checks where question_id = (select nw from k141) and bank_answer is null), 'solve: the old proposals are cleared');
-- a changed question is solved again
insert into public.qb_ai_checks (question_id, model, worker, model_answer, bank_answer, agrees, checked_at)
values ((select old from k141), 'm-a:1', 'box', 0, null, null, now());
update public.qb_ai_jobs set status = 'done' where question_id = (select old from k141);
update public.qb_questions set prompt = 'Sample keyless old, changed' where id = (select old from k141);
select public.test_ok(not exists (select 1 from public.qb_ai_checks where question_id = (select old from k141)), 'solve: a changed text clears the old proposal');
select public.test_ok((select count(*) = 2 from public.qb_ai_jobs where question_id = (select old from k141) and status = 'waiting'), 'solve: and is sent again');
update public.qb_questions set status = 'fix', note = 'x' where id = (select old from k141);
select public.test_ok((select count(*) = 2 from public.qb_ai_jobs where question_id = (select old from k141) and status = 'waiting'), 'solve: a status change sends nothing new');
-- switched off: waiting solve work goes
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000141a01', true);
select public.qb_ai_solve_set(null);
reset role;
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where batch = 'solve' and status = 'waiting'), 'solve: switching off removes the waiting work');
rollback;
