-- 101: Seminars of the Professional Development Day (seminars.html), part 1: schedule, topics and files, attendance, totals.
-- Safe to run twice. Needs 01 (is_admin, is_staff) and 14/15/21 (teachers, task_level).
-- Who does what:
--   managers = the admins and the director (teachers.task_level): schedule, trainers, attendance, totals for everybody;
--   the trainer of a seminar writes its topic, description and files, nothing else;
--   all staff see the schedule, topics and files, how many people came, and their own record. Never who was absent;
--   students and the public website get nothing (the website still has its own copy in _src/seminars.py).
-- The tables have no grants at all: everything goes through the functions below.

-- ===== 1. TABLES =====
create table if not exists public.sem_seminars (
  id bigint generated always as identity primary key,
  held_on date not null,
  held_at time not null default '10:00',
  topic text check (char_length(topic) <= 300),
  topic_tr jsonb,                                        -- {en,uz,ru} copied from the website; dropped when the topic is rewritten
  about text check (char_length(about) <= 3000),
  about_tr jsonb,
  files jsonb not null default '[]'::jsonb check (jsonb_typeof(files) = 'array' and jsonb_array_length(files) <= 10),
  guests text check (char_length(guests) <= 1000),       -- people on the sheet who are not in the staff list
  cancelled boolean not null default false,
  updated_at timestamptz not null default now(),
  created_at timestamptz not null default now()
);
create index if not exists sem_seminars_day on public.sem_seminars (held_on);

create table if not exists public.sem_trainers (
  seminar_id bigint not null references public.sem_seminars(id) on delete cascade,
  slug text not null references public.teachers(slug) on delete cascade on update cascade,
  primary key (seminar_id, slug)
);
create index if not exists sem_trainers_slug on public.sem_trainers (slug);

-- one row = this person came. No rows at all = attendance was not entered (nobody is counted as absent then)
create table if not exists public.sem_attendance (
  seminar_id bigint not null references public.sem_seminars(id) on delete cascade,
  slug text not null references public.teachers(slug) on delete cascade on update cascade,
  marked_by uuid references public.profiles(id) on delete set null,
  marked_at timestamptz not null default now(),
  primary key (seminar_id, slug)
);
create index if not exists sem_attendance_slug on public.sem_attendance (slug);

alter table public.sem_seminars enable row level security;
alter table public.sem_trainers enable row level security;
alter table public.sem_attendance enable row level security;
revoke all on public.sem_seminars, public.sem_trainers, public.sem_attendance from public, anon, authenticated;

