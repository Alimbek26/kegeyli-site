-- 141: AI check, "Pause" and "Empty the queue" really stop a computer (19 Dec 2026).
-- Before: a computer kept the jobs it had already taken (up to claim_batch, e.g. 30) and went on solving them while paused,
-- and emptying the queue removed only jobs nobody had taken. The answers then came back rejected: wasted hours.
-- Now:
--   * pausing a computer gives its taken jobs back to the queue (other computers may take them; no try is counted);
--   * emptying the queue of a model removes taken jobs too (results already saved stay);
--   * qb_ai_hello tells the bridge which jobs are still its own ('held'); bridge 2.1 throws the rest away and stops an answer
--     that is being worked out at once (it also stops at once when paused).
-- Replaces qb_ai_hello, qb_ai_worker_set, qb_ai_cancel of 129. Re-run 141 after 129. Safe to run twice.

create or replace function public.qb_ai_hello(p_token text, p_info jsonb default '{}'::jsonb)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare w public.qb_ai_workers; cmds jsonb; held jsonb;
begin
  select * into w from public.qb_ai_workers where name = public.qb_ai_worker_name(p_token);
  if w.id is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers set last_seen = now(), info = case when length(coalesce(p_info, '{}'::jsonb)::text) <= 4000 then p_info else jsonb_build_object('too_big', true) end where id = w.id;
  with c as (update public.qb_ai_commands set status = 'sent' where worker = w.name and status = 'waiting' returning id, cmd, arg)
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'cmd', cmd, 'arg', arg) order by id), '[]'::jsonb) into cmds from c;
  select coalesce(jsonb_agg(j.id order by j.id), '[]'::jsonb) into held
    from public.qb_ai_jobs j where j.worker = w.name and j.status = 'taken';
  return jsonb_build_object('name', w.name, 'paused', w.paused, 'settings', w.settings, 'commands', cmds, 'held', held);
end $$;

create or replace function public.qb_ai_worker_set(p_name text, p_paused boolean default null, p_settings jsonb default null)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  update public.qb_ai_workers set paused = coalesce(p_paused, paused),
         settings = case when p_settings is null then settings else public.qb_ai_clean_settings(p_settings) end
   where name = p_name;
  if not found then raise exception 'not found'; end if;
  if p_paused then                                   -- paused: its jobs go back to the queue, not counted as a try
    update public.qb_ai_jobs set status = 'waiting', worker = null, lease_until = null, taken_at = null,
           tries = greatest(tries - 1, 0)
     where worker = p_name and status = 'taken';
  end if;
end $$;

-- empty the queue of one model: waiting AND taken jobs (computers drop taken ones at their next hello); results stay
create or replace function public.qb_ai_cancel(p_model text)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  delete from public.qb_ai_jobs where model = p_model and status in ('waiting', 'taken');
  get diagnostics n = row_count;
  return n;
end $$;

revoke all on function public.qb_ai_hello(text, jsonb) from public;
grant execute on function public.qb_ai_hello(text, jsonb) to anon, authenticated;
revoke all on function public.qb_ai_worker_set(text, boolean, jsonb), public.qb_ai_cancel(text) from public, anon;
grant execute on function public.qb_ai_worker_set(text, boolean, jsonb), public.qb_ai_cancel(text) to authenticated;
