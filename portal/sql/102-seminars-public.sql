-- 102: seminars on the public website (teachers/seminars/). Needs 101. Safe to run twice. It only reads.
-- Gives everybody what the website already shows: date, time, trainer, topic, description. Cancelled seminars are left out.
-- Never: attendance, guests, the files added in the portal, accounts.
create or replace function public.sem_public()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('d', s.held_on, 'at', to_char(s.held_at, 'HH24:MI'), 'topic', s.topic, 'topic_tr', s.topic_tr,
           'about', s.about, 'about_tr', s.about_tr,
           'who', coalesce((select jsonb_agg(t.name_cyr order by t.name_cyr) from public.sem_trainers r join public.teachers t on t.slug = r.slug where r.seminar_id = s.id), '[]'::jsonb))
         order by s.held_on, s.held_at, s.id), '[]'::jsonb)
    from public.sem_seminars s where not s.cancelled;
$$;
revoke all on function public.sem_public() from public;
grant execute on function public.sem_public() to anon, authenticated;
