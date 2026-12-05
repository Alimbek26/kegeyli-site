-- 13 · Connect student portal accounts to their school records (5 Dec 2026)
-- People sign up with names written their own way ("Islam Sarsenbaev" for the record "Sarsenbayev Islambek").
-- Rule for AUTOMATIC linking (safe): same class, and every word of the account name equals a different word of
-- the record (after public.norm_name) or is the start of it (4+ letters, e.g. islam → islambek) — and exactly one
-- student in that class fits. Anything less certain is left for the admin, who gets suggestions in the portal.

create or replace function public.name_words_fit(p_account text, p_record text)
returns boolean language plpgsql immutable set search_path to '' as $$
declare a text[] := regexp_split_to_array(public.norm_name(p_account), '\s+');
        r text[] := regexp_split_to_array(public.norm_name(p_record), '\s+');
        w text; i int; hit int;
begin
  if coalesce(array_length(a, 1), 0) < 2 then return false; end if;      -- one word is never enough
  foreach w in array a loop
    hit := null;
    for i in 1 .. coalesce(array_length(r, 1), 0) loop
      if r[i] is not null and (r[i] = w or (char_length(w) >= 4 and left(r[i], char_length(w)) = w)
                               or (char_length(r[i]) >= 4 and left(w, char_length(r[i])) = r[i])) then hit := i; exit; end if;
    end loop;
    if hit is null then return false; end if;
    r[hit] := null;                                                       -- each record word used once
  end loop;
  return true;
end $$;

create or replace function public.auto_link_student(p_profile uuid)
returns uuid language plpgsql security definer set search_path to '' as $$
declare p public.profiles; sid uuid; n int;
begin
  select * into p from public.profiles where id = p_profile;
  if not found or p.role <> 'student' or p.class_name is null then return null; end if;
  if exists (select 1 from public.students where profile_id = p_profile) then return null; end if;
  select count(*), min(s.id::text)::uuid into n, sid
    from public.students s join public.classes c on c.id = s.current_class_id
   where c.name = p.class_name and s.profile_id is null and s.status = 'studying'
     and public.name_words_fit(p.full_name, s.full_name);
  if n <> 1 then return null; end if;
  update public.students set profile_id = p_profile where id = sid and profile_id is null;
  return sid;
end $$;
revoke all on function public.auto_link_student(uuid) from public, anon, authenticated;

create or replace function public.profiles_auto_link()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if new.role = 'student' then perform public.auto_link_student(new.id); end if;
  return new;
end $$;
drop trigger if exists auto_link_student on public.profiles;
create trigger auto_link_student after insert or update of role, full_name, class_name on public.profiles
  for each row execute function public.profiles_auto_link();

-- The admin links or unlinks by hand (also used by the "Link accounts" tool). Unlinking: p_profile = null.
create or replace function public.link_student_account(p_student uuid, p_profile uuid)
returns void language plpgsql security definer set search_path to '' as $$
begin
  perform public.require_admin();
  if p_profile is not null and not exists (select 1 from public.profiles where id = p_profile and role = 'student') then
    raise exception 'That account is not an approved student';
  end if;
  update public.students set profile_id = null where profile_id = p_profile and id <> p_student;
  update public.students set profile_id = p_profile where id = p_student;
end $$;

-- Link everyone who already signed up
do $$ declare r record; begin
  for r in select id from public.profiles where role = 'student' loop perform public.auto_link_student(r.id); end loop;
end $$;
