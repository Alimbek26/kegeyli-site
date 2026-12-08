-- 40: student chat in the portal (chat.html). Safe to run twice. Needs 01, 03 (is_member), 06 (students, classes,
-- teacher_classes), 20 (notifications), 38 (forum_text_problem: the phone / links / rude words filter).
-- Rooms: one per class (its students + class teacher), school-wide topic rooms (every member), and private chats
-- between two STUDENTS (teachers and staff cannot start a private chat with a student).
-- Who can see: class room = that class's students, its class teacher, the admin; topic room = every member;
-- private chat = the two students and the admin (students are told this on the page).
-- Moderation: the admin everywhere; class teachers in their class room; any teacher in topic rooms.
-- Writing only through chat_send() (filters, speed limit, mutes, blocks). 3 reports hide a message and tell the admin.

-- ===== 1. TABLES =====
create table if not exists public.chat_rooms (
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('class', 'topic', 'dm')),
  class_id bigint references public.classes(id) on delete cascade,
  slug text unique check (slug ~ '^[a-z0-9-]{2,40}$'),
  name_kaa text, name_en text, name_uz text, name_ru text,
  icon text,
  position int not null default 0,
  dm_a uuid references public.profiles(id) on delete cascade,   -- private chat: the two students (a < b)
  dm_b uuid references public.profiles(id) on delete cascade,
  last_at timestamptz,
  created_at timestamptz not null default now(),
  check (kind <> 'class' or class_id is not null),
  check (kind <> 'dm' or (dm_a is not null and dm_b is not null and dm_a < dm_b))
);
create unique index if not exists chat_rooms_class on public.chat_rooms (class_id) where kind = 'class';
create unique index if not exists chat_rooms_dm on public.chat_rooms (dm_a, dm_b) where kind = 'dm';

