/* ===== Certificate tracker · Import (certs.html, tab "Import") =====
   Drop many certificate PDFs (national certificates, foreign-language certificates, IELTS, SAT score reports) or one Excel file.
   PDFs: the text is read in the browser (pdf.js), the student is found by name, the big background picture is
   re-saved as JPEG (pdf-lib) so each file is ~70% smaller, and duplicates are flagged. A PDF of a certificate that is
   already in the portal without a file is attached to that record ("Attach file") instead of being skipped. Everything is shown for
   review first (warnsOf: twice in the list, already in the portal, similar or other name; such a row waits for "It is right"); nothing is saved until "Import" is pressed. Files go to R2 (private, purpose exam-certs). */

const IM = { rows: [], stu: null, busy: false, mine: new Set(), near: new Map() };   // mine: records saved by the rows on the screen (not a warning for the next row)
const PDFJS = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/';
const XLSXJS = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js';
const NAT_TYPE = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat';
const LANG_TYPE = 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat';
const AGENCY = 'Bilim va malakalarni baholash agentligi';
let _pdfjs = null;

/* ---------- names: Karakalpak / Uzbek / Russian spellings meet in one plain form ---------- */
function nameKey(s) {
  s = String(s || '').toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '');
  const map = [['ı', 'i'], ['ǵ', 'g'], ['g‘', 'g'], ["g'", 'g'], ['gʻ', 'g'], ['o‘', 'o'], ["o'", 'o'], ['oʻ', 'o'], ['ń', 'n'], ['w', 'u'], ['q', 'k'], ['x', 'h'], ['ye', 'e'], ['yu', 'u'], ['ya', 'a'], ['yo', 'o'], ['y', 'i'], ['j', 'j'], ['sh', 's'], ['ch', 'c'], ['ts', 's']];
  map.forEach(([a, b]) => { s = s.split(a).join(b); });
  return s.replace(/[^a-z ]+/g, '').replace(/(.)\1+/g, '$1').trim();
}
function lev(a, b) {
  if (a === b) return 0; const m = a.length, n = b.length; if (!m || !n) return m + n;
  let p = Array.from({ length: n + 1 }, (_, j) => j);
  for (let i = 1; i <= m; i++) { const c = [i]; for (let j = 1; j <= n; j++) c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = c; }
  return p[n];
}
const sim = (a, b) => 1 - lev(a, b) / Math.max(a.length, b.length, 1);
// best students for "Surname Given" (order may be either way)
function matchStudent(fam, giv) {
  const want = nameKey(fam + ' ' + giv), alt = nameKey(giv + ' ' + fam), two = (k) => k.split(' ').slice(0, 2).join(' ');   // two: many graduates are stored with the father's name
  return IM.stu.map(s => { const k = s.key; return { s, sc: Math.max(sim(k, want), sim(k, alt), sim(two(k), two(want)), sim(two(k), two(alt)), (nameKey(fam) && nameKey(giv) && k.startsWith(nameKey(fam)) && k.includes(nameKey(giv).slice(0, 4))) ? .9 : 0) }; })   // no name read (a scan, Cyrillic letters): nobody is chosen
    .sort((a, b) => b.sc - a.sc).slice(0, 5);
}

// the same person? surname with surname and given name with given name (either order): the weaker of the two counts, so one shared surname is not enough
const two = (k) => k.split(' ').slice(0, 2);
function namePair(a, b) {
  const x = two(nameKey(a)), y = two(nameKey(b)), w = (p, q) => Math.min(sim(p[0] || '', q[0] || ''), sim(p[1] || '', q[1] || ''));
  return Math.max(w(x, y), w(x, [y[1], y[0]]));
}
const NAME_OK = .66;     // other spellings of one name reach .70 and more (checked on the school's list)
const NAME_NEAR = .77;   // two students this alike are asked about (Kurbanbaeva D. and Kurbanbaeva I.)
const alike = (s) => {
  if (!IM.near.has(s.id)) { const k = two(s.key).join(' '); IM.near.set(s.id, IM.stu.filter(o => o.id !== s.id && sim(two(o.key).join(' '), k) >= NAME_NEAR)); }
  return IM.near.get(s.id);
};

/* ---------- subjects as written on certificates → as stored in the portal (same as Eduerp rows) ---------- */
function subjectOf(raw) {
  const s = String(raw || '').replace(/\s*\(.*?\)\s*/g, ' ').trim(), k = nameKey(s);
  if (/^ozbek|^ona til/.test(k)) return 'Ona tili va adabiyot (O‘zb)';
  if (/^kara|^kora|^kaa/.test(k)) return 'Qoraqalpoq tili va adabiyoti';
  if (/^rus/.test(k)) return 'Rus tili va adabiyoti (rus)';
  if (/^tari/.test(k)) return 'Tarix';
  if (/^matem/.test(k)) return 'Matematika';
  if (/^fiz/.test(k)) return 'Fizika';
  if (/^kim|^him/.test(k)) return 'Kimyo';
  if (/^biol/.test(k)) return 'Biologiya';
  if (/^geog/.test(k)) return 'Geografiya';
  if (/^ingl|^engl/.test(k)) return 'Ingliz tili';
  if (/^turk/.test(k)) return 'Turk tili';
  return s;
}
const dmy = (s) => { const m = /(\d{2})[.\/-](\d{2})[.\/-](\d{4})/.exec(s || ''); return m ? `${m[3]}-${m[2]}-${m[1]}` : ''; };
const addYears = (d, y) => { if (!d || !y) return ''; const x = new Date(d + 'T00:00:00Z'); x.setUTCFullYear(x.getUTCFullYear() + y); x.setUTCDate(x.getUTCDate() - 1); return x.toISOString().slice(0, 10); };

