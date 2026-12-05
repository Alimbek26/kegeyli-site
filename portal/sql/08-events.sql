-- =====================================================================
-- Kegeyli site · EVENTS: sign-up for meetings, seminars, open days
-- Run after 01–07. Safe to run again.
--
-- Staff (teacher/admin) create events in the portal (Admin → Events).
-- Anyone signs up on kegeyliqm.uz/events/ (no login) and gets a ticket code.
-- Names, classes and phones of people who signed up are visible ONLY to staff.
-- Visitors see: event details, seats left, and (if switched on) the questions
-- people sent, with the class only, never the name. People can vote questions up.
-- =====================================================================

create table if not exists public.events (
  id bigint generated always as identity primary key,
  slug text not null unique check (slug ~ '^[a-z0-9][a-z0-9-]{2,60}$'),
  title jsonb not null,                 -- {"kaa": "...", "en": "...", "uz": "...", "ru": "..."}; kaa required
  summary jsonb not null default '{}',  -- one or two sentences
  body jsonb not null default '{}',     -- longer description (simple text, blank line = new paragraph)
  starts_at timestamptz,                -- null = date not fixed yet
  ends_at timestamptz,
  date_note jsonb not null default '{}',-- e.g. "Before 18 December, date to be announced"
  place text,                           -- room / address
  online boolean not null default false,
  join_url text,                        -- shown only on tickets of people who signed up
  speaker text,
  audience text[] not null default '{students}' check (audience <@ array['students','parents','teachers','guests']),
  capacity int check (capacity is null or capacity between 1 and 5000),
  waitlist boolean not null default true,
  reg_deadline timestamptz,
  ask_class boolean not null default true,
  ask_phone boolean not null default false,
  questions_on boolean not null default true,
  questions_public boolean not null default true,
  cover text,                           -- photo path under /photos/ (optional)
  color text not null default '#0b5f78' check (color ~ '^#[0-9a-fA-F]{6}$'),
  status text not null default 'draft' check (status in ('draft','open','closed','cancelled')),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  check (jsonb_typeof(title) = 'object' and coalesce(title->>'kaa', '') <> '')
);

create table if not exists public.event_regs (
  id bigint generated always as identity primary key,
  event_id bigint not null references public.events(id) on delete cascade,
  code text not null unique,
  name text not null check (char_length(name) between 3 and 80),
  role text not null default 'student' check (role in ('student','parent','teacher','guest')),
  class_name text check (char_length(class_name) <= 20),
  phone text check (char_length(phone) <= 30),
  status text not null default 'going' check (status in ('going','waitlist','cancelled')),
  checked_in_at timestamptz,
  lang text not null default 'kaa',
  created_at timestamptz not null default now()
);
create index if not exists event_regs_event_idx on public.event_regs (event_id, status, created_at);

