-- 187: "Suggest universities": Claude picks about 8 universities for one student FROM THE SCHOOL'S OWN LIST (universities), a mix of
-- safety / match / reach. For the school's counsellors (student page, tab "Match") and counsellors of other schools (match.html).
-- Needs 175, 182, 97 (subjects). Edits um_home() of 175 and gm_home() of 182 in place: re-run 187 after 175 or 182. Safe to run twice.
--
-- How it works: portal/uni-suggest.js calls the Edge Function uni-suggest. It asks us_begin() AS THE USER (rights, limits; the database chooses
-- the candidates by field, countries, scholarship and deadline and returns the student's facts WITHOUT a name), sends that to Claude and saves
-- the answer with um_finish() of 175 (service role). The function keeps only ids that were in the candidates, us_add() checks it again.
-- A run is a row of um_runs with kind 'suggest', so it counts in the SAME day limits and the SAME monthly money limit as a match.
-- One function for both kinds of student: p_student (uuid, the school) OR p_gm (bigint, a guest's own record), never both.

alter table public.um_runs add column if not exists kind text not null default 'match';
alter table public.um_runs drop constraint if exists um_runs_kind_check;
alter table public.um_runs add constraint um_runs_kind_check check (kind in ('match', 'suggest'));

-- the match pages show the newest MATCH, not a suggestion
do $$ declare f text; d text; begin
  foreach f in array array['um_home', 'gm_home'] loop
    select pg_get_functiondef(p.oid) into d from pg_proc p where p.proname = f and p.pronamespace = 'public'::regnamespace;
    if d is not null and d not like '%kind = ''match''%' then
      if d not like '%status = ''done''%' then raise exception '187: % looks different, check it by hand', f; end if;
      execute replace(d, 'status = ''done''', 'status = ''done'' and kind = ''match''');
    end if;
  end loop;
end $$;

-- ===== RIGHTS: the same people as the match =====
create or replace function public.us_may(p_student uuid, p_gm bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select case when (p_student is null) = (p_gm is null) then false
              when p_gm is not null then public.gm_mine(p_gm)
              else coalesce(public.ec_can(), false) and exists (select 1 from public.students s where s.id = p_student) end;
$$;
-- universities already on the student's list, whatever became of them
create or replace function public.us_have(p_student uuid, p_gm bigint)
returns bigint[] language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(distinct x.u), '{}') from (
    select a.university_id u from public.uni_applications a where a.student_id = p_student
    union all select g.university_id from public.gm_apps g where g.student_id = p_gm) x;
$$;
-- only known choices: at most 3 fields, countries that are in the list, scholarship any | some | full
create or replace function public.us_clean_prefs(p jsonb)
returns jsonb language sql stable security definer set search_path = '' as $$
  with a as (select case when jsonb_typeof(p->'subjects') = 'array' then p->'subjects' else '[]' end s,
                    case when jsonb_typeof(p->'countries') = 'array' then p->'countries' else '[]' end c)
  select jsonb_build_object(
    'subjects', coalesce((select jsonb_agg(v) from (select distinct v from a, jsonb_array_elements_text(a.s) v
        where v in ('it', 'eng', 'sci', 'med', 'biz', 'law', 'hum', 'soc', 'art', 'agr', 'edu') order by v limit 3) q), '[]'::jsonb),
    'countries', coalesce((select jsonb_agg(v) from (select distinct v from a, jsonb_array_elements_text(a.c) v
        where exists (select 1 from public.universities u where u.country = v) order by v) q), '[]'::jsonb),
    'scholarship', case when p->>'scholarship' in ('some', 'full') then p->>'scholarship' else 'any' end);
$$;

-- ===== CANDIDATES: chosen by plain rules, before Claude sees anything =====
-- round robin over the countries, so 16 American universities do not push out the only Estonian one; at most 60, long notes are cut
create or replace function public.us_pool(p_prefs jsonb, p_grade int, p_skip bigint[])
returns table (id bigint, j jsonb) language sql stable security definer set search_path = '' as $$
  with w as (select array(select jsonb_array_elements_text(p_prefs->'subjects')) s, array(select jsonb_array_elements_text(p_prefs->'countries')) c, p_prefs->>'scholarship' g),
  a as (select u.*, row_number() over (partition by u.country order by (u.ielts_min is not null or u.sat_min is not null) desc, u.info_checked_on desc nulls last, u.id) rn
      from public.universities u, w
     where u.id <> all (coalesce(p_skip, '{}'))
       and (cardinality(w.s) = 0 or u.subjects && w.s)
       and (cardinality(w.c) = 0 or u.country = any (w.c))
       and (w.g = 'any' or (w.g = 'full' and u.scholarship = 'full') or (w.g = 'some' and u.scholarship in ('full', 'partial')))
       -- a deadline that has passed matters only to those who apply this year
       and (coalesce(p_grade, 11) < 11 or u.deadline is null or u.deadline >= (now() at time zone 'Asia/Tashkent')::date))
  select a.id, jsonb_strip_nulls(jsonb_build_object('id', a.id, 'name', a.name, 'country', a.country, 'city', a.city, 'fields', a.subjects,
      'tests', left(a.tests, 260), 'ielts_min', a.ielts_min, 'sat_min', a.sat_min, 'study_langs', a.study_langs, 'scholarship', a.scholarship,
      'scholarship_note', left(a.scholarship_note, 180), 'cost_year', a.cost_year, 'cost_currency', a.cost_currency, 'deadline', a.deadline,
      'note', left(a.info_note, 200)))
    from a order by a.rn, a.country, a.id limit 60;
$$;

-- ===== FOR THE EDGE FUNCTION =====
create or replace function public.us_begin(p_student uuid, p_gm bigint, p_prefs jsonb, p_lang text, p_model text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ec_settings; f jsonb; pr jsonb; skip bigint[]; pool jsonb; v_id bigint; v_model text; more boolean := coalesce((p_prefs->>'more')::boolean, false);
begin
  if not public.us_may(p_student, p_gm) then raise exception 'not allowed'; end if;
  select * into s from public.ec_settings where id = 1;
  if (case when p_gm is null then public.um_day_left() else public.gm_day_left() end) <= 0 then raise exception 'day limit'; end if;
  if public.ec_month_spent() >= s.month_usd then raise exception 'month limit'; end if;
  if exists (select 1 from public.um_runs where created_by = (select auth.uid()) and status = 'working') then raise exception 'busy'; end if;
  f := case when p_gm is null then public.um_facts(p_student) else public.gm_facts(p_gm) end;
  pr := public.us_clean_prefs(p_prefs); skip := public.us_have(p_student, p_gm);
  if more then
    skip := skip || coalesce((select array_agg((x->>'id')::bigint) from public.um_runs r, jsonb_array_elements(r.result->'picks') x
      where r.kind = 'suggest' and r.status = 'done' and r.created_at > now() - interval '60 days'
        and (r.student_id = p_student or r.gm_student = p_gm)), '{}');
  end if;
  select jsonb_agg(p.j) into pool from public.us_pool(pr, (f->>'grade')::int, skip) p;
  if pool is null then raise exception 'no universities'; end if;
  f := (f - 'applications') || jsonb_build_object('wishes', pr,
    'already_on_the_list', coalesce((select jsonb_agg(jsonb_build_object('university', a->>'university', 'country', a->>'country', 'category', a->>'now_category')) from jsonb_array_elements(f->'applications') a), '[]'::jsonb));
  v_model := case when p_model in ('claude-haiku-5-5', 'claude-sonnet-5-5') then p_model else s.model end;
  insert into public.um_runs (student_id, gm_student, kind, lang, model, facts)
  values (p_student, p_gm, 'suggest', case when p_lang in ('en', 'kaa', 'uz', 'ru') then p_lang else 'en' end, v_model,
          f || jsonb_build_object('candidates', (select jsonb_agg(c->'id') from jsonb_array_elements(pool) c)))   -- the ids are enough for the record
  returning id into v_id;
  return jsonb_build_object('id', v_id, 'model', v_model, 'facts', f, 'universities', pool);
end $$;

-- ===== FOR THE PAGE =====
-- the list for the live counter and the cards, what the student already has, the newest suggestion
create or replace function public.us_home(p_student uuid, p_gm bigint)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.us_may(p_student, p_gm) then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'grade', case when p_gm is null then (select c.grade from public.students s join public.classes c on c.id = s.current_class_id where s.id = p_student)
                  else (select g.grade from public.gm_students g where g.id = p_gm) end,
    'day_left', case when p_gm is null then public.um_day_left() else public.gm_day_left() end,
    'today', (now() at time zone 'Asia/Tashkent')::date,
    'have', to_jsonb(public.us_have(p_student, p_gm)),
    'unis', coalesce((select jsonb_agg(jsonb_strip_nulls(jsonb_build_object('id', u.id, 'name', u.name, 'country', u.country, 'city', u.city, 'subjects', u.subjects,
        'scholarship', u.scholarship, 'deadline', u.deadline, 'cost_year', u.cost_year, 'cost_currency', u.cost_currency, 'ielts_min', u.ielts_min, 'sat_min', u.sat_min,
        'website', case when u.website ~* '^https?://' then u.website end)) order by u.name) from public.universities u), '[]'::jsonb),
    'last', (select jsonb_build_object('id', r.id, 'created_at', r.created_at, 'model', r.model, 'result', r.result, 'prefs', r.facts->'wishes')
               from public.um_runs r where r.kind = 'suggest' and r.status = 'done' and (r.student_id = p_student or r.gm_student = p_gm) order by r.created_at desc limit 1));
end $$;

-- a person ticks universities and presses Add: only picks of that run, with the category Claude gave; one already on the list is passed over
create or replace function public.us_add(p_run bigint, p_ids bigint[])
returns int language plpgsql security definer set search_path = '' as $$
declare r public.um_runs; u public.universities; v_fit text; g int; y int; n int := 0; d date := (now() at time zone 'Asia/Tashkent')::date; x record;
begin
  select * into r from public.um_runs where id = p_run and kind = 'suggest' and status = 'done';
  if r.id is null or not public.us_may(r.student_id, r.gm_student) then raise exception 'not allowed'; end if;
  g := coalesce((r.facts->>'grade')::int, 11);
  y := extract(year from d)::int + (case when extract(month from d) >= 9 then 1 else 0 end) + greatest(11 - g, 0);   -- the summer after grade 11
  for x in select (p->>'id')::bigint id, p->>'fit' fit from jsonb_array_elements(r.result->'picks') p where (p->>'id')::bigint = any (coalesce(p_ids, '{}')) loop
    continue when x.id = any (public.us_have(r.student_id, r.gm_student));
    select * into u from public.universities where id = x.id;
    continue when u.id is null;
    v_fit := case when x.fit in ('safety', 'match', 'reach') then x.fit end;
    if r.gm_student is not null then
      if (select count(*) from public.gm_apps where student_id = r.gm_student) >= 20 then raise exception 'too many applications'; end if;
      insert into public.gm_apps (student_id, university_id, intake_year, category) values (r.gm_student, u.id, y, v_fit);
    else
      insert into public.uni_applications (student_id, university_id, intake_year, category, deadline, checklist)
      values (r.student_id, u.id, y, v_fit, case when g >= 11 and u.deadline >= d then u.deadline end,
        -- the same document list as the tracker gives (checkTpl in universities.js: change both)
        (select coalesce(jsonb_agg((case when c ? 'k' then jsonb_build_object('k', c->'k') else jsonb_build_object('t', c->'t') end) || '{"done": false}'), '[]'::jsonb)
           from jsonb_array_elements(case when jsonb_typeof(u.docs) = 'array' and jsonb_array_length(u.docs) > 0 then u.docs
             when u.country ~* '^[ou].?zbeki?st' then '[{"k":"uzreg"},{"k":"passport"},{"k":"attestat"},{"k":"uzcert"},{"k":"uzpermit"}]'::jsonb
             else '[{"k":"form"},{"k":"transcript"},{"k":"passport"},{"k":"tests"},{"k":"essay"},{"k":"letters"},{"k":"fee"}]'::jsonb end) c));
    end if;
    n := n + 1;
  end loop;
  return n;
end $$;

do $$ declare f text; begin
  foreach f in array array['us_may(uuid,bigint)', 'us_have(uuid,bigint)', 'us_clean_prefs(jsonb)', 'us_pool(jsonb,int,bigint[])', 'us_begin(uuid,bigint,jsonb,text,text)', 'us_home(uuid,bigint)', 'us_add(bigint,bigint[])'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f); end loop;
  foreach f in array array['us_begin(uuid,bigint,jsonb,text,text)', 'us_home(uuid,bigint)', 'us_add(bigint,bigint[])'] loop
    execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
