-- 72: chess. Invented people only. Everything is rolled back at the end.
-- a1 admin · s1, s2 students of 9-Y · s3 student of 10-Y · p1 not approved yet
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000072a1', 'a72@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000072d1', 's72a@x', '{"full_name":"Aq Oyınshı"}'),
  ('00000000-0000-0000-0000-0000000072d2', 's72b@x', '{"full_name":"Qara Oyınshı"}'),
  ('00000000-0000-0000-0000-0000000072d3', 's72c@x', '{"full_name":"Úshinshi Oyınshı"}'),
  ('00000000-0000-0000-0000-0000000072e1', 'p72@x', '{"full_name":"Kútip Turǵan"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000072a1';
update public.profiles set role = 'student', class_name = '9-Y' where id in ('00000000-0000-0000-0000-0000000072d1', '00000000-0000-0000-0000-0000000072d2');
update public.profiles set role = 'student', class_name = '10-Y' where id = '00000000-0000-0000-0000-0000000072d3';
update public.profiles set role = 'pending' where id = '00000000-0000-0000-0000-0000000072e1';
create or replace function public.t72_as(k text) returns void language sql as $$
  select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000072' || k, true); $$;
create or replace function public.t72_g(k text) returns uuid language sql as $$ select current_setting('t.' || k)::uuid $$;
grant execute on function public.t72_as(text), public.t72_g(text) to anon, authenticated, service_role;

set role anon;
select public.test_fails($$select public.chess_lobby()$$, 'chess: visitors without an account cannot open the lobby');
select public.test_ok((select count(*) = 0 from public.chess_top('rating')), 'chess: visitors can read the (empty) leaderboard');
set role authenticated;
select public.t72_as('e1');
select public.test_fails($$select public.chess_new(300, 0)$$, 'chess: an account that is not approved yet cannot start a game');

-- game 1: s1 (White) against s2, ends in checkmate
select public.t72_as('d1');
select public.test_fails($$select public.chess_new(60, 0)$$, 'chess: unknown time settings are refused');
select set_config('t.g1', public.chess_new(300, 0, 'w')::text, true);
select public.test_fails($$select public.chess_join(public.t72_g('g1'))$$, 'chess: you cannot accept your own challenge');
select public.test_ok((public.chess_lobby() -> 'open' -> 0 ->> 'mine')::boolean, 'chess: my challenge is in the lobby');
select public.t72_as('d2');
select public.test_ok(public.chess_join(public.t72_g('g1')) ->> 'status' = 'live', 'chess: another student accepts, the game starts');
select public.test_ok((select white = '00000000-0000-0000-0000-0000000072d1' and w_ms = 300000 and rated from public.chess_games where id = public.t72_g('g1')), 'chess: the host got the colour asked for, both clocks start at 5 minutes');
select public.test_fails($$select public.chess_new(300, 0)$$, 'chess: no second game while one is being played');
select public.test_fails($$select public.chess_move(public.t72_g('g1'), 0, 'e7e5')$$, 'chess: Black cannot move first');
select public.test_fails($$update public.chess_games set result = '0-1', status = 'done' where id = public.t72_g('g1')$$, 'chess: a player cannot write the result into the table');
select public.test_fails($$update public.chess_players set rating = 2500$$, 'chess: a player cannot write a rating into the table');
select public.test_fails($$select public.chess_judge(public.t72_g('g1'), '0-1', 'mate')$$, 'chess: only the referee can give a verdict');
select public.test_fails($$select public.chess_finish(public.t72_g('g1'), '0-1', 'mate')$$, 'chess: the function that ends games cannot be called from a page');
select public.t72_as('d1');
select public.test_fails($$select public.chess_move(public.t72_g('g1'), 0, 'e2-e4')$$, 'chess: a move in the wrong form is refused');
select public.test_ok((public.chess_move(public.t72_g('g1'), 0, 'f2f3') ->> 'ply')::int = 1, 'chess: White moves');
select public.test_ok((public.chess_move(public.t72_g('g1'), 0, 'f2f3') ->> 'ply')::int = 1, 'chess: the same move sent twice is counted once');
select public.test_fails($$select public.chess_move(public.t72_g('g1'), 1, 'g2g4')$$, 'chess: White cannot move twice in a row');
select public.t72_as('d3');
select public.test_fails($$select public.chess_move(public.t72_g('g1'), 1, 'e7e5')$$, 'chess: somebody who is not in the game cannot move');
select public.test_ok(public.chess_game(public.t72_g('g1')) ->> 'moves' = 'f2f3', 'chess: other members can watch a game');
select public.t72_as('d2'); select public.chess_move(public.t72_g('g1'), 1, 'e7e5');
select public.t72_as('d1'); select public.chess_move(public.t72_g('g1'), 2, 'g2g4');
select public.t72_as('d2'); select public.chess_move(public.t72_g('g1'), 3, 'd8h4');
select public.test_ok(public.chess_claim(public.t72_g('g1'), 4, '0-1', 'mate') ->> 'status' = 'live', 'chess: the winner saying "I won" is not enough');
select public.t72_as('d1');
select public.test_ok(public.chess_claim(public.t72_g('g1'), 4, '0-1', 'mate') ->> 'result' = '0-1', 'chess: the game ends when the loser''s browser reports the same checkmate');
select public.test_ok((select rating = 1180 and losses = 1 from public.chess_players where profile_id = '00000000-0000-0000-0000-0000000072d1')
  and (select rating = 1220 and wins = 1 and peak = 1220 from public.chess_players where profile_id = '00000000-0000-0000-0000-0000000072d2'), 'chess: ratings move 20 points each way between equal new players');
set role anon;
select public.test_ok((select name = 'Qara Oyınshı' and cls = '9-Y' and rating = 1220 from public.chess_top('rating') limit 1), 'chess: the public leaderboard shows the winner first');
select public.test_ok((select pts = 1 and delta = 20 from public.chess_top('week') limit 1) and (select cls = '9-Y' and games = 2 and pts = 1 from public.chess_top_classes('month')), 'chess: weekly points and the class table count the game');
set role authenticated;

-- game 2: time runs out
select public.t72_as('d2'); select set_config('t.g2', public.chess_new(180, 2, 'w')::text, true);
select public.t72_as('d1'); select public.chess_join(public.t72_g('g2'));
select public.t72_as('d2'); select public.chess_move(public.t72_g('g2'), 0, 'e2e4');
select public.t72_as('d1'); select public.chess_move(public.t72_g('g2'), 1, 'e7e5');
select public.test_ok((select b_ms between 180000 and 182000 from public.chess_games where id = public.t72_g('g2')), 'chess: the 2-second bonus is added after a move');
reset role; update public.chess_games set turn_at = now() - interval '10 minutes' where id = public.t72_g('g2'); set role authenticated;
select public.t72_as('d2');
select public.test_ok((public.chess_move(public.t72_g('g2'), 2, 'g1f3') ->> 'reason') = 'time', 'chess: moving after your clock ran out loses on time');
select public.test_ok((select result = '0-1' and moves = 'e2e4 e7e5' from public.chess_games where id = public.t72_g('g2')), 'chess: the late move is not played and the other side wins');

-- game 3: draw by agreement; game 4: abandoned before it began
select public.t72_as('d1'); select set_config('t.g3', public.chess_new(600, 0, 'w')::text, true);
select public.t72_as('d2'); select public.chess_join(public.t72_g('g3'));
select public.t72_as('d1'); select public.chess_move(public.t72_g('g3'), 0, 'e2e4');
select public.test_ok(public.chess_draw(public.t72_g('g3'), 'offer') ->> 'draw_by' is null, 'chess: no draw offers before both have moved');
select public.t72_as('d2'); select public.chess_move(public.t72_g('g3'), 1, 'e7e5');
select public.test_ok(public.chess_draw(public.t72_g('g3'), 'offer') ->> 'draw_by' = 'b', 'chess: Black offers a draw');
select public.test_ok(public.chess_draw(public.t72_g('g3'), 'accept') ->> 'status' = 'live', 'chess: you cannot accept your own offer');
select public.t72_as('d1');
select public.test_ok(public.chess_draw(public.t72_g('g3'), 'accept') ->> 'reason' = 'agreed', 'chess: White accepts, the game is a draw');
select set_config('t.g4', public.chess_new(600, 0, 'w')::text, true);
select public.t72_as('d2'); select public.chess_join(public.t72_g('g4'));
select public.test_ok((select not rated from public.chess_games where id = public.t72_g('g4')), 'chess: the 4th game of the day between the same two players is not rated');
select public.test_ok(public.chess_resign(public.t72_g('g4')) ->> 'reason' = 'aborted', 'chess: leaving before the game really began cancels it (no loss)');

-- game 5: the referee finds an impossible move
select public.t72_as('d3'); select set_config('t.g5', public.chess_new(900, 10, 'w')::text, true);
select public.t72_as('d1'); select public.chess_join(public.t72_g('g5'));
select public.t72_as('d3'); select public.chess_move(public.t72_g('g5'), 0, 'e2e4');
select public.t72_as('d1'); select public.chess_move(public.t72_g('g5'), 1, 'e8e4');
set role service_role;
select public.chess_judge(public.t72_g('g5'), '1-0', 'illegal');
set role authenticated;
select public.test_ok((select result = '1-0' and reason = 'illegal' and w_delta > 0 and b_delta < 0 from public.chess_games where id = public.t72_g('g5')), 'chess: the referee''s verdict ends the game and moves the ratings');
select public.test_ok(jsonb_array_length(public.chess_history()) = 4 and public.chess_history() @> '[{"reason":"illegal","white":false}]', 'chess: my finished games are listed');
select public.test_ok(jsonb_array_length(public.chess_find('oyınshı')) = 2 and public.chess_find('x') = '[]'::jsonb, 'chess: finding an opponent by name');

-- admin
select public.test_fails($$select public.chess_admin_void(public.t72_g('g5'))$$, 'chess: a student cannot cancel games');
select public.test_fails($$select public.chess_admin_block('00000000-0000-0000-0000-0000000072d3', true)$$, 'chess: a student cannot block players');
select public.t72_as('a1');
select set_config('t.r', (select rating::text from public.chess_players where profile_id = '00000000-0000-0000-0000-0000000072d3'), true);
select public.chess_admin_void(public.t72_g('g5'));
select public.test_ok((select rating = 1200 and games = 0 and wins = 0 from public.chess_players where profile_id = '00000000-0000-0000-0000-0000000072d3') and current_setting('t.r')::int > 1200, 'chess: the admin cancels a game and the points go back');
select public.chess_admin_block('00000000-0000-0000-0000-0000000072d3', true);
select public.test_ok(jsonb_array_length(public.chess_admin_data() -> 'blocked') = 1, 'chess: the admin sees who is blocked');
select public.t72_as('d3');
select public.test_fails($$select public.chess_new(300, 0)$$, 'chess: a blocked player cannot start games');
reset role;
rollback;
