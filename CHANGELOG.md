# Changelog

Newest first. Each entry: what changed, and how to check it yourself.

## 2026-12-08: Certificate tracker: shareable links, saved views, exam dates and notes in cells
- **The address keeps the view.** Class, filters, subject, status and sort are in the page address, so a copied
  link opens exactly the same view (a link wins over what the device remembers). *Check:* turn on a filter,
  press "Copy link", open it in another browser.
- **Saved views.** "Save this view" gives the current view a name; it appears as a gold chip for one-tap access
  (up to 12, on this device; × removes it). *Check:* choose 11-A + "No certificate", save, reload.
- **Exam date in the cell.** Registered cells show the date (✓ 20.12) instead of only ✓.
- **Teacher notes are visible.** A cell with a note has a small corner mark; hovering shows the note.

## 2026-12-08: Certificate tracker: totals, keyboard, remembered filters
- **Totals row** under the table: per subject, how many have a valid certificate, how many of those who need it
  have it, and how many are preparing (+N). Counts everyone shown, not only the first 150. Click a total to sort
  by that subject. *Check:* scroll to the bottom of any class.
- **Arrow keys** move between cells, Enter opens one. *Check:* click a cell, close it, then use the arrows.
- **Previous / next in the student panel**: ‹ › buttons and the ← → keys go through the list without closing it,
  with the position (e.g. 3/18). *Check:* open a student's panel and press →.
- **Filters are remembered** on this device (like the sort). *Check:* turn on "No certificate", reload the page.

## 2026-12-08: Certificate tracker: student panel, undo, phone cards
- **Student panel.** Click a student's name in Sertifikat baqlawı: a side panel shows the field and required
  certificates, all 12 subjects, every certificate (number, dates, file, edit, delete), groups, the next exam,
  and buttons to add a certificate or change the field. It has its own link to send to a colleague.
  *Check:* open the tracker, click any name, press Esc to close.
- **Undo.** After a quick status change (right-click a cell) or a bulk change (set field, status or teacher for
  selected students), an Undo bar appears for 12 seconds. *Check:* right-click a red cell → Preparing → Undo.
- **Phones.** Under 700 px each student is a card with subject tiles; "not needed" tiles are hidden and the page
  no longer scrolls sideways. *Check:* open the tracker on a phone.
- **Import.** Choosing "Search by name…" for a student now shows a search box with every student's name and
  class, instead of the browser's pop-up. *Check:* Import tab → a row's student list → "Search by name…".
- Test: `python3 portal/tests/ui/check_certs.py` (13 checks, invented data).

## 2026-12-08: Certificate suite (PR #51)
Import of PDFs and Excel, Data check, Report, group attendance and mock tests, dashboard cards, daily
reminders and Telegram messages (`portal/sql/33-cert-suite.sql`), home page "New certificates" wall.
