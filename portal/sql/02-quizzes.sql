-- =====================================================================
-- Kegeyli portal · LEARNING 1: QUIZZES
-- Run once in Supabase → SQL Editor. Needs the first portal script
-- (profiles, is_staff, is_admin) to be installed already.
-- Correct answers never leave the database: students get questions
-- through start_quiz() and are graded on the server by submit_quiz().
-- =====================================================================

-- ===== 1. TABLES =====
create table if not exists public.quizzes (
  id bigint generated always as identity primary key,
  title text not null,
  description text,
  subject text,
  class_name text,                         -- null = every student can take it
  time_limit_min int check (time_limit_min between 1 and 300),
  opens_at timestamptz,
  closes_at timestamptz,
  show_score boolean not null default true,  -- false = score shown after closing
  published boolean not null default false,
  created_by uuid not null default auth.uid()
    references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now()
);

create table if not exists public.quiz_questions (
  id bigint generated always as identity primary key,
  quiz_id bigint not null references public.quizzes(id) on delete cascade,
  position int not null default 0,
  text text not null,
  options jsonb not null check (jsonb_typeof(options) = 'array'
                                and jsonb_array_length(options) between 2 and 6),
  correct_index int not null check (correct_index >= 0),
  points int not null default 1 check (points between 0 and 100)
);
create index if not exists quiz_questions_quiz_id_idx on public.quiz_questions (quiz_id);

create table if not exists public.quiz_attempts (
  id bigint generated always as identity primary key,
  quiz_id bigint not null references public.quizzes(id) on delete cascade,
  student_id uuid not null references public.profiles(id) on delete cascade,
  started_at timestamptz not null default now(),
  submitted_at timestamptz,
  answers jsonb,
  score int,
  max_score int,
  late boolean not null default false,
  unique (quiz_id, student_id)
);

-- ===== 2. HELPERS =====
create or replace function public.my_class()
returns text language sql stable security definer set search_path = '' as $$
  select class_name from public.profiles where id = (select auth.uid());
$$;

create or replace function public.can_manage_quiz(qid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_staff() and exists (
    select 1 from public.quizzes q
    where q.id = qid and (q.created_by = (select auth.uid()) or public.is_admin()));
$$;

-- ===== 3. SECURITY =====
alter table public.quizzes        enable row level security;
alter table public.quiz_questions enable row level security;
alter table public.quiz_attempts  enable row level security;

grant select, insert, update, delete on public.quizzes, public.quiz_questions to authenticated;
grant select, delete on public.quiz_attempts to authenticated;   -- students never touch attempts directly

-- Quizzes: staff see all; students see published quizzes for their class
drop policy if exists "staff read quizzes" on public.quizzes;
create policy "staff read quizzes" on public.quizzes
  for select to authenticated using (public.is_staff());
drop policy if exists "students read their quizzes" on public.quizzes;
create policy "students read their quizzes" on public.quizzes
  for select to authenticated
  using (published and (class_name is null or class_name = public.my_class()));
drop policy if exists "staff create quizzes" on public.quizzes;
create policy "staff create quizzes" on public.quizzes
  for insert to authenticated
  with check (public.is_staff() and created_by = (select auth.uid()));
drop policy if exists "owner or admin edits quiz" on public.quizzes;
create policy "owner or admin edits quiz" on public.quizzes
  for update to authenticated
  using (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()))
  with check (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()));
drop policy if exists "owner or admin deletes quiz" on public.quizzes;
create policy "owner or admin deletes quiz" on public.quizzes
  for delete to authenticated
  using (public.is_staff() and (created_by = (select auth.uid()) or public.is_admin()));

-- Questions (with correct answers): only the quiz owner or admin
drop policy if exists "manage own questions" on public.quiz_questions;
create policy "manage own questions" on public.quiz_questions
  for all to authenticated
  using (public.can_manage_quiz(quiz_id)) with check (public.can_manage_quiz(quiz_id));

