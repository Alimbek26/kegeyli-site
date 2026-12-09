-- 65: Articles (kegeyliqm.uz/articles/). A professional learning library, apart from the informal blog (37):
-- guides on study skills, exams, university admission, study abroad, careers, science, languages, wellbeing,
-- digital skills and for parents. Teachers and the admin write in the portal (articles.html); the admin can also
-- let other members write (article_writers). A writer's article goes to the website only after the admin approves
-- it; the admin's own articles are published at once. Readers can say whether an article was useful (once per browser).
-- Safe to run twice. Needs: 01 (is_admin, is_staff), 03 (is_member), 20 (notifications), 37 (blog_slug).
-- New notice kinds start with blog_art_ so notify_group (63) files them under "community" without a change.

-- ===== 1. TABLES =====
create table if not exists public.articles (
  id bigint generated always as identity primary key,
  author_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  title text not null check (char_length(trim(title)) between 3 and 160),
  slug text unique check (slug ~ '^[a-z0-9-]{3,100}$'),
  summary text check (char_length(summary) <= 400),
  body text not null default '' check (char_length(body) <= 80000),
  cover_url text check (cover_url is null or cover_url ~ '^https://[^\s"<>]+$'),
  category text not null default 'study' check (category in
    ('study', 'exams', 'university', 'abroad', 'career', 'science', 'languages', 'wellbeing', 'digital', 'parents')),
  audience text not null default 'all' check (audience in ('all', 'g5_8', 'g9_11', 'parents', 'teachers')),
  tags text[] not null default '{}' check (cardinality(tags) <= 8),
  lang text not null default 'kaa' check (lang in ('kaa', 'en', 'uz', 'ru')),
  sources text check (char_length(sources) <= 4000),
  author_title text check (char_length(author_title) <= 80),     -- e.g. "Ingliz tili muǵallimi", shown under the name
  status text not null default 'draft' check (status in ('draft', 'submitted', 'published', 'rejected', 'hidden')),
  review_note text check (char_length(review_note) <= 1000),
  reviewed_by uuid references public.profiles(id) on delete set null,
  reviewed_at timestamptz,
  submitted_at timestamptz,
  published_at timestamptz,
  author_name text check (char_length(author_name) <= 120),     -- copied from the profile when published
  featured boolean not null default false,
  views int not null default 0 check (views >= 0),
  useful_yes int not null default 0 check (useful_yes >= 0),
  useful_no int not null default 0 check (useful_no >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists articles_author on public.articles (author_id, updated_at desc);
create index if not exists articles_status on public.articles (status, published_at desc);

-- extra writers the admin allows (teachers and admins can always write)
create table if not exists public.article_writers (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  added_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);

-- "was this useful?": one answer per browser, only the hash of its random token is kept
create table if not exists public.article_votes (
  article_id bigint not null references public.articles(id) on delete cascade,
  token_hash text not null,
  useful boolean not null,
  created_at timestamptz not null default now(),
  primary key (article_id, token_hash)
);

-- ===== 2. WHO MAY WRITE =====
create or replace function public.art_can_write()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_staff() or (public.is_member() and exists (select 1 from public.article_writers where profile_id = (select auth.uid())));
$$;
revoke all on function public.art_can_write() from public, anon;
grant execute on function public.art_can_write() to authenticated;

-- ===== 3. GUARD: writers write, the admin decides =====
create or replace function public.art_guard()
returns trigger language plpgsql set search_path = '' as $$
declare rev boolean := coalesce(current_setting('art.review', true), '') = '1';
begin
  new.title := regexp_replace(trim(new.title), '\s+', ' ', 'g');
  new.author_title := nullif(regexp_replace(trim(coalesce(new.author_title, '')), '\s+', ' ', 'g'), '');
  new.tags := coalesce((select array_agg(distinct x) from (select left(lower(trim(both ' #' from t)), 30) x
    from unnest(coalesce(new.tags, '{}')) t) q where x <> ''), '{}');
  if cardinality(new.tags) > 8 then new.tags := new.tags[1:8]; end if;
  if tg_op = 'INSERT' then
    new.slug := public.blog_slug(new.title, new.id);
    new.views := 0; new.useful_yes := 0; new.useful_no := 0; new.featured := false;
    new.reviewed_by := null; new.reviewed_at := null; new.published_at := null; new.review_note := null; new.author_name := null;
    if new.status not in ('draft', 'submitted') then new.status := 'submitted'; end if;
  elsif not rev then
    new.author_id := old.author_id; new.slug := old.slug;
    new.views := old.views; new.useful_yes := old.useful_yes; new.useful_no := old.useful_no; new.featured := old.featured;
    new.reviewed_by := old.reviewed_by; new.reviewed_at := old.reviewed_at; new.published_at := old.published_at;
    new.review_note := old.review_note; new.author_name := old.author_name;
    if new.status not in ('draft', 'submitted') then new.status := old.status; end if;
    -- an edited published (or hidden) article is checked again
    if old.status in ('published', 'hidden') and (new.title, new.body, new.summary, new.cover_url, new.category, new.audience, new.tags, new.lang, new.sources, new.author_title)
         is distinct from (old.title, old.body, old.summary, old.cover_url, old.category, old.audience, old.tags, old.lang, old.sources, old.author_title) then
      new.status := 'submitted';
    end if;
  end if;
  if new.status = 'submitted' and (tg_op = 'INSERT' or old.status is distinct from 'submitted') then new.submitted_at := now(); end if;
  new.updated_at := now();
  return new;
end;
$$;
drop trigger if exists art_guard on public.articles;
create trigger art_guard before insert or update on public.articles for each row execute function public.art_guard();

-- tell the admins when an article waits for approval
create or replace function public.art_notify_submit()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.status = 'submitted' and (tg_op = 'INSERT' or old.status is distinct from 'submitted') then
    insert into public.notifications (user_id, kind, title, body, link)
    select r.id, 'blog_art_review', new.title, (select full_name from public.profiles where id = new.author_id), 'articles.html#review'
    from public.profiles r where r.role = 'admin' and r.id <> new.author_id;
  end if;
  return null;
end;
$$;
drop trigger if exists art_notify_submit on public.articles;
create trigger art_notify_submit after insert or update of status on public.articles for each row execute function public.art_notify_submit();

-- ===== 4. RULES (RLS) =====
alter table public.articles enable row level security;
alter table public.article_writers enable row level security;
alter table public.article_votes enable row level security;
revoke all on public.articles, public.article_writers, public.article_votes from anon;
grant select, insert, update, delete on public.articles to authenticated;
grant select, insert, delete on public.article_writers to authenticated;
revoke all on public.article_votes from authenticated;

drop policy if exists "articles: read" on public.articles;
create policy "articles: read" on public.articles for select to authenticated
  using (author_id = (select auth.uid()) or (status = 'published' and public.is_member()) or public.is_admin());
drop policy if exists "articles: write own" on public.articles;
create policy "articles: write own" on public.articles for insert to authenticated
  with check (author_id = (select auth.uid()) and public.art_can_write());
drop policy if exists "articles: edit own" on public.articles;
create policy "articles: edit own" on public.articles for update to authenticated
  using (author_id = (select auth.uid()) and public.art_can_write()) with check (author_id = (select auth.uid()));
drop policy if exists "articles: delete" on public.articles;
create policy "articles: delete" on public.articles for delete to authenticated
  using ((author_id = (select auth.uid()) and status <> 'published') or public.is_admin());

drop policy if exists "article writers: read" on public.article_writers;
create policy "article writers: read" on public.article_writers for select to authenticated
  using (profile_id = (select auth.uid()) or public.is_admin());
drop policy if exists "article writers: admin adds" on public.article_writers;
create policy "article writers: admin adds" on public.article_writers for insert to authenticated
  with check (public.is_admin());
drop policy if exists "article writers: admin removes" on public.article_writers;
create policy "article writers: admin removes" on public.article_writers for delete to authenticated
  using (public.is_admin());

-- ===== 5. PUBLISH / RETURN / HIDE / FEATURE (admin) =====
create or replace function public.art_review(p_id bigint, p_action text, p_note text default null)
returns text language plpgsql security definer set search_path = '' as $$
declare a public.articles; nm text;
begin
  select * into a from public.articles where id = p_id;
  if a.id is null then raise exception 'Article not found'; end if;
  if not public.is_admin() then raise exception 'Only the admin can do this'; end if;
  if p_action not in ('publish', 'return', 'hide', 'feature', 'unfeature') then raise exception 'Unknown action %', p_action; end if;
  if p_action = 'return' and char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'Write what to change'; end if;
  select full_name into nm from public.profiles where id = a.author_id;
  perform set_config('art.review', '1', true);
  -- one featured article at a time
  if p_action = 'feature' then update public.articles set featured = false where featured and id <> p_id; end if;
  update public.articles set
    status = case p_action when 'publish' then 'published' when 'return' then 'rejected' when 'hide' then 'hidden' else status end,
    featured = case p_action when 'feature' then true when 'unfeature' then false when 'hide' then false when 'return' then false else featured end,
    review_note = case when p_action in ('publish', 'return', 'hide') then nullif(trim(coalesce(p_note, '')), '') else review_note end,
    reviewed_by = (select auth.uid()), reviewed_at = now(),
    published_at = case when p_action = 'publish' then coalesce(published_at, now()) else published_at end,
    author_name = case when p_action = 'publish' then nm else author_name end
  where id = p_id;
  perform set_config('art.review', '', true);
  if p_action in ('publish', 'return', 'hide') and a.author_id <> (select auth.uid()) then
    insert into public.notifications (user_id, kind, title, body, link)
    values (a.author_id, 'blog_art_' || p_action, a.title, nullif(trim(coalesce(p_note, '')), ''), 'articles.html#a' || a.id);
  end if;
  return p_action;
end;
$$;
revoke all on function public.art_review(bigint, text, text) from public, anon;
grant execute on function public.art_review(bigint, text, text) to authenticated;

-- ===== 6. FOR THE WEBSITE (anyone, no login) =====
create or replace function public.art_public_list()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', a.id, 'slug', a.slug, 'title', a.title, 'summary', a.summary,
      'cover', a.cover_url, 'cat', a.category, 'aud', a.audience, 'tags', a.tags, 'lang', a.lang, 'at', a.published_at,
      'author', a.author_name, 'atitle', a.author_title, 'featured', a.featured, 'views', a.views,
      'yes', a.useful_yes, 'no', a.useful_no, 'min', greatest(1, round(char_length(a.body) / 1100.0)))
    order by a.published_at desc), '[]'::jsonb)
  from (select * from public.articles where status = 'published' order by published_at desc limit 2000) a;
