-- 36: import_graduates(). Invented people only. Everything is rolled back at the end.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000036a1', 'a36@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000036c1', 'c36@x', '{"full_name":"Muǵallim Sınaq"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000036a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000036c1';

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000036c1', true);
do $$ begin
  perform public.import_graduates('[{"full_name":"Testov Ayzat","import_key":"t36:1","left_on":"2031-06-30"}]');
  raise exception 'FAIL  a teacher could add graduates';
exception when others then
  if sqlerrm not like 'Only the administrator%' then raise exception 'FAIL  teacher import refused for the wrong reason: %', sqlerrm; end if;
  raise warning 'PASS  only an admin can import graduates';
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000036a1', true);
select public.import_graduates('[{"full_name":"Testov  Ayzat","import_key":"t36:1","left_on":"2031-06-30","left_reason":"11Z klass, 2031"},
  {"full_name":"Sınaqova Gúlnar","import_key":"t36:2","left_on":"2032-06-30"},
  {"full_name":"X","import_key":"t36:3"}, {"full_name":"Kilt Joq"}]'::jsonb);
select public.test_ok((select count(*) = 2 from public.students where import_key like 't36:%' and status = 'graduated'
  and current_class_id is null and student_code is not null), 'admin adds graduates with a student code and no class');
select public.test_ok((select full_name = 'Testov Ayzat' and left_on = '2031-06-30' and left_reason = '11Z klass, 2031'
  from public.students where import_key = 't36:1'), 'name tidied, leaving date and reason kept');
select public.test_ok((select (r -> 'errors') @> '[{"error":"name"}]' and (r -> 'errors') @> '[{"error":"import_key"}]'
  from (select public.import_graduates('[{"full_name":"X","import_key":"t36:3"},{"full_name":"Kilt Joq"}]'::jsonb) r) q),
  'too-short names and rows without an import key are refused');
select public.test_ok((select jsonb_array_length(r -> 'added') = 0 and jsonb_array_length(r -> 'skipped') = 1
  from (select public.import_graduates('[{"full_name":"Testov Ayzat","import_key":"t36:1"}]'::jsonb) r) q)
  and (select count(*) = 1 from public.students where import_key = 't36:1'), 'running the import twice adds nobody again');
select public.test_ok((select count(*) = 0 from public.enrollments e join public.students s on s.id = e.student_id
  where s.import_key like 't36:%'), 'graduates are not put into any class');
rollback;