-- Attempts: quiz owner or admin can see and reset them
drop policy if exists "owner sees attempts" on public.quiz_attempts;
create policy "owner sees attempts" on public.quiz_attempts
  for select to authenticated using (public.can_manage_quiz(quiz_id));
drop policy if exists "owner resets attempts" on public.quiz_attempts;
create policy "owner resets attempts" on public.quiz_attempts
  for delete to authenticated using (public.can_manage_quiz(quiz_id));

-- ===== 4. STUDENT FUNCTIONS =====
-- List of quizzes for the logged-in student, with their own status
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
  where q.published and (q.class_name is null or q.class_name = public.my_class())
  order by coalesce(q.closes_at, q.created_at) desc;
$$;

-- Start (or resume) a quiz: returns questions WITHOUT correct answers
create or replace function public.start_quiz(qid bigint)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  q public.quizzes;
  a public.quiz_attempts;
  uid uuid := auth.uid();
  deadline timestamptz;
begin
  if uid is null then raise exception 'Please log in first'; end if;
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

-- Submit answers {"<question id>": <chosen option index>} and grade on the server
create or replace function public.submit_quiz(qid bigint, ans jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  q public.quizzes;
  a public.quiz_attempts;
  uid uuid := auth.uid();
  deadline timestamptz;
  s int; m int; is_late boolean;
begin
  select * into q from public.quizzes where id = qid;
  select * into a from public.quiz_attempts where quiz_id = qid and student_id = uid for update;
  if not found then raise exception 'Start the quiz first'; end if;
  if a.submitted_at is not null then raise exception 'You have already submitted this quiz'; end if;
  deadline := least(
    case when q.time_limit_min is not null then a.started_at + make_interval(mins => q.time_limit_min) end,
    q.closes_at);
  is_late := deadline is not null and now() > deadline + interval '60 seconds';
  select
    coalesce(sum(case when (ans ->> qq.id::text) ~ '^[0-9]+$'
                       and (ans ->> qq.id::text)::int = qq.correct_index then qq.points else 0 end), 0)::int,
    coalesce(sum(qq.points), 0)::int
  into s, m
  from public.quiz_questions qq where qq.quiz_id = qid;
  update public.quiz_attempts
     set submitted_at = now(), answers = ans, score = s, max_score = m, late = is_late
   where id = a.id;
  if q.show_score or q.closes_at < now() then
    return jsonb_build_object('score', s, 'max_score', m, 'late', is_late);
  end if;
  return jsonb_build_object('submitted', true, 'late', is_late);
end;
$$;

-- After the quiz closes: the student sees correct answers next to their own
create or replace function public.quiz_review(qid bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  q public.quizzes;
  a public.quiz_attempts;
begin
  select * into q from public.quizzes where id = qid;
  select * into a from public.quiz_attempts where quiz_id = qid and student_id = auth.uid();
  if a.submitted_at is null or q.closes_at is null or q.closes_at > now() then
    raise exception 'Answers are shown after the quiz closes';
  end if;
  return jsonb_build_object('title', q.title, 'score', a.score, 'max_score', a.max_score,
    'questions', (
      select jsonb_agg(jsonb_build_object('text', qq.text, 'options', qq.options, 'correct', qq.correct_index,
                                          'chosen', a.answers -> qq.id::text, 'points', qq.points)
                       order by qq.position)
      from public.quiz_questions qq where qq.quiz_id = qid));
end;
$$;

-- Only logged-in users may call these
revoke execute on function public.student_quizzes(), public.start_quiz(bigint),
  public.submit_quiz(bigint, jsonb), public.quiz_review(bigint),
  public.my_class(), public.can_manage_quiz(bigint) from public, anon;
grant execute on function public.student_quizzes(), public.start_quiz(bigint),
  public.submit_quiz(bigint, jsonb), public.quiz_review(bigint),
  public.my_class(), public.can_manage_quiz(bigint) to authenticated;
