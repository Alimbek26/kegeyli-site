-- 182: University match for counsellors of OTHER schools (portal/match.html). Safe to run twice.
-- Needs 116 (gx_accounts, role guest), 175 (um_runs, um_finish, ec_month_spent), 96/97 (university requirements).
-- Replaces gx_admin() of 116 (adds match_on + runs): re-run 182 after 116.
--
-- A counsellor of another school signs up on match.html like a DTM guest (gx_register, role 'guest', is_member() false: no school data).
-- An admin approves the account in bank.html#guests AND switches "University match" on for it (gx_match_set) — one person at a time, off in one click.
-- She keeps her own small records here (gm_students: the student's full name, seen only by her and NEVER sent to Claude, grade, certificates, averages; gm_apps: universities from the
-- school's list), runs the same Claude match as the school's counsellors (Edge Function essay-coach, action "match" with guest: true →
-- gm_begin → um_finish) and saves a category to her own list (gm_apply). Her students never touch the school's tables; the money
-- limit is the school's one (ec_month_spent counts every run), the day limit is gx_settings 'match_per_day'.

-- ===== 1. TABLES =====
alter table public.gx_accounts add column if not exists match_on boolean not null default false;
insert into public.gx_settings values ('match_per_day', '5') on conflict (key) do nothing;

create table if not exists public.gm_students (
  id bigint generated always as identity primary key,
  owner uuid not null references public.gx_accounts(profile_id) on delete cascade,
  label text not null check (char_length(label) between 1 and 120),       -- the student's full name (owner's choice, 23 Dec 2026); never in gm_facts
  grade int not null check (grade between 9 and 12),
  certs jsonb not null default '[]' check (jsonb_typeof(certs) = 'array' and jsonb_array_length(certs) <= 12),
  avgs jsonb not null default '[]' check (jsonb_typeof(avgs) = 'array' and jsonb_array_length(avgs) <= 20),
  note text check (char_length(note) <= 300),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists gm_students_owner on public.gm_students (owner, created_at);
create table if not exists public.gm_apps (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.gm_students(id) on delete cascade,
  university_id bigint not null references public.universities(id) on delete cascade,
  program text check (char_length(program) <= 160),
  intake_year int check (intake_year between 2025 and 2040),
  category text check (category in ('safety', 'match', 'reach')),
  created_at timestamptz not null default now()
);
create index if not exists gm_apps_student on public.gm_apps (student_id);
create unique index if not exists gm_apps_once on public.gm_apps (student_id, university_id, coalesce(program, ''));
do $$ declare x text; begin
  foreach x in array array['gm_students', 'gm_apps'] loop
    execute format('alter table public.%I enable row level security', x); execute format('revoke all on public.%I from public, anon, authenticated', x); end loop;
end $$;

-- a run of a guest's student lives in the same table as the school's runs (same cost counting, same um_finish)
alter table public.um_runs alter column student_id drop not null;
alter table public.um_runs add column if not exists gm_student bigint references public.gm_students(id) on delete cascade;
alter table public.um_runs drop constraint if exists um_runs_one_student;
alter table public.um_runs add constraint um_runs_one_student check ((student_id is null) <> (gm_student is null));
create index if not exists um_runs_gm on public.um_runs (gm_student, created_at desc);

-- ===== 2. RIGHTS =====
-- a guest account that is approved and has the match switched on
create or replace function public.gm_can()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.gx_accounts a join public.profiles p on p.id = a.profile_id
                  where a.profile_id = (select auth.uid()) and p.role = 'guest' and a.status = 'approved' and a.match_on);
