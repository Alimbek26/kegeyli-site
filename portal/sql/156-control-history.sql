-- 156: Control panel: 30-day history of every light (20 Dec 2026).
-- The alert check (cp_alert_run, pg_cron cp-alerts, every 10 minutes, sql/153) writes each light into cp_alert_state.
-- A trigger on that table counts the light once per run into cp_light_days: one row per light and Tashkent day,
-- with the number of 10-minute checks that were green / amber / red / dark. Rows older than 90 days are deleted.
-- Nothing in sql/150, 153, 154 or 155 is replaced. Safe to run twice. The page reads only cp_history(days).

create table if not exists public.cp_light_days (
  tile text not null,
  day date not null,
  ok int not null default 0,
  warn int not null default 0,
  bad int not null default 0,
  none int not null default 0,
  last_at timestamptz not null default now(),
  primary key (tile, day)
);
alter table public.cp_light_days enable row level security;
revoke all on public.cp_light_days from public, anon, authenticated;

create or replace function public.cp_light_log()
returns trigger language plpgsql security definer set search_path = '' as $$
declare d date := (now() at time zone 'Asia/Tashkent')::date; lt text := coalesce(new.light, 'none');
begin
  if lt not in ('ok', 'warn', 'bad') then lt := 'none'; end if;
  insert into public.cp_light_days as x (tile, day, ok, warn, bad, none, last_at)
  values (new.tile, d, (lt = 'ok')::int, (lt = 'warn')::int, (lt = 'bad')::int, (lt = 'none')::int, now())
  on conflict (tile, day) do update set
    ok = x.ok + excluded.ok, warn = x.warn + excluded.warn, bad = x.bad + excluded.bad, none = x.none + excluded.none,
    last_at = excluded.last_at;
  delete from public.cp_light_days where day < d - 90;
  return null;
end $$;
revoke all on function public.cp_light_log() from public, anon, authenticated;
drop trigger if exists cp_light_log on public.cp_alert_state;
create trigger cp_light_log after insert or update on public.cp_alert_state
  for each row execute function public.cp_light_log();

-- {today, days: {tile: [{d, ok, warn, bad, none}, …] oldest first}, state: {tile: {light, since}}}
create or replace function public.cp_history(p_days int default 30)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare n int := least(greatest(coalesce(p_days, 30), 1), 90); d date := (now() at time zone 'Asia/Tashkent')::date;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'cp: no rights'; end if;
  return jsonb_build_object(
    'today', d,
    'days', coalesce((select jsonb_object_agg(tile, rows) from (
      select tile, jsonb_agg(jsonb_build_object('d', day, 'ok', ok, 'warn', warn, 'bad', bad, 'none', none) order by day) rows
        from public.cp_light_days where day > d - n group by tile) g), '{}'::jsonb),
    'state', coalesce((select jsonb_object_agg(tile, jsonb_build_object('light', light, 'since', since)) from public.cp_alert_state), '{}'::jsonb));
end $$;
revoke all on function public.cp_history(int) from public, anon;
grant execute on function public.cp_history(int) to authenticated;
