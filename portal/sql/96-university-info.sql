-- 96: What the school knows about a university (needs 27). Filled once per university, then used for every new application:
--   deadline, apply_url, docs (documents list, same form as uni_applications.checklist without "done"), tests, fee, info_note,
--   info_checked_on (the day an admin last compared it with the official site), info_by.
-- Who: admins write (policy "universities: admins edit" from 27); members read. A student or teacher who adds a new university
-- can give its name, country, city and website only. Nothing existing is changed or deleted. Safe to run twice.

alter table public.universities
  add column if not exists deadline date,
  add column if not exists apply_url text check (apply_url is null or apply_url ~* '^https?://[^\s]+$'),
  add column if not exists docs jsonb check (docs is null or (jsonb_typeof(docs) = 'array' and jsonb_array_length(docs) <= 30)),
  add column if not exists tests text check (char_length(tests) <= 400),
  add column if not exists fee text check (char_length(fee) <= 120),
  add column if not exists info_note text check (char_length(info_note) <= 1000),
  add column if not exists info_checked_on date,
  add column if not exists info_by uuid references public.profiles(id) on delete set null;

create or replace function public.uni_info_guard()
returns trigger language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid());
begin
  if me is not null and not public.is_admin() then
    if tg_op = 'INSERT' then
      new.deadline := null; new.apply_url := null; new.docs := null; new.tests := null; new.fee := null;
      new.info_note := null; new.info_checked_on := null; new.info_by := null;
    end if;
    return new;
  end if;
  if new.info_checked_on > (now() at time zone 'Asia/Tashkent')::date then raise exception 'The checked day cannot be in the future'; end if;
  if tg_op = 'INSERT' then
    new.info_by := case when new.info_checked_on is null then null else me end;
  elsif new.info_checked_on is distinct from old.info_checked_on then new.info_by := me;
  elsif new.info_by is not null then new.info_by := old.info_by;   -- null = that account is being deleted
  end if;
  return new;
end $$;
revoke all on function public.uni_info_guard() from public, anon, authenticated;
drop trigger if exists uni_info_guard on public.universities;
create trigger uni_info_guard before insert or update on public.universities for each row execute function public.uni_info_guard();
