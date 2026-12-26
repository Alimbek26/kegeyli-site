-- 206: olympiad results. Invented people only. Own empty database with small stand-ins:
--   createdb kq_ol; psql -v ON_ERROR_STOP=1 -d kq_ol -f portal/tests/rls/206-olympiads.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create table public.students (id uuid primary key, full_name text);
create table public.teachers (slug text primary key, full_name text, name_cyr text);
create table public.files (id uuid primary key, visibility text, key text, name text, mime text, size bigint, purpose text, status text, owner_id uuid);
create table public.notifications (id bigint generated always as identity, user_id uuid, kind text, title text, body text, link text, read_at timestamptz);
create function public.menu_counts() returns jsonb language plpgsql stable security definer set search_path = '' as $$ declare adm boolean := public.is_admin(); begin
  return jsonb_build_object(
    'uploads', case when adm then 7 else 0 end); end $$;
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
\i portal/sql/206-olympiads.sql
\i portal/sql/206-olympiads.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_err(s text, e text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then if sqlerrm ~ e then raise warning 'PASS  %', l; return; end if; raise exception 'FAIL  % (%)', l, sqlerrm; end; raise exception 'FAIL  % (allowed)', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000206a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000206b1', 'Teacher Example', 'teacher'), ('00000000-0000-0000-0000-0000000206c1', 'Pupil Example', 'student');
insert into public.students values ('00000000-0000-0000-0000-0000000206d1', 'Testova Aygul'); insert into public.teachers values ('ustaz-a', 'Ustazov Aman');
insert into public.files select ('00000000-0000-0000-0000-0000000206f' || n)::uuid, v, 'olympiad/' || v || n || '.jpg', 'secret-name.jpg', 'image/jpeg', 10, p, 'ready', o::uuid from (values
  (1, 'private', 'olympiad', '00000000-0000-0000-0000-0000000206a1'), (2, 'public', 'olympiad', '00000000-0000-0000-0000-0000000206a1'), (3, 'private', 'olympiad', '00000000-0000-0000-0000-0000000206c1'),
  (4, 'private', 'exam-certs', '00000000-0000-0000-0000-0000000206a1'), (5, 'public', 'olympiad', '00000000-0000-0000-0000-0000000206a1')) x(n, v, p, o);
create function public.res(p jsonb default '{}') returns jsonb language sql as $$ select '{"year":"2025/2026","stage":"republic","award":"bronze","subject":"math","name":{"kaa":"Sınaq olimpiadası","en":" Test   Olympiad "},"people":[{"student":"00000000-0000-0000-0000-0000000206d1","name":"Aygul Testova","ru":"Айгуль Тестова","grade":10,"letter":"b"}],"teacher_slug":"ustaz-a","score":"96,6"}'::jsonb || p $$;
grant execute on all functions in schema public to anon, authenticated; revoke execute on function public.ol_home(), public.ol_save(jsonb), public.ol_words(jsonb,int), public.ol_admin() from anon;
\i portal/sql/206-olympiads.sql
select test_ok((select count(*) = 6 and bool_and(name ?& array['kaa', 'en', 'uz', 'ru']) from public.olymp_results), 'the six typed results are there once, in four languages');
select test_ok((select r ->> 'news' like '2026-12-03-%' and r #>> '{people,0,letter}' = 'B' from jsonb_array_elements(olymp_public()) r where r ->> 'award' = 'p3' and r ->> 'stage' = 'region'), 'the first one is complete');
truncate public.olymp_results restart identity cascade;

set role anon;
select test_err('select * from public.olymp_results', 'permission', 'visitors read no table');
select test_err('select public.ol_home()', 'permission', 'visitors cannot open the desk');
select test_ok(olymp_public() = '[]', 'the website gets an empty list');
set role authenticated;
select set_config('t.uid', '00000000-0000-0000-0000-0000000206b1', false);
select test_ok(ol_home() = '[]', 'a teacher starts with an empty list');
select test_err('select public.ol_file_public(1, null)', 'only an admin', 'a teacher cannot change pictures');
select test_err('select * from public.olymp_files', 'permission', 'no direct reading');
select set_config('t.uid', '00000000-0000-0000-0000-0000000206a1', false);
select test_err(format('select public.ol_save(res(%L))', x), e, 'refused: ' || e) from (values ('{"stage":"moon"}', 'ol: stage'), ('{"award":null}', 'ol: award'), ('{"name":{"en":"Only English"}}', 'ol: name'), ('{"year":"2025/2027"}', 'ol: year'),
  ('{"held_on":"2099-01-01"}', 'ol: date'), ('{"held_on":"abc"}', 'ol: date'), ('{"score":"many"}', 'ol: score'), ('{"people":[{"name":"A"}]}', 'ol: people'), ('{"people":[{"name":"Aygul T","grade":12}]}', 'ol: people'),
  ('{"people":[{"name":"Aygul T","student":"00000000-0000-0000-0000-0000000206d9"}]}', 'ol: people'), ('{"teacher_slug":"nobody"}', 'ol: teacher'), ('{"subject":"<b>"}', 'ol: subject'), ('{"news":"https://example.com/"}', 'ol: news'), ('{"id":99}', 'ol: gone')) v(x, e);
select test_ok(ol_save(res()) = 1, 'saved');
select test_ok(h ->> 'score' = '96.6' and h -> 'name' ->> 'en' = 'Test Olympiad' and h -> 'people' -> 0 ->> 'letter' = 'B' and h ->> 'by' = 'Admin Example', 'cleaned and read back') from (select ol_home() -> 0 h) x;
select ol_save(res('{"held_on":"2024-08-31","year":"2020/2021","published":false}'));
select test_ok(ol_home() -> 1 ->> 'year' = '2023/2024', 'the date gives the school year (31 Aug belongs to the old one)');
select ol_save(res('{"held_on":"2024-09-01","published":false}'));
select test_ok(ol_home() -> 2 ->> 'year' = '2024/2025', '1 September begins a new year');
select test_err($$select public.ol_save(res('{"id":1,"seen":"2020-01-01"}'))$$, 'ol: changed', 'an old open page overwrites nothing');
select test_err($$select public.ol_file(1, '00000000-0000-0000-0000-0000000206f3')$$, 'ol: file', 'a file of a pupil is refused');
select test_err($$select public.ol_file(1, '00000000-0000-0000-0000-0000000206f4')$$, 'ol: file', 'a file from another folder is refused');
select test_err($$select public.ol_file(1, '00000000-0000-0000-0000-0000000206f2')$$, 'ol: file', 'a public file cannot be the original');
select test_ok(ol_file(1, '00000000-0000-0000-0000-0000000206f1', true, '[[0.1,0.1,0.2,0.2]]') = 1, 'a document is added');
select test_err($$select public.ol_file_public(1, '00000000-0000-0000-0000-0000000206f1')$$, 'ol: file', 'the original can never be the public picture');
select test_ok(olymp_public() -> 0 -> 'photos' = '[]', 'no public copy, no picture');
select test_ok(ol_file_public(1, '00000000-0000-0000-0000-0000000206f2') is null, 'the covered copy is joined');
set role anon;
select test_ok(jsonb_array_length(p) = 1 and p #>> '{0,teacher,name}' = 'Ustazov Aman' and p -> 0 -> 'photos' = '["olympiad/public2.jpg"]' and p -> 0 -> 'people' -> 0 ->> 'name' = 'Aygul Testova' and p::text !~ '206d1|secret|private|Admin|206f', 'the website: one result, the public picture, nothing private') from (select olymp_public() p) x;
set role authenticated;
select test_ok(ol_file_public(1, '00000000-0000-0000-0000-0000000206f5') = '00000000-0000-0000-0000-0000000206f2', 'a new copy gives the old file back for deleting');
select ol_save(res(jsonb_build_object('id', 1, 'seen', ol_home() -> 0 ->> 'updated_at', 'show_names', false)));
select test_ok(p -> 'people' = '[]' and p -> 'photos' = '[]' and p -> 'teacher' = 'null' and p::text !~ 'Aygul|Айгуль', 'names off: no name, no teacher, no picture') from (select olymp_public() -> 0 p) x;
select ol_delete(1); select test_ok(olymp_public() = '[]' and ol_home() -> 0 ->> 'deleted_at' is not null, 'deleted: off the website, still kept');
select ol_delete(1, true); select test_ok(jsonb_array_length(olymp_public()) = 1, 'restored');
select test_ok(array_length(ol_file_del(1), 1) = 2, 'removing a document names both files');
-- a teacher sends a result, an administrator accepts it
reset role;
insert into public.files values ('00000000-0000-0000-0000-0000000206e1', 'private', 'olympiad/t1.jpg', 't.jpg', 'image/jpeg', 10, 'olympiad', 'ready', '00000000-0000-0000-0000-0000000206b1');
set role authenticated;
select set_config('t.uid', '00000000-0000-0000-0000-0000000206c1', false);
select test_err('select public.ol_home()', 'only staff', 'a pupil cannot open the page');
select test_err('select public.ol_save(res())', 'only staff', 'a pupil cannot save');
select set_config('t.uid', '00000000-0000-0000-0000-0000000206b1', false);
select test_ok(ol_save(res('{"published":true}')) > 0, 'a teacher sends a result');
create temp table w as select (ol_home() -> 0 ->> 'id')::bigint id;
select test_ok(jsonb_array_length(h) = 1 and (h -> 0 ->> 'waiting')::boolean and not (h -> 0 ->> 'published')::boolean, 'it waits, and the teacher sees only the own one') from (select ol_home() h) x;
select test_ok(jsonb_array_length(olymp_public()) = 1, 'it is not on the website');
select test_ok(ol_file(id, '00000000-0000-0000-0000-0000000206e1', true) > 0, 'the teacher adds the document') from w;
select test_ok(not (ol_home() #>> '{0,files,0,on_site}')::boolean, 'a teacher cannot choose a picture for the website');
select test_err(format('select public.ol_file(%s, %L)', id, '00000000-0000-0000-0000-0000000206f1'), 'ol: file', 'a document of somebody else is refused') from w;
select test_err('select public.ol_save(res(''{"id":1}''))', 'ol: gone', 'a result of somebody else cannot be changed');
select test_err('select public.ol_delete(1)', 'ol: gone', 'or deleted');
select test_err('select public.ol_delete(1, true)', 'only an admin', 'or restored');
select ol_save(res());
select set_config('t.uid', '00000000-0000-0000-0000-0000000206a1', false);
reset role;
select test_ok(count(*) = 1 and bool_and(user_id = '00000000-0000-0000-0000-0000000206a1' and title !~ 'Aygul'), 'one quiet notice for the administrator, no name of a student') from public.notifications;
set role authenticated;
select test_ok(menu_counts() = '{"uploads":7,"olympiads":2}', 'the number in the menu');
select ol_save(res(jsonb_build_object('id', id, 'seen', (select x ->> 'updated_at' from jsonb_array_elements(ol_home()) x where (x ->> 'id')::bigint = id and x ->> 'sent_by' = 'Teacher Example'), 'published', true))) from w;
select test_ok(jsonb_array_length(olymp_public()) = 2 and menu_counts() ->> 'olympiads' = '1', 'accepted: on the website, no longer waiting');
select set_config('t.uid', '00000000-0000-0000-0000-0000000206b1', false);
select test_err(format('select public.ol_save(res(%L))', jsonb_build_object('id', id)), 'ol: closed', 'after that the teacher cannot change it') from w;
select test_err(format('select public.ol_delete(%s)', id), 'ol: closed', 'or delete it') from w;
reset role;
select test_ok(exists (select 1 from public.notifications where kind = 'cert_ol_ok' and user_id = '00000000-0000-0000-0000-0000000206b1'), 'the teacher is told');
