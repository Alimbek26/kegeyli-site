-- 177: question bank — reading texts may be up to 6,000 characters (21 Dec 2026, owner's decision).
-- Why: the national certificate language papers have reading texts of 5,000–6,000 characters (a story or a novel extract).
-- With the old limit of 3,000 they had to be split into parts, and a question linked to one part showed the student only that part.
-- Paper booklets already print a text paragraph by paragraph across columns, so a longer text needs no other change.
-- The page (bank.js, text editor) allows the same 6,000. Replaces nothing. Safe to run twice.
alter table public.qb_passages drop constraint if exists qb_passages_body_check;
alter table public.qb_passages add constraint qb_passages_body_check check (char_length(body) between 20 and 6000);
