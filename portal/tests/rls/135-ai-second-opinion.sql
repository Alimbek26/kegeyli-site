-- 135: second opinion of the AI check. Invented data only. Everything is rolled back at the end.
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
  ('00000000-0000-0000-0000-000000132a01', 'a132@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000132b01', 'm132@x', '{"full_name":"Matematika Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000132a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000132b01';
delete from public.profiles where role = 'admin' and id <> '00000000-0000-0000-0000-000000132a01';   -- only inside this transaction
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000132b01', 'ma', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 57, 'Sample topic');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where subject = 'ma' and pos = 57), 'uz', 'Sample ' || i, '["1","2","3","4"]'::jsonb, 1, 'ok', 't132:' || i
  from generate_series(1, 4) i;
delete from public.qb_ai_checks; delete from public.qb_ai_jobs; delete from public.qb_ai_workers;   -- only inside this transaction
update public.qb_ai_settings set auto_model = null, judge_model = null, digest = false;
create temp table k132 (q1 bigint, q2 bigint, q3 bigint, q4 bigint);
insert into k132 select (select id from public.qb_questions where import_key = 't132:1'), (select id from public.qb_questions where import_key = 't132:2'),
  (select id from public.qb_questions where import_key = 't132:3'), (select id from public.qb_questions where import_key = 't132:4');
grant select on k132 to authenticated;

-- only an admin names the judge; not the same model as the automatic check
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132b01', true);
select public.test_fails($$select public.qb_ai_judge_set('judge:1', 16000, false)$$, 'judge: a teacher cannot set it');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132a01', true);
select public.test_fails($$select public.qb_ai_judge_set('bad name!', 16000, false)$$, 'judge: a bad model name is refused');
select public.test_fails($$select public.qb_ai_judge_set('web:qwen2.5-3b', 16000, false)$$, 'judge: a phone model can not be the judge');
reset role;
update public.qb_ai_settings set auto_model = 'first:1';
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132a01', true);
select public.test_fails($$select public.qb_ai_judge_set('first:1', 16000, false)$$, 'judge: the same model as the automatic check is refused');
reset role;
update public.qb_ai_settings set auto_model = null;

-- an old flag before the judge exists, then the judge with "send open ones too"
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees) select q4, 'first:1', 3, 1, false from k132;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132a01', true);
select public.test_ok((public.qb_ai_judge_set('judge:1', 16000, true)->>'queued')::int = 1, 'judge: open questions are sent when asked');
reset role;
select public.test_ok(exists (select 1 from public.qb_ai_jobs j, k132 where j.question_id = q4 and j.model = 'judge:1' and j.batch = 'judge'), 'judge: the old flag waits for the judge');

-- new answers of the first model: agree → no judge, disagree / no answer → judge job
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees)
select q1, 'first:1', 2, 1, false from k132 union all select q2, 'first:1', null, 1, null from k132 union all select q3, 'first:1', 1, 1, true from k132;
select public.test_ok((select count(*) from public.qb_ai_jobs j, k132 where j.model = 'judge:1' and j.question_id in (q1, q2) and j.status = 'waiting') = 2, 'judge: a disagreement and a "no answer" go to the judge');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs j, k132 where j.model = 'judge:1' and j.question_id = q3), 'judge: an agreement does not');
select public.test_ok((select count(*) from public.qb_ai_open() o where o.pending) = 3, 'judge: three questions wait for the second opinion');

-- the daily notice waits for the judge
update public.qb_ai_settings set digest = true, digest_at = now() - interval '1 hour';
delete from public.notifications where kind = 'qb_ai_open';
select public.test_ok(public.qb_ai_digest() = 0, 'digest: questions waiting for the judge are not announced yet');

