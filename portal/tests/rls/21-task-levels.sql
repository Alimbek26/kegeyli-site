-- Tests for 21-task-levels.sql: director → anyone; deputy → staff but not other deputies or the director;
-- passing a director's task on to teachers; the deputy's combined report. Prints PASS or stops with FAIL.
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label; end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;

-- D director · P1, P2 deputies · L librarian (leader, no rights) · T1, T2 teachers
insert into auth.users (id, email, raw_user_meta_data) values
  ('10000000-0000-0000-0000-0000000000d0', 'd@x', '{"full_name":"Direktor D"}'),
  ('10000000-0000-0000-0000-0000000000f1', 'p1@x', '{"full_name":"Orinbasar Bir"}'),
  ('10000000-0000-0000-0000-0000000000f2', 'p2@x', '{"full_name":"Orinbasar Eki"}'),
  ('10000000-0000-0000-0000-0000000000a9', 'l@x', '{"full_name":"Kitapxana L"}'),
  ('10000000-0000-0000-0000-0000000000e1', 't1@x', '{"full_name":"Mugallim Bir"}'),
  ('10000000-0000-0000-0000-0000000000e2', 't2@x', '{"full_name":"Mugallim Eki"}') on conflict do nothing;
update public.profiles set role = 'teacher' where id::text like '10000000-%';
insert into public.teachers (slug, full_name, kind, profile_id, task_level) values
  ('lv-d', 'Direktor D', 'leader', '10000000-0000-0000-0000-0000000000d0', 'director'),
  ('lv-p1', 'Orinbasar Bir', 'leader', '10000000-0000-0000-0000-0000000000f1', 'deputy'),
  ('lv-p2', 'Orinbasar Eki', 'leader', '10000000-0000-0000-0000-0000000000f2', 'deputy'),
  ('lv-l', 'Kitapxana L', 'leader', '10000000-0000-0000-0000-0000000000a9', null),
  ('lv-t1', 'Mugallim Bir', 'teacher', '10000000-0000-0000-0000-0000000000e1', null)
on conflict (slug) do update set profile_id = excluded.profile_id, task_level = excluded.task_level;
select public.test_ok((select can_assign_tasks from public.teachers where slug = 'lv-p1') and not (select can_assign_tasks from public.teachers where slug = 'lv-l'),
  'the old "can give tasks" switch follows the level automatically');
insert into public.files (id, visibility, key, name, mime, size, purpose, status, owner_id) values
  ('31111111-1111-1111-1111-111111111111', 'private', 'task-report/t1.pdf', 'T1.pdf', 'application/pdf', 10, 'task-report', 'ready', '10000000-0000-0000-0000-0000000000e1'),
  ('32222222-2222-2222-2222-222222222222', 'private', 'task-report/t2.pdf', 'T2.pdf', 'application/pdf', 10, 'task-report', 'ready', '10000000-0000-0000-0000-0000000000e2'),
  ('33333333-3333-3333-3333-333333333333', 'private', 'task-report/p1.pdf', 'Juwmaq.pdf', 'application/pdf', 10, 'task-report', 'ready', '10000000-0000-0000-0000-0000000000f1')
on conflict do nothing;
create temp table lv (k text primary key, v bigint);
grant all on lv to authenticated;
set role authenticated;

-- director
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000d0', false);
select public.test_ok((select count(*) = 2 from public.task_people() where id in ('10000000-0000-0000-0000-0000000000f1', '10000000-0000-0000-0000-0000000000f2')),
  'the director can choose the deputies');
insert into lv values ('top', public.task_create('Choraklik esabat', 'Bólimińiz boyınsha', 'report', 'high', now() + interval '7 days', true, '[]',
  array['10000000-0000-0000-0000-0000000000f1', '10000000-0000-0000-0000-0000000000f2', '10000000-0000-0000-0000-0000000000e1']::uuid[]));
select public.test_ok((select count(*) = 3 from public.staff_task_assignees where task_id = (select v from lv where k = 'top')), 'the director gives a task to deputies and a teacher');

-- deputy P1
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000f1', false);
select public.test_ok((select count(*) = 0 from public.task_people() where id in ('10000000-0000-0000-0000-0000000000d0', '10000000-0000-0000-0000-0000000000f2', '10000000-0000-0000-0000-0000000000f1')),
  'a deputy does not see the director, other deputies or themselves in the list');
select public.test_ok((select count(*) >= 3 from public.task_people() where id in ('10000000-0000-0000-0000-0000000000a9', '10000000-0000-0000-0000-0000000000e1', '10000000-0000-0000-0000-0000000000e2')),
  'a deputy can choose teachers and other staff (librarian)');
select public.test_fails($$select public.task_create('X task', null, 'report', 'normal', null, true, '[]', array['10000000-0000-0000-0000-0000000000f2']::uuid[])$$,
  'a deputy cannot give a task to another deputy');
select public.test_fails($$select public.task_create('X task', null, 'report', 'normal', null, true, '[]', array['10000000-0000-0000-0000-0000000000d0']::uuid[])$$,
  'a deputy cannot give a task to the director');
