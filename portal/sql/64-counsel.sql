-- 64: meetings with the school counsellor (counsel.html). Safe to run twice. Needs 01, 03 (is_member, is_admin),
-- 06 (students, classes) and the notifications table (20).
-- Who does what:
--   counsellor (a teacher or admin account in cns_staff, named by an admin): opens free times, sees who booked and
--     what about, marks a meeting done / missed, writes "next steps" that the student then reads;
--   students: see free times (no names), book one with a topic, cancel their own booking, read their next steps;
--   admins: read every meeting (counselling is school work, not confidential like the psychologist's notes).
-- Bookings, cancellations and next steps send a portal notice (and Telegram, through notify) with a time only.

-- ===== 1. TABLES =====
create table if not exists public.cns_staff (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  room text check (char_length(room) <= 80),                 -- where to find the counsellor
  about text check (char_length(about) <= 600),              -- a short hello shown to students
  added_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);

-- one free time = one student
create table if not exists public.cns_slots (
  id bigint generated always as identity primary key,
  cns_id uuid not null references public.profiles(id) on delete cascade,
  starts_at timestamptz not null,
  minutes int not null default 20 check (minutes between 10 and 120),
  place text check (char_length(place) <= 80),
  status text not null default 'open' check (status in ('open', 'booked', 'done', 'missed', 'cancelled')),
  student_profile uuid references public.profiles(id) on delete set null,
  student_id uuid references public.students(id) on delete set null,
  student_name text check (char_length(student_name) <= 120),
  student_class text check (char_length(student_class) <= 20),
  kind text check (kind in ('uni', 'career', 'exams', 'docs', 'abroad', 'other')),   -- what the student wants to talk about
  topic text check (char_length(topic) <= 300),              -- optional, written by the student
  booked_at timestamptz,
  cancel_note text check (char_length(cancel_note) <= 300),
  next_steps text check (char_length(next_steps) <= 1000),   -- written by the counsellor after the meeting; the student reads it
  steps_at timestamptz,
  created_at timestamptz not null default now()
);
create index if not exists cns_slots_time on public.cns_slots (starts_at);
create index if not exists cns_slots_student on public.cns_slots (student_profile);
create unique index if not exists cns_slots_unique on public.cns_slots (cns_id, starts_at) where status <> 'cancelled';

-- ===== 2. HELPERS =====
create or replace function public.cns_is()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.cns_staff s join public.profiles p on p.id = s.profile_id
    where s.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin'));
$$;
-- the logged-in pupil: school record, name, class (nothing for staff)
create or replace function public.cns_me()
returns table (student_id uuid, full_name text, class_name text, grade int)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name, c.grade from public.students s left join public.classes c on c.id = s.current_class_id
   where s.profile_id = (select auth.uid()) and s.status = 'studying' limit 1;
$$;
create or replace function public.cns_when(t timestamptz)
returns text language sql immutable set search_path = '' as $$ select to_char(t at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI') $$;
revoke all on function public.cns_is(), public.cns_me(), public.cns_when(timestamptz) from public, anon;
grant execute on function public.cns_is(), public.cns_me() to authenticated;

-- ===== 3. RULES (RLS): everything is read here; every change goes through the functions below =====
alter table public.cns_staff enable row level security;
alter table public.cns_slots enable row level security;
revoke all on public.cns_staff, public.cns_slots from anon, authenticated;
grant select, insert, delete on public.cns_staff to authenticated;
grant update (room, about) on public.cns_staff to authenticated;
grant select on public.cns_slots to authenticated;

drop policy if exists "cns staff: members see" on public.cns_staff;
create policy "cns staff: members see" on public.cns_staff for select to authenticated using (public.is_member());
drop policy if exists "cns staff: admin adds" on public.cns_staff;
create policy "cns staff: admin adds" on public.cns_staff for insert to authenticated
  with check (public.is_admin() and exists (select 1 from public.profiles p where p.id = profile_id and p.role in ('teacher', 'admin')));
drop policy if exists "cns staff: admin removes" on public.cns_staff;
create policy "cns staff: admin removes" on public.cns_staff for delete to authenticated using (public.is_admin());
drop policy if exists "cns staff: own card" on public.cns_staff;
create policy "cns staff: own card" on public.cns_staff for update to authenticated
  using (profile_id = (select auth.uid())) with check (profile_id = (select auth.uid()));

drop policy if exists "cns slots: counsellor and admin" on public.cns_slots;
create policy "cns slots: counsellor and admin" on public.cns_slots for select to authenticated
  using (public.cns_is() or public.is_admin());

-- ===== 4. FREE TIMES AND BOOKINGS =====
-- the counsellor opens a time: once, or the same time on several weeks (p_weeks = 1..12)
create or replace function public.cns_slot_add(p_starts timestamptz, p_minutes int default 20, p_place text default null, p_weeks int default 1)
returns int language plpgsql security definer set search_path = '' as $$
declare i int; n int := 0;
begin
  if not public.cns_is() then raise exception 'only the counsellor can do this'; end if;
  if p_starts is null or p_starts < now() then raise exception 'the time is in the past'; end if;
  if coalesce(p_weeks, 1) not between 1 and 12 then raise exception 'weeks: 1 to 12'; end if;
  for i in 0 .. coalesce(p_weeks, 1) - 1 loop
    insert into public.cns_slots (cns_id, starts_at, minutes, place)
    values ((select auth.uid()), p_starts + make_interval(weeks => i), coalesce(p_minutes, 20), nullif(trim(coalesce(p_place, '')), ''))
    on conflict do nothing;
    if found then n := n + 1; end if;
  end loop;
  return n;
end $$;

-- free times for students: no names; only a counsellor's own times, from 15 minutes ahead up to 60 days
create or replace function public.cns_open_slots()
returns table (id bigint, cns_id uuid, starts_at timestamptz, minutes int, place text)
language sql stable security definer set search_path = '' as $$
  select s.id, s.cns_id, s.starts_at, s.minutes, s.place from public.cns_slots s
   where public.is_member() and s.status = 'open' and s.starts_at > now() + interval '15 minutes'
     and s.starts_at < now() + interval '60 days'
     and exists (select 1 from public.cns_staff st where st.profile_id = s.cns_id)
   order by s.starts_at;
$$;

-- a student's own meetings, upcoming and past, with the counsellor's next steps
create or replace function public.cns_my_meetings()
returns table (id bigint, cns_id uuid, starts_at timestamptz, minutes int, place text, status text, kind text, topic text,
               cancel_note text, next_steps text, steps_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select s.id, s.cns_id, s.starts_at, s.minutes, s.place, s.status, s.kind, s.topic, s.cancel_note, s.next_steps, s.steps_at
    from public.cns_slots s where s.student_profile = (select auth.uid()) order by s.starts_at desc limit 50;
$$;

create or replace function public.cns_book(p_slot bigint, p_kind text default 'other', p_topic text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.cns_slots; me record;
begin
  select * into me from public.cns_me();
  if me.student_id is null then raise exception 'only students can book a meeting'; end if;
  if coalesce(p_kind, 'other') not in ('uni', 'career', 'exams', 'docs', 'abroad', 'other') then raise exception 'unknown topic'; end if;
  if (select count(*) from public.cns_slots where student_profile = (select auth.uid()) and status = 'booked' and starts_at > now()) >= 2 then
    raise exception 'you can have at most 2 upcoming meetings';
  end if;
  select * into s from public.cns_slots where id = p_slot for update;
  if not found or s.status <> 'open' or s.starts_at <= now() + interval '15 minutes'
     or not exists (select 1 from public.cns_staff where profile_id = s.cns_id) then raise exception 'this time is not free any more'; end if;
  update public.cns_slots set status = 'booked', student_profile = (select auth.uid()), student_id = me.student_id,
    student_name = me.full_name, student_class = me.class_name, kind = coalesce(p_kind, 'other'),
    topic = nullif(trim(coalesce(p_topic, '')), ''), booked_at = now(), cancel_note = null
   where id = p_slot;
  insert into public.notifications (user_id, kind, title, body, link)
  values (s.cns_id, 'cs_booked', public.cns_when(s.starts_at), null, 'counsel.html#meetings');
end $$;

-- cancel: the student (own booking, until it starts; the time opens again) or the counsellor (with a reason)
create or replace function public.cns_cancel(p_slot bigint, p_note text default null, p_reopen boolean default true)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.cns_slots; cns boolean := public.cns_is();
begin
  select * into s from public.cns_slots where id = p_slot for update;
  if not found then raise exception 'not found'; end if;
  if s.student_profile = (select auth.uid()) and not (cns and s.cns_id = (select auth.uid())) then
    if s.status <> 'booked' or s.starts_at <= now() then raise exception 'this meeting cannot be cancelled now'; end if;
    update public.cns_slots set status = case when s.starts_at > now() + interval '15 minutes' then 'open' else 'cancelled' end,
      student_profile = null, student_id = null, student_name = null, student_class = null, kind = null, topic = null, booked_at = null
     where id = p_slot;
    insert into public.notifications (user_id, kind, title, body, link)
    values (s.cns_id, 'cs_cancelled', public.cns_when(s.starts_at), null, 'counsel.html#meetings');
  elsif cns then
    if s.status not in ('open', 'booked') then raise exception 'this meeting is already closed'; end if;
    if s.status = 'booked' then
      insert into public.notifications (user_id, kind, title, body, link)
      values (s.student_profile, 'cs_cancelled', public.cns_when(s.starts_at), nullif(trim(coalesce(p_note, '')), ''), 'counsel.html#mine');
    end if;
    update public.cns_slots set status = 'cancelled', cancel_note = nullif(trim(coalesce(p_note, '')), '') where id = p_slot;
    -- the student keeps a "cancelled" line; a new free time takes the same place in the day
    if s.status = 'booked' and p_reopen and s.starts_at > now() + interval '15 minutes' then
      insert into public.cns_slots (cns_id, starts_at, minutes, place) values (s.cns_id, s.starts_at, s.minutes, s.place) on conflict do nothing;
    end if;
  else
    raise exception 'not your meeting';
  end if;
end $$;

-- after the time: took place / did not come / back to booked. A free time (any time) can be deleted.
create or replace function public.cns_slot_set(p_slot bigint, p_status text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.cns_is() then raise exception 'only the counsellor can do this'; end if;
  if p_status = 'delete' then
    delete from public.cns_slots where id = p_slot and status = 'open';
    if not found then raise exception 'only a free time can be deleted'; end if;
    return;
  end if;
  if p_status not in ('done', 'missed', 'booked') then raise exception 'unknown status'; end if;
  update public.cns_slots set status = p_status where id = p_slot and status in ('booked', 'done', 'missed')
     and (p_status = 'booked' or starts_at <= now());
  if not found then raise exception 'mark a meeting only after its time, and only when somebody booked it'; end if;
end $$;

-- next steps after a meeting that took place: the student reads them in "My meetings" and gets a notice
create or replace function public.cns_set_steps(p_slot bigint, p_text text)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.cns_slots; v text := nullif(trim(coalesce(p_text, '')), '');
begin
  if not public.cns_is() then raise exception 'only the counsellor can do this'; end if;
  select * into s from public.cns_slots where id = p_slot for update;
  if not found or s.status <> 'done' or s.student_profile is null then raise exception 'next steps only after a meeting that took place'; end if;
  update public.cns_slots set next_steps = v, steps_at = case when v is null then null else now() end where id = p_slot;
  if v is not null and s.next_steps is null then
    insert into public.notifications (user_id, kind, title, body, link)
    values (s.student_profile, 'cs_steps', public.cns_when(s.starts_at), null, 'counsel.html#mine');
  end if;
end $$;

revoke all on function public.cns_slot_add(timestamptz, int, text, int), public.cns_open_slots(), public.cns_my_meetings(),
  public.cns_book(bigint, text, text), public.cns_cancel(bigint, text, boolean), public.cns_slot_set(bigint, text),
  public.cns_set_steps(bigint, text) from public, anon;
grant execute on function public.cns_slot_add(timestamptz, int, text, int), public.cns_open_slots(), public.cns_my_meetings(),
  public.cns_book(bigint, text, text), public.cns_cancel(bigint, text, boolean), public.cns_slot_set(bigint, text),
  public.cns_set_steps(bigint, text) to authenticated;
