-- 154: two-factor login with a Telegram code. Invented data only. Rolled back at the end.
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
create table if not exists public.sd_snapshots (id bigint generated always as identity primary key, at timestamptz not null default now(), source text not null, ok boolean not null default true, data jsonb not null default '{}', error text);
create table if not exists public.sd_settings (id int primary key default 1, limits jsonb not null default '{}', oracle_key_sha256 text, updated_at timestamptz default now());

insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000154a01', 'a154@x', '{"full_name":"Admin Telegram"}'),
  ('00000000-0000-0000-0000-000000154a02', 'b154@x', '{"full_name":"Admin Telegramsız"}'),
  ('00000000-0000-0000-0000-000000154b01', 't154@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id in ('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-000000154a02');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000154b01';
insert into public.telegram_links (profile_id, chat_id) values ('00000000-0000-0000-0000-000000154a01', 1540001), ('00000000-0000-0000-0000-000000154b01', 1540002);
insert into auth.sessions (id, user_id) values
  ('00000000-0000-0000-0000-0000001545e1', '00000000-0000-0000-0000-000000154a01'),
  ('00000000-0000-0000-0000-0000001545e2', '00000000-0000-0000-0000-000000154a01'),
  ('00000000-0000-0000-0000-0000001545e3', '00000000-0000-0000-0000-000000154a02'),
  ('00000000-0000-0000-0000-0000001545e4', '00000000-0000-0000-0000-000000154b01');
update public.cp_settings set mfa_required = true;
delete from public.cp_team; delete from public.cp_tg_codes; delete from public.cp_tg_sessions;

create function pg_temp.who(uid text, sid text, aal text default 'aal1') returns void language plpgsql as $$
begin
  perform set_config('request.jwt.claims', json_build_object('sub', uid, 'role', 'authenticated', 'aal', aal, 'session_id', sid)::text, true);
  perform set_config('request.jwt.claim.sub', uid, true);
end $$;
create function pg_temp.code() returns text language sql as $$
  select substring(title from '(\d{6})$') from public.notifications where kind = 'mfa_code' order by id desc limit 1 $$;

set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e1');
select public.test_ok(public.cp_mfa_needed() and not public.is_admin(), 'rule on, password only: not admin, the page asks for a code');
select public.test_ok((public.cp_tg_state() ->> 'linked')::boolean and not (public.cp_tg_state() ->> 'done')::boolean, 'Telegram connected, not checked yet');
select public.test_ok(public.cp_tg_send() = 300, 'a code is sent (valid 5 minutes)');
select public.test_fails($$select public.cp_tg_send()$$, 'not a second code within a minute');
reset role;
select public.test_ok((select count(*) from public.notifications where kind = 'mfa_code' and user_id = '00000000-0000-0000-0000-000000154a01') = 1
  and pg_temp.code() ~ '^\d{6}$', 'the code goes out as one Telegram notice');
select public.test_ok(not exists (select 1 from public.cp_tg_codes where code_sha = pg_temp.code()), 'only a hash of the code is kept');
select public.test_ok((select tg_sent_at is null from public.notifications where kind = 'mfa_code' order by id desc limit 1), 'the code notice is never muted');
create temp table c154 as select pg_temp.code() as c;
grant select on c154 to authenticated;
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e1');
select public.test_ok(not public.cp_tg_verify('000000') or (select c from c154) = '000000', 'a wrong code is refused');
-- the right code from ANOTHER session of the same person does not count
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e2');
select public.test_ok(not public.cp_tg_verify((select c from c154)), 'the code works only in the sign-in that asked for it');
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e1');
select public.test_ok(public.cp_tg_verify((select c from c154)), 'the right code is accepted');
select public.test_ok(public.is_admin() and not public.cp_mfa_needed() and (public.cp_me() ->> 'aal') = 'aal2', 'after the code: admin again everywhere');
select public.test_ok(not public.cp_tg_verify((select c from c154)), 'a used code cannot be used again');
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e2');
select public.test_ok(not public.is_admin(), 'another sign-in of the same person still needs its own code');
reset role;
select public.test_ok(not exists (select 1 from public.notifications where kind = 'mfa_code' and user_id = '00000000-0000-0000-0000-000000154a01'), 'the code notice is removed from the bell after use');
select public.test_ok(public.cp_tg_ok('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e1'), 'storage-monitor can check the session');
delete from auth.sessions where id = '00000000-0000-0000-0000-0000001545e1';
select public.test_ok(not public.cp_tg_ok('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e1'), 'signed out: the check is gone');

-- five wrong tries end a code
delete from public.cp_tg_codes;
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e2');
select public.cp_tg_send();
reset role; drop table c154; create temp table c154 as select pg_temp.code() as c; grant select on c154 to authenticated;
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e2');
select public.cp_tg_verify('x1'), public.cp_tg_verify('x2'), public.cp_tg_verify('x3'), public.cp_tg_verify('x4'), public.cp_tg_verify('x5');
select public.test_ok(not public.cp_tg_verify((select c from c154)), 'after 5 wrong tries the code no longer works');

-- no Telegram / not an admin
select pg_temp.who('00000000-0000-0000-0000-000000154a02', '00000000-0000-0000-0000-0000001545e3');
select public.test_fails($$select public.cp_tg_send()$$, 'an admin without Telegram gets no code');
select pg_temp.who('00000000-0000-0000-0000-000000154b01', '00000000-0000-0000-0000-0000001545e4');
select public.test_fails($$select public.cp_tg_send()$$, 'teachers cannot ask for codes');

-- the switch can be turned off by someone checked by Telegram
reset role; delete from public.cp_tg_codes; insert into public.cp_tg_sessions values ('00000000-0000-0000-0000-0000001545e2', '00000000-0000-0000-0000-000000154a01');
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000154a01', '00000000-0000-0000-0000-0000001545e2');
select public.test_ok((select bool_or((e ->> 'tg')::boolean) from jsonb_array_elements(public.cp_team_list()) e where e ->> 'email' = 'a154@x'), 'team list shows who has Telegram');
select public.cp_mfa_set(false);
reset role;
select public.test_ok(not (select mfa_required from public.cp_settings), 'a Telegram-checked admin can change the rule');
rollback;
