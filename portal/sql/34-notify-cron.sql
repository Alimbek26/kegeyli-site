-- =====================================================================
-- Kegeyli portal · 34: Telegram messages go out on their own (Dec 2026). Safe to run again.
--
-- Before: notifications (tasks, reminders, exam and expiry alerts from sql/27 and sql/33) reached Telegram only
-- when somebody opened the portal. On weekends and holidays they could wait for days.
-- Now: every 10 minutes from 07:00 to 21:59 (Tashkent), the database asks the "notify" function to send
-- whatever is waiting. Nothing is sent at night.
--
-- The call is proved with a random key made here and kept in a table nobody but the server can read
-- (no secret to copy by hand). The function (portal/functions/notify) checks it.
-- After running this file: redeploy the "notify" function with the new code.
-- =====================================================================

-- 1. the key: made once, never shown to anyone
create table if not exists public.cron_secrets (
  name text primary key,
  value text not null,
  created_at timestamptz not null default now()
);
alter table public.cron_secrets enable row level security;   -- no policies: no visitor or member can read it
revoke all on public.cron_secrets from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    execute 'grant select on public.cron_secrets to service_role';   -- the notify function reads it with the server key
  end if;
end $$;
insert into public.cron_secrets (name, value)
values ('notify', replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', ''))
on conflict (name) do nothing;

-- 2. one call to the function, only when something is waiting
create or replace function public.notify_flush()
returns bigint language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  if not exists (select 1 from public.notifications where tg_sent_at is null and created_at > now() - interval '2 days') then
    return null;
  end if;
  select value into k from public.cron_secrets where name = 'notify';
  if k is null then return null; end if;
  return net.http_post(
    url := 'https://giktgjvhfsijthmogjna.supabase.co/functions/v1/notify',
    headers := jsonb_build_object('Content-Type', 'application/json', 'X-Notify-Cron', k),
    body := jsonb_build_object('action', 'flush'),
    timeout_milliseconds := 20000);
end $$;
revoke all on function public.notify_flush() from public, anon, authenticated;

-- 3. the timer (pg_cron and pg_net are available on Supabase; elsewhere this part is skipped)
do $$
begin
  begin
    create extension if not exists pg_net;
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_net / pg_cron not available here: timer not scheduled';
  end;
  if exists (select 1 from pg_extension where extname = 'pg_cron') and exists (select 1 from pg_extension where extname = 'pg_net') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'notify-flush';
    perform cron.schedule('notify-flush', '*/10 2-16 * * *', 'select public.notify_flush()');   -- UTC 02–16 = 07:00–21:59 Tashkent
  end if;
end $$;
