-- 12 · News comments: replies, likes, own edit/delete, reports, staff badge (5 Dec 2026)
-- Additive: the old functions (add_news_comment, news_comments_of, news_comments_after) keep working.

alter table public.news_comments
  add column if not exists parent_id bigint references public.news_comments(id) on delete cascade,
  add column if not exists reply_to text,                       -- name of the person answered (for "@Name")
  add column if not exists staff boolean not null default false, -- written by a logged-in teacher/admin
  add column if not exists author uuid,                          -- portal account, if logged in
  add column if not exists likes int not null default 0,
  add column if not exists reports int not null default 0,
  add column if not exists deleted boolean not null default false,
  add column if not exists edited_at timestamptz,
  add column if not exists owner_token uuid not null default gen_random_uuid();  -- secret kept in the writer's browser
create index if not exists news_comments_post_idx on public.news_comments (post, status, created_at);
create index if not exists news_comments_parent_idx on public.news_comments (parent_id);

create table if not exists public.news_comment_votes (
  comment_id bigint not null references public.news_comments(id) on delete cascade,
  voter text not null,
  kind text not null check (kind in ('like','report')),
  created_at timestamptz not null default now(),
  primary key (comment_id, voter, kind)
);
alter table public.news_comment_votes enable row level security;   -- no policies: only the functions below touch it
revoke all on public.news_comment_votes from anon, authenticated;

-- Post a comment or a reply. Returns the new id + a secret token for later edit/delete.
create or replace function public.post_news_comment(p_post text, p_name text, p_body text, p_lang text default 'kaa', p_parent bigint default null)
returns json language plpgsql security definer set search_path to '' as $$
declare v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 60);
        v_body text := left(trim(coalesce(p_body, '')), 1000);
        v_staff boolean := (select auth.uid()) is not null and public.is_staff();
        v_parent public.news_comments; v_root bigint; v_to text; r public.news_comments;
begin
  if v_staff then
    v_name := coalesce(nullif(trim((select full_name from public.profiles where id = (select auth.uid()))), ''), v_name);
  elsif v_name ~* '^\s*(mektep|maktab|школа|school|admin|администр|direktor|директор)' then
    raise exception 'bad_name';
  end if;
  if char_length(v_name) < 2 or char_length(v_body) < 2 then raise exception 'too_short'; end if;
  if v_body ~* '(https?://|www\.|t\.me/)' or v_name ~* '(https?://|www\.|t\.me/)' then raise exception 'no_links'; end if;
  if not v_staff and ((select count(*) from public.news_comments where created_at > now() - interval '10 minutes') >= 40
     or (select count(*) from public.news_comments where post = p_post and created_at > now() - interval '10 minutes') >= 20
     or exists (select 1 from public.news_comments where post = p_post and body = v_body and created_at > now() - interval '1 day'))
  then raise exception 'busy'; end if;
  if p_parent is not null then
    select * into v_parent from public.news_comments where id = p_parent;
    if not found or v_parent.post <> p_post or v_parent.status <> 'approved' then raise exception 'no_parent'; end if;
    v_root := coalesce(v_parent.parent_id, v_parent.id);           -- one level of threads: replies to a reply join its thread
    v_to := case when v_parent.parent_id is not null then v_parent.name end;
  end if;
  insert into public.news_comments (post, name, body, lang, status, parent_id, reply_to, staff, author)
  values (p_post, v_name, v_body, case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end, 'approved',
          v_root, v_to, v_staff, (select auth.uid()))
  returning * into r;
  return json_build_object('id', r.id, 'token', r.owner_token, 'name', r.name, 'staff', r.staff);
end $$;

-- All visible comments of a post, with threads.
create or replace function public.news_comment_thread(p_post text)
returns table(id bigint, parent_id bigint, reply_to text, name text, body text, reply text, staff boolean, likes int,
              deleted boolean, edited boolean, created_at timestamptz)
