-- =====================================================================
-- Kegeyli portal · REGISTRATION WITH APPROVAL
-- New sign-ups get role 'pending' and can see nothing until an admin
-- approves them as student or teacher. 'blocked' = rejected/removed.
-- Run after 01 and 02.
-- =====================================================================

-- 1. New roles and "what they asked for" columns
alter table public.profiles drop constraint if exists profiles_role_check;
alter table public.profiles add constraint profiles_role_check
  check (role in ('pending','student','teacher','admin','blocked'));
alter table public.profiles alter column role set default 'pending';
alter table public.profiles add column if not exists requested_role text
  check (requested_role in ('student','teacher'));
alter table public.profiles add column if not exists phone text;

-- 2. Copy the registration form into the profile (role is ALWAYS pending)
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
declare m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
begin
  insert into public.profiles (id, full_name, class_name, requested_role, phone, role)
  values (
    new.id,
    coalesce(nullif(trim(m->>'full_name'), ''), new.email),
    nullif(trim(m->>'class_name'), ''),
    case when m->>'requested_role' in ('student','teacher') then m->>'requested_role' end,
    nullif(trim(m->>'phone'), ''),
    'pending');
  return new;
end;
$$;

-- 3. "Approved member" check used everywhere
create or replace function public.is_member()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles
    where id = (select auth.uid()) and role in ('student','teacher','admin'));
$$;

create or replace function public.my_class()
returns text language sql stable security definer set search_path = '' as $$
  select class_name from public.profiles where id = (select auth.uid()) and role = 'student';
$$;

-- 4. Only approved people read announcements and quizzes
drop policy if exists "logged-in users read" on public.announcements;
drop policy if exists "members read announcements" on public.announcements;
create policy "members read announcements" on public.announcements
  for select to authenticated using (public.is_member());

drop policy if exists "students read their quizzes" on public.quizzes;
create policy "students read their quizzes" on public.quizzes
  for select to authenticated
  using (public.is_member() and published and (class_name is null or class_name = public.my_class()));

create or replace function public.student_quizzes()
returns table (id bigint, title text, description text, subject text, time_limit_min int,
  opens_at timestamptz, closes_at timestamptz, question_count int,
  started_at timestamptz, submitted_at timestamptz, score int, max_score int, can_review boolean)
language sql stable security definer set search_path = '' as $$
  select q.id, q.title, q.description, q.subject, q.time_limit_min, q.opens_at, q.closes_at,
    (select count(*)::int from public.quiz_questions qq where qq.quiz_id = q.id),
    a.started_at, a.submitted_at,
    case when a.submitted_at is not null and (q.show_score or q.closes_at < now()) then a.score end,
    case when a.submitted_at is not null and (q.show_score or q.closes_at < now()) then a.max_score end,
    coalesce(a.submitted_at is not null and q.closes_at < now(), false)
  from public.quizzes q
  left join public.quiz_attempts a on a.quiz_id = q.id and a.student_id = (select auth.uid())
  where public.is_member() and q.published and (q.class_name is null or q.class_name = public.my_class())
  order by coalesce(q.closes_at, q.created_at) desc;
$$;

create or replace function public.start_quiz(qid bigint)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  q public.quizzes;
  a public.quiz_attempts;
  uid uuid := auth.uid();
  deadline timestamptz;
begin
  if uid is null or not public.is_member() then raise exception 'Your account is not approved yet'; end if;
  select * into q from public.quizzes where id = qid;
  if not found or not q.published or not (q.class_name is null or q.class_name = public.my_class()) then
    raise exception 'This quiz is not available';
  end if;
  if q.opens_at is not null and now() < q.opens_at then raise exception 'This quiz has not opened yet'; end if;
  select * into a from public.quiz_attempts where quiz_id = qid and student_id = uid;
  if found and a.submitted_at is not null then raise exception 'You have already submitted this quiz'; end if;
  if not found then
    if q.closes_at is not null and now() > q.closes_at then raise exception 'This quiz is closed'; end if;
    insert into public.quiz_attempts (quiz_id, student_id) values (qid, uid) returning * into a;
  end if;
  deadline := least(
    case when q.time_limit_min is not null then a.started_at + make_interval(mins => q.time_limit_min) end,
    q.closes_at);
  return jsonb_build_object(
    'attempt_id', a.id, 'title', q.title, 'subject', q.subject, 'description', q.description,
    'deadline', deadline, 'now', now(),
    'questions', coalesce((
      select jsonb_agg(jsonb_build_object('id', qq.id, 'text', qq.text, 'options', qq.options, 'points', qq.points)
                       order by random())
      from public.quiz_questions qq where qq.quiz_id = qid), '[]'::jsonb));
end;
$$;

revoke execute on function public.is_member() from public, anon;
grant execute on function public.is_member() to authenticated;
