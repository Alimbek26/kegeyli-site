// Library tools for the librarian (library.html): the import wizard and the covers tool. Labels lb_w_* / lb_cv_* in
// library-i18n.js, styles lbw-* / lbc-* in library.css. Uses the helpers of library.js (BOOKS, AV, dlg, cover, rpc…).
// Import: 1 choose a file or paste a table → 2 check every row (new / update / no change / problem / similar book),
//   fix cells, fill details by ISBN → 3 save through lib_import() (sql/44), copy covers to our storage, undo.
// Covers: many photos at once (matched by ISBN, inventory number or title) and Open Library covers copied into R2.

const OWN_COVER = (u) => /^https:\/\/(files\.kegeyliqm\.uz|pub-9aa19e01d0fe440eb38a5a0065748028\.r2\.dev)\//.test(u || '');   // our R2 storage (both public addresses)
const OL_COVER = (isbn, size = 'L') => `https://covers.openlibrary.org/b/isbn/${encodeURIComponent(isbn)}-${size}.jpg?default=false`;
const IMP_FIELDS = ['title', 'author', 'isbn', 'publisher', 'pub_year', 'lang', 'category', 'grade', 'shelf', 'inv_no', 'copies', 'description', 'cover_url'];
const IMP_COLS = {
  title: ['title', 'name', 'book', 'nomi', 'kitob nomi', 'kitob', 'ati', 'kitap ati', 'kitap', 'название', 'наименование', 'книга'],
  author: ['author', 'authors', 'muallif', 'muallifi', 'mualliflar', 'avtor', 'avtori', 'автор', 'авторы'],
  isbn: ['isbn', 'isbn raqami', 'isbn nomeri'],
  publisher: ['publisher', 'nashriyot', 'baspa', 'издательство'],
  pub_year: ['year', 'yil', 'yili', 'jil', 'nashr yili', 'shiqqan jili', 'год', 'год издания'],
  lang: ['language', 'lang', 'til', 'tili', 'язык'],
  category: ['category', 'subject', 'fan', 'predmet', 'kategoriya', 'turkum', 'bolim', 'tur', 'категория', 'предмет', 'раздел'],
  grade: ['grade', 'class', 'sinf', 'klass', 'класс'],
  shelf: ['shelf', 'javon', 'tokcha', 'polka', 'sore', 'полка'],
  copies: ['copies', 'count', 'qty', 'quantity', 'nusxa', 'nusxa soni', 'soni', 'dana', 'sani', 'nusxasi', 'nusqa', 'количество', 'экземпляры', 'экземпляров', 'кол-во', 'экз'],
  inv_no: ['inventory', 'inventory number', 'inventory numbers', 'inv', 'inv no', 'inventar', 'inventar raqami', 'inventar raqamlari', 'inventar nomeri', 'inventar nomerleri', 'инвентарный номер', 'инвентарные номера', 'инв', 'инв номер'],
  description: ['description', 'about', 'izoh', 'tusindirme', 'описание', 'note', 'notes'],
  cover_url: ['cover', 'cover url', 'muqova', 'muqaba', 'обложка']
};
const IMP_ORDER = ['title', 'author', 'isbn', 'pub_year', 'lang', 'category', 'grade', 'shelf', 'copies'];
const XLSXJS = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js';

function langOf(v) {
  const s = norm(v);
  if (!s) return '';
  if (/qaraq|qoraq|karak|^kaa|кара|қарақ|қорақ/.test(s)) return 'kaa';
  if (/^uz|ozbek|uzbek|узб/.test(s)) return 'uz';
  if (/^ru|rus|рус/.test(s)) return 'ru';
  if (/^en|ingl|engl|англ|инглиз/.test(s)) return 'en';
  return 'other';
}
const cleanIsbn = (v) => String(v || '').replace(/[^0-9Xx]/g, '').toUpperCase().slice(0, 20);
function isbnOk(s) {
  if (s.length === 13 && /^\d{13}$/.test(s)) return [...s].reduce((a, d, i) => a + (+d) * (i % 2 ? 3 : 1), 0) % 10 === 0;
  if (s.length === 10 && /^\d{9}[\dX]$/.test(s)) return [...s].reduce((a, d, i) => a + (d === 'X' ? 10 : +d) * (10 - i), 0) % 11 === 0;
  return false;
}
function importKey(f) {
  let h = 0; for (const ch of norm(f.title) + '|' + norm(f.author) + '|' + (f.isbn || '')) h = (Math.imul(h, 31) + ch.charCodeAt(0)) | 0;
  return 'imp:' + (h >>> 0).toString(36);
}
const letters = (s) => norm(s).replace(/[^\p{L}\p{N}]/gu, '');
async function readSheetFile(f) {
  if (!window.XLSX) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = XLSXJS; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
  const wb = XLSX.read(await f.arrayBuffer(), { type: 'array' });
  return XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, defval: '', raw: false });
}
function splitPasted(txt) {
  const first = txt.split(/\r?\n/)[0] || '';
  const sep = first.includes('\t') ? '\t' : (first.split(';').length > first.split(',').length ? ';' : ',');
  return txt.split(/\r?\n/).map(l => l.split(sep).map(c => c.trim().replace(/^"(.*)"$/, '$1')));
}
// table (array of arrays) → { cols: fields found, rows: [{n, f, has}] }
function parseSheet(table) {
  const rows = table.map(r => r.map(c => String(c ?? '').trim())).filter(r => r.some(Boolean));
  if (!rows.length) return { cols: [], rows: [] };
  const head = rows[0].map(h => norm(h).replace(/[^\p{L}\p{N} ]/gu, ' ').replace(/\s+/g, ' ').trim());
  const map = {};
  head.forEach((h, i) => { for (const [k, al] of Object.entries(IMP_COLS)) if (!(k in map) && al.map(norm).includes(h)) map[k] = i; });
  const hasHead = 'title' in map;
  if (!hasHead) IMP_ORDER.forEach((k, i) => { if (i < rows[0].length) map[k] = i; });
  const cols = Object.keys(map);
  return { cols, headless: !hasHead, rows: rows.slice(hasHead ? 1 : 0).map((r, i) => {
    const f = {}, has = new Set();
    for (const k of cols) {
      let v = (r[map[k]] || '').trim();
      if (!v) continue;
      if (k === 'isbn') v = cleanIsbn(v);
      else if (k === 'lang') v = langOf(v);
      else if (k === 'copies' || k === 'pub_year') v = /^\d+$/.test(v.replace(/\s/g, '')) ? +v.replace(/\s/g, '') : v;
      if (v === '') continue;
      f[k] = v; has.add(k);
    }
    return { n: i + (hasHead ? 2 : 1), f, has, filled: new Set(), inc: null };
  }) };
}

