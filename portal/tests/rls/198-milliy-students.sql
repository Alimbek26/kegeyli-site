-- Security checks for sql/198. Own EMPTY local database, never the live one:
--   createdb kq198 && psql -v ON_ERROR_STOP=1 -d kq198 -f portal/tests/rls/198-milliy-students.sql   (run from the repository folder)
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
\i portal/sql/198-milliy-students.sql
\i portal/sql/198-milliy-students.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
insert into public.profiles (id, full_name, role) select ('00000000-0000-0000-0000-0000000000c' || i)::uuid, 'Account ' || i, case i when 4 then 'guest' when 5 then 'student' else 'pending' end from generate_series(1, 5) i;
create table public.t (k text primary key, v text); grant all on public.t to authenticated;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1'; select public.md_alert_set(true);
insert into public.md_students (full_name, note, goal) values ('Test One', 'SECRET', 'IT'), ('Test Two', 'SECRET', 'Law'), ('Test Three', 'SECRET', null);
insert into public.md_scores (student_id, kind, score, note) values (1, 'ielts', 6.5, 'SECRET'), (2, 'ielts', 5, null); insert into public.md_apps (student_id, university_id, notes) values (1, 1, 'SECRET'), (2, 2, 'SECRET');
insert into public.md_rating (student_id, category, reply, note) values (1, 'art', 'SECRET', 'SECRET'), (2, 'sport', 'SECRET', null); insert into public.md_tasks (student_id, title) values (1, 'Mine'), (2, 'Other'); insert into public.md_progress (student_id) values (1), (2);
select public.md_meeting_save(null, '{"held_on":"2026-12-20","form":"group","topic":"Plan","notes":"SECRET","status":"held","people":[{"id":1,"mark":"came","note":"SECRET"},{"id":2,"mark":"absent","note":"SECRET"}]}');
insert into public.t values ('c1', public.md_code_make(1)), ('c2', public.md_code_make(2)), ('old', public.md_code_make(3)), ('c3', public.md_code_make(3));
do $$ begin assert (select v from public.t where k = 'c1') ~ '^[2-9A-HJKMNP-Z]{5}-[2-9A-HJKMNP-Z]{5}$', 'code signs'; assert (select count(*) from public.md_access_list() where code_until is not null) = 3; end $$;
-- a new account: nothing before the code, no table, no admin function
set test.uid = '00000000-0000-0000-0000-0000000000c1';
do $$ begin assert public.md_me() is null, 'nothing without a code'; assert public.md_join('AAAAA-BBBBB') = false; assert public.md_join((select v from public.t where k = 'old')) = false, 'an old code is dead'; assert public.md_join(lower(replace((select v from public.t where k = 'c1'), '-', ' '))) , 'any spelling'; end $$;
select public.must_fail('select public.md_code_make(3)'), public.must_fail('select * from public.md_access_list()'), public.must_fail('select public.md_unlink(1)'), public.must_fail('select public.md_me(2)'), public.must_fail('select public.md_my_student()'), public.must_fail('select * from public.md_links'), public.must_fail('select * from public.md_codes'), public.must_fail('select public.md_alert_me()'), public.must_fail('select public.md_task_said(2, true)'), public.must_fail('select public.md_join((select v from public.t where k = ''c2''))');
do $$ declare m jsonb := public.md_me(); tb text; n int; begin
  assert m #>> '{me,full_name}' = 'Test One' and jsonb_array_length(m -> 'tasks') = 1 and jsonb_array_length(m -> 'meetings') = 1 and m #>> '{meetings,0,mark}' = 'came' and jsonb_array_length(m -> 'apps') = 1 and jsonb_array_length(m -> 'rating') = 1 and jsonb_array_length(m -> 'scores') = 1 and jsonb_array_length(m -> 'progress') = 1, m::text;
  assert m::text not like '%SECRET%' and m::text not like '%Two%' and m::text not like '%Other%', 'private or another student: ' || m::text;
  foreach tb in array array['md_students', 'md_scores', 'md_meetings', 'md_attend', 'md_tasks', 'md_news', 'md_progress', 'md_apps', 'md_rating', 'md_report_notes'] loop execute format('select count(*) from public.%I', tb) into n; assert n = 0, tb; end loop;
  assert public.md_task_said(1, true); assert public.md_me() #>> '{tasks,0,said_on}' is not null; end $$;
update public.md_tasks set done_on = '2026-01-01'; select public.must_fail($q$insert into public.md_tasks (student_id, title) values (1, 'xx')$q$);
-- a used code, a guest, a pupil of the school, too many tries
set test.uid = '00000000-0000-0000-0000-0000000000c2'; do $$ begin assert public.md_join((select v from public.t where k = 'c1')) = false, 'a code works once'; for i in 1..9 loop perform public.md_join('X' || i); end loop; end $$; select public.must_fail('select public.md_join((select v from public.t where k = ''c2''))');
set test.uid = '00000000-0000-0000-0000-0000000000c4'; select public.must_fail('select public.md_join((select v from public.t where k = ''c2''))'); set test.uid = '00000000-0000-0000-0000-0000000000b1'; select public.must_fail('select public.md_join((select v from public.t where k = ''c2''))');
set test.uid = '00000000-0000-0000-0000-0000000000c5'; do $$ begin assert public.md_join((select v from public.t where k = 'c2')); assert public.md_me() #>> '{me,full_name}' = 'Test Two'; end $$;
reset role; do $$ begin assert (select role from public.profiles where id::text like '%c1') = 'dastur' and (select role from public.profiles where id::text like '%c5') = 'student', 'a school pupil keeps the role'; assert (select done_on from public.md_tasks where id = 1) is null; assert (select count(*) from public.notifications where kind = 'md_join' and title || body not like '%Test%') = 2; end $$;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
select public.must_fail('select public.md_code_make(1)'); do $$ begin assert public.md_me(2) #>> '{me,full_name}' = 'Test Two'; assert (select seen_on is not null and account = 'Account 1' from public.md_access_list() where student_id = 1); end $$;
update public.md_students set status = 'left' where id = 2; select public.md_unlink(1);
set test.uid = '00000000-0000-0000-0000-0000000000c5'; do $$ begin assert public.md_me() is null, 'left = nothing'; end $$; select public.must_fail('select public.md_task_said(2, true)');
set test.uid = '00000000-0000-0000-0000-0000000000c1'; do $$ begin assert public.md_me() is null, 'disconnected'; end $$; reset role; do $$ begin assert (select role from public.profiles where id::text like '%c1') = 'pending'; end $$;
set role anon; select public.must_fail('select public.md_me()'), public.must_fail($q$select public.md_join('x')$q$); reset role;
\echo ALL GOOD
