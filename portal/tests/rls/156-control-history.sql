-- 156: history of the control panel lights. Invented data only. Rolled back at the end.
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
  ('00000000-0000-0000-0000-000000156a01', 'a156@x', '{"full_name":"Admin Tariyx"}'),
  ('00000000-0000-0000-0000-000000156b01', 't156@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000156a01';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000156b01';
update public.cp_settings set mfa_required = false;
delete from public.cp_alert_state; delete from public.cp_light_days;

-- three checks: the trigger counts each one
insert into public.cp_alert_state (tile, light, since) values ('oracle', 'ok', now()), ('site', 'warn', now());
update public.cp_alert_state set light = 'bad' where tile = 'oracle';
update public.cp_alert_state set light = 'bad' where tile = 'oracle';
insert into public.cp_alert_state (tile, light, since) values ('jobs', 'strange', now());
select test_ok((select ok = 1 and bad = 2 and warn = 0 from public.cp_light_days where tile = 'oracle'), 'every check of a light is counted for its day');
select test_ok((select warn = 1 from public.cp_light_days where tile = 'site') and (select none = 1 from public.cp_light_days where tile = 'jobs'), 'amber is counted, an unknown light counts as dark');
select test_ok((select day from public.cp_light_days where tile = 'oracle') = (now() at time zone 'Asia/Tashkent')::date, 'the day is the Tashkent day');
insert into public.cp_light_days (tile, day, ok) values ('oracle', (now() at time zone 'Asia/Tashkent')::date - 95, 144);
update public.cp_alert_state set light = 'ok' where tile = 'oracle';
select test_ok(not exists (select 1 from public.cp_light_days where day < (now() at time zone 'Asia/Tashkent')::date - 90), 'days older than 90 are deleted');

set local role authenticated;
select set_config('request.jwt.claims', '{"sub":"00000000-0000-0000-0000-000000156b01","role":"authenticated"}', true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000156b01', true);
select test_fails($$select public.cp_history(30)$$, 'a teacher cannot read the history');
select test_fails($$select * from public.cp_light_days$$, 'nobody reads the history table directly');
select set_config('request.jwt.claims', '{"sub":"00000000-0000-0000-0000-000000156a01","role":"authenticated"}', true);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000156a01', true);
select test_ok((public.cp_history(30) -> 'days' -> 'oracle' -> 0 ->> 'bad')::int = 2
  and public.cp_history(30) -> 'state' -> 'site' ->> 'light' = 'warn'
  and public.cp_history(30) ->> 'today' = ((now() at time zone 'Asia/Tashkent')::date)::text, 'an admin reads the days, today and the current lights');
select test_ok(jsonb_typeof(public.cp_history(9999) -> 'days') = 'object', 'a silly number of days is limited, not an error');
rollback;
