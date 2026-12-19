-- 146: a proposed key needs the same answer in every run. Invented data only. Rolled back at the end.
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
grant execute on function public.test_ok(boolean, text) to authenticated, anon;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000146a01', 'a146@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000146b01', 'm146@x', '{"full_name":"Matematika Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000146a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000146b01';
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000146b01', 'ma', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 56, 'Sample topic 146');
delete from public.qb_ai_checks; delete from public.qb_ai_jobs;   -- only inside this transaction
update public.qb_ai_settings set auto_model = null, judge_model = null, solve_models = array['m-a:1'], solve_runs = 3, retry = false;
insert into public.qb_questions (topic_id, lang, prompt, options, answer, import_key) values
  ((select id from public.qb_topics where subject = 'ma' and pos = 56), 'uz', 'Sample keyless one', '["1","2","3","4"]', null, 't146:one'),
  ((select id from public.qb_topics where subject = 'ma' and pos = 56), 'uz', 'Sample keyless two', '["1","2","3","4"]', null, 't146:two');
create temp table k146 as select (select id from public.qb_questions where import_key = 't146:one') one,
                                 (select id from public.qb_questions where import_key = 't146:two') two;
grant select on k146 to authenticated;

-- what the bridge does: take the job, save the answer (bank_answer null), mark it done
create or replace function pg_temp.solve(q bigint, a int) returns text language plpgsql as $$
begin
  update public.qb_ai_jobs set status = 'taken', worker = 'box', lease_until = now() + interval '1 hour', tries = tries + 1 where question_id = q and model = 'm-a:1';
  insert into public.qb_ai_checks (question_id, model, worker, model_answer, bank_answer, agrees, seconds, tokens, reply, checked_at)
  values (q, 'm-a:1', 'box', a, null, null, 30, 500, 'Sample reasoning', now())
  on conflict (question_id, model) do update set model_answer = excluded.model_answer, checked_at = now();
  update public.qb_ai_jobs set status = 'done', lease_until = null where question_id = q and model = 'm-a:1';
  return (select status from public.qb_ai_jobs where question_id = q and model = 'm-a:1');
end $$;

select public.test_ok(pg_temp.solve((select one from k146), 1) = 'waiting', 'vote: after run 1 the question goes back to the queue');
select public.test_ok(pg_temp.solve((select one from k146), 1) = 'waiting', 'vote: same answer in run 2: once more');
select public.test_ok(pg_temp.solve((select one from k146), 1) = 'done', 'vote: run 3 agrees: done');
select public.test_ok(public.qb_ai_solve_answers((select one from k146), 'm-a:1') = array[1, 1, 1], 'vote: three runs kept');

select public.test_ok(pg_temp.solve((select two from k146), 2) = 'waiting', 'vote: question two, run 1');
select public.test_ok(pg_temp.solve((select two from k146), 0) = 'done', 'vote: runs differ: stops at once');
select public.test_ok(public.qb_ai_solve_answers((select two from k146), 'm-a:1') = array[2, 0], 'vote: both answers kept');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000146b01', true);
select public.test_ok((select (x->>'need')::int = 3 and x->'models'->0->'runs' = '[1,1,1]'::jsonb
                         from jsonb_array_elements(public.qb_ai_suggest(array[(select one from k146)])) x), 'vote: the teacher sees the runs');
select public.test_ok((public.qb_ai_solve_info('ma') ->> 'agreed')::int = 1, 'vote: one agreed question (the other disagrees)');
select public.test_ok(public.qb_key_from_ai((select one from k146), 1) = 1, 'vote: the teacher takes B');
select public.test_ok(jsonb_array_length(public.qb_ai_suggest(array[(select one from k146)])) = 0, 'vote: nothing to suggest once there is a key');
reset role;
select public.test_ok(not exists (select 1 from public.qb_ai_solve_runs where question_id = (select one from k146)), 'vote: runs cleared with the proposal');
-- a changed text starts the count again
update public.qb_questions set prompt = 'Sample keyless two, changed' where id = (select two from k146);
select public.test_ok(not exists (select 1 from public.qb_ai_solve_runs where question_id = (select two from k146)), 'vote: a changed text clears the runs');
select public.test_ok(pg_temp.solve((select two from k146), 3) = 'waiting', 'vote: and counting starts again');
-- one run only = the old way
update public.qb_ai_settings set solve_runs = 1;
delete from public.qb_ai_checks where question_id = (select two from k146);
select public.test_ok(pg_temp.solve((select two from k146), 3) = 'done', 'vote: with 1 run the job is done after one answer');
-- only an admin changes the number
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000146b01', true);
do $$ begin perform public.qb_ai_solve_runs_set(3); raise exception 'FAIL  vote: a teacher changed the runs';
exception when others then if sqlerrm like 'FAIL%' then raise; end if; raise warning 'PASS  vote: a teacher cannot change the runs'; end $$;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000146a01', true);
select public.test_ok(public.qb_ai_solve_runs_set(9) = 5, 'vote: admin sets the runs (at most 5)');
reset role;
rollback;
