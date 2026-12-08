-- 53: lesson observations (observe.html). Safe to run twice. Needs 01 (is_admin), 14/15 (teachers), 20 (notifications,
-- touch_updated_at).
-- Who does what (owner's decision, Dec 2026):
--   observers = the admin + the people the admin names (table obs_staff: teacher or admin accounts, e.g. the deputy
--     directors and methodists). Observers record observations and read every observation;
--   the observed teacher (teachers.profile_id) sees their own observations at once, gets a portal/Telegram notice and
--     can write one reply (obs_reply). Teachers never see other teachers' observations;
--   nothing about observations reaches the public website.
-- Scores: jsonb object {"A1": 3, "B2": 0, ...}; 1–4 = level, 0 = not observed. The 13 indicator ids are fixed here and
-- in observe.js (RUBRIC). Time on task: up to 3 snapshots, % of students on task.

-- ===== 1. TABLES =====
create table if not exists public.obs_staff (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  added_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);

create table if not exists public.lesson_observations (
  id bigint generated always as identity primary key,
  teacher_slug text not null references public.teachers(slug) on delete cascade on update cascade,
  observer_id uuid references public.profiles(id) on delete set null default auth.uid(),
  observed_on date not null default ((now() at time zone 'Asia/Tashkent')::date),
  class_name text check (char_length(class_name) <= 20),
  subject text check (char_length(subject) <= 80),
  visit_type text not null default 'formal' check (visit_type in ('formal', 'walk', 'peer')),
  scores jsonb not null default '{}'::jsonb check (jsonb_typeof(scores) = 'object'),
  on_task int[] not null default '{}' check (cardinality(on_task) <= 3),
  strengths text check (char_length(strengths) <= 2000),
  grow text check (char_length(grow) <= 2000),
  next_step text check (char_length(next_step) <= 1000),
  follow_up date,
  discussed boolean not null default false,
  teacher_reply text check (char_length(teacher_reply) <= 2000),
  replied_at timestamptz,
  seen_at timestamptz,                                   -- when the teacher first opened it
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists lesson_observations_teacher on public.lesson_observations (teacher_slug, observed_on desc);
create index if not exists lesson_observations_day on public.lesson_observations (observed_on desc);

-- ===== 2. HELPERS =====
create or replace function public.obs_is_observer()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or exists (select 1 from public.obs_staff s join public.profiles p on p.id = s.profile_id
    where s.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin'));
$$;
revoke all on function public.obs_is_observer() from public, anon;
grant execute on function public.obs_is_observer() to authenticated;

-- the teacher row(s) linked to the signed-in account
create or replace function public.obs_my_slugs()
returns setof text language sql stable security definer set search_path = '' as $$
  select slug from public.teachers where profile_id = (select auth.uid());
$$;
revoke all on function public.obs_my_slugs() from public, anon;
grant execute on function public.obs_my_slugs() to authenticated;

-- scores must use the 13 ids with values 0–4; snapshots 0–100; the writer cannot be changed; reply fields only via obs_reply
create or replace function public.obs_guard()
returns trigger language plpgsql set search_path = '' as $$
declare k text; v jsonb; x int;
begin
  for k, v in select * from jsonb_each(new.scores) loop
    if k not in ('A1','A2','A3','B1','B2','B3','C1','C2','C3','C4','D1','D2','D3') then
      raise exception 'unknown indicator %', k; end if;
    if jsonb_typeof(v) <> 'number' or (v::text)::numeric not in (0, 1, 2, 3, 4) then
      raise exception 'score for % must be 0 to 4', k; end if;
  end loop;
  foreach x in array new.on_task loop
    if x is not null and (x < 0 or x > 100) then raise exception 'time on task must be 0 to 100'; end if;
  end loop;
  if tg_op = 'UPDATE' then
    new.observer_id := old.observer_id;
    new.created_at := old.created_at;
    if coalesce(current_setting('kqm.obs_fn', true), '') <> 'on' then
      new.teacher_reply := old.teacher_reply; new.replied_at := old.replied_at; new.seen_at := old.seen_at;
    end if;
  end if;
  new.updated_at := now();
  return new;
end $$;
drop trigger if exists lesson_observations_guard on public.lesson_observations;
create trigger lesson_observations_guard before insert or update on public.lesson_observations
  for each row execute function public.obs_guard();

-- notice to the observed teacher (no scores or text in the notice: Telegram)
create or replace function public.obs_after_insert()
returns trigger language plpgsql security definer set search_path = '' as $$
declare who uuid;
begin
  select profile_id into who from public.teachers where slug = new.teacher_slug;
  if who is not null and who is distinct from (select auth.uid()) then
    insert into public.notifications (user_id, kind, title, body, link)
    values (who, 'obs_new', concat_ws(' · ', to_char(new.observed_on, 'DD.MM.YYYY'), nullif(new.class_name, ''), nullif(new.subject, '')),
            null, 'observe.html#my');
  end if;
  return new;
end $$;
drop trigger if exists lesson_observations_notify on public.lesson_observations;
create trigger lesson_observations_notify after insert on public.lesson_observations
  for each row execute function public.obs_after_insert();

-- ===== 3. RULES =====
alter table public.obs_staff enable row level security;
alter table public.lesson_observations enable row level security;

drop policy if exists "obs staff: read" on public.obs_staff;
create policy "obs staff: read" on public.obs_staff for select to authenticated using (public.is_staff());
drop policy if exists "obs staff: admin adds" on public.obs_staff;
create policy "obs staff: admin adds" on public.obs_staff for insert to authenticated
  with check (public.is_admin() and exists (select 1 from public.profiles p where p.id = profile_id and p.role in ('teacher', 'admin')));
drop policy if exists "obs staff: admin removes" on public.obs_staff;
create policy "obs staff: admin removes" on public.obs_staff for delete to authenticated using (public.is_admin());

drop policy if exists "obs: observers and the teacher read" on public.lesson_observations;
create policy "obs: observers and the teacher read" on public.lesson_observations for select to authenticated
  using (public.obs_is_observer() or teacher_slug in (select public.obs_my_slugs()));
drop policy if exists "obs: observers add" on public.lesson_observations;
create policy "obs: observers add" on public.lesson_observations for insert to authenticated
  with check (public.obs_is_observer() and observer_id = (select auth.uid()));
drop policy if exists "obs: writer or admin edits" on public.lesson_observations;
create policy "obs: writer or admin edits" on public.lesson_observations for update to authenticated
  using (public.obs_is_observer() and (observer_id = (select auth.uid()) or public.is_admin()))
  with check (public.obs_is_observer());
drop policy if exists "obs: writer or admin deletes" on public.lesson_observations;
create policy "obs: writer or admin deletes" on public.lesson_observations for delete to authenticated
  using (public.obs_is_observer() and (observer_id = (select auth.uid()) or public.is_admin()));

revoke all on public.obs_staff, public.lesson_observations from anon;
grant select, insert, delete on public.obs_staff to authenticated;
grant select, insert, update, delete on public.lesson_observations to authenticated;

-- ===== 4. THE TEACHER: mark as seen, reply once (can be changed) =====
create or replace function public.obs_seen(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform set_config('kqm.obs_fn', 'on', true);
  update public.lesson_observations set seen_at = now()
   where id = p_id and seen_at is null and teacher_slug in (select public.obs_my_slugs());
  perform set_config('kqm.obs_fn', '', true);
end $$;
revoke all on function public.obs_seen(bigint) from public, anon;
grant execute on function public.obs_seen(bigint) to authenticated;

create or replace function public.obs_reply(p_id bigint, p_text text)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.lesson_observations;
begin
  select * into r from public.lesson_observations where id = p_id and teacher_slug in (select public.obs_my_slugs());
  if not found then raise exception 'only the observed teacher can reply'; end if;
  if char_length(trim(coalesce(p_text, ''))) not between 2 and 2000 then raise exception 'reply needs 2 to 2000 letters'; end if;
  perform set_config('kqm.obs_fn', 'on', true);
  update public.lesson_observations set teacher_reply = trim(p_text), replied_at = now(), seen_at = coalesce(seen_at, now()) where id = p_id;
  perform set_config('kqm.obs_fn', '', true);
  if r.observer_id is not null and r.observer_id is distinct from (select auth.uid()) then
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.observer_id, 'obs_reply', concat_ws(' · ', to_char(r.observed_on, 'DD.MM.YYYY'), nullif(r.class_name, '')), null, 'observe.html#o' || p_id);
  end if;
end $$;
revoke all on function public.obs_reply(bigint, text) from public, anon;
grant execute on function public.obs_reply(bigint, text) to authenticated;
