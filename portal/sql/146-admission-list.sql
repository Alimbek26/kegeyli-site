-- =====================================================================
-- 146: admission requests from the website form become one list in the portal (admission.html), administrators only.
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 01, 20 (notifications), 29 (cert_clean), 82 (abs_code, abs_today), 95.
-- Replaces menu_counts() of 95 (one more number, "admission"): after running 95 again, run this file again.
--
--  · Parents (no account) send the form on kegeyliqm.uz/admission/ → ik_send(). They get a code and can read nothing back.
--  · Administrators work through one function: ik_desk(action, req) with list | get | status | note | add | delete.
--  · This is only the school's own pre-registration. The official application goes through ariza.piima.uz.
--  · Notices (kind reg_adm_new, they also go to Telegram) carry the grade only, never a name or a phone number.
-- Pages read NO table here: every table is without rights, everything goes through the functions below.
-- =====================================================================

-- ---------- 1. tables ----------
create table if not exists public.ik_requests (
  id bigint generated always as identity primary key,
  code text not null unique check (code ~ '^[2-9A-HJ-NP-Z]{8}$'),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  student text not null check (char_length(student) between 3 and 100),
  phone text not null check (char_length(phone) between 9 and 16),
  grade int not null check (grade between 5 and 11),
  message text not null default '' check (char_length(message) <= 1000),
  lang text not null default 'kaa' check (lang in ('kaa', 'en', 'uz', 'ru')),
  source text not null default 'website' check (source in ('website', 'staff')),
  status text not null default 'new' check (status in ('new', 'contacted', 'review', 'accepted', 'rejected'))
);
create index if not exists ik_requests_new on public.ik_requests (status) where status = 'new';

-- what happened to a request: sent, status changes and staff notes, in one history that nobody can edit
create table if not exists public.ik_log (
  id bigint generated always as identity primary key,
  request_id bigint not null references public.ik_requests (id) on delete cascade,
  at timestamptz not null default now(),
  who uuid references public.profiles (id) on delete set null,
  who_name text not null default '',
  action text not null check (action in ('sent', 'added', 'status', 'note')),
  details text not null default ''
);
create index if not exists ik_log_request on public.ik_log (request_id, id);

-- how many requests a phone number sent today (the number is kept only as a hash, for two days)
create table if not exists public.ik_tries (
  day date not null,
  phone_hash text not null,
  n int not null default 0,
  primary key (day, phone_hash)
);

-- a deleted request leaves only this: which code, when and by whom (no name, no phone number)
create table if not exists public.ik_deleted (
  code text primary key,
  grade int not null,
  sent_at timestamptz not null,
  deleted_at timestamptz not null default now(),
  who uuid references public.profiles (id) on delete set null,
  who_name text not null default ''
);

alter table public.ik_deleted enable row level security;
alter table public.ik_requests enable row level security;
alter table public.ik_log enable row level security;
alter table public.ik_tries enable row level security;
revoke all on public.ik_requests, public.ik_log, public.ik_tries, public.ik_deleted from public, anon, authenticated;

-- ---------- 2. helpers ----------
create or replace function public.ik_json(r public.ik_requests) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('id', r.id, 'code', r.code, 'at', r.created_at, 'upd', r.updated_at, 'student', r.student, 'phone', r.phone,
    'grade', r.grade, 'message', r.message, 'lang', r.lang, 'source', r.source, 'status', r.status,
    'notes', (select count(*) from public.ik_log l where l.request_id = r.id and l.action = 'note'))
$$;

-- checks the fields and saves the request; used by the website form and by "add by hand"
create or replace function public.ik_insert(f jsonb, p_source text, p_who uuid, p_name text) returns jsonb
language plpgsql volatile set search_path = '' as $$
declare
  nm text := public.cert_clean(f ->> 'student', 100);
  ph text := left(regexp_replace(coalesce(f ->> 'phone', ''), '[^\d+]', '', 'g'), 16);
  msg text := public.cert_clean(f ->> 'message', 1000); lg text := coalesce(f ->> 'lang', 'kaa'); g int; c text; nid bigint;
begin
  if char_length(nm) < 3 or nm !~ '[[:alpha:]]' then return jsonb_build_object('ok', false, 'error', 'student'); end if;
  if char_length(regexp_replace(ph, '\D', '', 'g')) < 9 then return jsonb_build_object('ok', false, 'error', 'phone'); end if;
  if coalesce(f ->> 'grade', '') !~ '^(5|6|7|8|9|10|11)$' then return jsonb_build_object('ok', false, 'error', 'grade'); end if;
  g := (f ->> 'grade')::int;
  if lg not in ('kaa', 'en', 'uz', 'ru') then lg := 'kaa'; end if;
  loop
    c := public.abs_code(8);
    exit when not exists (select 1 from public.ik_requests where code = c);
  end loop;
  insert into public.ik_requests (code, student, phone, grade, message, lang, source) values (c, nm, ph, g, msg, lg, p_source) returning id into nid;
  insert into public.ik_log (request_id, who, who_name, action) values (nid, p_who, p_name, case p_source when 'staff' then 'added' else 'sent' end);
  return jsonb_build_object('ok', true, 'id', nid, 'code', c, 'grade', g);
end $$;
revoke all on function public.ik_json(public.ik_requests), public.ik_insert(jsonb, text, uuid, text) from public, anon, authenticated;

