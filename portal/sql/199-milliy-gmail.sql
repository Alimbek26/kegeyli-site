-- =====================================================================
-- Kegeyli portal · 199: Milliy dástúr: students sign in with their Gmail, without a code (26 Dec 2026)
-- Run after 198. Safe to run again. REPLACES md_unlink() of 198: re-run 199 after 198.
--
-- md_students.gmail is written by an admin only and is never returned by md_me(). md_enter() connects the signed-in account to the student with that
-- address, only when Supabase has PROVED the address (Google, or the link in the confirmation e-mail). Codes (md_join) stay as the spare way.
-- Disconnecting also removes the address: otherwise the same Gmail would come straight back in.
-- =====================================================================
-- Google ignores dots and "+word" in a Gmail address and capitals: ali.x@gmail.com = alix@gmail.com
create or replace function public.md_mail_key(m text) returns text language sql immutable set search_path = '' as $$
  select case when x.m ~ '@(gmail|googlemail)\.com$' then replace(split_part(split_part(x.m, '@', 1), '+', 1), '.', '') || '@gmail.com' else x.m end from (select nullif(lower(trim(m)), '') m) x
$$;
alter table public.md_students add column if not exists gmail text;
alter table public.md_students drop constraint if exists md_students_gmail_ok;
alter table public.md_students add constraint md_students_gmail_ok check (gmail ~* '^[^\s@]+@[^\s@]+\.[^\s@]+$' and char_length(gmail) <= 120);
create unique index if not exists md_students_gmail_uq on public.md_students (public.md_mail_key(gmail)) where gmail is not null;

create or replace function public.md_enter() returns boolean
language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); r text; m text; sid bigint;
begin
  if uid is null then raise exception 'sign in first' using errcode = '42501'; end if;
  select role into r from public.profiles where id = uid for update;
  if r is null or r not in ('pending', 'student', 'dastur') or exists (select 1 from public.teachers where profile_id = uid) or exists (select 1 from public.md_links where profile_id = uid) then return false; end if;
  select public.md_mail_key(email) into m from auth.users where id = uid and email_confirmed_at is not null;
  if m is null then return false; end if;
  select s.id into sid from public.md_students s where s.gmail is not null and public.md_mail_key(s.gmail) = m and s.status <> 'left' and not exists (select 1 from public.md_links l where l.student_id = s.id) for update of s;
  if sid is null then return false; end if;
  delete from public.md_codes where student_id = sid;
  insert into public.md_links (student_id, profile_id) values (sid, uid);
  update public.profiles set role = 'dastur', requested_role = null where id = uid and role = 'pending';
  insert into public.notifications (user_id, kind, title, body, link)
    select a.profile_id, 'md_join', 'Milliy dástúr · Milliy dastur', 'Bir oqıwshı óz betine kirdi · Bir o‘quvchi o‘z sahifasiga kirdi', 'milliy.html#students' from public.md_alert_people a;
  return true;
end $$;

create or replace function public.md_unlink(p_student bigint) returns void
language plpgsql security definer set search_path = '' as $$
declare who uuid;
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  delete from public.md_links where student_id = p_student returning profile_id into who;
  delete from public.md_codes where student_id = p_student;
  update public.md_students set gmail = null where id = p_student;
  update public.profiles set role = 'pending' where id = who and role = 'dastur';
end $$;
revoke all on function public.md_enter(), public.md_unlink(bigint) from public, anon;
grant execute on function public.md_enter(), public.md_unlink(bigint) to authenticated;
