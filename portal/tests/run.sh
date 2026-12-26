#!/bin/sh
# Runs every portal SQL file on a fresh local PostgreSQL (twice, to prove they are safe to re-run),
# then the security tests in tests/rls/. Usage: sh portal/tests/run.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd); SQL="$HERE/../sql"
PGBIN=${PGBIN:-/usr/lib/postgresql/16/bin}; DATA=${PGDATA_TEST:-/tmp/kq-pg}; PORT=${PGPORT_TEST:-54329}
if [ ! -f "$DATA/PG_VERSION" ]; then
  mkdir -p "$DATA"; chown postgres "$DATA" 2>/dev/null || true
  su postgres -c "$PGBIN/initdb -D $DATA -A trust -U postgres" >/dev/null
fi
su postgres -c "$PGBIN/pg_ctl -D $DATA -o '-p $PORT -k /tmp' -l $DATA/log status" >/dev/null 2>&1 || \
  su postgres -c "$PGBIN/pg_ctl -D $DATA -o '-p $PORT -k /tmp' -l $DATA/log -w start" >/dev/null
export PGOPTIONS="-c client_min_messages=warning"
P="psql -h /tmp -p $PORT -U postgres -v ON_ERROR_STOP=1 -q"
$P -d postgres -c "drop database if exists kq_test" -c "create database kq_test"
$P -d kq_test -f "$HERE/stubs.sql"
# 01-05 were installed before the "safe to run twice" rule; files from 06 on must survive a second run.
# Each file runs twice in a row (01-05 once: they were installed before the "safe to run twice" rule).
# Note: 08 cannot be re-run AFTER 09 (09 widened events_public()); re-run 09 instead.
for f in "$SQL"/0*.sql; do
  $P -d kq_test -f "$f" >/dev/null || { echo "FAILED in $f"; exit 1; }
  case "$(basename "$f")" in 0[1-5]-*) ;; *) $P -d kq_test -f "$f" >/dev/null || { echo "FAILED in $f (second run)"; exit 1; };; esac
  case "$(basename "$f")" in 08-*) $P -d kq_test -f "$HERE/live-columns.sql" >/dev/null;; esac
