-- 52: teacher referrals to the school psychologist + "invite a student to a talk". Safe to run twice. Needs 43 and 49.
-- Who does what:
--   teachers and admins: refer a pupil ("I am worried about this student"), see their own referrals, the status and
--     the short reply the psychologist writes for them; withdraw a referral the psychologist has not opened yet;
--   psychologist: sees every referral, opens it (status "seen"), works on it, closes it with a reply to the teacher,
--     invites the pupil to a talk (a booked time + a notice to the pupil);
--   admins: read everything (sql/49 decision), change nothing unless they are the psychologist;
--   students: never see referrals.
-- Telegram notices never carry the pupil's name or the teacher's text.

-- ===== 1. TABLE =====
create table if not exists public.psy_referrals (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  student_name text,                                          -- filled by psy_refer()
  student_class text,
  referred_by uuid references public.profiles(id) on delete set null,
  concerns text[] not null default '{}',                      -- mood, behaviour, conflict, bullying, grades, absence, family, health, other
  urgency text not null default 'normal' check (urgency in ('normal', 'soon', 'urgent')),
  note text check (char_length(note) <= 2000),
  student_knows boolean not null default false,               -- the teacher told the pupil about the referral
  status text not null default 'new' check (status in ('new', 'seen', 'working', 'closed', 'withdrawn')),
  reply text check (char_length(reply) <= 600),               -- short, for the teacher: no private details
  handled_by uuid references public.profiles(id) on delete set null,
  slot_id bigint references public.psy_slots(id) on delete set null,   -- the talk the pupil was invited to
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  seen_at timestamptz,
  closed_at timestamptz,
  check (concerns <@ array['mood', 'behaviour', 'conflict', 'bullying', 'grades', 'absence', 'family', 'health', 'other']::text[]),
  check (cardinality(concerns) between 1 and 9)
);
create index if not exists psy_referrals_status on public.psy_referrals (status, created_at desc);
create index if not exists psy_referrals_student on public.psy_referrals (student_id);
create index if not exists psy_referrals_by on public.psy_referrals (referred_by);
-- one open referral per teacher per pupil (a second one would only split the story)
create unique index if not exists psy_referrals_open on public.psy_referrals (student_id, referred_by) where status in ('new', 'seen', 'working');

-- ===== 2. RULES =====
alter table public.psy_referrals enable row level security;
revoke all on public.psy_referrals from anon, authenticated;
grant select on public.psy_referrals to authenticated;
drop policy if exists "psy referrals: psychologist, admins, own" on public.psy_referrals;
create policy "psy referrals: psychologist, admins, own" on public.psy_referrals for select to authenticated
  using (public.psy_can_see() or (referred_by = (select auth.uid()) and public.is_staff()));
-- writing only through the functions below

-- ===== 3. FIND A PUPIL (teachers and admins) =====
-- by name, or (empty search) the pupils of the classes this teacher leads
create or replace function public.psy_ref_students(q text default '')
returns table (id uuid, name text, cls text, mine boolean)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name,
         exists (select 1 from public.teacher_classes tc where tc.class_id = s.current_class_id and tc.profile_id = (select auth.uid()) and tc.role = 'head')
    from public.students s left join public.classes c on c.id = s.current_class_id
   where public.is_staff() and s.status = 'studying'
     and case when char_length(trim(coalesce(q, ''))) >= 2
              then s.search_key like '%' || public.norm_name(q) || '%'
              else exists (select 1 from public.teacher_classes tc where tc.class_id = s.current_class_id and tc.profile_id = (select auth.uid()) and tc.role = 'head') end
   order by c.grade nulls last, c.name, s.full_name
   limit 60;
$$;

-- ===== 4. REFER (teachers and admins) =====
create or replace function public.psy_refer(p_student uuid, p_concerns text[], p_urgency text default 'normal',
  p_note text default null, p_knows boolean default false)
returns bigint language plpgsql security definer set search_path = '' as $$
declare nm text; cl text; new_id bigint; urg text := coalesce(p_urgency, 'normal');
begin
  if not public.is_staff() then raise exception 'only teachers can refer a student'; end if;
  select s.full_name, c.name into nm, cl from public.students s left join public.classes c on c.id = s.current_class_id
   where s.id = p_student and s.status = 'studying';
  if nm is null then raise exception 'pupil not found'; end if;
  if exists (select 1 from public.psy_referrals where student_id = p_student and referred_by = (select auth.uid()) and status in ('new', 'seen', 'working')) then
    raise exception 'you have already referred this student';
  end if;
  if (select count(*) from public.psy_referrals where referred_by = (select auth.uid()) and created_at > now() - interval '1 day') >= 15 then
    raise exception 'at most 15 referrals a day';
  end if;
  insert into public.psy_referrals (student_id, student_name, student_class, referred_by, concerns, urgency, note, student_knows)
  values (p_student, nm, cl, (select auth.uid()), (select coalesce(array_agg(distinct x), '{}') from unnest(p_concerns) x),
          urg, nullif(trim(coalesce(p_note, '')), ''), coalesce(p_knows, false))
  returning id into new_id;
  perform public.psy_tell_staff('psy_referral',
    case urg when 'urgent' then '🔴 Shuǵıl · Shoshilinch' when 'soon' then '🟠 Usı háptede · Shu haftada' else '🟢 #' || new_id end,
    null, 'psych.html#refs');
  return new_id;
