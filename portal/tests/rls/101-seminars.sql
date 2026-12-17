-- 101: Seminars. Invented people only; everything is rolled back at the end.
-- a1 admin · b1 director (teacher account) · c1 trainer · c2 teacher · d1 student · t100-3 has no account
begin;
reset role;
delete from public.sem_seminars; delete from public.teachers;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000000100' || x)::uuid, x || '100@x', jsonb_build_object('full_name', x)
  from unnest(array['a1','b1','c1','c2','d1']) x;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000100a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000100b1', '00000000-0000-0000-0000-0000000100c1', '00000000-0000-0000-0000-0000000100c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000100d1';
insert into public.teachers (slug, full_name, kind, position, subject, profile_id) values
  ('t100-dir', 'Direktorova Mısal', 'leader', 'Direktor', null, '00000000-0000-0000-0000-0000000100b1'),
  ('t100-1', 'Birinshi Muǵallim', 'teacher', null, 'Matematika', '00000000-0000-0000-0000-0000000100c1'),
  ('t100-2', 'Ekinshi Muǵallim', 'teacher', null, 'Fizika', '00000000-0000-0000-0000-0000000100c2'),
  ('t100-3', 'Úshinshi Muǵallim', 'teacher', null, 'Ximiya', null);
update public.teachers set task_level = 'director' where slug = 't100-dir';
create temp table ids (k text primary key, v bigint); grant all on ids to authenticated;
create function pg_temp.me(x text) returns void language sql as $$ select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000100' || x, true) $$;
create function pg_temp.one(i bigint) returns jsonb language sql as $$ select x from jsonb_array_elements(public.sem_home()->'seminars') x where (x->>'id')::bigint = i $$;
set role authenticated;

select pg_temp.me('c1');
select public.test_fails($$select public.sem_save(null, '{"held_on":"2026-12-05","trainers":["t100-1"]}')$$, 'sem: a teacher cannot add a seminar');
select public.test_fails($$select * from public.sem_attendance$$, 'sem: nobody reads the tables directly');
select public.test_fails($$select public.sem_leads(1)$$, 'sem: helpers cannot be called');
select pg_temp.me('d1');
select public.test_fails($$select public.sem_home()$$, 'sem: a student sees nothing');
select public.test_fails($$select public.sem_save(null, '{"held_on":"2026-12-05","trainers":["t100-1"]}')$$, 'sem: a student cannot write');

select pg_temp.me('a1');
insert into ids select 'past', public.sem_save(null, '{"held_on":"2026-12-05","trainers":["t100-1"],"guests":"Qonaq Mısal"}');
insert into ids select 'other', public.sem_save(null, '{"held_on":"2026-11-28","trainers":["t100-2","t100-dir"]}');
insert into ids select 'next', public.sem_save(null, '{"held_on":"2099-01-03","trainers":["t100-1"]}');
select public.test_ok((select pg_temp.one(v)->>'held_at' = '10:00' and pg_temp.one(v)->>'year' = '2026-2027' and jsonb_array_length(pg_temp.one(v)->'trainers') = 1 from ids where k = 'past'), 'sem: a new seminar starts at 10:00 in the right school year');
select public.test_fails($$select public.sem_save(null, '{"held_on":"2026-12-06","trainers":["t100-1"]}')$$, 'sem: not on a Sunday');
select public.test_fails($$select public.sem_save(null, '{"held_on":"2026-12-05","trainers":["nobody"]}')$$, 'sem: a trainer must be in the staff list');
select public.test_fails($$select public.sem_save((select v from ids where k = 'past'), '{"trainers":[]}')$$, 'sem: a seminar cannot lose its last trainer');
select public.test_fails($$select public.sem_mark((select v from ids where k = 'next'), 't100-2', true)$$, 'sem: no attendance before the day');
reset role; update public.sem_seminars set topic = 'Eski', topic_tr = '{"en":"Old"}', files = '[{"path":"https://example.org/a.pdf","name":"a"}]' where id = (select v from ids where k = 'past'); set role authenticated;

