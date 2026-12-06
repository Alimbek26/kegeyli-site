-- Tests for 24-report-delete-draft.sql (runs after 22's tests; reuses its people). Prints PASS or stops with FAIL.
reset role;
create temp table rd (k text primary key, v bigint);
grant all on rd to authenticated;
set role authenticated;
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
insert into rd values ('a', public.report_save(null, null, 'Qaralama esabat', '2026-12-06', '[{"t":"p","text":"x"}]'::jsonb, '20000000-0000-0000-0000-0000000000d0'));
insert into rd values ('b', public.report_save(null, null, 'Ekinshi qaralama', '2026-12-06', '[{"t":"p","text":"y"}]'::jsonb, '20000000-0000-0000-0000-0000000000d0'));
-- someone else cannot delete it
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e2', false);
select public.test_fails($$select public.report_delete_draft((select v from rd where k = 'a'))$$, 'another teacher cannot delete my draft');
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000d0', false);
select public.test_fails($$select public.report_delete_draft((select v from rd where k = 'a'))$$, 'even the director cannot delete my draft');
-- the author can
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
select public.report_delete_draft((select v from rd where k = 'a'));
reset role;
select public.test_ok((select count(*) = 0 from public.staff_reports where id = (select v from rd where k = 'a')), 'the author deleted their own draft');
-- a sent report cannot be deleted
update public.staff_reports set status = 'submitted', author_signed_at = now() where id = (select v from rd where k = 'b');
set role authenticated;
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
select public.test_fails($$select public.report_delete_draft((select v from rd where k = 'b'))$$, 'a sent report can never be deleted');
reset role;
