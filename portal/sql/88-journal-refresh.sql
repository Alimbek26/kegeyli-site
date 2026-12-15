-- 88: "Refresh now" button on the Journal page (journal.js askSync / followSync).
-- Staff leave a request (pj_request_sync); the PIIMA bot server (private repo, bot.py portal_sync_tick)
-- asks pj_sync_claim every ~20 s, runs portal_sync.py --request <id> [--class <name>], which reports
-- pj_sync_progress after each class and pj_sync_done at the end. The page polls pj_sync_status.
-- Safe to run twice. Re-run after 86 (86 brings back the 2-argument pj_ingest_start).

alter table public.pj_sync add column if not exists scope text;   -- null = whole school, else a class name

create table if not exists public.pj_sync_requests (
  id bigserial primary key,
  requested_by uuid default auth.uid(),
  class_name text,                       -- null = whole school (admins only)
  created_at timestamptz not null default now(),
  claimed_at timestamptz,
  done_at timestamptz,
  ok boolean,
  note text
);
alter table public.pj_sync_requests add column if not exists done_n int, add column if not exists total_n int, add column if not exists current text;
alter table public.pj_sync_requests enable row level security;   -- no grants: only the functions below touch it
revoke all on public.pj_sync_requests from anon, authenticated;

-- ask for a refresh (staff only; teachers: a class they can see; admins: also the whole school)
create or replace function public.pj_request_sync(p_class text default null) returns jsonb
language plpgsql security definer set search_path to '' as $$
declare r public.pj_sync_requests; cid bigint;
begin
  if not public.is_staff() then raise exception 'staff_only'; end if;
  if p_class is null then
    if not public.is_admin() then raise exception 'admin_only'; end if;
  else
    select id into cid from public.classes c where c.name = p_class
      and exists (select 1 from public.pj_journals j where j.class_id = c.id
                   and (public.pj_can_class(c.id) or j.teacher_slug in (select public.pj_my_slugs())))
     order by id desc limit 1;
    if cid is null then raise exception 'not_your_class'; end if;
  end if;
  -- give up on requests the server never finished (server off / restarted)
  update public.pj_sync_requests set done_at = now(), ok = false, note = 'timeout'
   where done_at is null and created_at < now() - interval '30 minutes';
  -- already waiting or running for the same scope (or a whole-school copy) → join it
  select * into r from public.pj_sync_requests
   where done_at is null and (class_name is null or class_name is not distinct from p_class)
   order by id desc limit 1;
  if found then return jsonb_build_object('id', r.id, 'state', case when r.claimed_at is null then 'waiting' else 'running' end, 'joined', true); end if;
  -- just refreshed: no need to copy again
  select * into r from public.pj_sync_requests
   where done_at > now() - interval '3 minutes' and ok and (class_name is null or class_name is not distinct from p_class)
   order by id desc limit 1;
  if found then return jsonb_build_object('id', r.id, 'state', 'done', 'recent', true); end if;
  insert into public.pj_sync_requests (class_name) values (p_class) returning * into r;
  return jsonb_build_object('id', r.id, 'state', 'waiting');
end $$;

-- the page follows its request (staff only; no names, no data; the error note only for admins)
create or replace function public.pj_sync_status(p_id bigint) returns jsonb
language sql stable security definer set search_path to '' as $$
  select case when not public.is_staff() then null else
    (select jsonb_build_object('id', r.id, 'class', r.class_name,
       'state', case when r.done_at is not null then (case when r.ok then 'done' else 'failed' end)
                     when r.claimed_at is not null then 'running' else 'waiting' end,
       'created_at', r.created_at, 'claimed_at', r.claimed_at, 'done_at', r.done_at,
       'done_n', r.done_n, 'total_n', r.total_n, 'current', r.current,
       'ahead', (select count(*) from public.pj_sync_requests q where q.done_at is null and q.id < r.id and q.claimed_at is null),
       'note', case when public.is_admin() then r.note end,
       'last_copy', (select max(finished_at) from public.pj_sync where ok))
     from public.pj_sync_requests r where r.id = p_id) end
$$;

-- server: take the oldest waiting request (a whole-school request also covers the class requests behind it)
create or replace function public.pj_sync_claim(p_secret text) returns jsonb
language plpgsql security definer set search_path to '' as $$
declare r public.pj_sync_requests;
begin
  perform public.pj_check(p_secret);
  select * into r from public.pj_sync_requests where claimed_at is null and done_at is null order by id limit 1 for update skip locked;
  if not found then return null; end if;
  if r.class_name is null then
    update public.pj_sync_requests set claimed_at = now() where claimed_at is null and done_at is null;
  else
    update public.pj_sync_requests set claimed_at = now() where claimed_at is null and done_at is null and class_name = r.class_name;
  end if;
  return jsonb_build_object('id', r.id, 'class', r.class_name);
end $$;

-- server: progress after each class
create or replace function public.pj_sync_progress(p_secret text, p_id bigint, p_done int, p_total int, p_current text default null) returns void
language plpgsql security definer set search_path to '' as $$
declare cls text;
begin
  perform public.pj_check(p_secret);
  select class_name into cls from public.pj_sync_requests where id = p_id;
  update public.pj_sync_requests set done_n = p_done, total_n = p_total, current = left(p_current, 40)
   where done_at is null and claimed_at is not null and (id = p_id or cls is null or class_name = cls);
end $$;

-- server: finished (marks every request it covered)
create or replace function public.pj_sync_done(p_secret text, p_id bigint, p_ok boolean, p_note text default null) returns void
language plpgsql security definer set search_path to '' as $$
declare cls text;
begin
  perform public.pj_check(p_secret);
  select class_name into cls from public.pj_sync_requests where id = p_id;
  update public.pj_sync_requests set done_at = now(), ok = p_ok, note = left(p_note, 1000)
   where done_at is null and claimed_at is not null and (id = p_id or cls is null or class_name = cls);
  delete from public.pj_sync_requests where created_at < now() - interval '30 days';
end $$;

-- pj_ingest_start gets the scope (drop the 2-argument version from 86 so calls stay unambiguous)
drop function if exists public.pj_ingest_start(text, jsonb);
create or replace function public.pj_ingest_start(p_secret text, p_sample jsonb default null, p_scope text default null) returns bigint
language plpgsql security definer set search_path to '' as $$
declare sid bigint;
begin
  perform public.pj_check(p_secret);
  insert into public.pj_sync (sample, scope) values (p_sample, p_scope) returning id into sid;
  delete from public.pj_sync where started_at < now() - interval '60 days';
  return sid;
end $$;

revoke all on function public.pj_request_sync(text) from public, anon;
grant execute on function public.pj_request_sync(text) to authenticated;
revoke all on function public.pj_sync_status(bigint) from public, anon;
grant execute on function public.pj_sync_status(bigint) to authenticated;
revoke all on function public.pj_sync_claim(text) from public;
revoke all on function public.pj_sync_progress(text, bigint, int, int, text) from public;
revoke all on function public.pj_sync_done(text, bigint, boolean, text) from public;
revoke all on function public.pj_ingest_start(text, jsonb, text) from public;
grant execute on function public.pj_sync_claim(text) to anon, authenticated;
grant execute on function public.pj_sync_progress(text, bigint, int, int, text) to anon, authenticated;
grant execute on function public.pj_sync_done(text, bigint, boolean, text) to anon, authenticated;
grant execute on function public.pj_ingest_start(text, jsonb, text) to anon, authenticated;
