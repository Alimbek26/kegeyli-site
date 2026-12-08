-- 55: psychologist, part 3: watch list, group sessions, parents' requests from the website. Safe to run twice.
-- Needs 43, 49 and 52. Term comparison of surveys needs nothing here (it is worked out in the page).
-- Who does what:
--   watch list (psy_watch): the psychologist marks a pupil to keep an eye on (level, reason, "check again on" date);
--     admins read it (sql/49 decision); nobody else sees it. A daily notice tells the psychologist how many checks are due.
--   group sessions (psy_groups + psy_group_members): the psychologist plans sessions (title, grades, time, seats),
--     tells the pupils of those grades, adds pupils, marks attendance, cancels. Pupils see open sessions for their
--     grade with free seats and join / leave themselves. Who else joined is never shown to pupils.
--   parents (psy_parent_request): anyone on the website (no account) asks for a talk about their child. It lands in the
--     psychologist's referral inbox (source = 'parent'); the psychologist links the child to the school record.
--     Limits: 3 a day per device and per phone number, 40 an hour for the whole school.

-- ===== 1. WATCH LIST =====
create table if not exists public.psy_watch (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  student_name text,
  student_class text,
  level text not null default 'watch' check (level in ('watch', 'support', 'priority')),
  reason text check (char_length(reason) <= 600),
  check_on date,                                    -- "check again on"
  last_check date,
  active boolean not null default true,
  close_note text check (char_length(close_note) <= 300),
  created_by uuid references public.profiles(id) on delete set null,
  updated_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  closed_at timestamptz
);
create unique index if not exists psy_watch_one_active on public.psy_watch (student_id) where active;
create index if not exists psy_watch_due on public.psy_watch (check_on) where active;

alter table public.psy_watch enable row level security;
revoke all on public.psy_watch from anon, authenticated;
grant select on public.psy_watch to authenticated;
drop policy if exists "psy watch: psychologist and admins" on public.psy_watch;
create policy "psy watch: psychologist and admins" on public.psy_watch for select to authenticated using (public.psy_can_see());