$$;
create or replace function public.gm_mine(p_student bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.gm_can() and exists (select 1 from public.gm_students s where s.id = p_student and s.owner = (select auth.uid()));
$$;
create or replace function public.gm_day_left()
returns int language plpgsql security definer set search_path = '' as $$
declare v_n int;
begin
  update public.um_runs set status = 'failed', err = 'timeout', done_at = now()
   where status = 'working' and created_at < now() - interval '5 minutes';
  v_n := greatest(1, public.gx_set_int('match_per_day')) - (select count(*) from public.um_runs r where r.created_by = (select auth.uid())
           and r.created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent'));
  return greatest(coalesce(v_n, 0), 0);
end $$;

-- ===== 3. FACTS (same shape as um_facts of 175, so Claude gets the same kind of record) =====
create or replace function public.gm_facts(p_student bigint)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'grade', s.grade,
    'school', 'another school in Uzbekistan (not the counsellor''s own portal data; typed in by the counsellor)',
    'certificates', s.certs,
    'averages', s.avgs,
    'note', s.note,
    'applications', coalesce((select jsonb_agg(jsonb_build_object(
        'id', a.id, 'university', u.name, 'country', u.country, 'program', a.program, 'intake_year', a.intake_year,
        'deadline', u.deadline, 'now_category', a.category,
        'requirements', jsonb_strip_nulls(jsonb_build_object('tests', u.tests, 'ielts_min', u.ielts_min, 'sat_min', u.sat_min,
          'study_langs', u.study_langs, 'scholarship', u.scholarship, 'scholarship_note', u.scholarship_note,
          'cost_year', u.cost_year, 'cost_currency', u.cost_currency, 'note', u.info_note, 'checked_on', u.info_checked_on))) order by u.name)
      from public.gm_apps a join public.universities u on u.id = a.university_id where a.student_id = s.id), '[]'::jsonb))
  from public.gm_students s where s.id = p_student;
$$;

-- ===== 4. FOR THE EDGE FUNCTION =====
create or replace function public.gm_begin(p_student bigint, p_lang text, p_model text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ec_settings; v_f jsonb; v_id bigint; v_model text;
begin
  if not public.gm_mine(p_student) then raise exception 'not allowed'; end if;
  select * into s from public.ec_settings where id = 1;
  if public.gm_day_left() <= 0 then raise exception 'day limit'; end if;
  if public.ec_month_spent() >= s.month_usd then raise exception 'month limit'; end if;
  if exists (select 1 from public.um_runs where created_by = (select auth.uid()) and status = 'working') then raise exception 'busy'; end if;
  v_f := public.gm_facts(p_student);
  if jsonb_array_length(v_f->'applications') = 0 then raise exception 'no applications'; end if;
  v_model := case when p_model in ('claude-haiku-5-5', 'claude-sonnet-5-5') then p_model else s.model end;
  insert into public.um_runs (gm_student, lang, model, facts)
  values (p_student, case when p_lang in ('en', 'kaa', 'uz', 'ru') then p_lang else 'en' end, v_model, v_f)
  returning id into v_id;
  return jsonb_build_object('id', v_id, 'model', v_model, 'facts', v_f);
end $$;

-- ===== 5. FOR THE PAGE =====
-- a clean copy of what the page sent: only known keys, short texts, numbers in range
create or replace function public.gm_clean_certs(p jsonb)
returns jsonb language sql immutable set search_path = '' as $$
  select coalesce((select jsonb_agg(jsonb_strip_nulls(jsonb_build_object(
      'type', left(trim(c->>'type'), 60), 'subject', nullif(left(trim(c->>'subject'), 60), ''),
      'level', nullif(left(trim(c->>'level'), 20), ''), 'result', nullif(left(trim(c->>'result'), 20), ''),
      'valid_to', case when (c->>'valid_to') ~ '^\d{4}-\d{2}-\d{2}$' then c->>'valid_to' end)))
    from jsonb_array_elements(case when jsonb_typeof(p) = 'array' then p else '[]'::jsonb end) with ordinality as x(c, n)
    where n <= 12 and char_length(trim(coalesce(c->>'type', ''))) > 0), '[]'::jsonb);
$$;
create or replace function public.gm_clean_avgs(p jsonb)
returns jsonb language sql immutable set search_path = '' as $$
  select coalesce((select jsonb_agg(jsonb_build_object('subject', left(trim(c->>'subject'), 60), 'avg10', round((c->>'avg10')::numeric, 1)))
    from jsonb_array_elements(case when jsonb_typeof(p) = 'array' then p else '[]'::jsonb end) with ordinality as x(c, n)
    where n <= 20 and char_length(trim(coalesce(c->>'subject', ''))) > 0 and (c->>'avg10') ~ '^\d+(\.\d+)?$' and (c->>'avg10')::numeric between 0 and 10), '[]'::jsonb);
$$;

create or replace function public.gm_student_save(p_id bigint, p_label text, p_grade int, p_certs jsonb, p_avgs jsonb, p_note text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); v_id bigint; lb text := left(trim(coalesce(p_label, '')), 120);
begin
  if not public.gm_can() then raise exception 'not allowed'; end if;
  if char_length(lb) < 1 then raise exception 'label needed'; end if;
  if p_grade is null or p_grade not between 9 and 12 then raise exception 'grade 9-12'; end if;
  if p_id is null then
    if (select count(*) from public.gm_students where owner = uid) >= 60 then raise exception 'too many students'; end if;
    insert into public.gm_students (owner, label, grade, certs, avgs, note)
    values (uid, lb, p_grade, public.gm_clean_certs(p_certs), public.gm_clean_avgs(p_avgs), nullif(left(trim(coalesce(p_note, '')), 300), ''))
    returning id into v_id;
  else
    update public.gm_students set label = lb, grade = p_grade, certs = public.gm_clean_certs(p_certs), avgs = public.gm_clean_avgs(p_avgs),
           note = nullif(left(trim(coalesce(p_note, '')), 300), ''), updated_at = now()
     where id = p_id and owner = uid returning id into v_id;
    if v_id is null then raise exception 'not allowed'; end if;
  end if;
  return v_id;
end $$;
create or replace function public.gm_student_delete(p_id bigint)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not public.gm_can() then raise exception 'not allowed'; end if;
  delete from public.gm_students where id = p_id and owner = (select auth.uid());
  return found;
end $$;
create or replace function public.gm_app_add(p_student bigint, p_university bigint, p_program text default null, p_year int default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare v_id bigint;
begin
  if not public.gm_mine(p_student) then raise exception 'not allowed'; end if;
  if not exists (select 1 from public.universities where id = p_university) then raise exception 'no university'; end if;
  if (select count(*) from public.gm_apps where student_id = p_student) >= 20 then raise exception 'too many applications'; end if;
  insert into public.gm_apps (student_id, university_id, program, intake_year)
  values (p_student, p_university, nullif(left(trim(coalesce(p_program, '')), 160), ''), case when p_year between 2025 and 2040 then p_year end)
  on conflict do nothing returning id into v_id;
  if v_id is null then raise exception 'already in the list'; end if;
  return v_id;
end $$;
create or replace function public.gm_app_delete(p_id bigint)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not public.gm_can() then raise exception 'not allowed'; end if;
  delete from public.gm_apps a using public.gm_students s where a.id = p_id and s.id = a.student_id and s.owner = (select auth.uid());
  return found;
end $$;
-- the counsellor saves a category (or clears it with null); Claude only proposes
create or replace function public.gm_apply(p_app bigint, p_category text)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not public.gm_can() then raise exception 'not allowed'; end if;
  if p_category is not null and p_category not in ('safety', 'match', 'reach') then raise exception 'bad category'; end if;
  update public.gm_apps a set category = p_category from public.gm_students s where a.id = p_app and s.id = a.student_id and s.owner = (select auth.uid());
  return found;
end $$;
-- the school's university list for the picker: name, country, city and whether requirements are recorded (never students or applications)
create or replace function public.gm_unis()
returns jsonb language sql stable security definer set search_path = '' as $$
  select case when public.gm_can() then coalesce((select jsonb_agg(jsonb_build_object('id', u.id, 'name', u.name, 'country', u.country, 'city', u.city,
      'req', (u.tests is not null or u.ielts_min is not null or u.sat_min is not null), 'deadline', u.deadline) order by u.country, u.name) from public.universities u), '[]'::jsonb)
    else '[]'::jsonb end;
$$;
-- everything the page needs at start: who this is (state), the students with their applications and the newest finished run of each
create or replace function public.gm_home()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); p public.profiles; a public.gx_accounts; st text;
begin
  if uid is null then raise exception 'sign in first'; end if;
  select * into p from public.profiles where id = uid;
  select * into a from public.gx_accounts where profile_id = uid;
  st := case when p.role in ('student', 'teacher', 'admin') then 'member'
             when p.role = 'blocked' or a.status = 'blocked' then 'blocked'
             when a.profile_id is null then 'none'
             when a.status = 'waiting' then 'waiting'
             when not a.match_on then 'off'
             else 'ok' end;
  if st <> 'ok' then return jsonb_build_object('state', st, 'account', case when a.profile_id is null then null else jsonb_build_object('school', a.school, 'full_name', a.full_name) end); end if;
  return jsonb_build_object('state', 'ok', 'account', jsonb_build_object('school', a.school, 'full_name', a.full_name),
    'day_left', public.gm_day_left(), 'per_day', greatest(1, public.gx_set_int('match_per_day')),
    'students', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'label', s.label, 'grade', s.grade, 'certs', s.certs, 'avgs', s.avgs, 'note', s.note,
        'facts', public.gm_facts(s.id),
        'last', (select jsonb_build_object('id', r.id, 'created_at', r.created_at, 'model', r.model, 'lang', r.lang, 'result', r.result, 'facts', r.facts)
                   from public.um_runs r where r.gm_student = s.id and r.status = 'done' order by r.created_at desc limit 1),
        'runs', (select count(*) from public.um_runs r where r.gm_student = s.id and r.status = 'done')) order by s.grade desc, s.created_at)
      from public.gm_students s where s.owner = uid), '[]'::jsonb));
