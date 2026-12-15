-- =====================================================================
-- 82: absence requests move into the portal (was: Google Sheet "Kegeyli QM – Absences" + Apps Script Absence.gs).
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 01, 06 (classes, teacher_classes), 20 (notifications), 29.
--
--  · Parents (no account) send a request from kegeyliqm.uz/absence/ → abs_report(); they follow the answer with
--    the private link → abs_status(ref, key). Nothing else is open to visitors.
--  · Class teachers (teacher_classes.role = 'head', this school year) see and answer the requests of their own
--    classes; the admin and the director see and answer all. One entry point: abs_desk(action, req), the same
--    actions as the old script (list, decide, note, setup), so the page changed little.
--  · A doctor's note is health information: the picture is kept in abs_notes (no rights for anybody), read only
--    through abs_desk('note') by the class teacher or an administrator, and every opening is written to abs_log.
--  · Notices (kind abs_new) carry the class only, never a name or a reason (they also go to Telegram).
-- Pages read NO table here: every table is without rights, everything goes through the functions below.
-- =====================================================================

-- ---------- 1. tables ----------
create table if not exists public.abs_requests (
  ref text primary key check (ref ~ '^AB-\d{4}-\d{4}$'),
  submitted timestamptz not null default now(),
  class text not null check (class ~ '^\d{1,2}-[A-Z]$'),
  student text not null check (char_length(student) between 3 and 80),
  parent text not null default '',
  relation text not null default '',
  phone text not null default '',
  type text not null check (type in ('sick', 'family', 'late', 'early', 'past', 'unknown')),
  from_day date not null,
  to_day date not null,
  days int not null check (days between 0 and 31),
  at_time text not null default '',
  reason text not null default '',
  status text not null default 'New' check (status in ('New', 'Approved', 'Rejected')),
  decided_by uuid references public.profiles (id) on delete set null,
  decided_name text not null default '',
  decided_at timestamptz,
  comment text not null default '',
  key text not null,
  parent_chat bigint,
  source text not null default 'Website' check (source in ('Website', 'Telegram', 'Teacher')),
  has_note boolean not null default false,
  check (to_day >= from_day)
);
create index if not exists abs_requests_class on public.abs_requests (class, from_day);
create index if not exists abs_requests_status on public.abs_requests (status) where status = 'New';

create table if not exists public.abs_notes (
  ref text primary key references public.abs_requests (ref) on delete cascade,
  mime text not null check (mime in ('image/jpeg', 'image/png', 'image/webp')),
  data bytea not null check (octet_length(data) <= 4194304)
);

create table if not exists public.abs_log (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  who uuid,
  who_name text not null default '',
  action text not null,
  ref text not null default '',
  details text not null default ''
);

-- how many requests a phone sent today (the phone is kept only as a hash)
create table if not exists public.abs_tries (
  day date not null,
  phone_hash text not null,
  n int not null default 0,
  primary key (day, phone_hash)
);

alter table public.abs_requests enable row level security;
alter table public.abs_notes enable row level security;
alter table public.abs_log enable row level security;
alter table public.abs_tries enable row level security;
revoke all on public.abs_requests, public.abs_notes, public.abs_log, public.abs_tries from anon, authenticated;

-- ---------- 2. helpers ----------
create or replace function public.abs_today() returns date
language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;

-- Monday–Saturday count (the school works six days)
create or replace function public.abs_school_days(a date, b date) returns int
language sql immutable set search_path = '' as $$
  select count(*)::int from generate_series(a, least(b, a + 400), interval '1 day') d where extract(dow from d) <> 0
$$;

create or replace function public.abs_code(n int) returns text
language plpgsql volatile set search_path = '' as $$
declare a text := '23456789ABCDEFGHJKLMNPQRSTUVWXYZ'; r text := ''; b bytea := uuid_send(gen_random_uuid());
begin
  for i in 0..(least(n, 16) - 1) loop r := r || substr(a, (get_byte(b, i) % 32) + 1, 1); end loop;
  return r;
end $$;

-- may the signed-in person see and answer every class?
create or replace function public.abs_admin() returns boolean
language sql stable security definer set search_path = '' as $$ select public.cert_desk_admin() $$;

