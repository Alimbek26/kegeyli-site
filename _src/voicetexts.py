"""The sentences of the voice recorder (portal/voice.html): short, calm sentences from the news site ÁLEM 24 (alem24.uz), numbers written as words.
python3 _src/voicetexts.py PATH-TO-alem24-site    writes portal/voice-texts.json
Left out: politics, war, crime, accidents and illness (a calm voice is needed, and pupils may read them later), short names in capitals, foreign words, signs.
The order is chosen so that every next sentence brings the sound groups (three letters) that were read least: after any number of sentences the sounds are well mixed."""
import collections, glob, hashlib, heapq, json, os, re, sys
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/..'); SITE = os.path.abspath(sys.argv[1]); sys.dont_write_bytecode = True
sys.path[:0] = [SITE + '/_tools/video', SITE + '/_tools']
import cyr, listen      # the same reading of numbers as the Listen button of ÁLEM 24
OUT = re.compile(r'qaytıs|óldi|ólim|óltir|óli(?!sh)|soqqı|(?<!\w)urıs|apat|qulap|qurban|jaralan|jaraqat|kesel|virus|ebola|dawıl|órt(?!a)|hújim|partla|jarılıw|avariya|qamaq|jer silkin|suw bas|áskeri|armiya|raketa|dron|oq atıl|qural|'
                 r'jınayat|sud(?!an)|prokur|policiya|politsiya|aldawshı|urlı|narkot|ayıpl|zorlıq|terror|blokada|sankciya|prezident|saylaw|deputat|partiya|ministr|húkimet|hákim|Tramp|Putin|Zelenskiy|Izrail|Ǵaza|Iran|Ukraina|Rossiya|qáwip|ólkeniń|para ', re.I)
NO = re.compile(r'[A-ZÁǴÍŃÓÚ]{2,}|[^A-Za-zÁǴÍŃÓÚáǵńóúıíİ ,.!?:’\'-]|\b(?:News|Times|The|of|and|for|Inc|Opus|Pro)\b|\bKh\b|[a-z]\.[a-z]| [a-z] |[wW]{2}|\w[,.!?:]\w')
SEC = {'Sport', 'Ilim hám texnologiya', 'Qaraqalpaqstan', 'Ózbekstan', 'Orta Aziya', 'Ekonomika', 'Paydalı', 'Dúnya', 'Densawlıq'}
cand = {}
for f in sorted(glob.glob(SITE + '/_stories/*.md')):
    m = listen.load(SITE, os.path.basename(f)[:-3])
    if m.get('status') != 'approved' or m['section'] not in SEC: continue
    keep, own = cyr.names(m), m.get('cyr')
    for x, _ in listen.lines(m):
        if not 28 <= len(x) <= 115 or NO.search(x) or OUT.search(x) or x.count(',') > 3 or len(re.findall(r'(?<=\s)[A-ZÁǴÍŃÓÚ]', x)) > 2: continue
        k = cyr.cyr(x, keep, own)
        if re.search(r'[A-Za-zıǵńóúá]', k): continue      # a name that stays in Latin letters
        cand.setdefault(x, [hashlib.sha256(x.encode()).hexdigest()[:10], x, k, m['slug']])
g = lambda x: {y[i:i + 3] for y in [' ' + re.sub(r"[^a-záǵıńóúí' ]", '', x.lower()) + ' '] for i in range(len(y) - 2)}
seen, left, out = collections.Counter(), {x: g(x) for x in cand}, []
gain = lambda s, x: sum(1 / (1 + seen[t]) ** 1.5 for t in s) / (len(s) ** .9 or 1) * .75 ** len(re.findall(r'(?<=\s)[A-ZÁǴÍŃÓÚ]', x))
heap = [(-gain(s, x), x) for x, s in left.items()]; heapq.heapify(heap)
while heap and len(out) < 1500:
    _, x = heapq.heappop(heap); now = -gain(left[x], x)
    if heap and now > heap[0][0] + 1e-12: heapq.heappush(heap, (now, x)); continue
    out.append(cand[x]); seen.update(left[x])
json.dump({'v': 1, 'from': 'alem24.uz', 'items': out}, open(ROOT + '/portal/voice-texts.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
L = [len(x[1]) for x in out]; h = collections.Counter(c for x in out[:600] for c in x[1].lower() if c.isalpha())
print(len(cand), 'fit,', len(out), 'taken, about', round(sum(L) / 14.5 / 60), 'minutes, first 600:', round(sum(L[:600]) / 14.5 / 60), 'minutes; rarest letters in the first 600:', h.most_common()[-9:])
