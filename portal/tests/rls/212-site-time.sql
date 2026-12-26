-- 212: timetable, bell times, one-day changes and the school calendar changed in the portal. Invented people only (the first values are the website's own).
-- Own empty database with small stand-ins:
--   createdb kq_tc; psql -v ON_ERROR_STOP=1 -d kq_tc -f portal/tests/rls/212-site-time.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^(assistant_|sn_|rv_)' then 'website' else 'other' end $$;
create table public.stf_people (slug text primary key, kind text, status text default 'here', data jsonb);
create function public.stf_heads() returns jsonb language sql stable as $$ select '{"5-A":"ulgi-a"}'::jsonb $$;
create function public.obs_remind() returns int language plpgsql as $$ declare n int := 0;
  bells text[] := array['9:00', '9:50', '10:40', '11:35', '12:25', '13:40', '14:30', '15:20'];
begin raise warning 'bells %', bells[1] || ' ' || bells[8]; return n; end $$;
insert into public.stf_people values ('ulgi-a', 'teacher', 'here', '{"la":"Úlgiev Anwar","cy":"Үлгиев Анвар","subj":"math"}'), ('ulgi-b', 'teacher', 'here', '{"la":"Úlgiev Azat","cy":"Үлгиев Азат","subj":"phys"}'),
  ('ulgi-c', 'teacher', 'left', '{"la":"Testova Aygúl","cy":"Тестова Айгүл","subj":"kaa"}'), ('ofis', 'staff', 'here', '{"la":"Office Person"}');
\i portal/sql/212-site-time.sql
\i portal/sql/212-site-time.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  %', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000212a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000212b1', 'Teacher Example', 'teacher');
create function public.be(x text) returns void language sql as $$ select set_config('t.uid', case when x = '' then '' else '00000000-0000-0000-0000-0000000212' || x end, false) $$;
-- save on top of what is there: the error, or the new number
create function public.sv(k text, p jsonb, rv int default null) returns text language plpgsql as $$ declare i jsonb := public.tc_desk('get') -> 'docs' -> k; x jsonb; begin
  x := public.tc_desk('save', jsonb_build_object('doc', k, 'rev', coalesce(rv, (i ->> 'rev')::int, 0), 'data', coalesce(i -> 'data', '{}') || p)); return coalesce(x ->> 'error', x -> 'docs' -> k ->> 'rev', 'gone'); end $$;
create function public.day(p jsonb) returns text language sql as $$ select coalesce(x ->> 'error', 'ok') from public.tc_desk('day', jsonb_build_object('items', p)) x $$;
-- the next Monday, as text
create function public.mon(n int default 0) returns text language sql as $$ select (tc_today() + 8 - extract(isodow from tc_today())::int + n)::text $$;
grant execute on function public.mon(int) to public;

-- volatile on purpose: they see what the same line has just saved
create function public.pub() returns jsonb language plpgsql as $$ begin return public.tc_public(); end $$;
create function public.chg() returns jsonb language plpgsql as $$ begin return public.tc_changes(); end $$;
select test_ok((select count(*) from tc_docs) = 4 and (select count(*) from tc_log) = 4, 'run twice: the first values are there once');
select test_ok(sd_feature('table', 'tc_docs') = 'website', 'the storage dashboard knows the tables');
select test_ok(position('tc_docs' in pg_get_functiondef('obs_remind()'::regprocedure)) > 0 and obs_remind() = 0, 'the list of observations takes the lesson times from here');
grant execute on function public.tc_today() to anon, authenticated;
set role anon; select be('');
select test_fails('select * from public.tc_docs', 'visitors cannot read the tables');
select test_fails('select * from public.tc_changes_t', 'visitors cannot read who wrote a change');
select test_fails($$select public.tc_desk('get')$$, 'visitors cannot open the desk');
select test_ok(pub() -> 'table' ->> 'from' = '2026-12-17' and (select count(*) from jsonb_object_keys(pub() -> 'table' -> 'classes')) = 17 and pub()::text !~ 'by_|Admin', 'the website reads the values of today and nobody''s name');
set role authenticated;
select be('b1'); select test_ok(tc_desk('get') ->> 'error' = 'rights' and tc_desk('save', '{"doc":"bells","rev":1}') ->> 'error' = 'rights', 'a teacher gets nothing');
select test_fails($$update public.tc_docs set rev = 9$$, 'nobody writes the tables directly');
select test_fails($$select public.tc_clean('bells', '{}')$$, 'the inner functions are closed');

