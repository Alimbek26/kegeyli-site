-- 187: suggested universities. Invented people only; everything is rolled back. Runs after 182 and 186 on kq_gm (stand-ins in run.sh).
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_fails(stmt text, want text, label text) returns void language plpgsql as $$
begin
  begin execute stmt; exception when others then
    if sqlerrm not like '%' || want || '%' then raise exception 'FAIL  % (other error: %)', label, sqlerrm; end if; raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label;
end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text, text) to authenticated, anon;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000001870' || k)::uuid, k || '187@x', json_build_object('full_name', 'Person ' || k)::jsonb from unnest(array['a1','b1','b2','c1']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000001870a1';
update public.profiles set role = 'guest' where id in ('00000000-0000-0000-0000-0000001870b1', '00000000-0000-0000-0000-0000001870b2');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000001870c1';
insert into public.gx_accounts (profile_id, full_name, school, status, match_on) values
  ('00000000-0000-0000-0000-0000001870b1', 'Guest One', 'School One', 'approved', true), ('00000000-0000-0000-0000-0000001870b2', 'Guest Two', 'School Two', 'approved', true);
delete from public.gm_apps; delete from public.uni_applications; delete from public.universities;
insert into public.universities (name, country, subjects, scholarship, deadline, docs) values
  ('U1', 'Aland', '{it,eng}', 'full', current_date + 30, '[{"k":"form"},{"t":"Portfolio"}]'), ('U2', 'Aland', '{it}', 'partial', current_date - 5, null),
  ('U3', 'Bland', '{it,med}', null, null, null), ('U4', 'O‘zbekiston', '{med}', 'full', null, null), ('U5', 'Bland', '{law}', 'full', current_date + 9, null);
select set_config('t.u' || substr(name, 2), id::text, true) from public.universities;
insert into public.students (id, full_name) values ('00000000-0000-0000-0000-000000187001', 'Synaqov Test');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001870b1', true);
select set_config('t.s', public.gm_student_save(null, 'Synaqova Gulnara', 11, '[{"type":"IELTS","result":"6.5"}]', '[]', null)::text, true);
select public.gm_app_add(current_setting('t.s')::bigint, current_setting('t.u3')::bigint);
select set_config('t.b', public.us_begin(null, current_setting('t.s')::bigint, '{"subjects":["it","hack"],"countries":["Nowhere"],"scholarship":"x"}', 'uz', 'bad-model')::text, true);
select public.test_ok((select b->'facts'->'wishes' = '{"subjects":["it"],"countries":[],"scholarship":"any"}' and b->>'model' = 'claude-haiku-5-5' from (select current_setting('t.b')::jsonb b) x), 'only known choices and models');
select public.test_ok((select jsonb_path_query_array(b, '$.universities[*].name') = '["U1"]' from (select current_setting('t.b')::jsonb b) x), 'candidates: right field, not on the list, deadline not passed');
select public.test_ok(current_setting('t.b') not ilike '%Synaqova%', 'the name is not in what Claude gets');
select public.test_fails($$select public.us_begin(null, current_setting('t.s')::bigint, '{}', 'en', null)$$, 'busy', 'one run at a time');
select public.test_fails($$select public.um_finish(1, null, 0, 0, null)$$, 'permission denied', 'a page cannot write a result');
reset role;
select public.um_finish((current_setting('t.b')::jsonb->>'id')::bigint, jsonb_build_object('summary', 's', 'picks', jsonb_build_array(jsonb_build_object('id', current_setting('t.u1')::bigint, 'fit', 'match'))), 1000, 100, null);
set role authenticated;
select public.test_ok((select (h->'last'->'result'->>'summary') = 's' and jsonb_array_length(h->'unis') = 5 and (h->>'day_left')::int = 4 from (select public.us_home(null, current_setting('t.s')::bigint) h) x), 'home: suggestion, list, one of the day''s runs used');
select public.test_ok(public.gm_home()->'students'->0->'last' = 'null'::jsonb, 'a suggestion is not shown as a match');
select public.test_ok(public.us_add((current_setting('t.b')::jsonb->>'id')::bigint, array[current_setting('t.u1')::bigint, current_setting('t.u5')::bigint]) = 1, 'only a suggested university is added');
select public.test_ok(public.us_add((current_setting('t.b')::jsonb->>'id')::bigint, array[current_setting('t.u1')::bigint]) = 0, 'never twice');
select public.test_ok((select a->>'now_category' = 'match' from jsonb_array_elements(public.gm_home()->'students'->0->'facts'->'applications') a where a->>'university' = 'U1'), 'the category comes with it');
select public.test_fails($$select public.us_begin(null, current_setting('t.s')::bigint, '{"subjects":["it"]}', 'en', null)$$, 'no universities', 'nothing left: no Claude call');
-- another guest, a teacher, a guest on a school student
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001870b2', true);
select public.test_fails($$select public.us_home(null, current_setting('t.s')::bigint)$$, 'not allowed', 'another guest sees nothing');
select public.test_fails($$select public.us_add((current_setting('t.b')::jsonb->>'id')::bigint, array[current_setting('t.u1')::bigint])$$, 'not allowed', 'another guest adds nothing');
select public.test_fails($$select public.us_home('00000000-0000-0000-0000-000000187001', null)$$, 'not allowed', 'a guest cannot open a student of the school');
select public.test_fails($$select public.us_home('00000000-0000-0000-0000-000000187001', current_setting('t.s')::bigint)$$, 'not allowed', 'never both kinds');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001870c1', true);
select public.test_fails($$select public.us_begin('00000000-0000-0000-0000-000000187001', null, '{}', 'en', null)$$, 'not allowed', 'a teacher who is no counsellor');
-- the school's counsellor
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001870a1', true);
select set_config('t.c', public.us_begin('00000000-0000-0000-0000-000000187001', null, '{"scholarship":"full"}', 'en', null)::text, true);
select public.test_ok((select jsonb_array_length(b->'universities') = 3 and b->'universities'->0->>'country' <> b->'universities'->1->>'country' from (select current_setting('t.c')::jsonb b) x), 'full scholarship only, countries in turn');
reset role;
select public.um_finish((current_setting('t.c')::jsonb->>'id')::bigint, jsonb_build_object('picks', jsonb_build_array(jsonb_build_object('id', current_setting('t.u1')::bigint, 'fit', 'reach'), jsonb_build_object('id', current_setting('t.u4')::bigint, 'fit', 'unknown'))), 1, 1, null);
set role authenticated;
select public.test_ok(public.us_add((current_setting('t.c')::jsonb->>'id')::bigint, array[current_setting('t.u1')::bigint, current_setting('t.u4')::bigint]) = 2, 'both added to the tracker');
reset role;
select public.test_ok((select category = 'reach' and deadline = current_date + 30 and checklist = '[{"k":"form","done":false},{"t":"Portfolio","done":false}]' and stage = 'considering' from public.uni_applications where university_id = current_setting('t.u1')::bigint), 'tracker row: category, deadline, documents');
select public.test_ok((select category is null and checklist->0->>'k' = 'uzreg' and jsonb_array_length(checklist) = 5 from public.uni_applications where university_id = current_setting('t.u4')::bigint), 'a university in Uzbekistan gets its own list');
set role authenticated;
select set_config('t.d', public.us_begin('00000000-0000-0000-0000-000000187001', null, '{"more":true}', 'en', null)::text, true);
select public.test_ok(current_setting('t.d') !~ '"name": "U[14]"', '"others" leaves out what was suggested before');
select public.test_fails('select public.us_pool(''{}'', 11, null)', 'permission denied', 'helpers are closed');
rollback;
