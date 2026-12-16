-- 94: Ped keńes, the pedagogical council (pedkenes.html), part 1: meeting, attendance, votes, minutes.
-- Safe to run twice. Needs 01 (is_admin, is_staff), 14/15/21 (teachers, task_level), 20 (notifications).
-- Rules follow the Model Regulation No. 2799 (wording in force since 13.04.2026):
--   quorum 2/3 of the members, 1/3 for an extraordinary meeting; a decision needs more than half of those present;
--   time, place and agenda a week ahead; minutes are numbered from 1 again every August.
-- Who does what:
--   managers = the admins, the director (teachers.task_level) and the secretary (pk_settings.secretary_slug): they write;
--   all staff read announced and finished meetings: agenda, decisions and votes. They never get attendance by name,
--     what was said (heard, spoke) or a question marked private;
--   students and the public website get nothing.
-- The tables have no grants at all: everything goes through the functions below.

-- ===== 1. TABLES =====
create table if not exists public.pk_settings (
  id boolean primary key default true check (id),
  secretary_slug text references public.teachers(slug) on delete set null on update cascade
);
-- the HR specialist keeps the minutes (owner, Dec 2026); changed on the page, a second run does not overwrite it
insert into public.pk_settings (id, secretary_slug)
  values (true, (select slug from public.teachers where slug = 'gulziba-temirxanova')) on conflict (id) do nothing;

-- only people whose membership differs from the rule in pk_is_member()
create table if not exists public.pk_roster (
  slug text primary key references public.teachers(slug) on delete cascade on update cascade,
  member boolean not null
);

-- the school counsellor (by the ministry's counsellor regulation) and the psychologist count as pedagogical staff
insert into public.pk_roster (slug, member) select slug, true from public.teachers where slug in ('alimbek-jumamuratov', 'baxtiyar-perdebaev')
  on conflict (slug) do nothing;

create table if not exists public.pk_meetings (
  id bigint generated always as identity primary key,
  year_id text not null,
  no int not null check (no between 1 and 99),
  kind text not null default 'regular' check (kind in ('regular', 'extra')),
  held_on date not null,
  held_at time not null default '15:00',
  place text check (char_length(place) <= 200),
  chair text check (char_length(chair) <= 120),
  secretary text check (char_length(secretary) <= 120),
  guests text check (char_length(guests) <= 1000),
  status text not null default 'draft' check (status in ('draft', 'announced', 'closed')),
  notice_at timestamptz,
  closed_at timestamptz,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  unique (year_id, no)
);

create table if not exists public.pk_items (
  id bigint generated always as identity primary key,
  meeting_id bigint not null references public.pk_meetings(id) on delete cascade,
  pos int not null,
  title text not null default '' check (char_length(title) <= 300),
  speaker text check (char_length(speaker) <= 200),
  heard text check (char_length(heard) <= 5000),
  spoke text check (char_length(spoke) <= 5000),
  decision text check (char_length(decision) <= 3000),
  resp text check (char_length(resp) <= 300),
  due_on date,
  vote boolean not null default true,                    -- false = heard only, no vote
  votes_no int not null default 0 check (votes_no >= 0),
  votes_abs int not null default 0 check (votes_abs >= 0),
  private boolean not null default false                 -- names a pupil or a personal matter: managers only
);
create index if not exists pk_items_meeting on public.pk_items (meeting_id, pos);

-- the member list of one meeting; it stops following the roster when the meeting is closed
create table if not exists public.pk_attendance (
  meeting_id bigint not null references public.pk_meetings(id) on delete cascade,
  slug text not null,
  full_name text not null,
  role text,
  present boolean not null default false,
  primary key (meeting_id, slug)
);

alter table public.pk_settings enable row level security;
alter table public.pk_roster enable row level security;
alter table public.pk_meetings enable row level security;
alter table public.pk_items enable row level security;
alter table public.pk_attendance enable row level security;
revoke all on public.pk_settings, public.pk_roster, public.pk_meetings, public.pk_items, public.pk_attendance from public, anon, authenticated;

-- ===== 2. HELPERS =====
create or replace function public.pk_can_manage()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or exists (
    select 1 from public.teachers t join public.profiles p on p.id = t.profile_id
     where t.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin')
       and (t.task_level = 'director' or t.slug = (select secretary_slug from public.pk_settings)));
$$;

-- members: the director, the deputies and every teacher; anybody else only when ticked on the page
create or replace function public.pk_is_member(p_slug text)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select r.member from public.pk_roster r where r.slug = t.slug), t.task_level is not null or t.kind = 'teacher', false)
    from public.teachers t where t.slug = p_slug;
