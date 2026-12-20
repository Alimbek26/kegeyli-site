-- 155: Control panel, Security tab: "Remind them" button for admins without a second step (20 Dec 2026).
-- Admins with neither a code app (auth.mfa_factors, verified) nor Telegram (telegram_links) get one portal notice,
-- kind reg_cp_mfa_remind (group "admin" in notify_group, like the other reg_cp_* kinds), with a link to their profile page.
-- At most one reminder per admin in 20 hours; the person pressing the button is never reminded.
-- Replaces cp_team_list() of 154 (adds "reminded"): re-run 155 after 153 or 154. Safe to run twice.

create table if not exists public.cp_mfa_reminders (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  at timestamptz not null default now(),
  by_id uuid,
  n int not null default 1
);
alter table public.cp_mfa_reminders enable row level security;
revoke all on public.cp_mfa_reminders from public, anon, authenticated;

create or replace function public.cp_team_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare res jsonb; has_mfa boolean := to_regclass('auth.mfa_factors') is not null;
begin
  perform public.cp_need('team');
  execute format($q$
    select coalesce(jsonb_agg(jsonb_build_object(
      'id', p.id, 'name', p.full_name, 'email', u.email, 'last_in', u.last_sign_in_at, 'me', p.id = (select auth.uid()),
      'tools', t.tools, 'mfa', %s, 'tg', exists (select 1 from public.telegram_links l where l.profile_id = p.id),
      'reminded', r.at)
      order by p.id <> (select auth.uid()), p.full_name), '[]'::jsonb)
      from public.profiles p left join auth.users u on u.id = p.id left join public.cp_team t on t.profile_id = p.id
      left join public.cp_mfa_reminders r on r.profile_id = p.id
     where p.role = 'admin'$q$,
    case when has_mfa then 'exists (select 1 from auth.mfa_factors f where f.user_id = p.id and f.status::text = ''verified'')' else 'false' end)
    into res;
  return res;
end $$;
revoke all on function public.cp_team_list() from public, anon;
grant execute on function public.cp_team_list() to authenticated;

-- returns {sent, waiting}: sent = reminded now, waiting = without a second step but reminded less than 20 hours ago
create or replace function public.cp_mfa_remind()
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); has_mfa boolean := to_regclass('auth.mfa_factors') is not null;
  who text; ids uuid[]; sent int := 0; waiting int := 0;
begin
  perform public.cp_need('team');
  select full_name into who from public.profiles where id = uid;
  execute format($q$
    select coalesce(array_agg(p.id), '{}') from public.profiles p
     where p.role = 'admin' and p.id <> $1
       and not exists (select 1 from public.telegram_links l where l.profile_id = p.id) %s$q$,
    case when has_mfa then 'and not exists (select 1 from auth.mfa_factors f where f.user_id = p.id and f.status::text = ''verified'')' else '' end)
    into ids using uid;
  select count(*) into waiting from public.cp_mfa_reminders r
   where r.profile_id = any(ids) and r.at > now() - interval '20 hours';
  with todo as (
    select x as id from unnest(ids) x
     where not exists (select 1 from public.cp_mfa_reminders r where r.profile_id = x and r.at > now() - interval '20 hours')
  ), ins as (
    insert into public.notifications (user_id, kind, title, body, link)
    select id, 'reg_cp_mfa_remind',
      'Eki basqıshlı kiriwdi qosıń · Ikki bosqichli kirishni yoqing',
      coalesce(nullif(who, ''), 'Administrator') || ': ' ||
      'Portalǵa kiriwde parol menen birge 6 sanlı kod soraladı. Profil → Xabarlamalar bóliminde Telegramdı jalǵań yamasa kod qosımshasın ornatıń. · ' ||
      'Portalga kirishda paroldan keyin 6 xonali kod so‘raladi. Profil → Bildirishnomalar bo‘limida Telegramni ulang yoki kod ilovasini sozlang.',
      'profile.html#notify'
      from todo
    returning user_id
  ), mark as (
    insert into public.cp_mfa_reminders (profile_id, at, by_id, n)
    select user_id, now(), uid, 1 from ins
    on conflict (profile_id) do update set at = now(), by_id = excluded.by_id, n = public.cp_mfa_reminders.n + 1
    returning 1
  )
  select count(*) into sent from mark;
  return jsonb_build_object('sent', sent, 'waiting', waiting);
end $$;
revoke all on function public.cp_mfa_remind() from public, anon;
grant execute on function public.cp_mfa_remind() to authenticated;