-- ---------- 3. the website form ----------
create or replace function public.ik_send(p_form jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  f jsonb := coalesce(p_form, '{}'::jsonb); today date := public.abs_today();
  h text := encode(sha256(convert_to(right(regexp_replace(coalesce(f ->> 'phone', ''), '\D', '', 'g'), 9), 'UTF8')), 'hex');
  mine int; total int; res jsonb;
begin
  if coalesce(f ->> 'website', '') <> '' then return jsonb_build_object('ok', true, 'code', 'XXXXXXXX'); end if;   -- filled in by robots only
  -- limits: 5 a day from one phone number (brothers and sisters), 300 a day in all
  perform pg_advisory_xact_lock(1460001);
  delete from public.ik_tries where day < today - 2;
  select coalesce(sum(n) filter (where phone_hash = h), 0), coalesce(sum(n), 0) into mine, total from public.ik_tries where day = today;
  if mine >= 5 or total >= 300 then return jsonb_build_object('ok', false, 'error', 'limit'); end if;
  res := public.ik_insert(f, 'website', null, '');
  if not (res ->> 'ok')::boolean then return res; end if;
  insert into public.ik_tries (day, phone_hash, n) values (today, h, 1) on conflict (day, phone_hash) do update set n = public.ik_tries.n + 1;
  insert into public.notifications (user_id, kind, title, body, link)
  select p.id, 'reg_adm_new', '🎒 ' || (res ->> 'grade') || '-klass: jańa qabıllaw arzası · new admission request', null, 'admission.html#a' || (res ->> 'id')
    from public.profiles p where p.role = 'admin';
  return jsonb_build_object('ok', true, 'code', res ->> 'code');
end $$;
revoke all on function public.ik_send(jsonb) from public;
grant execute on function public.ik_send(jsonb) to anon, authenticated;

-- ---------- 4. the administrators' list ----------
create or replace function public.ik_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); who text; r public.ik_requests; st text; tx text; res jsonb;
begin
  if me is null or not coalesce(public.is_admin(), false) then raise exception 'ik: no rights' using errcode = '42501'; end if;
  select coalesce(nullif(btrim(full_name), ''), 'admin') into who from public.profiles where id = me;

  if p_action = 'list' then
    return jsonb_build_object('ok', true, 'items', coalesce((select jsonb_agg(public.ik_json(x) order by x.id desc) from public.ik_requests x), '[]'::jsonb));
  elsif p_action = 'add' then
    return public.ik_insert(q, 'staff', me, who);
  end if;

  if coalesce(q ->> 'id', '') ~ '^\d{1,15}$' then select * into r from public.ik_requests where id = (q ->> 'id')::bigint for update; end if;
  if r.id is null then return jsonb_build_object('ok', false, 'error', 'found'); end if;

  if p_action = 'get' then
    null;
  elsif p_action = 'status' then
    st := q ->> 'status';
    if st is null or st not in ('new', 'contacted', 'review', 'accepted', 'rejected') then return jsonb_build_object('ok', false, 'error', 'status'); end if;
    if st <> r.status then
      insert into public.ik_log (request_id, who, who_name, action, details) values (r.id, me, who, 'status', r.status || '>' || st);
      update public.ik_requests set status = st, updated_at = now() where id = r.id returning * into r;
    end if;
  elsif p_action = 'note' then
    tx := public.cert_clean(q ->> 'text', 1000);
    if tx = '' then return jsonb_build_object('ok', false, 'error', 'note'); end if;
    insert into public.ik_log (request_id, who, who_name, action, details) values (r.id, me, who, 'note', tx);
    update public.ik_requests set updated_at = now() where id = r.id returning * into r;
  elsif p_action = 'delete' then
    insert into public.ik_deleted (code, grade, sent_at, who, who_name) values (r.code, r.grade, r.created_at, me, who);
    delete from public.ik_requests where id = r.id;
    delete from public.notifications where kind = 'reg_adm_new' and link = 'admission.html#a' || r.id;
    return jsonb_build_object('ok', true);
  else
    return jsonb_build_object('ok', false, 'error', 'action');
  end if;
  select jsonb_agg(jsonb_build_object('at', l.at, 'who', l.who_name, 'action', l.action, 'details', l.details) order by l.id desc) into res
    from public.ik_log l where l.request_id = r.id;
  return jsonb_build_object('ok', true, 'item', public.ik_json(r), 'log', coalesce(res, '[]'::jsonb));
end $$;
revoke all on function public.ik_desk(text, jsonb) from public, anon;
grant execute on function public.ik_desk(text, jsonb) to authenticated;

-- ---------- 5. the number in the portal menu (95 plus "admission") ----------
create or replace function public.menu_counts() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean; desk boolean; mine text[]; res jsonb;
begin
  if me is null or not coalesce(public.is_staff(), false) then return '{}'::jsonb; end if;
  adm := coalesce(public.is_admin(), false); desk := coalesce(public.cert_desk_admin(), false); mine := public.abs_my_classes();
  select jsonb_build_object(
    'absence', (select count(*) from public.abs_requests a where a.status = 'New' and (public.abs_admin() or a.class = any (mine))),
    'portfolio', (select count(*) from public.portfolio_items i where i.status = 'waiting'
                   and (i.confirmer_id = me or public.portfolio_staff(i.student_id))),
    'certs', case when desk then (select count(*) from public.issued_certs c
                   where c.status = 'Draft' and c.deleted_at is null and c.stamp_req_at is not null) else 0 end,
    'tests', (select count(*) from public.tp_questions q where q.status = 'draft'
                   and (adm or exists (select 1 from public.tp_reviewers r where r.profile_id = me and r.subject = q.subject))),
    'reports', (select count(*) from public.staff_reports r where r.status = 'submitted'
                   and r.author_id is distinct from me and (r.reviewer_id = me or adm)),
    'accounts', case when adm then (select count(*) from public.profiles p where p.role = 'pending') else 0 end,
    'admission', case when adm then (select count(*) from public.ik_requests k where k.status = 'new') else 0 end) into res;
  return res;
end $$;
revoke all on function public.menu_counts() from public, anon;
grant execute on function public.menu_counts() to authenticated;
