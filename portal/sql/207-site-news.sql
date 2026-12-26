-- =====================================================================
-- 207: news and announcements of the website, written in the portal (sitenews.html) instead of in the code.
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 01 (profiles, is_admin, is_staff), 20 (notifications), 151 (sd_feature), 205 (menu_counts).
-- Edits menu_counts() of 205 and sd_feature() of 151 in place (one more number, one more group of tables): after running 151, 186, 204 or 205
-- again, run this file again.
--
--  · Administrators write and publish. Named writers (sn_writers: staff chosen by an administrator) write; their text waits for a yes.
--  · kind 'news'   → a page of its own under kegeyliqm.uz/news/, made by the website build (_src/newslive.py).
--    kind 'notice' → kegeyliqm.uz/announcements/ and the home page from "starts" until "ends"; browsers read these live.
--  · The website reads sn_public(): published items only, never who wrote them or the history.
--  · Karakalpak is required; an empty English, Uzbek or Russian field shows the Karakalpak text on the website.
--  · Text is plain text: no HTML anywhere. Pictures only from the school's own public storage.
--  · Nothing disappears: "Take off the website" keeps the text; every saved version stays in sn_log and can be brought back.
--    Only something that was never on the website can be deleted.
-- Pages read NO table here: everything goes through the functions below.
-- =====================================================================

create table if not exists public.sn_items (
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('news', 'notice')),
  status text not null default 'draft' check (status in ('draft', 'waiting', 'returned', 'shown', 'hidden')),
  data jsonb not null,                                       -- cleaned by sn_clean(): see there for the fields
  slug text unique check (slug ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9-]{1,80}$'),   -- the address; given once, at the first publication
  rev int not null default 1,                                -- goes up at every change: two people cannot overwrite each other
  note text not null default '' check (char_length(note) <= 400),
  author_id uuid references public.profiles(id) on delete set null,
  author_name text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  published_at timestamptz,
  published_by text not null default ''
);
create index if not exists sn_items_status on public.sn_items (kind, status, id desc);

create table if not exists public.sn_writers (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  added_at timestamptz not null default now(),
  added_by text not null default ''
);

create table if not exists public.sn_log (
  id bigint generated always as identity primary key,
  item_id bigint not null references public.sn_items(id) on delete cascade,
  at timestamptz not null default now(),
  by_id uuid,
  by_name text not null default '',
  action text not null,
  data jsonb
);
create index if not exists sn_log_item on public.sn_log (item_id, id desc);

alter table public.sn_items enable row level security;
alter table public.sn_writers enable row level security;
alter table public.sn_log enable row level security;
revoke all on public.sn_items, public.sn_writers, public.sn_log from public, anon, authenticated;

-- ---------- who may write ----------
create or replace function public.sn_can_write(p_uid uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles p where p.id = p_uid and (p.role = 'admin'
    or (p.role = 'teacher' and exists (select 1 from public.sn_writers w where w.profile_id = p.id))))
$$;
revoke all on function public.sn_can_write(uuid) from public, anon, authenticated;

-- ---------- what is saved: known fields only, cut to size, checked ----------
create or replace function public.sn_text4(j jsonb, n int, p_lines boolean) returns jsonb
language sql immutable set search_path = '' as $$
  select jsonb_object_agg(k, left(btrim(case when p_lines
      then regexp_replace(regexp_replace(replace(coalesce(j ->> k, ''), E'\r', ''), '[ \t]+', ' ', 'g'), E' ?\n ?', E'\n', 'g')
      else regexp_replace(coalesce(j ->> k, ''), '\s+', ' ', 'g') end, E' \n'), n))
  from unnest(array['kaa', 'en', 'uz', 'ru']) k
$$;
revoke all on function public.sn_text4(jsonb, int, boolean) from public, anon, authenticated;

create or replace function public.sn_clean(p_kind text, f jsonb) returns jsonb
language plpgsql stable set search_path = '' as $$
declare
  o jsonb; ph jsonb := '[]'::jsonb; x jsonb; u text; s text; e text;
  base constant text := '^https://pub-9aa19e01d0fe440eb38a5a0065748028\.r2\.dev/[A-Za-z0-9_./-]{5,250}$';
