-- 186: approval in one step for guests who signed up on match.html, and the number in the menu. Invented people only; rolled back at the end.
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
grant execute on function public.test_ok(boolean, text) to authenticated, anon;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000001860' || k)::uuid, k || '186@x', json_build_object('full_name', 'Person ' || k)::jsonb from unnest(array['a1','b1','b2']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000001860a1';
update public.profiles set role = 'guest' where id in ('00000000-0000-0000-0000-0000001860b1', '00000000-0000-0000-0000-0000001860b2');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001860b1', true);
select public.gx_register(p_name => 'Guest Match', p_school => 'School One', p_region => null, p_phone => null, p_match => true);
select public.test_ok(public.gm_home()->>'state' = 'waiting', 'signed up on match.html: waiting');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001860b2', true);
select public.gx_register(p_name => 'Guest Dtm', p_school => 'School Two', p_region => null, p_phone => null);
select public.test_ok(public.menu_counts() = '{}'::jsonb, 'a guest gets no menu numbers');
do $$ begin perform public.gx_admin_set('00000000-0000-0000-0000-0000001860b2', 'approved'); raise exception 'allowed'; exception when others then
  perform public.test_ok(sqlerrm = 'only an admin', 'a guest cannot approve herself'); end $$;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001860a1', true);
select public.gx_admin_set('00000000-0000-0000-0000-0000001860b1', 'approved'), public.gx_admin_set('00000000-0000-0000-0000-0000001860b2', 'approved');
select public.test_ok((select bool_and((x->>'match_on')::boolean = (x->>'full_name' = 'Guest Match') and (x->>'match_asked')::boolean = (x->>'full_name' = 'Guest Match'))
  from jsonb_array_elements(public.gx_admin()->'accounts') x where x->>'full_name' in ('Guest Match', 'Guest Dtm')), 'approval switches the match on only for the one who signed up for it');
-- switched off by hand, then blocked and approved again: stays off
select public.gx_match_set('00000000-0000-0000-0000-0000001860b1', false), public.gx_admin_set('00000000-0000-0000-0000-0000001860b1', 'blocked'), public.gx_admin_set('00000000-0000-0000-0000-0000001860b1', 'approved');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001860b1', true);
select public.test_ok(public.gm_home()->>'state' = 'off', 'a match switched off by hand stays off after block + approve');
reset role;
select public.test_ok((select bool_and(link = 'guests.html') from public.notifications where kind = 'reg_guest'), 'admins are sent to guests.html');
select public.test_ok((select link from public.notifications where kind = 'gx_ok' and user_id = '00000000-0000-0000-0000-0000001860b1' limit 1) = 'match.html', 'the guest is sent to match.html');
rollback;
