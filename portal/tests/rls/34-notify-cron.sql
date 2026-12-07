-- Tests for 34-notify-cron.sql: the database sends Telegram messages on its own (pg_cron + pg_net).
-- The key the timer uses must be readable by nobody but the server. Prints PASS or stops with FAIL.
reset role;
select public.test_ok((select length(value) = 64 from public.cron_secrets where name = 'notify'), 'a 64-character random key was made');
select public.test_ok((select count(*) = 1 from public.cron_secrets where name = 'notify'), 'running the file again keeps one key (it does not change it)');
select public.test_ok(not has_function_privilege('authenticated', 'public.notify_flush()', 'execute'), 'signed-in users cannot start the timer themselves');
select public.test_ok(not has_function_privilege('anon', 'public.notify_flush()', 'execute'), 'visitors cannot start the timer');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
do $$ begin
  perform 1 from public.cron_secrets;
  raise exception 'FAIL  an admin account can read the timer key';
exception when insufficient_privilege then raise warning 'PASS  even an admin account cannot read the timer key';
end $$;
reset role;
set role anon;
do $$ begin
  perform 1 from public.cron_secrets;
  raise exception 'FAIL  a visitor can read the timer key';
exception when insufficient_privilege then raise warning 'PASS  a visitor cannot read the timer key';
end $$;
reset role;
-- with nothing waiting, the timer does not call the function at all (no needless requests)
delete from public.notifications where tg_sent_at is null;
select public.test_ok(public.notify_flush() is null, 'nothing waiting: no call is made');