$$;

create or replace function public.pk_need(p_total int, p_kind text)
returns int language sql immutable set search_path = '' as $$
  select case when p_kind = 'extra' then (p_total + 2) / 3 else (2 * p_total + 2) / 3 end;
$$;

create or replace function public.pk_year(p_day date)
returns text language sql immutable set search_path = '' as $$
  select case when extract(month from p_day) >= 8 then extract(year from p_day)::int || '-' || (extract(year from p_day)::int + 1)
              else (extract(year from p_day)::int - 1) || '-' || extract(year from p_day)::int end;
$$;

-- bring the member list of one open meeting up to date, keeping who was already marked present
create or replace function public.pk_sync_roster(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.pk_meetings where id = p_id and status <> 'closed') then return; end if;
  delete from public.pk_attendance a where a.meeting_id = p_id
    and not exists (select 1 from public.teachers t where t.slug = a.slug and public.pk_is_member(t.slug));
  insert into public.pk_attendance (meeting_id, slug, full_name, role)
    select p_id, t.slug, t.full_name, coalesce(t.position, t.subject) from public.teachers t where public.pk_is_member(t.slug)
    on conflict (meeting_id, slug) do update set full_name = excluded.full_name, role = excluded.role;
end $$;

-- the caller must be a manager and the meeting still open; locks the row so two people cannot cross each other
create or replace function public.pk_open_meeting(p_id bigint)
returns public.pk_meetings language plpgsql security definer set search_path = '' as $$
declare m public.pk_meetings;
begin
  if not public.pk_can_manage() then raise exception 'pk: no rights'; end if;
  select * into m from public.pk_meetings where id = p_id for update;
  if m.id is null then raise exception 'pk: not found'; end if;
  if m.status = 'closed' then raise exception 'pk: closed'; end if;
  return m;
end $$;

-- ===== 3. READING =====
create or replace function public.pk_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare mng boolean := public.pk_can_manage();
begin
  if not public.is_staff() then raise exception 'pk: no rights'; end if;
  return jsonb_build_object(
    'manage', mng, 'admin', public.is_admin(),
    'secretary', (select jsonb_build_object('slug', t.slug, 'name', t.full_name, 'account', t.profile_id is not null)
                    from public.pk_settings s join public.teachers t on t.slug = s.secretary_slug),
    'director', (select t.full_name from public.teachers t where t.task_level = 'director' order by t.slug limit 1),
    'people', case when mng then (select jsonb_agg(jsonb_build_object('slug', t.slug, 'name', t.full_name, 'role', coalesce(t.position, t.subject),
                    'kind', t.kind, 'member', public.pk_is_member(t.slug), 'account', t.profile_id is not null) order by t.kind, t.full_name)
                    from public.teachers t where t.kind in ('leader', 'teacher') or t.task_level is not null) end,
    'meetings', coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'year', m.year_id, 'no', m.no, 'kind', m.kind, 'held_on', m.held_on,
                    'held_at', to_char(m.held_at, 'HH24:MI'), 'place', m.place, 'status', m.status,
                    'items', (select count(*) from public.pk_items i where i.meeting_id = m.id),
                    'present', (select count(*) from public.pk_attendance a where a.meeting_id = m.id and a.present),
                    'total', (select count(*) from public.pk_attendance a where a.meeting_id = m.id)) order by m.held_on desc, m.no desc)
                    from public.pk_meetings m where mng or m.status <> 'draft'), '[]'::jsonb));
