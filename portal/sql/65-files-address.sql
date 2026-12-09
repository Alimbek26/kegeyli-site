-- 65: public file addresses: files.kegeyliqm.uz → the R2 bucket's own public address (Dec 2026).
-- files.kegeyliqm.uz was never created (the domain's DNS is at ahost.uz, and R2 custom domains need the domain on
-- Cloudflare), so every library cover, blog picture and certificate stamp photo saved with that address showed as broken.
-- This rewrites the saved addresses to the bucket's public address. The files themselves are not touched.
-- Also set the Edge Function secret R2_PUBLIC_URL to the same address, so new uploads get it too.
-- Safe to run twice (the second run finds nothing to change).
-- To go back later (after moving the DNS to Cloudflare and connecting files.kegeyliqm.uz to kegeyli-public):
-- run this file with the two addresses swapped and set R2_PUBLIC_URL back.

do $$
declare
  old_url constant text := 'https://files.kegeyliqm.uz/';
  new_url constant text := 'https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/';
  n int;
begin
  if to_regclass('public.library_books') is not null then
    update public.library_books set cover_url = replace(cover_url, old_url, new_url) where cover_url like old_url || '%';
    get diagnostics n = row_count; raise notice 'library_books.cover_url: % changed', n;
  end if;
  if to_regclass('public.blog_posts') is not null then
    -- reviewer flag: without it blog_guard would send an edited published post back for approval
    perform set_config('blog.review', '1', true);
    update public.blog_posts set cover_url = replace(cover_url, old_url, new_url) where cover_url like old_url || '%';
    get diagnostics n = row_count; raise notice 'blog_posts.cover_url: % changed', n;
    update public.blog_posts set body = replace(body, old_url, new_url) where body like '%' || old_url || '%';
    get diagnostics n = row_count; raise notice 'blog_posts.body: % changed', n;
    perform set_config('blog.review', '', true);
  end if;
  if to_regclass('public.issued_certs') is not null then
    update public.issued_certs set photo = replace(photo, old_url, new_url) where photo like old_url || '%';
    get diagnostics n = row_count; raise notice 'issued_certs.photo: % changed', n;
  end if;
end $$;
