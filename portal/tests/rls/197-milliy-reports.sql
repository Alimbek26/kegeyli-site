-- Security checks for sql/197. Own EMPTY local database, never the live one:
--   createdb kq197 && psql -v ON_ERROR_STOP=1 -d kq197 -f portal/tests/rls/197-milliy-reports.sql   (run from the repository folder)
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
\i portal/sql/196-milliy-rating.sql
create table public.notifications (id bigint generated always as identity primary key, user_id uuid, kind text, title text, body text, link text, created_at timestamptz default now());
create table public.telegram_links (profile_id uuid primary key);
\i portal/sql/197-milliy-reports.sql
\i portal/sql/197-milliy-reports.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000a1';
insert into public.md_students (full_name) values ('Test One'), ('Test Two');
insert into public.md_report_notes (period, plans) values ('2026-12', 'x'), ('2026', 'y'), ('2026/2027', 'z');
select public.must_fail($q$insert into public.md_report_notes (period) values ('2026-13')$q$), public.must_fail('select * from public.md_alert_people'), public.must_fail('select public.md_alert_text(current_date)'), public.must_fail('select public.md_alert_run()');
do $$ begin assert public.md_alert_me() ->> 'on' = 'false'; assert public.md_alert_set(true) ->> 'on' = 'true'; perform public.md_alert_set(true); end $$;
insert into public.md_students (full_name, sat_on) values ('Test Three', '2027-01-08');
insert into public.md_meetings (held_on, starts_at, topic, status) values ('2026-12-25', '15:00', 'Plan', 'planned'), ('2026-12-26', null, 'Plan', 'planned');
insert into public.md_tasks (student_id, title, due_on, done_on) values (1, 'Late', '2026-12-20', null), (1, 'Soon', '2026-12-28', null), (1, 'Done', '2026-12-28', '2026-12-20'), (1, 'Far', '2026-12-29', null);
insert into public.md_apps (student_id, university_id, stage, deadline) values (1, 1, 'preparing', '2027-01-08'), (1, 2, 'submitted', '2027-01-08'); insert into public.md_rating (student_id, category, state) values (1, 'art', 'rejected');
reset role;
do $$ declare f text := public.md_alert_text('2026-12-25'); m text := public.md_alert_text('2026-12-28'); begin   -- Friday, Monday
  assert f like '%uchrashuv: 1 (15:00)%' and f like '%Ertaga uchrashuv: 1%' and f like '%Vazifa muddati: 1 (28.12)%' and f like '%Universitet muddati: 1 (08.01)%' and f like '%IELTS/SAT: 1 (08.01)%' and f not like '%o‘tgan%', f;
  assert m like '%o‘tgan vazifa: 1%' and m like '%rad etilgan: 1%' and m like '%uchrashuvsiz%: 3%' and m like '%Vazifa muddati: 2 (28.12)%', m; assert f || m not like '%Test%', 'no names'; assert public.md_alert_text('2027-03-02') is null, 'nothing to say'; end $$;
insert into public.md_tasks (student_id, title, due_on) values (1, 'Today', (now() at time zone 'Asia/Tashkent')::date);
do $$ begin assert public.md_alert_run() = 1; assert public.md_alert_run() = 0, 'once a day'; assert (select kind || link from public.notifications) = 'md_daymilliy.html#home'; end $$;
insert into public.md_alert_people (profile_id) values ('00000000-0000-0000-0000-0000000000b1'); do $$ begin assert public.md_alert_run() = 0, 'only admins'; end $$;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000b1';
do $$ begin assert (select count(*) from public.md_report_notes) = 0, 'teacher sees notes'; end $$; select public.must_fail('select public.md_alert_me()'), public.must_fail('select public.md_alert_set(true)'), public.must_fail($q$insert into public.md_report_notes (period) values ('2025')$q$);
set test.uid = '00000000-0000-0000-0000-0000000000a1'; do $$ begin assert public.md_alert_set(false) ->> 'on' = 'false'; end $$; reset role;
set role anon; select public.must_fail('select public.md_alert_me()'), public.must_fail('select * from public.md_report_notes'); reset role;
\echo ALL GOOD
