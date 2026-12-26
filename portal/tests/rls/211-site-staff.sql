-- 211: teachers and staff changed in the portal. New people are invented. Own empty database with small stand-ins:
--   createdb kq_stf; psql -v ON_ERROR_STOP=1 -d kq_stf -f portal/tests/rls/211-site-staff.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^(assistant_|sn_|si_|rv_)' then 'website' else 'other' end $$;
create table public.academic_years (id text primary key, is_current boolean);
create table public.classes (id bigint generated always as identity primary key, year_id text, name text);
create table public.teachers (slug text primary key, full_name text not null, name_cyr text, subject text, head_classes text[] not null default '{}', profile_id uuid unique references public.profiles on delete set null,
  updated_at timestamptz default now(), kind text not null default 'teacher' constraint teachers_kind_check check (kind in ('teacher', 'leader')), position text, task_level text);
create table public.staff_emails (email text primary key, name_key text not null);
create function public.assign_class_head(p_class bigint, p_slug text) returns void language plpgsql security definer set search_path = '' as $$
declare v text; begin
  if not public.is_admin() then raise exception 'admin'; end if; select name into v from public.classes where id = p_class;
  update public.teachers set head_classes = array_remove(head_classes, v) where v = any(head_classes) and slug is distinct from p_slug;
  if p_slug is not null then update public.teachers set head_classes = (select array_agg(distinct x order by x) from unnest(array_append(head_classes, v)) x) where slug = p_slug; end if; end $$;
create function public.qx_staff() returns table (id text, job text) language sql security definer as $$ select t.slug, coalesce(t.position, t.subject) job from public.teachers t
    union all select 'p', 'p' where false $$;
insert into public.academic_years values ('old', false), ('now', true);
insert into public.classes (year_id, name) values ('old', '5-A'), ('now', '5-A'), ('now', '10-B'), ('now', '6-A'), ('now', '11-A');
insert into public.profiles values ('00000000-0000-0000-0000-0000000209a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000209b1', 'Teacher Example', 'teacher'), ('00000000-0000-0000-0000-0000000209c1', 'Student Example', 'student');
\i portal/sql/211-site-staff.sql
-- the portal's own list as it is live: the same people, the leaders' positions typed by hand
insert into public.teachers (slug, full_name, name_cyr, subject, kind, position, task_level)
  select slug, data ->> 'la', key, case when kind = 'teacher' then public.stf_word(data -> 'subj') end, case kind when 'teacher' then 'teacher' else 'leader' end, case when kind = 'staff' then 'by hand' end, case when kind = 'staff' then public.stf_level(data -> 'role') end
    from public.stf_people where kind = 'teacher' or data ->> 't' = '';
update public.teachers set head_classes = '{5-A,6-A}', profile_id = '00000000-0000-0000-0000-0000000209b1' where slug = 'aynazarov-qurbanazar';
create temp table before as select * from public.teachers;
\i portal/sql/211-site-staff.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  % (allowed)', l; end $$;
create function public.be(x text) returns void language sql as $$ select set_config('t.uid', case when x = '' then '' else '00000000-0000-0000-0000-0000000209' || x end, false) $$;
create function public.pp(s text) returns jsonb language sql as $$ select x from jsonb_array_elements(public.stf_desk('get') -> 'people') x where x ->> 'slug' = s $$;
-- save on top of what is there now: the error, or the new number
create function public.sv(s text, p jsonb, rv text default null) returns text language plpgsql as $$ declare i jsonb := public.pp(s); x jsonb; begin
  x := public.stf_desk('save', jsonb_build_object('slug', s, 'rev', coalesce(rv, i ->> 'rev'), 'data', (i -> 'data') || p)); return coalesce(x ->> 'error', public.pp(s) ->> 'rev'); end $$;
