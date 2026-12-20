-- 153: Control panel, part 2: tools inside control.html (admins only). Needs 150 (and 145 for snapshots, 20 for notifications). Safe to run twice.
--   * Team: which control panel tools each admin may use (cp_team; no row = every tool). Only the database decides (cp_can).
--   * Two-factor login for admins: switch cp_settings.mfa_required (OFF until an admin with a working code turns it on).
--     While ON, is_admin() is true only for a token signed in with the 6-digit code (aal2), so every admin rule in every file
--     follows it. The portal pages send an admin without the code to mfa.html (config.js getMe). Emergency in the SQL Editor:
--       update public.cp_settings set mfa_required = false;
--   * Telegram alert when a light turns red, and again when it is green again: cp_alert_run() every 10 minutes (pg_cron cp-alerts),
--     notice kinds reg_cp_alert / reg_cp_ok (group "admin" in notify_group, so a person can mute them on the profile page).
--   * Automatic jobs: pause / start again / run now (cp_job_*), each "run now" kept in cp_job_runs.
--   * Errors in one list: portal page errors (cp_page_errors, sent by config.js), failed jobs, failed collectors, failed journal
--     copies, Telegram refusals, failed "run now".
--   * Notice log: what happened to every portal notice on Telegram (columns notifications.tg_status / tg_note, written by the notify function).
--   * Backups: the list, download links and "make one now" come from the Edge Function storage-monitor; it checks rights with
--     cp_can_uid() and writes every download / start into cp_backup_log.
-- 153 REPLACES is_admin() (01) and cp_home() (150): after re-running 01 or 150, run 153 again.
-- Tables have no grants: pages read only cp_* functions.

/* ---------- settings (one row) ---------- */
create table if not exists public.cp_settings (
  id int primary key default 1 check (id = 1),
  mfa_required boolean not null default false,
  alerts jsonb not null default '{"site": true, "backup": true, "storage": true, "oracle": true, "jobs": true, "telegram": true, "journal": false}',
  updated_by uuid,
  updated_at timestamptz not null default now()
);
insert into public.cp_settings (id) values (1) on conflict (id) do nothing;
alter table public.cp_settings enable row level security;
revoke all on public.cp_settings from public, anon, authenticated;

/* ---------- is this token signed in with the code? ---------- */
create or replace function public.cp_aal_ok()
returns boolean language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce((select s.mfa_required from public.cp_settings s where s.id = 1), false) then return true; end if;
  return coalesce((select auth.jwt()) ->> 'aal', '') = 'aal2';
end $$;
revoke all on function public.cp_aal_ok() from public, anon;
grant execute on function public.cp_aal_ok() to authenticated;

-- 01's is_admin() + the two-factor rule. Every admin rule in the portal goes through here.
create or replace function public.is_admin() returns boolean language plpgsql stable
security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'admin') then return false; end if;
  return public.cp_aal_ok();
end $$;
revoke execute on function public.is_admin() from public, anon;
grant execute on function public.is_admin() to authenticated;

-- for every portal page (config.js): must this person show the 6-digit code first?
create or replace function public.cp_mfa_needed()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'admin')
     and coalesce((select s.mfa_required from public.cp_settings s where s.id = 1), false)
     and coalesce((select auth.jwt()) ->> 'aal', '') <> 'aal2'
$$;
revoke all on function public.cp_mfa_needed() from public, anon;
grant execute on function public.cp_mfa_needed() to authenticated;

/* ---------- team: tools per admin ---------- */
create or replace function public.cp_tools()
returns text[] language sql immutable set search_path = '' as $$
  select array['storage', 'jobs', 'backups', 'errors', 'notices', 'changes', 'alerts', 'team']
$$;
revoke all on function public.cp_tools() from public, anon, authenticated;

create table if not exists public.cp_team (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  tools text[] not null default '{}',
  updated_by uuid,
  updated_at timestamptz not null default now()
);
alter table public.cp_team enable row level security;
revoke all on public.cp_team from public, anon, authenticated;

