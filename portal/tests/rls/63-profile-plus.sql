-- 63: profile "About me" extras, Telegram notice settings, another member's profile. Invented people. Rolled back.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000060a1', 'kid60@x', '{"full_name":"Mısalov Bek"}'),
  ('00000000-0000-0000-0000-0000000060a2', 'pal60@x', '{"full_name":"Dostov Ali"}'),
  ('00000000-0000-0000-0000-0000000060a3', 'wait60@x', '{"full_name":"Kútiwshi Nur"}');
update public.profiles set role = 'student', class_name = '9-Y', phone = '+998 90 000 00 60'
 where id in ('00000000-0000-0000-0000-0000000060a1', '00000000-0000-0000-0000-0000000060a2');
update public.profiles set role = 'pending' where id = '00000000-0000-0000-0000-0000000060a3';

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000060a1', true);
select public.update_my_about('Chess, robots', 'Karakalpak, English', 'Study computer science', 'github.com/misal60');
select public.test_ok((select interests = 'Chess, robots' and link_url = 'https://github.com/misal60' from public.profiles where id = '00000000-0000-0000-0000-0000000060a1'),
  'about: saved, link gets https://');
select public.test_fails($$select public.update_my_about('', '', '', 'not a link with spaces')$$, 'about: a broken link is refused');
select public.test_ok(public.set_my_tg_muted(array['community', 'library', 'nonsense', 'community']) = array['community', 'library'],
  'mute: only known groups, no repeats');
reset role;

-- a forum notice is muted for Telegram (still in the bell), a library-free kind is not
insert into public.notifications (user_id, kind, title) values
  ('00000000-0000-0000-0000-0000000060a1', 'blog_comment', 'X'), ('00000000-0000-0000-0000-0000000060a1', 'task_new', 'Y');
select public.test_ok((select tg_sent_at is not null from public.notifications where user_id = '00000000-0000-0000-0000-0000000060a1' and kind = 'blog_comment'),
  'mute: muted group never goes to Telegram');
select public.test_ok((select tg_sent_at is null from public.notifications where user_id = '00000000-0000-0000-0000-0000000060a1' and kind = 'task_new'),
  'mute: other groups still go to Telegram');

-- another member sees the card and about, never phone or settings
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000060a2', true);
select public.test_ok((select (j->>'interests') = 'Chess, robots' and not (j ? 'phone') and not (j ? 'tg_muted')
  from public.member_profile('00000000-0000-0000-0000-0000000060a1') j), 'public: member sees about, not phone or settings');
select public.test_ok(public.member_profile('00000000-0000-0000-0000-0000000060a3') is null, 'public: waiting accounts are not shown');
do $$ begin update public.profiles set interests = 'hacked' where id = '00000000-0000-0000-0000-0000000060a1'; exception when others then null; end $$;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000060a3', true);
select public.test_ok(public.member_profile('00000000-0000-0000-0000-0000000060a1') is null, 'public: a waiting account sees nothing');
reset role;
select public.test_ok((select interests = 'Chess, robots' from public.profiles where id = '00000000-0000-0000-0000-0000000060a1'), 'about: nobody else changed it');
rollback;