create function public.ad(k text, p jsonb) returns text language sql as $$ select coalesce(x ->> 'error', x ->> 'slug') from public.stf_desk('save', jsonb_build_object('kind', k, 'data', p)) x $$;
create function public.act(a text, s text, p jsonb default '{}') returns jsonb language sql as $$ select public.stf_desk(a, jsonb_build_object('slug', s, 'rev', public.pp(s) ->> 'rev') || p) $$;
create function public.tt(s text) returns public.teachers language sql security definer as $$ select t from public.teachers t where slug = s $$;
create function public.mail(e text) returns text language sql security definer as $$ select name_key from public.staff_emails where email = e $$;
create function public.rl(x text) returns text language sql security definer as $$ select role from public.profiles where id = ('00000000-0000-0000-0000-0000000209' || x)::uuid $$;

select test_ok((select count(*) = 54 and count(*) filter (where kind = 'teacher') = 44 from stf_people), 'the people of the code are there once');
select test_ok((select bool_and(stf_clean(kind, data) = data) from stf_people), 'every one of them passes the checks unchanged');
select test_ok(not exists (select * from public.teachers except select * from before), 'running the file changes nobody in the portal''s list');
set role anon; select be('');
select test_fails('select * from public.stf_people', 'visitors cannot read the table'); select test_fails('select * from public.stf_log', 'nor the history');
select test_fails($$select public.stf_desk('get')$$, 'visitors cannot open the desk');
select test_ok(jsonb_array_length(stf_public() -> 'people') = 54 and stf_public() -> 'left' = '[]' and stf_public() -> 'heads' ->> '6-A' = 'aynazarov-qurbanazar' and stf_public()::text !~ 'by_name|profile_id|Admin Example', 'the website reads people and class teachers');
set role authenticated;
select be('b1'); select test_ok(stf_desk('get') ->> 'error' = 'rights' and stf_desk('log') ->> 'error' = 'rights', 'a teacher gets nothing');
select be('c1'); select test_ok(stf_desk('save', '{}') ->> 'error' = 'rights', 'a student gets nothing');
select test_fails($$update public.stf_people set pos = 1$$, 'nobody writes the table directly'); select test_fails($$select public.stf_sync('x', null)$$, 'the inner functions are closed');

