-- Lesson observations: the 07:30 reminder now lists the visits (lesson, time, class, teacher) instead of a number only.
-- Replaces obs_remind() from 54-observe-plus.sql: re-run this file after 54. Safe to run twice. No table changes.
-- The lesson times are a copy of BELLS in _src/build.py (also in portal/observe-plan.js). Since sql/212 the times come from the portal: re-run 212 after this file.
-- Notices still carry no scores; the list goes only to the observer who planned the visits.

create or replace function public.obs_remind()
returns int language plpgsql security definer set search_path = '' as $$
declare d date := (now() at time zone 'Asia/Tashkent')::date; n int := 0; r record;
  bells text[] := array['9:00', '9:50', '10:40', '11:35', '12:25', '13:40', '14:30', '15:20'];
begin
  for r in select p.observer_id, count(*) c,
                  string_agg(concat_ws(' · ', case when p.lesson_no is not null then p.lesson_no || ') ' || bells[p.lesson_no] end,
                                              nullif(btrim(p.class_name), ''), t.full_name),
                             E'\n' order by p.lesson_no nulls last, p.id) lines
             from public.obs_plan p left join public.teachers t on t.slug = p.teacher_slug
            where p.planned_on = d and p.done_obs is null group by p.observer_id loop
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.observer_id, 'obs_plan_today', r.c || ' · ' || to_char(d, 'DD.MM.YYYY'), left(r.lines, 600), 'observe.html#plan');
    n := n + 1;
  end loop;
  for r in select o.observer_id, count(*) c,
                  string_agg(concat_ws(' · ', nullif(btrim(o.class_name), ''), t.full_name), E'\n' order by o.id) lines
             from public.lesson_observations o left join public.teachers t on t.slug = o.teacher_slug
            where o.follow_up = d and o.observer_id is not null group by o.observer_id loop
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.observer_id, 'obs_follow_due', r.c || ' · ' || to_char(d, 'DD.MM.YYYY'), left(r.lines, 600), 'observe.html#plan');
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.obs_remind() from public, anon, authenticated;
