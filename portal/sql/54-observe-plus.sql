-- 54: lesson observations, part 2 (observe.html). Safe to run twice. Needs 53.
-- Adds:
--   * evidence: a short note per indicator (notes jsonb {"A1": "..."}) and up to 6 photos (R2 file ids, files purpose
--     'observe', opened only by observers, admins and the observed teacher: see portal/functions/files);
--   * lesson number from the timetable (lesson_no 1–8);
--   * next-step tracking: next_status open | done | partly | not_yet, checked at a later visit (obs_check_step);
--   * offline saving: client_key (the page makes it; a second send of the same observation is ignored);
--   * calibration: pair_of = the other observer's record of the same lesson;
--   * teacher self-rating on the same 13 indicators (obs_self, written only through obs_self_save);
--   * observation plan (obs_plan) for observers only, and a daily reminder (pg_cron obs-remind, 07:30 Tashkent):
--     planned visits today, follow-up visits due today. Notices carry no scores.

-- ===== 1. NEW COLUMNS =====
alter table public.lesson_observations add column if not exists notes jsonb not null default '{}'::jsonb;
alter table public.lesson_observations add column if not exists photos text[] not null default '{}';
alter table public.lesson_observations add column if not exists lesson_no int;
alter table public.lesson_observations add column if not exists next_status text not null default 'open';
alter table public.lesson_observations add column if not exists next_checked_on date;
alter table public.lesson_observations add column if not exists next_checked_in bigint references public.lesson_observations(id) on delete set null;
alter table public.lesson_observations add column if not exists pair_of bigint references public.lesson_observations(id) on delete set null;
alter table public.lesson_observations add column if not exists client_key text;
do $$ begin
  alter table public.lesson_observations add constraint lesson_observations_next_status check (next_status in ('open', 'done', 'partly', 'not_yet'));
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.lesson_observations add constraint lesson_observations_lesson_no check (lesson_no between 1 and 8);
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.lesson_observations add constraint lesson_observations_notes check (jsonb_typeof(notes) = 'object');
exception when duplicate_object then null; end $$;
create unique index if not exists lesson_observations_client_key on public.lesson_observations (client_key) where client_key is not null;
create index if not exists lesson_observations_pair on public.lesson_observations (pair_of) where pair_of is not null;