create table if not exists public.chat_messages (
  id bigint generated always as identity primary key,
  room_id bigint not null references public.chat_rooms(id) on delete cascade,
  author_id uuid not null references public.profiles(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 2000),
  reply_to bigint references public.chat_messages(id) on delete set null,
  hidden boolean not null default false,          -- 3 reports, or a moderator
  deleted_at timestamptz,                         -- deleted by the author or a moderator (text is cleared)
  deleted_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create index if not exists chat_messages_room on public.chat_messages (room_id, id desc);
create index if not exists chat_messages_author on public.chat_messages (author_id, created_at desc);

create table if not exists public.chat_reads (
  room_id bigint not null references public.chat_rooms(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  last_id bigint not null default 0,
  primary key (room_id, profile_id)
);
create table if not exists public.chat_mutes (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  until timestamptz not null,
  reason text check (char_length(reason) <= 300),
  by_id uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create table if not exists public.chat_blocks (
  blocker uuid not null references public.profiles(id) on delete cascade,
  blocked uuid not null references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (blocker, blocked)
);
create table if not exists public.chat_reports (
  message_id bigint not null references public.chat_messages(id) on delete cascade,
  reporter uuid not null references public.profiles(id) on delete cascade,
  reason text check (char_length(reason) <= 300),
  created_at timestamptz not null default now(),
  primary key (message_id, reporter)
);

-- school-wide topic rooms
insert into public.chat_rooms (kind, slug, icon, position, name_kaa, name_en, name_uz, name_ru) values
  ('topic', 'free', '💬', 1, 'Erkin sáwbet', 'Free talk', 'Erkin suhbat', 'Свободное общение'),
  ('topic', 'study', '📚', 2, 'Sabaqlar hám úy jumısı', 'Lessons and homework', 'Darslar va uy vazifasi', 'Уроки и домашка'),
  ('topic', 'olympiad', '🏆', 3, 'Olimpiadalar', 'Olympiads', 'Olimpiadalar', 'Олимпиады'),
  ('topic', 'ielts-sat', '🌍', 4, 'IELTS / SAT / sertifikatlar', 'IELTS / SAT / certificates', 'IELTS / SAT / sertifikatlar', 'IELTS / SAT / сертификаты'),
  ('topic', 'uni', '🎓', 5, 'Universitetler', 'Universities', 'Universitetlar', 'Университеты')
on conflict (slug) do nothing;

-- ===== 2. WHO SEES / WHO MODERATES =====
create or replace function public.chat_my_class()
returns bigint language sql stable security definer set search_path = '' as $$
  select s.current_class_id from public.students s
  where s.profile_id = (select auth.uid()) and s.status = 'studying' and s.current_class_id is not null limit 1;
$$;
create or replace function public.chat_is_head(p_class bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.teacher_classes where profile_id = (select auth.uid()) and class_id = p_class and role = 'head');
$$;
create or replace function public.chat_can_read(p_room bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select case r.kind
      when 'topic' then public.is_member()
      when 'class' then public.is_admin() or public.chat_is_head(r.class_id) or r.class_id = public.chat_my_class()
      when 'dm' then public.is_admin() or (select auth.uid()) in (r.dm_a, r.dm_b) end
    from public.chat_rooms r where r.id = p_room), false);
$$;
create or replace function public.chat_can_write(p_room bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  -- the admin can read private chats, but only the two students write in them
  select coalesce((select case r.kind
      when 'dm' then (select auth.uid()) in (r.dm_a, r.dm_b)
      else public.chat_can_read(r.id) end
    from public.chat_rooms r where r.id = p_room), false);
$$;
create or replace function public.chat_can_moderate(p_room bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select case r.kind
      when 'topic' then public.is_staff()
      when 'class' then public.is_admin() or public.chat_is_head(r.class_id)
      when 'dm' then public.is_admin() end
    from public.chat_rooms r where r.id = p_room), false);
$$;
revoke all on function public.chat_my_class(), public.chat_is_head(bigint), public.chat_can_read(bigint),
  public.chat_can_write(bigint), public.chat_can_moderate(bigint) from public, anon;
grant execute on function public.chat_can_read(bigint), public.chat_can_write(bigint), public.chat_can_moderate(bigint) to authenticated;

-- ===== 3. RULES (RLS): read only; every change goes through the functions below =====
alter table public.chat_rooms enable row level security;
alter table public.chat_messages enable row level security;
alter table public.chat_reads enable row level security;
alter table public.chat_mutes enable row level security;
alter table public.chat_blocks enable row level security;
alter table public.chat_reports enable row level security;
revoke all on public.chat_rooms, public.chat_messages, public.chat_reads, public.chat_mutes, public.chat_blocks, public.chat_reports from anon, authenticated;
grant select on public.chat_rooms, public.chat_messages, public.chat_mutes, public.chat_blocks to authenticated;

drop policy if exists "chat rooms: who may read" on public.chat_rooms;
create policy "chat rooms: who may read" on public.chat_rooms for select to authenticated using (public.chat_can_read(id));
drop policy if exists "chat messages: who may read" on public.chat_messages;
create policy "chat messages: who may read" on public.chat_messages for select to authenticated
  using (public.chat_can_read(room_id) and (not hidden or author_id = (select auth.uid()) or public.chat_can_moderate(room_id)));
drop policy if exists "chat mutes: own or staff" on public.chat_mutes;
create policy "chat mutes: own or staff" on public.chat_mutes for select to authenticated using (profile_id = (select auth.uid()) or public.is_staff());
drop policy if exists "chat blocks: own" on public.chat_blocks;
create policy "chat blocks: own" on public.chat_blocks for select to authenticated using (blocker = (select auth.uid()));

-- live updates in the page (Supabase Realtime follows the read rules above)
do $$ begin
  if exists (select 1 from pg_publication where pubname = 'supabase_realtime')
     and not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and schemaname = 'public' and tablename = 'chat_messages') then
    execute 'alter publication supabase_realtime add table public.chat_messages';
  end if;
end $$;

-- ===== 4. ROOM LIST (makes my class room the first time it is needed) =====
create or replace function public.chat_rooms_list()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); c bigint;
begin
  if not public.is_member() then return '[]'::jsonb; end if;
  for c in select x from (select public.chat_my_class() x
              union select class_id from public.teacher_classes where profile_id = me and role = 'head'
              union select id from public.classes where public.is_admin() and year_id = (select id from public.academic_years where is_current limit 1)) q where x is not null loop
    insert into public.chat_rooms (kind, class_id, icon, position) values ('class', c, '🏫', 0) on conflict do nothing;
  end loop;
  return coalesce((select jsonb_agg(x order by (x ->> 'kind') = 'dm', (x ->> 'pos')::int, x ->> 'last' desc nulls last, x ->> 'name') from (
    select jsonb_build_object('id', r.id, 'kind', r.kind, 'slug', r.slug, 'icon', r.icon, 'pos', r.position,
      'name', case r.kind when 'class' then (select name from public.classes where id = r.class_id)
                          when 'dm' then (select full_name from public.profiles where id = case when r.dm_a = me then r.dm_b else r.dm_a end)
                          else null end,
      'names', case when r.kind = 'topic' then jsonb_build_object('kaa', r.name_kaa, 'en', r.name_en, 'uz', r.name_uz, 'ru', r.name_ru) end,
      'other', case when r.kind = 'dm' and me in (r.dm_a, r.dm_b) then case when r.dm_a = me then r.dm_b else r.dm_a end end,
      'watch', r.kind = 'dm' and me not in (r.dm_a, r.dm_b),
      'last', r.last_at,
      'preview', (select case when m.deleted_at is not null or m.hidden then '…' else left(m.body, 80) end from public.chat_messages m where m.room_id = r.id order by m.id desc limit 1),
      'unread', (select count(*) from public.chat_messages m where m.room_id = r.id and m.author_id <> me and m.deleted_at is null and not m.hidden
                   and m.id > coalesce((select last_id from public.chat_reads where room_id = r.id and profile_id = me), 0)),
      'mod', public.chat_can_moderate(r.id), 'write', public.chat_can_write(r.id)) x
    from public.chat_rooms r
    where public.chat_can_read(r.id) and (r.kind <> 'dm' or me in (r.dm_a, r.dm_b) or r.last_at is not null)
      and (r.kind <> 'class' or r.class_id in (select id from public.classes where year_id = (select id from public.academic_years where is_current limit 1))
           or r.class_id = public.chat_my_class() or public.chat_is_head(r.class_id))
  ) q), '[]'::jsonb);
