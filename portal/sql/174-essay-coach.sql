-- 174: Essay coach. Claude (Anthropic API) gives feedback on a student's application essay (personal statement,
-- motivation letter, supplemental essay). Owner's decision 21 Dec 2026: ONLY counsellors (cns_staff, sql/64) and admins
-- use it; students do not see the tab yet. Safe to run twice. Replaces nothing.
--
-- How it works: the student page tab "Essay" (portal/student-essay.js) sends the essay to the Edge Function
-- portal/functions/essay-coach with the user's own token. The function asks ec_begin() AS THAT USER (rights + limits,
-- one row with status 'working'), sends ONLY the essay, the essay question, the word limit and the university/programme
-- to Claude (never the student's name or other school data), and saves the answer with ec_finish() (service role).
-- Pages read no table: only the ec_* functions below. Essays stay in this database; a counsellor or admin can delete them.
-- Prices: ONLY in ec_price() (USD per million tokens, Anthropic's price page, checked 19 Dec 2026). Change them there.

-- ===== 1. TABLES =====
create table if not exists public.ec_settings (
  id int primary key default 1 check (id = 1),
  model text not null default 'claude-haiku-5-5' check (model in ('claude-haiku-5-5', 'claude-sonnet-5-5')),
  day_n int not null default 40 check (day_n between 1 and 500),               -- checks per counsellor per day (Tashkent)
  month_usd numeric not null default 5 check (month_usd > 0 and month_usd <= 100) -- all checks together per month
);
insert into public.ec_settings (id) values (1) on conflict do nothing;

create table if not exists public.ec_reviews (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  application_id bigint references public.uni_applications(id) on delete set null,
  uni text check (char_length(uni) <= 300),                    -- "University · programme", copied when the check starts
  prompt text check (char_length(prompt) <= 2000),             -- the essay question
  essay text not null check (char_length(essay) between 50 and 20000),
  word_limit int check (word_limit is null or word_limit between 50 and 3000),
  lang text not null default 'en' check (lang in ('en', 'kaa', 'uz', 'ru')),   -- language of the feedback
  model text not null,
  status text not null default 'working' check (status in ('working', 'done', 'failed')),
  feedback jsonb,
  err text check (char_length(err) <= 500),
  in_tok int not null default 0, out_tok int not null default 0,
  cost numeric not null default 0,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  done_at timestamptz
);
create index if not exists ec_reviews_student on public.ec_reviews (student_id, created_at desc);
create index if not exists ec_reviews_by on public.ec_reviews (created_by, created_at desc);
alter table public.ec_settings enable row level security;
alter table public.ec_reviews enable row level security;
revoke all on public.ec_settings, public.ec_reviews from public, anon, authenticated;
grant select, insert, update, delete on public.ec_reviews to service_role;
grant select on public.ec_settings to service_role;

-- ===== 2. HELPERS =====
create or replace function public.ec_can()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(public.is_admin(), false) or coalesce(public.cns_is(), false);
$$;
create or replace function public.ec_price(p_model text)
returns jsonb language sql immutable set search_path = '' as $$
  select case p_model
    when 'claude-sonnet-5-5' then '{"in": 2, "out": 10}'::jsonb
    else '{"in": 0.10, "out": 0.50}'::jsonb end;     -- claude-haiku-5-5
$$;
create or replace function public.ec_month_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  select coalesce(sum(cost), 0) from public.ec_reviews
   where created_at >= (date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent');
$$;
create or replace function public.ec_words(p text)
returns int language sql immutable set search_path = '' as $$
  select coalesce(array_length(regexp_split_to_array(btrim(coalesce(p, '')), '\s+'), 1), 0) * (btrim(coalesce(p, '')) <> '')::int;
$$;
-- checks left today for the logged-in user (also closes checks that hang longer than 5 minutes)
create or replace function public.ec_day_left()
returns int language plpgsql security definer set search_path = '' as $$
declare v_n int;
begin
  update public.ec_reviews set status = 'failed', err = 'timeout', done_at = now()
   where status = 'working' and created_at < now() - interval '5 minutes';
  select s.day_n - (select count(*) from public.ec_reviews r where r.created_by = (select auth.uid())
           and r.created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent'))
    into v_n from public.ec_settings s where s.id = 1;
  return greatest(coalesce(v_n, 0), 0);
end $$;

-- ===== 3. FOR THE PAGE =====
-- may I use it, and what is left (nothing but can=false for everybody else)
create or replace function public.ec_me()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ec_settings;
begin
  if not public.ec_can() then return jsonb_build_object('can', false); end if;
  select * into s from public.ec_settings where id = 1;
  return jsonb_build_object('can', true, 'admin', coalesce(public.is_admin(), false), 'model', s.model, 'day_n', s.day_n,
    'day_left', public.ec_day_left(), 'month_usd', s.month_usd, 'month_spent', round(public.ec_month_spent(), 4));
end $$;

-- the student's university applications to choose from (sql/27)
create or replace function public.ec_apps(p_student uuid)
returns table (id bigint, uni text, program text, deadline date, stage text)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  return query select a.id, u.name, a.program, a.deadline, a.stage
    from public.uni_applications a join public.universities u on u.id = a.university_id
   where a.student_id = p_student and a.stage not in ('withdrawn', 'rejected')
   order by a.deadline nulls last, u.name;
end $$;

-- one check starts: called by the Edge Function WITH THE USER'S TOKEN
create or replace function public.ec_begin(p_student uuid, p_app bigint, p_prompt text, p_essay text, p_limit int, p_lang text, p_model text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ec_settings; v_uni text; v_id bigint; v_model text;
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  if not exists (select 1 from public.students where id = p_student) then raise exception 'no student'; end if;
  if char_length(btrim(coalesce(p_essay, ''))) < 50 then raise exception 'essay too short'; end if;
  if char_length(p_essay) > 20000 then raise exception 'essay too long'; end if;
  select * into s from public.ec_settings where id = 1;
  if public.ec_day_left() <= 0 then raise exception 'day limit'; end if;
  if public.ec_month_spent() >= s.month_usd then raise exception 'month limit'; end if;
  if exists (select 1 from public.ec_reviews where created_by = (select auth.uid()) and status = 'working') then raise exception 'busy'; end if;
  v_model := case when p_model in ('claude-haiku-5-5', 'claude-sonnet-5-5') then p_model else s.model end;
  if p_app is not null then
    select u.name || coalesce(' · ' || nullif(btrim(a.program), ''), '') into v_uni
      from public.uni_applications a join public.universities u on u.id = a.university_id
     where a.id = p_app and a.student_id = p_student;
    if v_uni is null then raise exception 'no application'; end if;
  end if;
  insert into public.ec_reviews (student_id, application_id, uni, prompt, essay, word_limit, lang, model)
  values (p_student, p_app, left(v_uni, 300), nullif(left(btrim(coalesce(p_prompt, '')), 2000), ''), p_essay,
          case when p_limit between 50 and 3000 then p_limit end,
          case when p_lang in ('en', 'kaa', 'uz', 'ru') then p_lang else 'en' end, v_model)
  returning id into v_id;
  return jsonb_build_object('id', v_id, 'model', v_model, 'uni', v_uni);
end $$;

-- the answer: Edge Function only (service role)
create or replace function public.ec_finish(p_id bigint, p_feedback jsonb, p_in int, p_out int, p_err text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_model text; v_p jsonb; v_cost numeric;
begin
  select model into v_model from public.ec_reviews where id = p_id and status = 'working';
  if v_model is null then return jsonb_build_object('ok', false); end if;
  v_p := public.ec_price(v_model);
  v_cost := (coalesce(p_in, 0) * (v_p->>'in')::numeric + coalesce(p_out, 0) * (v_p->>'out')::numeric) / 1000000;
  update public.ec_reviews set status = case when p_feedback is null then 'failed' else 'done' end,
         feedback = p_feedback, err = left(p_err, 500), in_tok = coalesce(p_in, 0), out_tok = coalesce(p_out, 0),
         cost = v_cost, done_at = now()
   where id = p_id;
  return jsonb_build_object('ok', true, 'cost', v_cost);
end $$;

-- this student's checks, newest first (without the essay texts)
create or replace function public.ec_list(p_student uuid)
returns table (id bigint, created_at timestamptz, author text, uni text, prompt text, words int, word_limit int, lang text,
               model text, status text, scores jsonb, mine boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  return query select r.id, r.created_at, p.full_name, r.uni, left(r.prompt, 200), public.ec_words(r.essay), r.word_limit, r.lang,
      r.model, r.status, r.feedback->'scores', r.created_by = (select auth.uid())
    from public.ec_reviews r left join public.profiles p on p.id = r.created_by
   where r.student_id = p_student order by r.created_at desc limit 60;
end $$;

-- one check with the essay and the feedback
create or replace function public.ec_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare v jsonb;
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  select jsonb_build_object('id', r.id, 'student_id', r.student_id, 'application_id', r.application_id, 'uni', r.uni, 'prompt', r.prompt,
      'essay', r.essay, 'words', public.ec_words(r.essay), 'word_limit', r.word_limit, 'lang', r.lang, 'model', r.model, 'status', r.status,
      'feedback', r.feedback, 'err', r.err, 'created_at', r.created_at, 'author', p.full_name)
    into v from public.ec_reviews r left join public.profiles p on p.id = r.created_by where r.id = p_id;
  return v;
end $$;

create or replace function public.ec_delete(p_id bigint)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not public.ec_can() then raise exception 'not allowed'; end if;
  delete from public.ec_reviews where id = p_id and status <> 'working'
    and (created_by = (select auth.uid()) or coalesce(public.is_admin(), false));
  return found;
end $$;

-- admins: model, checks per day, money per month
create or replace function public.ec_set(p_model text, p_day int, p_month numeric)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'not allowed'; end if;
  update public.ec_settings set model = coalesce(p_model, model), day_n = coalesce(p_day, day_n), month_usd = coalesce(p_month, month_usd) where id = 1;
  return public.ec_me();
end $$;

revoke all on function public.ec_can(), public.ec_price(text), public.ec_month_spent(), public.ec_words(text), public.ec_day_left(),
  public.ec_me(), public.ec_apps(uuid), public.ec_begin(uuid, bigint, text, text, int, text, text), public.ec_finish(bigint, jsonb, int, int, text),
  public.ec_list(uuid), public.ec_get(bigint), public.ec_delete(bigint), public.ec_set(text, int, numeric) from public, anon;
grant execute on function public.ec_me(), public.ec_apps(uuid), public.ec_begin(uuid, bigint, text, text, int, text, text),
  public.ec_list(uuid), public.ec_get(bigint), public.ec_delete(bigint), public.ec_set(text, int, numeric) to authenticated;
grant execute on function public.ec_finish(bigint, jsonb, int, int, text) to service_role;
