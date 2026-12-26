-- 213: students, test results, graduates, admissions abroad and homepage figures changed in the portal. Invented people only (the first values are the website's own).
-- Own empty database with small stand-ins:
--   createdb kq_wr; psql -v ON_ERROR_STOP=1 -d kq_wr -f portal/tests/rls/213-site-results.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^(assistant_|sn_|rv_)' then 'website' else 'other' end $$;
create table public.stf_people (slug text primary key, kind text, status text default 'here', data jsonb);
create table public.academic_years (id text primary key, starts_on date, is_current boolean);
create table public.classes (id bigint primary key, name text, grade int, letter text);
create table public.students (id uuid primary key default gen_random_uuid(), full_name text, status text, current_class_id bigint, left_reason text);
create table public.certs (student_id uuid, level text);
create function public.cert_public() returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(st.full_name), '[]') from (select s.id, s.full_name from public.students s join public.classes c on c.id = s.current_class_id where s.status = 'studying'
    union all select s.id, s.full_name from public.students s where s.status = 'graduated' and s.left_reason ~ '\d{4}-jılı pitkergen') st $$;
create function public.cert_matrix() returns jsonb language sql stable security definer set search_path = '' as $$ select coalesce(jsonb_agg(s.full_name), '[]') from public.students s where s.status = 'studying' $$;
create function public.student_birthdays_public(p_days int default 31) returns table (full_name text) language sql stable security definer set search_path = 'public' as $$ select s.full_name from public.students s where s.status = 'studying' $$;
create function public.olymp_public() returns jsonb language sql stable security definer set search_path = '' as $$
  select case when true then (select coalesce(jsonb_agg(x - 'student' order by n), '[]') from jsonb_array_elements(r.people) with ordinality q(x, n)) else '[]' end
  from (select jsonb_agg(jsonb_build_object('student', s.id, 'name', s.full_name)) || '[{"student": null, "name": "Typed Name"}]' as people from public.students s) r $$;
insert into public.academic_years values ('2025/2026', '2025-09-02', false), ('2026/2027', '2026-09-02', true);
insert into public.classes values (1, '5-A', 5, 'A'), (2, '10-B', 10, 'B');
insert into public.students (id, full_name, status, current_class_id, left_reason) values
  ('00000000-0000-0000-0000-000000000001', 'Úlgieva Aygúl', 'studying', 1, null), ('00000000-0000-0000-0000-000000000002', 'Testov Azat', 'studying', 1, null),
  ('00000000-0000-0000-0000-000000000003', 'Sınawov Berik', 'studying', 2, null), ('00000000-0000-0000-0000-000000000004', 'Pitkergenova Gúl', 'graduated', null, '11A klass, 2027-jılı pitkergen; klass basshısı X'),
  ('00000000-0000-0000-0000-000000000005', 'Pitkergenov Nur', 'graduated', null, '11-B klass, 2027-jılı pitkergen'), ('00000000-0000-0000-0000-000000000006', 'Ketkenov Olim', 'left', null, null);
\i portal/sql/213-site-results.sql
\i portal/sql/213-site-results.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  %', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000213a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000213b1', 'Teacher Example', 'teacher');
create function public.be(x text) returns void language sql as $$ select set_config('t.uid', case when x = '' then '' else '00000000-0000-0000-0000-0000000213' || x end, false) $$;
-- save on top of what is there: the error, or the new number
create function public.sv(k text, p jsonb, lv boolean default null, rv int default null) returns text language plpgsql as $$ declare i jsonb := public.wr_desk('get') -> 'docs' -> k; x jsonb; b jsonb := case when k ~ '^t-' then '{}' else coalesce(i -> 'data', '{}') end; begin
  x := public.wr_desk('save', jsonb_strip_nulls(jsonb_build_object('doc', k, 'rev', coalesce(rv, (i ->> 'rev')::int, 0), 'live', lv)) || jsonb_build_object('data', b || p)); return coalesce(x ->> 'error', x -> 'docs' -> k ->> 'rev', 'gone'); end $$;