end;
$$;

-- messages of a room with the author's name, class and role (newest 60 before p_before, or newer than p_after)
create or replace function public.chat_messages_list(p_room bigint, p_before bigint default null, p_after bigint default null)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x order by (x ->> 'id')::bigint), '[]'::jsonb) from (
    select jsonb_build_object('id', m.id, 'body', case when m.deleted_at is not null then null else m.body end, 'at', m.created_at,
      'deleted', m.deleted_at is not null, 'hidden', m.hidden, 'reply', m.reply_to,
      'reply_body', (select case when q.deleted_at is null and not q.hidden then left(q.body, 120) end from public.chat_messages q where q.id = m.reply_to),
      'reply_name', (select p2.full_name from public.chat_messages q join public.profiles p2 on p2.id = q.author_id where q.id = m.reply_to),
      'author', m.author_id, 'name', p.full_name, 'role', p.role, 'avatar', p.avatar_path,
      'cls', (select c.name from public.students s join public.classes c on c.id = s.current_class_id where s.profile_id = m.author_id and s.status = 'studying' limit 1),
      'reports', case when public.chat_can_moderate(m.room_id) then (select count(*) from public.chat_reports where message_id = m.id) end) x
    from public.chat_messages m join public.profiles p on p.id = m.author_id
    where m.room_id = p_room and public.chat_can_read(p_room)
      and (not m.hidden or m.author_id = (select auth.uid()) or public.chat_can_moderate(p_room))
      and (p_before is null or m.id < p_before) and (p_after is null or m.id > p_after)
    order by m.id desc limit 60) q;
$$;
revoke all on function public.chat_messages_list(bigint, bigint, bigint) from public, anon;
grant execute on function public.chat_messages_list(bigint, bigint, bigint) to authenticated;

