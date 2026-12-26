-- =====================================================================
-- 206: lines for the next training of Kitap (kegeyliqm.uz/kitap/), sent by staff from pages they have checked.
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 01 (is_staff). Edits sd_feature() of 151 in place: after running 151 or 204 again, run this file again.
--
--  · The website works without this file: only "Help Kitap read better" needs it.
--  · Nothing comes here by itself: a signed-in teacher or administrator presses the button and confirms that the text is public.
--  · A row = the picture of ONE line (JPEG, at most 24 KB) and its corrected text. Never whole pages, never the name of the book.
--    Lines with long numbers, phone numbers or e-mail addresses are refused here too, whatever the page sends.
--  · Limits: 200 lines at once, 3,000 per person and day, 40 MB in all (Free plan). After a training: update … set used_on, then
--    select kt_clean(); (deletes the used rows).
--  · Pages read NO table here. The lines are read in the SQL Editor when the models are trained again.
-- =====================================================================
create table if not exists public.kt_lines (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  who uuid not null,
  lang text not null check (lang in ('kaa', 'kaa_cyrl')),
  body text not null check (char_length(body) between 2 and 200),
  was text check (char_length(was) <= 300),                  -- what the program had read, when a person changed it
  img bytea not null check (octet_length(img) between 200 and 24576),
  hash text not null unique,                                 -- the same line twice is kept once
  used_on date
);
create index if not exists kt_lines_who on public.kt_lines (who, created_at);
alter table public.kt_lines enable row level security;
revoke all on public.kt_lines from public, anon, authenticated;

create or replace function public.kt_send(p_lang text, p_lines jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); r jsonb; t text; w text; b bytea; n int := 0; today int; h text;
begin
  if me is null or not coalesce(public.is_staff(), false) then return jsonb_build_object('ok', false, 'error', 'staff'); end if;
  if p_lang is null or p_lang not in ('kaa', 'kaa_cyrl') or jsonb_typeof(p_lines) is distinct from 'array' or jsonb_array_length(p_lines) > 200 then
    return jsonb_build_object('ok', false, 'error', 'form'); end if;
  perform pg_advisory_xact_lock(hashtext('kt_send' || me::text));
  select count(*) into today from public.kt_lines where who = me and created_at > now() - interval '1 day';
  if today + jsonb_array_length(p_lines) > 3000 then return jsonb_build_object('ok', false, 'error', 'many'); end if;
  if pg_total_relation_size('public.kt_lines'::regclass) > 40 * 1024 * 1024 then return jsonb_build_object('ok', false, 'error', 'full'); end if;
  for r in select x from jsonb_array_elements(p_lines) x loop
    if jsonb_typeof(r) is distinct from 'object' then continue; end if;
    t := btrim(regexp_replace(coalesce(r ->> 't', ''), '\s+', ' ', 'g')); w := left(r ->> 'was', 300);
    if char_length(t) not between 2 and 200 or t !~ '[[:alpha:]]' or t ~ '\d{5,}' or t ~ '\d[\d\s()+-]{7,}\d' or t ~ '@' then continue; end if;
    if char_length(coalesce(r ->> 'img', '')) not between 260 and 33000 or r ->> 'img' !~ '^[A-Za-z0-9+/]+={0,2}$' then continue; end if;
    begin b := decode(r ->> 'img', 'base64'); exception when others then continue; end;
    if octet_length(b) not between 200 and 24576 or substring(b from 1 for 3) <> '\xffd8ff'::bytea then continue; end if;
    h := md5(p_lang || '|' || t || '|' || md5(b));
    insert into public.kt_lines (who, lang, body, was, img, hash) values (me, p_lang, t, nullif(w, t), b, h) on conflict (hash) do nothing;
    if found then n := n + 1; end if;
  end loop;
  return jsonb_build_object('ok', true, 'added', n);
end $$;
revoke all on function public.kt_send(text, jsonb) from public, anon;
grant execute on function public.kt_send(text, jsonb) to authenticated;

-- after a training (SQL Editor only)
create or replace function public.kt_clean() returns int language sql volatile security definer set search_path = '' as $$
  with d as (delete from public.kt_lines where used_on is not null returning 1) select count(*)::int from d;
$$;
revoke all on function public.kt_clean() from public, anon, authenticated;

-- storage dashboard: this table belongs to "website"
do $do$
declare d text;
begin
  if to_regprocedure('public.sd_feature(text,text)') is null then return; end if;
  d := pg_get_functiondef('public.sd_feature(text,text)'::regprocedure);
  if position('|kt_' in d) = 0 then execute replace(d, '|rv_)', '|rv_|kt_)'); end if;   -- works before and after 207
end $do$;
