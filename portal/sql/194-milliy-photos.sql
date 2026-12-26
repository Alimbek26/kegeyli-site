-- =====================================================================
-- Kegeyli portal · 194: Milliy dástúr: a small photo of each programme student (26 Dec 2026)
-- Run after 192. Safe to run again. Changes no row. Who may see it = the rule of md_students (admins only).
-- photo = a square JPEG of 240 px made in the browser (no place or camera data left in it), kept in the row itself: it never gets an address of its own.
-- The parents' permission is needed before a photo is added (the owner has it for the present students, 26 Dec 2026).
-- =====================================================================
alter table public.md_students add column if not exists photo text;
alter table public.md_students drop constraint if exists md_students_photo_ok;
alter table public.md_students add constraint md_students_photo_ok check (photo ~ '^data:image/jpeg;base64,[A-Za-z0-9+/]+=*$' and char_length(photo) <= 60000);
