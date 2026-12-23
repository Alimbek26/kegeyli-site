-- 185: shelf check of the magazine. Invented people only. Everything is rolled back at the end.
begin;
reset role;
delete from public.library_mag_copies;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000185b1', 'l185@x', '{"full_name":"Kitapxanashı Mısal"}'),
  ('00000000-0000-0000-0000-0000000185c2', 'c185@x', '{"full_name":"Basqa Muǵallim"}');
update public.profiles set role = 'teacher' where id::text like '%185__';
insert into public.library_staff (profile_id) values ('00000000-0000-0000-0000-0000000185b1');
create or replace function public.t_c(p int) returns bigint language sql security definer set search_path = '' as $$ select id from public.library_mag_copies where issue_no = 4 and copy_no = p $$;
create or replace function public.t_st(p int) returns text language sql security definer set search_path = '' as $$ select status from public.library_mag_copies where issue_no = 4 and copy_no = p $$;

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000185c2', true);
select public.test_fails($$select public.lib_mag_checks()$$, 'another teacher cannot read the checks');
select public.test_fails($$select public.lib_mag_check_save(array[4], '{}')$$, 'another teacher cannot save a check');
select public.test_fails($$select * from public.library_mag_checks$$, 'nobody reads the table directly');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000185b1', true);
select public.test_fails($$select public.lib_mag_check_save(array[4], '{}')$$, 'an issue without copies: nothing to check');
select public.lib_mag_print(4, 7, null, 1);                      -- 1 archive, 2-7 shelf
select public.lib_mag_give('loan', jsonb_build_array(jsonb_build_object('copy', public.t_c(2), 'name', 'Aldınǵı Oqıwshı')), public.lib_today() + 1);
select public.lib_mag_set(array[public.t_c(2)], 'shelf');        -- came back: on the shelf, the history knows the name
select public.lib_mag_give('loan', jsonb_build_array(jsonb_build_object('copy', public.t_c(6), 'name', 'Házirgi Oqıwshı')), public.lib_today() + 1);
select public.lib_mag_give('gift', jsonb_build_array(jsonb_build_object('copy', public.t_c(7), 'name', 'Qonaq Mısal')));
select public.test_ok(public.lib_mag_last(array[public.t_c(2), public.t_c(3)]) -> public.t_c(2)::text ->> 'who' = 'Aldınǵı Oqıwshı' and not public.lib_mag_last(array[public.t_c(3)]) ? public.t_c(3)::text, 'the last person is found in the history');
-- expected 1,2,3,4,5 · seen 1,3,4 and 6 (which was lent) · missing 2,5
select public.test_fails($$select public.lib_mag_check_save(array[4], array[public.t_c(1), public.t_c(3)], array[public.t_c(3)])$$, 'a copy that was seen cannot be marked as lost');
select public.test_fails($$select public.lib_mag_check_save(array[4], array[public.t_c(1)], '{}', array[public.t_c(6)])$$, 'a copy that was not seen cannot come back');
select public.test_fails($$select public.lib_mag_check_save(array[4], array[public.t_c(1)], '{}', array[public.t_c(1)])$$, 'a check cannot unlock an archive copy');
select public.test_ok(jsonb_array_length(public.lib_mag_checks()) = 0 and public.t_st(6) = 'loan', 'refused checks change nothing');
select public.lib_mag_check_save(array[4, 4], array[public.t_c(1), public.t_c(3), public.t_c(4), public.t_c(6)], array[public.t_c(5)], array[public.t_c(6)], ' mısal ');
select public.test_ok(public.lib_mag_checks() -> 0 @> '{"expected": 5, "found": 3, "issues": [4], "note": "mısal", "by": "Kitapxanashı Mısal"}', 'the numbers are worked out in the database');
select public.test_ok(public.lib_mag_checks() -> 0 -> 'missing' = '[{"no": 4, "copy": 2, "who": "Aldınǵı Oqıwshı", "lost": false}, {"no": 4, "copy": 5, "who": null, "lost": true}]', 'missing copies with the last person');
select public.test_ok(public.lib_mag_checks() -> 0 -> 'back' @> '[{"copy": 6, "who": "Házirgi Oqıwshı", "was": "loan"}]', 'a copy that was recorded as lent is noted');
select public.test_ok(public.t_st(1) = 'archive' and public.t_st(2) = 'shelf' and public.t_st(5) = 'lost' and public.t_st(6) = 'shelf' and public.t_st(7) = 'gift', 'only the chosen copies change');
reset role;
drop function public.t_c(int); drop function public.t_st(int);
rollback;
