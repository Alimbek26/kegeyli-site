-- 14 · Teachers in the portal: list of teachers (from the website), linking teacher accounts, class-teacher rights (5 Dec 2026)
-- The website (teachers.py / heads.py) stays the source: _src/portal_data.py writes portal/data/teachers.json; this table
-- keeps only what the database needs: who the teacher is (for matching accounts) and which classes they lead.

create table if not exists public.teachers (
  slug text primary key,                 -- same as the website page teachers/<slug>/
  full_name text not null,               -- Latin, as on the website
  name_cyr text,
  subject text,
  head_classes text[] not null default '{}',
  profile_id uuid unique references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now()
);
alter table public.teachers enable row level security;
drop policy if exists teachers_read on public.teachers;
create policy teachers_read on public.teachers for select to authenticated using (public.is_member());
drop policy if exists teachers_admin on public.teachers;
create policy teachers_admin on public.teachers for all to authenticated using (public.is_admin()) with check (public.is_admin());
revoke all on public.teachers from anon;
grant select on public.teachers to authenticated;
grant insert, update, delete on public.teachers to authenticated;

-- Class-teacher rights follow the website: when a teacher's account is linked, they become head of their classes
-- (this year's classes with the same names); when unlinked, those rights are removed.
create or replace function public.sync_teacher_heads(p_slug text)
returns void language plpgsql security definer set search_path to '' as $$
declare t public.teachers; c record;
begin
  select * into t from public.teachers where slug = p_slug;
  if not found then return; end if;
  if t.profile_id is null then return; end if;
  for c in select cl.id from public.classes cl join public.academic_years y on y.id = cl.year_id and y.is_current
           where cl.name = any(t.head_classes) loop
    delete from public.teacher_classes where class_id = c.id and role = 'head' and profile_id <> t.profile_id;
    insert into public.teacher_classes (profile_id, class_id, role) values (t.profile_id, c.id, 'head') on conflict do nothing;
  end loop;
end $$;
revoke all on function public.sync_teacher_heads(text) from public, anon, authenticated;

create or replace function public.teachers_after_link()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if tg_op = 'UPDATE' and old.profile_id is not null and old.profile_id is distinct from new.profile_id then
    delete from public.teacher_classes where profile_id = old.profile_id and role = 'head'
      and class_id in (select id from public.classes where name = any(old.head_classes));
  end if;
  perform public.sync_teacher_heads(new.slug);
  return new;
end $$;
drop trigger if exists teachers_after_link on public.teachers;
create trigger teachers_after_link after insert or update of profile_id, head_classes on public.teachers
  for each row execute function public.teachers_after_link();

-- Automatic: a teacher account links when its name fits exactly one teacher (same rule as for students: words in any order,
-- spelling variants, short forms). Only approved teacher/admin accounts.
create or replace function public.auto_link_teacher(p_profile uuid)
returns text language plpgsql security definer set search_path to '' as $$
declare p public.profiles; sl text; n int;
begin
  select * into p from public.profiles where id = p_profile;
  if not found or p.role not in ('teacher', 'admin') then return null; end if;
  if exists (select 1 from public.teachers where profile_id = p_profile) then return null; end if;
  select count(*), min(t.slug) into n, sl from public.teachers t
   where t.profile_id is null and (public.name_words_fit(p.full_name, t.full_name) or public.name_words_fit(p.full_name, coalesce(t.name_cyr, '')));
  if n <> 1 then return null; end if;
  update public.teachers set profile_id = p_profile, updated_at = now() where slug = sl and profile_id is null;
  return sl;
end $$;
revoke all on function public.auto_link_teacher(uuid) from public, anon, authenticated;

create or replace function public.profiles_auto_link()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if new.role = 'student' then perform public.auto_link_student(new.id); end if;
  if new.role in ('teacher', 'admin') then perform public.auto_link_teacher(new.id); end if;
  return new;
end $$;

create or replace function public.link_teacher_account(p_slug text, p_profile uuid)
returns void language plpgsql security definer set search_path to '' as $$
begin
  perform public.require_admin();
  if p_profile is not null and not exists (select 1 from public.profiles where id = p_profile and role in ('teacher', 'admin')) then
    raise exception 'That account is not an approved teacher';
  end if;
  update public.teachers set profile_id = null, updated_at = now() where profile_id = p_profile and slug <> p_slug;
  update public.teachers set profile_id = p_profile, updated_at = now() where slug = p_slug;
end $$;
revoke all on function public.link_teacher_account(text, uuid) from public, anon;
grant execute on function public.link_teacher_account(text, uuid) to authenticated;

-- Teachers from the website (re-run after teachers change; keeps existing links)
insert into public.teachers (slug, full_name, name_cyr, subject, head_classes) values
  ('aynazarov-ajiniyaz', 'Aynazarov Ajiniyaz', 'Айназаров Ажинияз', 'Matematika', array[]::text[]),
  ('aynazarov-qurbanazar', 'Aynazarov Qurbanazar', 'Айназаров Қурбаназар', 'Matematika', array['5-A']::text[]),
  ('aytmuratova-dilfuza', 'Aytmuratova Dilfuza', 'Айтмуратова Дилфуза', 'Ingliz tili', array[]::text[]),
  ('amanbaeva-quralay', 'Amanbaeva Quralay', 'Аманбаева Қуралай', 'Ingliz tili', array[]::text[]),
  ('arzibaev-tolisbay', 'Arzibaev Tolisbay', 'Арзибаев Толисбай', 'Súwretlew óneri (ART)', array[]::text[]),
  ('artikova-shaxnoza', 'Artikova Shaxnoza', 'Артикова Шахноза', 'Fizika', array[]::text[]),
  ('atashov-aziz', 'Atashov Aziz', 'Аташов Азиз', 'Ximiya', array[]::text[]),
  ('begalieva-jarqin', 'Begalieva Jarqin', 'Бегалиева Жарқин', 'Qaraqalpaq tili hám ádebiyatı', array['5-B']::text[]),
  ('berdibaev-salamat', 'Berdibaev Salamat', 'Бердибаев Саламат', 'Matematika', array[]::text[]),
  ('davirxanov-jenisbay', 'Daurxanov Jenisbay Torexan ulı', 'Давирханов Женисбай', 'Matematika', array['10-B']::text[]),
  ('dilmuratov-damir', 'Dilmuratov Damir', 'Дилмуратов Дамир', 'Matematika', array[]::text[]),
  ('elmuratova-toti', 'Elmuratova Toti', 'Елмуратова Тоти', 'Biologiya', array['10-C']::text[]),
  ('erejepov-zuxratdin', 'Erejepov Zuxratdin', 'Ережепов Зухратдин', 'Dene tárbiyası', array['7-B']::text[]),
  ('esbergenov-atabek', 'Esbergenov Atabek', 'Есбергенов Атабек', 'Matematika', array[]::text[]),
  ('jalgasova-orkenay', 'Jalǵasova Orkenay', 'Жалғасова Оркенай', 'Ingliz tili', array[]::text[]),
  ('jangabaeva-nargiza', 'Jangabaeva Nargiza', 'Жангабаева Наргиза', 'Robototexnika', array[]::text[]),
  ('jarilqasinov-aynazar', 'Jarilqasinov Aynazar', 'Жарилқасинов Айназар', 'Tariyx', array[]::text[]),
  ('joldasbaev-bazarbay', 'Joldasbaev Bazarbay', 'Жолдасбаев Базарбай', 'Qaraqalpaq tili hám ádebiyatı', array['9-C']::text[]),
  ('zaripbaev-ajinyaz', 'Zaripbaev Ajinyaz', 'Зарипбаев Ажиняз', 'Informatika', array[]::text[]),
  ('ismaylova-gulmira', 'Ismaylova Gulmira', 'Исмайлова Гулмира', 'Ózbek tili (mámleketlik til)', array[]::text[]),
  ('keunimjaev-abduganiy', 'Keunimjaev Abduǵaniy', 'Кеунимжаев Абдуғаний', 'Fizika', array[]::text[]),
  ('mamutova-zinexan', 'Mamutova Zinexan', 'Мамутова Зинехан', 'Ingliz tili', array[]::text[]),
  ('nazbergenova-ziyada', 'Nazbergenova Ziyada', 'Назбергенова Зияда', 'Ingliz tili', array['10-A']::text[]),
  ('orazalieva-risgul', 'Orazalieva Risgul', 'Оразалиева Рисгул', 'Matematika', array['8-A']::text[]),
  ('oserbaeva-zulfiya', 'Oserbaeva Zulfiya', 'Осербаева Зулфия', 'Ingliz tili', array['8-B']::text[]),
  ('pirimbetov-alpisbay', 'Pirimbetov Alpisbay', 'Пиримбетов Алписбай', 'Matematika', array[]::text[]),
  ('salieva-elmira', 'Salieva Elmira', 'Салиева Элмира', 'Qaraqalpaq tili hám ádebiyatı', array['9-A']::text[]),
  ('saparov-mansur', 'Saparov Mansur', 'Сапаров Мансур', 'Matematika', array[]::text[]),
  ('sarsenbaev-daniyar', 'Sarsenbaev Daniyar', 'Сарсенбаев Данияр', 'Fizika', array['11-B']::text[]),
  ('seytnazarov-temirbek', 'Seytnazarov Temirbek', 'Сейтназаров Темирбек', 'Shaqırıwǵa shekemgi baslanǵısh tayarlıq', array[]::text[]),
  ('tajimuratova-ziyada', 'Tajimuratova Ziyada', 'Тажимуратова Зияда', 'Ximiya', array['11-A']::text[]),
  ('temirxanova-aynura', 'Temirxanova Aynura', 'Темирханова Айнура', 'Ingliz tili', array[]::text[]),
  ('tulepov-sultan', 'Tulepov Sultan', 'Тулепов Султан', 'Tariyx', array[]::text[]),
  ('uzaqbaeva-aysanem', 'Uzaqbaeva Aysanem', 'Узақбаева Айсанем', 'Rus tili', array[]::text[]),
  ('umirbekova-fatima', 'Umirbekova Fatima', 'Умирбекова Фатима', 'Biologiya', array[]::text[]),
  ('uteniyazova-abadan', 'Uteniyazova Abadan', 'Утениязова Абадан', 'Ximiya', array[]::text[]),
  ('uteshova-gulbaxar', 'Uteshova Gulbaxar', 'Утешова Гулбахар', 'Tárbiya', array[]::text[]),
  ('xudaybergenova-qumar', 'Xudaybergenova Qumar', 'Худайбергенова Қумар', 'Matematika', array['6-B']::text[]),
  ('shukirillaev-naurizbay', 'Shukirillaev Naurizbay', 'Шукириллаев Науризбай', 'Informatika', array['9-B']::text[]),
  ('qarlibaeva-gulshaxra', 'Qarlibaeva Gulshaxra', 'Қарлибаева Гулшахра', 'Qaraqalpaq tili hám ádebiyatı', array['6-A']::text[]),
  ('qudaybergenov-maxmut', 'Qudaybergenov Maxmut', 'Қудайбергенов Махмут', 'Geografiya', array['7-C']::text[]),
  ('qurbanbaeva-malika', 'Qurbanbaeva Malika', 'Қурбанбаева Малика', 'Fizika', array[]::text[]),
  ('qutlimuratov-sarmanbek', 'Qutlimuratov Sarmanbek', 'Қутлимуратов Сарманбек', 'Ózbek tili (mámleketlik til)', array['7-A']::text[]),
  ('begdullaev-dastanbek', 'Begdullaev Dastanbek', 'Бегдуллаев Дастанбек', 'Rus tili', array[]::text[])
on conflict (slug) do update set full_name = excluded.full_name, name_cyr = excluded.name_cyr, subject = excluded.subject,
  head_classes = excluded.head_classes, updated_at = now();

do $$ declare r record; begin
  for r in select id from public.profiles where role in ('teacher', 'admin') loop perform public.auto_link_teacher(r.id); end loop;
end $$;