/* =================== import wizard =================== */
let W = null;
function importWizard() {
  W = { step: 1, rows: [], cols: [], source: '', filter: 'all', upd: true, covers: true, n: 200, busy: false, res: null };
  const d = dlg(`<div class="lbw" id="lbw"></div>`, 'lbw-dlg');
  d.addEventListener('cancel', (e) => { if (W?.busy) e.preventDefault(); });
  d.addEventListener('click', (e) => { if (W?.busy && (e.target === d || e.target.closest('[data-close]'))) e.stopImmediatePropagation(); }, true);
  W.d = d;
  drawWizard();
}
function wizHead() {
  const steps = [['1', 'lb_w_s1'], ['2', 'lb_w_s2'], ['3', 'lb_w_s3']];
  return `<div class="lbw-head"><h2>${icon('upload', 20)} ${esc(t('lb_w_title'))}</h2>
    <ol class="lbw-steps">${steps.map(([n, k]) => `<li class="${+n === W.step ? 'on' : +n < W.step ? 'done' : ''}"><b>${+n < W.step ? '✓' : n}</b><span>${esc(t(k))}</span></li>`).join('')}</ol>
    ${W.busy ? '' : `<button type="button" class="iconbtn lbw-x" data-close aria-label="${esc(t('lb_close'))}">${icon('x', 18)}</button>`}</div>`;
}
function drawWizard() {
  const box = W.d.querySelector('#lbw');
  if (W.step === 1) return step1(box);
  if (W.step === 2) return step2(box);
  return step3(box);
}

/* ----- step 1: file or pasted table ----- */
function step1(box) {
  box.innerHTML = wizHead() + `<div class="lbw-body">
    <label class="lbw-drop" id="wDrop" tabindex="0">
      <input type="file" id="wFile" accept=".xlsx,.xls,.csv,.ods,.tsv,.txt" hidden>
      <span class="lbw-drop-ic">${icon('upload', 28)}</span>
      <b>${esc(t('lb_w_drop'))}</b><span class="muted">${esc(t('lb_w_drop_p'))}</span>
    </label>
    <details class="lbw-paste"><summary>${esc(t('lb_imp_paste'))}</summary>
      <textarea id="wPaste" rows="6" placeholder="${esc(t('lb_imp_paste_ph'))}"></textarea>
      <button type="button" class="btn sm mt" id="wPasteGo">${esc(t('lb_w_check'))} →</button></details>
    <div class="lbw-help">
      <div><h3>${icon('file', 16)} ${esc(t('lb_w_cols_h'))}</h3><p class="small muted">${esc(t('lb_w_cols_p'))}</p>
        <div class="lbw-cols">${['title', 'author', 'isbn', 'copies', 'lang', 'category', 'grade', 'shelf', 'pub_year', 'publisher', 'inv_no', 'cover_url'].map(k => `<span>${esc(t('lb_w_c_' + k))}</span>`).join('')}</div>
        <button type="button" class="lb-link" id="wTpl">${icon('download', 14)} ${esc(t('lb_imp_tpl'))}</button></div>
      <div><h3>${icon('check', 16)} ${esc(t('lb_w_how_h'))}</h3><ul class="small muted lbw-ul"><li>${esc(t('lb_w_how1'))}</li><li>${esc(t('lb_w_how2'))}</li><li>${esc(t('lb_w_how3'))}</li></ul></div>
    </div>
    <div id="wHist" class="lbw-hist"></div>
  </div>`;
  const take = async (table, source) => {
    const p = parseSheet(table);
    if (!p.rows.length) return toast(t('lb_imp_empty'), 'err');
    Object.assign(W, { rows: p.rows, cols: p.cols, headless: p.headless, source, step: 2, filter: 'all', n: 200 });
    classifyAll(); drawWizard();
  };
  const fileIn = box.querySelector('#wFile'), drop = box.querySelector('#wDrop');
  const readFile = async (f) => { if (!f) return; try { await take(await readSheetFile(f), f.name); } catch (e) { toast(niceError(e), 'err'); } };
  fileIn.onchange = () => readFile(fileIn.files[0]);
  drop.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fileIn.click(); } };
  ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', (e) => readFile(e.dataTransfer.files[0]));
  box.querySelector('#wPasteGo').onclick = () => { const v = box.querySelector('#wPaste').value; if (v.trim()) take(splitPasted(v), t('lb_w_pasted')); };
  box.querySelector('#wTpl').onclick = () => downloadXlsx('Kitapxana shablon.xlsx', [{ name: 'Kitaplar', widths: [36, 26, 16, 8, 12, 18, 8, 10, 8, 20],
    rows: [['Title', 'Author', 'ISBN', 'Year', 'Language', 'Category', 'Grade', 'Shelf', 'Copies', 'Inventory'],
      ['Algebra 7-klass', 'Sh. Alimov', '9789943000000', 2022, 'uz', t('lb_c_textbook'), '7', 'A-3', 25, 'INV-101…125']] }]);
  drawHistory(box.querySelector('#wHist'));
}
async function drawHistory(el) {
  const { data } = await sb.from('library_imports').select('id, source, added, updated, created_by, created_at, undone_at').order('id', { ascending: false }).limit(6);
  if (!data?.length || !el.isConnected) return;
  const need = [...new Set(data.map(x => x.created_by))].filter(i => i && !NAMES[i]);
  if (need.length) { const r = await sb.rpc('member_cards', { ids: need }); (r.data || []).forEach(p => { NAMES[p.id] = p; }); }
  el.innerHTML = `<h3>${icon('clock', 16)} ${esc(t('lb_w_hist'))}</h3>${data.map(x => `<div class="lbw-hrow${x.undone_at ? ' undone' : ''}">
      <span><b>${esc(x.source || t('lb_w_pasted'))}</b><small class="muted">${esc(fmtDateTime(x.created_at))}${NAMES[x.created_by] ? ' · ' + esc(NAMES[x.created_by].full_name) : ''}</small></span>
      <span class="lbw-hn"><span class="badge lbw-b-new">+${x.added}</span>${x.updated ? `<span class="badge lbw-b-upd">↻ ${x.updated}</span>` : ''}</span>
      ${x.undone_at ? `<span class="small muted">${esc(t('lb_w_undone'))}</span>` : `<button type="button" class="btn sm danger" data-undo-imp="${x.id}">${esc(t('lb_w_undo'))}</button>`}</div>`).join('')}`;
  el.querySelectorAll('[data-undo-imp]').forEach(b => { b.onclick = () => undoImport(+b.dataset.undoImp, b, () => drawHistory(el)); });
}
async function undoImport(id, btn, after) {
  if (!(await ask(t('lb_w_undo_q'), { danger: true, ok: t('lb_w_undo') }))) return;
  btn.disabled = true;
  try {
    const r = await rpc('lib_import_undo', { p_id: id });
    toast(t('lb_w_undo_ok', { d: r.deleted, r: r.restored }) + (r.kept ? ' ' + t('lb_w_undo_kept', { n: r.kept }) : ''));
    await load(); route(); after?.();
  } catch (e) { toast(errText(e), 'err'); btn.disabled = false; }
}