create table if not exists public.event_questions (
  id bigint generated always as identity primary key,
  event_id bigint not null references public.events(id) on delete cascade,
  reg_id bigint references public.event_regs(id) on delete set null,
  body text not null check (char_length(body) between 5 and 500),
  label text check (char_length(label) <= 40),   -- what the public sees, e.g. "11-A" or "Parent"
  votes int not null default 0,
  hidden boolean not null default false,
  answered boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists event_questions_event_idx on public.event_questions (event_id, hidden, votes desc);

create table if not exists public.event_votes (
  question_id bigint not null references public.event_questions(id) on delete cascade,
  voter text not null check (char_length(voter) between 8 and 64),
  created_at timestamptz not null default now(),
  primary key (question_id, voter)
);

alter table public.events          enable row level security;
alter table public.event_regs      enable row level security;
alter table public.event_questions enable row level security;
alter table public.event_votes     enable row level security;
revoke all on public.events, public.event_regs, public.event_questions, public.event_votes from anon;
grant select, insert, update, delete on public.events, public.event_regs, public.event_questions to authenticated;
grant select on public.event_votes to authenticated;

drop policy if exists "staff manage events" on public.events;
create policy "staff manage events" on public.events for all to authenticated using (public.is_staff()) with check (public.is_staff());
drop policy if exists "staff manage regs" on public.event_regs;
create policy "staff manage regs" on public.event_regs for all to authenticated using (public.is_staff()) with check (public.is_staff());
drop policy if exists "staff manage questions" on public.event_questions;
create policy "staff manage questions" on public.event_questions for all to authenticated using (public.is_staff()) with check (public.is_staff());
drop policy if exists "staff read votes" on public.event_votes;
create policy "staff read votes" on public.event_votes for select to authenticated using (public.is_staff());

-- ---------- helpers ----------
create or replace function public.ev_going(p_event bigint)
returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.event_regs where event_id = p_event and status = 'going';
$$;

-- Move people from the waiting list into free seats (oldest first)
create or replace function public.ev_promote(p_event bigint)
returns int language plpgsql security definer set search_path = '' as $$
declare v_cap int; v_free int; v_n int := 0;
begin
  select capacity into v_cap from public.events where id = p_event;
  if v_cap is null then
    update public.event_regs set status = 'going' where event_id = p_event and status = 'waitlist';
    get diagnostics v_n = row_count; return v_n;
  end if;
  v_free := v_cap - public.ev_going(p_event);
  if v_free > 0 then
    update public.event_regs set status = 'going'
    where id in (select id from public.event_regs where event_id = p_event and status = 'waitlist' order by created_at limit v_free);
    get diagnostics v_n = row_count;
  end if;
  return v_n;
end;
$$;

-- Staff call this after changing capacity
create or replace function public.event_promote(p_event bigint)
returns int language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_staff() then raise exception 'not_allowed'; end if;
  return public.ev_promote(p_event);
end;
$$;

-- ---------- public: list of events (no personal data) ----------
create or replace function public.events_public()
returns table (slug text, title jsonb, summary jsonb, body jsonb, starts_at timestamptz, ends_at timestamptz, date_note jsonb,
               place text, online boolean, speaker text, audience text[], capacity int, waitlist boolean, reg_deadline timestamptz,
               ask_class boolean, ask_phone boolean, questions_on boolean, questions_public boolean, cover text, color text,
               status text, going int, waiting int, questions int, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select e.slug, e.title, e.summary, e.body, e.starts_at, e.ends_at, e.date_note, e.place, e.online, e.speaker, e.audience,
         e.capacity, e.waitlist, e.reg_deadline, e.ask_class, e.ask_phone, e.questions_on, e.questions_public, e.cover, e.color,
         case when e.status = 'open' and e.reg_deadline is not null and e.reg_deadline < now() then 'closed' else e.status end,
         (select count(*)::int from public.event_regs r where r.event_id = e.id and r.status = 'going'),
         (select count(*)::int from public.event_regs r where r.event_id = e.id and r.status = 'waitlist'),
         (select count(*)::int from public.event_questions q where q.event_id = e.id and not q.hidden),
         e.created_at
  from public.events e
  where e.status <> 'draft'
    and (e.starts_at is null or coalesce(e.ends_at, e.starts_at) > now() - interval '120 days')
  order by (e.starts_at is null) desc, e.starts_at
  limit 100;
$$;

-- ---------- public: sign up ----------
create or replace function public.event_register(p_slug text, p_name text, p_role text, p_class text, p_phone text,
                                                 p_question text, p_lang text, p_label text)
returns json language plpgsql security definer set search_path = '' as $$
declare e public.events; v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 80);
        v_class text := nullif(left(trim(coalesce(p_class, '')), 20), ''); v_code text; v_status text; v_reg bigint; v_pos int;
        v_q text := left(trim(coalesce(p_question, '')), 500);
begin
  select * into e from public.events where slug = p_slug for update;
  if not found or e.status = 'draft' then raise exception 'not_found'; end if;
  if e.status <> 'open' or (e.reg_deadline is not null and e.reg_deadline < now()) then raise exception 'closed'; end if;
  if char_length(v_name) < 3 then raise exception 'name'; end if;
  if p_role not in ('student','parent','teacher','guest') then raise exception 'role'; end if;
  if e.ask_class and p_role = 'student' and v_class is null then raise exception 'class'; end if;
  if (select count(*) from public.event_regs where created_at > now() - interval '10 minutes') >= 120 then raise exception 'busy'; end if;
  if exists (select 1 from public.event_regs where event_id = e.id and status <> 'cancelled'
             and lower(name) = lower(v_name) and coalesce(class_name, '') = coalesce(v_class, '')) then raise exception 'duplicate'; end if;
  if e.capacity is null or public.ev_going(e.id) < e.capacity then v_status := 'going';
  elsif e.waitlist then v_status := 'waitlist';
  else raise exception 'full'; end if;
  loop
    select string_agg(substr('ABCDEFGHJKMNPQRSTUVWXYZ23456789', (get_byte(b.x, g.i) % 31) + 1, 1), '')
      into v_code from (select extensions.gen_random_bytes(6) as x) b, generate_series(0, 5) as g(i);
    exit when not exists (select 1 from public.event_regs where code = v_code);
  end loop;
  insert into public.event_regs (event_id, code, name, role, class_name, phone, status, lang)
  values (e.id, v_code, v_name, p_role, v_class, case when e.ask_phone then nullif(left(trim(coalesce(p_phone, '')), 30), '') end, v_status,
          case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end)
  returning id into v_reg;
  if e.questions_on and char_length(v_q) >= 5 and v_q !~* '(https?://|www\.|t\.me/)' then
    insert into public.event_questions (event_id, reg_id, body, label) values (e.id, v_reg, v_q, left(nullif(trim(coalesce(p_label, '')), ''), 40));
  end if;
  if v_status = 'waitlist' then
    select count(*)::int into v_pos from public.event_regs where event_id = e.id and status = 'waitlist' and id <= v_reg;
  end if;
  return json_build_object('code', v_code, 'status', v_status, 'position', v_pos);
end;
$$;

-- ---------- public: look at my ticket (the code is the key) ----------
create or replace function public.event_ticket(p_code text)
returns json language sql stable security definer set search_path = '' as $$
  select json_build_object('slug', e.slug, 'title', e.title, 'starts_at', e.starts_at, 'ends_at', e.ends_at, 'date_note', e.date_note,
    'place', e.place, 'online', e.online, 'join_url', case when r.status = 'going' then e.join_url end, 'color', e.color,
    'event_status', e.status, 'name', r.name, 'class_name', r.class_name, 'role', r.role, 'status', r.status, 'code', r.code,
    'checked_in', r.checked_in_at is not null,
    'position', case when r.status = 'waitlist' then (select count(*) from public.event_regs w where w.event_id = r.event_id and w.status = 'waitlist' and w.id <= r.id) end)
  from public.event_regs r join public.events e on e.id = r.event_id
  where r.code = upper(trim(p_code));
$$;

-- ---------- public: cancel my place (frees the seat for the waiting list) ----------
create or replace function public.event_cancel(p_code text)
returns void language plpgsql security definer set search_path = '' as $$
declare v_event bigint;
begin
  update public.event_regs set status = 'cancelled' where code = upper(trim(p_code)) and status <> 'cancelled' returning event_id into v_event;
  if v_event is null then raise exception 'not_found'; end if;
  perform public.ev_promote(v_event);
end;
$$;

-- ---------- public: questions ----------
create or replace function public.event_questions_of(p_slug text)
returns table (id bigint, body text, label text, votes int, answered boolean, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select q.id, q.body, q.label, q.votes, q.answered, q.created_at
  from public.event_questions q join public.events e on e.id = q.event_id
  where e.slug = p_slug and e.status <> 'draft' and e.questions_public and not q.hidden
  order by q.votes desc, q.created_at
  limit 300;
$$;

create or replace function public.event_ask(p_slug text, p_body text, p_label text)
returns void language plpgsql security definer set search_path = '' as $$
declare e public.events; v_q text := left(trim(coalesce(p_body, '')), 500);
begin
  select * into e from public.events where slug = p_slug;
  if not found or e.status not in ('open','closed') or not e.questions_on then raise exception 'closed'; end if;
  if char_length(v_q) < 5 then raise exception 'short'; end if;
  if v_q ~* '(https?://|www\.|t\.me/)' then raise exception 'no_links'; end if;
  if (select count(*) from public.event_questions where event_id = e.id and created_at > now() - interval '10 minutes') >= 40
     or exists (select 1 from public.event_questions where event_id = e.id and lower(body) = lower(v_q)) then raise exception 'busy'; end if;
  insert into public.event_questions (event_id, body, label) values (e.id, v_q, left(nullif(trim(coalesce(p_label, '')), ''), 40));
end;
$$;

create or replace function public.event_vote(p_question bigint, p_voter text)
returns int language plpgsql security definer set search_path = '' as $$
declare v int;
begin
  if char_length(coalesce(p_voter, '')) < 8 then raise exception 'voter'; end if;
  if not exists (select 1 from public.event_questions q join public.events e on e.id = q.event_id
                 where q.id = p_question and not q.hidden and e.questions_public and e.status in ('open','closed')) then raise exception 'not_found'; end if;
  if exists (select 1 from public.event_votes where question_id = p_question and voter = p_voter) then
    delete from public.event_votes where question_id = p_question and voter = p_voter;
  else
    if (select count(*) from public.event_votes where voter = p_voter and created_at > now() - interval '1 hour') >= 60 then raise exception 'busy'; end if;
    insert into public.event_votes (question_id, voter) values (p_question, p_voter);
  end if;
  update public.event_questions set votes = (select count(*) from public.event_votes where question_id = p_question)
  where id = p_question returning votes into v;
  return v;
end;
$$;

-- ---------- staff: check someone in by ticket code ----------
create or replace function public.event_checkin(p_code text)
returns json language plpgsql security definer set search_path = '' as $$
declare r public.event_regs;
begin
  if not public.is_staff() then raise exception 'not_allowed'; end if;
  update public.event_regs set checked_in_at = coalesce(checked_in_at, now())
  where code = upper(trim(p_code)) and status <> 'cancelled' returning * into r;
  if not found then raise exception 'not_found'; end if;
  return json_build_object('name', r.name, 'class_name', r.class_name, 'status', r.status, 'event_id', r.event_id, 'checked_in_at', r.checked_in_at);
end;
$$;

-- ---------- permissions ----------
revoke all on function public.ev_going(bigint), public.ev_promote(bigint) from public, anon, authenticated;
revoke all on function public.event_promote(bigint), public.events_public(), public.event_register(text,text,text,text,text,text,text,text),
  public.event_ticket(text), public.event_cancel(text), public.event_questions_of(text), public.event_ask(text,text,text),
  public.event_vote(bigint,text), public.event_checkin(text) from public;
grant execute on function public.events_public(), public.event_register(text,text,text,text,text,text,text,text), public.event_ticket(text),
  public.event_cancel(text), public.event_questions_of(text), public.event_ask(text,text,text), public.event_vote(bigint,text) to anon, authenticated;
grant execute on function public.event_promote(bigint), public.event_checkin(text) to authenticated;
