-- 178: Report drafts with Claude. In the report builder (reports.html, sql/22) a counsellor or admin presses "Draft with Claude",
-- picks a kind, a period and a language, and gets a draft (title + headings, paragraphs, lists) to edit, sign and send as usual.
-- Kinds:  counsel = counselling work report · career = career guidance, grades 10-11 · indicators = school key indicators
--         (graduates, admissions, certificates) · qx = results of one DTM paper test.
-- PRIVACY: rd_facts() gives NUMBERS only (counts, averages, class names like "10A", subjects, universities). Never a pupil's or
-- a teacher's name, never a birth date or a phone. Claude sees exactly what rd_facts() returns, and the page shows it too.
-- Same people, day limit and monthly money limit as the essay coach (sql/174/175: ec_can, ec_settings.day_n / month_usd).
-- Replaces ec_month_spent() of 175 (the money limit now counts essays, matches AND reports): re-run 178 after 174 or 175.
-- Safe to run twice. The text is written by the Edge Function essay-coach (action "report").

-- ===== 1. TABLE =====
create table if not exists public.rd_runs (
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('counsel', 'career', 'indicators', 'qx')),
  d_from date, d_to date, exam_id bigint,
  lang text not null default 'kaa' check (lang in ('kaa', 'uz', 'ru', 'en')),
  model text not null,
  status text not null default 'working' check (status in ('working', 'done', 'failed')),
  facts jsonb not null,                -- exactly what was sent to Claude
  result jsonb,
  err text check (char_length(err) <= 500),
  in_tok int not null default 0, out_tok int not null default 0,
  cost numeric not null default 0,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  done_at timestamptz
);
create index if not exists rd_runs_by on public.rd_runs (created_by, created_at desc);
alter table public.rd_runs enable row level security;
revoke all on public.rd_runs from public, anon, authenticated;
grant select, insert, update, delete on public.rd_runs to service_role;

