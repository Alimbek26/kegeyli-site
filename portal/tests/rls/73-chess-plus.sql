-- 73: chess part 2 (daily puzzle, tournaments, challenge notice). Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 teacher · s1, s2 students of 9-Y · s3 student of 10-Y
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000073a1', 'a73@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000073c1', 'c73@x', '{"full_name":"Muǵallim Mısal"}'),
  ('00000000-0000-0000-0000-0000000073d1', 's73a@x', '{"full_name":"Birinshi Oyınshı"}'),
  ('00000000-0000-0000-0000-0000000073d2', 's73b@x', '{"full_name":"Ekinshi Oyınshı"}'),
  ('00000000-0000-0000-0000-0000000073d3', 's73c@x', '{"full_name":"Úshinshi Oyınshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000073a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000073c1';
update public.profiles set role = 'student', class_name = '9-Y' where id in ('00000000-0000-0000-0000-0000000073d1', '00000000-0000-0000-0000-0000000073d2');
update public.profiles set role = 'student', class_name = '10-Y' where id = '00000000-0000-0000-0000-0000000073d3';
create or replace function public.t73_as(k text) returns void language sql as $$
  select set_config('request.jwt.claim.sub', case when k = '' then '' else '00000000-0000-0000-0000-0000000073' || k end, true); $$;
create or replace function public.t73_g(k text) returns uuid language sql as $$ select current_setting('t.' || k)::uuid $$;
grant execute on function public.t73_as(text), public.t73_g(text) to anon, authenticated, service_role;
grant select on public.notifications to authenticated;
-- two stand-in puzzles with the same answer, so the checks do not depend on the date
delete from public.chess_puzzles;
insert into public.chess_puzzles (n, fen, sol, mate) values
  (1, 'r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4', 'a1a2 b8b7 c1c2', 2),
  (2, 'r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4', 'a1a2 b8b7 c1c2', 2);

-- ---------- daily puzzle ----------
set role anon; select public.t73_as('');
select public.test_ok((public.chess_puzzle() ->> 'mate')::int = 2 and public.chess_puzzle() ->> 'mine' is null and not (public.chess_puzzle() ? 'sol'), 'puzzle: a visitor gets the position, never the answer');
select public.test_fails($$select * from public.chess_puzzles$$, 'puzzle: the answers table cannot be read');
select public.test_ok((public.chess_puzzle_move(public.chess_puzzle_today(), 0, 'h1h2') ->> 'ok')::boolean = false, 'puzzle: a wrong move is refused');
select public.test_ok(public.chess_puzzle_move(public.chess_puzzle_today(), 0, 'a1a2') ->> 'reply' = 'b8b7', 'puzzle: a right move gets the defender''s reply');
select public.test_fails($$select public.chess_puzzle_move(public.chess_puzzle_today() + 1, 0, 'a1a2')$$, 'puzzle: tomorrow''s puzzle cannot be tried today');
select public.test_ok((select count(*) = 0 from public.chess_puzzle_top('all')), 'puzzle: visitors are not on the leaderboard');
set role authenticated; select public.t73_as('d1');
select public.test_ok(public.chess_puzzle() -> 'mine' ->> 'step' = '0' and (public.chess_puzzle() ->> 'streak')::int = 0, 'puzzle: a member''s attempt starts when the puzzle is opened');
select public.chess_puzzle_move(public.chess_puzzle_today(), 0, 'h1h2');
select public.test_ok(public.chess_puzzle_move(public.chess_puzzle_today(), 1, 'c1c2') ->> 'points' is null, 'puzzle: the last move cannot be sent before the first');
select public.chess_puzzle_move(public.chess_puzzle_today(), 0, 'a1a2');
select public.test_ok(public.chess_puzzle() -> 'mine' ->> 'played' = 'a1a2 b8b7', 'puzzle: coming back later continues where I stopped');
select public.test_ok(public.chess_puzzle_move(public.chess_puzzle_today(), 1, 'c1c2') @> '{"done":true,"points":2,"streak":1}', 'puzzle: solved with one mistake = 2 points, streak 1');
select public.test_ok(public.chess_puzzle_move(public.chess_puzzle_today(), 1, 'c1c2') ->> 'points' is null, 'puzzle: solving again gives nothing more');
select public.test_fails($$update public.chess_puzzle_runs set mistakes = 0$$, 'puzzle: a member cannot edit their attempt');
select public.t73_as('d2');
select public.chess_puzzle();
select public.chess_puzzle_move(public.chess_puzzle_today(), 0, 'a1a2');
select public.test_ok(public.chess_puzzle_show(public.chess_puzzle_today()) = 'a1a2 b8b7 c1c2', 'puzzle: "show the answer" works');
select public.test_ok(public.chess_puzzle_move(public.chess_puzzle_today(), 1, 'c1c2') ->> 'points' is null and (public.chess_puzzle() -> 'mine' ->> 'gave_up')::boolean, 'puzzle: after seeing the answer there are no points today');
select public.t73_as('d3');
select public.chess_puzzle();
select public.chess_puzzle_move(public.chess_puzzle_today(), 0, 'a1a2'); select public.chess_puzzle_move(public.chess_puzzle_today(), 1, 'c1c2');
reset role;
insert into public.chess_puzzle_runs (profile_id, day, step, solved_at) values
  ('00000000-0000-0000-0000-0000000073d3', public.chess_puzzle_today() - 1, 2, now() - interval '1 day'),
  ('00000000-0000-0000-0000-0000000073d3', public.chess_puzzle_today() - 2, 2, now() - interval '2 days'),
  ('00000000-0000-0000-0000-0000000073d3', public.chess_puzzle_today() - 4, 2, now() - interval '4 days');
set role anon; select public.t73_as('');
select public.test_ok((select name = 'Úshinshi Oyınshı' and streak = 3 and clean >= 1 from public.chess_puzzle_top('all') limit 1)
  and (select count(*) = 2 from public.chess_puzzle_top('all')), 'puzzle: leaderboard by points; a streak counts days in a row; who gave up is not listed');

-- ---------- challenge notice ----------
set role authenticated; select public.t73_as('d1');
select set_config('t.g1', public.chess_new(300, 0, 'w', true, '00000000-0000-0000-0000-0000000073d2')::text, true);
select public.chess_cancel(public.t73_g('g1'));
select public.chess_new(300, 0, 'w', true, '00000000-0000-0000-0000-0000000073d2');
reset role;
select public.test_ok((select count(*) = 1 and min(title) = 'Birinshi Oyınshı' and min(body) like '%(5+0)' and min(link) like '../games/chess/?g=%' from public.notifications
  where user_id = '00000000-0000-0000-0000-0000000073d2' and kind = 'chess_challenge'), 'notice: a personal challenge makes one notice (not two in 10 minutes)');
select public.test_ok(public.notify_group('chess_challenge') = 'chess' and public.notify_group('uni_deadline') = 'university', 'notice: chess notices are their own group');
delete from public.chess_games where status = 'open';

-- ---------- tournaments ----------
set role authenticated; select public.t73_as('d1');
select public.test_fails($$select public.chess_tour_new('Shembi arenası', now(), 30, 300, 0)$$, 'tournament: a student cannot create one');
select public.t73_as('c1');
select public.test_fails($$select public.chess_tour_new('Shembi arenası', now(), 25, 300, 0)$$, 'tournament: unknown length is refused');
select set_config('t.t1', public.chess_tour_new('  Shembi   arenası ', now(), 30, 300, 0)::text, true);
select set_config('t.t2', public.chess_tour_new('Keleshek turnir', now() + interval '2 days', 60, 180, 2)::text, true);
select public.test_ok(jsonb_array_length(public.chess_tours_list() -> 'list') = 2 and (public.chess_tours_list() ->> 'staff')::boolean
  and public.chess_tours_list() -> 'list' -> 0 ->> 'name' = 'Shembi arenası' and public.chess_tours_list() -> 'list' -> 0 ->> 'state' = 'running', 'tournament: a teacher creates two; the running one is first');
select public.t73_as('d1');
select public.test_fails($$select public.chess_tour_ready(public.t73_g('t1'))$$, 'tournament: you must join before playing');
select public.chess_tour_join(public.t73_g('t1')); select public.chess_tour_join(public.t73_g('t2'));
select public.test_ok(public.chess_tour_ready(public.t73_g('t2')) -> 'me' ->> 'waiting' = 'false', 'tournament: no games before the start');
select public.test_ok(public.chess_tour_ready(public.t73_g('t1')) -> 'me' ->> 'waiting' = 'true', 'tournament: the first player waits');
select public.t73_as('d2'); select public.chess_tour_join(public.t73_g('t1'));
select set_config('t.tg', public.chess_tour_ready(public.t73_g('t1')) -> 'me' ->> 'game', true);
select public.test_ok(public.t73_g('tg') is not null and (select tour_id = public.t73_g('t1') and status = 'live' and w_ms = 300000 from public.chess_games where id = public.t73_g('tg')), 'tournament: the second player is paired at once');
select public.t73_as('d3'); select public.chess_tour_join(public.t73_g('t1'));
select public.test_ok(public.chess_tour_ready(public.t73_g('t1')) -> 'me' ->> 'game' is null, 'tournament: a third player waits for a free opponent');
select public.test_fails($$select public.chess_tour_cancel(public.t73_g('t1'))$$, 'tournament: a student cannot cancel it');
-- play: two moves, then White's player resigns
select public.t73_as(right((select white::text from public.chess_games where id = public.t73_g('tg')), 2)); select public.chess_move(public.t73_g('tg'), 0, 'e2e4');
select set_config('t.w', right((select white::text from public.chess_games where id = public.t73_g('tg')), 2), true), set_config('t.b', right((select black::text from public.chess_games where id = public.t73_g('tg')), 2), true);
select public.t73_as(current_setting('t.b')); select public.chess_move(public.t73_g('tg'), 1, 'e7e5');
select public.t73_as(current_setting('t.w')); select public.chess_resign(public.t73_g('tg'));
reset role;
select public.test_ok((select score = 1 and wins = 1 and games = 1 from public.chess_tour_players where tour_id = public.t73_g('t1') and right(profile_id::text, 2) = current_setting('t.b'))
  and (select score = 0 and games = 1 from public.chess_tour_players where tour_id = public.t73_g('t1') and right(profile_id::text, 2) = current_setting('t.w')), 'tournament: the winner gets 1 point');
set role authenticated;
select public.test_ok((select w_delta <> 0 from public.chess_games where id = public.t73_g('tg')), 'tournament: games are rated like ordinary games');
-- the loser plays the waiting third player, who never comes to the board
select set_config('t.tg2', public.chess_tour_ready(public.t73_g('t1')) -> 'me' ->> 'game', true);
select public.test_ok((select '00000000-0000-0000-0000-0000000073d3' in (white, black) from public.chess_games where id = public.t73_g('tg2')), 'tournament: the next game is against the player who was waiting');
select public.test_ok(public.chess_resign(public.t73_g('tg2')) ->> 'reason' = 'resign', 'tournament: leaving a game at once is a loss (not a cancelled game)');
select public.test_ok((select not rated and w_delta = 0 from public.chess_games where id = public.t73_g('tg2')), 'tournament: … without a rating change');
select public.t73_as('d1'); select public.chess_tour_ready(public.t73_g('t1'));
select public.t73_as('d2'); select set_config('t.tg3', public.chess_tour_ready(public.t73_g('t1')) -> 'me' ->> 'game', true);
reset role; update public.chess_games set turn_at = now() - interval '50 seconds' where status = 'live' and tour_id = public.t73_g('t1'); set role authenticated;
select public.chess_tour(public.t73_g('t1'));
select public.test_ok((select count(*) = 0 from public.chess_games where status = 'live' and tour_id = public.t73_g('t1'))
  and (select count(*) >= 1 from public.chess_games where tour_id = public.t73_g('t1') and reason = 'noshow' and not rated), 'tournament: not making the first move in 45 seconds loses the game');
set role anon; select public.t73_as('');
select public.test_ok(public.chess_tour_public() ->> 'name' = 'Shembi arenası' and jsonb_array_length(public.chess_tour_public() -> 'table') = 3
  and public.chess_tour_public() -> 'classes' @> '[{"cls":"9-Y"},{"cls":"10-Y"}]', 'tournament: visitors see the standings and the class table');
select public.test_fails($$select public.chess_tour(public.t73_g('t1'))$$, 'tournament: visitors cannot open the players'' page');
select public.test_fails($$select * from public.chess_tour_players$$, 'tournament: the tables cannot be read directly');
set role authenticated; select public.t73_as('a1');
select public.chess_tour_cancel(public.t73_g('t1'));
select public.test_ok(jsonb_array_length(public.chess_tours_list() -> 'list') = 1, 'tournament: the admin cancels it; it leaves the list');
reset role;
rollback;
