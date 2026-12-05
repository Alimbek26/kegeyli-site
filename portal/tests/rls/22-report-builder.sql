-- Tests for 22-report-builder.sql. Prints PASS or stops with FAIL.
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label; end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;

-- D director · P deputy · T teacher · U teacher · S student
insert into auth.users (id, email, raw_user_meta_data) values
  ('20000000-0000-0000-0000-0000000000d0', 'rd@x', '{"full_name":"Direktor R"}'),
  ('20000000-0000-0000-0000-0000000000f1', 'rp@x', '{"full_name":"Orinbasar R"}'),
  ('20000000-0000-0000-0000-0000000000e1', 'rt@x', '{"full_name":"Mugallim R"}'),
  ('20000000-0000-0000-0000-0000000000e2', 'ru@x', '{"full_name":"Mugallim U"}'),
  ('20000000-0000-0000-0000-0000000000c9', 'rs@x', '{"full_name":"Oqiwshi S"}') on conflict do nothing;
update public.profiles set role = 'teacher' where id::text like '20000000-%';
update public.profiles set role = 'student' where id = '20000000-0000-0000-0000-0000000000c9';
insert into public.teachers (slug, full_name, kind, profile_id, task_level) values
  ('rb-d', 'Direktor R', 'leader', '20000000-0000-0000-0000-0000000000d0', 'director'),
  ('rb-p', 'Orinbasar R', 'leader', '20000000-0000-0000-0000-0000000000f1', 'deputy'),
  ('rb-t', 'Mugallim R', 'teacher', '20000000-0000-0000-0000-0000000000e1', null)
on conflict (slug) do update set profile_id = excluded.profile_id, task_level = excluded.task_level;
insert into public.files (id, visibility, key, name, mime, size, purpose, status, owner_id) values
  ('41111111-1111-1111-1111-111111111111', 'private', 'task-report/ph1.jpg', 'ph1.jpg', 'image/jpeg', 10, 'task-report', 'ready', '20000000-0000-0000-0000-0000000000e1'),
  ('42222222-2222-2222-2222-222222222222', 'private', 'task-report/ph2.jpg', 'ph2.jpg', 'image/jpeg', 10, 'task-report', 'ready', '20000000-0000-0000-0000-0000000000e2')
on conflict do nothing;
create temp table rb (k text primary key, v bigint, s text);
grant all on rb to authenticated;
set role authenticated;

-- teacher T: a standalone report
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
select public.test_ok((select count(*) = 2 from public.report_reviewers()), 'a teacher can send a report to the director or a deputy');
insert into rb (k, v) values ('r1', public.report_save(null, null, 'Ashıq sabaq esabatı', '2026-12-05',
  '[{"t":"h","text":"Maqset"},{"t":"p","text":"Sabaq ótkerildi."},{"t":"photo","path":"r2:41111111-1111-1111-1111-111111111111","caption":"Sabaqtan"},{"t":"photo","path":"r2:42222222-2222-2222-2222-222222222222"},{"t":"p","text":"  "},{"t":"bad","text":"x"}]'::jsonb,
  '20000000-0000-0000-0000-0000000000d0'));
select public.test_ok((select jsonb_array_length(body) = 3 from public.staff_reports where id = (select v from rb where k = 'r1')),
  'only real blocks and the author''s own photos are kept');
select public.test_fails($$select public.report_sign_send((select v from rb where k = 'r1'))$$, 'a report cannot be sent before drawing a signature');
select public.my_signature_set('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==');
select public.test_fails($$select public.my_signature_set('<script>')$$, 'a signature must be a PNG picture');
select public.report_sign_send((select v from rb where k = 'r1'));
select public.test_ok((select status = 'submitted' and author_sig like 'data:image/png%' from public.staff_reports where id = (select v from rb where k = 'r1')),
  'sending puts a copy of the author''s signature on the report');
select public.test_fails($$select public.report_save((select v from rb where k = 'r1'), null, 'Change', null, '[]'::jsonb, null)$$, 'a sent report cannot be changed');

