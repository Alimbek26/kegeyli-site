-- 37: School blog. Students, teachers and staff write posts in the portal (blog.html); a post goes public on the
-- website (kegeyliqm.uz/blog/) only after it is approved: a student's post by the admin or the student's class
-- teacher, a staff post by the admin (admins publish their own posts directly). Readers on the website can like a
-- post (once per browser) and leave comments, which staff approve before they show.
-- Safe to run twice. Needs: 01 (is_admin, is_staff), 03 (is_member), 06 (students, classes, teacher_classes),
-- 20 (notifications).

-- ===== 1. TABLES =====
create table if not exists public.blog_posts (
  id bigint generated always as identity primary key,
  author_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  title text not null check (char_length(trim(title)) between 3 and 160),
  slug text unique check (slug ~ '^[a-z0-9-]{3,100}$'),
  summary text check (char_length(summary) <= 300),
  body text not null default '' check (char_length(body) <= 40000),
  cover_url text check (cover_url is null or cover_url ~ '^https://[^\s"<>]+$'),
  category text not null default 'life' check (category in
    ('school', 'study', 'science', 'olympiad', 'abroad', 'life', 'opinion', 'creative', 'sport', 'news')),
  tags text[] not null default '{}' check (cardinality(tags) <= 8),
  lang text not null default 'kaa' check (lang in ('kaa', 'en', 'uz', 'ru')),
  status text not null default 'draft' check (status in ('draft', 'submitted', 'published', 'rejected', 'hidden')),
  review_note text check (char_length(review_note) <= 1000),
  reviewed_by uuid references public.profiles(id) on delete set null,
  reviewed_at timestamptz,
  submitted_at timestamptz,
  published_at timestamptz,
  -- shown on the website; copied from the author's record when the post is approved
  author_name text check (char_length(author_name) <= 120),
  author_class text check (char_length(author_class) <= 20),
  author_role text check (author_role in ('student', 'teacher', 'admin')),
  featured boolean not null default false,
  likes int not null default 0 check (likes >= 0),
  views int not null default 0 check (views >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists blog_posts_author on public.blog_posts (author_id, updated_at desc);
create index if not exists blog_posts_status on public.blog_posts (status, published_at desc);

create table if not exists public.blog_comments (
  id bigint generated always as identity primary key,
  post_id bigint not null references public.blog_posts(id) on delete cascade,
  name text not null check (char_length(trim(name)) between 2 and 60),
  body text not null check (char_length(trim(body)) between 2 and 1000),
  status text not null default 'pending' check (status in ('pending', 'approved', 'rejected')),
  token_hash text not null,
  reviewed_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create index if not exists blog_comments_post on public.blog_comments (post_id, status, created_at);
create index if not exists blog_comments_token on public.blog_comments (token_hash, created_at);

-- one like per browser: the browser keeps a random token, only its hash is stored
create table if not exists public.blog_likes (
  post_id bigint not null references public.blog_posts(id) on delete cascade,
  token_hash text not null,
  created_at timestamptz not null default now(),
  primary key (post_id, token_hash)
);

-- ===== 2. WHO MAY APPROVE =====
-- admin: everything; a class teacher: posts of students in their class (current class)
create or replace function public.blog_can_review(p_author uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or exists (
    select 1 from public.students s join public.teacher_classes tc on tc.class_id = s.current_class_id and tc.role = 'head'
      join public.profiles me on me.id = tc.profile_id and me.role in ('teacher', 'admin')
    where s.profile_id = p_author and s.status = 'studying' and tc.profile_id = (select auth.uid()));
$$;
revoke all on function public.blog_can_review(uuid) from public, anon;
grant execute on function public.blog_can_review(uuid) to authenticated;

-- readable address: "Bizdiń mektep olimpiadası!" → "bizdin-mektep-olimpiadasi-42"
create or replace function public.blog_slug(p_title text, p_id bigint)
returns text language sql immutable set search_path = '' as $$
  select coalesce(nullif(left(trim(both '-' from regexp_replace(lower(translate(coalesce(p_title, ''),
    'ÁáǴǵĞğÍıİŃńÓóÚúÜüŞşÇçʻʼ‘’''`ЎўҚқҒғҲҳАаБбВвГгДдЕеЁёЖжЗзИиЙйКкЛлМмНнОоПпРрСсТтУуФфЦцЫыЭэ',
    'AaGgGgIiINnOoUuUuSsCc      UuKkGgHhAaBbVvGgDdEeEeJjZzIiYyKkLlMmNnOoPpRrSsTtUuFfCcIiEe')), '[^a-z0-9]+', '-', 'g')), 70), ''), 'post')
    || '-' || p_id;
$$;

-- ===== 3. GUARD: authors write, reviewers decide =====
-- Authors can only save drafts or send for review. Changing a published post sends it back for review.
-- Review fields, counters and the public author name change only inside blog_review() (it sets blog.review).
create or replace function public.blog_guard()
returns trigger language plpgsql set search_path = '' as $$
declare rev boolean := coalesce(current_setting('blog.review', true), '') = '1';
begin
  new.title := regexp_replace(trim(new.title), '\s+', ' ', 'g');
  new.tags := coalesce((select array_agg(distinct x) from (select left(lower(trim(both ' #' from t)), 30) x
    from unnest(coalesce(new.tags, '{}')) t) q where x <> ''), '{}');
  if cardinality(new.tags) > 8 then new.tags := new.tags[1:8]; end if;
  if tg_op = 'INSERT' then
    new.slug := public.blog_slug(new.title, new.id);
    new.likes := 0; new.views := 0; new.featured := false;
    new.reviewed_by := null; new.reviewed_at := null; new.published_at := null; new.review_note := null;
    new.author_name := null; new.author_class := null; new.author_role := null;
    if new.status not in ('draft', 'submitted') then new.status := 'submitted'; end if;
  elsif not rev then
    -- only the reviewer path may touch these
    new.author_id := old.author_id; new.slug := old.slug;
    new.likes := old.likes; new.views := old.views; new.featured := old.featured;
    new.reviewed_by := old.reviewed_by; new.reviewed_at := old.reviewed_at; new.published_at := old.published_at;
    new.review_note := old.review_note; new.author_name := old.author_name; new.author_class := old.author_class; new.author_role := old.author_role;
    if new.status not in ('draft', 'submitted') then new.status := old.status; end if;
    -- an edited published (or hidden) post needs approval again
    if old.status in ('published', 'hidden') and (new.title, new.body, new.summary, new.cover_url, new.category, new.tags, new.lang)
         is distinct from (old.title, old.body, old.summary, old.cover_url, old.category, old.tags, old.lang) then
      new.status := 'submitted';
    end if;
  end if;
  if new.status = 'submitted' and (tg_op = 'INSERT' or old.status is distinct from 'submitted') then new.submitted_at := now(); end if;
  new.updated_at := now();
  return new;
end;
$$;
drop trigger if exists blog_guard on public.blog_posts;
create trigger blog_guard before insert or update on public.blog_posts for each row execute function public.blog_guard();

-- tell the reviewers when a post is sent for review
create or replace function public.blog_notify_submit()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.status = 'submitted' and (tg_op = 'INSERT' or old.status is distinct from 'submitted') then
    insert into public.notifications (user_id, kind, title, body, link)
    select distinct r.id, 'blog_review', new.title, (select full_name from public.profiles where id = new.author_id), 'blog.html#review'
    from public.profiles r
    where r.id <> new.author_id and (r.role = 'admin' or (r.role in ('teacher', 'admin') and exists (
      select 1 from public.students s join public.teacher_classes tc on tc.class_id = s.current_class_id and tc.role = 'head'
      where s.profile_id = new.author_id and s.status = 'studying' and tc.profile_id = r.id)));
  end if;
  return null;
end;
$$;
drop trigger if exists blog_notify_submit on public.blog_posts;
create trigger blog_notify_submit after insert or update of status on public.blog_posts for each row execute function public.blog_notify_submit();

-- ===== 4. RULES (RLS) =====
alter table public.blog_posts enable row level security;
alter table public.blog_comments enable row level security;
alter table public.blog_likes enable row level security;
revoke all on public.blog_posts, public.blog_comments, public.blog_likes from anon;
grant select, insert, update, delete on public.blog_posts to authenticated;
grant select on public.blog_comments to authenticated;
revoke all on public.blog_likes from authenticated;

drop policy if exists "blog: read" on public.blog_posts;
create policy "blog: read" on public.blog_posts for select to authenticated
  using (author_id = (select auth.uid()) or (status = 'published' and public.is_member()) or public.blog_can_review(author_id));
drop policy if exists "blog: write own" on public.blog_posts;
create policy "blog: write own" on public.blog_posts for insert to authenticated
  with check (author_id = (select auth.uid()) and public.is_member());
drop policy if exists "blog: edit own" on public.blog_posts;
create policy "blog: edit own" on public.blog_posts for update to authenticated
  using (author_id = (select auth.uid())) with check (author_id = (select auth.uid()));
drop policy if exists "blog: delete" on public.blog_posts;
create policy "blog: delete" on public.blog_posts for delete to authenticated
  using ((author_id = (select auth.uid()) and status <> 'published') or public.is_admin());

-- comments: the people who may approve the post see and moderate its comments (through blog_comment_review)
drop policy if exists "blog comments: reviewers read" on public.blog_comments;
create policy "blog comments: reviewers read" on public.blog_comments for select to authenticated
  using (exists (select 1 from public.blog_posts p where p.id = post_id and (public.blog_can_review(p.author_id) or p.author_id = (select auth.uid()))));
-- blog_likes: no direct access at all (only blog_like())

-- ===== 5. APPROVE / RETURN / HIDE (reviewers) =====
create or replace function public.blog_review(p_id bigint, p_action text, p_note text default null)
returns text language plpgsql security definer set search_path = '' as $$
declare p public.blog_posts; nm text; cls text; rl text;
begin
  select * into p from public.blog_posts where id = p_id;
  if p.id is null then raise exception 'Post not found'; end if;
  -- admins may publish their own posts; nobody else approves their own
  if not (public.is_admin() or (public.blog_can_review(p.author_id) and p.author_id <> (select auth.uid()))) then
    raise exception 'Only the admin or the student''s class teacher can do this';
  end if;
  if p_action not in ('publish', 'return', 'hide', 'feature', 'unfeature') then raise exception 'Unknown action %', p_action; end if;
  if p_action in ('feature', 'unfeature') and not public.is_admin() then raise exception 'Only the admin can feature posts'; end if;
  if p_action = 'return' and char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'Write what to change'; end if;
  select full_name, role into nm, rl from public.profiles where id = p.author_id;
  select c.name into cls from public.students s join public.classes c on c.id = s.current_class_id
    where s.profile_id = p.author_id and s.status = 'studying' limit 1;
  perform set_config('blog.review', '1', true);
  update public.blog_posts set
    status = case p_action when 'publish' then 'published' when 'return' then 'rejected' when 'hide' then 'hidden' else status end,
    featured = case p_action when 'feature' then true when 'unfeature' then false else featured end,
    review_note = case when p_action in ('publish', 'return', 'hide') then nullif(trim(coalesce(p_note, '')), '') else review_note end,
    reviewed_by = (select auth.uid()), reviewed_at = now(),
    published_at = case when p_action = 'publish' then coalesce(published_at, now()) else published_at end,
    author_name = case when p_action = 'publish' then nm else author_name end,
    author_class = case when p_action = 'publish' then cls else author_class end,
    author_role = case when p_action = 'publish' then rl else author_role end
  where id = p_id;
  perform set_config('blog.review', '', true);
  if p_action in ('publish', 'return', 'hide') and p.author_id <> (select auth.uid()) then
    insert into public.notifications (user_id, kind, title, body, link)
    values (p.author_id, 'blog_' || p_action, p.title, nullif(trim(coalesce(p_note, '')), ''), 'blog.html#p' || p.id);
  end if;
  return p_action;
end;
$$;
revoke all on function public.blog_review(bigint, text, text) from public, anon;
grant execute on function public.blog_review(bigint, text, text) to authenticated;

create or replace function public.blog_comment_review(p_id bigint, p_action text)
returns text language plpgsql security definer set search_path = '' as $$
declare a uuid;
begin
  select p.author_id into a from public.blog_comments c join public.blog_posts p on p.id = c.post_id where c.id = p_id;
  if a is null then raise exception 'Comment not found'; end if;
  if not public.blog_can_review(a) then raise exception 'Only the admin or the class teacher can do this'; end if;
  if p_action = 'delete' then delete from public.blog_comments where id = p_id; return p_action; end if;
  if p_action not in ('approve', 'reject') then raise exception 'Unknown action %', p_action; end if;
  update public.blog_comments set status = case p_action when 'approve' then 'approved' else 'rejected' end, reviewed_by = (select auth.uid()) where id = p_id;
  return p_action;
end;
$$;
revoke all on function public.blog_comment_review(bigint, text) from public, anon;
grant execute on function public.blog_comment_review(bigint, text) to authenticated;

-- ===== 6. FOR THE WEBSITE (anyone, no login) =====
-- the list: published posts without the text, newest first (featured on top is up to the page)
create or replace function public.blog_public_list()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'slug', p.slug, 'title', p.title, 'summary', p.summary,
      'cover', p.cover_url, 'cat', p.category, 'tags', p.tags, 'lang', p.lang, 'at', p.published_at,
      'author', p.author_name, 'cls', p.author_class, 'role', p.author_role, 'featured', p.featured,
      'likes', p.likes, 'views', p.views, 'min', greatest(1, round(char_length(p.body) / 1100.0)),
      'comments', (select count(*) from public.blog_comments c where c.post_id = p.id and c.status = 'approved'))
    order by p.published_at desc), '[]'::jsonb)
  from (select * from public.blog_posts where status = 'published' order by published_at desc limit 1000) p;
$$;
-- one post with its text and approved comments; counts a view
create or replace function public.blog_public_post(p_slug text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare p public.blog_posts;
begin
  select * into p from public.blog_posts where slug = p_slug and status = 'published';
  if p.id is null then return null; end if;
  perform set_config('blog.review', '1', true);
  update public.blog_posts set views = views + 1 where id = p.id;
  perform set_config('blog.review', '', true);
  return jsonb_build_object('id', p.id, 'slug', p.slug, 'title', p.title, 'summary', p.summary, 'body', p.body,
    'cover', p.cover_url, 'cat', p.category, 'tags', p.tags, 'lang', p.lang, 'at', p.published_at, 'edited', p.updated_at,
    'author', p.author_name, 'cls', p.author_class, 'role', p.author_role, 'featured', p.featured,
    'likes', p.likes, 'views', p.views + 1, 'min', greatest(1, round(char_length(p.body) / 1100.0)),
    'comments', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'name', c.name, 'body', c.body, 'at', c.created_at) order by c.created_at)
      from public.blog_comments c where c.post_id = p.id and c.status = 'approved'), '[]'::jsonb));
