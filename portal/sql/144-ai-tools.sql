-- 144: AI check, run everything from the portal (19 Dec 2026, needs 129, 141, 142).
--  * Two more FIXED commands for a computer (bridge 2.4):
--      update <sha256>  the bridge downloads qb_bridge.py from the ONE fixed GitHub address in its own code and installs it only
--                       when its sha256 is exactly the one the admin approved in the page (so a changed file is never run);
--      unload <model>   Ollama frees the memory of that model (like `ollama stop`).
--    Still no command that runs anything else.
--  * Setting num_ctx (the model's working memory, tokens) next to workers / hours / batch / lease.
--  * Remove the results of one computer + model (the iPhone case): a copy is kept first (qb_ai_removed_checks), results a
--    teacher already reviewed are kept, the questions can be queued for another model at once, and a removal can be undone.
-- Replaces qb_ai_command and qb_ai_clean_settings of 129. Re-run 144 after 129. Safe to run twice.

-- ---------- commands ----------
alter table public.qb_ai_commands drop constraint if exists qb_ai_commands_cmd_check;
alter table public.qb_ai_commands add constraint qb_ai_commands_cmd_check check (cmd in ('pull', 'remove', 'restart', 'update', 'unload'));

create or replace function public.qb_ai_command(p_worker text, p_cmd text, p_arg text default null)
returns bigint language plpgsql security definer set search_path = public as $$
declare i bigint;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_cmd not in ('pull', 'remove', 'restart', 'update', 'unload') then raise exception 'unknown command'; end if;
  if p_cmd in ('pull', 'remove', 'unload') and coalesce(p_arg, '') !~ '^[A-Za-z0-9._:/-]{1,80}$' then raise exception 'bad model name'; end if;
  if p_cmd = 'update' and coalesce(p_arg, '') !~ '^[0-9a-f]{64}$' then raise exception 'bad fingerprint'; end if;
  if not exists (select 1 from public.qb_ai_workers where name = p_worker and active) then raise exception 'not found'; end if;
  insert into public.qb_ai_commands (worker, cmd, arg, created_by) values (p_worker, p_cmd, case when p_cmd = 'restart' then null else p_arg end, (select auth.uid()))
  returning id into i;
  return i;
end $$;

-- ---------- settings: + num_ctx ----------
create or replace function public.qb_ai_clean_settings(s jsonb)
returns jsonb language sql immutable as $$
  select jsonb_strip_nulls(jsonb_build_object(
    'workers', case when (s->>'workers') ~ '^[1-8]$' then (s->>'workers')::int end,
    'claim_batch', case when (s->>'claim_batch') ~ '^[0-9]{1,4}$' and (s->>'claim_batch')::int between 1 and 2000 then (s->>'claim_batch')::int end,
    'lease_hours', case when (s->>'lease_hours') ~ '^[0-9]{1,2}$' and (s->>'lease_hours')::int between 1 and 72 then (s->>'lease_hours')::int end,
    'hours', case when (s->>'hours') ~ '^([01][0-9]|2[0-3])-([01][0-9]|2[0-3])$' then s->>'hours' end,
    'num_ctx', case when (s->>'num_ctx') ~ '^[0-9]{4,6}$' and (s->>'num_ctx')::int between 4096 and 65536 then (s->>'num_ctx')::int end))
$$;

-- ---------- removing results ----------
create table if not exists public.qb_ai_removals (
  id bigint generated always as identity primary key,
  worker text not null,
  model text not null,
  removed int not null default 0,
  kept_reviewed int not null default 0,
  requeue_model text,
  requeued int not null default 0,
  removed_by uuid default auth.uid(),
  removed_at timestamptz not null default now(),
  restored_at timestamptz,
  restored int
);
create table if not exists public.qb_ai_removed_checks (
  removal_id bigint not null references public.qb_ai_removals(id) on delete cascade,
  row jsonb not null                     -- the whole qb_ai_checks row as it was
);
create index if not exists qb_ai_removed_checks_rid on public.qb_ai_removed_checks (removal_id);
alter table public.qb_ai_removals enable row level security;
alter table public.qb_ai_removed_checks enable row level security;
revoke all on public.qb_ai_removals, public.qb_ai_removed_checks from public, anon, authenticated;

-- what can be removed: one row per computer + model that has results
create or replace function public.qb_ai_result_sources()
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(x order by x->>'worker', x->>'model') from (
    select jsonb_build_object('worker', c.worker, 'model', c.model, 'n', count(*),
      'agree', count(*) filter (where c.agrees), 'differ', count(*) filter (where c.agrees = false), 'none', count(*) filter (where c.agrees is null),
      'reviewed', count(*) filter (where c.review is not null), 'last', max(c.checked_at),
      'active', coalesce((select w.active from public.qb_ai_workers w where w.name = c.worker), false)) x
    from public.qb_ai_checks c where c.worker is not null group by c.worker, c.model) s), '[]'::jsonb);
end $$;

