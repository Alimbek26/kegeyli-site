-- 209: recommendation letter helper. Invented people only; everything is rolled back. Runs on kq_letters after 45 and 51 (see run.sh).
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_err(stmt text, want text, label text) returns void language plpgsql as $$
begin
  begin execute stmt; exception when others then
    if sqlerrm not like '%' || want || '%' then raise exception 'FAIL  % (other error: %)', label, sqlerrm; end if; raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label;
end $$;
grant execute on function public.test_ok(boolean, text), public.test_err(text, text, text) to authenticated, anon;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000002090' || k)::uuid, k || '209@x', json_build_object('full_name', 'Person ' || k)::jsonb from unnest(array['a1','c1','c2','c3','d1']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000002090a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000002090c1', '00000000-0000-0000-0000-0000002090c2', '00000000-0000-0000-0000-0000002090c3');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000002090d1';
insert into public.cns_staff (profile_id) values ('00000000-0000-0000-0000-0000002090c3');          -- c3 = counsellor, c1 = the teacher, c2 = another teacher
insert into public.students (id, full_name, profile_id) values ('00000000-0000-0000-0000-000000209001', 'Synaqova Test', '00000000-0000-0000-0000-0000002090d1');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000002090a1', true);
insert into public.uni_letters (student_id, teacher_id, kind) values ('00000000-0000-0000-0000-000000209001', '00000000-0000-0000-0000-0000002090c1', 'teacher');
select set_config('t.l', (select max(id)::text from public.uni_letters), true);
update public.ec_settings set month_usd = 5;
create or replace function public.t_me(k text) returns void language sql as $$ select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000002090' || k, true) $$;
create or replace function public.t_l() returns bigint language sql stable as $$ select current_setting('t.l')::bigint $$;
grant execute on function public.t_me(text), public.t_l() to authenticated;

-- who sees anything
set local role authenticated;
select public.t_me('d1');
select public.test_ok(public.lh_get(public.t_l()) = '{"role": null}', 'the student gets nothing, not even that a draft exists');
select public.test_err('select * from public.lh_letters', 'permission denied', 'no page reads the table');
select public.test_err($$select public.lh_save(public.t_l(), '{"story":"x"}', 'kaa')$$, 'not allowed', 'the student cannot answer');
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'not allowed', 'the student cannot start Claude');
select public.t_me('c2');
select public.test_ok(public.lh_get(public.t_l())->>'role' is null, 'another teacher gets nothing');
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'not allowed', 'another teacher cannot start Claude');
select public.t_me('c3');
select public.test_ok(public.lh_get(public.t_l())->>'role' = 'checker', 'the counsellor is the checker');
select public.test_err($$select public.lh_save(public.t_l(), '{"story":"x"}', 'kaa')$$, 'not allowed', 'the counsellor cannot answer for the teacher');

-- answers and the first letter
select public.t_me('c1');
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'no answers', 'no letter without answers');
select public.lh_save(public.t_l(), '{"known":"3 jıl","best":"Fizika","story":"Bir waqıya","pron":"it","junk":"x"}', 'kaa');
select public.test_ok(not (public.lh_get(public.t_l())->'answers' ?| array['junk', 'pron']), 'unknown fields and pronouns are dropped');
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'no answers', 'he or she must be chosen');
select public.lh_save(public.t_l(), '{"known":"3 jıl","best":"Fizika","story":"Bir waqıya","pron":"she"}', 'kaa');
select set_config('t.r', public.lh_begin(public.t_l(), 'draft')->>'id', true);
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'busy', 'one run at a time');
select public.test_err($$select public.lh_finish(1, '{}', 0, 0, null)$$, 'permission denied', 'a page cannot write an answer of Claude');
reset role;
select public.lh_finish(current_setting('t.r')::bigint, '{"letter":"","back":"","asks":[{"q":"story","text":"Qashan?"}]}', 1000, 100, null);
set local role authenticated;
select public.test_ok(public.lh_get(public.t_l())->>'body' is null and jsonb_array_length(public.lh_get(public.t_l())->'asks') = 1, 'too little to go on: questions, no letter');
select set_config('t.r', public.lh_begin(public.t_l(), 'draft')->>'id', true);
reset role;
select public.lh_finish(current_setting('t.r')::bigint, jsonb_build_object('letter', repeat('English text. ', 20), 'back', 'Awdarma', 'asks', '[]'::jsonb), 2000, 1000, null);
select public.test_ok((select cost = 0.014 from public.lh_runs where id = current_setting('t.r')::bigint) and public.ec_month_spent() >= 0.014, 'the cost counts in the shared monthly limit');
set local role authenticated;

