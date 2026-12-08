-- 62: Telegram accounts (no e-mail) count as confirmed; e-mail sign-ups still must confirm. Invented people. Rolled back.
begin;
reset role;
-- stand-in for 14 (not in this test database): teacher linking does nothing here
do $$ begin
  if not exists (select 1 from pg_proc where proname = 'auto_link_teacher') then
    execute 'create function public.auto_link_teacher(uuid) returns uuid language sql as $f$ select null::uuid $f$';
  end if;
end $$;
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values ('00000000-0000-0000-0000-0000000059a1', 'adm59@x', now(), '{"full_name":"Admin Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000059a1';
insert into auth.users (id, email, raw_user_meta_data, raw_app_meta_data, created_at) values
  ('00000000-0000-0000-0000-0000000059b1', null, '{"name":"Telegramov Bek"}', '{"provider":"custom:telegram"}', now() - interval '30 days'),
  ('00000000-0000-0000-0000-0000000059b2', 'mail59@x', '{"full_name":"Pochtov Ali"}', '{"provider":"email"}', now() - interval '30 days');

select public.test_ok(public.reg_is_confirmed('00000000-0000-0000-0000-0000000059b1'), 'telegram account counts as confirmed');
select public.test_ok(not public.reg_is_confirmed('00000000-0000-0000-0000-0000000059b2'), 'unconfirmed e-mail account still not confirmed');
select public.test_ok((select full_name = 'Telegramov Bek' from public.profiles where id = '00000000-0000-0000-0000-0000000059b1'), 'telegram name taken from the profile');
select public.test_ok((select count(*) = 1 from public.admin_stale_unconfirmed(14) s where s in ('00000000-0000-0000-0000-0000000059b1', '00000000-0000-0000-0000-0000000059b2')
  and s = '00000000-0000-0000-0000-0000000059b2'), 'clean-up lists the e-mail sign-up only, never the telegram account');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000059a1', true);
select public.test_ok((select confirmed and provider = 'custom:telegram' from public.admin_accounts() where id = '00000000-0000-0000-0000-0000000059b1'), 'admin list: telegram account confirmed, provider shown');
reset role;
rollback;
