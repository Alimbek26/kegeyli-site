-- 43: school psychologist in the portal (psych.html). Safe to run twice. Needs 01, 03 (is_member), 06 (students,
-- classes), 20 (notifications).
-- Who does what:
--   psychologist (a TEACHER account added by the admin, table psy_staff): open time slots, see who booked a talk,
--     answer the question box, keep private notes, make surveys and read their results;
--   students: book a free slot, cancel their own booking, send a question (with or without their name),
--     answer open surveys once;
--   the admin: names the psychologist and sees only totals (psy_stats), never names, notes or answers.
-- Private notes are read ONLY by the psychologist who wrote them (not by the admin, not by another psychologist).
-- Telegram notices never carry a student's name or what they wrote: only "new booking", "new question" and a time.
-- Note for the owner: anyone with the Supabase dashboard (SQL Editor) can read every table. The portal rules below
-- protect the data from portal users, not from the database owner.

-- ===== 1. TABLES =====
create table if not exists public.psy_staff (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  room text check (char_length(room) <= 80),                  -- where to find the psychologist
  about text check (char_length(about) <= 600),               -- a short hello shown to students
  added_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);

-- a time when a student can come and talk; one slot = one student
create table if not exists public.psy_slots (
  id bigint generated always as identity primary key,
  psy_id uuid not null references public.profiles(id) on delete cascade,
  starts_at timestamptz not null,
  minutes int not null default 30 check (minutes between 10 and 120),
  place text check (char_length(place) <= 80),
  status text not null default 'open' check (status in ('open', 'booked', 'done', 'missed', 'cancelled')),
  student_profile uuid references public.profiles(id) on delete set null,
  student_id uuid references public.students(id) on delete set null,
  student_name text check (char_length(student_name) <= 120),
  student_class text check (char_length(student_class) <= 20),
  topic text check (char_length(topic) <= 300),               -- optional, written by the student
  booked_at timestamptz,
  cancel_note text check (char_length(cancel_note) <= 300),
  created_at timestamptz not null default now()
);
create index if not exists psy_slots_time on public.psy_slots (starts_at);
create index if not exists psy_slots_student on public.psy_slots (student_profile);
create unique index if not exists psy_slots_unique on public.psy_slots (psy_id, starts_at) where status <> 'cancelled';

