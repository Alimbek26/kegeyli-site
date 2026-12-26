-- 209: Recommendation letter helper (letters.html, portal/letters-help.js). A teacher who does not write English answers six short
-- questions in Karakalpak, Uzbek or Russian; Claude writes the English letter from THOSE ANSWERS ONLY, with a translation beside it.
-- Two approvals, in this order: (1) the teacher (it is the teacher's letter: they approve what it says), (2) a counsellor (the English).
-- Only a letter with both goes on to the letter writer, which makes the PDF with number and QR code as before (sql/45, 51).
--   * rev = version of the English text. An approval belongs to one version, so ANY change of the text asks for both again.
--   * The student never sees any of this: no grants on the tables, pages use only the lh_* functions.
--   * The teacher of the letter writes and approves; counsellors + admins (ec_can, sql/174) check, correct the English or return it.
--   * Claude never gets the student's name: the Edge Function letter-helper replaces it before sending.
-- Money: the SAME monthly limit as the essay coach (ec_settings.month_usd); at most 15 runs per teacher per day.
-- Needs 45, 51, 64, 174, 175, 178. Replaces ec_month_spent() of 178: re-run 209 after 174, 175 or 178. Safe to run twice.

-- ===== 1. TABLES =====
create table if not exists public.lh_letters (
  letter_id bigint primary key references public.uni_letters(id) on delete cascade,
  lang text not null default 'kaa' check (lang in ('kaa', 'uz', 'ru', 'en')),       -- language of the answers and the translation
  answers jsonb not null default '{}'::jsonb check (jsonb_typeof(answers) = 'object' and char_length(answers::text) <= 16000),
  body text check (char_length(body) <= 8000),                                      -- the English letter (paragraphs only)
  back text check (char_length(back) <= 12000),                                     -- the same in the teacher's language
  asks jsonb not null default '[]'::jsonb,                                          -- what Claude still wants to know
  rev int not null default 0,
  back_rev int, teacher_rev int, counsel_rev int,                                   -- the version each of them belongs to
  teacher_at timestamptz, counsel_at timestamptz,
  counsel_by uuid references public.profiles(id) on delete set null,
  note text check (char_length(note) <= 600),                                       -- why the counsellor returned it
  updated_at timestamptz not null default now()
);
create table if not exists public.lh_runs (
  id bigint generated always as identity primary key,
  letter_id bigint references public.uni_letters(id) on delete set null,            -- the cost stays when a letter is deleted
  mode text not null check (mode in ('draft', 'change', 'back')),
  base_rev int not null,
  model text not null,
  status text not null default 'working' check (status in ('working', 'done', 'failed')),
  err text check (char_length(err) <= 500),
  in_tok int not null default 0, out_tok int not null default 0,
  cost numeric not null default 0,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  done_at timestamptz
);
create index if not exists lh_runs_by on public.lh_runs (created_by, created_at desc);
create index if not exists lh_runs_letter on public.lh_runs (letter_id);
create index if not exists lh_letters_by on public.lh_letters (counsel_by);
alter table public.lh_letters enable row level security;
alter table public.lh_runs enable row level security;
revoke all on public.lh_letters, public.lh_runs from public, anon, authenticated;
grant select, insert, update, delete on public.lh_letters, public.lh_runs to service_role;

-- ===== 2. MONEY =====
create or replace function public.ec_month_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  with m as (select (date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent') as t0)
  select coalesce((select sum(cost) from public.ec_reviews, m where created_at >= m.t0), 0)
       + coalesce((select sum(cost) from public.um_runs, m where created_at >= m.t0), 0)
       + coalesce((select sum(cost) from public.rd_runs, m where created_at >= m.t0), 0)
       + coalesce((select sum(cost) from public.lh_runs, m where created_at >= m.t0), 0);
$$;
revoke all on function public.ec_month_spent() from public, anon;

-- ===== 3. WHO =====
-- 'author' = the teacher this letter was asked from, 'checker' = counsellor or admin, null = nobody
create or replace function public.lh_role(p_letter bigint)
returns text language sql stable security definer set search_path = '' as $$
  select case when l.teacher_id = (select auth.uid()) and coalesce(public.is_staff(), false) then 'author'
              when coalesce(public.ec_can(), false) then 'checker' end
    from public.uni_letters l where l.id = p_letter and l.kind = 'teacher';
$$;
-- still being written? (an issued, declined or withdrawn letter does not change here)
create or replace function public.lh_open(p_letter bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.uni_letters l where l.id = p_letter and l.kind = 'teacher'
                  and l.status in ('requested', 'accepted') and l.revoked_at is null);
$$;
-- only the known questions, each at most 2000 signs
create or replace function public.lh_clean(p jsonb)
returns jsonb language sql immutable set search_path = '' as $$
  select coalesce(jsonb_object_agg(k, left(btrim(p->>k), case when k = 'pron' then 4 else 2000 end)), '{}'::jsonb)
    from unnest(array['known', 'best', 'story', 'peers', 'people', 'growth', 'pron']) k
   where jsonb_typeof(p->k) = 'string' and btrim(p->>k) <> '' and (k <> 'pron' or p->>k in ('he', 'she'));
$$;

-- ===== 4. FOR THE PAGE =====
create or replace function public.lh_get(p_letter bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r text := public.lh_role(p_letter); h public.lh_letters;
begin
  if r is null then return jsonb_build_object('role', null); end if;
  select * into h from public.lh_letters where letter_id = p_letter;
  return jsonb_build_object('role', r, 'checker', coalesce(public.ec_can(), false), 'open', public.lh_open(p_letter),
    'lang', h.lang, 'answers', coalesce(h.answers, '{}'::jsonb), 'body', h.body, 'back', h.back, 'asks', coalesce(h.asks, '[]'::jsonb),
    'rev', coalesce(h.rev, 0), 'fresh', h.body is not null and h.back_rev is not distinct from h.rev,
    'teacher_ok', h.body is not null and h.teacher_rev is not distinct from h.rev, 'teacher_at', h.teacher_at,
    'counsel_ok', h.body is not null and h.teacher_rev is not distinct from h.rev and h.counsel_rev is not distinct from h.rev, 'counsel_at', h.counsel_at,
    'counsel_by', (select full_name from public.profiles where id = h.counsel_by), 'note', h.note, 'updated_at', h.updated_at);
end $$;

create or replace function public.lh_save(p_letter bigint, p_answers jsonb, p_lang text)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if public.lh_role(p_letter) is distinct from 'author' then raise exception 'not allowed'; end if;
  if not public.lh_open(p_letter) then raise exception 'letter closed'; end if;
  insert into public.lh_letters (letter_id, lang, answers)
  values (p_letter, case when p_lang in ('kaa', 'uz', 'ru', 'en') then p_lang else 'kaa' end, public.lh_clean(coalesce(p_answers, '{}'::jsonb)))
  on conflict (letter_id) do update set lang = excluded.lang, answers = excluded.answers, updated_at = now(),
    -- another language: the translation has to be made again
    back_rev = case when public.lh_letters.lang = excluded.lang then public.lh_letters.back_rev end;
  return public.lh_get(p_letter);
end $$;

-- a correction of the English by hand: a new version, both approvals start again
create or replace function public.lh_edit(p_letter bigint, p_rev int, p_body text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h public.lh_letters;
begin
  if public.lh_role(p_letter) is null then raise exception 'not allowed'; end if;
  if not public.lh_open(p_letter) then raise exception 'letter closed'; end if;
  select * into h from public.lh_letters where letter_id = p_letter for update;
  if h.body is null then raise exception 'no letter'; end if;
  if h.rev <> p_rev then raise exception 'changed meanwhile'; end if;
  if char_length(btrim(coalesce(p_body, ''))) < 200 or char_length(p_body) > 8000 then raise exception 'bad length'; end if;
  if btrim(p_body) <> h.body then
    update public.lh_letters set body = btrim(p_body), rev = rev + 1, updated_at = now() where letter_id = p_letter;
  end if;
  return public.lh_get(p_letter);
end $$;

-- the teacher: "this is true and this is my opinion". Only with a translation of exactly this version.
create or replace function public.lh_teacher_ok(p_letter bigint, p_rev int)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h public.lh_letters; v_name text;
begin
  if public.lh_role(p_letter) is distinct from 'author' then raise exception 'not allowed'; end if;
  if not public.lh_open(p_letter) then raise exception 'letter closed'; end if;
  select * into h from public.lh_letters where letter_id = p_letter for update;
  if h.body is null then raise exception 'no letter'; end if;
  if h.rev <> p_rev then raise exception 'changed meanwhile'; end if;
  if h.back_rev is distinct from h.rev then raise exception 'translation is old'; end if;
  if h.teacher_rev is distinct from h.rev then
    update public.lh_letters set teacher_rev = rev, teacher_at = now(), note = null, updated_at = now() where letter_id = p_letter;
    select s.full_name into v_name from public.uni_letters l join public.students s on s.id = l.student_id where l.id = p_letter;
    perform public.task_notify(p.id, 'uni_letter_check', 'Xattıń inglisshesin tekseriń · Xatning inglizchasini tekshiring: ' || coalesce(v_name, ''),
        null, 'letters.html#l' || p_letter)
      from public.profiles p where p.role = 'admin' or (p.role = 'teacher' and exists (select 1 from public.cns_staff c where c.profile_id = p.id));
  end if;
  return public.lh_get(p_letter);
end $$;

-- the counsellor: the English is ready (p_ok), or back to the teacher with a reason
create or replace function public.lh_check(p_letter bigint, p_rev int, p_ok boolean, p_note text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h public.lh_letters; v_t uuid; v_name text;
begin
  if not coalesce(public.ec_can(), false) or public.lh_role(p_letter) is null then raise exception 'not allowed'; end if;
  if not public.lh_open(p_letter) then raise exception 'letter closed'; end if;
  select * into h from public.lh_letters where letter_id = p_letter for update;
  if h.body is null then raise exception 'no letter'; end if;
  if h.rev <> p_rev then raise exception 'changed meanwhile'; end if;
  if h.teacher_rev is distinct from h.rev then raise exception 'teacher first'; end if;
  if not coalesce(p_ok, false) and char_length(btrim(coalesce(p_note, ''))) < 3 then raise exception 'write a short reason'; end if;
  if p_ok then
    update public.lh_letters set counsel_rev = rev, counsel_at = now(), counsel_by = (select auth.uid()), note = null, updated_at = now() where letter_id = p_letter;
  else
    update public.lh_letters set teacher_rev = null, teacher_at = null, counsel_rev = null, counsel_at = null, counsel_by = null,
           note = left(btrim(p_note), 600), updated_at = now() where letter_id = p_letter;
  end if;
  select l.teacher_id, s.full_name into v_t, v_name from public.uni_letters l join public.students s on s.id = l.student_id where l.id = p_letter;
  perform public.task_notify(v_t, case when p_ok then 'uni_letter_checked' else 'uni_letter_back' end,
    case when p_ok then 'Xat tekserildi, PDF jasaw múmkin · Xat tekshirildi, PDF yasash mumkin: ' else 'Xattı qayta qarań · Xatni qayta ko‘ring: ' end || coalesce(v_name, ''),
    case when p_ok then null else left(btrim(p_note), 600) end, 'letters.html#l' || p_letter);
  return public.lh_get(p_letter);
end $$;

-- ===== 5. FOR THE EDGE FUNCTION =====
-- as the user. draft = from the answers · change = the teacher's wish in their own language · back = translate the present English again
create or replace function public.lh_begin(p_letter bigint, p_mode text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare r text := public.lh_role(p_letter); h public.lh_letters; l public.uni_letters; v_id bigint; v_model text := 'claude-sonnet-5-5';
begin
  if r is null or (r <> 'author' and p_mode is distinct from 'back') then raise exception 'not allowed'; end if;
  if p_mode is null or p_mode not in ('draft', 'change', 'back') then raise exception 'bad kind'; end if;
  if not public.lh_open(p_letter) then raise exception 'letter closed'; end if;
  update public.lh_runs set status = 'failed', err = 'timeout', done_at = now() where status = 'working' and created_at < now() - interval '5 minutes';
  select * into h from public.lh_letters where letter_id = p_letter for update;
  if h.letter_id is null then raise exception 'no answers'; end if;
  if p_mode = 'draft' and (not h.answers ? 'story' or not h.answers ? 'best' or not h.answers ? 'known' or not h.answers ? 'pron') then raise exception 'no answers'; end if;
  if p_mode <> 'draft' and h.body is null then raise exception 'no letter'; end if;
  if exists (select 1 from public.lh_runs where status = 'working' and (created_by = (select auth.uid()) or letter_id = p_letter)) then raise exception 'busy'; end if;
  if (select count(*) from public.lh_runs where created_by = (select auth.uid())
        and created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent')) >= 15 then raise exception 'day limit'; end if;
  if public.ec_month_spent() >= (select month_usd from public.ec_settings where id = 1) then raise exception 'month limit'; end if;
  insert into public.lh_runs (letter_id, mode, base_rev, model) values (p_letter, p_mode, h.rev, v_model) returning id into v_id;
  select * into l from public.uni_letters where id = p_letter;
  return jsonb_build_object('id', v_id, 'model', v_model, 'lang', h.lang, 'answers', h.answers, 'body', h.body,
    'name', (select full_name from public.students where id = l.student_id),     -- for hiding it, never sent on
    'grade', (select c.grade from public.students s join public.classes c on c.id = s.current_class_id where s.id = l.student_id),
    'subject', (select t.subject from public.teachers t where t.profile_id = l.teacher_id));
end $$;

-- service role only. An answer for an older version of the text is thrown away (its cost still counts).
create or replace function public.lh_finish(p_id bigint, p_result jsonb, p_in int, p_out int, p_err text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.lh_runs; h public.lh_letters; v_p jsonb; v_ok boolean; v_err text := p_err; v_body text := nullif(btrim(coalesce(p_result->>'letter', '')), '');
begin
  select * into r from public.lh_runs where id = p_id and status = 'working' for update;
  if r.id is null then return jsonb_build_object('ok', false); end if;
  select * into h from public.lh_letters where letter_id = r.letter_id for update;
  v_ok := p_result is not null and h.letter_id is not null and h.rev = r.base_rev;
  if p_result is not null and not v_ok then v_err := 'changed meanwhile'; end if;
  v_p := public.ec_price(r.model);
  update public.lh_runs set status = case when v_ok then 'done' else 'failed' end, err = left(v_err, 500), in_tok = coalesce(p_in, 0), out_tok = coalesce(p_out, 0),
         cost = (coalesce(p_in, 0) * (v_p->>'in')::numeric + coalesce(p_out, 0) * (v_p->>'out')::numeric) / 1000000, done_at = now() where id = p_id;
  if not v_ok then return jsonb_build_object('ok', false); end if;
  if r.mode = 'back' then
    update public.lh_letters set back = p_result->>'back', back_rev = rev, updated_at = now() where letter_id = r.letter_id;
  elsif v_body is null then     -- not enough to write from: only questions
    update public.lh_letters set asks = coalesce(p_result->'asks', '[]'::jsonb), updated_at = now() where letter_id = r.letter_id;
  else
    update public.lh_letters set body = v_body, back = p_result->>'back', asks = coalesce(p_result->'asks', '[]'::jsonb),
           rev = rev + 1, back_rev = rev + 1, updated_at = now() where letter_id = r.letter_id;
  end if;
  return jsonb_build_object('ok', true);
end $$;

revoke all on function public.lh_role(bigint), public.lh_open(bigint), public.lh_clean(jsonb), public.lh_get(bigint), public.lh_save(bigint, jsonb, text),
  public.lh_edit(bigint, int, text), public.lh_teacher_ok(bigint, int), public.lh_check(bigint, int, boolean, text), public.lh_begin(bigint, text),
  public.lh_finish(bigint, jsonb, int, int, text) from public, anon, authenticated;
grant execute on function public.lh_get(bigint), public.lh_save(bigint, jsonb, text), public.lh_edit(bigint, int, text),
  public.lh_teacher_ok(bigint, int), public.lh_check(bigint, int, boolean, text), public.lh_begin(bigint, text) to authenticated;
grant execute on function public.lh_finish(bigint, jsonb, int, int, text) to service_role;
