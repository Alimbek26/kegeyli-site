-- 145: Storage dashboard (portal storage.html, admins only).
-- Snapshots of how full each free service is: GitHub, Supabase, Cloudflare R2 and the Oracle server.
--   * Edge Function `storage-monitor` collects GitHub + Supabase + R2 every hour (pg_cron `storage-collect`,
--     header X-Storage-Cron = cron_secrets 'storage') and when an admin presses "Refresh now".
--   * The Oracle server pushes its own numbers every 5 minutes with `sd_oracle_push(key, data)`
--     (script _src/tools/oracle-agent/kq_agent.py). Only the sha256 of its key is kept (sd_settings.oracle_key_sha256).
-- Tables have no grants: pages read only `sd_home()`. Safe to run twice.

create table if not exists public.sd_snapshots (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  source text not null check (source in ('github', 'supabase', 'r2', 'oracle')),
  ok boolean not null default true,
  data jsonb not null default '{}'::jsonb,
  error text
);
create index if not exists sd_snapshots_src_at on public.sd_snapshots (source, at desc);
alter table public.sd_snapshots enable row level security;
revoke all on public.sd_snapshots from public, anon, authenticated;

-- one row: free limits (bytes / counts) the gauges are measured against; checked 19 Dec 2026, change with sd_limits_set()
create table if not exists public.sd_settings (
  id int primary key default 1 check (id = 1),
  limits jsonb not null default '{}'::jsonb,
  oracle_key_sha256 text,
  updated_at timestamptz not null default now()
);
alter table public.sd_settings enable row level security;
revoke all on public.sd_settings from public, anon, authenticated;
insert into public.sd_settings (id, limits) values (1, jsonb_build_object(
  'gh_repo',      1073741824,      -- GitHub: recommended repository size 1 GB
  'gh_pages',     1073741824,      -- GitHub Pages: published site at most 1 GB
  'sb_db',        524288000,       -- Supabase Free: 500 MB database
  'sb_storage',   1073741824,      -- Supabase Free: 1 GB file storage
  'sb_mau',       50000,           -- Supabase Free: 50,000 monthly active users
  'r2_storage',   10737418240,     -- Cloudflare R2 free: 10 GB-month
  'r2_class_a',   1000000,         -- R2 free: 1 million Class A operations a month
  'r2_class_b',   10000000         -- R2 free: 10 million Class B operations a month
)) on conflict (id) do nothing;

do $$ begin
  if to_regclass('public.cron_secrets') is not null then
    execute 'grant select on public.sd_snapshots, public.sd_settings to service_role';
    execute 'grant insert, delete on public.sd_snapshots to service_role';
    -- random secret for the hourly timer; value only in the database, never in git
    insert into public.cron_secrets (name, value)
      select 'storage', encode(extensions.gen_random_bytes(24), 'hex')
      where not exists (select 1 from public.cron_secrets where name = 'storage');
  end if;
end $$;

/* ---------- Supabase numbers, read by the function with the server key ---------- */
create or replace function public.sd_db_stats()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'db_bytes', pg_database_size(current_database()),
    'storage_bytes', (select coalesce(sum((metadata->>'size')::bigint), 0) from storage.objects),
    'storage_files', (select count(*) from storage.objects),
    'users', (select count(*) from auth.users),
    'mau', (select count(*) from auth.users where last_sign_in_at > now() - interval '30 days'),
    'tables', (select coalesce(jsonb_agg(t order by t.bytes desc), '[]'::jsonb) from (
        select n.nspname || '.' || c.relname as name, pg_total_relation_size(c.oid) as bytes, c.reltuples::bigint as rows
        from pg_class c join pg_namespace n on n.oid = c.relnamespace
        where c.relkind = 'r' and n.nspname not in ('pg_catalog', 'information_schema', 'pg_toast')
        order by pg_total_relation_size(c.oid) desc limit 10) t),
    'schemas', (select coalesce(jsonb_object_agg(s.nspname, s.bytes), '{}'::jsonb) from (
        select n.nspname, sum(pg_total_relation_size(c.oid))::bigint as bytes
        from pg_class c join pg_namespace n on n.oid = c.relnamespace
        where c.relkind in ('r', 'm') and n.nspname not in ('pg_catalog', 'information_schema', 'pg_toast')
        group by n.nspname) s)
  );