-- ===== 5. WRITING =====
create or replace function public.chat_send(p_room bigint, p_body text, p_reply bigint default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); r public.chat_rooms; b text := btrim(coalesce(p_body, '')); prob text; mu timestamptz; m public.chat_messages;
begin
  select * into r from public.chat_rooms where id = p_room;
  if r.id is null or not public.chat_can_write(p_room) then raise exception 'You cannot write in this chat'; end if;
  if char_length(b) < 1 then raise exception 'Empty message'; end if;
  if char_length(b) > 2000 then raise exception 'Message too long (2000 letters at most)'; end if;
  select until into mu from public.chat_mutes where profile_id = me and until > now();
  if mu is not null then raise exception 'You are muted until %', to_char(mu at time zone 'Asia/Tashkent', 'DD.MM HH24:MI'); end if;
  if r.kind = 'dm' and exists (select 1 from public.chat_blocks where (blocker = r.dm_a and blocked = r.dm_b) or (blocker = r.dm_b and blocked = r.dm_a)) then
    raise exception 'This chat is blocked';
  end if;
  prob := public.forum_text_problem(b);
  if prob = 'phone' then raise exception 'Please do not write phone numbers'; end if;
  if prob = 'words' then raise exception 'Please write politely'; end if;
  if prob = 'links' then raise exception 'At most 2 links'; end if;
  if (select count(*) from public.chat_messages where author_id = me and created_at > now() - interval '30 seconds') >= 8 then
    raise exception 'Too many messages, wait a moment';
  end if;
  if p_reply is not null and not exists (select 1 from public.chat_messages where id = p_reply and room_id = p_room) then p_reply := null; end if;
  insert into public.chat_messages (room_id, author_id, body, reply_to) values (p_room, me, b, p_reply) returning * into m;
  update public.chat_rooms set last_at = m.created_at where id = p_room;
  insert into public.chat_reads (room_id, profile_id, last_id) values (p_room, me, m.id)
    on conflict (room_id, profile_id) do update set last_id = greatest(public.chat_reads.last_id, excluded.last_id);
  return jsonb_build_object('id', m.id, 'at', m.created_at);
end;
$$;

-- open (or find) a private chat with another STUDENT
create or replace function public.chat_dm(p_other uuid)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); a uuid; b uuid; rid bigint;
begin
  if p_other is null or p_other = me then raise exception 'Choose another student'; end if;
  if not exists (select 1 from public.profiles where id = me and role = 'student')
     or not exists (select 1 from public.profiles where id = p_other and role = 'student') then
    raise exception 'Private chats are only between students';
  end if;
  a := least(me, p_other); b := greatest(me, p_other);
  select id into rid from public.chat_rooms where kind = 'dm' and dm_a = a and dm_b = b;
  if rid is null then insert into public.chat_rooms (kind, dm_a, dm_b) values ('dm', a, b) returning id into rid; end if;
  return rid;
end;
$$;

-- students a student can start a private chat with (name + class only)
create or replace function public.chat_students(p_q text default null)
returns table (id uuid, full_name text, class_name text) language sql stable security definer set search_path = '' as $$
  select p.id, p.full_name, c.name from public.profiles p
  left join public.students s on s.profile_id = p.id and s.status = 'studying'
  left join public.classes c on c.id = s.current_class_id
  where p.role = 'student' and p.id <> (select auth.uid())
    and exists (select 1 from public.profiles me where me.id = (select auth.uid()) and me.role = 'student')
    and (p_q is null or lower(p.full_name) like '%' || lower(btrim(p_q)) || '%')
  order by c.name nulls last, p.full_name limit 40;
$$;

create or replace function public.chat_read(p_room bigint, p_last bigint)
returns void language sql security definer set search_path = '' as $$
  insert into public.chat_reads (room_id, profile_id, last_id)
  select p_room, (select auth.uid()), p_last where public.chat_can_read(p_room)
  on conflict (room_id, profile_id) do update set last_id = greatest(public.chat_reads.last_id, excluded.last_id);
$$;