/* ---------- reading a PDF ---------- */
async function pdfText(bytes) {
  if (!_pdfjs) { _pdfjs = await import(PDFJS + 'pdf.min.mjs'); _pdfjs.GlobalWorkerOptions.workerSrc = PDFJS + 'pdf.worker.min.mjs'; }
  const doc = await _pdfjs.getDocument({ data: bytes.slice(0) }).promise, out = [];
  for (let p = 1; p <= Math.min(doc.numPages, 2); p++) {
    const tc = await (await doc.getPage(p)).getTextContent();
    let lastY = null, line = '';
    tc.items.forEach(it => { const y = Math.round(it.transform[5]); if (lastY !== null && Math.abs(y - lastY) > 3) { out.push(line); line = ''; } line += (line && !line.endsWith(' ') ? ' ' : '') + it.str; lastY = y; });
    out.push(line);
  }
  return out.join('\n').replace(/[ \t]+/g, ' ');
}
// foreign-language certificate: its labels are a picture, the text has only the values (number, ID, surname, name, father's name, "INGLIZ TILI B2", scores, dates)
function parseLang(txt) {
  const m = /^\s*(\d{2}[A-Z]{3}\d{7}[A-Z]{2})\n[A-Z]{2} ?\d{7}\n([^\n\d]+)\n([^\n\d]+)\n(?:[^\n\d]+\n)?([^\n\d]+? TILI) (A1|A2|B1|B2|C1|C2)\b([\s\S]*)/.exec(txt);
  if (!m) return null;
  const dates = (m[6].match(/\d{2}\.\d{2}\.\d{4}/g) || []).map(dmy).sort();
  const n = (m[6].split(/\d{2}\.\d{2}\.\d{4}/)[0].match(/\d{1,2}/g) || []).map(Number), sum = n.reduce((a, b) => a + b, 0);
  // five scores: the overall one is the average of the other four
  const all = n.length === 5 ? n.slice(0, 3).sort((a, b) => Math.abs((sum - a) / 4 - a) - Math.abs((sum - b) / 4 - b))[0] : null;
  return { kind: 'lang', number: m[1], fam: m[2].trim(), giv: m[3].trim(), subject: subjectOf(m[4]), level: m[5], result: all && Math.abs((sum - all) / 4 - all) <= 1 ? String(all) : '',
    from: dates[0] || '', to: dates[1] || addYears(dates[0], 2) };
}
function parseCert(txt) {
  const lang = parseLang(txt); if (lang) return lang;
  const g = (re) => { const m = re.exec(txt); return m ? m[1].trim() : ''; };
  const r = { fam: g(/Familiyasi:?\s*([^\n]+?)(?:\s{2,}|\n|$)/i), giv: g(/Ismi:?\s*([^\n]+?)(?:\s{2,}|\n|$)/i), number: g(/Sertifikat raqami:?\s*([A-Z]{2}\d{2}\s*\d+)/i).replace(/\s+/, ' '),
    from: dmy(g(/Berilgan sanasi:?\s*([\d.]+)/i)), to: dmy(g(/Amal qilish muddati:?\s*([\d.]+)/i)) };
  if (/CHET TILINI|chet tilini bilish/i.test(txt)) {
    Object.assign(r, { kind: 'lang', subject: subjectOf(g(/(?:Chet tili|Til):?\s*([^\n]+?)(?:\s{2,}|\n|$)/i) || 'Ingliz tili'),
      level: g(/darajasi:?\s*(C1|C2|B2|B1|A2|A1)\b/i).toUpperCase(), result: g(/(?:Umumiy\s+ball|to‘plagan\s+bali|to'plagan\s+bali|Jami\s+ball)[^:\n]*:?\s*([\d.]+)/i) });
  } else if (/IELTS|Overall Band/i.test(txt)) {
    Object.assign(r, { kind: 'ielts', subject: 'Ingliz tili', result: g(/Overall\s+Band\s+Score\s*([\d.]+)/i),
      fam: r.fam || g(/Family\s+Name\s*:?\s*([^\n]+?)(?:\s{2,}|\n|$)/i), giv: r.giv || g(/First\s+Name\(?s?\)?\s*:?\s*([^\n]+?)(?:\s{2,}|\n|$)/i),
      from: r.from || dmy(g(/Date\s*:?\s*([\d\/.-]{10})/i)) });
    const b = parseFloat(r.result); r.level = b >= 8.5 ? 'C2' : b >= 7 ? 'C1' : b >= 5.5 ? 'B2' : b >= 4 ? 'B1' : '';
  } else if (/College\s*Board|SAT\s+Scores|Record\s+Locator/i.test(txt)) {
    // SAT score report (College Board): "Name: Given Surname"; saved like the portal's own SAT form: subject SAT, total as the result, sections in the note
    const M = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
    const dm = /Tested\s+on:?\s*([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})/i.exec(txt);
    const nm = g(/\bName:?\s*([^\n]+?)\s*(?:Grade:|\n|$)/i).split(/\s+/);
    const total = g(/TOTAL\s+SCORE\s*(\d{3,4})/i), math = g(/\bMath\s*\n\s*(\d{3})\b/), rw = g(/Reading and Writing\s*\n\s*(\d{3})\b/i), pct = g(/TOTAL\s+SCORE[\s\S]{0,40}?(\d{1,2})(?:st|nd|rd|th)\*/i);
    Object.assign(r, { kind: 'sat', subject: 'SAT', level: '', result: total, number: g(/Record\s+Locator:?\s*(\d+)/i),
      fam: nm.slice(-1).join(' '), giv: nm.slice(0, -1).join(' '),
      from: dm && M[dm[1].toLowerCase()] ? `${dm[3]}-${String(M[dm[1].toLowerCase()]).padStart(2, '0')}-${dm[2].padStart(2, '0')}` : '',
      note: math || rw ? `Math ${math || '?'}, Reading and Writing ${rw || '?'}${pct ? ` (total ${pct}th percentile)` : ''}` : '' });
  } else {
    Object.assign(r, { kind: 'nat', subject: subjectOf(g(/Umumta\S{0,2}lim fani:\s*([^\n]+?)(?:\s{2,}|\n|$)/)),
      level: g(/Sertifikat darajasi:?\s*(A\+|A|B\+|B|C\+|C)(?:\s|$)/i), result: g(/to[‘'ʻ’]?plan?gan bali:?\s*([\d.]+)/i) });
  }
  if (!r.to) r.to = addYears(r.from, r.kind === 'nat' ? 3 : r.kind === 'sat' ? 0 : 2);   // SAT: no end date, as in the SAT form
  return r;
}

// scanned certificates have no text: then the file name is read, "2025-05-20 - National certificate Maths B+ - Surname Name.pdf" (also "CEFR English B2", "IELTS 6.5"; a score may follow the level)
const FN_SUBJ = { maths: 'Matematika', physics: 'Fizika', chemistry: 'Kimyo', biology: 'Biologiya', history: 'Tarix', geography: 'Geografiya', english: 'Ingliz tili', uzbek: 'Ona tili va adabiyot (O‘zb)', karakalpak: 'Qoraqalpoq tili va adabiyoti', russian: 'Rus tili va adabiyoti (rus)', turkish: 'Turk tili' };
function parseName(fname) {
  const m = /^(?:(\d{4}-\d{2}-\d{2}) - )?(National certificate|CEFR|IELTS)(?: ([A-Z][a-z]+))?(?: (A\+|B\+|C\+|[ABC][12]?|\d(?:\.\d)?))?(?: (\d{2}(?:\.\d+)?))? - (.+?)(?: \(\d+\))?\.pdf$/.exec(String(fname || '').normalize('NFC'));
  if (!m) return null;
  const kind = m[2] === 'IELTS' ? 'ielts' : m[2] === 'CEFR' ? 'lang' : 'nat', nm = m[6].trim().split(/\s+/), v = m[4] || '', b = parseFloat(v);
  const r = { kind, subject: kind === 'ielts' ? 'Ingliz tili' : FN_SUBJ[(m[3] || '').toLowerCase()] || '', from: m[1] || '', fam: nm[0], giv: nm.slice(1).join(' '), number: '',
    level: kind === 'ielts' ? (b >= 8.5 ? 'C2' : b >= 7 ? 'C1' : b >= 5.5 ? 'B2' : b >= 4 ? 'B1' : '') : v, result: kind === 'ielts' ? (isFinite(b) ? v : '') : m[5] || '' };
  r.to = addYears(r.from, kind === 'nat' ? 3 : 2);
  return r;
}

/* making a PDF smaller: compressPdf() lives in pdf-compress.js (shared with the student page) */

/* ---------- students and their certificates (for matching and duplicates) ---------- */
// read again before every batch and before saving: with a page left open since the morning, a certificate added or corrected meanwhile became a second record
async function loadStudents() {
  const [st, ce] = await Promise.all([
    fetchAll(() => sb.from('students').select('id, full_name, current_class_id, status').in('status', ADMIN ? ['studying', 'graduated', 'transferred'] : ['studying']).order('id')),
    fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, cert_type, subject, valid_from, valid_to, cert_number, result, level, note, file_id, file_key, eduerp_id').order('id'))
  ]);
  if (st.error || ce.error) throw st.error || ce.error;
  IM.stu = (st.data || []).map(s => ({ id: s.id, name: s.full_name, cls: s.status && s.status !== 'studying' ? t('ci_left') : (CLSBY[s.current_class_id] || {}).name || '', classId: s.current_class_id, key: nameKey(s.full_name) }));
  IM.have = ce.data || []; IM.near.clear();
  if (typeof CTT !== 'undefined') await CTT.load(true);   // suggestions of teachers (certs-teacher.js); without sql/189 the column stays empty
}
function dupOf(r) {
  if (!r.sid) return null;
  const mine = IM.have.filter(c => c.student_id === r.sid), num = (v) => String(v || '').replace(/\s/g, '');
  const subj = (c) => nameKey(c.subject).slice(0, 4) === nameKey(r.subject).slice(0, 4);
  return mine.find(c => r.number && c.cert_number && num(c.cert_number) === num(r.number)) ||
    mine.find(c => subj(c) && (c.valid_from ? c.valid_from === r.from : sameScore(c.result, r.result))) || mine.find(c => subj(c) && bare(c, r)) || null;
}
// graduates' old rows often have only a subject and a level: the same certificate when the level and the kind (IELTS or not) agree
function bare(c, r) {
  return !c.valid_from && !c.cert_number && !String(c.result ?? '').trim() && !!r.level && String(c.level || '').trim().toUpperCase() === r.level.toUpperCase() &&
    /ielts/i.test(c.cert_type || '') === (r.kind === 'ielts');
}
// a record without a date (Eduerp / Notion rows) is the same certificate when the subject and the score agree
function sameScore(a, b) { const x = parseFloat(String(a ?? '').replace(',', '.')), y = parseFloat(String(b ?? '').replace(',', '.')); return isFinite(x) && isFinite(y) && Math.abs(x - y) < 0.006; }
// the certificate is already in the portal but has no file: this PDF can be attached to it (Eduerp rows: administrator only)
function attachTo(r) { const c = (r.blob || r.file) ? dupOf(r) : null; return c && c.id && !c.file_id && !c.file_key && (ADMIN || !c.eduerp_id) ? c : null; }
const canImport = (r) => { const s = IM.stu.find(x => x.id === r.sid); return !!s && (ADMIN || MYHEAD.includes(s.classId)); };
/* ---------- warnings: never a block, the row waits until a person says "it is right" ----------
   ask = needs that answer; without it only a note. A student can really take one test twice, so another date is only a note. */
const sameSubj = (a, b) => nameKey(a).slice(0, 4) === nameKey(b).slice(0, 4);
const isIelts = (c) => /ielts/i.test(c.cert_type || '');
const certName = (c) => [isIelts(c) ? 'IELTS' : c.subject, isIelts(c) ? c.result : c.level || c.result, c.valid_from ? fmtD(c.valid_from) : ''].filter(Boolean).join(' · ');
function warnsOf(r) {
  if (r.err || r.done || !r.sid) return [];
  const out = [], s = IM.stu.find(x => x.id === r.sid), num = (v) => String(v || '').replace(/\s/g, ''), add = (k, ask, v) => out.push({ k, ask, v });
  if (!s) return out;
  // 1. twice in this batch
  const twin = IM.rows.slice(0, Math.max(IM.rows.indexOf(r), 0)).find(o => !o.err && (o.on || o.done) && ((r.hash && o.hash === r.hash) || (r.number && num(o.number) === num(r.number)) ||
    (o.sid === r.sid && o.kind === r.kind && r.from && o.from === r.from && sameSubj(o.subject, r.subject))));
  if (twin) add('twice', true, { f: twin.fname });
  // 2. in the portal already
  const dup = dupOf(r), to = attachTo(r), known = (c) => IM.mine.has(c.id);
  if (dup && !to && !known(dup)) add('dup', true, { c: certName(dup) });
  const other = r.number && IM.have.find(c => c.student_id !== r.sid && c.cert_number && num(c.cert_number) === num(r.number));
  if (other) add('number', true, { s: (IM.stu.find(x => x.id === other.student_id) || {}).name || '?' });
  if (!dup) {
    const same = IM.have.filter(c => c.student_id === r.sid && !known(c) && sameSubj(c.subject, r.subject) && isIelts(c) === (r.kind === 'ielts'));
    const days = (c) => Math.abs(new Date(c.valid_from) - new Date(r.from)) / 864e5;
    const empty = same.find(c => !c.file_id && !c.file_key), near = same.find(c => c.valid_from && r.from && days(c) < 30);
    if (empty) add('empty', true, { c: certName(empty) });
    else if (near) add('near', true, { c: certName(near) });
    else if (same.length && !twin) add('again', false, { c: same.map(certName).join('; ') });
  }
  // 3. whose certificate is it
  const inPdf = `${r.fam || ''} ${r.giv || ''}`.trim();
  if (inPdf && namePair(inPdf, s.name) < NAME_OK) add('name', true, { p: inPdf, s: s.name });
  else if (!r.picked) { const l = alike(s); if (l.length) add('alike', true, { s: s.name, o: l.slice(0, 3).map(o => o.name + (o.cls ? ` (${o.cls})` : '')).join(', ') }); }
  if (r.fileFor && inPdf && namePair(r.fileFor, inPdf) < NAME_OK) add('fname', true, { p: inPdf, f: r.fileFor });
  return out;
}
const asks = (r) => warnsOf(r).filter(w => w.ask);
const sigOf = (l, r) => r.sid + '|' + l.map(w => w.k + JSON.stringify(w.v)).join('|');   // another student or another warning: ask again
function rowState(r) {
  if (r.err) return ['x', t('ci_st_err')];
  if (r.done) return ['g', t('ci_st_done')];
  if (!r.sid) return ['r', t('ci_st_who')];
  if (!canImport(r)) return ['n', t('ci_st_rights')];
  const l = asks(r);
  if (l.length && r.okd !== sigOf(l, r)) return l.some(w => w.k === 'dup') ? ['o', t('ci_st_dup')] : ['w', t('ci_st_check')];
  if (attachTo(r)) return ['a', t('ci_st_attach')];
  if (!r.subject || !r.from) return ['y', t('ci_st_data')];
  return ['b', t('ci_st_ready')];
}

/* ---------- the tab ---------- */
let _imInit = false;
function importView() {
  if (_imInit) return; _imInit = true;
  $('viewI').innerHTML = `
    <div class="card ci-hero">
      <label class="ci-drop" id="ciDrop">
        <input type="file" id="ciFiles" multiple accept=".pdf,application/pdf,.xlsx,.xls,.csv">
        <span class="ci-dz">${icon('upload', 34)}<b>${esc(t('ci_drop'))}</b><small>${esc(t('ci_drop_s'))}</small></span>
      </label>
      <div class="ci-side">
        <h3>${esc(t('ci_how'))}</h3>
        <ol><li>${esc(t('ci_how1'))}</li><li>${esc(t('ci_how2'))}</li><li>${esc(t('ci_how3'))}</li></ol>
        <button type="button" class="btn ghost sm" id="ciTpl">${icon('download', 15)} ${esc(t('ci_tpl'))}</button>
      </div>
    </div>
    <div id="ciProg" class="ci-prog" hidden><span><i id="ciBar"></i></span><small id="ciProgT"></small></div>
    <div id="ciSum" class="ct-sum"></div>
    <div class="card ct-tw" id="ciTW" hidden><table class="ct-t ci-t"><thead><tr><th><input type="checkbox" id="ciAll" class="ct-sel" checked aria-label="all"></th><th>${esc(t('ci_file'))}</th><th class="ct-nm">${esc(t('ct_student'))}</th><th>${esc(t('cx_col'))}</th><th>${esc(t('ct_subject'))}</th><th>${esc(t('sp_cert_level'))}</th><th>${esc(t('sp_cert_result'))}</th><th>${esc(t('sc_valid_from'))}</th><th>${esc(t('sc_valid_to'))}</th><th>${esc(t('sp_cert_no'))}</th><th>${esc(t('ct_state'))}</th></tr></thead><tbody id="ciRows"></tbody></table></div>
    <div class="ci-go" id="ciGo" hidden><span class="grow" id="ciGoT"></span><button type="button" class="btn ghost" id="ciClear">${esc(t('ci_clear'))}</button><button type="button" class="btn" id="ciRun">${icon('upload', 16)} <span id="ciRunT"></span></button></div>`;
  const drop = $('ciDrop');
  ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('on'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, () => drop.classList.remove('on')));
  drop.addEventListener('drop', (e) => { e.preventDefault(); addFiles([...e.dataTransfer.files]); });
  $('ciFiles').onchange = () => { addFiles([...$('ciFiles').files]); $('ciFiles').value = ''; };
  $('ciTpl').onclick = template;
  $('ciClear').onclick = () => { IM.rows = []; IM.mine.clear(); drawRows(); };
  $('ciRun').onclick = runImport;
  $('ciAll').onchange = () => { IM.rows.forEach(r => { if (!r.done) r.on = $('ciAll').checked; }); drawRows(); };
  $('ciRows').addEventListener('change', onEdit);
  $('ciRows').addEventListener('input', onEdit);
  $('ciRows').addEventListener('click', (e) => {
    if (CTT.click(e, IM.rows)) return drawRows();
    const b = e.target.closest('[data-ok]'), r = b && IM.rows.find(x => x.id === b.dataset.ok); if (!r || IM.busy) return;
    const l = asks(r); r.okd = r.okd === sigOf(l, r) ? null : sigOf(l, r); drawRows();
  });
}
function progress(i, n, txt) {
  $('ciProg').hidden = i >= n; $('ciBar').style.width = (n ? Math.round(i / n * 100) : 0) + '%'; $('ciProgT').textContent = txt || '';
}
async function addFiles(files) {
  if (IM.busy) return;
  IM.busy = true;
  try {
    await loadStudents();
    const pdfs = files.filter(f => /\.pdf$/i.test(f.name) || f.type === 'application/pdf'), sheets = files.filter(f => /\.(xlsx|xls|csv)$/i.test(f.name));
    for (let i = 0; i < pdfs.length; i++) {
      const f = pdfs[i]; progress(i, pdfs.length, t('ci_reading', { a: i + 1, b: pdfs.length, f: f.name }));
      const row = { id: Math.random().toString(36).slice(2), file: f, fname: f.name, size0: f.size, on: true };
      try {
        const bytes = new Uint8Array(await f.arrayBuffer());
        row.hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(x => x.toString(16).padStart(2, '0')).join('');
        const got = parseCert(await pdfText(bytes)), byName = parseName(f.name);
        Object.assign(row, got.fam ? got : byName || got);
        if (got.fam && byName) row.fileFor = `${byName.fam} ${byName.giv}`.trim();   // the file name may say another student than the PDF
        const small = await compressPdf(bytes);
        row.blob = new File([small], f.name, { type: 'application/pdf' }); row.size1 = small.length;
        const m = matchStudent(row.fam, row.giv); row.cands = m; if (m[0] && m[0].sc >= .78) row.sid = m[0].s.id;
      } catch (e) { row.err = String(e && e.message || e); }
      IM.rows.push(row);
    }
    progress(1, 1);
    for (const f of sheets) await addSheet(f);
  } catch (e) { toast(niceError(e), 'err'); } finally { IM.busy = false; drawRows(); }
}
async function addSheet(f) {
  if (!window.XLSX) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = XLSXJS; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
  const wb = XLSX.read(await f.arrayBuffer(), { type: 'array', cellDates: true });
  const rows = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { defval: '', raw: false, dateNF: 'yyyy-mm-dd' });
  const col = (o, re) => { const k = Object.keys(o).find(x => re.test(x)); return k ? String(o[k]).trim() : ''; };
  const day = (v) => (/^\d{4}-\d{2}-\d{2}/.test(v) ? v.slice(0, 10) : dmy(v) || (/^\d{1,2}\/\d{1,2}\/\d{2,4}$/.test(v) ? (() => { const [m, d, y] = v.split('/'); return `${y.length === 2 ? '20' + y : y}-${m.padStart(2, '0')}-${d.padStart(2, '0')}`; })() : ''));
  rows.forEach(o => {
    const nm = col(o, /oq[ıi]wsh|o.quvchi|student|name|ism|fio|familiya/i); if (!nm) return;
    const ty = col(o, /t[uú]r|type|kind/i), subj = subjectOf(col(o, /p[aá]n|fan|subject|предмет/i));
    const kind = /ielts/i.test(ty) ? 'ielts' : /sat/i.test(ty) ? 'sat' : /chet|lang|til/i.test(ty) || /ingliz/i.test(subj) && /[ABC][12]/.test(col(o, /d[aá]rej|level|daraja/i)) ? 'lang' : 'nat';
    const r = { id: Math.random().toString(36).slice(2), fname: f.name, on: true, kind, subject: kind === 'sat' ? 'SAT' : subj, level: col(o, /d[aá]rej|level|daraja/i).toUpperCase(),
      result: col(o, /ball|score|natij|result/i), from: day(col(o, /berilgen|berilgan|issue|from|sana/i)), to: day(col(o, /amal|valid|until|mudd/i)), number: col(o, /raqam|nomer|number|№/i) };
    if (!r.to) r.to = addYears(r.from, kind === 'nat' ? 3 : kind === 'sat' ? 0 : 2);
    const parts = nm.split(/\s+/); r.fam = parts[0]; r.giv = parts.slice(1).join(' ');
    const m = matchStudent(r.fam, r.giv); r.cands = m; if (m[0] && m[0].sc >= .78) r.sid = m[0].s.id;
    IM.rows.push(r);
  });
}
function template() {
  const h = ['Oqıwshı', 'Klass', 'Pán', 'Túri', 'Dárejesi', 'Ball', 'Berilgen sánesi', 'Amal qılıw múddeti', 'Sertifikat nomeri'].map(v => ({ v, s: 1 }));
  const ex = [['Familiyası Atı', '10-B', 'Tarix', 'Milliy', 'A+', '75.35', '06.05.2026', '05.05.2029', 'UZ26 000000'], ['Familiyası Atı', '11-B', 'Ingliz tili', 'IELTS', 'C1', '7.5', '07.12.2024', '06.12.2026', '']].map(r => r.map(v => ({ v })));
  const blob = CT_XLSX.book([{ name: 'Sertifikatlar', rows: [h, ...ex], widths: [28, 8, 24, 12, 10, 8, 16, 18, 16], freeze: [0, 1], filterRow: 1 }]);
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'Sertifikatlar import shablon.xlsx'; a.click();
}
const kb = (n) => (n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.round(n / 1024) + ' KB');
function drawRows() {
  const rows = IM.rows;
  $('ciTW').hidden = !rows.length; $('ciGo').hidden = !rows.length;
  const st = rows.map(rowState);
  const cnt = (k) => st.filter(x => x[0] === k).length;
  const s0 = rows.reduce((a, r) => a + (r.size0 || 0), 0), s1 = rows.reduce((a, r) => a + (r.size1 || r.size0 || 0), 0);
  $('ciSum').innerHTML = rows.length ? [['w', 'ci_st_check'], ['b', 'ci_st_ready'], ['a', 'ci_st_attach'], ['o', 'ci_st_dup'], ['r', 'ci_st_who'], ['y', 'ci_st_data'], ['n', 'ci_st_rights'], ['g', 'ci_st_done'], ['x', 'ci_st_err']]
    .filter(([k]) => cnt(k)).map(([k, l]) => `<span class="ct-chip ci-k k-${k}">${esc(t(l))}: <b>${cnt(k)}</b></span>`).join('') +
    (s0 && s1 < s0 ? `<span class="ct-chip">${icon('download', 15)} ${esc(t('ci_saved', { a: kb(s0), b: kb(s1), p: Math.round((1 - s1 / s0) * 100) }))}</span>` : '') : '';
  const stuOpt = (r) => `<option value="">${esc(t('ci_pick_stu'))}</option>` + (r.cands || []).map(c => `<option value="${c.s.id}"${c.s.id === r.sid ? ' selected' : ''}>${esc(c.s.name)} · ${esc(c.s.cls)} (${Math.round(c.sc * 100)}%)</option>`).join('') +
    (r.sid && !(r.cands || []).some(c => c.s.id === r.sid) ? (() => { const s = IM.stu.find(x => x.id === r.sid); return s ? `<option value="${s.id}" selected>${esc(s.name)} · ${esc(s.cls)}</option>` : ''; })() : '') + `<option value="?">${esc(t('ci_search_stu'))}</option>`;
  const inp = (r, k, w, ph) => `<input class="ci-in" data-r="${r.id}" data-k="${k}" value="${esc(r[k] || '')}" style="width:${w}px"${ph ? ` placeholder="${esc(ph)}"` : ''}${r.done ? ' disabled' : ''}>`;
  $('ciRows').innerHTML = rows.map((r, i) => {
    const [k, lab] = st[i], ws = warnsOf(r), need = ws.some(w => w.ask), ok = need && !'wo'.includes(k);
    return `<tr class="${r.on && !r.done ? '' : 'off'}"><td><input type="checkbox" class="ct-sel" data-r="${r.id}" data-k="on"${r.on ? ' checked' : ''}${r.done ? ' disabled' : ''}></td>
      <td class="ci-f"><b title="${esc(r.fname)}">${esc(r.fname)}</b><small>${r.size0 ? esc(kb(r.size0)) + (r.size1 && r.size1 < r.size0 ? ' → ' + esc(kb(r.size1)) : '') : esc(t('ci_no_file'))}</small>${r.fam ? `<small class="muted">${esc(r.fam + ' ' + (r.giv || ''))}</small>` : ''}</td>
      <td class="ct-nm">${r.searching ? `<input class="ci-in ci-q" data-r="${r.id}" data-k="q" list="ciStu" placeholder="${esc(t('ci_search_stu'))}" autocomplete="off">`
        : `<select class="ci-in" data-r="${r.id}" data-k="sid"${r.done ? ' disabled' : ''}>${stuOpt(r)}</select>`}</td>
      <td class="cx-td">${CTT.cell(r)}</td>
      <td>${inp(r, 'subject', 150)}</td><td>${inp(r, 'level', 50)}</td><td>${inp(r, 'result', 60)}</td>
      <td><input type="date" class="ci-in" data-r="${r.id}" data-k="from" value="${esc(r.from || '')}"${r.done ? ' disabled' : ''}></td>
      <td><input type="date" class="ci-in" data-r="${r.id}" data-k="to" value="${esc(r.to || '')}"${r.done ? ' disabled' : ''}></td>
      <td>${inp(r, 'number', 110)}</td>
      <td><span class="ci-st k-${k}" title="${esc(r.err || (k === 'a' ? t('ci_attach_tip') : ''))}">${esc(lab)}</span></td></tr>${ws.length ? `<tr class="ci-wr${need && !ok ? ' ask' : ''}${r.on ? '' : ' off'}"><td colspan="11"><div class="ci-w"><ul>${ws.map(w => `<li>${icon(w.ask ? 'flag' : 'clock', 15)} <span>${esc(t('ci_w_' + w.k, w.v))}</span></li>`).join('')}</ul>${
        need && k !== 'n' ? `<button type="button" class="btn ghost sm" data-ok="${r.id}" aria-pressed="${ok}">${ok ? icon('check', 15) + ' ' : ''}${esc(t(ok ? 'ci_w_okd' : 'ci_w_ok'))}</button>` : ''}</div></td></tr>` : ''}`;
  }).join('');
  if (!$('ciStu') && IM.stu) { const dl = document.createElement('datalist'); dl.id = 'ciStu'; dl.innerHTML = IM.stu.map(s => `<option value="${esc(s.name + ' · ' + s.cls)}">`).join(''); $('viewI').appendChild(dl); }
  const go = rows.filter(r => r.on && !r.done && 'ba'.includes(rowState(r)[0])).length;
  $('ciRunT').textContent = t('ci_run', { n: go }); $('ciRun').disabled = !go || IM.busy;
  $('ciGoT').textContent = t('ci_go_note'); CTT.bar(rows);
}
function onEdit(e) {
  const el = e.target.closest('[data-r]'); if (!el) return;
  const r = IM.rows.find(x => x.id === el.dataset.r); if (!r) return;
  const k = el.dataset.k;
  if (k === 'teacher') { if (e.type === 'change') { CTT.pick(r, el.value); drawRows(); } return; }
  if (k === 'on') r.on = el.checked;
  else if (k === 'sid') {
    if (el.value === '?') { r.searching = true; drawRows(); const q = $('ciRows').querySelector(`[data-k="q"][data-r="${r.id}"]`); if (q) q.focus(); return; }
    r.sid = el.value || null; r.picked = !!r.sid;
  } else if (k === 'q') {   // typed or picked from the list of all students ("Name · Class")
    if (e.type === 'input' && !IM.stu.some(s => s.name + ' · ' + s.cls === el.value)) return;
    const hit = IM.stu.find(s => s.name + ' · ' + s.cls === el.value);
    if (hit) { r.sid = hit.id; r.picked = true; r.cands = [{ s: hit, sc: 1 }].concat((r.cands || []).filter(c => c.s.id !== hit.id)); }
    else if (el.value.trim()) {
      const v = nameKey(el.value), m = IM.stu.map(s => ({ s, sc: sim(s.key, v) + (s.key.includes(v) ? .3 : 0) })).sort((a, b) => b.sc - a.sc).slice(0, 8);
      r.cands = m; if (m[0] && m[0].sc > .5) r.sid = m[0].s.id;
    }
    r.searching = false;
  } else { r[k] = el.value.trim(); if (e.type === 'input') return; }
  drawRows();
}
async function runImport() {
  const list = IM.rows.filter(r => r.on && !r.done && 'ba'.includes(rowState(r)[0]));
  if (!list.length || IM.busy) return;
  IM.busy = true; drawRows();
  // the portal may have changed since the files were read: look again, and stop when a row now means something else
  const plan = (r) => rowState(r)[0] + ((attachTo(r) || {}).id || ''), was = list.map(plan);
  try { await loadStudents(); } catch (e) { IM.busy = false; drawRows(); toast(niceError(e), 'err'); return; }
  if (list.some((r, i) => plan(r) !== was[i])) { IM.busy = false; drawRows(); toast(t('ci_changed'), 'err'); return; }
  let ok = 0;
  for (let i = 0; i < list.length; i++) {
    const r = list[i]; progress(i, list.length, t('ci_saving', { a: i + 1, b: list.length }));
    let up = null;
    try {
      const old = attachTo(r);
      if (old) {   // already in the portal without a file: attach the PDF and fill only what is empty
        up = await r2Upload(r.blob || r.file, { purpose: 'exam-certs', name: r.fname });
        const patch = { file_id: up.id };
        [['valid_from', r.from], ['valid_to', r.to], ['cert_number', r.number], ['result', r.result], ['level', r.level], ['note', r.note]].forEach(([k, v]) => { if (v && !old[k]) patch[k] = v; });
        Object.assign(patch, CTT.patch(r));
        const { data, error } = await sb.from('student_exam_certificates').update(patch).eq('id', old.id).select('id');
        if (error) throw error;
        if (!data || !data.length) throw new Error(t('ci_st_rights'));
        Object.assign(old, patch); IM.mine.add(old.id); r.done = true; ok++; continue;
      }
      const ty = r.kind === 'ielts' ? 'IELTS (Academic)' : r.kind === 'sat' ? 'Digital Scholastic Assessment Test (Digital SAT)' : r.kind === 'lang' ? LANG_TYPE : NAT_TYPE;
      const row = { student_id: r.sid, cert_type: ty, scope: r.kind === 'ielts' || r.kind === 'sat' ? 'international' : 'national', subject: r.subject, level: r.level || null,
        result: r.result || null, cert_number: r.number || null, valid_from: r.from, valid_to: r.to || null,
        issued_by: r.kind === 'ielts' ? 'British Council' : r.kind === 'sat' ? 'College Board (USA)' : AGENCY, note: r.note || null, ...CTT.patch(r) };
      if (r.blob || r.file) { up = await r2Upload(r.blob || r.file, { purpose: 'exam-certs', name: r.fname }); row.file_id = up.id; }
      const { data, error } = await sb.from('student_exam_certificates').insert(row).select('id').single();
      if (error) throw error;
      r.done = true; ok++; IM.mine.add(data.id); IM.have.push({ id: data.id, student_id: r.sid, cert_type: ty, level: r.level, subject: r.subject, valid_from: r.from, cert_number: r.number, result: r.result, file_id: row.file_id || null });
    } catch (e) { r.err = niceError(e); if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {}); }
  }
  progress(1, 1); IM.busy = false; drawRows();
  toast(t('ci_done', { n: ok }), ok === list.length ? 'ok' : 'err');
  if (ok && CUR) openClass(CUR.id);
  if (ok && typeof CMP !== 'undefined') { CMP = null; loadCmp(); }
}
