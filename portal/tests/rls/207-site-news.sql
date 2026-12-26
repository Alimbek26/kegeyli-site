-- 207: news and announcements written in the portal. Invented people only. Own empty database with small stand-ins:
--   createdb kq_sn; psql -v ON_ERROR_STOP=1 -d kq_sn -f portal/tests/rls/207-site-news.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create table public.notifications (id bigint generated always as identity, user_id uuid, kind text, title text, body text, link text, read_at timestamptz, created_at timestamptz default now());
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^(assistant_|rv_)' then 'website' else 'other' end $$;
create function public.menu_counts() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean; res jsonb;
begin
  adm := public.is_admin();
  select jsonb_build_object(
    'uploads', case when adm then 3 else 0 end) into res;
  return res;
end $$;
\i portal/sql/207-site-news.sql
\i portal/sql/207-site-news.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  % (allowed)', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000207a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000207a2', 'Second Admin', 'admin'),
  ('00000000-0000-0000-0000-0000000207b1', 'Writer Example', 'teacher'), ('00000000-0000-0000-0000-0000000207b2', 'Other Writer', 'teacher'), ('00000000-0000-0000-0000-0000000207b3', 'Plain Teacher', 'teacher'), ('00000000-0000-0000-0000-0000000207c1', 'Student Example', 'student');
create function public.be(x text) returns void language sql as $$ select set_config('t.uid', case when x = '' then '' else '00000000-0000-0000-0000-0000000207' || x end, false) $$;
create function public.news(p jsonb default '{}') returns jsonb language sql as $$ select '{"title":{"kaa":"Jańa jıl keshesi ótti","en":"The New Year’s party"},"text":{"kaa":"Mektebimizde bayram keshesi boldı.\n\nHámmege raxmet!"},"date":"2026-12-26","tag":"event","photos":[{"u":"https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/news/2026/12/a-b.webp","t":"https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/news/2026/12/a-t.webp","y":20}]}'::jsonb || p $$;
create function public.notice(p jsonb default '{}') returns jsonb language sql as $$ select jsonb_build_object('title', '{"kaa":"Erteń sabaq joq"}'::jsonb, 'text', '{"kaa":"Suwıq sebepli sabaq bolmaydı."}'::jsonb, 'look', 'urgent', 'bar', true,
  'starts', to_char(now() at time zone 'Asia/Tashkent' - interval '1 hour', 'YYYY-MM-DD HH24:MI'), 'ends', to_char(now() at time zone 'Asia/Tashkent' + interval '1 day', 'YYYY-MM-DD HH24:MI')) || p $$;
create function public.save(k text, d jsonb, nx text default 'draft', i bigint default null, rv int default null) returns text language sql as $$
  select coalesce(x ->> 'error', x ->> 'id') from public.sn_desk('save', jsonb_build_object('kind', k, 'data', d, 'then', nx, 'id', i, 'rev', rv)) x $$;
create function public.act(a text, i bigint, rv int, more jsonb default '{}') returns text language sql as $$ select coalesce(x ->> 'error', 'ok') from public.sn_desk(a, jsonb_build_object('id', i, 'rev', rv) || more) x $$;

-- who gets in
set role anon; select be('');
select test_fails('select * from public.sn_items', 'visitors cannot read the table');
select test_fails($$select public.sn_desk('list')$$, 'visitors cannot open the desk');
select test_ok(sn_public() = '{"news":[],"notices":[]}', 'the website reads an empty list');
set role authenticated;
select be('c1'); select test_ok(sn_desk('list') ->> 'error' = 'rights' and menu_counts() ->> 'snw' = '0', 'a student gets nothing');
select be('b1'); select test_ok(sn_desk('list') ->> 'error' = 'rights' and menu_counts() ->> 'snw' = '0', 'a teacher who was not named gets nothing');
select test_fails($$insert into public.sn_writers (profile_id) values ('00000000-0000-0000-0000-0000000207b1')$$, 'nobody names themselves a writer');
select test_fails('select * from public.sn_log', 'signed-in people cannot read the history directly');
select be('a1');
select test_ok(menu_counts() ->> 'snw' = '1' and sn_desk('writer_add', '{"profile":"00000000-0000-0000-0000-0000000207b1"}') -> 'people' @> '[{"name":"Writer Example","writer":true}]', 'an administrator names a writer');
select test_ok(sn_desk('writer_add', '{"profile":"00000000-0000-0000-0000-0000000207c1"}') ->> 'error' = 'person' and sn_desk('writer_add', '{"profile":"x"}') ->> 'error' = 'person', 'a student cannot be a writer');
select sn_desk('writer_add', '{"profile":"00000000-0000-0000-0000-0000000207b2"}') is not null;

