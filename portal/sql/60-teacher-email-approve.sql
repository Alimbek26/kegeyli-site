-- =====================================================================
-- Kegeyli portal · 60: teachers whose e-mail is on the school list are approved automatically (9 Dec 2026)
-- Needs 58, 59. Safe to run again.
--
--  · staff_emails: work e-mails from _src/emails.py (already public on the staff profiles of kegeyliqm.uz),
--    key = the same name as in that file (Cyrillic for teachers, Latin for leadership) → teachers.name_cyr / full_name.
--    When emails.py changes, re-run this file (the list is replaced).
--  · reg_after_join(): a 'pending' teacher sign-up whose CONFIRMED e-mail (email link opened, or Google) is on the list
--    becomes 'teacher' at once and is joined to their teachers row (if that row has no account yet).
--    The admins still get a notice. Other teacher sign-ups wait for approval as before.
--    The school join code (59) is still needed to sign up at all.
-- =====================================================================

create table if not exists public.staff_emails (
  email text primary key,
  name_key text not null
);
alter table public.staff_emails enable row level security;
revoke all on public.staff_emails from public, anon, authenticated;

delete from public.staff_emails;
insert into public.staff_emails (email, name_key) values
  ('jorkenay@gmail.com', 'Жалғасова Оркенай'),
  ('dilmuratovdamir@gmail.com', 'Дилмуратов Дамир'),
  ('abadanuteniazova40@gmail.com', 'Утениязова Абадан'),
  ('pirimbetov_77@mail.ru', 'Пиримбетов Алписбай'),
  ('dawirxanovjenisbay@gmail.com', 'Давирханов Женисбай'),
  ('maxmudqudaybergenov3@gmail.com', 'Қудайбергенов Махмут'),
  ('shukirillaevnawrizbay@gmail.com', 'Шукириллаев Науризбай'),
  ('tolisbayarzibaev893@gmail.com', 'Арзибаев Толисбай'),
  ('totielmuratova1@gmail.com', 'Елмуратова Тоти'),
  ('zinaxanmamutova@gmail.com', 'Мамутова Зинехан'),
  ('tajimuratovaziyada306@gmail.com', 'Тажимуратова Зияда'),
  ('zulyazulya218@gmail.com', 'Осербаева Зулфия'),
  ('ziyada.nazbergenova.87@gmail.com', 'Назбергенова Зияда'),
  ('uteniyazovnurnazar68@gmail.com', 'Nurnazar Uteniyazov'),
  ('umirbekovafatima4@gmail.com', 'Умирбекова Фатима'),
  ('temirxanovaynur@gmail.com', 'Темирханова Айнура'),
  ('sultantulepov9556@gmail.com', 'Тулепов Султан'),
  ('artikovashakhnoza0808@gmail.com', 'Артикова Шахноза'),
  ('sarmanbekqutlimuratov0897@gmail.com', 'Қутлимуратов Сарманбек'),
  ('quralayamanbaeva4@gmail.com', 'Аманбаева Қуралай'),
  ('qudaybergenovaqumar@gmail.com', 'Худайбергенова Қумар'),
  ('orazalievarisgul30@gmail.com', 'Оразалиева Рисгул'),
  ('njangabaeva84@gmail.com', 'Жангабаева Наргиза'),
  ('mansur.saparov1195@gmail.com', 'Сапаров Мансур'),
  ('malikaqurbanbaeva.98@gmail.com', 'Қурбанбаева Малика'),
  ('jumamurat.alim@gmail.com', 'Alimbek Jumamuratov'),
  ('jarilqasinovaynazar@gmail.com', 'Жарилқасинов Айназар'),
  ('islampirniyazov7650@gmail.com', 'Islam Pirniyazov'),
  ('gulshexraqarlibaeva6192@gmail.com', 'Қарлибаева Гулшахра'),
  ('gulbaharuteshova@gmail.com', 'Утешова Гулбахар'),
  ('feruzaseytnazarova8@gmail.com', 'Feruza Seytnazarova'),
  ('qabil_19_95@bk.ru', 'Qabil Orazbaev'),
  ('feruzanzamatdinova@gmail.com', 'Feruza Nizamatdinova'),
  ('gulmiraismailova1112@gmail.com', 'Исмайлова Гулмира'),
  ('elmiratalwas@gmail.com', 'Салиева Элмира'),
  ('daniyarsarsenbaev214@gmail.com', 'Сарсенбаев Данияр'),
  ('begalievajarqin1@gmail.com', 'Бегалиева Жарқин'),
  ('baxtiyarperdebaev330@gmail.com', 'Baxtiyar Perdebaev'),
  ('aytmuratovadilfuza061@gmail.com', 'Айтмуратова Дилфуза'),
  ('aysanuzakbaeva@gmail.com', 'Узақбаева Айсанем'),
  ('aynazarovkurbanazar@gmail.com', 'Айназаров Қурбаназар'),
  ('aynazarov1095@gmail.com', 'Айназаров Ажинияз'),
  ('atabekesbergenov1718@gmail.com', 'Есбергенов Атабек'),
  ('ajiniyaz0698@gmail.com', 'Зарипбаев Ажиняз'),
  ('abduganiykeunimjayev@gmail.com', 'Кеунимжаев Абдуғаний')