-- a bridge that has only the first model gets no judge work; one that has the judge gets judge work only
insert into public.qb_ai_workers (name, token_hash, info) values
  ('w-first', encode(digest('tok-first-132', 'sha256'), 'hex'), '{"models":[{"name":"first:1"}]}'),
  ('w-judge', encode(digest('tok-judge-132', 'sha256'), 'hex'), '{"models":[{"name":"judge:1"},{"name":"first:1"}]}'),
  ('w-any', encode(digest('tok-any-132', 'sha256'), 'hex'), null);
insert into public.qb_ai_jobs (question_id, model, batch) select q3, 'first:2', null from k132;   -- a model nobody has
insert into public.qb_ai_jobs (question_id, model, batch) select q3, 'web:small-1', null from k132;   -- a phone's job
select public.test_ok((select count(*) from public.qb_ai_claim('tok-first-132', 10, 1)) = 0, 'claim: no work for models a computer does not have');
select public.test_ok((select bool_and(model = 'judge:1') and count(*) = 3 from public.qb_ai_claim('tok-judge-132', 10, 1)), 'claim: one model per claim, only models the computer has');
select public.test_ok(not exists (select 1 from public.qb_ai_claim('tok-any-132', 50, 1) c where c.model like 'web:%'), 'claim: a computer without a model list never gets a phone''s job');
reset role;

-- the judge speaks: agrees on q1 (cleared), also disagrees on q2 (stays open), agrees on q4
update public.qb_ai_jobs set status = 'done' where model = 'judge:1';
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees, checked_at)
select q1, 'judge:1', 1, 1, true, now() + interval '1 minute' from k132 union all
select q2, 'judge:1', 3, 1, false, now() + interval '1 minute' from k132 union all
select q4, 'judge:1', 1, 1, true, now() + interval '1 minute' from k132;
select public.test_ok(not exists (select 1 from public.qb_ai_jobs j where j.model = 'judge:1' and j.status = 'waiting'), 'judge: its own answers do not make new judge work');
select public.test_ok((select array_agg(o.question_id) from public.qb_ai_open() o) = (select array[q2] from k132), 'open: only the question both models doubt');
select public.test_ok(public.qb_ai_digest() = 2, 'digest: the admin and the Maths teacher hear about it after the judge');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132b01', true);
select public.test_ok(jsonb_array_length(public.qb_ai_list('open', null, 30, 0)) = 1, 'list: one card per open question');
select public.test_ok((select x->>'model' = 'judge:1' and x->>'model_answer' = '3' and x->'others'->0->>'model' = 'first:1' and (x->'others'->0->>'ok')::boolean = false
  from jsonb_array_elements(public.qb_ai_list('open', null, 30, 0)) x), 'list: the card leads with the model that gave an answer and shows the other one');
select public.test_ok((select count(*) from jsonb_array_elements(public.qb_ai_list('cleared', null, 30, 0))) = 2, 'list: two questions cleared by the second opinion');
select public.test_ok((select (x->>'cleared')::int = 2 and (x->>'open')::int = 1 from jsonb_array_elements(public.qb_ai_mine()) x where x->>'subject' = 'ma'), 'mine: open 1, cleared 2');
-- one decision closes the question for both models
select public.qb_ai_review((select q2 from k132), 'first:1', 'ok', null);
reset role;
select public.test_ok((select count(*) from public.qb_ai_checks c, k132 where c.question_id = q2 and c.review = 'ok') = 2, 'review: "fine" closes it for both models');
select public.test_ok(not exists (select 1 from public.qb_ai_open()), 'review: nothing open is left');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132b01', true);
select public.qb_ai_review((select q2 from k132), 'first:1', 'undo', null);
reset role;
select public.test_ok((select count(*) from public.qb_ai_checks c, k132 where c.question_id = q2 and c.review is null) = 2, 'review: undo opens it for both models');

-- the key changes: an old "agree" of the judge no longer clears the question
update public.qb_questions set answer = 2 where id = (select q1 from k132);
select public.test_ok(exists (select 1 from public.qb_ai_open() o, k132 where o.question_id = q1), 'open: an agreement with an older key does not clear');
rollback;
