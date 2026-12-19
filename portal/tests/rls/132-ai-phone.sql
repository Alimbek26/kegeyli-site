-- 132: phone worker (light jobs) and the watch notices. Invented data only. Everything is rolled back at the end.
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
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 57, 'Sample compulsory'), ('ma', 'b', '', 57, 'Sample block');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where subject = 'ma' and pos = 57 and level = lv), 'uz', 'Sample ' || i, '["1","2","3","4"]'::jsonb, 1, 'ok', 't132:' || i
  from (values (1, 'm'), (2, 'm'), (3, 'b'), (4, 'b')) v(i, lv);
delete from public.qb_ai_jobs; delete from public.qb_ai_checks; delete from public.qb_ai_workers;   -- only inside this transaction
delete from public.notifications where kind like 'qb_ai_%';
update public.qb_ai_settings set auto_model = null, digest = false, watch = false;
insert into public.qb_ai_workers (name, token_hash, info) values
  ('pc-132', encode(digest('pc-secret', 'sha256'), 'hex'), '{"version":"2.0"}'),
  ('phone-132', encode(digest('phone-secret', 'sha256'), 'hex'), '{"kind":"web"}');

-- "Add work" for a phone model: only compulsory-part questions
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132a01', true);
select public.test_ok(public.qb_ai_queue('web:qwen2.5-3b', array['ma'], array['ok'], null, 100, 12000, false) = 2, 'queue: a web model gets only the 2 compulsory questions');
select public.test_ok(public.qb_ai_queue('big:9b', array['ma'], array['ok'], null, 100, 12000, false) = 4, 'queue: a computer model gets all 4');
select public.test_fails($$select public.qb_ai_queue('web:BAD NAME', array['ma'])$$, 'queue: a strange web model name is refused');
select public.test_fails($$select public.qb_ai_auto_set('web:qwen2.5-3b', 3000)$$, 'auto: a web model cannot be the automatic one');
reset role;
select public.test_ok((select max(max_tokens) from public.qb_ai_jobs where model = 'web:qwen2.5-3b') <= 3000, 'queue: web jobs have a small thinking limit');

-- computers never take phone jobs, phones never take computer jobs
set role anon;
select public.test_ok((select count(*) from public.qb_ai_claim('pc-secret', 50, 6)) = 4, 'claim: the computer takes its 4 jobs only');
select public.test_fails($$select * from public.qb_ai_claim_web('phone-secret', 'big:9b', 5)$$, 'claim_web: a computer model name is refused');
select public.test_fails($$select * from public.qb_ai_claim_web('wrong', 'web:qwen2.5-3b', 1)$$, 'claim_web: a wrong password is refused');
select public.test_ok((select count(*) from public.qb_ai_claim_web('phone-secret', 'web:qwen2.5-3b', 5)) = 2, 'claim_web: the phone takes the 2 web jobs');
reset role;
select public.test_ok((select bool_and(model = 'big:9b') from public.qb_ai_jobs where worker = 'pc-132'), 'claim: none of them is a web job');
select public.test_ok((select bool_and(lease_until < now() + interval '21 minutes') from public.qb_ai_jobs where worker = 'phone-132'), 'claim_web: a short lease');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs j join public.qb_questions q on q.id = j.question_id join public.qb_topics t on t.id = q.topic_id
  where j.model like 'web:%' and t.level <> 'm'), 'claim_web: no block question ever reaches a phone');
-- a web job put on a block question by hand is still never handed out
insert into public.qb_ai_jobs (question_id, model, batch) select id, 'web:qwen2.5-3b', 'portal x' from public.qb_questions where import_key = 't132:3';
set role anon;
select public.test_ok((select count(*) from public.qb_ai_claim_web('phone-secret', 'web:qwen2.5-3b', 5)) = 0, 'claim_web: a block question is never given to a phone');
reset role;
delete from public.qb_ai_jobs where batch = 'portal x';

