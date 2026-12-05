-- =====================================================================
-- Kegeyli portal · COMMUNITY: profiles, certificates, discussion forum
-- Run after 01–04. Safe to run again.
-- No private messages: every forum post is visible to the whole school
-- and teachers/admin can hide posts, lock threads and mute people.
-- =====================================================================

-- ===== 1. PROFILE EXTRAS =====
alter table public.profiles add column if not exists avatar_path text;
alter table public.profiles add column if not exists bio text check (char_length(bio) <= 300);
alter table public.profiles add column if not exists muted_until timestamptz;

-- People edit only their own name, phone, bio and photo (never role or class)
create or replace function public.update_my_profile(p_full_name text, p_phone text, p_bio text, p_avatar_path text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'Please log in first'; end if;
  if p_avatar_path is not null and p_avatar_path not like 'avatars/' || auth.uid()::text || '/%' then
    raise exception 'Invalid photo';
  end if;
  update public.profiles set
    full_name = coalesce(nullif(trim(p_full_name), ''), full_name),
    phone = nullif(trim(p_phone), ''),
    bio = nullif(left(trim(p_bio), 300), ''),
    avatar_path = p_avatar_path
  where id = auth.uid();
end;
$$;

-- Public "member card" (name, class, role, photo, bio) for approved members only
create or replace function public.member_cards(ids uuid[])
returns table (id uuid, full_name text, class_name text, role text, avatar_path text, bio text, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select p.id, p.full_name, p.class_name, p.role, p.avatar_path, p.bio, p.created_at
  from public.profiles p
  where public.is_member() and p.id = any(ids) and p.role in ('student', 'teacher', 'admin');
$$;

create or replace function public.is_muted()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select muted_until > now() from public.profiles where id = (select auth.uid())), false);
$$;

-- ===== 2. CERTIFICATES =====
create table if not exists public.certificates (
  id bigint generated always as identity primary key,
  owner_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  title text not null,
  issuer text,
  issued_on date,
  kind text not null default 'other' check (kind in ('olympiad','language','test','course','qualification','award','other')),
  file jsonb,                                   -- {path, name, size, type}
  created_at timestamptz not null default now()
);
alter table public.certificates enable row level security;
grant select, insert, update, delete on public.certificates to authenticated;
drop policy if exists "own certificates" on public.certificates;
create policy "own certificates" on public.certificates for all to authenticated
  using (owner_id = (select auth.uid()) and public.is_member())
  with check (owner_id = (select auth.uid()) and public.is_member());
drop policy if exists "staff read certificates" on public.certificates;
create policy "staff read certificates" on public.certificates for select to authenticated using (public.is_staff());

-- ===== 3. FORUM TABLES =====
create table if not exists public.forum_categories (
  id bigint generated always as identity primary key,
  slug text unique not null,
  name_kaa text not null, name_en text not null, name_uz text not null, name_ru text not null,
  icon text not null default 'megaphone',
  position int not null default 0,
  staff_only boolean not null default false     -- only teachers/admin can start threads
);

create table if not exists public.forum_threads (
  id bigint generated always as identity primary key,
  category_id bigint not null references public.forum_categories(id) on delete cascade,
  author_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  title text not null check (char_length(title) between 3 and 160),
  created_at timestamptz not null default now(),
  last_activity_at timestamptz not null default now(),
  reply_count int not null default 0,
  pinned boolean not null default false,
  locked boolean not null default false,
  hidden boolean not null default false,
  solved_post_id bigint
);
create index if not exists forum_threads_cat_idx on public.forum_threads (category_id, last_activity_at desc);

create table if not exists public.forum_posts (
  id bigint generated always as identity primary key,
  thread_id bigint not null references public.forum_threads(id) on delete cascade,
  author_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 5000),
  is_first boolean not null default false,
  created_at timestamptz not null default now(),
  edited_at timestamptz,
  hidden boolean not null default false,
  like_count int not null default 0
);
create index if not exists forum_posts_thread_idx on public.forum_posts (thread_id, created_at);

create table if not exists public.forum_likes (
  post_id bigint not null references public.forum_posts(id) on delete cascade,
  user_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  primary key (post_id, user_id)
);

create table if not exists public.forum_reports (
  id bigint generated always as identity primary key,
  post_id bigint not null references public.forum_posts(id) on delete cascade,
  reporter_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  reason text check (char_length(reason) <= 500),
  created_at timestamptz not null default now(),
  resolved boolean not null default false,
  unique (post_id, reporter_id)
);

