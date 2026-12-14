-- 79: test practice (tests.html), stage 1. Safe to run twice. Needs 01, 03 (is_member, is_admin) and 06 (students, classes).
-- Who does what:
--   members (students above all): pick a grade, term and topic, get up to 10 questions, answer one at a time and
--     see at once whether it was right, with an explanation. Scores are saved; "my results" shows weak topics.
--   reviewers (teacher accounts in tp_reviewers, named by an admin) and admins: read every question WITH its answer,
--     approve drafts, correct them, retire them, write new ones, and see the questions students reported.
-- The right answers never leave the database before a question is answered: no page reads tp_questions.
-- A question is shown to students only when its status is 'live'. New questions (the weekly batch too) arrive as 'draft'.

-- ===== 1. TABLES =====
create table if not exists public.tp_reviewers (
  profile_id uuid not null references public.profiles(id) on delete cascade,
  subject text not null default 'english' check (subject in ('english')),
  added_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  primary key (profile_id, subject)
);

create table if not exists public.tp_questions (
  id bigint generated always as identity primary key,
  exam text not null default 'term' check (exam in ('term')),            -- more exams are added here later
  subject text not null default 'english' check (subject in ('english')),
  grade int not null check (grade between 5 and 11),
  term int not null check (term between 1 and 4),
  topic text not null check (char_length(topic) between 2 and 80),
  prompt text not null check (char_length(prompt) between 3 and 600),
  options jsonb not null check (jsonb_typeof(options) = 'array' and jsonb_array_length(options) between 2 and 5),
  answer int not null check (answer >= 0),                               -- place of the right option, counted from 0
  explanation text check (char_length(explanation) <= 800),
  status text not null default 'draft' check (status in ('draft', 'live', 'retired')),
  source text not null default 'teacher' check (source in ('ai', 'teacher')),
  import_key text unique,                                                -- stops a batch from being added twice
  created_by uuid references public.profiles(id) on delete set null,
  checked_by uuid references public.profiles(id) on delete set null,
  checked_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint tp_answer_in_options check (answer < jsonb_array_length(options))
);
create index if not exists tp_questions_pick on public.tp_questions (subject, grade, term, status, topic);

-- one practice round
create table if not exists public.tp_sessions (
  id bigint generated always as identity primary key,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  student_id uuid references public.students(id) on delete set null,
  exam text not null default 'term',
  subject text not null default 'english',
  grade int not null,
  term int not null,
  topic text,                                                            -- null = mixed practice
  question_ids bigint[] not null,
  total int not null,
  answered int not null default 0,
  correct int not null default 0,
  started_at timestamptz not null default now(),
  finished_at timestamptz
);
create index if not exists tp_sessions_mine on public.tp_sessions (profile_id, started_at desc);