begin
  o := jsonb_build_object('title', public.sn_text4(f -> 'title', 160, false), 'text', public.sn_text4(f -> 'text', case when p_kind = 'news' then 8000 else 600 end, true));
  u := btrim(coalesce(f ->> 'link', ''));
  -- a page of our website ("admission/") or a full https address
  if u <> '' and (char_length(u) > 300 or u !~ '^(https://[^\s"''<>\\]+|[a-z0-9][a-z0-9_/#.-]*)$' or u ~ '\.\.') then raise exception 'sn:link' using errcode = 'P0001'; end if;
  o := o || jsonb_build_object('link', u);
  if p_kind = 'news' then
    s := coalesce(f ->> 'date', '');
    if s !~ '^20\d\d-\d\d-\d\d$' then raise exception 'sn:date' using errcode = 'P0001'; end if;
    begin perform s::date; exception when others then raise exception 'sn:date' using errcode = 'P0001'; end;
    if s::date < date '2022-01-01' or s::date > current_date + 366 then raise exception 'sn:date' using errcode = 'P0001'; end if;
    if coalesce(f ->> 'tag', '') not in ('event', 'result', 'project', 'announce') then raise exception 'sn:tag' using errcode = 'P0001'; end if;
    u := btrim(coalesce(f ->> 'video', ''));
    if u <> '' and u !~ '^[A-Za-z0-9_-]{11}$' then raise exception 'sn:video' using errcode = 'P0001'; end if;
    if jsonb_typeof(f -> 'photos') = 'array' then
      if jsonb_array_length(f -> 'photos') > 20 then raise exception 'sn:photos' using errcode = 'P0001'; end if;
      for x in select value from jsonb_array_elements(f -> 'photos') loop
        if coalesce(x ->> 'u', '') !~ base or coalesce(x ->> 't', '') !~ base then raise exception 'sn:photos' using errcode = 'P0001'; end if;
        ph := ph || jsonb_build_object('u', x ->> 'u', 't', x ->> 't',
          'y', case when coalesce(x ->> 'y', '') ~ '^\d{1,3}$' then least((x ->> 'y')::int, 100) else 50 end);   -- y: which part of the picture a card shows, 0 = top
      end loop;
    end if;
    o := o || jsonb_build_object('date', s, 'tag', f ->> 'tag', 'video', u, 'photos', ph);
  else
    if coalesce(f ->> 'look', '') not in ('info', 'event', 'exam', 'urgent') then raise exception 'sn:look' using errcode = 'P0001'; end if;
    s := coalesce(f ->> 'starts', ''); e := coalesce(f ->> 'ends', '');   -- Tashkent time, as typed: "2026-12-28 08:00"
    if s !~ '^20\d\d-\d\d-\d\d \d\d:\d\d$' or e !~ '^20\d\d-\d\d-\d\d \d\d:\d\d$' then raise exception 'sn:when' using errcode = 'P0001'; end if;
    begin perform s::timestamp, e::timestamp; exception when others then raise exception 'sn:when' using errcode = 'P0001'; end;
    if e::timestamp <= s::timestamp then raise exception 'sn:order' using errcode = 'P0001'; end if;
    if e::timestamp > s::timestamp + interval '366 days' then raise exception 'sn:when' using errcode = 'P0001'; end if;
    o := o || jsonb_build_object('look', f ->> 'look', 'starts', s, 'ends', e, 'bar', coalesce(f ->> 'bar', '') = 'true');
  end if;
  return o;
end $$;
revoke all on function public.sn_clean(text, jsonb) from public, anon, authenticated;

