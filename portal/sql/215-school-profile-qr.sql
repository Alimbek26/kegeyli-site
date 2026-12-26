-- =====================================================================
-- 215: a QR code on the school profile PDF (schoolprofile.html) and its public check (website verify/profile/).
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 214; replaces spr_desk() of 214: re-run 215 after 214.
--
--  · Every saved version gets a 12-character code. The PDF made from it carries the QR code of that code.
--  · Saving the same profile again (only the paper size may differ) gives the version that is already there, not a second one.
--  · Everybody may ask spr_verify(code): school year, date, counsellor and a few totals that are printed on the paper anyway,
--    so a changed paper can be recognised. Never a student, never who pressed the button.
-- =====================================================================
alter table public.spr_versions add column if not exists verify_code text;

create or replace function public.spr_new_code() returns text
language plpgsql volatile security definer set search_path = '' as $$
declare abc text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; c text; b bytea;
begin
  loop
    b := decode(replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', ''), 'hex');
    -- bytes 6 and 8 of a uuid are not fully random: left out
    select string_agg(substr(abc, get_byte(b, i) % 32 + 1, 1), '') into c from unnest(array[0,1,2,3,4,5,9,10,11,12,13,14]) i;
    exit when not exists (select 1 from public.spr_versions where verify_code = c);
  end loop;
  return c;
end $$;
revoke all on function public.spr_new_code() from public, anon, authenticated;

do $$ declare r record; begin for r in select id from public.spr_versions where verify_code is null loop update public.spr_versions set verify_code = public.spr_new_code() where id = r.id; end loop; end $$;
alter table public.spr_versions alter column verify_code set not null;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'spr_versions_code') then
    alter table public.spr_versions add constraint spr_versions_code unique (verify_code), add constraint spr_versions_code_form check (verify_code ~ '^[A-HJ-NP-Z2-9]{12}$');
  end if;
end $$;

-- action: list → { items: [{ id, year, at, by, code }] } | get { id } → { item: { …, data } } | save { year, data } → { items, id, code }
create or replace function public.spr_desk(action text, req jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_item jsonb; d jsonb; v public.spr_versions;
begin
  if not public.spr_can() then raise exception 'spr: counsellors and administrators only' using errcode = '42501'; end if;
  if action = 'get' then
    select jsonb_build_object('id', x.id, 'year', x.year, 'at', x.at, 'by', x.by_name, 'code', x.verify_code, 'data', x.data) into v_item from public.spr_versions x where x.id = (req ->> 'id')::bigint;
    return jsonb_build_object('item', v_item);
  elsif action = 'save' then
    d := jsonb_build_object('F', req -> 'data' -> 'F', 'M', req -> 'data' -> 'M');
    perform pg_advisory_xact_lock(hashtext('spr_versions'));
    select * into v from public.spr_versions order by id desc limit 1;
    if v.id is null or v.year is distinct from req ->> 'year' or (v.data #- '{F,size}') is distinct from (d #- '{F,size}') then
      insert into public.spr_versions (year, data, by_id, by_name, verify_code)
        values (req ->> 'year', d, auth.uid(), coalesce((select p.full_name from public.profiles p where p.id = auth.uid()), ''), public.spr_new_code()) returning * into v;
    end if;
  elsif action is distinct from 'list' then raise exception 'spr: unknown action'; end if;
  return jsonb_build_object('id', v.id, 'code', v.verify_code,
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'year', x.year, 'at', x.at, 'by', x.by_name, 'code', x.verify_code) order by x.id desc) from public.spr_versions x), '[]'::jsonb));
end $$;
revoke all on function public.spr_desk(text, jsonb) from public, anon;
grant execute on function public.spr_desk(text, jsonb) to authenticated;

-- the public check: status valid | notfound | invalid; newer = date of the newest version when this one is not the newest
create or replace function public.spr_verify(p_code text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); v public.spr_versions; m jsonb; f jsonb; t boolean;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into v from public.spr_versions where verify_code = c;
  if v.id is null then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  m := v.data -> 'M'; f := v.data -> 'F'; t := coalesce(f #>> '{off,tests}', 'false') <> 'true';
  return jsonb_build_object('ok', true, 'status', 'valid', 'profile', jsonb_strip_nulls(jsonb_build_object(
    'year', v.year, 'date', (v.at at time zone 'Asia/Tashkent')::date, 'counselor', nullif(left(f ->> 'counselor', 80), ''), 'ceeb', nullif(left(f ->> 'ceeb', 6), ''),
    'students', m -> 'students', 'classes', m -> 'classes', 'senior', m #> '{grades,11}',
    'sat_n', case when t then m #> '{sat,n}' end, 'sat_med', case when t then m #> '{sat,med}' end, 'ielts_n', case when t then m #> '{ielts,n}' end, 'ielts_med', case when t then m #> '{ielts,med}' end,
    'newer', (select max((x.at at time zone 'Asia/Tashkent')::date) from public.spr_versions x where x.id > v.id))));
end $$;
revoke all on function public.spr_verify(text) from public;
grant execute on function public.spr_verify(text) to anon, authenticated;
