-- 104: Orders, small part: the direction (exact or natural sciences) and the date of each parent's application. Safe to run twice.
-- Needs 103; it REPLACES ord_save and ord_issue: after re-running 103, run 104 again. No table changes, existing orders stay as they are.
--   p.track: 'exact' | 'natural' (a draft may wait without it, a number is not given without it);
--   p.pupils[].applied: the day the parent gave the application, may be empty (then it is written on the paper by hand), never after the order date.

create or replace function public.ord_save(p_id bigint, p jsonb)
returns bigint language plpgsql volatile security definer set search_path = '' as $$
declare r public.ord_orders; c public.classes; q jsonb; s record; list jsonb := '[]'::jsonb; nm text; eff date; ap date; tr text := p->>'track'; res bigint; seen uuid[] := '{}';
begin
  perform public.ord_admin();
  if p_id is not null then
    select * into r from public.ord_orders where id = p_id for update;
    if not found then raise exception 'ord: not found'; end if;
    if r.status <> 'draft' then raise exception 'ord: closed'; end if;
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
  if r.data->>'track' is null then raise exception 'ord: track'; end if;
  if exists (select 1 from jsonb_array_elements(r.data->'pupils') q where (q->>'applied')::date > p_date) then raise exception 'ord: applied later'; end if;
  perform public.ord_check(r);
  update public.ord_orders set status = 'issued', order_no = trim(p_no), order_date = p_date, issued_at = now(),
    verify_code = coalesce(verify_code, public.ord_new_code()) where id = p_id;
exception when unique_violation then raise exception 'ord: number taken';
end $$;

revoke all on function public.ord_save(bigint, jsonb), public.ord_issue(bigint, text, date) from public, anon;
grant execute on function public.ord_save(bigint, jsonb), public.ord_issue(bigint, text, date) to authenticated;
