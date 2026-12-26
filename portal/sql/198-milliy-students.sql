-- =====================================================================
-- Kegeyli portal · 198: Milliy dástúr, part 5: the students' own sign-in (26 Dec 2026)
-- Run after 192, 193, 194, 196, 197. Safe to run again. Changes profiles_role_check: RE-RUN 198 AFTER 116 OR 147 (they set the same check).
--
-- Rules (change them here AND in portal/dastur.js together):
--   1. A programme student reads NO table. md_me() is the only door: it returns one student, the one whose code the account used.
--   2. A link is made only with a one-time code an admin makes for ONE student (14 days, once; only its sha256 is kept; 10 wrong codes an hour).
--   3. md_me() NEVER returns: md_students.note, md_attend.note, md_meetings.notes, md_apps.notes, md_scores.note, md_rating.note and .reply,
--      other students, or how many there are. A new private column must stay out of it.
--   4. A student writes one thing only: "I have done it" on an own open task (md_task_said). The counsellor closes the task (done_on).
--   5. Role 'dastur' is not a member of the school (is_member() is false): no school data at all.
--   6. A student with the status "left" sees nothing; an admin can disconnect an account at any time.
-- =====================================================================
alter table public.profiles drop constraint if exists profiles_role_check;
alter table public.profiles add constraint profiles_role_check check (role in ('pending', 'student', 'teacher', 'admin', 'blocked', 'guest', 'parent', 'dastur'));

alter table public.md_tasks add column if not exists said_on date;      -- the day the student said "I have done it"

create table if not exists public.md_links (
  student_id bigint primary key references public.md_students(id) on delete cascade,
  profile_id uuid not null unique references public.profiles(id) on delete cascade,
  linked_at timestamptz not null default now(),
  seen_on date                                                          -- last day the page was opened
);
create table if not exists public.md_codes (
  student_id bigint primary key references public.md_students(id) on delete cascade,   -- a new code replaces the old one
  code_sha256 text not null unique,
  made_at timestamptz not null default now(),
  expires_at timestamptz not null default now() + interval '14 days'
);
create table if not exists public.md_code_tries (who uuid not null, at timestamptz not null default now());
create index if not exists md_code_tries_idx on public.md_code_tries (who, at);
alter table public.md_links enable row level security; alter table public.md_codes enable row level security; alter table public.md_code_tries enable row level security;
revoke all on public.md_links, public.md_codes, public.md_code_tries from public, anon, authenticated;

-- the student of the signed-in account, or null
create or replace function public.md_my_student() returns bigint
language sql stable security definer set search_path = '' as $$
  select l.student_id from public.md_links l join public.profiles p on p.id = l.profile_id join public.md_students s on s.id = l.student_id
   where l.profile_id = (select auth.uid()) and p.role in ('dastur', 'student') and s.status <> 'left'
$$;
revoke all on function public.md_my_student() from public, anon, authenticated;

-- ===== admin =====
create or replace function public.md_code_make(p_student bigint) returns text
language plpgsql security definer set search_path = '' as $$
declare code text;
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  if not exists (select 1 from public.md_students where id = p_student and status <> 'left') then raise exception 'no such student'; end if;
  if exists (select 1 from public.md_links where student_id = p_student) then raise exception 'already connected'; end if;
  -- 10 signs without the ones that look alike
  loop code := upper(substr(translate(encode(extensions.gen_random_bytes(24), 'base64'), '+/=0O1ILoil', ''), 1, 10)); code := translate(code, 'OIL', ''); exit when length(code) = 10; end loop;
  insert into public.md_codes (student_id, code_sha256) values (p_student, encode(extensions.digest(convert_to(code, 'UTF8'), 'sha256'), 'hex'))
    on conflict (student_id) do update set code_sha256 = excluded.code_sha256, made_at = now(), expires_at = now() + interval '14 days';
  return substr(code, 1, 5) || '-' || substr(code, 6, 5);
end $$;

