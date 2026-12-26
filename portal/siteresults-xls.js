// Reading the Excel file of test results (siteresults.html, sql/213): plain rules, no page, tested in tests/unit/results_xls_test.js.
// RXL.read(rows, subj) → { head, cols: [{ i, title, kind, sample }], grade }   rows = the sheet as lists of cells; kind = '' | name | last | first | cls | t | ok | qn | a subject key
// RXL.rows(rows, head, map) → [{ n, c, t, ok, qn, s }]                          map = { column number: kind }
// RXL.match(n, c, pupils) → { p, sure }                                         the student in the list of the portal; sure = false: a person should look
const RXL = (() => {
  const CY = { а: 'a', ә: 'a', б: 'b', в: 'v', г: 'g', ғ: 'g', д: 'd', е: 'e', ё: 'yo', ж: 'j', з: 'z', и: 'i', й: 'y', к: 'k', қ: 'q', л: 'l', м: 'm', н: 'n', ң: 'n', о: 'o', ө: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ү: 'u', ў: 'w', ф: 'f', х: 'x', ҳ: 'h', ц: 'c', ч: 'ch', ш: 'sh', щ: 'sh', ъ: '', ы: 'i', ь: '', э: 'e', ю: 'yu', я: 'ya' };
  // letters only, without accents: "Ǵayrat O‘g‘li" → "gayrat ogli"
  const key = (s) => String(s ?? '').toLowerCase().replace(/[а-яёәғқңөүўҳ]/g, c => CY[c] ?? c).normalize('NFD').replace(/[\u0300-\u036f'’‘ʻʼ`´]/g, '').replace(/ı/g, 'i').replace(/[^a-z0-9%]+/g, ' ').trim();
  const words = (s) => key(s).split(' ').filter(w => w && !/^(qizi|kizi|uli|ugli|ogli|qyzy)$/.test(w));
  // spellings that mean the same: Xudaybergenov = Khudaybergenov, Kuanıshbaev = Quanıshbaev, -yev = -ev
  const skel = (w) => w.replace(/kh|h/g, 'x').replace(/q/g, 'k').replace(/w|v/g, 'u').replace(/dj|zh|j/g, 'j').replace(/iy|yi|y/g, 'i').replace(/ie/g, 'e').replace(/(.)\1+/g, '$1');
  function lev(a, b) { let p = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const q = [i]; for (let j = 1; j <= b.length; j++) q[j] = Math.min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = q; } return 1 - p[b.length] / Math.max(a.length, b.length, 1); }
  // 0…1: how alike two names are; surname and given name in either order, the father's name does not count
  function alike(a, b) {
    const x = words(a).slice(0, 2).map(skel), y = words(b).slice(0, 2).map(skel); if (!x.length || !y.length) return 0;
    const two = (p, q) => (lev(p[0] || '', q[0] || '') + lev(p[1] || '', q[1] || '')) / 2 - (lev(p[1] || '', q[1] || '') < .5 ? .2 : 0); return Math.max(two(x, y), two(x, [y[1], y[0]]) - .01);
  }
  function match(n, c, pupils) {
    const l = pupils.map(p => ({ p, v: alike(n, p.n) + (c && p.c === c ? .03 : 0) })).sort((a, b) => b.v - a.v), a = l[0], b = l[1];
    if (!a || a.v < .7) return { p: null, sure: false };
    return { p: a.p, sure: a.v >= .9 && (!b || b.v < a.v - .05) };
  }
  // "5 «А»", "5a", "5-A" → "5-A"
  const LT = { А: 'A', Б: 'B', В: 'B', С: 'C', Ц: 'C', Д: 'D', Е: 'E' };
  function cls(s) { const m = /(^|\D)(1[01]|[1-9])\s*[-–]?\s*["«“']?\s*([A-Za-zА-Яа-я])(?![A-Za-zА-Яа-я])/.exec(String(s ?? '')); if (!m) return ''; const x = m[3].toUpperCase(); return m[2] + '-' + (LT[x] || x); }
  const num = (v) => { if (typeof v === 'number') return v; const s = String(v ?? '').replace(/\s/g, '').replace(',', '.').replace(/%$/, ''); return /^\d+(\.\d+)?$/.test(s) ? +s : null; };
  const SUBJ = [['alg', /algebra/], ['geo', /geometr/], ['gg', /geograf|jugraf/], ['ma', /matem|math/], ['fiz', /fizik|physic/], ['bio', /biolog/], ['kim', /kimyo|ximiya|himiya|chemis/], ['en', /ingliz|inglis|english|angl/], ['kaa', /ona til|ana til|native|rodn|qaraqalpaq|karakalpak/], ['uz', /ozbek|uzbek/], ['ru', /rus til|russ|russian/], ['tar', /tarix|tariyx|histor|istori/], ['inf', /informat|computer/]];
  function kind(title) {
    const k = key(title);
    if (!k || /login|parol|passw|telefon|phone|otasi|atasi|akesi|otch|sharif|pinfl|jshshir|^(no?|id|t r|n|qatar)$/.test(k)) return '';
    if (/togri|duris|correct|pravil/.test(k)) return 'ok';
    if (/savol|soraw|sorav|question|vopros/.test(k)) return 'qn';
    const s = SUBJ.find(([, r]) => r.test(k)); if (s) return s[0];
    if (/familiya|surname|last name/.test(k) && !/ism|ati|name.*first/.test(k.replace(/familiya|surname|last name/, ''))) return 'last';
    if (/f i sh|fish|f i o|fio|full name|oquvchi|oqiwshi|student|uchenik|ati jon|aty jon/.test(k)) return 'name';
    if (/^(ismi?|ati|imya|first name|name)$/.test(k)) return 'first';
    if (/sinf|klass|class|guruh/.test(k)) return 'cls';
    if (/jami|umumiy|uliwma|total|itog|obsh|vsego|natija|natiyje|result|foiz|procent|%/.test(k)) return 't';
    return '';
  }
  const isText = (v) => typeof v === 'string' && v.trim() !== '' && num(v) == null;
  function read(rows) {
    // the row with the names of the columns: the one of the first 20 where most of them are understood
    let head = -1, best = 1;
    rows.slice(0, 20).forEach((r, i) => { const n = new Set((r || []).map(kind).filter(Boolean)).size; if (n > best) { best = n; head = i; } });
    if (head < 0) return null;
    const h = rows[head], next = rows[head + 1] || [], two = next.some(isText) && !(rows[head + 2] == null) && !next.some(v => num(v) != null), w = Math.max(...rows.slice(head, head + 30).map(r => (r || []).length));
    let last = ''; const titles = [];
    for (let i = 0; i < w; i++) { const a = String(h[i] ?? '').trim(), b = two ? String(next[i] ?? '').trim() : ''; if (a) last = a; titles.push(two && b ? (a || last) + ' · ' + b : a); }
    const from = head + (two ? 2 : 1), body = rows.slice(from).filter(r => (r || []).some(v => v != null && v !== ''));
    const cols = titles.map((title, i) => ({ i, title, kind: two && next[i] && !/^(name|last|first|cls)$/.test(kind(titles[i])) && /togri|duris|correct|pravil/.test(key(next[i])) && SUBJ.some(([, r]) => r.test(key(titles[i].split(' · ')[0]))) ? '' : kind(title), sample: body.slice(0, 3).map(r => r[i]).filter(v => v != null && v !== '') })).filter(c => c.title || c.sample.length);
    // one column for each kind; for a subject the one with per cent
    const seen = {};
    cols.forEach(c => { if (!c.kind) return; const o = seen[c.kind], p = (x) => /%|foiz|procent|percent/.test(key(x.title)) ? 1 : 0; if (o && p(c) <= p(o)) c.kind = ''; else { if (o) o.kind = ''; seen[c.kind] = c; } });
    if (seen.last && !seen.first && !seen.name) seen.last.kind = 'name'; if (seen.first && !seen.last && !seen.name) seen.first.kind = 'name';
    // columns of numbers hold numbers, the column of names holds names
    cols.forEach(c => { const v = body.slice(0, 40).map(r => r[c.i]).filter(x => x != null && x !== ''); if (/^(name|last|first|cls)$/.test(c.kind) ? !v.length : c.kind && !v.some(x => num(x) != null)) c.kind = ''; });
    return { from, cols };
  }
  function take(rows, from, map) {
    const at = Object.fromEntries(Object.entries(map).filter(([, k]) => k).map(([i, k]) => [k, +i])), body = rows.slice(from), KEEP = /^(name|last|first|cls|t|ok|qn)$/;
    // 0.586 written as a part of one, not of a hundred
    const part = {}; Object.entries(at).forEach(([k, i]) => { if (KEEP.test(k) && k !== 't') return; const v = body.map(r => num((r || [])[i])).filter(x => x != null); part[k] = v.length > 0 && Math.max(...v) <= 1 && v.some(x => x % 1); });
    const per = (r, k) => { const v = num(r[at[k]]); return v == null ? null : Math.round((part[k] ? v * 100 : v) * 10) / 10; }, cell = (r, k) => at[k] == null ? '' : String(r[at[k]] ?? '').replace(/\s+/g, ' ').trim();
    return body.map(r => {
      r = r || []; const n = at.name != null ? cell(r, 'name') : [cell(r, 'last'), cell(r, 'first')].filter(Boolean).join(' ');
      const ok = at.ok != null ? num(r[at.ok]) : null, qn = at.qn != null ? num(r[at.qn]) : null, s = {};
      Object.keys(at).filter(k => !KEEP.test(k)).forEach(k => { const v = per(r, k); if (v != null) s[k] = v; });
      let v = at.t != null ? per(r, 't') : null; if (v == null && ok != null && qn) v = Math.round(ok / qn * 1000) / 10;
      if (v == null && at.t == null && Object.keys(s).length) v = Math.round(Object.values(s).reduce((a, b) => a + b, 0) / Object.keys(s).length * 10) / 10;
      return { n, c: cls(cell(r, 'cls')), t: v, ok, qn, s };
    }).filter(r => words(r.n).length >= 2 && r.t != null);
  }
  return { key, words, alike, match, cls, num, kind, read, rows: take };
})();
if (typeof module !== 'undefined') module.exports = RXL;