-- paused phone: nothing
update public.qb_ai_workers set paused = true where name = 'phone-132';
update public.qb_ai_jobs set status = 'waiting', worker = null where model like 'web:%';
set role anon;
select public.test_ok((select count(*) from public.qb_ai_claim_web('phone-secret', 'web:qwen2.5-3b', 5)) = 0, 'claim_web: a paused phone gets nothing');
reset role;
update public.qb_ai_workers set paused = false where name = 'phone-132';

-- web flags do not start the teachers' daily notice
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees, checked_at)
select id, 'web:qwen2.5-3b', 2, 1, false, now() + interval '1 minute' from public.qb_questions where import_key = 't132:1';
select public.test_ok(public.qb_ai_digest(true) = 0, 'digest: a phone''s flag alone sends no notice');

-- watch: only admins switch it; off = nothing
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132b01', true);
select public.test_fails($$select public.qb_ai_watch_set(true)$$, 'watch: a teacher cannot switch it on');
select public.test_fails($$select public.qb_ai_watch()$$, 'watch: a teacher cannot run it');
reset role;
set role anon;
select public.test_fails($$select public.qb_ai_watch()$$, 'watch: a guest cannot run it');
reset role;
select public.test_ok(public.qb_ai_watch() = 0, 'watch: off = no notices');

-- a silent computer (once), a sleeping phone (never)
update public.qb_ai_workers set last_seen = now() - interval '30 minutes';
update public.qb_ai_jobs set status = 'done' where true;
select public.test_ok(public.qb_ai_watch(true) = 3, 'watch: admin told about the silent computer and the 2 finished batches');
select public.test_ok((select count(*) from public.notifications where kind = 'qb_ai_offline') = 1
  and (select title like 'pc-132:%' from public.notifications where kind = 'qb_ai_offline'), 'watch: one notice, for the computer, not the phone');
select public.test_ok((select count(*) from public.notifications where kind = 'qb_ai_done') = 2, 'watch: one notice per finished batch');
select public.test_ok(not exists (select 1 from public.notifications where kind like 'qb_ai_%' and (title ~ 'Sample' or body ~ 'Sample')), 'watch: no question text');
select public.test_ok(not exists (select 1 from public.notifications where kind in ('qb_ai_offline', 'qb_ai_done') and user_id = '00000000-0000-0000-0000-000000132b01'), 'watch: teachers get none');
select public.test_ok(public.qb_ai_watch(true) = 0, 'watch: nothing is told twice');
update public.qb_ai_workers set last_seen = now() - interval '20 minutes', off_told_at = now() - interval '25 minutes' where name = 'pc-132';
select public.test_ok(public.qb_ai_watch(true) = 1, 'watch: a computer that came back and went silent again is told again');

-- switching on does not announce old things
delete from public.notifications where kind like 'qb_ai_%';
update public.qb_ai_workers set off_told_at = null;
insert into public.qb_ai_jobs (question_id, model, batch, status) select id, 'old:1', 'portal 2026-01-01 10:00', 'done' from public.qb_questions where import_key = 't132:4';
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000132a01', true);
select public.test_ok(public.qb_ai_watch_set(true), 'watch: the admin switches it on');
select public.test_ok((public.qb_ai_overview()->'auto'->>'watch')::boolean, 'overview: shows the watch switch');
select public.test_ok((select bool_or((w->>'web')::boolean) from jsonb_array_elements(public.qb_ai_overview()->'workers') w), 'overview: marks the phone');
reset role;
select public.test_ok(public.qb_ai_watch() = 0, 'watch: old batches and old silences are not announced after switching on');
select public.test_ok(not has_table_privilege('anon', 'public.qb_ai_batch_told', 'select') and not has_table_privilege('authenticated', 'public.qb_ai_batch_told', 'select'), 'tables: no grants on qb_ai_batch_told');
rollback;