-- add a pupil, or change the level / reason / date of the pupil already on the list
create or replace function public.psy_watch_set(p_student uuid, p_level text default 'watch', p_reason text default null, p_check_on date default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare nm text; cl text; wid bigint;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if coalesce(p_level, '') not in ('watch', 'support', 'priority') then raise exception 'unknown level'; end if;
  if p_check_on is not null and p_check_on < public.psy_today() then raise exception 'the date is in the past'; end if;
  select s.full_name, c.name into nm, cl from public.students s left join public.classes c on c.id = s.current_class_id where s.id = p_student;
  if nm is null then raise exception 'pupil not found'; end if;
  select id into wid from public.psy_watch where student_id = p_student and active for update;
  if wid is null then
    insert into public.psy_watch (student_id, student_name, student_class, level, reason, check_on, created_by, updated_by)
    values (p_student, nm, cl, p_level, nullif(trim(coalesce(p_reason, '')), ''), p_check_on, (select auth.uid()), (select auth.uid()))
    returning id into wid;
  else
    update public.psy_watch set level = p_level, reason = nullif(trim(coalesce(p_reason, '')), ''), check_on = p_check_on,
      student_name = nm, student_class = cl, updated_by = (select auth.uid()), updated_at = now() where id = wid;
  end if;
  return wid;
end $$;

-- "I have checked on this pupil": today's date is saved, the next check date is set (or none)
create or replace function public.psy_watch_checked(p_id bigint, p_next date default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if p_next is not null and p_next < public.psy_today() then raise exception 'the date is in the past'; end if;
  update public.psy_watch set last_check = public.psy_today(), check_on = p_next, updated_by = (select auth.uid()), updated_at = now()
   where id = p_id and active;
  if not found then raise exception 'not found'; end if;
end $$;

create or replace function public.psy_watch_close(p_id bigint, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  update public.psy_watch set active = false, closed_at = now(), close_note = nullif(trim(coalesce(p_note, '')), ''),
    updated_by = (select auth.uid()), updated_at = now() where id = p_id and active;
  if not found then raise exception 'not found'; end if;
end $$;

-- daily notice (08:20 Tashkent): "N pupils to check today", without names
create or replace function public.psy_watch_remind()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  select count(*) into n from public.psy_watch where active and check_on is not null and check_on <= public.psy_today();
  if n > 0 then perform public.psy_tell_staff('psy_watch_due', n::text, null, 'psych.html#watch'); end if;
  return n;
end $$;
revoke all on function public.psy_watch_remind() from public, anon, authenticated;

-- ===== 2. GROUP SESSIONS =====
create table if not exists public.psy_groups (
  id bigint generated always as identity primary key,
  title text not null check (char_length(trim(title)) between 3 and 120),
  about text check (char_length(about) <= 800),
  grades int[] not null default '{}',               -- empty = every grade
  starts_at timestamptz not null,
  minutes int not null default 45 check (minutes between 15 and 240),
  place text check (char_length(place) <= 80),
  seats int not null default 15 check (seats between 1 and 200),
  status text not null default 'open' check (status in ('open', 'cancelled')),
  cancel_note text check (char_length(cancel_note) <= 300),
  announced_at timestamptz,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists psy_groups_time on public.psy_groups (starts_at);
create table if not exists public.psy_group_members (
  group_id bigint not null references public.psy_groups(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  profile_id uuid references public.profiles(id) on delete set null,
  student_name text,
  student_class text,
  added_by_psy boolean not null default false,
  attended boolean,                                  -- null = not marked yet
  joined_at timestamptz not null default now(),
  primary key (group_id, student_id)
);
create index if not exists psy_group_members_profile on public.psy_group_members (profile_id);

alter table public.psy_groups enable row level security;
alter table public.psy_group_members enable row level security;
revoke all on public.psy_groups, public.psy_group_members from anon, authenticated;
grant select, insert, update, delete on public.psy_groups to authenticated;
grant select on public.psy_group_members to authenticated;
drop policy if exists "psy groups: read" on public.psy_groups;
create policy "psy groups: read" on public.psy_groups for select to authenticated using (public.psy_can_see());
drop policy if exists "psy groups: psychologist adds" on public.psy_groups;
create policy "psy groups: psychologist adds" on public.psy_groups for insert to authenticated with check (public.psy_is_psy());
drop policy if exists "psy groups: psychologist edits" on public.psy_groups;
create policy "psy groups: psychologist edits" on public.psy_groups for update to authenticated using (public.psy_is_psy()) with check (public.psy_is_psy());
drop policy if exists "psy groups: psychologist deletes" on public.psy_groups;
create policy "psy groups: psychologist deletes" on public.psy_groups for delete to authenticated
  using (public.psy_is_psy() and not exists (select 1 from public.psy_group_members m where m.group_id = psy_groups.id));
drop policy if exists "psy group members: psychologist and admins" on public.psy_group_members;
create policy "psy group members: psychologist and admins" on public.psy_group_members for select to authenticated using (public.psy_can_see());

create or replace function public.psy_groups_touch()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' then new.created_by := (select auth.uid()); new.created_at := now(); new.announced_at := null;
    if new.starts_at < now() then raise exception 'the time is in the past'; end if;
  else new.created_by := old.created_by; new.created_at := old.created_at; new.announced_at := coalesce(new.announced_at, old.announced_at);
    if new.seats < (select count(*) from public.psy_group_members where group_id = old.id) then raise exception 'fewer seats than pupils already in the group'; end if;
  end if;
  new.title := trim(new.title); new.updated_at := now();
  return new;
end $$;
drop trigger if exists psy_groups_touch on public.psy_groups;
create trigger psy_groups_touch before insert or update on public.psy_groups for each row execute function public.psy_groups_touch();

-- pupils: sessions for their grade (or ones they joined), with free seats; never who else joined
create or replace function public.psy_groups_open()
returns table (id bigint, title text, about text, starts_at timestamptz, minutes int, place text, seats int, taken int, joined boolean)
language sql stable security definer set search_path = '' as $$
  select g.id, g.title, g.about, g.starts_at, g.minutes, g.place, g.seats,
         (select count(*)::int from public.psy_group_members m where m.group_id = g.id),
         exists (select 1 from public.psy_group_members m where m.group_id = g.id and m.student_id = me.student_id)
    from public.psy_groups g, public.psy_me() me
   where g.status = 'open' and g.starts_at > now() - interval '3 hours'
     and (cardinality(g.grades) = 0 or me.grade = any (g.grades)
          or exists (select 1 from public.psy_group_members m where m.group_id = g.id and m.student_id = me.student_id))
   order by g.starts_at;
$$;

create or replace function public.psy_group_join(p_group bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.psy_groups; me record;
begin
  select * into me from public.psy_me();
  if me.student_id is null then raise exception 'only students can join'; end if;
  select * into g from public.psy_groups where id = p_group for update;   -- one seat cannot go to two pupils at once
  if not found or g.status <> 'open' or g.starts_at <= now() then raise exception 'this session is not open'; end if;
  if not (cardinality(g.grades) = 0 or me.grade = any (g.grades)) then raise exception 'this session is for other grades'; end if;
  if exists (select 1 from public.psy_group_members where group_id = p_group and student_id = me.student_id) then return; end if;
  if (select count(*) from public.psy_group_members where group_id = p_group) >= g.seats then raise exception 'no free seats'; end if;
  insert into public.psy_group_members (group_id, student_id, profile_id, student_name, student_class)
  values (p_group, me.student_id, (select auth.uid()), me.full_name, me.class_name);
end $$;

create or replace function public.psy_group_leave(p_group bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare me record;
begin
  select * into me from public.psy_me();
  if me.student_id is null then raise exception 'only students can do this'; end if;
  if (select starts_at from public.psy_groups where id = p_group) <= now() then raise exception 'the session has started'; end if;
  delete from public.psy_group_members where group_id = p_group and student_id = me.student_id;
end $$;

-- the psychologist adds / removes a pupil, marks attendance
create or replace function public.psy_group_add(p_group bigint, p_student uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.psy_groups; st record;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  select * into g from public.psy_groups where id = p_group for update;
  if not found or g.status <> 'open' then raise exception 'this session is not open'; end if;
  select s.id, s.full_name, s.profile_id, c.name as cls into st
    from public.students s left join public.classes c on c.id = s.current_class_id where s.id = p_student and s.status = 'studying';
  if st.id is null then raise exception 'pupil not found'; end if;
  if exists (select 1 from public.psy_group_members where group_id = p_group and student_id = p_student) then return; end if;
  if (select count(*) from public.psy_group_members where group_id = p_group) >= g.seats then raise exception 'no free seats'; end if;
  insert into public.psy_group_members (group_id, student_id, profile_id, student_name, student_class, added_by_psy)
  values (p_group, st.id, st.profile_id, st.full_name, st.cls, true);
  if st.profile_id is not null then
    insert into public.notifications (user_id, kind, title, body, link)
    values (st.profile_id, 'psy_group_added', g.title, to_char(g.starts_at at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI'), 'psych.html#book');
  end if;
end $$;

create or replace function public.psy_group_remove(p_group bigint, p_student uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  delete from public.psy_group_members where group_id = p_group and student_id = p_student;
end $$;

create or replace function public.psy_group_mark(p_group bigint, p_student uuid, p_attended boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if (select starts_at from public.psy_groups where id = p_group) > now() + interval '30 minutes' then raise exception 'mark attendance when the session starts'; end if;
  update public.psy_group_members set attended = p_attended where group_id = p_group and student_id = p_student;
  if not found then raise exception 'not found'; end if;
end $$;

-- tell the pupils of the session's grades (once) / cancel and tell the members
create or replace function public.psy_group_announce(p_group bigint)
returns int language plpgsql security definer set search_path = '' as $$
declare g public.psy_groups; n int;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  select * into g from public.psy_groups where id = p_group for update;
  if not found or g.status <> 'open' or g.starts_at <= now() then raise exception 'this session is not open'; end if;
  if g.announced_at is not null then raise exception 'the pupils were already told'; end if;
  insert into public.notifications (user_id, kind, title, body, link)
  select s.profile_id, 'psy_group', g.title, to_char(g.starts_at at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI'), 'psych.html#book'
    from public.students s join public.classes c on c.id = s.current_class_id
   where s.status = 'studying' and s.profile_id is not null and (cardinality(g.grades) = 0 or c.grade = any (g.grades));
  get diagnostics n = row_count;
  update public.psy_groups set announced_at = now() where id = p_group;
  return n;
end $$;

create or replace function public.psy_group_cancel(p_group bigint, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.psy_groups;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  select * into g from public.psy_groups where id = p_group for update;
  if not found or g.status <> 'open' then raise exception 'this session is not open'; end if;
  update public.psy_groups set status = 'cancelled', cancel_note = nullif(trim(coalesce(p_note, '')), '') where id = p_group;
  insert into public.notifications (user_id, kind, title, body, link)
  select m.profile_id, 'psy_group_cancelled', g.title, nullif(trim(coalesce(p_note, '')), ''), 'psych.html#book'
    from public.psy_group_members m where m.group_id = p_group and m.profile_id is not null;
end $$;

-- ===== 3. PARENTS' REQUESTS (website, no account) =====
alter table public.psy_referrals alter column student_id drop not null;
alter table public.psy_referrals add column if not exists source text not null default 'teacher';
alter table public.psy_referrals add column if not exists parent_name text;
alter table public.psy_referrals add column if not exists parent_relation text;
alter table public.psy_referrals add column if not exists parent_phone text;
alter table public.psy_referrals add column if not exists contact_pref text;
alter table public.psy_referrals add column if not exists token_hash text;
do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'psy_referrals_source_ok') then
    alter table public.psy_referrals add constraint psy_referrals_source_ok check (
      source in ('teacher', 'parent') and (source = 'parent' or student_id is not null)
      and (contact_pref is null or contact_pref in ('call', 'telegram', 'meet'))
      and (parent_relation is null or parent_relation in ('mother', 'father', 'guardian', 'other'))
      and char_length(coalesce(parent_name, '')) <= 80 and char_length(coalesce(parent_phone, '')) <= 20);
  end if;
end $$;
create index if not exists psy_referrals_token on public.psy_referrals (token_hash, created_at) where token_hash is not null;

create or replace function public.psy_parent_request(p_child text, p_class text, p_parent text, p_relation text, p_phone text,
  p_concerns text[], p_urgency text, p_note text, p_contact text, p_token text, p_consent boolean)
returns bigint language plpgsql security definer set search_path = '' as $$
declare h text := md5('psy-parent:' || coalesce(p_token, '')); ph text := regexp_replace(coalesce(p_phone, ''), '[^0-9+]', '', 'g');
  urg text := coalesce(p_urgency, 'normal'); new_id bigint;
begin
  if not coalesce(p_consent, false) then raise exception 'please agree that the school may contact you'; end if;
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if char_length(trim(coalesce(p_child, ''))) not between 3 and 80 then raise exception 'write the child''s name (3–80 letters)'; end if;
  if char_length(trim(coalesce(p_parent, ''))) not between 2 and 80 then raise exception 'write your name (2–80 letters)'; end if;
  if char_length(trim(coalesce(p_class, ''))) > 10 then raise exception 'class is too long'; end if;
  if char_length(regexp_replace(ph, '\D', '', 'g')) not between 9 and 15 then raise exception 'write a phone number'; end if;
  if coalesce(p_relation, 'other') not in ('mother', 'father', 'guardian', 'other') then raise exception 'unknown relation'; end if;
  if coalesce(p_contact, 'call') not in ('call', 'telegram', 'meet') then raise exception 'unknown contact way'; end if;
  if urg not in ('normal', 'soon', 'urgent') then raise exception 'unknown urgency'; end if;
  if char_length(coalesce(p_note, '')) > 2000 then raise exception 'the message is too long'; end if;
  if (select count(*) from public.psy_referrals where token_hash = h and created_at > now() - interval '1 day') >= 3
     or (select count(*) from public.psy_referrals where source = 'parent' and parent_phone = ph and created_at > now() - interval '1 day') >= 3 then
    raise exception 'too many requests, please call the school';
  end if;
  if (select count(*) from public.psy_referrals where source = 'parent' and created_at > now() - interval '1 hour') >= 40 then
    raise exception 'too many requests right now, please call the school';
  end if;
  insert into public.psy_referrals (source, student_id, student_name, student_class, referred_by, concerns, urgency, note, student_knows,
    parent_name, parent_relation, parent_phone, contact_pref, token_hash)
  values ('parent', null, trim(p_child), nullif(upper(trim(coalesce(p_class, ''))), ''), null,
    coalesce((select array_agg(distinct x) from unnest(p_concerns) x where x = any (array['mood', 'behaviour', 'conflict', 'bullying', 'grades', 'absence', 'family', 'health', 'other'])), array['other']),
    urg, nullif(trim(coalesce(p_note, '')), ''), false, trim(p_parent), coalesce(p_relation, 'other'), ph, coalesce(p_contact, 'call'), h)
  returning id into new_id;
  perform public.psy_tell_staff('psy_referral', case urg when 'urgent' then '🔴 ' else '' end || '👪 Ata-ana · Ota-ona', null, 'psych.html#refs');
  return new_id;
end $$;
revoke all on function public.psy_parent_request(text, text, text, text, text, text[], text, text, text, text, boolean) from public;
grant execute on function public.psy_parent_request(text, text, text, text, text, text[], text, text, text, text, boolean) to anon, authenticated;

-- the psychologist links a parent's request to the pupil's school record
create or replace function public.psy_ref_link(p_id bigint, p_student uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare nm text; cl text;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  select s.full_name, c.name into nm, cl from public.students s left join public.classes c on c.id = s.current_class_id where s.id = p_student;
  if nm is null then raise exception 'pupil not found'; end if;
  update public.psy_referrals set student_id = p_student, student_name = nm, student_class = cl, updated_at = now(),
    seen_at = coalesce(seen_at, now()), status = case when status = 'new' then 'seen' else status end, handled_by = (select auth.uid())
   where id = p_id and source = 'parent';
  if not found then raise exception 'not found'; end if;
end $$;

-- the psychologist also needs the pupil search (it was for teachers): is_staff covers teachers and admins already
revoke all on function public.psy_watch_set(uuid, text, text, date), public.psy_watch_checked(bigint, date), public.psy_watch_close(bigint, text),
  public.psy_groups_open(), public.psy_group_join(bigint), public.psy_group_leave(bigint), public.psy_group_add(bigint, uuid),
  public.psy_group_remove(bigint, uuid), public.psy_group_mark(bigint, uuid, boolean), public.psy_group_announce(bigint),
  public.psy_group_cancel(bigint, text), public.psy_ref_link(bigint, uuid) from public, anon;
grant execute on function public.psy_watch_set(uuid, text, text, date), public.psy_watch_checked(bigint, date), public.psy_watch_close(bigint, text),
  public.psy_groups_open(), public.psy_group_join(bigint), public.psy_group_leave(bigint), public.psy_group_add(bigint, uuid),
  public.psy_group_remove(bigint, uuid), public.psy_group_mark(bigint, uuid, boolean), public.psy_group_announce(bigint),
  public.psy_group_cancel(bigint, text), public.psy_ref_link(bigint, uuid) to authenticated;

-- ===== 4. TOTALS: + watch list, groups, parents =====
create or replace function public.psy_stats(p_from date default null, p_to date default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare d date := public.psy_today();
  f date := coalesce(p_from, make_date(extract(year from d)::int - case when extract(month from d) >= 9 then 0 else 1 end, 9, 1));
  t date := coalesce(p_to, public.psy_today()); r jsonb;
begin
  if not (public.is_admin() or public.psy_is_psy()) then raise exception 'only the admin or the psychologist'; end if;
  select jsonb_build_object(
    'from', f, 'to', t,
    'talks_done', (select count(*) from public.psy_slots where status = 'done' and (starts_at at time zone 'Asia/Tashkent')::date between f and t),
    'talks_missed', (select count(*) from public.psy_slots where status = 'missed' and (starts_at at time zone 'Asia/Tashkent')::date between f and t),
    'talks_booked', (select count(*) from public.psy_slots where status = 'booked' and starts_at > now()),
    'students_seen', (select count(distinct student_id) from public.psy_slots where status = 'done' and (starts_at at time zone 'Asia/Tashkent')::date between f and t),
    'by_grade', (select coalesce(jsonb_object_agg(g, n), '{}'::jsonb) from (
        select coalesce(substring(student_class from '^\d+'), '?') g, count(*) n from public.psy_slots
         where status = 'done' and (starts_at at time zone 'Asia/Tashkent')::date between f and t group by 1) x),
    'by_month', (select coalesce(jsonb_object_agg(m, n), '{}'::jsonb) from (
        select to_char(starts_at at time zone 'Asia/Tashkent', 'YYYY-MM') m, count(*) n from public.psy_slots
         where status = 'done' and (starts_at at time zone 'Asia/Tashkent')::date between f and t group by 1) x),
    'questions', (select count(*) from public.psy_questions where created_on between f and t and status <> 'hidden'),
    'questions_open', (select count(*) from public.psy_questions where status = 'new'),
    'surveys', (select count(*) from public.psy_surveys where status <> 'draft' and created_at::date between f and t),
    'survey_answers', (select count(*) from public.psy_answers a where a.created_on between f and t),
    'referrals', (select count(*) from public.psy_referrals where status <> 'withdrawn' and (created_at at time zone 'Asia/Tashkent')::date between f and t),
    'referrals_open', (select count(*) from public.psy_referrals where status in ('new', 'seen', 'working')),
    'parent_requests', (select count(*) from public.psy_referrals where source = 'parent' and (created_at at time zone 'Asia/Tashkent')::date between f and t),
    'watch_active', (select count(*) from public.psy_watch where active),
    'groups', (select count(*) from public.psy_groups where status = 'open' and (starts_at at time zone 'Asia/Tashkent')::date between f and t),
    'group_attended', (select count(*) from public.psy_group_members m join public.psy_groups g on g.id = m.group_id
        where m.attended and (g.starts_at at time zone 'Asia/Tashkent')::date between f and t)
  ) into r;
  return r;
end $$;

-- ===== 5. DAILY WATCH-LIST NOTICE (08:20 Tashkent) =====
do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'psy-watch-due';
    perform cron.schedule('psy-watch-due', '20 3 * * 1-6', 'select public.psy_watch_remind()');   -- 03:20 UTC = 08:20 Tashkent, Mon–Sat
  end if;
end $$;
