-- =====================================================================
-- Kegeyli portal · 75: the public check page draws the certificate (14 Dec 2026)
-- Run after 29. Safe to run again.
--
-- cert_verify (the only thing anonymous visitors can call) also returns, for a certificate whose number AND check code
-- are right: class, design ("tpl"), signer ("by") and the desk's fixed texts. All of it is printed on the paper
-- certificate anyway. Nothing changes for a wrong code, a draft, a cancelled or a hidden certificate.
-- The function from 29 is not copied here: its text is read, one line is added, and it is created again.
-- After re-running 29, run this file again.
-- =====================================================================
do $$
declare def text := pg_get_functiondef('public.cert_verify(text,text)'::regprocedure);
        anchor text := '  if c.status = ''Revoked'' then';
begin
  if def like '%''tpl'', c.tpl%' then return; end if;
  if position(anchor in def) = 0 then raise exception 'cert_verify has changed: add cls/tpl/by/texts to its answer by hand'; end if;
  execute replace(def, anchor,
    '  res := res || jsonb_build_object(''cls'', c.cls, ''tpl'', c.tpl, ''by'', c.issued_by,' || E'\n' ||
    '    ''texts'', coalesce((select g.texts from public.issued_cert_config g where g.id = 1), ''{}''::jsonb));' || E'\n' || anchor);
end $$;
revoke all on function public.cert_verify(text, text) from public;
grant execute on function public.cert_verify(text, text) to anon, authenticated;