-- ===== 2. CHECKS (replaces obs_guard from 53) =====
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
  for k, v in select * from jsonb_each(new.notes) loop
    if k not in ('A1','A2','A3','B1','B2','B3','C1','C2','C3','C4','D1','D2','D3') then
      raise exception 'unknown indicator %', k; end if;
    if jsonb_typeof(v) <> 'string' or char_length(v #>> '{}') > 500 then
      raise exception 'note for % must be text up to 500 letters', k; end if;
  end loop;
  foreach x in array new.on_task loop
    if x is not null and (x < 0 or x > 100) then raise exception 'time on task must be 0 to 100'; end if;
  end loop;
  if cardinality(new.photos) > 6 then raise exception 'at most 6 photos'; end if;
  if new.pair_of is not null and new.pair_of = new.id then raise exception 'an observation cannot pair with itself'; end if;
  if tg_op = 'UPDATE' then
    new.observer_id := old.observer_id;
    new.created_at := old.created_at;
    new.client_key := old.client_key;
    if coalesce(current_setting('kqm.obs_fn', true), '') <> 'on' then
      new.teacher_reply := old.teacher_reply; new.replied_at := old.replied_at; new.seen_at := old.seen_at;
    end if;
  end if;
  new.updated_at := now();
  return new;
end $$;

-- ===== 3. NEXT STEP: any observer marks it at a later visit =====
create or replace function public.obs_check_step(p_id bigint, p_status text, p_in bigint default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.obs_is_observer() then raise exception 'only observers can check a next step'; end if;
  if p_status not in ('open', 'done', 'partly', 'not_yet') then raise exception 'unknown status'; end if;
  perform set_config('kqm.obs_fn', 'on', true);
  update public.lesson_observations
     set next_status = p_status,
         next_checked_on = case when p_status = 'open' then null else (now() at time zone 'Asia/Tashkent')::date end,
         next_checked_in = case when p_status = 'open' then null else p_in end
   where id = p_id;
  perform set_config('kqm.obs_fn', '', true);
  if not found then raise exception 'observation not found'; end if;
end $$;
revoke all on function public.obs_check_step(bigint, text, bigint) from public, anon;
grant execute on function public.obs_check_step(bigint, text, bigint) to authenticated;

-- ===== 4. TEACHER SELF-RATING =====
create table if not exists public.obs_self (
  observation_id bigint primary key references public.lesson_observations(id) on delete cascade,
  scores jsonb not null default '{}'::jsonb check (jsonb_typeof(scores) = 'object'),
  reflection text check (char_length(reflection) <= 2000),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.obs_self enable row level security;
drop policy if exists "obs self: observers and the teacher read" on public.obs_self;
create policy "obs self: observers and the teacher read" on public.obs_self for select to authenticated
  using (public.obs_is_observer() or exists (select 1 from public.lesson_observations o
    where o.id = observation_id and o.teacher_slug in (select public.obs_my_slugs())));
revoke all on public.obs_self from anon, authenticated;
grant select on public.obs_self to authenticated;

create or replace function public.obs_self_save(p_id bigint, p_scores jsonb, p_reflection text)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.lesson_observations; k text; v jsonb; fresh boolean;
begin
  select * into r from public.lesson_observations where id = p_id and teacher_slug in (select public.obs_my_slugs());
  if not found then raise exception 'only the observed teacher can rate themselves'; end if;
  if jsonb_typeof(coalesce(p_scores, '{}')) <> 'object' then raise exception 'scores must be an object'; end if;
  for k, v in select * from jsonb_each(coalesce(p_scores, '{}')) loop
    if k not in ('A1','A2','A3','B1','B2','B3','C1','C2','C3','C4','D1','D2','D3') then raise exception 'unknown indicator %', k; end if;
    if jsonb_typeof(v) <> 'number' or (v::text)::numeric not in (0, 1, 2, 3, 4) then raise exception 'score for % must be 0 to 4', k; end if;
  end loop;
  if char_length(coalesce(p_reflection, '')) > 2000 then raise exception 'reflection up to 2000 letters'; end if;
  fresh := not exists (select 1 from public.obs_self where observation_id = p_id);
  insert into public.obs_self (observation_id, scores, reflection) values (p_id, coalesce(p_scores, '{}'), nullif(trim(coalesce(p_reflection, '')), ''))
  on conflict (observation_id) do update set scores = excluded.scores, reflection = excluded.reflection, updated_at = now();
  if fresh and r.observer_id is not null and r.observer_id is distinct from (select auth.uid()) then
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.observer_id, 'obs_self', concat_ws(' · ', to_char(r.observed_on, 'DD.MM.YYYY'), nullif(r.class_name, '')), null, 'observe.html#o' || p_id);
  end if;
end $$;
revoke all on function public.obs_self_save(bigint, jsonb, text) from public, anon;
grant execute on function public.obs_self_save(bigint, jsonb, text) to authenticated;

-- ===== 5. OBSERVATION PLAN (observers only; teachers do not see it) =====
create table if not exists public.obs_plan (
  id bigint generated always as identity primary key,
  observer_id uuid not null references public.profiles(id) on delete cascade default auth.uid(),
  teacher_slug text not null references public.teachers(slug) on delete cascade on update cascade,
  planned_on date not null,
  lesson_no int check (lesson_no between 1 and 8),
  class_name text check (char_length(class_name) <= 20),
  note text check (char_length(note) <= 300),
  done_obs bigint references public.lesson_observations(id) on delete set null,
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now()
);
create index if not exists obs_plan_day on public.obs_plan (planned_on);
alter table public.obs_plan enable row level security;
drop policy if exists "obs plan: observers read" on public.obs_plan;
create policy "obs plan: observers read" on public.obs_plan for select to authenticated using (public.obs_is_observer());
drop policy if exists "obs plan: own or admin adds" on public.obs_plan;
create policy "obs plan: own or admin adds" on public.obs_plan for insert to authenticated
  with check (public.obs_is_observer() and (observer_id = (select auth.uid()) or public.is_admin()));
drop policy if exists "obs plan: own or admin edits" on public.obs_plan;
create policy "obs plan: own or admin edits" on public.obs_plan for update to authenticated
  using (public.obs_is_observer() and (observer_id = (select auth.uid()) or public.is_admin()))
  with check (public.obs_is_observer() and (observer_id = (select auth.uid()) or public.is_admin()));
drop policy if exists "obs plan: own or admin deletes" on public.obs_plan;
create policy "obs plan: own or admin deletes" on public.obs_plan for delete to authenticated
  using (public.obs_is_observer() and (observer_id = (select auth.uid()) or public.is_admin()));
revoke all on public.obs_plan from anon;
grant select, insert, update, delete on public.obs_plan to authenticated;

-- ===== 6. DAILY REMINDER (07:30 Tashkent) =====
create or replace function public.obs_remind()
returns int language plpgsql security definer set search_path = '' as $$
declare d date := (now() at time zone 'Asia/Tashkent')::date; n int := 0; r record;
begin
  for r in select p.observer_id, count(*) c from public.obs_plan p
            where p.planned_on = d and p.done_obs is null group by p.observer_id loop
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.observer_id, 'obs_plan_today', r.c || ' · ' || to_char(d, 'DD.MM.YYYY'), null, 'observe.html#plan');
    n := n + 1;
  end loop;
  for r in select o.observer_id, count(*) c from public.lesson_observations o
            where o.follow_up = d and o.observer_id is not null group by o.observer_id loop
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.observer_id, 'obs_follow_due', r.c || ' · ' || to_char(d, 'DD.MM.YYYY'), null, 'observe.html#plan');
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.obs_remind() from public, anon, authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'obs-remind';
    perform cron.schedule('obs-remind', '30 2 * * *', 'select public.obs_remind()');   -- 02:30 UTC = 07:30 Tashkent
  end if;
end $$;
