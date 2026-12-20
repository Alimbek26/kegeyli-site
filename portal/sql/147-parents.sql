-- 147: Parent accounts (PREVIEW, Dec 2026). Safe to run twice. Needs 06 (students), 82 (abs_admin, abs_my_classes), 86 (pj_*), 116 (roles), 58 (reg_notify_admins).
-- NOT RUN YET: the owner confirms the privacy rules first. Until then the switch parent_settings.on stays false and every
-- parent function answers "parents are not switched on", even after this file is run.
--
-- Privacy rules (what the owner confirms; change them here AND in parent.js / CHANGELOG together):
--   1. A parent sees ONLY the children linked to their account. Nothing about other pupils, teachers' notes, the psychologist,
--      the counsellor, documents, chat, forum names or personal data (birth date, address, phones).
--   2. A link is made only with a one-time code that the class teacher (this school year) or an admin makes for ONE pupil and
--      gives to the family on paper. The code works once, for 14 days; only its sha256 is kept. Wrong codes count (10 / hour).
--   3. Per child the parent reads: name and class; grades and NB marks of the last 60 days from the PIIMA journal copy
--      (subject, date, grade, out of, absent/excused); homework of the last 14 days. Nothing else.
--   4. A parent cannot write anything here (absences keep going through the website form, absence/).
--   5. An admin can see every link and remove one (`parent_unlink`); a removed link is gone at once.
-- Tables have no grants: pages call only the parent_* functions below.

-- ===== 1. Role =====
alter table public.profiles drop constraint if exists profiles_role_check;
alter table public.profiles add constraint profiles_role_check check (role in ('pending', 'student', 'teacher', 'admin', 'blocked', 'guest', 'parent'));

-- ===== 2. Tables =====
create table if not exists public.parent_settings (
  id boolean primary key default true check (id),
  "on" boolean not null default false               -- the one switch; the page switch is FEATURES.parents in config.js
);
insert into public.parent_settings (id) values (true) on conflict (id) do nothing;

