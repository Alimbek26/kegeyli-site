-- 92: parents' absence reports → private Telegram warning to the class's subject teachers, sent by the PIIMA journal bot
-- (private repo piima-jurnal-bot, abs_notify.py, every 5 min 07:00–20:00) from the account that sends journal reminders.
-- The bot pulls with abs_subj_pull(secret) and marks with abs_subj_ack(secret, refs); secret = the journal sync secret (pj_check).
-- Safe to run twice.
alter table public.abs_requests add column if not exists subj_sent_at timestamptz;

create or replace function public.abs_subj_pull(p_secret text) returns jsonb
language plpgsql security definer set search_path to '' as $$
declare today date := public.abs_today();
begin
  perform public.pj_check(p_secret);
  return coalesce((select jsonb_agg(jsonb_build_object('ref', r.ref, 'cls', r.class, 'student', r.student, 'type', r.type,
            'from', r.from_day, 'to', r.to_day, 'time', r.at_time,
            'teachers', (select coalesce(jsonb_agg(distinct j.teacher_name), '[]') from public.pj_journals j
                          where j.class_name = r.class and coalesce(j.teacher_name, '') <> '')) order by r.submitted)
     from public.abs_requests r
    where r.subj_sent_at is null and r.status <> 'Rejected' and r.to_day >= today - 3
      and r.submitted > now() - interval '3 days'), '[]'::jsonb);
end $$;

create or replace function public.abs_subj_ack(p_secret text, p_refs text[]) returns int
language plpgsql security definer set search_path to '' as $$
declare n int;
begin
  perform public.pj_check(p_secret);
  update public.abs_requests set subj_sent_at = now() where ref = any (p_refs) and subj_sent_at is null;
  get diagnostics n = row_count;
  return n;
end $$;

revoke all on function public.abs_subj_pull(text), public.abs_subj_ack(text, text[]) from public;
grant execute on function public.abs_subj_pull(text), public.abs_subj_ack(text, text[]) to anon, authenticated;