-- checks of the text
select be('b1');
select test_ok(menu_counts() ->> 'snw' = '1' and sn_desk('people') ->> 'error' = 'rights' and sn_desk('writer_add', '{"profile":"00000000-0000-0000-0000-0000000207b3"}') ->> 'error' = 'rights', 'a writer cannot name others');
select test_ok(save('news', news('{"date":"2026-02-31"}')) = 'date' and save('news', news('{"date":"yesterday"}')) = 'date' and save('news', news('{"tag":"x"}')) = 'tag', 'date and kind are checked');
select test_ok(save('news', news('{"photos":[{"u":"https://evil.example/a.jpg","t":"https://evil.example/a.jpg"}]}')) = 'photos' and save('news', news('{"photos":[{"u":"https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/news/\" onerror=x","t":"x"}]}')) = 'photos', 'pictures only from our storage');
select test_ok(save('news', news('{"link":"javascript:alert(1)"}')) = 'link' and save('news', news('{"link":"http://x.example"}')) = 'link' and save('news', news('{"link":"../x"}')) = 'link' and save('news', news('{"link":"https://x.example/\"><b"}')) = 'link' and save('news', news('{"video":"abc"}')) = 'video', 'links and video are checked');
select test_ok(save('notice', notice('{"starts":"2026-12-28 10:00","ends":"2026-12-28 09:00"}')) = 'order' and save('notice', notice('{"starts":"2026-12-28 25:00"}')) = 'when' and save('notice', notice('{"look":"x"}')) = 'look', 'times of an announcement are checked');
select test_ok(save('news', news('{"title":{"kaa":""},"text":{"kaa":""}}')) = 'empty' and save('news', news('{"title":{"kaa":""}}'), 'send') = 'title' and save('news', news('{"text":{"kaa":"Az"}}'), 'send') = 'text', 'Karakalpak title and text are needed');

