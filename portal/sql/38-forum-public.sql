-- 38: the forum on the public website (kegeyliqm.uz/forum/). Anyone can read every topic; anyone can start a topic,
-- answer, like and report from the website without signing in, with a name and (optionally) a class. Website posts and
-- portal posts are one forum: same tables, same lists. The admin chooses how website posts appear (forum_settings):
--   'instant' (default: shown at once), 'approve' (hidden until a teacher shows them), 'off' (website is read-only).
-- Safeguards: limits per browser and for everyone per hour, at most 2 links, no phone numbers, a small bad-word filter,
-- "website guest" label (nobody can pass as a teacher), and 3 reports from different browsers hide a post until staff look.
-- Safe to run twice. Needs 05 (forum), 01/03 (is_staff, is_member, is_admin).

-- ===== 1. WEBSITE GUESTS IN THE SAME TABLES =====
alter table public.forum_threads alter column author_id drop not null;
alter table public.forum_posts alter column author_id drop not null;
alter table public.forum_reports alter column reporter_id drop not null;
alter table public.forum_threads add column if not exists guest_name text check (char_length(guest_name) <= 40);
alter table public.forum_threads add column if not exists guest_class text check (char_length(guest_class) <= 20);
alter table public.forum_threads add column if not exists guest_token text;
alter table public.forum_posts add column if not exists guest_name text check (char_length(guest_name) <= 40);
alter table public.forum_posts add column if not exists guest_class text check (char_length(guest_class) <= 20);
alter table public.forum_posts add column if not exists guest_token text;
alter table public.forum_reports add column if not exists token_hash text;
do $$ begin
  alter table public.forum_threads add constraint forum_threads_who check (author_id is not null or guest_name is not null);
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.forum_posts add constraint forum_posts_who check (author_id is not null or guest_name is not null);
exception when duplicate_object then null; end $$;
create unique index if not exists forum_reports_guest on public.forum_reports (post_id, token_hash) where token_hash is not null;
create index if not exists forum_posts_guest on public.forum_posts (guest_token, created_at) where guest_token is not null;

