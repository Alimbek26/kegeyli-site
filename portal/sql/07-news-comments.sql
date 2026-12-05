-- =====================================================================
-- Kegeyli site · COMMENTS UNDER NEWS POSTS
-- Run after 01–06. Safe to run again.
-- Anyone (no login) can write a comment and it appears at once.
-- Teachers/admin can hide, delete or answer comments in the portal (Admin → Comments).
-- Visitors can never read hidden comments; only name + text + date are public.
-- =====================================================================

create table if not exists public.news_comments (
  id bigint generated always as identity primary key,
  post text not null check (post ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9-]{1,80}$'),   -- news slug
  name text not null check (char_length(name) between 2 and 60),
  body text not null check (char_length(body) between 2 and 1000),
  lang text not null default 'kaa' check (lang in ('kaa','en','uz','ru')),
  status text not null default 'approved' check (status in ('pending','approved','hidden')),
  reply text check (char_length(reply) <= 1000),          -- optional answer from the school
  created_at timestamptz not null default now(),
  reviewed_at timestamptz,
  reviewed_by uuid references public.profiles(id) on delete set null
);
create index if not exists news_comments_post_idx on public.news_comments (post, status, created_at);
create index if not exists news_comments_status_idx on public.news_comments (status, created_at);

alter table public.news_comments enable row level security;
-- No direct table access for visitors: they use the two functions below.
revoke all on public.news_comments from anon;
grant select, update, delete on public.news_comments to authenticated;

drop policy if exists "staff read comments" on public.news_comments;
create policy "staff read comments" on public.news_comments for select to authenticated using (public.is_staff());
drop policy if exists "staff moderate comments" on public.news_comments;
create policy "staff moderate comments" on public.news_comments for update to authenticated
  using (public.is_staff()) with check (public.is_staff());
drop policy if exists "staff delete comments" on public.news_comments;
create policy "staff delete comments" on public.news_comments for delete to authenticated using (public.is_staff());

-- Approved comments of one post (public)
create or replace function public.news_comments_of(p_post text)
returns table (id bigint, name text, body text, reply text, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select c.id, c.name, c.body, c.reply, c.created_at
  from public.news_comments c
  where c.post = p_post and c.status = 'approved'
  order by c.created_at
  limit 300;
$$;

-- Send a comment (public). Light anti-spam: limits on how many can wait for review.
create or replace function public.add_news_comment(p_post text, p_name text, p_body text, p_lang text default 'kaa')
returns void language plpgsql security definer set search_path = '' as $$
declare v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 60);
        v_body text := left(trim(coalesce(p_body, '')), 1000);
begin
  if char_length(v_name) < 2 or char_length(v_body) < 2 then raise exception 'too_short'; end if;
  if v_body ~* '(https?://|www\.|t\.me/)' or v_name ~* '(https?://|www\.|t\.me/)' then raise exception 'no_links'; end if;
  if (select count(*) from public.news_comments where created_at > now() - interval '10 minutes') >= 30
     or (select count(*) from public.news_comments where post = p_post and created_at > now() - interval '10 minutes') >= 15
     or exists (select 1 from public.news_comments where post = p_post and body = v_body and created_at > now() - interval '1 day')
  then raise exception 'busy'; end if;
  insert into public.news_comments (post, name, body, lang, status)
  values (p_post, v_name, v_body, case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end, 'approved');
end;
$$;

revoke all on function public.news_comments_of(text) from public;
revoke all on function public.add_news_comment(text, text, text, text) from public;
grant execute on function public.news_comments_of(text) to anon, authenticated;
grant execute on function public.add_news_comment(text, text, text, text) to anon, authenticated;

-- Newest visible comments after a given id (used by the Telegram bot to alert the administration).
create or replace function public.news_comments_after(p_after bigint, p_limit int default 20)
returns table (id bigint, post text, name text, body text, lang text, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select c.id, c.post, c.name, c.body, c.lang, c.created_at
  from public.news_comments c
  where c.id > coalesce(p_after, 0) and c.status = 'approved'
  order by c.id
  limit least(greatest(coalesce(p_limit, 20), 1), 500);
$$;
revoke all on function public.news_comments_after(bigint, int) from public;
grant execute on function public.news_comments_after(bigint, int) to anon, authenticated;
