-- 154: Two-factor login, part 2: the 6-digit code can also come by Telegram (free; SMS needs a paid Supabase plan). Needs 153. Safe to run twice.
--   * An admin who connected Telegram (telegram_links) presses "Send the code to Telegram" on mfa.html → cp_tg_send() makes a code
--     (only its sha256 is kept, bound to this sign-in session) and a notice kind `mfa_code` (group "other": it can never be muted);
--     the page then asks the notify function to send it at once. cp_tg_verify(code) checks it (5 minutes, 5 tries).
--   * A checked code marks THIS sign-in session (the "session_id" in the portal token) as strong in cp_tg_sessions, until the person
--     signs out (the session row in auth.sessions goes away). cp_strong() = phone app code (aal2) OR such a session.
-- 154 REPLACES cp_aal_ok, cp_mfa_needed, cp_me, cp_team_list, cp_mfa_set of 153: after re-running 153, run 154 again.

create table if not exists public.cp_tg_codes (
  id bigint generated always as identity primary key,
  session_id uuid not null,
  user_id uuid not null references public.profiles(id) on delete cascade,
  code_sha text not null,
  tries int not null default 0,
  created_at timestamptz not null default now()
);
create index if not exists cp_tg_codes_user on public.cp_tg_codes (user_id, created_at desc);
alter table public.cp_tg_codes enable row level security;
revoke all on public.cp_tg_codes from public, anon, authenticated;

create table if not exists public.cp_tg_sessions (
  session_id uuid primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  at timestamptz not null default now()
);
alter table public.cp_tg_sessions enable row level security;
revoke all on public.cp_tg_sessions from public, anon, authenticated;

create or replace function public.cp_session_id()
returns uuid language plpgsql stable set search_path = '' as $$
begin
  return nullif((select auth.jwt()) ->> 'session_id', '')::uuid;
exception when others then return null;
end $$;
revoke all on function public.cp_session_id() from public, anon, authenticated;

-- one user + one session: checked with a Telegram code and still signed in
create or replace function public.cp_tg_ok(p_uid uuid, p_session uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select p_uid is not null and p_session is not null and exists (
    select 1 from public.cp_tg_sessions t join auth.sessions s on s.id = t.session_id
     where t.session_id = p_session and t.user_id = p_uid and s.user_id = p_uid)
$$;
revoke all on function public.cp_tg_ok(uuid, uuid) from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    execute 'grant execute on function public.cp_tg_ok(uuid, uuid) to service_role';   -- storage-monitor (backups)
  end if;
end $$;

-- this request comes from a sign-in with a second step (phone app or Telegram)
create or replace function public.cp_strong()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select auth.jwt()) ->> 'aal', '') = 'aal2' or public.cp_tg_ok((select auth.uid()), public.cp_session_id())
$$;
revoke all on function public.cp_strong() from public, anon, authenticated;

/* ---------- 153's functions with the Telegram way added ---------- */
create or replace function public.cp_aal_ok()
returns boolean language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce((select s.mfa_required from public.cp_settings s where s.id = 1), false) then return true; end if;
  return public.cp_strong();
end $$;
revoke all on function public.cp_aal_ok() from public, anon;
grant execute on function public.cp_aal_ok() to authenticated;

create or replace function public.cp_mfa_needed()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'admin')
     and coalesce((select s.mfa_required from public.cp_settings s where s.id = 1), false)
     and not public.cp_strong()
$$;
revoke all on function public.cp_mfa_needed() from public, anon;
grant execute on function public.cp_mfa_needed() to authenticated;

create or replace function public.cp_me()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'cp: no rights'; end if;
  return jsonb_build_object(
    'tools', (select coalesce(jsonb_agg(x), '[]'::jsonb) from unnest(public.cp_tools()) x where public.cp_can(x)),
    'mfa_required', (select s.mfa_required from public.cp_settings s where s.id = 1),
    'aal', case when public.cp_strong() then 'aal2' else 'aal1' end,
    'tg_step', public.cp_tg_ok((select auth.uid()), public.cp_session_id()),
    'tg', exists (select 1 from public.telegram_links l where l.profile_id = (select auth.uid())),
    'alerts', (select s.alerts from public.cp_settings s where s.id = 1));
end $$;
revoke all on function public.cp_me() from public, anon;
grant execute on function public.cp_me() to authenticated;