end $$;

create or replace function public.pk_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare mng boolean := public.pk_can_manage(); m public.pk_meetings; tot int; pre int;
begin
  if not public.is_staff() then raise exception 'pk: no rights'; end if;
  select * into m from public.pk_meetings where id = p_id and (mng or status <> 'draft');
  if m.id is null then raise exception 'pk: not found'; end if;
  select count(*), count(*) filter (where present) into tot, pre from public.pk_attendance where meeting_id = p_id;
  return jsonb_build_object('id', m.id, 'year', m.year_id, 'no', m.no, 'kind', m.kind, 'held_on', m.held_on, 'held_at', to_char(m.held_at, 'HH24:MI'),
    'place', m.place, 'chair', m.chair, 'secretary', m.secretary, 'guests', case when mng then m.guests end, 'status', m.status,
    'notice_at', m.notice_at, 'closed_at', m.closed_at, 'total', tot, 'present', pre, 'need', public.pk_need(tot, m.kind),
    'items', coalesce((select jsonb_agg(case
        when mng then to_jsonb(i) - 'meeting_id'
        when i.private then jsonb_build_object('id', i.id, 'pos', i.pos, 'private', true)
        when m.status = 'closed' then to_jsonb(i) - 'meeting_id' - 'heard' - 'spoke'
        else jsonb_build_object('id', i.id, 'pos', i.pos, 'title', i.title, 'speaker', i.speaker, 'private', false) end order by i.pos, i.id)
        from public.pk_items i where i.meeting_id = p_id), '[]'::jsonb),
    'people', case when mng then coalesce((select jsonb_agg(jsonb_build_object('slug', a.slug, 'name', a.full_name, 'role', a.role, 'present', a.present)
        order by a.full_name) from public.pk_attendance a where a.meeting_id = p_id), '[]'::jsonb) end);
end $$;