$$;
create or replace function public.art_public_get(p_slug text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare a public.articles;
begin
  select * into a from public.articles where slug = p_slug and status = 'published';
  if a.id is null then return null; end if;
  perform set_config('art.review', '1', true);
  update public.articles set views = views + 1 where id = a.id;
  perform set_config('art.review', '', true);
  return jsonb_build_object('id', a.id, 'slug', a.slug, 'title', a.title, 'summary', a.summary, 'body', a.body,
    'cover', a.cover_url, 'cat', a.category, 'aud', a.audience, 'tags', a.tags, 'lang', a.lang, 'sources', a.sources,
    'at', a.published_at, 'edited', a.updated_at, 'author', a.author_name, 'atitle', a.author_title, 'featured', a.featured,
    'views', a.views + 1, 'yes', a.useful_yes, 'no', a.useful_no, 'min', greatest(1, round(char_length(a.body) / 1100.0)));
end;
$$;
-- one answer per browser; answering again changes the answer
create or replace function public.art_vote(p_id bigint, p_token text, p_useful boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h text; y int; n int;
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not exists (select 1 from public.articles where id = p_id and status = 'published') then raise exception 'Article not found'; end if;
  h := md5('art-vote:' || p_token);
  insert into public.article_votes (article_id, token_hash, useful) values (p_id, h, p_useful)
    on conflict (article_id, token_hash) do update set useful = excluded.useful, created_at = now();
  select count(*) filter (where useful), count(*) filter (where not useful) into y, n from public.article_votes where article_id = p_id;
  perform set_config('art.review', '1', true);
  update public.articles set useful_yes = y, useful_no = n where id = p_id;
  perform set_config('art.review', '', true);
  return jsonb_build_object('yes', y, 'no', n);
end;
$$;
revoke all on function public.art_public_list(), public.art_public_get(text), public.art_vote(bigint, text, boolean) from public;
grant execute on function public.art_public_list(), public.art_public_get(text), public.art_vote(bigint, text, boolean) to anon, authenticated;

-- ===== 7. HISTORY (audit) =====
do $$ begin
  if exists (select 1 from pg_proc where proname = 'audit_row' and pronamespace = 'public'::regnamespace) then
    execute 'drop trigger if exists audit on public.articles';
    execute 'create trigger audit after insert or update or delete on public.articles for each row execute function public.audit_row(''id'')';
  end if;
end $$;