create function public.pub() returns jsonb language plpgsql as $$ begin return public.wr_public(); end $$;
create function public.act(a text, q jsonb) returns text language sql as $$ select coalesce(x ->> 'error', 'ok') from public.wr_desk(a, q) x $$;
create function public.names(j jsonb) returns text language sql immutable as $$ select string_agg(x ->> 'n', ', ' order by x ->> 'n') from jsonb_array_elements(j) x $$;
create function public.g(k text, p jsonb default '{}') returns jsonb language sql as $$ select '{"cy": "Питкергенова Гүл", "la": "Pitkergenova Gúl", "sec": "11A", "i": "00000000-0000-0000-0000-000000000004"}'::jsonb || p $$;

select test_ok((select count(*) from wr_docs) = (select count(distinct doc) from wr_log) and (select max(rev) from wr_docs) = 1, 'run twice: the first values are there once');
select test_ok(sd_feature('table', 'wr_docs') = 'website', 'the storage dashboard knows the tables');
select test_ok((select bool_and(wr_slug(p.value ->> 'la') = p.value ->> 'slug') from wr_docs d, jsonb_array_elements(d.data -> 'people') p where d.id ~ '^g-'), 'an address made from a name is the one the website made');
select test_ok((select bool_and(wr_clean(id, data) - 'people' = (data - 'people') and jsonb_array_length(data -> 'people') is not distinct from jsonb_array_length(wr_clean(id, data) -> 'people')) from wr_docs where id ~ '^[gf]'), 'the first values pass their own checks');
select test_ok((select bool_and(wr_clean(id, data) = data) from wr_docs where id in ('insts', 'abroad')), 'institutions and offers too');
select test_ok((select bool_and(wr_clean(id, data) = data) from wr_docs where id ~ '^t-'), 'and the tests');
set role anon; select be('');
select test_fails('select * from public.wr_docs', 'visitors cannot read the tables');
select test_fails('select * from public.wr_pupils', 'nor who is not on the website');
select test_fails('select public.wr_desk(''get'')', 'nor call the desk');
select test_ok(pub() ->> 'year' = '2026/2027' and jsonb_array_length(pub() -> 'pupils') = 3 and pub() #>> '{pupils,0,1}' = '5-A' and pub() #>> '{pupils,2,1}' = '10-B', 'the website reads the year and the students by class');
select test_ok(pub()::text !~ '00000000-0000', 'no internal numbers in the public answer');
reset role; set role authenticated; select be('b1');
select test_ok(act('get', '{}') = 'rights' and act('pupil', '{"id": "00000000-0000-0000-0000-000000000001", "hidden": true}') = 'rights', 'a teacher cannot do anything here');
select be('a1');
-- students
select test_ok(act('pupil', '{"id": "00000000-0000-0000-0000-000000000001", "photo": {"p": "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/site/a.jpg", "s": "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/site/b.jpg"}}') = 'ok' and pub() #>> '{pupils,1,3,s}' like '%/b.jpg', 'a photo of a student');
select test_ok(act('pupil', '{"id": "00000000-0000-0000-0000-000000000001", "photo": {"p": "https://example.com/a.jpg", "s": "https://example.com/b.jpg"}}') = 'photo', 'only from our own store');
select test_ok(act('pupil', '{"id": "00000000-0000-0000-0000-000000000002", "hidden": true}') = 'ok' and pub()::text !~ 'Testov', 'not on the website: gone from the lists');
select test_ok(cert_matrix()::text ~ 'Testov', 'the portal still counts the certificates of that student');
select test_ok(act('pupil', '{"id": "00000000-0000-0000-0000-000000000004", "hidden": true}') = 'action', 'a graduate is not changed in the list of students');
reset role; select be('');
select test_ok(cert_public()::text !~ 'Testov' and cert_public()::text ~ 'Úlgieva' and cert_matrix()::text !~ 'Testov' and olymp_public()::text !~ 'Testov' and olymp_public()::text ~ 'Typed Name'
  and not exists (select 1 from student_birthdays_public() where full_name ~ 'Testov'), 'nor in the certificates, birthdays and olympiads of the website');
update students set full_name = 'Úlgieva Ayguĺ' where id = '00000000-0000-0000-0000-000000000001'; update students set full_name = 'Úlgieva Aygúlim' where id = '00000000-0000-0000-0000-000000000001';
select test_ok((select addr from wr_pupils where student_id = '00000000-0000-0000-0000-000000000001') = 'Úlgieva Aygúl', 'a corrected name keeps the first address');
set role authenticated; select be('a1');
-- tests
select test_ok(sv('t-2026-2-5', '{"d": "2026-12-20", "rows": [{"i": "00000000-0000-0000-0000-000000000001", "n": "Old Spelling", "c": "5-A", "t": 71.25, "ok": 20, "qn": 40, "s": {"ma": 80, "en": 61.5}}, {"i": "00000000-0000-0000-0000-000000000002", "n": "Testov Azat", "c": "5-A", "t": 50, "s": {"ma": 50}}]}') = '1', 'a new test');
select test_ok(not pub() -> 'tests' @> '[{"t": 2}]', 'waits in the portal until it is published');
select test_ok(wr_desk('get') #>> '{docs,t-2026-2-5,data,count}' = '2' and not wr_desk('get') #> '{docs,t-2026-2-5,data}' ? 'rows' and jsonb_array_length(wr_desk('doc', '{"doc": "t-2026-2-5"}') #> '{data,rows}') = 2, 'the list has only the numbers, the test is read when it is opened');
select test_ok(act('show', '{"doc": "t-2026-2-5", "rev": 1, "live": true}') = 'ok', 'published');
select test_ok((select names(x -> 'rows') from jsonb_array_elements(pub() -> 'tests') x where x ->> 't' = '2') = 'Úlgieva Aygúlim', 'the name of today, without the hidden student');
select test_ok(act('show', '{"doc": "t-2026-2-5", "rev": 1, "live": false}') = 'changed', 'two people cannot overwrite each other');
select test_ok(act('drop', '{"doc": "t-2026-2-5", "rev": 2}') = 'live', 'a published test cannot be deleted');
select test_ok(act('show', '{"doc": "t-2026-2-5", "rev": 2, "live": false}') = 'ok' and act('drop', '{"doc": "t-2026-2-5", "rev": 3}') = 'ok' and (select count(*) from jsonb_array_elements(wr_desk('get') -> 'log') l where l ->> 'doc' = 't-2026-2-5') = 4, 'taken off first; it stays in the history');
select test_ok(sv('t-2026-2-5', '{"d": "2026-12-20", "rows": [{"n": "A B", "c": "6-A", "t": 71, "s": {}}]}') = 'name' and sv('t-2026-2-5', '{"d": "2026-12-20", "rows": [{"n": "A B", "c": "5-A", "t": 101, "s": {}}]}') = 'score'
  and sv('t-2026-2-5', '{"d": "2027-12-20", "rows": [{"n": "A B", "c": "5-A", "t": 71, "s": {}}]}') = 'date' and sv('t-2026-2-5', '{"d": "2026-12-20", "rows": [{"n": "A B", "c": "5-A", "t": 71, "s": {}}, {"n": "A B", "c": "5-A", "t": 7, "s": {}}]}') = 'double'
  and sv('t-2026-2-5', '{"d": "2026-12-20", "rows": [{"n": "A <b>", "c": "5-A", "t": 71, "s": {}}]}') = 'name', 'wrong class, score, date, a student twice, code in a name');
-- graduates
select test_ok(sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x'), '{"cy": "Питкергенов Нур", "la": "Pitkergenov Nur", "sec": "11B", "i": "00000000-0000-0000-0000-000000000005", "inst": "ksu", "f": "eng", "hide": true}'::jsonb), 'secs', '{"11A": {"head": "Үлгиев Анвар"}, "11B": {}}'::jsonb)) = '1', 'a new class');
select test_ok(not pub() -> 'grads' @> '[{"y": "2026/2027"}]' and wr_desk('get') #>> '{docs,g-2027,data,people,0,slug}' = 'pitkergenova-gul', 'a draft with addresses');
select test_ok(sv('g-2027', '{}', true) = '2' and pub() -> 'grads' @> '[{"y": "2026/2027"}]' and pub()::text ~ 'Pitkergenova' and pub()::text !~ 'Pitkergenov Nur' and jsonb_array_length((select x -> 'people' from jsonb_array_elements(pub() -> 'grads') x where x ->> 'y' = '2026/2027')) = 2, 'on the website: the hidden one is only counted');
select test_ok(sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x', '{"cy": "Питкергенова Гүлнар", "la": "Pitkergenova Gúlnar", "slug": "pitkergenova-gul"}')), 'secs', '{"11A": {}}'::jsonb)) = '3' and wr_desk('get') #>> '{docs,g-2027,data,people,0,slug}' = 'pitkergenova-gul', 'a corrected name keeps the address');
select test_ok(sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x'), g('x', '{"cy": "Питкергенова Гүлжан", "i": ""}')))) = '4' and wr_desk('get') #>> '{docs,g-2027,data,people,1,slug}' = 'pitkergenova-gul-2', 'two people with one name have two addresses');
select test_ok(sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x'), g('x')))) = 'double' and sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x', '{"inst": "nowhere", "f": "eng"}')))) = 'inst'
  and sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x', '{"inst": "ksu"}')))) = 'field' and sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x', '{"cy": "Pitkergenova"}')))) = 'name'
  and sv('g-2027', jsonb_build_object('people', jsonb_build_array(g('x', '{"sec": ""}')))) = 'class', 'the checks of a graduate');