/* ----- classification ----- */
function classifyAll() {
  const byKey = new Map(), byIsbn = new Map(), byTA = new Map(), byLetters = [];
  BOOKS.forEach(b => {
    if (b.import_key) byKey.set(b.import_key, b);
    if (b.isbn) byIsbn.set(b.isbn, b);
    byTA.set(norm(b.title) + '|' + norm(b.author), b);
    byLetters.push([letters(b.title), b]);
  });
  const seen = new Map();
  for (const r of W.rows) {
    const f = r.f;
    r.why = []; r.warn = []; r.diff = []; r.target = null; r.sim = r.sim || null;
    if (!f.title) r.why.push(t('lb_w_e_title'));
    if (r.has.has('copies') && !(Number.isInteger(f.copies) && f.copies >= 0 && f.copies <= 9999)) r.why.push(t('lb_w_e_copies'));
    if (r.has.has('pub_year') && !(Number.isInteger(f.pub_year) && f.pub_year >= 1800 && f.pub_year <= 2100)) r.why.push(t('lb_w_e_year'));
    if (f.isbn && !isbnOk(f.isbn)) r.warn.push(t('lb_w_w_isbn'));
    r.key = f.title ? importKey(f) : null;
    if (r.key) {
      if (seen.has(r.key)) r.why.push(t('lb_w_e_twice', { n: seen.get(r.key) })); else seen.set(r.key, r.n);
    }
    const direct = (r.key && byKey.get(r.key)) || (f.isbn && byIsbn.get(f.isbn)) || (f.title && byTA.get(norm(f.title) + '|' + norm(f.author)));
    if (!direct && !r.why.length && f.title) {
      const L = letters(f.title);
      const sim = L.length >= 4 ? byLetters.find(([x]) => x === L || (L.length >= 8 && x.length >= 8 && (x.includes(L) || L.includes(x)))) : null;
      r.sim = sim ? sim[1].id : null;
    } else r.sim = null;
    const target = direct || (r.sim && r.act === 'upd' ? BOOKS.find(b => b.id === r.sim) : null);
    r.unarch = false;
    if (target) {
      r.target = target.id;
      for (const k of IMP_FIELDS) {
        if (!r.has.has(k) || f[k] === '' || f[k] == null) continue;
        const old = target[k] ?? '';
        if (String(old) !== String(f[k])) r.diff.push([k, old, f[k]]);
      }
      const out = AV[target.id]?.out_n || 0;
      if (r.has.has('copies') && Number.isInteger(f.copies) && f.copies < out) r.why.push(t('lb_w_e_low', { n: out }));
      r.unarch = !!target.archived;
    }
    if (r.why.length) r.st = 'bad';
    else if (r.sim && !direct) r.st = 'dup';
    else if (target) r.st = !W.upd ? 'same' : (r.diff.length || r.unarch) ? 'upd' : 'same';
    else { r.st = 'new'; r.act = null; }
    if (r.st === 'bad' || r.st === 'same') r.on = false; else if (r.inc === null || r.inc === undefined) r.on = true; else r.on = r.inc;
  }
}
const ST_ORDER = ['new', 'upd', 'dup', 'bad', 'same'];
const counts = () => { const c = { all: W.rows.length }; ST_ORDER.forEach(k => { c[k] = W.rows.filter(r => r.st === k).length; }); return c; };
function plan() {
  const on = W.rows.filter(r => r.on && r.st !== 'bad' && r.st !== 'same');
  const add = on.filter(r => r.st === 'new' || (r.st === 'dup' && r.act !== 'upd'));
  const upd = on.filter(r => r.st === 'upd' || (r.st === 'dup' && r.act === 'upd'));
  return { add, upd };
}

