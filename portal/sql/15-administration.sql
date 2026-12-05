-- 15 · Administration staff in the portal (5 Dec 2026). Same table as teachers (sql/14), kind = 'leader'.
-- Their accounts link automatically by name like teachers'. Linking gives NO extra rights: the portal 'admin' role
-- is still given by hand in Admin → People.
alter table public.teachers add column if not exists kind text not null default 'teacher' check (kind in ('teacher', 'leader'));
alter table public.teachers add column if not exists position text;

insert into public.teachers (slug, full_name, name_cyr, kind, position) values
  ('feruza-nizamatdinova', 'Feruza Nizamatdinova Usnatdinovna', 'Феруза Низаматдинова', 'leader', 'Mektep direktorı'),
  ('nurnazar-uteniyazov', 'Nurnazar Uteniyazov', 'Нурназар Утениязов', 'leader', 'Direktordıń oqıw isleri boyınsha orınbasarı'),
  ('alimbek-jumamuratov', 'Alimbek Jumamuratov', 'Алимбек Жумамуратов', 'leader', 'Mektep másláhátshisi'),
  ('islam-pirniyazov', 'Islam Pirniyazov', 'Ислам Пирниязов', 'leader', 'Direktordıń ruwxıylıq hám aǵartıwshılıq isleri boyınsha orınbasarı'),
  ('baxtiyar-perdebaev', 'Baxtiyar Perdebaev', 'Бахтияр Пердебаев', 'leader', 'Psixolog'),
  ('azat-utepbergenov', 'Azat Utepbergenov', 'Азат Утепбергенов', 'leader', 'Direktordıń xojalıq isleri boyınsha orınbasarı'),
  ('feruza-seytnazarova', 'Feruza Seytnazarova', 'Феруза Сейтназарова', 'leader', 'Kitapxanashı'),
  ('qabil-orazbaev', 'Qabil Orazbaev', 'Кабыл Оразбаев', 'leader', 'Buxgalter'),
  ('gulziba-temirxanova', 'Gulziba Temirxanova', 'Гулзиба Темирханова', 'leader', 'Kadrlar boyınsha qánige')
on conflict (slug) do update set full_name = excluded.full_name, name_cyr = excluded.name_cyr, kind = excluded.kind,
  position = excluded.position, updated_at = now();

do $$ declare r record; begin
  for r in select id from public.profiles where role in ('teacher', 'admin') loop perform public.auto_link_teacher(r.id); end loop;
end $$;
