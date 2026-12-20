-- 150: Control panel (portal control.html, admins only): does everything behind the portal work?
-- Needs 145 (storage snapshots). Reads also cron.job (pg_cron), notifications + telegram_links (34), pj_sync (86), audit_log (06).
--   * NO new tables and nothing is written: only functions that read. Safe to run twice.
--   * The lights (ok | warn | bad | none) are worked out ONLY here, in cp_state(). The page draws them. One exception: the page
--     turns the journal light off in a school holiday, because the school calendar is not in the database.
--   * cp_state() has no rights for anybody: pages read cp_home(), which lets only administrators in.
--   * "Recent changes" shows who, which list, how many and which FIELDS. Old and new values, names of pupils: never.

/* ---------- is a pg_cron job late? (times in cron are UTC) ---------- */
-- one field of a schedule: *, */n, a, a-b, a-b/n, lists with commas
create or replace function public.cp_cron_hit(f text, v int)
returns boolean language plpgsql immutable set search_path = '' as $$
declare p text; m text[]; a int; b int; s int;
begin
  foreach p in array string_to_array(f, ',') loop
    m := regexp_match(p, '^(\*|(\d+)(?:-(\d+))?)(?:/(\d+))?$');
    if m is null then return null; end if;   -- a form this function does not know
    s := greatest(coalesce(m[4]::int, 1), 1);
    if m[1] = '*' then a := 0; b := 59;
    else a := m[2]::int; b := coalesce(m[3]::int, case when m[4] is null then a else 59 end); end if;
    if v between a and b and (v - a) % s = 0 then return true; end if;
  end loop;
  return false;
end $$;

-- the last minute at or before p_at when the job should have started (looks 8 days back); null = unknown form or nothing due
create or replace function public.cp_cron_due(p_schedule text, p_at timestamptz)
returns timestamptz language plpgsql immutable set search_path = '' as $$
declare f text[] := regexp_split_to_array(btrim(p_schedule), '\s+'); at0 timestamp := date_trunc('minute', p_at at time zone 'UTC'); h timestamp; d int;
begin
  if array_length(f, 1) is distinct from 5 or f[3] <> '*' or f[4] <> '*' then return null; end if;
  for i in 0..192 loop
    h := date_trunc('hour', at0) - make_interval(hours => i);
    d := extract(dow from h)::int;
    if public.cp_cron_hit(f[2], extract(hour from h)::int)
       and (public.cp_cron_hit(f[5], d) or (d = 0 and public.cp_cron_hit(f[5], 7))) then
      for m in reverse 59..0 loop
        if h + make_interval(mins => m) <= at0 and public.cp_cron_hit(f[1], m) then
          return (h + make_interval(mins => m)) at time zone 'UTC';
        end if;
      end loop;
    end if;
  end loop;
  return null;
end $$;

/* ---------- the lights ---------- */
create or replace function public.cp_state(p_now timestamptz default now())
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  res jsonb := '{}'::jsonb; lim jsonb; gh record; sb record; r2 record; ora record; x jsonb; r record;
  lt text; cd text; w interval; n int; bad int; wrn int; mx numeric; v_at timestamptz; v_last timestamptz; d date;
  loc timestamp := p_now at time zone 'Asia/Tashkent';
