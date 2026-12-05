-- =====================================================================
-- Kegeyli portal · BASE: profiles, announcements, applications
-- (already installed on 2 Dec 2026, kept here for the record)
-- =====================================================================
create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text,
  class_name text,
  role text not null default 'student' check (role in ('student','teacher','admin')),
  sat_score int,
  ielts_score numeric(2,1),
  created_at timestamptz not null default now()
);
create table public.announcements (
  id bigint generated always as identity primary key,
  title text not null,
  body text,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create table public.applications (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.profiles(id) on delete cascade,
  university text not null,
  country text,
  program text,
  deadline date,
  status text not null default 'planning'
    check (status in ('planning','in_progress','submitted','accepted','rejected','waitlisted')),
  notes text,
  created_at timestamptz not null default now()
);
create or replace function public.is_staff() returns boolean language sql stable
security definer set search_path = '' as $$
  select exists (select 1 from public.profiles where id = (select auth.uid()) and role in ('teacher','admin'));
$$;
create or replace function public.is_admin() returns boolean language sql stable
security definer set search_path = '' as $$
  select exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'admin');
$$;
create or replace function public.handle_new_user() returns trigger language plpgsql
security definer set search_path = '' as $$
begin
  insert into public.profiles (id, full_name)
  values (new.id, coalesce(new.raw_user_meta_data->>'full_name', new.email));
  return new;
end;
$$;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();
alter table public.profiles enable row level security;
alter table public.announcements enable row level security;
alter table public.applications enable row level security;
grant usage on schema public to authenticated;
grant select, insert, update, delete on public.profiles, public.announcements, public.applications to authenticated;
create policy "own profile or staff" on public.profiles for select to authenticated
  using (id = (select auth.uid()) or public.is_staff());
create policy "admin edits profiles" on public.profiles for update to authenticated
  using (public.is_admin()) with check (public.is_admin());
create policy "logged-in users read" on public.announcements for select to authenticated using (true);
create policy "staff manage announcements" on public.announcements for all to authenticated
  using (public.is_staff()) with check (public.is_staff());
create policy "own applications or staff" on public.applications for select to authenticated
  using (student_id = (select auth.uid()) or public.is_staff());
create policy "staff manage applications" on public.applications for all to authenticated
  using (public.is_staff()) with check (public.is_staff());
