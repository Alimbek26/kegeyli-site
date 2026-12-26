-- 206: olympiad results are kept in the portal (olympiads.html) and shown on the website (achievements/olympiads/).
-- Safe to run twice. Needs the tables students, teachers, files, profiles, notifications and is_admin().
-- Adds the number "olympiads" to menu_counts() of 205 in place: run 206 again after 205.
-- Who does what (the tables have no grants, everything goes through the ol_* functions):
--   teacher        adds a result with its documents. It waits (waiting = true) and is not on the website. The teacher sees only their
--                  own results and changes them only while they wait;
--   administrator  sees and changes everything, decides what is on the website and which picture is shown. Saving a waiting result accepts it.
-- Two copies of a diploma: the ORIGINAL (olymp_files.file_id) is private in R2 and never leaves the portal. A picture for the
-- website is a SECOND file (public_id), drawn in the browser with the chosen places covered (codes, numbers, QR).
-- The website reads olymp_public() while it is being built: only results with "on the website" on; without the names when
-- show_names is off, and then without the pictures and the news link too, because they show the name.

create table if not exists public.olymp_results (
  id bigint generated always as identity primary key,
  year text check (year ~ '^20\d\d/20\d\d$' and right(year, 4)::int = left(year, 4)::int + 1),    -- school year; null = not known
  held_on date check (held_on between date '2010-01-01' and date '2100-01-01'),
  stage text not null check (stage in ('school', 'district', 'region', 'republic', 'intl')),
  award text not null check (award in ('gold', 'silver', 'bronze', 'p1', 'p2', 'p3', 'prize', 'final', 'semi')),
  subject text check (subject ~ '^[a-z]{2,8}$'),
  name jsonb not null,                                      -- {kaa, en, uz, ru}: kaa is always there
  score text check (score ~ '^\d{1,4}(\.\d{1,2})?$'),
  extra jsonb not null default '{}',                        -- {kaa, en, uz, ru}: grant, voucher, a note
  people jsonb not null default '[]',                       -- [{student, name, ru, grade, letter}] in order; student = students.id or null
  teacher_slug text,
  teacher_other text check (char_length(teacher_other) <= 80),
  news text check (news ~ '^\d{4}-\d\d-\d\d-[a-z0-9-]{3,90}$'),     -- the News article about it (last part of its address)
  show_names boolean not null default true,
  published boolean not null default true,
  waiting boolean not null default false,                    -- sent by a teacher, no administrator has looked at it yet
  created_at timestamptz not null default now(),
  created_by uuid references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now(),
  updated_by uuid references public.profiles(id) on delete set null,
  deleted_at timestamptz,
  check (teacher_slug is null or teacher_other is null)
);
create table if not exists public.olymp_files (
  id bigint generated always as identity primary key,
  result_id bigint not null references public.olymp_results(id) on delete cascade,
  file_id uuid not null unique references public.files(id) on delete cascade,
  on_site boolean not null default false,                   -- the administrator wants this picture on the website
  boxes jsonb not null default '[]',                        -- covered places: [[x, y, w, h], …] as parts of the picture, 0..1
  turn int not null default 0 check (turn between 0 and 3),
  public_id uuid unique references public.files(id) on delete set null,
  created_at timestamptz not null default now()
);
create index if not exists olymp_files_result on public.olymp_files (result_id);
alter table public.olymp_results enable row level security;
alter table public.olymp_files enable row level security;
revoke all on public.olymp_results, public.olymp_files from public, anon, authenticated;

-- ===== HELPERS =====
create or replace function public.ol_words(p jsonb, p_max int)
returns jsonb language sql immutable set search_path = '' as $$
  select coalesce(jsonb_object_agg(k, v), '{}') from (
    select k, left(nullif(btrim(regexp_replace(coalesce(p ->> k, ''), '\s+', ' ', 'g')), ''), p_max) v from unnest(array['kaa', 'en', 'uz', 'ru']) k) x
  where v is not null;
$$;
create or replace function public.ol_admin()
returns uuid language plpgsql stable set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'ol: only an admin'; end if;
  return (select auth.uid());
end $$;
-- true for an administrator, false for a teacher; everybody else is refused
create or replace function public.ol_staff()
returns boolean language plpgsql stable set search_path = '' as $$
begin
  if coalesce(public.is_admin(), false) then return true; end if;
  if exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'teacher') then return false; end if;
  raise exception 'ol: only staff';