-- delete: the author (own message) or a moderator of the room; the text is cleared
create or replace function public.chat_delete(p_msg bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare m public.chat_messages;
begin
  select * into m from public.chat_messages where id = p_msg;
  if m.id is null then raise exception 'Message not found'; end if;
  if not (m.author_id = (select auth.uid()) or public.chat_can_moderate(m.room_id)) then raise exception 'You cannot delete this message'; end if;
  update public.chat_messages set body = '…', deleted_at = now(), deleted_by = (select auth.uid()) where id = p_msg;
end;
$$;

-- hide / show (moderators): the author still sees a hidden message, others do not
create or replace function public.chat_hide(p_msg bigint, p_hide boolean)
returns void language plpgsql security definer set search_path = '' as $$
declare m public.chat_messages;
begin
  select * into m from public.chat_messages where id = p_msg;
  if m.id is null or not public.chat_can_moderate(m.room_id) then raise exception 'Only a moderator can do this'; end if;
  update public.chat_messages set hidden = p_hide where id = p_msg;
  if not p_hide then delete from public.chat_reports where message_id = p_msg; end if;
end;
$$;

-- report: 3 different people hide the message; the admins are told at once
create or replace function public.chat_report(p_msg bigint, p_reason text)
returns void language plpgsql security definer set search_path = '' as $$
declare m public.chat_messages; n int;
begin
  select * into m from public.chat_messages where id = p_msg;
  if m.id is null or not public.chat_can_read(m.room_id) then raise exception 'Message not found'; end if;
  if m.author_id = (select auth.uid()) then return; end if;
  insert into public.chat_reports (message_id, reporter, reason) values (p_msg, (select auth.uid()), left(nullif(btrim(coalesce(p_reason, '')), ''), 300))
    on conflict do nothing;
  select count(*) into n from public.chat_reports where message_id = p_msg;
  if n >= 3 and not m.hidden then update public.chat_messages set hidden = true where id = p_msg; end if;
  insert into public.notifications (user_id, kind, title, body, link)
  select p.id, 'chat_report', left(m.body, 120), coalesce(nullif(btrim(coalesce(p_reason, '')), ''), '—'), 'chat.html#r' || m.room_id || '/m' || m.id
  from public.profiles p where p.role = 'admin';
end;
$$;

-- mute a student for a while (any teacher or the admin); 0 minutes = unmute
create or replace function public.chat_mute(p_who uuid, p_minutes int, p_reason text default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_staff() then raise exception 'Only teachers can mute'; end if;
  if exists (select 1 from public.profiles where id = p_who and role in ('teacher', 'admin')) then raise exception 'Teachers cannot be muted'; end if;
  if coalesce(p_minutes, 0) <= 0 then delete from public.chat_mutes where profile_id = p_who; return; end if;
  insert into public.chat_mutes (profile_id, until, reason, by_id) values (p_who, now() + make_interval(mins => least(p_minutes, 60 * 24 * 30)), left(p_reason, 300), (select auth.uid()))
    on conflict (profile_id) do update set until = excluded.until, reason = excluded.reason, by_id = excluded.by_id, created_at = now();
end;
$$;

-- block / unblock another student (no more private messages either way)
create or replace function public.chat_block(p_who uuid, p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if p_who = (select auth.uid()) then return; end if;
  if p_on then insert into public.chat_blocks (blocker, blocked) values ((select auth.uid()), p_who) on conflict do nothing;
  else delete from public.chat_blocks where blocker = (select auth.uid()) and blocked = p_who; end if;
end;
$$;

-- reports waiting for the admin / moderators
create or replace function public.chat_report_list()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x order by x ->> 'at' desc), '[]'::jsonb) from (
    select jsonb_build_object('msg', m.id, 'room', m.room_id, 'body', m.body, 'hidden', m.hidden, 'author', m.author_id,
      'author_name', (select full_name from public.profiles where id = m.author_id), 'at', max(rp.created_at), 'n', count(*),
      'reasons', jsonb_agg(rp.reason) filter (where rp.reason is not null)) x
    from public.chat_reports rp join public.chat_messages m on m.id = rp.message_id
    where m.deleted_at is null and public.chat_can_moderate(m.room_id)
    group by m.id) q;
$$;

-- optional clean-up of old messages (not scheduled; the admin can run it or ask for a schedule)
create or replace function public.chat_cleanup(p_days int default 180)
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not (public.is_admin() or (select auth.uid()) is null) then raise exception 'Only the admin'; end if;
  delete from public.chat_messages where created_at < now() - make_interval(days => greatest(p_days, 30));
  get diagnostics n = row_count; return n;
end;
$$;

revoke all on function public.chat_rooms_list(), public.chat_send(bigint, text, bigint), public.chat_dm(uuid), public.chat_students(text),
  public.chat_read(bigint, bigint), public.chat_delete(bigint), public.chat_hide(bigint, boolean), public.chat_report(bigint, text),
  public.chat_mute(uuid, int, text), public.chat_block(uuid, boolean), public.chat_report_list(), public.chat_cleanup(int) from public, anon;
grant execute on function public.chat_rooms_list(), public.chat_send(bigint, text, bigint), public.chat_dm(uuid), public.chat_students(text),
  public.chat_read(bigint, bigint), public.chat_delete(bigint), public.chat_hide(bigint, boolean), public.chat_report(bigint, text),
  public.chat_mute(uuid, int, text), public.chat_block(uuid, boolean), public.chat_report_list(), public.chat_cleanup(int) to authenticated;
