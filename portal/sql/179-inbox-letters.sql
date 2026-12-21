-- 179: Incoming letters (inbox.html, 21 Dec 2026). The register of letters the school RECEIVES (Agency, Ministry, district, …),
-- next to Orders (the papers the school writes itself).
-- Who:  "office" = the same people as Orders (ord_role_of() of 107: admins, the director, the HR specialist) see and write everything.
--       "doer"   = a staff member named as responsible for a task of a letter: sees ONLY the letters with own tasks (summary,
--                  pages, own tasks) and marks own tasks done. Nobody else sees anything.
-- Claude reads a photo or PDF of the letter (Edge Function essay-coach, action "inbox"): ix_read_begin() runs as the user (rights,
--   day and money limits), Claude reads the pages, ix_read_finish() (service role) keeps the cost. The page shows what Claude found;
--   NOTHING is saved until a person checks it and presses Save. Claude's answer is never trusted as data: the page cleans it and
--   ix_save checks every field.
-- Links: a letter can cancel or refer to an earlier one ("disregard letter No. 03-15/1-4321"). ix_save links them by itself when
--   the earlier letter is in the register (same number, see ix_norm), and people can add or remove links by hand.
-- Files: pages are R2 files with purpose "orders" (private, max 20 MB, rules in ord_file()). ord_file() of 107 is REPLACED here so it
--   also knows letter pages: re-run 179 after 107.
-- Notices: kind task_ix (group "tasks") to a responsible person who has an account, once per task (told_at).
-- Tables ix_* have no grants: pages call the functions only. Safe to run twice.

-- ===== 1. TABLES =====
create table if not exists public.ix_settings (
  id int primary key default 1 check (id = 1),
  model text not null default 'claude-sonnet-5-5' check (model in ('claude-haiku-5-5', 'claude-sonnet-5-5')),
  day_n int not null default 30 check (day_n between 1 and 300),                 -- readings per person per day (Tashkent)
  month_usd numeric not null default 3 check (month_usd > 0 and month_usd <= 50)  -- all readings together per month
);
insert into public.ix_settings (id) values (1) on conflict do nothing;

create table if not exists public.ix_letters (
  id bigint generated always as identity primary key,
  year int not null,
  reg_no int not null,                                    -- our incoming number, from 1 each calendar year
  received_on date not null,
  sender text not null check (char_length(sender) between 1 and 300),
  sender_no text check (char_length(sender_no) <= 80),    -- the sender's own number, e.g. 03-15-4354
  sent_on date,
  doc_code text check (char_length(doc_code) <= 80),      -- e.g. the IJRO.GOV.UZ document code
  to_whom text check (char_length(to_whom) <= 300),
  title text not null check (char_length(title) between 1 and 400),
  kind text not null default 'instruction' check (kind in ('instruction', 'info', 'request', 'invitation', 'report', 'other')),
  urgent boolean not null default false,
  status text not null default 'new' check (status in ('new', 'working', 'done')),
  due_on date,
  signed_by text check (char_length(signed_by) <= 200),
  contact text check (char_length(contact) <= 200),
  summary jsonb not null default '{}'::jsonb,             -- {kaa, uz, en}: short summary
  dates jsonb not null default '[]'::jsonb,               -- [{d, to?, what}]: dates named in the letter
  refs jsonb not null default '[]'::jsonb,                -- [{no, date?, what, action: cancel|refer}]: earlier letters named in it
  note text check (char_length(note) <= 2000),
  files text[] not null default '{}',                     -- 'r2:<uuid>' pages, in order
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (year, reg_no)
);
create index if not exists ix_letters_no on public.ix_letters (sender_no);

create table if not exists public.ix_tasks (
  id bigint generated always as identity primary key,
  letter_id bigint not null references public.ix_letters(id) on delete cascade,
  pos int not null default 0,
  text text not null check (char_length(text) between 1 and 600),
  who_slug text,                                          -- teachers.slug of the responsible person
  who_text text check (char_length(who_text) <= 120),     -- or a group in words ("all class teachers")
  due_on date,
  done_at timestamptz,
  done_by uuid references public.profiles(id) on delete set null,
  done_note text check (char_length(done_note) <= 500),
  told_at timestamptz
);
create index if not exists ix_tasks_letter on public.ix_tasks (letter_id, pos);
create index if not exists ix_tasks_who on public.ix_tasks (who_slug);