$$;
revoke all on function public.sd_db_stats() from public, anon, authenticated;
grant execute on function public.sd_db_stats() to service_role;

/* ---------- saving (function only) + keeping the table small ---------- */
create or replace function public.sd_save(p_source text, p_ok boolean, p_data jsonb, p_error text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare v bigint;
begin
  insert into public.sd_snapshots (source, ok, data, error) values (p_source, coalesce(p_ok, false), coalesce(p_data, '{}'::jsonb), left(p_error, 500))
    returning id into v;
  perform public.sd_prune();
  return v;
end $$;
revoke all on function public.sd_save(text, boolean, jsonb, text) from public, anon, authenticated;
grant execute on function public.sd_save(text, boolean, jsonb, text) to service_role;

-- Oracle every 5 min: after 3 days keep one row per hour; everything: kept 400 days
create or replace function public.sd_prune()
returns void language sql security definer set search_path = '' as $$
  delete from public.sd_snapshots s where s.at < now() - interval '400 days';
  delete from public.sd_snapshots s where s.source = 'oracle' and s.at < now() - interval '3 days'
    and exists (select 1 from public.sd_snapshots o where o.source = 'oracle' and date_trunc('hour', o.at) = date_trunc('hour', s.at) and o.id < s.id);
$$;
revoke all on function public.sd_prune() from public, anon, authenticated;

/* ---------- the Oracle server ---------- */
-- the server's key: made in the page (admin), shown once, only its sha256 is kept
create or replace function public.sd_oracle_new_key()
returns text language plpgsql security definer set search_path = '' as $$
declare k text := 'kqo_' || encode(extensions.gen_random_bytes(24), 'hex');
begin
  if not public.is_admin() then raise exception 'sd: no rights'; end if;
  update public.sd_settings set oracle_key_sha256 = encode(extensions.digest(convert_to(k, 'UTF8'), 'sha256'), 'hex'), updated_at = now() where id = 1;
  return k;
end $$;
revoke all on function public.sd_oracle_new_key() from public, anon;
grant execute on function public.sd_oracle_new_key() to authenticated;

-- called by the agent with the public key; at most one row a minute; only known fields are kept
create or replace function public.sd_oracle_push(p_key text, p_data jsonb)
returns text language plpgsql security definer set search_path = '' as $$
declare d jsonb;
begin
  if p_key is null or not exists (select 1 from public.sd_settings where id = 1 and oracle_key_sha256 is not null
       and oracle_key_sha256 = encode(extensions.digest(convert_to(p_key, 'UTF8'), 'sha256'), 'hex')) then
    raise exception 'sd: bad key';
  end if;
  if exists (select 1 from public.sd_snapshots where source = 'oracle' and at > now() - interval '50 seconds') then
    return 'skip';
  end if;
  if octet_length(p_data::text) > 20000 then raise exception 'sd: too big'; end if;
  select jsonb_object_agg(k, v) into d from jsonb_each(coalesce(p_data, '{}'::jsonb)) as e(k, v)
    where k in ('host', 'os', 'uptime_s', 'load', 'cpus', 'cpu_pct', 'mem_total', 'mem_used', 'swap_total', 'swap_used',
                'disks', 'services', 'net_rx', 'net_tx', 'top', 'agent');
  perform public.sd_save('oracle', true, coalesce(d, '{}'::jsonb), null);
  return 'ok';
end $$;
revoke all on function public.sd_oracle_push(text, jsonb) from public;
grant execute on function public.sd_oracle_push(text, jsonb) to anon, authenticated;

/* ---------- what the page reads (admins) ---------- */
-- latest snapshot of each service + its history: hourly points up to 7 days, daily points beyond
create or replace function public.sd_home(p_days int default 30)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare n int := least(greatest(coalesce(p_days, 30), 1), 400);
begin
  if not public.is_admin() then raise exception 'sd: no rights'; end if;
  return jsonb_build_object(
    'now', now(),
    'limits', (select limits from public.sd_settings where id = 1),
    'oracle_ready', (select oracle_key_sha256 is not null from public.sd_settings where id = 1),
    'latest', (select coalesce(jsonb_object_agg(l.source, jsonb_build_object('at', l.at, 'ok', l.ok, 'data', l.data, 'error', l.error)), '{}'::jsonb)
               from (select distinct on (source) * from public.sd_snapshots where ok order by source, at desc) l),
    'failed', (select coalesce(jsonb_object_agg(f.source, jsonb_build_object('at', f.at, 'error', f.error)), '{}'::jsonb)
               from (select distinct on (source) * from public.sd_snapshots order by source, at desc) f where not f.ok),
    'history', (select coalesce(jsonb_agg(h order by h.t), '[]'::jsonb) from (
        select date_trunc(case when n <= 7 then 'hour' else 'day' end, s.at) as t, s.source as s,
          jsonb_build_object(
            'gh', max((s.data->>'repo_bytes')::numeric),
            'db', max((s.data->>'db_bytes')::numeric),
            'st', max((s.data->>'storage_bytes')::numeric),
            'r2', max((s.data->>'bytes')::numeric),
            'disk', max((s.data #>> '{disks,0,used}')::numeric),
            'mem', max((s.data->>'mem_used')::numeric),
            'cpu', max((s.data->>'cpu_pct')::numeric)) as v
        from public.sd_snapshots s
        where s.ok and s.at > now() - make_interval(days => n)
        group by 1, 2) h)
  );
end $$;
revoke all on function public.sd_home(int) from public, anon;
grant execute on function public.sd_home(int) to authenticated;

create or replace function public.sd_limits_set(p_limits jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare d jsonb;
begin
  if not public.is_admin() then raise exception 'sd: no rights'; end if;
  select jsonb_object_agg(k, (v #>> '{}')::numeric) into d from jsonb_each(coalesce(p_limits, '{}'::jsonb)) as e(k, v)
    where k in ('gh_repo', 'gh_pages', 'sb_db', 'sb_storage', 'sb_mau', 'r2_storage', 'r2_class_a', 'r2_class_b', 'or_disk')
      and jsonb_typeof(v) = 'number' and (v #>> '{}')::numeric > 0;
  update public.sd_settings set limits = limits || coalesce(d, '{}'::jsonb), updated_at = now() where id = 1;
  return (select limits from public.sd_settings where id = 1);
end $$;
revoke all on function public.sd_limits_set(jsonb) from public, anon;
grant execute on function public.sd_limits_set(jsonb) to authenticated;

/* ---------- the hourly timer ---------- */
create or replace function public.sd_collect()
returns bigint language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  select value into k from public.cron_secrets where name = 'storage';
  if k is null then return null; end if;
  return net.http_post(
    url := 'https://giktgjvhfsijthmogjna.supabase.co/functions/v1/storage-monitor',
    headers := jsonb_build_object('Content-Type', 'application/json', 'X-Storage-Cron', k),
    body := jsonb_build_object('action', 'collect'),
    timeout_milliseconds := 60000);
end $$;
revoke all on function public.sd_collect() from public, anon, authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') and exists (select 1 from pg_extension where extname = 'pg_net') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'storage-collect';
    perform cron.schedule('storage-collect', '17 * * * *', 'select public.sd_collect()');   -- every hour at :17
  end if;
end $$;