-- ---------- the address of a news page: date + first words of the English (or Karakalpak) title + number ----------
create or replace function public.sn_slug(p_id bigint, d jsonb) returns text
language sql immutable set search_path = '' as $$
  select (d ->> 'date') || '-' || coalesce(nullif(btrim(left(array_to_string((regexp_split_to_array(btrim(regexp_replace(translate(
      lower(coalesce(nullif(d -> 'title' ->> 'en', ''), d -> 'title' ->> 'kaa')), 'áǵıńóúşçöüğ‘’ʻʼ''`', 'agınousc' || 'oug'), '[^a-z0-9]+', '-', 'g'), '-'), '-'))[1:6], '-'), 60), '-'), '') || '-', '') || p_id
$$;
revoke all on function public.sn_slug(bigint, jsonb) from public, anon, authenticated;

-- ---------- the website: read ----------
-- news with a date in the future waits for its day; announcements leave 60 days after they end
create or replace function public.sn_public(p_kind text default null) returns jsonb
language sql stable security definer set search_path = '' as $$
  with n as (select (now() at time zone 'Asia/Tashkent') t),
  l as (select i.id, i.kind, i.slug, i.data from public.sn_items i, n where i.status = 'shown' and (p_kind is null or i.kind = p_kind)
     and case i.kind when 'news' then (i.data ->> 'date')::date <= n.t::date else (i.data ->> 'ends')::timestamp > n.t - interval '60 days' end
     order by i.id desc limit 1500)
  select jsonb_build_object('news', coalesce((select jsonb_agg(jsonb_build_object('slug', l.slug) || l.data order by l.id desc) from l where l.kind = 'news'), '[]'::jsonb),
    'notices', coalesce((select jsonb_agg(jsonb_build_object('id', l.id) || l.data order by l.id desc) from l where l.kind = 'notice'), '[]'::jsonb))
$$;
revoke all on function public.sn_public(text) from public;
grant execute on function public.sn_public(text) to anon, authenticated;

-- ---------- the portal ----------
create or replace function public.sn_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); adm boolean := coalesce(public.is_admin(), false); who text;
  r public.sn_items; d jsonb; k text; er text; nt text; w uuid; msg text;
