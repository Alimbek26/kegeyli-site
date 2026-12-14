-- =====================================================================
-- Kegeyli portal · 74: delete cancelled certificates from the desk register (14 Dec 2026)
-- Run after 29. Safe to run again.
--
-- The owner asked for a real delete for cancelled drafts. Rules:
--   * only a desk admin, only a certificate with status 'Cancelled' (never a draft, valid or revoked one);
--   * the row's content is erased (name, class, reason, notes, who made it) and it disappears from the desk;
--   * the NUMBER stays taken: the emptied row is kept with deleted_at set, so numbering (max + 1) never gives the
--     number to someone else and the public check (cert_verify) keeps answering "cancelled" for an old printed copy.
-- How: the function from 29 is renamed to cert_desk_core (once) and cert_desk becomes a thin wrapper that adds the
-- "delete" action and hides deleted rows. After re-running 29 (which re-creates cert_desk without the wrapper),
-- run this file again.
-- =====================================================================
alter table public.issued_certs add column if not exists deleted_at timestamptz;

do $$ begin
  if to_regprocedure('public.cert_desk_core(text,jsonb)') is null then
    alter function public.cert_desk(text, jsonb) rename to cert_desk_core;
  elsif to_regprocedure('public.cert_desk(text,jsonb)') is not null
        and pg_get_functiondef('public.cert_desk(text,jsonb)'::regprocedure) not like '%cert_desk_core%' then
    -- 29 was run again: its fresh function replaces the old core
    drop function public.cert_desk_core(text, jsonb);
    alter function public.cert_desk(text, jsonb) rename to cert_desk_core;
  end if;
end $$;
revoke all on function public.cert_desk_core(text, jsonb) from public, anon, authenticated;

create or replace function public.cert_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  r jsonb := coalesce(p_req, '{}'::jsonb); res jsonb; who text; ids text[]; v text; done text[] := '{}';
  one text := upper(regexp_replace(coalesce(r->>'id', ''), '\s', '', 'g'));
begin
  if p_action = 'delete' then
    if (select auth.uid()) is null or not public.is_staff() then return jsonb_build_object('ok', false, 'error', 'signed_out'); end if;
    if not public.cert_desk_admin() then return jsonb_build_object('ok', false, 'error', 'Only an administrator can do this'); end if;
    if jsonb_typeof(r->'ids') = 'array' then
      select array_agg(upper(regexp_replace(e, '\s', '', 'g'))) into ids from jsonb_array_elements_text(r->'ids') e;
    elsif one <> '' then ids := array[one];
    end if;
    if ids is null or cardinality(ids) not between 1 and 200 then return jsonb_build_object('ok', false, 'error', 'Send 1–200 certificate numbers'); end if;
    select coalesce(nullif(btrim(full_name), ''), 'user') into who from public.profiles where id = (select auth.uid());
    foreach v in array ids loop
      update public.issued_certs set deleted_at = now(), name = '—', cls = '', reason = '', notes = '', created_by_name = '', pub = false
        where id = v and status = 'Cancelled' and deleted_at is null;
      if found then
        done := done || v;
        perform public.cert_log(who, 'Deleted', v, 'cancelled certificate removed from the register');
      end if;
    end loop;
    if cardinality(done) = 0 then return jsonb_build_object('ok', false, 'error', 'Only a cancelled certificate can be deleted'); end if;
    return jsonb_build_object('ok', true, 'deleted', to_jsonb(done));
  end if;

  -- a deleted certificate no longer exists for the desk
  if p_action in ('get', 'confirm', 'cancel', 'revoke', 'edit')
     and exists (select 1 from public.issued_certs d where d.id = one and d.deleted_at is not null) then
    return jsonb_build_object('ok', false, 'error', 'Not found');
  end if;

  res := public.cert_desk_core(p_action, p_req);

  if p_action = 'list' and coalesce((res->>'ok')::boolean, false) then
    res := jsonb_set(res, '{certs}', coalesce((
      select jsonb_agg(e.x order by e.n)
      from jsonb_array_elements(res->'certs') with ordinality as e(x, n)
      where not exists (select 1 from public.issued_certs d where d.id = e.x->>'id' and d.deleted_at is not null)), '[]'::jsonb));
  end if;
  return res;
end $$;
revoke all on function public.cert_desk(text, jsonb) from public, anon;
grant execute on function public.cert_desk(text, jsonb) to authenticated;
