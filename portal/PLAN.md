# School Records Portal — Plan (draft for approval)

Kegeyli District Specialized School · `portal/` · Supabase (free plan, eu-central-1)
Status: **approved 2 Dec 2026**. Phase 0 built; decisions D1–D9 use the suggested defaults until the counselor says otherwise.

---

## 0. What I found in the repository (2 Dec 2026, commit `f4c7ba1`)

| Fact | Why it matters |
|---|---|
| `absence/roster.json`: **383 students in 17 classes**. Every name in the CHSB tests (`results_data.py`, 7 grades, 383 rows) matches a roster name exactly. | The import can be fully automatic. No manual matching is needed for current students. |
| `graduates.py` has **named** graduates for every year (in Cyrillic; the site already converts them to Latin with `latin_name()`), plus institution and field per person. 2024/25 has 40 graduates and 39 names. 2025/26 has 56 graduates and 53 names. | 137 named graduate records + 4 unnamed people stored as aggregate rows. |
| `achieve.py` `OLYMP`: **5 entries**. The participants appear only as free text (e.g. "Artıqbay Saparniyazov (10-klass) hám Ádilbek Jumabaev (11-klass)"), and some entries have no year. | These are imported as competitions. Participants are linked through a short review list that you check. |
| `natcert.py`: 124 national certificates. `achieve.py`: 7 SAT and 16 IELTS results. | These are seeded as **verified** certificates. |
| ⚠️ **Existing rule:** `profiles` → "own profile or staff" lets **every teacher read every profile, including phone numbers**. Likewise `applications` → every teacher can edit every student's applications. | This conflicts with principle 1. I propose to tighten both in `06` (see decision D6). |
| The `certificates` table and file folders are keyed to the **portal login** (`owner_id`, `certificates/<user id>/`). | Records must also work for students who never log in, so they get a `student_id` and a new file folder `records/<student id>/`. |
| PostgreSQL 16, Chrome and Playwright are available in my workspace. | The security tests and the 4-language phone-width screenshots can be run on every phase. |

---

## 1. Data model

**One rule:** `students` is the centre. A login (`profiles`) is *linked* to it through `students.profile_id`. It is never the other way round.

```
academic_years ─┬─ classes ──── teacher_classes ── profiles (teachers)
                │     │
                │  enrollments (history: which class, from–to, why)
                │     │
                └─ students ─── student_private (sensitive, stricter rules)
                      │  └── profiles (optional login link)
      ┌───────────┬───┴───────┬──────────────┬───────────────┬──────────────┐
 attendance   test_results  awards   competition_entries  certificates  applications
   _marks     + subject      │       (+ entry_students)       │             │
              scores         └──────────────┴──── point to ───┘             │
                                                                       graduates ─ career_steps
```

### Core (file `06-records-core.sql`)
| Table | Main columns | Notes |
|---|---|---|
| `academic_years` | `id` ('2026/2027'), `starts_on`, `ends_on`, `is_current` | Exactly one year is current. |
| `classes` | `year_id`, `name` ('9-A'), `grade`, `letter` | Unique per year. Old years stay as history. |
| `teacher_classes` | `profile_id`, `class_id`, `role` (`head` / `subject`) | Decides which classes a teacher can see. Seeded from `heads.py` once the teachers have accounts. |
| `students` | `id`, `student_code`, `full_name`, `search_key` (automatic), `status`, `admission_year`, `admitted_on`, `current_class_id`, `profile_id`, `photo_path` | Status: studying / transferred / graduated / expelled / on_leave. |
| `student_private` | `birth_date`, `phone`, `address`, `guardian1_name/phone/relation`, `guardian2_…`, `previous_school`, `consent_on`, `consent_by` | A **separate table**, because Postgres cannot hide single columns with RLS. Only the admin and the class's head teacher can read it. |
| `enrollments` | `student_id`, `class_id`, `from_date`, `to_date`, `reason` (admitted / promoted / moved / transferred_out / graduated) | Educational history. Nothing is deleted. |
| `audit_log` | `at`, `actor`, `table_name`, `row_id`, `action`, `changed` (JSON: old → new) | Filled automatically by a trigger on every official table. Only the admin can read it, and no one can edit it. |