language sql stable security definer set search_path to '' as $$
  select c.id, c.parent_id, c.reply_to, c.name, case when c.deleted then null else c.body end, c.reply, c.staff, c.likes,
         c.deleted, c.edited_at is not null, c.created_at
  from public.news_comments c
  where c.post = p_post and c.status = 'approved'
    and (c.parent_id is null or exists (select 1 from public.news_comments p where p.id = c.parent_id and p.status = 'approved'))
  order by c.created_at, c.id limit 600;
$$;

-- Like / unlike (one per browser).
create or replace function public.like_news_comment(p_id bigint, p_voter text)
returns json language plpgsql security definer set search_path to '' as $$
declare v_on boolean; v_n int;
begin
  if char_length(coalesce(p_voter, '')) not between 8 and 64 then raise exception 'voter'; end if;
  if not exists (select 1 from public.news_comments where id = p_id and status = 'approved' and not deleted) then raise exception 'not_found'; end if;
  if (select count(*) from public.news_comment_votes where voter = p_voter and created_at > now() - interval '10 minutes') >= 60 then raise exception 'busy'; end if;
  delete from public.news_comment_votes where comment_id = p_id and voter = p_voter and kind = 'like';
  v_on := not found;
  if v_on then insert into public.news_comment_votes (comment_id, voter, kind) values (p_id, p_voter, 'like'); end if;
  update public.news_comments set likes = (select count(*) from public.news_comment_votes where comment_id = p_id and kind = 'like')
   where id = p_id returning likes into v_n;
  return json_build_object('likes', v_n, 'liked', v_on);
end $$;

-- Report: 3 different reports hide a comment until the school checks it (portal → Admin → Comments → Hidden).
create or replace function public.report_news_comment(p_id bigint, p_voter text)
returns void language plpgsql security definer set search_path to '' as $$
declare v_n int;
begin
  if char_length(coalesce(p_voter, '')) not between 8 and 64 then raise exception 'voter'; end if;
  insert into public.news_comment_votes (comment_id, voter, kind) values (p_id, p_voter, 'report') on conflict do nothing;
  select count(*) into v_n from public.news_comment_votes where comment_id = p_id and kind = 'report';
  update public.news_comments set reports = v_n,
         status = case when v_n >= 3 and not staff and status = 'approved' then 'hidden' else status end
   where id = p_id;
end $$;

-- The writer can edit for 15 minutes and delete any time (with the token kept in their browser).
create or replace function public.edit_news_comment(p_id bigint, p_token uuid, p_body text)
returns void language plpgsql security definer set search_path to '' as $$
declare v_body text := left(trim(coalesce(p_body, '')), 1000);
begin
  if char_length(v_body) < 2 then raise exception 'too_short'; end if;
  if v_body ~* '(https?://|www\.|t\.me/)' then raise exception 'no_links'; end if;
  update public.news_comments set body = v_body, edited_at = now()
   where id = p_id and owner_token = p_token and not deleted and created_at > now() - interval '15 minutes';
  if not found then raise exception 'not_allowed'; end if;
end $$;

create or replace function public.delete_news_comment(p_id bigint, p_token uuid)
returns void language plpgsql security definer set search_path to '' as $$
begin
  -- with replies: keep a "deleted" placeholder so the answers still make sense; otherwise remove it
  if exists (select 1 from public.news_comments where parent_id = p_id) then
    update public.news_comments set deleted = true, body = '[deleted]' where id = p_id and owner_token = p_token;
  else
    delete from public.news_comments where id = p_id and owner_token = p_token;
  end if;
  if not found then raise exception 'not_allowed'; end if;
end $$;

revoke all on function public.post_news_comment(text, text, text, text, bigint), public.news_comment_thread(text),
  public.like_news_comment(bigint, text), public.report_news_comment(bigint, text),
  public.edit_news_comment(bigint, uuid, text), public.delete_news_comment(bigint, uuid) from public;
grant execute on function public.post_news_comment(text, text, text, text, bigint), public.news_comment_thread(text),
  public.like_news_comment(bigint, text), public.report_news_comment(bigint, text),
  public.edit_news_comment(bigint, uuid, text), public.delete_news_comment(bigint, uuid) to anon, authenticated;
-- owner_token is not returned by any public function; only staff (RLS) can read the table itself.
