-- Security checks for sql/201. Own EMPTY local database, never the live one:
--   createdb kq201 && psql -v ON_ERROR_STOP=1 -d kq201 -f portal/tests/rls/201-milliy-sent.sql   (run from the repository folder)
do $$ begin if to_regclass('public.profiles') is not null then raise exception 'not an empty database'; end if; end $$;
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
do $$ begin create role service_role; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth, public to anon, authenticated, service_role;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text, requested_role text, constraint profiles_role_check check (role <> 'x'));
create table public.teachers (profile_id uuid);
create schema extensions; create extension pgcrypto schema extensions; grant usage on schema extensions to authenticated;
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.touch_updated_at() returns trigger language plpgsql as $$ begin new.updated_at := now(); return new; end $$;
create table public.universities (id bigint primary key, name text, country text, website text, ielts_min numeric, sat_min int);
create table public.notifications (id bigint generated always as identity primary key, user_id uuid, kind text, title text, body text, link text, created_at timestamptz default now());
create table public.telegram_links (profile_id uuid primary key);
create table public.files (id uuid primary key default gen_random_uuid(), visibility text, key text, name text, mime text, size bigint, purpose text, status text, owner_id uuid, created_at timestamptz default now());
\i portal/sql/192-milliy-dastur.sql
\i portal/sql/194-milliy-photos.sql
\i portal/sql/193-milliy-apps.sql
\i portal/sql/196-milliy-rating.sql
\i portal/sql/197-milliy-reports.sql
\i portal/sql/198-milliy-students.sql
\i portal/sql/200-milliy-docs.sql
\i portal/sql/201-milliy-sent.sql
\i portal/sql/201-milliy-sent.sql
create function public.must_fail(q text) returns void language plpgsql as $$ begin begin execute q; exception when others then return; end; raise exception 'should have been refused: %', q; end $$;
grant execute on function public.must_fail(text) to anon, authenticated;
insert into public.profiles (id, full_name, role) values ('00000000-0000-0000-0000-0000000000a1', 'Admin', 'admin'), ('00000000-0000-0000-0000-0000000000b1', 'Teacher', 'teacher'), ('00000000-0000-0000-0000-0000000000c1', 'One', 'dastur'), ('00000000-0000-0000-0000-0000000000c2', 'Two', 'dastur'), ('00000000-0000-0000-0000-0000000000c3', 'Nobody', 'dastur');
insert into public.md_students (full_name) values ('Test One'), ('Test Two'); insert into public.md_links (student_id, profile_id) values (1, '00000000-0000-0000-0000-0000000000c1'), (2, '00000000-0000-0000-0000-0000000000c2');
insert into public.md_alert_people (profile_id) values ('00000000-0000-0000-0000-0000000000a1');
insert into public.files (id, visibility, name, size, purpose, status, owner_id) select ('00000000-0000-0000-0000-00000000f00' || i)::uuid, 'private', case when i < 3 then 'ielts.pdf' else 'x.jpg' end, 400000, case i when 5 then 'general' else 'md-sent' end, case i when 6 then 'pending' else 'ready' end, ('00000000-0000-0000-0000-0000000000c' || case i when 4 then 2 else 1 end)::uuid from generate_series(1, 7) i;
do $$ begin assert public.md_can_send('00000000-0000-0000-0000-0000000000c1'); assert not public.md_can_send('00000000-0000-0000-0000-0000000000c3'); assert not public.md_can_send('00000000-0000-0000-0000-0000000000b1'); end $$;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000c1';
do $$ begin assert public.md_send('00000000-0000-0000-0000-00000000f001', 'exam', ' IELTS 6.5 ', '2026-06-01') = 1; assert public.md_send('00000000-0000-0000-0000-00000000f002', 'exam', 'IELTS 7', null) is not null; assert public.md_send('00000000-0000-0000-0000-00000000f003', 'award', 'Quiz', null) is not null; end $$;
select public.must_fail($q$select public.md_send('00000000-0000-0000-0000-00000000f001', 'exam', 'again')$q$), public.must_fail($q$select public.md_send('00000000-0000-0000-0000-00000000f004', 'exam', 'not mine')$q$), public.must_fail($q$select public.md_send('00000000-0000-0000-0000-00000000f005', 'exam', 'other folder')$q$), public.must_fail($q$select public.md_send('00000000-0000-0000-0000-00000000f006', 'exam', 'not finished')$q$),
  public.must_fail($q$select public.md_send('00000000-0000-0000-0000-00000000f007', 'id', 'passport')$q$), public.must_fail($q$select public.md_send('00000000-0000-0000-0000-00000000f007', 'exam', 'future', '2099-01-01')$q$), public.must_fail($q$select public.md_sent_decide(1, true)$q$), public.must_fail($q$select public.md_sent_mine(2)$q$), public.must_fail($q$select public.md_can_send(null)$q$), public.must_fail($q$select public.md_sent_used(null)$q$), public.must_fail($q$insert into public.md_sent (student_id, kind, title, file_name) values (1, 'exam', 'xx', 'x')$q$);