-- remove (copy first); results a teacher reviewed stay; optionally queue the questions for another model
create or replace function public.qb_ai_results_remove(p_worker text, p_model text, p_requeue_model text default null, p_max_tokens int default 12000)
returns jsonb language plpgsql security definer set search_path = public as $$
declare rid bigint; n int; kept int; q int := 0; ids bigint[];
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if coalesce(p_requeue_model, '') <> '' and (p_requeue_model !~ '^[A-Za-z0-9._:/-]{1,80}$' or p_requeue_model like 'web:%') then raise exception 'bad model name'; end if;
  if not exists (select 1 from public.qb_ai_checks where worker = p_worker and model = p_model) then raise exception 'not found'; end if;
  select count(*) into kept from public.qb_ai_checks where worker = p_worker and model = p_model and review is not null;
  insert into public.qb_ai_removals (worker, model, kept_reviewed, requeue_model) values (p_worker, p_model, kept, nullif(p_requeue_model, '')) returning id into rid;
  insert into public.qb_ai_removed_checks (removal_id, row)
    select rid, to_jsonb(c) from public.qb_ai_checks c where c.worker = p_worker and c.model = p_model and c.review is null;
  with d as (delete from public.qb_ai_checks c where c.worker = p_worker and c.model = p_model and c.review is null returning c.question_id)
  select count(*), array_agg(question_id) into n, ids from d;
  -- their finished jobs go too, so the same question can be queued again later
  delete from public.qb_ai_jobs j where j.model = p_model and j.worker = p_worker and j.status in ('done', 'failed') and j.question_id = any(ids);
  if coalesce(p_requeue_model, '') <> '' and n > 0 then
    with ins as (
      insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
      select x.id, p_requeue_model, least(greatest(coalesce(p_max_tokens, 12000), 1000), 32000), 'requeue ' || rid
        from public.qb_questions x
       where x.id = any(ids) and x.answer is not null and x.status <> 'out' and x.image is null and x.passage_id is null
         and not exists (select 1 from public.qb_ai_checks c where c.question_id = x.id and c.model = p_requeue_model)
      on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, taken_at = null, tries = 0, batch = excluded.batch
        where qb_ai_jobs.status in ('done', 'failed')
      returning 1)
    select count(*) into q from ins;
  end if;
  update public.qb_ai_removals set removed = n, requeued = q where id = rid;
  return jsonb_build_object('id', rid, 'removed', n, 'kept', kept, 'requeued', q);
end $$;

create or replace function public.qb_ai_removals_list()
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', r.id, 'worker', r.worker, 'model', r.model, 'removed', r.removed, 'kept', r.kept_reviewed,
      'requeue_model', r.requeue_model, 'requeued', r.requeued, 'at', r.removed_at, 'restored_at', r.restored_at, 'restored', r.restored) order by r.id desc)
    from public.qb_ai_removals r), '[]'::jsonb);
end $$;

-- undo: the copied results come back (a question checked again since then keeps its newer result); re-check jobs not started yet are cancelled
create or replace function public.qb_ai_results_restore(p_id bigint)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if not exists (select 1 from public.qb_ai_removals where id = p_id and restored_at is null) then raise exception 'not found'; end if;
  with ins as (
    insert into public.qb_ai_checks select (jsonb_populate_record(null::public.qb_ai_checks, b.row)).*
      from public.qb_ai_removed_checks b where b.removal_id = p_id
    on conflict (question_id, model) do nothing returning 1)
  select count(*) into n from ins;
  delete from public.qb_ai_jobs where batch = 'requeue ' || p_id and status = 'waiting';   -- its re-check is no longer needed
  update public.qb_ai_removals set restored_at = now(), restored = n where id = p_id;
  return n;
end $$;

-- the iPhone results removed by hand earlier this evening become removal no. 1, so they can be undone from the page too
do $$
declare rid bigint;
begin
  if to_regclass('public.qb_ai_checks_web_backup') is not null and not exists (select 1 from public.qb_ai_removals where worker = 'iphone16pro') then
    insert into public.qb_ai_removals (worker, model, removed, requeue_model, requeued, removed_at)
    select 'iphone16pro', 'web:qwen2.5-1.5b', (select count(*) from public.qb_ai_checks_web_backup), 'qwen3.5:9b',
           (select count(*) from public.qb_ai_jobs where batch = 'iphone-recheck'), min(saved_at)
      from public.qb_ai_checks_web_backup returning id into rid;
    insert into public.qb_ai_removed_checks (removal_id, row)
      select rid, to_jsonb(b) - 'saved_at' from public.qb_ai_checks_web_backup b;
  end if;
end $$;

revoke all on function public.qb_ai_result_sources(), public.qb_ai_results_remove(text, text, text, int), public.qb_ai_removals_list(),
  public.qb_ai_results_restore(bigint), public.qb_ai_command(text, text, text) from public, anon;
grant execute on function public.qb_ai_result_sources(), public.qb_ai_results_remove(text, text, text, int), public.qb_ai_removals_list(),
  public.qb_ai_results_restore(bigint), public.qb_ai_command(text, text, text) to authenticated;
revoke all on function public.qb_ai_clean_settings(jsonb) from public, anon, authenticated;