**Student ID:** `KQM-<admission year>-<4 digits>`, e.g. `KQM-2024-0153`. A database sequence creates it once, and it never changes. Students imported now without a known admission year get the year `2026`. Their real admission year can be filled in later and the code stays the same (see D2).

**Search:** `search_key` is the name in lower case with á ó ú ı ń ǵ → a o u i n g, Cyrillic → Latin, q = k, kh = x, ye = e, so "allamuratov", "Allamuratov" and "Алламуратов" all find the same student. The page filters in the browser (instant for a few thousand students); `records.js` and the database use identical rules, checked by a test on every name on the website.

### Modules
| Module | Tables (SQL file) |
|---|---|
| 9 Attendance (`07`) | `attendance_days` (class, date, marked_by, marked_at) and `attendance_marks` (class, date, student, status **absent / late / excused**, minutes_late, reason, source `teacher` / `parent_request`). Only the exceptions are stored. When a day is marked, everyone not listed was present. This keeps the database small on the free plan. |
| 4–5 Competitions (`08`) | `competitions` (type olympiad / project / sport / arts / debate / other, name, subject, level school / district / region / republic / international, year, date, organizer), `competition_entries` (position participant / 3rd / 2nd / 1st / winner / honourable mention, place_text, score, team_name, certificate_id), `competition_entry_students` (a team = several students, one result). Leaderboards are database **views**, so there is no second copy of the data and nothing can be counted twice. |
| 8 Certificates (`09`) | The existing `certificates` table gets: `student_id`, `score_text` ('7.0', 'B2', '1380'), `score_num`, `expires_on`, `verification` (unverified / verified / rejected), `verified_by`, `verified_at`, `school_cert_code` (links to `/verify/`). `owner_id` becomes "who uploaded it". |
| 3 Academic (`10`) | `test_sessions` (CHSB, grade, date, year), `test_results` (student, class at that time, total %, correct, questions), `test_subject_scores` (subject, %), `awards` (title, kind, date, given_by, optional certificate). |
| 6 Admissions (`11`) | The existing `applications` table gets: `student_ref` (→ students), `degree` (bachelor / foundation / master), `admission_year`, `scholarship` (none / partial / full), `scholarship_amount`, `currency`, `decision_on`, `letter_certificate_id`. The status list keeps its values and adds `enrolled` and `withdrawn`. |
| 7 Graduates (`12`) | `institutions` (seeded from `INST`: 4-language names, city, kind), `graduates` (student link if any, name in Latin and Cyrillic, year, class, institution, field, city, country, show_publicly), `graduate_cohorts` (year, total, placed: the aggregate rows), `career_steps` (study / job / further study / military / other, organisation, role, city, from–to, `approved`). |

Every SQL file follows the same rules: `create … if not exists`, `drop policy if exists` before `create policy`, and `on conflict do nothing`. It is safe to run twice and never drops data.

---

## 2. Who can see what (Row Level Security)

| | Admin | Head teacher of the class | Other teachers | Student (own record) | Pending / blocked |
|---|---|---|---|---|---|
| Student basic card (name, class, code, status, photo) | all | ✔ | read only: the **search list** for picking participants (see D5) | own | nothing |
| Sensitive fields (`student_private`) | ✔ | ✔ (own class) | ✘ | ✘ (see D4) | nothing |
| Attendance | all | mark and read own class | read only for the classes they teach | own, read-only | nothing |
| Test results, awards | all | own class | classes they teach | own | nothing |
| Competition results | all | read | add; edit only what they added | own | nothing |
| Certificates | all | read and verify own class | verify if they teach the student | own; upload; **cannot** set "verified" | nothing |
| Applications | all | read own class | ✘ (counselor = admin) | own | nothing |
| Graduates and career | all | read | read | ✘ | nothing |
| Audit log | read | ✘ | ✘ | ✘ | ✘ |

