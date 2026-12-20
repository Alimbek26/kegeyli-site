-- 155: "Remind them" for admins without a second step. Invented data only. Rolled back at the end.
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

insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000155a01', 'a155@x', '{"full_name":"Bas Admin"}'),
  ('00000000-0000-0000-0000-000000155a02', 'b155@x', '{"full_name":"Admin Kodsız"}'),
  ('00000000-0000-0000-0000-000000155a03', 'c155@x', '{"full_name":"Admin Telegramlı"}'),
  ('00000000-0000-0000-0000-000000155a04', 'd155@x', '{"full_name":"Admin Sheklengen"}'),
  ('00000000-0000-0000-0000-000000155b01', 't155@x', '{"full_name":"Muǵallim Mısal"}');
-- other tests' admins would be reminded too: make this test see only its own admins
update public.profiles set role = 'teacher' where role = 'admin';
update public.profiles set role = 'admin' where id::text like '00000000-0000-0000-0000-000000155a0%';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000155b01';
insert into public.telegram_links (profile_id, chat_id) values ('00000000-0000-0000-0000-000000155a03', 1550003);
update public.cp_settings set mfa_required = false;
delete from public.cp_team; delete from public.cp_mfa_reminders;
insert into public.cp_team (profile_id, tools) values ('00000000-0000-0000-0000-000000155a04', array['storage']);

create function pg_temp.who(uid text) returns void language plpgsql as $$
begin
  perform set_config('request.jwt.claims', json_build_object('sub', uid, 'role', 'authenticated', 'aal', 'aal1')::text, true);
  perform set_config('request.jwt.claim.sub', uid, true);
end $$;

set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000155b01');
select test_fails($$select public.cp_mfa_remind()$$, 'a teacher cannot send reminders');
select pg_temp.who('00000000-0000-0000-0000-000000155a04');
select test_fails($$select public.cp_mfa_remind()$$, 'an admin without the team tool cannot send reminders');
select test_fails($$select * from public.cp_mfa_reminders$$, 'nobody reads the reminder table directly');

select pg_temp.who('00000000-0000-0000-0000-000000155a01');
select test_ok((public.cp_mfa_remind() ->> 'sent')::int = 2, 'two admins without a second step are reminded (not me, not the one with Telegram)');
reset role;
select test_ok((select count(*) from public.notifications where kind = 'reg_cp_mfa_remind') = 2
  and not exists (select 1 from public.notifications where kind = 'reg_cp_mfa_remind' and user_id in ('00000000-0000-0000-0000-000000155a01', '00000000-0000-0000-0000-000000155a03'))
  and (select bool_and(link = 'profile.html#notify' and body like 'Bas Admin:%') from public.notifications where kind = 'reg_cp_mfa_remind'), 'the notices go to the right people, say who sent them and open the profile page');
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000155a01');
select test_ok(public.cp_mfa_remind() = '{"sent": 0, "waiting": 2}'::jsonb, 'pressing again the same day sends nothing');
select test_ok((select count(*) from jsonb_array_elements(public.cp_team_list()) x where x ->> 'reminded' is not null) = 2, 'the team list shows who was reminded');
reset role;
update public.cp_mfa_reminders set at = now() - interval '21 hours' where profile_id = '00000000-0000-0000-0000-000000155a02';
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000155a01');
select test_ok(public.cp_mfa_remind() = '{"sent": 1, "waiting": 1}'::jsonb, 'after 20 hours one can be reminded again');
reset role;
select test_ok((select n from public.cp_mfa_reminders where profile_id = '00000000-0000-0000-0000-000000155a02') = 2, 'the number of reminders is counted');
insert into public.telegram_links (profile_id, chat_id) values ('00000000-0000-0000-0000-000000155a02', 1550002);
update public.cp_mfa_reminders set at = now() - interval '2 days';
set local role authenticated;
select pg_temp.who('00000000-0000-0000-0000-000000155a01');
select test_ok((public.cp_mfa_remind() ->> 'sent')::int = 1, 'an admin who connected Telegram is not reminded any more');
rollback;