end $$;
-- may this person change this result? administrators always, a teacher only the own one that still waits
create or replace function public.ol_open(p_id bigint)
returns uuid language plpgsql stable set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean := public.ol_staff();
begin
  if not exists (select 1 from public.olymp_results where id = p_id and deleted_at is null and (adm or created_by = me)) then raise exception 'ol: gone'; end if;
  if not adm and not exists (select 1 from public.olymp_results where id = p_id and waiting) then raise exception 'ol: closed'; end if;
  return me;
end $$;
revoke all on function public.ol_words(jsonb, int), public.ol_admin(), public.ol_staff(), public.ol_open(bigint) from public, anon, authenticated;

-- ===== THE PAGE =====
create or replace function public.ol_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare adm boolean := public.ol_staff();
begin
  return coalesce((select jsonb_agg(to_jsonb(r) - 'created_by' - 'updated_by' || jsonb_build_object(
      'by', (select full_name from public.profiles where id = r.updated_by), 'sent_by', case when r.waiting then (select full_name from public.profiles where id = r.created_by) end,
      'files', coalesce((select jsonb_agg(jsonb_build_object('id', o.id, 'file_id', o.file_id, 'on_site', o.on_site, 'boxes', o.boxes, 'turn', o.turn,
          'public_id', o.public_id, 'name', f.name, 'mime', f.mime, 'size', f.size) order by o.id)
        from public.olymp_files o join public.files f on f.id = o.file_id where o.result_id = r.id), '[]')) order by r.id)
    from public.olymp_results r where adm or (r.created_by = (select auth.uid()) and r.deleted_at is null)), '[]');
end $$;

