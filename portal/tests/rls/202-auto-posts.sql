-- 202: automatic website posts. Invented data only. Rolled back at the end. Needs 153 (runs after rls/153 in run.sh).
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end; raise exception 'FAIL  % (it was allowed)', label; end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;
delete from public.auto_post_log; delete from public.cp_team; update public.cp_settings set mfa_required = false;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000202a01', 'a202@x', '{"full_name":"Admin Bir"}'), ('00000000-0000-0000-0000-000000202a02', 'b202@x', '{"full_name":"Admin Eki"}'),
  ('00000000-0000-0000-0000-000000202b01', 't202@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id in ('00000000-0000-0000-0000-000000202a01', '00000000-0000-0000-0000-000000202a02');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000202b01';
insert into public.cp_team (profile_id, tools) values ('00000000-0000-0000-0000-000000202a02', '{storage}');
create function pg_temp.who(uid text) returns void language plpgsql as $$ begin
  perform set_config('request.jwt.claims', json_build_object('sub', uid, 'role', 'authenticated', 'aal', 'aal1')::text, true); perform set_config('request.jwt.claim.sub', uid, true); end $$;

set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000202a01');
select public.test_ok(public.cp_can('auto'), 'admin: has the tool');
select public.auto_post_set('teacher_bday', 'misal-bir', true);
select public.test_ok(public.auto_post_rules() = '[]'::jsonb, 'already on: nothing is written');
select public.auto_post_set('teacher_bday', 'misal-bir', false); select public.auto_post_set('teacher_bday', 'misal-bir', false); select public.auto_post_set('teacher_bday', null, false);
select public.test_ok(jsonb_array_length(public.auto_post_rules()) = 2, 'off once + the whole kind off: two lines');
select public.auto_post_set('teacher_bday', 'misal-bir', true);
select public.test_ok((select (e ->> 'on')::boolean from jsonb_array_elements(public.auto_post_home() -> 'now') e where e ->> 'w' = 'misal-bir'), 'the newest line decides');
select public.test_ok(public.auto_post_home() -> 'log' -> 0 ->> 'by' = 'Admin Bir', 'the log says who');
select public.test_fails($$select public.auto_post_set('nonsense', '', false)$$, 'unknown kind refused');
select public.test_fails($$select public.auto_post_set('teacher_bday', '<b>x', false)$$, 'strange person refused');
select public.test_fails($$select public.auto_post_set('teacher_bday', '', null)$$, 'no value refused');
select public.test_fails($$select * from public.auto_post_log$$, 'the table itself is closed');
select pg_temp.who('00000000-0000-0000-0000-000000202a02');
select public.test_fails($$select public.auto_post_home()$$, 'admin without the tool: closed');
select public.test_fails($$select public.auto_post_set('teacher_bday', '', true)$$, 'admin without the tool: cannot switch');
select pg_temp.who('00000000-0000-0000-0000-000000202b01');
select public.test_fails($$select public.auto_post_set('teacher_bday', '', true)$$, 'teacher: cannot switch');
reset role; set local role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', true); select set_config('request.jwt.claim.sub', '', true);
select public.test_ok(jsonb_array_length(public.auto_post_rules()) = 3 and public.auto_post_rules()::text not like '%Admin%', 'the build reads the switches, never the names');
select public.test_fails($$select public.auto_post_home()$$, 'visitor: closed');
select public.test_fails($$select public.auto_post_set('teacher_bday', '', true)$$, 'visitor: cannot switch');
rollback;