-- Starter categories (names in Karakalpak, English, Uzbek, Russian)
insert into public.forum_categories (slug, name_kaa, name_en, name_uz, name_ru, icon, position, staff_only) values
  ('news',       'Mektep jańalıqları',        'School news',               'Maktab yangiliklari',        'Новости школы',          'megaphone', 0, true),
  ('study',      'Sabaqlar boyınsha járdem',  'Study help',                'Darslar bo‘yicha yordam',    'Помощь с учёбой',        'book',      1, false),
  ('university', 'Universitet hám kásip',     'University & careers',      'Universitet va kasb',        'Вузы и профессии',       'grad',      2, false),
  ('olympiads',  'Olimpiadalar hám klublar',  'Olympiads & clubs',         'Olimpiadalar va to‘garaklar','Олимпиады и кружки',     'award',     3, false),
  ('life',       'Mektep turmısı',            'School life',               'Maktab hayoti',              'Школьная жизнь',         'users',     4, false),
  ('ideas',      'Usınıslar',                 'Ideas & suggestions',       'Takliflar',                  'Идеи и предложения',     'star',      5, false)
on conflict (slug) do nothing;

-- ===== 4. FORUM RULES (triggers) =====
-- Keeps reply counts / last activity / like counts right; stops non-staff changing moderation fields
create or replace function public.forum_post_counts()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' then
    update public.forum_threads set
      reply_count = reply_count + case when new.is_first then 0 else 1 end,
      last_activity_at = now()
    where id = new.thread_id;
  elsif tg_op = 'DELETE' and not old.is_first then
    update public.forum_threads set reply_count = greatest(0, reply_count - 1) where id = old.thread_id;
  end if;
  return null;
end;
$$;
drop trigger if exists forum_post_counts on public.forum_posts;
create trigger forum_post_counts after insert or delete on public.forum_posts
  for each row execute function public.forum_post_counts();

create or replace function public.forum_like_counts()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  update public.forum_posts set like_count = (select count(*) from public.forum_likes where post_id = coalesce(new.post_id, old.post_id))
  where id = coalesce(new.post_id, old.post_id);
  return null;
end;
$$;
drop trigger if exists forum_like_counts on public.forum_likes;
create trigger forum_like_counts after insert or delete on public.forum_likes
  for each row execute function public.forum_like_counts();

create or replace function public.guard_forum_thread()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if pg_trigger_depth() > 1 then return new; end if;     -- counters updated by other triggers
  if not public.is_staff() then
    if tg_op = 'INSERT' then
      new.pinned := false; new.locked := false; new.hidden := false; new.reply_count := 0;
      new.solved_post_id := null; new.author_id := auth.uid(); new.created_at := now(); new.last_activity_at := now();
    else
      new.pinned := old.pinned; new.locked := old.locked; new.hidden := old.hidden;
      new.reply_count := old.reply_count; new.category_id := old.category_id; new.author_id := old.author_id;
      new.created_at := old.created_at; new.last_activity_at := old.last_activity_at;
    end if;
  end if;
  return new;
end;
$$;
drop trigger if exists guard_forum_thread on public.forum_threads;
create trigger guard_forum_thread before insert or update on public.forum_threads
  for each row execute function public.guard_forum_thread();

create or replace function public.guard_forum_post()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' then
    new.author_id := auth.uid(); new.like_count := 0; new.hidden := false; new.edited_at := null;
    new.created_at := now();
  else
    new.thread_id := old.thread_id; new.author_id := old.author_id; new.is_first := old.is_first;
    new.created_at := old.created_at;
    if pg_trigger_depth() = 1 then new.like_count := old.like_count; end if;   -- only the like counter may change it
    if not public.is_staff() then new.hidden := old.hidden; end if;
    if new.body is distinct from old.body then new.edited_at := now(); end if;
  end if;
  return new;
end;
$$;
drop trigger if exists guard_forum_post on public.forum_posts;
create trigger guard_forum_post before insert or update on public.forum_posts
  for each row execute function public.guard_forum_post();

-- ===== 5. FORUM SECURITY =====
alter table public.forum_categories enable row level security;
alter table public.forum_threads    enable row level security;
alter table public.forum_posts      enable row level security;
alter table public.forum_likes      enable row level security;
alter table public.forum_reports    enable row level security;
grant select on public.forum_categories to authenticated;
grant select, insert, update, delete on public.forum_threads, public.forum_posts, public.forum_likes to authenticated;
grant select, insert, update on public.forum_reports to authenticated;

drop policy if exists "members read categories" on public.forum_categories;
create policy "members read categories" on public.forum_categories for select to authenticated using (public.is_member());

-- threads
drop policy if exists "members read threads" on public.forum_threads;
create policy "members read threads" on public.forum_threads for select to authenticated
  using (public.is_member() and (not hidden or public.is_staff() or author_id = (select auth.uid())));