begin
  if me is null or not public.sn_can_write(me) then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
  select coalesce(nullif(btrim(full_name), ''), 'staff') into who from public.profiles where id = me;

  if coalesce(q ->> 'id', '') ~ '^\d{1,15}$' then
    select * into r from public.sn_items where id = (q ->> 'id')::bigint and (adm or author_id = me) for update;
    if r.id is null then return jsonb_build_object('ok', false, 'error', 'found'); end if;
    if p_action not in ('list', 'get') and coalesce(q ->> 'rev', '') <> r.rev::text then return jsonb_build_object('ok', false, 'error', 'changed'); end if;
  elsif p_action not in ('list', 'save', 'people', 'writer_add', 'writer_del') then
    return jsonb_build_object('ok', false, 'error', 'found');
  end if;

  if p_action = 'get' then
    return jsonb_build_object('ok', true, 'item', to_jsonb(r) - 'author_id', 'mine', r.author_id is not distinct from me,
      'log', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'at', g.at, 'by', g.by_name, 'action', g.action, 'data', g.data) order by g.id desc)
        from (select * from public.sn_log where item_id = r.id order by id desc limit 40) g), '[]'::jsonb));

  elsif p_action = 'save' then                                -- then: 'draft' | 'send' | 'publish'
    k := case when r.id is null then q ->> 'kind' else r.kind end; nt := coalesce(q ->> 'then', 'draft');
    if k is null or k not in ('news', 'notice') or nt not in ('draft', 'send', 'publish') then return jsonb_build_object('ok', false, 'error', 'action'); end if;
    if nt = 'publish' and not adm then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
    -- what is on the website or waits for an answer is changed by administrators only
    if r.id is not null and not adm and r.status not in ('draft', 'returned') then return jsonb_build_object('ok', false, 'error', 'locked'); end if;
    if r.status = 'shown' and nt <> 'publish' then return jsonb_build_object('ok', false, 'error', 'locked'); end if;
    begin d := public.sn_clean(k, coalesce(q -> 'data', '{}'::jsonb));
    exception when raise_exception then get stacked diagnostics er = message_text; return jsonb_build_object('ok', false, 'error', replace(er, 'sn:', '')); end;
    if d -> 'title' ->> 'kaa' = '' and nt = 'draft' and d -> 'text' ->> 'kaa' = '' then return jsonb_build_object('ok', false, 'error', 'empty'); end if;
    if nt <> 'draft' and char_length(d -> 'title' ->> 'kaa') < 5 then return jsonb_build_object('ok', false, 'error', 'title'); end if;
    if nt <> 'draft' and char_length(d -> 'text' ->> 'kaa') < 10 then return jsonb_build_object('ok', false, 'error', 'text'); end if;
    if r.id is null then
      if not adm and (select count(*) from public.sn_items where author_id = me and created_at > now() - interval '1 day') >= 30 then return jsonb_build_object('ok', false, 'error', 'limit'); end if;
      insert into public.sn_items (kind, data, author_id, author_name) values (k, d, me, who) returning * into r;
    end if;
    update public.sn_items set data = d, rev = r.rev + 1, updated_at = now(),
        status = case nt when 'publish' then 'shown' when 'send' then 'waiting' else case when r.status in ('waiting', 'hidden') then r.status else 'draft' end end,
        note = case when nt = 'draft' then note else '' end,
        slug = case when nt = 'publish' and k = 'news' then coalesce(slug, public.sn_slug(id, d)) else slug end,
        published_at = case when nt = 'publish' then coalesce(published_at, now()) else published_at end,
        published_by = case when nt = 'publish' then who else published_by end
      where id = r.id;
    insert into public.sn_log (item_id, by_id, by_name, action, data) values (r.id, me, who, case nt when 'publish' then case when r.status = 'shown' then 'edit' else 'publish' end when 'send' then 'send' else 'save' end, d);
    if nt = 'send' then
      insert into public.notifications (user_id, kind, title, body, link)
      select p.id, 'reg_sn_new', '📰 Sayt ushın jańa tekst · new text for the website: ' || left(d -> 'title' ->> 'kaa', 90), who, 'sitenews.html#i' || r.id
        from public.profiles p where p.role = 'admin' and p.id <> me;
    end if;
    msg := case when nt = 'publish' and r.status = 'waiting' then 'yes' end;

  elsif p_action = 'return' then
    if not adm then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
    if r.status <> 'waiting' then return jsonb_build_object('ok', false, 'error', 'changed'); end if;
    nt := btrim(coalesce(q ->> 'note', ''));
    if char_length(nt) not between 3 and 400 then return jsonb_build_object('ok', false, 'error', 'note'); end if;
    update public.sn_items set status = 'returned', note = nt, rev = rev + 1, updated_at = now() where id = r.id;
    insert into public.sn_log (item_id, by_id, by_name, action) values (r.id, me, who, 'return');
    msg := 'no';

  elsif p_action = 'back' then                                -- the writer takes a waiting text back to correct it
    if r.status <> 'waiting' then return jsonb_build_object('ok', false, 'error', 'changed'); end if;
    update public.sn_items set status = 'draft', rev = rev + 1, updated_at = now() where id = r.id;
    insert into public.sn_log (item_id, by_id, by_name, action) values (r.id, me, who, 'back');

  elsif p_action in ('hide', 'show') then
    if not adm then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
    if r.status <> (case p_action when 'hide' then 'shown' else 'hidden' end) then return jsonb_build_object('ok', false, 'error', 'changed'); end if;
    update public.sn_items set status = case p_action when 'hide' then 'hidden' else 'shown' end, rev = rev + 1, updated_at = now() where id = r.id;
    insert into public.sn_log (item_id, by_id, by_name, action) values (r.id, me, who, p_action);

  elsif p_action = 'delete' then
    if r.published_at is not null then return jsonb_build_object('ok', false, 'error', 'hideonly'); end if;
    if not adm and r.status = 'waiting' then return jsonb_build_object('ok', false, 'error', 'locked'); end if;
    delete from public.sn_items where id = r.id;

  elsif p_action in ('people', 'writer_add', 'writer_del') then
    if not adm then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
    if p_action <> 'people' then
      begin w := (q ->> 'profile')::uuid; exception when others then w := null; end;
      if not exists (select 1 from public.profiles where id = w and role = 'teacher') and p_action = 'writer_add' then return jsonb_build_object('ok', false, 'error', 'person'); end if;
      if p_action = 'writer_add' then 
        insert into public.sn_writers (profile_id, added_by) values (w, who) on conflict do nothing;
        if found then insert into public.notifications (user_id, kind, title, link) values (w, 'reg_sn_writer', '📰 Endi mektep saytına jańalıq jaza alasız · you can now write news for the school website', 'sitenews.html'); end if;
      else delete from public.sn_writers where profile_id = w; end if;
    end if;
    return jsonb_build_object('ok', true, 'people', coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'name', p.full_name, 'admin', p.role = 'admin',
        'writer', exists (select 1 from public.sn_writers s where s.profile_id = p.id)) order by p.full_name) from public.profiles p where p.role in ('admin', 'teacher')), '[]'::jsonb));

  elsif p_action <> 'list' then
    return jsonb_build_object('ok', false, 'error', 'action');
  end if;

  if msg is not null and r.author_id is not null and r.author_id <> me then
    insert into public.notifications (user_id, kind, title, body, link) values (r.author_id, 'reg_sn_' || msg,
      case msg when 'yes' then '✅ Tekstińiz saytqa shıqtı · your text is on the website: ' else '↩️ Tekstińiz dúzetiwge qaytarıldı · please correct your text: ' end || left(r.data -> 'title' ->> 'kaa', 90),
      case msg when 'no' then nt end, 'sitenews.html#i' || r.id);
  end if;

  -- the list: what a line needs, not the whole texts
  return jsonb_build_object('ok', true, 'admin', adm, 'id', r.id, 'items', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind, 'status', x.status,
      'title', x.data -> 'title', 'langs', (select jsonb_agg(l.k) from unnest(array['kaa', 'en', 'uz', 'ru']) l(k) where x.data -> 'title' ->> l.k <> '' and x.data -> 'text' ->> l.k <> ''),
      'date', x.data ->> 'date', 'tag', x.data ->> 'tag', 'photo', x.data -> 'photos' -> 0, 'photos', jsonb_array_length(coalesce(x.data -> 'photos', '[]'::jsonb)),
      'look', x.data ->> 'look', 'starts', x.data ->> 'starts', 'ends', x.data ->> 'ends', 'slug', x.slug, 'rev', x.rev, 'note', x.note, 'author', x.author_name,
      'mine', x.author_id is not distinct from me, 'updated_at', x.updated_at, 'published_at', x.published_at) order by x.id desc)
    from (select * from public.sn_items where adm or author_id = me order by id desc limit 1500) x), '[]'::jsonb));
end $$;
revoke all on function public.sn_desk(text, jsonb) from public, anon;
grant execute on function public.sn_desk(text, jsonb) to authenticated;

-- ---------- the number in the menu, and the storage dashboard: two small changes in place ----------
-- snw = 1: this person may write, so the menu shows the page
do $do$
declare d text; n text;
begin
  d := pg_get_functiondef('public.menu_counts()'::regprocedure);
  if position('sn_items' in d) = 0 then
    n := replace(d, 'select jsonb_build_object(', 'select jsonb_build_object(''sitenews'', case when adm then (select count(*) from public.sn_items s where s.status = ''waiting'') else 0 end,
    ''snw'', case when public.sn_can_write(me) then 1 else 0 end,');
    if n = d then raise exception '207: menu_counts() looks different from 205, please check by hand'; end if;
    execute n;
  end if;
  if to_regprocedure('public.sd_feature(text,text)') is null then return; end if;
  d := pg_get_functiondef('public.sd_feature(text,text)'::regprocedure);
  if position('|rv_' in d) > 0 and position('|sn_' in d) = 0 then execute replace(d, '|rv_', '|sn_|rv_'); end if;
end $do$;
