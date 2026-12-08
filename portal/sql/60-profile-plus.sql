-- =====================================================================
-- Kegeyli portal · 60: richer profiles + Telegram notice settings (9 Dec 2026). Needs 05, 14, 20. Safe to run again.
--
-- Changes:
--  · profiles: 4 new optional columns for "About me" (interests, languages, goal, link) and tg_muted (which kinds of
--    notices NOT to send to Telegram; the portal bell still shows them). Nothing existing is changed or removed.
--  · update_my_about(...)       – a member edits their own extra "About me" fields
--  · set_my_tg_muted(groups)    – a member chooses which notice groups stay off Telegram
--  · notify_group(kind)         – notice kind → group (tasks, university, library, community, psych, observe, certs, admin)
--  · trigger notifications_tg_mute – a new notice in a muted group is marked as already handled for Telegram
--  · member_profile(id)         – what another member sees: card + about + teacher info + counts (members only)
-- =====================================================================

alter table public.profiles add column if not exists interests text check (char_length(interests) <= 300);
alter table public.profiles add column if not exists languages text check (char_length(languages) <= 150);
alter table public.profiles add column if not exists goal text check (char_length(goal) <= 200);
alter table public.profiles add column if not exists link_url text check (link_url is null or link_url ~* '^https?://[^\s]{3,}$' and char_length(link_url) <= 300);
alter table public.profiles add column if not exists tg_muted text[] not null default '{}';

create or replace function public.update_my_about(p_interests text, p_languages text, p_goal text, p_link text)
returns void language plpgsql security definer set search_path = '' as $$
declare lnk text := nullif(trim(coalesce(p_link, '')), '');
begin
  if (select auth.uid()) is null then raise exception 'Please log in first'; end if;
  if lnk is not null and lnk !~* '^https?://' then lnk := 'https://' || lnk; end if;
  if lnk is not null and (lnk !~* '^https?://[^\s]{3,}$' or char_length(lnk) > 300) then raise exception 'Link is not valid'; end if;
  update public.profiles set
    interests = nullif(left(trim(coalesce(p_interests, '')), 300), ''),
    languages = nullif(left(trim(coalesce(p_languages, '')), 150), ''),
    goal = nullif(left(trim(coalesce(p_goal, '')), 200), ''),
    link_url = lnk
  where id = (select auth.uid());
end $$;
revoke all on function public.update_my_about(text, text, text, text) from public, anon;
grant execute on function public.update_my_about(text, text, text, text) to authenticated;

create or replace function public.notify_group(p_kind text)
returns text language sql immutable set search_path = '' as $$
  select case
    when p_kind like 'task\_%' or p_kind like 'report\_%' then 'tasks'
    when p_kind like 'uni\_%' then 'university'
    when p_kind like 'library\_%' or p_kind like 'lib\_%' then 'library'
    when p_kind like 'blog\_%' or p_kind like 'forum\_%' or p_kind like 'chat\_%' then 'community'
    when p_kind like 'psy\_%' then 'psych'
    when p_kind like 'obs\_%' then 'observe'
    when p_kind like 'cert\_%' then 'certs'
    when p_kind like 'reg\_%' then 'admin'
    else 'other' end
$$;

create or replace function public.set_my_tg_muted(p_groups text[])
returns text[] language plpgsql security definer set search_path = '' as $$
declare g text[];
begin
  if (select auth.uid()) is null then raise exception 'Please log in first'; end if;
  select coalesce(array_agg(distinct x order by x), '{}') into g
    from unnest(coalesce(p_groups, '{}')) x
   where x in ('tasks', 'university', 'library', 'community', 'psych', 'observe', 'certs', 'admin');
  update public.profiles set tg_muted = g where id = (select auth.uid());
  return g;
end $$;
revoke all on function public.set_my_tg_muted(text[]) from public, anon;
grant execute on function public.set_my_tg_muted(text[]) to authenticated;

-- A notice in a group the person muted: still in the bell, but never sent to Telegram
create or replace function public.notifications_tg_mute()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.tg_sent_at is null and exists (select 1 from public.profiles p
       where p.id = new.user_id and public.notify_group(new.kind) = any(p.tg_muted)) then
    new.tg_sent_at := now();
  end if;
  return new;
end $$;
revoke all on function public.notifications_tg_mute() from public, anon, authenticated;
drop trigger if exists notifications_tg_mute on public.notifications;
create trigger notifications_tg_mute before insert on public.notifications
  for each row execute function public.notifications_tg_mute();

-- Another member's profile page: only for approved members, only approved people, never phone/email/settings
create or replace function public.member_profile(p_id uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
      'id', p.id, 'full_name', p.full_name, 'class_name', p.class_name, 'role', p.role, 'avatar_path', p.avatar_path,
      'bio', p.bio, 'created_at', p.created_at, 'interests', p.interests, 'languages', p.languages, 'goal', p.goal,
      'link_url', p.link_url,
      'teacher', (select jsonb_build_object('slug', t.slug, 'subject', t.subject, 'head_classes', t.head_classes)
                    from public.teachers t where t.profile_id = p.id),
      'topics', (select count(*) from public.forum_threads f where f.author_id = p.id),
      'posts', (select count(*) from public.forum_posts f where f.author_id = p.id))
    from public.profiles p
   where public.is_member() and p.id = p_id and p.role in ('student', 'teacher', 'admin')
$$;
revoke all on function public.member_profile(uuid) from public, anon;
grant execute on function public.member_profile(uuid) to authenticated;
