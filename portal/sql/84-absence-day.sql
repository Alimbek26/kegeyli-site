-- =====================================================================
-- 84: the bot's morning list. Run in Supabase → SQL Editor. Safe to run twice. Needs 82 and 83.
-- abs_bot_day(key, day): the absences that cover one day (default: today in Tashkent), for the 8:00 messages of
-- @kegeyliqm_qatnas_bot to class teachers and admins. Requests that were not accepted are left out.
-- =====================================================================
create or replace function public.abs_bot_day(p_key text, p_day date default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare d date := coalesce(p_day, public.abs_today()); items jsonb;
begin
  if not public.abs_bot_ok(p_key) then return jsonb_build_object('ok', false, 'error', 'key'); end if;
  select coalesce(jsonb_agg(public.abs_bot_row(a) order by a.class, a.student), '[]'::jsonb) into items
    from public.abs_requests a
   where a.from_day <= d and a.to_day >= d and (a.status <> 'Rejected' or a.type = 'unknown');
  return jsonb_build_object('ok', true, 'day', d::text, 'items', items);
end $$;
revoke all on function public.abs_bot_day(text, date) from public;
grant execute on function public.abs_bot_day(text, date) to anon, authenticated;