-- ===== 2. MONEY + DAY LIMIT =====
create or replace function public.ec_month_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  with m as (select (date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent') as t0)
  select coalesce((select sum(cost) from public.ec_reviews, m where created_at >= m.t0), 0)
       + coalesce((select sum(cost) from public.um_runs, m where created_at >= m.t0), 0)
       + coalesce((select sum(cost) from public.rd_runs, m where created_at >= m.t0), 0);
$$;
create or replace function public.rd_day_left()
returns int language plpgsql security definer set search_path = '' as $$
declare v_n int;
begin
  update public.rd_runs set status = 'failed', err = 'timeout', done_at = now()
   where status = 'working' and created_at < now() - interval '5 minutes';
  select s.day_n - (select count(*) from public.rd_runs r where r.created_by = (select auth.uid())
           and r.created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent'))
    into v_n from public.ec_settings s where s.id = 1;
  return greatest(coalesce(v_n, 0), 0);
end $$;

-- ===== 3. THE NUMBERS (no names) =====
-- certificate kind in plain words
create or replace function public.rd_cert_kind(p_type text)
returns text language sql immutable set search_path = '' as $$
  select case when p_type ilike '%chet tili%' then 'national_language' when p_type ilike '%milliy sertifikat%' then 'national_subject'
              when p_type ilike '%ielts%' then 'IELTS' when p_type ilike '%sat%' then 'SAT' else coalesce(p_type, 'other') end
$$;

-- subject ids of cert_plans / paper tests in words
create or replace function public.rd_subj(p text)
returns text language sql immutable set search_path = '' as $$
  select case p when 'ma' then 'Mathematics' when 'fiz' then 'Physics' when 'kim' then 'Chemistry' when 'bio' then 'Biology'
    when 'en' then 'English' when 'tar' then 'History' when 'geo' then 'Geography' when 'ona' then 'Native language and literature'
    when 'uzb' then 'Uzbek language and literature' when 'rus' then 'Russian language and literature' when 'huq' then 'Law' else p end
$$;

create or replace function public.rd_facts(p_kind text, p_from date, p_to date, p_exam bigint default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare f date := coalesce(p_from, date_trunc('month', current_date)::date); t date := coalesce(p_to, current_date); v jsonb;
  t0 timestamptz; t1 timestamptz;
begin
  t0 := f::timestamp at time zone 'Asia/Tashkent'; t1 := (t + 1)::timestamp at time zone 'Asia/Tashkent';
  v := jsonb_build_object('school', 'Kegeyli rayonı qánigelestirilgen mektebi (Kegeyli district specialized school, exact and natural sciences)',
                          'period_from', f, 'period_to', t, 'today', (now() at time zone 'Asia/Tashkent')::date);

  if p_kind = 'counsel' then
    v := v || jsonb_build_object(
      'pupils_studying', (select count(*) from public.students where status = 'studying'),
      'counsellor_meetings', jsonb_build_object(
        'by_status', coalesce((select jsonb_object_agg(status, n) from (select status, count(*) n from public.cns_slots
             where starts_at >= t0 and starts_at < t1 and student_id is not null group by 1) z), '{}'),   -- booked | done | missed | cancelled
        'distinct_pupils', (select count(distinct student_id) from public.cns_slots where starts_at >= t0 and starts_at < t1 and status in ('booked', 'done')),
        'by_kind', coalesce((select jsonb_object_agg(k, n) from (select coalesce(kind, 'other') k, count(*) n from public.cns_slots
             where starts_at >= t0 and starts_at < t1 and student_id is not null and status in ('booked', 'done') group by 1) z), '{}'),
        'with_next_steps', (select count(*) from public.cns_slots where starts_at >= t0 and starts_at < t1 and next_steps is not null)),
      'university_applications', jsonb_build_object(
        'added_in_period', (select count(*) from public.uni_applications where created_at >= t0 and created_at < t1),
        'submitted_in_period', (select count(*) from public.uni_applications where submitted_on between f and t),
        'decisions_in_period', coalesce((select jsonb_object_agg(stage, n) from (select stage, count(*) n from public.uni_applications
             where decision_on between f and t group by 1) z), '{}'),
        'open_now_by_stage', coalesce((select jsonb_object_agg(stage, n) from (select stage, count(*) n from public.uni_applications
             where stage not in ('enrolled', 'rejected', 'withdrawn') group by 1) z), '{}'),
        'by_country', coalesce((select jsonb_object_agg(c, n) from (select coalesce(u.country, '?') c, count(*) n from public.uni_applications a
             join public.universities u on u.id = a.university_id where a.created_at >= t0 and a.created_at < t1 group by 1) z), '{}')),
      'recommendation_letters_issued', coalesce((select jsonb_object_agg(k, n) from (select coalesce(kind, 'teacher') k, count(*) n
             from public.uni_letters where issued_at >= t0 and issued_at < t1 and revoked_at is null group by 1) z), '{}'),
      'letters_waiting', (select count(*) from public.uni_letters where issued_at is null and status <> 'declined'),
      'certificates_new_in_period', coalesce((select jsonb_object_agg(k, n) from (select public.rd_cert_kind(cert_type) k, count(*) n
             from public.student_exam_certificates where coalesce(doc_date, valid_from) between f and t group by 1) z), '{}'),
      'grade11', (select jsonb_build_object('pupils', count(*),
             'with_valid_certificate', count(*) filter (where exists (select 1 from public.student_exam_certificates x where x.student_id = s.id and (x.valid_to is null or x.valid_to >= current_date))),
             'with_open_application', count(*) filter (where exists (select 1 from public.uni_applications a where a.student_id = s.id and a.stage not in ('enrolled', 'rejected', 'withdrawn'))))
           from public.students s join public.classes c on c.id = s.current_class_id where s.status = 'studying' and c.grade = 11));

  elsif p_kind = 'career' then
    v := v || jsonb_build_object(
      'classes', coalesce((select jsonb_agg(x order by x->>'class') from (select jsonb_build_object(
          'class', c.name, 'grade', c.grade, 'pupils', count(*),
          'with_subject_plan', count(*) filter (where exists (select 1 from public.cert_plans p where p.student_id = s.id and coalesce(p.block1, p.block2) is not null)),
          'with_valid_certificate', count(*) filter (where exists (select 1 from public.student_exam_certificates x where x.student_id = s.id and (x.valid_to is null or x.valid_to >= current_date))),
          'with_application', count(*) filter (where exists (select 1 from public.uni_applications a where a.student_id = s.id)),
          'met_counsellor_in_period', count(*) filter (where exists (select 1 from public.cns_slots m where m.student_id = s.id and m.starts_at >= t0 and m.starts_at < t1 and m.status in ('booked', 'done')))) x
        from public.students s join public.classes c on c.id = s.current_class_id
       where s.status = 'studying' and c.grade in (10, 11) group by c.id, c.name, c.grade) z), '[]'),
      'chosen_directions_block1', coalesce((select jsonb_object_agg(b, n) from (select public.rd_subj(p.block1) b, count(*) n from public.cert_plans p
          join public.students s on s.id = p.student_id join public.classes c on c.id = s.current_class_id
         where s.status = 'studying' and c.grade in (10, 11) and p.block1 is not null group by 1) z), '{}'),
      'chosen_directions_block2', coalesce((select jsonb_object_agg(b, n) from (select public.rd_subj(p.block2) b, count(*) n from public.cert_plans p
          join public.students s on s.id = p.student_id join public.classes c on c.id = s.current_class_id
         where s.status = 'studying' and c.grade in (10, 11) and p.block2 is not null group by 1) z), '{}'),
      'valid_certificates_grades_10_11', coalesce((select jsonb_object_agg(k, n) from (select concat_ws(' ', public.rd_cert_kind(x.cert_type), nullif(x.subject, 'SAT'), coalesce(x.level, x.result)) k, count(*) n
          from public.student_exam_certificates x join public.students s on s.id = x.student_id join public.classes c on c.id = s.current_class_id
         where s.status = 'studying' and c.grade in (10, 11) and (x.valid_to is null or x.valid_to >= current_date) group by 1) z), '{}'),
      'last_graduates_destinations', coalesce((select jsonb_object_agg(k, n) from (select coalesce(substring(left_reason from 'házir: ([^;]*)'), 'not recorded') k, count(*) n
          from public.students where status = 'graduated' and extract(year from left_on) = (select max(extract(year from left_on)) from public.students where status = 'graduated')
         group by 1) z), '{}'));

  elsif p_kind = 'indicators' then
    v := v || jsonb_build_object(
      'pupils_by_grade', coalesce((select jsonb_object_agg(g, n) from (select c.grade::text g, count(*) n from public.students s
          join public.classes c on c.id = s.current_class_id where s.status = 'studying' group by 1) z), '{}'),
      'graduates_by_year', coalesce((select jsonb_object_agg(y, d) from (select y, jsonb_object_agg(k, n) d from (
          select extract(year from left_on)::int::text y, coalesce(substring(left_reason from 'házir: ([^;]*)'), 'not recorded') k, count(*) n
            from public.students where status = 'graduated' and left_on is not null group by 1, 2) a group by y) b), '{}'),
      'admissions_by_year', coalesce((select jsonb_object_agg(y, d) from (select y, jsonb_object_agg(k, n) d from (
          select coalesce(a.intake_year, extract(year from a.decision_on)::int)::text y, coalesce(a.scholarship_note, 'not recorded') k, count(*) n
            from public.uni_applications a where a.stage = 'enrolled' group by 1, 2) a group by y) b), '{}'),
      'admitted_by_country', coalesce((select jsonb_object_agg(c, n) from (select coalesce(u.country, '?') c, count(*) n from public.uni_applications a
          join public.universities u on u.id = a.university_id where a.stage = 'enrolled' group by 1) z), '{}'),
      'valid_certificates_studying', coalesce((select jsonb_object_agg(k, d) from (select k, jsonb_object_agg(l, n) d from (
          select concat_ws(' ', public.rd_cert_kind(x.cert_type), nullif(x.subject, 'SAT')) k, coalesce(x.level, x.result, '?') l, count(*) n
            from public.student_exam_certificates x join public.students s on s.id = x.student_id
           where s.status = 'studying' and (x.valid_to is null or x.valid_to >= current_date) group by 1, 2) a group by k) b), '{}'),
      'pupils_with_valid_certificate_by_grade', coalesce((select jsonb_object_agg(g, n) from (select c.grade::text g, count(distinct s.id) n
          from public.students s join public.classes c on c.id = s.current_class_id join public.student_exam_certificates x on x.student_id = s.id
         where s.status = 'studying' and (x.valid_to is null or x.valid_to >= current_date) group by 1) z), '{}'),
      'certificates_new_in_period', coalesce((select jsonb_object_agg(k, n) from (select public.rd_cert_kind(cert_type) k, count(*) n
          from public.student_exam_certificates where coalesce(doc_date, valid_from) between f and t group by 1) z), '{}'));

  elsif p_kind = 'qx' then
    if p_exam is null or not exists (select 1 from public.qx_exams where id = p_exam) then raise exception 'no test'; end if;
    v := v - 'period_from' - 'period_to';
    v := v || (select jsonb_build_object('test_title', e.title, 'held_on', e.held_on, 'parts', e.parts, 'language', e.lang, 'versions', e.versions,
        'max_points', 189, 'part_sizes', jsonb_build_object('ona', 10, 'mam', 10, 'tar', 10, 'b1', 30, 'b2', 30),
        'part_names', jsonb_build_object('ona', 'native language', 'mam', 'mathematics (compulsory)', 'tar', 'history of Uzbekistan', 'b1', 'block I subject', 'b2', 'block II subject'),
        'sheets_made', (select count(*) from public.qx_sheets where exam_id = e.id),
        'results_saved', (select count(*) from public.qx_results where exam_id = e.id))
      from public.qx_exams e where e.id = p_exam);
    v := v || jsonb_build_object(
      'test_points', (select jsonb_build_object('avg', round(avg(points), 1), 'min', min(points), 'max', max(points),
          'band_150_plus', count(*) filter (where points >= 150), 'band_100_149', count(*) filter (where points >= 100 and points < 150),
          'band_60_99', count(*) filter (where points >= 60 and points < 100), 'below_60', count(*) filter (where points < 60))
        from public.qx_results where exam_id = p_exam),
      'by_class', coalesce((select jsonb_agg(jsonb_build_object('class', c, 'sat', n, 'avg_points', a) order by c) from (
          select s.class_name c, count(*) n, round(avg(r.points), 1) a
            from public.qx_results r join public.qx_sheets s on s.code = r.code where r.exam_id = p_exam group by s.class_name) z), '[]'),
      'right_answers_pct_by_part', coalesce((select jsonb_object_agg(p, pct) from (select k p,
          round(100.0 * sum((r.rights->>k)::numeric) / nullif(count(*) * case when k in ('b1', 'b2') then 30 else 10 end, 0), 1) pct
          from public.qx_results r, jsonb_object_keys(r.rights) k where r.exam_id = p_exam group by k) z), '{}'),
      'block_subjects', coalesce((select jsonb_agg(jsonb_build_object('block', bk, 'subject', sj, 'sat', n, 'right_pct', pct)) from (
          select 'b1' bk, public.rd_subj(s.b1) sj, count(*) n, round(100.0 * avg((r.rights->>'b1')::numeric) / 30, 1) pct
            from public.qx_results r join public.qx_sheets s on s.code = r.code where r.exam_id = p_exam and s.b1 is not null group by s.b1
          union all
          select 'b2', public.rd_subj(s.b2), count(*), round(100.0 * avg((r.rights->>'b2')::numeric) / 30, 1)
            from public.qx_results r join public.qx_sheets s on s.code = r.code where r.exam_id = p_exam and s.b2 is not null group by s.b2) z), '[]'));
  else
    raise exception 'bad kind';
  end if;
  return v;
end $$;

-- ===== 4. FOR THE EDGE FUNCTION =====
create or replace function public.rd_begin(p_kind text, p_from date, p_to date, p_exam bigint, p_lang text, p_model text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ec_settings; v_f jsonb; v_id bigint; v_model text;
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  if p_kind not in ('counsel', 'career', 'indicators', 'qx') then raise exception 'bad kind'; end if;
  if p_from is not null and p_to is not null and (p_to < p_from or p_to - p_from > 400) then raise exception 'bad period'; end if;
  select * into s from public.ec_settings where id = 1;
  if public.rd_day_left() <= 0 then raise exception 'day limit'; end if;
  if public.ec_month_spent() >= s.month_usd then raise exception 'month limit'; end if;
  if exists (select 1 from public.rd_runs where created_by = (select auth.uid()) and status = 'working') then raise exception 'busy'; end if;
  v_f := public.rd_facts(p_kind, p_from, p_to, p_exam);
  v_model := case when p_model in ('claude-haiku-5-5', 'claude-sonnet-5-5') then p_model else s.model end;
  insert into public.rd_runs (kind, d_from, d_to, exam_id, lang, model, facts)
  values (p_kind, p_from, p_to, p_exam, case when p_lang in ('kaa', 'uz', 'ru', 'en') then p_lang else 'kaa' end, v_model, v_f)
  returning id into v_id;
  return jsonb_build_object('id', v_id, 'model', v_model, 'facts', v_f);
end $$;

create or replace function public.rd_finish(p_id bigint, p_result jsonb, p_in int, p_out int, p_err text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_model text; v_p jsonb; v_cost numeric;
begin
  select model into v_model from public.rd_runs where id = p_id and status = 'working';
  if v_model is null then return jsonb_build_object('ok', false); end if;
  v_p := public.ec_price(v_model);
  v_cost := (coalesce(p_in, 0) * (v_p->>'in')::numeric + coalesce(p_out, 0) * (v_p->>'out')::numeric) / 1000000;
  update public.rd_runs set status = case when p_result is null then 'failed' else 'done' end, result = p_result,
         err = left(p_err, 500), in_tok = coalesce(p_in, 0), out_tok = coalesce(p_out, 0), cost = v_cost, done_at = now()
   where id = p_id;
  return jsonb_build_object('ok', true, 'cost', v_cost);
end $$;

-- ===== 5. FOR THE PAGE =====
-- may I draft? (+ day left, paper tests to choose from)
create or replace function public.rd_me()
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.ec_can() then return jsonb_build_object('ok', false); end if;
  return jsonb_build_object('ok', true, 'day_left', public.rd_day_left(),
    'model', (select model from public.ec_settings where id = 1),
    'exams', coalesce((select jsonb_agg(jsonb_build_object('id', e.id, 'title', e.title, 'held_on', e.held_on,
        'results', (select count(*) from public.qx_results r where r.exam_id = e.id)) order by e.held_on desc nulls last, e.id desc)
      from public.qx_exams e where not coalesce(e.archived, false)), '[]'));
end $$;
-- what Claude would see (shown before sending)
create or replace function public.rd_preview(p_kind text, p_from date, p_to date, p_exam bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  return public.rd_facts(p_kind, p_from, p_to, p_exam);
end $$;

revoke all on function public.rd_day_left(), public.rd_cert_kind(text), public.rd_subj(text), public.rd_facts(text, date, date, bigint),
  public.rd_begin(text, date, date, bigint, text, text), public.rd_finish(bigint, jsonb, int, int, text),
  public.rd_me(), public.rd_preview(text, date, date, bigint) from public, anon;
revoke all on function public.rd_facts(text, date, date, bigint), public.rd_day_left() from authenticated;
revoke all on function public.ec_month_spent() from public, anon;
grant execute on function public.rd_begin(text, date, date, bigint, text, text), public.rd_me(), public.rd_preview(text, date, date, bigint) to authenticated;
grant execute on function public.rd_finish(bigint, jsonb, int, int, text) to service_role;