create table if not exists public.parent_links (
  parent_id uuid not null references public.profiles(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  made_by uuid references public.profiles(id) on delete set null,     -- who made the code that was used
  created_at timestamptz not null default now(),
  primary key (parent_id, student_id)
);
create index if not exists parent_links_student_idx on public.parent_links(student_id);

create table if not exists public.parent_codes (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  code_sha256 text not null unique,
  made_by uuid references public.profiles(id) on delete set null,
  made_at timestamptz not null default now(),
  expires_at timestamptz not null default now() + interval '14 days',
  used_at timestamptz, used_by uuid references public.profiles(id) on delete set null
);
create index if not exists parent_codes_student_idx on public.parent_codes(student_id);

create table if not exists public.parent_code_tries (
  who uuid not null, at timestamptz not null default now()
);
create index if not exists parent_code_tries_who_idx on public.parent_code_tries(who, at);

alter table public.parent_settings enable row level security;
alter table public.parent_links enable row level security;
alter table public.parent_codes enable row level security;
alter table public.parent_code_tries enable row level security;
revoke all on public.parent_settings, public.parent_links, public.parent_codes, public.parent_code_tries from public, anon, authenticated;

-- ===== 3. Helpers =====
create or replace function public.parent_on() returns boolean
language sql stable security definer set search_path = '' as $$ select coalesce((select "on" from public.parent_settings), false) $$;

-- may the signed-in person make a code for this pupil? admin, or the pupil's class teacher this school year
create or replace function public.parent_can_code(p_student uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select public.abs_admin() or exists (
    select 1 from public.students s join public.classes c on c.id = s.current_class_id
     where s.id = p_student and s.status = 'studying' and c.name = any (public.abs_my_classes()))
$$;

-- the children of the signed-in parent (ids only)
create or replace function public.parent_my_children() returns setof uuid
language sql stable security definer set search_path = '' as $$
  select l.student_id from public.parent_links l join public.profiles p on p.id = l.parent_id
   where l.parent_id = (select auth.uid()) and p.role = 'parent' and public.parent_on()
$$;

-- ===== 4. Staff: make a code, see and remove links =====
create or replace function public.parent_code_make(p_student uuid)
returns text language plpgsql security definer set search_path = '' as $$
declare code text;
begin
  if not public.parent_on() then raise exception 'parents are not switched on'; end if;
  if not public.parent_can_code(p_student) then raise exception 'only the class teacher or an admin'; end if;
  -- 10 signs without letters that look alike (0/O, 1/I/L); shown to the family as XXXXX-XXXXX
  code := upper(substr(translate(encode(extensions.gen_random_bytes(16), 'base64'), '+/=0O1IL', ''), 1, 10));
  -- an older unused code for the same pupil stops working
  update public.parent_codes set expires_at = now() where student_id = p_student and used_at is null and expires_at > now();
  insert into public.parent_codes (student_id, code_sha256, made_by)
    values (p_student, encode(extensions.digest(convert_to(code, 'UTF8'), 'sha256'), 'hex'), (select auth.uid()));
  return substr(code, 1, 5) || '-' || substr(code, 6, 5);
end $$;

-- links of one pupil (class teacher / admin), or of the whole school (admin, p_student null): parent's name only
create or replace function public.parent_links_list(p_student uuid default null)
returns table (parent_id uuid, parent_name text, student_id uuid, student_name text, class_name text, created_at timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  if p_student is null and not public.abs_admin() then raise exception 'admins only'; end if;
  if p_student is not null and not public.parent_can_code(p_student) then raise exception 'only the class teacher or an admin'; end if;
  return query select l.parent_id, p.full_name, l.student_id, s.full_name, c.name, l.created_at
    from public.parent_links l join public.profiles p on p.id = l.parent_id join public.students s on s.id = l.student_id
    left join public.classes c on c.id = s.current_class_id
   where p_student is null or l.student_id = p_student
   order by c.name, s.full_name;
end $$;

create or replace function public.parent_unlink(p_parent uuid, p_student uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.abs_admin() then raise exception 'admins only'; end if;
  delete from public.parent_links where parent_id = p_parent and student_id = p_student;
  -- a parent with no child left goes back to "pending" (sees nothing)
  update public.profiles set role = 'pending' where id = p_parent and role = 'parent'
     and not exists (select 1 from public.parent_links where parent_id = p_parent);
end $$;

-- ===== 5. Parent: join with a code, read own children =====
create or replace function public.parent_join(p_code text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); pr public.profiles; c public.parent_codes;
  h text := encode(extensions.digest(convert_to(upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')), 'UTF8'), 'sha256'), 'hex');
begin
  if uid is null then raise exception 'sign in first'; end if;
  if not public.parent_on() then raise exception 'parents are not switched on'; end if;
  select * into pr from public.profiles where id = uid for update;
  -- school accounts (pupils, teachers, admins) and DTM guests cannot become parents with a code
  if not found or pr.role not in ('pending', 'parent') then raise exception 'this account cannot be a parent account'; end if;
  if exists (select 1 from public.students where profile_id = uid) or exists (select 1 from public.teachers where profile_id = uid) then
    raise exception 'this account cannot be a parent account'; end if;
  delete from public.parent_code_tries where at < now() - interval '1 hour';
  if (select count(*) from public.parent_code_tries where who = uid) >= 10 then raise exception 'too many tries, wait an hour'; end if;
  select * into c from public.parent_codes where code_sha256 = h for update;
  if not found or c.used_at is not null or c.expires_at < now() then
    insert into public.parent_code_tries (who) values (uid);
    return null;                                     -- null = code not valid (no error: an error would undo the counted try)
  end if;
  update public.parent_codes set used_at = now(), used_by = uid where id = c.id;
  insert into public.parent_links (parent_id, student_id, made_by) values (uid, c.student_id, c.made_by) on conflict do nothing;
  update public.profiles set role = 'parent' where id = uid and role = 'pending';
  perform public.reg_notify_admins('reg_parent', coalesce(pr.full_name, ''), 'Ata-ana akkauntı baylandı · Ota-ona akkaunti bog‘landi', 'parent.html#links');
  return c.student_id;
end $$;

create or replace function public.parent_children()
returns table (student_id uuid, full_name text, class_name text)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name from public.students s left join public.classes c on c.id = s.current_class_id
   where s.id in (select public.parent_my_children()) order by s.full_name
$$;

-- grades + NB of one child, last p_days days (≤ 60)
create or replace function public.parent_grades(p_student uuid, p_days int default 30)
returns table (date date, subject text, grade text, max_score smallint, absent boolean, excused boolean, type_name text)
language plpgsql stable security definer set search_path = '' as $$
begin
  if p_student is null or p_student not in (select public.parent_my_children()) then raise exception 'not your child'; end if;
  return query select l.date, j.subject, m.grade, l.max_score, m.absent, m.excused, l.type_name
    from public.pj_students ps
    join public.pj_marks m on m.piima_student_id = ps.piima_id
    join public.pj_lessons l on l.id = m.lesson_id
    join public.pj_journals j on j.id = l.journal_id
   where ps.student_id = p_student and l.date >= current_date - least(greatest(coalesce(p_days, 30), 1), 60)
     and (m.grade is not null or m.absent)
   order by l.date desc, j.subject;
end $$;

-- homework of the child's class journals, last 14 days (the same rows the pupil's homework card reads)
create or replace function public.parent_homework(p_student uuid)
returns table (date date, subject text, homework text)
language plpgsql stable security definer set search_path = '' as $$
begin
  if p_student is null or p_student not in (select public.parent_my_children()) then raise exception 'not your child'; end if;
  return query select l.date, j.subject, l.homework
    from public.pj_students ps
    join public.pj_journals j on j.class_id = ps.class_id and (coalesce(j.group_no, 0) = 0 or ps.group_no is null or j.group_no = ps.group_no)
    join public.pj_lessons l on l.journal_id = j.id
   where ps.student_id = p_student and l.date >= current_date - 14 and nullif(trim(coalesce(l.homework, '')), '') is not null
   order by l.date desc, j.subject;
end $$;

-- admin switch
create or replace function public.parent_set_on(p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.abs_admin() then raise exception 'admins only'; end if;
  update public.parent_settings set "on" = coalesce(p_on, false);
end $$;

-- ===== 6. Rights =====
do $$ declare f text; begin
  foreach f in array array['parent_code_make(uuid)', 'parent_links_list(uuid)', 'parent_unlink(uuid,uuid)', 'parent_join(text)',
                           'parent_children()', 'parent_grades(uuid,int)', 'parent_homework(uuid)', 'parent_set_on(boolean)', 'parent_on()'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
  foreach f in array array['parent_can_code(uuid)', 'parent_my_children()'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f); end loop;
end $$;