create table if not exists public.tp_answers (
  session_id bigint not null references public.tp_sessions(id) on delete cascade,
  question_id bigint not null references public.tp_questions(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  pick int not null,
  correct boolean not null,
  answered_at timestamptz not null default now(),
  primary key (session_id, question_id)
);
create index if not exists tp_answers_mine on public.tp_answers (profile_id, question_id);

-- "something is wrong with this question": one per person and question
create table if not exists public.tp_reports (
  id bigint generated always as identity primary key,
  question_id bigint not null references public.tp_questions(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  note text check (char_length(note) <= 300),
  closed_at timestamptz,
  closed_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  unique (question_id, profile_id)
);

-- ===== 2. HELPERS =====
create or replace function public.tp_can_review(p_subject text default 'english')
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or exists (select 1 from public.tp_reviewers r join public.profiles p on p.id = r.profile_id
    where r.profile_id = (select auth.uid()) and r.subject = coalesce(p_subject, 'english') and p.role in ('teacher', 'admin'));
$$;
-- the logged-in pupil: school record, class and grade (nothing for staff)
create or replace function public.tp_me()
returns table (student_id uuid, class_name text, grade int)
language sql stable security definer set search_path = '' as $$
  select s.id, c.name, c.grade from public.students s left join public.classes c on c.id = s.current_class_id
   where s.profile_id = (select auth.uid()) and s.status = 'studying' limit 1;
$$;
revoke all on function public.tp_can_review(text), public.tp_me() from public, anon;
grant execute on function public.tp_can_review(text), public.tp_me() to authenticated;

-- ===== 3. RULES (RLS): pages read nothing from these tables except the reviewers list; the rest goes through functions =====
alter table public.tp_reviewers enable row level security;
alter table public.tp_questions enable row level security;
alter table public.tp_sessions enable row level security;
alter table public.tp_answers enable row level security;
alter table public.tp_reports enable row level security;
revoke all on public.tp_reviewers, public.tp_questions, public.tp_sessions, public.tp_answers, public.tp_reports from anon, authenticated;
grant select, insert, delete on public.tp_reviewers to authenticated;

drop policy if exists "tp reviewers: members see" on public.tp_reviewers;
create policy "tp reviewers: members see" on public.tp_reviewers for select to authenticated using (public.is_member());
drop policy if exists "tp reviewers: admin adds" on public.tp_reviewers;
create policy "tp reviewers: admin adds" on public.tp_reviewers for insert to authenticated
  with check (public.is_admin() and exists (select 1 from public.profiles p where p.id = profile_id and p.role in ('teacher', 'admin')));
drop policy if exists "tp reviewers: admin removes" on public.tp_reviewers;
create policy "tp reviewers: admin removes" on public.tp_reviewers for delete to authenticated using (public.is_admin());

-- ===== 4. PRACTICE =====
-- which grades and terms have questions ready
create or replace function public.tp_overview(p_subject text default 'english')
returns table (grade int, term int, topics int, questions int)
language sql stable security definer set search_path = '' as $$
  select q.grade, q.term, count(distinct q.topic)::int, count(*)::int from public.tp_questions q
   where public.is_member() and q.status = 'live' and q.subject = coalesce(p_subject, 'english')
   group by q.grade, q.term order by q.grade, q.term;
$$;

-- topics of one grade and term, with my own numbers
create or replace function public.tp_topics(p_grade int, p_term int, p_subject text default 'english')
returns table (topic text, questions int, rounds int, best int, answered int, right_n int)
language sql stable security definer set search_path = '' as $$
  with q as (select id, topic from public.tp_questions
              where public.is_member() and status = 'live' and subject = coalesce(p_subject, 'english') and grade = p_grade and term = p_term),
       a as (select q.topic, count(distinct an.question_id)::int as answered,
                    count(distinct an.question_id) filter (where an.correct)::int as right_n
               from q join public.tp_answers an on an.question_id = q.id and an.profile_id = (select auth.uid()) group by q.topic),
       s as (select topic, count(*)::int as rounds, max(round(correct * 100.0 / nullif(total, 0)))::int as best
               from public.tp_sessions where profile_id = (select auth.uid()) and finished_at is not null
                and subject = coalesce(p_subject, 'english') and grade = p_grade and term = p_term and topic is not null group by topic)
  select t.topic, t.n, coalesce(s.rounds, 0), s.best, coalesce(a.answered, 0), coalesce(a.right_n, 0)
    from (select topic, count(*)::int as n from q group by topic) t
    left join a on a.topic = t.topic left join s on s.topic = t.topic
   order by t.topic;
$$;

-- start a round: up to p_n questions (3 to 20), the ones I have not yet answered right come first. Answers stay here.
create or replace function public.tp_start(p_grade int, p_term int, p_topic text default null, p_n int default 10, p_subject text default 'english')
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); ids bigint[]; sid bigint; n int := least(greatest(coalesce(p_n, 10), 3), 20);
        subj text := coalesce(p_subject, 'english'); tpc text := nullif(trim(coalesce(p_topic, '')), '');
begin
  if not public.is_member() then raise exception 'only members can practise'; end if;
  if (select count(*) from public.tp_sessions where profile_id = me and started_at > now() - interval '1 hour') >= 40 then
    raise exception 'too many rounds in one hour';
  end if;
  select array_agg(x.id) into ids from (
    select q.id from public.tp_questions q
     where q.status = 'live' and q.subject = subj and q.grade = p_grade and q.term = p_term and (tpc is null or q.topic = tpc)
     order by exists (select 1 from public.tp_answers a where a.question_id = q.id and a.profile_id = me and a.correct), random()
     limit n) x;
  if ids is null then raise exception 'no questions here yet'; end if;
  insert into public.tp_sessions (profile_id, student_id, subject, grade, term, topic, question_ids, total)
  values (me, (select student_id from public.tp_me()), subj, p_grade, p_term, tpc, ids, array_length(ids, 1))
  returning id into sid;
  return jsonb_build_object('session', sid, 'questions', (
    select jsonb_agg(jsonb_build_object('id', q.id, 'topic', q.topic, 'prompt', q.prompt, 'options', q.options) order by u.ord)
      from unnest(ids) with ordinality u(id, ord) join public.tp_questions q on q.id = u.id));
end $$;

-- answer one question: says whether it was right, which option is right, and why. One answer per question.
create or replace function public.tp_answer(p_session bigint, p_question bigint, p_pick int)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); s public.tp_sessions; q public.tp_questions; a public.tp_answers; ok boolean;
begin
  select * into s from public.tp_sessions where id = p_session and profile_id = me for update;
  if not found then raise exception 'not your round'; end if;
  if not (p_question = any (s.question_ids)) then raise exception 'this question is not in the round'; end if;
  select * into q from public.tp_questions where id = p_question;
  if not found then raise exception 'this question is not in the round'; end if;
  select * into a from public.tp_answers where session_id = p_session and question_id = p_question;
  if not found then
    if p_pick is null or p_pick < 0 or p_pick >= jsonb_array_length(q.options) then raise exception 'choose one of the options'; end if;
    ok := p_pick = q.answer;
    insert into public.tp_answers (session_id, question_id, profile_id, pick, correct) values (p_session, p_question, me, p_pick, ok);
    update public.tp_sessions set answered = answered + 1, correct = correct + ok::int,
      finished_at = case when answered + 1 >= total then now() else finished_at end
     where id = p_session returning * into s;
  else
    ok := a.correct;   -- asked twice (a slow phone): the first answer stands
  end if;
  return jsonb_build_object('correct', ok, 'answer', q.answer, 'explanation', q.explanation,
    'answered', s.answered, 'score', s.correct, 'total', s.total, 'done', s.finished_at is not null);
