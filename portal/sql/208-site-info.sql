-- =====================================================================
-- 208: contact details and admission dates of the website, changed in the portal (siteinfo.html) instead of in the code.
-- Run in Supabase → SQL Editor. Safe to run twice (what was saved in the portal stays). Needs 01 (profiles, is_admin), 151 (sd_feature).
-- Edits sd_feature() of 151 in place (one more group of tables): after running 151 again, run 207 and this file again.
--
--  · Administrators only. Two sections: 'contact' and 'admission'; each is saved as a whole.
--  · The website build (_src/infolive.py) reads si_public(): the two sections and nothing about who changed them.
--  · The first values below are the ones the website shows today, so running this file changes nothing on the website.
--  · Every saved version stays in si_log and can be brought back.
-- Pages read NO table here: everything goes through the functions below.
-- =====================================================================

create table if not exists public.si_info (
  section text primary key check (section in ('contact', 'admission')),
  data jsonb not null,                                       -- cleaned by si_clean(): see there for the fields
  rev int not null default 1,                                -- goes up at every change: two people cannot overwrite each other
  updated_at timestamptz not null default now(),
  by_name text not null default ''
);
create table if not exists public.si_log (
  id bigint generated always as identity primary key,
  section text not null,
  rev int not null,
  at timestamptz not null default now(),
  by_id uuid,
  by_name text not null default '',
  data jsonb not null
);
create index if not exists si_log_section on public.si_log (section, id desc);

alter table public.si_info enable row level security;
alter table public.si_log enable row level security;
revoke all on public.si_info, public.si_log from public, anon, authenticated;

-- the values of the code on 26 Dec 2026 (the same as DEFAULT in _src/infolive.py)
insert into public.si_info (section, data) values
 ('contact', '{"phone":"+998906543398","email":"ixm013@piima.uz","tg":"Kegeyliqanigelestirilgenmektebi","tg2":"mr_successor","hot":"+998712074048","form":"a9aa2bb5-5bc2-4b33-a802-1eab51f19597",
   "addr":{"kaa":"9-úy, Kegeyli Gúzarı, Kegeyli qalası, Qaraqalpaqstan Respublikası, 230500","en":"9 Kegeyli Gúzari, Kegeyli town, Republic of Karakalpakstan, 230500",
           "uz":"9-uy, Kegeyli Gúzari, Kegeyli shahri, Qoraqalpog‘iston Respublikasi, 230500","ru":"г. Кегейли, Кегейли Гузары, д. 9, Республика Каракалпакстан, 230500"},
   "lat":42.764889,"lng":59.623139,"map":"https://maps.app.goo.gl/ZpG2M65NVNU99asAA","from":"08:30","to":"17:00","days":"sat"}'),
 ('admission', '{"open":"2027-05-15","close":"2027-06-04","official":true,"test":"","test_to":"","result":"","official2":false,
   "apply":"https://ariza.piima.uz","mygov":"https://my.gov.uz/oz/service/854"}')
on conflict (section) do nothing;
insert into public.si_log (section, rev, by_name, data)
  select i.section, i.rev, i.by_name, i.data from public.si_info i where not exists (select 1 from public.si_log l where l.section = i.section);

-- ---------- checks: known fields only ----------
create or replace function public.si_date(s text, p_need boolean) returns text
language plpgsql stable set search_path = '' as $$
begin
  s := btrim(coalesce(s, ''));
  if s = '' and not p_need then return ''; end if;
  if s !~ '^20\d\d-\d\d-\d\d$' then raise exception 'si:date' using errcode = 'P0001'; end if;
  begin perform s::date; exception when others then raise exception 'si:date' using errcode = 'P0001'; end;
  if s::date < date '2026-01-01' or s::date > current_date + 800 then raise exception 'si:date' using errcode = 'P0001'; end if;
  return s;
end $$;
revoke all on function public.si_date(text, boolean) from public, anon, authenticated;