drop policy if exists "members start threads" on public.forum_threads;
create policy "members start threads" on public.forum_threads for insert to authenticated
  with check (public.is_member() and not public.is_muted() and author_id = (select auth.uid())
    and (public.is_staff() or not (select c.staff_only from public.forum_categories c where c.id = category_id)));
drop policy if exists "author or staff edits thread" on public.forum_threads;
create policy "author or staff edits thread" on public.forum_threads for update to authenticated
  using (public.is_staff() or (author_id = (select auth.uid()) and not public.is_muted()))
  with check (public.is_staff() or author_id = (select auth.uid()));
drop policy if exists "author or staff deletes thread" on public.forum_threads;
create policy "author or staff deletes thread" on public.forum_threads for delete to authenticated
  using (public.is_staff() or (author_id = (select auth.uid()) and reply_count = 0));

-- posts
drop policy if exists "members read posts" on public.forum_posts;
create policy "members read posts" on public.forum_posts for select to authenticated
  using (public.is_member() and (not hidden or public.is_staff() or author_id = (select auth.uid()))
    and exists (select 1 from public.forum_threads th where th.id = thread_id));
drop policy if exists "members reply" on public.forum_posts;
create policy "members reply" on public.forum_posts for insert to authenticated
  with check (public.is_member() and not public.is_muted() and author_id = (select auth.uid())
    and exists (select 1 from public.forum_threads th where th.id = thread_id
                and (public.is_staff() or (not th.locked and not th.hidden))));
drop policy if exists "author or staff edits post" on public.forum_posts;
create policy "author or staff edits post" on public.forum_posts for update to authenticated
  using (public.is_staff() or (author_id = (select auth.uid()) and not public.is_muted()))
  with check (public.is_staff() or author_id = (select auth.uid()));
drop policy if exists "author or staff deletes post" on public.forum_posts;
create policy "author or staff deletes post" on public.forum_posts for delete to authenticated
  using (public.is_staff() or (author_id = (select auth.uid()) and not is_first));

-- likes
drop policy if exists "members read likes" on public.forum_likes;
create policy "members read likes" on public.forum_likes for select to authenticated using (public.is_member());
drop policy if exists "members like" on public.forum_likes;
create policy "members like" on public.forum_likes for insert to authenticated
  with check (public.is_member() and user_id = (select auth.uid()));
drop policy if exists "members unlike" on public.forum_likes;
create policy "members unlike" on public.forum_likes for delete to authenticated using (user_id = (select auth.uid()));

-- reports: anyone can report, only staff read and resolve
drop policy if exists "members report" on public.forum_reports;
create policy "members report" on public.forum_reports for insert to authenticated
  with check (public.is_member() and reporter_id = (select auth.uid()));
drop policy if exists "staff read reports" on public.forum_reports;
create policy "staff read reports" on public.forum_reports for select to authenticated using (public.is_staff());
drop policy if exists "staff resolve reports" on public.forum_reports;
create policy "staff resolve reports" on public.forum_reports for update to authenticated
  using (public.is_staff()) with check (public.is_staff());

-- Only the admin can mute someone (sets profiles.muted_until through the admin page; existing
-- "admin edits profiles" policy already covers it).

-- ===== 6. FILES: profile photos and certificates =====
--   avatars/<user id>/<file>        everyone approved can see, only the owner uploads
--   certificates/<user id>/<file>   only the owner and staff can see
drop policy if exists "portal read profile files" on storage.objects;
create policy "portal read profile files" on storage.objects for select to authenticated
  using (bucket_id = 'portal' and (
    ((storage.foldername(name))[1] = 'avatars' and public.is_member())
    or ((storage.foldername(name))[1] = 'certificates'
        and ((storage.foldername(name))[2] = (select auth.uid())::text or public.is_staff()))));
drop policy if exists "portal upload profile files" on storage.objects;
create policy "portal upload profile files" on storage.objects for insert to authenticated
  with check (bucket_id = 'portal' and (storage.foldername(name))[1] in ('avatars', 'certificates')
    and (storage.foldername(name))[2] = (select auth.uid())::text and public.is_member());
drop policy if exists "portal delete profile files" on storage.objects;
create policy "portal delete profile files" on storage.objects for delete to authenticated
  using (bucket_id = 'portal' and (storage.foldername(name))[1] in ('avatars', 'certificates')
    and (storage.foldername(name))[2] = (select auth.uid())::text);

revoke execute on function public.update_my_profile(text, text, text, text), public.member_cards(uuid[]), public.is_muted() from public, anon;
grant execute on function public.update_my_profile(text, text, text, text), public.member_cards(uuid[]), public.is_muted() to authenticated;
