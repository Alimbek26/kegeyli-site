-- 94: Ped keńes. Invented people only; everything is rolled back at the end.
-- a1 admin · b1 director (teacher account) · b2 secretary (kind leader, not a member) · c1..c3 teachers (only c1 has an account) · d1 student
begin;
reset role;
delete from public.teachers;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000000093' || x)::uuid, x || '93@x', jsonb_build_object('full_name', x)
  from unnest(array['a1','b1','b2','c1','d1']) x;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000093a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000093b1', '00000000-0000-0000-0000-0000000093b2', '00000000-0000-0000-0000-0000000093c1');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000093d1';
insert into public.teachers (slug, full_name, kind, position, subject, profile_id) values
  ('t93-dir', 'Direktorova Mısal', 'leader', 'Direktor', null, '00000000-0000-0000-0000-0000000093b1'),
  ('t93-hr', 'Kadrova Mısal', 'leader', 'Kadrlar', null, '00000000-0000-0000-0000-0000000093b2'),
  ('t93-1', 'Birinshi Muǵallim', 'teacher', null, 'Matematika', '00000000-0000-0000-0000-0000000093c1'),
  ('t93-2', 'Ekinshi Muǵallim', 'teacher', null, 'Fizika', null), ('t93-3', 'Úshinshi Muǵallim', 'teacher', null, 'Ximiya', null);
update public.teachers set task_level = 'director' where slug = 't93-dir';
update public.pk_settings set secretary_slug = 't93-hr';
create temp table ids (k text primary key, v bigint); grant all on ids to authenticated;
create function pg_temp.me(x text) returns void language sql as $$ select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093' || x, true) $$;
select public.test_ok(public.pk_need(53, 'regular') = 36 and public.pk_need(53, 'extra') = 18 and public.pk_need(3, 'regular') = 2 and public.pk_need(6, 'regular') = 4 and public.pk_need(6, 'extra') = 2, 'pk: quorum numbers');
select public.test_ok(public.pk_year('2026-07-31') = '2025-2026' and public.pk_year('2026-08-01') = '2026-2027', 'pk: the year starts in August');
set role authenticated;

select pg_temp.me('c1');
select public.test_fails($$select public.pk_save_meeting(null, '{"held_on":"2026-12-01"}')$$, 'pk: an ordinary teacher cannot make a meeting');
select public.test_fails($$select * from public.pk_meetings$$, 'pk: nobody reads the tables directly');
select public.test_fails($$select public.pk_sync_roster(1)$$, 'pk: helpers cannot be called');
select pg_temp.me('d1');
select public.test_fails($$select public.pk_home()$$, 'pk: a student sees nothing');

select pg_temp.me('b2');
insert into ids select 'm', public.pk_save_meeting(null, jsonb_build_object('held_on', '2026-12-01', 'place', 'Zal'));
select public.test_ok((select (public.pk_get(v)->>'total')::int = 4 and (public.pk_get(v)->>'need')::int = 3 and public.pk_get(v)->>'no' = '1'
  and public.pk_get(v)->>'secretary' = 'Kadrova Mısal' and public.pk_get(v)->>'chair' = 'Direktorova Mısal' from ids where k = 'm'), 'pk: the secretary makes a meeting; she is not counted as a member');
insert into ids select 'm2', public.pk_save_meeting(null, '{"held_on":"2026-12-02"}');
insert into ids select 'm3', public.pk_save_meeting(null, '{"held_on":"2027-09-02"}');
select public.test_ok((select (public.pk_get(v)->>'no') = '2' from ids where k = 'm2') and (select (public.pk_get(v)->>'no') = '1' from ids where k = 'm3'), 'pk: numbers run on and start again in a new year');
select public.test_fails($$select public.pk_save_meeting((select v from ids where k = 'm2'), '{"no":1}')$$, 'pk: two minutes cannot share a number');
insert into ids select 'i1', public.pk_save_item((select v from ids where k = 'm'), null, '{"title":"Sherek juwmaǵı"}');
insert into ids select 'i2', public.pk_save_item((select v from ids where k = 'm'), null, '{"title":"Oqıwshı máselesi"}');
select public.pk_save_item((select v from ids where k = 'm'), (select v from ids where k = 'i1'), '{"decision":"Qosımsha sabaq","heard":"jasırın sóz"}');
select public.pk_save_item((select v from ids where k = 'm'), (select v from ids where k = 'i2'), '{"private":true,"decision":"jasırın qarar"}');
select public.test_fails($$select public.pk_save_item((select v from ids where k = 'm2'), (select v from ids where k = 'i1'), '{"title":"x"}')$$, 'pk: an item of another meeting cannot be changed');