end $$;

-- ===== 6. ADMINS (bank.html#guests) =====
create or replace function public.gx_match_set(p_profile uuid, p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  update public.gx_accounts set match_on = coalesce(p_on, false) where profile_id = p_profile;
  if not found then raise exception 'no such account'; end if;
end $$;
-- replaces 116: + match_on, match_runs (this month) and match_students
create or replace function public.gx_admin()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  return jsonb_build_object('settings', (select jsonb_object_agg(key, value) from public.gx_settings),
    'accounts', coalesce((select jsonb_agg(jsonb_build_object('id', a.profile_id, 'full_name', a.full_name, 'school', a.school, 'region', a.region, 'phone', a.phone,
        'email', (select u.email from auth.users u where u.id = a.profile_id), 'status', a.status, 'credits', a.credits, 'note', a.note, 'created_at', a.created_at,
        'tests', (select count(*) from public.gx_tests t where t.owner = a.profile_id), 'used', (select coalesce(-sum(delta), 0) from public.gx_ledger l where l.profile_id = a.profile_id and l.kind = 'test'),
        'paid', (select coalesce(sum(amount), 0) from public.gx_ledger l where l.profile_id = a.profile_id and l.kind = 'topup'),
        'last', (select max(created_at) from public.gx_tests t where t.owner = a.profile_id),
        'match_on', a.match_on,
        'match_students', (select count(*) from public.gm_students s where s.owner = a.profile_id),
        'match_runs', (select count(*) from public.um_runs r where r.created_by = a.profile_id and r.status = 'done'
                          and r.created_at >= date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent'),
        'match_cost', (select coalesce(sum(cost), 0) from public.um_runs r where r.created_by = a.profile_id
                          and r.created_at >= date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')) order by a.status = 'waiting' desc, a.created_at desc) from public.gx_accounts a), '[]'));
end $$;

-- ===== 7. GRANTS =====
do $$ declare f text; begin
  foreach f in array array['gm_can()', 'gm_mine(bigint)', 'gm_day_left()', 'gm_facts(bigint)', 'gm_clean_certs(jsonb)', 'gm_clean_avgs(jsonb)', 'gm_begin(bigint,text,text)', 'gm_student_save(bigint,text,int,jsonb,jsonb,text)',
                           'gm_student_delete(bigint)', 'gm_app_add(bigint,bigint,text,int)', 'gm_app_delete(bigint)', 'gm_apply(bigint,text)', 'gm_unis()', 'gm_home()', 'gx_match_set(uuid,boolean)', 'gx_admin()'] loop
    execute format('revoke all on function public.%s from public, anon', f); end loop;
  foreach f in array array['gm_begin(bigint,text,text)', 'gm_student_save(bigint,text,int,jsonb,jsonb,text)', 'gm_student_delete(bigint)', 'gm_app_add(bigint,bigint,text,int)',
                           'gm_app_delete(bigint)', 'gm_apply(bigint,text)', 'gm_unis()', 'gm_home()', 'gx_match_set(uuid,boolean)', 'gx_admin()'] loop
    execute format('grant execute on function public.%s to authenticated', f); end loop;
  foreach f in array array['gm_can()', 'gm_mine(bigint)', 'gm_day_left()', 'gm_facts(bigint)', 'gm_clean_certs(jsonb)', 'gm_clean_avgs(jsonb)'] loop
    execute format('revoke all on function public.%s from authenticated', f); end loop;
end $$;
