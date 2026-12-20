# Notes for Claude: Kegeyli rayonı qánigelestirilgen mektebi (kegeyliqm.uz)

## The owner
A school counsellor, not a full-time developer. Explain in plain words, work in small steps, ask before changing
the database schema or deleting data. Never commit secrets. Keep CHANGELOG.md up to date (with "how to check").

## Find your way with the code map (graphify)
This repository is big (650+ files), so read the map before searching files. It saves tokens in every Claude account.
- If `graphify-out/GRAPH_REPORT.md` is missing, or its "Built from commit" is not `git rev-parse HEAD`, run
  `graphify update .` first (code only, no AI, no tokens, about 30 s). Not installed: `pip install "graphifyy[sql]"`.
- Read `graphify-out/GRAPH_REPORT.md` first; ask the graph with `graphify explain "name"` or `graphify path "A" "B"`,
  then open only the files it points to. The sections below remain the source of truth for rules and traps.
- `graphify-out/` is never committed: `.gitignore` already leaves it out, and the build would publish it on the website.

## How the project fits together
- **Website**: static pages in 4 languages (kaa default, en, uz, ru), built by `_src/build.py` on GitHub
  Actions (`.github/workflows/build.yml`) and published on GitHub Pages. Built pages are not in git (`.gitignore`).
  Rebuilds on every push to main, nightly at 00:05 and Fridays.