done
# 34 (Telegram timer) needs only the notifications table: a stand-in is made if the files above did not make it
$P -d kq_test -c "create table if not exists public.notifications (id bigint generated always as identity primary key, user_id uuid not null, kind text not null, title text not null, body text, link text, read_at timestamptz, tg_sent_at timestamptz, created_at timestamptz not null default now())" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/34-notify-cron.sql" >/dev/null || { echo "FAILED in 34-notify-cron.sql (run $i)"; exit 1; }; done
# 35 (student documents) needs only 06 (students, classes, helpers)
for i in 1 2; do $P -d kq_test -f "$SQL/35-student-documents.sql" >/dev/null || { echo "FAILED in 35-student-documents.sql (run $i)"; exit 1; }; done
# 36 (import graduates) needs only 06
for i in 1 2; do $P -d kq_test -f "$SQL/36-import-graduates.sql" >/dev/null || { echo "FAILED in 36-import-graduates.sql (run $i)"; exit 1; }; done
# 37 (blog) needs 01, 03, 06 and the notifications table
for i in 1 2; do $P -d kq_test -f "$SQL/37-blog.sql" >/dev/null || { echo "FAILED in 37-blog.sql (run $i)"; exit 1; }; done
# 38 (forum on the website) needs 05
for i in 1 2; do $P -d kq_test -f "$SQL/38-forum-public.sql" >/dev/null || { echo "FAILED in 38-forum-public.sql (run $i)"; exit 1; }; done
# 39 (blog published at once) needs 37
for i in 1 2; do $P -d kq_test -f "$SQL/39-blog-instant.sql" >/dev/null || { echo "FAILED in 39-blog-instant.sql (run $i)"; exit 1; }; done
# 40 (student chat) needs 06, 20 and 38
for i in 1 2; do $P -d kq_test -f "$SQL/40-chat.sql" >/dev/null || { echo "FAILED in 40-chat.sql (run $i)"; exit 1; }; done
# 41 (STEM lab missions leaderboard)
for i in 1 2; do $P -d kq_test -f "$SQL/41-lab.sql" >/dev/null || { echo "FAILED in 41-lab.sql (run $i)"; exit 1; }; done
# 42 (school library) needs 03, 06 and the notifications table; 44 (library import) needs 42
for i in 1 2; do $P -d kq_test -f "$SQL/42-library.sql" >/dev/null || { echo "FAILED in 42-library.sql (run $i)"; exit 1; }; done
# 43 (school psychologist) needs 03, 06 and the notifications table
for i in 1 2; do $P -d kq_test -f "$SQL/43-psych.sql" >/dev/null || { echo "FAILED in 43-psych.sql (run $i)"; exit 1; }; done
for i in 1 2; do $P -d kq_test -f "$SQL/44-library-import.sql" >/dev/null || { echo "FAILED in 44-library-import.sql (run $i)"; exit 1; }; done
# 183 (the magazine in the library) needs 42
for i in 1 2; do $P -d kq_test -f "$SQL/183-library-magazine.sql" >/dev/null || { echo "FAILED in 183-library-magazine.sql (run $i)"; exit 1; }; done
# 184 (reminders for late magazines) needs 183
for i in 1 2; do $P -d kq_test -f "$SQL/184-library-mag-remind.sql" >/dev/null || { echo "FAILED in 184-library-mag-remind.sql (run $i)"; exit 1; }; done
# 185 (shelf check of the magazine) needs 183
for i in 1 2; do $P -d kq_test -f "$SQL/185-library-mag-check.sql" >/dev/null || { echo "FAILED in 185-library-mag-check.sql (run $i)"; exit 1; }; done
# 49 (psychologist: admins read everything, an admin may be the psychologist) needs 43
for i in 1 2; do $P -d kq_test -f "$SQL/49-psych-admins.sql" >/dev/null || { echo "FAILED in 49-psych-admins.sql (run $i)"; exit 1; }; done
# 52 (teacher referrals to the psychologist) needs 43 and 49
for i in 1 2; do $P -d kq_test -f "$SQL/52-psych-referrals.sql" >/dev/null || { echo "FAILED in 52-psych-referrals.sql (run $i)"; exit 1; }; done
# 55 (psychologist: watch list, group sessions, parents' requests) needs 43, 49, 52
for i in 1 2; do $P -d kq_test -f "$SQL/55-psych-more.sql" >/dev/null || { echo "FAILED in 55-psych-more.sql (run $i)"; exit 1; }; done
# 64 (meetings with the counsellor) needs 03, 06 and the notifications table
for i in 1 2; do $P -d kq_test -f "$SQL/64-counsel.sql" >/dev/null || { echo "FAILED in 64-counsel.sql (run $i)"; exit 1; }; done
# 66 (articles) needs 01, 03, 37 (blog_slug) and the notifications table
for i in 1 2; do $P -d kq_test -f "$SQL/66-articles.sql" >/dev/null || { echo "FAILED in 66-articles.sql (run $i)"; exit 1; }; done
# 67 (course certificate requests) needs 01, 20 and three parts of 29 (stand-ins in stubs-29.sql)
$P -d kq_test -f "$HERE/stubs-29.sql" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/67-course-certs.sql" >/dev/null || { echo "FAILED in 67-course-certs.sql (run $i)"; exit 1; }; done
# 68 (AI assistant limits) needs 01
for i in 1 2; do $P -d kq_test -f "$SQL/68-assistant.sql" >/dev/null || { echo "FAILED in 68-assistant.sql (run $i)"; exit 1; }; done
# 72 (chess) needs 01 and 03
for i in 1 2; do $P -d kq_test -f "$SQL/72-chess.sql" >/dev/null || { echo "FAILED in 72-chess.sql (run $i)"; exit 1; }; done
# 73 (chess: puzzles, tournaments, notice) needs 72 and the notifications table
for i in 1 2; do $P -d kq_test -f "$SQL/73-chess-plus.sql" >/dev/null || { echo "FAILED in 73-chess-plus.sql (run $i)"; exit 1; }; done
# 79 (test practice) needs 01, 03 and 06; 80 (first batch of questions) needs 79
for i in 1 2; do $P -d kq_test -f "$SQL/79-tests.sql" >/dev/null || { echo "FAILED in 79-tests.sql (run $i)"; exit 1; }; done
# 110 (question bank for the DTM paper tests) needs only 01
for i in 1 2; do $P -d kq_test -f "$SQL/110-dtm-bank.sql" >/dev/null || { echo "FAILED in 110-dtm-bank.sql (run $i)"; exit 1; }; done
# 111 (test builder) needs 110 and the plans of 28 (stand-in if 28 has not run here)
$P -d kq_test -c "create table if not exists public.cert_plans (student_id uuid primary key references public.students(id) on delete cascade, block1 text, block2 text, native text)" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/111-dtm-tests.sql" >/dev/null || { echo "FAILED in 111-dtm-tests.sql (run $i)"; exit 1; }; done
for i in 1 2; do $P -d kq_test -f "$SQL/112-dtm-results.sql" >/dev/null || { echo "FAILED in 112-dtm-results.sql (run $i)"; exit 1; }; done
for i in 1 2; do $P -d kq_test -f "$SQL/113-dtm-certs.sql" >/dev/null || { echo "FAILED in 113-dtm-certs.sql (run $i)"; exit 1; }; done
# 128-132 (AI check of the bank) need 110 and the picture/text columns of 127 (stand-ins: 127 needs files that do not run here)
$P -d kq_test -c "alter table public.qb_questions add column if not exists image text, add column if not exists passage_id bigint" >/dev/null
for f in 128-ai-check 129-ai-check-controls 130-ai-auto 131-ai-digest 132-ai-stats 133-ai-phone 134-ai-retry 135-ai-second-opinion 136-ai-phone-not-verified 137-qb-text-check; do for i in 1 2; do $P -d kq_test -f "$SQL/$f.sql" >/dev/null || { echo "FAILED in $f.sql (run $i)"; exit 1; }; done; done
# 138 (AI check priority) also reads the tests of 119 (archived) and of other schools (116): stand-ins when those files did not run here
$P -d kq_test -c "alter table public.qx_exams add column if not exists archived boolean not null default false" \
  -c "create table if not exists public.gx_tests (id bigint generated always as identity primary key, held_on date not null)" \
  -c "create table if not exists public.gx_booklets (id bigint generated always as identity primary key, test_id bigint not null references public.gx_tests(id) on delete cascade, no int not null, items jsonb not null)" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/138-ai-priority.sql" >/dev/null || { echo "FAILED in 138-ai-priority.sql (run $i)"; exit 1; }; done
