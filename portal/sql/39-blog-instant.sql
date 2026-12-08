-- 39: blog posts appear on the website at once (no teacher check first), and can be written on the website itself.
-- Safe to run twice. Needs 37 (blog). Adds one small settings table; changes no existing data.
-- The admin can switch back to "checked first" in the portal (Blog → Review): then everything works as in 37.

-- ===== 1. SETTING =====
create table if not exists public.blog_settings (
  id int primary key default 1 check (id = 1),
  instant boolean not null default true,   -- true: published at once; false: a teacher approves first
  updated_at timestamptz not null default now()
);
insert into public.blog_settings (id) values (1) on conflict do nothing;
alter table public.blog_settings enable row level security;
revoke all on public.blog_settings from anon;
grant select, update on public.blog_settings to authenticated;
drop policy if exists "blog settings: members read" on public.blog_settings;
create policy "blog settings: members read" on public.blog_settings for select to authenticated using (public.is_member());
drop policy if exists "blog settings: admin changes" on public.blog_settings;
create policy "blog settings: admin changes" on public.blog_settings for update to authenticated using (public.is_admin()) with check (public.is_admin());

-- ===== 2. PUBLISH AT ONCE =====
-- Runs after blog_guard (triggers run in name order: blog_guard < blog_publish_now). A post "sent" by its author is
-- published straight away with the author's name and class. A post a teacher hid stays waiting for a teacher.
create or replace function public.blog_publish_now()
returns trigger language plpgsql security definer set search_path = '' as $$
declare nm text; rl text; cls text;
begin
  if new.status <> 'submitted' or coalesce(current_setting('blog.review', true), '') = '1' then return new; end if;
  if tg_op = 'UPDATE' and old.status = 'hidden' then return new; end if;
  if not coalesce((select instant from public.blog_settings where id = 1), false) then return new; end if;
  select full_name, role into nm, rl from public.profiles where id = new.author_id;
  select c.name into cls from public.students s join public.classes c on c.id = s.current_class_id
    where s.profile_id = new.author_id and s.status = 'studying' limit 1;
  new.status := 'published';
  new.published_at := coalesce(new.published_at, now());
  new.author_name := nm; new.author_class := cls; new.author_role := case when rl in ('student', 'teacher', 'admin') then rl else 'teacher' end;
  new.review_note := null; new.reviewed_by := null; new.reviewed_at := null;
  return new;
end;
$$;
drop trigger if exists blog_publish_now on public.blog_posts;
create trigger blog_publish_now before insert or update on public.blog_posts for each row execute function public.blog_publish_now();
revoke all on function public.blog_publish_now() from public, anon, authenticated;

-- tell the admins and the author's class teacher that a new post went up (so they can hide it if needed)
create or replace function public.blog_notify_new()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.status = 'published' and new.reviewed_by is null and (tg_op = 'INSERT' or old.status is distinct from 'published') then
    insert into public.notifications (user_id, kind, title, body, link)
    select distinct r.id, 'blog_new', new.title, new.author_name, 'blog.html#p' || new.id
    from public.profiles r
    where r.id <> new.author_id and (r.role = 'admin' or exists (
      select 1 from public.students s join public.teacher_classes tc on tc.class_id = s.current_class_id and tc.role = 'head'
      where s.profile_id = new.author_id and s.status = 'studying' and tc.profile_id = r.id));
  end if;
  return null;
end;
$$;
drop trigger if exists blog_notify_new on public.blog_posts;
create trigger blog_notify_new after insert or update of status on public.blog_posts for each row execute function public.blog_notify_new();
revoke all on function public.blog_notify_new() from public, anon, authenticated;

-- the website asks this to know which button to show ("Publish" or "Send for checking")
create or replace function public.blog_instant()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select instant from public.blog_settings where id = 1), false);
$$;
grant execute on function public.blog_instant() to anon, authenticated;
