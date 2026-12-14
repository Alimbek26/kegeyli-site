"""Test practice: turns a plain list of questions into an SQL file for the portal (sql/79 must be installed first).
Usage:  python3 _src/tests_seed.py [_src/data/tests/english-term2.txt] [portal/sql/80-tests-english-term2.sql]
The list has "## grade | topic" headings and one question per line: question | option | *right option | ... | explanation.
Every question is added as a DRAFT written by AI: students see it only after a reviewer approves it in the portal.
The SQL file is safe to run twice (import_key): questions already in the database are left as they are, edits included."""
import hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_src', 'data', 'tests', 'english-term2.txt')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'portal', 'sql', '80-tests-english-term2.sql')
SUBJECT, TERM, PREFIX = 'english', 2, 'en-t2'

def q(s): return "'" + s.replace("'", "''") + "'"

def read(path):
    rows, grade, topic, seen = [], None, None, set()
    for no, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.strip()
        if not line or (line.startswith('#') and not line.startswith('##')): continue
        if line.startswith('##'):
            g, topic = [x.strip() for x in line[2:].split('|')]
            grade = int(g); continue
        parts = [x.strip() for x in line.split('|')]
        if len(parts) < 4: sys.exit(f'line {no}: need a question, at least 2 options and an explanation')
        prompt, opts, expl = parts[0], parts[1:-1], parts[-1]
        right = [i for i, o in enumerate(opts) if o.startswith('*')]
        if len(right) != 1: sys.exit(f'line {no}: mark exactly one right option with *')
        opts = [o.lstrip('*').strip() for o in opts]
        if len(set(o.lower() for o in opts)) != len(opts): sys.exit(f'line {no}: two options are the same')
        if not 5 <= grade <= 11: sys.exit(f'line {no}: grade {grade}')
        key = hashlib.md5(f'{grade}|{TERM}|{prompt}'.encode()).hexdigest()[:16]
        if key in seen: sys.exit(f'line {no}: the same question twice')
        seen.add(key)
        # the right option gets a steady but mixed place, so it is not always "B" in the review list
        answer, order = opts[right[0]], sorted(opts, key=lambda o: hashlib.md5((key + o).encode()).hexdigest())
        rows.append((grade, topic, prompt, order, order.index(answer), expl, f'{PREFIX}:{key}'))
    return rows

def main():
    rows = read(SRC)
    out = [f'-- 80: test practice, a first batch of questions: English, term {TERM}, grades 5-11 ({len(rows)} questions).',
           '-- Made by _src/tests_seed.py from _src/data/tests/english-term2.txt: change the list, not this file.',
           '-- Needs 79. Safe to run twice. Every question arrives as a DRAFT written by AI: nothing is shown to students',
           '-- until a reviewer has approved it in the portal (Tests → Review).',
           'insert into public.tp_questions (exam, subject, grade, term, topic, prompt, options, answer, explanation, status, source, import_key) values']
    vals = []
    for g, topic, prompt, opts, ans, expl, key in rows:
        js = '[' + ', '.join('"' + o.replace('\\', '\\\\').replace('"', '\\"') + '"' for o in opts) + ']'
        vals.append(f"  ('term', {q(SUBJECT)}, {g}, {TERM}, {q(topic)}, {q(prompt)}, {q(js)}::jsonb, {ans}, {q(expl)}, 'draft', 'ai', {q(key)})")
    out.append(',\n'.join(vals))
    out.append('on conflict (import_key) do nothing;')
    out.append("select count(*) || ' questions of this batch are in the database, ' || count(*) filter (where status = 'draft') || ' still wait for a check' as result")
    out.append(f"  from public.tp_questions where import_key like '{PREFIX}:%';")
    open(OUT, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    by = {}
    for r in rows: by[(r[0], r[1])] = by.get((r[0], r[1]), 0) + 1
    print(f'{len(rows)} questions, {len(by)} topics → {os.path.relpath(OUT, ROOT)}')
    spread = [sum(1 for r in rows if r[4] == i) for i in range(4)]
    print('right option by place (A-D):', spread)

if __name__ == '__main__': main()
