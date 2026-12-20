-- 152: Storage dashboard, part 3: "Clean-up tips" (needs 145). Safe to run twice.
-- Logs that grow forever, each with a "keep tidy" switch (OFF until an admin turns it on). When on, a weekly job deletes only
-- the lines of THAT log older than the chosen number of days. Deleted lines cannot be brought back.
--   * The list of tips is FIXED here in sd_cleanup_tips(): table, date column, allowed "keep" choices. Never let a page name a table.
--   * Page: cleanCard() in storage.js ← sd_cleanup_info() (admins); switch / keep days → sd_cleanup_set(); "Tidy now" → sd_cleanup_now().
--   * pg_cron `storage-cleanup` Sundays 04:10 Tashkent (23:10 UTC Saturday; the database backup runs 03:17) → sd_cleanup_run().
-- A new tip = one row in sd_cleanup_tips() + labels sm_cl_<key>_t / _d in storage-i18n.js.

create table if not exists public.sd_cleanup (
  key text primary key,
  enabled boolean not null default false,
  keep_days int not null,
  last_run_at timestamptz,
  last_deleted bigint,
  total_deleted bigint not null default 0,
  updated_by uuid,
  updated_at timestamptz not null default now()
);
alter table public.sd_cleanup enable row level security;
revoke all on public.sd_cleanup from public, anon, authenticated;

-- the fixed list: key, schema, table, date column, allowed keep choices (days), default keep
create or replace function public.sd_cleanup_tips()
returns table (key text, sch text, tbl text, col text, choices int[], def int)
language sql immutable set search_path = '' as $$
  values
    ('cron_log', 'cron', 'job_run_details', 'start_time', array[7, 30, 90], 30),     -- a line every time a timer runs
    ('audit', 'public', 'audit_log', 'at', array[180, 365, 730], 365);              -- history of record changes (student page, certificates)
$$;
revoke all on function public.sd_cleanup_tips() from public, anon, authenticated;

insert into public.sd_cleanup (key, keep_days)
select t.key, t.def from public.sd_cleanup_tips() t
on conflict (key) do nothing;

-- one tip: rows, size, oldest line, how many lines are older than keep_days
create or replace function public.sd_cleanup_stat(p_key text, p_keep int)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare t record; r jsonb;
begin
  select * into t from public.sd_cleanup_tips() x where x.key = p_key;
  if t is null or to_regclass(format('%I.%I', t.sch, t.tbl)) is null then return null; end if;
  execute format($q$select jsonb_build_object(
      'rows', count(*), 'oldest', min(%1$I),
      'old', count(*) filter (where %1$I < now() - make_interval(days => $1)),
      'bytes', pg_total_relation_size(%2$L::regclass))
    from %3$I.%4$I$q$, t.col, format('%I.%I', t.sch, t.tbl), t.sch, t.tbl)
    into r using p_keep;
  return r;
end $$;
revoke all on function public.sd_cleanup_stat(text, int) from public, anon, authenticated;

create or replace function public.sd_cleanup_info()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'sd: no rights'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object(
      'key', t.key, 'choices', to_jsonb(t.choices), 'enabled', c.enabled, 'keep_days', c.keep_days,
      'last_run_at', c.last_run_at, 'last_deleted', c.last_deleted, 'total_deleted', c.total_deleted, 'updated_at', c.updated_at)
      || coalesce(public.sd_cleanup_stat(t.key, c.keep_days), '{}'::jsonb) order by t.key), '[]'::jsonb)
    from public.sd_cleanup_tips() t join public.sd_cleanup c on c.key = t.key);
end $$;
revoke all on function public.sd_cleanup_info() from public, anon;
grant execute on function public.sd_cleanup_info() to authenticated;

create or replace function public.sd_cleanup_set(p_key text, p_enabled boolean, p_keep int)
returns void language plpgsql security definer set search_path = '' as $$
declare t record;
begin
  if not public.is_admin() then raise exception 'sd: no rights'; end if;
  select * into t from public.sd_cleanup_tips() x where x.key = p_key;
  if t is null then raise exception 'sd: unknown tip'; end if;
  if p_keep is null or not (p_keep = any(t.choices)) then raise exception 'sd: keep days not allowed'; end if;
  update public.sd_cleanup set enabled = coalesce(p_enabled, false), keep_days = p_keep, updated_by = auth.uid(), updated_at = now()
  where key = p_key;
end $$;
revoke all on function public.sd_cleanup_set(text, boolean, int) from public, anon;
grant execute on function public.sd_cleanup_set(text, boolean, int) to authenticated;

-- delete the old lines of one tip (only if it is switched on); returns the number of deleted lines
create or replace function public.sd_cleanup_one(p_key text)
returns bigint language plpgsql security definer set search_path = '' as $$
declare t record; c record; n bigint := 0;
begin
  select * into t from public.sd_cleanup_tips() x where x.key = p_key;
  select * into c from public.sd_cleanup s where s.key = p_key;
  if t is null or c is null or not c.enabled or not (c.keep_days = any(t.choices)) then return 0; end if;
  if to_regclass(format('%I.%I', t.sch, t.tbl)) is null then return 0; end if;
  execute format('delete from %I.%I where %I < now() - make_interval(days => $1)', t.sch, t.tbl, t.col) using c.keep_days;
  get diagnostics n = row_count;
  update public.sd_cleanup set last_run_at = now(), last_deleted = n, total_deleted = total_deleted + n where key = p_key;
  return n;
end $$;
revoke all on function public.sd_cleanup_one(text) from public, anon, authenticated;

create or replace function public.sd_cleanup_run()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare k text; r jsonb := '{}'::jsonb;
begin
  for k in select s.key from public.sd_cleanup s where s.enabled order by s.key loop
    begin
      r := r || jsonb_build_object(k, public.sd_cleanup_one(k));
    exception when others then r := r || jsonb_build_object(k, 'error: ' || left(sqlerrm, 200));
    end;
  end loop;
  return r;
end $$;
revoke all on function public.sd_cleanup_run() from public, anon, authenticated;

-- "Tidy now" on the page: one switched-on tip, at once
create or replace function public.sd_cleanup_now(p_key text)
returns bigint language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'sd: no rights'; end if;
  if not exists (select 1 from public.sd_cleanup where key = p_key and enabled) then raise exception 'sd: tip is off'; end if;
  return public.sd_cleanup_one(p_key);
end $$;
revoke all on function public.sd_cleanup_now(text) from public, anon;
grant execute on function public.sd_cleanup_now(text) to authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'storage-cleanup';
    perform cron.schedule('storage-cleanup', '10 23 * * 6', 'select public.sd_cleanup_run()');   -- Sunday 04:10 Tashkent
  end if;
end $$;