on conflict (email) do update set name_key = excluded.name_key;

create or replace function public.reg_after_join(p_profile uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare p public.profiles; taken boolean; em text; v_slug text;
begin
  select * into p from public.profiles where id = p_profile;
  if not found then return; end if;

  -- teacher on the school e-mail list, e-mail confirmed → approve now
  if p.role = 'pending' and p.requested_role = 'teacher' then
    select lower(u.email::text) into em from auth.users u where u.id = p.id and u.email_confirmed_at is not null;
    if em is not null and exists (select 1 from public.staff_emails where email = em) then
      update public.profiles set role = 'teacher' where id = p.id and role = 'pending';
      select t.slug into v_slug from public.teachers t join public.staff_emails s on s.email = em
       where (t.name_cyr = s.name_key or t.full_name = s.name_key) and t.profile_id is null limit 1;
      if v_slug is not null and not exists (select 1 from public.teachers where profile_id = p.id) then
        update public.teachers set profile_id = p.id, updated_at = now() where teachers.slug = v_slug;
      end if;
      perform public.reg_notify_admins('reg_teacher', coalesce(p.full_name, '—'),
        'Mektep dizimindegi e-mail · avtomat tastıyıqlandı · Avtomatik tasdiqlandi', 'admin.html#students');
      return;
    end if;
  end if;

  if p.role = 'pending' and p.requested_role = 'teacher' then
    perform public.reg_notify_admins('reg_teacher', coalesce(p.full_name, '—'),
      'Tastıyıqlawdı kútip tur · Tasdiqlashni kutmoqda', 'admin.html#students');
  elsif p.role = 'student' and not exists (select 1 from public.students where profile_id = p.id) then
    select exists (select 1 from public.students s join public.classes c on c.id = s.current_class_id
                    where c.name = p.class_name and s.status = 'studying' and s.profile_id is not null
                      and public.name_words_fit(p.full_name, s.full_name)) into taken;
    perform public.reg_notify_admins(case when taken then 'reg_conflict' else 'reg_unlinked' end,
      coalesce(p.full_name, '—') || coalesce(' · ' || p.class_name, ''),
      case when taken then 'Bul at basqa akkauntqa baylanǵan · Bu ism boshqa hisobga bog‘langan'
           else 'Mektep bazasındaǵı jazıwǵa baylanbadı · Maktab bazasidagi yozuvga bog‘lanmadi' end,
      'students.html#link');
  end if;
exception when others then
  return;                                        -- a notice must never stop a registration
end $$;
