-- Security checks for sql/200. Own EMPTY local database, never the live one:
--   createdb kq200 && psql -v ON_ERROR_STOP=1 -d kq200 -f portal/tests/rls/200-milliy-docs.sql   (run from the repository folder)
do $$ begin if to_regclass('public.profiles') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.touch_updated_at() returns trigger language plpgsql as $$ begin new.updated_at := now(); return new; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000000a1', 'Test Admin', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'Test Teacher', 'teacher'), ('00000000-0000-0000-0000-0000000000d1', 'Test Student', 'dastur');
\i portal/sql/192-milliy-dastur.sql
\i portal/sql/200-milliy-docs.sql
\i portal/sql/200-milliy-docs.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
insert into public.md_students (full_name) values ('Test One'), ('Test Two');
insert into public.md_docs (student_id, kind, title, file_path, file_name) values (1, 'id', 'ID', 'r2:aaaaaaaa-1', 'a.pdf'), (1, 'exam', 'IELTS', 'r2:aaaaaaaa-2', 'b.pdf'), (2, 'exam', 'IELTS', 'r2:aaaaaaaa-3', 'b.pdf');
select public.must_fail($q$insert into public.md_docs (student_id, kind, title, file_path, file_name) values (1, 'id', 'ID', 'r2:aaaaaaaa-4', 'a.pdf')$q$),
  public.must_fail($q$insert into public.md_docs (student_id, kind, title, file_path, file_name) values (1, 'visa', 'x', 'r2:aaaaaaaa-5', 'c.pdf')$q$),
  public.must_fail($q$insert into public.md_docs (student_id, kind, title, file_path, file_name) values (1, 'id', 'x', 'https://x.example/a.pdf', 'c.pdf')$q$),
  public.must_fail($q$insert into public.md_docs (student_id, kind, title, file_path, file_name, created_by) values (1, 'id', 'x', 'r2:aaaaaaaa-6', 'c.pdf', '00000000-0000-0000-0000-0000000000b1')$q$),
  public.must_fail($q$delete from public.md_students where id = 1$q$), public.must_fail($q$update public.md_docs set title = 'x'$q$);
set test.uid = '00000000-0000-0000-0000-0000000000b1';
do $$ begin assert (select count(*) from public.md_docs) = 0, 'teacher sees documents'; end $$;
select public.must_fail($q$insert into public.md_docs (student_id, kind, title, file_path, file_name) values (1, 'id', 'x', 'r2:aaaaaaaa-7', 'd.pdf')$q$); delete from public.md_docs;
set test.uid = '00000000-0000-0000-0000-0000000000d1'; do $$ begin assert (select count(*) from public.md_docs) = 0, 'student sees documents'; end $$; delete from public.md_docs;
reset role; set role anon; select public.must_fail('select * from public.md_docs'); reset role;
do $$ begin assert (select count(*) from public.md_docs) = 3, 'somebody else deleted a document'; end $$;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
delete from public.md_docs where student_id = 1; delete from public.md_students where id = 1; do $$ begin assert (select count(*) from public.md_students) = 1, 'after the documents the student can go'; end $$;
reset role;
\echo ALL GOOD
