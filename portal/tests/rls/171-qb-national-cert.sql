-- 171: national certificate question kinds. Invented people and questions only. Everything is rolled back at the end.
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
  ('00000000-0000-0000-0000-000000170b01', 't170@x', '{"full_name":"Fizika Muǵallim"}'),
  ('00000000-0000-0000-0000-000000170b02', 'k170@x', '{"full_name":"Ximiya Muǵallim"}');
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-000000170b01', '00000000-0000-0000-0000-000000170b02');
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000170b01', 'fiz', ''), ('00000000-0000-0000-0000-000000170b02', 'kim', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('fiz', 'c', '', 33, 'Sample matching place'), ('fiz', 'b', '', 59, 'Sample DTM place');
select set_config('t.c', (select id::text from public.qb_topics where subject = 'fiz' and level = 'c' and pos = 33), true);
select set_config('t.b', (select id::text from public.qb_topics where subject = 'fiz' and level = 'b' and pos = 59), true);
select public.test_fails($$insert into public.qb_topics (subject, level, lang, pos, name) values ('fiz', 'c', '', 46, 'Too far')$$, 'a certificate place stops at 45');
update public.qb_ai_settings set auto_model = 'qwen-test:1b', auto_tokens = 4000 where id;

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000170b01', true);
select set_config('t.m', public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Sample matching task', 'match', '["a","b","c","d","e","f"]', 4, null, 2.2)::text, true);
select set_config('t.w', public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Sample written task', 'write', '[]', null, '{"a":" 12 ","b":"3,5","x":"no"}', 3.1)::text, true);
select set_config('t.wn', public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Sample written task without key', 'write', '[]', null, null, null)::text, true);
select set_config('t.e', public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Sample essay task', 'essay', '[]', null, null, 10)::text, true);
select public.test_ok((select key_text = '{"a":"12","b":"3,5"}'::jsonb and points = 3.1 and answer is null from public.qb_list('fiz', 'c', null, null) where id = current_setting('t.w')::bigint), 'written key is trimmed, extra parts dropped, points kept');
select public.test_ok((select kind = 'match' and points = 2.2 from public.qb_kinds(array[current_setting('t.m')::bigint])), 'qb_kinds tells the kind');
select public.test_ok((select count(*) = 1 from public.qb_list('fiz', 'c', null, 'nokey')), 'only the written task without a key is in the no-key list');
select public.test_ok(public.qb_nokey_count('fiz', 'c') = 1, 'no-key count agrees');
select public.test_ok(public.qb_set(array[current_setting('t.m')::bigint, current_setting('t.w')::bigint, current_setting('t.e')::bigint], 'ok') = 3, 'matching, written (with key) and essay can be approved');
select public.test_fails($$select public.qb_set(array[current_setting('t.wn')::bigint], 'ok')$$, 'a written task without a key cannot be approved');
select public.test_fails($$select public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Five options', 'match', '["a","b","c","d","e"]', 1, null, null)$$, 'matching needs 6 options');
select public.test_fails($$select public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Key G', 'match', '["a","b","c","d","e","f"]', 6, null, null)$$, 'a matching key outside A-F is refused');
select public.test_fails($$select public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'No part a', 'write', '[]', null, '{"b":"1"}', null)$$, 'a written key needs part a');
select public.test_fails($$select public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Too many points', 'write', '[]', null, '{"a":"1"}', 99)$$, 'points are limited');
select public.test_fails($$select public.qb_save_kind(null, current_setting('t.b')::bigint, 'uz', 'Certificate kind on a DTM place', 'abcd', '["1","2","3","4"]', 0, null, null)$$, 'qb_save_kind refuses DTM places');
select set_config('t.a', public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Sample A-D task', 'abcd', '["1","2","3","4"]', 1, null, 1.3)::text, true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000170b02', true);
select public.test_fails($$select public.qb_save_kind(null, current_setting('t.c')::bigint, 'uz', 'Wrong subject', 'essay', '[]', null, null, null)$$, 'a chemistry teacher cannot write physics');
select public.test_ok((select count(*) = 0 from public.qb_kinds(array[current_setting('t.m')::bigint])), 'and cannot read its kind');
reset role;
select public.test_fails($$update public.qb_questions set topic_id = current_setting('t.b')::bigint where id = current_setting('t.m')::bigint$$, 'a matching task can never move to a DTM place');
select public.test_fails($$update public.qb_questions set status = 'ok' where id = current_setting('t.wn')::bigint$$, 'the table itself refuses an approved written task without a key');
select public.test_ok(not exists (select 1 from public.qb_ai_jobs where question_id in (current_setting('t.m')::bigint, current_setting('t.w')::bigint, current_setting('t.wn')::bigint, current_setting('t.e')::bigint)), 'the AI check skips matching, written and essay tasks');
select public.test_ok(exists (select 1 from public.qb_ai_jobs where question_id = current_setting('t.a')::bigint), 'the AI check still takes A-D certificate tasks');
select public.test_ok((select kind = 'abcd' from public.qb_questions where topic_id = current_setting('t.b')::bigint limit 1) is not false, 'old questions stay A-D');
rollback;