-- likes from the website: one per browser (only a hash of the browser's random code is kept)
create table if not exists public.forum_guest_likes (
  post_id bigint not null references public.forum_posts(id) on delete cascade,
  token_hash text not null,
  created_at timestamptz not null default now(),
  primary key (post_id, token_hash)
);
alter table public.forum_guest_likes enable row level security;
revoke all on public.forum_guest_likes from anon, authenticated;

-- the admin's switch
create table if not exists public.forum_settings (
  id int primary key default 1 check (id = 1),
  guest_mode text not null default 'instant' check (guest_mode in ('instant', 'approve', 'off')),
  updated_at timestamptz not null default now()
);
insert into public.forum_settings (id) values (1) on conflict do nothing;
alter table public.forum_settings enable row level security;
grant select, update on public.forum_settings to authenticated;
drop policy if exists "forum settings: members read" on public.forum_settings;
create policy "forum settings: members read" on public.forum_settings for select to authenticated using (public.is_member());
drop policy if exists "forum settings: admin edits" on public.forum_settings;
create policy "forum settings: admin edits" on public.forum_settings for update to authenticated using (public.is_admin()) with check (public.is_admin());

-- ===== 2. GUARDS: portal inserts keep working; guest fields only through the website functions =====
create or replace function public.guard_forum_thread()
returns trigger language plpgsql security definer set search_path = '' as $$
declare guest boolean := coalesce(current_setting('forum.guest', true), '') = '1';
begin
  if pg_trigger_depth() > 1 then return new; end if;     -- counters updated by other triggers
  if tg_op = 'INSERT' and not guest then new.guest_name := null; new.guest_class := null; new.guest_token := null; end if;
  if tg_op = 'UPDATE' then new.guest_name := old.guest_name; new.guest_class := old.guest_class; new.guest_token := old.guest_token; end if;
  if guest and tg_op = 'INSERT' then
    new.author_id := null; new.pinned := false; new.locked := false; new.reply_count := 0; new.solved_post_id := null;
    new.created_at := now(); new.last_activity_at := now();
    return new;
  end if;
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

create or replace function public.guard_forum_post()
returns trigger language plpgsql security definer set search_path = '' as $$
declare guest boolean := coalesce(current_setting('forum.guest', true), '') = '1';
begin
  if tg_op = 'INSERT' then
    if guest then
      new.author_id := null;   -- hidden may be set by the website function ("approve first" mode)
    else
      new.author_id := auth.uid(); new.hidden := false;
      new.guest_name := null; new.guest_class := null; new.guest_token := null;
    end if;
    new.like_count := 0; new.edited_at := null; new.created_at := now();
  else
    new.thread_id := old.thread_id; new.author_id := old.author_id; new.is_first := old.is_first;
    new.created_at := old.created_at; new.guest_name := old.guest_name; new.guest_class := old.guest_class; new.guest_token := old.guest_token;
    if pg_trigger_depth() = 1 and not guest then new.like_count := old.like_count; end if;   -- only the like counter may change it
    if not public.is_staff() and not guest then new.hidden := old.hidden; end if;
    if new.body is distinct from old.body then new.edited_at := now(); end if;
  end if;
  return new;
end;
$$;

-- likes: portal members + website browsers
create or replace function public.forum_like_counts()
returns trigger language plpgsql security definer set search_path = '' as $$
declare pid bigint := coalesce(new.post_id, old.post_id);
begin
  update public.forum_posts set like_count = (select count(*) from public.forum_likes where post_id = pid)
    + (select count(*) from public.forum_guest_likes where post_id = pid)
  where id = pid;
  return null;
end;
$$;
drop trigger if exists forum_guest_like_counts on public.forum_guest_likes;
create trigger forum_guest_like_counts after insert or delete on public.forum_guest_likes
  for each row execute function public.forum_like_counts();

-- ===== 3. CHECKS FOR WEBSITE TEXT =====
-- true when the text has a phone number, more than 2 links, or a word from a small list of swear words
create or replace function public.forum_text_problem(p text)
returns text language sql immutable set search_path = '' as $$
  select case
    when p ~ '(\+?998[\s().-]*\d{2}[\s().-]*\d{3}[\s.-]*\d{2}[\s.-]*\d{2})|(\m\d{2}[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}\M)' then 'phone'
    when (select count(*) from regexp_matches(p, 'https?://|www\.', 'gi')) > 2 then 'links'
    when lower(p) ~ '(хуй|хуе|пизд|ебат|ебан|ёбан|бляд|сука\M|мудак|fuck|shit|bitch|\mjalap|\mjalab|qotoq|\msiktir)' then 'words'
    else null end;
$$;

-- ===== 4. READING (anyone) =====
-- who wrote it, as shown on the website: a member's name (and class for students) or the guest's name with a mark
create or replace function public.forum_who(p_author uuid, p_gname text, p_gclass text)
returns jsonb language sql stable security definer set search_path = '' as $$
  select case when p_author is null then jsonb_build_object('name', p_gname, 'cls', p_gclass, 'role', 'guest')
    else (select jsonb_build_object('name', coalesce(pr.full_name, '—'), 'cls', case when pr.role = 'student' then pr.class_name end, 'role', coalesce(pr.role, 'student'))
          from public.profiles pr where pr.id = p_author) end;
$$;
revoke all on function public.forum_who(uuid, text, text) from public, anon;

create or replace function public.forum_public_home()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'mode', (select guest_mode from public.forum_settings where id = 1),
    'cats', coalesce((select jsonb_agg(jsonb_build_object('slug', c.slug, 'icon', c.icon, 'staff_only', c.staff_only,
        'name', jsonb_build_object('kaa', c.name_kaa, 'en', c.name_en, 'uz', c.name_uz, 'ru', c.name_ru),
        'threads', (select count(*) from public.forum_threads t where t.category_id = c.id and not t.hidden)) order by c.position)
      from public.forum_categories c), '[]'::jsonb),
    'stats', jsonb_build_object('threads', (select count(*) from public.forum_threads where not hidden),
      'posts', (select count(*) from public.forum_posts p join public.forum_threads t on t.id = p.thread_id where not p.hidden and not t.hidden),
      'solved', (select count(*) from public.forum_threads where not hidden and solved_post_id is not null)));
$$;

create or replace function public.forum_public_threads(p_cat text default null, p_q text default null, p_sort text default 'active', p_limit int default 30, p_offset int default 0)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x order by rn), '[]'::jsonb) from (
    select row_number() over (order by t.pinned desc,
             case when p_sort = 'new' then t.created_at when p_sort = 'top' then null else t.last_activity_at end desc nulls last,
             case when p_sort = 'top' then t.reply_count end desc nulls last, t.last_activity_at desc) rn,
      jsonb_build_object('id', t.id, 'title', t.title, 'cat', c.slug, 'at', t.created_at, 'last', t.last_activity_at,
        'replies', t.reply_count, 'pinned', t.pinned, 'locked', t.locked, 'solved', t.solved_post_id is not null,
        'who', public.forum_who(t.author_id, t.guest_name, t.guest_class),
        'excerpt', left((select fp.body from public.forum_posts fp where fp.thread_id = t.id and fp.is_first and not fp.hidden limit 1), 200),
        'likes', (select coalesce(sum(fp.like_count), 0) from public.forum_posts fp where fp.thread_id = t.id and not fp.hidden)) x
    from public.forum_threads t join public.forum_categories c on c.id = t.category_id
    where not t.hidden and (p_cat is null or p_cat = '' or c.slug = p_cat)
      and (coalesce(trim(p_q), '') = '' or t.title ilike '%' || trim(p_q) || '%'
           or exists (select 1 from public.forum_posts fp where fp.thread_id = t.id and not fp.hidden and fp.body ilike '%' || trim(p_q) || '%'))
    order by rn limit least(greatest(coalesce(p_limit, 30), 1), 100) offset greatest(coalesce(p_offset, 0), 0)) q;