-- classes (this school year) where the signed-in teacher is the class teacher
create or replace function public.abs_my_classes() returns text[]
language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(distinct c.name), '{}')
    from public.teacher_classes tc
    join public.classes c on c.id = tc.class_id
    join public.academic_years y on y.id = c.year_id and y.is_current
    join public.profiles p on p.id = tc.profile_id and p.role in ('teacher', 'admin')
   where tc.profile_id = (select auth.uid()) and tc.role = 'head'
$$;

create or replace function public.abs_can(p_class text) returns boolean
language sql stable security definer set search_path = '' as $$
  select public.is_staff() and (public.abs_admin() or p_class = any (public.abs_my_classes()))
$$;

create or replace function public.abs_json(r public.abs_requests) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('ref', r.ref, 'submitted', to_char(r.submitted at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI'),
    'cls', r.class, 'student', r.student, 'parent', r.parent, 'relation', r.relation, 'phone', r.phone, 'type', r.type,
    'from', r.from_day::text, 'to', r.to_day::text, 'days', r.days, 'time', r.at_time, 'reason', r.reason, 'status', r.status,
    'decidedBy', r.decided_name, 'decidedAt', coalesce(to_char(r.decided_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI'), ''),
    'comment', r.comment, 'pchat', r.parent_chat is not null, 'source', r.source, 'hasNote', r.has_note)
$$;

revoke all on function public.abs_today(), public.abs_school_days(date, date), public.abs_code(int), public.abs_admin(),
  public.abs_my_classes(), public.abs_can(text), public.abs_json(public.abs_requests) from public, anon, authenticated;

-- ---------- 3. the request itself (used by the website form now and by the Telegram bot later) ----------
-- p_internal is honoured only for the service role (the bot): {pchat, source}
create or replace function public.abs_report(p_form jsonb, p_internal jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  f jsonb := coalesce(p_form, '{}'::jsonb);
  svc boolean := coalesce(nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'role', current_setting('request.jwt.claim.role', true), '') = 'service_role';
  cls text := public.cert_clean(f ->> 'cls', 6); student text := public.cert_clean(f ->> 'student', 80);
  parent text := public.cert_clean(f ->> 'parent', 80); relation text := public.cert_clean(f ->> 'relation', 20);
  phone text := left(regexp_replace(coalesce(f ->> 'phone', ''), '[^\d+]', '', 'g'), 16);
  typ text := f ->> 'type'; d1 date; d2 date; days int; tm text := ''; reason text := public.cert_clean(f ->> 'reason', 400);
  photo text := coalesce(f ->> 'photo', ''); m text[]; img bytea; today date := public.abs_today();
  ph text; mine int; total int; ym text; seq int; nref text; nkey text; src text := 'Website'; pchat bigint;
begin
  if coalesce(f ->> 'website', '') <> '' then return jsonb_build_object('ok', true, 'ref', 'AB-0000-0000', 'key', 'x'); end if;   -- honeypot
  if cls !~ '^\d{1,2}-[A-Z]$' then return jsonb_build_object('ok', false, 'error', 'class'); end if;
  if char_length(student) < 3 then return jsonb_build_object('ok', false, 'error', 'student'); end if;
  if char_length(parent) < 3 then return jsonb_build_object('ok', false, 'error', 'parent'); end if;
  if char_length(regexp_replace(phone, '\D', '', 'g')) < 9 then return jsonb_build_object('ok', false, 'error', 'phone'); end if;
  if typ is null or typ not in ('sick', 'family', 'late', 'early', 'past') then return jsonb_build_object('ok', false, 'error', 'type'); end if;
  begin
    d1 := left(f ->> 'from', 10)::date; d2 := left(coalesce(nullif(f ->> 'to', ''), f ->> 'from'), 10)::date;
  exception when others then return jsonb_build_object('ok', false, 'error', 'dates'); end;
  if d1 is null or d2 is null or d2 < d1 or d1 < today - 60 or d1 > today + 60 then return jsonb_build_object('ok', false, 'error', 'dates'); end if;
  days := public.abs_school_days(d1, d2);
  if days > 30 then return jsonb_build_object('ok', false, 'error', 'dates'); end if;
  if typ in ('late', 'early') then tm := left(public.cert_clean(f ->> 'time', 5), 5); end if;
  if char_length(reason) < 3 then return jsonb_build_object('ok', false, 'error', 'reason'); end if;
  if photo <> '' then
    m := regexp_match(photo, '^data:(image/(?:jpeg|png|webp));base64,(.+)$');
    if m is not null then
      begin img := decode(m[2], 'base64'); exception when others then img := null; end;
      if img is not null and octet_length(img) > 4194304 then img := null; end if;
    end if;
  end if;
  if typ = 'sick' and days >= 3 and img is null then return jsonb_build_object('ok', false, 'error', 'note'); end if;
  if svc then
    if p_internal ->> 'source' in ('Telegram', 'Teacher') then src := p_internal ->> 'source'; end if;
    pchat := nullif(p_internal ->> 'pchat', '')::bigint;
  end if;

  -- limits: 6 a day from one phone, 400 a day in all
  ph := encode(sha256(convert_to(phone, 'UTF8')), 'hex');
  delete from public.abs_tries where day < today - 2;
  select coalesce(sum(n) filter (where phone_hash = ph), 0), coalesce(sum(n), 0) into mine, total from public.abs_tries where day = today;
  if mine >= 6 or total >= 400 then return jsonb_build_object('ok', false, 'error', 'limit'); end if;
  insert into public.abs_tries (day, phone_hash, n) values (today, ph, 1) on conflict (day, phone_hash) do update set n = public.abs_tries.n + 1;

  perform pg_advisory_xact_lock(820001);
  ym := to_char(now() at time zone 'Asia/Tashkent', 'YYMM');
  select coalesce(max(right(ref, 4)::int), 0) + 1 into seq from public.abs_requests where ref like 'AB-' || ym || '-%';
  nref := 'AB-' || ym || '-' || lpad(seq::text, 4, '0'); nkey := public.abs_code(8);
  insert into public.abs_requests (ref, class, student, parent, relation, phone, type, from_day, to_day, days, at_time, reason, key, parent_chat, source, has_note)
  values (nref, cls, student, parent, relation, phone, typ, d1, d2, days, tm, reason, nkey, pchat, src, img is not null);
  if img is not null then insert into public.abs_notes (ref, mime, data) values (nref, m[1], img); end if;
  insert into public.abs_log (who_name, action, ref, details) values ('parent', 'Absence reported', nref, cls || ' · ' || typ);

  -- tell the class teacher (or, when the class has none with an account, the admins); class only, no name
  insert into public.notifications (user_id, kind, title, body, link)
  select x.id, 'abs_new', '📝 ' || cls || ': jańa kelmew arzası · new absence request', null, 'absence-desk.html#' || nref
    from (select distinct tc.profile_id as id
            from public.teacher_classes tc join public.classes c on c.id = tc.class_id
            join public.academic_years y on y.id = c.year_id and y.is_current
           where c.name = cls and tc.role = 'head') x
  union all
  select p.id, 'abs_new', '📝 ' || cls || ': jańa kelmew arzası · new absence request', null, 'absence-desk.html#' || nref
    from public.profiles p
   where p.role = 'admin' and not exists (select 1 from public.teacher_classes tc join public.classes c on c.id = tc.class_id
            join public.academic_years y on y.id = c.year_id and y.is_current where c.name = cls and tc.role = 'head');
  return jsonb_build_object('ok', true, 'ref', nref, 'key', nkey, 'days', days);
end $$;
revoke all on function public.abs_report(jsonb, jsonb) from public;
grant execute on function public.abs_report(jsonb, jsonb) to anon, authenticated, service_role;

-- the parent's private link: reference + key
create or replace function public.abs_status(p_ref text, p_key text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare r public.abs_requests;
begin
  select * into r from public.abs_requests where ref = upper(btrim(coalesce(p_ref, '')));
  if r.ref is null or coalesce(p_key, '') = '' or upper(r.key) <> upper(btrim(p_key)) then return jsonb_build_object('ok', true, 'found', false); end if;
  return jsonb_build_object('ok', true, 'found', true, 'req', jsonb_build_object('ref', r.ref, 'cls', r.class, 'student', r.student, 'type', r.type,
    'from', r.from_day::text, 'to', r.to_day::text, 'days', r.days, 'time', r.at_time, 'status', r.status,
    'decidedAt', coalesce(to_char(r.decided_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI'), ''), 'comment', r.comment,
    'submitted', to_char(r.submitted at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI')));
end $$;
revoke all on function public.abs_status(text, text) from public;
grant execute on function public.abs_status(text, text) to anon, authenticated;

-- ---------- 4. the staff desk ----------
create or replace function public.abs_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb);
  who text; adm boolean; mine text[]; r public.abs_requests; st text; cm text; n public.abs_notes; items jsonb; heads jsonb;
begin
  if me is null or not public.is_staff() then return jsonb_build_object('ok', false, 'error', 'signed_out'); end if;
  select coalesce(nullif(btrim(full_name), ''), 'user') into who from public.profiles where id = me;
  adm := public.abs_admin(); mine := public.abs_my_classes();

  if p_action = 'list' then
    select coalesce(jsonb_agg(public.abs_json(a) order by a.submitted desc), '[]'::jsonb) into items
      from public.abs_requests a where adm or a.class = any (mine);
    return jsonb_build_object('ok', true, 'items', items, 'classes', case when adm then null else to_jsonb(mine) end,
      'me', who, 'role', case when adm then 'admin' else 'teacher' end,
      'tg', exists (select 1 from public.telegram_links t where t.profile_id = me));

  elsif p_action = 'decide' then
    st := q ->> 'status'; cm := public.cert_clean(q ->> 'comment', 300);
    if st is null or st not in ('Approved', 'Rejected') then return jsonb_build_object('ok', false, 'error', 'status'); end if;
    select * into r from public.abs_requests where ref = upper(coalesce(q ->> 'ref', '')) for update;
    if r.ref is null then return jsonb_build_object('ok', false, 'error', 'Not found'); end if;
    if not public.abs_can(r.class) then return jsonb_build_object('ok', false, 'error', 'Only the class teacher or an administrator can answer this request'); end if;
    if st = 'Rejected' and char_length(cm) < 3 then return jsonb_build_object('ok', false, 'error', 'comment'); end if;
    update public.abs_requests set status = st, decided_by = me, decided_name = who, decided_at = now(), comment = cm where ref = r.ref;
    insert into public.abs_log (who, who_name, action, ref, details) values (me, who, 'Absence ' || lower(st), r.ref, left(cm, 120));
    return jsonb_build_object('ok', true, 'ref', r.ref, 'status', st);

  elsif p_action = 'note' then
    select * into r from public.abs_requests where ref = upper(coalesce(q ->> 'ref', ''));
    if r.ref is null then return jsonb_build_object('ok', false, 'error', 'Not found'); end if;
    if not public.abs_can(r.class) then return jsonb_build_object('ok', false, 'error', 'Not your class'); end if;
    select * into n from public.abs_notes where ref = r.ref;
    if n.ref is null then return jsonb_build_object('ok', false, 'error', 'No note'); end if;
    insert into public.abs_log (who, who_name, action, ref) values (me, who, 'Opened doctor''s note', r.ref);
    return jsonb_build_object('ok', true, 'data', 'data:' || n.mime || ';base64,' || translate(encode(n.data, 'base64'), E'\n', ''));

  elsif p_action = 'setup' then   -- administrators: which class has a class teacher with a portal account
    if not adm then return jsonb_build_object('ok', false, 'error', 'Only an administrator can do this'); end if;
    select coalesce(jsonb_object_agg(x.name, x.who), '{}'::jsonb) into heads from (
      select c.name, jsonb_agg(jsonb_build_object('name', p.full_name, 'tg', exists (select 1 from public.telegram_links t where t.profile_id = p.id)) order by p.full_name) as who
        from public.teacher_classes tc join public.classes c on c.id = tc.class_id
        join public.academic_years y on y.id = c.year_id and y.is_current
        join public.profiles p on p.id = tc.profile_id
       where tc.role = 'head' group by c.name) x;
    return jsonb_build_object('ok', true, 'heads', heads);
  end if;
  return jsonb_build_object('ok', false, 'error', 'Unknown action');
end $$;
revoke all on function public.abs_desk(text, jsonb) from public, anon;
grant execute on function public.abs_desk(text, jsonb) to authenticated;
