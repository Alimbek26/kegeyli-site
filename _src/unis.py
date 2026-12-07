"""Make portal/data/uni-<year>.json for the "Universities" tab of the certificate tracker.

Inputs (official, from the testing agency, Bilim va malakalarni baholash agentligi):
  1. pass scores: data.egov.uz dataset 4-007-0006 (csv, json or xlsx download)
  2. subject pairs: _src/data/fanlar-majmuasi-<year>.json (from the agency's "Fanlar majmuasi" PDF)

Usage: python3 _src/unis.py <pass-scores file> [year]
Each spring: download the new dataset and the new Fanlar majmuasi, run this, check the summary it prints.

Joining a direction to its subjects (the pass-score file has no subjects):
  1. same code and same name  2. same name  3. same 6-digit code family when the whole family shares one pair
     (60230107 "ingliz tili" -> 60230100 "Filologiya va tillarni o'qitish: ingliz tili")
Directions that can't be joined are listed so they can be added by hand.
"""
import csv, io, json, os, re, sys, unicodedata
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMS = ['kunduzgi', 'kechki', 'masofaviy', 'dual']   # anything else -> 4 (other)
LANGS = {"o'zbek": 0, 'uzbek': 0, 'rus': 1, 'qoraqalpoq': 2, 'ingliz': 3}

# Region from the university's name (the dataset has no region column); everything else is Tashkent city.
REGIONS = [
    ('Qoraqalpog‘iston Respublikasi', r'nukus|qoraqalpo|berdaq|ajiniyoz|qaraqalpaq|kegeyli|chimboy|to.rtko.l|beruniy'),
    ('Andijon viloyati', r'andijon'), ('Buxoro viloyati', r'buxoro'), ('Jizzax viloyati', r'jizzax'),
    ('Qashqadaryo viloyati', r'qarshi|qashqadaryo|shahrisabz'), ('Navoiy viloyati', r'navoiy|zarafshon'),
    ('Namangan viloyati', r'namangan'), ('Samarqand viloyati', r'samarqand|kattaqo.rg.on|ipak yo.li'),
    ('Surxondaryo viloyati', r'termiz|surxondaryo|denov'), ('Sirdaryo viloyati', r'guliston|sirdaryo|yangiyer'),
    ('Farg‘ona viloyati', r'farg.ona|qo.qon|marg.ilon'), ('Xorazm viloyati', r'urganch|xorazm|xiva'),
    ('Toshkent viloyati', r'toshkent viloyat|chirchiq|angren|olmaliq|nurafshon|bekobod|yangiyo.l|qibray|zangiota'),
]

