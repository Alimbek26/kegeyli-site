-- 151: Storage dashboard, part 2: "Where the space goes" (needs 145; replaces sd_db_stats and sd_home of 145: re-run 151 after 145).
-- Every database table and every R2 top folder is put under a portal feature by ONE rule: sd_feature(kind, name).
--   * sd_db_stats() also saves `features` {feature: bytes} (all tables, not only the top 10) and `unmatched` (biggest tables
--     that fell into 'other', so the rule can be fixed). Snapshots stay small: about 25 numbers an hour.
--   * R2 snapshots already list their top folders; sd_home maps them with the same rule.
--   * sd_home(days) adds `features` = {now: {at, db, r2}, then: {at, db, r2}}: "then" = the first snapshot inside the chosen range,
--     so the page can show growth. Labels on the page: sm_f_<feature> in storage-i18n.js. A new feature = a line here + a label there.
-- Safe to run twice.

create or replace function public.sd_feature(p_kind text, p_name text)
returns text language sql immutable set search_path = '' as $$
  select case
    when p_kind = 'r2' then case
      when p_name = 'tg' then 'tg'
      when p_name in ('students', 'student-photo', 'student-docs', 'portfolio', 'documents') then 'students'
      when p_name in ('exam-certs', 'cert-stamps') then 'certs'
      when p_name = 'uni-letter' then 'letters'
      when p_name = 'library' then 'library'
      when p_name = 'observe' then 'observe'
      when p_name = 'blog' then 'blog'
      when p_name = 'orders' then 'orders'
      when p_name in ('task', 'task-report') then 'staff'
      when p_name = 'db-backups' then 'backups'
      when p_name = 'site' then 'website'
      else 'other' end
    else (with x as (select split_part(p_name, '.', 1) as s, split_part(p_name, '.', 2) as t) select case
      when x.s = 'auth' then 'accounts'
      when x.s <> 'public' then 'system'
      when x.t ~ '^(qb_|qx_|gx_|tp_|quiz)' then 'tests'
      when x.t ~ '^(pj_|ej_)' then 'journal'
      when x.t ~ '^chess_' then 'chess'
      when x.t ~ '^(game_|sprint_|lab_|study_|course_)' then 'learn'
      when x.t ~ '^library_' then 'library'
      when x.t ~ '^(uni_letter|letter_)' then 'letters'
      when x.t ~ '^(cert_|issued_cert)' or x.t in ('student_exam_certificates', 'certificates') then 'certs'
      when x.t ~ '^uni' or x.t = 'applications' then 'universities'
      when x.t ~ '^blog_' then 'blog'
      when x.t ~ '^article' then 'articles'
      when x.t = 'lesson_observations' or x.t ~ '^obs_' then 'observe'
      when x.t ~ '^(psy_|cns_)' then 'counsel'
      when x.t ~ '^ord_' then 'orders'
      when x.t ~ '^abs_' then 'absence'
      when x.t ~ '^pk_' then 'pedcouncil'
      when x.t ~ '^sem_' then 'seminars'
      when x.t ~ '^spv_' then 'spravka'
      when x.t ~ '^(chat_|forum_|news_|event|bday_|ny_|announcements)' then 'community'
      when x.t ~ '^(staff_|teacher)' then 'staff'
      when x.t ~ '^(student|enrollments|classes|portfolio_|academic_years|deleted_documents|lessons|assignments|submissions)' then 'students'
      when x.t = 'audit_log' then 'audit'
      when x.t ~ '^assistant_' then 'website'
      when x.t ~ '^ik_' then 'admission'
      when x.t ~ '^parent_' then 'parents'
      when x.t ~ '^(sd_|pu_|cp_|cron_secrets|files)' then 'system'
      when x.t ~ '^(profiles|notifications|telegram_|reg_)' then 'accounts'
      else 'other' end from x)
  end;
$$;
revoke all on function public.sd_feature(text, text) from public, anon;
grant execute on function public.sd_feature(text, text) to authenticated, service_role;

