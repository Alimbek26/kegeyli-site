-- =====================================================================
-- Kegeyli portal · 29: certificate desk moves into the portal (7 Dec 2026)
-- Run after 01–28. Safe to run again. Never drops data.
--
-- Until now the desk (kegeyliqm.uz/cert-desk/) kept its register in the Google Sheet
-- "Kegeyli QM – Certificate Register" through Apps Script, with its own usernames and passwords.
-- From now on:
--   * register  = table issued_certs (school certificates KQM-YYYY-NNNN that the school prints, signs and stamps)
--   * sign-in   = the portal account. Every teacher/admin can make, print and fix drafts.
--                 Confirming, cancelling, revoking, the activity log and the certificate texts are for
--                 "desk admins": portal admins and the director (teachers.task_level = 'director').
--   * verify    = cert_verify(id, code): the only thing anonymous visitors can call. Same answers as before.
-- The tables are closed to direct access: the page talks only to cert_desk(action, req), which checks the rules.
-- Stamp photos go to Cloudflare R2 (public files, purpose "cert-stamps", through the portal's "files" function),
-- so they do not use the Supabase storage quota. Only desk admins confirm, so only they attach photos.
-- Guessing protection: after 10 wrong check codes for one number within an hour, it answers "locked" for that hour.
-- A teacher can cancel their own draft (a mistake before stamping); numbers are never reused.
-- =====================================================================

-- ---------- 1. tables ----------
create table if not exists public.issued_certs (
  id text primary key check (id ~ '^KQM-\d{4}-\d{4}$'),
  name text not null check (length(name) between 1 and 120),
  cls text not null default '',
  type text not null default 'Other'
    check (type in ('Achievement','Participation','Test result','Olympiad','University admission','Leadership','Other')),
  reason text not null default '',
  issue_date date not null default current_date,
  issued_by text not null default '',
  status text not null default 'Draft' check (status in ('Draft','Valid','Cancelled','Revoked')),
  pub boolean not null default false,
  notes text not null default '',            -- internal, never shown on the website
  code text not null check (code ~ '^[2-9A-HJ-NP-Z]{4}$'),
  lang text not null default 'kaa',
  tpl text not null default '',
  created_at timestamptz not null default now(),
  created_by uuid references public.profiles(id) on delete set null,
  created_by_name text not null default '',
  stamped_at timestamptz,
  confirmed_by text not null default '',
  confirmed_by_uid uuid references public.profiles(id) on delete set null,
  photo text not null default '',            -- public URL of the stamp photo in Cloudflare R2
  status_note text not null default ''
);
create index if not exists issued_certs_created on public.issued_certs (created_at desc);

create table if not exists public.issued_cert_log (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  who text not null default '',
  who_uid uuid,
  action text not null,
  cert_id text not null default '',
  details text not null default ''
);

create table if not exists public.issued_cert_config (
  id int primary key default 1 check (id = 1),
  texts jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
insert into public.issued_cert_config (id) values (1) on conflict do nothing;

-- wrong check codes typed on the verify page (kept one day)
create table if not exists public.issued_cert_tries (
  cert_id text not null,
  at timestamptz not null default now()
);
create index if not exists issued_cert_tries_id on public.issued_cert_tries (cert_id, at);

alter table public.issued_certs enable row level security;
alter table public.issued_cert_log enable row level security;
alter table public.issued_cert_config enable row level security;
alter table public.issued_cert_tries enable row level security;
revoke all on public.issued_certs, public.issued_cert_log, public.issued_cert_config, public.issued_cert_tries from anon, authenticated;

-- ---------- 2. who may do what ----------
create or replace function public.cert_desk_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'admin')
      or exists (select 1 from public.teachers t join public.profiles p on p.id = t.profile_id
                 where t.profile_id = (select auth.uid()) and t.task_level = 'director' and p.role in ('teacher','admin'))
$$;
revoke all on function public.cert_desk_admin() from public, anon;
grant execute on function public.cert_desk_admin() to authenticated;

-- ---------- 3. helpers ----------
create or replace function public.cert_clean(s text, n int) returns text
language sql immutable set search_path = '' as $$
  select left(btrim(regexp_replace(regexp_replace(coalesce(s, ''), '[\x00-\x1f]', ' ', 'g'), '^[=+\-@]+', '')), n)
$$;
revoke all on function public.cert_clean(text, int) from public, anon, authenticated;

create or replace function public.cert_code() returns text
language plpgsql volatile set search_path = '' as $$
declare a text := '23456789ABCDEFGHJKLMNPQRSTUVWXYZ'; r text := ''; b bytea := uuid_send(gen_random_uuid());   -- 16 random bytes, no extension needed
begin
  for i in 0..3 loop r := r || substr(a, (get_byte(b, i) % 32) + 1, 1); end loop;
  return r;
end $$;
revoke all on function public.cert_code() from public, anon, authenticated;

create or replace function public.cert_photo_url(p text) returns text
language sql stable set search_path = '' as $$
  select case when coalesce(p, '') ~ '^https://' then p else '' end
$$;
revoke all on function public.cert_photo_url(text) from public, anon, authenticated;

-- One row in the shape the desk page already uses (same keys as the old Apps Script)
create or replace function public.cert_json(c public.issued_certs) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object(
    'id', c.id, 'name', c.name, 'cls', c.cls, 'type', c.type, 'reason', c.reason,
    'date', to_char(c.issue_date, 'YYYY-MM-DD'), 'by', c.issued_by, 'status', c.status, 'pub', c.pub,
    'notes', c.notes, 'code', c.code, 'lang', c.lang, 'tpl', c.tpl,
    'created', to_char(c.created_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI'),
    'createdBy', c.created_by_name,
    'stamped', coalesce(to_char(c.stamped_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI'), ''),
    'confirmedBy', c.confirmed_by, 'photo', public.cert_photo_url(c.photo), 'note', c.status_note,
    'noteDate', coalesce(substring(c.status_note from '\d{4}-\d{2}-\d{2}'), ''),
    'mine', c.created_by is not distinct from (select auth.uid()))
$$;
revoke all on function public.cert_json(public.issued_certs) from public, anon, authenticated;

create or replace function public.cert_log(p_who text, p_action text, p_id text, p_details text) returns void
language sql volatile set search_path = '' as $$
  insert into public.issued_cert_log (who, who_uid, action, cert_id, details)
  values (coalesce(p_who, ''), (select auth.uid()), p_action, coalesce(p_id, ''), public.cert_clean(p_details, 300))
$$;
revoke all on function public.cert_log(text, text, text, text) from public, anon, authenticated;

-- ---------- 4. the desk: one entry point, same actions as the old Apps Script ----------
create or replace function public.cert_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid());
  who text; adm boolean; c public.issued_certs; r jsonb := coalesce(p_req, '{}'::jsonb);
  types text[] := array['Achievement','Participation','Test result','Olympiad','University admission','Leadership','Other'];
  keys text[] := array['school','region','title','leadTop','leadBot','cls','date','place','no','code','verify','seal','dirRole','dirName','cslRole','cslName',
                       'sub_Achievement','sub_Participation','sub_Test result','sub_Olympiad','sub_University admission','sub_Leadership','sub_Other'];
  yr int; nxt int; x jsonb; pf public.files; purl text; out jsonb := '[]'::jsonb; nid text; ncode text; i int := 0; k text; l text; t jsonb; v jsonb; tv text;
begin
  if me is null or not public.is_staff() then return jsonb_build_object('ok', false, 'error', 'signed_out'); end if;
  select coalesce(nullif(btrim(full_name), ''), 'user') into who from public.profiles where id = me;
  adm := public.cert_desk_admin();
  if p_action in ('confirm','revoke','setConfig','log') and not adm then
    return jsonb_build_object('ok', false, 'error', 'Only an administrator can do this');
  end if;

  if p_action = 'ping' then
    return jsonb_build_object('ok', true, 'types', to_jsonb(types), 'issuers', '["Alimbek Jumamuratov","Director"]'::jsonb,
                              'user', who, 'role', case when adm then 'admin' else 'teacher' end);

  elsif p_action = 'issue' then
    if coalesce(jsonb_typeof(r->'certs'), '') <> 'array' or jsonb_array_length(r->'certs') not between 1 and 200 then
      return jsonb_build_object('ok', false, 'error', 'Send 1–200 certificates');
    end if;
    perform pg_advisory_xact_lock(hashtext('issued_certs_numbers'));
    yr := extract(year from now() at time zone 'Asia/Tashkent')::int;
    select coalesce(max(substring(id from 10 for 4)::int), 0) into nxt from public.issued_certs where id like 'KQM-' || yr || '-%';
    for x in select * from jsonb_array_elements(r->'certs') loop
      i := i + 1;
      if public.cert_clean(x->>'name', 120) = '' then
        raise exception 'Row %: name is empty', i;
      end if;
      nxt := nxt + 1;
      if nxt > 9999 then raise exception 'No numbers left this year'; end if;
      nid := 'KQM-' || yr || '-' || lpad(nxt::text, 4, '0'); ncode := public.cert_code();
      insert into public.issued_certs (id, name, cls, type, reason, issue_date, issued_by, status, pub, notes, code, lang, tpl, created_by, created_by_name)
      values (nid, public.cert_clean(x->>'name', 120), public.cert_clean(x->>'cls', 10),
              case when (x->>'type') = any(types) then x->>'type' else 'Other' end,
              public.cert_clean(x->>'reason', 500),
              case when (x->>'date') ~ '^\d{4}-\d{2}-\d{2}$' then (x->>'date')::date else (now() at time zone 'Asia/Tashkent')::date end,
              coalesce(nullif(public.cert_clean(x->>'by', 60), ''), 'Alimbek Jumamuratov'), 'Draft', false,
              public.cert_clean(x->>'notes', 300), ncode, public.cert_clean(x->>'lang', 5), public.cert_clean(x->>'tpl', 200), me, who);
      perform public.cert_log(who, 'Draft made', nid, x->>'name');
      out := out || jsonb_build_object('id', nid, 'code', ncode, 'name', public.cert_clean(x->>'name', 120),
                                       'url', 'https://kegeyliqm.uz/verify/?id=' || nid || '&c=' || ncode);
    end loop;
    return jsonb_build_object('ok', true, 'certs', out);

  elsif p_action = 'list' then
    return jsonb_build_object('ok', true, 'certs',
      coalesce((select jsonb_agg(public.cert_json(q) order by q.created_at desc, q.id desc) from public.issued_certs q), '[]'::jsonb));

  elsif p_action = 'get' then
    select * into c from public.issued_certs where id = upper(regexp_replace(coalesce(r->>'id', ''), '\s', '', 'g'));
    if not found then return jsonb_build_object('ok', false, 'error', 'Not found'); end if;
    return jsonb_build_object('ok', true, 'cert', public.cert_json(c));

  elsif p_action in ('confirm','cancel','revoke','edit') then
    select * into c from public.issued_certs where id = upper(regexp_replace(coalesce(r->>'id', ''), '\s', '', 'g')) for update;
    if not found then return jsonb_build_object('ok', false, 'error', 'Not found'); end if;

    if p_action = 'confirm' then
      if c.status <> 'Draft' then return jsonb_build_object('ok', false, 'error', 'Only a draft can be confirmed (this one is ' || c.status || ')'); end if;
      if coalesce(r->>'code', '') <> '' and upper(regexp_replace(r->>'code', '[^A-Za-z0-9]', '', 'g')) <> c.code then
        return jsonb_build_object('ok', false, 'error', 'Check code does not match this certificate');
      end if;
      purl := '';
      if coalesce(r->>'photo_file', '') <> '' then   -- the photo was uploaded to R2 by this admin, for this certificate
        select * into pf from public.files f where f.id::text = r->>'photo_file' and f.owner_id = me
          and f.purpose = 'cert-stamps' and f.visibility = 'public' and f.status = 'ready';
        if not found or coalesce(r->>'photo_url', '') !~ '^https://[A-Za-z0-9.-]+/' or right(r->>'photo_url', length(pf.key) + 1) <> '/' || pf.key then
          return jsonb_build_object('ok', false, 'error', 'Photo upload failed, try again');
        end if;
        purl := r->>'photo_url';
      end if;
      update public.issued_certs set status = 'Valid', pub = coalesce((r->>'pub')::boolean, true), stamped_at = now(),
        confirmed_by = coalesce(nullif(public.cert_clean(r->>'by', 60), ''), who), confirmed_by_uid = me,
        photo = coalesce(nullif(purl, ''), photo)
      where id = c.id returning * into c;
      perform public.cert_log(who, 'Confirmed stamped', c.id, case when c.photo <> '' then 'with photo' else 'no photo' end || case when c.pub then '' else ', hidden' end);

    elsif p_action = 'cancel' then
      if c.status <> 'Draft' then return jsonb_build_object('ok', false, 'error', 'Only a draft can be cancelled. Use Revoke for a valid certificate.'); end if;
      if not adm and c.created_by is distinct from me then
        return jsonb_build_object('ok', false, 'error', 'You can cancel only the drafts you made');
      end if;
      update public.issued_certs set status = 'Cancelled', pub = false,
        status_note = 'Cancelled ' || to_char(now() at time zone 'Asia/Tashkent', 'YYYY-MM-DD') || coalesce(nullif(': ' || public.cert_clean(r->>'reason', 200), ': '), '')
      where id = c.id returning * into c;
      perform public.cert_log(who, 'Cancelled', c.id, r->>'reason');

    elsif p_action = 'revoke' then
      if c.status <> 'Valid' then return jsonb_build_object('ok', false, 'error', 'Only a valid certificate can be revoked'); end if;
      if length(btrim(coalesce(r->>'reason', ''))) < 3 then return jsonb_build_object('ok', false, 'error', 'Write the reason for revoking'); end if;
      update public.issued_certs set status = 'Revoked',
        status_note = 'Revoked ' || to_char(now() at time zone 'Asia/Tashkent', 'YYYY-MM-DD') || ': ' || public.cert_clean(r->>'reason', 200)
      where id = c.id returning * into c;
      perform public.cert_log(who, 'Revoked', c.id, r->>'reason');

    else -- edit
      if c.status <> 'Draft' then return jsonb_build_object('ok', false, 'error', 'Only a draft can be edited. A stamped certificate must be revoked and made again.'); end if;
      if not adm and c.created_by is distinct from me then
        return jsonb_build_object('ok', false, 'error', 'You can edit only the drafts you made');
      end if;
      x := coalesce(r->'cert', '{}'::jsonb);
      if jsonb_typeof(x) <> 'object' then x := '{}'::jsonb; end if;
      update public.issued_certs set
        name = coalesce(nullif(public.cert_clean(x->>'name', 120), ''), name),
        cls = case when x ? 'cls' then public.cert_clean(x->>'cls', 10) else cls end,
        type = case when (x->>'type') = any(types) then x->>'type' else type end,
        reason = case when x ? 'reason' then public.cert_clean(x->>'reason', 500) else reason end,
        issue_date = case when (x->>'date') ~ '^\d{4}-\d{2}-\d{2}$' then (x->>'date')::date else issue_date end,
        issued_by = coalesce(nullif(public.cert_clean(x->>'by', 60), ''), issued_by),
        notes = case when x ? 'notes' then public.cert_clean(x->>'notes', 300) else notes end,
        lang = coalesce(nullif(public.cert_clean(x->>'lang', 5), ''), lang),
        tpl = coalesce(nullif(public.cert_clean(x->>'tpl', 200), ''), tpl)
      where id = c.id returning * into c;
      perform public.cert_log(who, 'Draft edited', c.id, (select string_agg(k2, ', ') from jsonb_object_keys(x) k2));
    end if;
    return jsonb_build_object('ok', true, 'cert', public.cert_json(c));

  elsif p_action = 'getConfig' then
    return jsonb_build_object('ok', true, 'texts', (select texts from public.issued_cert_config where id = 1));

  elsif p_action = 'setConfig' then
    t := '{}'::jsonb;
    for k in select * from jsonb_object_keys(coalesce(r->'texts', '{}'::jsonb)) loop
      continue when not (k = any(keys));
      v := '{}'::jsonb;
      foreach l in array array['kaa','en','uz','ru'] loop
        tv := public.cert_clean(r->'texts'->k->>l, 140);
        if tv <> '' then v := v || jsonb_build_object(l, tv); end if;
      end loop;
      if v <> '{}'::jsonb then t := t || jsonb_build_object(k, v); end if;
    end loop;
    update public.issued_cert_config set texts = t, updated_at = now() where id = 1;
    perform public.cert_log(who, 'Texts changed', '', (select string_agg(k2, ', ') from jsonb_object_keys(t) k2));
    return jsonb_build_object('ok', true, 'texts', t);

  elsif p_action = 'log' then
    return jsonb_build_object('ok', true, 'log', coalesce((select jsonb_agg(jsonb_build_object(
      't', to_char(g.at at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI'), 'u', g.who, 'a', g.action, 'id', g.cert_id, 'd', g.details) order by g.id desc)
      from (select * from public.issued_cert_log order by id desc limit 400) g), '[]'::jsonb));
  end if;
  return jsonb_build_object('ok', false, 'error', 'unknown_action');
exception when raise_exception then
  return jsonb_build_object('ok', false, 'error', sqlerrm);
end $$;
revoke all on function public.cert_desk(text, jsonb) from public, anon;
grant execute on function public.cert_desk(text, jsonb) to authenticated;

-- ---------- 5. public check (the verify page): only public fields ----------
create or replace function public.cert_verify(p_id text, p_code text default '') returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare v_id text := upper(regexp_replace(replace(replace(coalesce(p_id, ''), '–', '-'), '—', '-'), '\s', '', 'g'));
        c public.issued_certs; res jsonb;
begin
  if v_id !~ '^KQM-\d{4}-\d{4}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into c from public.issued_certs q where q.id = v_id;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound', 'id', v_id); end if;
  if c.status = 'Draft' then return jsonb_build_object('ok', true, 'status', 'draft', 'id', v_id); end if;
  if c.status = 'Cancelled' then return jsonb_build_object('ok', true, 'status', 'cancelled', 'id', v_id); end if;
  if not c.pub then return jsonb_build_object('ok', true, 'status', 'private', 'id', v_id); end if;
  if coalesce(p_code, '') = '' then return jsonb_build_object('ok', true, 'status', 'needcode', 'id', v_id); end if;
  if (select count(*) from public.issued_cert_tries t where t.cert_id = v_id and t.at > now() - interval '1 hour') >= 10 then
    return jsonb_build_object('ok', true, 'status', 'locked', 'id', v_id);
  end if;
  if upper(regexp_replace(p_code, '[^A-Za-z0-9]', '', 'g')) <> c.code then
    insert into public.issued_cert_tries (cert_id) values (v_id);
    delete from public.issued_cert_tries t where t.at < now() - interval '1 day';
    return jsonb_build_object('ok', true, 'status', 'badcode', 'id', v_id);
  end if;
  res := jsonb_build_object('id', v_id, 'name', c.name, 'type', c.type, 'reason', c.reason,
    'date', to_char(c.issue_date, 'YYYY-MM-DD'), 'lang', c.lang,
    'stamped', coalesce(to_char(c.stamped_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD'), ''));
  if c.status = 'Revoked' then
    res := res || jsonb_build_object('revoked', coalesce(substring(c.status_note from '\d{4}-\d{2}-\d{2}'), ''));
  elsif c.photo <> '' then
    res := res || jsonb_build_object('photo', public.cert_photo_url(c.photo));
  end if;
  return jsonb_build_object('ok', true, 'status', case when c.status = 'Valid' then 'valid' else 'revoked' end, 'id', v_id, 'cert', res);
end $$;
revoke all on function public.cert_verify(text, text) from public;
grant execute on function public.cert_verify(text, text) to anon, authenticated;

-- ---------- 6. stamp photos: Cloudflare R2, not Supabase Storage ----------
-- An early version of this file made a Supabase bucket "cert-stamps"; it is not used. Uploads into it are closed.
drop policy if exists "desk admins upload stamp photos" on storage.objects;