-- question box. Who asked is kept apart (psy_question_owner, nobody in the portal can read it) so the student can
-- see the answer and get a notice. When the student chooses to show their name, it is copied into asker_name.
create table if not exists public.psy_questions (
  id bigint generated always as identity primary key,
  body text not null check (char_length(trim(body)) between 5 and 2000),
  asker_name text check (char_length(asker_name) <= 120),     -- null = anonymous
  asker_class text check (char_length(asker_class) <= 20),    -- only when the name is shown
  answer text check (char_length(answer) <= 3000),
  answered_by uuid references public.profiles(id) on delete set null,
  answered_at timestamptz,
  status text not null default 'new' check (status in ('new', 'answered', 'hidden')),
  created_on date not null default ((now() at time zone 'Asia/Tashkent')::date)   -- day only: the hour could give a name away
);
create table if not exists public.psy_question_owner (
  question_id bigint primary key references public.psy_questions(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  seen_answer boolean not null default false
);
create index if not exists psy_question_owner_p on public.psy_question_owner (profile_id);

-- private notes: one row per talk or observation, about a pupil from the school records
create table if not exists public.psy_notes (
  id bigint generated always as identity primary key,
  psy_id uuid not null references public.profiles(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  student_name text,                                          -- filled by the database
  student_class text,
  slot_id bigint references public.psy_slots(id) on delete set null,
  noted_on date not null default ((now() at time zone 'Asia/Tashkent')::date),
  topic text check (char_length(topic) <= 120),
  body text not null check (char_length(trim(body)) between 1 and 8000),
  follow_up date,                                             -- "see again on"
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists psy_notes_student on public.psy_notes (psy_id, student_id);

-- surveys: questions = [{"q": "...", "t": "scale" | "choice" | "text", "o": ["...", ...]}]
create table if not exists public.psy_surveys (
  id bigint generated always as identity primary key,
  created_by uuid references public.profiles(id) on delete set null,
  title text not null check (char_length(trim(title)) between 3 and 160),
  intro text check (char_length(intro) <= 1000),
  questions jsonb not null default '[]'::jsonb check (jsonb_typeof(questions) = 'array' and jsonb_array_length(questions) <= 40),
  grades int[] not null default '{}',                         -- empty = every grade
  anonymous boolean not null default true,
  status text not null default 'draft' check (status in ('draft', 'open', 'closed')),
  closes_on date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create table if not exists public.psy_answers (
  id bigint generated always as identity primary key,
  survey_id bigint not null references public.psy_surveys(id) on delete cascade,
  class_name text,
  grade int,
  student_id uuid references public.students(id) on delete set null,   -- only in surveys that are not anonymous
  student_name text,
  answers jsonb not null,
  created_on date not null default ((now() at time zone 'Asia/Tashkent')::date)
);
create index if not exists psy_answers_survey on public.psy_answers (survey_id);
-- who has answered (to allow one answer each). Kept apart from the answers, with no time, so they cannot be matched.
create table if not exists public.psy_answered (
  survey_id bigint not null references public.psy_surveys(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  primary key (survey_id, profile_id)
);

-- ===== 2. HELPERS =====
create or replace function public.psy_today()
returns date language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;

-- the psychologist: a teacher account in psy_staff. Admin accounts are never psychologists, so the admin cannot read notes.
create or replace function public.psy_is_psy()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.psy_staff s join public.profiles p on p.id = s.profile_id
    where s.profile_id = (select auth.uid()) and p.role = 'teacher');
$$;
-- the logged-in pupil: school record, name, class, grade (nothing for teachers)
create or replace function public.psy_me()
returns table (student_id uuid, full_name text, class_name text, grade int)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name, c.grade from public.students s left join public.classes c on c.id = s.current_class_id
   where s.profile_id = (select auth.uid()) and s.status = 'studying' limit 1;
$$;
revoke all on function public.psy_is_psy(), public.psy_me() from public, anon;
grant execute on function public.psy_is_psy(), public.psy_me() to authenticated;
grant execute on function public.psy_today() to authenticated;

-- ===== 3. RULES (RLS) =====
alter table public.psy_staff enable row level security;
alter table public.psy_slots enable row level security;
alter table public.psy_questions enable row level security;
alter table public.psy_question_owner enable row level security;
alter table public.psy_notes enable row level security;
alter table public.psy_surveys enable row level security;
alter table public.psy_answers enable row level security;
alter table public.psy_answered enable row level security;
revoke all on public.psy_staff, public.psy_slots, public.psy_questions, public.psy_question_owner, public.psy_notes,
  public.psy_surveys, public.psy_answers, public.psy_answered from anon, authenticated;
grant select, insert, delete on public.psy_staff to authenticated;
grant update (room, about) on public.psy_staff to authenticated;
grant select on public.psy_slots, public.psy_questions, public.psy_answers to authenticated;
grant select, insert, update, delete on public.psy_notes, public.psy_surveys to authenticated;
-- psy_question_owner and psy_answered: no grants at all, only the functions below use them

drop policy if exists "psy staff: members see" on public.psy_staff;
create policy "psy staff: members see" on public.psy_staff for select to authenticated using (public.is_member());
drop policy if exists "psy staff: admin adds" on public.psy_staff;
create policy "psy staff: admin adds" on public.psy_staff for insert to authenticated
  with check (public.is_admin() and exists (select 1 from public.profiles p where p.id = profile_id and p.role = 'teacher'));
drop policy if exists "psy staff: admin removes" on public.psy_staff;
create policy "psy staff: admin removes" on public.psy_staff for delete to authenticated using (public.is_admin());
drop policy if exists "psy staff: own card" on public.psy_staff;
create policy "psy staff: own card" on public.psy_staff for update to authenticated
  using (profile_id = (select auth.uid())) with check (profile_id = (select auth.uid()));

drop policy if exists "psy slots: psychologist" on public.psy_slots;
create policy "psy slots: psychologist" on public.psy_slots for select to authenticated using (public.psy_is_psy());
drop policy if exists "psy questions: psychologist" on public.psy_questions;
create policy "psy questions: psychologist" on public.psy_questions for select to authenticated using (public.psy_is_psy());
drop policy if exists "psy answers: psychologist" on public.psy_answers;
create policy "psy answers: psychologist" on public.psy_answers for select to authenticated using (public.psy_is_psy());

drop policy if exists "psy notes: only the writer" on public.psy_notes;
create policy "psy notes: only the writer" on public.psy_notes for all to authenticated
  using (public.psy_is_psy() and psy_id = (select auth.uid()))
  with check (public.psy_is_psy() and psy_id = (select auth.uid()));

drop policy if exists "psy surveys: psychologist" on public.psy_surveys;
create policy "psy surveys: psychologist" on public.psy_surveys for all to authenticated
  using (public.psy_is_psy()) with check (public.psy_is_psy());

-- notes: the writer is always the person logged in; the pupil's name and class are copied from the records
create or replace function public.psy_notes_touch()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' then new.psy_id := (select auth.uid()); new.created_at := now();
  else new.psy_id := old.psy_id; new.created_at := old.created_at; end if;
  new.updated_at := now();
  if tg_op = 'INSERT' or new.student_id is distinct from old.student_id then
    select s.full_name, c.name into new.student_name, new.student_class
      from public.students s left join public.classes c on c.id = s.current_class_id where s.id = new.student_id;
  end if;
  return new;
end $$;
drop trigger if exists psy_notes_touch on public.psy_notes;
create trigger psy_notes_touch before insert or update on public.psy_notes for each row execute function public.psy_notes_touch();

-- surveys: check the questions; once someone has answered, the questions cannot change (results would not match)
create or replace function public.psy_surveys_touch()
returns trigger language plpgsql security definer set search_path = '' as $$
declare q jsonb;
begin
  if tg_op = 'INSERT' then new.created_by := (select auth.uid()); new.created_at := now(); end if;
  new.updated_at := now();
  new.title := trim(new.title);
  for q in select * from jsonb_array_elements(new.questions) loop
    if jsonb_typeof(q) <> 'object' or char_length(trim(coalesce(q->>'q', ''))) not between 1 and 300
       or coalesce(q->>'t', '') not in ('scale', 'choice', 'text') then
      raise exception 'each question needs a text and a type';
    end if;
    if q->>'t' = 'choice' and (jsonb_typeof(q->'o') <> 'array' or jsonb_array_length(q->'o') not between 2 and 10) then
      raise exception 'a choice question needs 2 to 10 options';
    end if;
  end loop;
  if new.status = 'open' and jsonb_array_length(new.questions) = 0 then raise exception 'add at least one question'; end if;
  if tg_op = 'UPDATE' and (new.questions is distinct from old.questions or new.anonymous is distinct from old.anonymous)
     and exists (select 1 from public.psy_answers where survey_id = old.id) then
    raise exception 'the survey already has answers: make a copy to change the questions';
  end if;
  return new;
end $$;
drop trigger if exists psy_surveys_touch on public.psy_surveys;
create trigger psy_surveys_touch before insert or update on public.psy_surveys for each row execute function public.psy_surveys_touch();

-- notices to every psychologist. Never with a student's name or what they wrote.
create or replace function public.psy_tell_staff(p_kind text, p_title text, p_body text, p_link text)
returns void language sql security definer set search_path = '' as $$
  insert into public.notifications (user_id, kind, title, body, link)
  select x.id, p_kind, p_title, p_body, p_link
    from (select profile_id as id from public.psy_staff) x;
$$;
revoke all on function public.psy_tell_staff(text, text, text, text) from public, anon, authenticated;

-- ===== 4. TALKS: slots and bookings =====
-- the psychologist opens slots: one time, or the same time on several weeks (p_weeks = 1..12)
create or replace function public.psy_slot_add(p_starts timestamptz, p_minutes int default 30, p_place text default null, p_weeks int default 1)
returns int language plpgsql security definer set search_path = '' as $$
declare i int; n int := 0;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if p_starts is null or p_starts < now() then raise exception 'the time is in the past'; end if;
  if coalesce(p_weeks, 1) not between 1 and 12 then raise exception 'weeks: 1 to 12'; end if;
  for i in 0 .. coalesce(p_weeks, 1) - 1 loop
    insert into public.psy_slots (psy_id, starts_at, minutes, place)
    values ((select auth.uid()), p_starts + make_interval(weeks => i), coalesce(p_minutes, 30), nullif(trim(coalesce(p_place, '')), ''))
    on conflict do nothing;
    if found then n := n + 1; end if;
  end loop;
  return n;
end $$;

-- free slots for students (no names, only the psychologist's own slots in the future)
create or replace function public.psy_open_slots()
returns table (id bigint, psy_id uuid, starts_at timestamptz, minutes int, place text)
language sql stable security definer set search_path = '' as $$
  select s.id, s.psy_id, s.starts_at, s.minutes, s.place from public.psy_slots s
   where public.is_member() and s.status = 'open' and s.starts_at > now() + interval '30 minutes'
     and s.starts_at < now() + interval '60 days'
     and exists (select 1 from public.psy_staff st where st.profile_id = s.psy_id)   -- a removed psychologist's times disappear
   order by s.starts_at;
$$;

-- a student's own bookings (upcoming and past)
create or replace function public.psy_my_talks()
returns table (id bigint, psy_id uuid, starts_at timestamptz, minutes int, place text, status text, topic text, cancel_note text)
language sql stable security definer set search_path = '' as $$
  select s.id, s.psy_id, s.starts_at, s.minutes, s.place, s.status, s.topic, s.cancel_note from public.psy_slots s
   where s.student_profile = (select auth.uid()) order by s.starts_at desc limit 50;
$$;

create or replace function public.psy_book(p_slot bigint, p_topic text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.psy_slots; me record;
begin
  select * into me from public.psy_me();
  if me.student_id is null then raise exception 'only students can book a talk'; end if;
  if (select count(*) from public.psy_slots where student_profile = (select auth.uid()) and status = 'booked' and starts_at > now()) >= 2 then
    raise exception 'you can have at most 2 upcoming talks';
  end if;
  select * into s from public.psy_slots where id = p_slot for update;
  if not found or s.status <> 'open' or s.starts_at <= now() + interval '30 minutes'
     or not exists (select 1 from public.psy_staff where profile_id = s.psy_id) then raise exception 'this time is not free any more'; end if;
  update public.psy_slots set status = 'booked', student_profile = (select auth.uid()), student_id = me.student_id,
    student_name = me.full_name, student_class = me.class_name, topic = nullif(trim(coalesce(p_topic, '')), ''), booked_at = now(), cancel_note = null
   where id = p_slot;
  insert into public.notifications (user_id, kind, title, body, link)
  values (s.psy_id, 'psy_booked', to_char(s.starts_at at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI'), null, 'psych.html#talks');
end $$;

-- cancel: the student (their own, until the talk starts; the slot opens again) or the psychologist (with a reason)
create or replace function public.psy_cancel(p_slot bigint, p_note text default null, p_reopen boolean default true)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.psy_slots; psy boolean := public.psy_is_psy();
begin
  select * into s from public.psy_slots where id = p_slot for update;
  if not found then raise exception 'not found'; end if;
  if s.student_profile = (select auth.uid()) and not psy then
    if s.status <> 'booked' or s.starts_at <= now() then raise exception 'this talk cannot be cancelled now'; end if;
    update public.psy_slots set status = case when s.starts_at > now() + interval '30 minutes' then 'open' else 'cancelled' end,
      student_profile = null, student_id = null, student_name = null, student_class = null, topic = null, booked_at = null
     where id = p_slot;
    insert into public.notifications (user_id, kind, title, body, link)
    values (s.psy_id, 'psy_cancelled', to_char(s.starts_at at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI'), null, 'psych.html#talks');
  elsif psy then
    if s.status not in ('open', 'booked') then raise exception 'this talk is already closed'; end if;
    if s.status = 'booked' then
      insert into public.notifications (user_id, kind, title, body, link)
      values (s.student_profile, 'psy_cancelled', to_char(s.starts_at at time zone 'Asia/Tashkent', 'DD.MM.YYYY HH24:MI'),
              nullif(trim(coalesce(p_note, '')), ''), 'psych.html#mine');
    end if;
    if s.status = 'booked' and p_reopen and s.starts_at > now() + interval '30 minutes' then
      -- the student keeps a "cancelled" line in their list; a new open slot takes the same time
      update public.psy_slots set status = 'cancelled', cancel_note = nullif(trim(coalesce(p_note, '')), '') where id = p_slot;
      insert into public.psy_slots (psy_id, starts_at, minutes, place) values (s.psy_id, s.starts_at, s.minutes, s.place) on conflict do nothing;
    else
      update public.psy_slots set status = 'cancelled', cancel_note = nullif(trim(coalesce(p_note, '')), '') where id = p_slot;
    end if;
  else
    raise exception 'not your talk';
  end if;
end $$;

-- after the time: took place / did not come. An open slot in the past can be deleted.
create or replace function public.psy_slot_set(p_slot bigint, p_status text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if p_status = 'delete' then
    delete from public.psy_slots where id = p_slot and status = 'open';
    if not found then raise exception 'only a free time can be deleted'; end if;
    return;
  end if;
  if p_status not in ('done', 'missed', 'booked') then raise exception 'unknown status'; end if;
  update public.psy_slots set status = p_status where id = p_slot and status in ('booked', 'done', 'missed')
     and (p_status = 'booked' or starts_at <= now());
  if not found then raise exception 'mark a talk only after its time, and only when somebody booked it'; end if;
end $$;

-- ===== 5. QUESTION BOX =====
create or replace function public.psy_ask(p_body text, p_show_name boolean default false)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me record; new_id bigint; nm text; cl text;
begin
  if not public.is_member() then raise exception 'members only'; end if;
  if (select count(*) from public.psy_question_owner o join public.psy_questions q on q.id = o.question_id
       where o.profile_id = (select auth.uid()) and q.created_on = public.psy_today()) >= 5 then
    raise exception 'at most 5 questions a day';
  end if;
  if p_show_name then
    select * into me from public.psy_me();
    nm := coalesce(me.full_name, (select full_name from public.profiles where id = (select auth.uid())));
    cl := me.class_name;
  end if;
  insert into public.psy_questions (body, asker_name, asker_class) values (trim(p_body), nm, cl) returning id into new_id;
  insert into public.psy_question_owner (question_id, profile_id) values (new_id, (select auth.uid()));
  perform public.psy_tell_staff('psy_question', '#' || new_id, null, 'psych.html#box');
  return new_id;
end $$;

create or replace function public.psy_my_questions()
returns table (id bigint, body text, named boolean, answer text, answered_at timestamptz, status text, created_on date, seen boolean)
language sql stable security definer set search_path = '' as $$
  select q.id, q.body, q.asker_name is not null, case when q.status = 'answered' then q.answer end, q.answered_at,
         case when q.status = 'hidden' then 'new' else q.status end, q.created_on, o.seen_answer
    from public.psy_question_owner o join public.psy_questions q on q.id = o.question_id
   where o.profile_id = (select auth.uid()) order by q.id desc limit 100;
$$;
create or replace function public.psy_seen()
returns void language sql security definer set search_path = '' as $$
  update public.psy_question_owner o set seen_answer = true from public.psy_questions q
   where q.id = o.question_id and o.profile_id = (select auth.uid()) and q.status = 'answered' and not o.seen_answer;
$$;

-- answer (the asker gets a notice, without the text), or hide (spam, rude)
create or replace function public.psy_answer(p_id bigint, p_answer text, p_hide boolean default false)
returns void language plpgsql security definer set search_path = '' as $$
declare who uuid;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  if p_hide then
    update public.psy_questions set status = 'hidden' where id = p_id;
    return;
  end if;
  if char_length(trim(coalesce(p_answer, ''))) < 2 then raise exception 'write an answer'; end if;
  update public.psy_questions set answer = trim(p_answer), answered_by = (select auth.uid()), answered_at = now(), status = 'answered'
   where id = p_id;
  if not found then raise exception 'not found'; end if;
  update public.psy_question_owner set seen_answer = false where question_id = p_id returning profile_id into who;
  if who is not null then
    insert into public.notifications (user_id, kind, title, body, link) values (who, 'psy_answer', '#' || p_id, null, 'psych.html#ask');
  end if;
end $$;

-- ===== 6. SURVEYS =====
-- open surveys for the logged-in student (their grade), not answered yet
create or replace function public.psy_survey_list()
returns table (id bigint, title text, intro text, questions jsonb, anonymous boolean, closes_on date)
language sql stable security definer set search_path = '' as $$
  select v.id, v.title, v.intro, v.questions, v.anonymous, v.closes_on
    from public.psy_surveys v, public.psy_me() me
   where v.status = 'open' and (v.closes_on is null or v.closes_on >= public.psy_today())
     and (cardinality(v.grades) = 0 or me.grade = any (v.grades))
     and not exists (select 1 from public.psy_answered a where a.survey_id = v.id and a.profile_id = (select auth.uid()))
   order by v.id desc;
$$;

create or replace function public.psy_survey_submit(p_survey bigint, p_answers jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare v public.psy_surveys; me record; i int; q jsonb; a jsonb; got int := 0;
begin
  select * into me from public.psy_me();
  if me.student_id is null then raise exception 'only students answer surveys'; end if;
  select * into v from public.psy_surveys where id = p_survey;
  if not found or v.status <> 'open' or (v.closes_on is not null and v.closes_on < public.psy_today())
     or not (cardinality(v.grades) = 0 or me.grade = any (v.grades)) then raise exception 'this survey is not open for you'; end if;
  if jsonb_typeof(p_answers) <> 'array' or jsonb_array_length(p_answers) <> jsonb_array_length(v.questions) then
    raise exception 'answers do not match the questions';
  end if;
  for i in 0 .. jsonb_array_length(v.questions) - 1 loop
    q := v.questions -> i; a := p_answers -> i;
    if a is null or jsonb_typeof(a) = 'null' then continue; end if;   -- a question may be skipped
    if q->>'t' = 'scale' and not (jsonb_typeof(a) = 'number' and (a::text) ~ '^[1-5]$') then
      raise exception 'scale answers are 1 to 5';
    elsif q->>'t' = 'choice' and not (case when jsonb_typeof(a) = 'number' and (a::text) ~ '^\d{1,2}$'
                                        then (a::text)::int < jsonb_array_length(q->'o') else false end) then
      raise exception 'unknown option';
    elsif q->>'t' = 'text' and not (jsonb_typeof(a) = 'string' and char_length(a #>> '{}') <= 1000) then
      raise exception 'text answers: at most 1000 letters';
    end if;
    got := got + 1;
  end loop;
  if got = 0 then raise exception 'answer at least one question'; end if;
  insert into public.psy_answered (survey_id, profile_id) values (p_survey, (select auth.uid()));   -- a second answer fails here
  insert into public.psy_answers (survey_id, class_name, grade, student_id, student_name, answers)
  values (p_survey, me.class_name, me.grade, case when v.anonymous then null else me.student_id end,
          case when v.anonymous then null else me.full_name end, p_answers);
exception when unique_violation then raise exception 'you have already answered this survey';
end $$;

-- open a survey and tell the students of its grades (once)
create or replace function public.psy_survey_open(p_survey bigint)
returns int language plpgsql security definer set search_path = '' as $$
declare v public.psy_surveys; n int;
begin
  if not public.psy_is_psy() then raise exception 'only the psychologist can do this'; end if;
  select * into v from public.psy_surveys where id = p_survey for update;
  if not found then raise exception 'not found'; end if;
  update public.psy_surveys set status = 'open' where id = p_survey;
  if v.status <> 'draft' then return 0; end if;   -- re-opened: no second round of notices
  insert into public.notifications (user_id, kind, title, body, link)
  select s.profile_id, 'psy_survey', v.title, null, 'psych.html#surveys'
    from public.students s join public.classes c on c.id = s.current_class_id
   where s.status = 'studying' and s.profile_id is not null and (cardinality(v.grades) = 0 or c.grade = any (v.grades));
  get diagnostics n = row_count;
  return n;
end $$;

-- ===== 7. PICK A PUPIL (psychologist, for notes) =====
create or replace function public.psy_students(q text)
returns table (id uuid, name text, cls text)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name from public.students s left join public.classes c on c.id = s.current_class_id
   where public.psy_is_psy() and s.status = 'studying' and char_length(trim(q)) >= 2
     and s.search_key like '%' || public.norm_name(q) || '%'
   order by s.full_name limit 20;
$$;

-- ===== 8. TOTALS for the admin and reports (no names, no text) =====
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
    'survey_answers', (select count(*) from public.psy_answers a where a.created_on between f and t)
  ) into r;
  return r;
end $$;

revoke all on function public.psy_slot_add(timestamptz, int, text, int), public.psy_open_slots(), public.psy_my_talks(),
  public.psy_book(bigint, text), public.psy_cancel(bigint, text, boolean), public.psy_slot_set(bigint, text),
  public.psy_ask(text, boolean), public.psy_my_questions(), public.psy_seen(), public.psy_answer(bigint, text, boolean),
  public.psy_survey_list(), public.psy_survey_submit(bigint, jsonb), public.psy_survey_open(bigint),
  public.psy_students(text), public.psy_stats(date, date) from public, anon;
grant execute on function public.psy_slot_add(timestamptz, int, text, int), public.psy_open_slots(), public.psy_my_talks(),
  public.psy_book(bigint, text), public.psy_cancel(bigint, text, boolean), public.psy_slot_set(bigint, text),
  public.psy_ask(text, boolean), public.psy_my_questions(), public.psy_seen(), public.psy_answer(bigint, text, boolean),
  public.psy_survey_list(), public.psy_survey_submit(bigint, jsonb), public.psy_survey_open(bigint),
  public.psy_students(text), public.psy_stats(date, date) to authenticated;