/* ---------- Supabase numbers (replaces 145): + features, unmatched ---------- */
create or replace function public.sd_db_stats()
returns jsonb language sql stable security definer set search_path = '' as $$
  with t as (
    select n.nspname || '.' || c.relname as name, pg_total_relation_size(c.oid) as bytes, c.reltuples::bigint as rows,
           public.sd_feature('db', n.nspname || '.' || c.relname) as f
    from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where c.relkind in ('r', 'm') and n.nspname not in ('pg_catalog', 'information_schema', 'pg_toast'))
  select jsonb_build_object(
    'db_bytes', pg_database_size(current_database()),
    'storage_bytes', (select coalesce(sum((metadata->>'size')::bigint), 0) from storage.objects),
    'storage_files', (select count(*) from storage.objects),
    'users', (select count(*) from auth.users),
    'mau', (select count(*) from auth.users where last_sign_in_at > now() - interval '30 days'),
    'tables', (select coalesce(jsonb_agg(jsonb_build_object('name', x.name, 'bytes', x.bytes, 'rows', x.rows) order by x.bytes desc), '[]'::jsonb)
               from (select * from t where t.name not like 'pg\_%' order by t.bytes desc limit 10) x),
    'schemas', (select coalesce(jsonb_object_agg(s.k, s.bytes), '{}'::jsonb) from (
        select split_part(t.name, '.', 1) as k, sum(t.bytes)::bigint as bytes from t group by 1) s),
    'features', (select coalesce(jsonb_object_agg(g.f, g.bytes), '{}'::jsonb) from (
        select t.f, sum(t.bytes)::bigint as bytes from t group by t.f) g),
    'unmatched', (select coalesce(jsonb_agg(jsonb_build_object('name', u.name, 'bytes', u.bytes) order by u.bytes desc), '[]'::jsonb)
                  from (select t.name, t.bytes from t where t.f = 'other' order by t.bytes desc limit 8) u)
  );
$$;
revoke all on function public.sd_db_stats() from public, anon, authenticated;
grant execute on function public.sd_db_stats() to service_role;

-- one snapshot → {feature: bytes}: supabase rows carry `features`, r2 rows are mapped from their folders
create or replace function public.sd_feat_of(p_source text, p_data jsonb)
returns jsonb language sql immutable set search_path = '' as $$
  select case p_source
    when 'supabase' then coalesce(p_data->'features', '{}'::jsonb)
    when 'r2' then coalesce((select jsonb_object_agg(g.f, g.bytes) from (
        select public.sd_feature('r2', fo->>'name') as f, sum((fo->>'bytes')::bigint) as bytes
        from jsonb_array_elements(coalesce(p_data->'buckets', '[]'::jsonb)) b, jsonb_array_elements(coalesce(b->'folders', '[]'::jsonb)) fo
        group by 1) g), '{}'::jsonb)
    else '{}'::jsonb end;
$$;
revoke all on function public.sd_feat_of(text, jsonb) from public, anon, authenticated;

/* ---------- what the page reads (replaces 145): + features ---------- */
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
        group by 1, 2) h),
    'features', jsonb_build_object(
      'now', (select jsonb_build_object(
          'db', (select public.sd_feat_of('supabase', s.data) from public.sd_snapshots s where s.ok and s.source = 'supabase' and s.data ? 'features' order by s.at desc limit 1),
          'db_at', (select s.at from public.sd_snapshots s where s.ok and s.source = 'supabase' and s.data ? 'features' order by s.at desc limit 1),
          'unmatched', (select s.data->'unmatched' from public.sd_snapshots s where s.ok and s.source = 'supabase' and s.data ? 'features' order by s.at desc limit 1),
          'r2', (select public.sd_feat_of('r2', s.data) from public.sd_snapshots s where s.ok and s.source = 'r2' order by s.at desc limit 1),
          'r2_at', (select s.at from public.sd_snapshots s where s.ok and s.source = 'r2' order by s.at desc limit 1),
          'r2_other', (select coalesce(jsonb_agg(jsonb_build_object('name', b->>'name' || '/' || (fo->>'name'), 'bytes', (fo->>'bytes')::bigint) order by (fo->>'bytes')::bigint desc), '[]'::jsonb)
                       from (select s.data from public.sd_snapshots s where s.ok and s.source = 'r2' order by s.at desc limit 1) z,
                            jsonb_array_elements(coalesce(z.data->'buckets', '[]'::jsonb)) b, jsonb_array_elements(coalesce(b->'folders', '[]'::jsonb)) fo
                       where public.sd_feature('r2', fo->>'name') = 'other'))),
      'then', (select jsonb_build_object(
          'db', (select public.sd_feat_of('supabase', s.data) from public.sd_snapshots s where s.ok and s.source = 'supabase' and s.data ? 'features'
                   and s.at > now() - make_interval(days => n) order by s.at limit 1),
          'db_at', (select s.at from public.sd_snapshots s where s.ok and s.source = 'supabase' and s.data ? 'features'
                   and s.at > now() - make_interval(days => n) order by s.at limit 1),
          'r2', (select public.sd_feat_of('r2', s.data) from public.sd_snapshots s where s.ok and s.source = 'r2'
                   and s.at > now() - make_interval(days => n) order by s.at limit 1),
          'r2_at', (select s.at from public.sd_snapshots s where s.ok and s.source = 'r2'
                   and s.at > now() - make_interval(days => n) order by s.at limit 1))))
  );
end $$;
revoke all on function public.sd_home(int) from public, anon;
grant execute on function public.sd_home(int) to authenticated;