/* ----- step 2: check the rows ----- */
const FIELD_LABEL = (k) => t('lb_w_c_' + k);
function step2(box) {
  const c = counts(), p = plan();
  const withIsbn = W.rows.filter(r => r.f.isbn && isbnOk(r.f.isbn) && r.st !== 'bad').length;
  box.innerHTML = wizHead() + `<div class="lbw-body lbw-body2">
    <div class="lbw-src">${icon('file', 16)} <b>${esc(W.source)}</b> · ${esc(t('lb_w_rows', { n: W.rows.length }))}
      ${W.headless ? `<span class="badge lbw-b-dup">${esc(t('lb_w_headless'))}</span>` : ''}
      <button type="button" class="lb-link" id="wBack">${esc(t('lb_w_other_file'))}</button></div>
    <div class="lbw-chips" role="tablist">${['all', ...ST_ORDER].map(k => `<button type="button" class="lbw-chip lbw-ch-${k}${W.filter === k ? ' on' : ''}" data-f="${k}" ${!c[k] && k !== 'all' ? 'disabled' : ''}>
      <b>${c[k]}</b> ${esc(t('lb_w_f_' + k))}</button>`).join('')}</div>
    <div class="lbw-tools">
      <button type="button" class="btn sm ghost" id="wIsbn"${withIsbn ? '' : ' disabled'} title="${esc(t('lb_w_isbn_t'))}">${icon('search', 15)} ${esc(t('lb_w_isbn', { n: withIsbn }))}</button>
      <label class="lbw-sw"><input type="checkbox" id="wUpd"${W.upd ? ' checked' : ''}><span></span>${esc(t('lb_w_opt_upd'))}</label>
      <label class="lbw-sw"><input type="checkbox" id="wCov"${W.covers ? ' checked' : ''}><span></span>${esc(t('lb_w_opt_cov'))}</label>
    </div>
    <div class="lbw-table-wrap"><table class="lbw-t"><thead><tr>
      <th class="lbw-c0"><input type="checkbox" id="wAll" aria-label="${esc(t('lb_w_all'))}"></th><th>${esc(t('lb_w_status'))}</th><th></th>
      <th>${esc(FIELD_LABEL('title'))}</th><th>${esc(FIELD_LABEL('author'))}</th><th>ISBN</th><th>${esc(FIELD_LABEL('copies'))}</th>
      <th>${esc(FIELD_LABEL('lang'))}</th><th>${esc(FIELD_LABEL('category'))}</th><th>${esc(FIELD_LABEL('shelf'))}</th><th>${esc(t('lb_w_changes'))}</th></tr></thead>
      <tbody id="wBody"></tbody></table></div>
    <div class="lbw-more" id="wMore"></div>
  </div>
  <div class="lbw-foot"><span id="wSum" class="lbw-sum"></span>
    <button type="button" class="btn ghost" id="wPrev">← ${esc(t('lb_w_back'))}</button>
    <button type="button" class="btn" id="wGo">${esc(t('lb_import'))}</button></div>`;
  box.querySelectorAll('[data-f]').forEach(b => { b.onclick = () => { W.filter = b.dataset.f; W.n = 200; step2(box); }; });
  box.querySelector('#wBack').onclick = box.querySelector('#wPrev').onclick = () => { W.step = 1; drawWizard(); };
  box.querySelector('#wUpd').onchange = (e) => { W.upd = e.target.checked; classifyAll(); step2(box); };
  box.querySelector('#wCov').onchange = (e) => { W.covers = e.target.checked; };
  box.querySelector('#wIsbn').onclick = (e) => fillFromIsbn(e.currentTarget, box);
  box.querySelector('#wAll').onchange = (e) => { visibleRows().forEach(r => { if (r.st !== 'bad' && r.st !== 'same') { r.inc = e.target.checked; r.on = e.target.checked; } }); drawRows(box); };
  box.querySelector('#wGo').onclick = runImport;
  drawRows(box);
}
const visibleRows = () => W.rows.filter(r => W.filter === 'all' || r.st === W.filter);
function cell(r, k, type = 'text') {
  const v = r.f[k] ?? '';
  const cls = r.filled.has(k) ? ' lbw-filled' : '';
  if (k === 'lang') return `<select data-r="${r.n}" data-k="lang" class="lbw-in${cls}"><option value="">—</option>${LANGS.map(l => `<option value="${l}"${l === v ? ' selected' : ''}>${esc(langName(l))}</option>`).join('')}</select>`;
  return `<input data-r="${r.n}" data-k="${k}" class="lbw-in${cls}${k === 'copies' ? ' lbw-num' : ''}" ${type === 'number' ? 'inputmode="numeric"' : ''} value="${esc(v)}" aria-label="${esc(FIELD_LABEL(k))}">`;
}
function changesCell(r) {
  if (r.st === 'bad') return `<span class="lbw-why">${r.why.map(esc).join('<br>')}</span>`;
  const diff = () => `<span class="lbw-diff">${r.unarch ? `<span><i>${esc(t('lb_w_unarch'))}</i></span>` : ''}${r.diff.map(([k, a, b]) => `<span><i>${esc(FIELD_LABEL(k))}</i> ${k === 'cover_url' ? '🖼' : `<s>${esc(String(a) || '—')}</s> → <b>${esc(String(b))}</b>`}</span>`).join('')}</span>`;
  if (r.st === 'dup') {
    const s = BOOKS.find(b => b.id === r.sim);
    return `<select class="lbw-in lbw-act" data-act="${r.n}"><option value="new">${esc(t('lb_w_as_new'))}</option>
      <option value="upd"${r.act === 'upd' ? ' selected' : ''}>${esc(t('lb_w_as_upd', { x: s ? s.title : '' }))}</option></select>${r.act === 'upd' ? diff() : ''}`;
  }
  if (r.st === 'same') return `<span class="muted small">${esc(t(W.upd ? 'lb_w_nochange' : 'lb_w_kept'))}</span>`;
  if (r.st === 'upd') return diff() + fillNote(r);
  return `<span class="small muted">${esc(t('lb_w_will_add'))}</span>${fillNote(r)}`;
}
const fillNote = (r) => r.filled.size || r.olCover ? `<span class="lbw-fillnote">✨ ${esc(t('lb_w_from_isbn'))}: ${[...r.filled].map(k => esc(FIELD_LABEL(k))).concat(r.olCover ? ['🖼'] : []).join(', ')}</span>` : '';
function drawRows(box) {
  const rows = visibleRows();
  const body = box.querySelector('#wBody');
  body.innerHTML = rows.slice(0, W.n).map(r => {
    const tgt = r.target ? BOOKS.find(b => b.id === r.target) : null;
    const pic = r.f.cover_url || r.olCover || tgt?.cover_url || (r.f.isbn ? OL_COVER(r.f.isbn, 'S') : '');
    return `<tr class="lbw-r lbw-r-${r.st}${r.on ? '' : ' off'}" id="wr${r.n}">
      <td class="lbw-c0"><input type="checkbox" data-on="${r.n}"${r.on ? ' checked' : ''}${r.st === 'bad' || r.st === 'same' ? ' disabled' : ''} aria-label="${esc(t('lb_w_row', { n: r.n }))}"></td>
      <td><span class="lbw-st lbw-st-${r.st}">${esc(t('lb_w_st_' + r.st))}</span><small class="lbw-rn">#${r.n}</small></td>
      <td>${cover({ title: r.f.title || '?', cover_url: pic && !/-S\.jpg/.test(pic) ? pic : '', isbn: r.f.isbn }, 'xs')}</td>
      <td class="lbw-wide">${cell(r, 'title')}${r.warn.length ? `<small class="lbw-warn">⚠ ${r.warn.map(esc).join(' · ')}</small>` : ''}</td>
      <td>${cell(r, 'author')}</td><td>${cell(r, 'isbn')}</td><td>${cell(r, 'copies', 'number')}</td>
      <td>${cell(r, 'lang')}</td><td>${cell(r, 'category')}</td><td>${cell(r, 'shelf')}</td>
      <td class="lbw-chg">${changesCell(r)}</td></tr>`;
  }).join('') || `<tr><td colspan="11">${emptyState('check', t('lb_w_none_here'))}</td></tr>`;
  box.querySelector('#wMore').innerHTML = rows.length > W.n ? `<button type="button" class="btn ghost sm" id="wMoreB">${esc(t('lb_more', { n: rows.length - W.n }))}</button>` : '';
  if (box.querySelector('#wMoreB')) box.querySelector('#wMoreB').onclick = () => { W.n += 400; drawRows(box); };
  const R = (n) => W.rows.find(r => r.n === +n);
  body.querySelectorAll('[data-on]').forEach(x => { x.onchange = () => { const r = R(x.dataset.on); r.inc = r.on = x.checked; x.closest('tr').classList.toggle('off', !x.checked); summary(box); }; });
  body.querySelectorAll('[data-act]').forEach(x => { x.onchange = () => { const r = R(x.dataset.act); r.act = x.value; classifyAll(); drawRows(box); refreshChips(box); }; });
  body.querySelectorAll('[data-k]').forEach(x => { x.onchange = () => {
    const r = R(x.dataset.r), k = x.dataset.k;
    let v = x.value.trim();
    if (k === 'isbn') v = cleanIsbn(v);
    if ((k === 'copies' || k === 'pub_year') && /^\d+$/.test(v)) v = +v;
    if (v === '') { delete r.f[k]; r.has.delete(k); } else { r.f[k] = v; r.has.add(k); }
    r.filled.delete(k);
    classifyAll(); drawRows(box); refreshChips(box);
  }; });
  summary(box);
}
function refreshChips(box) {
  const c = counts();
  box.querySelectorAll('[data-f]').forEach(b => { b.querySelector('b').textContent = c[b.dataset.f]; b.disabled = !c[b.dataset.f] && b.dataset.f !== 'all'; });
}
function summary(box) {
  const p = plan(), go = box.querySelector('#wGo');
  box.querySelector('#wSum').innerHTML = p.add.length || p.upd.length
    ? `${p.add.length ? `<span class="badge lbw-b-new">+ ${esc(t('lb_w_sum_add', { n: p.add.length }))}</span>` : ''} ${p.upd.length ? `<span class="badge lbw-b-upd">↻ ${esc(t('lb_w_sum_upd', { n: p.upd.length }))}</span>` : ''}`
    : `<span class="muted">${esc(t('lb_w_sum_none'))}</span>`;
  go.disabled = !(p.add.length || p.upd.length);
  const all = box.querySelector('#wAll'), vis = visibleRows().filter(r => r.st !== 'bad' && r.st !== 'same');
  all.checked = vis.length > 0 && vis.every(r => r.on); all.indeterminate = vis.some(r => r.on) && !all.checked;
}
async function fillFromIsbn(btn, box) {
  const todo = W.rows.filter(r => r.f.isbn && isbnOk(r.f.isbn) && r.st !== 'bad');
  if (!todo.length) return;
  btn.disabled = true;
  let found = 0, done = 0;
  for (let i = 0; i < todo.length; i += 20) {
    const part = todo.slice(i, i + 20);
    try {
      const res = await fetch(`https://openlibrary.org/api/books?bibkeys=${part.map(r => 'ISBN:' + r.f.isbn).join(',')}&format=json&jscmd=data`);
      const j = await res.json();
      for (const r of part) {
        const o = j['ISBN:' + r.f.isbn];
        if (!o) continue;
        found++;
        const put = (k, v) => { if (v && !r.f[k]) { r.f[k] = v; r.has.add(k); r.filled.add(k); } };
        put('title', [o.title, o.subtitle].filter(Boolean).join(': ').slice(0, 300));
        put('author', (o.authors || []).map(a => a.name).join(', ').slice(0, 200));
        put('publisher', (o.publishers || [])[0]?.name?.slice(0, 200));
        const y = String(o.publish_date || '').match(/\d{4}/); if (y) put('pub_year', +y[0]);
        if (o.cover) r.olCover = (o.cover.large || o.cover.medium || '').replace(/^http:/, 'https:');
      }
    } catch { /* network: the rest stays as typed */ }
    done += part.length;
    btn.innerHTML = `${icon('search', 15)} ${done} / ${todo.length}`;
  }
  classifyAll(); step2(box);
  toast(found ? t('lb_w_isbn_ok', { n: found, m: todo.length }) : t('lb_w_isbn_none'), found ? 'ok' : 'err');
}

