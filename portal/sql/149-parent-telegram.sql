-- 149: Telegram messages for parents (owner asked, 20 Dec 2026). Needs 147 (parents) and 20/34 (notifications + the notify bot).
-- A parent connects the portal's Telegram bot once on parent.html (parent_tg_code → "/start <code>", the same link table as staff).
-- Once a day (pg_cron 'parent-day', 18:30 Tashkent, Mon–Sat) parent_day_notices() writes ONE notice per parent and child with the
-- grades and NB of the lessons since the last message (at most the last 3 days), and the notify function sends it to Telegram.
--
-- PRIVACY RULE (added to the five rules of 147, to be confirmed by the owner before the switch goes on):
--   6. A Telegram message goes only to a parent who connected Telegram themselves, only about their own child, and carries only
--      the child's first name, the subjects with that day's grades and NB marks. No teacher names, no comments, no other pupils,
--      no class averages. The parent can switch it off on the parent page at any time (parent_tg_off) and the school can switch
--      it off for everybody (parent_settings.tg = false).
-- Safe to run twice. The switch parent_settings.tg starts OFF.

alter table public.parent_settings add column if not exists tg boolean not null default false;
alter table public.parent_links add column if not exists told_until date;   -- last lesson day already sent to this parent

-- code for the portal bot ("/start <code>"), parents only
create or replace function public.parent_tg_code()
returns text language plpgsql security definer set search_path = '' as $$
declare c text;
begin
  if not public.parent_on() then raise exception 'parents are not switched on'; end if;
  if not exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'parent') then raise exception 'parents only'; end if;
  delete from public.telegram_link_codes where profile_id = (select auth.uid()) or created_at < now() - interval '30 minutes';
  c := replace(gen_random_uuid()::text, '-', '');
  insert into public.telegram_link_codes (code, profile_id) values (c, (select auth.uid()));
  return c;
end $$;

create or replace function public.parent_tg_state()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('on', coalesce((select tg from public.parent_settings), false) and public.parent_on(),
    'linked', exists (select 1 from public.telegram_links t where t.profile_id = (select auth.uid())))
$$;

create or replace function public.parent_tg_off()
returns void language sql security definer set search_path = '' as $$
  delete from public.telegram_links where profile_id = (select auth.uid())
    and exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'parent');
$$;

-- admin switch for the messages (separate from the parent accounts switch)
create or replace function public.parent_tg_set_on(p_on boolean)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  update public.parent_settings set tg = coalesce(p_on, false);
  return coalesce(p_on, false);
end $$;

-- the daily job: one notice per parent + child with new lesson days; never on a day without grades or NB
create or replace function public.parent_day_notices()
returns int language plpgsql security definer set search_path = '' as $$
declare r record; body text; first text; n int := 0; d date := (now() at time zone 'Asia/Tashkent')::date; upto date;
begin
  if not public.parent_on() or not coalesce((select tg from public.parent_settings), false) then return 0; end if;
  for r in
    select l.parent_id, l.student_id, l.told_until, s.full_name
      from public.parent_links l
      join public.profiles p on p.id = l.parent_id and p.role = 'parent'
      join public.telegram_links t on t.profile_id = l.parent_id
      join public.students s on s.id = l.student_id and s.status = 'studying'
  loop
    select string_agg(line, E'\n' order by day, subj), max(day) into body, upto from (
      select pl.date as day, j.subject as subj,
             to_char(pl.date, 'DD.MM') || ' · ' || j.subject || ': ' ||
             string_agg(case when m.absent then 'NB' || case when m.excused then ' (sebepli)' else '' end
                             else m.grade || case when coalesce(pl.max_score, 10) <> 10 then '/' || pl.max_score else '' end end, ', ') as line
        from public.pj_students ps
        join public.pj_marks m on m.piima_student_id = ps.piima_id
        join public.pj_lessons pl on pl.id = m.lesson_id
        join public.pj_journals j on j.id = pl.journal_id
       where ps.student_id = r.student_id and (m.grade is not null or m.absent)
         and pl.date > greatest(coalesce(r.told_until, d - 3), d - 3) and pl.date <= d
       group by pl.date, j.subject) x;
    if body is null then continue; end if;
    first := split_part(btrim(r.full_name), ' ', 2);
    if first = '' then first := split_part(btrim(r.full_name), ' ', 1); end if;
    insert into public.notifications (user_id, kind, title, body, link)
      values (r.parent_id, 'par_day', first || ': jańa bahalar · yangi baholar', left(body, 1500), 'parent.html#' || r.student_id);
    update public.parent_links set told_until = upto where parent_id = r.parent_id and student_id = r.student_id;
    n := n + 1;
  end loop;
  return n;
end $$;

revoke all on function public.parent_tg_code(), public.parent_tg_state(), public.parent_tg_off(), public.parent_tg_set_on(boolean),
  public.parent_day_notices() from public, anon;
grant execute on function public.parent_tg_code(), public.parent_tg_state(), public.parent_tg_off(), public.parent_tg_set_on(boolean) to authenticated;
revoke execute on function public.parent_day_notices() from authenticated;

-- 18:30 Tashkent = 13:30 UTC, Monday–Saturday (after the 14:00 journal copy would be too early: PIIMA copy runs 14:00 and 20:00
-- Tashkent, so 20:40 Tashkent = 15:40 UTC catches the evening copy)
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule('parent-day') where exists (select 1 from cron.job where jobname = 'parent-day');
    perform cron.schedule('parent-day', '40 15 * * 1-6', 'select public.parent_day_notices()');
  end if;
end $$;
