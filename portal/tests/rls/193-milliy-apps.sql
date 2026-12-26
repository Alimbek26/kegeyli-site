-- Security checks for sql/193. Own EMPTY local database, never the live one:
--   createdb kq193 && psql -v ON_ERROR_STOP=1 -d kq193 -f portal/tests/rls/193-milliy-apps.sql   (run from the repository folder)
do $$ begin if to_regclass('public.profiles') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.touch_updated_at() returns trigger language plpgsql as $$ begin new.updated_at := now(); return new; end $$;
create table public.universities (id bigint primary key, name text);
insert into public.universities values (1, 'Alfa'), (2, 'Beta');
insert into public.profiles values ('00000000-0000-0000-0000-0000000000a1', 'Test Admin', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'Test Teacher', 'teacher');
\i portal/sql/192-milliy-dastur.sql
\i portal/sql/193-milliy-apps.sql
\i portal/sql/193-milliy-apps.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
insert into public.md_students (full_name) values ('Test One'), ('Test Two');
insert into public.md_apps (student_id, university_id, program, scholarship_pct) values (1, 1, 'IT', 50), (1, 1, 'Law', null), (2, 1, 'IT', null);
select public.must_fail($q$insert into public.md_apps (student_id, university_id, program) values (1, 1, 'it')$q$), public.must_fail($q$insert into public.md_apps (student_id, university_id, scholarship_pct) values (1, 2, 101)$q$), public.must_fail($q$insert into public.md_apps (student_id, university_id, stage) values (1, 2, 'won')$q$),
  public.must_fail($q$insert into public.md_apps (student_id, university_id, portal_url) values (1, 2, 'javascript:alert(1)')$q$), public.must_fail($q$insert into public.md_apps (student_id, university_id, checklist) values (1, 2, '{}')$q$);
set test.uid = '00000000-0000-0000-0000-0000000000b1';
do $$ begin assert (select count(*) from public.md_apps) = 0, 'teacher sees rows'; end $$; select public.must_fail($q$insert into public.md_apps (student_id, university_id) values (2, 2)$q$); update public.md_apps set notes = 'x'; delete from public.md_apps;
reset role; set role anon; select public.must_fail('select * from public.md_apps'); reset role;
do $$ begin assert (select count(*) from public.md_apps where notes is null) = 3, 'teacher changed nothing'; end $$; select public.must_fail('delete from public.universities where id = 1');
delete from public.md_students where id = 1; do $$ begin assert (select count(*) from public.md_apps) = 1, 'goes with the student'; end $$;
\echo ALL GOOD