-- one person and one tool (no row in cp_team = every tool); p_aal = that token's aal (null = do not check)
create or replace function public.cp_can_uid(p_uid uuid, p_tool text, p_aal text default null)
returns boolean language sql stable security definer set search_path = '' as $$
  select p_tool = any(public.cp_tools())
     and exists (select 1 from public.profiles where id = p_uid and role = 'admin')
     and (p_aal is null or p_aal = 'aal2' or not coalesce((select s.mfa_required from public.cp_settings s where s.id = 1), false))
     and not exists (select 1 from public.cp_team t where t.profile_id = p_uid and not (p_tool = any(t.tools)))
$$;
revoke all on function public.cp_can_uid(uuid, text, text) from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    execute 'grant execute on function public.cp_can_uid(uuid, text, text) to service_role';   -- storage-monitor (backups)
  end if;
end $$;

create or replace function public.cp_can(p_tool text)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() and public.cp_can_uid((select auth.uid()), p_tool, null)
$$;
revoke all on function public.cp_can(text) from public, anon;
grant execute on function public.cp_can(text) to authenticated;

create or replace function public.cp_need(p_tool text)
returns void language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.cp_can(p_tool) then raise exception 'cp: no rights'; end if;
end $$;
revoke all on function public.cp_need(text) from public, anon, authenticated;

-- what the page needs to know about me
create or replace function public.cp_me()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'cp: no rights'; end if;
  return jsonb_build_object(
    'tools', (select coalesce(jsonb_agg(x), '[]'::jsonb) from unnest(public.cp_tools()) x where public.cp_can(x)),
    'mfa_required', (select s.mfa_required from public.cp_settings s where s.id = 1),
    'aal', coalesce((select auth.jwt()) ->> 'aal', 'aal1'),
    'alerts', (select s.alerts from public.cp_settings s where s.id = 1));
end $$;
revoke all on function public.cp_me() from public, anon;
grant execute on function public.cp_me() to authenticated;

-- the admins, their tools and whether they set up the code (auth.mfa_factors exists only in Supabase)
create or replace function public.cp_team_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare res jsonb; has_mfa boolean := to_regclass('auth.mfa_factors') is not null;
begin
  perform public.cp_need('team');
  execute format($q$
    select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'name', p.full_name, 'email', u.email, 'last_in', u.last_sign_in_at, 'me', p.id = (select auth.uid()),
      'tools', t.tools, 'mfa', %s) order by p.id <> (select auth.uid()), p.full_name), '[]'::jsonb)
      from public.profiles p left join auth.users u on u.id = p.id left join public.cp_team t on t.profile_id = p.id
     where p.role = 'admin'$q$,
    case when has_mfa then 'exists (select 1 from auth.mfa_factors f where f.user_id = p.id and f.status::text = ''verified'')' else 'false' end)
    into res;
  return res;
end $$;
revoke all on function public.cp_team_list() from public, anon;
grant execute on function public.cp_team_list() to authenticated;

-- p_tools null = every tool; never your own line (so nobody locks themselves out)
create or replace function public.cp_team_set(p_id uuid, p_tools text[])
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.cp_need('team');
  if p_id = (select auth.uid()) then raise exception 'cp: not your own tools'; end if;
  if not exists (select 1 from public.profiles where id = p_id and role = 'admin') then raise exception 'cp: not an admin'; end if;
  if p_tools is null then delete from public.cp_team where profile_id = p_id; return; end if;
  insert into public.cp_team (profile_id, tools, updated_by, updated_at)
  values (p_id, (select coalesce(array_agg(distinct x order by x), '{}') from unnest(p_tools) x where x = any(public.cp_tools())), (select auth.uid()), now())
  on conflict (profile_id) do update set tools = excluded.tools, updated_by = excluded.updated_by, updated_at = now();
end $$;
revoke all on function public.cp_team_set(uuid, text[]) from public, anon;
grant execute on function public.cp_team_set(uuid, text[]) to authenticated;