/* ----- step 3: save, covers, done ----- */
async function runImport() {
  const p = plan();
  if (!p.add.length && !p.upd.length) return;
  const pick = (r, keys) => { const o = {}; keys.forEach(k => { if (r.has.has(k) && r.f[k] !== '' && r.f[k] != null) o[k] = r.f[k]; }); return o; };
  const payload = p.add.map(r => ({ ...pick(r, IMP_FIELDS), ...(r.olCover && !r.f.cover_url ? { cover_url: r.olCover } : {}), import_key: r.key }))
    .concat(p.upd.map(r => { const o = { id: r.target }; r.diff.forEach(([k, , v]) => { o[k] = v; }); return o; }));
  W.step = 3; W.busy = true; W.res = null; W.cov = null;
  W.phase = 'save'; W.pct = 0; drawWizard();
  try {
    W.res = await rpc('lib_import', { p_rows: payload, p_source: W.source });
    await load();
    if (W.covers) {
      const ids = new Set(BOOKS.filter(b => b.import_batch === W.res.id).map(b => b.id));
      p.upd.forEach(r => ids.add(r.target));
      const list = BOOKS.filter(b => ids.has(b.id) && b.isbn && !OWN_COVER(b.cover_url));
      if (list.length) { W.phase = 'covers'; drawWizard(); W.cov = await copyOlCovers(list, (i, n) => { W.pct = i / n; const bar = document.getElementById('wBar'); if (bar) { bar.style.width = Math.round(W.pct * 100) + '%'; document.getElementById('wBarT').textContent = `${i} / ${n}`; } }); await load(); }
    }
  } catch (e) { W.err = errText(e); }
  W.busy = false; W.phase = 'done'; drawWizard(); route();
}
function step3(box) {
  if (W.phase !== 'done') {
    box.innerHTML = wizHead() + `<div class="lbw-body lbw-center"><div class="lbw-spin"></div>
      <h3>${esc(t(W.phase === 'save' ? 'lb_w_saving' : 'lb_w_covering'))}</h3>
      ${W.phase === 'covers' ? `<div class="lbw-bar"><i id="wBar" style="width:${Math.round(W.pct * 100)}%"></i></div><p class="muted small" id="wBarT"></p>` : ''}
      <p class="muted small">${esc(t('lb_w_wait'))}</p></div>`;
    return;
  }
  if (W.err) {
    box.innerHTML = wizHead() + `<div class="lbw-body lbw-center"><div class="lbw-big red">${icon('alert', 30)}</div><h3>${esc(t('lb_w_failed'))}</h3><p>${esc(W.err)}</p>
      <p class="muted small">${esc(t('lb_w_failed_p'))}</p><div class="dlg-actions"><button type="button" class="btn" id="wRetry">← ${esc(t('lb_w_back'))}</button></div></div>`;
    box.querySelector('#wRetry').onclick = () => { W.err = null; W.step = 2; drawWizard(); };
    return;
  }
  const r = W.res, cv = W.cov;
  const tile = (n, k, cls) => `<div class="lbw-tile ${cls}"><b>${n}</b><span>${esc(t(k))}</span></div>`;
  const noCover = BOOKS.filter(b => b.import_batch === r.id && !b.cover_url && !b.isbn).length;
  box.innerHTML = wizHead() + `<div class="lbw-body lbw-center">
    <div class="lbw-big">${icon('check', 30)}</div><h3>${esc(t('lb_w_done'))}</h3>
    <div class="lbw-tiles">${tile(r.added, 'lb_w_t_add', 'new')}${tile(r.updated, 'lb_w_t_upd', 'upd')}
      ${cv ? tile(cv.saved, 'lb_w_t_cov', 'cov') + (cv.missing ? tile(cv.missing, 'lb_w_t_nocov', 'same') : '') : ''}${r.skipped ? tile(r.skipped, 'lb_w_t_skip', 'same') : ''}</div>
    ${noCover || cv?.missing ? `<p class="lbw-tip">${icon('image', 16)} ${esc(t('lb_w_tip_cov', { n: noCover + (cv?.missing || 0) }))} <button type="button" class="lb-link" id="wCovers">${esc(t('lb_covers'))} →</button></p>` : ''}
    <div class="dlg-actions lbw-end"><button type="button" class="btn danger" id="wUndo">${esc(t('lb_w_undo'))}</button>
      <button type="button" class="btn" data-close>${esc(t('lb_w_finish'))}</button></div></div>`;
  box.querySelector('#wUndo').onclick = (e) => undoImport(r.id, e.currentTarget, () => W.d.close());
  if (box.querySelector('#wCovers')) box.querySelector('#wCovers').onclick = () => { W.d.close(); coversDlg(); };
}