-- a writer writes, sends, an administrator answers
select test_ok(save('news', news('{"extra":"x","title":{"kaa":"  Jańa   jıl keshesi ótti ","en":"The New Year’s party","fr":"x"}}')) = '1', 'a draft is saved');
select test_ok(x -> 'data' -> 'title' ->> 'kaa' = 'Jańa jıl keshesi ótti' and not x -> 'data' ? 'extra' and not x -> 'data' -> 'title' ? 'fr' and x -> 'data' -> 'text' ->> 'kaa' like E'%boldı.\n\nHámmege%', 'only known fields, tidy text') from (select sn_desk('get', '{"id":1}') -> 'item' x) y;
select test_ok(save('news', news(), 'publish', 1, 2) = 'rights' and act('hide', 1, 2) = 'rights' and act('return', 1, 2, '{"note":"abc"}') = 'rights', 'a writer cannot publish');
select test_ok(save('news', news(), 'draft', 1, 1) = 'changed', 'an old copy does not overwrite a newer one');
select test_ok(save('news', news(), 'send', 1, 2) = '1' and save('news', news(), 'draft', 1, 3) = 'locked' and act('delete', 1, 3) = 'locked', 'sent: waits, and is not changed meanwhile');
select be('b2'); select test_ok(sn_desk('get', '{"id":1}') ->> 'error' = 'found' and sn_desk('list') -> 'items' = '[]', 'another writer does not see it');
select be('a1'); select test_ok(menu_counts() = '{"snw":1,"sitenews":1,"uploads":3}' , 'the number in the menu, and the other numbers stay');
select test_ok(act('return', 1, 3, '{"note":""}') = 'note' and act('return', 1, 3, '{"note":"Please add the date"}') = 'ok' and sn_public() -> 'news' = '[]', 'given back with a reason');
select be('b1'); select test_ok(sn_desk('list') -> 'items' -> 0 ->> 'note' = 'Please add the date' and save('news', news(), 'send', 1, 4) = '1', 'corrected and sent again');
select be('a2'); select test_ok(save('news', news('{"title":{"kaa":"Jańa jıl keshesi ótti","en":"The New Year’s party at our big school"}}'), 'publish', 1, 5) = '1', 'an administrator corrects and publishes');
set role anon; select be('');
select test_ok(sn_public() -> 'news' -> 0 ->> 'slug' = '2026-12-26-the-new-years-party-at-our-1', 'the address: ' || (sn_public() -> 'news' -> 0 ->> 'slug'));
select test_ok(sn_public()::text !~ '(Writer|Admin|Example|rev|note)', 'nothing about who wrote it') ;
set role authenticated;
select be('b1'); select test_ok(save('news', news(), 'draft', 1, 6) = 'locked' and act('delete', 1, 6) = 'hideonly', 'a writer cannot change what is on the website');
select be('a1'); select test_ok(save('news', news('{"title":{"kaa":"Basqa atama","en":"Another title"}}'), 'publish', 1, 6) = '1' and sn_public() -> 'news' -> 0 ->> 'slug' like '%the-new-years-party%', 'the address stays after a correction');
select test_ok(save('news', news(), 'draft', 1, 7) = 'locked' and act('delete', 1, 7) = 'hideonly', 'published things are never deleted');
select test_ok(act('hide', 1, 7) = 'ok', 'taken off the website'); select test_ok(sn_public() -> 'news' = '[]' and act('show', 1, 8) = 'ok', 'it is not there any more'); select test_ok(jsonb_array_length(sn_public() -> 'news') = 1, 'and back again');
select test_ok(jsonb_array_length(l) = 8 and l -> 0 ->> 'action' = 'show' and l -> 2 ->> 'action' = 'edit' and l -> 3 -> 'data' -> 'title' ->> 'en' like '%big school', 'every version is kept') from (select sn_desk('get', '{"id":1}') -> 'log' l) x;
select test_ok(save('news', news(jsonb_build_object('date', to_char(now() + interval '3 days', 'YYYY-MM-DD'))), 'publish') = '2', 'news for a later day is saved'); select test_ok(jsonb_array_length(sn_public() -> 'news') = 1, 'news with a later date waits for its day');
select test_ok(save('news', news('{"title":{"kaa":"Жаңа жыл"}}'), 'publish') = '3', 'a title in Cyrillic letters'); select test_ok(exists (select 1 from jsonb_array_elements(sn_public() -> 'news') x where x ->> 'slug' = '2026-12-26-3'), 'a title without Latin letters still gets an address');
select test_ok(save('notice', notice(), 'publish') = '4', 'an announcement is published'); select test_ok(sn_public('notice') -> 'notices' -> 0 ->> 'look' = 'urgent' and (sn_public('notice') -> 'notices' -> 0 ->> 'bar')::boolean and sn_public('notice') -> 'news' = '[]', 'an announcement is public at once');
select test_ok(save('notice', notice('{"starts":"2026-01-01 08:00","ends":"2026-01-02 08:00"}'), 'publish') = '5', 'an old announcement is saved'); select test_ok(jsonb_array_length(sn_public() -> 'notices') = 1, 'an old announcement leaves the website');
select be('b1'); select test_ok(save('notice', notice(), 'send') = '6' and act('back', 6, 2) = 'ok' and act('delete', 6, 3) = 'ok' and sn_desk('get', '{"id":6}') ->> 'error' = 'found', 'a writer takes back and deletes an own draft');
select be('a1'); select sn_desk('writer_del', '{"profile":"00000000-0000-0000-0000-0000000207b1"}') is not null; select be('b1'); select test_ok(sn_desk('list') ->> 'error' = 'rights', 'a removed writer is out');
reset role;
select test_ok(count(*) filter (where kind = 'reg_sn_new') = 6 and count(*) filter (where kind = 'reg_sn_no' and body = 'Please add the date') = 1 and count(*) filter (where kind = 'reg_sn_yes') = 1, 'notices to administrators and to the writer') from public.notifications;
select test_ok(sd_feature('db', 'sn_items') = 'website' and sd_feature('db', 'rv_reviews') = 'website', 'storage dashboard knows the tables');