-- ===== 2. HELPERS =====
create or replace function public.sem_can_manage()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(public.is_admin(), false) or exists (
    select 1 from public.teachers t join public.profiles p on p.id = t.profile_id
     where t.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin') and t.task_level = 'director');
$$;

create or replace function public.sem_me()
returns text language sql stable security definer set search_path = '' as $$
  select t.slug from public.teachers t where t.profile_id = (select auth.uid()) order by t.slug limit 1;
$$;

create or replace function public.sem_leads(p_id bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(public.is_staff(), false) and exists (select 1 from public.sem_trainers r where r.seminar_id = p_id and r.slug = public.sem_me());
$$;

create or replace function public.sem_year(p_day date)
returns text language sql immutable set search_path = '' as $$
  select case when extract(month from p_day) >= 8 then extract(year from p_day)::int || '-' || (extract(year from p_day)::int + 1)
              else (extract(year from p_day)::int - 1) || '-' || extract(year from p_day)::int end;
$$;

create or replace function public.sem_today()
returns date language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;

-- files: our own storage only ("r2:<id>"), or an entry that was already there (copied from the website)
create or replace function public.sem_clean_files(p_new jsonb, p_old jsonb)
returns jsonb language sql immutable set search_path = '' as $$
  select coalesce(jsonb_agg(case when p_old @> jsonb_build_array(f) then f
           else jsonb_build_object('path', f->>'path', 'name', left(f->>'name', 200), 'size', f->'size', 'type', left(f->>'type', 100)) end order by n), '[]'::jsonb)
    from jsonb_array_elements(case when jsonb_typeof(p_new) = 'array' then p_new else '[]'::jsonb end) with ordinality x(f, n)
   where p_old @> jsonb_build_array(f) or f->>'path' ~ '^r2:[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$';
$$;

-- ===== 3. READING =====
create or replace function public.sem_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare mng boolean := public.sem_can_manage(); me text := public.sem_me();
begin
  if not coalesce(public.is_staff(), false) then raise exception 'sem: no rights'; end if;
  return jsonb_build_object('manage', mng, 'me', me, 'today', public.sem_today(),
    'people', case when mng then (select jsonb_agg(jsonb_build_object('slug', t.slug, 'name', t.full_name, 'role', coalesce(t.position, t.subject),
                 'kind', t.kind, 'account', t.profile_id is not null) order by t.full_name)
                 from public.teachers t where t.kind in ('leader', 'teacher')) end,
    'seminars', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'year', public.sem_year(s.held_on), 'held_on', s.held_on,
        'held_at', to_char(s.held_at, 'HH24:MI'), 'topic', s.topic, 'topic_tr', s.topic_tr, 'about', s.about, 'about_tr', s.about_tr,
        'files', s.files, 'cancelled', s.cancelled, 'guests', case when mng then s.guests end,
        'trainers', coalesce((select jsonb_agg(jsonb_build_object('slug', t.slug, 'name', t.full_name, 'role', coalesce(t.position, t.subject)) order by t.full_name)
                      from public.sem_trainers r join public.teachers t on t.slug = r.slug where r.seminar_id = s.id), '[]'::jsonb),
        'lead', exists (select 1 from public.sem_trainers r where r.seminar_id = s.id and r.slug = me),
        'mine', exists (select 1 from public.sem_attendance a where a.seminar_id = s.id and a.slug = me),
        'count', (select count(*) from public.sem_attendance a where a.seminar_id = s.id),
        'came', case when mng then coalesce((select jsonb_agg(a.slug order by a.slug) from public.sem_attendance a where a.seminar_id = s.id), '[]'::jsonb) end)
        order by s.held_on, s.id) from public.sem_seminars s), '[]'::jsonb));
end $$;

