-- 106: Orders, 20 more kinds. Safe to run twice. Needs 105; it REPLACES ord_verify: after re-running 103, 104 or 105, run 106 again.
-- No table column changes and no existing order changes. Home schooling (health) and disciplinary orders only say "order on students" on the public check page.

alter table public.ord_orders drop constraint if exists ord_orders_kind_check;
alter table public.ord_orders add constraint ord_orders_kind_check check (kind in ('class_transfer',
  'pupil_admit', 'pupil_leave', 'pupil_promote', 'pupil_graduate', 'pupil_home', 'pupil_absence', 'pupil_award', 'pupil_discipline',
  'staffing', 'special_classes', 'lesson_time', 'class_heads', 'method_groups', 'duty', 'workload', 'commission', 'clubs', 'olympiad', 'exam', 'event', 'labour_safety', 'fire_safety', 'general',
  'work_plan', 'timetable', 'lesson_replace', 'admission', 'attestation', 'canteen', 'inventory', 'seal_archive', 'civil_protection', 'prof_day',
  'staff_hire', 'staff_move', 'staff_dismiss', 'staff_leave', 'staff_trip', 'staff_reward', 'staff_discipline',
  'staff_acting', 'staff_bonus', 'staff_aid', 'staff_combine', 'staff_maternity', 'staff_unpaid', 'staff_dayoff'));

create or replace function public.ord_verify(p_code text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.ord_orders;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.ord_orders where verify_code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  return jsonb_build_object('ok', true, 'status', case r.status when 'signed' then 'valid' when 'cancelled' then 'cancelled' else 'pending' end,
    'order', case when r.status = 'draft' then null else jsonb_build_object('no', r.order_no, 'date', r.order_date, 'kind', case when left(r.kind, 6) = 'staff_' then 'staff' when r.kind in ('pupil_home', 'pupil_discipline') then 'pupil' else r.kind end,
      'n', case when r.kind = 'class_transfer' then jsonb_array_length(r.data->'pupils') when left(r.kind, 6) = 'pupil_' then nullif(jsonb_array_length(r.data->'rows'), 0) end,
      'cancelled', (r.cancelled_at at time zone 'Asia/Tashkent')::date) end);
end $$;