-- one row per student: connected (since when, last seen) or a code that is still waiting. Never the code itself.
create or replace function public.md_access_list() returns table (student_id bigint, linked_at timestamptz, seen_on date, account text, code_until timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  return query select s.id, l.linked_at, l.seen_on, p.full_name, case when l.profile_id is null and c.expires_at > now() then c.expires_at end
    from public.md_students s left join public.md_links l on l.student_id = s.id left join public.profiles p on p.id = l.profile_id left join public.md_codes c on c.student_id = s.id order by s.id;
end $$;

create or replace function public.md_unlink(p_student bigint) returns void
language plpgsql security definer set search_path = '' as $$
declare who uuid;
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  delete from public.md_links where student_id = p_student returning profile_id into who;
  delete from public.md_codes where student_id = p_student;
  update public.profiles set role = 'pending' where id = who and role = 'dastur';
end $$;

-- ===== student =====
create or replace function public.md_join(p_code text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); r text; c public.md_codes;
  h text := encode(extensions.digest(convert_to(upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')), 'UTF8'), 'sha256'), 'hex');
begin
  if uid is null then raise exception 'sign in first' using errcode = '42501'; end if;
  select role into r from public.profiles where id = uid for update;
  if r is null or r not in ('pending', 'student', 'dastur') or exists (select 1 from public.teachers where profile_id = uid) then raise exception 'this account cannot be a student account'; end if;
  if exists (select 1 from public.md_links where profile_id = uid) then raise exception 'already connected'; end if;
  delete from public.md_code_tries where at < now() - interval '1 hour';
  if (select count(*) from public.md_code_tries where who = uid) >= 10 then raise exception 'too many tries, wait an hour'; end if;
  select k.* into c from public.md_codes k join public.md_students s on s.id = k.student_id where k.code_sha256 = h and k.expires_at > now() and s.status <> 'left' for update of k;
  if not found or exists (select 1 from public.md_links where student_id = c.student_id) then
    insert into public.md_code_tries (who) values (uid); return false;   -- no error: an error would undo the counted try
  end if;
  delete from public.md_codes where student_id = c.student_id;
  insert into public.md_links (student_id, profile_id) values (c.student_id, uid);
  update public.profiles set role = 'dastur', requested_role = null where id = uid and role = 'pending';
  insert into public.notifications (user_id, kind, title, body, link)
    select a.profile_id, 'md_join', 'Milliy dástúr · Milliy dastur', 'Bir oqıwshı óz betine kirdi · Bir o‘quvchi o‘z sahifasiga kirdi', 'milliy.html#students' from public.md_alert_people a;   -- no name: it goes to Telegram
  return true;
end $$;

-- everything the student's page shows. p_student: an admin looks at the page of one student (nothing is marked as seen)
create or replace function public.md_me(p_student bigint default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare sid bigint; d date := (now() at time zone 'Asia/Tashkent')::date; out jsonb;
begin
  if p_student is not null then
    if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
    sid := p_student;
  else
    sid := public.md_my_student();
    if sid is null then return null; end if;                              -- signed in, but no code yet
    update public.md_links set seen_on = d where student_id = sid and seen_on is distinct from d;
  end if;
  select jsonb_build_object(
    'me', jsonb_build_object('full_name', s.full_name, 'grade', s.grade, 'photo', s.photo, 'goal', s.goal, 'ielts_target', s.ielts_target, 'sat_target', s.sat_target, 'ielts_on', s.ielts_on, 'sat_on', s.sat_on),
    'scores', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind, 'score', x.score, 'mock', x.mock, 'on_date', x.on_date) order by x.id) from public.md_scores x where x.student_id = sid), '[]'),
    'tasks', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'title', x.title, 'details', x.details, 'due_on', x.due_on, 'done_on', x.done_on, 'said_on', x.said_on) order by x.due_on nulls last, x.id) from public.md_tasks x where x.student_id = sid), '[]'),
    'meetings', coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'held_on', m.held_on, 'starts_at', m.starts_at, 'form', m.form, 'topic', m.topic, 'status', m.status, 'mark', a.mark) order by m.held_on desc, m.id desc)
      from public.md_attend a join public.md_meetings m on m.id = a.meeting_id where a.student_id = sid), '[]'),
    'news', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'title', x.title, 'body', x.body, 'pinned', x.pinned, 'created_at', x.created_at) order by x.pinned desc, x.created_at desc) from public.md_news x), '[]'),
    'progress', coalesce((select jsonb_agg(jsonb_build_object('taken_on', x.taken_on, 'last_on', x.last_on, 'tests', x.tests, 'accuracy', x.accuracy, 'avg_score', x.avg_score, 'courses', x.courses) order by x.taken_on desc) from public.md_progress x where x.student_id = sid), '[]'),
    'apps', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'name', u.name, 'country', u.country, 'website', u.website, 'program', x.program, 'category', x.category, 'stage', x.stage, 'deadline', x.deadline, 'portal_url', x.portal_url,
        'checklist', x.checklist, 'scholarship_pct', x.scholarship_pct, 'ielts_min', u.ielts_min, 'sat_min', u.sat_min) order by x.deadline nulls last, x.id) from public.md_apps x join public.universities u on u.id = x.university_id where x.student_id = sid), '[]'),
    'rating', coalesce((select jsonb_agg(jsonb_build_object('category', x.category, 'state', x.state, 'points', x.points, 'items', x.items) order by x.id) from public.md_rating x where x.student_id = sid), '[]'))
    into out from public.md_students s where s.id = sid;
  return out;
end $$;

create or replace function public.md_task_said(p_task bigint, p_on boolean) returns boolean
language plpgsql security definer set search_path = '' as $$
declare sid bigint := public.md_my_student();
begin
  if sid is null then raise exception 'no student' using errcode = '42501'; end if;
  update public.md_tasks set said_on = case when p_on then (now() at time zone 'Asia/Tashkent')::date end where id = p_task and student_id = sid and done_on is null;
  if not found then raise exception 'no such task'; end if;
  return p_on;
end $$;

do $$ declare f text; begin
  foreach f in array array['md_code_make(bigint)', 'md_access_list()', 'md_unlink(bigint)', 'md_join(text)', 'md_me(bigint)', 'md_task_said(bigint, boolean)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