def norm(s):
    s = unicodedata.normalize('NFC', str(s or '')).lower()
    s = re.sub(r"[ʻʼ‘’`´']", "'", s)
    s = re.sub(r'[^a-z0-9\'а-яё: ]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def clean(name):
    """'"Ipak yo'li"" turizm ... universiteti"' -> '"Ipak yo'li" turizm ... universiteti'; single spaces"""
    s = re.sub(r'\s+', ' ', str(name or '')).strip().replace('""', '"')
    if s.count('"') % 2: s = s[:-1] if s.endswith('"') else s.lstrip('"')
    return s.strip()

def region(name):
    n = norm(name)
    for reg, rx in REGIONS:
        if re.search(rx, n):
            return reg
    return 'Toshkent shahri'

def num(v):
    v = str(v or '').strip().replace(',', '.')
    try: return float(v)
    except ValueError: return 0.0

def read_rows(path):
    """-> list of dicts with the dataset's own column names (csv / json / xlsx)."""
    low = path.lower()
    if low.endswith('.json'):
        j = json.load(open(path, encoding='utf-8-sig'))
        if isinstance(j, dict):   # some portals wrap the rows
            for k in ('data', 'items', 'rows', 'result'):
                if isinstance(j.get(k), list): j = j[k]; break
        return j
    if low.endswith(('.xlsx', '.xls')):
        import openpyxl
        ws = openpyxl.load_workbook(path, read_only=True, data_only=True).active
        it = ws.iter_rows(values_only=True); head = [str(h or '').strip() for h in next(it)]
        return [dict(zip(head, r)) for r in it if any(r)]
    raw = open(path, 'rb').read().decode('utf-8-sig', errors='replace')
    dialect = csv.Sniffer().sniff(raw[:5000], delimiters=',;\t|')
    return list(csv.DictReader(io.StringIO(raw), dialect=dialect))

def col(row, words, without=()):
    """value of the first column whose normalised name contains every word and none of the 'without' words"""
    for name, v in row.items():
        n = norm(name)
        if all(w in n for w in words) and not any(w in n for w in without):
            return v
    return None

def main(path, year='2026'):
    fm = json.load(open(os.path.join(ROOT, '_src', 'data', f'fanlar-majmuasi-{year}.json'), encoding='utf-8'))
    by_code_name, by_name, fam = {}, defaultdict(set), defaultdict(set)
    for code, name, s1, s2 in fm['rows']:
        by_code_name[(code, norm(name))] = (s1, s2); by_name[norm(name)].add((s1, s2)); fam[code[:6]].add((s1, s2))
    src = read_rows(path)
    unis, uidx, out, miss = [], {}, [], Counter()
    for r in src:
        uni = clean(col(r, ['otm']) or col(r, ['oliy']) or '')
        code = re.sub(r'\D', '', str(col(r, ['kodi']) or col(r, ['shifr']) or ''))[:12]
        name = str(col(r, ["yo'nalish"], ['kodi', 'shifr']) or '').strip()
        form = norm(col(r, ['shakl']) or '')
        lang = norm(col(r, ['til']) or '')
        gN = int(num(col(r, ['grant', 'soni'])))
        cN = int(num(col(r, ['shartnoma', 'soni']) or col(r, ['kontrakt', 'soni'])))
        gS = num(col(r, ['grant'], ['soni']))
        cS = num(col(r, ['shartnoma'], ['soni']) or col(r, ['kontrakt'], ['soni']))
        if not uni or not code: continue
        n = norm(name)
        pair = by_code_name.get((code[:8], n))
        if not pair and len(by_name.get(n, ())) == 1: pair = next(iter(by_name[n]))
        if not pair:   # name with a district in brackets, e.g. "Fundamental tibbiyot (Asaka tumani)"
            n2 = norm(re.sub(r'\(.*?\)', '', name))
            if len(by_name.get(n2, ())) == 1: pair = next(iter(by_name[n2]))
        if not pair and len(fam.get(code[:6], ())) == 1: pair = next(iter(fam[code[:6]]))
        if not pair:
            miss[(code, name)] += 1; continue
        if uni not in uidx: uidx[uni] = len(unis); unis.append([uni, region(uni)])
        fi = next((i for i, f in enumerate(FORMS) if form.startswith(f)), 4)
        li = next((v for k, v in LANGS.items() if lang.startswith(k)), 4)
        out.append([uidx[uni], code, name, fi, li, gN, cN, round(gS, 1), round(cS, 1), pair[0], pair[1]])
    out.sort(key=lambda x: (unis[x[0]][0], x[2], x[3], x[4]))
    doc = {'year': int(year), 'made': __import__('datetime').date.today().isoformat(),
           'source': 'Bilim va malakalarni baholash agentligi: data.egov.uz 4-007-0006 (o‘tish ballari) + Fanlar majmuasi ' + fm['year'],
           'u': unis, 'd': out}
    dst = os.path.join(ROOT, 'portal', 'data', f'uni-{year}.json')
    json.dump(doc, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(src)} rows read, {len(out)} directions joined to their subjects, {len(unis)} universities -> {os.path.relpath(dst, ROOT)} ({os.path.getsize(dst) // 1024} KB)')
    print('regions:', Counter(u[1] for u in unis).most_common())
    print('forms:', Counter(FORMS[x[3]] if x[3] < 4 else 'boshqa' for x in out), 'languages:', Counter(x[4] for x in out))
    if miss:
        print(f'NOT joined ({sum(miss.values())} rows, {len(miss)} directions): add them to _src/data/fanlar-majmuasi-{year}.json by hand')
        for (c, n), k in miss.most_common(40): print('  ', c, n, f'({k})')

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '2026')
