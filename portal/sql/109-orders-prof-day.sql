-- 109: Orders, one more kind: Professional Development Day (prof_day, "Kásiplik rawajlanıw kúni"). Safe to run twice.
-- Only the list of allowed kinds changes (the same list is now in 105 and 106, so they can still be run again). No function and no order changes.
alter table public.ord_orders drop constraint if exists ord_orders_kind_check;
alter table public.ord_orders add constraint ord_orders_kind_check check (kind in ('class_transfer',
  'pupil_admit', 'pupil_leave', 'pupil_promote', 'pupil_graduate', 'pupil_home', 'pupil_absence', 'pupil_award', 'pupil_discipline',
  'staffing', 'special_classes', 'lesson_time', 'class_heads', 'method_groups', 'duty', 'workload', 'commission', 'clubs', 'olympiad', 'exam', 'event', 'labour_safety', 'fire_safety', 'general',
  'work_plan', 'timetable', 'lesson_replace', 'admission', 'attestation', 'canteen', 'inventory', 'seal_archive', 'civil_protection', 'prof_day',
  'staff_hire', 'staff_move', 'staff_dismiss', 'staff_leave', 'staff_trip', 'staff_reward', 'staff_discipline',
  'staff_acting', 'staff_bonus', 'staff_aid', 'staff_combine', 'staff_maternity', 'staff_unpaid', 'staff_dayoff'));