end $$;

-- my rounds, newest first
create or replace function public.tp_my_sessions()
returns table (id bigint, subject text, grade int, term int, topic text, total int, answered int, correct int, started_at timestamptz, finished_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select s.id, s.subject, s.grade, s.term, s.topic, s.total, s.answered, s.correct, s.started_at, s.finished_at
    from public.tp_sessions s where s.profile_id = (select auth.uid()) and s.answered > 0 order by s.started_at desc limit 60;
$$;

-- one of my rounds again: only the questions I answered, with my pick, the right option and the explanation
create or replace function public.tp_session(p_session bigint)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', s.id, 'grade', s.grade, 'term', s.term, 'topic', s.topic, 'total', s.total, 'correct', s.correct,
    'answered', s.answered, 'started_at', s.started_at, 'finished_at', s.finished_at, 'items', coalesce((
      select jsonb_agg(jsonb_build_object('id', q.id, 'topic', q.topic, 'prompt', q.prompt, 'options', q.options, 'pick', a.pick,
               'correct', a.correct, 'answer', q.answer, 'explanation', q.explanation) order by u.ord)
        from unnest(s.question_ids) with ordinality u(id, ord)
        join public.tp_answers a on a.session_id = s.id and a.question_id = u.id
        join public.tp_questions q on q.id = u.id), '[]'::jsonb))
    from public.tp_sessions s where s.id = p_session and s.profile_id = (select auth.uid());