- **Portal** (`portal/`): plain HTML/JS pages talking straight to Supabase (project giktgjvhfsijthmogjna) with
  the public key; rules live in the database (RLS), in `portal/sql/NN-*.sql`, run by hand in the Supabase
  SQL Editor, each file safe to run twice. Edge Functions: `portal/functions/files` (Cloudflare R2 uploads and
  signed downloads; folder `student-docs` is admin-only, rows in `student_documents`, sql/35; a new table or column it reads needs a grant to `service_role`, see sql/108) and `portal/functions/notify` (Telegram bot for portal notifications; the check-in bot owns the bot's webhook and forwards `/start <code>` with header `X-Portal-Forward-Key` = `cron_secrets.tg_forward`, so never set the webhook from here; deploy from this file only). Since sql/34 a pg_cron job
  `notify-flush` calls notify every 10 min 07:00–21:59 Tashkent, with header X-Notify-Cron = `cron_secrets.notify`.
- **Portal menu**: pages in `navHtml`/`teacherNav` (config.js), what does not fit goes into "More" (`fitNav`), phones get the "Menu" sheet
  (`renderTabbar`). Both long menus are grouped by `NAV_GROUPS` (labels `nav_g_*`): add every new portal page to one group.
  From 1100 px the bar is replaced by the left sidebar `renderSide()` (built from the same #nav links; styles `sd-`; open groups in localStorage `kq-side`).
  Groups (Dec 2026 round 2): `nav_g_work` (staff work) / `nav_g_office` (office papers) / `nav_g_manage` / `nav_g_apps` (phone apps = `APP_LINKS`); each group has a colour `[data-g="nav_g_*"]` in style.css (`.sd-gi` tile). Favourites: star `.sd-fav` in the sidebar, localStorage `kq-fav-<role>` (`navFavs`), added to the pinned pages.
  Parents page `portal/parents.html`/`parents.js` (staff; uses `PARCL` from parent-staff.js). Page use: `pageUse()` in config.js → `pu_hit` (`portal/sql/148-page-use.sql`, role + number only) → Admin tab `#use` (`portal/admin-use.js`, `AUS`, labels `au_*`). Every portal page registers `sw.js` (config.js).
  Each role's everyday pages = `NAV_PIN` (put first by `pinFirst`, also in the bar and tab bar); two pages of one job share a line via `NAV_PAIRS`.
  Dashboard top (Dec 2026): `#waitCard` = the menu numbers as one list (`waitCard` in dashboard.js, event `kq-menu-n` from `menuCounts`), `#ngCard` new grades (`dash-grades.js`, `NGR`), then today/homework; sidebar search box `.sd-search` opens `gsOpen()`.
  Numbers of waiting work: `menu_counts()` (`portal/sql/95-menu-counts.sql`, staff only, each count copies the rule of its page: change both) →
  `menuCounts()` in config.js (`MENU_AT` page → key; `MENU_WORK` = functions after which the numbers are read again; sessionStorage `kq-mn`).
- **Login / registration / password recovery**: `index.html`+`login.js`, `register.html`+`register.js`,
  `forgot.html`+`forgot.js` (sends the link), `reset.html`+`reset.js` (link lands here, PASSWORD_RECOVERY), shared helpers
  `auth-tools.js` (prefix `pr`, labels `pr_*` in i18n.js). Email links use `prUrl()`; they only work for addresses in
  Supabase Redirect URLs (`https://kegeyliqm.uz/portal/**`). Emails need custom SMTP; texts in `portal/email-templates/`.
  Emails go through Resend (SMTP smtp.resend.com, sender portal@kegeyliqm.uz, domain verified with DNS records at ahost.uz).
  Part 2 (`portal/sql/56-registration-plus.sql`): students pick their name from `reg_class_students(class)` (free records
  only); `handle_new_user` takes metadata `student_id` → record name + link (`reg_pick_ok`/`reg_link_pick`). Google
  sign-in (`prMountGoogle`, switch `PR_GOOGLE_ON`) creates a pending profile with no `requested_role`; dashboard.js
  `finishReg` asks role/class/name once → `reg_complete()`. Admin reset: Edge Function `portal/functions/admin-users`
  (`reset` → temporary password, user_metadata `pw_temp`, `admin_end_sessions`); login.js/dashboard.js send `pw_temp`
  accounts to reset.html, which clears the flag.
  "Confirm email" is ON in Supabase. `portal/sql/57-registration-confirm.sql`: records are joined only to confirmed accounts
  (`reg_is_confirmed`; `handle_new_user` links at once only if `email_confirmed_at` is set; `profiles_auto_link` skips
  unconfirmed; trigger `reg_on_confirm` on auth.users links the picked `student_id` / name match when the email is confirmed).
  `portal/sql/58-registration-admin.sql`: `admin_accounts()` (admin: email/confirmed/provider/last login → badges + resend in
  admin.js `loadAccounts`), `reg_after_join()` notices `reg_teacher`/`reg_conflict`/`reg_unlinked` (called from
  `reg_on_confirm` and `reg_complete`), `admin_stale_unconfirmed()` (service_role) → admin-users action `cleanup`
  (dry run first, admin button only). Dashboard `welcomeCard` (localStorage `kq-welcome-<id>`); phone `prMountPhone`.
  `portal/sql/59-registration-code.sql`: school join code in `reg_settings` (value only in the database, never in git);
  `reg_code_ok`/`reg_check_code`, `reg_class_students(class, code)`, `reg_complete(..., p_code)`; metadata `join_code`;
  page helper `prMountCode` (an empty code is asked about once, never at page start: wrong questions count per internet address; no code set → the box disappears). Re-running 56/58 brings back the old overloads: run 59 again after them.
  `portal/sql/60-teacher-email-approve.sql`: `staff_emails` (copy of `_src/emails.py`), `reg_after_join` approves a
  pending teacher whose confirmed e-mail is listed and joins the teachers row; re-run when emails.py changes.
  `portal/sql/61-registration-graduates.sql`: graduates register with class value `G<year>` (`reg_class_ok`, `reg_grad_years`,
  `reg_pick_ok`/`reg_class_students` understand it; page helper `prAddGradYears`); `reg_code_try` = guessing limit
  (10 wrong / 10 min per hashed address, table `reg_code_tries`); `reg_get_code` for the Admin → People code card.
  Apple sign-in: same box as Google (`prMountGoogle`), button `.pr-apple` shown only if `/auth/v1/settings` says
  `external.apple` (`prAppleEnabled`, sessionStorage `kq-apple-on`); Apple's client secret in Supabase expires every 6 months.
  Telegram: custom OIDC provider `custom:telegram` (button `.pr-telegram`, switch `PR_TELEGRAM_ON` 'auto'|true|false), no email;
  `portal/sql/62-registration-telegram.sql` `reg_verified()`: any non-email provider counts as confirmed (badge, linking, cleanup).
  Settings are read once per tab by `prProviders()` (sessionStorage `kq-auth-ext`).
- **Who has joined** (16 Dec 2026, no SQL): `admin.html#join`, admins only: `portal/admin-join.js` (`AJN`, loaded BEFORE admin.js, opened by
  `showTab`), labels `admin-join-i18n.js` (prefix `aj_`; `aj_tab` is in i18n.js), styles `admin-join.css` (prefix `aj-`, second half = paper). "Joined" =
  `students.profile_id` / `teachers.profile_id` set. Printed sheets are always Karakalpak (`SHEET`) and need a join code. Test `portal/tests/ui/check_admin_join.py`.
- **Profile page** (`profile.html`/`profile.js`, labels `profile-i18n.js` prefix `pf_`, styles `pf-` in community.css; also loads
  uni-i18n.js and auth-tools.js): tabs profile / record (students) / certificates / notify / security. `portal/sql/63-profile-plus.sql`:
  profiles.interests/languages/goal/link_url (via `update_my_about`), `tg_muted` (via `set_my_tg_muted`; trigger
  `notifications_tg_mute` + `notify_group(kind)` map kinds → groups; a new notice kind prefix must be added there),
  other people via `member_profile(id)` (falls back to `member_cards`). Telegram connect copied from tasks.js (`notifyApi`).
- **Certificates**: one public function `cert_matrix()` feeds the website (certificates/, certificates/groups/,
  student and teacher profiles, SAT club, home wall). Colour rules are shared in `portal/cert-core.js`
  (also inlined into the website build). DTM point rules (93/63/11, 65 rule for 1st/2nd subject, any certificate = full 11 for compulsory, B1 = 75 %) are only in
  `portal/dtm-core.js` (`RULES`); check them each spring when the new admission rules come out. Browser keeps cert_matrix for 2 minutes (`cmGet` in `_src/certmatrix.py`).
- **Certificate desk PDF**: `_src/certs/pdftext.js` (`CERTPDF`) writes real text over a picture of the frame; `desk.js` `pdfBytes()` falls back to
  `picturePdf()` (jsPDF) when it throws. Deleting cancelled certificates: `portal/sql/74-cert-delete.sql` (`cert_desk` wraps `cert_desk_core`;
  re-run 74 after 29). `portal/sql/76-cert-stamp-request.sql`: action `request` (teacher: "stamped, please confirm" → notice `cert_stamp_request`,
  column `stamp_req_at`); 76 replaces the wrapper from 74, so re-run 76 after 74. Standard designs shown first: `STD` in desk.js. The check page verify/ (`_src/certverify.py`) draws the certificate in a shadow root with
  `CERT.fromRegister`; it needs `portal/sql/75-cert-verify-preview.sql` (re-run after 29). Register book: `printBook` in desk.js.
- **Universities tab** (`portal/certs-uni.js`, `uni-core.js`): data `portal/data/uni-<year>.json` made by
  `python3 _src/unis.py <pass-scores.csv>` from the official data.egov.uz dataset 4-007-0006 (download csv) and
  `_src/data/fanlar-majmuasi-<year>.json` (from the agency's "Fanlar majmuasi" PDF). Refresh each August after the
  admission results; update `OT_YEAR` in certs-uni.js. Don't take data from oliygoh.uz (terms forbid scripts).
- **University tracker** (`portal/universities.js`, labels `uni-i18n.js` prefix `un_`, styles `un-`; sql/27): tab `#start` = 11th grade without an
  application (`notStarted()`; staff read all pupils but applications only of the own class, so it is limited to `HEADS`), tab `#unis` = details per
  university (`portal/sql/96-university-info.sql`, admins write, `hasInfo()` = columns exist). Document lists: `universities.docs` → `CHECK_UZ`
  (`isUz(country)`) → `CHECK_DEFAULT`, chosen in `checkTpl()`. Tab `#find` (everybody who counsels + students; `viewFind`, `findMatch` = yes | no | unknown,
  labels `un_f_*`/`un_sj_*`/`un_lg_*`/`un_co_*`) reads the columns of `portal/sql/97-university-finder.sql` (`hasFind()`; subject and language ids are in its checks AND in
  universities.js; 97 replaces `uni_info_guard()`: re-run 97 after 96). Never fill a deadline or `info_checked_on` without opening the official page. More universities = a new numbered SQL file with rows only (model: `98-more-universities.sql`, `99-…-2.sql`, `100-…-3.sql`); a new country needs `COUNTRY_IDS` + `un_co_*`; our pupils have 11 school years, so say in the note when 12 are asked. Test `check_uni_finder.py`. Addresses `#s<uuid>` / `#a<id>` are matched exactly: tab names may start with s or a.
- **Recommendation letters**: portal `letters.html`/`letters.js` (labels `letters-i18n.js`, prefix `lt_`; styles `letters.css`,
  prefix `lt-`), database `uni_letters` from sql/27 extended by `portal/sql/45-letters.sql` (brag sheet, application_ids,
  number `KQM-RL-YYYY-NNNN`, 12-sign `verify_code`, `file_sha256`, withdraw). File, code and withdrawn change only through
  `letter_issue` → `letter_attach` / `letter_revoke` (flag `kqm.letter_fn`); an issued letter cannot be deleted.
  The page stamps the PDF in the browser (pdf-lib, `stampLetter`, QR from `qr.js`) and saves the SHA-256 of exactly the
  uploaded bytes. Public check `letter_verify()` → website `_src/letterverify.py` (verify/letter/, prefix `lv-`; build
  alias `LTV` because `LV` is taken). Reminders `uni_letter_reminders()` (pg_cron `letter-reminders`). universities.html#letters redirects.
  Part 2 (`portal/sql/51-letters-plus.sql`): `uni_letters.kind` (teacher | counselor | transcript | school_report), drafts in
  `uni_letter_drafts` (writer + counsellor only, via `letter_can_id()`; never columns of uni_letters, students read those),
  `letter_signatures` (own only), `letter_teacher_load()`. Writer + PDFs in `portal/letters-docs.js` (`LD`: letterhead,
  transcript GPA same as abroad/gpa/, school report; pdf-lib + fontkit + `files/fonts/liberation-serif/`, OFL). Report tab in letters.js.
  Part 3 (no SQL): `portal/letters-batch.js` (`LB`, loaded after letters.js): `fromExcel` (class grades → transcript drafts +
  optional PDFs; CSV read as UTF-8 text), `bundle` (issued documents of a student → one PDF with contents page; R2 files
  fetched through signedUrl), `ics` (deadlines). Documents in en/uz/ru: `TXT`/`SUBJ` in letters-docs.js, `lang` kept in the draft.
  Student page card: student.js `SLET` (labels `sp_lt_*` in students-i18n.js, styles `sp-lt-` in records.css).
  Mistake check (Dec 2026, no SQL): `portal/letters-check.js` (`LMC`, loaded BEFORE letters-docs.js; labels `lt_mc_*`, styles `lt-mc-`):
  `LMC.check()` is plain JS (no page, tested in Node) and runs in `openWriter` before the PDF of a teacher/counsellor letter;
  red = a student or university from the writer's other letters (`checkCtx` in letters.js), amber = the rest. It never blocks.
  Uploaded PDFs: `startStamp` reads the text with `LMC.pdfText` (pdf.js, same version as certs-import.js) and checks with
  `pdf: true` BEFORE `letter_issue`; a PDF without text only gets a note (`lt_mc_unread`); `opts.checked` skips writer-made PDFs.
  Autosave (Dec 2026, no SQL, in `openWriter`): `snap()` compares the form with the last saved state; `touched` → spare copy in
  localStorage `lt-draft-<letter>-<user>` after 0.4 s and `save()` after 2.5 s; `leave()` (✕ / Esc) saves first and asks only
  when that fails; an older spare copy is offered (`_spare` reopens the writer with it), never applied by itself. Labels `lt_as_*`.
- **Students page** (`students.js`, labels `students-i18n.js`, prefixes `sx_` list / `sd_` documents): status tabs,
  summary tiles, graduates view. A graduate's year/class/now are read from `students.left_on` and `left_reason`, written
  as `11A klass, 2025-jılı pitkergen; klass basshısı X; házir: oqıwda` (keep this format); the university result comes
  from `uni_applications` (stage + scholarship_note Grant/Kontrakt/Kvota). Documents: `student-docs.js` (student page),
  PDF shrinking shared in `pdf-compress.js`.
- **Blog**: portal `blog.html`/`blog.js` (labels `blog-i18n.js`, prefix `bl_`/`bl-`), database `portal/sql/37-blog.sql`
  (approve with `blog_review()`, website reads `blog_public_list()`/`blog_public_post()`, likes `blog_like()`, comments
  `blog_comment()`), website page `_src/blog.py` (blog/, third card of the home page news section `#blHome`). Markdown → HTML only through `portal/blog-core.js`
  (shared, escapes everything; keep it that way). Pictures: files function purpose `blog` (public, pictures only, 8 MB).
  `portal/sql/39-blog-instant.sql`: `blog_settings.instant` (admin switch, default on) publishes sent posts at once
  (trigger `blog_publish_now`, runs after `blog_guard`); `blog_new` notices. rls/37 switches it off for its checks.
- **Articles** (professional guides, apart from the blog): portal `articles.html`/`articles.js` (labels `articles-i18n.js`, prefix `ax_`;
  styles `articles.css`, prefix `ax-`, editor reuses blog.css `bl-*` and blog labels `bl_t_*`), database `portal/sql/66-articles.sql`.
  Writers = staff + `article_writers` (`art_can_write()`); only the admin approves (`art_review`). Website page `_src/articles.py`
  (articles/, prefix `ax-`, build alias `ART`) reads `art_public_list()`/`art_public_get()`, votes `art_vote()`. Translations inserted in one transaction share
  `published_at` + category; the list shows one of them (`oneLang`). Topics + audiences
  in `portal/articles-core.js` (`ART`, shared, also inlined into the website); category ids must match the check in sql/66.
- **Counsellor course**: `_src/course.py` (build alias `CRS`, prefix `ks-`, also reuses curricula `cu*` styles): hub `course/`
  (`LESSONS` list; lesson 1.1 is `curricula/`, which shows `course_badge()`), lesson 1.2 `course/admissions/` (`lesson()`). Lesson 1.4 `course/sop-case/` is its own file `_src/coursesop.py` (`SOP.page`, prefix `k4-`; requirements checked Dec 2026 — check each spring). Lesson comments need keys like `YYYY-MM-DD-name` (check on `news_comments.post`). Practice tests on the hub: `CQ.practice()` (tabs per lesson + mixed) from `LESSON` + `PRACTICE` in coursequiz_data.py; a new lesson gets a `PRACTICE[n]` list too.
  Course style (Dec 2026): `_src/coursequiz.py` (prefix `cq-`, questions in `coursequiz_data.py`): 5-question check at the end of each
  lesson (`CQ.block`), progress on the hub (localStorage `kqm_course_v1`, a lesson counts with 4/5), Module 1 test `course/test/`
  (15 questions, pass 12). A pass is saved with anon `course_result_save()` (`portal/sql/67-course-certs.sql`, table `course_results`,
  kind `module`). The certificate is only for the WHOLE course: `course_settings` (modules list + `complete`, changed with
  `course_set()`); when complete, the page offers `course_cert_request()` (needs a saved pass of every module) → notice
  `cert_course_request` → certificate desk box `_src/certs/courseq.js` (`DESK_HOOK.fill` fills the "course" template; saving marks
  the request issued). Adding a module: questions + test page with module id `m2` + `course_set(array['m1','m2'], false)`.
- **Forum**: portal `forum.html`/`forum.js` (members) and website page `_src/forum.py` (forum/, prefix `fo-`), one
  database. `portal/sql/38-forum-public.sql`: guests (no account, `guest_name`/`guest_class`, device token hashed)
  write through `forum_guest_thread()`/`forum_guest_reply()`/`forum_guest_like()`/`forum_guest_report()`; website
  reads `forum_public_home()`/`forum_public_threads()`/`forum_public_thread()`. Admin switch `forum_settings.guest_mode`
  (instant | approve | off). In forum.js use `who(row)` (not `person(id)`) for authors, guests have no profile.
- **Chat**: portal `chat.html`/`chat.js` (labels `chat-i18n.js`, prefix `ch_`, styles `chat.css` prefix `ct-`), database
  `portal/sql/40-chat.sql`. Rules only in the database: `chat_can_read/_write/_moderate()`; writing only through
  `chat_send()`; private chats only between students (`chat_dm()`), admin reads them but cannot write. Page reads
  `chat_rooms_list()` / `chat_messages_list()`; Realtime on `chat_messages` + 8 s polling. Needs sql/38 (text filter).
- **Library**: portal `library.html`/`library.js` (labels `library-i18n.js`, prefix `lb_`; styles `library.css`, prefix `lb-`),
  database `portal/sql/42-library.sql`. Librarians = `library_staff` (teacher accounts, admin adds them) + the admin
  (`lib_is_librarian()`). Books are titles with a `copies` count; loans and requests are written only through `lib_issue`,
  `lib_return` (also "lost": copies − 1), `lib_reopen`, `lib_extend`, `lib_request`, `lib_request_set`. Free copies for
  members: `lib_avail()`; website-safe list without names: `lib_public_list()`. pg_cron `library-late` runs
  `lib_remind_late()` daily 09:10 Tashkent. Website catalogue: `_src/library.py` (library/, prefix `lbs-`, styles in
  style.css) reads `lib_public_list()` live; its "Ask" button opens `portal/library.html#b<id>`. Import wizard + covers tool: `portal/library-tools.js`
  (prefixes `lbw-`/`lbc-`, labels `lb_w_*`/`lb_cv_*`); saving through `lib_import()` / `lib_import_undo()` (`portal/sql/44-library-import.sql`:
  `library_imports` batches with a snapshot of updated books, `library_books.import_batch`). New books dedupe on `import_key`
  (`imp:` + hash of title|author|isbn); matching in the page: import_key → ISBN → title+author, "similar" by title letters.
  Own covers live in R2 (public address `https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/library/…` since sql/65; files.kegeyliqm.uz does not exist yet, files function purpose `library`); Open Library covers are copied there.
- **Psychologist**: portal `psych.html`/`psych.js` (labels `psych-i18n.js`, prefix `py_`; styles `psych.css`, prefix `py-`),
  database `portal/sql/43-psych.sql` + `49-psych-admins.sql`. Psychologist = `psy_staff` row for a teacher or admin account
  (`psy_is_psy()`). Since 49 every admin READS the whole section (`psy_can_see()`; owner's decision), writing stays with the
  psychologist; in psych.js `readOnly()` removes write buttons for admins who are not the psychologist.
  Who asked a question lives in `psy_question_owner` (no grants, only functions read it); who answered a survey in
  `psy_answered` (no grants, no time) apart from `psy_answers`. Bookings only through `psy_book`/`psy_cancel`/
  `psy_slot_set`; students read `psy_open_slots()`/`psy_my_talks()`/`psy_my_questions()`/`psy_survey_list()`.
  Referrals (`portal/sql/52-psych-referrals.sql`, page code `psych-refs.js`, labels `py_rf_*`, styles `py-rf-`): teachers write
  only through `psy_refer` / `psy_ref_withdraw`, find pupils with `psy_ref_students` (empty search = own class); the
  psychologist uses `psy_ref_set` and `psy_invite` (a booked slot + notice). psych-refs.js is loaded BEFORE psych.js.
  Profile link `psych.html#refer:<student id>` (button in student.js).
  Part 3 (`portal/sql/55-psych-more.sql`, page code `psych-more.js`, labels `py_w_*`/`py_g_*`/`py_cmp_*`/`py_pr_*`, styles
  `py-w-`/`py-g-`/`py-cmp-`/`py-pr-`): watch list `psy_watch` (one active row per pupil; `psy_watch_set/_checked/_close`, pg_cron
  `psy-watch-due` 08:20 Mon–Sat), group sessions `psy_groups` + `psy_group_members` (pupils only through `psy_groups_open`,
  `psy_group_join/_leave`; psychologist `psy_group_add/_remove/_mark/_announce/_cancel`), term comparison is page-only
  (`compareDlg`, matches scale questions by text). Parents: website `_src/psyparents.py` (parents/psychologist/, prefix `pp-`,
  build alias `PPS`, banner on parents/) → anon `psy_parent_request()` → `psy_referrals` with `source = 'parent'`,
  `student_id` null until `psy_ref_link()`. psych-more.js is loaded BEFORE psych.js too.
  Notices `psy_*` never carry names or text (Telegram). Anonymous survey results hide
  classes with fewer than 3 answers (`MIN_GROUP` in psych.js), Excel too.
- **Lesson observations**: portal `observe.html`/`observe.js` (labels `observe-i18n.js`, prefix `ob_`; styles `observe.css`,
  prefix `ob-`), database `portal/sql/53-observe.sql`. Observers = admin + `obs_staff` (`obs_is_observer()`), they read
  everything; the observed teacher (`teachers.profile_id`, `obs_my_slugs()`) reads own rows at once, reply only through
  `obs_reply()` / `obs_seen()` (flag `kqm.obs_fn`). Scores jsonb `{A1..D3: 0–4}` (0 = not observed): the ids live in
  `RUBRIC` (observe.js) AND `obs_guard()`; change both. Notices `obs_new`/`obs_reply` carry no scores. Not on the website.
  Part 2 (`portal/sql/54-observe-plus.sql`): `notes` per indicator, `photos` (R2 ids, files purpose `observe`, read rule
  `canReadObsFile` in the files function), `lesson_no`, next steps (`next_status`, marked only via `obs_check_step`),
  `client_key` (offline queue in IndexedDB `ob-queue`, see `Q`/`send` in observe.js), `pair_of` (calibration),
  `obs_self` (only via `obs_self_save`), `obs_plan` (observers only) + pg_cron `obs-remind` → `obs_remind()`.
  Page parts: `observe-plan.js` (`OP`: plan, coverage, timetable picker from /timetable.json, subject groups `GROUPS`,
  calibration; `BELLS` copy of build.py) and `observe-report.js` (`OR`: report preview, Word via `docx-write.js`, PDF via pdf-lib).
  Plan on real lessons (15 Dec 2026): `observe-pick.js` (`OPK`, pure rules, `tests/unit/observe_pick_test.js`) reads
  `portal/data/timetable.json` (teacher slugs + school calendar): `arrange()` keeps a visit on its day when the teacher has a
  free lesson there, else moves it to the next school day (never two visits of one observer at one time, class hour last).
  Used by the automatic month plan, the plan dialog (lesson buttons `#plSlots`) and the repair button `#pFix` (`fixDlg`,
  list from `needFix()`). `obs_plan` has no subject column: the subject is looked up (`planSubj`). The 07:30 notice lists
  the visits: `portal/sql/81-observe-remind.sql` (replaces `obs_remind()`; re-run after 54; third copy of the bell times).
  Installable app (15 Dec 2026, no SQL): `observe.webmanifest` (own id `/portal/observe`, scope `/portal/`, icons + install-dialog
  pictures in `portal/app/`, made by the test with `MAKE_APP_SHOTS=1`), `observe-app.js` (`OA`, loaded BEFORE observe.js; labels
  `ob_app_*`, styles `oa-`): header button, one-time card `#obApp` (`ob-app-hide`), sheet with one Install button when the browser
  gives `beforeinstallprompt`, steps otherwise (iPhone, Telegram's browser). `portal/sw.js` is the portal's service worker
  (scope /portal/, registered ONLY from observe-app.js, then it serves every portal page: network first, saved copy when offline or
  after 4 s; keeps this site's files + jsdelivr + Google Fonts, never Supabase). Offline start: `BOOT` in observe.js keeps the
  user's profile, observer flag, teacher list and own open plan in localStorage `ob-boot` (no observations or scores); `OFFSTART`
  = started without the database → saved lists, new observations go to the queue, page reloads when the internet is back.
  A new file the page needs offline is picked up by itself (sw.js reads observe.html at install); bump `CACHE` in sw.js only to
  throw old copies away.
- **Student tools** (Dec 2026): dashboard card "Today's lessons" `portal/dash-today.js` (logic `TODAY`, tested in
  `tests/unit/today_test.js`; styles `ttd-` in `dash-today.css`) reads `portal/data/timetable.json` (build: `_src/portal_data.py`
  `build_timetable`: lessons, `TT_SUBJ` names, teacher slugs, `BELLS`, school calendar from `schoolcal.py`) and `/changes.json`.
  Student page tab "DTM points" `portal/student-dtm.js` (`SDM`, labels `sdm_*` in students-i18n.js, styles `sdm-` in records.css;
  student.html also loads certs-i18n.js for `dtm_r*`). A field tried by a student without a saved `cert_plans` row is kept in
  localStorage `sdm-try-<student id>` only. Counsellor meetings: `portal/counsel.html`/`counsel.js` (labels `cs_` in
  counsel-i18n.js, `cs_title`/`tk_n_cs_*` in i18n.js; styles `cs-`), database `portal/sql/64-counsel.sql`: counsellors `cns_staff`
  (teacher or admin, admin names them; `cns_is()`), `cns_slots` read by counsellors + admins; students only through
  `cns_open_slots`/`cns_my_meetings`/`cns_book`/`cns_cancel`; counsellor `cns_slot_add`/`cns_slot_set`/`cns_cancel`/`cns_set_steps`
  (next steps the student reads). Notices `cs_booked`/`cs_cancelled`/`cs_steps` carry only the time. Menu item: students + admins.
- **Test practice** (Dec 2026, stage 1 of the "Test Platform Plan"): portal `tests.html`/`tests.js` (labels `tests-i18n.js`, prefix `tp_`,
  `tp_title`/`db_tests` in i18n.js; styles `tests.css`, prefix `tp-`; switch `FEATURES.tests`), database `portal/sql/79-tests.sql`.
  Pages read NO table except `tp_reviewers`: right answers leave the database only through `tp_answer()` (one pick → right/wrong,
  right option, explanation) and, for reviewers, `tp_review_list()`. A round = `tp_start(grade, term, topic|null, n)` (questions not
  yet answered right first; row in `tp_sessions`), answers in `tp_answers`, reports in `tp_reports` (`tp_report`, one per person and
  question). Students see only `status = 'live'`. Reviewers = admins + `tp_reviewers` (teacher accounts, admin adds them;
  `tp_can_review()`): `tp_review_set(ids, approve|retire|draft)`, `tp_review_save()` (new = draft, source teacher), `tp_reports_close()`.
  Question batches: plain list `_src/data/tests/<name>.txt` → `python3 _src/tests_seed.py` → `portal/sql/80-…sql` (drafts, source
  `ai`, `import_key` stops doubles; re-running never overwrites a teacher's corrections). A new batch = a new list + a new numbered
  SQL file, ALWAYS as drafts (owner's rule: a subject teacher checks every batch before it is live). New subjects/exams: widen the
  checks on `tp_questions.subject`/`exam` and `tp_reviewers.subject`, add `tp_subject_<id>` labels. The page mixes the order of
  options itself (`mixOrder`; not for "both/all of the above"). Not on the website. Later stages: mock exams, teacher tools,
  leaderboards, weekly batch (see CHANGELOG 2026-12-14 (22)).
- **DTM question bank** (Dec 2026, stage 1 of the paper tests): portal `bank.html`/`bank.js` (labels `bank-i18n.js`, prefix `qb_`; styles `bank.css`, prefix `qb-`;
  switch `FEATURES.bank`), database `portal/sql/110-dtm-bank.sql`. REAL QUESTIONS NEVER GO INTO GIT (public repository), not in SQL files, tests or the changelog: load them straight into
  `qb_questions` as drafts with an `import_key`. Pages read no table, only `qb_*` functions; `qb_can(subject, lang)` is the one rule (admin, or a teacher named in `qb_people`). Subject ids = `cert_plans` ids;
  `qb_topics.level` m = compulsory (10 places), b = block I/II (30). `qb_save` always puts a question back to `draft`. Menu item for teachers: `qbAccess()` in config.js (sessionStorage `kq-qb`).
  **Test builder** (stage 2, admins only): `portal/bank-tests.js` (tab `#tests`, `#tests/<id>`; loaded before bank.js, uses its helpers), papers `portal/bank-paper.js` (`BP`; booklets are paginated in the page, labels of the papers
  are in `W`/`SJ`/`MS` in the student's language), database `portal/sql/111-dtm-tests.sql`: `qx_check()` → `qx_make()` → `qx_get()`. `qx_booklets.items` is a frozen copy (n = number 1–90 on the answer sheet, a = right option from 0).
  Numbers are fixed: ona 1–10, mam 11–20, tar 21–30, b1 31–60, b2 61–90. QR = `KQM1-<sheet code>-<booklet no>`. `BP.L` (bubble positions) must stay the same as in the sheet reader. Groups come from `cert_plans`.
  **Scanning and results** (stage 3, admins only): `portal/bank-scan.js` (`#tests/<id>/scan`, loaded before bank.js), reader `bank-reader.js` (`BR`, positions from `BP.L`, runs in the worker `bank-scan-worker.js`
  with jsQR; the worker gets its `?v=` from bank-scan.js: bump all `bank*` versions together), database `portal/sql/112-dtm-results.sql` (`qx_results`; the points are worked out only in `qx_save_result` from the frozen key; photos are never stored).
  After changing the sheet or the reader run `check_bank_scan.py` (needs jsqr). Excel uses `CT_XLSX.book` from certs-xlsx.js. Next: order in the list of tests (month, class, archive), results for students.
  **Certificates in a test** (`portal/sql/113-dtm-certs.sql`, replaces the functions of 111: never re-run 111 after it): `portal/bank-certs.js` (`BC`) works out the points ONLY with `DTM.calc` (dtm-core.js) and sends them to `qx_check`/`qx_make`
  (`p_certs`, `p_mode` none | full | all); frozen in `qx_sheets.certs` (`p` points, `s` skips, `l` label), `qx_sheets.parts` = what the student sits, `booklet_id` null = nothing to sit. `qx_results.points` is the test only; total = + `BC.of(sheet)`.
  Questions are picked per subject + version (`sets` in `qx_make`), `qb_questions.used_n` counts tests. `BP.open('all')` = one booklet for each student.
  **Mistakes after a test was made** (`portal/sql/114-dtm-fixes.sql`, re-run after 112): card `fixCard` in bank-tests.js (labels `qb_fx_*`) → `qx_find(exam, booklet, n)` → `qx_fix(exam, booklet, n, key | void | undo, letter, note)`. It changes the frozen
  items of every booklet of that test with the question (`a` = new key found by the option TEXT, `a0` = key of the day the test was made, `v` = cancelled: right for everybody) and works the saved results out again with
  `qx_score` (the only place the points of a sheet are counted; `qx_save_result` uses it too). Log `qx_fixes`. Fixing the bank never touches a test that was already made.
  **Tests for chosen students** (`portal/sql/115-dtm-students.sql`, replaces qx_students/qx_check/qx_make of 113: re-run 115 after 113): `p_students` (null = whole classes); the page (`newTest`, chips `data-who`, search `#xStQ` over `ALLST`)
  sends the classes of the chosen students as `p_classes`; `qx_exams.student_ids` remembers them.
  **Block subject by name** (`portal/sql/118-dtm-block-choice.sql`, replaces qx_students/qx_check/qx_make of 115: re-run 118 after 115): `p_b1`/`p_b2` (null = cert_plans); boxes `#xBlk` (`BLK` list in bank-tests.js); a Block certificate counts only for the student's own subject; problem `same` when both Blocks end up equal.
  **Subject not in the bank** (`portal/sql/120-dtm-bank-out.sql`, replaces qx_students/qx_check of 118: re-run 120 after 118): a student whose part has no complete, approved topic plan is left out with problem `bank` (label `qb_x_w_bank`) instead of blocking the whole test; `need` still lists what is missing.
  **Other schools** (`portal/sql/116-dtm-guests.sql`, step 1): page `portal/dtm.html`/`dtm.js` (labels `dtm-i18n.js` prefix `gx_`, styles `dtm.css` prefix `gx-`; stands apart from the portal menu) for teachers of OTHER schools:
  sign up → profile role `guest` (`gx_register`; `is_member()` false, so no school data) → an admin approves in bank.html `#guests` (`bank-guests.js`, labels `qb_g_*`) → `gx_make` (credits, `per_day`, `max_copies` in `gx_settings`, ledger `gx_ledger`).
  Papers through the same `BP.open` with `d.brand = {school}` (their name, no logo). Tables `gx_*` have no grants. dashboard.js/login.js send guests to dtm.html. Test `check_dtm.py`.
  Step 2 (`portal/sql/117-dtm-guest-results.sql`, re-run after 116): `#t<id>/scan` on dtm.html = the school's `bank-scan.js` with `SC.api = SC_GX` (gx_get / gx_results_list / gx_save_result / gx_result_delete, `name` = gx_sheet_name; the school uses `SC_QX`); results in `gx_results` (points only from `qx_score`), owner + admins (`gx_own`).
  **More** (`portal/sql/119-dtm-more.sql`, re-run after 116/117/118): students' results = `qx_exams.published_at` (`qx_set`, notice `qx_result`) → student page tab `paper` (`portal/student-qx.js`, `SQX`, labels `sqx_*` in students-i18n.js, styles `sqx-` in records.css) ← `qx_student_results(student)` (own / `portfolio_staff` see published, admins all). List of tests `XL` in bank-tests.js (`qx_list` has results, avg_pct, archived). BP: `d.brand.logo`/`mark` (guest logo, trace line `.mk`), compact print (localStorage `kq-bp-cp`, body class `cp`). Guests: `max_versions`, `gx_accounts.logo` (data URL ≤ 90k, made by `shrink` in dtm.js), Telegram via `gx_tg_code` + the notify function (role `guest` allowed for bot/flush), notices `gx_ok`/`gx_topup`. Tests `check_student_qx.py`. Next: Click/Payme.
  **Average with certificates** (`portal/sql/123-dtm-avg-total.sql`, replaces qx_student_results of 119: re-run 123 after 119): `avg` uses the same total as `total` and `rank` (test + certificates of skipped parts).
  **Notice once** (`portal/sql/122-dtm-notice-once.sql`, replaces qx_set of 119: re-run 122 after 119): `qx_exams.told_at` = first `qx_result` notice; publishing again sends none (`again` in the answer, labels `qb_pub_q2`/`qb_pub_again`).
  **Guests: mistakes after a test was made** (`portal/sql/125-dtm-guest-fixes.sql`, needs 114/116/117): card `gxFixCard`/`gxFixShow` in dtm.js (added after `viewScan`; labels `qb_fx_*`) → `gx_find(test, version, n)` → `gx_fix(test, version, n, key | void | undo, letter, note)`: the owner's own test only, log `gx_fixes`, results worked out again with `qx_score`; a key/void by a guest sends admins the notice `reg_gx_fix` with the bank question number.
  **Guests: complete plan** (`portal/sql/124-dtm-guest-plan.sql`, replaces gx_ready of 116: re-run 124 after 116): a subject is offered only when its topic plan has exactly the places of the part (10 / 30) and every topic has an approved question.
  **Key spot-check** (`portal/sql/126-dtm-key-check.sql`, needs 110): tab `#check` for admins AND subject teachers (`portal/bank-spot.js`, loaded before bank.js; labels `qb_sp_*`, styles `qb-sp-`): `qb_spot_next(subject, n)` never sends the answer; `qb_spot_answer(id, pick, verdict ok | key | bad, note)` compares in the database, saves one row per question in `qb_spot` (no grants) and puts a wrong one to `fix` with a note starting `Tekseriw:`; numbers `qb_spot_stats()`; target `SPOT_N` 30. Test `check_bank_spot.py`.
  **Formulas** (no SQL): `portal/bank-math.js` (`QM`, loaded before the other bank files on bank.html, dtm.html, student.html): `QM.html(text, {br, pre})` is the ONLY way question text becomes HTML (escapes, draws `$LaTeX$` with KaTeX fetched on demand, `QM.ready()` before a booklet is measured); `QM.len` for the layout of options. Test `tests/unit/bank_math_test.js`.
  **Pictures and reading texts** (`portal/sql/127-dtm-pictures-texts.sql`, replaces qb_list/qb_save of 110, qb_spot_next of 126, qx_make of 118, gx_make of 121: re-run 127 after any of them): `qb_questions.image` (data: address ≤ 120,000 signs, made by `qbShrink` in bank.js; `qb_save` p_image null = keep, '' = remove) and `passage_id` → `qb_passages` (`qb_passages_list/_save/_delete`, `PASS` in bank.js, null = 127 not run). Frozen item keys: `g` picture, `x` text id, `xt` the text on the first question of its group; the picker stays with a text it began and the questions of one text are kept together (md5 order). Paper: `pic()`/`sizes()` and the `.pxh`/`.px` blocks in bank-paper.js. Test `check_bank_pics.py`.
  **AI check** (`portal/sql/128-ai-check.sql` + `129-ai-check-controls.sql`, re-run 129 after 128; needs 110): computers running Ollama solve bank questions through the bridge `_src/tools/ai-bridge/qb_bridge.py` (stdlib only; config `bridge_config.json` on the computer holds its password, NEVER in git; only the sha256 is in `qb_ai_workers`). Added from the portal: `qb_ai_worker_add` → one-time code → `qb_bridge.py --setup CODE` → `qb_ai_enrol(code, sha256)`. Bridge calls: `qb_ai_hello` (every 20 s: info in, paused/settings/commands out), `qb_ai_claim` (never sends the key; nothing while paused), `qb_ai_finish` (compares in the database), `qb_ai_cmd_done`. Commands are a FIXED list (`pull`, `remove`, `restart`, since `portal/sql/145-ai-tools.sql` also `unload` <model> and `update` <sha256>: the bridge downloads only its own `UPDATE_URL` and installs only a file with exactly that sha256, which the page `portal/bank-ai-tools.js` (`AIX`) works out from the same file; model names checked by a pattern in the database AND the page): never add a command that runs arbitrary things. Removing a computer's results: `qb_ai_results_remove` (copy in `qb_ai_removed_checks`, reviewed rows stay, optional re-check batch `requeue <id>`), undo `qb_ai_results_restore`. Settings only through `qb_ai_clean_settings`. Queue `qb_ai_jobs`, results `qb_ai_checks` (+ `review` ok | fix), commands `qb_ai_commands`; no grants. Tab `#ai`: `portal/bank-ai.js` (loaded before bank.js, labels `qb_ai_*`, styles `qb-ai-`); admins ← `qb_ai_overview()`, teachers ← `qb_ai_mine()`; list `qb_ai_list(kind open | differ | none | agree | reviewed | all, …)` limited by `qb_can`; `qb_ai_review(id, model, ok | fix | undo, note)` puts a question to `fix` with a note starting `JI:`. Stopping (`portal/sql/141-ai-stop.sql`, replaces qb_ai_hello/_worker_set/_cancel of 129: re-run 141 after 129): pausing gives the computer's taken jobs back, emptying the queue removes taken jobs too; `qb_ai_hello` answers `held`, bridge 2.1 streams from Ollama and stops at once when paused or when a job is not in `held`. Live view (`portal/sql/142-ai-live.sql`, needs 141): bridge 2.2 `live_loop` → `qb_ai_live` (columns `live`/`live_at`, never `last_seen`; every 1 s when `watch_until` is ahead, else 5 s, nothing idle; answers `watched`/`paused`) ← page `portal/bank-ai-live.js` (`AIL`, loaded after bank-ai.js; box `[data-ail]` in each computer card; labels `qb_ail_*`, styles `qb-ail-`) polls admin-only `qb_ai_live_get` every second (sets `watch_until` +15 s). The model's text is shown only through esc(). Bridge 2.3 sends a FIXED `num_ctx` (config, default 20480; Ollama's default 4096 pushed the question out of long answers) and cuts `num_predict` to what fits next to the question. Automatic check (`portal/sql/130-ai-auto.sql`, replaces `qb_ai_overview` of 129: re-run 130 after 129): `qb_ai_settings` (one row: `auto_model`, `auto_tokens`; `qb_ai_auto_set`), trigger `qb_ai_auto` queues new questions and questions whose prompt/options/answer change (batch `auto`) and resets their `review`; pictures, reading texts and `out` are skipped. Daily notice (`portal/sql/131-ai-digest.sql`, replaces `qb_ai_overview` of 130: re-run 131 after 130): `qb_ai_digest()` (pg_cron `qb-ai-digest` 15:00 Tashkent Mon–Sat, switch `qb_ai_settings.digest` via `qb_ai_digest_set`) sends one notice kind `qb_ai_open` per teacher (qb_people) / admin with flags found since `digest_at`; numbers only, never question text; heading in the notify function. Automatic retry (`portal/sql/134-ai-retry.sql`, replaces `qb_ai_overview` of 133: re-run 134 after 133): BEFORE trigger `qb_ai_auto_retry` on `qb_ai_jobs` catches taken → done; when the saved check has no answer and tokens ≥ 97 % of `max_tokens`, the job goes back to waiting once with `qb_ai_retry_up()` (×1.5, ≤ 32,000), `retried_at` set; done/failed → waiting from anywhere else clears `retried_at`; switch `qb_ai_settings.retry` (`qb_ai_retry_set`). Statistics (`portal/sql/132-ai-stats.sql`, needs 128 + 129): on/off history `qb_ai_seen` (one row per computer and 10-minute slot, written by trigger `qb_ai_seen_log` when `last_seen` changes; busy = `info.inbox` > 0 and not paused; kept 120 days), admin function `qb_ai_stats(days)`; page `portal/bank-ai-stats.js` (`AIS`, loaded after bank-ai.js, closed box `#aiStatsD`, labels `qb_ais_*`, styles `qb-ais-`); API prices for "money saved" live only in `AI_PRICES` there (check them when Anthropic changes prices). Phone + notices (`portal/sql/133-ai-phone.sql`, replaces `qb_ai_claim`/`qb_ai_queue` of 129 and `qb_ai_digest`/`qb_ai_overview` of 131: re-run 133 after 129-131): model names `web:*` are phone models: only `qb_ai_claim_web` hands them out and only for `qb_topics.level = 'm'` (light work, ≤ 3000 tokens, 20-min lease), `qb_ai_claim` skips them, they cannot be `auto_model`, the digest skips their flags; a phone says `info.kind = 'web'` (`w.web` in the overview, state `sleep`). Phone page `portal/ai-worker.html`/`ai-worker.js` (stands alone like checkin.html, labels `TX` inside, styles `ai-worker.css` prefix `aw-`, WebLLM from jsdelivr `LIB`, `MODELS` = web name → WebLLM id; saves `aw-cfg`, `aw-lang`; crash while loading = mark `aw-loading` still there at the next start → list `aw-toobig`, smallest model chosen; `pagehide` clears the mark; `report(state)` sends `qb_ai_hello` at once on join, page open, model change and every state change: `info.state` idle | loading | waiting | solving | paused | hours | stopped | crashed and `info.toobig`, shown as `qb_ai_ws_*` in the computers card). Notices `qb_ai_offline`/`qb_ai_done` to admins from `qb_ai_watch()` (pg_cron `qb-ai-watch` every 10 min, switch `qb_ai_settings.watch`, `qb_ai_batch_told`). Home Screen app: `portal/ai.webmanifest` (id `/portal/ai-check`, start bank.html?app=ai#ai) linked from bank.html, `portal/bank-ai-app.js` (`QAA`, loaded before bank-ai.js; labels `qb_aa_*`, styles `qb-aa-`, local save `qb-aa-hide`; registers sw.js; `QAA.badge` = open count). Second opinion (`portal/sql/135-ai-second-opinion.sql`, replaces qb_ai_claim/_list/_mine/_review/_digest/_overview: re-run 135 after 129, 130, 131, 133 or 134): `qb_ai_settings.judge_model` (`qb_ai_judge_set(model, tokens, backlog)`), trigger `qb_ai_judge` on `qb_ai_checks` queues the judge (batch `judge`) when another model disagrees or finds nothing; `qb_ai_open()` is the ONE rule for "needs a person" (one row per question; cleared when any model agrees with the CURRENT key; `pending` = judge still working, the digest skips those) used by the list, counts and digest; a review closes every model's row of the question. `qb_ai_claim` gives a computer only models in its `info.models`, one model per claim. Phone agreements do not count (`portal/sql/136-ai-phone-not-verified.sql`, re-run after 135): only a non-`web:` model agreeing clears a question, and the judge also gets questions a phone agreed on. The phone reads the chosen option with `pickAnswer` in ai-worker.js (test `tests/unit/ai_pick_test.js`). Text problems (`portal/sql/137-qb-text-check.sql`, no AI, replaces nothing): rules only in `qb_text_problems()` (codes page_no | dup_opt | empty_opt | key | dollar | sup | chars | short; a new code needs `AIT.CODES` in `portal/bank-ai-text.js` + labels `qb_at_c_*`/`qb_at_h_*`), trigger `qb_text_check` keeps `qb_text_flags` (no grants) current; teachers read `qb_text_counts`/`qb_text_list`, mark `qb_text_ok` (hidden until the text changes); page `bank-ai-text.js` (`AIT`, loaded before bank-ai.js, chip `text`, styles `qb-at-`); re-running 137 re-checks the whole bank. Repairs made outside the page go into `qb_text_fixes` (old/new text, reason) so they can be undone; a lone "$" is money, not a formula. Priority (`portal/sql/138-ai-priority.sql`, replaces `qb_ai_claim` of 135: re-run 138 after 135): `qb_ai_jobs.prio` 1 coming test (`qb_ai_upcoming()`: qx not archived / gx, `held_on` ≥ today) · 2 ok+m · 3 ok · 4 m · 5 rest, set by trigger `qb_ai_prio_set` (named to run after `qb_ai_auto_retry`) when a job starts waiting, refreshed by `qb_ai_prio_refresh()` (which first queues unanswered coming-test questions, batch `test`, model = `auto_model` or the last computer model; statement triggers on qx_/gx_booklets, pg_cron `qb-ai-prio` every 15 min); the claim orders judge first, then `prio`, then id. Page line `#aiUp` ← `portal/bank-ai-prio.js` (`AIP`, labels `qb_aip_*`) ← `qb_ai_upcoming_stats()`. Tests `check_bank_ai.py`, `tests/rls/138-ai-priority.sql`, `tests/rls/137-qb-text-check.sql`, `tests/rls/129-ai-check.sql`, `tests/rls/130-ai-auto.sql`, `tests/rls/132-ai-stats.sql`, `tests/rls/134-ai-retry.sql`, `tests/rls/135-ai-second-opinion.sql`, `_src/tools/ai-bridge/test_bridge.py`, `tests/rls/133-ai-phone.sql`, `check_ai_worker.py`.
  **AI check** (`portal/sql/128-ai-check.sql` + `129-ai-check-controls.sql`, re-run 129 after 128; needs 110): computers running Ollama solve bank questions through the bridge `_src/tools/ai-bridge/qb_bridge.py` (stdlib only; config `bridge_config.json` on the computer holds its password, NEVER in git; only the sha256 is in `qb_ai_workers`). Added from the portal: `qb_ai_worker_add` → one-time code → `qb_bridge.py --setup CODE` → `qb_ai_enrol(code, sha256)`. Bridge calls: `qb_ai_hello` (every 20 s: info in, paused/settings/commands out), `qb_ai_claim` (never sends the key; nothing while paused), `qb_ai_finish` (compares in the database), `qb_ai_cmd_done`. Commands are a FIXED list (`pull`, `remove`, `restart`, since `portal/sql/145-ai-tools.sql` also `unload` <model> and `update` <sha256>: the bridge downloads only its own `UPDATE_URL` and installs only a file with exactly that sha256, which the page `portal/bank-ai-tools.js` (`AIX`) works out from the same file; model names checked by a pattern in the database AND the page): never add a command that runs arbitrary things. Removing a computer's results: `qb_ai_results_remove` (copy in `qb_ai_removed_checks`, reviewed rows stay, optional re-check batch `requeue <id>`), undo `qb_ai_results_restore`. Settings only through `qb_ai_clean_settings`. Queue `qb_ai_jobs`, results `qb_ai_checks` (+ `review` ok | fix), commands `qb_ai_commands`; no grants. Tab `#ai`: `portal/bank-ai.js` (loaded before bank.js, labels `qb_ai_*`, styles `qb-ai-`); admins ← `qb_ai_overview()`, teachers ← `qb_ai_mine()`; list `qb_ai_list(kind open | differ | none | agree | reviewed | all, …)` limited by `qb_can`; `qb_ai_review(id, model, ok | fix | undo, note)` puts a question to `fix` with a note starting `JI:`. Stopping (`portal/sql/141-ai-stop.sql`, replaces qb_ai_hello/_worker_set/_cancel of 129: re-run 141 after 129): pausing gives the computer's taken jobs back, emptying the queue removes taken jobs too; `qb_ai_hello` answers `held`, bridge 2.1 streams from Ollama and stops at once when paused or when a job is not in `held`. Live view (`portal/sql/142-ai-live.sql`, needs 141): bridge 2.2 `live_loop` → `qb_ai_live` (columns `live`/`live_at`, never `last_seen`; every 1 s when `watch_until` is ahead, else 5 s, nothing idle; answers `watched`/`paused`) ← page `portal/bank-ai-live.js` (`AIL`, loaded after bank-ai.js; box `[data-ail]` in each computer card; labels `qb_ail_*`, styles `qb-ail-`) polls admin-only `qb_ai_live_get` every second (sets `watch_until` +15 s). The model's text is shown only through esc(). Bridge 2.3 sends a FIXED `num_ctx` (config, default 20480; Ollama's default 4096 pushed the question out of long answers) and cuts `num_predict` to what fits next to the question. Automatic check (`portal/sql/130-ai-auto.sql`, replaces `qb_ai_overview` of 129: re-run 130 after 129): `qb_ai_settings` (one row: `auto_model`, `auto_tokens`; `qb_ai_auto_set`), trigger `qb_ai_auto` queues new questions and questions whose prompt/options/answer change (batch `auto`) and resets their `review`; pictures, reading texts and `out` are skipped. Daily notice (`portal/sql/131-ai-digest.sql`, replaces `qb_ai_overview` of 130: re-run 131 after 130): `qb_ai_digest()` (pg_cron `qb-ai-digest` 15:00 Tashkent Mon–Sat, switch `qb_ai_settings.digest` via `qb_ai_digest_set`) sends one notice kind `qb_ai_open` per teacher (qb_people) / admin with flags found since `digest_at`; numbers only, never question text; heading in the notify function. Automatic retry (`portal/sql/134-ai-retry.sql`, replaces `qb_ai_overview` of 133: re-run 134 after 133): BEFORE trigger `qb_ai_auto_retry` on `qb_ai_jobs` catches taken → done; when the saved check has no answer and tokens ≥ 97 % of `max_tokens`, the job goes back to waiting once with `qb_ai_retry_up()` (×1.5, ≤ 32,000), `retried_at` set; done/failed → waiting from anywhere else clears `retried_at`; switch `qb_ai_settings.retry` (`qb_ai_retry_set`). Statistics (`portal/sql/132-ai-stats.sql`, needs 128 + 129): on/off history `qb_ai_seen` (one row per computer and 10-minute slot, written by trigger `qb_ai_seen_log` when `last_seen` changes; busy = `info.inbox` > 0 and not paused; kept 120 days), admin function `qb_ai_stats(days)`; page `portal/bank-ai-stats.js` (`AIS`, loaded after bank-ai.js, closed box `#aiStatsD`, labels `qb_ais_*`, styles `qb-ais-`); API prices for "money saved" live only in `AI_PRICES` there (check them when Anthropic changes prices). Phone + notices (`portal/sql/133-ai-phone.sql`, replaces `qb_ai_claim`/`qb_ai_queue` of 129 and `qb_ai_digest`/`qb_ai_overview` of 131: re-run 133 after 129-131): model names `web:*` are phone models: only `qb_ai_claim_web` hands them out and only for `qb_topics.level = 'm'` (light work, ≤ 3000 tokens, 20-min lease), `qb_ai_claim` skips them, they cannot be `auto_model`, the digest skips their flags; a phone says `info.kind = 'web'` (`w.web` in the overview, state `sleep`). Phone page `portal/ai-worker.html`/`ai-worker.js` (stands alone like checkin.html, labels `TX` inside, styles `ai-worker.css` prefix `aw-`, WebLLM from jsdelivr `LIB`, `MODELS` = web name → WebLLM id; saves `aw-cfg`, `aw-lang`; crash while loading = mark `aw-loading` still there at the next start → list `aw-toobig`, smallest model chosen; `pagehide` clears the mark; `report(state)` sends `qb_ai_hello` at once on join, page open, model change and every state change: `info.state` idle | loading | waiting | solving | paused | hours | stopped | crashed and `info.toobig`, shown as `qb_ai_ws_*` in the computers card). Notices `qb_ai_offline`/`qb_ai_done` to admins from `qb_ai_watch()` (pg_cron `qb-ai-watch` every 10 min, switch `qb_ai_settings.watch`, `qb_ai_batch_told`). Home Screen app: `portal/ai.webmanifest` (id `/portal/ai-check`, start bank.html?app=ai#ai) linked from bank.html, `portal/bank-ai-app.js` (`QAA`, loaded before bank-ai.js; labels `qb_aa_*`, styles `qb-aa-`, local save `qb-aa-hide`; registers sw.js; `QAA.badge` = open count). Second opinion (`portal/sql/135-ai-second-opinion.sql`, replaces qb_ai_claim/_list/_mine/_review/_digest/_overview: re-run 135 after 129, 130, 131, 133 or 134): `qb_ai_settings.judge_model` (`qb_ai_judge_set(model, tokens, backlog)`), trigger `qb_ai_judge` on `qb_ai_checks` queues the judge (batch `judge`) when another model disagrees or finds nothing; `qb_ai_open()` is the ONE rule for "needs a person" (one row per question; cleared when any model agrees with the CURRENT key; `pending` = judge still working, the digest skips those) used by the list, counts and digest; a review closes every model's row of the question. `qb_ai_claim` gives a computer only models in its `info.models`, one model per claim. Phone agreements do not count (`portal/sql/136-ai-phone-not-verified.sql`, re-run after 135): only a non-`web:` model agreeing clears a question, and the judge also gets questions a phone agreed on. The phone reads the chosen option with `pickAnswer` in ai-worker.js (test `tests/unit/ai_pick_test.js`). Tests `check_bank_ai.py`, `tests/rls/129-ai-check.sql`, `tests/rls/130-ai-auto.sql`, `tests/rls/132-ai-stats.sql`, `tests/rls/134-ai-retry.sql`, `tests/rls/135-ai-second-opinion.sql`, `_src/tools/ai-bridge/test_bridge.py`, `tests/rls/133-ai-phone.sql`, `check_ai_worker.py`.
  **No answer key** (`portal/sql/139-dtm-no-key.sql`, replaces qb_set of 110 and qb_save/qb_list of 127: re-run 139 after 110 or 127): `qb_questions.answer` null = no key yet; it can never be `ok` (qb_set error `no answer key yet` + check `qb_questions_ok_needs_key`), so tests never get it. `qb_list(p_status 'nokey')`, `qb_nokey_count()`, page chip `data-st="nokey"` (`NOKEY` in bank.js, null = 139 not run), editor box `nokey`. The AI check queue skips them (trigger `qb_ai_jobs_need_key`; `qb_key_gone` removes waiting jobs when a key is taken away). Next step planned: a "solve" job where the local AI proposes the key and a teacher confirms. Test `tests/rls/139-dtm-no-key.sql`. The broken-question finder ignores a missing key (`portal/sql/140-text-check-no-key.sql` edits `qb_text_problems` of 137 in place: re-run 140 after 137).
  **AI check** (`portal/sql/128-ai-check.sql` + `129-ai-check-controls.sql`, re-run 129 after 128; needs 110): computers running Ollama solve bank questions through the bridge `_src/tools/ai-bridge/qb_bridge.py` (stdlib only; config `bridge_config.json` on the computer holds its password, NEVER in git; only the sha256 is in `qb_ai_workers`). Added from the portal: `qb_ai_worker_add` → one-time code → `qb_bridge.py --setup CODE` → `qb_ai_enrol(code, sha256)`. Bridge calls: `qb_ai_hello` (every 20 s: info in, paused/settings/commands out), `qb_ai_claim` (never sends the key; nothing while paused), `qb_ai_finish` (compares in the database), `qb_ai_cmd_done`. Commands are a FIXED list (`pull`, `remove`, `restart`; model names checked by a pattern in the database AND the page): never add a command that runs arbitrary things. Settings only through `qb_ai_clean_settings`. Queue `qb_ai_jobs`, results `qb_ai_checks` (+ `review` ok | fix), commands `qb_ai_commands`; no grants. Tab `#ai`: `portal/bank-ai.js` (loaded before bank.js, labels `qb_ai_*`, styles `qb-ai-`); admins ← `qb_ai_overview()`, teachers ← `qb_ai_mine()`; list `qb_ai_list(kind open | differ | none | agree | reviewed | all, …)` limited by `qb_can`; `qb_ai_review(id, model, ok | fix | undo, note)` puts a question to `fix` with a note starting `JI:`. Automatic check (`portal/sql/130-ai-auto.sql`, replaces `qb_ai_overview` of 129: re-run 130 after 129): `qb_ai_settings` (one row: `auto_model`, `auto_tokens`; `qb_ai_auto_set`), trigger `qb_ai_auto` queues new questions and questions whose prompt/options/answer change (batch `auto`) and resets their `review`; pictures, reading texts and `out` are skipped. Daily notice (`portal/sql/131-ai-digest.sql`, replaces `qb_ai_overview` of 130: re-run 131 after 130): `qb_ai_digest()` (pg_cron `qb-ai-digest` 15:00 Tashkent Mon–Sat, switch `qb_ai_settings.digest` via `qb_ai_digest_set`) sends one notice kind `qb_ai_open` per teacher (qb_people) / admin with flags found since `digest_at`; numbers only, never question text; heading in the notify function. Automatic retry (`portal/sql/134-ai-retry.sql`, replaces `qb_ai_overview` of 133: re-run 134 after 133): BEFORE trigger `qb_ai_auto_retry` on `qb_ai_jobs` catches taken → done; when the saved check has no answer and tokens ≥ 97 % of `max_tokens`, the job goes back to waiting once with `qb_ai_retry_up()` (×1.5, ≤ 32,000), `retried_at` set; done/failed → waiting from anywhere else clears `retried_at`; switch `qb_ai_settings.retry` (`qb_ai_retry_set`). Statistics (`portal/sql/132-ai-stats.sql`, needs 128 + 129): on/off history `qb_ai_seen` (one row per computer and 10-minute slot, written by trigger `qb_ai_seen_log` when `last_seen` changes; busy = `info.inbox` > 0 and not paused; kept 120 days), admin function `qb_ai_stats(days)`; page `portal/bank-ai-stats.js` (`AIS`, loaded after bank-ai.js, closed box `#aiStatsD`, labels `qb_ais_*`, styles `qb-ais-`); API prices for "money saved" live only in `AI_PRICES` there (check them when Anthropic changes prices). Phone + notices (`portal/sql/133-ai-phone.sql`, replaces `qb_ai_claim`/`qb_ai_queue` of 129 and `qb_ai_digest`/`qb_ai_overview` of 131: re-run 133 after 129-131): model names `web:*` are phone models: only `qb_ai_claim_web` hands them out and only for `qb_topics.level = 'm'` (light work, ≤ 3000 tokens, 20-min lease), `qb_ai_claim` skips them, they cannot be `auto_model`, the digest skips their flags; a phone says `info.kind = 'web'` (`w.web` in the overview, state `sleep`). Phone page `portal/ai-worker.html`/`ai-worker.js` (stands alone like checkin.html, labels `TX` inside, styles `ai-worker.css` prefix `aw-`, WebLLM from jsdelivr `LIB`, `MODELS` = web name → WebLLM id; saves `aw-cfg`, `aw-lang`; crash while loading = mark `aw-loading` still there at the next start → list `aw-toobig`, smallest model chosen; `pagehide` clears the mark; `report(state)` sends `qb_ai_hello` at once on join, page open, model change and every state change: `info.state` idle | loading | waiting | solving | paused | hours | stopped | crashed and `info.toobig`, shown as `qb_ai_ws_*` in the computers card). Notices `qb_ai_offline`/`qb_ai_done` to admins from `qb_ai_watch()` (pg_cron `qb-ai-watch` every 10 min, switch `qb_ai_settings.watch`, `qb_ai_batch_told`). Home Screen app: `portal/ai.webmanifest` (id `/portal/ai-check`, start bank.html?app=ai#ai) linked from bank.html, `portal/bank-ai-app.js` (`QAA`, loaded before bank-ai.js; labels `qb_aa_*`, styles `qb-aa-`, local save `qb-aa-hide`; registers sw.js; `QAA.badge` = open count). Second opinion (`portal/sql/135-ai-second-opinion.sql`, replaces qb_ai_claim/_list/_mine/_review/_digest/_overview: re-run 135 after 129, 130, 131, 133 or 134): `qb_ai_settings.judge_model` (`qb_ai_judge_set(model, tokens, backlog)`), trigger `qb_ai_judge` on `qb_ai_checks` queues the judge (batch `judge`) when another model disagrees or finds nothing; `qb_ai_open()` is the ONE rule for "needs a person" (one row per question; cleared when any model agrees with the CURRENT key; `pending` = judge still working, the digest skips those) used by the list, counts and digest; a review closes every model's row of the question. `qb_ai_claim` gives a computer only models in its `info.models`, one model per claim. Phone agreements do not count (`portal/sql/136-ai-phone-not-verified.sql`, re-run after 135): only a non-`web:` model agreeing clears a question, and the judge also gets questions a phone agreed on. The phone reads the chosen option with `pickAnswer` in ai-worker.js (test `tests/unit/ai_pick_test.js`). Text problems (`portal/sql/137-qb-text-check.sql`, no AI, replaces nothing): rules only in `qb_text_problems()` (codes page_no | dup_opt | empty_opt | key | dollar | sup | chars | short; a new code needs `AIT.CODES` in `portal/bank-ai-text.js` + labels `qb_at_c_*`/`qb_at_h_*`), trigger `qb_text_check` keeps `qb_text_flags` (no grants) current; teachers read `qb_text_counts`/`qb_text_list`, mark `qb_text_ok` (hidden until the text changes); page `bank-ai-text.js` (`AIT`, loaded before bank-ai.js, chip `text`, styles `qb-at-`); re-running 137 re-checks the whole bank. Repairs made outside the page go into `qb_text_fixes` (old/new text, reason) so they can be undone; a lone "$" is money, not a formula. Priority (`portal/sql/138-ai-priority.sql`, replaces `qb_ai_claim` of 135: re-run 138 after 135): `qb_ai_jobs.prio` 1 coming test (`qb_ai_upcoming()`: qx not archived / gx, `held_on` ≥ today) · 2 ok+m · 3 ok · 4 m · 5 rest, set by trigger `qb_ai_prio_set` (named to run after `qb_ai_auto_retry`) when a job starts waiting, refreshed by `qb_ai_prio_refresh()` (which first queues unanswered coming-test questions, batch `test`, model = `auto_model` or the last computer model; statement triggers on qx_/gx_booklets, pg_cron `qb-ai-prio` every 15 min); the claim orders judge first, then `prio`, then id. Page line `#aiUp` ← `portal/bank-ai-prio.js` (`AIP`, labels `qb_aip_*`) ← `qb_ai_upcoming_stats()`. Tests `check_bank_ai.py`, `tests/rls/138-ai-priority.sql`, `tests/rls/137-qb-text-check.sql`, `tests/rls/129-ai-check.sql`, `tests/rls/130-ai-auto.sql`, `tests/rls/132-ai-stats.sql`, `tests/rls/134-ai-retry.sql`, `tests/rls/135-ai-second-opinion.sql`, `_src/tools/ai-bridge/test_bridge.py`, `tests/rls/133-ai-phone.sql`, `check_ai_worker.py`.
  **AI check** (`portal/sql/128-ai-check.sql` + `129-ai-check-controls.sql`, re-run 129 after 128; needs 110): computers running Ollama solve bank questions through the bridge `_src/tools/ai-bridge/qb_bridge.py` (stdlib only; config `bridge_config.json` on the computer holds its password, NEVER in git; only the sha256 is in `qb_ai_workers`). Added from the portal: `qb_ai_worker_add` → one-time code → `qb_bridge.py --setup CODE` → `qb_ai_enrol(code, sha256)`. Bridge calls: `qb_ai_hello` (every 20 s: info in, paused/settings/commands out), `qb_ai_claim` (never sends the key; nothing while paused), `qb_ai_finish` (compares in the database), `qb_ai_cmd_done`. Commands are a FIXED list (`pull`, `remove`, `restart`; model names checked by a pattern in the database AND the page): never add a command that runs arbitrary things. Settings only through `qb_ai_clean_settings`. Queue `qb_ai_jobs`, results `qb_ai_checks` (+ `review` ok | fix), commands `qb_ai_commands`; no grants. Tab `#ai`: `portal/bank-ai.js` (loaded before bank.js, labels `qb_ai_*`, styles `qb-ai-`); admins ← `qb_ai_overview()`, teachers ← `qb_ai_mine()`; list `qb_ai_list(kind open | differ | none | agree | reviewed | all, …)` limited by `qb_can`; `qb_ai_review(id, model, ok | fix | undo, note)` puts a question to `fix` with a note starting `JI:`. Automatic check (`portal/sql/130-ai-auto.sql`, replaces `qb_ai_overview` of 129: re-run 130 after 129): `qb_ai_settings` (one row: `auto_model`, `auto_tokens`; `qb_ai_auto_set`), trigger `qb_ai_auto` queues new questions and questions whose prompt/options/answer change (batch `auto`) and resets their `review`; pictures, reading texts and `out` are skipped. Daily notice (`portal/sql/131-ai-digest.sql`, replaces `qb_ai_overview` of 130: re-run 131 after 130): `qb_ai_digest()` (pg_cron `qb-ai-digest` 15:00 Tashkent Mon–Sat, switch `qb_ai_settings.digest` via `qb_ai_digest_set`) sends one notice kind `qb_ai_open` per teacher (qb_people) / admin with flags found since `digest_at`; numbers only, never question text; heading in the notify function. Automatic retry (`portal/sql/134-ai-retry.sql`, replaces `qb_ai_overview` of 133: re-run 134 after 133): BEFORE trigger `qb_ai_auto_retry` on `qb_ai_jobs` catches taken → done; when the saved check has no answer and tokens ≥ 97 % of `max_tokens`, the job goes back to waiting once with `qb_ai_retry_up()` (×1.5, ≤ 32,000), `retried_at` set; done/failed → waiting from anywhere else clears `retried_at`; switch `qb_ai_settings.retry` (`qb_ai_retry_set`). Statistics (`portal/sql/132-ai-stats.sql`, needs 128 + 129): on/off history `qb_ai_seen` (one row per computer and 10-minute slot, written by trigger `qb_ai_seen_log` when `last_seen` changes; busy = `info.inbox` > 0 and not paused; kept 120 days), admin function `qb_ai_stats(days)`; page `portal/bank-ai-stats.js` (`AIS`, loaded after bank-ai.js, closed box `#aiStatsD`, labels `qb_ais_*`, styles `qb-ais-`); API prices for "money saved" live only in `AI_PRICES` there (check them when Anthropic changes prices). Phone + notices (`portal/sql/133-ai-phone.sql`, replaces `qb_ai_claim`/`qb_ai_queue` of 129 and `qb_ai_digest`/`qb_ai_overview` of 131: re-run 133 after 129-131): model names `web:*` are phone models: only `qb_ai_claim_web` hands them out and only for `qb_topics.level = 'm'` (light work, ≤ 3000 tokens, 20-min lease), `qb_ai_claim` skips them, they cannot be `auto_model`, the digest skips their flags; a phone says `info.kind = 'web'` (`w.web` in the overview, state `sleep`). Phone page `portal/ai-worker.html`/`ai-worker.js` (stands alone like checkin.html, labels `TX` inside, styles `ai-worker.css` prefix `aw-`, WebLLM from jsdelivr `LIB`, `MODELS` = web name → WebLLM id; saves `aw-cfg`, `aw-lang`; crash while loading = mark `aw-loading` still there at the next start → list `aw-toobig`, smallest model chosen; `pagehide` clears the mark; `report(state)` sends `qb_ai_hello` at once on join, page open, model change and every state change: `info.state` idle | loading | waiting | solving | paused | hours | stopped | crashed and `info.toobig`, shown as `qb_ai_ws_*` in the computers card). Notices `qb_ai_offline`/`qb_ai_done` to admins from `qb_ai_watch()` (pg_cron `qb-ai-watch` every 10 min, switch `qb_ai_settings.watch`, `qb_ai_batch_told`). Home Screen app: `portal/ai.webmanifest` (id `/portal/ai-check`, start bank.html?app=ai#ai) linked from bank.html, `portal/bank-ai-app.js` (`QAA`, loaded before bank-ai.js; labels `qb_aa_*`, styles `qb-aa-`, local save `qb-aa-hide`; registers sw.js; `QAA.badge` = open count). Second opinion (`portal/sql/135-ai-second-opinion.sql`, replaces qb_ai_claim/_list/_mine/_review/_digest/_overview: re-run 135 after 129, 130, 131, 133 or 134): `qb_ai_settings.judge_model` (`qb_ai_judge_set(model, tokens, backlog)`), trigger `qb_ai_judge` on `qb_ai_checks` queues the judge (batch `judge`) when another model disagrees or finds nothing; `qb_ai_open()` is the ONE rule for "needs a person" (one row per question; cleared when any model agrees with the CURRENT key; `pending` = judge still working, the digest skips those) used by the list, counts and digest; a review closes every model's row of the question. `qb_ai_claim` gives a computer only models in its `info.models`, one model per claim. Phone agreements do not count (`portal/sql/136-ai-phone-not-verified.sql`, re-run after 135): only a non-`web:` model agreeing clears a question, and the judge also gets questions a phone agreed on. The phone reads the chosen option with `pickAnswer` in ai-worker.js (test `tests/unit/ai_pick_test.js`). Tests `check_bank_ai.py`, `tests/rls/129-ai-check.sql`, `tests/rls/130-ai-auto.sql`, `tests/rls/132-ai-stats.sql`, `tests/rls/134-ai-retry.sql`, `tests/rls/135-ai-second-opinion.sql`, `_src/tools/ai-bridge/test_bridge.py`, `tests/rls/133-ai-phone.sql`, `check_ai_worker.py`.
  **No answer key** (`portal/sql/139-dtm-no-key.sql`, replaces qb_set of 110 and qb_save/qb_list of 127: re-run 139 after 110 or 127): `qb_questions.answer` null = no key yet; it can never be `ok` (qb_set error `no answer key yet` + check `qb_questions_ok_needs_key`), so tests never get it. `qb_list(p_status 'nokey')`, `qb_nokey_count()`, page chip `data-st="nokey"` (`NOKEY` in bank.js, null = 139 not run), editor box `nokey`. The AI check queue skips them (trigger `qb_ai_jobs_need_key`; `qb_key_gone` removes waiting jobs when a key is taken away). Next step planned: a "solve" job where the local AI proposes the key and a teacher confirms. Test `tests/rls/139-dtm-no-key.sql`. The broken-question finder ignores a missing key (`portal/sql/140-text-check-no-key.sql` edits `qb_text_problems` of 137 in place: re-run 140 after 137). AI proposes keys (`portal/sql/143-ai-solve-no-key.sql`, re-run after 135, 136 or 139): `qb_ai_settings.solve_models` (1–2 computer models, `qb_ai_solve_set`) → jobs with batch `solve` (the ONLY batch `qb_ai_jobs_need_key` lets through for a question without a key; no picture/text/out, `qb_ai_solvable`), queued by trigger `qb_ai_solve_auto`; answers are ordinary `qb_ai_checks` rows with `bank_answer` null, kept out of `qb_ai_open`/`qb_ai_list('none')` (edited in place); page `suggest()`/`solveBox()` in bank.js ← `qb_ai_suggest(ids)`/`qb_ai_solve_info(subject)`; `qb_key_from_ai(id, a)` writes the key (stays draft) and clears the proposals.
  **Guests: copies per version** (`portal/sql/121-dtm-guest-min.sql`, replaces gx_me/gx_make/gx_admin_settings of 119: re-run 121 after 116, 117 or 119): `gx_settings.min_per_version` (10): `gx_make` refuses fewer copies than versions × that number (error `too few copies`, labels `gx_min`/`gx_e_min`, admin field `qb_g_minv`); it stops cheap copying of the bank.
- **STEM lab**: hub `_src/lab.py` (lab/, cards reuse the games `gm*` styles). Equipment catalogue `_src/stemlab.py`
  (lab/equipment/, prefix `sl`, photos in photos/stemlab/, plain list `ITEMS`). **Jet engine simulator**: `_src/jet.py`
  (lab/jet-engine/, old games/jet-engine/ redirects, prefix `je-`, only in the lab, not on the Games page; on phones `.je-thrbox` is reordered under the gauges and sticky, with mirror buttons `jeStart2`/`jeStop2`). Missions + leaderboard:
  `portal/sql/41-lab.sql` (`lab_start` ticket → `lab_add_score`, `lab_top`; floors in `lab_floor()`, change them if the
  physics changes). Physics in `MODEL`
  (plain JS, tested in Node), page code in `APP`. Teaching model, not manufacturer data. Gauge dials are drawn by the
  script because the build turns repeated inline SVGs into shared icons.
  **Piston engine** (lab/engine/, `_src/enginesim.py`, prefix `es-`): AngeTheGreat's engine-sim (MIT) compiled to WebAssembly,
  files committed in `files/enginesim/` (rebuild steps, patches and `bridge.cpp` in `_src/enginesim/`, see its README).
  Runs in `files/enginesim/worker.js`, sound on the audio thread in `worklet.js` (worker → worklet MessagePort; the worker
  sizes each step from the worklet's buffer). Engine picture from `es_geom()` (layout in bridge.cpp);
  measurement panels from `es_scope()` (cylinder 1, every 2nd step) and `es_fires()` (ignition log); dyno curve kept per engine in `DY`. Engine list `ENGINES`. Controls "cockpit" `.es-cock` inside `.es-main` (grid with view + dash; on phones sticky at the bottom). Driving mode = class `es-drive` on `#esTop` (fixed, fullscreen). Missions `MS`/`msCheck` (localStorage `es_missions_v1`, names in `T["ms"]`), dyno runs saved in `es_dyno_v1`, compare chart `cmpChart`. Files cached by the worker in Cache Storage `es-files-<VER>` (VER = hash of files/enginesim, passed as ?v=); sw.js skips files/enginesim/. Printable worksheet `_src/enginesheet.py` (lab/engine/worksheet/, prefix `ew-`). Keep the credit + all notices (`files/enginesim/THIRD-PARTY-NOTICES.txt`) on the page. Page watchdog
  restarts a silent worker after 4 s; starter times are simulated seconds (`simT`). Test `check_enginesim.py`.
  **Electric circuits**: `_src/circuit.py` (lab/circuit/, prefix `ck-`, styles in style.css): physics in `MODEL` (nodal
  analysis, tested in `portal/tests/unit/circuit_test.js`), page code in `APP`; missions kept in localStorage (`ck_missions_v1`).
- **AI for students** (Dec 2026): `_src/aihub.py` (build alias `AIH`, prefix `bpn-`, styles in style.css, menu key `ai` next to lab):
  hub `ai/` (`LESSONS`, cards reuse `gm*` styles) and lesson `ai/backpropagation/` (`bp_body`): a real 3-4-4-2 network trained in
  the browser, maths in `MODEL` (tested in `portal/tests/unit/backprop_test.js`), page code in `APP`. The YouTube short (`VIDEO`)
  is embedded only after a press, never copied. Its dark panels are skipped by contrast.py (`\.bpn`). A new lesson = page
  function + `LESSONS` + `SUBS` + NAMES/desc/body lines in build.py.
- **Space corner**: `_src/space.py` (hub space/ + sub-pages in `PAGES`: iss/, tonight/, picture/, star-map/, events/; prefix `spc-`,
  styles in style.css, menu next to Games). ISS passes: `ISSM` in `MODEL`, SGP4 from `files/vendor/satellite.min.js` (satellite.js 5, MIT),
  orbit data CelesTrak → wheretheiss.at → copy fetched at build time. Sky maths in `MODEL`
  (tested in `portal/tests/unit/space_test.js`), page code in `APP`; NASA picture of the day (`APOD_KEY`), ISS from
  api.wheretheiss.at, star map iframe from virtualsky.lco.global. Students' photos: list `OBS`, files in photos/space/.
  **Aral Sea from space** (space/aral/): `_src/spacearal.py` (prefix `ar-`), pictures photos/space/aral/<year>.jpg on one
  frame (57.8–62.2 E, 42.3–46.9 N, 660×970); add a year = new picture + `DATES` + `AREA`.
  **Careers in space** (space/careers/): `_src/spacecareers.py` (prefix `cr-`), careers `CAREERS`, quiz `QUIZ`, programme codes
  `PROGS` (rows read from portal/data/uni-<year>.json at build); Uzbekcosmos facts in `T["f1".."f4"]` — check yearly.
  **Weight on other worlds** (space/weight/): `_src/spaceweight.py` (prefix `pw-`), gravity/years in `WORLDS`, planet drawings
  reused from `gamespace._planet`; inputs kept in localStorage `pw_me_v1` only.
  **Moon calendar** (space/moon/): `_src/spacemoon.py` (prefix `mc-`), gets the space module (MODEL, PH, MON, MET) as `sp`.
  **Constellation of the month** (space/constellations/): `_src/spaceconst.py` (prefix `cn-`, gets the space module as `sp`), one entry per
  month in `CONS` (steps ring stars by Hipparcos number, `NAMES` for labels), stars + figures in `_src/data/sky-stars.json`
  (d3-celestial, BSD; `make_sky_stars.py`). Test `check_constellations.py` (needs a build).
- **Games** (`games/`): hub `_src/games.py`, Maths sprint `sprint.py`, quiz games `gamepages.py` and the biology diagram
  game `gamebio.py` (prefix `bio-`) and the space quiz `gamespace.py` (games/space/, prefix `sq-`, facts in `SKY`/`EXPLORE`,
  planets in `PLANETS`) on the 60-second engine `quizkit.py`; leaderboards sql/10, sql/11, sql/41, sql/46 (each new
  game id must be added to `start_game` and the `game_scores` check).
- **Chess** (games/chess/, Dec 2026): page `_src/chess.py` (labels `T`, styles in its own `<style>`, prefix `cz-`) + page code
  `_src/chess_app.js` (inlined; `window.CZ.state()` for tests). Rules in ONE file `portal/chess-core.js` (`CHESS`: 0x88 board,
  `Game`, `replay`), shared by the page, the computer `portal/chess-ai.js` (Web Worker, levels in `LEVELS`) and the Edge Function
  `portal/functions/chess-referee` (holds a copy between `// >>> chess-core.js` markers: after changing the rules run
  `node portal/tests/unit/chess_test.js --sync` and redeploy the function). Online play: `portal/sql/72-chess.sql`
  (`chess_games`, `chess_players`; no table writes from pages, only `chess_new/_join/_move/_resign/_draw/_claim/_dispute`;
  `chess_finish` does Elo; `chess_judge` is service-role only = the referee; `chess_claim`/`chess_dispute` are the spare road when
  the referee cannot be reached; leaderboards `chess_top`, `chess_top_classes` are anon). The page talks to the database with
  plain fetch + the portal token in localStorage (like study/); supabase-js is loaded only for Realtime (`chess_games` changes,
  phrases as broadcast) and the page polls anyway (2.5 s without Realtime). Time settings are listed in THREE places: the check
  on `chess_games.base_s/inc_s`, `chess_new`, and the chips in `onDraw` (chess_app.js). Local saves: `cz_ai_v1`, `cz_two_v1`,
  `cz_beat_v1`, `cz_mode`. Profile tile: `chess_card()` in profile.js. Phase 2 ideas are at the end of the CHANGELOG entry.
  **Chess part 2** (Dec 2026): page code is five files inlined in this order (`PARTS` in chess.py): `chess_app.js` (core; exposes
  `window.CZX` with `MODES`, `HOOKS`, `LBX`), `chess_puzzle.js` (mode `pz`), `chess_learn.js` (mode `ln`, lessons in
  `_src/chess_lessons.py`), `chess_review.js` (worker ids `r<run>:<ply>`), `chess_tour.js` (inside the Online tab). A new mode =
  `X.MODES.<id> = {enter, canMove, human, …}` + a panel id in `PANELS` + a tab in chess.py. Styles of part 2 are `CSS2`.
  Database `portal/sql/73-chess-plus.sql`: puzzles (`chess_puzzles` has no grants; `chess_puzzle()` never returns `sol`;
  `chess_puzzle_move` checks one move; runs in `chess_puzzle_runs`; day → puzzle in `chess_puzzle_no`, puzzle 1 = Mon 7 Dec 2026),
  tournaments (`chess_tours`, `chess_tour_players`, `chess_games.tour_id`; pairing only in `chess_tour_pair`, called from
  `chess_tour_ready` and the 3-second poll `chess_tour`; points added in `chess_finish`), notice `chess_challenge` (group `chess`).
  73 REPLACES `chess_row`, `chess_finish`, `chess_flag_if_late`, `chess_resign`, `chess_new` (72) and `notify_group`,
  `set_my_tg_muted` (63): after re-running 72 or 63, run 73 again. Puzzles: `node _src/chess_puzzles_make.js <seed> <games> <file>`
  (slow, ~5 s a game) then `--merge` → `_src/data/chess-puzzles.json`; the block between `-- >>> puzzles` markers in 73 is made
  from that list (the unit test checks they match). Local saves added: `cz_pz_v1`, `cz_learn_v1`, `cz_theme`.
- **Site watchdog + fixer agent** (Dec 2026): `_src/watch.py` (stdlib only, run by `.github/workflows/site-watch.yml` twice an
  hour and after every build against the LIVE site: `KEY` pages, a rotating slice of the sitemap, same-site links, `RPCS`, certificate, last build)
  keeps ONE issue labelled `site-watch` (the list is also stored in the issue body as `<!-- keep:… -->`; an old problem is
  dropped only after a direct re-check). A new always-needed page or public database function → add it to `KEY` / `RPCS`.
  The daily Claude scheduled task "Kegeyli site fixer" reads that issue and merges its own small fixes (commits start
  `Agent:`, CHANGELOG entries "(agent)"); its rules are `_src/agents/site-fixer.md` (owner chose full hands off; keep
  the limits there). Things it must not do alone go to an issue labelled `needs-owner`.
- **Storage dashboard** (19 Dec 2026, admins only; since sql/153 the Storage tab of control.html, storage.html only redirects): portal `storage.html`/`storage.js` (labels `storage-i18n.js` prefix `sm_`, `sm_title` in i18n.js; styles `storage.css` prefix `smd-`;
  switch `FEATURES.storage`), database `portal/sql/145-storage-dashboard.sql` (`sd_snapshots`/`sd_settings` no grants; page reads only `sd_home(days)`). Edge Function
  `portal/functions/storage-monitor` (verify_jwt OFF, own check: header X-Storage-Cron = `cron_secrets.storage` or an admin token) collects github / supabase / r2 hourly
  (pg_cron `storage-collect`); the Oracle server pushes itself through `sd_oracle_push(key, data)` from `_src/tools/oracle-agent/kq_agent.py` (key made by `sd_oracle_new_key`,
  only sha256 stored; allowed fields listed in the function). Free limits live in `sd_settings.limits`: check them yearly. The `sd_` label prefix is taken (student documents): labels use `sm_`.
  "Where the space goes" (`portal/sql/151-storage-features.sql`, replaces `sd_db_stats`/`sd_home` of 145: re-run 151 after 145): ONE rule `sd_feature(kind, name)` puts every table / R2 top folder
  under a feature; page `featCard()` in storage.js, labels `sm_f_<feature>` (a new feature needs both). Unmatched ones show under "Other" → fix the rule.
  "Clean-up tips" (`portal/sql/152-storage-cleanup.sql`): logs that grow forever, each with an admin switch (OFF by default) in `sd_cleanup`; the tips are a FIXED list in
  `sd_cleanup_tips()` (table, date column, allowed keep days; never let a page name a table); pg_cron `storage-cleanup` (Sun 04:10 Tashkent) → `sd_cleanup_run()` deletes only lines older
  than the chosen days. Page `cleanCard()`/`cleanWire()` in storage.js ← `sd_cleanup_info()`, labels `sm_cl_*` (a new tip = a row in sd_cleanup_tips + `sm_cl_<key>_t`/`_d`).
  Test `portal/tests/ui/check_storage.py`.
- **Control panel** (20 Dec 2026, admins only): portal `control.html`/`control.js` (labels `control-i18n.js` prefix `cp_`, `cp_title` in i18n.js; styles `control.css` prefix `cpn-`; switch `FEATURES.control`),
  database `portal/sql/150-control-panel.sql` (no tables, reads only): lights ok | warn | bad | none are decided ONLY in `cp_state()` (no grants), the page reads `cp_home()`. One exception: in a school holiday the page turns the
  journal light green (`cal.breaks` of data/timetable.json). A new state code needs a label `cp_<tile>_<code>` (the test checks it), a new pg_cron job a label `cp_n_<name with _>`, a new audited table `cp_b_<table>`.
  Website + backup data come from the Edge Function `storage-monitor` (`github.watch` = the `site-watch` issue, `r2.backup` = newest `.dump`). storage.html is in the menu only while it is open. `cp_cron_due()` knows plain
  minute/hour/weekday schedules only. Tests `check_control.py`, `tests/functions/storage_monitor_test.mjs`, `tests/rls/150-control-panel.sql`.
  **Part 2** (`portal/sql/153-control-panel-tools.sql`, REPLACES `is_admin()` of 01 and `cp_home()` of 150: re-run 153 after them): tabs in control.js (`TABS` = id, icon, tool; own icon set `CI`/`ci()`; panes `#cpPane`, Storage = `#cpStorage`
  drawn by storage.js when `window.SM_EMBED` (storage.js is one closed block: `SM.mount/stop/load`); storage.html only redirects). Tools per admin: `cp_team` (no row = all; `cp_tools()` list; `cp_can(tool)` / `cp_can_uid(uid, tool, aal)` for
  functions; a new tool = `cp_tools()` + `TOOLS` in control.js + label `cp_tool_<id>`). Alerts `cp_alert_run()` (pg_cron `cp-alerts`, switches `cp_settings.alerts`, state `cp_alert_state`, kinds `reg_cp_alert`/`reg_cp_ok`).
  Jobs `cp_jobs`/`cp_job_run`/`cp_job_pause` (never return `cron.job.command`). Errors `cp_errors(days)` + `cp_page_errors` (from `errWatch` in config.js via `cp_err_report`). Notice log `cp_notices` ← `notifications.tg_status`/`tg_note`
  (written by `mark()` in functions/notify; a new status needs `NT`/`NT_L` in control.js + `cp_nt_s_*`). Backups through storage-monitor actions `backups`/`backup_url`/`backup_now` (secret `GH_ACTIONS_TOKEN`), log `cp_backup_log`.
  **Two-factor login**: Supabase TOTP MFA; `cp_settings.mfa_required` (switch `cp_mfa_set`, needs aal2); `cp_aal_ok()` inside `is_admin()`; pages: `mfaGate()` in config.js (`getMe`, sessionStorage `kq-mfa-n`) → `mfa.html`/`mfa.js`
  (labels `mfa-i18n.js` `mf_`, styles `mf-` in control.css; `?next=` only a plain portal page). Admin with a lost phone: Team → Reset code (`cp_team_mfa_reset` deletes `auth.mfa_factors`). Emergency: `update public.cp_settings set mfa_required = false;`.
  Telegram code (`portal/sql/154-mfa-telegram-code.sql`, replaces cp_aal_ok/cp_mfa_needed/cp_me/cp_team_list/cp_mfa_set of 153: re-run 154 after 153): `cp_tg_send()` (admin with `telegram_links`; code hash bound to the token's
  `session_id` in `cp_tg_codes`; notice kind `mfa_code`, never muted; mfa.js then calls notify `flush` at once) → `cp_tg_verify(code)` → `cp_tg_sessions` (valid while that row of auth.sessions exists). `cp_strong()` = aal2 OR such a session:
  use it (not the token's aal alone) for every "second step" check; storage-monitor asks `cp_tg_ok(uid, session)`. SMS codes would need a paid Supabase plan (owner checked, Free plan).
  Reminders (`portal/sql/155-mfa-remind.sql`, replaces cp_team_list of 154: re-run 155 after 153/154): `cp_mfa_remind()` (Team tool) → notice `reg_cp_mfa_remind` to admins with neither a verified factor nor `telegram_links`, once per 20 h (`cp_mfa_reminders`, no grants), never to the caller; `cp_team_list()[].reminded`.
  Tests `check_control.py`, `check_mfa.py`, `tests/rls/153-control-panel-tools.sql`, `tests/rls/154-mfa-telegram-code.sql`, `tests/rls/155-mfa-remind.sql`.
- **Backups**: `.github/workflows/db-backup.yml` (weekly, Sun 03:17 Tashkent): pg_dump 17 of schemas public + auth over the
  Session pooler (`SUPABASE_DB_URL` secret) → R2 `kegeyli-private/db-backups/`; keeps 31 days, never fewer than the newest 4.
  Public repo = public logs: never print secrets or data in that workflow.
- **Telegram news archive** (Dec 2026): `_src/tgnews.py` (news/archive/, months `news/archive/YYYY-MM/`, prefix `tga-`, build alias `TGA`;
  post pages `news/archive/<id>/` are small stand-alone pages from `light_page()` in 4 languages, News page styles, skipped by slim.py and search.py)
  fed by `_src/tgimport.py` via `.github/workflows/tg-news.yml` (nightly 23:20 Tashkent, scrapes t.me/s, commits `_src/data/tg/<year>.json`,
  photos → R2 `kegeyli-public/tg/`, secrets `R2_NEWS_*` if set, else the backup's `R2_ACCESS_KEY_ID`/`R2_SECRET_ACCESS_KEY`). Hide posts with `_src/data/tg/hidden.txt`.
  Topics `TOPICS` (news/archive/topic/<slug>/), stats news/archive/stats/, home page cards `TGA.home_cards()` + `TGA.home_otd()` (put together with school news and the blog by `home_news()` in build.py, styles `hn-`), teacher block
  `teacher_section()` (called from tprofile.py), feeds news/archive/feed.xml + /news-sitemap.xml (robots.txt).
  Promoted posts: `_src/tgfeatured.py` (4-language News entries with R2 photos; `IN_NEWS` ids are skipped by the archive).
  Translations: `_src/data/tg/translations.txt` (`TR`, rules at the top of the file); posts without one get a topic title from `KIND_T` and keep
  their own text (`paras()`), and are noindex outside Karakalpak. AI versions in `_src/data/tg/ai.json` (shown only with "checked": true; original always kept). Non-kaa archive copies are noindex. Text cleaner `tgnews.clean()` is the only way post HTML reaches a page; keep it strict.
- **AI assistant** (Dec 2026): chat bubble on every website page, `_src/assistant.py` (build alias `KAI`, prefix `kai-`,
  styles in style.css, switch `ON`; `?ai=1` shows it in one browser while off; history in sessionStorage `kai-h`). Answers from
  Edge Function `portal/functions/assistant` (Verify JWT OFF; secrets `ANTHROPIC_API_KEY`, optional `ASSISTANT_MODEL` (default
  `claude-haiku-5-5`, owner's choice), `ASSISTANT_SALT`): Claude through the official SDK (version pinned in the import), at most 45 s per answer, with two tools, `search_site` (reads `/search-<lang>.json` from search.py)
  and `read_page` (public pages only, never /portal/). No database data reaches it, on purpose (owner chose "public info
  only"). Limits/switch `portal/sql/68-assistant.sql` (`assistant_hit` service_role only, `assistant_settings`). The widget renders
  Markdown itself after escaping everything (`md()` in assistant.py); keep it that way. Test `portal/tests/functions/assistant_test.mjs`.
- **Home birthday band** (Dec 2026): `_src/homebday.py` (`HBD.band`, prefix `hbd-`), first thing in `home_body` and on teachers/ (`link` makes the addresses relative); every teacher in
  `birthdays.BDAY` is in the HTML hidden, the browser shows today's (Tashkent). Fireworks canvas `.hbd-cv` + Web Audio sound
  (needs a first tap), once per visit (sessionStorage `kq-hbd-<date>`), mute in localStorage `kq-hbd-mute`. Engine shared as `birthdays.FX` (`window.KQFX`: show/auto/unlock/setMute;
  any `[data-fx]` button plays it); `birthdays.JS` starts it on teacher pages when a birthday is today.
- **New Year** (Dec 2026): `_src/newyear.py` (build alias `NYR`, prefix `ny-`, own styles + scripts, nothing in style.css). Shown
  1 Dec – 10 Jan (`FROM`/`TO`; the browser does nothing otherwise, `?ny=1` shows it). Two parts:
  `NYR.site(i)` in the page template (every website page): snow engine `window.KQSNOW` (canvas `.ny-cv`, wind from the pointer, snow
  settling on "ledges" given by `KQSNOW.ledges(selector)`, sparkles `KQSNOW.spark`, Santa's sleigh `SANTA` drawn on the same canvas,
  round switch `.ny-tg` on pages without the card); one switch `kq-ny-snow` for all of it.
  `NYR.band` (first thing in `home_body`): countdown to 1 Jan (Tashkent), northern lights, music made with Web Audio (`SONGS`: notes as
  "E5/1", one chord per bar; three public-domain melodies, no files; only after a tap; `kq-ny-music`, `kq-ny-song`), fireworks through
  `birthdays.FX` at zero and once per visit on 1 Jan, wish tree (`portal/sql/78-newyear-wishes.sql`: `ny_wishes` no grants, anon
  `ny_wishes_list` / `ny_wish_add`, admin `ny_wish_hide`; ornament places `SLOTS`; the button stays hidden if the list call fails).
  `window.KQNY.state()` / `KQNY.fireworks()` for the test and for checking by hand.
- **Students' birthdays** (Dec 2026, parents agreed): `_src/studentbday.py` (prefix `sbd-`, reuses `hbd-`/`bdcard` styles):
  today card on home + classes/ + class pages, next-30-days list on classes/ and class pages. Browser calls anon
  `student_birthdays_public(p_days)` (`portal/sql/69-student-birthdays.sql`: name, class, month, day, days_left; never year)
  and `/bd-students.json` ("class|name" → page + photo, `write_map()` at build). No birth dates in the repo.
  Student profile: `SBD.profile()` (chip `#sbdChip`, facts row `#sbdFact`, strip `#sbdBan`) ← anon `student_birthday_public(class, name)`
  (`portal/sql/70`); classpg gets the Supabase address via `ctx["SB"]`.
- **Birthday wishes** (Dec 2026, owner: anyone writes, shown at once): `birthdays.wish_zone()` + `wish_js()` (`window.KQW.mount`,
  prefix `kqw-`) under every birthday card/strip; database `portal/sql/71-birthday-wishes.sql` (`bday_wishes`, no grants; anon
  `bday_wishes_list`/`bday_wish_add` with `forum_text_problem` + 5/device/hour; admin `bday_wish_hide`, `bday_wish_can_hide` via the
  portal token in localStorage). Targets: teacher slug, or `<class>|<full name>` for students (only birthday .. +3 days).
- **Absences** (in the portal since 15 Dec 2026): staff desk = portal page `portal/absence-desk.html` (built by `_src/absdesk.py`,
  not in git; page code `_src/certs/abs/absdesk.js`, labels `TX` in absdesk.py, menu label `ab_title`; old address absence-desk/
  redirects), parents' form `_src/absence.py` (absence/, plain fetch to the database), database `portal/sql/82-absence.sql`: no
  table rights; parents `abs_report()` / `abs_status()` (anon), staff `abs_desk(action, req)` (list | decide | note | setup).
  Class teacher = `teacher_classes.role = 'head'` of the current year (`abs_my_classes()`), all classes for `abs_admin()`
  (= `cert_desk_admin()`). Doctor's notes in `abs_notes` (bytea, logged in `abs_log`). Notices `abs_new` carry the class only.
  Installable app (15 Dec 2026, no SQL): `portal/absence.webmanifest` (own id `/portal/absence-desk`, scope `/portal/`), icons
  `portal/app/abs-*.png` (drawn by `_src/tools/abs_icon.py`), install pictures `abs-shot-*.jpg` (made by the test with
  `MAKE_APP_SHOTS=1`); page part `APP` in absdesk.js (labels `app_*`, styles `aba-`, local saves `abd-app-installed` /
  `abd-app-hide`): header button `#aba-btn`, one-time card `#aba-promo`, sheet with one Install button when the browser gives
  `beforeinstallprompt`, steps otherwise; number of new requests on the app icon (`setAppBadge`); registers `portal/sw.js`.
  The desk needs internet (requests are never kept on the device).
  Parents' app (15 Dec 2026, no SQL): the form page is its own installable app in each language: `<lang>/absence/app.webmanifest`
  (written by build.py from `ABS.manifest()`, id `/<lang>/absence/`, scope the absence/ folder); `_app_head()` in build.py gives
  the form page this manifest instead of the site's; icons + pictures `files/absence-app/` (`_src/tools/abs_icon.py … parents`,
  pictures by the test with `MAKE_APP_SHOTS=1`); install card `#ab-app` + link `#ab-applink` at the end of `JS` in absence.py
  (labels `app_*`, local saves `ab_app_installed` / `ab_app_hide`). Test `portal/tests/ui/check_absence_site.py` (needs a build).
  The old Apps Script (`_src/certs/Absence.gs`, `AbsBot.gs`, Google Sheet "Kegeyli QM – Absences") is no longer used; its bot
  @kegeyliqm_absence_bot was deleted by the owner.
  **In the qatnas bot** (15 Dec 2026, deployment versions 71–72): file `Absence.gs` in the Check-in bot project, copy in
  `_src/bot/Absence.gs` (change the copy and the script together; everything is prefixed `abq` / `ABQ_`, buttons `ka:`).
  Hooks marked `// Absence.gs`: Code.gs `handleUpdate_` (`abqPrivate_`, before `spPrivate_`), `onCallback_` (`ka`),
  `checkMissedClasses` (`abqAuto_`), StudentsParents.gs `spDone_` (`abqParentRows_`). Parents registered through
  StudentsParents.gs report today / tomorrow / both (longer → website form, because of the doctor's note); the class teacher
  (`ABQ_HEADS`: class → name in the Teachers sheet, update each school year; else the bot admins) answers with buttons.
  Database side `portal/sql/83-absence-bot.sql`: `abs_bot_report/_pull/_ack/_decide/_mine(key, …)`, columns `tg_sent_at`,
  `parent_told_at`; the key is made by the bot (`abqSetup`, script property `ABQ_KEY`), only its sha256 is in `abs_settings`.
  New key: `insert into abs_settings values ('enrol_until', now() + interval '15 min')` then run `abqSetup`. Check: `abqCheck`.
  Morning list (`abqMorningAuto_`, from `abqAuto_`; `ABQ_MORNING` 08:00, Mon–Sat, once a day by property `ABQ_MORNING_LAST`,
  not after 11:00): class teachers get the own class, bot admins the whole school; nothing when nobody is away; data from
  `abs_bot_day(key, day)` (`portal/sql/84-absence-day.sql`). It runs from the time trigger, so saving is enough (no new deployment).
  Marking by the teacher (deployment version 72): `/kelmedi` (or `/absent`) and the button under the morning list (`ka:m` → `ka:mc`
  class → `ka:mp` pupil row of the Students sheet → `ka:mt` reason; `abqMarkButton_`): a class teacher for the own class, a bot
  admin for any class; saved by `abs_bot_mark(key, class, pupil, type, name, day)` (`portal/sql/85-absence-mark.sql`) as an
  already accepted row with source Teacher, once per pupil and day. Pupils come from the bot's Students sheet (`spStudents_`).
  Not done yet: weekly report and 5+ days alert of the old bot (AbsBot.gs is the model).
  Tests `portal/tests/rls/82-absence.sql`, `portal/tests/ui/check_absdesk.py`.
- **PIIMA journal copy** (Dec 2026): portal `journal.html`/`journal.js` (labels `journal-i18n.js`, prefix `jr_`, `jr_title` in i18n.js;
  styles `journal.css`, prefix `jr-`; switch `FEATURES.journal`), database `portal/sql/86-journal.sql` (tables `pj_*`, read-only RLS:
  student own marks via `pj_my_piima_ids()`, class `pj_can_class()`, journal `pj_can_journal()`). Filled by the PIIMA bot server
  (private repo Alimbek26/piima-jurnal-bot, `portal_sync.py`; 14:00/20:00 + the Refresh button; `portal.json` `portal_avto: false` in the bot repo = only on request; the bot can be paused with /pauza, resumed with /davom, the Refresh button keeps working while paused) through `pj_ingest_start/_class/_finish` (secret checked
  against `cron_secrets.pj_sync_sha256`). Name matching (`pj_match_teacher`, `pj_match_student`): `pj_norm()` (Latin letters only, Cyrillic transliterated)
  → `pj_key()` first two words (either order) → `pj_skel()` consonant skeleton (Uzbek -yev = Karakalpak -ev, q=k, x=h), used only
  when exactly one person fits; fixes in `pj_teacher_map` and `pj_set_student_match()` (Sync tab). Grades are out of
  `pj_lessons.max_score` (10 for ordinary lessons, 20–50 for BSB/ChSB): the page shows averages on a 10-point scale.
  Tables have grants for `authenticated` only (RLS decides rows); anon has none. `pj_sync.sample` shows the field names PIIMA sent (for topic/NB detection).
  Light copy (default, Dec 2026): one PIIMA request per journal; the two "lesson not added" requests per journal (gap kind 1)
  run only in the FULL copy (`portal_sync.py --full`, or by itself when `natijalar/portal_sync_toliq.txt` is 6.5+ days old);
  the light copy sends `keep_gap_kinds: [1]` and `pj_ingest_class` keeps those gaps (`portal/sql/89-journal-light-sync.sql`,
  re-run after 86). ~460 requests instead of ~1,275.
  `pj_ingest_finish` ends with `analyze` of the `pj_*` tables (each sync rewrites all marks; stale statistics made the page time out).
  Page errors go through `errBox(e, retry)` (plain text for timeouts, Retry button `.jr-retry`); test `portal/tests/ui/check_journal.py`.
  `portal/sql/87-journal-fast-rls.sql`: the read rules on `pj_marks`/`pj_lessons` compare with `pj_my_journal_ids()` /
  `pj_my_lesson_ids()` (worked out once per request); never go back to a per-row function call there (65,000 rows timed out).
  Student page tab "Journal": `portal/student-journal.js` (`SJR`, labels `sjr_*` in students-i18n.js + `jr_*`, styles `sjr-` in
  records.css + journal.css), reads `pj_students` by `student_id` → class journals → lessons + own marks; RLS decides; test
  `portal/tests/ui/check_student_journal.py`.
  Teacher page tab "Journal": `portal/teacher-journal.js` (`TJR`, labels `tjr_*` in journal-i18n.js, tab label `te_tab_journal`,
  styles `tjr-`/`sjr-` in records.css + journal.css): only the teacher themself (`MINE` in teacher.js) and admins; journals by
  `teacher_slug`, grades fetched in pieces of 150 lesson ids; test `portal/tests/ui/check_teacher_journal.py`.
  "Refresh now" button (`portal/sql/88-journal-refresh.sql`, re-run after 86): staff call `pj_request_sync(class|null)` (null =
  whole school, admins only; teachers only classes they see; joins a waiting request; 3-min "just refreshed"), table
  `pj_sync_requests` (no grants). The bot server asks `pj_sync_claim` every ~20 s, runs `portal_sync.py --request <id> [--class X]`,
  which reports `pj_sync_progress` per class and `pj_sync_done`; the page polls `pj_sync_status` (journal.js `askSync`/`followSync`,
  request id kept in sessionStorage `jr-req`, labels `jr_refresh*`/`jr_prog_*`, styles `jr-prog`). Requests older than 30 min = timeout.
- **Journal extras** (16 Dec 2026): dashboard card "Homework" `portal/dash-homework.js` (`HWK`: subject map `MAP` timetable key → PIIMA
  names; styles `hwk-` in dash-today.css; test `tests/unit/homework_test.js`). Journal tab `#abs` (`viewAbs` in journal.js, labels `jr_abs_*`,
  styles `jr-abs*`) ← `pj_abs_view(days)` (`portal/sql/90-journal-absences.sql`; names matched with `pj_abs_same`; never parent name/phone/reason)
  + trigger `abs_requests_notify_subj` → notice `abs_subj` to subject teachers with accounts (class + dates only). Tab `#overview` (admins)
  `portal/journal-overview.js` (`JOV`, loaded BEFORE journal.js, labels `jo_*`, styles `jo-`) ← `pj_overview(term)` (`portal/sql/91`).
  Subject teachers by Telegram: `portal/sql/92` `abs_subj_pull/_ack` (column `abs_requests.subj_sent_at`) ← bot `abs_notify.py` (personal
  account, contacts sheet by PIIMA name; text must not contain «piima»/«kamchilik», or the reminder cleanup deletes it).
  Letters: `journalYear()` in letters-batch.js fills this year's template column (`JSUBJ` → `LD.SUBJ` index, `to5` bands). Test `check_journal_more.py`.
- **Student portfolio** (16 Dec 2026): portal `portfolio.html`/`portfolio.js` (labels `portfolio-i18n.js`, prefix `po_`; `po_title` + notices
  `tk_n_port_*` in i18n.js; styles `portfolio.css`, prefix `po-`; switch `FEATURES.portfolio`), rules without a page `portfolio-core.js` (`PFC`),
  PDF `portfolio-pdf.js` (`PFP`, letterhead from `LD.newDoc` in letters-docs.js), database `portal/sql/93-portfolio.sql`. Entries and PDFs change only
  through `portfolio_save/_delete/_review/_issue/_revoke`; a change by the student goes back to `waiting`; an entry added by staff is confirmed at
  once; books have status `self`. Who reads: `portfolio_can()` = the student, admin, counsellor (`cns_is`), class teacher; a teacher named in
  `confirmer_id` sees only that entry (the same rule is copied in `canReadPortFile` of the files function: change both). The PDF is drawn in the
  student's browser, so `portfolio_issue` keeps its own snapshot and the public `portfolio_verify()` → website `_src/portverify.py`
  (verify/portfolio/, alias `PTV`, prefix `pv-`, reuses `lv-` styles) shows the confirmed entries from it; never trust contents sent by the page.
  School certificates are found by name (`portfolio_name_key`) only when one pupil has that name. `SUBJ` in portfolio-pdf.js is read by portverify.py.
  Photos: `ph` (square) / `pp` (3:4) in portal/data/students.json, found with `PFC.photoOf()` (also by the name in `import_key`); `PFP.photo()` turns the
  WebP into a JPEG for the PDF (R2 allows kegeyliqm.uz by CORS); no photo = dashed frame. Not part of the checked snapshot, only the choice `photo` is.
- **Seminars** (Professional Development Day, 17 Dec 2026, part 1): portal `seminars.html`/`seminars.js` (labels `seminars-i18n.js`, prefix `sem_`; styles
  `seminars.css`, prefix `sem-`; switch `FEATURES.seminars`), database `portal/sql/101-seminars.sql`: tables `sem_*` have no grants, only functions. Managers
  `sem_can_manage()` = admins + director; the trainer saves only topic/about/files (`sem_save`). No attendance rows = "not entered", never "absent".
  Files: purpose `seminars` (private, staff read). Website: `_src/seminars.py` reads `sem_public()` (sql/102, no files, guests or
  attendance) at every build (`_fetch` → `_merge`, joined by date with photos/attended/files/done of `SEMINARS`; saved copy `_src/data/seminars.json`), `live()`
  updates topics on the open page. Schedule and topics are edited in the portal only. Test `check_seminars_site.py` (needs a build).
  Tests `portal/tests/rls/101-seminars.sql`, `portal/tests/ui/check_seminars.py`. Next (one at a time): outside seminars, reminders, QR check-in, yearly report.
- **Orders** (17 Dec 2026, part 1 = class transfer): portal `orders.html`/`orders.js` (labels `orders-i18n.js`, prefix `or_`; styles `orders.css`, prefix `or-`; switch
  `FEATURES.orders`; admins, director, HR), papers `orders-doc.js` (`ORD`: one list of blocks → `toPdf` with pdf-lib and `toWord` with `docx-write.js` `xml`/`images`; always
  Karakalpak), database `portal/sql/103-orders.sql`: `ord_orders` has no grants, only functions. draft → `ord_issue` (number, date, code) → `ord_sign` (scan, purpose
  `orders`; moves the pupils in the same step) | `ord_cancel`. Limit 24 = `ord_limit()`. Parents' names are never sent to the database. Public
  `ord_verify()` → `_src/orderverify.py` (verify/order/, alias `ODV`, reuses `lv-` styles), never a name or class. Legal texts: `order()` in orders-doc.js AND
  `or_law*` labels (with the date they were checked). `portal/sql/104-orders-application.sql` replaces `ord_save`/`ord_issue` (re-run after 103): `data.track` exact | natural,
  `pupils[].applied`; `due()` in orders.js = one working day, Sundays only. Test `portal/tests/ui/check_orders.py`.
  All other kinds (17 Dec 2026): `portal/sql/105-orders-kinds.sql` (replaces ord_home/_issue/_reopen/_sign/_cancel/_delete/_verify: re-run after 103 or 104), ready drafts
  `portal/orders-kinds.js` (`ORK.LIST`, plain data), form `viewText` in orders.js, saved by `ord_text_save`, paper `ORD.textOrder`. "__" in the text = empty place, no number is given.
  `staff_*` kinds: `ord_sees()` (writer, director, HR specialist), own number series. Only class_transfer moves pupils. `portal/sql/106-orders-more-kinds.sql`: 20 more kinds, replaces ord_verify (re-run after 105). A new kind = entry in `ORK.LIST` + the check in sql/105 and 106 + `or_k_*` + `k_*` in
  orderverify.py (`tests/unit/orders_kinds_test.js` checks all four). Copying (no SQL): `#copy<id>` → `ORK.copy()` (dates, school year) + `ORK.staffGone()`, `viewText(null, kind, src)`. Access: `portal/sql/107-orders-access.sql` (re-run after 103, 104 or 105): `ord_role_of()` admin | admin_hr | hr | director from `teachers.task_level`/`position`, `ord_reads`/`ord_writes`
  (HR writes only `staff_*`), page and menu ask `ord_access()` (config.js `ordAccess`, sessionStorage `kq-or`); `ord_move()` = `move_students` without the admin check. Scans: files purpose `orders`, rule in the database `ord_file()` (the files function calls it). Letterhead: state emblem `files/gerb/gerb-uz.png` (never redraw it), no school logo beside it; `HEAD`/`ADDR` in orders-doc.js.
- **Maǵlıwmatnama** (proof of study or work, 17 Dec 2026): portal `spravka.html`/`spravka.js` (labels `spravka-i18n.js`, prefix `spv_`; styles `orders.css` + `spravka.css`, prefix `spv-`; switch
  `FEATURES.spravka`; admins only), words of the paper `spravka-doc.js` (`SPD.blocks`, kaa/uz, no case endings on names or typed text), drawn by `ORD.toPdf/toWord` (`sign.lines/hand` and `qr.url/h/p/ref`
  are the parts another paper may change). Database `portal/sql/109-spravka.sql`: `spv_papers` has no grants; `spv_issue` reads birth date, class and year itself; issued → cancelled only, own numbers per
  year. `students.father_name` is the patronymic (added only when `SPD.isPatr`). Public `spv_verify()` → `_src/spravkaverify.py` (verify/spravka/, alias `SVF`): short name only. Test `check_spravka.py`.
- **Admission requests** (20 Dec 2026, admins only): portal `admission.html`/`admission.js` (labels `admission-i18n.js` prefix `ik_`; styles `orders.css` + `admission.css` prefix `ik-`; switch `FEATURES.admission`),
  database `portal/sql/146-admission-list.sql`: tables `ik_*` have no grants; parents `ik_send(form)` (anon, returns a code; 5 a day per phone, 300 in all), admins `ik_desk(action, req)`. It replaces `menu_counts()` of 95 (re-run 146 after 95).
  Deleting leaves only code, grade, dates and who in `ik_deleted`. Notice `reg_adm_new` carries the grade only. Website form: `apply_form`/`APPLY_JS` in `_src/extra.py` sends to `ik_send` AND by e-mail (one is enough); what the form stores is
  described in `_src/privacy_note.py` (`adm`) and `_src/policies.py`: change them together. "Why our school" and the visit invitation: `_src/admwhy.py` (prefix `awy-`). School booklet PDFs `files/booklet/` (made by `_src/make_booklet.py`; run it again when the admission dates or numbers change). Test `check_admission.py`. Next: status check for parents by code.
- **Parent accounts** (20 Dec 2026, ON since 20 Dec 2026 after the owner confirmed the privacy rules; switches `FEATURES.parents` + `parent_settings.on` (`parent_set_on`); `portal/sql/147-parents.sql` was run, re-run 147 after 116 because both set `profiles_role_check`): page `parent.html`/`parent.js` (stands apart like dtm.html, labels `parent-i18n.js` prefix `par_`, styles `parent.css` prefix `par-`; `?preview=1` shows it while off), student page card `parent-staff.js` (code + printed slip). Role `parent`; links only through a one-time code (`parent_code_make` by the class teacher/admin → `parent_join`); parents read only `parent_children`/`parent_grades`/`parent_homework` (own children, no table). Privacy rules at the top of sql/147: change them there, in parent.js and the CHANGELOG together. login.js/dashboard.js send parents (and pending accounts with metadata `kq_parent`) to parent.html. Way in: login line `.par-door` and registration choice `.seg-go` → `parent.html#signup` (shown by `[data-parents]` in config.js). Whole-class codes: `classDlg` in parent-staff.js (loops `parent_code_make`, one printed sheet). Test `tests/rls/147-parents.sql`.
  Parent Telegram (`portal/sql/149-parent-telegram.sql`, PRIVACY RULE 6 at its top; switch `parent_settings.tg` via `parent_tg_set_on`): card on parent.html (`parent_tg_code`/`_state`/`_off`), evening notice kind `par_day` from `parent_day_notices()` (pg_cron `parent-day` 20:40 Tashkent, `parent_links.told_until`); the notify function allows role `parent`. Parent page app: `portal/parent.webmanifest`, icons `portal/app/par-*` (`_src/tools/par_icon.py`), local save `par-app`. Test `tests/rls/149-parent-telegram.sql`.
- **Website parents page** (20 Dec 2026): parents/ = `EX.body` in `_src/extra.py` + `_src/parentsplus.py` (`PGX`, prefix `pgx-`): account + absence cards and "Coming up" (`PGX.top`, reuses `UPC.events`/`UP_JS`, ids `uplist`/`updata`), extra quick links and the parents' questions (`ctx["pgx_links"]`/`pgx_faq`, built in build.py); the general FAQ stays under "Other questions".
- **Admission strip** (20 Dec 2026): `UPC.adm_strip` in `_src/upcoming.py` (prefix `ast-`, styles in style.css) above the header of every page, only from `ADM_STRIP_FROM` to `ADM_CLOSE` (browser decides; `?ast=1` shows it any day); close = sessionStorage `kq-ast-x`. Update `ADM_STRIP_FROM` with `ADM_OPEN`/`ADM_CLOSE` each year.
- **Home page groups** (20 Dec 2026): `_src/homeplus.py` (build alias `HPL`, prefix `hp-`, own `<style>` in `HPL.CSS`): admission steps (`STEPS_CONFIRMED`, dates from upcoming.py), "Who are you?", "What's happening" tabs over #anhome/#news/#upcoming (built in the page by JS, all shown without JS), "School life" (gallery teaser + video, keeps ids), short contact with map, `FIG_ASOF` under Achievements. Certificate wall shows 6 (`slice(0,6)` in certwall.py).
- **Design round 3** (20 Dec 2026, no SQL): theme switch `setTheme`/`themeNow` in config.js (localStorage `kq-theme`, `html[data-theme]`; every portal page has the one-line head script before style.css: a new page needs it too; dark CSS = `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) … }` + `:root[data-theme="dark"] …`). Dashboard strip `portal/dash-welcome.js` (`WST`, prefix `wst-`, Open-Meteo). Helpers `emptyState`, `skel`, `tableCards` (opt out `.no-cards`), loading bar `.kq-load` (fetch wrapper must stay BEFORE createClient). Pages `timetable.html`/`.js` (prefix `tw-`), `calendar.html`/`.js` (prefix `kc-`), `help.html`/`.js` (prefix `hlp-`, answers in `QA`); labels `tw_title`/`kc_title`/`hlp_title`/`nav_day`/`thm_*`/`gs_door_*` in i18n.js. Page-local label helpers are `Lx` (i18n.js owns `L`). Guest door to dtm.html on index/register = `[data-guests]` (FEATURES.bank).
- **Phone header**: `HDCUT` in build.py + `.hdcut` in style.css: on phones the header shrinks to the menu row when scrolling down.
- **Ped keńes** (pedagogical council, 16 Dec 2026, part 1): portal `pedkenes.html`/`pedkenes.js` (labels `pedkenes-i18n.js`, prefix `pk_`; words of
  the minutes `PKM` kaa/uz; styles `pedkenes.css`, prefix `pk-`; switch `FEATURES.pedkenes`), database `portal/sql/94-pedkenes.sql`: tables `pk_*` have no
  grants, only functions. Writers `pk_can_manage()` = admins, director (`task_level`), secretary (`pk_settings.secretary_slug`). Staff read through
  `pk_get()`, which removes names, speeches and private items. Members: `pk_is_member()` (director, deputies, teachers + exceptions in `pk_roster`);
  `pk_attendance` is the list of one meeting and freezes at `pk_close()`. Quorum `pk_need()` is copied in pedkenes.js (`need`). Rules come from the
  Model Regulation No. 2799 (2/3, 1/3, numbering from August, notice a week ahead). Page saving: `SAVE` (changed fields only, kept on a lost connection).
  Tests `portal/tests/rls/94-pedkenes.sql`, `portal/tests/ui/check_pedkenes.py`. Next: decisions → staff tasks, term report from `pj_*`, work plan, archive.
- **Phone journal** (Dec 2026): `portal/ejournal.html`/`ejournal.js` (labels `ejournal-i18n.js`, prefix `ej_`; styles `ejournal.css`, prefix
  `ej-`; invented class `ejournal-demo.js` for `?demo=1`). Stands apart from the portal login: teachers sign in with PIIMA through the
  journal server `https://jurnal.kegeyliqm.uz` (`API` in ejournal.js; code `jurnal_api.py`, installer `jurnal_api_ornatish.sh`, test
  `testlar/test_jurnal_api.py` in the private repo piima-jurnal-bot; Caddy + systemd `jurnal-api` on the Oracle server). The password is never
  stored; the PIIMA token stays in the server's memory, the phone only has a session key (`ej-sid`). The SERVER enforces own journals, PIIMA's
  day limits and "changed elsewhere" conflicts; never move those checks to the page and never use the bot's admin account there.
  PIIMA: `absentWithCause` true = excused, false = unexcused, null = present. Unsaved grades: localStorage `ej-d-<journal>-<lesson>`.
  Lessons (server v4; `GET /health` shows the version): `addable()` = now (lesson time) | missed (type 2, `missedLessonId`, day limit "simpleLesson") |
  old (type 3, no limit, PIIMA's own list); `edit_lesson` sends the whole lesson back with new texts and checks that the grades did not change;
  PIIMA facts: the calendar plan call returns only rows NOT used yet; lesson types come in one set per school type (`type_list` picks the set the
  journal uses); `typeOfAssessment` 1 none, 10 each term, 20 twice a year, 30 once a year. BSB max = 50 minus the period's other BSB (`test_left`), ChSB = 40, formative (code 2) is never offered. Page: `lessonSheet`, `paneTopics`, `paneFinal`.
  The server is updated through a one-time step in the bot (`bir_marta.py`, raise `VER`); remove that step when the page is finished.
  Short address kegeyliqm.uz/journal (redirect page written at the end of build.py). Installable app: `portal/ejournal.webmanifest` (id `/portal/ejournal`),
  icons `portal/app/ej-*.png` (`_src/tools/ej_icon.py`), pictures `ej-shot-*.jpg` (test with `MAKE_APP_SHOTS=1`), card `appCard` in ejournal.js
  (labels `ej_app_*`, local save `ej-app` = on | hide), registers `portal/sw.js` (page files only, never the journal server's answers).
  Off switch: the bot owner writes `/tjurnal off|on` (bot.py `ejournal_apply`: `systemctl disable|enable --now jurnal-api`; flag
  `ejurnal.flag` > `portal.json` `telefon_jurnal`; always off while the bot is paused). Caddy then answers 502 and the page shows
  `ej_e_paused` (`serverPaused()` at start, 502/503/504 in `api()`). Off for a few hours on 16 Dec 2026, back on the same day (owner).
  Test `portal/tests/ui/check_ejournal.py`.
- **Teacher check-in bot** (@kegeyliqm_qatnas_bot): separate Apps Script, not in this repo; the website reads its
  public `?view=today|month` endpoint and matches teachers by the name list in `_src/attendance.py`.
  The main code is `Code.gs` (~7,100 lines; also PhotoMonitor.gs, StudentsParents.gs, AI.gs, Absence.gs) bound to the Google Sheet "Kegeyli QM — Check-in" (tabs Teachers, Hours,
  Settings, Log, Absences, Laws, …). There is no copy in git and no test copy: an edit is live after Save (time triggers run the
  saved code) plus Deploy → Manage deployments → New version (the Telegram webhook runs the deployed version; v51 on 11 Dec 2026).
  A day's result comes from `evaluateAttendance_` (status ABSENT | WAITING | EXCUSED | PRESENT, flags LATE / EARLY / NO_LEAVE; an
  absence request counts as excused while still pending); `adminGroups_()` is today split into here / left / late / waiting /
  absent / excused, `publicDays_(keys)` is the per-day record the website uses. `checkMissedClasses` runs every 15 minutes and
  calls every `*Auto_` function below; it returns early at night (before 06:00, after 21:00 or the report hour + 1 h).
  `doPost` takes the script lock; an update that cannot get it within 28 s is kept as script property `q_<update_id>` and run by
  the next holder (`drainQueue_`). Check-in time = the Telegram message time (`tapTime_`).
  **Group features (Dec 2026)**, all at the end of the file, texts in `GRP_TX_` (4 languages, read with `gtx_`), posts to the
  teachers' group always in the default language (kaa) through `postToGroup_`:
  morning list `groupAbsentAuto_` (private warning ~15 min before, then "Kelmegenler"; keeps checking for 90 min), midday update
  `groupMiddayAuto_` (only people absent since the morning list), evening `groupEveningSend_` (absent + forgot to press Leave,
  private note to each absent teacher with buttons `ga:was` / `ga:abs`; on Saturday also `groupWeekText_`), "I was at work" →
  admins `gw:m` / `gw:r` (`wasDecide_` writes that date's normal hours to the Log), monthly note to each teacher
  `monthlyNotesAuto_` (first working day), weekly admin alert `patternAuto_` (levels 🟡🟠🔴), daily health message `healthAuto_`.
  Admin panel: "send to group" under every list (`sg:ask:<key>`, `sg:ask:all`), announcements to the group (`an:g`, `an:b`;
  a private mass send is confirmed first, `an:ya` / `an:yb`; "Send later" `al` → where `al:g|a|b` → the admin writes a time
  (`annLaterParse_`, 06:00–20:45) → one script property `annl_<id>` per waiting announcement, sent once by `annLaterAuto_`
  from `checkMissedClasses`, dropped with a notice when over 90 min late, cancel `al:x:<id>`, listed on `/group`), Laws menu `lw` (texts from the Laws tab: A = title, B = text),
  guide `mm:guide` (`ADMIN_GUIDE_`, Karakalpak), status page `/group` with "delete the last group post" (`sg:del`).
  Commands written in the group (bot admins only, silent for others): `/setgroup`, `/grouptime HH:MM | sat HH:MM | off`,
  `/groupmidday`, `/groupevening`, `/groupweek on|off`. Private: `/group`, `/grouptest on|off|morning|midday|evening|week|month|pattern`
  (test mode sends everything to the tester instead of the group/teachers; `gTest_()`), `/health`, `/monthly`, `/pattern`, `/guide`.
  Settings are script properties: `TEACHER_GROUP_ID`, `GROUP_TEST`, `GROUP_LIST_TIME` (09:30), `GROUP_LIST_TIME_SAT` (10:30),
  `GROUP_MIDDAY_TIME` (14:45), `GROUP_EVENING_TIME` (19:00), `GROUP_WEEK`, `MONTHLY_NOTES`, `PATTERN_ALERT`, `HEALTH_CHAT`,
  once-a-day markers `GROUP_*_LAST` / `GROUP_*_SENT`, `GROUP_POSTS` (the bot's last 10 group posts), `was_<row>_<date>` requests.
  **"Forgot to press"** (menu button `mForgot`, inline `fgo`; `forgotFlow_` → check-in now with `p.forgot` → `forgotAsk_` →
  admins `fg:m` / `fg:r` in `forgotDecide_`): approving adds an ARRIVE row at the scheduled start (the earliest ARRIVE of a day
  counts in `evaluateAttendance_`), one request per teacher and day in property `fg_<row>_<date>`.
  **Check-in through the website** (for days without Telegram): page `portal/checkin.html` (stands alone on purpose: no portal
  scripts or login, prefix `wci-`, local saves `kq-wci-dev` / `kq-wci-k`; `?poster=1` = printable QR poster made with `qr.js`)
  posts JSON as text/plain to `<web app>/exec?web=1` → `webApi_` / `webHandle_` (branch at the top of `doPost`, before the
  webhook key check). Pairing: menu button `mWeb` → 6-digit code (cache `wc_<code>`, 10 min, once; 6 wrong tries per phone)
  → page sends code + its device id → key in property `wk_<key>` = {row, name, dev}, `wkr_<row>` = current key (a new
  pairing switches the old phone off). Actions `state | arrive | leave` (`webCheck_`: same radius rule as the bot, Log note
  "WEB", Telegram note to the teacher). Codes and keys travel only in the request body, never in a URL. Test `check_checkin.py`.
  Reading the code from a browser tool is slow (the page-script output filter hides most of it): search for line numbers with a
  script, then read the lines on screen. Close the Apps Script tab after each change: a stale tab blocks the deployments dialog.
- **Student QR attendance bot** (grades 9–11): not in this repo.

## Conventions and traps
- Dates: school time zone is Asia/Tashkent (UTC+5). In portal JS use `localDay()`, never `toISOString()` for "today".
- Every label in 4 languages via `L(kaa, en, uz, ru)`; portal labels in `portal/*-i18n.js`, check names don't
  clash with `portal/i18n.js` (e.g. `sp_*` is the student page).
- CSS class names have collided before (`cm-bar`, `.mn` = certificate text area): give new styles their own prefix.
- Bump the `?v=` version on changed portal scripts in the HTML, or phones keep the old file.
- The repository is public: tests use invented names only.
- `cert_plans` / `cert_tracks` have column grants: use plain insert/update, not upsert.
- `"/"` already opens the portal-wide search (config.js).

## Tests
- `sh portal/tests/run.sh`: SQL files 01–09 (each twice) and 34 on local Postgres + security tests. Files 10+ can't
  be rebuilt from the repo: tables such as `teachers`, `student_exam_certificates`, `issued_certs`, `staff_reports`
  were made by hand in Supabase, so the security tests for 20–29 show "relation does not exist" (known, not new).
  `tests/live-columns.sql` holds stand-ins for other hand-made parts (events.grades/arrive_by, rls_auto_enable()).
  08 can't be re-run after 09 (09 widened `events_public()`).
- `node portal/tests/unit/dtm_test.js`: DTM point rules. `node portal/tests/unit/greet_test.js`: given name on the dashboard welcome card (`greetName` in dashboard.js). `node portal/tests/unit/observe_pick_test.js`: observation plan on real lessons (also runs the real timetable). `node portal/tests/unit/letters_check_test.js`: letter mistake check. `python3 portal/tests/ui/check_letters.py` (pdf-lib, @pdf-lib/fontkit, xlsx and pdfjs-dist in /tmp/pdflib, see its header) and `check_letter_verify_site.py` (needs a build): letter desk. `node portal/tests/unit/blog_test.js`: blog Markdown safety. `node portal/tests/unit/uni_test.js`: university matching. `node portal/tests/unit/jet_test.js`: jet engine simulator physics (`_src/jet.py` MODEL). `node portal/tests/unit/circuit_test.js`: circuit builder physics. `node portal/tests/unit/backprop_test.js`: AI lesson maths (`_src/aihub.py` MODEL). `node portal/tests/unit/today_test.js`: today's lessons card. `python3 portal/tests/ui/check_student_tools.py`: today card, DTM tab, counsellor page. `python3 portal/tests/ui/check_checkin.py`: teacher check-in page with a pretend bot.
- `node portal/tests/unit/chess_test.js`: chess rules (move counts against published numbers), endings, notation, the computer, and that the referee's copy of the rules is current. `node --experimental-strip-types portal/tests/functions/chess_referee_test.mjs`: the referee. `python3 portal/tests/ui/check_chess.py` (needs a build): the page, with an online game between two browser windows.
- `node portal/tests/unit/portfolio_test.js`, `python3 portal/tests/ui/check_portfolio.py`: student portfolio, its PDF and check page (the last part needs a build).
- `python3 portal/tests/ui/check_tests.py`: test practice page (student round, results, review, reviewers); security checks in `portal/tests/rls/79-tests.sql`.
- `node --experimental-strip-types portal/tests/functions/notify_test.mjs`: the notify function with a fake database.
- `python3 portal/tests/ui/check_pages.py`, `check_tasks.py`, `check_certs.py`, `check_cert_layout.py` (certificate designs: no portal style leaking into `.cert`, nothing touching the security line), `check_students.py`, `check_blog.py`, `check_blog_site.py`, `check_forum_site.py` (both need a build), `check_chat.py`, `check_library.py`, `check_library_site.py` (needs a build), `check_psych.py`, `check_psych_parents_site.py` (needs a build), `check_observe.py` (run with `PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS=1` for its service-worker part), `check_jet.py`, `check_enginesim.py`, `check_newyear_site.py` (need a build): pages in headless Chrome with
  `fake-supabase.js` (set `CHROME=/usr/bin/google-chrome` if Playwright's own browser is missing).
