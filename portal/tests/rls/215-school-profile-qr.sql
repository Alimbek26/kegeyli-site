-- 215: QR code of the school profile. Own empty database; begins with the whole test of 214 (one version of 2026–2027 saved):
--   createdb kq_sprq; psql -v ON_ERROR_STOP=1 -d kq_sprq -f portal/tests/rls/215-school-profile-qr.sql   (run from the repo root; prints PASS lines)
\i portal/tests/rls/214-school-profile.sql
reset role;
\i portal/sql/215-school-profile-qr.sql
\i portal/sql/215-school-profile-qr.sql
select set_config('t.uid', '00000000-0000-0000-0000-0000000214a1', false); set role authenticated;
select test_ok(spr_desk('list') #>> '{items,0,code}' ~ '^[A-HJ-NP-Z2-9]{12}$', 'an older version got a code');
create function pg_temp.d(p_size text, p_n int) returns jsonb language sql as $$ select jsonb_build_object('year', '2026–2027', 'data', jsonb_build_object('F', jsonb_build_object('size', p_size, 'counselor', 'Counsellor Example', 'ceeb', '', 'off', '{}'::jsonb),
  'M', jsonb_build_object('students', p_n, 'classes', 17, 'grades', '{"11":38}'::jsonb, 'sat', '{"n":7,"med":1270}'::jsonb, 'ielts', null, 'nat', '[["Mathematics",5]]'::jsonb))) $$;
select set_config('t.a', spr_desk('save', pg_temp.d('A4', 385)) ->> 'code', false);
select test_ok(spr_desk('save', pg_temp.d('Letter', 385)) ->> 'code' = current_setting('t.a') and jsonb_array_length(spr_desk('list') -> 'items') = 2, 'the same profile on other paper: the same version');
select set_config('t.b', spr_desk('save', pg_temp.d('A4', 386)) ->> 'code', false);
select test_ok(current_setting('t.a') <> current_setting('t.b'), 'another number: a new version with its own code');
set role anon;
select test_ok(x ->> 'status' = 'valid' and x #>> '{profile,students}' = '385' and x #>> '{profile,senior}' = '38' and x #>> '{profile,sat_med}' = '1270' and x -> 'profile' ? 'newer' and not x -> 'profile' ?| array['ceeb', 'ielts_n', 'by', 'nat'] and x::text !~ 'Admin', 'anyone: the totals of that day, a newer one is said, nobody who pressed the button')
  from (select spr_verify(regexp_replace(lower(current_setting('t.a')), '(.{4})(?=.)', '\1-', 'g')) x) q;
select test_ok(not spr_verify(current_setting('t.b')) -> 'profile' ? 'newer', 'the newest one says nothing about a newer');
select test_ok(spr_verify('AAAAAAAAAAAA') ->> 'status' = 'notfound' and spr_verify('x') ->> 'status' = 'invalid' and spr_verify(null) ->> 'status' = 'invalid', 'wrong codes');
select test_fails($$select public.spr_desk('list')$$, 'visitors: no list'); select test_fails($$select public.spr_new_code()$$, 'visitors: no codes'); select test_fails($$select * from public.spr_versions$$, 'the table stays closed');
