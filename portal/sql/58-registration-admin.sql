-- =====================================================================
-- Kegeyli portal · 58: registration — admin view of account status, notices for new teachers and
-- for students whose name could not be joined, and the list for cleaning up old unconfirmed sign-ups.
-- (9 Dec 2026). Needs 13, 14, 20 (notifications), 56, 57. Safe to run again. Functions + triggers only.
--
--  · admin_accounts(): admin only — e-mail, confirmed or not, sign-in method, last login of every account.
--  · reg_after_join(profile): after an e-mail is confirmed (57 reg_on_confirm) or a Google sign-up is finished
--    (reg_complete), tells the admins (portal bell + Telegram):
--      reg_teacher   a teacher waits for approval
--      reg_conflict  a student's name is already joined to another account in that class ("my name is taken")
--      reg_unlinked  a student could not be joined to any school record
--  · admin_stale_unconfirmed(days): server key only (admin-users function, action "cleanup"): accounts that never
--    confirmed their e-mail for that many days and hold nothing. The admin presses the button; nothing runs alone.
-- =====================================================================

create or replace function public.admin_accounts()
returns table (id uuid, email text, confirmed boolean, created_at timestamptz, last_sign_in_at timestamptz, provider text)
language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.require_admin();
  return query
    select u.id, u.email::text, u.email_confirmed_at is not null, u.created_at, u.last_sign_in_at,
           coalesce(u.raw_app_meta_data->>'provider', 'email')
      from auth.users u;
end $$;
revoke all on function public.admin_accounts() from public, anon;
grant execute on function public.admin_accounts() to authenticated;

create or replace function public.reg_notify_admins(p_kind text, p_title text, p_body text, p_link text)
returns void language sql security definer set search_path = '' as $$
  insert into public.notifications (user_id, kind, title, body, link)
  select p.id, p_kind, p_title, p_body, p_link from public.profiles p where p.role = 'admin'
$$;
revoke all on function public.reg_notify_admins(text, text, text, text) from public, anon, authenticated;

create or replace function public.reg_after_join(p_profile uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare p public.profiles; taken boolean;
begin
  select * into p from public.profiles where id = p_profile;
  if not found then return; end if;
  if p.role = 'pending' and p.requested_role = 'teacher' then
    perform public.reg_notify_admins('reg_teacher', coalesce(p.full_name, '—'),
      'Tastıyıqlawdı kútip tur · Tasdiqlashni kutmoqda', 'admin.html#students');
  elsif p.role = 'student' and not exists (select 1 from public.students where profile_id = p.id) then
    select exists (select 1 from public.students s join public.classes c on c.id = s.current_class_id
                    where c.name = p.class_name and s.status = 'studying' and s.profile_id is not null
                      and public.name_words_fit(p.full_name, s.full_name)) into taken;
    perform public.reg_notify_admins(case when taken then 'reg_conflict' else 'reg_unlinked' end,
      coalesce(p.full_name, '—') || coalesce(' · ' || p.class_name, ''),
      case when taken then 'Bul at basqa akkauntqa baylanǵan · Bu ism boshqa hisobga bog‘langan'
           else 'Mektep bazasındaǵı jazıwǵa baylanbadı · Maktab bazasidagi yozuvga bog‘lanmadi' end,
      'students.html#link');
  end if;
exception when others then
  return;                                        -- a notice must never stop a registration
end $$;
revoke all on function public.reg_after_join(uuid) from public, anon, authenticated;

-- 57's trigger, now also telling the admins
create or replace function public.reg_on_confirm()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  sid uuid := case when m->>'student_id' ~ '^[0-9a-f-]{36}$' then (m->>'student_id')::uuid end;
  p public.profiles;
begin
  if old.email_confirmed_at is not null or new.email_confirmed_at is null then return new; end if;
  select * into p from public.profiles where id = new.id;
  if not found then return new; end if;
  if p.role = 'student' then
    if sid is not null and p.class_name is not null and public.reg_pick_ok(sid, p.class_name) is not null then
      perform public.reg_link_pick(new.id, sid);
    end if;
    perform public.auto_link_student(new.id);    -- typed name, or the picked record was taken meanwhile: match by name
  end if;
  perform public.reg_after_join(new.id);
  return new;
exception when others then
  return new;                                    -- never block an e-mail confirmation; the admin can still link by hand
end $$;

-- 56's reg_complete (Google sign-ups), now also telling the admins
create or replace function public.reg_complete(p_role text, p_class text, p_student uuid, p_name text, p_phone text default null)
returns text language plpgsql security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid());
  p public.profiles;
  cls text := nullif(trim(p_class), '');
  rec text;
  nm text := nullif(trim(p_name), '');
begin
  if me is null then raise exception 'Not signed in'; end if;
  select * into p from public.profiles where id = me;
  if not found or p.role <> 'pending' or p.requested_role is not null then
    raise exception 'Registration is already finished';
  end if;
  if p_role not in ('student', 'teacher') then raise exception 'Choose student or teacher'; end if;
  if p_role = 'student' and cls is null then raise exception 'Choose your class'; end if;
  if p_role = 'student' and p_student is not null then rec := public.reg_pick_ok(p_student, cls); end if;
  nm := coalesce(rec, nm, p.full_name);
  if char_length(coalesce(nm, '')) < 3 then raise exception 'Write your full name'; end if;
  update public.profiles
     set full_name = left(nm, 100),
         class_name = case when p_role = 'student' then cls end,
         requested_role = p_role,
         phone = coalesce(nullif(trim(p_phone), ''), phone),
         role = case when p_role = 'student' then 'student' else 'pending' end
   where id = me;
  if rec is not null then perform public.reg_link_pick(me, p_student); end if;
  perform public.reg_after_join(me);
  return case when p_role = 'student' then 'student' else 'pending' end;
end $$;
revoke all on function public.reg_complete(text, text, uuid, text, text) from public, anon;
grant execute on function public.reg_complete(text, text, uuid, text, text) to authenticated;

-- Old sign-ups that never confirmed: listed for the admin-users function (server key only)
create or replace function public.admin_stale_unconfirmed(p_days int default 14)
returns setof uuid language sql stable security definer set search_path = '' as $$
  select u.id from auth.users u
   where u.email_confirmed_at is null
     and u.created_at < now() - make_interval(days => greatest(p_days, 7))
     and not exists (select 1 from public.students s where s.profile_id = u.id)
     and not exists (select 1 from public.profiles p where p.id = u.id and p.role in ('admin', 'teacher'))
$$;
revoke all on function public.admin_stale_unconfirmed(int) from public, anon, authenticated;
grant execute on function public.admin_stale_unconfirmed(int) to service_role;