select be('a1');
select test_ok(stf_desk('get') -> 'classes' = '["5-A", "6-A", "10-B", "11-A"]', 'classes of this year, in order');
select test_ok(sv('aynazarov-ajiniyaz', '{}') = '1', 'saving without a change makes no new version');
select test_ok(sv('aynazarov-ajiniyaz', '{"cat":"first","HACK":1}') = '2' and pp('aynazarov-ajiniyaz') -> 'data' -> 'HACK' is null, 'a change is saved, unknown fields are dropped');
select test_ok(sv('aynazarov-ajiniyaz', '{"cat":"high"}', '1') = 'changed', 'an old page cannot overwrite');
select test_ok(sv('aynazarov-ajiniyaz', '{"la":"Example"}') = 'la' and sv('aynazarov-ajiniyaz', '{"la":"Úlgiev <b>"}') = 'la' and sv('aynazarov-ajiniyaz', '{"cy":"Ulgiev Ulgi"}') = 'cy', 'wrong names are refused');
select test_ok(sv('aynazarov-ajiniyaz', '{"bd":"02-30"}') = 'bd' and sv('aynazarov-ajiniyaz', '{"bd":"2025-01-01"}') = 'bd' and sv('aynazarov-ajiniyaz', '{"bd":"02-29"}') = '3', 'birthday with or without the year');
select test_ok(sv('aynazarov-ajiniyaz', '{"join":"2023-13"}') = 'join' and sv('aynazarov-ajiniyaz', '{"join":"2099"}') = 'join' and sv('aynazarov-ajiniyaz', '{"join":"2023-09"}') = '4', 'since when at the school');
select test_ok(sv('aynazarov-ajiniyaz', '{"subj":"magic"}') = 'subj' and sv('aynazarov-ajiniyaz', '{"subj":["","x","",""]}') = 'subj', 'an unknown subject is refused');
select test_ok(sv('aynazarov-ajiniyaz', '{"edu":[[2018,"ksu","phd"]]}') = 'edu' and sv('aynazarov-ajiniyaz', '{"edu":[["x","ksu","ba"]]}') = 'edu' and sv('aynazarov-ajiniyaz', '{"edu":[["2018",["Úlgi universiteti","","",""],"ma"]]}') = '5', 'education, also another university');
select test_ok(sv('aynazarov-ajiniyaz', '{"ach":[{"t":["","Prize","",""]}]}') = 'ach' and sv('aynazarov-ajiniyaz', '{"ach":[{"t":["<img>","","",""]}]}') = 'ach' and sv('aynazarov-ajiniyaz', '{"ach":[{"t":["Jeńis","","",""],"l":[["javascript:alert(1)",["a","","",""]]]}]}') = 'ach', 'achievements: Karakalpak first, no HTML, no strange links');
select test_ok(sv('aynazarov-ajiniyaz', '{"photo":{"p":"https://evil.example/a.jpg","s":"x"}}') = 'photo' and sv('aynazarov-ajiniyaz', '{"photo":{"p":"https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/site/a.jpg","s":"https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/site/b.jpg"}}') = '6', 'photos only from the school''s store');
select test_ok(sv('aynazarov-ajiniyaz', '{"la":"Aynazarov Ájiniyaz","cy":"Айнаזаров Әжинияз"}') = 'cy' and sv('aynazarov-ajiniyaz', '{"la":"Aynazarov Ájiniyaz","cy":"Айназаров Әжинияз","email":"New@Example.UZ"}') = '7', 'a corrected name');
select test_ok((tt('aynazarov-ajiniyaz')).full_name = 'Aynazarov Ájiniyaz' and mail('new@example.uz') = 'Айназаров Әжинияз' and stf_public() -> 'people' -> 0 ->> 'key' = 'Айназаров Ажинияз', 'the portal follows, the key and the address stay');
select test_ok((tt('nurnazar-uteniyazov')).position = 'by hand' and sv('nurnazar-uteniyazov', '{"phone":"90 111 22 33","tg":"https://t.me/example_name"}') = '2' and (tt('nurnazar-uteniyazov')).position = 'by hand' and pp('nurnazar-uteniyazov') -> 'data' ->> 'phone' = '+998901112233', 'a new phone does not touch position and rights');
select test_ok(sv('nurnazar-uteniyazov', '{"role":"director"}') = 'director', 'only one director');
select test_ok(sv('nurnazar-uteniyazov', '{"role":["Kitapxana járdemshisi","","",""]}') = '3' and (tt('nurnazar-uteniyazov')).position = 'Kitapxana járdemshisi' and (tt('nurnazar-uteniyazov')).task_level is null, 'another position: rights of a deputy end');
select test_ok(sv('nurnazar-uteniyazov', '{"role":"dep_edu"}') = '4' and (tt('nurnazar-uteniyazov')).task_level = 'deputy', 'and come with the position');

select test_ok(ad('teacher', '{"la":"Úlgiev Ǵayrat","cy":"Үлгиев Ғайрат","subj":"math","cat":"","email":"gayrat@example.uz"}') = 'ulgiev-gayrat', 'a new teacher');
select test_ok((tt('ulgiev-gayrat')).subject = 'Matematika' and (tt('ulgiev-gayrat')).kind = 'teacher' and mail('gayrat@example.uz') is not null, 'is in the portal''s list, the e-mail opens the account');
select test_ok(ad('teacher', '{"la":"Úlgiev Ǵayrat","cy":"Үлгиев Ғайратбай","subj":"math"}') = 'twice', 'not twice');
select test_ok(ad('staff', '{"la":"Úlgi Úlgieva","cy":"Үлги Үлгиева","role":"director"}') = 'director' and ad('staff', '{"la":"Úlgi Úlgieva","cy":"Үлги Үлгиева","role":["Medbike","Nurse","Hamshira","Медсестра"]}') = 'ulgi-ulgieva' and (tt('ulgi-ulgieva')).kind = 'leader' and (tt('ulgi-ulgieva')).position = 'Medbike', 'a new member of staff with an own position');
select test_ok(ad('staff', '{"la":"Ǵayrat Úlgiev","cy":"Ғайрат Үлгиев","role":"librarian","t":"nobody"}') = 't' and ad('staff', '{"la":"Ǵayrat Úlgiev","cy":"Ғайрат Үлгиев","role":"librarian","t":"ulgiev-gayrat"}') = 'gayrat-ulgiev' and (tt('ulgiev-gayrat')).position = 'Kitapxanashı' and (tt('gayrat-ulgiev')).slug is null, 'a teacher with a position is one person in the portal');