-- ===== 4. WRITING =====
-- p holds only the fields that changed
create or replace function public.pk_save_meeting(p_id bigint, p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare m public.pk_meetings; d date; y text; n int; new_id bigint;
begin
  if not public.pk_can_manage() then raise exception 'pk: no rights'; end if;
  if p_id is null then
    d := (p->>'held_on')::date;
    if d is null then raise exception 'pk: date'; end if;
    y := public.pk_year(d);
    perform pg_advisory_xact_lock(hashtext('pk' || y));
    n := coalesce((p->>'no')::int, (select max(no) + 1 from public.pk_meetings where year_id = y), 1);
    insert into public.pk_meetings (year_id, no, kind, held_on, held_at, place, chair, secretary, created_by)
      values (y, n, coalesce(p->>'kind', 'regular'), d, coalesce((p->>'held_at')::time, '15:00'), nullif(trim(p->>'place'), ''),
        (select full_name from public.teachers where task_level = 'director' order by slug limit 1),
        (select t.full_name from public.pk_settings s join public.teachers t on t.slug = s.secretary_slug), (select auth.uid()))
      returning id into new_id;
    perform public.pk_sync_roster(new_id);
    return new_id;
  end if;
  m := public.pk_open_meeting(p_id);
  if p ? 'held_on' and nullif(p->>'held_on', '') is null then raise exception 'pk: date'; end if;
  d := coalesce((p->>'held_on')::date, m.held_on);
  update public.pk_meetings set
    held_on = d, year_id = public.pk_year(d),
    no = coalesce((p->>'no')::int, no), kind = coalesce(p->>'kind', kind),
    held_at = coalesce(nullif(p->>'held_at', '')::time, held_at),
    place = case when p ? 'place' then nullif(trim(p->>'place'), '') else place end,
    chair = case when p ? 'chair' then nullif(trim(p->>'chair'), '') else chair end,
    secretary = case when p ? 'secretary' then nullif(trim(p->>'secretary'), '') else secretary end,
    guests = case when p ? 'guests' then nullif(trim(p->>'guests'), '') else guests end
    where id = p_id;
  return p_id;
end $$;

create or replace function public.pk_save_item(p_meeting bigint, p_id bigint, p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare i public.pk_items; new_id bigint; pre int;
begin
  perform public.pk_open_meeting(p_meeting);
  if p_id is null then
    insert into public.pk_items (meeting_id, pos, title)
      values (p_meeting, coalesce((select max(pos) + 1 from public.pk_items where meeting_id = p_meeting), 1), coalesce(trim(p->>'title'), ''))
      returning id into new_id;
    return new_id;
  end if;
  select * into i from public.pk_items where id = p_id and meeting_id = p_meeting;
  if i.id is null then raise exception 'pk: not found'; end if;
  if p ? 'votes_no' or p ? 'votes_abs' then
    select count(*) into pre from public.pk_attendance where meeting_id = p_meeting and present;
    if coalesce((p->>'votes_no')::int, i.votes_no) + coalesce((p->>'votes_abs')::int, i.votes_abs) > pre then raise exception 'pk: votes'; end if;
  end if;
  update public.pk_items set
    title = case when p ? 'title' then coalesce(trim(p->>'title'), '') else title end,
    speaker = case when p ? 'speaker' then nullif(trim(p->>'speaker'), '') else speaker end,
    heard = case when p ? 'heard' then nullif(trim(p->>'heard'), '') else heard end,
    spoke = case when p ? 'spoke' then nullif(trim(p->>'spoke'), '') else spoke end,
    decision = case when p ? 'decision' then nullif(trim(p->>'decision'), '') else decision end,
    resp = case when p ? 'resp' then nullif(trim(p->>'resp'), '') else resp end,
    due_on = case when p ? 'due_on' then nullif(p->>'due_on', '')::date else due_on end,
    vote = coalesce((p->>'vote')::boolean, vote),
    votes_no = coalesce((p->>'votes_no')::int, votes_no),
    votes_abs = coalesce((p->>'votes_abs')::int, votes_abs),
    private = coalesce((p->>'private')::boolean, private)
    where id = p_id;
  return p_id;
end $$;

create or replace function public.pk_del_item(p_meeting bigint, p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.pk_open_meeting(p_meeting);
  delete from public.pk_items where id = p_id and meeting_id = p_meeting;
end $$;

create or replace function public.pk_move_item(p_meeting bigint, p_id bigint, p_up boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.pk_open_meeting(p_meeting);
  update public.pk_items i set pos = x.n * 10 + case when i.id = p_id then (case when p_up then -15 else 15 end) else 0 end
    from (select id, row_number() over (order by pos, id) n from public.pk_items where meeting_id = p_meeting) x where x.id = i.id;
  update public.pk_items i set pos = x.n
    from (select id, row_number() over (order by pos, id) n from public.pk_items where meeting_id = p_meeting) x where x.id = i.id;
end $$;

-- p_slug null = everybody
create or replace function public.pk_mark(p_meeting bigint, p_slug text, p_present boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.pk_open_meeting(p_meeting);
  update public.pk_attendance set present = p_present where meeting_id = p_meeting and (p_slug is null or slug = p_slug);
end $$;

-- notice to every member with a portal account; returns how many got it. Agenda titles are not sent (Telegram).
create or replace function public.pk_announce(p_id bigint)
returns int language plpgsql security definer set search_path = '' as $$
declare m public.pk_meetings; n int;
begin
  m := public.pk_open_meeting(p_id);
  if not exists (select 1 from public.pk_items where meeting_id = p_id and title <> '') then raise exception 'pk: agenda'; end if;
  if m.held_on < (now() at time zone 'Asia/Tashkent')::date then raise exception 'pk: past'; end if;
  perform public.pk_sync_roster(p_id);
  update public.pk_meetings set status = 'announced', notice_at = now() where id = p_id;
  insert into public.notifications (user_id, kind, title, body, link)
    select distinct t.profile_id, 'pk_notice', concat_ws(' · ', to_char(m.held_on, 'DD.MM.YYYY'), to_char(m.held_at, 'HH24:MI'), m.place), null, 'pedkenes.html#m' || p_id
      from public.pk_attendance a join public.teachers t on t.slug = a.slug join public.profiles p on p.id = t.profile_id
     where a.meeting_id = p_id and p.role in ('teacher', 'admin') and t.profile_id is distinct from (select auth.uid());
  get diagnostics n = row_count;
  return n;
end $$;

-- finish: the minutes can no longer be changed
create or replace function public.pk_close(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare m public.pk_meetings; tot int; pre int;
begin
  m := public.pk_open_meeting(p_id);
  if m.held_on > (now() at time zone 'Asia/Tashkent')::date then raise exception 'pk: future'; end if;
  select count(*), count(*) filter (where present) into tot, pre from public.pk_attendance where meeting_id = p_id;
  if tot = 0 or pre < public.pk_need(tot, m.kind) then raise exception 'pk: quorum'; end if;
  if not exists (select 1 from public.pk_items where meeting_id = p_id)
     or exists (select 1 from public.pk_items where meeting_id = p_id and title = '') then raise exception 'pk: agenda'; end if;
  if exists (select 1 from public.pk_items where meeting_id = p_id and vote and votes_no + votes_abs > pre) then raise exception 'pk: votes'; end if;
  if exists (select 1 from public.pk_items where meeting_id = p_id and vote and decision is null) then raise exception 'pk: decision'; end if;
  update public.pk_meetings set status = 'closed', closed_at = now() where id = p_id;
end $$;

-- an admin may open finished minutes again (a mistake found before signing)
create or replace function public.pk_reopen(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'pk: no rights'; end if;
  update public.pk_meetings set status = 'announced', closed_at = null where id = p_id and status = 'closed';
end $$;

-- only a draft can be deleted: minutes are kept permanently
create or replace function public.pk_delete(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare m public.pk_meetings;
begin
  m := public.pk_open_meeting(p_id);
  if m.status <> 'draft' then raise exception 'pk: announced'; end if;
  delete from public.pk_meetings where id = p_id;
end $$;

create or replace function public.pk_set_member(p_slug text, p_member boolean)
returns void language plpgsql security definer set search_path = '' as $$
declare r record;
begin
  if not public.pk_can_manage() then raise exception 'pk: no rights'; end if;
  insert into public.pk_roster (slug, member) values (p_slug, p_member) on conflict (slug) do update set member = excluded.member;
  for r in select id from public.pk_meetings where status <> 'closed' loop perform public.pk_sync_roster(r.id); end loop;
end $$;

create or replace function public.pk_set_secretary(p_slug text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'pk: no rights'; end if;
  update public.pk_settings set secretary_slug = p_slug where id;
  update public.pk_meetings set secretary = (select full_name from public.teachers where slug = p_slug) where status = 'draft';
end $$;

-- ===== 5. WHO MAY CALL WHAT =====
revoke all on function public.pk_can_manage(), public.pk_is_member(text), public.pk_need(int, text), public.pk_year(date), public.pk_sync_roster(bigint),
  public.pk_open_meeting(bigint), public.pk_home(), public.pk_get(bigint), public.pk_save_meeting(bigint, jsonb), public.pk_save_item(bigint, bigint, jsonb),
  public.pk_del_item(bigint, bigint), public.pk_move_item(bigint, bigint, boolean), public.pk_mark(bigint, text, boolean), public.pk_announce(bigint),
  public.pk_close(bigint), public.pk_reopen(bigint), public.pk_delete(bigint), public.pk_set_member(text, boolean), public.pk_set_secretary(text)
  from public, anon, authenticated;
grant execute on function public.pk_home(), public.pk_get(bigint), public.pk_save_meeting(bigint, jsonb), public.pk_save_item(bigint, bigint, jsonb),
  public.pk_del_item(bigint, bigint), public.pk_move_item(bigint, bigint, boolean), public.pk_mark(bigint, text, boolean), public.pk_announce(bigint),
  public.pk_close(bigint), public.pk_reopen(bigint), public.pk_delete(bigint), public.pk_set_member(text, boolean), public.pk_set_secretary(text)
  to authenticated;