create or replace function public.si_clean(p_section text, f jsonb) returns jsonb
language plpgsql stable set search_path = '' as $$
declare o jsonb := '{}'::jsonb; a jsonb := '{}'::jsonb; k text; s text; a1 text; a2 text; a3 text; a4 text; a5 text;
begin
  if p_section = 'contact' then
    foreach k in array array['phone', 'hot'] loop      -- any spelling is taken: "90 654 33 98", "+998 (90) 654-33-98"
      s := regexp_replace(coalesce(f ->> k, ''), '[^0-9]', '', 'g');
      if length(s) = 9 then s := '998' || s; end if;
      if s !~ '^998\d{9}$' then raise exception 'si:%', k using errcode = 'P0001'; end if;
      o := o || jsonb_build_object(k, '+' || s);
    end loop;
    s := lower(btrim(coalesce(f ->> 'email', '')));
    if length(s) > 100 or s !~ '^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,20}$' then raise exception 'si:email' using errcode = 'P0001'; end if;
    o := o || jsonb_build_object('email', s);
    s := lower(btrim(coalesce(f ->> 'form', '')));     -- the key of the contact form (web3forms.com): decides which mailbox its messages go to
    if s !~ '^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$' then raise exception 'si:form' using errcode = 'P0001'; end if;
    o := o || jsonb_build_object('form', s);
    foreach k in array array['tg', 'tg2'] loop         -- name, @name or a t.me link
      s := regexp_replace(btrim(coalesce(f ->> k, '')), '^(https?://)?(t\.me/|telegram\.me/)?@?', '');
      s := regexp_replace(s, '/+$', '');
      if s !~ '^[A-Za-z][A-Za-z0-9_]{3,31}$' then raise exception 'si:%', k using errcode = 'P0001'; end if;
      o := o || jsonb_build_object(k, s);
    end loop;
    foreach k in array array['kaa', 'en', 'uz', 'ru'] loop
      s := btrim(regexp_replace(translate(coalesce(f -> 'addr' ->> k, ''), '''`´', '’’’'), '\s+', ' ', 'g'));
      if length(s) not between 10 and 160 or s ~ '[<>"&{}\\]' then raise exception 'si:addr_%', k using errcode = 'P0001'; end if;
      a := a || jsonb_build_object(k, s);
    end loop;
    o := o || jsonb_build_object('addr', a);
    -- the point on the map must be in Uzbekistan: this catches swapped numbers
    if coalesce(f ->> 'lat', '') !~ '^\d{2}(\.\d{1,8})?$' or coalesce(f ->> 'lng', '') !~ '^\d{2}(\.\d{1,8})?$' then raise exception 'si:point' using errcode = 'P0001'; end if;
    if (f ->> 'lat')::numeric not between 37 and 46 or (f ->> 'lng')::numeric not between 55.5 and 74 then raise exception 'si:point' using errcode = 'P0001'; end if;
    o := o || jsonb_build_object('lat', round((f ->> 'lat')::numeric, 6), 'lng', round((f ->> 'lng')::numeric, 6));
    s := btrim(coalesce(f ->> 'map', ''));             -- empty: the website makes a link from the point
    if s <> '' and (length(s) > 300 or s !~ '^https://(maps\.app\.goo\.gl|goo\.gl/maps|(www\.|maps\.)?google\.[a-z.]{2,6}/maps|yandex\.(uz|com|ru)/maps|2gis\.uz)[^\s"''<>\\&]*$') then raise exception 'si:map' using errcode = 'P0001'; end if;
    o := o || jsonb_build_object('map', s);
    a1 := coalesce(f ->> 'from', ''); a2 := coalesce(f ->> 'to', '');
    if a1 !~ '^([01]\d|2[0-3]):[0-5]\d$' or a2 !~ '^([01]\d|2[0-3]):[0-5]\d$' or a1 >= a2 then raise exception 'si:hours' using errcode = 'P0001'; end if;
    if coalesce(f ->> 'days', '') not in ('fri', 'sat') then raise exception 'si:hours' using errcode = 'P0001'; end if;
    return o || jsonb_build_object('from', a1, 'to', a2, 'days', f ->> 'days');
  end if;

  a1 := public.si_date(f ->> 'open', true); a2 := public.si_date(f ->> 'close', true);
  a3 := public.si_date(f ->> 'test', false); a4 := public.si_date(f ->> 'test_to', false); a5 := public.si_date(f ->> 'result', false);
  if a2 <= a1 or a2::date - a1::date > 150 then raise exception 'si:order' using errcode = 'P0001'; end if;
  if a3 = '' then a4 := ''; end if;
  if a4 = a3 then a4 := ''; end if;
  if a3 <> '' and (a3 < a1 or a3::date - a2::date > 150 or (a4 <> '' and a4 < a3)) then raise exception 'si:test' using errcode = 'P0001'; end if;
  if a5 <> '' and (a5 < greatest(a2, a3, a4) or a5::date - a2::date > 200) then raise exception 'si:result' using errcode = 'P0001'; end if;
  o := jsonb_build_object('open', a1, 'close', a2, 'official', coalesce(f ->> 'official', '') = 'true', 'test', a3, 'test_to', a4, 'result', a5,
    'official2', coalesce(f ->> 'official2', '') = 'true' and (a3 <> '' or a5 <> ''));
  foreach k in array array['apply', 'mygov'] loop      -- the two official systems only: nobody is sent to a stranger's website to apply
    s := btrim(coalesce(f ->> k, ''));
    if length(s) > 200 or s !~ '^https://([a-z0-9-]+\.)*(piima|gov)\.uz(/[A-Za-z0-9_/.?=-]*)?$' then raise exception 'si:%', k using errcode = 'P0001'; end if;
    o := o || jsonb_build_object(k, s);
  end loop;
  return o;
end $$;
revoke all on function public.si_clean(text, jsonb) from public, anon, authenticated;

-- ---------- the website: read ----------
create or replace function public.si_public() returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_object_agg(section, data || jsonb_build_object('rev', rev)), '{}'::jsonb) from public.si_info
$$;
revoke all on function public.si_public() from public;
grant execute on function public.si_public() to anon, authenticated;

-- ---------- the portal: 'get' | 'save' {section, rev, data} ----------
create or replace function public.si_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); r public.si_info; d jsonb; who text; c text;
begin
  if me is null or not public.is_admin() then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
  if p_action = 'save' then
    select coalesce(full_name, '') into who from public.profiles where id = me;
    select * into r from public.si_info where section = q ->> 'section' for update;
    if not found then return jsonb_build_object('ok', false, 'error', 'action'); end if;
    if q ->> 'rev' is distinct from r.rev::text then return jsonb_build_object('ok', false, 'error', 'changed'); end if;
    begin
      d := public.si_clean(r.section, q -> 'data');
    exception when sqlstate 'P0001' then
      get stacked diagnostics c = message_text;
      return jsonb_build_object('ok', false, 'error', substr(c, 4));
    end;
    if d is distinct from r.data then
      update public.si_info set data = d, rev = rev + 1, updated_at = now(), by_name = who where section = r.section;
      insert into public.si_log (section, rev, by_id, by_name, data) values (r.section, r.rev + 1, me, who, d);
    end if;
  elsif p_action <> 'get' then
    return jsonb_build_object('ok', false, 'error', 'action');
  end if;
  return jsonb_build_object('ok', true,
    'info', (select jsonb_object_agg(i.section, jsonb_build_object('data', i.data, 'rev', i.rev, 'at', i.updated_at, 'by', i.by_name)) from public.si_info i),
    'log', coalesce((select jsonb_agg(jsonb_build_object('section', l.section, 'rev', l.rev, 'at', l.at, 'by', l.by_name, 'data', l.data) order by l.id desc)
      from (select *, row_number() over (partition by section order by id desc) n from public.si_log) l where l.n <= 30), '[]'::jsonb));
end $$;
revoke all on function public.si_desk(text, jsonb) from public, anon;
grant execute on function public.si_desk(text, jsonb) to authenticated;

-- ---------- the storage dashboard: one small change in place ----------
do $do$
declare d text;
begin
  if to_regprocedure('public.sd_feature(text,text)') is null then return; end if;
  d := pg_get_functiondef('public.sd_feature(text,text)'::regprocedure);
  if position('|rv_' in d) > 0 and position('|si_' in d) = 0 then execute replace(d, '|rv_', '|si_|rv_'); end if;
end $do$;