select test_ok(stf_desk('heads', '{"heads":{"10-B":"ulgiev-gayrat","11-A":"nobody"}}') ->> 'error' = 'heads' and stf_public() -> 'heads' ->> '10-B' is null, 'a wrong class teacher undoes the whole change');
select test_ok(stf_desk('heads', '{"heads":{"10-B":"ulgiev-gayrat","6-A":"ulgiev-gayrat"}}') -> 'heads' = '{"5-A":"aynazarov-qurbanazar","6-A":"ulgiev-gayrat","10-B":"ulgiev-gayrat"}', 'class teachers');

select test_ok(act('leave', 'aynazarov-qurbanazar', '{"on":"2099-01-01"}') ->> 'error' = 'on', 'a wrong day');
select test_ok(act('leave', 'aynazarov-qurbanazar', '{"on":"2026-12-25","close":true,"heads":{"5-A":"ulgiev-gayrat"}}') ->> 'account' = 'closed' and rl('b1') = 'blocked', 'a teacher leaves, the account is closed');
select test_ok((tt('aynazarov-qurbanazar')).kind = 'left' and (tt('aynazarov-qurbanazar')).head_classes = '{}' and stf_public() -> 'heads' ->> '5-A' = 'ulgiev-gayrat', 'the class has a new class teacher');
select test_ok(jsonb_array_length(stf_public() -> 'left') = 1 and stf_public() -> 'left' -> 0 -> 'data' is null and sv('aynazarov-qurbanazar', '{}') = 'action', 'the website gets only the name of someone who left');
select test_ok(not exists (select 1 from qx_staff() where id = 'aynazarov-qurbanazar'), 'nobody can choose them any more');
select test_ok(act('back', 'aynazarov-qurbanazar') ->> 'account' = 'closed' and (tt('aynazarov-qurbanazar')).kind = 'teacher' and pp('aynazarov-qurbanazar') ->> 'status' = 'here', 'and comes back, the account is opened by hand');
select test_ok(act('leave', 'ulgiev-gayrat', '{"on":"2026-12-25"}') ->> 'ok' = 'true' and pp('gayrat-ulgiev') ->> 'status' = 'left' and mail('gayrat@example.uz') is null, 'leaves with the position and the e-mail');
select test_ok(stf_public() -> 'heads' = '{}', 'and without the classes');
select test_ok(act('leave', 'feruza-nizamatdinova', '{"on":"2026-12-25"}') ->> 'ok' = 'true' and sv('ulgi-ulgieva', '{"role":"director"}') = '2' and (tt('ulgi-ulgieva')).task_level = 'director' and act('back', 'feruza-nizamatdinova') ->> 'error' = 'director', 'a new director');
select test_ok(stf_desk('order', '{"slugs":["ulgi-ulgieva","nurnazar-uteniyazov"]}') ->> 'ok' = 'true', 'the order of the staff is saved');
select test_ok((select x ->> 'slug' from jsonb_array_elements(stf_public() -> 'people') x where x ->> 'kind' = 'staff' limit 1) = 'ulgi-ulgieva', 'the order of the staff');
select test_ok((select jsonb_agg(x ->> 'act') from jsonb_array_elements(stf_desk('log', '{"slug":"aynazarov-qurbanazar"}') -> 'log') x) = '["back","leave","start"]', 'history');
reset role;
select test_ok(sd_feature('table', 'stf_people') = 'website', 'the storage dashboard knows the tables');
