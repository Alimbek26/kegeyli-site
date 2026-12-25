-- Security checks for sql/199. Own EMPTY local database, never the live one:
--   createdb kq199 && psql -v ON_ERROR_STOP=1 -d kq199 -f portal/tests/rls/199-milliy-gmail.sql   (run from the repository folder)
do $$ begin if to_regclass('public.profiles') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text, requested_role text, constraint profiles_role_check check (role <> 'dastur'));
create table public.teachers (profile_id uuid);
create schema extensions; create extension pgcrypto schema extensions; grant usage on schema extensions to authenticated;
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.touch_updated_at() returns trigger language plpgsql as $$ begin new.updated_at := now(); return new; end $$;
create table public.universities (id bigint primary key, name text, country text, website text, ielts_min numeric, sat_min int);
insert into public.universities (id, name) values (1, 'Alfa'), (2, 'Beta');
insert into public.profiles (id, full_name, role) values ('00000000-0000-0000-0000-0000000000a1', 'Test Admin', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'Test Teacher', 'teacher');
\i portal/sql/192-milliy-dastur.sql
\i portal/sql/194-milliy-photos.sql
\i portal/sql/193-milliy-apps.sql
\i portal/sql/196-milliy-rating.sql
create table public.notifications (id bigint generated always as identity primary key, user_id uuid, kind text, title text, body text, link text, created_at timestamptz default now());
create table public.telegram_links (profile_id uuid primary key);
\i portal/sql/197-milliy-reports.sql
create table auth.users (id uuid primary key, email text, email_confirmed_at timestamptz);
\i portal/sql/198-milliy-students.sql
\i portal/sql/199-milliy-gmail.sql
\i portal/sql/199-milliy-gmail.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
insert into public.profiles (id, full_name, role) select ('00000000-0000-0000-0000-0000000000c' || i)::uuid, 'Account ' || i, case i when 4 then 'guest' when 5 then 'student' else 'pending' end from generate_series(1, 5) i;
insert into auth.users select id, case right(id::text, 2) when 'c1' then 'Al.Fa+x@gmail.com' when 'c2' then 'beta@gmail.com' when 'c3' then 'nobody@gmail.com' when 'c4' then 'guest@gmail.com' when 'b1' then 'teacher@gmail.com' else 'pupil@mail.example' end, case when right(id::text, 2) <> 'c2' then now() end from public.profiles where role <> 'admin';
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
insert into public.md_students (full_name, gmail) values ('Test One', 'alfa@gmail.com'), ('Test Two', 'beta@gmail.com'), ('Test Three', 'guest@gmail.com'), ('Test Four', 'teacher@gmail.com'), ('Test Five', 'pupil@mail.example');
select public.must_fail($q$insert into public.md_students (full_name, gmail) values ('Test Six', 'A.L.F.A@Gmail.com')$q$), public.must_fail($q$insert into public.md_students (full_name, gmail) values ('Test Six', 'no address')$q$);
set test.uid = '00000000-0000-0000-0000-0000000000c1'; do $$ begin assert public.md_me() is null; assert public.md_enter(), 'dots, capitals and +word are the same Gmail'; assert public.md_me() #>> '{me,full_name}' = 'Test One' and public.md_me()::text not like '%gmail%', 'never the address'; assert not public.md_enter(), 'once'; assert (select count(*) from public.md_students) = 0; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000c2'; do $$ begin assert not public.md_enter(), 'an address that is not proved'; assert public.md_me() is null; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000c3'; do $$ begin assert not public.md_enter(), 'unknown'; end $$; set test.uid = '00000000-0000-0000-0000-0000000000c4'; do $$ begin assert not public.md_enter(), 'guest'; end $$; set test.uid = '00000000-0000-0000-0000-0000000000b1'; do $$ begin assert not public.md_enter(), 'teacher'; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000c5'; do $$ begin assert public.md_enter(); end $$;
reset role; update auth.users set email_confirmed_at = now(); update public.md_students set status = 'left' where id = 2; set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000c2'; do $$ begin assert not public.md_enter(), 'left'; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000a1'; select public.md_unlink(1); do $$ begin assert (select gmail is null from public.md_students where id = 1), 'the address goes too'; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000c1'; do $$ begin assert not public.md_enter() and public.md_me() is null, 'does not come back'; end $$; select public.must_fail('select public.md_unlink(5)');
reset role; do $$ begin assert (select role from public.profiles where right(id::text, 2) = 'c1') = 'pending' and (select role from public.profiles where right(id::text, 2) = 'c5') = 'student'; end $$; set role anon; select public.must_fail('select public.md_enter()'); reset role;
\echo ALL GOOD
