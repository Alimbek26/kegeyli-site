-- 107: Orders for the director and the HR specialist without an admin account. Safe to run twice.
-- Needs 103-106; it REPLACES ord_admin, ord_json, ord_sees, ord_get, ord_save, ord_text_save, ord_sign: after re-running 103, 104 or 105, run 107 again.
-- Who (read from the teachers table, which only admins can change; the account must be joined to that row and approved):
--   director (task_level 'director')       reads, writes, numbers and closes every order;
--   HR specialist (position 'Kadrlar…')    reads every order, writes and numbers staff orders only;
--   admin                                  as before: everything except the staff orders of others.
-- Everybody else is refused. No table changes.

-- null | 'admin' | 'admin_hr' (an admin who is also the HR specialist) | 'hr' | 'director'
create or replace function public.ord_role_of(p_user uuid)
returns text language sql stable security definer set search_path = '' as $$
  select case when p.role not in ('teacher', 'admin') then null
              when exists (select 1 from public.teachers t where t.profile_id = p.id and t.task_level = 'director') then 'director'
              when exists (select 1 from public.teachers t where t.profile_id = p.id and t.position ilike 'Kadrlar%') then case p.role when 'admin' then 'admin_hr' else 'hr' end
              when p.role = 'admin' then 'admin' end
    from public.profiles p where p.id = p_user;