create table if not exists public.ix_links (
  a bigint not null references public.ix_letters(id) on delete cascade,   -- the newer letter …
  b bigint not null references public.ix_letters(id) on delete cascade,   -- … cancels / refers to this one
  kind text not null check (kind in ('cancels', 'refers')),
  primary key (a, b),
  check (a <> b)
);

create table if not exists public.ix_reads (
  id bigint generated always as identity primary key,
  model text not null,
  pages int not null,
  status text not null default 'working' check (status in ('working', 'done', 'failed')),
  err text check (char_length(err) <= 500),
  in_tok int not null default 0, out_tok int not null default 0,
  cost numeric not null default 0,
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  done_at timestamptz
);
create index if not exists ix_reads_by on public.ix_reads (created_by, created_at desc);

alter table public.ix_settings enable row level security;
alter table public.ix_letters enable row level security;
alter table public.ix_tasks enable row level security;
alter table public.ix_links enable row level security;
alter table public.ix_reads enable row level security;
revoke all on public.ix_settings, public.ix_letters, public.ix_tasks, public.ix_links, public.ix_reads from public, anon, authenticated;

-- ===== 2. WHO =====
create or replace function public.ix_office(p_user uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.ord_role_of(p_user) is not null
$$;
create or replace function public.ix_my_slugs()
returns text[] language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(t.slug), '{}') from public.teachers t where t.profile_id = (select auth.uid())
$$;
create or replace function public.ix_role()
returns text language sql stable security definer set search_path = '' as $$
  select case when public.ix_office((select auth.uid())) then 'office'
              when exists (select 1 from public.ix_tasks k where k.who_slug = any(public.ix_my_slugs())) then 'doer' end
$$;
-- one sender number in a form that compares well: "№ 03-15/1-4321-son" = "03-15/1-4321"
create or replace function public.ix_norm(p text)
returns text language sql immutable set search_path = '' as $$
  select nullif(regexp_replace(regexp_replace(lower(coalesce(p, '')), '(№|n°|no\.|[\s"«»])', '', 'g'), '-?(son|сон|сонли|sonli)$', ''), '')
$$;

-- ===== 3. ONE LETTER AS JSON =====
create or replace function public.ix_json(p_id bigint, p_office boolean)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', l.id, 'year', l.year, 'reg_no', l.reg_no, 'received_on', l.received_on, 'sender', l.sender,
    'sender_no', l.sender_no, 'sent_on', l.sent_on, 'doc_code', l.doc_code, 'to_whom', l.to_whom, 'title', l.title, 'kind', l.kind,
    'urgent', l.urgent, 'status', l.status, 'due_on', l.due_on, 'signed_by', l.signed_by, 'contact', l.contact, 'summary', l.summary,
    'dates', l.dates, 'refs', l.refs, 'note', case when p_office then l.note end, 'files', to_jsonb(l.files),
    'created_at', l.created_at, 'updated_at', l.updated_at,
    'by', (select p.full_name from public.profiles p where p.id = l.created_by),
    'tasks', coalesce((select jsonb_agg(jsonb_build_object('id', k.id, 'pos', k.pos, 'text', k.text, 'who_slug', k.who_slug, 'who_text', k.who_text,
        'who_name', (select t.full_name from public.teachers t where t.slug = k.who_slug), 'due_on', k.due_on, 'done_at', k.done_at,
        'done_by', (select p.full_name from public.profiles p where p.id = k.done_by), 'done_note', k.done_note,
        'mine', k.who_slug = any(public.ix_my_slugs()), 'told', k.told_at is not null) order by k.pos, k.id)
      from public.ix_tasks k where k.letter_id = l.id and (p_office or k.who_slug = any(public.ix_my_slugs()))), '[]'::jsonb),
    'links', case when p_office then coalesce((select jsonb_agg(x) from (
        select jsonb_build_object('id', o.id, 'dir', 'out', 'kind', k.kind, 'reg_no', o.reg_no, 'year', o.year, 'sender_no', o.sender_no, 'title', o.title) x
          from public.ix_links k join public.ix_letters o on o.id = k.b where k.a = l.id
        union all
        select jsonb_build_object('id', o.id, 'dir', 'in', 'kind', k.kind, 'reg_no', o.reg_no, 'year', o.year, 'sender_no', o.sender_no, 'title', o.title)
          from public.ix_links k join public.ix_letters o on o.id = k.a where k.b = l.id) z), '[]'::jsonb)
      else '[]'::jsonb end)
  from public.ix_letters l where l.id = p_id