select pg_temp.me('c1');
select public.sem_save(v, '{"about":"Qısqasha"}') from ids where k = 'past';
select public.test_ok((select pg_temp.one(v)->'topic_tr'->>'en' = 'Old' and pg_temp.one(v)->>'about' = 'Qısqasha' from ids where k = 'past'), 'sem: the trainer writes a description; the topic stays translated');
select public.sem_save(v, '{"topic":"Jańa tema","files":[{"path":"https://example.org/a.pdf","name":"a"},{"path":"https://evil.example/x","name":"x"},{"path":"r2:00000000-0000-0000-0000-000000000001","name":"b.pdf","size":5,"z":1},{"path":"javascript:1"}]}') from ids where k = 'past';
select public.test_ok((select pg_temp.one(v)->>'topic' = 'Jańa tema' and pg_temp.one(v)->'topic_tr' = 'null'::jsonb and jsonb_array_length(pg_temp.one(v)->'files') = 2
  and not (pg_temp.one(v)->'files'->1 ? 'z') from ids where k = 'past'), 'sem: a new topic drops the old translation; links from outside are not kept');
select public.test_fails($$select public.sem_save((select v from ids where k = 'past'), '{"held_on":"2026-12-12"}')$$, 'sem: the trainer cannot move the date');
select public.test_fails($$select public.sem_save((select v from ids where k = 'past'), '{"topic":"x","cancelled":true}')$$, 'sem: the trainer cannot cancel');
select public.test_fails($$select public.sem_save((select v from ids where k = 'other'), '{"topic":"x"}')$$, 'sem: the trainer cannot write in another seminar');
select public.test_fails($$select public.sem_mark((select v from ids where k = 'past'), 't100-1', true)$$, 'sem: the trainer cannot mark attendance');
select public.test_fails($$select public.sem_delete((select v from ids where k = 'next'))$$, 'sem: the trainer cannot delete');

select pg_temp.me('b1');
select public.test_ok((public.sem_home()->>'manage')::boolean, 'sem: the director manages');
select public.sem_mark(v, 't100-2', true) from ids where k = 'past';
select public.sem_mark(v, 't100-2', true) from ids where k = 'past';
select public.sem_mark(v, 't100-3', true) from ids where k = 'past';
select public.sem_mark(v, 't100-3', false) from ids where k = 'past';
select public.test_ok((select pg_temp.one(v)->'came' = '["t100-2"]'::jsonb and pg_temp.one(v)->>'guests' = 'Qonaq Mısal' from ids where k = 'past'), 'sem: marking twice counts once, a mark can be taken back');
select public.test_fails($$select public.sem_delete((select v from ids where k = 'past'))$$, 'sem: a seminar with attendance cannot be deleted');
select public.test_fails($$select public.sem_save((select v from ids where k = 'past'), '{"held_on":"2099-01-03"}')$$, 'sem: nor moved into the future');

select pg_temp.me('c2');
select public.test_ok((select (j->>'mine')::boolean and not (j->>'lead')::boolean and j->>'count' = '1' and j->'came' = 'null'::jsonb and j->'guests' = 'null'::jsonb from (select pg_temp.one(v) j from ids where k = 'past') x)
  and public.sem_home()->'people' = 'null'::jsonb, 'sem: a teacher sees the own mark and the number, never the names');
select pg_temp.me('a1');
select public.sem_save(v, '{"cancelled":true}') from ids where k = 'other';
select public.test_fails($$select public.sem_mark((select v from ids where k = 'other'), 't100-3', true)$$, 'sem: no attendance for a cancelled seminar');
select public.sem_delete(v) from ids where k = 'next';
select public.test_ok((select pg_temp.one(v) is null from ids where k = 'next'), 'sem: a planned seminar can be deleted');
set role anon;
select public.test_fails($$select public.sem_home()$$, 'sem: no access without signing in');
rollback;