select be('a1');
-- ---- lesson times
select test_ok(sv('bells', '{}') = '1', 'saving without a change makes no new version');
select test_ok(sv('bells', '{"list":[["09:00","09:45"],["09:40","10:25"],["10:30","11:15"],["11:20","12:05"],["12:10","12:55"],["13:00","13:45"],["13:50","14:35"]]}') = 'bells', 'a lesson cannot begin before the one before it ends');
select test_ok(sv('bells', '{"list":[["08:30","09:15"],["09:20","10:05"],["10:10","10:55"],["11:00","11:45"]]}') = 'few', 'fewer lessons than the timetable has: refused');
select test_ok(sv('bells', '{"list":[["08:30","09:15"],["09:20","10:05"],["10:10","10:55"],["11:00","11:45"],["11:50","12:35"],["13:00","13:45"],["13:50","14:35"]]}') = '2', 'new lesson times');
select test_ok(sv('bells', '{}', 1) = 'changed', 'an old page cannot overwrite');
-- ---- subjects
select test_ok(sv('subj', '{"list":[["Matematika","Matematika","","","","#0b5f78"]]}') = 'used', 'a subject with lessons cannot be removed');
select test_ok(sv('subj', jsonb_build_object('list', (tc_desk('get') -> 'docs' -> 'subj' -> 'data' -> 'list') || '[["x-chess","Shaxmat","Chess","","","#0b5f78"]]')) = '2', 'a new subject');
select test_ok(sv('subj', jsonb_build_object('list', (tc_desk('get') -> 'docs' -> 'subj' -> 'data' -> 'list') || '[["x-chess","Taǵı","","","","#0b5f78"]]')) = 'subj' and sv('subj', jsonb_build_object('list', (tc_desk('get') -> 'docs' -> 'subj' -> 'data' -> 'list') || '[["x-b","<b>","","","","#0b5f78"]]')) = 'subj', 'the same subject twice or HTML: refused');
-- ---- the timetable
select test_ok(sv('table', '{"classes":{"5-A":{"mon":{"2":[["Nothing","ulgi-a"]]}}}}') = 'subject' and sv('table', '{"classes":{"5-A":{"mon":{"2":[["Matematika","nobody"]]}}}}') = 'teacher' and sv('table', '{"classes":{"5-A":{"mon":{"2":[["Matematika","ofis"]]}}}}') = 'teacher', 'unknown subject or teacher: refused');
select test_ok(sv('table', '{"classes":{"5-A":{"mon":{"8":[["Matematika","ulgi-a"]]}}}}') = 'few' and sv('table', '{"classes":{"12-A":{}}}') = 'class' and sv('table', '{"classes":{"5-A":{}}}') = 'empty', 'a lesson without a bell, a wrong class, an empty timetable: refused');
select test_ok(sv('table', '{"from":"2026-12-28","classes":{"5-A":{"mon":{"2":[["Matematika","ulgi-a"],["x-chess","ulgi-b"]],"3":[],"4":[["Fizika",""]]},"sat":{"1":[["Fizika",""]]}},"5-B":{"tue":{"1":[["Ana til","ulgi-c"]]}}}}') = '2', 'the timetable is saved');
select test_ok(pub() -> 'table' -> 'classes' = '{"5-A":{"mon":{"2":[["Matematika","ulgi-a"],["x-chess","ulgi-b"]],"4":[["Fizika",""]]}},"5-B":{"tue":{"1":[["Ana til","ulgi-c"]]}}}', 'empty lessons and unknown days are left out');
select test_ok(pub() -> 'names' ->> 'ulgi-a' = 'Úlgiev A' and pub() -> 'names' ->> 'ulgi-b' = 'Úlgiev Az', 'two teachers never get the same short name');
-- ---- the timetable prepared for later
select test_ok(sv('table2', '{"from":"","classes":{"5-A":{}}}') = '1' and pub() -> 'table' ->> 'rev' = '2' and pub()::text !~ 'table2', 'a draft may be empty and is not public');
select test_ok(sv('table2', jsonb_build_object('from', mon(), 'classes', '{"6-A":{"fri":{"1":[["Fizika","ulgi-b"]]}}}'::jsonb)) = '2' and pub() -> 'table' ->> 'from' = '2026-12-28', 'planned for Monday: the website keeps the old one until then');
reset role; update tc_docs set data = data || jsonb_build_object('from', tc_today()) where id = 'table2'; set role anon;
select test_ok(pub() -> 'table' -> 'classes' ? '6-A' and pub() -> 'table' ->> 'rev' = '3', 'on its day the website shows it, also when nobody opened the portal');
set role authenticated;
select test_ok((select d -> 'table' ->> 'rev' = '3' and d -> 'table2' is null from (select tc_desk('get') -> 'docs' d) x) and pub() -> 'table' ->> 'rev' = '3', 'and the portal has it in its place');
select test_ok(sv('table2', jsonb_build_object('from', tc_today(), 'classes', '{"7-A":{"fri":{"1":[["Fizika","ulgi-b"]]}}}'::jsonb)) = 'gone' and pub() -> 'table' -> 'classes' ? '7-A', 'from today: at once');
select test_ok(sv('table2', '{"from":"","classes":{"5-A":{}}}') = '4', 'a new draft gets a new number');
select test_ok(tc_desk('drop', '{"doc":"table2","rev":1}') ->> 'error' = 'changed' and tc_desk('drop', '{"doc":"table","rev":4}') ->> 'error' = 'action' and (tc_desk('drop', '{"doc":"table2","rev":4}') -> 'docs' -> 'table2') is null, 'a draft can be thrown away, the timetable cannot');
select test_ok((select tc_desk('version', jsonb_build_object('id', l ->> 'id')) -> 'data' -> 'classes' ? '5-B' from jsonb_array_elements(tc_desk('get') -> 'log') l where l ->> 'doc' = 'table' and l ->> 'rev' = '2'), 'an old version can be looked at');
-- ---- the calendar
select test_ok(sv('cal', '{"terms":[["2026-09-02","2026-11-03"],["2026-11-01","2026-12-20"],["2027-01-18","2027-03-19"],["2027-03-29","2027-05-25"]]}') = 'terms' and sv('cal', '{"terms":[]}') = 'terms' and sv('cal', '{"year":"2026/2028"}') = 'year', 'terms on top of each other: refused');
select test_ok(sv('cal', '{"off":[{"d":"2027-03-22","k":"navruz"},{"d":"2026-12-08","k":"constitution"},{"d":"2027-02-05","n":["Qar kúni","Snow day","",""]}]}') = '2' and pub() -> 'cal' -> 'off' -> 0 ->> 'd' = '2026-12-08' and pub() -> 'cal' -> 'off' -> 1 -> 'n' ->> 1 = 'Snow day', 'days off are put in order, an own name is kept');
select test_ok(sv('cal', '{"off":[{"d":"2027-03-22","k":"navruz"},{"d":"2027-03-22","k":"extra"}]}') = 'off' and sv('cal', '{"off":[{"d":"2028-03-22","k":"navruz"}]}') = 'off' and sv('cal', '{"off":[{"d":"2027-03-22","k":"zzz"}]}') = 'off' and sv('cal', '{"off":[{"d":"2027-03-22","n":["",""]}]}') = 'off', 'the same day twice, another year, no name: refused');
select test_ok(sv('cal2', '{"year":"2026/2027","terms":[["2026-09-02","2026-11-03"],["2026-11-10","2026-12-20"],["2027-01-18","2027-03-19"],["2027-03-29","2027-05-25"]],"off":[]}') = 'year', 'the next calendar is of a later year');
select test_ok(sv('cal2', '{"year":"2027/2028","terms":[["2027-09-02","2027-11-03"],["2027-11-10","2027-12-26"],["2028-01-10","2028-03-19"],["2028-03-29","2028-05-25"]],"off":[]}') = '1' and pub() -> 'cal' ->> 'year' = '2026/2027', 'the next year waits');
reset role; update tc_docs set data = jsonb_set(data, '{terms,3,1}', to_jsonb((tc_today() - 1)::text)) where id = 'cal'; set role anon;
select test_ok(pub() -> 'cal' ->> 'year' = '2027/2028', 'the day after the last lesson the new calendar is there');
set role authenticated;
-- ---- one day
select test_ok(day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'sub', 'c', '7-A', 'p', 1, 't', 'ulgi-a', 'o', 'ulgi-b', 'n', 'Kabinet 12'), jsonb_build_object('d', mon(), 'k', 'away', 't', 'ulgi-b'), jsonb_build_object('d', mon(1), 'k', 'move', 'c', '7-A', 'p', 1, 'q', 3))) = 'ok', 'three changes at once');
select test_ok((select jsonb_array_length(c) = 3 and c -> 0 ->> 't' = 'Úlgiev A' and c -> 0 ->> 'o' = 'Úlgiev Az' and c -> 0 -> 'by' is null and not (c -> 1) ? 'c' from (select chg() c) x), 'the website gets the short names');
select test_ok(day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'cancel', 'c', '7-A', 'p', 1))) = 'ok' and jsonb_array_length(chg()) = 3 and chg()::text !~ 'Kabinet', 'a newer change of the same lesson takes the place of the older one');
select test_ok(day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'sub', 'c', '7-A', 'p', 2, 't', 'ulgi-a', 'o', 'ulgi-b'), jsonb_build_object('d', mon(), 'k', 'sub', 'c', '7-A', 'p', 2, 't', 'ulgi-a', 'o', 'ulgi-c'))) = 'ok' and jsonb_array_length(chg()) = 5, 'two groups: each teacher has an own substitute');
select test_ok(day(jsonb_build_array(jsonb_build_object('d', mon(5), 'k', 'cancel', 'c', '7-A', 'p', 1))) = 'day' and day(jsonb_build_array(jsonb_build_object('d', '2026-01-05', 'k', 'cancel', 'c', '7-A', 'p', 1))) = 'day', 'Saturday or the past: refused');
select test_ok(day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'sub', 'c', '7-A', 'p', 1, 't', 'ulgi-b', 'o', 'ulgi-b'))) = 'teacher' and day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'add', 'c', '7-A', 'p', 1))) = 'subject'
  and day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'cancel', 'c', '9-Z', 'p', 1))) = 'class' and day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'move', 'c', '7-A', 'p', 1, 'q', 1))) = 'lesson' and day(jsonb_build_array(jsonb_build_object('d', mon(), 'k', 'cancel', 'c', '7-A', 'p', 9))) = 'lesson', 'wrong changes: refused');
select test_ok(day(jsonb_build_array(jsonb_build_object('d', mon(2), 'k', 'cancel', 'c', '7-A', 'p', 1), jsonb_build_object('d', mon(2), 'k', 'cancel', 'c', '7-A', 'p', 2, 'n', '<b>'))) = 'note' and jsonb_array_length(chg()) = 5, 'one wrong change: none of them is saved');
select test_ok(jsonb_array_length(tc_desk('undo', jsonb_build_object('ids', (select jsonb_agg(z ->> 'id') from jsonb_array_elements(tc_desk('get') -> 'changes') z))) -> 'changes') = 0, 'changes can be taken away');