-- p: {id?, seen?, year, held_on, stage, award, subject, name, score, extra, people, teacher_slug, teacher_other, news, show_names, published}
-- seen = updated_at the page has read: when somebody else saved in between, nothing is overwritten.
create or replace function public.ol_save(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean := public.ol_staff(); a record; r public.olymp_results; old public.olymp_results; x jsonb; ppl jsonb := '[]'; nm text; g int; sid uuid; today date := (now() at time zone 'Asia/Tashkent')::date;
begin
  if p ->> 'id' is not null then
    select * into old from public.olymp_results where id = (p ->> 'id')::bigint and deleted_at is null for update;
    if not found then raise exception 'ol: gone'; end if;
    perform public.ol_open(old.id);
    if old.updated_at is distinct from (p ->> 'seen')::timestamptz then raise exception 'ol: changed'; end if;
  end if;
  begin r.held_on := nullif(p ->> 'held_on', '')::date; exception when others then raise exception 'ol: date'; end;
  if r.held_on > today or r.held_on < date '2010-01-01' then raise exception 'ol: date'; end if;
  r.year := nullif(p ->> 'year', '');
  if r.held_on is not null then   -- the school year begins in September
    r.year := (extract(year from r.held_on - interval '8 months'))::int || '/' || (extract(year from r.held_on - interval '8 months'))::int + 1;
  end if;
  if r.year is not null and (r.year !~ '^20\d\d/20\d\d$' or right(r.year, 4)::int <> left(r.year, 4)::int + 1) then raise exception 'ol: year'; end if;
  r.stage := p ->> 'stage'; r.award := p ->> 'award'; r.subject := nullif(p ->> 'subject', '');
  if r.stage is null or r.stage not in ('school', 'district', 'region', 'republic', 'intl') then raise exception 'ol: stage'; end if;
  if r.award is null or r.award not in ('gold', 'silver', 'bronze', 'p1', 'p2', 'p3', 'prize', 'final', 'semi') then raise exception 'ol: award'; end if;
  if r.subject !~ '^[a-z]{2,8}$' then raise exception 'ol: subject'; end if;
  r.name := public.ol_words(p -> 'name', 160); r.extra := public.ol_words(p -> 'extra', 240);
  if coalesce(char_length(r.name ->> 'kaa'), 0) < 3 then raise exception 'ol: name'; end if;
  r.score := replace(nullif(btrim(p ->> 'score'), ''), ',', '.');
  if r.score !~ '^\d{1,4}(\.\d{1,2})?$' then raise exception 'ol: score'; end if;
  if jsonb_typeof(p -> 'people') = 'array' then
    if jsonb_array_length(p -> 'people') > 30 then raise exception 'ol: people'; end if;
    for x in select * from jsonb_array_elements(p -> 'people') loop
      nm := left(btrim(regexp_replace(coalesce(x ->> 'name', ''), '\s+', ' ', 'g')), 80);
      if char_length(nm) < 3 then raise exception 'ol: people'; end if;
      begin sid := nullif(x ->> 'student', '')::uuid; g := nullif(x ->> 'grade', '')::int; exception when others then raise exception 'ol: people'; end;
      if g not between 1 and 11 or (sid is not null and not exists (select 1 from public.students where id = sid)) then raise exception 'ol: people'; end if;
      ppl := ppl || jsonb_build_object('student', sid, 'name', nm, 'ru', left(nullif(btrim(x ->> 'ru'), ''), 80), 'grade', g,
        'letter', case when g is not null then left(upper(nullif(btrim(x ->> 'letter'), '')), 2) end);
    end loop;
  end if;
  r.teacher_slug := nullif(p ->> 'teacher_slug', ''); r.teacher_other := left(nullif(btrim(p ->> 'teacher_other'), ''), 80);
  if r.teacher_slug is not null then
    r.teacher_other := null;
    if not exists (select 1 from public.teachers where slug = r.teacher_slug) then raise exception 'ol: teacher'; end if;
  end if;
  r.news := nullif(btrim(p ->> 'news'), '');
  if r.news !~ '^\d{4}-\d\d-\d\d-[a-z0-9-]{3,90}$' then raise exception 'ol: news'; end if;
  r.show_names := coalesce((p ->> 'show_names')::boolean, true); r.published := coalesce((p ->> 'published')::boolean, true);
  r.waiting := not adm; r.published := r.published and adm;   -- only an administrator puts something on the website
  if old.id is null then
    if not adm then
      perform pg_advisory_xact_lock(hashtextextended('ol_save:' || me::text, 0));
      if (select count(*) from public.olymp_results where created_by = me and waiting and deleted_at is null) >= 30 then raise exception 'ol: many'; end if;
    end if;
    insert into public.olymp_results (year, held_on, stage, award, subject, name, score, extra, people, teacher_slug, teacher_other, news, show_names, published, waiting, created_by, updated_by)
    values (r.year, r.held_on, r.stage, r.award, r.subject, r.name, r.score, r.extra, ppl, r.teacher_slug, r.teacher_other, r.news, r.show_names, r.published, r.waiting, me, me) returning id into r.id;
    if not adm then   -- one quiet notice per administrator: no second one while the first is unread. The olympiad only, never a student's name (Telegram)
      for a in select id from public.profiles where role = 'admin' loop
        if not exists (select 1 from public.notifications where user_id = a.id and kind = 'cert_ol_new' and read_at is null) then
          insert into public.notifications (user_id, kind, title, link) values (a.id, 'cert_ol_new', r.name ->> 'kaa', 'olympiads.html#wait');
        end if;
      end loop;
    end if;
    return r.id;
  end if;
  update public.olymp_results set year = r.year, held_on = r.held_on, stage = r.stage, award = r.award, subject = r.subject, name = r.name, score = r.score, extra = r.extra,
    people = ppl, teacher_slug = r.teacher_slug, teacher_other = r.teacher_other, news = r.news, show_names = r.show_names, published = r.published, waiting = r.waiting, updated_at = clock_timestamp(), updated_by = me where id = old.id;
  if old.waiting and adm and old.created_by is distinct from me and old.created_by is not null then
    insert into public.notifications (user_id, kind, title, link) values (old.created_by, 'cert_ol_ok', r.name ->> 'kaa', 'olympiads.html');
  end if;
  return old.id;
end $$;

-- deleting only hides: "Restore" brings the result and its documents back
create or replace function public.ol_delete(p_id bigint, p_back boolean default false)
returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := case when p_back then public.ol_admin() else public.ol_open(p_id) end;
begin
  update public.olymp_results set deleted_at = case when p_back then null else now() end, updated_at = clock_timestamp(), updated_by = me where id = p_id;
  if not found then raise exception 'ol: gone'; end if;
end $$;

-- a document: p_file = the uploaded private original. Called again for the same file it changes the choices.
create or replace function public.ol_file(p_result bigint, p_file uuid, p_on_site boolean default false, p_boxes jsonb default '[]', p_turn int default 0)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := public.ol_open(p_result); adm boolean := public.ol_staff(); res bigint;
begin
  if not exists (select 1 from public.files f join public.profiles o on o.id = f.owner_id where f.id = p_file and f.purpose = 'olympiad' and f.visibility = 'private' and f.status = 'ready' and o.role in ('admin', 'teacher') and (adm or f.owner_id = me))
     or exists (select 1 from public.olymp_files where file_id = p_file and result_id <> p_result) then raise exception 'ol: file'; end if;
  if jsonb_typeof(p_boxes) is distinct from 'array' or jsonb_array_length(p_boxes) > 40 or exists (select 1 from jsonb_array_elements(p_boxes) b where jsonb_typeof(b) <> 'array' or jsonb_array_length(b) <> 4) then raise exception 'ol: file'; end if;
  insert into public.olymp_files (result_id, file_id, on_site, boxes, turn) values (p_result, p_file, coalesce(p_on_site, false) and adm, p_boxes, coalesce(p_turn, 0))
  on conflict (file_id) do update set on_site = excluded.on_site, boxes = excluded.boxes, turn = excluded.turn returning id into res;
  return res;
end $$;
-- the covered picture for the website (null = taken off). Returns the file that was there before; the page then deletes it from R2.
create or replace function public.ol_file_public(p_id bigint, p_public uuid)
returns uuid language plpgsql security definer set search_path = '' as $$
declare me uuid := public.ol_admin(); old uuid;
begin
  select public_id into old from public.olymp_files where id = p_id for update;
  if not found then raise exception 'ol: gone'; end if;
  if p_public is not null and not exists (select 1 from public.files where id = p_public and owner_id = me and purpose = 'olympiad' and visibility = 'public' and status = 'ready' and mime = 'image/jpeg') then raise exception 'ol: file'; end if;
  update public.olymp_files set public_id = p_public where id = p_id;
  return case when old is distinct from p_public then old end;
end $$;
-- removes a document from the result; returns its files, which the page then deletes from R2
create or replace function public.ol_file_del(p_id bigint)
returns uuid[] language plpgsql security definer set search_path = '' as $$
declare f public.olymp_files;
begin
  select * into f from public.olymp_files where id = p_id;
  if not found then raise exception 'ol: gone'; end if;
  perform public.ol_open(f.result_id);
  delete from public.olymp_files where id = p_id returning * into f;
  return array_remove(array[f.file_id, f.public_id], null);
end $$;

-- ===== THE WEBSITE (anon, read while the site is being built) =====
-- never: student ids, file names, private file keys, who saved it, hidden or deleted results
create or replace function public.olymp_public()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', r.id, 'year', r.year, 'on', r.held_on, 'stage', r.stage, 'award', r.award, 'subj', r.subject, 'name', r.name, 'score', r.score, 'extra', r.extra,
      'people', case when r.show_names then (select coalesce(jsonb_agg(x - 'student' order by n), '[]') from jsonb_array_elements(r.people) with ordinality q(x, n)) else '[]' end,
      'teacher', case when r.show_names then coalesce((select jsonb_build_object('slug', t.slug, 'name', t.full_name, 'cyr', t.name_cyr) from public.teachers t where t.slug = r.teacher_slug), jsonb_build_object('name', r.teacher_other)) end,
      'news', case when r.show_names then r.news end,
      'photos', case when r.show_names then (select coalesce(jsonb_agg(f.key order by o.id), '[]') from public.olymp_files o join public.files f on f.id = o.public_id
        where o.result_id = r.id and o.on_site and f.visibility = 'public' and f.status = 'ready') else '[]' end)
    order by r.year desc nulls last, r.held_on desc nulls last, r.id), '[]')
  from public.olymp_results r where r.published and not r.waiting and r.deleted_at is null;