-- other people
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e2', false);
select public.test_ok((select count(*) = 0 from public.staff_reports), 'another teacher cannot see the report');
select public.test_ok((select count(*) = 0 from public.staff_signatures where profile_id = '20000000-0000-0000-0000-0000000000e1'), 'nobody else can read a person''s signature');
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000c9', false);
select public.test_fails($$select public.report_save(null, null, 'Student report', null, '[{"t":"p","text":"x"}]'::jsonb, null)$$, 'students cannot write staff reports');

-- deputy can see it (administration sees all) but only the chosen reviewer accepts
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000f1', false);
select public.test_ok((select count(*) = 1 from public.staff_reports), 'a deputy can see all reports');
select public.test_fails($$select public.report_review((select v from rb where k = 'r1'), true, null)$$, 'only the chosen reviewer can accept a report');

-- director: needs a signature, then accepts
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000d0', false);
select public.test_fails($$select public.report_review((select v from rb where k = 'r1'), true, null)$$, 'the director must draw a signature before accepting');
select public.my_signature_set('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==');
update rb set s = public.report_review((select v from rb where k = 'r1'), true, 'Jaqsı') where k = 'r1';
select public.test_ok((select status = 'approved' and reviewer_sig is not null and report_no ~ '^KQM-H-' and content_sha256 ~ '^[0-9a-f]{64}$'
  from public.staff_reports where id = (select v from rb where k = 'r1')), 'accepting adds the director''s signature, a number and a content fingerprint');

-- task report: the director gives a task; the teacher writes it in the portal; accepting the task accepts the report
insert into rb (k, v) values ('task', public.task_create('Ilaje esabatı', null, 'event', 'normal', now() + interval '3 days', true, '[]',
  array['20000000-0000-0000-0000-0000000000e1']::uuid[]));
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
insert into rb (k, v) values ('asg', (select id from public.staff_task_assignees where task_id = (select v from rb where k = 'task')));
insert into rb (k, v) values ('r2', public.report_save(null, (select v from rb where k = 'asg'), 'Ilaje esabatı', null, '[{"t":"p","text":"Ilaje boldı."}]'::jsonb, null));
select public.report_sign_send((select v from rb where k = 'r2'));
select public.test_ok((select status = 'submitted' from public.staff_task_assignees where id = (select v from rb where k = 'asg')),
  'sending a written report hands in the task (no file needed)');
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000d0', false);
select public.task_review((select v from rb where k = 'asg'), false, 'Súwret qosıń');
select public.test_ok((select status = 'returned' and review_note = 'Súwret qosıń' from public.staff_reports where id = (select v from rb where k = 'r2')),
  'returning the task returns the written report too');
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
select public.report_save((select v from rb where k = 'r2'), null, 'Ilaje esabatı', null,
  '[{"t":"p","text":"Ilaje boldı."},{"t":"photo","path":"r2:41111111-1111-1111-1111-111111111111"}]'::jsonb, null);
select public.report_sign_send((select v from rb where k = 'r2'));
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000d0', false);
select public.report_review((select v from rb where k = 'r2'), true, null);
select public.test_ok((select r.status = 'approved' and r.report_no = a.report_no and r.check_code = a.check_code
  from public.staff_reports r join public.staff_task_assignees a on a.id = r.assignment_id where r.id = (select v from rb where k = 'r2')),
  'accepting the report accepts the task, with the same number and code');

-- public check
reset role;
create temp table rc2 as select report_no, check_code, assignment_id from public.staff_reports where report_no is not null;
grant select on rc2 to anon;
set role anon;
select public.test_ok((select public.verify_staff_report(report_no, check_code) ->> 'kind' = 'document' from rc2 where assignment_id is null),
  'anyone can check a standalone signed report');
select public.test_ok((select (public.verify_staff_report(report_no, check_code) ->> 'signed')::boolean from rc2 where assignment_id is not null),
  'the check of a task report says it was written and signed in the portal');
select public.test_ok((select public.verify_staff_report(report_no, 'ZZZZZZ') ->> 'result' = 'bad_code' from rc2 limit 1), 'a wrong code is refused');
reset role;