$$;

-- ===== 4. FOR THE PAGE =====
-- everything the page needs: my role, the letters I may see, staff to choose from (office), the AI limits (office)
create or replace function public.ix_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r text := public.ix_role(); off boolean;
begin
  if r is null then raise exception 'ix: no rights'; end if;
  off := r = 'office';
  return jsonb_build_object('role', r, 'today', (now() at time zone 'Asia/Tashkent')::date, 'admin', coalesce(public.is_admin(), false),
    'letters', coalesce((select jsonb_agg(public.ix_json(l.id, off) order by l.received_on desc, l.year desc, l.reg_no desc)
       from public.ix_letters l where off or exists (select 1 from public.ix_tasks k where k.letter_id = l.id and k.who_slug = any(public.ix_my_slugs()))), '[]'::jsonb),
    'staff', case when off then coalesce((select jsonb_agg(jsonb_build_object('slug', t.slug, 'name', t.full_name, 'job', coalesce(t.position, t.subject), 'account', t.profile_id is not null) order by t.full_name)
       from public.teachers t where t.full_name is not null), '[]'::jsonb) else '[]'::jsonb end,
    'ai', case when off then (select jsonb_build_object('model', s.model, 'day_n', s.day_n, 'month_usd', s.month_usd,
        'day_left', greatest(s.day_n - (select count(*) from public.ix_reads x where x.created_by = (select auth.uid())
            and x.created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent')), 0),
        'month_spent', round(public.ix_month_spent(), 2)) from public.ix_settings s where s.id = 1) end);
end $$;

create or replace function public.ix_month_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  select coalesce(sum(cost), 0) from public.ix_reads
   where created_at >= (date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')
$$;

create or replace function public.ix_date(p jsonb, k text)
returns date language plpgsql immutable set search_path = '' as $$
begin
  if coalesce(p ->> k, '') = '' then return null; end if;
  if (p ->> k) !~ '^\d{4}-\d{2}-\d{2}$' then raise exception 'ix: date'; end if;
  return (p ->> k)::date;
end $$;

-- save a letter with its tasks (new: p.id null). Returns the letter.
create or replace function public.ix_save(p jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_id bigint := nullif(p ->> 'id', '')::bigint; v_rec date; v_year int; v_no int; r public.ix_letters; k jsonb; kid bigint;
  keep bigint[] := '{}'; i int := 0; v_files text[]; v_kind text; v_status text; v_old text; v_title text;
begin
  if not public.ix_office((select auth.uid())) then raise exception 'ix: no rights'; end if;
  if btrim(coalesce(p ->> 'sender', '')) = '' then raise exception 'ix: sender'; end if;
  if btrim(coalesce(p ->> 'title', '')) = '' then raise exception 'ix: title'; end if;
  v_rec := coalesce(public.ix_date(p, 'received_on'), (now() at time zone 'Asia/Tashkent')::date);
  if v_rec > (now() at time zone 'Asia/Tashkent')::date + 1 then raise exception 'ix: future'; end if;
  v_kind := case when p ->> 'kind' in ('instruction', 'info', 'request', 'invitation', 'report', 'other') then p ->> 'kind' else 'other' end;
  v_status := case when p ->> 'status' in ('new', 'working', 'done') then p ->> 'status' else 'new' end;
  select coalesce(array_agg(x), '{}') into v_files from jsonb_array_elements_text(coalesce(p -> 'files', '[]'::jsonb)) x where x ~ '^r2:[0-9a-f-]{36}$';
  if cardinality(v_files) > 12 then raise exception 'ix: files'; end if;
  if jsonb_typeof(coalesce(p -> 'tasks', '[]'::jsonb)) <> 'array' or jsonb_array_length(coalesce(p -> 'tasks', '[]'::jsonb)) > 30 then raise exception 'ix: tasks'; end if;
  if v_id is null then
    v_year := extract(year from v_rec)::int;
    perform pg_advisory_xact_lock(1790001, v_year);
    select coalesce(max(reg_no), 0) + 1 into v_no from public.ix_letters where year = v_year;
    insert into public.ix_letters (year, reg_no, received_on, sender, title, files)
    values (v_year, v_no, v_rec, btrim(p ->> 'sender'), btrim(p ->> 'title'), v_files) returning id into v_id;
  elsif not exists (select 1 from public.ix_letters where id = v_id) then raise exception 'ix: not found';
  end if;
  update public.ix_letters set received_on = v_rec, sender = left(btrim(p ->> 'sender'), 300),
    sender_no = nullif(left(btrim(coalesce(p ->> 'sender_no', '')), 80), ''), sent_on = public.ix_date(p, 'sent_on'),
    doc_code = nullif(left(btrim(coalesce(p ->> 'doc_code', '')), 80), ''), to_whom = nullif(left(btrim(coalesce(p ->> 'to_whom', '')), 300), ''),
    title = left(btrim(p ->> 'title'), 400), kind = v_kind, urgent = coalesce((p ->> 'urgent')::boolean, false), status = v_status,
    due_on = public.ix_date(p, 'due_on'), signed_by = nullif(left(btrim(coalesce(p ->> 'signed_by', '')), 200), ''),
    contact = nullif(left(btrim(coalesce(p ->> 'contact', '')), 200), ''),
    summary = jsonb_strip_nulls(jsonb_build_object('kaa', nullif(left(btrim(coalesce(p -> 'summary' ->> 'kaa', '')), 2000), ''),
      'uz', nullif(left(btrim(coalesce(p -> 'summary' ->> 'uz', '')), 2000), ''), 'en', nullif(left(btrim(coalesce(p -> 'summary' ->> 'en', '')), 2000), ''))),
    dates = coalesce((select jsonb_agg(jsonb_strip_nulls(jsonb_build_object('d', x ->> 'd', 'to', case when coalesce(x ->> 'to', '') ~ '^\d{4}-\d{2}-\d{2}$' then x ->> 'to' end,
        'what', left(btrim(coalesce(x ->> 'what', '')), 300))))
      from (select x from jsonb_array_elements(coalesce(p -> 'dates', '[]'::jsonb)) x limit 15) z where coalesce(x ->> 'd', '') ~ '^\d{4}-\d{2}-\d{2}$'), '[]'::jsonb),
    refs = coalesce((select jsonb_agg(jsonb_strip_nulls(jsonb_build_object('no', left(btrim(x ->> 'no'), 80),
        'date', case when coalesce(x ->> 'date', '') ~ '^\d{4}-\d{2}-\d{2}$' then x ->> 'date' end, 'what', left(btrim(coalesce(x ->> 'what', '')), 300),
        'action', case when x ->> 'action' = 'cancel' then 'cancel' else 'refer' end)))
      from (select x from jsonb_array_elements(coalesce(p -> 'refs', '[]'::jsonb)) x limit 10) z where btrim(coalesce(x ->> 'no', '')) <> ''), '[]'::jsonb),
    note = nullif(left(btrim(coalesce(p ->> 'note', '')), 2000), ''), files = v_files, updated_at = now()
   where id = v_id returning * into r;
  -- tasks: rows with an id are kept (done state stays), new ones added, missing ones removed
  for k in select x from jsonb_array_elements(coalesce(p -> 'tasks', '[]'::jsonb)) x loop
    i := i + 1;
    if btrim(coalesce(k ->> 'text', '')) = '' then continue; end if;
    if nullif(k ->> 'who_slug', '') is not null and not exists (select 1 from public.teachers where slug = k ->> 'who_slug') then raise exception 'ix: who'; end if;
    kid := nullif(k ->> 'id', '')::bigint;
    if kid is not null and exists (select 1 from public.ix_tasks where id = kid and letter_id = v_id) then
      select who_slug into v_old from public.ix_tasks where id = kid;
      update public.ix_tasks set pos = i, text = left(btrim(k ->> 'text'), 600), who_slug = nullif(k ->> 'who_slug', ''),
        who_text = nullif(left(btrim(coalesce(k ->> 'who_text', '')), 120), ''), due_on = public.ix_date(k, 'due_on'),
        told_at = case when v_old is distinct from nullif(k ->> 'who_slug', '') then null else told_at end
       where id = kid;
    else
      insert into public.ix_tasks (letter_id, pos, text, who_slug, who_text, due_on)
      values (v_id, i, left(btrim(k ->> 'text'), 600), nullif(k ->> 'who_slug', ''), nullif(left(btrim(coalesce(k ->> 'who_text', '')), 120), ''), public.ix_date(k, 'due_on'))
      returning id into kid;
    end if;
    keep := keep || kid;
  end loop;
  delete from public.ix_tasks where letter_id = v_id and not (id = any(keep));
  -- tell the responsible people (once per task), never the person who saves
  v_title := coalesce(r.sender_no || ' · ', '') || r.title;
  insert into public.notifications (user_id, kind, title, body, link)
  select distinct on (t.profile_id) t.profile_id, 'task_ix', '📥 ' || left(v_title, 140), left(k2.text, 300), 'inbox.html#l' || v_id
    from public.ix_tasks k2 join public.teachers t on t.slug = k2.who_slug
   where k2.letter_id = v_id and k2.told_at is null and k2.done_at is null and t.profile_id is not null and t.profile_id <> (select auth.uid())
   order by t.profile_id, k2.pos;
  update public.ix_tasks set told_at = now() where letter_id = v_id and told_at is null and who_slug is not null;
  -- links to earlier letters named in the text, when they are in the register
  insert into public.ix_links (a, b, kind)
  select v_id, o.id, case when bool_or(x ->> 'action' = 'cancel') then 'cancels' else 'refers' end
    from jsonb_array_elements(r.refs) x join public.ix_letters o on public.ix_norm(o.sender_no) = public.ix_norm(x ->> 'no') and o.id <> v_id
   group by o.id
  on conflict (a, b) do update set kind = case when excluded.kind = 'cancels' then 'cancels' else public.ix_links.kind end;
  return public.ix_json(v_id, true);
end $$;

-- mark a task done / not done (office, or the responsible person)
create or replace function public.ix_task_set(p_id bigint, p_done boolean, p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare k public.ix_tasks; v_left int;
begin
  select * into k from public.ix_tasks where id = p_id;
  if k.id is null then raise exception 'ix: not found'; end if;
  if not (public.ix_office((select auth.uid())) or k.who_slug = any(public.ix_my_slugs())) then raise exception 'ix: no rights'; end if;
  update public.ix_tasks set done_at = case when p_done then coalesce(done_at, now()) end, done_by = case when p_done then coalesce(done_by, (select auth.uid())) end,
    done_note = case when p_done then nullif(left(btrim(coalesce(p_note, '')), 500), '') end where id = p_id;
  update public.ix_letters set status = 'working', updated_at = now() where id = k.letter_id and status = 'new' and p_done;
  select count(*) into v_left from public.ix_tasks where letter_id = k.letter_id and done_at is null;
  return jsonb_build_object('left', v_left);
end $$;

create or replace function public.ix_status(p_id bigint, p_status text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.ix_office((select auth.uid())) then raise exception 'ix: no rights'; end if;
  if p_status not in ('new', 'working', 'done') then raise exception 'ix: status'; end if;
  update public.ix_letters set status = p_status, updated_at = now() where id = p_id;
  if not found then raise exception 'ix: not found'; end if;
end $$;

-- a: the newer letter, b: the one it cancels / refers to; p_on false removes the link (either direction)
create or replace function public.ix_link(p_a bigint, p_b bigint, p_kind text, p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.ix_office((select auth.uid())) then raise exception 'ix: no rights'; end if;
  if p_on then
    if p_kind not in ('cancels', 'refers') or p_a = p_b then raise exception 'ix: link'; end if;
    delete from public.ix_links where a = p_b and b = p_a;
    insert into public.ix_links (a, b, kind) values (p_a, p_b, p_kind) on conflict (a, b) do update set kind = excluded.kind;
  else
    delete from public.ix_links where (a = p_a and b = p_b) or (a = p_b and b = p_a);
  end if;
end $$;

-- delete a letter; returns its file ids so the page can remove the pages from R2 afterwards
create or replace function public.ix_delete(p_id bigint)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare f text[];
begin
  if not public.ix_office((select auth.uid())) then raise exception 'ix: no rights'; end if;
  delete from public.ix_letters where id = p_id returning files into f;
  if f is null then raise exception 'ix: not found'; end if;
  return to_jsonb(f);
end $$;

create or replace function public.ix_settings_set(p_model text, p_day_n int, p_month_usd numeric)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'ix: no rights'; end if;
  update public.ix_settings set model = coalesce(p_model, model), day_n = coalesce(p_day_n, day_n), month_usd = coalesce(p_month_usd, month_usd) where id = 1;
end $$;

-- ===== 5. FOR THE EDGE FUNCTION (Claude reads the pages) =====
create or replace function public.ix_read_begin(p_pages int)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.ix_settings; v_id bigint; v_n int;
begin
  if not public.ix_office((select auth.uid())) then raise exception 'not allowed'; end if;
  if p_pages is null or p_pages < 1 or p_pages > 8 then raise exception 'bad pages'; end if;
  select * into s from public.ix_settings where id = 1;
  update public.ix_reads set status = 'failed', err = 'timeout', done_at = now() where status = 'working' and created_at < now() - interval '4 minutes';
  select count(*) into v_n from public.ix_reads where created_by = (select auth.uid())
     and created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent');
  if v_n >= s.day_n then raise exception 'day limit'; end if;
  if public.ix_month_spent() >= s.month_usd then raise exception 'month limit'; end if;
  if exists (select 1 from public.ix_reads where created_by = (select auth.uid()) and status = 'working') then raise exception 'busy'; end if;
  insert into public.ix_reads (model, pages) values (s.model, p_pages) returning id into v_id;
  return jsonb_build_object('id', v_id, 'model', s.model, 'today', (now() at time zone 'Asia/Tashkent')::date);
end $$;

create or replace function public.ix_read_finish(p_id bigint, p_ok boolean, p_in int, p_out int, p_err text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_model text; v_p jsonb; v_cost numeric;
begin
  select model into v_model from public.ix_reads where id = p_id and status = 'working';
  if v_model is null then return jsonb_build_object('ok', false); end if;
  v_p := public.ec_price(v_model);                       -- prices live only in ec_price() (sql/174)
  v_cost := (coalesce(p_in, 0) * (v_p ->> 'in')::numeric + coalesce(p_out, 0) * (v_p ->> 'out')::numeric) / 1000000;
  update public.ix_reads set status = case when p_ok then 'done' else 'failed' end, err = left(p_err, 500),
         in_tok = coalesce(p_in, 0), out_tok = coalesce(p_out, 0), cost = v_cost, done_at = now() where id = p_id;
  return jsonb_build_object('ok', true, 'cost', v_cost);
end $$;

-- ===== 6. FILES: ord_file() of 107 + letter pages =====
create or replace function public.ord_file(p_user uuid, p_file uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('upload', public.ord_role_of(p_user) is not null,
    'used', exists (select 1 from public.ord_orders where scan_file = 'r2:' || p_file)
         or exists (select 1 from public.ix_letters where ('r2:' || p_file) = any(files)),
    'open', exists (select 1 from public.ord_orders where scan_file = 'r2:' || p_file and public.ord_reads(p_user, kind, created_by))
         or exists (select 1 from public.ix_letters l where ('r2:' || p_file) = any(l.files)
              and (public.ix_office(p_user) or exists (select 1 from public.ix_tasks k join public.teachers t on t.slug = k.who_slug
                                                        where k.letter_id = l.id and t.profile_id = p_user))));
$$;
revoke all on function public.ord_file(uuid, uuid) from public, anon, authenticated;
grant execute on function public.ord_file(uuid, uuid) to service_role;

-- ===== 7. RIGHTS =====
revoke all on function public.ix_office(uuid), public.ix_my_slugs(), public.ix_role(), public.ix_norm(text), public.ix_json(bigint, boolean),
  public.ix_home(), public.ix_month_spent(), public.ix_date(jsonb, text), public.ix_save(jsonb), public.ix_task_set(bigint, boolean, text),
  public.ix_status(bigint, text), public.ix_link(bigint, bigint, text, boolean), public.ix_delete(bigint), public.ix_settings_set(text, int, numeric),
  public.ix_read_begin(int), public.ix_read_finish(bigint, boolean, int, int, text) from public, anon, authenticated;
grant execute on function public.ix_role(), public.ix_home(), public.ix_save(jsonb), public.ix_task_set(bigint, boolean, text),
  public.ix_status(bigint, text), public.ix_link(bigint, bigint, text, boolean), public.ix_delete(bigint), public.ix_settings_set(text, int, numeric),
  public.ix_read_begin(int) to authenticated;
grant execute on function public.ix_read_finish(bigint, boolean, int, int, text) to service_role;