$$;

create or replace function public.forum_public_thread(p_id bigint)
returns jsonb language sql stable security definer set search_path = '' as $$
  select case when t.id is null then null else jsonb_build_object('id', t.id, 'title', t.title, 'cat', c.slug, 'at', t.created_at,
    'pinned', t.pinned, 'locked', t.locked, 'best', t.solved_post_id, 'who', public.forum_who(t.author_id, t.guest_name, t.guest_class),
    'posts', coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'body', p.body, 'at', p.created_at, 'edited', p.edited_at, 'first', p.is_first,
        'likes', p.like_count, 'who', public.forum_who(p.author_id, p.guest_name, p.guest_class)) order by p.is_first desc, p.created_at)
      from public.forum_posts p where p.thread_id = t.id and not p.hidden), '[]'::jsonb)) end
  from public.forum_threads t join public.forum_categories c on c.id = t.category_id
  where t.id = p_id and not t.hidden;
$$;

-- ===== 5. WRITING FROM THE WEBSITE (anyone) =====
create or replace function public.forum_guest_check(p_name text, p_class text, p_text text, p_token text, p_kind text)
returns text language plpgsql stable security definer set search_path = '' as $$
declare h text := md5('forum-guest:' || coalesce(p_token, '')); m text := (select guest_mode from public.forum_settings where id = 1); pr text; lim int;
begin
  if m = 'off' then raise exception 'Writing from the website is switched off'; end if;
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if char_length(trim(coalesce(p_name, ''))) not between 2 and 40 then raise exception 'Write your name (2–40 letters)'; end if;
  if char_length(trim(coalesce(p_class, ''))) > 20 then raise exception 'Class is too long'; end if;
  pr := public.forum_text_problem(coalesce(p_name, '') || ' ' || coalesce(p_class, '') || ' ' || coalesce(p_text, ''));
  if pr = 'phone' then raise exception 'Please do not write phone numbers'; end if;
  if pr = 'links' then raise exception 'At most 2 links'; end if;
  if pr = 'words' then raise exception 'Please write politely'; end if;
  lim := 10;
  if p_kind = 'thread' then lim := 4; end if;
  if (select count(*) from public.forum_posts where guest_token = h and created_at > now() - interval '1 hour') >= lim
    then raise exception 'Too many posts from this device, try again later'; end if;
  if p_kind = 'thread' and (select count(*) from public.forum_threads where guest_token = h and created_at > now() - interval '1 hour') >= 3
    then raise exception 'Too many new topics from this device, try again later'; end if;
  if (select count(*) from public.forum_posts where author_id is null and created_at > now() - interval '1 hour') >= 120
    then raise exception 'The forum is very busy, try again later'; end if;
  return h;
end;
$$;
revoke all on function public.forum_guest_check(text, text, text, text, text) from public, anon, authenticated;