-- ===== 4. WRITING =====
-- p holds only the fields that changed. A trainer may send topic, about and files; everything else is for managers.
create or replace function public.sem_save(p_id bigint, p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare s public.sem_seminars; mng boolean := public.sem_can_manage(); new_id bigint; tr text[]; d date;
begin
  if p_id is null then
    if not mng then raise exception 'sem: no rights'; end if;
  else
    if not (mng or public.sem_leads(p_id)) then raise exception 'sem: no rights'; end if;
    select * into s from public.sem_seminars where id = p_id for update;
    if s.id is null then raise exception 'sem: not found'; end if;
    if not mng and exists (select 1 from jsonb_object_keys(p) k where k not in ('topic', 'about', 'files')) then raise exception 'sem: no rights'; end if;
  end if;
  if p ? 'held_on' or p_id is null then
    d := nullif(p->>'held_on', '')::date;
    if d is null then raise exception 'sem: date'; end if;
    if extract(isodow from d) = 7 then raise exception 'sem: sunday'; end if;
    if d > public.sem_today() and exists (select 1 from public.sem_attendance where seminar_id = p_id) then raise exception 'sem: marked'; end if;
  end if;
  if p ? 'trainers' or p_id is null then
    select array_agg(distinct x) into tr from jsonb_array_elements_text(coalesce(p->'trainers', '[]'::jsonb)) x join public.teachers t on t.slug = x;
    if tr is null then raise exception 'sem: trainer'; end if;
  end if;
  if p_id is null then
    insert into public.sem_seminars (held_on) values (d) returning id into new_id;
    select * into s from public.sem_seminars where id = new_id;
  else new_id := p_id; end if;
  update public.sem_seminars set
    held_on = coalesce(d, held_on),
    held_at = coalesce(nullif(p->>'held_at', '')::time, held_at),
    topic = case when p ? 'topic' then nullif(trim(p->>'topic'), '') else topic end,
    topic_tr = case when p ? 'topic' and nullif(trim(p->>'topic'), '') is distinct from topic then null else topic_tr end,
    about = case when p ? 'about' then nullif(trim(p->>'about'), '') else about end,
    about_tr = case when p ? 'about' and nullif(trim(p->>'about'), '') is distinct from about then null else about_tr end,
    files = case when p ? 'files' then public.sem_clean_files(p->'files', s.files) else files end,
    guests = case when p ? 'guests' then nullif(trim(p->>'guests'), '') else guests end,
    cancelled = coalesce((p->>'cancelled')::boolean, cancelled),
    updated_at = now() where id = new_id;
  if tr is not null then
    delete from public.sem_trainers where seminar_id = new_id and slug <> all (tr);
    insert into public.sem_trainers (seminar_id, slug) select new_id, unnest(tr) on conflict do nothing;
  end if;
  return new_id;
end $$;

create or replace function public.sem_mark(p_id bigint, p_slug text, p_came boolean)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.sem_seminars;
begin
  if not public.sem_can_manage() then raise exception 'sem: no rights'; end if;
  select * into s from public.sem_seminars where id = p_id for update;
  if s.id is null or not exists (select 1 from public.teachers where slug = p_slug) then raise exception 'sem: not found'; end if;
  if s.cancelled then raise exception 'sem: cancelled'; end if;
  if s.held_on > public.sem_today() then raise exception 'sem: future'; end if;
  if p_came then insert into public.sem_attendance (seminar_id, slug, marked_by) values (p_id, p_slug, (select auth.uid())) on conflict do nothing;
  else delete from public.sem_attendance where seminar_id = p_id and slug = p_slug; end if;
end $$;

-- a seminar with attendance is part of people's records: it can be cancelled, not deleted
create or replace function public.sem_delete(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.sem_can_manage() then raise exception 'sem: no rights'; end if;
  perform 1 from public.sem_seminars where id = p_id for update;
  if exists (select 1 from public.sem_attendance where seminar_id = p_id) then raise exception 'sem: marked'; end if;
  delete from public.sem_seminars where id = p_id;
end $$;

-- ===== 5. WHO MAY CALL WHAT =====
revoke all on function public.sem_can_manage(), public.sem_me(), public.sem_leads(bigint), public.sem_year(date), public.sem_today(), public.sem_clean_files(jsonb, jsonb),
  public.sem_home(), public.sem_save(bigint, jsonb), public.sem_mark(bigint, text, boolean), public.sem_delete(bigint) from public, anon, authenticated;
grant execute on function public.sem_home(), public.sem_save(bigint, jsonb), public.sem_mark(bigint, text, boolean), public.sem_delete(bigint) to authenticated;

-- ===== 6. FIRST FILL (only while the table is empty): the 2026-2027 schedule of the website, _src/seminars.py, 17 Dec 2026 =====
-- trainers are found by their Cyrillic name; 28 Nov: the signed sheet (one name on it is not in the staff list: kept in "guests")
do $$
declare r record; n bigint;
begin
  if exists (select 1 from public.sem_seminars) then return; end if;
  for r in select * from (values
    ('2026-09-19', '["Давирханов Женисбай"]', 'Anıq pánlerdi oqıtıwda gamifikaciya elementlerinen paydalanıw', '{"en": "Using gamification in teaching the exact sciences", "uz": "Aniq fanlarni o‘qitishda gamifikatsiya elementlaridan foydalanish", "ru": "Использование элементов геймификации в преподавании точных наук"}', null, null, '[]', null, '[]'),
    ('2026-09-26', '["Арзибаев Толисбай"]', 'Xudojnik Leonardo da Vinci ómiri hám dóretiwshiligi', '{"en": "The life and work of the artist Leonardo da Vinci", "uz": "Rassom Leonardo da Vinchi hayoti va ijodi", "ru": "Жизнь и творчество художника Леонардо да Винчи"}', null, null, '[]', null, '[]'),
    ('2026-10-03', '["Жангабаева Наргиза"]', 'VARK modeli hám robotlar haqqında', '{"en": "The VARK model and robots", "uz": "VARK modeli va robotlar haqida", "ru": "Модель VARK и роботы"}', null, null, '[]', null, '[]'),
    ('2026-10-10', '["Исмайлова Гулмира", "Қутлимуратов Сарманбек"]', '«Ózbek tiline mámleketlik til biyligi berilgenine 32 jıl» tolıwı múnásibeti menen', '{"en": "Marking 32 years since Uzbek was given state language status", "uz": "«O‘zbek tiliga davlat tili maqomi berilganiga 32 yil» munosabati bilan", "ru": "К 32-летию придания узбекскому языку статуса государственного"}', null, null, '[]', null, '[]'),
    ('2026-10-17', '["Қудайбергенов Махмут"]', 'Racional awqatlanıw', '{"en": "Healthy, balanced nutrition", "uz": "Ratsional ovqatlanish", "ru": "Рациональное питание"}', null, null, '[]', null, '[]'),
    ('2026-10-24', '["Жарилқасинов Айназар"]', 'Tariyx pániniń rawajlanıw basqıshları: dáslepki jazıwdan jasalma intellektke shekem', '{"en": "Stages in the development of history: from the first writing to artificial intelligence", "uz": "Tarix fanining rivojlanish bosqichlari: dastlabki yozuvdan sun’iy intellektgacha", "ru": "Этапы развития истории: от первой письменности до искусственного интеллекта"}', null, null, '[]', null, '[]'),
    ('2026-10-31', '["Елмуратова Тоти"]', 'Qızıqlı biologiya', '{"en": "Fascinating biology", "uz": "Qiziqarli biologiya", "ru": "Занимательная биология"}', null, null, '[]', null, '[]'),
    ('2026-11-07', '["Сейтназаров Темирбек"]', 'AK-47 avtomatı, F-1 hám RGD-5 qol granataları', '{"en": "The AK-47 rifle and the F-1 and RGD-5 hand grenades", "uz": "AK-47 avtomati, F-1 va RGD-5 qo‘l granatalari", "ru": "Автомат АК-47, ручные гранаты Ф-1 и РГД-5"}', null, null, '[]', null, '[]'),
    ('2026-11-14', '["Ислам Пирниязов"]', '«Pedagog statusı»: qarar hám hújjetler menen tanısıw', '{"en": "“Teacher status”: an introduction to the decree and documents", "uz": "«Pedagog maqomi»: qaror va hujjatlar bilan tanishtiruv", "ru": "«Статус педагога»: знакомство с постановлением и документами"}', null, null, '[]', null, '[]'),
    ('2026-11-28', '["Қарлибаева Гулшахра"]', 'Ana tilimiz imkaniyatları', '{"en": "The possibilities of our native language", "uz": "Ona tilimiz imkoniyatlari", "ru": "Возможности родного языка"}', 'Seminar 1-dekabr — qaraqalpaq tiline mámleketlik til biyligi berilgen kúnge (1989-jıl) baǵıshlandı; bıyıl bul waqıyaǵa 37 jıl. Muǵallimler toparlarǵa bólinip, ana tilimizdiń imkaniyatları boyınsha tapsırmalar orınladı hám óz jumısların tanıstırdı.', '{"en": "The seminar was dedicated to 1 December, the day the Karakalpak language was given state language status (1989); this year marks 37 years. Teachers worked in groups on tasks about the possibilities of our native language and presented their work.", "uz": "Seminar 1-dekabr — qoraqalpoq tiliga davlat tili maqomi berilgan kunga (1989-yil) bag‘ishlandi; bu yil ushbu voqeaga 37 yil to‘ladi. O‘qituvchilar guruhlarga bo‘linib, ona tilimiz imkoniyatlari bo‘yicha topshiriqlarni bajarishdi va o‘z ishlarini taqdim etishdi.", "ru": "Семинар был посвящён 1 декабря — дню, когда каракалпакскому языку был придан статус государственного (1989); в этом году исполняется 37 лет. Учителя работали в группах над заданиями о возможностях родного языка и представили свои работы."}', '[]', 'Ótebaeva Gulbahar', '["alimbek-jumamuratov", "baxtiyar-perdebaev", "feruza-seytnazarova", "salieva-elmira", "qarlibaeva-gulshaxra", "oserbaeva-zulfiya", "temirxanova-aynura", "amanbaeva-quralay", "jalgasova-orkenay", "uzaqbaeva-aysanem", "aynazarov-qurbanazar", "aynazarov-ajiniyaz", "sarsenbaev-daniyar", "artikova-shaxnoza", "qurbanbaeva-malika", "zaripbaev-ajinyaz", "elmuratova-toti", "uteshova-gulbaxar", "qudaybergenov-maxmut", "arzibaev-tolisbay"]'),
    ('2026-12-05', '["Жалғасова Оркенай"]', '«COMPASS» joybarı: Evropa universitetlerine hám 100% grantlarǵa jol', '{"en": "Project COMPASS: the path to European universities and 100% scholarships", "uz": "«COMPASS» loyihasi: Yevropa universitetlari va 100% grantlarga yo‘l", "ru": "Проект «COMPASS»: путь в европейские университеты и к 100% стипендиям"}', 'Inglis tili muǵallimi Órkenay Jalǵasova «COMPASS» joybarın — 10–11-klass oqıwshılarına shet elde, ásirese Evropada grant penen oqıwǵa tayarlanıwda biypul járdem beretuǵın mentorlıq baǵdarlamasın tanıstırdı. Ol óz tájiriybesi menen bólisti: bakalavriattı Slovakiyada tolıq qarjılandırıw menen, magistraturanı Italiyadaǵı Bolonya universitetinde 100% grant penen oqıǵan. Seminarda Evropa universitetleriniń artıqmashlıqları, tiykarǵı elleri (Italiya — ER.GO grantı, jılına 7 000 evroǵa shekem; Slovakiya; Túrkiya; AQSh; Malayziya), mútajlikke hám tabısqa tiykarlanǵan grantlar, tabıslı hújjettiń 4 tiykarı (IELTS 6.0–6.5, joqarı GPA, motivaciya xatı, Europass CV), 10-klasstan baslap tayarlıq kestesi hám kerekli hújjetler dizimi, «El-yurt umidi» qorı haqqında aytıldı. Muǵallimler toparlarda interaktiv tapsırmalar orınladı.', '{"en": "English teacher Orkenay Jalgasova presented Project COMPASS, a free mentorship programme that helps 10th and 11th graders prepare to study abroad on scholarships, especially in Europe. She shared her own path: a fully funded bachelor’s degree in Slovakia and a master’s at the University of Bologna in Italy on a 100% scholarship. The seminar covered why European universities are worth it, the main destinations (Italy with ER.GO grants of up to €7,000 a year, Slovakia, Turkey, the USA and Malaysia), need-based and merit-based grants, the four pillars of a strong application (IELTS 6.0–6.5, a strong GPA, a motivation letter and a Europass CV), a timeline starting in 10th grade, the documents students need, and the El-yurt umidi foundation. Teachers also worked in groups on interactive tasks.", "uz": "Ingliz tili o‘qituvchisi O‘rkenay Jalg‘asova «COMPASS» loyihasini — 10–11-sinf o‘quvchilariga chet elda, ayniqsa Yevropada grant asosida o‘qishga tayyorlanishda bepul yordam beradigan mentorlik dasturini taqdim etdi. U o‘z tajribasi bilan o‘rtoqlashdi: bakalavriatni Slovakiyada to‘liq moliyalashtirish bilan, magistraturani Italiyadagi Boloniya universitetida 100% grant bilan o‘qigan. Seminarda Yevropa universitetlarining afzalliklari, asosiy davlatlar (Italiya — ER.GO granti, yiliga 7 000 yevrogacha; Slovakiya; Turkiya; AQSh; Malayziya), ehtiyojga va yutuqqa asoslangan grantlar, muvaffaqiyatli hujjatning 4 asosi (IELTS 6.0–6.5, yuqori GPA, motivatsion xat, Europass CV), 10-sinfdan boshlanadigan tayyorgarlik jadvali va kerakli hujjatlar ro‘yxati, «El-yurt umidi» jamg‘armasi haqida so‘z bordi. O‘qituvchilar guruhlarda interaktiv topshiriqlarni bajarishdi.", "ru": "Учитель английского языка Оркенай Жалгасова представила проект «COMPASS» — бесплатную программу наставничества, которая помогает ученикам 10–11 классов готовиться к учёбе за рубежом по грантам, прежде всего в Европе. Она поделилась своим опытом: бакалавриат в Словакии с полным финансированием и магистратура в Болонском университете (Италия) со 100% стипендией. На семинаре говорили о преимуществах европейских вузов, основных странах (Италия — грант ER.GO до 7 000 евро в год, Словакия, Турция, США, Малайзия), грантах по нуждаемости и по успеваемости, четырёх основах сильной заявки (IELTS 6.0–6.5, высокий GPA, мотивационное письмо, Europass CV), графике подготовки начиная с 10 класса, необходимых документах и фонде «El-yurt umidi». Учителя также выполняли интерактивные задания в группах."}', '[{"path": "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/general/2026/12/4eb5ba7c-7120-45bf-8f25-fea2f48fc069-2026-12-05-compass-en.pdf", "name": "«COMPASS» prezentaciyası (inglis tilinde)", "size": 3233792, "type": "application/pdf"}, {"path": "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/general/2026/12/ca1b288f-d819-4068-a25e-6b88d49d2256-2026-12-05-compass-kaa.pdf", "name": "«COMPASS» tayarlıq kursı (qaraqalpaqsha)", "size": 540672, "type": "application/pdf"}]', null, '[]'),
    ('2026-12-12', '["Узақбаева Айсанем"]', null, null, null, null, '[]', null, '[]'),
    ('2026-12-19', '["Айназаров Қурбаназар"]', null, null, null, null, '[]', null, '[]'),
    ('2026-12-26', '["Бегалиева Жарқин"]', null, null, null, null, '[]', null, '[]'),
    ('2026-12-29', '["Қурбанбаева Малика"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-04', '["Тулепов Султан"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-05', '["Аташов Азиз"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-07', '["Бердибаев Саламат"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-09', '["Умирбекова Фатима"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-16', '["Артикова Шахноза"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-23', '["Зарипбаев Ажиняз"]', null, null, null, null, '[]', null, '[]'),
    ('2027-01-30', '["Айтмуратова Дилфуза"]', null, null, null, null, '[]', null, '[]'),
    ('2027-02-06', '["Тажимуратова Зияда"]', null, null, null, null, '[]', null, '[]'),
    ('2027-02-13', '["Жолдасбаев Базарбай"]', null, null, null, null, '[]', null, '[]'),
    ('2027-02-20', '["Кеунимжаев Абдуғаний"]', null, null, null, null, '[]', null, '[]'),
    ('2027-02-27', '["Есбергенов Атабек"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-06', '["Мамутова Зинехан"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-13', '["Шукириллаев Науризбай"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-20', '["Дилмуратов Дамир"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-23', '["Ережепов Зухратдин"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-24', '["Утениязова Абадан"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-25', '["Утешова Гулбахар"]', null, null, null, null, '[]', null, '[]'),
    ('2027-03-27', '["Сарсенбаев Данияр"]', null, null, null, null, '[]', null, '[]'),
    ('2027-04-03', '["Худайбергенова Қумар"]', null, null, null, null, '[]', null, '[]'),
    ('2027-04-10', '["Темирханова Айнура"]', null, null, null, null, '[]', null, '[]'),
    ('2027-04-17', '["Сапаров Мансур"]', null, null, null, null, '[]', null, '[]'),
    ('2027-04-24', '["Салиева Элмира"]', 'Zamanagóy muǵallimniń 7 sırı', '{"en": "7 secrets of a modern teacher", "uz": "Zamonaviy o‘qituvchining 7 siri", "ru": "7 секретов современного учителя"}', null, null, '[]', null, '[]'),
    ('2027-05-01', '["Айназаров Ажинияз"]', null, null, null, null, '[]', null, '[]'),
    ('2027-05-08', '["Аманбаева Қуралай"]', null, null, null, null, '[]', null, '[]'),
    ('2027-05-15', '["Оразалиева Рисгул"]', null, null, null, null, '[]', null, '[]'),
    ('2027-05-22', '["Назбергенова Зияда"]', null, null, null, null, '[]', null, '[]'),
    ('2027-05-29', '["Пиримбетов Алписбай"]', null, null, null, null, '[]', null, '[]'),
    ('2027-06-05', '["Осербаева Зулфия"]', null, null, null, null, '[]', null, '[]')
  ) v(d, who, topic, topic_tr, about, about_tr, files, guests, came) loop
    insert into public.sem_seminars (held_on, held_at, topic, topic_tr, about, about_tr, files, guests)
      values (r.d::date, '10:00', r.topic, r.topic_tr::jsonb, r.about, r.about_tr::jsonb, r.files::jsonb, r.guests) returning id into n;
    insert into public.sem_trainers (seminar_id, slug) select n, t.slug from public.teachers t where t.name_cyr in (select jsonb_array_elements_text(r.who::jsonb));
    insert into public.sem_attendance (seminar_id, slug) select n, t.slug from public.teachers t where t.slug in (select jsonb_array_elements_text(r.came::jsonb));
  end loop;
end $$;
