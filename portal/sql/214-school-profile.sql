-- =====================================================================
-- 214: saved versions of the school profile for universities (schoolprofile.html).
-- Run in Supabase → SQL Editor. Safe to run twice (saved versions stay). Needs 01 (profiles, is_admin), 64 (cns_is).
-- Changes no other table or function. Until it is run the page works too, and keeps versions on the device only.
--
--  · Administrators and counsellors only (spr_can()).
--  · A version keeps the texts AND the numbers of that day, so the same PDF can be made again years later. It is never changed or deleted from the page.
--  · Totals only: no student's name is ever saved here.
-- The page reads NO table: everything goes through spr_desk().
-- =====================================================================

create table if not exists public.spr_versions (
  id bigint generated always as identity primary key,
  year text not null check (year ~ '^20\d\d[–-]20\d\d$'),
  data jsonb not null check (jsonb_typeof(data -> 'F') = 'object' and jsonb_typeof(data -> 'M') = 'object' and length(data::text) < 60000),
  at timestamptz not null default now(),
  by_id uuid,
  by_name text not null default ''
);
alter table public.spr_versions enable row level security;
revoke all on public.spr_versions from public, anon, authenticated;

create or replace function public.spr_can() returns boolean
language sql stable security definer set search_path = '' as $$ select coalesce(public.is_admin() or public.cns_is(), false); $$;

-- action: list → { items: [{ id, year, at, by }] } | get { id } → { item: { …, data } } | save { year, data } → { items }
create or replace function public.spr_desk(action text, req jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_item jsonb;
begin
  if not public.spr_can() then raise exception 'spr: counsellors and administrators only' using errcode = '42501'; end if;
  if action = 'get' then
    select jsonb_build_object('id', v.id, 'year', v.year, 'at', v.at, 'by', v.by_name, 'data', v.data) into v_item from public.spr_versions v where v.id = (req ->> 'id')::bigint;
    return jsonb_build_object('item', v_item);
  elsif action = 'save' then
    insert into public.spr_versions (year, data, by_id, by_name)
      select req ->> 'year', jsonb_build_object('F', req -> 'data' -> 'F', 'M', req -> 'data' -> 'M'), auth.uid(), coalesce((select p.full_name from public.profiles p where p.id = auth.uid()), '');
  elsif action is distinct from 'list' then raise exception 'spr: unknown action'; end if;
  return jsonb_build_object('items', coalesce((select jsonb_agg(jsonb_build_object('id', v.id, 'year', v.year, 'at', v.at, 'by', v.by_name) order by v.id desc) from public.spr_versions v), '[]'::jsonb));
end $$;
revoke all on function public.spr_can(), public.spr_desk(text, jsonb) from public, anon;
grant execute on function public.spr_can(), public.spr_desk(text, jsonb) to authenticated;
