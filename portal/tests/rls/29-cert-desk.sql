-- Tests for 29-cert-desk.sql (runs after 06's tests; reuses its people):
-- a1 admin · c1, c2 teachers · d1 student · anon visitor. Prints PASS or stops with FAIL.
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
grant execute on function public.test_ok(boolean, text) to authenticated, anon;
create temp table cd (k text primary key, v jsonb);
grant all on cd to authenticated, anon;
-- a draft that came from the Google Sheet keeps its number; new ones continue after it
insert into public.issued_certs (id, name, code, created_by_name)
values ('KQM-' || extract(year from now() at time zone 'Asia/Tashkent')::int || '-0006', 'Imported Draft', 'WHY7', 'alimbek')
on conflict do nothing;

-- a student and a visitor cannot use the desk or read the tables
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_ok((public.cert_desk('list')->>'ok')::boolean is false, 'a student cannot open the desk');
do $$ begin
  perform 1 from public.issued_certs;
  raise exception 'FAIL  a portal member can read the register table directly';
exception when insufficient_privilege then raise warning 'PASS  nobody reads the register table directly';
end $$;
reset role;
set role anon;
select set_config('request.jwt.claim.sub', '', false);
do $$ begin
  perform public.cert_desk('list');
  raise exception 'FAIL  a visitor can call the desk';
exception when insufficient_privilege then raise warning 'PASS  a visitor cannot call the desk';
end $$;

-- a teacher makes drafts; numbers continue after the imported one
reset role; set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
insert into cd values ('issue', public.cert_desk('issue', '{"certs":[{"name":"Aygúl Testova","cls":"5-A","type":"Olympiad","reason":"=1st place","lang":"kaa"},{"name":"Nargúl Úlgieva","type":"Nope"}]}'));
select public.test_ok((select v->'certs'->0->>'id' like '%-0007' and v->'certs'->1->>'id' like '%-0008' from cd where k = 'issue'), 'new numbers continue after the imported draft (0007, 0008)');
select public.test_ok((select v->'certs'->0->>'code' ~ '^[2-9A-HJ-NP-Z]{4}$' from cd where k = 'issue'), 'check codes are 4 easy-to-read characters');
select public.test_ok((select (public.cert_desk('get', jsonb_build_object('id', v->'certs'->0->>'id'))->'cert'->>'reason') = '1st place' from cd where k = 'issue'), 'formula-like text is cleaned');
select public.test_ok((select (public.cert_desk('get', jsonb_build_object('id', v->'certs'->1->>'id'))->'cert'->>'type') = 'Other' from cd where k = 'issue'), 'an unknown type becomes Other');
select public.test_ok((public.cert_desk('issue', '{"certs":[{"name":"ok"},{"name":"  "}]}')->>'ok')::boolean is false, 'a list with an empty name is refused');
select public.test_ok((select count(*) = 3 from jsonb_array_elements(public.cert_desk('list')->'certs')), 'the refused list saved nothing (no lost numbers)');
select public.test_ok((public.cert_desk('ping')->>'role') = 'teacher', 'a teacher is a teacher at the desk');
select public.test_ok((select (public.cert_desk('confirm', jsonb_build_object('id', v->'certs'->0->>'id'))->>'ok')::boolean is false from cd where k = 'issue'), 'a teacher cannot confirm');
select public.test_ok((select (public.cert_desk('edit', jsonb_build_object('id', v->'certs'->0->>'id', 'cert', '{"cls":"5-B"}'::jsonb))->>'ok')::boolean from cd where k = 'issue'), 'a teacher edits own draft');
select public.test_ok((public.cert_desk('log')->>'ok')::boolean is false, 'a teacher cannot read the activity log');
insert into cd values ('own', public.cert_desk('issue', '{"certs":[{"name":"Mistake Draft"}]}'));
select public.test_ok((select (public.cert_desk('cancel', jsonb_build_object('id', v->'certs'->0->>'id', 'reason', 'typo'))->'cert'->>'status') = 'Cancelled' from cd where k = 'own'), 'a teacher cancels own draft');
-- another teacher cannot edit it
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_ok((select (public.cert_desk('cancel', jsonb_build_object('id', v->'certs'->0->>'id', 'reason', 'x'))->>'ok')::boolean is false from cd where k = 'issue'), 'another teacher cannot cancel my draft');
select public.test_ok((public.cert_desk('issue', '{}')->>'ok')::boolean is false, 'issue without a list is refused');
select public.test_ok((select (public.cert_desk('edit', jsonb_build_object('id', v->'certs'->0->>'id', 'cert', '{"cls":"9-A"}'::jsonb))->>'ok')::boolean is false from cd where k = 'issue'), 'another teacher cannot edit my draft');

-- a visitor checks a draft
reset role; set role anon;
select set_config('request.jwt.claim.sub', '', false);
select public.test_ok((select public.cert_verify(v->'certs'->0->>'id', v->'certs'->0->>'code')->>'status' = 'draft' from cd where k = 'issue'), 'a draft is not valid on the verify page');
select public.test_ok(public.cert_verify('nonsense')->>'status' = 'invalid', 'a wrong number format is invalid');

-- the admin confirms; then the visitor sees it, but only with the right code
reset role; set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_ok((public.cert_desk('ping')->>'role') = 'admin', 'a portal admin is a desk admin');
select public.test_ok((select (public.cert_desk('confirm', jsonb_build_object('id', v->'certs'->0->>'id', 'code', 'ZZZZ'))->>'ok')::boolean is false from cd where k = 'issue'), 'confirming with a wrong code is refused');
reset role;
insert into public.files (id, visibility, key, name, mime, size, purpose, status, owner_id) values
  ('30000000-0000-0000-0000-000000000001', 'public', 'cert-stamps/2026/12/abc-stamp.jpg', 'stamp.jpg', 'image/jpeg', 1000, 'cert-stamps', 'ready', '00000000-0000-0000-0000-0000000000a1'),
  ('30000000-0000-0000-0000-000000000002', 'public', 'news/2026/12/abc-other.jpg', 'other.jpg', 'image/jpeg', 1000, 'news', 'ready', '00000000-0000-0000-0000-0000000000a1')
on conflict do nothing;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_ok((select (public.cert_desk('confirm', jsonb_build_object('id', v->'certs'->0->>'id', 'photo_file', '30000000-0000-0000-0000-000000000002', 'photo_url', 'https://files.kegeyliqm.uz/news/2026/12/abc-other.jpg'))->>'ok')::boolean is false from cd where k = 'issue'), 'a file that is not a stamp photo is refused');
select public.test_ok((select (public.cert_desk('confirm', jsonb_build_object('id', v->'certs'->0->>'id', 'photo_file', '30000000-0000-0000-0000-000000000001', 'photo_url', 'https://evil.example/x.jpg'))->>'ok')::boolean is false from cd where k = 'issue'), 'a photo address that does not match the uploaded file is refused');
insert into cd values ('conf', (select public.cert_desk('confirm', jsonb_build_object('id', v->'certs'->0->>'id', 'code', v->'certs'->0->>'code', 'by', 'Director',
  'photo_file', '30000000-0000-0000-0000-000000000001', 'photo_url', 'https://files.kegeyliqm.uz/cert-stamps/2026/12/abc-stamp.jpg')) from cd where k = 'issue'));
select public.test_ok((select v->'cert'->>'status' = 'Valid' and (v->'cert'->>'pub')::boolean and v->'cert'->>'photo' = 'https://files.kegeyliqm.uz/cert-stamps/2026/12/abc-stamp.jpg' from cd where k = 'conf'), 'the admin confirms: valid, public, with the photo from Cloudflare R2');
select public.test_ok((select (public.cert_desk('edit', jsonb_build_object('id', v->'certs'->0->>'id', 'cert', '{"name":"X"}'::jsonb))->>'ok')::boolean is false from cd where k = 'issue'), 'a confirmed certificate cannot be edited');
select public.test_ok((select (public.cert_desk('cancel', jsonb_build_object('id', v->'certs'->1->>'id', 'reason', 'typo'))->'cert'->>'status') = 'Cancelled' from cd where k = 'issue'), 'the admin cancels a draft');
select public.test_ok((select count(*) >= 4 from jsonb_array_elements(public.cert_desk('log')->'log')), 'the admin reads the activity log');
select public.test_ok((public.cert_desk('setConfig', '{"texts":{"school":{"en":"Kegeyli QM","xx":"bad"},"hack":{"en":"x"}}}')->'texts') = '{"school":{"en":"Kegeyli QM"}}'::jsonb, 'only known certificate texts are saved');

reset role; set role anon;
select set_config('request.jwt.claim.sub', '', false);
select public.test_ok((select public.cert_verify(v->'certs'->0->>'id', '')->>'status' = 'needcode' from cd where k = 'issue'), 'without the check code the details stay hidden');
select public.test_ok((select public.cert_verify(v->'certs'->0->>'id', 'ABCD')->>'status' = 'badcode' from cd where k = 'issue'), 'a wrong check code shows nothing');
select public.test_ok((select r->>'status' = 'valid' and r->'cert'->>'name' = 'Aygúl Testova' and not (r->'cert' ? 'notes') and not (r->'cert' ? 'code')
  from (select public.cert_verify(lower(v->'certs'->0->>'id'), lower(v->'certs'->0->>'code')) r from cd where k = 'issue') z), 'the right code shows only public fields');
select public.test_ok((select public.cert_verify(v->'certs'->1->>'id', v->'certs'->1->>'code')->>'status' = 'cancelled' from cd where k = 'issue'), 'a cancelled draft shows as cancelled');

-- guessing protection: 10 wrong codes lock that number for an hour, even for the right code
select public.cert_verify(v->'certs'->0->>'id', 'ZZZ' || g) from cd, generate_series(1, 10) g where k = 'issue';
select public.test_ok((select public.cert_verify(v->'certs'->0->>'id', v->'certs'->0->>'code')->>'status' = 'locked' from cd where k = 'issue'), 'after 10 wrong codes the number is locked for an hour');
reset role;
delete from public.issued_cert_tries;
-- revoke
reset role; set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_ok((select (public.cert_desk('revoke', jsonb_build_object('id', v->'certs'->0->>'id', 'reason', ''))->>'ok')::boolean is false from cd where k = 'issue'), 'revoking needs a reason');
select public.cert_desk('revoke', jsonb_build_object('id', v->'certs'->0->>'id', 'reason', 'wrong name')) from cd where k = 'issue';
reset role; set role anon;
select public.test_ok((select r->>'status' = 'revoked' and r->'cert'->>'revoked' ~ '^\d{4}-' and not (r->'cert' ? 'photo')
  from (select public.cert_verify(v->'certs'->0->>'id', v->'certs'->0->>'code') r from cd where k = 'issue') z), 'a revoked certificate shows as revoked, without the photo');
reset role;