select public.test_ok((select count(*) >= 1 from public.staff_tasks), 'a deputy sees all tasks');
insert into lv values ('p1asg', (select id from public.staff_task_assignees where task_id = (select v from lv where k = 'top') and assignee = '10000000-0000-0000-0000-0000000000f1'));
insert into lv values ('p2asg', (select id from public.staff_task_assignees where task_id = (select v from lv where k = 'top') and assignee = '10000000-0000-0000-0000-0000000000f2'));
select public.test_fails($$select public.task_create('Pass', null, 'report', 'normal', null, true, '[]', array['10000000-0000-0000-0000-0000000000e1']::uuid[], (select v from lv where k = 'p2asg'))$$,
  'a deputy cannot pass on another deputy''s task');
insert into lv values ('sub', public.task_create('Choraklik esabat: matematika bólimi', null, 'report', 'high', now() + interval '5 days', true, '[]',
  array['10000000-0000-0000-0000-0000000000e1', '10000000-0000-0000-0000-0000000000e2', '10000000-0000-0000-0000-0000000000f2']::uuid[], (select v from lv where k = 'p1asg')));
select public.test_ok((select parent_assignment_id = (select v from lv where k = 'p1asg') from public.staff_tasks where id = (select v from lv where k = 'sub')),
  'a deputy passes the director''s task on to teachers (linked to their own assignment)');
select public.test_ok((select count(*) = 2 from public.staff_task_assignees where task_id = (select v from lv where k = 'sub')),
  'passing on skips people the deputy may not give tasks to');
select public.test_ok((select status = 'accepted' from public.staff_task_assignees where id = (select v from lv where k = 'p1asg')), 'passing a task on accepts it');
select public.test_ok((select count(*) = 1 from public.staff_task_events where assignment_id = (select v from lv where k = 'p1asg') and kind = 'delegated' and note = '2'),
  'the director''s task history shows it was passed on to 2 people');
select public.test_ok(public.task_add_people((select v from lv where k = 'sub'), array['10000000-0000-0000-0000-0000000000f2']::uuid[]) = 0,
  'a deputy cannot add another deputy to a task later either');

-- teacher T1 hands in, the deputy accepts
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000e1', false);
insert into lv values ('t1asg', (select id from public.staff_task_assignees where task_id = (select v from lv where k = 'sub') and assignee = '10000000-0000-0000-0000-0000000000e1'));
select public.task_submit((select v from lv where k = 't1asg'), 'Tayın', '[{"path":"r2:31111111-1111-1111-1111-111111111111","name":"T1.pdf"}]'::jsonb);
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000e2', false);
select public.test_ok((select count(*) = 1 from public.staff_tasks), 'a teacher on the passed-on task sees only that task, not the director''s original');
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000f1', false);
select public.task_review((select v from lv where k = 't1asg'), true, null);
-- the combined report: own file + the teacher's accepted file; the other teacher's (not accepted) file is refused
select public.test_fails($$select public.task_submit((select v from lv where k = 'p1asg'), 'Juwmaq', '[{"path":"r2:32222222-2222-2222-2222-222222222222","name":"T2.pdf"}]'::jsonb)$$,
  'a deputy cannot hand in a file from a report that was not accepted');
select public.task_submit((select v from lv where k = 'p1asg'), 'Juwmaq',
  '[{"path":"r2:33333333-3333-3333-3333-333333333333","name":"Juwmaq.pdf"},{"path":"r2:31111111-1111-1111-1111-111111111111","name":"T1.pdf"}]'::jsonb);
select public.test_ok((select status = 'submitted' and jsonb_array_length(report_files) = 2 from public.staff_task_assignees where id = (select v from lv where k = 'p1asg')),
  'the deputy sends the director one report with the teachers'' accepted files');
select public.test_fails($$select public.task_review((select v from lv where k = 'p1asg'), true, null)$$, 'a deputy cannot accept their own report');
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000d0', false);
select public.test_ok(public.task_review((select v from lv where k = 'p1asg'), true, 'Jaqsı') ~ '^KQM-H-', 'the director accepts the deputy''s combined report');
select public.test_ok((select count(*) = 1 from public.staff_tasks where parent_assignment_id = (select v from lv where k = 'p1asg')), 'the director sees the passed-on task');
-- the librarian (leader without a level) still cannot give tasks
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000a9', false);
select public.test_ok(public.task_level() is null and (select count(*) = 0 from public.task_people()), 'other administration staff cannot give tasks');
reset role;
-- sql/23: an admin may give a task to themselves; a director (not admin) may not
reset role;
insert into auth.users (id, email, raw_user_meta_data) values ('10000000-0000-0000-0000-0000000000ad', 'ad@x', '{"full_name":"Admin Self"}') on conflict do nothing;
update public.profiles set role = 'admin' where id = '10000000-0000-0000-0000-0000000000ad';
set role authenticated;
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000ad', false);
select public.test_ok((select count(*) = 1 from public.task_people() where id = '10000000-0000-0000-0000-0000000000ad'), 'an admin sees themselves in the list (for testing)');
select public.test_ok(public.task_create('Sınaq tapsırma', null, 'other', 'normal', null, false, '[]', array['10000000-0000-0000-0000-0000000000ad']::uuid[]) > 0,
  'an admin can give a task to themselves');
select set_config('request.jwt.claim.sub', '10000000-0000-0000-0000-0000000000d0', false);
select public.test_ok((select count(*) = 0 from public.task_people() where id = '10000000-0000-0000-0000-0000000000d0'), 'the director still cannot give a task to herself');
reset role;
