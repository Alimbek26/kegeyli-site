-- =====================================================================
-- Kegeyli portal · 201: Milliy dástúr, documents a student sends (26 Dec 2026)
-- Run after 198 and 200. Safe to run again. Replaces nothing, changes no old table.
--
-- A programme student sends a certificate or a diploma from the own page (dastur.html#wins); it waits here until the counsellor looks at it.
--   waiting -> ok: a line is made in md_docs (sql/200) with the same file | -> no: with a reason the student reads; the file is deleted, the line stays
-- The file: Cloudflare R2, purpose "md-sent" of the files function: opened only by the student who sent it and by admins.
-- Rules: a student writes only through md_send / md_sent_drop and sees only own lines (md_sent_mine); passports are not asked for here (no kind "id");
-- at most 20 waiting and 30 a day; the notice to the counsellor has no name and no title (Telegram), and comes at most once an hour.
-- =====================================================================
create table if not exists public.md_sent (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.md_students(id) on delete cascade,
  kind text not null check (kind in ('exam', 'award', 'transcript', 'other')),
  title text not null check (char_length(trim(title)) between 2 and 120),
  on_date date,
  file_id uuid unique,                                                  -- null = refused, the file is gone
  file_name text not null check (char_length(file_name) between 1 and 200),
  size_kb int check (size_kb between 0 and 20480),
  state text not null default 'waiting' check (state in ('waiting', 'ok', 'no')),
  reply text check (char_length(reply) <= 500),
  sent_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  decided_at timestamptz, decided_by uuid references public.profiles(id) on delete set null
);
create index if not exists md_sent_student on public.md_sent (student_id, state);
alter table public.md_sent enable row level security;
revoke all on public.md_sent from public, anon, authenticated;
grant select on public.md_sent to authenticated;
drop policy if exists "milliy dastur: admins read" on public.md_sent;
create policy "milliy dastur: admins read" on public.md_sent for select to authenticated using ((select public.is_admin()));

-- ===== asked by the files function (service role) =====
create or replace function public.md_can_send(p_user uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.md_links l join public.profiles p on p.id = l.profile_id join public.md_students s on s.id = l.student_id
    where l.profile_id = p_user and p.role in ('dastur', 'student') and s.status <> 'left'
      and (select count(*) from public.md_sent x where x.student_id = s.id and x.state = 'waiting') < 20
      and (select count(*) from public.files f where f.owner_id = p_user and f.purpose = 'md-sent' and f.created_at > now() - interval '1 day') < 30)
$$;
-- a file with a line may not be deleted by the student any more
create or replace function public.md_sent_used(p_file uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.md_sent where file_id = p_file) or exists (select 1 from public.md_docs where file_path = 'r2:' || p_file)
$$;

-- ===== student =====
create or replace function public.md_send(p_file uuid, p_kind text, p_title text, p_date date default null) returns bigint
language plpgsql security definer set search_path = '' as $$
declare sid bigint := public.md_my_student(); f public.files; new_id bigint; quiet boolean;
begin
  if sid is null then raise exception 'no student' using errcode = '42501'; end if;
  perform pg_advisory_xact_lock(hashtext('md_send'), sid::int);
  select * into f from public.files where id = p_file and owner_id = (select auth.uid()) and purpose = 'md-sent' and visibility = 'private' and status = 'ready';
  if not found then raise exception 'no such file'; end if;
  if public.md_sent_used(p_file) then raise exception 'already sent'; end if;
  if (select count(*) from public.md_sent where student_id = sid and state = 'waiting') >= 20 then raise exception 'too many waiting'; end if;
  if p_date > (now() at time zone 'Asia/Tashkent')::date or p_date < date '2010-01-01' then raise exception 'bad date'; end if;
  select exists (select 1 from public.md_sent where created_at > now() - interval '1 hour') into quiet;
  insert into public.md_sent (student_id, kind, title, on_date, file_id, file_name, size_kb, sent_by)
    values (sid, p_kind, trim(p_title), p_date, f.id, f.name, (f.size / 1024)::int, (select auth.uid())) returning id into new_id;
  if not quiet then
    insert into public.notifications (user_id, kind, title, body, link)
      select a.profile_id, 'md_sent', 'Milliy dástúr · Milliy dastur', 'Tekseriw ushın jańa hújjet keldi · Tekshirish uchun yangi hujjat keldi', 'milliy.html#home' from public.md_alert_people a;
  end if;
  return new_id;
end $$;

-- own lines, newest first; p_student: an admin looks at the page of one student
create or replace function public.md_sent_mine(p_student bigint default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare sid bigint;
begin
  if p_student is not null then
    if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if; sid := p_student;
  else sid := public.md_my_student(); end if;
  if sid is null then return '[]'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind, 'title', x.title, 'on_date', x.on_date, 'state', x.state, 'reply', x.reply, 'created_at', x.created_at,
      'file_id', case when x.state = 'waiting' or exists (select 1 from public.md_docs d where d.file_path = 'r2:' || x.file_id) then x.file_id end) order by x.id desc) from public.md_sent x where x.student_id = sid), '[]');