begin
  select limits into lim from public.sd_settings where id = 1;
  select at, data into gh from public.sd_snapshots where source = 'github' and ok order by at desc limit 1;
  select at, data into sb from public.sd_snapshots where source = 'supabase' and ok order by at desc limit 1;
  select at, data into r2 from public.sd_snapshots where source = 'r2' and ok order by at desc limit 1;
  select at, data into ora from public.sd_snapshots where source = 'oracle' and ok order by at desc limit 1;

  -- 1. website: the watchdog's list of problems (GitHub issue "site-watch") and the last build
  x := gh.data -> 'watch';
  select e into r from jsonb_array_elements(coalesce(gh.data #> '{repos,0,runs}', '[]'::jsonb)) e where e ->> 'name' = 'Site watch' limit 1;
  v_last := (r.e ->> 'at')::timestamptz;
  select e into r from jsonb_array_elements(coalesce(gh.data #> '{repos,0,runs}', '[]'::jsonb)) e where e ->> 'name' = 'Build site' limit 1;
  n := coalesce((x ->> 'n')::int, 0);
  if gh.at is null or x is null then lt := 'none'; cd := 'nodata';
  elsif r.e ->> 'result' = 'failure' then lt := 'bad'; cd := 'build';
  elsif n > 0 then lt := case when coalesce((x ->> 'main')::boolean, false) then 'bad' else 'warn' end; cd := 'problems';
  elsif gh.at < p_now - interval '3 hours' then lt := 'warn'; cd := 'stale';
  elsif v_last < p_now - interval '12 hours' then lt := 'warn'; cd := 'silent';
  else lt := 'ok'; cd := 'ok'; end if;
  res := res || jsonb_build_object('site', jsonb_build_object('light', lt, 'code', cd, 'at', gh.at, 'n', n, 'items', coalesce(x -> 'items', '[]'::jsonb),
    'url', x -> 'url', 'build_at', r.e -> 'at', 'build', r.e -> 'result', 'watch_at', v_last));

  -- 2. backup: the newest file that really lies in R2 (made every Sunday)
  x := r2.data -> 'backup'; v_at := (x ->> 'at')::timestamptz;
  if r2.at is null or not (r2.data ? 'backup') then lt := 'none'; cd := 'nodata';
  elsif v_at is null then lt := 'bad'; cd := 'missing';
  elsif v_at < p_now - interval '15 days' then lt := 'bad'; cd := 'old';
  elsif v_at < p_now - interval '8 days' then lt := 'warn'; cd := 'old';
  elsif r2.at < p_now - interval '3 hours' then lt := 'warn'; cd := 'stale';
  else lt := 'ok'; cd := 'ok'; end if;
  res := res || jsonb_build_object('backup', jsonb_build_object('light', lt, 'code', cd, 'at', r2.at, 'last', v_at, 'bytes', x -> 'bytes', 'n', x -> 'n'));

  -- 3. free storage: the same 70 % / 90 % as storage.js level()
  select jsonb_agg(jsonb_build_object('k', i.k, 'used', i.used, 'limit', i.lim, 'pct', round(100 * i.used / i.lim, 1)) order by i.used / i.lim desc), max(100 * i.used / i.lim)
    into x, mx
    from (values
      ('gh_repo', (gh.data ->> 'repo_bytes')::numeric, (lim ->> 'gh_repo')::numeric),
      ('gh_pages', (gh.data ->> 'pages_bytes')::numeric, (lim ->> 'gh_pages')::numeric),
      ('sb_db', (sb.data ->> 'db_bytes')::numeric, (lim ->> 'sb_db')::numeric),
      ('sb_storage', (sb.data ->> 'storage_bytes')::numeric, (lim ->> 'sb_storage')::numeric),
      ('sb_mau', (sb.data ->> 'mau')::numeric, (lim ->> 'sb_mau')::numeric),
      ('r2_storage', (r2.data ->> 'bytes')::numeric, (lim ->> 'r2_storage')::numeric),
      ('r2_class_a', (r2.data ->> 'class_a')::numeric, (lim ->> 'r2_class_a')::numeric),
      ('r2_class_b', (r2.data ->> 'class_b')::numeric, (lim ->> 'r2_class_b')::numeric)) i(k, used, lim)
   where i.used is not null and i.lim > 0;
  v_at := least(gh.at, sb.at, r2.at);   -- the oldest of the three
  if x is null then lt := 'none'; cd := 'nodata';
  elsif mx >= 90 then lt := 'bad'; cd := 'full';
  elsif mx >= 70 then lt := 'warn'; cd := 'full';
  elsif v_at < p_now - interval '3 hours' or gh.at is null or sb.at is null or r2.at is null then lt := 'warn'; cd := 'stale';
  else lt := 'ok'; cd := 'ok'; end if;
  res := res || jsonb_build_object('storage', jsonb_build_object('light', lt, 'code', cd, 'at', v_at, 'pct', round(mx, 1), 'items', coalesce(x, '[]'::jsonb)));

  -- 4. the Oracle server (reports by itself every 5 minutes)
  x := (select jsonb_agg(s ->> 'name') from jsonb_array_elements(coalesce(ora.data -> 'services', '[]'::jsonb)) s where not coalesce((s ->> 'active')::boolean, false));
  mx := greatest(100 * (ora.data #>> '{disks,0,used}')::numeric / nullif((ora.data #>> '{disks,0,total}')::numeric, 0),
                 100 * (ora.data ->> 'mem_used')::numeric / nullif((ora.data ->> 'mem_total')::numeric, 0));
  if ora.at is null then lt := 'none'; cd := 'nodata';
  elsif ora.at < p_now - interval '12 minutes' then lt := 'bad'; cd := 'silent';
  elsif x is not null then lt := 'bad'; cd := 'service';
  elsif mx >= 90 then lt := 'bad'; cd := 'full';
  elsif mx >= 70 then lt := 'warn'; cd := 'full';
  else lt := 'ok'; cd := 'ok'; end if;
  res := res || jsonb_build_object('oracle', jsonb_build_object('light', lt, 'code', cd, 'at', ora.at, 'pct', round(mx, 1), 'off', coalesce(x, '[]'::jsonb)));

  -- 5. scheduled jobs: late = the start that was due 10 minutes ago or earlier did not happen
  if to_regclass('cron.job') is null or to_regclass('cron.job_run_details') is null then
    res := res || jsonb_build_object('jobs', jsonb_build_object('light', 'none', 'code', 'nodata', 'items', '[]'::jsonb));
  else
    x := '[]'::jsonb; n := 0; bad := 0; wrn := 0;
    for r in select j.jobid, j.jobname, j.schedule, j.active, l.start_time, l.status,
                    (select count(*) from cron.job_run_details f where f.jobid = j.jobid and f.status = 'failed' and f.start_time > p_now - interval '7 days') as f7,
                    (select count(*) from cron.job_run_details f where f.jobid = j.jobid and f.status = 'failed' and f.start_time > p_now - interval '1 day') as f1
               from cron.job j
               left join lateral (select q.start_time, q.status from cron.job_run_details q where q.jobid = j.jobid and q.start_time is not null order by q.start_time desc limit 1) l on true
              order by j.jobname loop
      n := n + 1;
      v_at := public.cp_cron_due(r.schedule, p_now - interval '10 minutes');
      if not r.active then lt := 'bad'; cd := 'off';
      elsif r.start_time is null then lt := 'none'; cd := 'new';   -- a job made a moment ago has not had its turn yet
      elsif r.status = 'failed' then lt := 'bad'; cd := 'failed';
      elsif r.start_time < v_at - interval '2 minutes' then lt := 'bad'; cd := 'late';
      elsif r.f1 > 0 then lt := 'warn'; cd := 'failed1';
      else lt := 'ok'; cd := 'ok'; end if;
      if lt = 'bad' then bad := bad + 1; elsif lt = 'warn' then wrn := wrn + 1; end if;
      x := x || jsonb_build_object('name', r.jobname, 'light', lt, 'code', cd, 'last', r.start_time, 'fails', r.f7);
    end loop;
    res := res || jsonb_build_object('jobs', jsonb_build_object('light', case when n = 0 then 'none' when bad > 0 then 'bad' when wrn > 0 then 'warn' else 'ok' end,
      'code', case when n = 0 then 'nodata' when bad + wrn > 0 then 'jobs' else 'ok' end, 'n', n, 'bad', bad + wrn, 'items', x));
  end if;

  -- 6. Telegram notices: only those of people who connected Telegram (the others wait on purpose, see functions/notify);
  --    they go out 07:00–21:59, so waiting is counted from 07:00
  v_at := date_trunc('day', loc) at time zone 'Asia/Tashkent' + interval '7 hours';
  select count(*), max(p_now - greatest(q.created_at, v_at)) into n, w
    from public.notifications q join public.telegram_links l on l.profile_id = q.user_id
   where q.tg_sent_at is null and q.created_at > p_now - interval '2 days' and q.created_at <= p_now;
  mx := extract(epoch from w) / 60;
  if loc::time < '07:00' or loc::time >= '22:00' then lt := 'ok'; cd := 'night';
  elsif n > 0 and mx >= 180 then lt := 'bad'; cd := 'wait';
  elsif n > 0 and mx >= 30 then lt := 'warn'; cd := 'wait';
  else lt := 'ok'; cd := 'ok'; end if;
  res := res || jsonb_build_object('telegram', jsonb_build_object('light', lt, 'code', cd, 'n', n, 'min', round(greatest(mx, 0)),
    'people', (select count(*) from public.telegram_links)));

  -- 7. copy of the PIIMA journal (14:00 and 20:00 on school days): the last school day that is over (after 21:00 today counts)
  if to_regclass('public.pj_sync') is null then
    res := res || jsonb_build_object('journal', jsonb_build_object('light', 'none', 'code', 'nodata'));
  else
    select max(finished_at) filter (where ok), max(started_at) filter (where ok is false) into v_at, v_last from public.pj_sync;
    d := loc::date; if loc::time < '21:00' then d := d - 1; end if;
    if extract(dow from d) = 0 then d := d - 1; end if;
    if v_at is null then lt := 'none'; cd := 'nodata';
    elsif (v_at at time zone 'Asia/Tashkent')::date < d - 7 then lt := 'bad'; cd := 'old';
    elsif (v_at at time zone 'Asia/Tashkent')::date < d then lt := 'warn'; cd := 'old';
    elsif v_last > v_at then lt := 'warn'; cd := 'failed';
    else lt := 'ok'; cd := 'ok'; end if;
    res := res || jsonb_build_object('journal', jsonb_build_object('light', lt, 'code', cd, 'last', v_at, 'due', d));
  end if;
  return res;
end $$;

/* ---------- what the page reads ---------- */
create or replace function public.cp_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare ch jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'cp: no rights'; end if;
  -- the same person changing the same list within one minute is one line
  select coalesce(jsonb_agg(to_jsonb(g) order by g.at desc), '[]'::jsonb) into ch from (
    select max(a.at) as at, a.actor_name as who, a.table_name as tbl, a.action as act, count(distinct a.id) as n,
           (array_agg(distinct k.f order by k.f) filter (where k.f is not null))[1:6] as fields
      from (select id, at, actor_name, table_name, action, changed from public.audit_log order by id desc limit 500) a
      left join lateral jsonb_object_keys(case when a.action = 'update' and jsonb_typeof(a.changed) = 'object' then a.changed else '{}'::jsonb end) k(f) on true
     group by a.actor_name, a.table_name, a.action, date_trunc('minute', a.at)
     order by max(a.at) desc limit 25) g;
  return jsonb_build_object('now', now(), 'tiles', public.cp_state(now()), 'changes', ch);
end $$;

revoke all on function public.cp_cron_hit(text, int), public.cp_cron_due(text, timestamptz), public.cp_state(timestamptz) from public, anon, authenticated;
revoke all on function public.cp_home() from public, anon;
grant execute on function public.cp_home() to authenticated;
