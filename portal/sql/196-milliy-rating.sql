-- =====================================================================
-- Kegeyli portal · 196: Milliy dástúr, part 3: the 100-point rating (26 Dec 2026)
-- Run after 192. Safe to run again. Replaces nothing, changes no old table.
--
-- md_rating = one row per programme student and category, like the cards on the programme's platform (10 categories, 100 points in all).
--   state   collect = still gathering | review = sent, waiting | approved | rejected
--   points  ONLY what the platform shows; the portal never works points out itself. null = the platform shows none yet
--   items   the achievements of the category: [{t: what, d: date, p: true = the proof document is there}]
-- Never a certificate number, a scan or an ID here. Only admins see it (portal/milliy.html#rating). The category ids are also in RCATS of milliy-core.js.
-- =====================================================================
create table if not exists public.md_rating (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.md_students(id) on delete cascade,
  category text not null check (category in ('ielts', 'sat', 'olymp', 'startup', 'exchange', 'volunteer', 'course', 'sport', 'art', 'hack')),
  state text not null default 'collect' check (state in ('collect', 'review', 'approved', 'rejected')),
  points numeric(5, 2) check (points between 0 and 100),
  sent_on date, decided_on date,
  reply text check (char_length(reply) <= 1000),
  note text check (char_length(note) <= 1000),
  items jsonb not null default '[]'::jsonb check (jsonb_typeof(items) = 'array' and jsonb_array_length(items) <= 30 and pg_column_size(items) < 12000),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  constraint md_rating_once unique (student_id, category)
);
alter table public.md_rating enable row level security;
revoke all on public.md_rating from public, anon, authenticated;
grant select, insert, update, delete on public.md_rating to authenticated;
drop policy if exists "milliy dastur: admins" on public.md_rating;
create policy "milliy dastur: admins" on public.md_rating for all to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
drop trigger if exists md_rating_touch on public.md_rating;
create trigger md_rating_touch before update on public.md_rating for each row execute function public.touch_updated_at();