create or replace function public.forum_guest_thread(p_cat text, p_title text, p_body text, p_name text, p_class text, p_token text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h text; cid bigint; so boolean; tid bigint; hid boolean := (select guest_mode from public.forum_settings where id = 1) = 'approve';
begin
  select id, staff_only into cid, so from public.forum_categories where slug = p_cat;
  if cid is null then raise exception 'Category not found'; end if;
  if so then raise exception 'Only teachers can start topics here'; end if;
  if char_length(trim(coalesce(p_title, ''))) not between 3 and 160 then raise exception 'Title: 3–160 letters'; end if;
  if char_length(trim(coalesce(p_body, ''))) not between 2 and 5000 then raise exception 'Text: 2–5000 letters'; end if;
  h := public.forum_guest_check(p_name, p_class, p_title || ' ' || p_body, p_token, 'thread');
  perform set_config('forum.guest', '1', true);
  insert into public.forum_threads (category_id, title, guest_name, guest_class, guest_token, hidden)
    values (cid, regexp_replace(trim(p_title), '\s+', ' ', 'g'), trim(p_name), nullif(trim(coalesce(p_class, '')), ''), h, hid) returning id into tid;
  insert into public.forum_posts (thread_id, body, is_first, guest_name, guest_class, guest_token, hidden)
    values (tid, trim(p_body), true, trim(p_name), nullif(trim(coalesce(p_class, '')), ''), h, hid);
  perform set_config('forum.guest', '', true);
  return jsonb_build_object('id', tid, 'shown', not hid);
end;
$$;

create or replace function public.forum_guest_reply(p_thread bigint, p_body text, p_name text, p_class text, p_token text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h text; t public.forum_threads; pid bigint; hid boolean := (select guest_mode from public.forum_settings where id = 1) = 'approve';
begin
  select * into t from public.forum_threads where id = p_thread;
  if t.id is null or t.hidden then raise exception 'Topic not found'; end if;
  if t.locked then raise exception 'This topic is closed'; end if;
  if char_length(trim(coalesce(p_body, ''))) not between 2 and 5000 then raise exception 'Text: 2–5000 letters'; end if;
  h := public.forum_guest_check(p_name, p_class, p_body, p_token, 'reply');
  perform set_config('forum.guest', '1', true);
  insert into public.forum_posts (thread_id, body, guest_name, guest_class, guest_token, hidden)
    values (p_thread, trim(p_body), trim(p_name), nullif(trim(coalesce(p_class, '')), ''), h, hid) returning id into pid;
  perform set_config('forum.guest', '', true);
  return jsonb_build_object('id', pid, 'shown', not hid);
end;
$$;

create or replace function public.forum_guest_like(p_post bigint, p_token text, p_on boolean default true)
returns int language plpgsql security definer set search_path = '' as $$
declare h text; n int;
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not exists (select 1 from public.forum_posts p join public.forum_threads t on t.id = p.thread_id where p.id = p_post and not p.hidden and not t.hidden)
    then raise exception 'Post not found'; end if;
  h := md5('forum-like:' || p_token);
  if p_on then insert into public.forum_guest_likes (post_id, token_hash) values (p_post, h) on conflict do nothing;
  else delete from public.forum_guest_likes where post_id = p_post and token_hash = h; end if;
  select like_count into n from public.forum_posts where id = p_post;
  return n;
end;
$$;

-- a report from the website; 3 reports from different browsers hide the post until staff look at it
create or replace function public.forum_guest_report(p_post bigint, p_reason text, p_token text)
returns text language plpgsql security definer set search_path = '' as $$
declare h text; n int;
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not exists (select 1 from public.forum_posts where id = p_post and not hidden) then raise exception 'Post not found'; end if;
  h := md5('forum-report:' || p_token);
  insert into public.forum_reports (post_id, reporter_id, token_hash, reason) values (p_post, null, h, left(trim(coalesce(p_reason, '')), 500))
    on conflict do nothing;
  select count(*) into n from public.forum_reports where post_id = p_post and not resolved;
  if n >= 3 then
    perform set_config('forum.guest', '1', true);
    update public.forum_posts set hidden = true where id = p_post;
    update public.forum_threads set hidden = true where id = (select thread_id from public.forum_posts where id = p_post and is_first);
    perform set_config('forum.guest', '', true);
    insert into public.notifications (user_id, kind, title, body, link)
    select id, 'forum_hidden', left((select body from public.forum_posts where id = p_post), 120), null, 'forum.html#t/' || (select thread_id from public.forum_posts where id = p_post)
    from public.profiles where role = 'admin';
    return 'hidden';
  end if;
  return 'reported';
end;
$$;

revoke all on function public.forum_public_home(), public.forum_public_threads(text, text, text, int, int), public.forum_public_thread(bigint),
  public.forum_guest_thread(text, text, text, text, text, text), public.forum_guest_reply(bigint, text, text, text, text),
  public.forum_guest_like(bigint, text, boolean), public.forum_guest_report(bigint, text, text) from public;
grant execute on function public.forum_public_home(), public.forum_public_threads(text, text, text, int, int), public.forum_public_thread(bigint),
  public.forum_guest_thread(text, text, text, text, text, text), public.forum_guest_reply(bigint, text, text, text, text),
  public.forum_guest_like(bigint, text, boolean), public.forum_guest_report(bigint, text, text) to anon, authenticated;

-- trigger and helper functions are not for calling through the API
revoke all on function public.guard_forum_post(), public.guard_forum_thread(), public.forum_like_counts() from public, anon, authenticated;
