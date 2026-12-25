-- =====================================================================
-- Kegeyli portal · 193: Milliy dástúr, part 2: university applications (26 Dec 2026)
-- Run after 192, 27 and 96. Safe to run again. Replaces nothing, changes no old table.
--
-- md_apps = one row per programme student and university (and programme). The list of universities is the portal's own (public.universities);
-- the applications of our own pupils stay in uni_applications and never mix with these. Only admins see them (portal/milliy.html#apps).
--   checklist [{k: known document (un_ck_*) | t: typed, done}]   scholarship_pct = part of the tuition paid by a grant (PF-86 counts 50 % and more)
-- =====================================================================
create table if not exists public.md_apps (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.md_students(id) on delete cascade,
  university_id bigint not null references public.universities(id) on delete restrict,
  program text check (char_length(program) <= 200),
  intake_year int check (intake_year between 2025 and 2100),
  category text check (category in ('reach', 'match', 'safety')),
  stage text not null default 'considering' check (stage in ('considering', 'preparing', 'submitted', 'interview', 'offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled')),
  round text not null default 'regular' check (round in ('early', 'regular', 'rolling', 'scholarship', 'other')),
  deadline date, submitted_on date, decision_on date,
  fee_waiver text check (fee_waiver in ('requested', 'yes', 'no')),
  scholarship_pct int check (scholarship_pct between 0 and 100),
  scholarship_note text check (char_length(scholarship_note) <= 300),
  portal_url text check (portal_url ~* '^https?://[^\s]+$' and char_length(portal_url) <= 500),
  checklist jsonb not null default '[]'::jsonb check (jsonb_typeof(checklist) = 'array' and jsonb_array_length(checklist) <= 30 and pg_column_size(checklist) < 8000),
  notes text check (char_length(notes) <= 2000),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create unique index if not exists md_apps_once on public.md_apps (student_id, university_id, lower(coalesce(program, '')));
create index if not exists md_apps_uni_idx on public.md_apps (university_id);
create index if not exists md_apps_deadline_idx on public.md_apps (deadline) where deadline is not null;

alter table public.md_apps enable row level security;
revoke all on public.md_apps from public, anon, authenticated;
grant select, insert, update, delete on public.md_apps to authenticated;
drop policy if exists "milliy dastur: admins" on public.md_apps;
create policy "milliy dastur: admins" on public.md_apps for all to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
drop trigger if exists md_apps_touch on public.md_apps;
create trigger md_apps_touch before update on public.md_apps for each row execute function public.touch_updated_at();
