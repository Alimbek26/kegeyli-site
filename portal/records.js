// ===== Kegeyli portal: shared helpers for the school records (students, classes, imports) =====
// Loaded after config.js on the records pages. No libraries: CSV and Excel are read by hand.

/* ---------- Name search key: SAME rules as public.norm_name() in sql/06-records-core.sql ---------- */
const NORM_MULTI = [['ш', 'sh'], ['ч', 'ch'], ['щ', 'sh'], ['ю', 'yu'], ['я', 'ya'], ['ё', 'yo'], ['ц', 'ts'], ['ж', 'j']];
const NORM_FROM = 'áäóöúüıíńñǵğéqабвгғдезийкқлмнңоөпрстуўүфхҳыэәі';
const NORM_TO = 'aaoouuiinnggekabvggdeziykklmnnooprstuwufxhieai';
const NORM_DROP = 'ъьʻʼ’‘`\'';
function normName(s) {
  let x = String(s ?? '').toLowerCase().replace(/[\u0300-\u036f]/g, '');
  for (const [a, b] of NORM_MULTI) x = x.split(a).join(b);
  let o = '';
  for (const ch of x) {
    const i = NORM_FROM.indexOf(ch);
    if (i >= 0) o += NORM_TO[i]; else if (!NORM_DROP.includes(ch)) o += ch;
  }
  for (const [a, b] of [['kh', 'x'], ['ye', 'e'], ['yo', 'o'], ['yu', 'u']]) o = o.split(a).join(b);
  return o.replace(/[^a-z0-9]+/g, ' ').trim();
}
// Every word typed must appear in the name ("ali nur" finds "Nurlanov Alisher")
function nameMatches(key, query) {
  const words = normName(query).split(' ').filter(Boolean);
  return words.every(w => key.includes(w));
}

/* ---------- Enter in a dialog form ----------
   The browser "presses" the FIRST submit button of a form on Enter, and in these dialogs that is Cancel: the window closed
   and everything typed was lost. Here Enter presses the save button instead (nothing when there is none, or it is off). */
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Enter' || e.isComposing || e.defaultPrevented) return;
  const x = e.target, f = x.closest?.('dialog form');
  if (!f || x.tagName !== 'INPUT' || /^(file|button|submit|reset)$/.test(x.type)) return;
  const subs = [...f.elements].filter(b => b.tagName === 'BUTTON' && b.type === 'submit');
  if (subs[0]?.value !== 'cancel') return;
  e.preventDefault();
  subs.find(b => b.value !== 'cancel')?.click();
});

/* ---------- Database helpers ---------- */
// Supabase returns at most 1000 rows per request; this asks page by page.
// fetchAll() now lives in config.js (shared by every page)
// True when the SQL file for a feature has not been run in Supabase yet
const tableMissing = (error) => !!error && (error.code === 'PGRST205' || error.code === '42P01' || /does not exist|schema cache/i.test(error.message || ''));

const classSort = (a, b) => (a.grade - b.grade) || String(a.letter).localeCompare(String(b.letter));
const STUDENT_STATUSES = ['studying', 'on_leave', 'transferred', 'graduated', 'expelled'];
const statusBadge = (s) => `<span class="badge st-${esc(s)}">${esc(t('sr_st_' + s))}</span>`;