/* =================== covers =================== */
async function fileToCover(file, name) {
  const small = await compressImage(file, 800, 0.82);
  const up = await r2Upload(small, { visibility: 'public', purpose: 'library', name: name || 'cover.jpg' });
  if (!up.public_url) throw new Error(t('something_wrong'));
  return up.public_url;
}
async function saveCover(bookId, url) {
  const { error } = await sb.from('library_books').update({ cover_url: url }).eq('id', bookId);
  if (error) throw error;
}
// Open Library cover → our storage (R2). Returns { saved, missing, failed }
async function copyOlCovers(list, onStep) {
  let i = 0, saved = 0, missing = 0, failed = 0;
  const one = async (b) => {
    try {
      const res = await fetch(OL_COVER(b.isbn, 'L'));
      if (!res.ok) { missing++; return; }
      const blob = await res.blob();
      if (blob.size < 1500 || !/^image\//.test(blob.type)) { missing++; return; }
      const url = await fileToCover(new File([blob], `cover-${b.isbn}.jpg`, { type: blob.type }), `cover-${b.isbn}.jpg`);
      await saveCover(b.id, url); saved++;
    } catch { failed++; }
    finally { onStep?.(++i, list.length); }
  };
  const queue = list.slice();
  await Promise.all([1, 2, 3].map(async () => { while (queue.length) await one(queue.shift()); }));
  return { saved, missing: missing + failed, failed };
}
function matchPhoto(name) {
  const stem = name.replace(/\.[a-z0-9]+$/i, '').trim();
  const live = BOOKS.filter(b => !b.archived);
  const digits = cleanIsbn(stem);
  if ((digits.length === 10 || digits.length === 13) && digits.length >= stem.replace(/[\s\-_.]/g, '').length - 1) {
    const b = live.find(x => x.isbn === digits); if (b) return [b.id, 'isbn'];
  }
  const ns = norm(stem).replace(/\s+/g, '');
  const inv = live.find(x => (x.inv_no || '').split(/[,;\s]+/).some(p => p && norm(p).replace(/\s+/g, '') === ns));
  if (inv) return [inv.id, 'inv'];
  const ls = letters(stem.replace(/[_\-]+/g, ' '));
  if (ls.length >= 3) {
    const exact = live.filter(x => letters(x.title) === ls);
    if (exact.length === 1) return [exact[0].id, 'title'];
    const part = live.filter(x => letters(x.title).startsWith(ls));
    if (part.length === 1 && ls.length >= 6) return [part[0].id, 'title'];
  }
  return [null, null];
}
let CV = null;
function coversDlg(tab = 'photos') {
  CV = { tab, items: [], replace: false, busy: false };
  const d = dlg(`<div class="lbw lbc" id="lbc"></div>`, 'lbw-dlg');
  d.addEventListener('cancel', (e) => { if (CV?.busy) e.preventDefault(); });
  d.addEventListener('close', () => { CV?.items.forEach(x => URL.revokeObjectURL(x.url)); });
  CV.d = d;
  drawCovers();
}
function coverStats() {
  const live = BOOKS.filter(b => !b.archived);
  return { all: live.length, own: live.filter(b => OWN_COVER(b.cover_url)).length,
    link: live.filter(b => b.cover_url && !OWN_COVER(b.cover_url)).length, isbnOnly: live.filter(b => !b.cover_url && b.isbn).length,
    none: live.filter(b => !b.cover_url && !b.isbn).length, olTodo: live.filter(b => b.isbn && !OWN_COVER(b.cover_url)) };
}
function drawCovers() {
  const box = CV.d.querySelector('#lbc'), s = coverStats();
  const bar = (n, cls) => s.all ? `<i class="${cls}" style="width:${(n / s.all * 100).toFixed(1)}%"></i>` : '';
  box.innerHTML = `<div class="lbw-head"><h2>${icon('image', 20)} ${esc(t('lb_cv_title'))}</h2>
      ${CV.busy ? '' : `<button type="button" class="iconbtn lbw-x" data-close aria-label="${esc(t('lb_close'))}">${icon('x', 18)}</button>`}</div>
    <div class="lbw-body">
      <div class="lbc-meter"><div class="lbc-bar">${bar(s.own, 'own')}${bar(s.link + s.isbnOnly, 'link')}${bar(s.none, 'none')}</div>
        <div class="lbc-legend"><span><i class="own"></i>${esc(t('lb_cv_own', { n: s.own }))}</span><span><i class="link"></i>${esc(t('lb_cv_link', { n: s.link + s.isbnOnly }))}</span><span><i class="none"></i>${esc(t('lb_cv_none', { n: s.none }))}</span></div></div>
      <nav class="lb-tabs lbc-tabs"><a href="#" data-tab="photos" class="${CV.tab === 'photos' ? 'on' : ''}">${icon('camera', 15)} ${esc(t('lb_cv_tab_photos'))}</a>
        <a href="#" data-tab="isbn" class="${CV.tab === 'isbn' ? 'on' : ''}">${icon('globe', 15)} ${esc(t('lb_cv_tab_isbn'))}</a></nav>
      <div id="cvBody"></div></div>`;
  box.querySelectorAll('[data-tab]').forEach(a => { a.onclick = (e) => { e.preventDefault(); if (CV.busy) return; CV.tab = a.dataset.tab; drawCovers(); }; });
  if (CV.tab === 'photos') coverPhotos(box.querySelector('#cvBody')); else coverIsbn(box.querySelector('#cvBody'), s);
}
function coverPhotos(el) {
  const ready = CV.items.filter(x => x.book && !x.done && (CV.replace || !OWN_COVER(BOOKS.find(b => b.id === x.book)?.cover_url)));
  el.innerHTML = `<label class="lbw-drop small" id="cvDrop" tabindex="0"><input type="file" id="cvFile" accept="image/*" multiple hidden>
      <span class="lbw-drop-ic">${icon('image', 24)}</span><b>${esc(t('lb_cv_drop'))}</b><span class="muted">${esc(t('lb_cv_drop_p'))}</span></label>
    ${CV.items.length ? `<div class="lbc-top"><span>${esc(t('lb_cv_matched', { n: CV.items.filter(x => x.book).length, m: CV.items.length }))}</span>
      <label class="lbw-sw"><input type="checkbox" id="cvRep"${CV.replace ? ' checked' : ''}><span></span>${esc(t('lb_cv_replace'))}</label></div>
    <div class="lbc-grid">${CV.items.map((x, i) => coverItem(x, i)).join('')}</div>` : ''}
    ${CV.items.length ? `<div class="lbw-foot"><span class="lbw-sum">${esc(t('lb_cv_ready', { n: ready.length }))}</span>
      <button type="button" class="btn ghost" id="cvClear">${esc(t('lb_cv_clear'))}</button>
      <button type="button" class="btn" id="cvSave"${ready.length && !CV.busy ? '' : ' disabled'}>${icon('upload', 16)} ${esc(t('lb_cv_save', { n: ready.length }))}</button></div>` : ''}`;
  const inp = el.querySelector('#cvFile'), drop = el.querySelector('#cvDrop');
  const add = (files) => {
    [...files].filter(f => /^image\//.test(f.type) || /\.(jpe?g|png|webp|heic)$/i.test(f.name)).forEach(f => {
      const [book, how] = matchPhoto(f.name);
      CV.items.push({ file: f, url: URL.createObjectURL(f), book, how, done: false, err: null });
    });
    drawCovers();
  };
  inp.onchange = () => add(inp.files);
  drop.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); inp.click(); } };
  ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', (e) => add(e.dataTransfer.files));
  if (el.querySelector('#cvRep')) el.querySelector('#cvRep').onchange = (e) => { CV.replace = e.target.checked; drawCovers(); };
  if (el.querySelector('#cvClear')) el.querySelector('#cvClear').onclick = () => { CV.items.forEach(x => URL.revokeObjectURL(x.url)); CV.items = []; drawCovers(); };
  if (el.querySelector('#cvSave')) el.querySelector('#cvSave').onclick = () => savePhotos(ready);
  el.querySelectorAll('[data-unpick]').forEach(b => { b.onclick = () => { CV.items[+b.dataset.unpick].book = null; drawCovers(); }; });
  el.querySelectorAll('[data-drop]').forEach(b => { b.onclick = () => { const x = CV.items.splice(+b.dataset.drop, 1)[0]; URL.revokeObjectURL(x.url); drawCovers(); }; });
  el.querySelectorAll('[data-pickq]').forEach(inq => {
    const i = +inq.dataset.pickq, res = el.querySelector(`[data-pickres="${i}"]`);
    inq.oninput = () => {
      const w = norm(inq.value).split(/\s+/).filter(Boolean);
      const list = w.length ? BOOKS.filter(b => !b.archived && w.every(x => norm([b.title, b.author, b.isbn, b.inv_no].join(' ')).includes(x))).slice(0, 6) : [];
      res.innerHTML = list.map(b => `<button type="button" data-pick="${b.id}"><b>${esc(b.title)}</b><small>${esc(b.author || '')}${OWN_COVER(b.cover_url) ? ' · 🖼' : ''}</small></button>`).join('');
      res.querySelectorAll('[data-pick]').forEach(p => { p.onclick = () => { CV.items[i].book = +p.dataset.pick; CV.items[i].how = 'hand'; drawCovers(); }; });
    };
  });
}
function coverItem(x, i) {
  const b = x.book ? BOOKS.find(y => y.id === x.book) : null;
  const has = b && OWN_COVER(b.cover_url);
  return `<div class="lbc-it${x.done ? ' done' : ''}${x.err ? ' err' : ''}${b ? '' : ' nomatch'}">
    <div class="lbc-img"><img src="${esc(x.url)}" alt="">${x.done ? `<span class="lbc-ok">${icon('check', 18)}</span>` : ''}</div>
    <div class="lbc-info"><small class="muted lbc-fn" title="${esc(x.file.name)}">${esc(x.file.name)}</small>
      ${b ? `<div class="lbc-pick"><span><b>${esc(b.title)}</b><small class="muted">${esc(t('lb_cv_by_' + x.how))}${has ? ' · ' + esc(t(CV.replace ? 'lb_cv_will_replace' : 'lb_cv_has')) : ''}</small></span>
          ${x.done ? '' : `<button type="button" class="lb-link small" data-unpick="${i}">${esc(t('lb_change'))}</button>`}</div>`
        : `<input type="search" data-pickq="${i}" placeholder="${esc(t('lb_cv_pick'))}" autocomplete="off"><div class="lb-res" data-pickres="${i}"></div>`}
      ${x.err ? `<small class="lb-red">${esc(x.err)}</small>` : ''}</div>
    ${x.done ? '' : `<button type="button" class="lbc-del" data-drop="${i}" aria-label="${esc(t('delete'))}">${icon('x', 14)}</button>`}</div>`;
}
async function savePhotos(list) {
  CV.busy = true;
  const btn = CV.d.querySelector('#cvSave'); let n = 0, ok = 0;
  for (const x of list) {
    btn.textContent = `${++n} / ${list.length}`;
    try { const b = BOOKS.find(y => y.id === x.book); const url = await fileToCover(x.file, `cover-${b.isbn || b.id}.jpg`); await saveCover(x.book, url); b.cover_url = url; x.done = true; ok++; }
    catch (e) { x.err = niceError(e); }
  }
  CV.busy = false;
  toast(t('lb_cv_saved', { n: ok }), ok === list.length ? 'ok' : 'err');
  await load(); route(); drawCovers();
}
function coverIsbn(el, s) {
  el.innerHTML = `<div class="lbc-isbn">
    <p>${esc(t('lb_cv_isbn_p'))}</p>
    <div class="lbw-tiles"><div class="lbw-tile cov"><b>${s.olTodo.length}</b><span>${esc(t('lb_cv_isbn_n'))}</span></div></div>
    <div id="cvProg"></div>
    <div class="dlg-actions"><button type="button" class="btn" id="cvGo"${s.olTodo.length ? '' : ' disabled'}>${icon('download', 16)} ${esc(t('lb_cv_isbn_go', { n: s.olTodo.length }))}</button></div>
    <p class="small muted">${esc(t('lb_cv_isbn_note'))}</p></div>`;
  el.querySelector('#cvGo').onclick = async (e) => {
    const btn = e.currentTarget; btn.disabled = true; CV.busy = true;
    const prog = el.querySelector('#cvProg');
    prog.innerHTML = `<div class="lbw-bar"><i id="cvBar" style="width:0"></i></div><p class="muted small" id="cvBarT"></p>`;
    const r = await copyOlCovers(s.olTodo, (i, n) => { el.querySelector('#cvBar').style.width = Math.round(i / n * 100) + '%'; el.querySelector('#cvBarT').textContent = `${i} / ${n}`; });
    CV.busy = false;
    toast(t('lb_cv_isbn_done', { n: r.saved, m: r.missing }), r.saved ? 'ok' : 'err');
    await load(); route(); drawCovers();
  };
}