-- the order of the approvals
select public.t_me('c3');
select public.test_err($$select public.lh_check(public.t_l(), 1, true, null)$$, 'teacher first', 'the counsellor cannot approve before the teacher');
select public.test_err($$select public.lh_teacher_ok(public.t_l(), 1)$$, 'not allowed', 'nobody approves for the teacher');
select public.t_me('a1');
select public.test_err($$select public.lh_teacher_ok(public.t_l(), 1)$$, 'not allowed', 'an administrator does not approve for the teacher either');
select public.t_me('c1');
select public.test_err($$select public.lh_teacher_ok(public.t_l(), 0)$$, 'changed meanwhile', 'an old version cannot be approved');
select public.test_ok((public.lh_teacher_ok(public.t_l(), 1)->>'teacher_ok')::boolean, 'the teacher approves');
select public.test_err($$select public.lh_check(public.t_l(), 1, true, null)$$, 'not allowed', 'the teacher is not the checker');
reset role;
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000002090c3' and kind = 'uni_letter_check'), 'the counsellor gets a notice');
select public.test_ok(not exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000002090d1' and kind in ('uni_letter_check', 'uni_letter_back')), 'the student gets none');
set local role authenticated;

-- a change of the English takes both approvals away and needs a new translation
select public.t_me('c3');
select public.test_ok((public.lh_check(public.t_l(), 1, true, null)->>'counsel_ok')::boolean, 'the counsellor approves');
select public.lh_edit(public.t_l(), 1, repeat('Better English. ', 20));
select public.test_ok((select not (g->>'teacher_ok')::boolean and not (g->>'counsel_ok')::boolean and not (g->>'fresh')::boolean from public.lh_get(public.t_l()) g), 'a corrected letter needs both approvals again');
select public.t_me('c1');
select public.test_err($$select public.lh_teacher_ok(public.t_l(), 2)$$, 'translation is old', 'the teacher cannot approve what they cannot read');
select set_config('t.r', public.lh_begin(public.t_l(), 'back')->>'id', true);
reset role;
select public.lh_finish(current_setting('t.r')::bigint, '{"back":"Jańa awdarma"}', 10, 10, null);
set local role authenticated;
select public.test_ok((public.lh_teacher_ok(public.t_l(), 2)->>'teacher_ok')::boolean, 'after the new translation the teacher approves');

-- returned with a reason
select public.t_me('c3');
select public.test_err($$select public.lh_check(public.t_l(), 2, false, ' ')$$, 'short reason', 'a return needs a reason');
select public.test_ok((select not (g->>'teacher_ok')::boolean and g->>'note' = 'Add the year' from public.lh_check(public.t_l(), 2, false, 'Add the year') g), 'returned to the teacher with the reason');

-- a slow answer for an old version is thrown away
select public.t_me('c1');
select set_config('t.r', public.lh_begin(public.t_l(), 'change')->>'id', true);
select public.lh_edit(public.t_l(), 2, repeat('Typed by hand. ', 20));
reset role;
select public.test_ok(public.lh_finish(current_setting('t.r')::bigint, '{"letter":"late","back":"late"}', 10, 10, null)->>'ok' = 'false'
  and (select body like 'Typed by hand%' from public.lh_letters where letter_id = public.t_l()), 'a late answer does not overwrite newer text');

-- limits
insert into public.lh_runs (letter_id, mode, base_rev, model, status, created_by) select public.t_l(), 'draft', 0, 'claude-sonnet-5-5', 'done', '00000000-0000-0000-0000-0000002090c1' from generate_series(1, 15);
set local role authenticated;
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'day limit', 'the day limit holds');
reset role; delete from public.lh_runs; insert into public.lh_runs (mode, base_rev, model, status, cost) values ('draft', 0, 'claude-sonnet-5-5', 'done', 6);
set local role authenticated;
select public.test_err($$select public.lh_begin(public.t_l(), 'draft')$$, 'month limit', 'the monthly money limit holds');
reset role;
update public.uni_letters set status = 'declined', teacher_note = 'no time' where id = public.t_l();
set local role authenticated;
select public.test_err($$select public.lh_save(public.t_l(), '{}', 'kaa')$$, 'letter closed', 'a declined letter does not change');
set local role anon;
select public.test_err($$select public.lh_get(1)$$, 'permission denied', 'visitors get nothing');
rollback;