$$;

-- my numbers by topic (every grade I practised): the page shows the weakest first
create or replace function public.tp_my_topics()
returns table (subject text, grade int, term int, topic text, answered int, right_n int)
language sql stable security definer set search_path = '' as $$
  select q.subject, q.grade, q.term, q.topic, count(*)::int, count(*) filter (where a.correct)::int
    from public.tp_answers a join public.tp_questions q on q.id = a.question_id
   where a.profile_id = (select auth.uid()) group by q.subject, q.grade, q.term, q.topic;
$$;

-- report a question I have answered (wrong key, typo, two right options ...). Once per question.
create or replace function public.tp_report(p_question bigint, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.tp_answers where question_id = p_question and profile_id = (select auth.uid())) then
    raise exception 'answer the question first';
  end if;
  insert into public.tp_reports (question_id, profile_id, note)
  values (p_question, (select auth.uid()), nullif(trim(left(coalesce(p_note, ''), 300)), ''))
  on conflict (question_id, profile_id) do nothing;
end $$;

-- ===== 5. REVIEW (reviewers and admins) =====
create or replace function public.tp_review_counts(p_subject text default 'english')
returns table (drafts int, live int, retired int, reports int)
language sql stable security definer set search_path = '' as $$
  select count(*) filter (where q.status = 'draft')::int, count(*) filter (where q.status = 'live')::int,
         count(*) filter (where q.status = 'retired')::int,
         (select count(*)::int from public.tp_reports r join public.tp_questions x on x.id = r.question_id
           where r.closed_at is null and x.subject = coalesce(p_subject, 'english'))
    from public.tp_questions q where public.tp_can_review(p_subject) and q.subject = coalesce(p_subject, 'english');
$$;

create or replace function public.tp_review_list(p_status text default 'draft', p_grade int default null, p_term int default null, p_subject text default 'english')
returns table (id bigint, grade int, term int, topic text, prompt text, options jsonb, answer int, explanation text, status text,
               source text, checked_at timestamptz, updated_at timestamptz, times int, right_n int, open_reports int)
language sql stable security definer set search_path = '' as $$
  select q.id, q.grade, q.term, q.topic, q.prompt, q.options, q.answer, q.explanation, q.status, q.source, q.checked_at, q.updated_at,
         (select count(*)::int from public.tp_answers a where a.question_id = q.id),
         (select count(*)::int from public.tp_answers a where a.question_id = q.id and a.correct),
         (select count(*)::int from public.tp_reports r where r.question_id = q.id and r.closed_at is null)
    from public.tp_questions q
   where public.tp_can_review(p_subject) and q.subject = coalesce(p_subject, 'english')
     and (p_status is null or q.status = p_status) and (p_grade is null or q.grade = p_grade) and (p_term is null or q.term = p_term)
   order by q.grade, q.term, q.topic, q.id limit 500;
$$;

-- approve (draft or retired → live), retire (→ retired), draft (→ draft) for several questions at once
create or replace function public.tp_review_set(p_ids bigint[], p_action text)
returns int language plpgsql security definer set search_path = '' as $$
declare n int; st text := case p_action when 'approve' then 'live' when 'retire' then 'retired' when 'draft' then 'draft' end;
begin
  if not public.tp_can_review() then raise exception 'only reviewers can do this'; end if;
  if st is null then raise exception 'unknown action'; end if;
  if p_ids is null or array_length(p_ids, 1) is null or array_length(p_ids, 1) > 200 then raise exception 'choose 1 to 200 questions'; end if;
  update public.tp_questions set status = st, updated_at = now(),
    checked_by = case when st = 'live' then (select auth.uid()) else checked_by end,
    checked_at = case when st = 'live' then now() else checked_at end
   where id = any (p_ids) and status <> st;
  get diagnostics n = row_count;
  return n;
end $$;