select test_ok(sv('g-2028', jsonb_build_object('people', jsonb_build_array(g('x')), 'secs', '{"11A": {}}'::jsonb)) = 'double', 'nobody graduates twice');
-- institutions, abroad, figures
select test_ok(act('save', jsonb_build_object('doc', 'insts', 'rev', 1, 'data', (wr_desk('get') #> '{docs,insts,data}') - 'ksu')) = 'used', 'an institution with graduates stays');
select test_ok(sv('insts', '{"x_new": ["Jańa institut", "", "", "", "bukhara", "uni", "JI"]}') = '2', 'an own institution');
select test_ok(sv('abroad', '{"offers": [{"student": ["A B"], "uni": "Nowhere", "country": "us", "date": "2026", "grad": "2025/2026"}]}') = 'uni' and sv('abroad', '{"unis": {"X": ["javascript:alert(1)", null, null]}}') = 'uni', 'offers only from known universities, addresses only http');
select test_ok(sv('figs', '{"tiles": [{"k": "uni"}, {"k": "uni"}, {"k": "certs"}, {"k": "exams"}, {"k": "teach"}, {"k": "own", "v": "5", "t": ["x"]}]}') = 'twice' and sv('figs', '{"asof": "2027-13"}') = 'asof' and sv('figs', '{"asof": "2027-01"}') = '2'
  and sv('figs', '{"tiles": [{"k": "own", "v": "5", "t": ["x"]}, {"k": "uni"}, {"k": "certs"}, {"k": "exams"}, {"k": "teach"}, {"k": "own", "v": "5", "t": ["x"]}]}') = 'figure', 'the figures');
select test_ok((wr_desk('version', jsonb_build_object('id', (select l -> 'id' from jsonb_array_elements(wr_desk('get') -> 'log') l where l ->> 'doc' = 'figs' order by (l ->> 'id')::int limit 1))) #>> '{data,asof}') = '2026-12', 'an old version can be read');