end $$;

-- take back a waiting one, or clear a refused one from the list. Returns the file to delete, or null
create or replace function public.md_sent_drop(p_id bigint) returns uuid
language plpgsql security definer set search_path = '' as $$
declare sid bigint := public.md_my_student(); f uuid;
begin
  if sid is null then raise exception 'no student' using errcode = '42501'; end if;
  delete from public.md_sent where id = p_id and student_id = sid and state in ('waiting', 'no') returning file_id into f;
  if not found then raise exception 'no such document'; end if;
  return f;
end $$;

-- ===== counsellor ===== returns the file to delete when refused, else null
create or replace function public.md_sent_decide(p_id bigint, p_ok boolean, p_kind text default null, p_title text default null, p_date date default null, p_reply text default null) returns uuid
language plpgsql security definer set search_path = '' as $$
declare x public.md_sent; nm text; i int := 1; base text; ext text;
begin
  if public.is_admin() is not true then raise exception 'only an admin' using errcode = '42501'; end if;
  select * into x from public.md_sent where id = p_id for update;
  if not found or x.state <> 'waiting' then raise exception 'already decided'; end if;
  if p_ok then
    ext := coalesce(substring(x.file_name from '\.[A-Za-z0-9]{1,5}$'), ''); base := left(left(x.file_name, char_length(x.file_name) - char_length(ext)), 185); nm := base || ext;
    while exists (select 1 from public.md_docs where student_id = x.student_id and file_name = nm) loop i := i + 1; nm := base || ' (' || i || ')' || ext; end loop;
    insert into public.md_docs (student_id, kind, title, on_date, file_path, file_name, size_kb)
      values (x.student_id, coalesce(p_kind, x.kind), coalesce(nullif(trim(p_title), ''), x.title), p_date, 'r2:' || x.file_id, nm, x.size_kb);
    update public.md_sent set state = 'ok', reply = null, decided_at = now(), decided_by = (select auth.uid()) where id = p_id;
    return null;
  end if;
  if char_length(trim(coalesce(p_reply, ''))) < 3 then raise exception 'a reason is needed'; end if;
  update public.md_sent set state = 'no', reply = trim(p_reply), file_id = null, decided_at = now(), decided_by = (select auth.uid()) where id = p_id;
  return x.file_id;
end $$;

do $$ declare f text; begin
  foreach f in array array['md_send(uuid, text, text, date)', 'md_sent_mine(bigint)', 'md_sent_drop(bigint)', 'md_sent_decide(bigint, boolean, text, text, date, text)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
  foreach f in array array['md_can_send(uuid)', 'md_sent_used(uuid)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f); execute format('grant execute on function public.%s to service_role', f); end loop;
end $$;
