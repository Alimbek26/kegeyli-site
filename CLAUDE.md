# Notes for Claude: Kegeyli rayonı qánigelestirilgen mektebi (kegeyliqm.uz)

## The owner
A school counsellor, not a full-time developer. Explain in plain words, work in small steps, ask before changing
the database schema or deleting data. Never commit secrets. Keep CHANGELOG.md up to date (with "how to check").

## How the project fits together
- **Website**: static pages in 4 languages (kaa default, en, uz, ru), built by `_src/build.py` on GitHub
  Actions (`.github/workflows/build.yml`) and published on GitHub Pages. Built pages are not in git (`.gitignore`).
  Rebuilds on every push to main, nightly at 00:05 and Fridays.
- **Portal** (`portal/`): plain HTML/JS pages talking straight to Supabase (project giktgjvhfsijthmogjna) with
  the public key; rules live in the database (RLS), in `portal/sql/NN-*.sql`, run by hand in the Supabase
  SQL Editor, each file safe to run twice. Edge Functions: `portal/functions/files` (Cloudflare R2 uploads and
  signed downloads) and `portal/functions/notify` (Telegram bot for portal notifications).
- **Certificates**: one public function `cert_matrix()` feeds the website (certificates/, certificates/groups/,
  student and teacher profiles, SAT club, home wall). Colour rules are shared in `portal/cert-core.js`
  (also inlined into the website build). Browser keeps cert_matrix for 2 minutes (`cmGet` in `_src/certmatrix.py`).
- **Absences**: Google Apps Script + Sheet (`_src/certs/Absence.gs`, `AbsBot.gs`), parents' form `absence/`,
  staff desk `absence-desk/` (own username/password).
- **Teacher check-in bot** (@kegeyliqm_qatnas_bot): separate Apps Script, not in this repo; the website reads its
  public `?view=today|month` endpoint and matches teachers by the name list in `_src/attendance.py`.
- **Student QR attendance bot** (grades 9–11): not in this repo.

## Conventions and traps
- Dates: school time zone is Asia/Tashkent (UTC+5). In portal JS use `localDay()`, never `toISOString()` for "today".
- Every label in 4 languages via `L(kaa, en, uz, ru)`; portal labels in `portal/*-i18n.js`, check names don't
  clash with `portal/i18n.js` (e.g. `sp_*` is the student page).
- CSS class names have collided before (`cm-bar`): give new styles their own prefix.
- Bump the `?v=` version on changed portal scripts in the HTML, or phones keep the old file.
- The repository is public: tests use invented names only.
- `cert_plans` / `cert_tracks` have column grants: use plain insert/update, not upsert.
- `"/"` already opens the portal-wide search (config.js).

## Tests
- `sh portal/tests/run.sh`: all SQL twice on local Postgres + security tests.
- `python3 portal/tests/ui/check_pages.py`, `check_tasks.py`, `check_certs.py`: pages in headless Chrome with
  `fake-supabase.js` (set `CHROME=/usr/bin/google-chrome` if Playwright's own browser is missing).