/* ---------- Dates typed or pasted in many ways -> YYYY-MM-DD ('' if empty, null if not understood) ---------- */
function parseDateCell(v) {
  const s = String(v ?? '').trim();
  if (!s) return '';
  let m;
  if ((m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/))) return ymd(+m[1], +m[2], +m[3]);
  if ((m = s.match(/^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$/))) return ymd(+m[3], +m[2], +m[1]);
  if (/^\d{4,5}(\.\d+)?$/.test(s) && +s > 10000) {           // Excel date number
    const d = new Date(Date.UTC(1899, 11, 30) + Math.floor(+s) * 86400000);
    return ymd(d.getUTCFullYear(), d.getUTCMonth() + 1, d.getUTCDate());
  }
  return null;
}
function ymd(y, m, d) {
  const x = new Date(Date.UTC(y, m - 1, d));
  if (y < 1950 || y > 2100 || x.getUTCMonth() !== m - 1 || x.getUTCDate() !== d) return null;
  return `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
}

/* ---------- CSV / pasted Excel rows -> array of rows ---------- */
function parseDelimited(text) {
  text = String(text || '').replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  const first = text.split('\n').find(l => l.trim()) || '';
  const delim = ['\t', ';', ','].map(d => [d, first.split(d).length]).sort((a, b) => b[1] - a[1])[0][0];
  const rows = [];
  let row = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') q = false; else cell += c;
    } else if (c === '"' && cell === '') q = true;
    else if (c === delim) { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else cell += c;
  }
  if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
  return rows.map(r => r.map(x => x.trim())).filter(r => r.some(Boolean));
}

/* ---------- .xlsx (first sheet) -> array of rows, using the browser's own unzip ---------- */
async function readXlsx(file) {
  const buf = new Uint8Array(await file.arrayBuffer());
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  let e = buf.length - 22;
  while (e >= 0 && dv.getUint32(e, true) !== 0x06054b50) e--;
  if (e < 0) throw new Error('not a zip');
  const files = {};
  let p = dv.getUint32(e + 16, true);
  for (let i = 0, n = dv.getUint16(e + 10, true); i < n; i++) {
    const nlen = dv.getUint16(p + 28, true), xlen = dv.getUint16(p + 30, true), clen = dv.getUint16(p + 32, true);
    files[new TextDecoder().decode(buf.subarray(p + 46, p + 46 + nlen))] =
      { method: dv.getUint16(p + 10, true), size: dv.getUint32(p + 20, true), off: dv.getUint32(p + 42, true) };
    p += 46 + nlen + xlen + clen;
  }
  const get = async (name) => {
    const f = files[name];
    if (!f) return null;
    const start = f.off + 30 + dv.getUint16(f.off + 26, true) + dv.getUint16(f.off + 28, true);
    const data = buf.subarray(start, start + f.size);
    if (f.method === 0) return new TextDecoder().decode(data);
    const stream = new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Response(stream).text();
  };
  const xml = (s) => new DOMParser().parseFromString(s, 'application/xml');
  const texts = (el) => [...el.getElementsByTagName('t')].map(x => x.textContent).join('');
  const ssXml = await get('xl/sharedStrings.xml');
  const shared = ssXml ? [...xml(ssXml).getElementsByTagName('si')].map(texts) : [];
  const sheet = Object.keys(files).filter(k => /^xl\/worksheets\/sheet\d+\.xml$/.test(k))
    .sort((a, b) => parseInt(a.match(/\d+/)) - parseInt(b.match(/\d+/)))[0];
  if (!sheet) throw new Error('no sheet');
  const colIndex = (ref) => [...String(ref).replace(/\d+/g, '')].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0) - 1;
  const rows = [];
  for (const r of xml(await get(sheet)).getElementsByTagName('row')) {
    const row = [];
    for (const c of r.getElementsByTagName('c')) {
      const type = c.getAttribute('t'), v = c.getElementsByTagName('v')[0]?.textContent ?? '';
      row[colIndex(c.getAttribute('r'))] = type === 's' ? (shared[+v] ?? '') : type === 'inlineStr' ? texts(c) : v;
    }
    rows.push(Array.from(row, x => String(x ?? '').trim()));
  }
  return rows.filter(r => r.some(Boolean));
}
async function readTableFile(file) {
  if (/\.xlsx$/i.test(file.name)) return readXlsx(file);
  return parseDelimited(await file.text());
}

/* ---------- Download a table as CSV that opens correctly in Excel (UTF-8, semicolons) ---------- */
function downloadCsv(filename, rows) {
  const cell = (v) => { const s = String(v ?? ''); return /[";\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const blob = new Blob(['\uFEFF' + rows.map(r => r.map(cell).join(';')).join('\r\n')], { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
