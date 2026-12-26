-- Security checks for sql/191. Own EMPTY local database, never the live one:
--   createdb kq191 && psql -v ON_ERROR_STOP=1 -d kq191 -f portal/tests/rls/191-cert-check-ok.sql   (run from the repository folder)
do $$ begin if to_regclass('public.students') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create table public.students (id uuid primary key, current_class_id bigint);
create table public.student_exam_certificates (id bigint primary key, student_id uuid references public.students(id));
create table public.teacher_classes (profile_id uuid, class_id bigint, role text);
create function public.is_staff() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role in ('teacher', 'admin')) $$;
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.is_head_of(cid bigint) returns boolean language sql stable security definer as $$ select exists (select 1 from public.teacher_classes where class_id = cid and role = 'head' and profile_id = auth.uid()) $$;
create function public.student_class(s uuid) returns bigint language sql stable security definer as $$ select current_class_id from public.students where id = s $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000000a1', 'Test Admin', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'Test Head', 'teacher'), ('00000000-0000-0000-0000-0000000000d1', 'Test Student', 'student');
insert into public.students values ('00000000-0000-0000-0000-000000000001', 1), ('00000000-0000-0000-0000-000000000002', 2);
insert into public.student_exam_certificates values (1, '00000000-0000-0000-0000-000000000001'), (2, '00000000-0000-0000-0000-000000000002');
insert into public.teacher_classes values ('00000000-0000-0000-0000-0000000000b1', 1, 'head');
\i portal/sql/191-cert-check-ok.sql
\i portal/sql/191-cert-check-ok.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
set role anon; select public.must_fail('select public.cc_ok_list()'); select public.must_fail($q$select public.cc_ok_set('[{"c":1,"k":"dates","s":"x"}]', true)$q$); reset role;
set role authenticated;
set test.uid = '00000000-0000-0000-0000-0000000000d1';   -- a student: nothing
select public.must_fail('select public.cc_ok_list()'); select public.must_fail($q$select public.cc_ok_set('[{"c":1,"k":"dates","s":"x"}]', true)$q$); select public.must_fail('select * from public.cert_check_ok');
set test.uid = '00000000-0000-0000-0000-0000000000b1';   -- class teacher: own class only
select public.cc_ok_set('[{"c":1,"k":"dates","s":"a"}]', true);
select public.must_fail($q$select public.cc_ok_set('[{"c":2,"k":"dates","s":"a"}]', true)$q$); select public.must_fail($q$select public.cc_ok_set('[{"c":1,"k":"band","s":"a"},{"c":2,"k":"band","s":"a"}]', true)$q$);
select public.must_fail($q$select public.cc_ok_set('[{"c":99,"k":"dates","s":"a"}]', true)$q$); select public.must_fail('insert into public.cert_check_ok(cert_id, code, sig) values (2, ''dates'', ''x'')');
set test.uid = '00000000-0000-0000-0000-0000000000a1';   -- admin: all; a second mark replaces the first
select public.cc_ok_set('[{"c":1,"k":"dates","s":"b"},{"c":2,"k":"dates","s":"b"}]', true);
do $$ declare j jsonb := public.cc_ok_list(); begin assert jsonb_array_length(j) = 2, 'two marks'; assert (select bool_and(x ->> 's' = 'b' and x ->> 'who' = 'Test Admin') from jsonb_array_elements(j) x), 'newest mark counts'; end $$;
select public.must_fail('select public.cc_ok_set(''[]'', true)'); select public.must_fail($q$select public.cc_ok_set('[{"c":1,"k":"DROP x","s":"a"}]', true)$q$);
set test.uid = '00000000-0000-0000-0000-0000000000b1'; select public.must_fail($q$select public.cc_ok_set('[{"c":2,"k":"dates","s":""}]', false)$q$);
set test.uid = '00000000-0000-0000-0000-0000000000a1'; select public.cc_ok_set('[{"c":2,"k":"dates","s":""}]', false);
reset role; delete from public.student_exam_certificates where id = 1;
do $$ begin assert (select count(*) from public.cert_check_ok) = 0, 'marks go with the certificate'; end $$;
\echo ALL GOOD
