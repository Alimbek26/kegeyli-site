-- 133: automatic retry of questions that ran out of thinking tokens. Invented data only. Everything is rolled back at the end.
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
  ('00000000-0000-0000-0000-000000133a01', 'a133@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000133b01', 't133@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000133a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000133b01';
update public.qb_ai_settings set auto_model = null where id;   -- no automatic queueing in this test
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 59, 'Sample topic');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where subject = 'ma' and pos = 59), 'uz', 'Sample ' || k, '["1","2","3","4"]', 1, 'draft', 't133:' || k
from generate_series(1, 4) k;
insert into public.qb_ai_workers (name, token_hash) values ('box-133', encode(digest('secret-133', 'sha256'), 'hex'));
insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
select id, 'm:133', case when import_key = 't133:4' then 32000 else 12000 end, 'test' from public.qb_questions where import_key like 't133:%';
create temp table j133 on commit drop as select * from public.qb_ai_claim('secret-133', 10, 6);
create temp table k133 on commit drop as
  select j.job_id, q.import_key from j133 j join public.qb_questions q on q.id = j.question_id;
select public.test_ok((select count(*) = 4 from k133), 'retry: the computer took the 4 sample jobs');

-- 1: stops at the limit without an answer -> back in the queue once, with 18,000
select public.qb_ai_finish('secret-133', (select job_id from k133 where import_key = 't133:1'), null, '…', 300, 11900);
select public.test_ok((select status = 'waiting' and max_tokens = 18000 and retried_at is not null and tries = 0 and worker is null
  from public.qb_ai_jobs where id = (select job_id from k133 where import_key = 't133:1')), 'retry: a question at the limit goes back with 1.5x the limit');
select public.test_ok((select count(*) = 1 from public.qb_ai_jobs where retried_at >= now() - interval '24 hours'), 'retry: it is counted as sent back today');
-- 2: no answer but far from the limit (the model gave up) -> not retried
select public.qb_ai_finish('secret-133', (select job_id from k133 where import_key = 't133:2'), null, '…', 60, 3000);
select public.test_ok((select status = 'done' and retried_at is null from public.qb_ai_jobs where id = (select job_id from k133 where import_key = 't133:2')),
  'retry: no answer far below the limit is not retried');
-- 3: answered -> done
select public.qb_ai_finish('secret-133', (select job_id from k133 where import_key = 't133:3'), 1, 'ANSWER: B', 60, 11990);
select public.test_ok((select status = 'done' from public.qb_ai_jobs where id = (select job_id from k133 where import_key = 't133:3')), 'retry: an answered question is done');
-- 4: already at the top limit -> not retried
select public.qb_ai_finish('secret-133', (select job_id from k133 where import_key = 't133:4'), null, '…', 900, 32000);
select public.test_ok((select status = 'done' and max_tokens = 32000 from public.qb_ai_jobs where id = (select job_id from k133 where import_key = 't133:4')),
  'retry: nothing above 32,000');

-- the second time at the limit it stays "no answer"
create temp table j133b on commit drop as select * from public.qb_ai_claim('secret-133', 10, 6);
select public.test_ok((select count(*) = 1 and bool_and(max_tokens = 18000) from j133b), 'retry: the computer takes it again with the new limit');
select public.qb_ai_finish('secret-133', (select job_id from j133b), null, '…', 400, 18000);
select public.test_ok((select status = 'done' and max_tokens = 18000 from public.qb_ai_jobs where id = (select job_id from j133b)), 'retry: only once');

-- started again from outside (e.g. "Again without answer"): may be retried again later
update public.qb_ai_jobs set status = 'waiting', max_tokens = 24000 where id = (select job_id from j133b);
select public.test_ok((select retried_at is null from public.qb_ai_jobs where id = (select job_id from j133b)), 'retry: a new start clears the mark');

-- switched off: nothing is sent back
update public.qb_ai_settings set retry = false where id;
create temp table j133c on commit drop as select * from public.qb_ai_claim('secret-133', 10, 6);
select public.qb_ai_finish('secret-133', (select job_id from j133c), null, '…', 400, 24000);
select public.test_ok((select status = 'done' from public.qb_ai_jobs where id = (select job_id from j133c)), 'retry: switched off = not sent back');

-- only admins switch it, and the overview shows it
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000133b01', true);
select public.test_fails($$select public.qb_ai_retry_set(true)$$, 'retry: a teacher cannot switch it');
set role anon;
select public.test_fails($$select public.qb_ai_retry_set(true)$$, 'retry: a visitor cannot switch it');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000133a01', true);
select public.test_ok(public.qb_ai_retry_set(true), 'retry: the admin switches it on');
select public.test_ok((public.qb_ai_overview() -> 'auto' ->> 'retry')::boolean and (public.qb_ai_overview() -> 'auto') ? 'retry_day',
  'retry: the overview shows the switch and the number sent back today');
reset role;
rollback;