end;
$$;
-- like / unlike from a browser (token = a random string the browser keeps)
create or replace function public.blog_like(p_id bigint, p_token text, p_on boolean default true)
returns int language plpgsql security definer set search_path = '' as $$
declare h text; n int;
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not exists (select 1 from public.blog_posts where id = p_id and status = 'published') then raise exception 'Post not found'; end if;
  h := md5('blog-like:' || p_token);
  if p_on then insert into public.blog_likes (post_id, token_hash) values (p_id, h) on conflict do nothing;
  else delete from public.blog_likes where post_id = p_id and token_hash = h; end if;
  select count(*) into n from public.blog_likes where post_id = p_id;
  perform set_config('blog.review', '1', true);
  update public.blog_posts set likes = n where id = p_id;
  perform set_config('blog.review', '', true);
  return n;
end;
$$;
-- a reader's comment: waits for approval; at most 5 an hour from one browser, 50 waiting per post
create or replace function public.blog_comment(p_id bigint, p_name text, p_body text, p_token text)
returns text language plpgsql security definer set search_path = '' as $$
declare h text;
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not exists (select 1 from public.blog_posts where id = p_id and status = 'published') then raise exception 'Post not found'; end if;
  h := md5('blog-comment:' || p_token);
  if (select count(*) from public.blog_comments where token_hash = h and created_at > now() - interval '1 hour') >= 5 then raise exception 'Too many comments, try later'; end if;
  if (select count(*) from public.blog_comments where post_id = p_id and status = 'pending') >= 50 then raise exception 'Too many comments waiting, try later'; end if;
  insert into public.blog_comments (post_id, name, body, token_hash)
    values (p_id, regexp_replace(trim(p_name), '\s+', ' ', 'g'), trim(p_body), h);
  -- tell the people who approve
  insert into public.notifications (user_id, kind, title, body, link)
  select distinct r.id, 'blog_comment', (select title from public.blog_posts where id = p_id), left(trim(p_body), 140), 'blog.html#comments'
  from public.profiles r join public.blog_posts p on p.id = p_id
  where r.role = 'admin' or (r.role in ('teacher', 'admin') and exists (select 1 from public.students s join public.teacher_classes tc
    on tc.class_id = s.current_class_id and tc.role = 'head' where s.profile_id = p.author_id and s.status = 'studying' and tc.profile_id = r.id));
  return 'pending';
end;
$$;
revoke all on function public.blog_public_list(), public.blog_public_post(text), public.blog_like(bigint, text, boolean), public.blog_comment(bigint, text, text, text) from public;
grant execute on function public.blog_public_list(), public.blog_public_post(text), public.blog_like(bigint, text, boolean), public.blog_comment(bigint, text, text, text) to anon, authenticated;

-- ===== 7. HISTORY (audit) =====
do $$ begin
  if exists (select 1 from pg_proc where proname = 'audit_row' and pronamespace = 'public'::regnamespace) then
    execute 'drop trigger if exists audit on public.blog_posts';
    execute 'create trigger audit after insert or update or delete on public.blog_posts for each row execute function public.audit_row(''id'')';
  end if;
end $$;
