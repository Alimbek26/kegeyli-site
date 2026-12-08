-- =====================================================================
-- Kegeyli site · LEADERBOARD FOR THE SPACE QUIZ (games/space/)
-- Adds the three space modes (sp-solar, sp-sky, sp-explore) to the quiz-game leaderboard
-- made in 11-game-scores.sql (and extended in 41-game-bio.sql). Nothing else changes. Safe to run twice.
-- Until this file is run the game still works; scores are just kept on the player's device.
-- =====================================================================
alter table public.game_scores drop constraint if exists game_scores_game_check;
alter table public.game_scores add constraint game_scores_game_check
  check (game in ('words-ielts','words-sat','flags','capitals','el-name','el-sym','bio-animal','bio-plant','bio-body',
                  'sp-solar','sp-sky','sp-explore'));

create or replace function public.start_game(p_game text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v uuid;
begin
  if p_game not in ('words-ielts','words-sat','flags','capitals','el-name','el-sym','bio-animal','bio-plant','bio-body',
                    'sp-solar','sp-sky','sp-explore') then raise exception 'bad_game'; end if;
  if (select count(*) from public.game_runs where started_at > now() - interval '1 minute') >= 400 then raise exception 'busy'; end if;
  delete from public.game_runs where started_at < now() - interval '1 day';
  insert into public.game_runs (game) values (p_game) returning token into v;
  return v;
end;
$$;

revoke all on function public.start_game(text) from public;
grant execute on function public.start_game(text) to anon, authenticated;
