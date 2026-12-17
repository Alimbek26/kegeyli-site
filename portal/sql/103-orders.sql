-- 103: Orders (Buyrıqlar, orders.html), part 1: moving pupils to a parallel class. Safe to run twice.
-- Needs 01 (is_admin), 06 (students, classes, move_students), 14 and 21 (teachers.head_classes, task_level, position).
-- Legal basis printed in the order: Regulation No. 2684 (17.06.2015), items 7-10; at most 24 pupils in a class: item 28 of
--   the regulation approved by Cabinet of Ministers decision No. 233 (05.05.2022). Checked on lex.uz on 17.12.2026.
-- Steps of one order: draft -> issued (number, date, QR code; print and sign it) -> signed (the scan is kept, and only now the pupils move)
--   or cancelled. The portal does not sign anything: the director's signature and stamp are on paper.
-- Who: admins only. The table has no grants: everything goes through the functions below.
-- The public check (QR code, website verify/order/) never gives a pupil's name.
-- Parents' names are not kept here (the page only puts them on the paper).

create table if not exists public.ord_orders (
  id bigint generated always as identity primary key,
  kind text not null default 'class_transfer' check (kind in ('class_transfer')),
  status text not null default 'draft' check (status in ('draft', 'issued', 'signed', 'cancelled')),
  order_no text check (order_no ~ '^[0-9]{1,5}([-/ ]?[A-Za-z0-9]{1,6})?$'),
  order_date date,
  order_year int generated always as (extract(year from order_date)::int) stored,
  effective_on date not null,
  to_class_id bigint not null references public.classes(id),
  data jsonb not null default '{}'::jsonb check (jsonb_typeof(data) = 'object' and char_length(data::text) <= 12000),
  verify_code text unique check (verify_code ~ '^[A-HJ-NP-Z2-9]{12}$'),
  scan_file text check (scan_file ~ '^r2:[0-9a-f-]{36}$'),
  cancel_note text check (char_length(cancel_note) <= 300),
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  issued_at timestamptz,
  signed_by uuid references public.profiles(id) on delete set null,
  signed_at timestamptz,
  cancelled_at timestamptz
);
-- two orders of one year never share a number (a cancelled order keeps its number)
create unique index if not exists ord_orders_no on public.ord_orders (order_year, lower(order_no)) where order_no is not null;
alter table public.ord_orders enable row level security;
revoke all on public.ord_orders from public, anon, authenticated;

create or replace function public.ord_today()
returns date language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;
create or replace function public.ord_limit() returns int language sql immutable set search_path = '' as $$ select 24 $$;

create or replace function public.ord_admin()
returns void language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'ord: no rights'; end if; end $$;
revoke all on function public.ord_today(), public.ord_limit(), public.ord_admin() from public, anon, authenticated;

-- pupils now in a class
create or replace function public.ord_count(p_class bigint)
returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.students where current_class_id = p_class and status in ('studying', 'on_leave');
$$;
create or replace function public.ord_head(p_class text)
returns text language sql stable security definer set search_path = '' as $$
  select full_name from public.teachers where p_class = any(head_classes) order by full_name limit 1;
$$;
-- 12 letters and digits without 0 O 1 I, 60 random bits (as in 45)
create or replace function public.ord_new_code()
returns text language plpgsql volatile security definer set search_path = '' as $$
declare a text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; b bytea; c text; idx int[] := array[0,1,2,3,4,5,10,11,12,13,14,15];
begin
  loop
    b := uuid_send(gen_random_uuid()); c := '';
    for i in 1..12 loop c := c || substr(a, (get_byte(b, idx[i]) % 32) + 1, 1); end loop;
    exit when not exists (select 1 from public.ord_orders where verify_code = c);
  end loop;
  return c;
end $$;
revoke all on function public.ord_count(bigint), public.ord_head(text), public.ord_new_code() from public, anon, authenticated;

create or replace function public.ord_json(r public.ord_orders)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', r.id, 'kind', r.kind, 'status', r.status, 'no', r.order_no, 'date', r.order_date, 'effective', r.effective_on,
    'to_id', r.to_class_id, 'to', (select name from public.classes where id = r.to_class_id), 'data', r.data, 'code', r.verify_code, 'scan', r.scan_file,
    'cancel_note', r.cancel_note, 'created_at', r.created_at, 'issued_at', r.issued_at, 'signed_at', r.signed_at, 'cancelled_at', r.cancelled_at,
    'by', (select full_name from public.profiles where id = r.created_by));
$$;
revoke all on function public.ord_json(public.ord_orders) from public, anon, authenticated;