-- an admin lost the phone: remove the code app so they can set it up again (never your own: use your own Security tab)
create or replace function public.cp_team_mfa_reset(p_id uuid)
returns int language plpgsql security definer set search_path = '' as $$
declare n int := 0;
begin
  perform public.cp_need('team');
  if p_id = (select auth.uid()) then raise exception 'cp: not your own code'; end if;
  if not exists (select 1 from public.profiles where id = p_id and role = 'admin') then raise exception 'cp: not an admin'; end if;
  if to_regclass('auth.mfa_factors') is not null then
    execute 'delete from auth.mfa_factors where user_id = $1' using p_id;
    get diagnostics n = row_count;
  end if;
  insert into public.notifications (user_id, kind, title, body, link)
  values (p_id, 'reg_cp_mfa_reset', 'Kod qosımshası óshirildi · Kod ilovasi o‘chirildi',
          'Portalǵa kirgende jańa kodtı qaytadan ornatıń. · Portalga kirganda kodni qaytadan sozlang.', 'mfa.html');
  return n;
end $$;
revoke all on function public.cp_team_mfa_reset(uuid) from public, anon;
grant execute on function public.cp_team_mfa_reset(uuid) to authenticated;

-- the switch: ON only by someone who is signed in with the code right now (so it surely works); OFF needs the code too while ON
create or replace function public.cp_mfa_set(p_on boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  perform public.cp_need('team');
  if coalesce((select auth.jwt()) ->> 'aal', '') <> 'aal2' then raise exception 'cp: sign in with the code first'; end if;
  update public.cp_settings set mfa_required = coalesce(p_on, false), updated_by = (select auth.uid()), updated_at = now() where id = 1;
  return public.cp_team_list();
end $$;
revoke all on function public.cp_mfa_set(boolean) from public, anon;
grant execute on function public.cp_mfa_set(boolean) to authenticated;

/* ---------- Telegram alert when a light turns red ---------- */
create table if not exists public.cp_alert_state (
  tile text primary key,
  light text not null,
  since timestamptz not null default now(),
  told_at timestamptz
);
alter table public.cp_alert_state enable row level security;
revoke all on public.cp_alert_state from public, anon, authenticated;

create or replace function public.cp_tile_name(p_tile text)
returns text language sql immutable set search_path = '' as $$
  select case p_tile
    when 'site' then 'Sayt · Sayt'
    when 'backup' then 'Zaxira nusqa · Zaxira nusxa'
    when 'storage' then 'Saqlaw orınları · Saqlash joylari'
    when 'oracle' then 'Oracle serveri · Oracle serveri'
    when 'jobs' then 'Avtomat jumıslar · Avtomatik ishlar'
    when 'telegram' then 'Telegram xabarları · Telegram xabarlari'
    when 'journal' then 'Jurnal nusqası · Jurnal nusxasi'
    else p_tile end
$$;
revoke all on function public.cp_tile_name(text) from public, anon, authenticated;

-- every 10 minutes: a light that became red → one notice to each admin with the "alerts" tool; red → not red → "works again"
create or replace function public.cp_alert_run(p_now timestamptz default now())
returns int language plpgsql security definer set search_path = '' as $$
declare st jsonb := public.cp_state(p_now); al jsonb; k text; v jsonb; prev record; lt text; sent int := 0; m int;
begin
  select alerts into al from public.cp_settings where id = 1;
  for k, v in select * from jsonb_each(st) loop
    lt := coalesce(v ->> 'light', 'none');
    select * into prev from public.cp_alert_state where tile = k;
    if coalesce((al ->> k)::boolean, false) then
      if lt = 'bad' and (prev is null or prev.light <> 'bad') then
        insert into public.notifications (user_id, kind, title, body, link)
        select p.id, 'reg_cp_alert', '🔴 ' || public.cp_tile_name(k),
               'Basqarıw panelinde qızıl shıra jandı. · Boshqaruv panelida qizil chiroq yondi.' || coalesce(' (' || (v ->> 'code') || ')', ''),
               'control.html#cp-' || k
          from public.profiles p where p.role = 'admin' and public.cp_can_uid(p.id, 'alerts', null);
        get diagnostics m = row_count; sent := sent + m;
        insert into public.cp_alert_state (tile, light, since, told_at) values (k, lt, p_now, p_now)
        on conflict (tile) do update set light = excluded.light, since = excluded.since, told_at = excluded.told_at;
        continue;
      elsif lt in ('ok', 'warn') and prev.light = 'bad' and prev.told_at is not null then
        insert into public.notifications (user_id, kind, title, body, link)
        select p.id, 'reg_cp_ok', '🟢 ' || public.cp_tile_name(k),
               'Qızıl shıra óshti: qaytadan isleydi. · Qizil chiroq o‘chdi: yana ishlayapti.', 'control.html#cp-' || k
          from public.profiles p where p.role = 'admin' and public.cp_can_uid(p.id, 'alerts', null);
      end if;
    end if;
    insert into public.cp_alert_state (tile, light, since, told_at) values (k, lt, p_now, null)
    on conflict (tile) do update set light = excluded.light,
      since = case when public.cp_alert_state.light = excluded.light then public.cp_alert_state.since else excluded.since end,
      told_at = case when excluded.light = 'bad' then public.cp_alert_state.told_at else null end;
  end loop;
  return sent;
end $$;
revoke all on function public.cp_alert_run(timestamptz) from public, anon, authenticated;

create or replace function public.cp_alerts_set(p_tile text, p_on boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  perform public.cp_need('team');
  if p_tile not in ('site', 'backup', 'storage', 'oracle', 'jobs', 'telegram', 'journal') then raise exception 'cp: unknown light'; end if;
  update public.cp_settings set alerts = alerts || jsonb_build_object(p_tile, coalesce(p_on, false)), updated_by = (select auth.uid()), updated_at = now() where id = 1;
  return (select alerts from public.cp_settings where id = 1);
end $$;
revoke all on function public.cp_alerts_set(text, boolean) from public, anon;
grant execute on function public.cp_alerts_set(text, boolean) to authenticated;

/* ---------- notice log: what Telegram did with each notice ---------- */
-- tg_status: sent | muted | blocked (person blocked the bot) | refused (Telegram said no; tg_note = why) | retry (busy, tried again)
alter table public.notifications add column if not exists tg_status text, add column if not exists tg_note text;

-- a notice in a muted group gets tg_sent_at from notifications_tg_mute (sql/63); this runs after it (names run in order)
create or replace function public.notifications_tg_status()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.tg_sent_at is not null and new.tg_status is null then new.tg_status := 'muted'; end if;
  return new;
end $$;
revoke all on function public.notifications_tg_status() from public, anon, authenticated;
drop trigger if exists notifications_tg_status on public.notifications;
create trigger notifications_tg_status before insert on public.notifications
  for each row execute function public.notifications_tg_status();

create or replace function public.cp_notices(p_days int default 7, p_status text default null, p_q text default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare d int := least(greatest(coalesce(p_days, 7), 1), 60); q text := nullif(btrim(coalesce(p_q, '')), ''); res jsonb;
begin
  perform public.cp_need('notices');
  with nt as (
    select n.id, n.created_at as at, n.kind, left(n.title, 120) as title, p.full_name as who, p.role,
           case when n.tg_sent_at is not null then coalesce(n.tg_status, 'sent')
                when n.tg_status = 'retry' then 'retry'
                when l.profile_id is null then 'notg'
                when n.created_at < now() - interval '2 days' then 'expired'
                else 'waiting' end as st,
           left(n.tg_note, 200) as note, n.read_at is not null as seen
      from public.notifications n
      join public.profiles p on p.id = n.user_id
      left join public.telegram_links l on l.profile_id = n.user_id
     where n.created_at > now() - make_interval(days => d))
  select jsonb_build_object('days', d,
    'sums', (select coalesce(jsonb_object_agg(s.st, s.c), '{}'::jsonb) from (select st, count(*) c from nt group by st) s),
    'rows', (select coalesce(jsonb_agg(to_jsonb(x) order by x.at desc), '[]'::jsonb) from (
               select * from nt
                where (p_status is null or st = p_status)
                  and (q is null or who ilike '%' || q || '%' or kind ilike '%' || q || '%' or title ilike '%' || q || '%')
                order by at desc limit 200) x),
    'people', (select count(*) from public.telegram_links))
    into res;
  return res;
end $$;
revoke all on function public.cp_notices(int, text, text) from public, anon;
grant execute on function public.cp_notices(int, text, text) to authenticated;

/* ---------- automatic jobs: pause, start again, run now ---------- */
create table if not exists public.cp_job_runs (
  id bigint generated always as identity primary key,
  jobname text not null,
  by_id uuid,
  by_name text,
  at timestamptz not null default now(),
  ms int,
  ok boolean,
  error text
);
create index if not exists cp_job_runs_at on public.cp_job_runs (at desc);
alter table public.cp_job_runs enable row level security;
revoke all on public.cp_job_runs from public, anon, authenticated;

-- the list (never the command itself: some carry addresses and keys)
create or replace function public.cp_jobs()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare res jsonb;
begin
  perform public.cp_need('jobs');
  if to_regclass('cron.job') is null then return jsonb_build_object('jobs', '[]'::jsonb, 'runs', '[]'::jsonb); end if;
  execute $q$
    select coalesce(jsonb_agg(jsonb_build_object(
      'name', j.jobname, 'schedule', j.schedule, 'active', j.active,
      'last', (select jsonb_agg(jsonb_build_object('at', d.start_time, 'end', d.end_time, 'status', d.status, 'msg', left(d.return_message, 200)) order by d.start_time desc)
                 from (select * from cron.job_run_details d where d.jobid = j.jobid and d.start_time is not null order by d.start_time desc limit 5) d),
      'fails7', (select count(*) from cron.job_run_details f where f.jobid = j.jobid and f.status = 'failed' and f.start_time > now() - interval '7 days'),
      'runs7', (select count(*) from cron.job_run_details f where f.jobid = j.jobid and f.start_time > now() - interval '7 days'))
      order by j.jobname), '[]'::jsonb)
      from cron.job j where j.jobname is not null$q$ into res;
  return jsonb_build_object('jobs', res, 'runs', (select coalesce(jsonb_agg(to_jsonb(r) order by r.at desc), '[]'::jsonb)
    from (select jobname, by_name, at, ms, ok, error from public.cp_job_runs order by at desc limit 20) r));
end $$;
revoke all on function public.cp_jobs() from public, anon;
grant execute on function public.cp_jobs() to authenticated;

create or replace function public.cp_job_pause(p_name text, p_active boolean)
returns void language plpgsql security definer set search_path = '' as $$
declare v_id bigint;
begin
  perform public.cp_need('jobs');
  execute 'select jobid from cron.job where jobname = $1' into v_id using p_name;
  if v_id is null then raise exception 'cp: no such job'; end if;
  if p_name = 'cp-alerts' and not coalesce(p_active, true) then raise exception 'cp: the alert job cannot be paused here'; end if;
  perform cron.alter_job(job_id := v_id, active := coalesce(p_active, true));
  insert into public.cp_job_runs (jobname, by_id, by_name, ok, error)
  values (p_name, (select auth.uid()), (select full_name from public.profiles where id = (select auth.uid())), true,
          case when p_active then 'started again' else 'paused' end);
end $$;
revoke all on function public.cp_job_pause(text, boolean) from public, anon;
grant execute on function public.cp_job_pause(text, boolean) to authenticated;

-- runs the job's own command once, now, as the job's owner would; at most once a minute per job
create or replace function public.cp_job_run(p_name text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_cmd text; t0 timestamptz := clock_timestamp(); v_err text; v_ms int; v_id bigint;
begin
  perform public.cp_need('jobs');
  execute 'select command from cron.job where jobname = $1' into v_cmd using p_name;
  if v_cmd is null then raise exception 'cp: no such job'; end if;
  if exists (select 1 from public.cp_job_runs where jobname = p_name and error is distinct from 'paused' and error is distinct from 'started again'
             and at > now() - interval '1 minute') then raise exception 'cp: wait a minute'; end if;
  begin
    execute v_cmd;
  exception when others then v_err := left(sqlerrm, 300);
  end;
  v_ms := round(extract(epoch from clock_timestamp() - t0) * 1000);
  insert into public.cp_job_runs (jobname, by_id, by_name, ms, ok, error)
  values (p_name, (select auth.uid()), (select full_name from public.profiles where id = (select auth.uid())), v_ms, v_err is null, v_err)
  returning id into v_id;
  return jsonb_build_object('ok', v_err is null, 'error', v_err, 'ms', v_ms);
end $$;
revoke all on function public.cp_job_run(text) from public, anon;
grant execute on function public.cp_job_run(text) to authenticated;

/* ---------- errors from portal pages (config.js sends them) ---------- */
create table if not exists public.cp_page_errors (
  key text primary key,          -- md5 of page + message + place: the same error is one line with a count
  page text not null,
  msg text not null,
  src text,
  line int,
  role text,
  n int not null default 1,
  first_at timestamptz not null default now(),
  last_at timestamptz not null default now()
);
create index if not exists cp_page_errors_last on public.cp_page_errors (last_at desc);
alter table public.cp_page_errors enable row level security;
revoke all on public.cp_page_errors from public, anon, authenticated;

-- signed-in people only; at most 300 different errors a day; lines older than 60 days go away by themselves
create or replace function public.cp_err_report(p_page text, p_msg text, p_src text default null, p_line int default null)
returns void language plpgsql security definer set search_path = '' as $$
declare v_page text := left(regexp_replace(coalesce(p_page, ''), '[?#].*$', ''), 120);
        v_msg text := left(btrim(coalesce(p_msg, '')), 300);
        v_src text := left(regexp_replace(coalesce(p_src, ''), '[?#].*$', ''), 160);
        v_key text;
begin
  if (select auth.uid()) is null or v_msg = '' then return; end if;
  v_key := md5(v_page || '|' || v_msg || '|' || v_src || '|' || coalesce(p_line, 0));
  update public.cp_page_errors set n = n + 1, last_at = now() where key = v_key;
  if found then return; end if;
  if (select count(*) from public.cp_page_errors where first_at > now() - interval '1 day') >= 300 then return; end if;
  delete from public.cp_page_errors where last_at < now() - interval '60 days';
  insert into public.cp_page_errors (key, page, msg, src, line, role)
  values (v_key, v_page, v_msg, nullif(v_src, ''), p_line, (select role from public.profiles where id = (select auth.uid())))
  on conflict (key) do update set n = public.cp_page_errors.n + 1, last_at = now();
end $$;
revoke all on function public.cp_err_report(text, text, text, int) from public, anon;
grant execute on function public.cp_err_report(text, text, text, int) to authenticated;

-- one list from every place that can fail (newest first)
create or replace function public.cp_errors(p_days int default 7)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare d int := least(greatest(coalesce(p_days, 7), 1), 60); since timestamptz := now() - make_interval(days => least(greatest(coalesce(p_days, 7), 1), 60));
        res jsonb := '[]'::jsonb; x jsonb;
begin
  perform public.cp_need('errors');
  -- 1. portal pages
  select coalesce(jsonb_agg(jsonb_build_object('src', 'page', 'key', e.key, 'at', e.last_at, 'first', e.first_at, 'n', e.n, 'where', e.page,
           'what', e.msg, 'more', concat_ws(':', e.src, e.line), 'role', e.role)), '[]'::jsonb)
    into x from public.cp_page_errors e where e.last_at > since;
  res := res || x;
  -- 2. automatic jobs that failed
  if to_regclass('cron.job_run_details') is not null then
    execute $q$select coalesce(jsonb_agg(jsonb_build_object('src', 'job', 'at', g.at, 'n', g.n, 'where', g.jobname, 'what', g.msg)), '[]'::jsonb)
      from (select j.jobname, max(d.start_time) as at, count(*) as n, left((array_agg(d.return_message order by d.start_time desc))[1], 300) as msg
              from cron.job_run_details d join cron.job j on j.jobid = d.jobid
             where d.status = 'failed' and d.start_time > $1 group by j.jobname) g$q$ into x using since;
    res := res || x;
  end if;
  -- 3. collectors of the storage numbers
  if to_regclass('public.sd_snapshots') is not null then
    select coalesce(jsonb_agg(jsonb_build_object('src', 'collect', 'at', g.at, 'n', g.n, 'where', g.source, 'what', g.err)), '[]'::jsonb) into x
      from (select s.source, max(s.at) as at, count(*) as n, left((array_agg(s.error order by s.at desc))[1], 300) as err
              from public.sd_snapshots s where not s.ok and s.at > since group by s.source) g;
    res := res || x;
  end if;
  -- 4. copies of the PIIMA journal that failed
  if to_regclass('public.pj_sync') is not null then
    select coalesce(jsonb_agg(jsonb_build_object('src', 'journal', 'at', s.started_at, 'n', 1, 'where', 'PIIMA', 'what', left(coalesce(s.note, ''), 300))), '[]'::jsonb) into x
      from (select * from public.pj_sync where ok is false and started_at > since order by started_at desc limit 20) s;
    res := res || x;
  end if;
  -- 5. Telegram refused a notice (always for the same reason: worth a look)
  select coalesce(jsonb_agg(jsonb_build_object('src', 'telegram', 'at', g.at, 'n', g.n, 'where', g.kind, 'what', g.note)), '[]'::jsonb) into x
    from (select n.kind, max(n.created_at) as at, count(*) as n, left(max(n.tg_note), 200) as note
            from public.notifications n where n.tg_status = 'refused' and n.created_at > since group by n.kind) g;
  res := res || x;
  -- 6. "run now" from this page that failed
  select coalesce(jsonb_agg(jsonb_build_object('src', 'run', 'at', r.at, 'n', 1, 'where', r.jobname, 'what', r.error, 'more', r.by_name)), '[]'::jsonb) into x
    from public.cp_job_runs r where r.ok is false and r.at > since;
  res := res || x;
  return jsonb_build_object('days', d, 'items', (select coalesce(jsonb_agg(e order by (e ->> 'at')::timestamptz desc), '[]'::jsonb) from jsonb_array_elements(res) e));
end $$;
revoke all on function public.cp_errors(int) from public, anon;
grant execute on function public.cp_errors(int) to authenticated;

-- "Fixed": the page error goes away (it comes back by itself if it happens again)
create or replace function public.cp_err_clear(p_key text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.cp_need('errors');
  if p_key is null then delete from public.cp_page_errors where true; else delete from public.cp_page_errors where key = p_key; end if;
end $$;
revoke all on function public.cp_err_clear(text) from public, anon;
grant execute on function public.cp_err_clear(text) to authenticated;

/* ---------- backups: what was downloaded or started (written by storage-monitor) ---------- */
create table if not exists public.cp_backup_log (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  by_id uuid,
  by_name text,
  action text not null check (action in ('download', 'start')),
  file text
);
alter table public.cp_backup_log enable row level security;
revoke all on public.cp_backup_log from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    execute 'grant insert on public.cp_backup_log to service_role';
  end if;
end $$;

create or replace function public.cp_backup_log_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.cp_need('backups');
  return (select coalesce(jsonb_agg(to_jsonb(b) order by b.at desc), '[]'::jsonb)
            from (select at, by_name, action, file from public.cp_backup_log order by at desc limit 20) b);
end $$;
revoke all on function public.cp_backup_log_list() from public, anon;
grant execute on function public.cp_backup_log_list() to authenticated;

/* ---------- 150's cp_home(), now with "me" and without recent changes for admins who may not see them ---------- */
create or replace function public.cp_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare ch jsonb := '[]'::jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'cp: no rights'; end if;
  if public.cp_can('changes') then
    -- the same person changing the same list within one minute is one line
    select coalesce(jsonb_agg(to_jsonb(g) order by g.at desc), '[]'::jsonb) into ch from (
      select max(a.at) as at, a.actor_name as who, a.table_name as tbl, a.action as act, count(distinct a.id) as n,
             (array_agg(distinct k.f order by k.f) filter (where k.f is not null))[1:6] as fields
        from (select id, at, actor_name, table_name, action, changed from public.audit_log order by id desc limit 500) a
        left join lateral jsonb_object_keys(case when a.action = 'update' and jsonb_typeof(a.changed) = 'object' then a.changed else '{}'::jsonb end) k(f) on true
       group by a.actor_name, a.table_name, a.action, date_trunc('minute', a.at)
       order by max(a.at) desc limit 25) g;
  end if;
  return jsonb_build_object('now', now(), 'tiles', public.cp_state(now()), 'changes', ch, 'me', public.cp_me());
end $$;
revoke all on function public.cp_home() from public, anon;
grant execute on function public.cp_home() to authenticated;

/* ---------- the alert timer: every 10 minutes ---------- */
do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'cp-alerts';
    perform cron.schedule('cp-alerts', '*/10 * * * *', 'select public.cp_alert_run()');
  end if;
end $$;
