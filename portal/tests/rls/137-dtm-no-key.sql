-- 137: questions without an answer key. Invented people and questions only. Everything is rolled back at the end.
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
  ('00000000-0000-0000-0000-000000137b01', 't137@x', '{"full_name":"Matematika Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000137a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000137b01';
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000137b01', 'ma', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 57, 'Sample topic');
select set_config('t.tp', (select id::text from public.qb_topics where pos = 57 and subject = 'ma'), true);
update public.qb_ai_settings set auto_model = 'qwen-test:1b', auto_tokens = 4000 where id;

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137b01', true);
select set_config('t.nk', public.qb_save(null, current_setting('t.tp')::bigint, 'uz', 'Sample question without key', '["1","2","3","4"]', null)::text, true);
select set_config('t.wk', public.qb_save(null, current_setting('t.tp')::bigint, 'uz', 'Sample question with key', '["1","2","3","4"]', 2)::text, true);
select public.test_ok((select answer is null and status = 'draft' from public.qb_list('ma', 'm', null, null) where id = current_setting('t.nk')::bigint), 'teacher saves a question without a key as a draft');
select public.test_ok((select count(*) = 1 from public.qb_list('ma', 'm', null, 'nokey') where topic = 'Sample topic'), 'nokey list shows only the question without a key');
select public.test_ok(public.qb_nokey_count('ma', 'm') >= 1, 'nokey count');
select public.test_fails($$select public.qb_set(array[current_setting('t.nk')::bigint], 'ok')$$, 'a question without a key cannot be approved');
select public.test_fails($$select public.qb_save(null, current_setting('t.tp')::bigint, 'uz', 'Bad key', '["1","2","3","4"]', 7)$$, 'a key outside A-D is refused');
select public.test_ok(public.qb_set(array[current_setting('t.wk')::bigint], 'ok') = 1, 'a question with a key is approved');
reset role;
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where question_id = current_setting('t.nk')::bigint), 'AI check queue skips a question without a key');
select public.test_ok(exists (select 1 from public.qb_ai_jobs where question_id = current_setting('t.wk')::bigint), 'AI check queue still takes a question with a key');
select public.test_fails($$update public.qb_questions set status = 'ok' where id = current_setting('t.nk')::bigint$$, 'the table itself refuses an approved question without a key');
-- taking a key away: back to draft, waiting AI job removed
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137b01', true);
select public.qb_save(current_setting('t.wk')::bigint, current_setting('t.tp')::bigint, 'uz', 'Sample question with key', '["1","2","3","4"]', null);
reset role;
select public.test_ok((select answer is null and status = 'draft' from public.qb_questions where id = current_setting('t.wk')::bigint), 'removing the key puts the question back to draft');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where question_id = current_setting('t.wk')::bigint and status = 'waiting'), 'its waiting AI job is removed');
rollback;
