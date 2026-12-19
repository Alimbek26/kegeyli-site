-- 142: AI check, live view of each computer while it solves (19 Dec 2026, needs 129 + 141).
-- The bridge (2.2) sends qb_ai_live while it is solving: per job the question, tokens so far / limit, speed, the last lines it wrote;
-- and the computer's memory (RAM, swap, the model in graphics memory). Every second while an admin has the AI tab open
-- (qb_ai_live_get marks the computers as watched for 15 s), every 5 s otherwise; nothing at all while it is idle.
-- Live data is kept apart from last_seen, so it never writes qb_ai_seen rows (statistics) and never wakes a trigger.
-- The text the model writes is about bank questions: only admins read it (qb_ai_live_get). Safe to run twice.

alter table public.qb_ai_workers add column if not exists live jsonb;
alter table public.qb_ai_workers add column if not exists live_at timestamptz;
alter table public.qb_ai_workers add column if not exists watch_until timestamptz;

-- bridge → portal: answers whether somebody is watching (send every second) and whether it was paused (stop at once)
create or replace function public.qb_ai_live(p_token text, p_live jsonb)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean; wu timestamptz;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers
     set live = case when p_live is null or jsonb_typeof(p_live) <> 'object' then null
                     when length(p_live::text) <= 12000 then p_live else jsonb_build_object('too_big', true) end,
         live_at = now()
   where name = w
   returning paused, watch_until into pz, wu;
  return jsonb_build_object('paused', pz, 'watched', coalesce(wu > now(), false));
end $$;

-- page (admins) → every second while the AI tab is open; also marks the computers as watched
create or replace function public.qb_ai_live_get()
returns jsonb language plpgsql security definer set search_path = public as $$
declare r jsonb; ids bigint[];
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  update public.qb_ai_workers set watch_until = now() + interval '15 seconds'
   where active and coalesce(watch_until, '-infinity') < now() + interval '10 seconds';
  select array_agg(distinct (j->>'q')::bigint) into ids
    from public.qb_ai_workers w, jsonb_array_elements(case when jsonb_typeof(w.live->'jobs') = 'array' then w.live->'jobs' else '[]'::jsonb end) j
   where w.active and w.live_at > now() - interval '1 minute' and (j->>'q') ~ '^\d{1,18}$';
  select jsonb_build_object('now', now(),
    'workers', coalesce(jsonb_agg(jsonb_build_object('name', w.name, 'paused', w.paused, 'live', w.live, 'at', w.live_at) order by w.name), '[]'::jsonb),
    'subjects', coalesce((select jsonb_object_agg(q.id::text, t.subject) from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = any(ids)), '{}'::jsonb))
    into r
    from public.qb_ai_workers w where w.active;
  return r;
end $$;

revoke all on function public.qb_ai_live(text, jsonb) from public;
grant execute on function public.qb_ai_live(text, jsonb) to anon, authenticated;
revoke all on function public.qb_ai_live_get() from public, anon;
grant execute on function public.qb_ai_live_get() to authenticated;
