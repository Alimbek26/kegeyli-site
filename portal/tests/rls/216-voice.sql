-- 216: voice recorder. Invented people only. Own empty database with small stand-ins:
--   createdb kq_vo; psql -v ON_ERROR_STOP=1 -d kq_vo -f portal/tests/rls/216-voice.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
do $$ begin create role service_role; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create table public.files (id uuid primary key default gen_random_uuid(), owner_id uuid, visibility text, purpose text, status text default 'ready', name text default 'voice.wav');
\i portal/sql/216-voice.sql
\i portal/sql/216-voice.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.u(x text) returns uuid language sql immutable as $$ select ('00000000-0000-0000-0000-0000000216' || x)::uuid $$;
create function public.be(x text) returns void language sql as $$ select set_config('t.uid', coalesce(public.u(nullif(x, ''))::text, ''), false) $$;
insert into public.profiles values (public.u('a1'), 'Reader Example', 'admin'), (public.u('b1'), 'Second Reader', 'teacher'), (public.u('b2'), 'Other Teacher', 'teacher'), (public.u('a2'), 'Other Admin', 'admin'), (public.u('d1'), 'Pupil Example', 'student');
insert into public.vo_readers (profile_id) values (public.u('a1')), (public.u('b1')), (public.u('d1'));
insert into public.files (id, owner_id, visibility, purpose, status) values (public.u('01'), public.u('a1'), 'private', 'voice', 'ready'), (public.u('02'), public.u('a1'), 'private', 'voice', 'ready'),
  (public.u('03'), public.u('b1'), 'private', 'voice', 'ready'), (public.u('04'), public.u('a1'), 'private', 'general', 'ready'), (public.u('05'), public.u('a1'), 'private', 'voice', 'pending');
