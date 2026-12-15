-- =====================================================================
-- 83: absence requests through the Telegram bot @kegeyliqm_qatnas_bot (Apps Script file Absence.gs in "Check-in bot").
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 82.
--
-- The bot has no portal account. It proves itself with a secret key that the bot itself makes (abqSetup in the
-- script) and registers here once with abs_bot_enrol() while an administrator has opened the door for a few
-- minutes (abs_settings 'enrol_until'). Only the key's fingerprint (sha256) is kept in the database.
--  · abs_bot_report(key, form, chat)   a parent sends a request in the bot (source Telegram, answer comes to that chat)
--  · abs_bot_pull(key)                 what the bot still has to send: new requests → class teacher, answers → parent
--  · abs_bot_ack(key, sent[], told[])  the bot says which of them it has sent
--  · abs_bot_decide(key, ref, status, comment, name)   a class teacher pressed ✅ / ❌ in the bot
--  · abs_bot_mine(key, chat)           a parent's own last requests
-- =====================================================================
create table if not exists public.abs_settings (
  name text primary key,
  value text not null,
  updated_at timestamptz not null default now()
);
alter table public.abs_settings enable row level security;
revoke all on public.abs_settings from public, anon, authenticated;

alter table public.abs_requests add column if not exists tg_sent_at timestamptz;      -- sent to the class teacher in the bot
alter table public.abs_requests add column if not exists parent_told_at timestamptz;  -- answer sent to the parent in the bot

create or replace function public.abs_bot_ok(p_key text) returns boolean
language sql stable security definer set search_path = '' as $$
  select char_length(coalesce(p_key, '')) >= 32
     and exists (select 1 from public.abs_settings s where s.name = 'bot_key_sha256' and s.value = encode(sha256(convert_to(p_key, 'UTF8')), 'hex'))
$$;
revoke all on function public.abs_bot_ok(text) from public, anon, authenticated;

create or replace function public.abs_bot_enrol(p_key text) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare until timestamptz;
begin
  select value::timestamptz into until from public.abs_settings where name = 'enrol_until';
  if until is null or until < now() then return jsonb_build_object('ok', false, 'error', 'closed'); end if;
  if char_length(coalesce(p_key, '')) < 32 then return jsonb_build_object('ok', false, 'error', 'short'); end if;
  insert into public.abs_settings (name, value) values ('bot_key_sha256', encode(sha256(convert_to(p_key, 'UTF8')), 'hex'))
    on conflict (name) do update set value = excluded.value, updated_at = now();
  delete from public.abs_settings where name = 'enrol_until';   -- the door closes after one use
  return jsonb_build_object('ok', true);
end $$;

-- abs_report (82) trusts p_internal only for the server key; the bot's key counts too (flag set by abs_bot_report)
create or replace function public.abs_bot_report(p_key text, p_form jsonb, p_chat bigint) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare r jsonb;
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  r := public.abs_report(p_form, '{}'::jsonb);
  if coalesce((r ->> 'ok')::boolean, false) and r ->> 'ref' <> 'AB-0000-0000' then
    update public.abs_requests set source = 'Telegram', parent_chat = p_chat where ref = r ->> 'ref';
  end if;
  return r;
end $$;

create or replace function public.abs_bot_row(r public.abs_requests) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('ref', r.ref, 'cls', r.class, 'student', r.student, 'parent', r.parent, 'relation', r.relation, 'phone', r.phone,
    'type', r.type, 'from', r.from_day::text, 'to', r.to_day::text, 'days', r.days, 'time', r.at_time, 'reason', r.reason, 'status', r.status,
    'decidedBy', r.decided_name, 'comment', r.comment, 'pchat', r.parent_chat, 'source', r.source, 'hasNote', r.has_note)
$$;
revoke all on function public.abs_bot_row(public.abs_requests) from public, anon, authenticated;

create or replace function public.abs_bot_pull(p_key text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare n jsonb; d jsonb;
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  select coalesce(jsonb_agg(public.abs_bot_row(a) order by a.submitted), '[]'::jsonb) into n from (
    select * from public.abs_requests where tg_sent_at is null and status = 'New' and submitted > now() - interval '3 days' order by submitted limit 20) a;
  select coalesce(jsonb_agg(public.abs_bot_row(a) order by a.decided_at), '[]'::jsonb) into d from (
    select * from public.abs_requests where parent_told_at is null and status <> 'New' and parent_chat is not null
       and decided_at > now() - interval '3 days' order by decided_at limit 20) a;
  return jsonb_build_object('ok', true, 'new', n, 'decided', d);
end $$;

create or replace function public.abs_bot_ack(p_key text, p_sent text[], p_told text[]) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  update public.abs_requests set tg_sent_at = now() where ref = any (coalesce(p_sent, '{}')) and tg_sent_at is null;
  update public.abs_requests set parent_told_at = now() where ref = any (coalesce(p_told, '{}')) and parent_told_at is null;
  return jsonb_build_object('ok', true);
end $$;

-- the bot has already checked that this Telegram user is the class teacher of the class (or a bot admin)
create or replace function public.abs_bot_decide(p_key text, p_ref text, p_status text, p_comment text, p_name text) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare r public.abs_requests; cm text := public.cert_clean(p_comment, 300); who text := public.cert_clean(p_name, 60);
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  if p_status is null or p_status not in ('Approved', 'Rejected') then return jsonb_build_object('ok', false, 'error', 'status'); end if;
  select * into r from public.abs_requests where ref = upper(coalesce(p_ref, '')) for update;
  if r.ref is null then return jsonb_build_object('ok', false, 'error', 'notfound'); end if;
  if r.status <> 'New' then return jsonb_build_object('ok', false, 'error', 'done', 'req', public.abs_bot_row(r)); end if;
  update public.abs_requests set status = p_status, decided_by = null, decided_name = who || ' (Telegram)', decided_at = now(), comment = cm,
         tg_sent_at = coalesce(tg_sent_at, now())
   where ref = r.ref returning * into r;
  insert into public.abs_log (who_name, action, ref, details) values (who || ' (Telegram)', 'Absence ' || lower(p_status), r.ref, left(cm, 120));
  return jsonb_build_object('ok', true, 'req', public.abs_bot_row(r));
end $$;

create or replace function public.abs_bot_mine(p_key text, p_chat bigint) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare items jsonb;
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  select coalesce(jsonb_agg(public.abs_bot_row(a) order by a.submitted desc), '[]'::jsonb) into items from (
    select * from public.abs_requests where parent_chat = p_chat order by submitted desc limit 8) a;
  return jsonb_build_object('ok', true, 'items', items);
end $$;

revoke all on function public.abs_bot_enrol(text), public.abs_bot_report(text, jsonb, bigint), public.abs_bot_pull(text),
  public.abs_bot_ack(text, text[], text[]), public.abs_bot_decide(text, text, text, text, text), public.abs_bot_mine(text, bigint) from public;
grant execute on function public.abs_bot_enrol(text), public.abs_bot_report(text, jsonb, bigint), public.abs_bot_pull(text),
  public.abs_bot_ack(text, text[], text[]), public.abs_bot_decide(text, text, text, text, text), public.abs_bot_mine(text, bigint) to anon, authenticated;
