-- Security checks for sql/192. Own EMPTY local database, never the live one:
--   createdb kq192 && psql -v ON_ERROR_STOP=1 -d kq192 -f portal/tests/rls/192-milliy-dastur.sql   (run from the repository folder)
do $$ begin if to_regclass('public.profiles') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.touch_updated_at() returns trigger language plpgsql as $$ begin new.updated_at := now(); return new; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000000a1', 'Test Admin', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'Test Teacher', 'teacher'), ('00000000-0000-0000-0000-0000000000d1', 'Test Student', 'student');
\i portal/sql/192-milliy-dastur.sql
\i portal/sql/192-milliy-dastur.sql
\i portal/sql/194-milliy-photos.sql
\i portal/sql/194-milliy-photos.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
\set M '{"held_on":"2026-12-20","form":"group","topic":"Essays","status":"held","people":[{"id":1,"mark":"came","note":"n","next":"Draft 1","due":"2027-01-10"},{"id":2,"mark":"absent"}]}'
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
insert into public.md_students (full_name, grade) values ('Test One', 10), ('Test Two', 11), ('Test Three', 11);
select public.must_fail($q$insert into public.md_students (full_name) values (' test one ')$q$);
update public.md_students set photo = 'data:image/jpeg;base64,/9j/4AAQ==' where id = 1; select public.must_fail($q$update public.md_students set photo = 'https://x.example/a.jpg' where id = 1$q$), public.must_fail($q$update public.md_students set photo = 'data:image/jpeg;base64,' || repeat('A', 60000) where id = 1$q$);
insert into public.md_scores (student_id, kind, score) values (1, 'ielts', 6.5), (1, 'sat', 1200), (1, 'gpa', 4.42);
select public.must_fail($q$insert into public.md_scores (student_id, kind, score) values (1, 'ielts', 6.3)$q$), public.must_fail($q$insert into public.md_scores (student_id, kind, score) values (1, 'sat', 1605)$q$),
  public.must_fail($q$insert into public.md_scores (student_id, kind, score) values (1, 'gpa', 9)$q$), public.must_fail($q$insert into public.md_scores (student_id, kind, score) values (1, 'sat', 6.5)$q$);
select public.md_meeting_save(null, :'M');
do $$ begin assert (select count(*) from public.md_attend) = 2 and (select count(*) from public.md_tasks where student_id = 1 and meeting_id = 1 and due_on = '2027-01-10' and done_on is null) = 1, 'saved'; end $$;
select public.md_meeting_save(1, '{"held_on":"2026-12-21","form":"one","topic":"Essays 2","status":"held","people":[{"id":1,"mark":"late"},{"id":3}]}');
do $$ begin assert (select string_agg(student_id || coalesce(mark, '-'), ',' order by student_id) from public.md_attend) = '1late,3-', 'list replaced'; assert (select count(*) from public.md_tasks) = 1, 'no second task'; assert (select topic from public.md_meetings) = 'Essays 2', 'edited'; end $$;
-- a mistake in the middle leaves nothing behind
select public.must_fail($q$select public.md_meeting_save(null, '{"held_on":"2026-12-22","form":"group","topic":"Bad","status":"held","people":[{"id":1},{"id":99}]}')$q$), public.must_fail($q$select public.md_meeting_save(null, '{"held_on":"2026-12-22","form":"group","topic":"Bad","status":"held","people":[]}')$q$), public.must_fail($q$select public.md_meeting_save(77, '{"held_on":"2026-12-22","form":"group","topic":"Bad","status":"held","people":[{"id":1}]}')$q$);
do $$ begin assert (select count(*) from public.md_meetings) = 1, 'nothing half saved'; end $$;
-- tasks for several students
create temp table tb as select public.md_task_save(null, '{"title":"Shortlist","due_on":"2027-01-05","ids":[1,2]}') b;
update public.md_tasks set done_on = '2026-12-25' where student_id = 1 and title = 'Shortlist';
select public.md_task_save(b, '{"title":"Shortlist 5","ids":[1,3]}') from tb;
do $$ begin assert (select string_agg(student_id || coalesce(done_on::text, '-') || title, ',' order by student_id) from public.md_tasks where title like 'Short%') = '12026-12-25Shortlist 5,3-Shortlist 5', 'done mark kept, list changed'; end $$;
select public.must_fail($q$select public.md_task_save(null, '{"title":"X y","ids":[]}')$q$), public.must_fail($q$select public.md_task_save('00000000-0000-0000-0000-000000000009', '{"title":"X y","ids":[1]}')$q$);
delete from public.md_tasks where title like 'Short%'; insert into public.md_news (title) values ('News');
insert into public.md_progress (student_id, taken_on, tests, courses) values (1, '2026-12-26', 5, '[{"n":"IELTS","d":6,"t":81}]') on conflict (student_id, taken_on) do update set tests = excluded.tests;
select public.must_fail($q$insert into public.md_progress (student_id, taken_on, accuracy) values (2, '2026-12-26', 140)$q$), public.must_fail($q$insert into public.md_progress (student_id, taken_on, courses) values (2, '2026-12-26', '{}')$q$);
-- teacher and student: see nothing, write nothing
set test.uid = '00000000-0000-0000-0000-0000000000b1';
do $$ declare tb text; n int; begin foreach tb in array array['md_students','md_scores','md_meetings','md_attend','md_tasks','md_news','md_progress'] loop execute 'select count(*) from public.' || tb into n; assert n = 0, tb || ' teacher sees rows'; end loop; end $$;
select public.must_fail($q$insert into public.md_students (full_name) values ('Teacher adds')$q$), public.must_fail(format('select public.md_meeting_save(null, %L)', :'M')), public.must_fail(format('select public.md_meeting_save(1, %L)', :'M')), public.must_fail($q$select public.md_task_save(null, '{"title":"X y","ids":[1]}')$q$), public.must_fail($q$insert into public.md_news (title) values ('No')$q$);
update public.md_students set full_name = 'Changed'; delete from public.md_students; delete from public.md_tasks;
set test.uid = '00000000-0000-0000-0000-0000000000d1';
do $$ begin assert (select count(*) from public.md_students) = 0, 'student sees rows'; end $$; select public.must_fail(format('select public.md_meeting_save(null, %L)', :'M'));
reset role; set role anon; set test.uid = '';
select public.must_fail('select * from public.md_students'), public.must_fail('select * from public.md_attend'), public.must_fail(format('select public.md_meeting_save(null, %L)', :'M'));
reset role;
do $$ begin assert (select count(*) from public.md_students where full_name like 'Test%') = 3 and (select count(*) from public.md_tasks) = 1, 'teacher changed nothing'; end $$;
delete from public.md_meetings; do $$ begin assert (select count(*) from public.md_attend) = 0 and (select count(*) from public.md_tasks where meeting_id is null) = 1, 'a deleted meeting keeps the task'; end $$;
delete from public.md_students where id = 1; do $$ begin assert (select count(*) from public.md_scores) = 0 and (select count(*) from public.md_tasks) = 0, 'all goes with the student'; end $$;
\echo ALL GOOD
