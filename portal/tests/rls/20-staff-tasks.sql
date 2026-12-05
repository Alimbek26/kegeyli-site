-- Security and workflow tests for 20-staff-tasks.sql. Each check prints PASS or stops with FAIL.
-- People: a1 admin · b1 director (can give tasks) · b2 librarian (leader, cannot give tasks)
--         c1, c2 teachers · d1 student · e1 pending
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin
  begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label;
end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;

insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000000a1', 'a1@x', '{"full_name":"Admin Alimbek"}'),
  ('00000000-0000-0000-0000-0000000000b1', 'b1@x', '{"full_name":"Direktor Feruza"}'),
  ('00000000-0000-0000-0000-0000000000b2', 'b2@x', '{"full_name":"Kitapxanashi Gul"}'),
  ('00000000-0000-0000-0000-0000000000c1', 'c1@x', '{"full_name":"Teacher One"}'),
  ('00000000-0000-0000-0000-0000000000c2', 'c2@x', '{"full_name":"Teacher Two"}'),
  ('00000000-0000-0000-0000-0000000000d1', 'd1@x', '{"full_name":"Student One"}'),
  ('00000000-0000-0000-0000-0000000000e1', 'e1@x', '{"full_name":"Pending One"}')
on conflict do nothing;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000000a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000000b1', '00000000-0000-0000-0000-0000000000b2',
  '00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000000d1';
insert into public.teachers (slug, full_name, kind, position, profile_id, can_assign_tasks) values
  ('t-dir', 'Direktor Feruza', 'leader', 'Mektep direktorı', '00000000-0000-0000-0000-0000000000b1', true),
  ('t-lib', 'Kitapxanashi Gul', 'leader', 'Kitapxanashı', '00000000-0000-0000-0000-0000000000b2', false),
  ('t-c1', 'Teacher One', 'teacher', null, '00000000-0000-0000-0000-0000000000c1', false)
on conflict (slug) do update set profile_id = excluded.profile_id, can_assign_tasks = excluded.can_assign_tasks;
-- report files the teachers "uploaded"
insert into public.files (id, visibility, key, name, mime, size, purpose, status, owner_id) values
  ('11111111-1111-1111-1111-111111111111', 'private', 'task-report/a.pdf', 'Hisobot.pdf', 'application/pdf', 1000, 'task-report', 'ready', '00000000-0000-0000-0000-0000000000c1'),
  ('22222222-2222-2222-2222-222222222222', 'private', 'task-report/b.pdf', 'B.pdf', 'application/pdf', 1000, 'task-report', 'ready', '00000000-0000-0000-0000-0000000000c2')
on conflict do nothing;

set role authenticated;

-- ---------- who can give tasks ----------
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000b1', false);
select public.test_ok(public.can_assign_tasks(), 'the director can give tasks');
select public.test_ok((select count(*) >= 5 from public.task_people()), 'the director sees the staff list for choosing people');
select public.test_ok((select count(*) = 0 from public.task_people() where id = '00000000-0000-0000-0000-0000000000d1'), 'students are not in the staff list');
create temp table ids (k text primary key, v bigint);
grant all on ids to authenticated;
insert into ids values ('t1', public.task_create('Oylıq esabat', 'Noyabr ayı boyınsha', 'report', 'high', now() + interval '3 days', true, '[]',
  array['00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000c2', '00000000-0000-0000-0000-0000000000d1']::uuid[]));
select public.test_ok((select count(*) = 2 from public.staff_task_assignees where task_id = (select v from ids where k = 't1')),
  'a task goes to the chosen staff only (a student in the list is skipped)');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000b2', false);
select public.test_ok(not public.can_assign_tasks(), 'a leader without permission (librarian) cannot give tasks');
select public.test_fails($$select public.task_create('X task', null, 'report', 'normal', null, true, '[]', array['00000000-0000-0000-0000-0000000000c1']::uuid[])$$,
  'the librarian cannot create a task');
select public.test_ok((select count(*) = 0 from public.staff_tasks), 'staff who are not on a task cannot see it');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_fails($$select public.task_create('X task', null, 'report', 'normal', null, true, '[]', array['00000000-0000-0000-0000-0000000000c2']::uuid[])$$,
  'a teacher cannot create a task');
select public.test_fails($$insert into public.staff_tasks (title) values ('direct insert')$$, 'nobody can write to the tables directly');
select public.test_ok((select count(*) = 1 from public.staff_tasks), 'a teacher sees the task given to them');
select public.test_ok((select count(*) = 1 from public.staff_task_assignees), 'a teacher sees only their own assignment, not colleagues''');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'task_new'), 'the teacher got a notification');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_ok((select count(*) = 0 from public.staff_tasks) and (select count(*) = 0 from public.task_people()), 'students see no tasks and no staff list');
reset role; set role anon;
select public.test_fails($$select count(*) from public.staff_tasks$$, 'visitors cannot read tasks');
reset role; set role authenticated;

