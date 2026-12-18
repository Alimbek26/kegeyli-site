-- 116: DTM paper tests for teachers of OTHER schools (portal/dtm.html). Safe to run twice. Needs 111 (qx_part, qx_places) and 59 (sign-up).
-- A teacher signs up on dtm.html (e-mail + password, school name) → profile role 'guest' (no school rights at all: is_member() is false)
-- → an admin approves the account (bank.html#guests) and it gets the free trial booklets → the teacher chooses parts, Block subjects,
-- language, versions and copies → booklets, blank answer sheets and keys from the approved questions of the bank. One copy = one booklet credit.
-- Credits are added by an admin by hand after a payment (gx_ledger keeps every change). Guests never read the bank, only the tests they made.
-- Everything is in its own gx_* tables: the school's tests (qx_*) are not touched. No student names are stored.

alter table public.profiles drop constraint if exists profiles_role_check;
alter table public.profiles add constraint profiles_role_check check (role in ('pending', 'student', 'teacher', 'admin', 'blocked', 'guest'));

create table if not exists public.gx_accounts (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  full_name text not null check (char_length(full_name) between 3 and 120),
  school text not null check (char_length(school) between 3 and 160),
  region text check (char_length(region) <= 120),
  phone text check (char_length(phone) <= 30),
  status text not null default 'waiting' check (status in ('waiting', 'approved', 'blocked')),
  credits int not null default 0 check (credits >= 0),
  note text check (char_length(note) <= 300),                    -- the admin's note, never shown to the guest
  created_at timestamptz not null default now(),
  decided_at timestamptz,
  decided_by uuid references public.profiles(id) on delete set null
);
create table if not exists public.gx_ledger (
  id bigint generated always as identity primary key,
  profile_id uuid not null references public.gx_accounts(profile_id) on delete cascade,
  delta int not null,
  kind text not null check (kind in ('trial', 'topup', 'test', 'fix')),
  amount int check (amount >= 0),                                -- so'm paid (top-ups)
  test_id bigint,
  note text check (char_length(note) <= 300),
  done_by uuid references public.profiles(id) on delete set null default auth.uid(),
  done_at timestamptz not null default now()
);
create index if not exists gx_ledger_profile on public.gx_ledger (profile_id, done_at desc);
create table if not exists public.gx_tests (
  id bigint generated always as identity primary key,
  owner uuid not null references public.gx_accounts(profile_id) on delete cascade,
  title text not null check (char_length(title) between 3 and 120),
  held_on date not null,
  parts text[] not null,
  lang text not null check (lang in ('uz', 'kaa', 'ru')),
  b1 text, b2 text,
  versions int not null check (versions between 1 and 6),
  copies int not null check (copies between 1 and 300),
  created_at timestamptz not null default now()
);
create index if not exists gx_tests_owner on public.gx_tests (owner, created_at desc);
create table if not exists public.gx_booklets (
  id bigint generated always as identity primary key,
  test_id bigint not null references public.gx_tests(id) on delete cascade,
  no int not null,                                               -- = version, 1..versions
  items jsonb not null,                                          -- same shape as qx_booklets.items: n, part, q, p, o, a
  unique (test_id, no)
);
create table if not exists public.gx_sheets (
  code int primary key check (code between 1000000 and 9999999), -- 7 digits: never the same as a sheet of the school (6 digits)
  test_id bigint not null references public.gx_tests(id) on delete cascade,
  booklet_no int not null,
  seat int not null
);
create index if not exists gx_sheets_test on public.gx_sheets (test_id, seat);
create table if not exists public.gx_settings (key text primary key, value text not null);
insert into public.gx_settings values ('trial', '30'), ('per_day', '5'), ('max_copies', '200'), ('pay_text', '') on conflict (key) do nothing;
do $$ declare t text; begin
  foreach t in array array['gx_accounts', 'gx_ledger', 'gx_tests', 'gx_booklets', 'gx_sheets', 'gx_settings'] loop
    execute format('alter table public.%I enable row level security', t); execute format('revoke all on public.%I from anon, authenticated', t); end loop;
end $$;

create or replace function public.gx_set_int(p_key text) returns int language sql stable security definer set search_path = '' as $$
  select coalesce((select value::int from public.gx_settings where key = p_key and value ~ '^\d{1,6}$'), 0);
$$;

-- what the page needs at start: the account (or nothing yet), the prices text and what can be made
create or replace function public.gx_me()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); p public.profiles; a public.gx_accounts;
begin
  if uid is null then raise exception 'sign in first'; end if;
  select * into p from public.profiles where id = uid;
  select * into a from public.gx_accounts where profile_id = uid;
  return jsonb_build_object('role', p.role,
    'account', case when a.profile_id is null then null else jsonb_build_object('full_name', a.full_name, 'school', a.school, 'region', a.region, 'phone', a.phone, 'status', a.status, 'credits', a.credits,
      'today', (select count(*) from public.gx_tests t where t.owner = uid and t.created_at >= date_trunc('day', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')) end,
    'per_day', public.gx_set_int('per_day'), 'max_copies', public.gx_set_int('max_copies'), 'trial', public.gx_set_int('trial'),
    'pay_text', (select value from public.gx_settings where key = 'pay_text'),
    'ledger', case when a.status = 'approved' then coalesce((select jsonb_agg(jsonb_build_object('delta', l.delta, 'kind', l.kind, 'at', l.done_at, 'test', l.test_id) order by l.done_at desc)
        from (select * from public.gx_ledger where profile_id = uid order by done_at desc limit 20) l), '[]') end);
end $$;

-- sign-up details (called by dtm.html after the e-mail is confirmed). Only for accounts that are not students or staff of the school.
create or replace function public.gx_register(p_name text, p_school text, p_region text default null, p_phone text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); p public.profiles; nm text := left(trim(coalesce(p_name, '')), 120); sc text := left(trim(coalesce(p_school, '')), 160); is_new boolean;
begin
  if uid is null then raise exception 'sign in first'; end if;
  select * into p from public.profiles where id = uid for update;
  if not found or not (p.role = 'guest' or (p.role = 'pending' and p.requested_role is null)) then raise exception 'school accounts use the question bank'; end if;
  if exists (select 1 from public.students where profile_id = uid) or exists (select 1 from public.teachers where profile_id = uid) then raise exception 'school accounts use the question bank'; end if;
  if char_length(nm) < 3 or char_length(sc) < 3 then raise exception 'name and school are needed'; end if;
  is_new := not exists (select 1 from public.gx_accounts where profile_id = uid);
  update public.profiles set role = 'guest', full_name = nm, phone = coalesce(nullif(left(trim(coalesce(p_phone, '')), 30), ''), phone) where id = uid;
  insert into public.gx_accounts (profile_id, full_name, school, region, phone) values (uid, nm, sc, nullif(left(trim(coalesce(p_region, '')), 120), ''), nullif(left(trim(coalesce(p_phone, '')), 30), ''))
    on conflict (profile_id) do update set full_name = excluded.full_name, school = excluded.school, region = excluded.region, phone = excluded.phone
      where public.gx_accounts.status = 'waiting';
  if is_new then perform public.reg_notify_admins('reg_guest', nm || ' · ' || sc, 'DTM testleri: jańa muǵallim · DTM testlari: yangi o‘qituvchi', 'bank.html#guests'); end if;
end $$;

-- the parts and Block subjects that can be made now in a language (every place of the topic plan has approved questions)
create or replace function public.gx_ready(p_lang text)
returns jsonb language sql stable security definer set search_path = '' as $$
  with subj as (select distinct t.subject s from public.qb_topics t where t.level = 'b'),
  ok as (select p, s, not exists (select 1 from public.qx_places(r.subject, r.level, r.lang) x where x.ok = 0) and exists (select 1 from public.qx_places(r.subject, r.level, r.lang)) good
           from (select 'ona' p, null::text s union all select 'mam', null union all select 'tar', null union all select 'b', s from subj) v
           cross join lateral public.qx_part(case when v.p = 'b' then 'b1' else v.p end, v.s, null, p_lang) r)
  select jsonb_build_object('m', coalesce((select jsonb_agg(p order by array_position(array['ona','mam','tar'], p)) from ok where p <> 'b' and good), '[]'),
                            'b', coalesce((select jsonb_agg(s order by s) from ok where p = 'b' and good), '[]'));
$$;
create or replace function public.gx_options(p_lang text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.gx_accounts where profile_id = (select auth.uid()) and status = 'approved') and not coalesce(public.is_admin(), false) then raise exception 'account not approved'; end if;
  if p_lang not in ('uz', 'kaa', 'ru') then raise exception 'unknown language'; end if;
  return public.gx_ready(p_lang);
end $$;

-- make a test: one booklet per version, p_copies answer sheets (one credit each). Questions and options are mixed like in qx_make.
create or replace function public.gx_make(p_title text, p_date date, p_parts text[], p_lang text, p_b1 text, p_b2 text, p_versions int, p_copies int)
returns bigint language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); a public.gx_accounts; rd jsonb; tid bigint; part text; r record; pl record; it record; items jsonb; picks bigint[]; seen bigint[] := '{}'; sets jsonb := '{}';
  k text; qid bigint; perm int[]; n int; v int; cd int; ps text[]; b1 text := case when 'b1' = any (p_parts) then p_b1 end; b2 text := case when 'b2' = any (p_parts) then p_b2 end;
begin
  select * into a from public.gx_accounts where profile_id = uid for update;
  if a.profile_id is null or a.status <> 'approved' then raise exception 'account not approved'; end if;
  if p_lang is null or p_lang not in ('uz', 'kaa', 'ru') then raise exception 'unknown language'; end if;
  select array_agg(x order by array_position(array['ona','mam','tar','b1','b2'], x)) into ps from (select distinct x from unnest(p_parts) x where x in ('ona','mam','tar','b1','b2')) z;
  if ps is null then raise exception 'choose a part'; end if;
  if ('b1' = any (ps) and b1 is null) or ('b2' = any (ps) and b2 is null) or (b1 is not null and b1 = b2) then raise exception 'choose the block subjects'; end if;
  if p_versions is null or p_versions not between 1 and 6 then raise exception 'versions 1-6'; end if;
  if p_copies is null or p_copies < 1 or p_copies > least(300, public.gx_set_int('max_copies')) then raise exception 'too many copies'; end if;
  if a.credits < p_copies then raise exception 'not enough booklets'; end if;
  if (select count(*) from public.gx_tests t where t.owner = uid and t.created_at >= date_trunc('day', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent') >= public.gx_set_int('per_day') then
    raise exception 'daily limit reached'; end if;
  rd := public.gx_ready(p_lang);
  if exists (select 1 from unnest(ps) x where x in ('ona','mam','tar') and not rd->'m' ? x) or (b1 is not null and not rd->'b' ? b1) or (b2 is not null and not rd->'b' ? b2) then
    raise exception 'the bank is not ready for this test'; end if;
  insert into public.gx_tests (owner, title, held_on, parts, lang, b1, b2, versions, copies) values (uid, left(trim(coalesce(p_title, '')), 120), coalesce(p_date, current_date), ps, p_lang, b1, b2, p_versions, p_copies)
    returning id into tid;
  for v in 1 .. p_versions loop
    items := '[]';
    foreach part in array ps loop
      select * into r from public.qx_part(part, b1, b2, p_lang);
      k := concat_ws('|', r.subject, r.level, r.lang, v);
      picks := '{}';
      for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
        select q.id into qid from public.qb_questions q where q.topic_id = pl.topic_id and q.lang = r.lang and q.status = 'ok'
          order by coalesce(cardinality(array_positions(seen, q.id)), 0), random() limit 1;
        picks := picks || qid; seen := seen || qid;
      end loop;
      n := r.first_n;
      for it in select q.* from public.qb_questions q where q.id = any (picks) order by random() loop
        if it.options::text ~* '(barcha|hamma|yuqorida|javob yo‘q|bárshe|barlıq|joqarıda|juwap joq|все |всё|выше|верного ответа нет|all of|none of|both )' then perm := array[0, 1, 2, 3];
        else select array_agg(x order by random()) into perm from generate_series(0, 3) x; end if;
        items := items || jsonb_build_array(jsonb_build_object('n', n, 'part', part, 'q', it.id, 'p', it.prompt,
          'o', (select jsonb_agg(it.options->u.k order by u.o) from unnest(perm) with ordinality u(k, o)), 'a', array_position(perm, it.answer) - 1));
        n := n + 1;
      end loop;
    end loop;
    insert into public.gx_booklets (test_id, no, items) values (tid, v, items);
  end loop;
  for n in 1 .. p_copies loop
    loop cd := 1000000 + floor(random() * 9000000)::int; exit when not exists (select 1 from public.gx_sheets where code = cd); end loop;
    insert into public.gx_sheets (code, test_id, booklet_no, seat) values (cd, tid, (n - 1) % p_versions + 1, n);
  end loop;
  update public.gx_accounts set credits = credits - p_copies where profile_id = uid;
  insert into public.gx_ledger (profile_id, delta, kind, test_id, done_by) values (uid, -p_copies, 'test', tid, uid);
  return tid;
end $$;

create or replace function public.gx_list()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'title', t.title, 'held_on', t.held_on, 'parts', t.parts, 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'versions', t.versions,
           'copies', t.copies, 'created_at', t.created_at) order by t.created_at desc), '[]')
    from public.gx_tests t where t.owner = (select auth.uid());
$$;

-- the papers of one test, in the shape bank-paper.js (BP) reads; the owner only (an admin may look too)
create or replace function public.gx_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare t public.gx_tests; a public.gx_accounts;
begin
  select * into t from public.gx_tests where id = p_id;
  if t.id is null or (t.owner is distinct from (select auth.uid()) and not coalesce(public.is_admin(), false)) then raise exception 'no such test'; end if;
  select * into a from public.gx_accounts where profile_id = t.owner;
  return jsonb_build_object('brand', jsonb_build_object('school', a.school),
    'exam', jsonb_build_object('id', 'G' || t.id, 'title', t.title, 'held_on', t.held_on, 'created_at', t.created_at, 'parts', t.parts, 'lang', t.lang, 'versions', t.versions, 'copies', t.copies, 'b1', t.b1, 'b2', t.b2),
    'booklets', (select jsonb_agg(jsonb_build_object('no', b.no, 'version', b.no, 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'parts', t.parts, 'items', b.items,
                   'students', (select count(*) from public.gx_sheets s where s.test_id = t.id and s.booklet_no = b.no)) order by b.no) from public.gx_booklets b where b.test_id = t.id),
    'sheets', (select jsonb_agg(jsonb_build_object('code', s.code, 'seat', s.seat, 'booklet', s.booklet_no, 'name', '', 'class', '', 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'parts', t.parts, 'certs', '{}'::jsonb) order by s.seat)
                 from public.gx_sheets s where s.test_id = t.id));
end $$;

-- ===== admins (bank.html#guests) =====
create or replace function public.gx_admin()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  return jsonb_build_object('settings', (select jsonb_object_agg(key, value) from public.gx_settings),
    'accounts', coalesce((select jsonb_agg(jsonb_build_object('id', a.profile_id, 'full_name', a.full_name, 'school', a.school, 'region', a.region, 'phone', a.phone,
        'email', (select u.email from auth.users u where u.id = a.profile_id), 'status', a.status, 'credits', a.credits, 'note', a.note, 'created_at', a.created_at,
        'tests', (select count(*) from public.gx_tests t where t.owner = a.profile_id), 'used', (select coalesce(-sum(delta), 0) from public.gx_ledger l where l.profile_id = a.profile_id and l.kind = 'test'),
        'paid', (select coalesce(sum(amount), 0) from public.gx_ledger l where l.profile_id = a.profile_id and l.kind = 'topup'),
        'last', (select max(created_at) from public.gx_tests t where t.owner = a.profile_id)) order by a.status = 'waiting' desc, a.created_at desc) from public.gx_accounts a), '[]'));
end $$;
create or replace function public.gx_admin_history(p_profile uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  return jsonb_build_object(
    'ledger', coalesce((select jsonb_agg(jsonb_build_object('delta', l.delta, 'kind', l.kind, 'amount', l.amount, 'note', l.note, 'test', l.test_id, 'at', l.done_at, 'by', p.full_name) order by l.done_at desc)
                         from public.gx_ledger l left join public.profiles p on p.id = l.done_by where l.profile_id = p_profile), '[]'),
    'tests', coalesce((select jsonb_agg(jsonb_build_object('id', t.id, 'title', t.title, 'held_on', t.held_on, 'parts', t.parts, 'b1', t.b1, 'b2', t.b2, 'lang', t.lang, 'copies', t.copies, 'created_at', t.created_at) order by t.created_at desc)
                        from public.gx_tests t where t.owner = p_profile), '[]'));
end $$;
-- approve (the free trial booklets are given once), block, or back to waiting; the note is for admins only
create or replace function public.gx_admin_set(p_profile uuid, p_status text, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare tr int := public.gx_set_int('trial');
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_status not in ('waiting', 'approved', 'blocked') then raise exception 'unknown status'; end if;
  update public.gx_accounts set status = p_status, note = nullif(left(trim(coalesce(p_note, note, '')), 300), ''), decided_at = now(), decided_by = (select auth.uid()) where profile_id = p_profile;
  if not found then raise exception 'no such account'; end if;
  if p_status = 'approved' and tr > 0 and not exists (select 1 from public.gx_ledger where profile_id = p_profile and kind = 'trial') then
    update public.gx_accounts set credits = credits + tr where profile_id = p_profile;
    insert into public.gx_ledger (profile_id, delta, kind, note) values (p_profile, tr, 'trial', 'Free trial');
  end if;
end $$;
-- booklets added after a payment (p_amount = so'm received) or a correction (p_amount null, p_booklets may be negative)
create or replace function public.gx_admin_topup(p_profile uuid, p_booklets int, p_amount int default null, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare c int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_booklets is null or p_booklets = 0 or abs(p_booklets) > 10000 then raise exception 'booklets 1-10000'; end if;
  if p_amount is not null and (p_amount < 0 or p_booklets < 0) then raise exception 'a payment adds booklets'; end if;
  update public.gx_accounts set credits = credits + p_booklets where profile_id = p_profile and credits + p_booklets >= 0 returning credits into c;
  if c is null then raise exception 'not enough booklets'; end if;
  insert into public.gx_ledger (profile_id, delta, kind, amount, note) values (p_profile, p_booklets, case when p_amount is null then 'fix' else 'topup' end, p_amount, nullif(left(trim(coalesce(p_note, '')), 300), ''));
  return c;
end $$;
create or replace function public.gx_admin_settings(p_trial int, p_per_day int, p_max_copies int, p_pay_text text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_trial not between 0 and 1000 or p_per_day not between 1 and 100 or p_max_copies not between 1 and 300 then raise exception 'numbers out of range'; end if;
  insert into public.gx_settings values ('trial', p_trial::text), ('per_day', p_per_day::text), ('max_copies', p_max_copies::text), ('pay_text', left(coalesce(p_pay_text, ''), 1000))
    on conflict (key) do update set value = excluded.value;
end $$;

do $$ declare f text; begin
  foreach f in array array['gx_me()', 'gx_register(text,text,text,text)', 'gx_options(text)', 'gx_make(text,date,text[],text,text,text,int,int)', 'gx_list()', 'gx_get(bigint)',
                           'gx_admin()', 'gx_admin_history(uuid)', 'gx_admin_set(uuid,text,text)', 'gx_admin_topup(uuid,int,int,text)', 'gx_admin_settings(int,int,int,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
  foreach f in array array['gx_set_int(text)', 'gx_ready(text)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f); end loop;
end $$;
