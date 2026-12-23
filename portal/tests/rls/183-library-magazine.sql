-- 183: the magazine in the library. Invented people only. Everything is rolled back at the end.
-- b1 librarian (teacher) · c2 another teacher · d1 student in 7-Y
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000183b1', 'l183@x', '{"full_name":"Kitapxanashı Mısal"}'),
  ('00000000-0000-0000-0000-0000000183c2', 'c183@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000183d1', 's183@x', '{"full_name":"Birinshi Oqıwshı"}');
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000183b1', '00000000-0000-0000-0000-0000000183c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000183d1';
insert into public.library_staff (profile_id) values ('00000000-0000-0000-0000-0000000183b1');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2043/2044', '2043-09-02', '2044-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2043/2044', '7-Y', 7, 'Y');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Birinshi Oqıwshı', 2041, (select id from public.classes where name = '7-Y'), '00000000-0000-0000-0000-0000000183d1', 't183:1');
create or replace function public.t_c(p_no int, p_copy int) returns bigint language sql security definer set search_path = '' as
  $$ select id from public.library_mag_copies where issue_no = p_no and copy_no = p_copy $$;
create or replace function public.t_st(p_no int, p_copy int) returns text language sql security definer set search_path = '' as
  $$ select status from public.library_mag_copies where issue_no = p_no and copy_no = p_copy $$;

select public.test_ok((select count(*) = 4 from public.library_mag_issues), 'the four issues are there after two runs, once each');

set role anon;
select public.test_fails($$select public.lib_mag_home()$$, 'visitors cannot open the magazine desk');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000183c2', true);
select public.test_fails($$select * from public.library_mag_copies$$, 'nobody reads the copies table directly');
select public.test_fails($$select public.lib_mag_print(4, 5, null)$$, 'a teacher who is not the librarian cannot add copies');
select public.test_fails($$select public.lib_mag_set(array[1]::bigint[], 'lost')$$, 'a teacher who is not the librarian cannot change copies');
select public.test_fails($$select public.lib_mag_history(1)$$, 'a teacher who is not the librarian cannot read the history');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000183b1', true);
select public.lib_mag_issue_save('{"no": 905, "pub": "2026-12-15", "pages": 52}');
select public.test_ok(public.lib_mag_print(905, 5, null, 2, 'print', 100, 'USD') @> '{"from": 1, "to": 5}', 'a print run numbers the copies from 1');
select public.test_ok(public.t_st(905, 2) = 'archive' and public.t_st(905, 3) = 'shelf', 'the first copies go to the archive');
select public.test_ok(public.lib_mag_print(905, 2, null) @> '{"from": 6, "to": 7}', 'a second run goes on with the numbers');
select public.test_fails($$select public.lib_mag_print(905, 501, null)$$, 'more than 500 copies are refused');
select public.test_fails($$select public.lib_mag_give('loan', jsonb_build_array(jsonb_build_object('copy', public.t_c(905, 1), 'name', 'Mısal Adam')), public.lib_today() + 3)$$, 'an archive copy cannot be lent');
select public.test_fails($$select public.lib_mag_give('loan', jsonb_build_array(jsonb_build_object('copy', public.t_c(905, 3), 'name', 'Mısal Adam')), public.lib_today() - 1)$$, 'a loan needs a return date that is not past');
select public.test_fails($$select public.lib_mag_give('gift', jsonb_build_array(jsonb_build_object('copy', public.t_c(905, 3), 'name', ' ')))$$, 'a gift needs a name');
select public.test_ok(public.lib_mag_give('loan', jsonb_build_array(jsonb_build_object('copy', public.t_c(905, 3),
  'student', (select id from public.students where import_key = 't183:1'))), public.lib_today() + 3) = 1, 'a copy is lent to a pupil');
select public.test_fails($$select public.lib_mag_give('gift', jsonb_build_array(jsonb_build_object('copy', public.t_c(905, 3), 'name', 'Basqa Adam')))$$, 'a copy that is out cannot be given again');
select public.test_ok(public.lib_mag_give('gift', jsonb_build_array(jsonb_build_object('copy', public.t_c(905, 4), 'name', 'Avtor Bir'), jsonb_build_object('copy', public.t_c(905, 5), 'name', 'Avtor Eki'))) = 2, 'several gifts in one step');
select public.test_fails($$select public.lib_mag_set(array[public.t_c(905, 4)], 'lost')$$, 'a gift cannot become lost');
select public.test_ok(public.lib_mag_home() #> '{copies}' @> '[{"no": 905, "copy": 3, "st": "loan", "who": "Birinshi Oqıwshı", "cls": "7-Y"}]', 'the librarian sees who has a copy');
select public.test_ok(public.lib_mag_extend(array[public.t_c(905, 3)], public.lib_today() + 10) = 1, 'a loan can be made longer');

-- everyone else
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000183d1', true);
select public.test_ok(public.lib_mag_home() -> 'mine' @> '[{"no": 905, "copy": 3}]', 'the pupil sees the copy they have');
select public.test_ok(not (public.lib_mag_home() -> 'issues' @> '[{"no": 905}]'), 'an issue that is not shown yet is hidden from pupils');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000183c2', true);
select public.test_ok(public.lib_mag_home()::text not like '%Oqıwshı%' and public.lib_mag_home()::text not like '%Avtor%' and not public.lib_mag_home() ? 'copies', 'other teachers see no names');

-- lost keeps the last holder, back clears it, undo of a run
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000183b1', true);
select public.lib_mag_set(array[public.t_c(905, 3)], 'lost');
select public.test_ok(public.lib_mag_home() #> '{copies}' @> '[{"no": 905, "copy": 3, "st": "lost", "who": "Birinshi Oqıwshı"}]', 'a lost copy keeps the name of the last person');
select public.lib_mag_set(array[public.t_c(905, 3)], 'shelf');
select public.test_ok(not (public.lib_mag_home() #> '{copies}' @> '[{"no": 905, "copy": 3, "who": "Birinshi Oqıwshı"}]') and jsonb_array_length(public.lib_mag_history(public.t_c(905, 3))) = 5, 'found again: on the shelf without a name, the whole history is kept');
select public.test_fails($$select public.lib_mag_print_undo((select min((b->>'id')::bigint) from jsonb_array_elements(public.lib_mag_home()->'batches') b where b->>'no' = '905'))$$, 'a run that was used cannot be removed');
select public.lib_mag_print_undo((select max((b->>'id')::bigint) from jsonb_array_elements(public.lib_mag_home()->'batches') b where b->>'no' = '905'));
select public.test_ok(public.t_c(905, 7) is null and public.t_c(905, 5) is not null, 'the newest untouched run can be removed');

-- the last copy of an issue stays at school
select public.lib_mag_print(1, 1, null, 0, 'found');
select public.test_fails($$select public.lib_mag_give('loan', jsonb_build_array(jsonb_build_object('copy', public.t_c(1, 1), 'name', 'Mısal Adam')), public.lib_today() + 3)$$, 'the only copy of an issue cannot leave the school');
select public.test_ok(public.t_st(1, 1) = 'shelf', 'a refused hand-out changes nothing');
reset role;
drop function public.t_c(int, int); drop function public.t_st(int, int);
rollback;