$$;
create or replace function public.ord_reads(p_user uuid, p_kind text, p_by uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(case public.ord_role_of(p_user) when 'admin' then left(p_kind, 6) <> 'staff_' or p_by is not distinct from p_user
    when 'director' then true when 'hr' then true when 'admin_hr' then true end, false);
$$;
create or replace function public.ord_writes(p_kind text, p_by uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.ord_reads((select auth.uid()), p_kind, p_by) and (public.ord_role_of((select auth.uid())) <> 'hr' or left(p_kind, 6) = 'staff_');
$$;
create or replace function public.ord_sees(p_kind text, p_by uuid)
returns boolean language sql stable security definer set search_path = '' as $$ select public.ord_reads((select auth.uid()), p_kind, p_by) $$;
create or replace function public.ord_admin()
returns void language plpgsql stable security definer set search_path = '' as $$
begin if public.ord_role_of((select auth.uid())) is null then raise exception 'ord: no rights'; end if; end $$;
revoke all on function public.ord_role_of(uuid), public.ord_reads(uuid, text, uuid), public.ord_writes(text, uuid), public.ord_sees(text, uuid), public.ord_admin() from public, anon, authenticated;

-- for the menu and the page: what is the caller here? (null = the page is not for them)
create or replace function public.ord_access()
returns text language sql stable security definer set search_path = '' as $$ select public.ord_role_of((select auth.uid())) $$;
revoke all on function public.ord_access() from public, anon;
grant execute on function public.ord_access() to authenticated;

-- 'can' = the caller may change this order
create or replace function public.ord_json(r public.ord_orders)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', r.id, 'kind', r.kind, 'status', r.status, 'no', r.order_no, 'date', r.order_date, 'effective', r.effective_on,
    'to_id', r.to_class_id, 'to', (select name from public.classes where id = r.to_class_id), 'data', r.data, 'code', r.verify_code, 'scan', r.scan_file,
    'cancel_note', r.cancel_note, 'created_at', r.created_at, 'issued_at', r.issued_at, 'signed_at', r.signed_at, 'cancelled_at', r.cancelled_at,
    'by', (select full_name from public.profiles where id = r.created_by), 'can', public.ord_writes(r.kind, r.created_by));
$$;
revoke all on function public.ord_json(public.ord_orders) from public, anon, authenticated;

-- one order for changing
create or replace function public.ord_get(p_id bigint)
returns public.ord_orders language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders;
begin
  perform public.ord_admin();
  select * into r from public.ord_orders where id = p_id for update;
  if not found or not public.ord_sees(r.kind, r.created_by) then raise exception 'ord: not found'; end if;
  if not public.ord_writes(r.kind, r.created_by) then raise exception 'ord: no rights'; end if;
  return r;
end $$;
revoke all on function public.ord_get(bigint) from public, anon, authenticated;

-- ===== WRITING: the same functions as in 104 and 105, with the rule above =====
create or replace function public.ord_save(p_id bigint, p jsonb)
returns bigint language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders; c public.classes; q jsonb; s record; list jsonb := '[]'::jsonb; nm text; eff date; ap date; tr text := p->>'track'; res bigint; seen uuid[] := '{}';
begin
  perform public.ord_admin();
  if not public.ord_writes('class_transfer', (select auth.uid())) then raise exception 'ord: no rights'; end if;
  if p_id is not null then
    r := public.ord_get(p_id);
    if r.status <> 'draft' or r.kind <> 'class_transfer' then raise exception 'ord: closed'; end if;
  end if;
  begin eff := (p->>'effective')::date; exception when others then eff := null; end;
  if eff is null or eff < public.ord_today() - 366 or eff > public.ord_today() + 366 then raise exception 'ord: date'; end if;
  if tr is not null and tr not in ('exact', 'natural') then raise exception 'ord: track'; end if;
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
    begin ap := nullif(q->>'applied', '')::date; exception when others then raise exception 'ord: applied'; end;
    if ap > public.ord_today() or ap < public.ord_today() - 366 then raise exception 'ord: applied'; end if;
    seen := seen || s.id;
    list := list || jsonb_build_object('id', s.id, 'name', nm, 'from_id', s.cid, 'from', s.cname, 'head', public.ord_head(s.cname), 'applied', ap);
  end loop;
  if p_id is null then
    insert into public.ord_orders (effective_on, to_class_id, data, created_by)
      values (eff, c.id, jsonb_build_object('pupils', list, 'track', tr, 'to_head', public.ord_head(c.name)), (select auth.uid())) returning id into res;
  else
    update public.ord_orders set effective_on = eff, to_class_id = c.id, data = jsonb_build_object('pupils', list, 'track', tr, 'to_head', public.ord_head(c.name)) where id = p_id;
    res := p_id;
  end if;
  return res;
end $$;

create or replace function public.ord_text_save(p_id bigint, p jsonb)
returns bigint language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders; d jsonb; pts jsonb; hd jsonb; rw jsonb := '[]'::jsonb; ak jsonb := '[]'::jsonb; q jsonb; eff date; res bigint; k text;
begin
  perform public.ord_admin();
  if p_id is not null then
    r := public.ord_get(p_id);
    if r.status <> 'draft' or r.kind = 'class_transfer' then raise exception 'ord: closed'; end if;
  elsif coalesce(p->>'kind', 'class_transfer') = 'class_transfer' then raise exception 'ord: kind';
  elsif not public.ord_writes(p->>'kind', (select auth.uid())) then raise exception 'ord: no rights';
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

-- move_students (06) without its "admins only" line: the director may sign a transfer. Called only by ord_sign, after its checks.
create or replace function public.ord_move(p_ids uuid[], p_class bigint, p_date date)
returns int language plpgsql volatile security definer set search_path = '' as $$
declare n int := 0; sid uuid;
begin
  foreach sid in array p_ids loop
    if exists (select 1 from public.students where id = sid and current_class_id is not distinct from p_class and status = 'studying') then continue; end if;
    update public.enrollments set to_date = p_date, end_reason = 'moved' where student_id = sid and to_date is null;
    insert into public.enrollments (student_id, class_id, from_date, reason) values (sid, p_class, p_date, 'moved')
      on conflict (student_id, class_id, from_date) do update set to_date = null;
    update public.students set current_class_id = p_class, status = 'studying', left_on = null, left_reason = null where id = sid;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.ord_move(uuid[], bigint, date) from public, anon, authenticated;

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
  return public.ord_move(ids, r.to_class_id, r.effective_on);
end $$;

-- For the files function (purpose "orders"): may this person upload a signed copy, open this one, and does an order use it?
create or replace function public.ord_file(p_user uuid, p_file uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('upload', public.ord_role_of(p_user) is not null,
    'used', exists (select 1 from public.ord_orders where scan_file = 'r2:' || p_file),
    'open', exists (select 1 from public.ord_orders where scan_file = 'r2:' || p_file and public.ord_reads(p_user, kind, created_by)));
$$;
revoke all on function public.ord_file(uuid, uuid) from public, anon, authenticated;
grant execute on function public.ord_file(uuid, uuid) to service_role;
