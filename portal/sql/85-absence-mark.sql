-- =====================================================================
-- 85: a class teacher marks a pupil as away today in the bot (no request from a parent).
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 82 and 83.
-- abs_bot_mark(key, class, pupil, type, teacher name, day): makes a row that is already decided (status Approved,
-- source Teacher), so it shows on the desk, in the morning list and in the statistics. type: unknown (no reason
-- given) | sick | family | late. One pupil is not marked twice for the same day (answer: exists).
-- The bot has already checked that this Telegram user is the class teacher of the class (or a bot admin).
-- =====================================================================
create or replace function public.abs_bot_mark(p_key text, p_class text, p_student text, p_type text, p_name text, p_day date default null) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  d date := coalesce(p_day, public.abs_today()); v_cls text := upper(public.cert_clean(p_class, 6));
  v_student text := public.cert_clean(p_student, 80); who text := public.cert_clean(p_name, 60);
  ym text; seq int; nref text; r public.abs_requests;
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  if v_cls !~ '^\d{1,2}-[A-Z]$' then return jsonb_build_object('ok', false, 'error', 'class'); end if;
  if char_length(v_student) < 3 then return jsonb_build_object('ok', false, 'error', 'student'); end if;
  if p_type is null or p_type not in ('unknown', 'sick', 'family', 'late') then return jsonb_build_object('ok', false, 'error', 'type'); end if;
  if d < public.abs_today() - 7 or d > public.abs_today() + 1 then return jsonb_build_object('ok', false, 'error', 'dates'); end if;
  perform pg_advisory_xact_lock(820001);
  select * into r from public.abs_requests a
   where a.class = v_cls and lower(a.student) = lower(v_student) and a.from_day <= d and a.to_day >= d
     and (a.status <> 'Rejected' or a.type = 'unknown') limit 1;
  if r.ref is not null then return jsonb_build_object('ok', false, 'error', 'exists', 'req', public.abs_bot_row(r)); end if;
  ym := to_char(now() at time zone 'Asia/Tashkent', 'YYMM');
  select coalesce(max(right(ref, 4)::int), 0) + 1 into seq from public.abs_requests where ref like 'AB-' || ym || '-%';
  nref := 'AB-' || ym || '-' || lpad(seq::text, 4, '0');
  insert into public.abs_requests (ref, class, student, type, from_day, to_day, days, status, decided_name, decided_at, key, source, tg_sent_at)
  values (nref, v_cls, v_student, p_type, d, d, public.abs_school_days(d, d), 'Approved', who || ' (Telegram)', now(), public.abs_code(8), 'Teacher', now())
  returning * into r;
  insert into public.abs_log (who_name, action, ref, details) values (who || ' (Telegram)', 'Marked absent', nref, v_cls || ' · ' || p_type);
  return jsonb_build_object('ok', true, 'req', public.abs_bot_row(r));
end $$;
revoke all on function public.abs_bot_mark(text, text, text, text, text, date) from public;
grant execute on function public.abs_bot_mark(text, text, text, text, text, date) to anon, authenticated;
