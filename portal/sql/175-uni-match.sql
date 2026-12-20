-- 175: University match. Claude sorts a student's university applications (sql/27) into safety / match / reach, from the
-- school's OWN university list (sql/96, 97: tests text, IELTS/SAT minimum, languages, scholarship, deadline) and the
-- student's certificates and journal averages. Same people as the essay coach (sql/174): counsellors + admins (ec_can).
-- Needs 174. Replaces ec_month_spent() of 174 (the money limit now counts essays AND matches): re-run 175 after 174.
-- Safe to run twice.
--
-- How it works: the student page tab "Match" (portal/student-match.js) calls the Edge Function essay-coach with
-- {action: "match"}. The function asks um_begin() AS THE USER (rights + limits; it returns um_facts(): grade, certificates,
-- averages, applications with the university's data, NEVER a name), sends that to Claude and saves the answer with
-- um_finish() (service role). Claude only proposes; a person saves a category with um_apply() (one application) and it is
-- written to uni_applications.category like a change in the tracker (guard + audit of sql/27 run as usual).

-- ===== 1. TABLE =====
create table if not exists public.um_runs (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  lang text not null default 'en' check (lang in ('en', 'kaa', 'uz', 'ru')),
  model text not null,
  status text not null default 'working' check (status in ('working', 'done', 'failed')),
  facts jsonb not null,                -- exactly what was sent to Claude (shown on the page)
  result jsonb,
  err text check (char_length(err) <= 500),
  in_tok int not null default 0, out_tok int not null default 0,
  cost numeric not null default 0,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  done_at timestamptz
);
create index if not exists um_runs_student on public.um_runs (student_id, created_at desc);
create index if not exists um_runs_by on public.um_runs (created_by, created_at desc);
alter table public.um_runs enable row level security;
revoke all on public.um_runs from public, anon, authenticated;
grant select, insert, update, delete on public.um_runs to service_role;

-- ===== 2. HELPERS =====
-- one money limit for every Claude counselling check (replaces 174's version)
create or replace function public.ec_month_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  with m as (select (date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent') as t0)
  select coalesce((select sum(cost) from public.ec_reviews, m where created_at >= m.t0), 0)
       + coalesce((select sum(cost) from public.um_runs, m where created_at >= m.t0), 0);
$$;
create or replace function public.um_day_left()
returns int language plpgsql security definer set search_path = '' as $$
declare v_n int;
begin
  update public.um_runs set status = 'failed', err = 'timeout', done_at = now()
   where status = 'working' and created_at < now() - interval '5 minutes';
  select s.day_n - (select count(*) from public.um_runs r where r.created_by = (select auth.uid())
           and r.created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent'))
    into v_n from public.ec_settings s where s.id = 1;
  return greatest(coalesce(v_n, 0), 0);
end $$;

-- what Claude sees about one student: no name, no class letter, no school data beyond what admissions need
create or replace function public.um_facts(p_student uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'grade', (select c.grade from public.students s join public.classes c on c.id = s.current_class_id where s.id = p_student),
    'certificates', coalesce((select jsonb_agg(jsonb_build_object(
        'type', case when x.cert_type ilike '%chet tili%' then 'National foreign-language certificate'
                     when x.cert_type ilike '%milliy sertifikat%' then 'National subject certificate'
                     else x.cert_type end,
        'subject', x.subject, 'level', x.level, 'result', x.result, 'valid_to', x.valid_to) order by x.valid_to desc nulls last)
      from public.student_exam_certificates x
     where x.student_id = p_student and (x.valid_to is null or x.valid_to >= current_date)), '[]'::jsonb),
    'averages', coalesce((select jsonb_agg(jsonb_build_object('subject', a.subject, 'avg10', a.avg10, 'marks', a.n) order by a.avg10 desc)
      from (select j.subject, round(avg(m.grade::numeric * 10.0 / l.max_score), 1) avg10, count(*) n   -- grades are text in pj_marks
              from public.pj_students ps
              join public.pj_marks m on m.piima_student_id = ps.piima_id
              join public.pj_lessons l on l.id = m.lesson_id
              join public.pj_journals j on j.id = l.journal_id
             where ps.student_id = p_student and m.grade ~ '^[0-9]+(\.[0-9]+)?$' and l.max_score > 0
             group by j.subject having count(*) >= 3) a), '[]'::jsonb),
    'applications', coalesce((select jsonb_agg(jsonb_build_object(
        'id', a.id, 'university', u.name, 'country', u.country, 'program', a.program, 'round', a.round, 'intake_year', a.intake_year,
        'stage', a.stage, 'deadline', coalesce(a.deadline, u.deadline), 'now_category', a.category,
        'requirements', jsonb_strip_nulls(jsonb_build_object('tests', u.tests, 'ielts_min', u.ielts_min, 'sat_min', u.sat_min,
          'study_langs', u.study_langs, 'scholarship', u.scholarship, 'scholarship_note', u.scholarship_note,
          'cost_year', u.cost_year, 'cost_currency', u.cost_currency, 'note', u.info_note, 'checked_on', u.info_checked_on))) order by u.name)
      from public.uni_applications a join public.universities u on u.id = a.university_id
     where a.student_id = p_student and a.stage not in ('withdrawn', 'rejected', 'enrolled')), '[]'::jsonb));
$$;

-- ===== 3. FOR THE EDGE FUNCTION =====
create or replace function public.um_begin(p_student uuid, p_lang text, p_model text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ec_settings; v_f jsonb; v_id bigint; v_model text;
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  if not exists (select 1 from public.students where id = p_student) then raise exception 'no student'; end if;
  select * into s from public.ec_settings where id = 1;
  if public.um_day_left() <= 0 then raise exception 'day limit'; end if;
  if public.ec_month_spent() >= s.month_usd then raise exception 'month limit'; end if;
  if exists (select 1 from public.um_runs where created_by = (select auth.uid()) and status = 'working') then raise exception 'busy'; end if;
  v_f := public.um_facts(p_student);
  if jsonb_array_length(v_f->'applications') = 0 then raise exception 'no applications'; end if;
  v_model := case when p_model in ('claude-haiku-5-5', 'claude-sonnet-5-5') then p_model else s.model end;
  insert into public.um_runs (student_id, lang, model, facts)
  values (p_student, case when p_lang in ('en', 'kaa', 'uz', 'ru') then p_lang else 'en' end, v_model, v_f)
  returning id into v_id;
  return jsonb_build_object('id', v_id, 'model', v_model, 'facts', v_f);
end $$;

create or replace function public.um_finish(p_id bigint, p_result jsonb, p_in int, p_out int, p_err text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_model text; v_p jsonb; v_cost numeric;
begin
  select model into v_model from public.um_runs where id = p_id and status = 'working';
  if v_model is null then return jsonb_build_object('ok', false); end if;
  v_p := public.ec_price(v_model);
  v_cost := (coalesce(p_in, 0) * (v_p->>'in')::numeric + coalesce(p_out, 0) * (v_p->>'out')::numeric) / 1000000;
  update public.um_runs set status = case when p_result is null then 'failed' else 'done' end, result = p_result,
         err = left(p_err, 500), in_tok = coalesce(p_in, 0), out_tok = coalesce(p_out, 0), cost = v_cost, done_at = now()
   where id = p_id;
  return jsonb_build_object('ok', true, 'cost', v_cost);
end $$;

-- ===== 4. FOR THE PAGE =====
-- today's facts (what Claude would see now), the newest finished run and the applications as they are now
create or replace function public.um_home(p_student uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_last jsonb;
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  select jsonb_build_object('id', r.id, 'created_at', r.created_at, 'author', p.full_name, 'model', r.model, 'lang', r.lang,
      'status', r.status, 'result', r.result, 'facts', r.facts)
    into v_last from public.um_runs r left join public.profiles p on p.id = r.created_by
   where r.student_id = p_student and r.status = 'done' order by r.created_at desc limit 1;
  return jsonb_build_object('facts', public.um_facts(p_student), 'last', v_last, 'day_left', public.um_day_left(),
    'runs', (select count(*) from public.um_runs where student_id = p_student and status = 'done'));
end $$;

-- a person saves a category (or clears it with null)
create or replace function public.um_apply(p_app bigint, p_category text)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  if p_category is not null and p_category not in ('safety', 'match', 'reach') then raise exception 'bad category'; end if;
  update public.uni_applications set category = p_category where id = p_app;
  return found;
end $$;

revoke all on function public.um_day_left(), public.um_facts(uuid), public.um_begin(uuid, text, text),
  public.um_finish(bigint, jsonb, int, int, text), public.um_home(uuid), public.um_apply(bigint, text) from public, anon;
revoke all on function public.ec_month_spent() from public, anon;
grant execute on function public.um_begin(uuid, text, text), public.um_home(uuid), public.um_apply(bigint, text) to authenticated;
grant execute on function public.um_finish(bigint, jsonb, int, int, text) to service_role;