# 139 (questions without an answer key) needs 110, 128-135 and the texts table of 127 (stand-in)
$P -d kq_test -c "create table if not exists public.qb_passages (id bigint generated always as identity primary key, subject text, lang text, title text, body text)" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/139-dtm-no-key.sql" >/dev/null || { echo "FAILED in 139-dtm-no-key.sql (run $i)"; exit 1; }; done
for i in 1 2; do $P -d kq_test -f "$SQL/140-text-check-no-key.sql" >/dev/null || { echo "FAILED in 140-text-check-no-key.sql (run $i)"; exit 1; }; done
for i in 1 2; do $P -d kq_test -f "$SQL/143-ai-solve-no-key.sql" >/dev/null || { echo "FAILED in 143-ai-solve-no-key.sql (run $i)"; exit 1; }; done
# 171 (national certificate kinds) needs 110, 139 and the spot-check table of 126 (stand-in)
$P -d kq_test -c "create table if not exists public.qb_spot (question_id bigint primary key)" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/171-qb-national-cert.sql" >/dev/null || { echo "FAILED in 171-qb-national-cert.sql (run $i)"; exit 1; }; done
for i in 1 2; do $P -d kq_test -f "$SQL/80-tests-english-term2.sql" >/dev/null || { echo "FAILED in 80-tests-english-term2.sql (run $i)"; exit 1; }; done
# 82 (absence requests in the portal) needs 01, 06, the notifications table and two parts of 29 (stubs-29.sql); telegram_links is from 20
$P -d kq_test -c "create table if not exists public.telegram_links (profile_id uuid primary key, chat_id bigint not null unique, username text, linked_at timestamptz not null default now())" >/dev/null
for i in 1 2; do $P -d kq_test -f "$SQL/82-absence.sql" >/dev/null || { echo "FAILED in 82-absence.sql (run $i)"; exit 1; }; done
echo "SQL files: all ran (06+ twice) without errors"
for f in "$HERE"/rls/*.sql; do case "$(basename "$f")" in 45-letters*|51-letters*|53-*|54-*|56-*|57-*|58-*|62-*|63-*|93-*|94-*|95-*|96-*|100-*|101-*|102-*|103-*|104-*|105-*|106-*|109-*|147-*|149-*|179-*|180-*|181-*|182-*|186-*|187-*|190-*|209-*) continue;; esac; $P -d kq_test -At -f "$f" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"; done
# 93 (student portfolio) needs 06, 42, 64, the notifications table and hand-made tables (stand-ins below): on its own copy
$P -d postgres -c "drop database if exists kq_port" -c "create database kq_port template kq_test" >/dev/null
$P -d kq_port -c "create table if not exists public.files (id uuid primary key default gen_random_uuid(), visibility text not null, key text not null, name text not null, mime text not null, size bigint, purpose text not null, status text not null, owner_id uuid not null, created_at timestamptz not null default now())" \
  -c "create table if not exists public.student_exam_certificates (id bigint generated always as identity primary key, student_id uuid not null, subject text, cert_type text, level text, result text, valid_from date, valid_to date, doc_date date, verified boolean)" \
  -c "drop table if exists public.issued_certs cascade" -c "create table public.issued_certs (id text primary key, name text not null, cls text not null default '', type text not null, reason text not null, issue_date date not null, status text not null, deleted_at timestamptz)" \
  -c "create table if not exists public.teachers (slug text primary key, full_name text not null, subject text, profile_id uuid)" \
  -c "grant select on public.student_exam_certificates to authenticated" >/dev/null
for i in 1 2; do $P -d kq_port -f "$SQL/93-portfolio.sql" >/dev/null || { echo "FAILED in 93-portfolio.sql (run $i)"; exit 1; }; done
$P -d kq_port -At -f "$HERE/rls/93-portfolio.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 95 (numbers in the menu) needs 79, 82, 93 and two tables from 22 and 29/76 (stand-ins): same copy
$P -d kq_port -c "alter table public.issued_certs add column if not exists stamp_req_at timestamptz" \
  -c "create table if not exists public.staff_reports (id bigint generated always as identity primary key, author_id uuid, reviewer_id uuid, status text not null)" >/dev/null
for i in 1 2; do $P -d kq_port -f "$SQL/95-menu-counts.sql" >/dev/null || { echo "FAILED in 95-menu-counts.sql (run $i)"; exit 1; }; done
$P -d kq_port -At -f "$HERE/rls/95-menu-counts.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 45 (recommendation letter desk) on a copy that also has 14, 20 and 27. 14 and 20 stop part-way on hand-made pieces
# (name_words_fit, staff task kinds) after making what 27/45 need (teachers, task_notify); teachers.position is a stand-in.
$P -d postgres -c "drop database if exists kq_letters" -c "create database kq_letters template kq_test" >/dev/null
Q="psql -h /tmp -p $PORT -U postgres -q -d kq_letters"
$Q -f "$SQL/14-teachers.sql" >/dev/null 2>&1; $Q -c "alter table public.teachers add column if not exists position text" >/dev/null
$Q -f "$SQL/20-staff-tasks.sql" >/dev/null 2>&1
$P -d kq_letters -f "$SQL/27-university-applications.sql" >/dev/null || { echo "FAILED in 27-university-applications.sql"; exit 1; }
$P -d kq_letters -At -f "$HERE/rls/27-university-applications.sql" >/dev/null 2>&1
# 96 (university details) needs 27
for i in 1 2; do $P -d kq_letters -f "$SQL/96-university-info.sql" >/dev/null || { echo "FAILED in 96-university-info.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/96-university-info.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 97 (university finder) needs 96
for i in 1 2; do $P -d kq_letters -f "$SQL/97-university-finder.sql" >/dev/null || { echo "FAILED in 97-university-finder.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/97-university-finder.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 98 (more universities) needs 97
for i in 1 2; do $P -d kq_letters -f "$SQL/98-more-universities.sql" >/dev/null || { echo "FAILED in 98-more-universities.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/98-more-universities.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 99 (more universities, part 2) needs 97
for i in 1 2; do $P -d kq_letters -f "$SQL/99-more-universities-2.sql" >/dev/null || { echo "FAILED in 99-more-universities-2.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/99-more-universities-2.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 100 (more universities, part 3) needs 97
for i in 1 2; do $P -d kq_letters -f "$SQL/100-more-universities-3.sql" >/dev/null || { echo "FAILED in 100-more-universities-3.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/100-more-universities-3.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
for i in 1 2; do $P -d kq_letters -f "$SQL/45-letters.sql" >/dev/null || { echo "FAILED in 45-letters.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/45-letters.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
for i in 1 2; do $P -d kq_letters -f "$SQL/51-letters-plus.sql" >/dev/null || { echo "FAILED in 51-letters-plus.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/51-letters-plus.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 53 (lesson observations) needs 14 (teachers) and 20 (notifications): same copy
for i in 1 2; do $P -d kq_letters -f "$SQL/53-observe.sql" >/dev/null || { echo "FAILED in 53-observe.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/53-observe.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 54 (lesson observations part 2) needs 53
for i in 1 2; do $P -d kq_letters -f "$SQL/54-observe-plus.sql" >/dev/null || { echo "FAILED in 54-observe-plus.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/53-observe.sql" 2>&1 | grep -E "FAIL|ERROR" | sed "s/^/after 54: /"
$P -d kq_letters -At -f "$HERE/rls/54-observe-plus.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 63 (profile extras, Telegram notice settings) needs 14 (teachers), 20 (notifications) and 05 (forum): same copy
for i in 1 2; do $P -d kq_letters -f "$SQL/63-profile-plus.sql" >/dev/null || { echo "FAILED in 63-profile-plus.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/63-profile-plus.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 94 (Ped keńes) needs 14 (teachers; kind and task_level are stand-ins) and 20 (notifications): same copy
$Q -c "alter table public.teachers add column if not exists kind text default 'teacher', add column if not exists task_level text" >/dev/null
for i in 1 2; do $P -d kq_letters -f "$SQL/94-pedkenes.sql" >/dev/null || { echo "FAILED in 94-pedkenes.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/94-pedkenes.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 101 (seminars) needs 14 (teachers; kind and task_level are the stand-ins of 94): same copy
for i in 1 2; do $P -d kq_letters -f "$SQL/101-seminars.sql" >/dev/null || { echo "FAILED in 101-seminars.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/101-seminars.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 102 (seminars for the website) needs 101
for i in 1 2; do $P -d kq_letters -f "$SQL/102-seminars-public.sql" >/dev/null || { echo "FAILED in 102-seminars-public.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/102-seminars-public.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 103 (orders) needs 06 and 14 (teachers): same copy
for i in 1 2; do $P -d kq_letters -f "$SQL/103-orders.sql" >/dev/null || { echo "FAILED in 103-orders.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/103-orders.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 104 (orders: direction, application date) needs 103; the checks of 103 must still hold
for i in 1 2; do $P -d kq_letters -f "$SQL/104-orders-application.sql" >/dev/null || { echo "FAILED in 104-orders-application.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/104-orders-application.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 105 (orders: all kinds) needs 103 and 104; their checks must still hold
for i in 1 2; do $P -d kq_letters -f "$SQL/105-orders-kinds.sql" >/dev/null || { echo "FAILED in 105-orders-kinds.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/105-orders-kinds.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 106 (orders: 20 more kinds) needs 105; their checks must still hold
for i in 1 2; do $P -d kq_letters -f "$SQL/106-orders-more-kinds.sql" >/dev/null || { echo "FAILED in 106-orders-more-kinds.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/106-orders-more-kinds.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 107 (orders: the director and HR without an admin account) needs 106; their checks must still hold
for i in 1 2; do $P -d kq_letters -f "$SQL/107-orders-access.sql" >/dev/null || { echo "FAILED in 107-orders-access.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/107-orders-access.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 109 (maǵlıwmatnama) needs 103 and the hand-made staff list (stand-in)
$P -d kq_letters -c "create table if not exists public.staff_records (eduerp_person_id bigint primary key, teacher_slug text, full_name text not null, positions jsonb, birth_date date)" -c "alter table public.students add column if not exists father_name text" >/dev/null
for i in 1 2; do $P -d kq_letters -f "$SQL/109-spravka.sql" >/dev/null || { echo "FAILED in 109-spravka.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/109-spravka.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 179 (incoming letters) needs 107 (who may), 14 (teachers) and 20 (notifications); ec_price of 174 is a stand-in when missing
$P -d kq_letters -c "do \$\$ begin if to_regprocedure('public.ec_price(text)') is null then execute 'create function public.ec_price(p text) returns jsonb language sql immutable as \$f\$ select ''{\"in\": 2, \"out\": 10}''::jsonb \$f\$'; end if; end \$\$" >/dev/null
for i in 1 2; do $P -d kq_letters -f "$SQL/179-inbox-letters.sql" >/dev/null || { echo "FAILED in 179-inbox-letters.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/107-orders-access.sql" 2>&1 | grep -E "FAIL|ERROR" | sed "s/^/after 179: /"
$P -d kq_letters -At -f "$HERE/rls/179-inbox-letters.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 180 (incoming letters part 2) needs 179 (+ teachers.task_level, the stand-in of 94); the checks of 179 must still hold
for i in 1 2; do $P -d kq_letters -f "$SQL/180-inbox-plus.sql" >/dev/null || { echo "FAILED in 180-inbox-plus.sql (run $i)"; exit 1; }; done
$P -d kq_letters -At -f "$HERE/rls/179-inbox-letters.sql" 2>&1 | grep -E "FAIL|ERROR" | sed "s/^/after 180: /"
$P -d kq_letters -At -f "$HERE/rls/180-inbox-plus.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 182 (university match for counsellors of other schools) needs 116 (guest accounts), 27/96/97 (universities) and 175 (um_runs): stand-ins on its own copy
$P -d postgres -c "drop database if exists kq_gm" -c "create database kq_gm template kq_test" >/dev/null
$P -d kq_gm -c "alter table public.profiles drop constraint if exists profiles_role_check" -c "alter table public.profiles add constraint profiles_role_check check (role in ('pending', 'student', 'teacher', 'admin', 'blocked', 'guest'))" \
  -c "create table if not exists public.gx_accounts (profile_id uuid primary key references public.profiles(id) on delete cascade, full_name text not null, school text not null, region text, phone text, status text not null default 'waiting', credits int not null default 0, note text, created_at timestamptz not null default now(), decided_at timestamptz, decided_by uuid)" \
  -c "create table if not exists public.gx_settings (key text primary key, value text not null)" \
  -c "create table if not exists public.gx_tests (id bigint generated always as identity primary key, held_on date not null)" -c "alter table public.gx_tests add column if not exists owner uuid, add column if not exists created_at timestamptz not null default now()" \
  -c "create table if not exists public.gx_ledger (id bigint generated always as identity primary key, profile_id uuid, delta int, kind text, amount int, note text, test_id bigint, done_by uuid, done_at timestamptz default now())" \
  -c "create or replace function public.gx_set_int(p_key text) returns int language sql stable security definer set search_path = '' as \$\$ select coalesce((select value::int from public.gx_settings where key = p_key and value ~ '^\d{1,6}\$'), 0) \$\$" \
  -c "create table if not exists public.universities (id bigint generated always as identity primary key, name text not null, country text not null, city text, deadline date, tests text, ielts_min numeric(2,1), sat_min int, study_langs text[], scholarship text, scholarship_note text, cost_year numeric, cost_currency text, info_note text, info_checked_on date)" \
  -c "create table if not exists public.ec_settings (id int primary key default 1, model text not null default 'claude-haiku-5-5', day_n int not null default 40, month_usd numeric not null default 5)" -c "insert into public.ec_settings (id) values (1) on conflict do nothing" \
  -c "create table if not exists public.ec_reviews (id bigint generated always as identity primary key, cost numeric not null default 0, created_at timestamptz not null default now())" \
  -c "create or replace function public.ec_price(p_model text) returns jsonb language sql immutable as \$\$ select '{\"in\": 0.10, \"out\": 0.50}'::jsonb \$\$" \
  -c "create table if not exists public.um_runs (id bigint generated always as identity primary key, student_id uuid not null references public.students(id) on delete cascade, lang text not null default 'en', model text not null, status text not null default 'working', facts jsonb not null, result jsonb, err text, in_tok int not null default 0, out_tok int not null default 0, cost numeric not null default 0, created_by uuid default auth.uid() references public.profiles(id) on delete set null, created_at timestamptz not null default now(), done_at timestamptz)" \
  -c "alter table public.um_runs enable row level security" -c "revoke all on public.um_runs from public, anon, authenticated" \
  -c "create or replace function public.ec_month_spent() returns numeric language sql stable security definer set search_path = '' as \$\$ select coalesce((select sum(cost) from public.ec_reviews), 0) + coalesce((select sum(cost) from public.um_runs), 0) \$\$" \
  -c "create or replace function public.um_finish(p_id bigint, p_result jsonb, p_in int, p_out int, p_err text) returns jsonb language plpgsql security definer set search_path = '' as \$\$ declare v_model text; v_p jsonb; v_cost numeric; begin select model into v_model from public.um_runs where id = p_id and status = 'working'; if v_model is null then return jsonb_build_object('ok', false); end if; v_p := public.ec_price(v_model); v_cost := (coalesce(p_in, 0) * (v_p->>'in')::numeric + coalesce(p_out, 0) * (v_p->>'out')::numeric) / 1000000; update public.um_runs set status = case when p_result is null then 'failed' else 'done' end, result = p_result, err = left(p_err, 500), in_tok = coalesce(p_in, 0), out_tok = coalesce(p_out, 0), cost = v_cost, done_at = now() where id = p_id; return jsonb_build_object('ok', true, 'cost', v_cost); end \$\$" >/dev/null
for i in 1 2; do $P -d kq_gm -f "$SQL/182-uni-match-guests.sql" >/dev/null || { echo "FAILED in 182-uni-match-guests.sql (run $i)"; exit 1; }; done
$P -d kq_gm -At -f "$HERE/rls/182-uni-match-guests.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 186 (other schools: approval in one step, number in the menu) on the same copy
$P -d kq_gm -c "alter table public.profiles add column if not exists requested_role text, add column if not exists phone text" -c "create table if not exists public.teachers (id bigint, profile_id uuid)" \
  -c "create or replace function public.reg_notify_admins(p_kind text, p_title text, p_body text, p_link text) returns void language sql security definer set search_path = '' as \$\$ insert into public.notifications (user_id, kind, title, body, link) select id, p_kind, p_title, p_body, p_link from public.profiles where role = 'admin' \$\$" >/dev/null
for i in 1 2; do $P -d kq_gm -f "$SQL/186-guests-menu.sql" >/dev/null || { echo "FAILED in 186-guests-menu.sql (run $i)"; exit 1; }; done
$P -d kq_gm -At -f "$HERE/rls/186-guests-menu.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 187 (suggested universities) on the same copy: the school's side needs 175's helpers, uni_applications and the columns of 96/97
$P -d kq_gm -c "alter table public.universities add column if not exists subjects text[], add column if not exists docs jsonb, add column if not exists website text" \
  -c "create table if not exists public.uni_applications (id bigint generated always as identity primary key, student_id uuid not null references public.students(id) on delete cascade, university_id bigint not null references public.universities(id), program text, intake_year int, category text, stage text not null default 'considering', deadline date, checklist jsonb not null default '[]')" \
  -c "create or replace function public.ec_can() returns boolean language sql stable security definer set search_path = '' as \$\$ select coalesce(public.is_admin(), false) \$\$" \
  -c "create or replace function public.um_day_left() returns int language sql security definer set search_path = '' as \$\$ select 40 \$\$" \
  -c "create or replace function public.um_facts(p_student uuid) returns jsonb language sql stable security definer set search_path = '' as \$\$ select jsonb_build_object('grade', 11, 'certificates', '[]'::jsonb, 'averages', '[]'::jsonb, 'applications', '[]'::jsonb) \$\$" \
  -c "revoke all on function public.um_finish(bigint, jsonb, int, int, text), public.um_facts(uuid) from public, anon, authenticated" >/dev/null
for i in 1 2; do $P -d kq_gm -f "$SQL/187-uni-suggest.sql" >/dev/null || { echo "FAILED in 187-uni-suggest.sql (run $i)"; exit 1; }; done
$P -d kq_gm -At -f "$HERE/rls/182-uni-match-guests.sql" 2>&1 | grep -E "FAIL|ERROR" | sed "s/^/after 187: /"
$P -d kq_gm -At -f "$HERE/rls/187-uni-suggest.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 205 (certificates sent in by students) needs 186, one table of 204 and two hand-made tables (stand-ins with the live columns and the live file check): on its own copy of kq_gm
$P -d postgres -c "drop database if exists kq_cu" -c "create database kq_cu template kq_gm" >/dev/null
$P -d kq_cu -f "$HERE/stubs-205.sql" >/dev/null
for i in 1 2; do $P -d kq_cu -f "$SQL/205-cert-uploads.sql" >/dev/null || { echo "FAILED in 205-cert-uploads.sql (run $i)"; exit 1; }; done
$P -d kq_cu -At -f "$HERE/rls/205-cert-uploads.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 207 (news and announcements of the website): own empty database; the test loads the file twice itself
$P -d postgres -c "drop database if exists kq_sn" -c "create database kq_sn"
(cd "$HERE/../.." && $P -d kq_sn -At -f "$HERE/rls/207-site-news.sql" 2>&1) | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 56 (registration: name from the class list, Google finish) needs 10 and 13: on its own copy (made after the rls tests: they add test_ok)
$P -d postgres -c "drop database if exists kq_reg" -c "create database kq_reg template kq_test" >/dev/null
$P -d kq_reg -f "$SQL/10-auto-approve-students.sql" >/dev/null && $P -d kq_reg -f "$SQL/13-link-student-accounts.sql" >/dev/null || { echo "FAILED loading 10/13 for 55"; exit 1; }
for i in 1 2; do $P -d kq_reg -f "$SQL/56-registration-plus.sql" >/dev/null || { echo "FAILED in 56-registration-plus.sql (run $i)"; exit 1; }; done
$P -d kq_reg -At -f "$HERE/rls/56-registration-plus.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 57 (record joined only after the e-mail is confirmed) needs 56: same copy
for i in 1 2; do $P -d kq_reg -f "$SQL/57-registration-confirm.sql" >/dev/null || { echo "FAILED in 57-registration-confirm.sql (run $i)"; exit 1; }; done
$P -d kq_reg -At -f "$HERE/rls/57-registration-confirm.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 58 (admin account list, registration notices, cleanup list) needs 57 and the notifications table: same copy
for i in 1 2; do $P -d kq_reg -f "$SQL/58-registration-admin.sql" >/dev/null || { echo "FAILED in 58-registration-admin.sql (run $i)"; exit 1; }; done
$P -d kq_reg -At -f "$HERE/rls/57-registration-confirm.sql" 2>&1 | grep -E "FAIL|ERROR" | sed "s/^/after 58: /"
$P -d kq_reg -At -f "$HERE/rls/58-registration-admin.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 59 (Telegram accounts count as confirmed) needs 58 (and 59–61 if present): same copy
for i in 1 2; do $P -d kq_reg -f "$SQL/62-registration-telegram.sql" >/dev/null || { echo "FAILED in 62-registration-telegram.sql (run $i)"; exit 1; }; done
$P -d kq_reg -At -f "$HERE/rls/58-registration-admin.sql" 2>&1 | grep -E "FAIL|ERROR" | sed "s/^/after 62: /"
$P -d kq_reg -At -f "$HERE/rls/62-registration-telegram.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# Import files: generate, then run each twice on a fresh copy (second run must change nothing)
ROOT="$HERE/../.."
$P -d postgres -c "drop database if exists kq_imp" -c "create database kq_imp"
$P -d kq_imp -f "$HERE/stubs.sql"
for f in "$SQL"/0*.sql; do $P -d kq_imp -f "$f" >/dev/null
  case "$(basename "$f")" in 08-*) $P -d kq_imp -f "$HERE/live-columns.sql" >/dev/null;; esac; done
for s in "$ROOT"/_src/portal_import/[0-9]*.py; do python3 "$s"; done
for f in "$ROOT"/_src/portal_import/out/*.sql; do
  a=$($P -d kq_imp -At -f "$f" | tail -1); b=$($P -d kq_imp -At -f "$f" | tail -1)
  [ "$a" = "$b" ] && echo "PASS  import $(basename "$f") twice gives the same totals ($a)" || { echo "FAIL  import $(basename "$f"): $a then $b"; exit 1; }
done
# Name search: the page (records.js) and the database must build identical keys for every name on the website
python3 - "$ROOT" > /tmp/kq-names.sql <<'PY'
import json, sys
root = sys.argv[1]; sys.path.insert(0, root + '/_src')
import graduates as G
r = json.load(open(root + '/absence/roster.json', encoding='utf-8'))
names = [n for c in r for n in r[c]]
for y in G.NAMES: names += G.NAMES[y] + [G.latin_name(x) for x in G.NAMES[y]]
names += ['Qaldibayeva ÁNSULU', 'АЛЛАМУРАТОВ', 'Ánsulu', 'Ma’mur O‘g‘li', "O'g'li", 'Хусанова Ҳилола']
print('select x || chr(9) || public.norm_name(x) from unnest(array[' + ','.join("'" + n.replace("'", "''") + "'" for n in names) + ']) x;')
PY
$P -d kq_imp -At -f /tmp/kq-names.sql > /tmp/kq-names.txt
node "$HERE/norm_check.js" /tmp/kq-names.txt
# 147 (parent accounts) needs 06, 82, 86 and pgcrypto under "extensions" (as in Supabase): on its own copy of kq_port
$P -d postgres -c "drop database if exists kq_par" -c "create database kq_par template kq_port" >/dev/null
$P -d kq_par -c "alter table public.teachers add column if not exists head_classes text[], add column if not exists task_level text" \
  -c "create schema if not exists extensions" -c "create extension if not exists pgcrypto" \
  -c "create or replace function extensions.gen_random_bytes(int) returns bytea language sql as 'select public.gen_random_bytes(\$1)'" \
  -c "create or replace function extensions.digest(bytea, text) returns bytea language sql as 'select public.digest(\$1, \$2)'" \
  -c "create or replace function public.reg_notify_admins(p_kind text, p_title text, p_body text, p_link text) returns void language sql as 'select null'" >/dev/null
$P -d kq_par -f "$SQL/86-journal.sql" >/dev/null
for i in 1 2; do $P -d kq_par -f "$SQL/147-parents.sql" >/dev/null || { echo "FAILED in 147-parents.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/147-parents.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 148 (page use) + 149 (parent Telegram) on the same copy; telegram_link_codes is hand-made in Supabase: a stand-in here
$P -d kq_par -c "create table if not exists public.telegram_link_codes (code text primary key, profile_id uuid, created_at timestamptz default now())" >/dev/null
for f in 148-page-use 149-parent-telegram; do for i in 1 2; do $P -d kq_par -f "$SQL/$f.sql" >/dev/null || { echo "FAILED in $f.sql (run $i)"; exit 1; }; done; done
$P -d kq_par -At -f "$HERE/rls/149-parent-telegram.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 150 (control panel) on the same copy; storage snapshots and pg_cron are stand-ins inside the test
for i in 1 2; do $P -d kq_par -f "$SQL/150-control-panel.sql" >/dev/null || { echo "FAILED in 150-control-panel.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/150-control-panel.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 153 (control panel tools) needs 150; pg_cron is a stand-in inside the test
for i in 1 2; do $P -d kq_par -f "$SQL/153-control-panel-tools.sql" >/dev/null || { echo "FAILED in 153-control-panel-tools.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/153-control-panel-tools.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 154 (Telegram code for two-factor login) needs 153
for i in 1 2; do $P -d kq_par -f "$SQL/154-mfa-telegram-code.sql" >/dev/null || { echo "FAILED in 154-mfa-telegram-code.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/154-mfa-telegram-code.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 155 ("Remind them" on the Security tab) needs 154
for i in 1 2; do $P -d kq_par -f "$SQL/155-mfa-remind.sql" >/dev/null || { echo "FAILED in 155-mfa-remind.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/155-mfa-remind.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 156 (history of the control panel lights) needs 153
for i in 1 2; do $P -d kq_par -f "$SQL/156-control-history.sql" >/dev/null || { echo "FAILED in 156-control-history.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/156-control-history.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 202 (automatic website posts) needs 153
for i in 1 2; do $P -d kq_par -f "$SQL/202-auto-posts.sql" >/dev/null || { echo "FAILED in 202-auto-posts.sql (run $i)"; exit 1; }; done
$P -d kq_par -At -f "$HERE/rls/202-auto-posts.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# 209 (recommendation letter helper) needs 45, 51, 64 and 174; the run tables of 175 and 178 are stand-ins: only their cost is read
$P -d postgres -c "drop database if exists kq_lh" -c "create database kq_lh template kq_letters" >/dev/null
$P -d kq_lh -f "$SQL/174-essay-coach.sql" >/dev/null
$P -d kq_lh -c "create table if not exists public.um_runs (cost numeric, created_at timestamptz default now())" -c "create table if not exists public.rd_runs (cost numeric, created_at timestamptz default now())" >/dev/null
for i in 1 2; do $P -d kq_lh -f "$SQL/209-letter-helper.sql" >/dev/null || { echo "FAILED in 209-letter-helper.sql (run $i)"; exit 1; }; done
$P -d kq_lh -At -f "$HERE/rls/209-letter-helper.sql" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"
# Pages: 4 languages, phone and desktop width, admin and teacher (needs Playwright + Chrome)
python3 "$HERE/ui/check_pages.py" /tmp/kq-shots