$$;

do $$ declare f text; begin
  foreach f in array array['ol_home()', 'ol_save(jsonb)', 'ol_delete(bigint,boolean)', 'ol_file(bigint,uuid,boolean,jsonb,int)', 'ol_file_public(bigint,uuid)', 'ol_file_del(bigint)', 'olymp_public()'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
  grant execute on function public.olymp_public() to anon;
end $$;

-- ===== THE NUMBER IN THE MENU (menu_counts of 205, one line added in place) =====
do $do$ declare d text;
begin
  if to_regprocedure('public.menu_counts()') is null then return; end if;
  d := pg_get_functiondef('public.menu_counts()'::regprocedure);
  if position('''olympiads''' in d) = 0 then
    execute replace(d, '''uploads'', case', '''olympiads'', case when adm then (select count(*) from public.olymp_results o where o.waiting and o.deleted_at is null) else 0 end,' || chr(10) || '    ''uploads'', case');
  end if;
end $do$;

-- ===== THE FIRST RESULTS: the six that were typed in _src/achieve.py until now (only into an empty list) =====
insert into public.olymp_results (year, held_on, stage, award, subject, name, score, extra, people, teacher_slug, news)
select v.year, v.held_on::date, v.stage, v.award, v.subject, v.name::jsonb, v.score, v.extra::jsonb, v.people::jsonb, v.teacher, v.news from (values
  ('2026/2027', null, 'region', 'p3', 'hist', '{"kaa": "«Tiykarǵı pán olimpiadası», tariyx — Qaraqalpaqstan Respublikalıq basqıshı", "en": "Core Subject Olympiad in History — Karakalpakstan stage", "uz": "«Asosiy fan olimpiadasi», tarix — Qoraqalpog‘iston Respublikasi bosqichi", "ru": "«Олимпиада по основным предметам», история — этап Республики Каракалпакстан"}',
    '96.6', '{}', '[{"student": null, "name": "Razatdinov Sultanbek", "ru": "Разатдинов Султанбек", "grade": 10, "letter": "B"}]', 'jarilqasinov-aynazar', '2026-12-03-sultanbek-razatdinov-wins-3rd-place-at'),
  ('2022/2023', null, 'republic', 'prize', 'math', '{"kaa": "Matematikadan Respublika pán olimpiadası, saralaw basqıshı", "en": "Republican Mathematics Olympiad, qualifying round", "uz": "Matematika bo‘yicha Respublika fan olimpiadasi, saralash bosqichi", "ru": "Республиканская олимпиада по математике, отборочный этап"}',
    null, '{"kaa": "Ekewine de PDP University-diń 12 000 000 swmlıq grantı", "en": "A 12,000,000 so‘m PDP University grant for each of them", "uz": "Ikkalasiga ham PDP Universityning 12 000 000 so‘mlik granti", "ru": "Каждому — грант PDP University на 12 000 000 сумов"}',
    '[{"student": null, "name": "Saparniyazov Artıqbay", "ru": "Сапарниязов Артыкбай", "grade": 10, "letter": null}, {"student": null, "name": "Jumabaev Ádilbek", "ru": "Жумабаев Адилбек", "grade": 11, "letter": null}]', null, '2023-02-07-two-of-our-students-win-pdp'),
  ('2025/2026', null, 'intl', 'semi', 'astro', '{"kaa": "Xalıqaralıq astronomiya hám astrofizika jarısı (IAAC 2026)", "en": "International Astronomy and Astrophysics Competition (IAAC 2026)", "uz": "Xalqaro astronomiya va astrofizika musobaqasi (IAAC 2026)", "ru": "Международное соревнование по астрономии и астрофизике (IAAC 2026)"}',
    null, '{"kaa": "Saralaw basqıshınan ótip, yarım final (Pre-Final) basqıshına qatnastı", "en": "Passed the Qualification Round and took part in the Pre-Final (semi-final) Round", "uz": "Saralash bosqichidan o‘tib, yarim final (Pre-Final) bosqichida qatnashdi", "ru": "Прошла отборочный тур и участвовала в полуфинале (Pre-Final Round)"}',
    '[{"student": null, "name": "Abdullaeva Gulnur", "ru": "Абдуллаева Гульнур", "grade": 10, "letter": null}]', null, '2026-06-15-gulnur-abdullaeva-reaches-the-semi-final'),
  ('2025/2026', '2026-05-06', 'republic', 'bronze', 'math', '{"kaa": "AKHU STEM olimpiadası", "en": "AKHU STEM Olympiad", "uz": "AKHU STEM olimpiadasi", "ru": "Олимпиада AKHU STEM"}',
    null, '{}', '[{"student": null, "name": "Tolıbaeva Hurlixa", "ru": "Толыбаева Хурлиха", "grade": 11, "letter": null}]', null, null),
  (null, null, 'republic', 'final', 'stem', '{"kaa": "AKHU STEM olimpiadası", "en": "AKHU STEM Olympiad", "uz": "AKHU STEM olimpiadasi", "ru": "Олимпиада AKHU STEM"}',
    null, '{"kaa": "MAAB akademiyasınıń 25 mln sumlıq vaucheri", "en": "25 million so‘m voucher from MAAB academy", "uz": "MAAB akademiyasining 25 mln so‘mlik vaucheri", "ru": "Ваучер академии MAAB на 25 млн сумов"}', '[]', null, null),
  (null, null, 'district', 'p3', null, '{"kaa": "Pán olimpiadası", "en": "Subject olympiad", "uz": "Fan olimpiadasi", "ru": "Предметная олимпиада"}', null, '{}', '[]', null, null)
) v(year, held_on, stage, award, subject, name, score, extra, people, teacher, news)
where not exists (select 1 from public.olymp_results);
