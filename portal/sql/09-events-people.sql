-- ===== 09: every event has an organizer; organizer and speaker can link to a profile page =====
-- Links: a site path such as 'leadership/alimbek-jumamuratov/' (the events page adds the language folder)
-- or a full https:// address. Safe to run twice.

alter table public.events add column if not exists organizer text;
alter table public.events add column if not exists organizer_url text;
alter table public.events add column if not exists speaker_url text;

-- Events made before this change: the school counsellor organised them
update public.events set organizer = 'Alimbek Jumamuratov', organizer_url = coalesce(organizer_url, 'leadership/alimbek-jumamuratov/')
where organizer is null or trim(organizer) = '';
alter table public.events alter column organizer set not null;

alter table public.events drop constraint if exists events_organizer_len;
alter table public.events add constraint events_organizer_len check (char_length(trim(organizer)) between 3 and 120);
alter table public.events drop constraint if exists events_people_urls;
alter table public.events add constraint events_people_urls check (
  (organizer_url is null or organizer_url ~ '^(https://[^\s<>"]+|[a-z0-9][a-z0-9/_-]*/)$') and
  (speaker_url   is null or speaker_url   ~ '^(https://[^\s<>"]+|[a-z0-9][a-z0-9/_-]*/)$'));

-- The public list now also returns organizer and the two links (return type changes, so drop first)
drop function if exists public.events_public();
create function public.events_public()
returns table (slug text, title jsonb, summary jsonb, body jsonb, starts_at timestamptz, ends_at timestamptz, date_note jsonb,
               place text, online boolean, speaker text, audience text[], capacity int, waitlist boolean, reg_deadline timestamptz,
               ask_class boolean, ask_phone boolean, questions_on boolean, questions_public boolean, cover text, color text,
               status text, going int, waiting int, questions int, created_at timestamptz, grades int[], arrive_by jsonb,
               organizer text, organizer_url text, speaker_url text)
language sql stable security definer set search_path = '' as $$
  select e.slug, e.title, e.summary, e.body, e.starts_at, e.ends_at, e.date_note, e.place, e.online, e.speaker, e.audience,
         e.capacity, e.waitlist, e.reg_deadline, e.ask_class, e.ask_phone, e.questions_on, e.questions_public, e.cover, e.color,
         case when e.status = 'open' and e.reg_deadline is not null and e.reg_deadline < now() then 'closed' else e.status end,
         (select count(*)::int from public.event_regs r where r.event_id = e.id and r.status = 'going'),
         (select count(*)::int from public.event_regs r where r.event_id = e.id and r.status = 'waitlist'),
         (select count(*)::int from public.event_questions q where q.event_id = e.id and not q.hidden),
         e.created_at, e.grades, e.arrive_by, e.organizer, e.organizer_url, e.speaker_url
  from public.events e
  where e.status <> 'draft'
    and (e.starts_at is null or coalesce(e.ends_at, e.starts_at) > now() - interval '120 days')
  order by (e.starts_at is null) desc, e.starts_at
  limit 100;
$$;
revoke all on function public.events_public() from public;
grant execute on function public.events_public() to anon, authenticated;
