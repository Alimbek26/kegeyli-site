-- =====================================================================
-- Kegeyli portal · 76: "stamped, please confirm" for the certificate desk (14 Dec 2026)
-- Run after 29 and 74. Safe to run again.
--
-- A teacher prints a draft, the director signs and stamps it, and until now the teacher had to find an admin to press
-- "Confirm stamped". New action cert_desk('request', {id}):
--   * who: the person who made the draft (or a desk admin); only for a certificate with status 'Draft';
--   * it sets issued_certs.stamp_req_at and sends a notice (kind cert_stamp_request → group "certs") to every admin,
--     with the certificate NUMBER only (no name: the notice may go to Telegram); the link opens the confirm dialog;
--   * asking again within 6 hours sends no second notice;
--   * editing the draft clears the request (the edited certificate must be printed and stamped again).
-- The list answer gets "req": true for drafts that are waiting.
-- This file REPLACES the wrapper cert_desk from 74 (it keeps everything 74 does): after re-running 74, run 76 again.
-- =====================================================================
alter table public.issued_certs add column if not exists stamp_req_at timestamptz;

do $$ begin
  if to_regprocedure('public.cert_desk_core(text,jsonb)') is null then
    raise exception 'Run 74-cert-delete.sql first (cert_desk_core is missing)';
  end if;
end $$;

create or replace function public.cert_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  r jsonb := coalesce(p_req, '{}'::jsonb); res jsonb; who text; ids text[]; v text; done text[] := '{}';
  one text := upper(regexp_replace(coalesce(r->>'id', ''), '\s', '', 'g'));
  me uuid := (select auth.uid()); c public.issued_certs%rowtype;
begin
  if p_action = 'delete' then
    if me is null or not public.is_staff() then return jsonb_build_object('ok', false, 'error', 'signed_out'); end if;
    if not public.cert_desk_admin() then return jsonb_build_object('ok', false, 'error', 'Only an administrator can do this'); end if;
    if jsonb_typeof(r->'ids') = 'array' then
      select array_agg(upper(regexp_replace(e, '\s', '', 'g'))) into ids from jsonb_array_elements_text(r->'ids') e;
    elsif one <> '' then ids := array[one];
    end if;
    if ids is null or cardinality(ids) not between 1 and 200 then return jsonb_build_object('ok', false, 'error', 'Send 1–200 certificate numbers'); end if;
    select coalesce(nullif(btrim(full_name), ''), 'user') into who from public.profiles where id = me;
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

  -- "the paper is signed and stamped, please confirm"
  if p_action = 'request' then
    if me is null or not public.is_staff() then return jsonb_build_object('ok', false, 'error', 'signed_out'); end if;
    select * into c from public.issued_certs where id = one and deleted_at is null for update;
    if not found then return jsonb_build_object('ok', false, 'error', 'Not found'); end if;
    if c.status <> 'Draft' then return jsonb_build_object('ok', false, 'error', 'Only a draft waits for confirmation (this one is ' || c.status || ')'); end if;
    if not public.cert_desk_admin() and c.created_by is distinct from me then
      return jsonb_build_object('ok', false, 'error', 'Only the person who made this certificate can ask');
    end if;
    if c.stamp_req_at is not null and c.stamp_req_at > now() - interval '6 hours' then
      return jsonb_build_object('ok', true, 'req', true, 'again', true);
    end if;
    update public.issued_certs set stamp_req_at = now() where id = c.id;
    insert into public.notifications (user_id, kind, title, body, link)
    select p.id, 'cert_stamp_request', '📜 ' || c.id || ': mór basıldı, tastıyıqlań · stamped, please confirm', null, 'cert-desk.html#confirm=' || c.id
      from public.profiles p where p.role = 'admin' and p.id is distinct from me;
    select coalesce(nullif(btrim(full_name), ''), 'user') into who from public.profiles where id = me;
    perform public.cert_log(who, 'Requested', c.id, 'asked the admin to confirm the stamp');
    return jsonb_build_object('ok', true, 'req', true);
  end if;

  -- a deleted certificate no longer exists for the desk
  if p_action in ('get', 'confirm', 'cancel', 'revoke', 'edit')
     and exists (select 1 from public.issued_certs d where d.id = one and d.deleted_at is not null) then
    return jsonb_build_object('ok', false, 'error', 'Not found');
  end if;

  res := public.cert_desk_core(p_action, p_req);

  -- an edited draft must be printed and stamped again: the old request no longer counts
  if p_action = 'edit' and coalesce((res->>'ok')::boolean, false) then
    update public.issued_certs set stamp_req_at = null where id = one and stamp_req_at is not null;
  end if;

  if p_action = 'list' and coalesce((res->>'ok')::boolean, false) then
    res := jsonb_set(res, '{certs}', coalesce((
      select jsonb_agg(e.x || jsonb_build_object('req', exists (select 1 from public.issued_certs q
                         where q.id = e.x->>'id' and q.status = 'Draft' and q.stamp_req_at is not null)) order by e.n)
      from jsonb_array_elements(res->'certs') with ordinality as e(x, n)
      where not exists (select 1 from public.issued_certs d where d.id = e.x->>'id' and d.deleted_at is not null)), '[]'::jsonb));
  end if;
  return res;
end $$;
revoke all on function public.cert_desk(text, jsonb) from public, anon;
grant execute on function public.cert_desk(text, jsonb) to authenticated;
