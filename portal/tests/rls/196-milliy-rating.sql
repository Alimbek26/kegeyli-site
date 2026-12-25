-- Security checks for sql/196. Own EMPTY local database, never the live one:
--   createdb kq196 && psql -v ON_ERROR_STOP=1 -d kq196 -f portal/tests/rls/196-milliy-rating.sql   (run from the repository folder)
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
\i portal/sql/196-milliy-rating.sql
\i portal/sql/196-milliy-rating.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
insert into public.md_students (full_name) values ('Test One'), ('Test Two');
insert into public.md_rating (student_id, category, points) values (1, 'olymp', 4), (1, 'ielts', null), (2, 'olymp', 0.5);
select public.must_fail($q$insert into public.md_rating (student_id, category) values (1, 'olymp')$q$), public.must_fail($q$insert into public.md_rating (student_id, category) values (1, 'chess')$q$), public.must_fail($q$insert into public.md_rating (student_id, category, points) values (1, 'sat', 101)$q$),
  public.must_fail($q$insert into public.md_rating (student_id, category, state) values (1, 'sat', 'won')$q$), public.must_fail($q$insert into public.md_rating (student_id, category, items) values (1, 'sat', '{}')$q$);
set test.uid = '00000000-0000-0000-0000-0000000000b1';
do $$ begin assert (select count(*) from public.md_rating) = 0, 'teacher sees rows'; end $$; select public.must_fail($q$insert into public.md_rating (student_id, category) values (2, 'sat')$q$); update public.md_rating set note = 'x'; delete from public.md_rating;
reset role; set role anon; select public.must_fail('select * from public.md_rating'); reset role;
do $$ begin assert (select count(*) from public.md_rating where note is null) = 3, 'teacher changed nothing'; end $$;
delete from public.md_students where id = 1; do $$ begin assert (select count(*) from public.md_rating) = 1, 'goes with the student'; end $$;
\echo ALL GOOD
