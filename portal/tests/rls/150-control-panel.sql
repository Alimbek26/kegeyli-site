-- 150: control panel (cp_state lights + cp_home rights). Invented data only. Everything is rolled back at the end.
-- All times are measured from one fixed moment: Wednesday 16 Dec 2026, 12:00 Tashkent (07:00 UTC).
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin
  begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label;
end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;

-- stand-ins for what only exists in Supabase (145 needs storage.objects, pg_cron is an extension)
create table if not exists public.sd_snapshots (id bigint generated always as identity primary key, at timestamptz not null default now(), source text not null, ok boolean not null default true, data jsonb not null default '{}', error text);
create table if not exists public.sd_settings (id int primary key default 1, limits jsonb not null default '{}', oracle_key_sha256 text, updated_at timestamptz default now());
create schema if not exists cron;
create table if not exists cron.job (jobid bigint primary key, schedule text, command text, active boolean default true, jobname text);
create table if not exists cron.job_run_details (jobid bigint, runid bigint generated always as identity, status text, start_time timestamptz, end_time timestamptz);
delete from public.sd_snapshots; delete from public.sd_settings; delete from cron.job_run_details; delete from cron.job;
delete from public.pj_sync; delete from public.notifications; delete from public.telegram_links; delete from public.audit_log;

insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000150a01', 'a150@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000150b01', 't150@x', '{"full_name":"Muǵallim Mısal"}'),
  ('00000000-0000-0000-0000-000000150c01', 's150@x', '{"full_name":"Oqıwshı Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000150a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000150b01';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-000000150c01';
delete from public.audit_log;

create function pg_temp.t0() returns timestamptz language sql immutable as $$ select '2026-12-16 07:00+00'::timestamptz $$;
create function pg_temp.l(tile text, at timestamptz default '2026-12-16 07:00+00') returns text language sql as
  $$ select (public.cp_state(at) -> tile ->> 'light') || ' ' || (public.cp_state(at) -> tile ->> 'code') $$;

-- cron times
select public.test_ok(public.cp_cron_due('*/10 2-16 * * *', '2026-12-16 07:04+00') = '2026-12-16 07:00+00', 'cron: every 10 minutes');
select public.test_ok(public.cp_cron_due('*/10 2-16 * * *', '2026-12-16 01:30+00') = '2026-12-15 16:50+00', 'cron: at night the last start was in the evening');
select public.test_ok(public.cp_cron_due('5-55/10 1-16 * * *', '2026-12-16 07:04+00') = '2026-12-16 06:55+00', 'cron: range with a step');
select public.test_ok(public.cp_cron_due('0 13 * * 5', '2026-12-16 07:00+00') = '2026-12-11 13:00+00', 'cron: weekly, last Friday');
select public.test_ok(public.cp_cron_due('20 3 * * 1-6', '2026-12-20 09:00+00') = '2026-12-19 03:20+00', 'cron: not on Sunday');
select public.test_ok(public.cp_cron_due('5 4 * * *', '2026-12-16 04:04+00') = '2026-12-15 04:05+00', 'cron: not due yet today');
select public.test_ok(public.cp_cron_due('0 4 1 * *', '2026-12-16 07:00+00') is null, 'cron: monthly is unknown, not late');

-- nothing collected yet: no light, never red
select public.test_ok(pg_temp.l('site') = 'none nodata' and pg_temp.l('backup') = 'none nodata' and pg_temp.l('storage') = 'none nodata' and pg_temp.l('oracle') = 'none nodata'
  and pg_temp.l('jobs') = 'none nodata' and pg_temp.l('journal') = 'none nodata', 'empty: every tile is grey');

-- everything works
insert into public.sd_settings (id, limits) values (1, '{"gh_repo":1000,"gh_pages":1000,"sb_db":1000,"r2_storage":1000}');
insert into public.sd_snapshots (source, at, data) values
 ('github', pg_temp.t0() - interval '40 minutes', '{"repo_bytes":300,"pages_bytes":200,"watch":{"n":0,"items":[]},"repos":[{"runs":[{"name":"Site watch","result":"success","at":"2026-12-16T06:00:00Z"},{"name":"Build site","result":"success","at":"2026-12-16T05:00:00Z"}]}]}'),
 ('supabase', pg_temp.t0() - interval '40 minutes', '{"db_bytes":400}'),
 ('r2', pg_temp.t0() - interval '40 minutes', '{"bytes":500,"backup":{"at":"2026-12-12T22:20:00Z","bytes":9000000,"n":4}}'),
 ('oracle', pg_temp.t0() - interval '3 minutes', '{"mem_used":3,"mem_total":12,"disks":[{"used":20,"total":45}],"services":[{"name":"caddy","active":true}]}');
insert into cron.job (jobid, jobname, schedule) values (1, 'notify-flush', '*/10 2-16 * * *'), (2, 'library-late', '10 4 * * *'), (3, 'brand-new', '0 10 * * 1-6');
insert into cron.job_run_details (jobid, status, start_time) values (1, 'succeeded', '2026-12-16 06:50+00'), (2, 'succeeded', '2026-12-16 04:10+00');
insert into public.pj_sync (started_at, finished_at, ok) values ('2026-12-15 15:00+00', '2026-12-15 15:04+00', true);
select public.test_ok((select bool_and(v ->> 'light' = 'ok') from jsonb_each(public.cp_state(pg_temp.t0())) e(k, v)) and (select count(*) = 7 from jsonb_each(public.cp_state(pg_temp.t0()))), 'all seven tiles are green');
select public.test_ok((select count(*) = 1 from jsonb_array_elements(public.cp_state(pg_temp.t0()) #> '{jobs,items}') j where j ->> 'code' = 'new' and j ->> 'light' = 'none'), 'jobs: a new job is not called late');

-- storage
update public.sd_snapshots set data = data || '{"db_bytes":700}' where source = 'supabase';
select public.test_ok(pg_temp.l('storage') = 'warn full', 'storage: yellow at 70 %');
update public.sd_snapshots set data = data || '{"db_bytes":900}' where source = 'supabase';
select public.test_ok(pg_temp.l('storage') = 'bad full' and public.cp_state(pg_temp.t0()) #>> '{storage,items,0,k}' = 'sb_db', 'storage: red at 90 %, the fullest comes first');
update public.sd_snapshots set data = data || '{"db_bytes":400}' where source = 'supabase';
select public.test_ok(pg_temp.l('storage', pg_temp.t0() + interval '4 hours') = 'warn stale', 'storage: yellow when the collector stops');

-- website
update public.sd_snapshots set data = jsonb_set(data, '{watch}', '{"n":1,"main":false,"items":["/en/x/"]}') where source = 'github';
select public.test_ok(pg_temp.l('site') = 'warn problems', 'website: a broken link is yellow');
update public.sd_snapshots set data = jsonb_set(data, '{watch}', '{"n":1,"main":true,"items":["/"]}') where source = 'github';
select public.test_ok(pg_temp.l('site') = 'bad problems', 'website: a main page that is down is red');
update public.sd_snapshots set data = jsonb_set(jsonb_set(data, '{watch}', '{"n":0}'), '{repos,0,runs,1,result}', '"failure"') where source = 'github';
select public.test_ok(pg_temp.l('site') = 'bad build', 'website: a failed build is red');
update public.sd_snapshots set data = jsonb_set(jsonb_set(data, '{repos,0,runs,1,result}', '"success"'), '{repos,0,runs,0,at}', '"2026-12-15T10:00:00Z"') where source = 'github';
select public.test_ok(pg_temp.l('site') = 'warn silent', 'website: a silent watchdog is yellow');
update public.sd_snapshots set data = data - 'watch' where source = 'github';
select public.test_ok(pg_temp.l('site') = 'none nodata', 'website: old collector, no light');

-- backup
update public.sd_snapshots set data = jsonb_set(data, '{backup,at}', '"2026-12-06T22:20:00Z"') where source = 'r2';
select public.test_ok(pg_temp.l('backup') = 'warn old', 'backup: one Sunday missed is yellow');
update public.sd_snapshots set data = jsonb_set(data, '{backup,at}', '"2026-11-28T22:20:00Z"') where source = 'r2';
select public.test_ok(pg_temp.l('backup') = 'bad old', 'backup: two Sundays missed is red');
update public.sd_snapshots set data = jsonb_set(data, '{backup}', '{"at":null,"n":0}') where source = 'r2';
select public.test_ok(pg_temp.l('backup') = 'bad missing', 'backup: an empty folder is red');

-- Oracle server
update public.sd_snapshots set data = jsonb_set(data, '{services,0,active}', 'false') where source = 'oracle';
select public.test_ok(pg_temp.l('oracle') = 'bad service' and public.cp_state(pg_temp.t0()) #>> '{oracle,off,0}' = 'caddy', 'oracle: a stopped service is red and named');
update public.sd_snapshots set data = jsonb_set(jsonb_set(data, '{services,0,active}', 'true'), '{disks,0,used}', '35') where source = 'oracle';
select public.test_ok(pg_temp.l('oracle') = 'warn full', 'oracle: a filling disk is yellow');
update public.sd_snapshots set at = pg_temp.t0() - interval '13 minutes' where source = 'oracle';
select public.test_ok(pg_temp.l('oracle') = 'bad silent', 'oracle: silent for 13 minutes is red');

-- jobs
update cron.job_run_details set status = 'failed' where jobid = 2;
select public.test_ok(pg_temp.l('jobs') = 'bad jobs', 'jobs: the last run failed');
insert into cron.job_run_details (jobid, status, start_time) values (2, 'succeeded', '2026-12-16 04:30+00');
select public.test_ok(pg_temp.l('jobs') = 'warn jobs', 'jobs: failed today, works again: yellow');
delete from cron.job_run_details where status = 'failed';
update cron.job_run_details set start_time = '2026-12-16 06:20+00' where jobid = 1;
select public.test_ok(pg_temp.l('jobs') = 'bad jobs' and exists (select 1 from jsonb_array_elements(public.cp_state(pg_temp.t0()) #> '{jobs,items}') j where j ->> 'name' = 'notify-flush' and j ->> 'code' = 'late'), 'jobs: a late job is red');
update cron.job_run_details set start_time = '2026-12-16 06:50+00' where jobid = 1;
update cron.job set active = false where jobid = 1;
select public.test_ok(pg_temp.l('jobs') = 'bad jobs', 'jobs: switched off is red');
update cron.job set active = true where jobid = 1;

-- Telegram
insert into public.notifications (user_id, kind, title, created_at) values ('00000000-0000-0000-0000-000000150b01', 'task', 'Mısal', pg_temp.t0() - interval '40 minutes');
select public.test_ok(pg_temp.l('telegram') = 'ok ok', 'telegram: people without Telegram do not count');
insert into public.telegram_links (profile_id, chat_id) values ('00000000-0000-0000-0000-000000150b01', 150150);
select public.test_ok(pg_temp.l('telegram') = 'warn wait', 'telegram: 40 minutes is yellow');
select public.test_ok(pg_temp.l('telegram', pg_temp.t0() + interval '3 hours') = 'bad wait', 'telegram: over 3 hours is red');
select public.test_ok(pg_temp.l('telegram', '2026-12-16 18:30+00') = 'ok night' and pg_temp.l('telegram', '2026-12-17 02:10+00') = 'ok ok', 'telegram: the night does not count as waiting');

-- journal copy
select public.test_ok(pg_temp.l('journal', '2026-12-16 16:30+00') = 'warn old', 'journal: nothing today by 21:30 is yellow');
select public.test_ok(pg_temp.l('journal', '2026-12-26 07:00+00') = 'bad old', 'journal: more than a week is red');
update public.pj_sync set finished_at = '2026-12-19 15:04+00';
select public.test_ok(pg_temp.l('journal', '2026-12-21 07:00+00') = 'ok ok', 'journal: on Monday noon the copy of Saturday is fine');
insert into public.pj_sync (started_at, ok) values ('2026-12-20 15:00+00', false);
select public.test_ok(pg_temp.l('journal', '2026-12-21 07:00+00') = 'warn failed', 'journal: a newer failed copy is yellow');

-- recent changes: grouped, field names only
insert into public.audit_log (actor_name, table_name, row_id, action, changed, at)
select 'Admin Mısal', 'student_private', k::text, 'update', '{"phone":["SECRET-OLD","SECRET-NEW"]}', '2026-12-16 06:00:10+00' from generate_series(1, 3) k;

-- rights
grant usage on schema public to authenticated, anon;
set local role authenticated;
select set_config('request.jwt.claims', '{"sub":"00000000-0000-0000-0000-000000150a01","role":"authenticated"}', true); select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000150a01', true);
select public.test_ok((select count(*) = 7 from jsonb_each(public.cp_home() -> 'tiles')), 'admin reads the panel');
select public.test_ok(public.cp_home() #>> '{changes,0,n}' = '3' and public.cp_home() #>> '{changes,0,fields,0}' = 'phone', 'changes: one line for three records, with the field');
select public.test_ok(public.cp_home()::text not like '%SECRET%', 'changes: old and new values never leave the database');
select public.test_fails('select public.cp_state()', 'cp_state is closed for everybody');
select set_config('request.jwt.claims', '{"sub":"00000000-0000-0000-0000-000000150b01","role":"authenticated"}', true); select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000150b01', true);
select public.test_fails('select public.cp_home()', 'a teacher cannot read the panel');
select set_config('request.jwt.claims', '{"sub":"00000000-0000-0000-0000-000000150c01","role":"authenticated"}', true); select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000150c01', true);
select public.test_fails('select public.cp_home()', 'a student cannot read the panel');
reset role; set local role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', true); select set_config('request.jwt.claim.sub', '', true);
select public.test_fails('select public.cp_home()', 'a visitor cannot read the panel');
reset role;
rollback;
