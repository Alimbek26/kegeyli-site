-- =====================================================================
-- 216: voice recorder (voice.html): one person reads short sentences, every recording is kept with exactly the words that were read.
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 01 (profiles), 20 (files), 151 (sd_feature).
-- The Edge Function "files" (purpose "voice") must be deployed again after this file: it asks vo_file().
--
--  · Only people in vo_readers see the page, and only staff: a pupil is refused here even if somebody adds the row.
--    (Pupils later: only together with the written permission of a parent. That needs its own table and its own rules.)
--  · Before the first recording the reader fills in a short form on the page: full name, age, man or woman, home district, "I agree", and how the voice may be used
--    (free = only in things that are free, sell = also in paid ones). Without it nothing can be uploaded or saved. The form is signed once;
--    "use" can be changed by the reader later, the day of the first signature stays.
--  · A recording is opened by the person who made it, and by other signed readers while it waits to be checked (they never see whose it is).
--    Nobody else can open it through the portal, administrators included.
--  · Checking: a reader hears somebody else's recording and says "right" or "wrong". Two equal answers decide, at most three people are asked.
--  · The list of helpers shows only people who ticked "show my name" in the form.
--  · One recording for one sentence and one reader. "Delete" takes the line away, then the page deletes the file.
--  Add a reader:  insert into public.vo_readers (profile_id) select id from public.profiles where id = '…' on conflict do nothing;
-- Pages read NO table here: everything goes through the functions below.
-- =====================================================================
create table if not exists public.vo_readers (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  agreed_at timestamptz,
  signed_name text check (char_length(signed_name) between 5 and 120),
  born int check (born between 1900 and 2100),                           -- year of birth, worked out from the age in the form
  sex text check (sex in ('m', 'f')),                                    -- voices of both kinds are needed, so they are counted
  place text check (place ~ '^[a-z]{3,12}$'),                            -- where the reader grew up (PLACES in voice.js): accents differ
  use_for text check (use_for in ('free', 'sell')),
  terms int,                                                             -- which text of the form was signed (TERMS in voice.js)
  show_name boolean not null default false,                               -- may the name stand in the list of helpers?
  last_no int not null default 0,                                        -- the file numbers go on, a deleted number is not used again
  added_at timestamptz not null default now()
);
create table if not exists public.vo_clips (
  id bigint generated always as identity primary key,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  no int not null,                                                       -- file name: 00001.wav
  text_id text not null check (text_id ~ '^[0-9a-f]{10}$'),
  words text not null check (char_length(words) between 3 and 400),      -- exactly what was read, Latin letters, numbers as words
  letters text not null default 'kr' check (letters in ('kr', 'la')),    -- the alphabet on the screen
  file_id uuid not null unique references public.files(id) on delete cascade,
  sec numeric(6, 2) not null check (sec > 0 and sec <= 60),
  rate int not null check (rate between 8000 and 96000),
  sound jsonb not null default '{}'::jsonb,                              -- loudest, mean, room noise (dB), warnings
  created_at timestamptz not null default now(),
  unique (profile_id, text_id)
);
create index if not exists vo_clips_who on public.vo_clips (profile_id, id desc);
create table if not exists public.vo_checks (
  clip_id bigint not null references public.vo_clips(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  good boolean not null,
  created_at timestamptz not null default now(),
  primary key (clip_id, profile_id)
);
create index if not exists vo_checks_who on public.vo_checks (profile_id);
alter table public.vo_checks enable row level security;
alter table public.vo_readers enable row level security;
alter table public.vo_clips enable row level security;
revoke all on public.vo_readers, public.vo_clips, public.vo_checks from public, anon, authenticated;

create or replace function public.vo_can(p_user uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.vo_readers r join public.profiles p on p.id = r.profile_id where p.id = p_user and p.role in ('teacher', 'admin'))
$$;
revoke all on function public.vo_can(uuid) from public, anon, authenticated;

-- what the checkers said: 1 right, -1 wrong, 0 not decided yet
create or replace function public.vo_verdict(p_clip bigint) returns int
language sql stable security definer set search_path = '' as $$
  select case when count(*) filter (where good) >= 2 then 1 when count(*) filter (where not good) >= 2 then -1 else 0 end from public.vo_checks where clip_id = p_clip
$$;
revoke all on function public.vo_verdict(bigint) from public, anon, authenticated;

-- points: 2 for a clean recording, 0 for one with a warning or one the checkers call wrong, 1 for every recording checked.
-- Worked out, never stored: nobody can change them, and "delete" takes them back.
create or replace function public.vo_points(p_user uuid) returns bigint
language sql stable security definer set search_path = '' as $$
  select 2 * (select count(*) from public.vo_clips c where c.profile_id = p_user and coalesce(c.sound -> 'warn', '[]'::jsonb) = '[]'::jsonb and public.vo_verdict(c.id) >= 0)
    + (select count(*) from public.vo_checks where profile_id = p_user)
$$;
revoke all on function public.vo_points(uuid) from public, anon, authenticated;

-- recordings of other people that this reader can still check, the ones with one answer first
create or replace function public.vo_to_check(p_user uuid) returns setof public.vo_clips
language sql stable security definer set search_path = '' as $$
  select c.* from public.vo_clips c where c.profile_id <> p_user and public.vo_verdict(c.id) = 0
    and not exists (select 1 from public.vo_checks k where k.clip_id = c.id and k.profile_id = p_user)
    order by (select count(*) from public.vo_checks k where k.clip_id = c.id) desc, c.id
$$;
revoke all on function public.vo_to_check(uuid) from public, anon, authenticated;

-- is the page in my menu?
create or replace function public.vo_access() returns boolean
language sql stable security definer set search_path = '' as $$ select public.vo_can((select auth.uid())) $$;
revoke all on function public.vo_access() from public, anon;
grant execute on function public.vo_access() to authenticated;

-- asked by the Edge Function "files" only
create or replace function public.vo_file(p_user uuid, p_file uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'upload', public.vo_can(p_user) and exists (select 1 from public.vo_readers where profile_id = p_user and agreed_at is not null),
    'open', exists (select 1 from public.files where id = p_file and owner_id = p_user and purpose = 'voice')
      or (public.vo_can(p_user) and exists (select 1 from public.vo_readers where profile_id = p_user and agreed_at is not null) and exists (select 1 from public.vo_to_check(p_user) where file_id = p_file)),
    'used', exists (select 1 from public.vo_clips where file_id = p_file))
$$;
revoke all on function public.vo_file(uuid, uuid) from public, anon, authenticated;
grant execute on function public.vo_file(uuid, uuid) to service_role;

create or replace function public.vo_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); ag timestamptz; f uuid; n bigint; k int;
begin
  if me is null or not public.vo_can(me) then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
  if p_action = 'agree' then
    if char_length(btrim(coalesce(q ->> 'name', ''))) not between 5 and 120 or coalesce(q ->> 'use', '') not in ('free', 'sell') or coalesce(q ->> 'sex', '') not in ('m', 'f')
      or coalesce(q ->> 'place', '') !~ '^[a-z]{3,12}$'
      or (case when coalesce(q ->> 'age', '') ~ '^\d{1,3}$' then (q ->> 'age')::int not between 18 and 110 else true end) or coalesce(q ->> 'terms', '') !~ '^\d{1,4}$'
      then return jsonb_build_object('ok', false, 'error', 'form'); end if;
    update public.vo_readers set agreed_at = coalesce(agreed_at, now()), signed_name = btrim(q ->> 'name'), sex = q ->> 'sex', place = q ->> 'place', show_name = (q ->> 'show') is not distinct from 'true',
      born = extract(year from now() at time zone 'Asia/Tashkent')::int - (q ->> 'age')::int, use_for = q ->> 'use', terms = (q ->> 'terms')::int where profile_id = me;
  end if;
  select agreed_at into ag from public.vo_readers where profile_id = me;

  if p_action = 'save' then
    if ag is null then return jsonb_build_object('ok', false, 'error', 'agree'); end if;
    if coalesce(q ->> 'file', '') !~ '^[0-9a-f]{8}-[0-9a-f-]{27}$' then return jsonb_build_object('ok', false, 'error', 'file'); end if;
    f := (q ->> 'file')::uuid;
    if not exists (select 1 from public.files where id = f and owner_id = me and purpose = 'voice' and visibility = 'private' and status = 'ready') then
      return jsonb_build_object('ok', false, 'error', 'file'); end if;
    -- the same recording sent twice (the internet broke before the answer came): not an error
    select id into n from public.vo_clips where file_id = f and profile_id = me;
    if n is null then
      begin
        update public.vo_readers set last_no = last_no + 1 where profile_id = me returning last_no into k;
        insert into public.vo_clips (profile_id, no, text_id, words, letters, file_id, sec, rate, sound, created_at)
        values (me, k, q ->> 'text', btrim(q ->> 'words'), coalesce(q ->> 'letters', 'kr'), f, (q ->> 'sec')::numeric, (q ->> 'rate')::int,
          case when jsonb_typeof(q -> 'sound') = 'object' and char_length((q -> 'sound')::text) < 1000 then q -> 'sound' else '{}'::jsonb end,
          -- a recording that waited for the internet keeps the day it was read
          case when coalesce(q ->> 'at', '') ~ '^20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d' then least(now(), greatest((q ->> 'at')::timestamptz, now() - interval '60 days')) else now() end)
        returning id into n;
        update public.files set name = lpad(k::text, 5, '0') || '.wav' where id = f;
      exception when unique_violation then return jsonb_build_object('ok', false, 'error', 'twice');
        when check_violation or not_null_violation or invalid_text_representation or numeric_value_out_of_range or invalid_datetime_format or datetime_field_overflow then return jsonb_build_object('ok', false, 'error', 'data'); end;
    end if;
  elsif p_action = 'delete' then
    delete from public.vo_clips where profile_id = me and id = case when coalesce(q ->> 'id', '') ~ '^\d{1,15}$' then (q ->> 'id')::bigint end returning file_id into f;
    if f is null then return jsonb_build_object('ok', false, 'error', 'found'); end if;
    return jsonb_build_object('ok', true, 'file', f);
  elsif p_action = 'check' then
    if ag is null then return jsonb_build_object('ok', false, 'error', 'agree'); end if;
    if coalesce(q ->> 'good', '') not in ('true', 'false') or not exists (select 1 from public.vo_to_check(me) where id = case when coalesce(q ->> 'id', '') ~ '^\d{1,15}$' then (q ->> 'id')::bigint end) then
      return jsonb_build_object('ok', false, 'error', 'found'); end if;
    insert into public.vo_checks (clip_id, profile_id, good) values ((q ->> 'id')::bigint, me, (q ->> 'good')::boolean) on conflict do nothing;
  elsif p_action not in ('home', 'agree') then return jsonb_build_object('ok', false, 'error', 'action');
  end if;

  return jsonb_build_object('ok', true, 'id', n, 'agreed', ag is not null,
    'n', (select count(*) from public.vo_clips where profile_id = me),
    'points', public.vo_points(me),
    'sec', (select coalesce(sum(sec), 0) from public.vo_clips where profile_id = me),
    'today', (select coalesce(sum(sec), 0) from public.vo_clips where profile_id = me and (created_at at time zone 'Asia/Tashkent')::date = (now() at time zone 'Asia/Tashkent')::date))
    || case when p_action = 'check' or (ag is not null and p_action <> 'save') then jsonb_build_object(
      'hear', (select jsonb_build_object('id', id, 'text', text_id, 'words', words, 'file', file_id, 'sec', sec) from public.vo_to_check(me) limit 1),
      'hear_n', (select count(*) from public.vo_to_check(me))) else '{}'::jsonb end
    || case when p_action in ('save', 'check') then '{}'::jsonb else jsonb_build_object(
      'signed', (select jsonb_build_object('name', signed_name, 'age', extract(year from now() at time zone 'Asia/Tashkent')::int - born, 'sex', sex, 'place', place, 'show', show_name, 'use', use_for, 'at', agreed_at) from public.vo_readers where profile_id = me and agreed_at is not null),
      'helpers', (select coalesce(jsonb_agg(jsonb_build_object('name', signed_name, 'n', cnt, 'points', p) order by p desc, signed_name), '[]'::jsonb) from (
        select r.signed_name, (select count(*) from public.vo_clips c where c.profile_id = r.profile_id) as cnt, public.vo_points(r.profile_id) as p from public.vo_readers r where r.agreed_at is not null and r.show_name) h where cnt > 0 or p > 0),
      'name', (select full_name from public.profiles where id = me),
      'clips', (select coalesce(jsonb_agg(to_jsonb(l)), '[]'::jsonb) from (select id, no, text_id as text, words, file_id as file, sec, sound -> 'warn' as warn, public.vo_verdict(id) as said, created_at as at
        from public.vo_clips where profile_id = me order by id desc  limit 3000) l)) end;
end $$;
revoke all on function public.vo_desk(text, jsonb) from public, anon;
grant execute on function public.vo_desk(text, jsonb) to authenticated;

select 'voice recorder ready' as result;
