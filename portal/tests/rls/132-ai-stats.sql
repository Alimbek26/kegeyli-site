-- 132: statistics of the AI check (on/off history + qb_ai_stats). Invented data only. Everything is rolled back at the end.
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
  ('00000000-0000-0000-0000-000000131a01', 'a131@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000131b01', 't131@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000131a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000131b01';
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 58, 'Sample topic');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where subject = 'ma' and pos = 58), 'uz', 'Sample ' || k, '["1","2","3","4"]', 1, 'draft', 't131:' || k
from generate_series(1, 4) k;
insert into public.qb_ai_workers (name, token_hash, last_seen, info) values ('box-131', 'h131', now() - interval '1 hour', '{"inbox": 0}');

-- the trigger: a call writes its 10-minute slot; a call with questions in hand marks it busy; paused never counts as busy
update public.qb_ai_workers set last_seen = now(), info = '{"inbox": 0}' where name = 'box-131';
select public.test_ok((select count(*) = 1 and bool_and(not busy) from public.qb_ai_seen where worker = 'box-131' and slot = public.qb_ai_slot(now())), 'seen: an idle call writes an "on" slot');
update public.qb_ai_workers set last_seen = now() + interval '1 second', info = '{"inbox": 3}' where name = 'box-131';
select public.test_ok((select busy from public.qb_ai_seen where worker = 'box-131' and slot = public.qb_ai_slot(now() + interval '1 second')), 'seen: questions in hand mark the slot busy');
update public.qb_ai_workers set last_seen = now() - interval '30 minutes', info = '{"inbox": 5}', paused = true where name = 'box-131';
select public.test_ok((select not busy from public.qb_ai_seen where worker = 'box-131' and slot = public.qb_ai_slot(now() - interval '30 minutes')), 'seen: a paused computer is on but not busy');
update public.qb_ai_workers set paused = false where name = 'box-131';
select public.test_ok((select count(*) from public.qb_ai_seen where worker = 'box-131') = 2
  or (select count(*) from public.qb_ai_seen where worker = 'box-131') = 3, 'seen: a change that is not a call writes nothing new');

-- invented checks: two answered (one agrees), one stopped at the thinking limit
insert into public.qb_ai_jobs (question_id, model, status, worker, max_tokens)
select id, 'm:131', 'done', 'box-131', 10000 from public.qb_questions where import_key like 't131:%';
insert into public.qb_ai_checks (question_id, model, worker, model_answer, bank_answer, agrees, seconds, tokens, checked_at) values
  ((select id from public.qb_questions where import_key = 't131:1'), 'm:131', 'box-131', 1, 1, true, 60, 2000, now()),
  ((select id from public.qb_questions where import_key = 't131:2'), 'm:131', 'box-131', 2, 1, false, 90, 4000, now()),
  ((select id from public.qb_questions where import_key = 't131:3'), 'm:131', 'box-131', null, 1, null, 300, 10000, now() - interval '2 days');

-- only admins read the statistics; nobody reads the history table directly
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000131b01', true);
select public.test_fails($$select public.qb_ai_stats(14)$$, 'stats: a teacher cannot read them');
select public.test_fails($$select count(*) from public.qb_ai_seen$$, 'stats: the history table is closed to pages');
set role anon;
select public.test_fails($$select public.qb_ai_stats(14)$$, 'stats: a visitor cannot read them');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000131a01', true);
create temp table s131 as select public.qb_ai_stats(14) as s;
reset role;
select public.test_ok((select (x->>'hit')::int = 1 and (x->>'none')::int = 1 and (x->>'answered')::int = 2 and (x->>'limit')::int = 10000
  from s131, jsonb_array_elements(s->'models') x where x->>'model' = 'm:131'), 'stats: the limit row counts answers and the one that hit the limit');
select public.test_ok((select (x->>'n')::int = 3 and (x->>'agree_pct')::int = 33 and (x->>'on_h')::numeric > 0
  from s131, jsonb_array_elements(s->'workers') x where x->>'name' = 'box-131'), 'stats: the computer row has its checks, agreement and hours on');
select public.test_ok((select jsonb_array_length(x->'days') = 14 and length(x->'days'->0->>'s') = 144 and (x->'days'->0->>'s') ~ '[12]'
  from s131, jsonb_array_elements(s->'timeline') x where x->>'name' = 'box-131'), 'stats: the timeline has 14 days of 144 slots with today marked');
select public.test_ok((select jsonb_array_length(s->'daily') = 14 and (s->'daily'->13->>'n')::int >= 2 from s131), 'stats: checks per day end with today');
select public.test_ok((select (s->'progress'->>'checked')::int >= 3 and (s->'progress'->>'usable')::int >= 4 from s131), 'stats: progress through the bank');
select public.test_ok((select (s->'cost'->>'out_tokens')::int >= 16000 and (s->'cost'->>'in_chars')::int > 0 from s131), 'stats: the cost numbers count tokens and text');
select public.test_ok((select (public.qb_ai_stats(500)->>'days')::int = 60 from (select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000131a01', true)) z), 'stats: at most 60 days');
rollback;
