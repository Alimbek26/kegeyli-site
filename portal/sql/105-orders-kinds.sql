-- 105: Orders, all other kinds (pupils, main activity, staff). Safe to run twice.
-- Needs 103 and 104; it REPLACES ord_home, ord_issue, ord_reopen, ord_sign, ord_cancel, ord_delete, ord_verify: after re-running 103 or 104, run 105 again.
-- A text order keeps its own words in data: {title, intro, points[], basis, head[], widths[], rows[][], ack[][]}. The drafts come from the page (orders-kinds.js).
-- Only kind class_transfer changes pupils' records (as before). All other kinds are papers: signing keeps the scan and changes no record.
-- Staff orders (kind staff_*): seen only by the admin who wrote them, and by an admin who is the director or the HR specialist. They have their own numbers.
-- The public check never gives a title, a name or the kind of a staff order.

alter table public.ord_orders alter column effective_on drop not null;
alter table public.ord_orders alter column to_class_id drop not null;
-- (the list is the same as in 106, so this file can still be run again)
alter table public.ord_orders drop constraint if exists ord_orders_kind_check;
alter table public.ord_orders add constraint ord_orders_kind_check check (kind in ('class_transfer',
  'pupil_admit', 'pupil_leave', 'pupil_promote', 'pupil_graduate', 'pupil_home', 'pupil_absence', 'pupil_award', 'pupil_discipline',
  'staffing', 'special_classes', 'lesson_time', 'class_heads', 'method_groups', 'duty', 'workload', 'commission', 'clubs', 'olympiad', 'exam', 'event', 'labour_safety', 'fire_safety', 'general',
  'work_plan', 'timetable', 'lesson_replace', 'admission', 'attestation', 'canteen', 'inventory', 'seal_archive', 'civil_protection', 'prof_day',
  'staff_hire', 'staff_move', 'staff_dismiss', 'staff_leave', 'staff_trip', 'staff_reward', 'staff_discipline',
  'staff_acting', 'staff_bonus', 'staff_aid', 'staff_combine', 'staff_maternity', 'staff_unpaid', 'staff_dayoff'));
alter table public.ord_orders drop constraint if exists ord_orders_data_check;
alter table public.ord_orders add constraint ord_orders_data_check check (jsonb_typeof(data) = 'object' and char_length(data::text) <= 60000);
-- also stops ord_save (class transfer) from writing over a text order
alter table public.ord_orders drop constraint if exists ord_orders_class_check;
alter table public.ord_orders add constraint ord_orders_class_check check ((kind = 'class_transfer') = (to_class_id is not null) and (kind <> 'class_transfer' or effective_on is not null));
drop index if exists public.ord_orders_no;
create unique index if not exists ord_orders_no2 on public.ord_orders (order_year, (left(kind, 6) = 'staff_'), lower(order_no)) where order_no is not null;

-- may the caller see this order?
create or replace function public.ord_sees(p_kind text, p_by uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() and (left(p_kind, 6) <> 'staff_' or p_by = (select auth.uid())
    or exists (select 1 from public.teachers where profile_id = (select auth.uid()) and (task_level = 'director' or position ilike 'Kadrlar%')));
$$;
-- one order for changing: an order the caller may not see is simply "not found"
create or replace function public.ord_get(p_id bigint)
returns public.ord_orders language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders;
begin
  perform public.ord_admin();
  select * into r from public.ord_orders where id = p_id for update;
  if not found or not public.ord_sees(r.kind, r.created_by) then raise exception 'ord: not found'; end if;
  return r;
end $$;
revoke all on function public.ord_sees(text, uuid), public.ord_get(bigint) from public, anon, authenticated;

create or replace function public.ord_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare y int := extract(year from public.ord_today());
begin
  perform public.ord_admin();
  return jsonb_build_object('today', public.ord_today(), 'limit', public.ord_limit(),
    'next', (select max((regexp_match(order_no, '^\d+'))[1]::int) + 1 from public.ord_orders where order_year = y and order_no is not null and left(kind, 6) <> 'staff_'),
    'next_staff', (select max((regexp_match(order_no, '^\d+'))[1]::int) + 1 from public.ord_orders where order_year = y and order_no is not null and left(kind, 6) = 'staff_'),
    'director', (select full_name from public.teachers where task_level = 'director' limit 1),
    'deputies', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'job', position) order by full_name) from public.teachers where task_level = 'deputy'), '[]'::jsonb),
    'staff', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'job', coalesce(position, 'Muǵallim')) order by full_name) from public.teachers), '[]'::jsonb),
    'classes', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'name', c.name, 'grade', c.grade, 'n', public.ord_count(c.id), 'head', public.ord_head(c.name))
                 order by c.grade, c.letter) from public.classes c join public.academic_years a on a.id = c.year_id where a.is_current), '[]'::jsonb),
    'orders', coalesce((select jsonb_agg(public.ord_json(o) order by o.id desc) from public.ord_orders o where public.ord_sees(o.kind, o.created_by)), '[]'::jsonb));
