-- 182: university match for counsellors of other schools. Invented people only. Everything is rolled back at the end.
-- Needs the stand-ins made by run.sh (gx_accounts, gx_settings, universities, um_runs, ec_settings) when 116/27/175 did not run here.
begin;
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

insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000001820' || k)::uuid, k || '182@x', json_build_object('full_name', 'Person ' || k)::jsonb
  from unnest(array['a1','b1','b2','b3','c1']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000001820a1';
update public.profiles set role = 'guest' where id in ('00000000-0000-0000-0000-0000001820b1', '00000000-0000-0000-0000-0000001820b2', '00000000-0000-0000-0000-0000001820b3');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000001820c1';
insert into public.gx_accounts (profile_id, full_name, school, status) values
  ('00000000-0000-0000-0000-0000001820b1', 'Guest One', 'School One', 'approved'),
  ('00000000-0000-0000-0000-0000001820b2', 'Guest Two', 'School Two', 'approved'),
  ('00000000-0000-0000-0000-0000001820b3', 'Guest Three', 'School Three', 'waiting');
insert into public.universities (name, country, ielts_min, tests) values ('Test University 182', 'Testland', 6.5, 'SAT or ACT'), ('Other University 182', 'Testland', null, null);
select set_config('t.u1', (select id from public.universities where name = 'Test University 182')::text, true);
select set_config('t.u2', (select id from public.universities where name = 'Other University 182')::text, true);

-- admin switches the match on for guest one only
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820a1', true);
select public.gx_match_set('00000000-0000-0000-0000-0000001820b1', true);
select public.test_ok((select bool_and(case when x->>'full_name' = 'Guest One' then (x->>'match_on')::boolean else not (x->>'match_on')::boolean end) from jsonb_array_elements(public.gx_admin()->'accounts') x where x->>'full_name' like 'Guest%'), 'admin list shows match_on per account');

-- guest two (approved, match off) and guest three (waiting): nothing
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820b2', true);
select public.test_ok(public.gm_home()->>'state' = 'off', 'approved guest without the switch sees state off');
select public.test_fails($$select public.gm_student_save(null, 'A.B.', 11, '[]', '[]')$$, 'guest without the switch cannot add a student');
select public.test_fails($$select public.gx_match_set('00000000-0000-0000-0000-0000001820b2', true)$$, 'a guest cannot switch the match on herself');
select public.test_ok(public.gm_unis() = '[]'::jsonb, 'guest without the switch gets no university list');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820b3', true);
select public.test_ok(public.gm_home()->>'state' = 'waiting', 'waiting guest sees state waiting');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820c1', true);
select public.test_ok(public.gm_home()->>'state' = 'member', 'a school teacher is sent to the portal (state member)');

-- guest one works
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820b1', true);
select public.test_ok(public.gm_home()->>'state' = 'ok', 'guest with the switch sees state ok');
select public.test_ok(jsonb_array_length(public.gm_unis()) >= 2 and (public.gm_unis()->0) ? 'req' and not ((public.gm_unis()->0) ? 'students'), 'university list: id, name, requirements flag, nothing else');
select set_config('t.s1', public.gm_student_save(null, '  Synaqova Gulnara Example-qizi of a rather long name ', 11,
  '[{"type":"IELTS","result":"7.0","junk":"x"},{"type":"","result":"nothing"},{"type":"National subject certificate","subject":"Maths","level":"B+"}]',
  '[{"subject":"Maths","avg10":"9.2"},{"subject":"Bad","avg10":"12"},{"subject":"","avg10":"5"}]', 'wants engineering')::text, true);
select public.test_ok((select s->>'label' = 'Synaqova Gulnara Example-qizi of a rather long name' and jsonb_array_length(s->'certs') = 2 and not (s->'certs'->0 ? 'junk') and jsonb_array_length(s->'avgs') = 1 and (s->'avgs'->0->>'avg10')::numeric = 9.2
  from (select public.gm_home()->'students'->0 s) x), 'student saved: label trimmed, unknown keys and bad rows dropped');
select public.test_fails($$select public.gm_student_save(null, '', 11, '[]', '[]')$$, 'a label is needed');
select public.test_fails($$select public.gm_student_save(null, 'C.D.', 8, '[]', '[]')$$, 'grade 9-12 only');
select set_config('t.a1', public.gm_app_add(current_setting('t.s1')::bigint, current_setting('t.u1')::bigint, 'Engineering', 2027)::text, true);
select public.test_fails($$select public.gm_app_add(current_setting('t.s1')::bigint, current_setting('t.u1')::bigint, 'Engineering', 2027)$$, 'the same university twice is refused');
select public.test_fails($$select public.gm_app_add(current_setting('t.s1')::bigint, 999999999, null, null)$$, 'an unknown university is refused');
select public.test_ok((select f->>'grade' = '11' and jsonb_array_length(f->'applications') = 1 and f->'applications'->0->>'university' = 'Test University 182'
  and (f->'applications'->0->'requirements'->>'ielts_min')::numeric = 6.5 and not (f ? 'label') and not (f ? 'owner')
  from (select public.gm_home()->'students'->0->'facts' f) x), 'facts: grade, certificates, requirements of the university; never the label');
select public.test_ok((select jsonb_array_length(h->'students') = 1 and h->'students'->0->>'label' = 'Synaqova Gulnara Example-qizi of a rather long name' and jsonb_array_length(h->'students'->0->'facts'->'applications') = 1 from (select public.gm_home() h) x), 'home: the student with its application');
select public.test_ok(public.gm_apply(current_setting('t.a1')::bigint, 'reach'), 'a category can be saved');
select public.test_fails($$select public.gm_apply(current_setting('t.a1')::bigint, 'maybe')$$, 'only safety / match / reach');
select public.test_ok((select public.gm_home()->'students'->0->'facts'->'applications'->0->>'now_category') = 'reach', 'category written and shown in the facts');
-- the run starts (as the Edge Function would), costs are counted in the same table as the school's runs
select set_config('t.r1', (public.gm_begin(current_setting('t.s1')::bigint, 'uz', 'claude-haiku-5-5'))->>'id', true);
select public.test_fails($$select public.gm_begin(current_setting('t.s1')::bigint, 'uz', null)$$, 'a second run while one is working is refused (busy)');
reset role;
select public.test_ok((select gm_student = current_setting('t.s1')::bigint and student_id is null and status = 'working' and lang = 'uz' and facts::text not ilike '%Synaqova%' from public.um_runs where id = current_setting('t.r1')::bigint), 'run started; the student name is not in what Claude gets');
select public.um_finish(current_setting('t.r1')::bigint, '{"summary":"ok","apps":[]}', 1000, 500, null);
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820b1', true);
select public.test_ok((select h->'students'->0->'last'->'result'->>'summary' = 'ok' and (h->'students'->0->>'runs')::int = 1 from (select public.gm_home() h) x), 'home shows the finished run');
select public.test_ok(public.ec_month_spent() > 0, 'the cost counts against the school''s monthly limit');
-- guest two cannot touch guest one's records
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820b2', true);
reset role; update public.gx_accounts set match_on = true where profile_id = '00000000-0000-0000-0000-0000001820b2'; set role authenticated;
select public.test_ok(jsonb_array_length(public.gm_home()->'students') = 0, 'another guest sees none of her students');
select public.test_fails($$select public.gm_begin(current_setting('t.s1')::bigint, 'en', null)$$, 'another guest cannot run a match on her student');
select public.test_fails($$select public.gm_app_add(current_setting('t.s1')::bigint, current_setting('t.u2')::bigint, null, null)$$, 'another guest cannot add to her student');
select public.test_ok(not public.gm_apply(current_setting('t.a1')::bigint, 'safety'), 'another guest cannot change her category');
select public.test_ok(not public.gm_student_delete(current_setting('t.s1')::bigint), 'another guest cannot delete her student');
select public.test_fails($$select * from public.gm_students$$, 'the table itself is closed');
-- the school's own match still works as before (state member for staff; um_runs rows of the school have student_id)
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001820b1', true);
select public.test_ok(public.gm_student_delete(current_setting('t.s1')::bigint), 'the owner deletes her student');
reset role;
select public.test_ok((select count(*) = 0 from public.um_runs where id = current_setting('t.r1')::bigint), 'runs of a deleted student go with it (cascade)');
rollback;
