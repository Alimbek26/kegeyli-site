-- =====================================================================
-- Kegeyli portal · 197: Milliy dástúr, part 4: the counsellor's words in the reports, and alerts (26 Dec 2026)
-- Run after 192, 193, 196 and the notifications table. Safe to run again. Replaces nothing, changes no old table.
--
-- md_report_notes  what the counsellor writes himself in a report; period = 2026-12 (month) | 2026 (year) | 2026/2027 (school year). Admins only.
--                  The numbers of a report are worked out in the page (portal/milliy-report.js) and are not saved.
-- md_alert_people  admins who switched the alerts on for themselves (no grants: only md_alert_me / md_alert_set).
-- md_alert_run()   every day 08:20 Tashkent (pg_cron md-alerts): one notice kind md_day, only when there is something to say.
--                  NUMBERS AND DATES ONLY, never a student's name (the notice goes to Telegram).
--                  A task is told 3, 1 and 0 days before, a university deadline 14, 7, 3, 1, 0, an exam 14, 7, 1, a meeting today and tomorrow;
--                  on Mondays also what is already late.
-- =====================================================================
create table if not exists public.md_report_notes (
  period text primary key check (period ~ '^20\d\d(-(0[1-9]|1[0-2])|/20\d\d)?$'),
  done text check (char_length(done) <= 4000),
  problems text check (char_length(problems) <= 4000),
  plans text check (char_length(plans) <= 4000),
  updated_by uuid default auth.uid() references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now()
);
alter table public.md_report_notes enable row level security;
revoke all on public.md_report_notes from public, anon, authenticated;
grant select, insert, update, delete on public.md_report_notes to authenticated;
drop policy if exists "milliy dastur: admins" on public.md_report_notes;
create policy "milliy dastur: admins" on public.md_report_notes for all to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
drop trigger if exists md_report_notes_touch on public.md_report_notes;
create trigger md_report_notes_touch before update on public.md_report_notes for each row execute function public.touch_updated_at();

create table if not exists public.md_alert_people (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  last_on date,                                  -- the day of the last notice: never two on one day
  created_at timestamptz not null default now()
);
alter table public.md_alert_people enable row level security;
revoke all on public.md_alert_people from public, anon, authenticated;

-- the words of the notice for one day; null = nothing to say
create or replace function public.md_alert_text(d date)
returns text language sql stable security definer set search_path = '' as $$
  with act as (select id, ielts_on, sat_on from public.md_students where status = 'active'),
  mt as (select held_on, count(*) n, min(starts_at) s from public.md_meetings where status = 'planned' and held_on in (d, d + 1) group by held_on),
  tk as (select t.due_on, t.done_on from public.md_tasks t join act on act.id = t.student_id where t.done_on is null and t.due_on is not null),
  ap as (select a.deadline from public.md_apps a join act on act.id = a.student_id where a.stage in ('considering', 'preparing') and a.deadline is not null),
  ex as (select x.e from act cross join lateral (values (act.ielts_on), (act.sat_on)) x(e) where x.e is not null),
  li as (
    select 1 o, '📅 Búgin ushırasıw · Bugun uchrashuv: ' || n || coalesce(' (' || to_char(s, 'HH24:MI') || ')', '') l from mt where held_on = d
    union all select 2, '📅 Erteń ushırasıw · Ertaga uchrashuv: ' || n || coalesce(' (' || to_char(s, 'HH24:MI') || ')', '') from mt where held_on = d + 1
    union all select 3, '✅ Tapsırma múddeti · Vazifa muddati: ' || count(*) || ' (' || to_char(min(due_on), 'DD.MM') || ')' from tk where due_on - d in (0, 1, 3) having count(*) > 0
    union all select 4, '🎓 Universitet múddeti · Universitet muddati: ' || count(*) || ' (' || to_char(min(deadline), 'DD.MM') || ')' from ap where deadline - d in (0, 1, 3, 7, 14) having count(*) > 0
    union all select 5, '📝 IELTS/SAT: ' || count(*) || ' (' || to_char(min(e), 'DD.MM') || ')' from ex where e - d in (1, 7, 14) having count(*) > 0
    union all select 6, '⏰ Múddeti ótken tapsırma · Muddati o‘tgan vazifa: ' || count(*) from tk where due_on < d and extract(isodow from d) = 1 having count(*) > 0
    union all select 7, '⏰ Múddeti ótken universitet · Muddati o‘tgan universitet: ' || count(*) from ap where deadline < d and extract(isodow from d) = 1 having count(*) > 0
    union all select 8, '⭐ Reytingte qaytarılǵan · Reytingda rad etilgan: ' || count(*) from public.md_rating r join act on act.id = r.student_id where r.state = 'rejected' and extract(isodow from d) = 1 having count(*) > 0
    union all select 9, '👥 30 kún ushırasıwsız oqıwshı · 30 kun uchrashuvsiz o‘quvchi: ' || count(*) from act where extract(isodow from d) = 1
      and not exists (select 1 from public.md_attend a join public.md_meetings m on m.id = a.meeting_id where a.student_id = act.id and a.mark in ('came', 'late') and m.status = 'held' and m.held_on between d - 30 and d) having count(*) > 0
  )
  select string_agg(l, E'\n' order by o) from li
$$;
revoke all on function public.md_alert_text(date) from public, anon, authenticated;

create or replace function public.md_alert_run()
returns int language plpgsql security definer set search_path = '' as $$
declare d date := (now() at time zone 'Asia/Tashkent')::date; v text := public.md_alert_text(d); n int := 0;
begin
  if v is null then return 0; end if;
  with u as (
    update public.md_alert_people p set last_on = d
     where p.last_on is distinct from d and exists (select 1 from public.profiles f where f.id = p.profile_id and f.role = 'admin') returning p.profile_id)
  insert into public.notifications (user_id, kind, title, body, link)
  select u.profile_id, 'md_day', 'Milliy dástúr · Milliy dastur: ' || to_char(d, 'DD.MM.YYYY'), v, 'milliy.html#home' from u;
  get diagnostics n = row_count; return n;
end $$;
revoke all on function public.md_alert_run() from public, anon, authenticated;

-- the switch of the signed-in admin: {on, tg: Telegram connected, today: text or null}
create or replace function public.md_alert_me()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  return jsonb_build_object('on', exists (select 1 from public.md_alert_people where profile_id = auth.uid()),
    'tg', exists (select 1 from public.telegram_links where profile_id = auth.uid()), 'today', public.md_alert_text((now() at time zone 'Asia/Tashkent')::date));
end $$;
create or replace function public.md_alert_set(p_on boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  if p_on is true then insert into public.md_alert_people (profile_id) values (auth.uid()) on conflict do nothing;
  else delete from public.md_alert_people where profile_id = auth.uid(); end if;
  return public.md_alert_me();
end $$;
revoke all on function public.md_alert_me(), public.md_alert_set(boolean) from public, anon;
grant execute on function public.md_alert_me(), public.md_alert_set(boolean) to authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'md-alerts';
    perform cron.schedule('md-alerts', '20 3 * * *', 'select public.md_alert_run()');   -- 03:20 UTC = 08:20 Tashkent
  end if;
end $$;