end $$;

-- the teacher takes it back before the psychologist opened it
create or replace function public.psy_ref_withdraw(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  update public.psy_referrals set status = 'withdrawn', updated_at = now(), closed_at = now()
   where id = p_id and referred_by = (select auth.uid()) and status = 'new';
  if not found then raise exception 'this referral can no longer be withdrawn'; end if;
end $$;

-- ===== 5. HANDLE (psychologist) =====
-- p_status: seen | working | closed | new (reopen). The reply goes to the teacher (a notice, without the text).
create or replace function public.psy_ref_set(p_id bigint, p_status text, p_reply text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.psy_referrals; rp text := nullif(trim(coalesce(p_reply, '')), '');
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if p_status not in ('seen', 'working', 'closed', 'new') then raise exception 'unknown status'; end if;
  select * into r from public.psy_referrals where id = p_id for update;
  if not found or r.status = 'withdrawn' then raise exception 'not found'; end if;
  update public.psy_referrals set status = p_status, reply = coalesce(rp, reply), handled_by = (select auth.uid()), updated_at = now(),
    seen_at = coalesce(seen_at, case when p_status <> 'new' then now() end),
    closed_at = case when p_status = 'closed' then now() end
   where id = p_id;
  -- tell the teacher when the referral was taken up, closed, or got a new reply
  if r.referred_by is not null and r.referred_by <> (select auth.uid())
     and ((p_status in ('working', 'closed') and p_status <> r.status) or (rp is not null and rp is distinct from r.reply)) then
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.referred_by, 'psy_referral_update', '#' || p_id, null, 'psych.html#refer');
  end if;
end $$;

-- invite a pupil to a talk: a booked time made by the psychologist (for a referral or on its own)
create or replace function public.psy_invite(p_student uuid, p_starts timestamptz, p_minutes int default 30,
  p_place text default null, p_referral bigint default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare st record; new_id bigint;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if p_starts is null or p_starts < now() then raise exception 'the time is in the past'; end if;
  select s.id, s.full_name, s.profile_id, c.name as cls into st
    from public.students s left join public.classes c on c.id = s.current_class_id where s.id = p_student and s.status = 'studying';
  if st.id is null then raise exception 'pupil not found'; end if;
  if exists (select 1 from public.psy_slots where psy_id = (select auth.uid()) and starts_at = p_starts and status <> 'cancelled') then
    raise exception 'you already have a time at that moment';
  end if;
  insert into public.psy_slots (psy_id, starts_at, minutes, place, status, student_profile, student_id, student_name, student_class, topic, booked_at)
  values ((select auth.uid()), p_starts, coalesce(p_minutes, 30), nullif(trim(coalesce(p_place, '')), ''), 'booked',
          st.profile_id, st.id, st.full_name, st.cls, null, now())
  returning id into new_id;
  if p_referral is not null then
    update public.psy_referrals set slot_id = new_id, status = case when status in ('new', 'seen') then 'working' else status end,
      seen_at = coalesce(seen_at, now()), handled_by = (select auth.uid()), updated_at = now()
     where id = p_referral and student_id = p_student;
  end if;
  if st.profile_id is not null then
    insert into public.notifications (user_id, kind, title, body, link)
    values (st.profile_id, 'psy_invite', to_char(p_starts at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI'),
            nullif(trim(coalesce(p_place, '')), ''), 'psych.html#book');
  end if;
  return new_id;
end $$;

revoke all on function public.psy_ref_students(text), public.psy_refer(uuid, text[], text, text, boolean), public.psy_ref_withdraw(bigint),
  public.psy_ref_set(bigint, text, text), public.psy_invite(uuid, timestamptz, int, text, bigint) from public, anon;
grant execute on function public.psy_ref_students(text), public.psy_refer(uuid, text[], text, text, boolean), public.psy_ref_withdraw(bigint),
  public.psy_ref_set(bigint, text, text), public.psy_invite(uuid, timestamptz, int, text, bigint) to authenticated;

-- ===== 6. TOTALS: referrals added (same function as in 43, plus two numbers) =====
create or replace function public.psy_stats(p_from date default null, p_to date default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare d date := public.psy_today();
  f date := coalesce(p_from, make_date(extract(year from d)::int - case when extract(month from d) >= 9 then 0 else 1 end, 9, 1));   -- school year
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
    'referrals_open', (select count(*) from public.psy_referrals where status in ('new', 'seen', 'working'))
  ) into r;
  return r;
end $$;
