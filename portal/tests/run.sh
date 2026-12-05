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
for f in "$SQL"/0*.sql; do $P -d kq_test -f "$f" >/dev/null || { echo "FAILED in $f"; exit 1; }; done
for f in "$SQL"/0*.sql; do
  case "$(basename "$f")" in 0[1-5]-*) continue;; esac
  $P -d kq_test -f "$f" >/dev/null || { echo "FAILED in $f (second run)"; exit 1; }
done
echo "SQL files: all ran (06+ twice) without errors"
for f in "$HERE"/rls/*.sql; do $P -d kq_test -At -f "$f" 2>&1 | grep -E "PASS|FAIL|ERROR" | sed "s/^.*\(PASS\|FAIL\|ERROR\)/\1/"; done
# Import files: generate, then run each twice on a fresh copy (second run must change nothing)
ROOT="$HERE/../.."
$P -d postgres -c "drop database if exists kq_imp" -c "create database kq_imp"
$P -d kq_imp -f "$HERE/stubs.sql"
for f in "$SQL"/0*.sql; do $P -d kq_imp -f "$f" >/dev/null; done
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
# Pages: 4 languages, phone and desktop width, admin and teacher (needs Playwright + Chrome)
python3 "$HERE/ui/check_pages.py" /tmp/kq-shots
