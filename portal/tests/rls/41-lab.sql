-- 41: STEM lab mission leaderboard. Invented names only. Everything is rolled back at the end.
begin;
set role anon;
select set_config('t.r1', public.lab_start('jet-ramp')::text, true);
select public.test_fails($$select public.lab_start('rocket')$$, 'unknown missions are refused');
select public.test_fails($$select public.lab_add_score(current_setting('t.r1')::uuid, 'Sınaq Oqıwshı', '9-A', 6000)$$, 'a time longer than the real time since the start is refused');
reset role;
update public.lab_runs set started_at = now() - interval '7 seconds' where token = current_setting('t.r1')::uuid;
set role anon;
select public.test_fails($$select public.lab_add_score(current_setting('t.r1')::uuid, 'Sınaq Oqıwshı', '9-A', 3000)$$, 'a time quicker than possible is refused');
select public.test_fails($$select public.lab_add_score(current_setting('t.r1')::uuid, 'x', '9-A', 6000)$$, 'a one-letter name is refused');
select public.test_fails($$select public.lab_add_score(current_setting('t.r1')::uuid, 'https://spam.example', '9-A', 6000)$$, 'links as names are refused');
select public.test_ok(public.lab_add_score(current_setting('t.r1')::uuid, 'Sınaq Oqıwshı', '9-A', 6000) = 1, 'a real time is saved (place 1)');
select public.test_fails($$select public.lab_add_score(current_setting('t.r1')::uuid, 'Sınaq Oqıwshı', '9-A', 5500)$$, 'a ticket can be used only once');
-- a second player, faster
select set_config('t.r2', public.lab_start('jet-ramp')::text, true);
reset role;
update public.lab_runs set started_at = now() - interval '6 seconds' where token = current_setting('t.r2')::uuid;
set role anon;
select public.test_ok(public.lab_add_score(current_setting('t.r2')::uuid, 'Mısal Jıldam', 'X-Z', 5000) = 1, 'a faster player takes place 1 (bad class becomes guest)');
select public.test_ok((select array_agg(name order by ms) = array['Mısal Jıldam', 'Sınaq Oqıwshı'] and (select cls from public.lab_top('jet-ramp') limit 1) = 'guest' from public.lab_top('jet-ramp')), 'the leaderboard is fastest first');
select public.test_ok((select count(*) = 0 from public.lab_top('jet-targets')), 'other missions have their own board');
select public.test_fails($$select * from public.lab_scores$$, 'visitors cannot read the scores table');
select public.test_fails($$select * from public.lab_runs$$, 'visitors cannot read the tickets table');
reset role;
rollback;