select pg_temp.me('c1');
select public.test_fails($$select public.pk_get((select v from ids where k = 'm'))$$, 'pk: a teacher does not see a draft');
select public.test_ok(public.pk_home()->'meetings' = '[]'::jsonb and public.pk_home()->>'people' is null, 'pk: no drafts or member list for a teacher');

select pg_temp.me('b1');
select public.test_ok((public.pk_home()->>'manage')::boolean and not (public.pk_home()->>'admin')::boolean, 'pk: the director manages');
select public.test_fails($$select public.pk_announce((select v from ids where k = 'm2'))$$, 'pk: no notice without an agenda');
select public.test_fails($$select public.pk_close((select v from ids where k = 'm'))$$, 'pk: cannot finish without a quorum');
select public.pk_mark((select v from ids where k = 'm'), null, true);
select public.pk_mark((select v from ids where k = 'm'), 't93-3', false);
select public.test_fails($$select public.pk_save_item((select v from ids where k = 'm'), (select v from ids where k = 'i1'), '{"votes_no":3,"votes_abs":1}')$$, 'pk: not more votes than people present');
select public.pk_save_item((select v from ids where k = 'm'), (select v from ids where k = 'i1'), '{"votes_no":1}');
select public.pk_move_item((select v from ids where k = 'm'), (select v from ids where k = 'i2'), true);
select public.test_ok((select public.pk_get(v)->'items'->0->>'title' = 'Oqıwshı máselesi' from ids where k = 'm'), 'pk: items can be moved');
select public.pk_move_item((select v from ids where k = 'm'), (select v from ids where k = 'i2'), false);
reset role; update public.pk_meetings set held_on = (now() at time zone 'Asia/Tashkent')::date + 8, no = 50 where id = (select v from ids where k = 'm'); set role authenticated;
select public.test_ok((select public.pk_announce(v) = 1 from ids where k = 'm'), 'pk: the notice goes to members with an account, not to the sender');
select public.test_fails($$select public.pk_close((select v from ids where k = 'm'))$$, 'pk: cannot finish before the day');
select public.test_fails($$select public.pk_delete((select v from ids where k = 'm'))$$, 'pk: an announced meeting cannot be deleted');

select pg_temp.me('c1');
select public.test_ok((select j->>'people' is null and j->'items'->0->>'title' = 'Sherek juwmaǵı' and not (j->'items'->0 ? 'decision') and not (j->'items'->1 ? 'title')
  from (select public.pk_get(v) j from ids where k = 'm') x), 'pk: before the meeting a teacher sees the agenda only, private titles hidden');
reset role; update public.pk_meetings set held_on = '2026-12-01', no = 1 where id = (select v from ids where k = 'm'); set role authenticated;
select pg_temp.me('b2');
select public.pk_close(v) from ids where k = 'm';
select public.test_fails($$select public.pk_mark((select v from ids where k = 'm'), null, false)$$, 'pk: finished minutes cannot be changed');
select public.test_fails($$select public.pk_save_item((select v from ids where k = 'm'), (select v from ids where k = 'i1'), '{"decision":"x"}')$$, 'pk: finished decisions cannot be changed');
select public.test_fails($$select public.pk_reopen((select v from ids where k = 'm'))$$, 'pk: the secretary cannot open finished minutes');
select public.test_fails($$select public.pk_set_secretary('t93-1')$$, 'pk: the secretary cannot name another secretary');
select public.pk_set_member('t93-hr', true);
select public.test_ok((select (public.pk_get(v)->>'total')::int = 4 from ids where k = 'm') and (select (public.pk_get(v)->>'total')::int = 5 from ids where k = 'm2'), 'pk: a new member joins open meetings, finished ones stay');
select pg_temp.me('c1');
select public.test_ok((select j->'items'->0->>'decision' = 'Qosımsha sabaq' and position('jasırın' in j::text) = 0 and j->>'present' = '3'
  from (select public.pk_get(v) j from ids where k = 'm') x), 'pk: after it a teacher sees decisions, never speeches or private questions');
select pg_temp.me('a1');
select public.pk_reopen(v) from ids where k = 'm';
select public.test_ok((select public.pk_get(v)->>'status' = 'announced' from ids where k = 'm'), 'pk: an admin can open finished minutes again');
select public.pk_delete(v) from ids where k = 'm2';
set role anon;
select public.test_fails($$select public.pk_home()$$, 'pk: no access without signing in');
rollback;