-- ===== READING =====
create or replace function public.ord_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare y int := extract(year from public.ord_today());
begin
  perform public.ord_admin();
  return jsonb_build_object('today', public.ord_today(), 'limit', public.ord_limit(),
    -- the next free number, only when this year's register already has one: the school's paper book may be further on
    'next', (select max((regexp_match(order_no, '^\d+'))[1]::int) + 1 from public.ord_orders where order_year = y and order_no is not null),
    'director', (select full_name from public.teachers where task_level = 'director' limit 1),
    'deputies', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'job', position) order by full_name) from public.teachers where task_level = 'deputy'), '[]'::jsonb),
    'classes', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'name', c.name, 'grade', c.grade, 'n', public.ord_count(c.id), 'head', public.ord_head(c.name))
                 order by c.grade, c.letter) from public.classes c join public.academic_years a on a.id = c.year_id where a.is_current), '[]'::jsonb),
    'orders', coalesce((select jsonb_agg(public.ord_json(o) order by o.id desc) from public.ord_orders o), '[]'::jsonb));
end $$;

create or replace function public.ord_pupils(p_class bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.ord_admin();
  return coalesce((select jsonb_agg(jsonb_build_object('id', id, 'name', full_name) order by full_name)
    from public.students where current_class_id = p_class and status = 'studying'), '[]'::jsonb);
end $$;

-- ===== WRITING =====
-- p: {effective, to, pupils: [{id, name}]}. The old class and the class teachers are read here, never taken from the page;
-- only the pupil's full name (with the patronymic, as in the papers) may differ from the record, and it must start with the same surname.
create or replace function public.ord_save(p_id bigint, p jsonb)
returns bigint language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders; c public.classes; q jsonb; s record; list jsonb := '[]'::jsonb; nm text; eff date; res bigint; seen uuid[] := '{}';
begin
  perform public.ord_admin();
  if p_id is not null then
    select * into r from public.ord_orders where id = p_id for update;
    if not found then raise exception 'ord: not found'; end if;
    if r.status <> 'draft' then raise exception 'ord: closed'; end if;
  end if;
  begin eff := (p->>'effective')::date; exception when others then eff := null; end;
  if eff is null or eff < public.ord_today() - 366 or eff > public.ord_today() + 366 then raise exception 'ord: date'; end if;
  select cl.* into c from public.classes cl join public.academic_years a on a.id = cl.year_id and a.is_current where cl.id = (p->>'to')::bigint;
  if not found then raise exception 'ord: class'; end if;
  if jsonb_typeof(p->'pupils') is distinct from 'array' or jsonb_array_length(p->'pupils') not between 1 and 10 then raise exception 'ord: pupils'; end if;
  for q in select * from jsonb_array_elements(p->'pupils') loop
    select st.id, st.full_name, cl.id cid, cl.name cname, cl.grade into s from public.students st join public.classes cl on cl.id = st.current_class_id
      where st.id = (q->>'id')::uuid and st.status = 'studying';   -- a pupil on leave is not moved: move_students would end the leave
    if not found or s.id = any(seen) then raise exception 'ord: pupils'; end if;
    if s.cid = c.id then raise exception 'ord: same class'; end if;
    if s.grade <> c.grade then raise exception 'ord: grade'; end if;
    nm := regexp_replace(trim(coalesce(q->>'name', '')), '\s+', ' ', 'g');
    if nm = '' then nm := s.full_name; end if;
    if char_length(nm) > 120 or lower(split_part(nm, ' ', 1)) <> lower(split_part(s.full_name, ' ', 1)) then raise exception 'ord: name'; end if;
    seen := seen || s.id;
    list := list || jsonb_build_object('id', s.id, 'name', nm, 'from_id', s.cid, 'from', s.cname, 'head', public.ord_head(s.cname));
  end loop;
  if p_id is null then
    insert into public.ord_orders (effective_on, to_class_id, data, created_by)
      values (eff, c.id, jsonb_build_object('pupils', list, 'to_head', public.ord_head(c.name)), (select auth.uid())) returning id into res;
  else
    update public.ord_orders set effective_on = eff, to_class_id = c.id, data = jsonb_build_object('pupils', list, 'to_head', public.ord_head(c.name)) where id = p_id;
    res := p_id;
  end if;
  return res;
end $$;

-- is there room, and is everybody still where the order says?
create or replace function public.ord_check(r public.ord_orders)
returns void language plpgsql stable security definer set search_path = '' as $$
begin
  if exists (select 1 from jsonb_array_elements(r.data->'pupils') q left join public.students s on s.id = (q->>'id')::uuid
              where s.id is null or s.status <> 'studying'
                 or (s.current_class_id is distinct from (q->>'from_id')::bigint and s.current_class_id is distinct from r.to_class_id)) then raise exception 'ord: moved'; end if;
  if public.ord_count(r.to_class_id) + (select count(*) from jsonb_array_elements(r.data->'pupils') q join public.students s on s.id = (q->>'id')::uuid
        where s.current_class_id is distinct from r.to_class_id) > public.ord_limit() then raise exception 'ord: full'; end if;
end $$;
revoke all on function public.ord_check(public.ord_orders) from public, anon, authenticated;

-- number + date -> the paper can be printed with its QR code
create or replace function public.ord_issue(p_id bigint, p_no text, p_date date)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders;
begin
  perform public.ord_admin();
  select * into r from public.ord_orders where id = p_id for update;
  if not found then raise exception 'ord: not found'; end if;
  if r.status <> 'draft' then raise exception 'ord: closed'; end if;
  if coalesce(trim(p_no), '') !~ '^[0-9]{1,5}([-/ ]?[A-Za-z0-9]{1,6})?$' then raise exception 'ord: number'; end if;
  if p_date is null or p_date < date '2022-01-01' then raise exception 'ord: date'; end if;
  if p_date > public.ord_today() then raise exception 'ord: future'; end if;
  perform public.ord_check(r);
  update public.ord_orders set status = 'issued', order_no = trim(p_no), order_date = p_date, issued_at = now(),
    verify_code = coalesce(verify_code, public.ord_new_code()) where id = p_id;
exception when unique_violation then raise exception 'ord: number taken';
end $$;

-- a mistake found before signing: back to the draft (number and code stay, so an old print still leads here)
create or replace function public.ord_reopen(p_id bigint)
returns void language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ord_admin();
  update public.ord_orders set status = 'draft' where id = p_id and status = 'issued';
  if not found then raise exception 'ord: closed'; end if;
end $$;

-- the signed scan is here: keep it and move the pupils, both or nothing
create or replace function public.ord_sign(p_id bigint, p_file text)
returns int language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders; ids uuid[];
begin
  perform public.ord_admin();
  select * into r from public.ord_orders where id = p_id for update;
  if not found then raise exception 'ord: not found'; end if;
  if r.status <> 'issued' then raise exception 'ord: closed'; end if;
  if coalesce(p_file, '') !~ '^r2:[0-9a-f-]{36}$' then raise exception 'ord: file'; end if;
  if r.effective_on > public.ord_today() then raise exception 'ord: early'; end if;
  perform pg_advisory_xact_lock(hashtext('ord_class_' || r.to_class_id));
  perform public.ord_check(r);
  select array_agg((q->>'id')::uuid) into ids from jsonb_array_elements(r.data->'pupils') q;
  update public.ord_orders set status = 'signed', scan_file = p_file, signed_at = now(), signed_by = (select auth.uid()) where id = p_id;
  return public.move_students(ids, r.to_class_id, 'moved', r.effective_on);
end $$;

-- cancelled orders stay in the register; pupils who already moved are not moved back
create or replace function public.ord_cancel(p_id bigint, p_note text)
returns void language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ord_admin();
  if char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'ord: reason'; end if;
  update public.ord_orders set status = 'cancelled', cancel_note = left(trim(p_note), 300), cancelled_at = now() where id = p_id and status in ('issued', 'signed');
  if not found then raise exception 'ord: closed'; end if;
end $$;

-- only a draft that never had a number can disappear
create or replace function public.ord_delete(p_id bigint)
returns void language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ord_admin();
  delete from public.ord_orders where id = p_id and status = 'draft' and verify_code is null;
  if not found then raise exception 'ord: closed'; end if;
end $$;

revoke all on function public.ord_home(), public.ord_pupils(bigint), public.ord_save(bigint, jsonb), public.ord_issue(bigint, text, date), public.ord_reopen(bigint),
  public.ord_sign(bigint, text), public.ord_cancel(bigint, text), public.ord_delete(bigint) from public, anon;
grant execute on function public.ord_home(), public.ord_pupils(bigint), public.ord_save(bigint, jsonb), public.ord_issue(bigint, text, date), public.ord_reopen(bigint),
  public.ord_sign(bigint, text), public.ord_cancel(bigint, text), public.ord_delete(bigint) to authenticated;

-- ===== PUBLIC CHECK (website verify/order/) =====
-- Number, date, kind, how many pupils, signed or not. Never a name or a class.
create or replace function public.ord_verify(p_code text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.ord_orders;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.ord_orders where verify_code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  return jsonb_build_object('ok', true, 'status', case r.status when 'signed' then 'valid' when 'cancelled' then 'cancelled' else 'pending' end,
    'order', case when r.status = 'draft' then null else jsonb_build_object('no', r.order_no, 'date', r.order_date, 'kind', r.kind, 'n', jsonb_array_length(r.data->'pupils'),
      'cancelled', (r.cancelled_at at time zone 'Asia/Tashkent')::date) end);
end $$;
revoke all on function public.ord_verify(text) from public;
grant execute on function public.ord_verify(text) to anon, authenticated;