- Files: `records/<student id>/…` in the private `portal` bucket. Reading follows the same rules as the record the file belongs to, and files open only through **signed URLs** that expire after 10 minutes.
- Exports leave out `student_private` unless the admin ticks **"include personal data"**. That tick is written to the audit log.
- Parents (optional, later): a `parent` role plus a `guardian_links` table, so a parent sees only their own child. The tables are designed with this in mind but it is not built in the first phases.
- **Tests** (`portal/tests/rls/*.sql`): a local Postgres with stand-ins for `auth.uid()` and `storage`. Each rule gets one test that should succeed and one that must fail. Examples: a student cannot read another student, a teacher cannot edit another class, pending accounts see zero rows, a student cannot mark their own certificate verified, a teacher cannot read the audit log. The tests run with one command: `portal/tests/run.sh`.

---

## 3. Pages

All pages are plain HTML + JS. Icons and scripts stay in `.js` files because of `slim.py`. Each page can be turned off with a new `FEATURES` switch.

| Page | What it does | FEATURES |
|---|---|---|
| `students.html` | Searchable list with filters (class, year, status, admission year) and sortable columns. On a phone it shows cards. Bulk actions: move to class, mark graduated. CSV / Excel import of new admissions, with a preview before saving. Admin-only **New academic year** wizard. | `students` |
| `student.html?id=…` | Profile hub with tabs: Overview, Achievements, Competitions, Admissions, Certificates, Attendance, and a **Report** button. Students open their own record here. | `students` |
| `attendance.html` | Pick a class (the head teacher's class is preselected). Everyone starts as present; one tap cycles absent → late → excused. One **Save** button. Built to take under 30 seconds on a phone. Second tab: monthly report, with 5+ absences shown in red. | `attendance` |
| `competitions.html` | List and add results, with team entries. Leaderboards: top students and top classes by year and level, plus a medal table by subject. | `competitions` |
| `admin.html` (new tab) | Certificate verification queue, audit log viewer. | `certificates` |
| `dashboard.html` / `admin.html` | The existing application tracker is extended for module 6. | `applications` (already exists) |
| `graduates.html` | Graduates by year, career timelines, placement statistics. | `graduates` |
| `reports.html` | Report builder: student / class / subject / year / level. Includes ready-made **CIS / Cognia evidence** reports. | `reports` |

New shared files: `records.js` (search normalisation, student picker, signed-URL helper, CSV parsing), `xlsx.js` (a small **home-made** Excel writer, about 150 lines, no library, loaded only when someone clicks Export), `print.css` (PDF reports).

**PDF without a server:** reports open as a print-ready page with the school's round seal logo, A4 margins and the chosen language. "Save as PDF" in the phone's or computer's print dialog creates the file. This needs no library, and Karakalpak letters always display correctly.

**Charts (module 3):** small hand-drawn SVG lines in `records.js`, with no chart library. Each chart shows the student's line, the class average and the school average.

---

## 4. Import plan (`_src/portal_import/`)

Each script only **reads** the website files and writes a `.sql` file to `_src/portal_import/out/`. You paste that file into the Supabase SQL Editor. Every insert uses `on conflict do nothing`, so running a script twice is harmless. No secret key is used anywhere.

| Script | Reads | Creates | Matching |
|---|---|---|---|
| `01_classes_students.py` | `roster.json`, `heads.py`, `config.js` CLASSES | year 2026/2027, 17 classes, 383 students, enrollments | automatic (class + name) |
| `02_chsb.py` | `results_data.py` TESTS | 7 test sessions, 383 results, subject scores | automatic (class + name, all 383 match) |
| `03_competitions.py` | `achieve.py` OLYMP | 5 competitions + entries | prints `review_olympiad.csv` → you confirm which student is which (graduates go to module 7) |
| `04_certificates.py` | `natcert.py`, `achieve.py` SAT / IELTS | ~147 certificates, marked verified | by name; any that cannot be matched are listed for you |
| `05_graduates.py` | `graduates.py`, `alumni.py` | institutions, 137 graduates, 4 aggregate rows, published stories as the first career step | automatic (`latin_name()`) |
| `run_all.sh` | — | runs everything, prints counts | — |

The attendance-bot rosters (`absence/roster.json`) continue to be generated as before. Later, the portal becomes the source and the roster file is produced from it, so there is only one class list. That switch happens only once you're happy with the portal.

---

## 5. Parent absence requests → "excused" (module 9)

**Recommended (simplest safe option):** a daily Apps Script trigger, plus an extra call each time a request is approved, sends **approved** requests to one Supabase function, `sync_absence_requests(token, rows)`.
- The function can only **add excused marks**. It cannot read anything.
- The `token` is a random password. It is stored only in Supabase (a table no one can read) and in the Apps Script *Script Properties*. It is never in GitHub.
- Requests are matched by class + student name, with the same search normalisation. Anything that doesn't match shows up for the class teacher as "unmatched request".
- About 25 lines of new Apps Script code in `AbsBot.gs`. You paste it once.

Rejected alternative: the portal reading straight from the Apps Script web app. That would need a public endpoint listing children's absence reasons, which is a privacy risk.

Teacher arrival / leaving times (`@kegeyliqm_qatnas_bot`) are **not** moved into the portal. They stay as they are.

---

## 6. Phases

Each phase delivers: a SQL file to run, the import `.sql` if any, a list of what changed, a **5-step manual test**, and a short plain-language summary.

| # | Phase | Contents |
|---|---|---|
| 0 | Foundations + **Student database (1)** | `06`, test harness, import 01, `students.html`, new-year wizard |
| 1 | **Student profiles (2)** | `student.html`, sensitive-fields panel, consent fields, photo reuse |
| 2 | **Attendance (9)** | `07`, `attendance.html`, monthly report, Apps Script sync |
| 3 | **Olympiads + competitions (4–5)** | `08`, import 03, leaderboards |
| 4 | **Certificates (8)** | `09`, import 04, verification queue, `/verify/` links |
| 5 | **Academic achievements (3)** | `10`, import 02, charts, badges, awards |
| 6 | **Admissions (6)** | `11`, application tracker turned back on, flows into graduates |
| 7 | **Graduates (7)** | `12`, import 05, career timelines, statistics |
| 8 | **Reports (10)** | `reports.html`, PDF and Excel, CIS / Cognia pack |
| 9 | Wrap-up | `portal/README.md` (features on / off, add a class, new year, **backup**: the free plan doesn't give you backups you can download, so the admin gets a "Download everything" button (one Excel file, all tables) to press weekly) |

Phase 0 changes nothing visible on the public website.

---

## 7. Decisions I need from you

| # | Question | My suggestion |
|---|---|---|
| D1 | "Excellent" badge threshold | **≥ 86 %** (the usual Uzbek "5" band), plus a "good" band at 71–85 % |
| D2 | Student ID format | `KQM-2026-0001`. Current students get 2026 because their admission year is not known yet. The code never changes. |
| D3 | Consent text before storing personal documents | I draft it in 4 languages; **the director approves it** before personal fields and the file uploads are switched on. Until then those fields stay hidden. |
| D4 | Can students see their **own** sensitive fields (DOB, address)? | Yes, read-only. Corrections go through the class teacher. |
| D5 | Can every teacher see the **basic** student list (name, class, code), so olympiad coaches can pick participants from other classes? | Yes, basic card only; nothing sensitive, no attendance |
| D6 | Tighten the existing rules: teachers stop seeing all profiles' phone numbers, and stop editing all applications | Yes, in `06`. Teachers who approve accounts today keep that ability through a safe function. |
| D7 | Who approves graduates' own career updates? | Admin (you) |
| D8 | Should the 2025/26 attendance and test history start from now, or should old paper records be entered too? | From now; CHSB already covers this year |
| D9 | Do we add **parent logins** later? | Design for it now, build after phase 8 |

**Karakalpak wording:** I'll mark every new Karakalpak label I'm not sure about with `// CHECK-KAA` in `i18n.js` and list them at the end of each phase.

---

## 8. One practical note

This session could **read** the repository but was **refused permission to push** to it. To publish phases, either grant push access (attach the repository with write access in a Claude Code session), or I give you the changed files at the end of each phase and you commit them on GitHub.
