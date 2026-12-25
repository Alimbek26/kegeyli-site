-- Security checks for sql/195. Own EMPTY local database, never the live one:
--   createdb kq195 && psql -v ON_ERROR_STOP=1 -d kq195 -f portal/tests/rls/195-uni-goals.sql   (run from the repository folder)
do $$ begin if to_regclass('public.students') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, role text);
create table public.students (id uuid primary key, profile_id uuid, class_id bigint);
create table public.universities (id bigint primary key, name text);
create table public.teacher_classes (profile_id uuid, class_id bigint, role text);
-- the same rules as sql/06 and sql/27
create function public.can_counsel(sid uuid) returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') or exists (select 1 from public.teacher_classes t join public.students s on s.class_id = t.class_id where s.id = sid and t.role = 'head' and t.profile_id = auth.uid()) $$;
create function public.is_own_student(sid uuid) returns boolean language sql stable security definer as $$ select exists (select 1 from public.students where id = sid and profile_id = auth.uid()) $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000000a1', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'teacher'), ('00000000-0000-0000-0000-0000000000b2', 'teacher'), ('00000000-0000-0000-0000-0000000000d1', 'student'), ('00000000-0000-0000-0000-0000000000d2', 'student');
insert into public.students values ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000d1', 1), ('00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-0000000000d2', 2);
insert into public.universities select i, 'Test University ' || i from generate_series(1, 5) i;
insert into public.teacher_classes values ('00000000-0000-0000-0000-0000000000b1', 1, 'head'), ('00000000-0000-0000-0000-0000000000b2', 1, 'subject');
\i portal/sql/195-uni-goals.sql
\i portal/sql/195-uni-goals.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
create function public.seen(want int) returns void language plpgsql as $$ begin if (select count(*) from public.uni_goals) <> want then raise exception 'sees % rows, not %', (select count(*) from public.uni_goals), want; end if; end $$;
grant execute on function public.must_fail(text), public.seen(int) to anon, authenticated;
\set s1 '\'00000000-0000-0000-0000-000000000001\''
set role anon; select public.must_fail('select * from public.uni_goals'); select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[]')$q$); reset role;
set role authenticated;
set test.uid = '00000000-0000-0000-0000-0000000000d1';   -- a student: own goals only
select public.ug_save(:s1, '[{"u":3,"ielts":7,"sat":1450},{"u":1,"ielts":null,"sat":null}]'); select public.seen(2);
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000002', '[{"u":1}]')$q$);
select public.must_fail('insert into public.uni_goals(student_id, university_id, place) values (''00000000-0000-0000-0000-000000000001'', 2, 3)');
select public.must_fail('update public.uni_goals set place = 3'); select public.must_fail('delete from public.uni_goals');
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[{"u":1},{"u":2},{"u":3},{"u":4}]')$q$);   -- four
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[{"u":1},{"u":1}]')$q$);                 -- the same one twice
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[{"u":99}]')$q$);
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[{"u":1,"ielts":7.3}]')$q$);
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[{"u":1,"sat":1700}]')$q$);
select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '{"u":1}')$q$); select public.must_fail($q$select public.ug_save(null, '[]')$q$);
select public.seen(2);   -- a refused save leaves the old list
set test.uid = '00000000-0000-0000-0000-0000000000d2'; select public.seen(0); select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[]')$q$);
set test.uid = '00000000-0000-0000-0000-0000000000b2'; select public.seen(0); select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000001', '[]')$q$);   -- another teacher
set test.uid = '00000000-0000-0000-0000-0000000000b1'; select public.seen(2); select public.ug_save(:s1, '[{"u":1,"sat":1300},{"u":3}]'); select public.must_fail($q$select public.ug_save('00000000-0000-0000-0000-000000000002', '[]')$q$);   -- class teacher: own class
do $$ begin assert (select university_id from public.uni_goals where place = 1) = 1, 'the new order counts'; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000a1'; select public.ug_save('00000000-0000-0000-0000-000000000002', '[{"u":5}]'); select public.seen(3); select public.ug_save(:s1, '[]'); select public.seen(1);
reset role; delete from public.students where id = '00000000-0000-0000-0000-000000000002';
do $$ begin assert (select count(*) from public.uni_goals) = 0, 'goals go with the student'; end $$;
\echo ALL GOOD