create function public.clip(f text, x text default '00000000aa', w text default 'Jańa jıl keldi.') returns jsonb language sql volatile as $$ select public.vo_desk('save', jsonb_build_object('file', public.u(f), 'text', x, 'words', w, 'sec', 2.5, 'rate', 48000, 'letters', 'kr', 'sound', '{"warn":["low"]}'::jsonb, 'at', now() - interval '2 days')) $$;
create function public.frm(p jsonb default '{}') returns jsonb language sql volatile as $$ select public.vo_desk('agree', '{"name":"Reader Example","age":30,"sex":"m","place":"kegeyli","use":"free","terms":1}'::jsonb || p) $$;
grant execute on all functions in schema public to authenticated; revoke all on function public.vo_can(uuid), public.vo_file(uuid, uuid), public.vo_points(uuid), public.vo_to_check(uuid), public.vo_verdict(bigint) from authenticated, anon, public; revoke all on function public.vo_desk(text, jsonb), public.vo_access() from anon;
\i portal/sql/216-voice.sql
set role authenticated;
select be('b2'); select test_ok(not vo_access() and vo_desk('home') ->> 'error' = 'rights', 'a teacher who is not on the list sees nothing');
select be('a2'); select test_ok(not vo_access() and vo_desk('home') ->> 'error' = 'rights', 'another administrator sees nothing');
select be('d1'); select test_ok(not vo_access() and frm() ->> 'error' = 'rights', 'a pupil is refused even when added to the list');
select be('a1'); select test_ok(vo_access() and (vo_desk('home') ->> 'agreed')::boolean = false, 'the reader sees the form first');
select test_ok(clip('01') ->> 'error' = 'agree', 'nothing is saved before the form');
select test_ok(frm('{"age":17}') ->> 'error' = 'form' and frm('{"age":"x"}') ->> 'error' = 'form' and frm('{"sex":""}') ->> 'error' = 'form' and frm('{"place":""}') ->> 'error' = 'form' and frm('{"use":"all"}') ->> 'error' = 'form' and frm('{"name":" A "}') ->> 'error' = 'form', 'an unfinished form and an age under 18 are refused');
select test_ok((frm() ->> 'agreed')::boolean and vo_desk('home') #>> '{signed,age}' = '30' and vo_desk('home') #>> '{signed,use}' = 'free', 'the form is signed');
select test_ok(frm('{"use":"sell"}') #>> '{signed,use}' = 'sell', 'the use can be changed');
select test_ok((clip('01') ->> 'n')::int = 1, 'saved'); select test_ok((clip('01') ->> 'n')::int = 1, 'sent twice: still one');
select test_ok(clip('02') ->> 'error' = 'twice', 'a second recording of the same sentence');
select test_ok(clip('03', '00000000ab') ->> 'error' = 'file', 'somebody else''s file'); select test_ok(clip('04', '00000000ab') ->> 'error' = 'file' and clip('05', '00000000ab') ->> 'error' = 'file', 'a file of another kind, a file that has not arrived');
select test_ok(clip('02', 'x') ->> 'error' = 'data' and clip('02', '00000000ab', '') ->> 'error' = 'data', 'wrong data');
select test_ok((vo_desk('home') ->> 'today')::numeric = 0 and (vo_desk('home') ->> 'sec')::numeric = 2.5, 'a recording that waited keeps its day');
select test_ok((clip('02', '00000000ab') ->> 'n')::int = 2, 'second sentence');
select test_ok((vo_desk('home') ->> 'points')::int = 0, 'a recording with a warning gives no points'); select test_ok(vo_desk('home') -> 'hear' = 'null'::jsonb, 'my own recordings are not given to me to check');
select be('b1'); select frm('{"name":"Second Reader"}'); select test_ok((vo_desk('home') ->> 'hear_n')::int = 2 and not (vo_desk('home') -> 'hear') ? 'name' and not (vo_desk('home') -> 'hear') ? 'profile_id', 'recordings of others to check, without a name');
select test_ok((vo_desk('check', jsonb_build_object('id', vo_desk('home') #> '{hear,id}', 'good', false)) ->> 'hear_n')::int = 1 and (vo_desk('home') ->> 'points')::int = 1, 'one checked, one point'); select test_ok(vo_desk('check', '{"id":1,"good":true}') ->> 'error' = 'found', 'not twice');
select test_ok(vo_desk('home') -> 'helpers' = '[]'::jsonb, 'nobody allowed the name: the list is empty'); select frm('{"name":"Second Reader","show":true}'); select test_ok(vo_desk('home') #>> '{helpers,0,name}' = 'Second Reader' and jsonb_array_length(vo_desk('home') -> 'helpers') = 1, 'only names that were allowed');
select test_ok(jsonb_array_length(vo_desk('home') -> 'clips') = 0 and vo_desk('delete', '{"id":1}') ->> 'error' = 'found', 'another reader sees and deletes nothing of mine');
do $$ begin perform 1 from public.vo_clips; raise exception 'open'; exception when insufficient_privilege then raise warning 'PASS  tables are closed'; end $$;
do $$ begin perform public.vo_file(public.u('a1'), null); raise exception 'open'; exception when insufficient_privilege then raise warning 'PASS  vo_file is for the function only'; end $$;
reset role;
insert into public.files (id, owner_id, visibility, purpose) values (public.u('06'), public.u('a1'), 'private', 'voice'); insert into public.vo_clips (profile_id, no, text_id, words, file_id, sec, rate) values (public.u('a1'), 9, '00000000ac', 'Jaqsı.', public.u('06'), 2, 48000);
select test_ok(vo_points(u('a1')) = 2, 'a clean recording: two points'); select test_ok((vo_file(u('b1'), u('06')) ->> 'open')::boolean and not (vo_file(u('b1'), u('01')) ->> 'open')::boolean, 'a checker opens what waits for him, not what he has checked');
insert into public.vo_checks select id, public.u(x), false from public.vo_clips, unnest(array['b1', 'b2']) x where text_id = '00000000ac'; select test_ok(vo_points(u('a1')) = 0 and not (vo_file(u('b1'), u('06')) ->> 'open')::boolean, 'two people say wrong: no points, closed again'); delete from public.vo_clips where text_id = '00000000ac';
select test_ok((select string_agg(name, ',' order by id) from files where id in (u('01'), u('02'))) like '00001.wav,0000_.wav', 'files are numbered');
select test_ok((vo_file(u('a1'), u('01')) ->> 'used')::boolean and (vo_file(u('a1'), u('01')) ->> 'open')::boolean and not (vo_file(u('a2'), u('01')) ->> 'open')::boolean and not (vo_file(u('d1'), null) ->> 'upload')::boolean, 'who may open and upload');
select be('a1'); set role authenticated;
select test_ok(vo_desk('delete', (select jsonb_build_object('id', c -> 'id') from jsonb_array_elements(vo_desk('home') -> 'clips') c where c ->> 'text' = '00000000aa')) ->> 'file' = u('01')::text, 'delete gives the file back'); reset role;
select test_ok(not (vo_file(u('a1'), u('01')) ->> 'used')::boolean, 'now the file may be deleted');
set role anon; do $$ begin perform public.vo_desk('home'); raise exception 'open'; exception when insufficient_privilege then raise warning 'PASS  visitors: nothing'; end $$; reset role;