-- "mfa" = phone app set up; "tg" = Telegram connected (can get codes there)
create or replace function public.cp_team_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare res jsonb; has_mfa boolean := to_regclass('auth.mfa_factors') is not null;
begin
  perform public.cp_need('team');
  execute format($q$
    select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'name', p.full_name, 'email', u.email, 'last_in', u.last_sign_in_at, 'me', p.id = (select auth.uid()),
      'tools', t.tools, 'mfa', %s, 'tg', exists (select 1 from public.telegram_links l where l.profile_id = p.id))
      order by p.id <> (select auth.uid()), p.full_name), '[]'::jsonb)
      from public.profiles p left join auth.users u on u.id = p.id left join public.cp_team t on t.profile_id = p.id
     where p.role = 'admin'$q$,
    case when has_mfa then 'exists (select 1 from auth.mfa_factors f where f.user_id = p.id and f.status::text = ''verified'')' else 'false' end)
    into res;
  return res;
end $$;
revoke all on function public.cp_team_list() from public, anon;
grant execute on function public.cp_team_list() to authenticated;

create or replace function public.cp_mfa_set(p_on boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  perform public.cp_need('team');
  if not public.cp_strong() then raise exception 'cp: sign in with the code first'; end if;
  update public.cp_settings set mfa_required = coalesce(p_on, false), updated_by = (select auth.uid()), updated_at = now() where id = 1;
  return public.cp_team_list();
end $$;
revoke all on function public.cp_mfa_set(boolean) from public, anon;
grant execute on function public.cp_mfa_set(boolean) to authenticated;

/* ---------- the Telegram code ---------- */
create or replace function public.cp_tg_state()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'admin', exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'admin'),
    'linked', exists (select 1 from public.telegram_links l where l.profile_id = (select auth.uid())),
    'done', public.cp_tg_ok((select auth.uid()), public.cp_session_id()))
$$;
revoke all on function public.cp_tg_state() from public, anon;
grant execute on function public.cp_tg_state() to authenticated;

-- admins only (no second step needed to ask for it); one code a minute, 5 in 10 minutes; returns the seconds it stays valid
create or replace function public.cp_tg_send()
returns int language plpgsql volatile security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); sid uuid := public.cp_session_id(); v_code text;
begin
  if uid is null or not exists (select 1 from public.profiles where id = uid and role = 'admin') then raise exception 'cp: no rights'; end if;
  if sid is null then raise exception 'cp: no session'; end if;
  if not exists (select 1 from public.telegram_links l where l.profile_id = uid) then raise exception 'cp: no telegram'; end if;
  if exists (select 1 from public.cp_tg_codes where user_id = uid and created_at > now() - interval '1 minute')
     or (select count(*) from public.cp_tg_codes where user_id = uid and created_at > now() - interval '10 minutes') >= 5 then
    raise exception 'cp: wait';
  end if;
  v_code := lpad(((('x' || encode(extensions.gen_random_bytes(4), 'hex'))::bit(32)::bigint % 1000000))::text, 6, '0');
  delete from public.cp_tg_codes where user_id = uid and created_at < now() - interval '1 day';
  insert into public.cp_tg_codes (session_id, user_id, code_sha)
  values (sid, uid, encode(extensions.digest(convert_to(v_code || ':' || sid::text, 'UTF8'), 'sha256'), 'hex'));
  delete from public.notifications where user_id = uid and kind = 'mfa_code';   -- only the newest code in the bell
  insert into public.notifications (user_id, kind, title, body)
  values (uid, 'mfa_code', 'Kiriw kodı · Kirish kodi: ' || v_code,
          '5 minut isleydi. Hesh kimge aytpań. · 5 daqiqa amal qiladi. Hech kimga aytmang.');
  return 300;
end $$;
revoke all on function public.cp_tg_send() from public, anon;
grant execute on function public.cp_tg_send() to authenticated;

-- true = this sign-in is now checked; false = wrong or old code (5 tries per code)
create or replace function public.cp_tg_verify(p_code text)
returns boolean language plpgsql volatile security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); sid uuid := public.cp_session_id(); c record;
begin
  if uid is null or sid is null then return false; end if;
  select * into c from public.cp_tg_codes
   where user_id = uid and session_id = sid and created_at > now() - interval '5 minutes' and tries < 5
   order by created_at desc limit 1;
  if c.id is null then return false; end if;
  update public.cp_tg_codes set tries = tries + 1 where id = c.id;
  if c.code_sha <> encode(extensions.digest(convert_to(btrim(coalesce(p_code, '')) || ':' || sid::text, 'UTF8'), 'sha256'), 'hex') then return false; end if;
  insert into public.cp_tg_sessions (session_id, user_id) values (sid, uid) on conflict (session_id) do nothing;
  delete from public.cp_tg_codes where user_id = uid;
  delete from public.notifications where user_id = uid and kind = 'mfa_code';
  delete from public.cp_tg_sessions t where not exists (select 1 from auth.sessions s where s.id = t.session_id);   -- signed out long ago
  return true;
end $$;
revoke all on function public.cp_tg_verify(text) from public, anon;
grant execute on function public.cp_tg_verify(text) to authenticated;
