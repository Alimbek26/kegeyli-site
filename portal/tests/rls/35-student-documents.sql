-- 35: student documents. Invented people only. Everything is rolled back at the end.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000035a1', 'a35@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000035c1', 'c35@x', '{"full_name":"Klass Basshısı"}'),
  ('00000000-0000-0000-0000-0000000035c2', 'c35b@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000035d1', 'd35@x', '{"full_name":"Oqıwshı Testova"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000035a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000035c1', '00000000-0000-0000-0000-0000000035c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000035d1';
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2035/2036', '2035-09-02', '2036-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2035/2036', '11-T', 11, 'T');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Oqıwshı Testova', 2035, (select id from public.classes where name = '11-T'), '00000000-0000-0000-0000-0000000035d1', 't35:1'),
  ('Pitkergen Sınaqov', 2030, null, null, 't35:2');
update public.students set status = 'graduated' where import_key = 't35:2';
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000035c1', (select id from public.classes where name = '11-T'), 'head');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000035a1', true);
insert into public.student_documents (student_id, kind, file_path, file_name, source)
  select id, 'mandat', 'r2:0b1c2d3e-0000-4000-8000-000000000001', 'mandat.pdf', 'notion:test' from public.students where import_key = 't35:2';
insert into public.student_documents (student_id, kind, file_path, source)
  select id, 'spravka', 'r2:0b1c2d3e-0000-4000-8000-000000000002', 'notion:test' from public.students where import_key = 't35:1';
select public.test_ok((select count(*) = 2 from public.student_documents), 'admin adds and sees documents (also of a graduate)');
do $$ begin
  insert into public.student_documents (student_id, kind, file_path, source)
    select id, 'mandat', 'r2:0b1c2d3e-0000-4000-8000-000000000009', 'notion:test' from public.students where import_key = 't35:2';
  raise exception 'FAIL  same document imported twice';
exception when unique_violation then raise warning 'PASS  running the import twice does not add the same document again';
end $$;
do $$ begin
  insert into public.student_documents (student_id, kind, file_path) select id, 'mandat', 'https://example.com/x.pdf' from public.students where import_key = 't35:2';
  raise exception 'FAIL  outside link accepted';
exception when check_violation then raise warning 'PASS  only private Cloudflare files (r2:...) can be attached';
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000035c1', true);
select public.test_ok((select count(*) = 1 from public.student_documents), 'the class head sees only their own class''s documents');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000035c2', true);
select public.test_ok((select count(*) = 0 from public.student_documents), 'another teacher sees none');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000035d1', true);
select public.test_ok((select count(*) = 0 from public.student_documents), 'a student does not see the documents (not even their own)');
do $$ begin
  insert into public.student_documents (student_id, kind, file_path) select id, 'other', 'r2:0b1c2d3e-0000-4000-8000-000000000003' from public.students where import_key = 't35:1';
  raise exception 'FAIL  student added a document';
exception when insufficient_privilege then raise warning 'PASS  a student cannot add documents';
end $$;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000035c1', true);
delete from public.student_documents;
reset role;
select public.test_ok((select count(*) = 2 from public.student_documents), 'only admins can delete documents (the class head''s delete removed nothing)');
set role anon;
do $$ begin perform 1 from public.student_documents; raise exception 'FAIL  visitor read documents';
exception when insufficient_privilege then raise warning 'PASS  visitors (not signed in) cannot read documents'; end $$;
reset role;
rollback;