-- ---------- staff workflow ----------
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
insert into ids values ('a2', (select id from public.staff_task_assignees where assignee = '00000000-0000-0000-0000-0000000000c2'));
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
insert into ids values ('a1', (select id from public.staff_task_assignees where assignee = '00000000-0000-0000-0000-0000000000c1'));
select public.test_fails($$select public.task_accept((select v from ids where k = 'a2'))$$, 'a teacher cannot accept a colleague''s task');
select public.task_accept((select v from ids where k = 'a1'));
select public.test_ok((select status = 'accepted' from public.staff_task_assignees where id = (select v from ids where k = 'a1')), 'the teacher accepts the task');
select public.test_fails($$select public.task_submit((select v from ids where k = 'a1'), 'done', '[]')$$, 'a report file is required when the task asks for one');
select public.test_fails($$select public.task_submit((select v from ids where k = 'a1'), 'done', '[{"path":"r2:22222222-2222-2222-2222-222222222222","name":"B.pdf"}]')$$,
  'a teacher cannot hand in a file someone else uploaded');
select public.task_submit((select v from ids where k = 'a1'), 'Tayın', ('[{"path":"r2:11111111-1111-1111-1111-111111111111","name":"Hisobot.pdf","size":1000,"sha256":"' || repeat('ab', 32) || '"}]')::jsonb);
select public.test_ok((select status = 'submitted' from public.staff_task_assignees where id = (select v from ids where k = 'a1')), 'the teacher uploads the report and confirms it is done');
select public.test_fails($$select public.task_review((select v from ids where k = 'a1'), true, null)$$, 'a teacher cannot accept their own report');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.task_decline((select v from ids where k = 'a2'), 'Kasal');

-- ---------- director reviews ----------
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000b1', false);
select public.test_ok((select count(*) = 2 from public.notifications where kind in ('task_accepted', 'report_submitted')), 'the director is told about acceptance and the report');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'task_declined'), 'the director is told when someone declines');
select public.test_fails($$select public.task_review((select v from ids where k = 'a1'), false, '')$$, 'returning a report needs a note');
select public.task_review((select v from ids where k = 'a1'), false, 'Imza qoyıń');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_ok((select status = 'returned' and review_note = 'Imza qoyıń' from public.staff_task_assignees where id = (select v from ids where k = 'a1')), 'the teacher sees the returned report and the note');
select public.task_submit((select v from ids where k = 'a1'), 'Imza bar', ('[{"path":"r2:11111111-1111-1111-1111-111111111111","name":"Hisobot.pdf","size":1000,"sha256":"' || repeat('ab', 32) || '"}]')::jsonb);
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000b1', false);
insert into ids values ('no', 0);
create temp table rn as select public.task_review((select v from ids where k = 'a1'), true, 'Jaqsı') as no;
select public.test_ok((select no ~ '^KQM-H-\d{4}-\d{4}$' from rn), 'an accepted report gets a number like KQM-H-2026-0001');
select public.test_ok((select status = 'closed' from public.staff_tasks where id = (select v from ids where k = 't1')), 'the task closes itself when every report is accepted (declined people do not count)');
select public.test_ok((select count(*) >= 6 from public.staff_task_events where task_id = (select v from ids where k = 't1')), 'every step is in the history');

-- ---------- public check (QR) ----------
reset role;
create temp table rc as select a.report_no, a.check_code from public.staff_task_assignees a where a.report_no is not null;
grant select on rc to anon;
set role anon;
select public.test_ok((select public.verify_staff_report(report_no, check_code) ->> 'result' = 'valid' from rc), 'anyone can check an accepted report with its number and code');
select public.test_ok((select public.verify_staff_report(report_no, check_code) ->> 'staff_name' = 'Teacher One' from rc), 'the check shows who did it');
select public.test_ok((select (public.verify_staff_report(report_no, check_code) -> 'files' -> 0 ->> 'sha256') = repeat('ab', 32)
   and (public.verify_staff_report(report_no, check_code) -> 'files' -> 0 ->> 'path') is null from rc), 'the check shows the file fingerprint but never the file');
select public.test_ok((select public.verify_staff_report(report_no, 'WRONG1') ->> 'result' = 'bad_code' from rc), 'a wrong check code is refused');
select public.test_ok(public.verify_staff_report('KQM-H-2026-9999', 'AAAAAA') ->> 'result' = 'not_found', 'an unknown number is not found');
reset role;
