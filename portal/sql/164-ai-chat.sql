-- 164: local AI — chat with the school's own model (20 Dec 2026). Needs 128/129 (qb_ai_workers, qb_ai_worker_name). Safe to run twice. Replaces nothing.
--
-- Admins only (owner's choice). An admin writes on the AI tab of bank.html; the message waits in qb_ai_chat; a computer with
-- bridge 2.8+ takes it with its own password (qb_ai_chat_claim), asks Ollama and writes the answer back piece by piece
-- (qb_ai_chat_put), so the page shows it while it is being written.
--   * The bridge asks often (every ~1.5 s) only while an admin has the chat open (qb_ai_chat_state.watch_until, set by the page),
--     otherwise every ~15 s, and never sends anything else from the database.
--   * Each admin sees only their own messages; the history sent to the model is the last 20 messages of that admin.
--   * Chat also works while the computer is paused for bank work ("pause" stops checks and topics, not a person's question).
--   * No grants on the tables; pages use qb_ai_chat_list / _send / _stop / _clear, the bridge qb_ai_chat_claim / _put.

create table if not exists public.qb_ai_chat (
  id bigint generated always as identity primary key,
  owner uuid not null default auth.uid(),
  role text not null check (role in ('user', 'assistant')),
  content text not null default '' check (length(content) <= 30000),
  model text check (model is null or model ~ '^[A-Za-z0-9._:/-]{1,80}$'),
  think boolean not null default false,
  status text not null default 'done' check (status in ('waiting', 'working', 'done', 'failed', 'stopped')),
  worker text, tokens int, seconds numeric, error text,
  created_at timestamptz not null default now(), done_at timestamptz
);
create index if not exists qb_ai_chat_owner on public.qb_ai_chat (owner, id);
create index if not exists qb_ai_chat_wait on public.qb_ai_chat (status, id) where status = 'waiting';
create table if not exists public.qb_ai_chat_state (id int primary key default 1 check (id = 1), watch_until timestamptz);
insert into public.qb_ai_chat_state (id) values (1) on conflict do nothing;
alter table public.qb_ai_chat enable row level security;
alter table public.qb_ai_chat_state enable row level security;
revoke all on public.qb_ai_chat, public.qb_ai_chat_state from anon, authenticated;

-- ===== page (admins) =====
create or replace function public.qb_ai_chat_list()
returns table (id bigint, role text, content text, model text, think boolean, status text, worker text, tokens int, seconds numeric, error text, created_at timestamptz)
language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  update public.qb_ai_chat_state set watch_until = now() + interval '20 seconds' where qb_ai_chat_state.id = 1;
  -- an answer nobody took for 3 minutes (computer off) is closed, so the page does not wait for ever
  update public.qb_ai_chat c set status = 'failed', error = 'no computer', done_at = now()
   where c.owner = auth.uid() and c.status = 'waiting' and c.created_at < now() - interval '3 minutes';
  update public.qb_ai_chat c set status = 'failed', error = 'computer went quiet', done_at = now()
   where c.owner = auth.uid() and c.status = 'working' and coalesce(c.done_at, c.created_at) < now() - interval '10 minutes';
  return query select c.id, c.role, c.content, c.model, c.think, c.status, c.worker, c.tokens, c.seconds, c.error, c.created_at
    from (select * from public.qb_ai_chat x where x.owner = auth.uid() order by x.id desc limit 60) c order by c.id;
end $$;

create or replace function public.qb_ai_chat_send(p_text text, p_model text, p_think boolean default false)
returns bigint language plpgsql security definer set search_path = '' as $$
declare a bigint;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  p_text := btrim(coalesce(p_text, ''));
  if p_text = '' or length(p_text) > 4000 then raise exception 'bad text'; end if;
  if p_model is null or p_model !~ '^[A-Za-z0-9._:/-]{1,80}$' or p_model like 'web:%' then raise exception 'bad model name'; end if;
  if exists (select 1 from public.qb_ai_chat where owner = auth.uid() and status in ('waiting', 'working')) then raise exception 'still answering'; end if;
  insert into public.qb_ai_chat (role, content) values ('user', p_text);
  insert into public.qb_ai_chat (role, model, think, status) values ('assistant', p_model, coalesce(p_think, false), 'waiting') returning id into a;
  update public.qb_ai_chat_state set watch_until = now() + interval '20 seconds' where id = 1;
  return a;
end $$;

create or replace function public.qb_ai_chat_stop()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  update public.qb_ai_chat set status = 'stopped', done_at = now() where owner = auth.uid() and status in ('waiting', 'working');
  get diagnostics n = row_count; return n;
end $$;

create or replace function public.qb_ai_chat_clear()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  delete from public.qb_ai_chat where owner = auth.uid();
  get diagnostics n = row_count; return n;
end $$;

-- ===== bridge (its own password) =====
-- answer: {watch: bool, job: null | {id, model, think, messages: [{role, content}]}}
create or replace function public.qb_ai_chat_claim(p_token text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare w text; inf jsonb; have text[]; j record; msgs jsonb;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select info into inf from public.qb_ai_workers where name = w;
  if jsonb_typeof(inf->'models') = 'array' then
    select array_agg(x->>'name') into have from jsonb_array_elements(inf->'models') x where x->>'name' is not null;
  end if;
  select c.* into j from public.qb_ai_chat c
   where c.status = 'waiting' and (have is null or c.model = any(have) or c.model || ':latest' = any(have))
   order by c.id limit 1 for update skip locked;
  if j.id is not null then
    update public.qb_ai_chat set status = 'working', worker = w, done_at = now() where id = j.id;
    select coalesce(jsonb_agg(jsonb_build_object('role', m.role, 'content', m.content) order by m.id), '[]') into msgs
      from (select * from public.qb_ai_chat m0 where m0.owner = j.owner and m0.id < j.id and m0.status = 'done' and m0.content <> ''
            order by m0.id desc limit 20) m;
  end if;
  return jsonb_build_object('watch', coalesce((select watch_until > now() from public.qb_ai_chat_state where id = 1), false),
    'job', case when j.id is null then null else jsonb_build_object('id', j.id, 'model', j.model, 'think', j.think, 'messages', msgs) end);
end $$;

-- the answer so far (p_done = false) or the whole answer; returns false when the admin pressed Stop (the bridge then stops)
create or replace function public.qb_ai_chat_put(p_token text, p_id bigint, p_content text, p_done boolean default false,
                                                 p_tokens int default null, p_seconds numeric default null, p_error text default null)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
declare w text; s text;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select status into s from public.qb_ai_chat where id = p_id and worker = w and role = 'assistant';
  if s is distinct from 'working' then return false; end if;
  update public.qb_ai_chat set content = left(coalesce(p_content, ''), 30000), tokens = p_tokens, seconds = p_seconds,
         error = left(p_error, 500), done_at = now(),
         status = case when not coalesce(p_done, false) then 'working' when p_error is not null then 'failed' else 'done' end
   where id = p_id;
  return true;
end $$;

revoke all on function public.qb_ai_chat_list(), public.qb_ai_chat_send(text, text, boolean), public.qb_ai_chat_stop(), public.qb_ai_chat_clear() from public, anon;
grant execute on function public.qb_ai_chat_list(), public.qb_ai_chat_send(text, text, boolean), public.qb_ai_chat_stop(), public.qb_ai_chat_clear() to authenticated;
revoke all on function public.qb_ai_chat_claim(text), public.qb_ai_chat_put(text, bigint, text, boolean, int, numeric, text) from public;
grant execute on function public.qb_ai_chat_claim(text), public.qb_ai_chat_put(text, bigint, text, boolean, int, numeric, text) to anon, authenticated;
