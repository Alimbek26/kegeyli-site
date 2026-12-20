-- 153: control panel tools (team, two-factor rule, alerts, jobs, errors, notice log). Invented data only. Rolled back at the end.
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
create table if not exists cron.job_run_details (jobid bigint, runid bigint generated always as identity, status text, start_time timestamptz, end_time timestamptz, return_message text);
alter table cron.job_run_details add column if not exists return_message text;
create or replace function cron.alter_job(job_id bigint, schedule text default null, command text default null, database text default null, username text default null, active boolean default null)
returns void language sql as $$ update cron.job set active = coalesce(alter_job.active, cron.job.active) where jobid = job_id $$;
create table if not exists public.test_ran (n int);
delete from cron.job_run_details; delete from cron.job; delete from public.notifications; delete from public.cp_team; delete from public.cp_alert_state;
delete from public.cp_page_errors; delete from public.cp_job_runs;
update public.cp_settings set mfa_required = false, alerts = '{"site": true, "backup": true, "storage": true, "oracle": true, "jobs": true, "telegram": true, "journal": false}';
insert into cron.job values (1, '*/10 * * * *', 'insert into public.test_ran values (1)', true, 'test-job'),
                            (2, '0 3 * * *', 'select 1/0', true, 'broken-job');
insert into cron.job_run_details (jobid, status, start_time, end_time, return_message) values (2, 'failed', now() - interval '1 hour', now() - interval '1 hour', 'ERROR: division by zero');

insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000153a01', 'a153@x', '{"full_name":"Admin Bir"}'),
  ('00000000-0000-0000-0000-000000153a02', 'b153@x', '{"full_name":"Admin Eki"}'),
  ('00000000-0000-0000-0000-000000153b01', 't153@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id in ('00000000-0000-0000-0000-000000153a01', '00000000-0000-0000-0000-000000153a02');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000153b01';

create function pg_temp.who(uid text, aal text default 'aal1') returns void language plpgsql as $$
begin
  perform set_config('request.jwt.claims', json_build_object('sub', uid, 'role', 'authenticated', 'aal', aal)::text, true);
  perform set_config('request.jwt.claim.sub', uid, true);
end $$;

set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000153a01');
select public.test_ok(public.is_admin(), 'admin without the code: admin while the rule is off');
select public.test_ok(not public.cp_mfa_needed(), 'no code needed while the rule is off');
select public.test_ok(jsonb_array_length(public.cp_me() -> 'tools') = 8, 'no team line = every tool');
select public.test_ok((select count(*) from jsonb_array_elements(public.cp_team_list()) e where e ->> 'email' in ('a153@x', 'b153@x')) = 2 and (public.cp_team_list() -> 0 ->> 'me')::boolean, 'team: both admins listed, me first');
select public.test_fails($$select public.cp_team_set('00000000-0000-0000-0000-000000153a01', '{}')$$, 'team: never your own line');
select public.test_fails($$select public.cp_team_set('00000000-0000-0000-0000-000000153b01', '{}')$$, 'team: only admins get tools');
select public.cp_team_set('00000000-0000-0000-0000-000000153a02', array['storage', 'nonsense']);
select public.test_fails($$select public.cp_mfa_set(true)$$, 'the code rule can be switched on only with the code');

-- the second admin: only "storage"
select pg_temp.who('00000000-0000-0000-0000-000000153a02');
select public.test_ok((public.cp_me() -> 'tools') = '["storage"]'::jsonb, 'team: restricted admin has only storage (unknown tool dropped)');
select public.test_fails($$select public.cp_jobs()$$, 'restricted admin: no jobs');
select public.test_fails($$select public.cp_team_list()$$, 'restricted admin: no team');
select public.test_ok(public.cp_home() -> 'changes' = '[]'::jsonb, 'restricted admin: no recent changes');

-- the teacher
select pg_temp.who('00000000-0000-0000-0000-000000153b01');
select public.test_fails($$select public.cp_me()$$, 'teacher: no control panel');
select public.test_fails($$select public.cp_errors(7)$$, 'teacher: no error list');
select public.test_fails($$select public.cp_job_run('test-job')$$, 'teacher: cannot run a job');
select public.cp_err_report('/portal/x.html?token=abc', 'TypeError: x is undefined', 'https://kegeyliqm.uz/portal/x.js?v=1', 12);
select public.cp_err_report('/portal/x.html', 'TypeError: x is undefined', 'https://kegeyliqm.uz/portal/x.js', 12);
reset role; set local role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', true); select set_config('request.jwt.claim.sub', '', true);
select public.test_fails($$select public.cp_err_report('/x', 'y', null, null)$$, 'visitors cannot send errors');

-- jobs + errors, first admin
reset role; set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000153a01');
select public.test_ok(jsonb_array_length(public.cp_jobs() -> 'jobs') = 2, 'jobs: listed');
select public.test_ok(not (public.cp_jobs()::text like '%insert into%'), 'jobs: the command itself never leaves the database');
select public.test_ok((public.cp_job_run('test-job') ->> 'ok')::boolean, 'run now: works');
select public.test_fails($$select public.cp_job_run('test-job')$$, 'run now: not twice in a minute');
select public.test_ok(not (public.cp_job_run('broken-job') ->> 'ok')::boolean, 'run now: a failing job is reported, not thrown');
select public.cp_job_pause('test-job', false);
reset role; select public.test_ok(not (select active from cron.job where jobname = 'test-job'), 'pause: job paused');
set local role authenticated; select pg_temp.who('00000000-0000-0000-0000-000000153a01');
select public.test_fails($$select public.cp_job_pause('nope', false)$$, 'pause: unknown job');
select public.test_ok((select count(*) from jsonb_array_elements(public.cp_errors(7) -> 'items') e where e ->> 'src' = 'page') = 1
  and (select (e ->> 'n')::int from jsonb_array_elements(public.cp_errors(7) -> 'items') e where e ->> 'src' = 'page') = 2,
  'errors: the same page error twice is one line with 2 (address after ? dropped)');
select public.test_ok(not (public.cp_errors(7)::text like '%token=abc%'), 'errors: query strings are never kept');
select public.test_ok(exists (select 1 from jsonb_array_elements(public.cp_errors(7) -> 'items') e where e ->> 'src' = 'job' and e ->> 'where' = 'broken-job'), 'errors: failed timer job listed');
select public.test_ok(exists (select 1 from jsonb_array_elements(public.cp_errors(7) -> 'items') e where e ->> 'src' = 'run'), 'errors: failed run-now listed');
select public.cp_err_clear(null);
select public.test_ok(not exists (select 1 from jsonb_array_elements(public.cp_errors(7) -> 'items') e where e ->> 'src' = 'page'), 'errors: cleared');

-- notice log
reset role;
insert into public.notifications (user_id, kind, title) values
  ('00000000-0000-0000-0000-000000153b01', 'task_new', 'Bir'),
  ('00000000-0000-0000-0000-000000153a02', 'task_new', 'Eki');
insert into public.notifications (user_id, kind, title, tg_sent_at) values ('00000000-0000-0000-0000-000000153b01', 'task_new', 'Úsh', now());
set local role authenticated; select pg_temp.who('00000000-0000-0000-0000-000000153a01');
select public.test_ok((public.cp_notices(7, null, null) #>> '{sums,notg}')::int = 2, 'notices: people without Telegram counted');
select public.test_ok((public.cp_notices(7, null, null) #>> '{sums,muted}')::int = 1, 'notices: a notice handled at once is "muted"');
select public.test_ok(jsonb_array_length(public.cp_notices(7, null, 'Eki') -> 'rows') = 1, 'notices: search by person');

-- alerts: the broken job's last run failed → jobs light red → one notice (the second admin has only storage → none)
reset role;
delete from public.notifications;
select public.cp_alert_run();
select public.test_ok((select count(*) from public.notifications where kind = 'reg_cp_alert' and user_id = '00000000-0000-0000-0000-000000153a01') = 1
  and not exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-000000153a02'), 'alerts: red jobs light → one notice (only the admin with alerts)');
select public.test_ok(not exists (select 1 from public.notifications where kind = 'reg_cp_alert' and title like '%Sayt%'), 'alerts: grey lights send nothing');
select public.cp_alert_run();
select public.test_ok((select count(*) from public.notifications where kind = 'reg_cp_alert' and user_id = '00000000-0000-0000-0000-000000153a01') = 1, 'alerts: still red → no second notice');
update cron.job set active = true;
insert into cron.job_run_details (jobid, status, start_time) values (1, 'succeeded', now() - interval '1 minute'), (2, 'succeeded', now() - interval '1 minute');
select public.cp_alert_run();
select public.test_ok((select count(*) from public.notifications where kind = 'reg_cp_ok' and user_id = '00000000-0000-0000-0000-000000153a01') = 1, 'alerts: red light gone → "works again"');

-- the code rule
update public.cp_settings set mfa_required = true;
set local role authenticated; select pg_temp.who('00000000-0000-0000-0000-000000153a01');
select public.test_ok(not public.is_admin(), 'rule on: admin without the code is not admin anywhere');
select public.test_ok(public.cp_mfa_needed(), 'rule on: the page is told to ask for the code');
select public.test_fails($$select public.cp_me()$$, 'rule on: no control panel without the code');
select pg_temp.who('00000000-0000-0000-0000-000000153a01', 'aal2');
select public.test_ok(public.is_admin() and not public.cp_mfa_needed(), 'rule on: with the code everything works');
select public.cp_mfa_set(false);
reset role; select public.test_ok(not (select mfa_required from public.cp_settings), 'rule switched off again (with the code)');
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000153b01', 'aal1');
select public.test_ok(not public.cp_mfa_needed(), 'teachers are never asked for a code');
rollback;