end $$;

-- a list of short texts: trimmed, none longer than p_max
create or replace function public.ord_texts(p jsonb, p_n int, p_max int, p_what text)
returns jsonb language plpgsql immutable set search_path = '' as $$
begin
  if p is null or jsonb_typeof(p) = 'null' then return '[]'::jsonb; end if;
  if jsonb_typeof(p) <> 'array' or jsonb_array_length(p) > p_n
     or exists (select 1 from jsonb_array_elements(p) e where jsonb_typeof(e) <> 'string' or char_length(e #>> '{}') > p_max) then raise exception 'ord: %', p_what; end if;
  return (select coalesce(jsonb_agg(trim(e, E' \n\t') order by i), '[]'::jsonb) from jsonb_array_elements_text(p) with ordinality x(e, i));
end $$;
revoke all on function public.ord_texts(jsonb, int, int, text) from public, anon, authenticated;

-- p: {kind (only for a new order), effective, title, intro, points[], basis, head[], widths[], rows[][], ack[][job, name]}
create or replace function public.ord_text_save(p_id bigint, p jsonb)
returns bigint language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders; d jsonb; pts jsonb; hd jsonb; rw jsonb := '[]'::jsonb; ak jsonb := '[]'::jsonb; q jsonb; eff date; res bigint; k text;
begin
  perform public.ord_admin();
  if p_id is not null then
    r := public.ord_get(p_id);
    if r.status <> 'draft' or r.kind = 'class_transfer' then raise exception 'ord: closed'; end if;
  elsif coalesce(p->>'kind', 'class_transfer') = 'class_transfer' then raise exception 'ord: kind';
  end if;
  begin eff := nullif(p->>'effective', '')::date; exception when others then raise exception 'ord: date'; end;
  if eff < public.ord_today() - 1100 or eff > public.ord_today() + 1100 then raise exception 'ord: date'; end if;
  foreach k in array array['title', 'intro', 'basis'] loop
    if jsonb_typeof(coalesce(p->k, '""'::jsonb)) not in ('string', 'null') then raise exception 'ord: long'; end if;
  end loop;
  if char_length(trim(coalesce(p->>'title', ''))) not between 5 and 200 then raise exception 'ord: title'; end if;
  if char_length(coalesce(p->>'intro', '')) > 2000 or char_length(coalesce(p->>'basis', '')) > 1000 then raise exception 'ord: long'; end if;
  pts := public.ord_texts(p->'points', 20, 2000, 'long');
  pts := (select coalesce(jsonb_agg(e), '[]'::jsonb) from jsonb_array_elements(pts) e where e #>> '{}' <> '');
  if jsonb_array_length(pts) = 0 then raise exception 'ord: points'; end if;
  hd := public.ord_texts(p->'head', 6, 60, 'long');
  if jsonb_typeof(coalesce(p->'rows', '[]'::jsonb)) <> 'array' or jsonb_array_length(coalesce(p->'rows', '[]'::jsonb)) > 150 then raise exception 'ord: rows'; end if;
  for q in select * from jsonb_array_elements(coalesce(p->'rows', '[]'::jsonb)) loop
    q := public.ord_texts(q, 6, 200, 'long');
    if jsonb_array_length(q) <> jsonb_array_length(hd) then raise exception 'ord: rows'; end if;
    if exists (select 1 from jsonb_array_elements_text(q) e where e <> '') then rw := rw || jsonb_build_array(q); end if;
  end loop;
  if jsonb_typeof(coalesce(p->'ack', '[]'::jsonb)) <> 'array' or jsonb_array_length(coalesce(p->'ack', '[]'::jsonb)) > 60 then raise exception 'ord: rows'; end if;
  for q in select * from jsonb_array_elements(coalesce(p->'ack', '[]'::jsonb)) loop
    q := public.ord_texts(q, 2, 150, 'long');
    if jsonb_array_length(q) <> 2 then raise exception 'ord: rows'; end if;
    if q->>0 <> '' or q->>1 <> '' then ak := ak || jsonb_build_array(q); end if;
  end loop;
  d := jsonb_build_object('title', regexp_replace(trim(p->>'title'), '\s+', ' ', 'g'), 'intro', trim(coalesce(p->>'intro', '')), 'points', pts, 'basis', trim(coalesce(p->>'basis', '')),
    'head', hd, 'widths', case when jsonb_typeof(p->'widths') = 'array' and jsonb_array_length(p->'widths') = jsonb_array_length(hd)
       and not exists (select 1 from jsonb_array_elements(p->'widths') w where jsonb_typeof(w) <> 'number') then p->'widths' end, 'rows', rw, 'ack', ak);
  if p_id is null then
    insert into public.ord_orders (kind, effective_on, data, created_by) values (p->>'kind', eff, d, (select auth.uid())) returning id into res;
  else
    update public.ord_orders set effective_on = eff, data = d where id = p_id; res := p_id;
  end if;
  return res;
exception when check_violation then raise exception 'ord: kind';
end $$;

create or replace function public.ord_issue(p_id bigint, p_no text, p_date date)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders;
begin
  r := public.ord_get(p_id);
  if r.status <> 'draft' then raise exception 'ord: closed'; end if;
  if coalesce(trim(p_no), '') !~ '^[0-9]{1,5}([-/ ]?[A-Za-z0-9]{1,6})?$' then raise exception 'ord: number'; end if;
  if p_date is null or p_date < date '2022-01-01' then raise exception 'ord: date'; end if;
  if p_date > public.ord_today() then raise exception 'ord: future'; end if;
  if r.kind = 'class_transfer' then
    if r.data->>'track' is null then raise exception 'ord: track'; end if;
    if exists (select 1 from jsonb_array_elements(r.data->'pupils') q where (q->>'applied')::date > p_date) then raise exception 'ord: applied later'; end if;
    perform public.ord_check(r);
  elsif r.data::text ~ '__' then raise exception 'ord: blanks';   -- an empty place left in the text
  end if;
  update public.ord_orders set status = 'issued', order_no = trim(p_no), order_date = p_date, issued_at = now(),
    verify_code = coalesce(verify_code, public.ord_new_code()) where id = p_id;
exception when unique_violation then raise exception 'ord: number taken';
end $$;

create or replace function public.ord_reopen(p_id bigint)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders := public.ord_get(p_id);
begin
  if r.status <> 'issued' then raise exception 'ord: closed'; end if;
  update public.ord_orders set status = 'draft' where id = p_id;
end $$;

create or replace function public.ord_sign(p_id bigint, p_file text)
returns int language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders := public.ord_get(p_id); ids uuid[];
begin
  if r.status <> 'issued' then raise exception 'ord: closed'; end if;
  if coalesce(p_file, '') !~ '^r2:[0-9a-f-]{36}$' then raise exception 'ord: file'; end if;
  if r.kind = 'class_transfer' then
    if r.effective_on > public.ord_today() then raise exception 'ord: early'; end if;
    perform pg_advisory_xact_lock(hashtext('ord_class_' || r.to_class_id));
    perform public.ord_check(r);
    select array_agg((q->>'id')::uuid) into ids from jsonb_array_elements(r.data->'pupils') q;
  end if;
  update public.ord_orders set status = 'signed', scan_file = p_file, signed_at = now(), signed_by = (select auth.uid()) where id = p_id;
  if r.kind <> 'class_transfer' then return 0; end if;
  return public.move_students(ids, r.to_class_id, 'moved', r.effective_on);
end $$;

create or replace function public.ord_cancel(p_id bigint, p_note text)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders := public.ord_get(p_id);
begin
  if char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'ord: reason'; end if;
  if r.status not in ('issued', 'signed') then raise exception 'ord: closed'; end if;
  update public.ord_orders set status = 'cancelled', cancel_note = left(trim(p_note), 300), cancelled_at = now() where id = p_id;
end $$;

create or replace function public.ord_delete(p_id bigint)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders := public.ord_get(p_id);
begin
  if r.status <> 'draft' or r.verify_code is not null then raise exception 'ord: closed'; end if;
  delete from public.ord_orders where id = p_id;
end $$;

-- Number, date, kind (staff orders only say "staff"), how many pupils for pupils' orders. Never a name, a class or a title.
create or replace function public.ord_verify(p_code text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.ord_orders;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.ord_orders where verify_code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  return jsonb_build_object('ok', true, 'status', case r.status when 'signed' then 'valid' when 'cancelled' then 'cancelled' else 'pending' end,
    'order', case when r.status = 'draft' then null else jsonb_build_object('no', r.order_no, 'date', r.order_date, 'kind', case when left(r.kind, 6) = 'staff_' then 'staff' else r.kind end,
      'n', case when r.kind = 'class_transfer' then jsonb_array_length(r.data->'pupils') when left(r.kind, 6) = 'pupil_' then nullif(jsonb_array_length(r.data->'rows'), 0) end,
      'cancelled', (r.cancelled_at at time zone 'Asia/Tashkent')::date) end);
end $$;

revoke all on function public.ord_text_save(bigint, jsonb) from public, anon;
grant execute on function public.ord_text_save(bigint, jsonb) to authenticated;