do $$ begin assert (select count(*) from public.md_sent) = 0, 'a student reads no table'; assert jsonb_array_length(public.md_sent_mine()) = 3; end $$;
set test.uid = '00000000-0000-0000-0000-0000000000c2'; do $$ begin assert public.md_sent_mine() = '[]', 'sees another student'; end $$; select public.must_fail('select public.md_sent_drop(1)');
set test.uid = '00000000-0000-0000-0000-0000000000b1'; do $$ begin assert (select count(*) from public.md_sent) = 0 and public.md_sent_mine() = '[]', 'teacher'; end $$; select public.must_fail('select public.md_sent_decide(1, true)');
set test.uid = '00000000-0000-0000-0000-0000000000a1';
select public.must_fail('select public.md_sent_decide(1, false)'), public.must_fail($q$update public.md_sent set state = 'ok'$q$);
do $$ begin assert (select count(*) from public.md_sent) = 3; assert public.md_sent_decide(1, true, 'exam', 'IELTS 6.5 Academic', '2026-06-01') is null; assert public.md_sent_decide(2, true) is null; assert public.md_sent_decide((select max(id) from public.md_sent), false, p_reply => 'Not clear') = '00000000-0000-0000-0000-00000000f003';
  assert (select array_agg(file_name order by id) from public.md_docs) = array['ielts.pdf', 'ielts (2).pdf'], 'two files with one name'; assert (select title from public.md_docs where file_name = 'ielts.pdf') = 'IELTS 6.5 Academic'; end $$;
select public.must_fail('select public.md_sent_decide(1, false, p_reply => ''late'')');
reset role; do $$ begin assert (select count(*) from public.notifications) = 1 and (select body || title from public.notifications) !~ 'One|IELTS', 'one notice, no name'; assert public.md_sent_used('00000000-0000-0000-0000-00000000f001') and not public.md_sent_used('00000000-0000-0000-0000-00000000f003'); end $$;
set role authenticated; set test.uid = '00000000-0000-0000-0000-0000000000c1';
do $$ declare m jsonb := public.md_sent_mine(); begin assert m #>> '{0,state}' = 'no' and m #>> '{0,reply}' = 'Not clear' and m #>> '{0,file_id}' is null and m #>> '{2,file_id}' is not null, m::text; assert public.md_sent_drop((m #>> '{0,id}')::bigint) is null; end $$;
select public.must_fail('select public.md_sent_drop(1)');
reset role; update public.md_students set status = 'left' where id = 1; do $$ begin assert not public.md_can_send('00000000-0000-0000-0000-0000000000c1'), 'a student who left'; end $$;
set role anon; select public.must_fail('select * from public.md_sent'), public.must_fail('select public.md_sent_mine()'); reset role;
\echo ALL GOOD
