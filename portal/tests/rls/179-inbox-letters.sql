-- 179: incoming letters. Invented people only; everything is rolled back. a1 admin, b1 teacher with a task, c1 teacher without, d1 pupil.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000000179' || x)::uuid, x || '179@x', jsonb_build_object('full_name', x) from unnest(array['a1','b1','c1','d1']) x;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000179a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000179b1', '00000000-0000-0000-0000-0000000179c1');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000179d1';
insert into public.teachers (slug, full_name, profile_id) values ('t179-b', 'Juwapker Bahadır', '00000000-0000-0000-0000-0000000179b1'),
  ('t179-c', 'Basqa Ǵayrat', '00000000-0000-0000-0000-0000000179c1'), ('t179-x', 'Akkauntsız Xalima', null);
create temp table ids (k text primary key, v bigint); grant all on ids to authenticated;
create function pg_temp.me(x text) returns void language sql as $$ select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000179' || x, true) $$;
create function pg_temp.letter(no text, refs jsonb default '[]', tasks jsonb default '[]') returns jsonb language sql as $$
  select jsonb_build_object('sender', 'Agentlik (oylap tabılǵan)', 'sender_no', no, 'sent_on', current_date - 2, 'title', 'Sınaq xatı ' || no,
    'summary', jsonb_build_object('kaa', 'Qısqa mazmunı', 'en', 'Short summary'), 'refs', refs, 'tasks', tasks,
    'dates', '[{"d":"2099-01-18","what":"Sabaqlar baslanadı"},{"d":"bad","what":"x"}]'::jsonb, 'files', '["r2:00000000-0000-0000-0000-00000000f179","not a file"]'::jsonb) $$;
set role authenticated;

select pg_temp.me('c1');
select public.test_ok(public.ix_role() is null, 'ix: a teacher without a task has no role');
select public.test_fails($$select public.ix_home()$$, 'ix: a teacher without a task sees nothing');
select public.test_fails($$select public.ix_save(pg_temp.letter('1'))$$, 'ix: a teacher cannot write');
select public.test_fails($$select * from public.ix_letters$$, 'ix: nobody reads the table directly');
select public.test_fails($$select public.ix_read_begin(1)$$, 'ix: a teacher cannot ask Claude');
select pg_temp.me('d1');
select public.test_fails($$select public.ix_home()$$, 'ix: a pupil sees nothing');

select pg_temp.me('a1');
select public.test_ok(public.ix_role() = 'office', 'ix: an admin is office');
select public.test_fails($$select public.ix_save(pg_temp.letter('1') - 'sender')$$, 'ix: the sender is needed');
select public.test_fails($$select public.ix_save(jsonb_set(pg_temp.letter('1'), '{tasks}', '[{"text":"x","who_slug":"nobody"}]'))$$, 'ix: only a real person is responsible');
insert into ids select 'l1', (public.ix_save(pg_temp.letter('03-15/1-4321', '[]', '[{"text":"Muǵallimlerge xabar beriw","who_slug":"t179-b","due_on":"2099-01-10"},{"text":"Isitiwdi tekseriw","who_text":"Xojalıq"}]'))->>'id')::bigint;
select public.test_ok((select (l->>'reg_no')::int = 1 and jsonb_array_length(l->'tasks') = 2 and jsonb_array_length(l->'dates') = 1 and jsonb_array_length(l->'files') = 1
  from jsonb_array_elements(public.ix_home()->'letters') l where (l->>'id')::bigint = (select v from ids where k = 'l1')), 'ix: saved with number 1, bad date and bad file dropped');
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000179b1' and kind = 'task_ix'), 'ix: the responsible person gets one notice');
set role authenticated; select pg_temp.me('a1');
-- saving again does not tell twice, and keeps the task ids
reset role; create temp table t1 as select public.ix_json((select v from ids where k = 'l1'), true) j; grant all on t1 to authenticated; set role authenticated; select pg_temp.me('a1');
select public.ix_save((select j from t1));
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000179b1' and kind = 'task_ix'), 'ix: saving again sends no second notice');
set role authenticated; select pg_temp.me('a1');
-- a newer letter that cancels the first one is linked by itself
insert into ids select 'l2', (public.ix_save(pg_temp.letter('03-15-4354', '[{"no":"03-15/1-4321-son","action":"cancel","what":"choraklik sinovlar"}]')) ->>'id')::bigint;
select public.test_ok((select (l->>'reg_no')::int = 2 and l->'links'->0->>'kind' = 'cancels' and l->'links'->0->>'dir' = 'out'
  from jsonb_array_elements(public.ix_home()->'letters') l where (l->>'id')::bigint = (select v from ids where k = 'l2')), 'ix: the cancelled letter is linked by its number');
select public.test_ok((select l->'links'->0->>'dir' = 'in' from jsonb_array_elements(public.ix_home()->'letters') l where (l->>'id')::bigint = (select v from ids where k = 'l1')), 'ix: and the old letter shows who cancelled it');
select public.ix_link((select v from ids where k = 'l2'), (select v from ids where k = 'l1'), 'cancels', false);
select public.test_ok((select jsonb_array_length(l->'links') = 0 from jsonb_array_elements(public.ix_home()->'letters') l where (l->>'id')::bigint = (select v from ids where k = 'l1')), 'ix: a link can be removed');

-- the responsible teacher
select pg_temp.me('b1');
select public.test_ok(public.ix_role() = 'doer', 'ix: a teacher with a task is a doer');
select public.test_ok((select jsonb_array_length(public.ix_home()->'letters') = 1 and jsonb_array_length(public.ix_home()->'letters'->0->'tasks') = 1
  and public.ix_home()->'letters'->0->>'note' is null and jsonb_array_length(public.ix_home()->'staff') = 0), 'ix: a doer sees only the own letter and own task');
select public.test_fails($$select public.ix_task_set((select k.id from public.ix_tasks k where k.who_text = 'Xojalıq'), true)$$, 'ix: a doer cannot touch another task');
select public.test_fails($$select public.ix_status((select v from ids where k = 'l1'), 'done')$$, 'ix: a doer cannot change the status');
reset role; create temp table bt as select id from public.ix_tasks where who_slug = 't179-b'; grant all on bt to authenticated; set role authenticated; select pg_temp.me('b1');
select public.test_ok((public.ix_task_set((select id from bt), true, 'Toparda xabar berildi')->>'left')::int = 1, 'ix: a doer marks the own task done');
reset role;
select public.test_ok((select status = 'working' from public.ix_letters where id = (select v from ids where k = 'l1')), 'ix: the letter moves to "working"');
select public.test_ok((public.ord_file('00000000-0000-0000-0000-0000000179b1', '00000000-0000-0000-0000-00000000f179')->>'open')::boolean, 'ix: the doer may open the pages');
select public.test_ok(not (public.ord_file('00000000-0000-0000-0000-0000000179c1', '00000000-0000-0000-0000-00000000f179')->>'open')::boolean, 'ix: another teacher may not');
select public.test_ok((public.ord_file('00000000-0000-0000-0000-0000000179a1', '00000000-0000-0000-0000-00000000f179')->>'used')::boolean, 'ix: a page of a letter is kept');
set role authenticated; select pg_temp.me('a1');
select public.test_ok(public.ix_delete((select v from ids where k = 'l2')) ? 'r2:00000000-0000-0000-0000-00000000f179', 'ix: deleting gives the pages back to remove');
select pg_temp.me('b1');
select public.test_fails($$select public.ix_settings_set('claude-haiku-5-5', 5, 1)$$, 'ix: only an admin changes the Claude settings');
rollback;
