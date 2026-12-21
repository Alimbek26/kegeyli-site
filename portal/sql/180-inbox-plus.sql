-- 180: Incoming letters, part 2 (21 Dec 2026). Needs 179. Replaces ix_office, ix_json, ix_home, ix_save, ix_settings_set (179) and
-- ord_file (107/179): re-run 180 after 179. Safe to run twice.
-- 1. Deadline reminders: ix_remind() (pg_cron "ix-remind", 08:10 Tashkent, Monday–Saturday) tells a responsible person with an account
--    the day before a task is due, on the day and on the first day it is late (once each: rem1_at / rem0_at / reml_at), and sends
--    each office person one short list when tasks are late or due today (kind task_ix_digest, once a day: ix_settings.digest_on).
--    Switch: ix_settings.remind (admins, "Claude settings" card). Notices carry the task and the letter's number, nothing else.
-- 2. Reply record: a letter that asks for an answer (reply_needed) keeps the school's answer: number, date, note, file (ix_reply).
-- 3. Deputy directors (teachers.task_level = 'deputy') are "office" too (owner's choice). They may upload letter pages (ord_file).
-- 4. Full text: Claude also writes out the whole letter (body, up to 30,000 signs); the register searches it.
-- 5. School calendar: ix_calendar(from, to) gives the dates and open task deadlines of the letters this person may see.

-- ===== 1. COLUMNS =====
alter table public.ix_letters add column if not exists body text check (char_length(body) <= 30000);
alter table public.ix_letters add column if not exists reply_needed boolean not null default false;
alter table public.ix_letters add column if not exists reply_no text check (char_length(reply_no) <= 80);
alter table public.ix_letters add column if not exists reply_on date;
alter table public.ix_letters add column if not exists reply_note text check (char_length(reply_note) <= 1000);
alter table public.ix_letters add column if not exists reply_file text check (reply_file ~ '^r2:[0-9a-f-]{36}$');
alter table public.ix_tasks add column if not exists rem1_at timestamptz;
alter table public.ix_tasks add column if not exists rem0_at timestamptz;
alter table public.ix_tasks add column if not exists reml_at timestamptz;
alter table public.ix_settings add column if not exists remind boolean not null default true;
alter table public.ix_settings add column if not exists digest_on date;

-- ===== 2. WHO: + deputy directors =====
create or replace function public.ix_office(p_user uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.ord_role_of(p_user) is not null
      or exists (select 1 from public.teachers t join public.profiles p on p.id = t.profile_id
                  where t.profile_id = p_user and t.task_level = 'deputy' and p.role in ('teacher', 'admin'))
$$;

-- ===== 3. ONE LETTER AS JSON (+ body, reply) =====
create or replace function public.ix_json(p_id bigint, p_office boolean)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', l.id, 'year', l.year, 'reg_no', l.reg_no, 'received_on', l.received_on, 'sender', l.sender,
    'sender_no', l.sender_no, 'sent_on', l.sent_on, 'doc_code', l.doc_code, 'to_whom', l.to_whom, 'title', l.title, 'kind', l.kind,
    'urgent', l.urgent, 'status', l.status, 'due_on', l.due_on, 'signed_by', l.signed_by, 'contact', l.contact, 'summary', l.summary,
    'dates', l.dates, 'refs', l.refs, 'note', case when p_office then l.note end, 'files', to_jsonb(l.files), 'body', l.body,
    'reply_needed', l.reply_needed, 'reply_no', l.reply_no, 'reply_on', l.reply_on, 'reply_note', case when p_office then l.reply_note end,
    'reply_file', case when p_office then l.reply_file end,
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
    'ai', case when off then (select jsonb_build_object('model', s.model, 'day_n', s.day_n, 'month_usd', s.month_usd, 'remind', s.remind,
        'day_left', greatest(s.day_n - (select count(*) from public.ix_reads x where x.created_by = (select auth.uid())
            and x.created_at >= ((now() at time zone 'Asia/Tashkent')::date::timestamp at time zone 'Asia/Tashkent')), 0),
        'month_spent', round(public.ix_month_spent(), 2)) from public.ix_settings s where s.id = 1) end);
end $$;

-- ===== 4. SAVE (+ body, reply_needed) =====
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
    reply_needed = coalesce((p ->> 'reply_needed')::boolean, v_kind in ('request', 'report')),
    body = case when p ? 'body' then nullif(left(btrim(coalesce(p ->> 'body', '')), 30000), '') else body end,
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
  for k in select x from jsonb_array_elements(coalesce(p -> 'tasks', '[]'::jsonb)) x loop
    i := i + 1;
    if btrim(coalesce(k ->> 'text', '')) = '' then continue; end if;
    if nullif(k ->> 'who_slug', '') is not null and not exists (select 1 from public.teachers where slug = k ->> 'who_slug') then raise exception 'ix: who'; end if;
    kid := nullif(k ->> 'id', '')::bigint;
    if kid is not null and exists (select 1 from public.ix_tasks where id = kid and letter_id = v_id) then
      select who_slug into v_old from public.ix_tasks where id = kid;
      update public.ix_tasks set pos = i, text = left(btrim(k ->> 'text'), 600), who_slug = nullif(k ->> 'who_slug', ''),
        who_text = nullif(left(btrim(coalesce(k ->> 'who_text', '')), 120), ''),
        rem1_at = case when due_on is distinct from public.ix_date(k, 'due_on') or v_old is distinct from nullif(k ->> 'who_slug', '') then null else rem1_at end,
        rem0_at = case when due_on is distinct from public.ix_date(k, 'due_on') or v_old is distinct from nullif(k ->> 'who_slug', '') then null else rem0_at end,
        reml_at = case when due_on is distinct from public.ix_date(k, 'due_on') or v_old is distinct from nullif(k ->> 'who_slug', '') then null else reml_at end,
        due_on = public.ix_date(k, 'due_on'),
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
  v_title := coalesce(r.sender_no || ' · ', '') || r.title;
  insert into public.notifications (user_id, kind, title, body, link)
  select distinct on (t.profile_id) t.profile_id, 'task_ix', '📥 ' || left(v_title, 140), left(k2.text, 300), 'inbox.html#l' || v_id
    from public.ix_tasks k2 join public.teachers t on t.slug = k2.who_slug
   where k2.letter_id = v_id and k2.told_at is null and k2.done_at is null and t.profile_id is not null and t.profile_id <> (select auth.uid())
   order by t.profile_id, k2.pos;
  update public.ix_tasks set told_at = now() where letter_id = v_id and told_at is null and who_slug is not null;
  insert into public.ix_links (a, b, kind)
  select v_id, o.id, case when bool_or(x ->> 'action' = 'cancel') then 'cancels' else 'refers' end
    from jsonb_array_elements(r.refs) x join public.ix_letters o on public.ix_norm(o.sender_no) = public.ix_norm(x ->> 'no') and o.id <> v_id
   group by o.id
  on conflict (a, b) do update set kind = case when excluded.kind = 'cancels' then 'cancels' else public.ix_links.kind end;
  return public.ix_json(v_id, true);
end $$;

-- ===== 5. THE SCHOOL'S ANSWER =====
-- p: {needed, no, on, note, file}; on = null clears the answer. The page deletes a replaced file itself.
create or replace function public.ix_reply(p_id bigint, p jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare f text := nullif(p ->> 'file', '');
begin
  if not public.ix_office((select auth.uid())) then raise exception 'ix: no rights'; end if;
  if f is not null and f !~ '^r2:[0-9a-f-]{36}$' then raise exception 'ix: file'; end if;
  if public.ix_date(p, 'on') > (now() at time zone 'Asia/Tashkent')::date then raise exception 'ix: future'; end if;
  update public.ix_letters set reply_needed = coalesce((p ->> 'needed')::boolean, reply_needed),
    reply_on = public.ix_date(p, 'on'), reply_no = case when p ->> 'on' is null then null else nullif(left(btrim(coalesce(p ->> 'no', '')), 80), '') end,
    reply_note = case when p ->> 'on' is null then null else nullif(left(btrim(coalesce(p ->> 'note', '')), 1000), '') end,
    reply_file = case when p ->> 'on' is null then null else f end, updated_at = now()
   where id = p_id;
  if not found then raise exception 'ix: not found'; end if;
  return public.ix_json(p_id, true);
end $$;

-- ===== 6. SETTINGS (+ remind switch) =====
drop function if exists public.ix_settings_set(text, int, numeric);
create or replace function public.ix_settings_set(p_model text, p_day_n int, p_month_usd numeric, p_remind boolean default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'ix: no rights'; end if;
  update public.ix_settings set model = coalesce(p_model, model), day_n = coalesce(p_day_n, day_n), month_usd = coalesce(p_month_usd, month_usd),
    remind = coalesce(p_remind, remind) where id = 1;
end $$;

-- ===== 7. REMINDERS =====
create or replace function public.ix_remind()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare today date := (now() at time zone 'Asia/Tashkent')::date; s public.ix_settings; n1 int := 0; n0 int := 0; nl int := 0; nd int := 0;
begin
  select * into s from public.ix_settings where id = 1;
  if not s.remind then return jsonb_build_object('off', true); end if;
  -- the responsible person: tomorrow / today / first late day (Sunday counts as a day; the job does not run on Sundays)
  with t as (
    select k.id, k.text, k.due_on, tc.profile_id, l.id lid, coalesce(l.sender_no, l.reg_no || '/' || right(l.year::text, 2)) no,
      case when k.due_on = today + 1 or (extract(isodow from today) = 6 and k.due_on = today + 2) then '1'
           when k.due_on = today then '0' when k.due_on < today then 'l' end w
      from public.ix_tasks k join public.ix_letters l on l.id = k.letter_id join public.teachers tc on tc.slug = k.who_slug
     where k.done_at is null and k.due_on is not null and tc.profile_id is not null and l.status <> 'done'
       and not exists (select 1 from public.ix_links x where x.b = l.id and x.kind = 'cancels')),
  pick as (select * from t where (w = '1' and (select rem1_at from public.ix_tasks where id = t.id) is null)
                               or (w = '0' and (select rem0_at from public.ix_tasks where id = t.id) is null)
                               or (w = 'l' and (select reml_at from public.ix_tasks where id = t.id) is null)),
  ins as (insert into public.notifications (user_id, kind, title, body, link)
    select profile_id, 'task_ix_due',
      case w when '1' then '⏰ Erteń múddet · Ertaga muddat: ' when '0' then '⏰ Búgin múddet · Bugun muddat: ' else '⚠️ Múddeti ótti · Muddati o‘tdi: ' end
        || to_char(due_on, 'DD.MM.YYYY') || ' · № ' || no, left(text, 300), 'inbox.html#l' || lid from pick returning 1)
  select count(*) filter (where w = '1'), count(*) filter (where w = '0'), count(*) filter (where w = 'l') into n1, n0, nl from pick;
  update public.ix_tasks k set rem1_at = case when k.due_on = today + 1 or (extract(isodow from today) = 6 and k.due_on = today + 2) then coalesce(rem1_at, now()) else rem1_at end,
                              rem0_at = case when k.due_on = today then coalesce(rem0_at, now()) else rem0_at end,
                              reml_at = case when k.due_on < today then coalesce(reml_at, now()) else reml_at end
   where k.done_at is null and k.due_on is not null and k.due_on <= today + 2;
  -- the office: one list a day when something is late or due today
  if s.digest_on is distinct from today then
    with o as (select count(*) filter (where k.due_on < today) late, count(*) filter (where k.due_on = today) due
                 from public.ix_tasks k join public.ix_letters l on l.id = k.letter_id
                where k.done_at is null and k.due_on <= today and l.status <> 'done'
                  and not exists (select 1 from public.ix_links x where x.b = l.id and x.kind = 'cancels')),
         ins as (insert into public.notifications (user_id, kind, title, body, link)
           select p.id, 'task_ix_digest', '📥 Kelgen xatlar · Kiruvchi xatlar: ' || o.late || ' múddeti ótken · muddati o‘tgan, ' || o.due || ' búgin · bugun',
             null, 'inbox.html#late'
             from public.profiles p, o where (o.late + o.due) > 0 and public.ix_office(p.id) returning 1)
    select count(*) into nd from ins;
    update public.ix_settings set digest_on = today where id = 1;
  end if;
  return jsonb_build_object('tomorrow', n1, 'today', n0, 'late', nl, 'office', nd);
end $$;

-- ===== 8. FOR THE SCHOOL CALENDAR =====
create or replace function public.ix_calendar(p_from date, p_to date)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare off boolean := public.ix_office((select auth.uid())); me text[] := public.ix_my_slugs();
begin
  if not off and not exists (select 1 from public.ix_tasks where who_slug = any(me)) then return '[]'::jsonb; end if;
  if p_to - p_from > 400 then raise exception 'ix: date'; end if;
  return coalesce((select jsonb_agg(x order by x ->> 'd') from (
    select jsonb_build_object('id', l.id, 'd', d ->> 'd', 'to', d ->> 'to', 'what', d ->> 'what', 'k', 'date', 'no', coalesce(l.sender_no, l.reg_no || '/' || right(l.year::text, 2))) x
      from public.ix_letters l, jsonb_array_elements(l.dates) d
     where (off or exists (select 1 from public.ix_tasks k where k.letter_id = l.id and k.who_slug = any(me)))
       and not exists (select 1 from public.ix_links c where c.b = l.id and c.kind = 'cancels')
       and (d ->> 'd')::date <= p_to and coalesce((d ->> 'to')::date, (d ->> 'd')::date) >= p_from
    union all
    select jsonb_build_object('id', l.id, 'd', k.due_on, 'to', null, 'what', k.text, 'k', 'task', 'no', coalesce(l.sender_no, l.reg_no || '/' || right(l.year::text, 2)))
      from public.ix_tasks k join public.ix_letters l on l.id = k.letter_id
     where k.done_at is null and k.due_on between p_from and p_to and l.status <> 'done' and (off or k.who_slug = any(me))) z), '[]'::jsonb);
end $$;

-- ===== 9. FILES: + the answer's file, deputies may upload =====
create or replace function public.ord_file(p_user uuid, p_file uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('upload', public.ord_role_of(p_user) is not null or public.ix_office(p_user),
    'used', exists (select 1 from public.ord_orders where scan_file = 'r2:' || p_file)
         or exists (select 1 from public.ix_letters where ('r2:' || p_file) = any(files) or reply_file = 'r2:' || p_file),
    'open', exists (select 1 from public.ord_orders where scan_file = 'r2:' || p_file and public.ord_reads(p_user, kind, created_by))
         or exists (select 1 from public.ix_letters l where reply_file = 'r2:' || p_file and public.ix_office(p_user))
         or exists (select 1 from public.ix_letters l where ('r2:' || p_file) = any(l.files)
              and (public.ix_office(p_user) or exists (select 1 from public.ix_tasks k join public.teachers t on t.slug = k.who_slug
                                                        where k.letter_id = l.id and t.profile_id = p_user))));
$$;
revoke all on function public.ord_file(uuid, uuid) from public, anon, authenticated;
grant execute on function public.ord_file(uuid, uuid) to service_role;

-- ===== 10. RIGHTS + TIMER =====
revoke all on function public.ix_office(uuid), public.ix_json(bigint, boolean), public.ix_home(), public.ix_save(jsonb), public.ix_reply(bigint, jsonb),
  public.ix_settings_set(text, int, numeric, boolean), public.ix_remind(), public.ix_calendar(date, date) from public, anon, authenticated;
grant execute on function public.ix_home(), public.ix_save(jsonb), public.ix_reply(bigint, jsonb), public.ix_settings_set(text, int, numeric, boolean),
  public.ix_calendar(date, date) to authenticated;
-- 08:10 Tashkent = 03:10 UTC, Monday–Saturday
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule('ix-remind') where exists (select 1 from cron.job where jobname = 'ix-remind');
    perform cron.schedule('ix-remind', '10 3 * * 1-6', 'select public.ix_remind()');
  end if;
end $$;