-- write a new question (p_id null: saved as a draft) or correct one (its status stays)
create or replace function public.tp_review_save(p_id bigint, p_grade int, p_term int, p_topic text, p_prompt text, p_options jsonb,
                                                 p_answer int, p_explanation text default null, p_subject text default 'english')
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint; opts jsonb;
begin
  if not public.tp_can_review(p_subject) then raise exception 'only reviewers can do this'; end if;
  if jsonb_typeof(p_options) <> 'array' then raise exception 'options must be a list'; end if;
  select jsonb_agg(trim(x)) into opts from jsonb_array_elements_text(p_options) x where trim(x) <> '';
  if opts is null or jsonb_array_length(opts) < 2 or jsonb_array_length(opts) <> jsonb_array_length(p_options) then
    raise exception 'fill in every option (at least 2)';
  end if;
  if (select count(distinct lower(x)) from jsonb_array_elements_text(opts) x) <> jsonb_array_length(opts) then raise exception 'two options are the same'; end if;
  if p_answer is null or p_answer < 0 or p_answer >= jsonb_array_length(opts) then raise exception 'mark the right option'; end if;
  if p_id is null then
    insert into public.tp_questions (subject, grade, term, topic, prompt, options, answer, explanation, source, created_by)
    values (coalesce(p_subject, 'english'), p_grade, p_term, trim(p_topic), trim(p_prompt), opts, p_answer,
            nullif(trim(coalesce(p_explanation, '')), ''), 'teacher', (select auth.uid()))
    returning id into rid;
  else
    update public.tp_questions set grade = p_grade, term = p_term, topic = trim(p_topic), prompt = trim(p_prompt), options = opts,
      answer = p_answer, explanation = nullif(trim(coalesce(p_explanation, '')), ''), updated_at = now()
     where id = p_id and subject = coalesce(p_subject, 'english') returning id into rid;
    if rid is null then raise exception 'not found'; end if;
  end if;
  return rid;
end $$;

-- open reports, with the question; closing one keeps the question as it is (correct or retire it first if needed)
create or replace function public.tp_reports_list(p_subject text default 'english')
returns table (id bigint, question_id bigint, note text, created_at timestamptz, reporter text)
language sql stable security definer set search_path = '' as $$
  select r.id, r.question_id, r.note, r.created_at, p.full_name
    from public.tp_reports r join public.tp_questions q on q.id = r.question_id left join public.profiles p on p.id = r.profile_id
   where public.tp_can_review(p_subject) and r.closed_at is null and q.subject = coalesce(p_subject, 'english')
   order by r.created_at limit 300;
$$;
create or replace function public.tp_reports_close(p_question bigint)
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not public.tp_can_review() then raise exception 'only reviewers can do this'; end if;
  update public.tp_reports set closed_at = now(), closed_by = (select auth.uid()) where question_id = p_question and closed_at is null;
  get diagnostics n = row_count;
  return n;
end $$;

revoke all on function public.tp_overview(text), public.tp_topics(int, int, text), public.tp_start(int, int, text, int, text),
  public.tp_answer(bigint, bigint, int), public.tp_my_sessions(), public.tp_session(bigint), public.tp_my_topics(),
  public.tp_report(bigint, text), public.tp_review_counts(text), public.tp_review_list(text, int, int, text),
  public.tp_review_set(bigint[], text), public.tp_review_save(bigint, int, int, text, text, jsonb, int, text, text),
  public.tp_reports_list(text), public.tp_reports_close(bigint) from public, anon;
grant execute on function public.tp_overview(text), public.tp_topics(int, int, text), public.tp_start(int, int, text, int, text),
  public.tp_answer(bigint, bigint, int), public.tp_my_sessions(), public.tp_session(bigint), public.tp_my_topics(),
  public.tp_report(bigint, text), public.tp_review_counts(text), public.tp_review_list(text, int, int, text),
  public.tp_review_set(bigint[], text), public.tp_review_save(bigint, int, int, text, text, jsonb, int, text, text),
  public.tp_reports_list(text), public.tp_reports_close(bigint) to authenticated;
