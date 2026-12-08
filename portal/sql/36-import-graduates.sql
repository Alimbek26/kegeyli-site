-- 36: add former pupils (graduates) to the portal, e.g. from the Notion "Pitkeriwshiler" database.
-- admit_students() only puts new pupils into a class of the current school year; graduates of past years
-- have no class now, so they are added here directly as status 'graduated', without a class or enrolment.
-- Admin only. Each row needs an import_key (e.g. 'notion:<page id>'): a row whose key is already in the
-- portal is skipped, so running the same import twice adds nobody again. Safe to run this file twice.
-- Row: { full_name, import_key, left_on (date, optional), left_reason (text, optional) }
create or replace function public.import_graduates(p_rows jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  r jsonb; nm text; k text; sid uuid; code text; i int := 0;
  added jsonb := '[]'::jsonb; skipped jsonb := '[]'::jsonb; errors jsonb := '[]'::jsonb;
begin
  perform public.require_admin();
  if jsonb_typeof(p_rows) <> 'array' or jsonb_array_length(p_rows) > 500 then
    raise exception 'Send a list of at most 500 rows';
  end if;
  for r in select * from jsonb_array_elements(p_rows) loop
    i := i + 1;
    nm := regexp_replace(trim(coalesce(r ->> 'full_name', '')), '\s+', ' ', 'g');
    k := nullif(trim(coalesce(r ->> 'import_key', '')), '');
    if char_length(nm) < 3 or char_length(nm) > 200 then errors := errors || jsonb_build_object('row', i, 'error', 'name'); continue; end if;
    if k is null or char_length(k) > 120 then errors := errors || jsonb_build_object('row', i, 'name', nm, 'error', 'import_key'); continue; end if;
    select id into sid from public.students where import_key = k;
    if sid is not null then skipped := skipped || jsonb_build_object('row', i, 'key', k, 'id', sid); continue; end if;
    begin
      insert into public.students (full_name, status, left_on, left_reason, import_key)
        values (nm, 'graduated', nullif(r ->> 'left_on', '')::date, left(nullif(trim(r ->> 'left_reason'), ''), 300), k)
        returning id, student_code into sid, code;
      added := added || jsonb_build_object('row', i, 'key', k, 'id', sid, 'code', code);
    exception when others then
      errors := errors || jsonb_build_object('row', i, 'name', nm, 'error', sqlerrm);
    end;
  end loop;
  return jsonb_build_object('added', added, 'skipped', skipped, 'errors', errors);
end;
$$;
revoke all on function public.import_graduates(jsonb) from public, anon;
grant execute on function public.import_graduates(jsonb) to authenticated;
