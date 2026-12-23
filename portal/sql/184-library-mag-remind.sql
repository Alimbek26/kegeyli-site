-- 184: reminders for late magazines (Jıldırım). Safe to run twice. Needs 183 and the notifications table. Replaces nothing.
-- Every day 09:15 Tashkent (pg_cron library-mag-late):
--   the reader: once on the day before the return date, then every 3 days while the copy is late (only people with a portal account);
--   the librarians (the admins while no librarian is named): one list of late copies, Mon-Sat, only when there are any. Copy numbers only, no names (Telegram).
-- reminded_on is compared with due_on, so a new loan or a longer date starts again without touching lib_mag_give / lib_mag_extend.
alter table public.library_mag_copies add column if not exists soon_for date;       -- the return date the "tomorrow" notice was sent for
alter table public.library_mag_copies add column if not exists reminded_on date;    -- last "late" notice

create or replace function public.lib_mag_remind()
returns int language plpgsql security definer set search_path = '' as $$
declare d date := public.lib_today(); n int := 0; k int; v_list text; v_n int;
begin
  with u as (
    update public.library_mag_copies c set soon_for = c.due_on
     where c.status = 'loan' and c.due_on = d + 1 and c.soon_for is distinct from c.due_on
       and coalesce(c.profile_id, (select s.profile_id from public.students s where s.id = c.student_id)) is not null
    returning c.*)
  insert into public.notifications (user_id, kind, title, body, link)
  select coalesce(u.profile_id, (select s.profile_id from public.students s where s.id = u.student_id)), 'library_mag_soon',
         'Jıldırım №' || u.issue_no || ' · J' || u.issue_no || '-' || lpad(u.copy_no::text, greatest(2, length(u.copy_no::text)), '0'),
         'Jurnaldı erteń qaytarıń · Jurnalni ertaga qaytaring: ' || to_char(u.due_on, 'DD.MM.YYYY'), 'library.html#jildirim' from u;
  get diagnostics k = row_count; n := n + k;

  with u as (
    update public.library_mag_copies c set reminded_on = d
     where c.status = 'loan' and c.due_on < d and (c.reminded_on is null or c.reminded_on <= c.due_on or c.reminded_on <= d - 3)
       and coalesce(c.profile_id, (select s.profile_id from public.students s where s.id = c.student_id)) is not null
    returning c.*)
  insert into public.notifications (user_id, kind, title, body, link)
  select coalesce(u.profile_id, (select s.profile_id from public.students s where s.id = u.student_id)), 'library_mag_late',
         'Jıldırım №' || u.issue_no || ' · J' || u.issue_no || '-' || lpad(u.copy_no::text, greatest(2, length(u.copy_no::text)), '0'),
         'Qaytarıw múddeti ótti · Qaytarish muddati o‘tdi: ' || to_char(u.due_on, 'DD.MM.YYYY'), 'library.html#jildirim' from u;
  get diagnostics k = row_count; n := n + k;

  select count(*), string_agg(x.code, ', ' order by x.due_on, x.code) filter (where x.r <= 15) into v_n, v_list
    from (select c.due_on, 'J' || c.issue_no || '-' || lpad(c.copy_no::text, greatest(2, length(c.copy_no::text)), '0') as code,
                 row_number() over (order by c.due_on, c.issue_no, c.copy_no) as r
            from public.library_mag_copies c where c.status = 'loan' and c.due_on < d) x;
  if v_n > 0 and extract(isodow from d) < 7
     and not exists (select 1 from public.notifications where kind = 'library_mag_list' and (created_at at time zone 'Asia/Tashkent')::date = d) then
    insert into public.notifications (user_id, kind, title, body, link)
    select x.id, 'library_mag_list', 'Jıldırım: keshikken nusqalar · kechikkan nusxalar: ' || v_n, v_list || case when v_n > 15 then ' …' else '' end, 'library.html#jildirim'
      from (select profile_id as id from public.library_staff
            union select id from public.profiles where role = 'admin' and not exists (select 1 from public.library_staff)) x;
    get diagnostics k = row_count; n := n + k;
  end if;
  return n;
end $$;
revoke all on function public.lib_mag_remind() from public, anon, authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'library-mag-late';
    perform cron.schedule('library-mag-late', '15 4 * * *', 'select public.lib_mag_remind()');   -- 04:15 UTC = 09:15 Tashkent
  end if;
end $$;
