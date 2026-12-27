/* Kitap: reads scanned Karakalpak books inside the visitor's own browser. Page: _src/kitap.py (texts, styles, html).
   Nothing is uploaded: pdf.js draws the pages, this file cuts and straightens them, Tesseract (WebAssembly) reads them,
   IndexedDB 'kitap' keeps the books on this device. Only shareLines() sends something, after the person agrees: corrected
   lines of checked pages → database function kt_send (sql/206, staff accounts only).
   Same rules as the Mac app (fold, straighten, lines, UNSURE): change both. */
(function () {
  'use strict';
  const D = JSON.parse(document.getElementById('kt-data').textContent), T = D.t;
  const $ = s => document.querySelector(s), mk = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  const say = (k, o) => String(T[k]).replace(/\{(\w+)\}/g, (m, a) => o && a in o ? o[a] : m);
  const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch { /* private window */ } } };
  const LANGS = ['kaa_cyrl', 'kaa', 'uzb', 'rus', 'eng'], OWN = ['kaa_cyrl', 'kaa'], UNSURE = 85, DPI = 300;
  const CDN = 'https://cdn.jsdelivr.net/npm/', GOOD = /\.(pdf|jpe?g|png|webp)$/i;
  const small = Math.min(screen.width, screen.height) < 700 || (navigator.deviceMemory || 8) <= 3;
  const MAXSIDE = small ? 3600 : 4900, CREW = Math.max(1, Math.min(small ? 1 : 4, Math.floor((navigator.hardwareConcurrency || 2) / 2)));
  let lang = store.get('kt-lang'), B = null, P = null, cur = -1, zoom = 1, job = null, dirty = false;
  if (!LANGS.includes(lang)) lang = 'kaa_cyrl';

  /* ---------- memory of this device ---------- */
  let _db;
  const db = () => _db || (_db = new Promise((ok, no) => {
    const r = indexedDB.open('kitap', 1);
    r.onupgradeneeded = () => { r.result.createObjectStore('books', { keyPath: 'id' }); r.result.createObjectStore('pages'); r.result.createObjectStore('src'); };
    r.onsuccess = () => ok(r.result); r.onerror = () => { _db = null; no(r.error); };
  }));
  const tx = async (st, mode, f) => { const d = await db(); return new Promise((ok, no) => { const t = d.transaction(st, mode), q = f(t.objectStore(st)); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => no(t.error || Error('db')); }); };
  const get = (s, k) => tx(s, 'readonly', o => o.get(k)), put = (s, v, k) => tx(s, 'readwrite', o => k === undefined ? o.put(v) : o.put(v, k)), del = (s, k) => tx(s, 'readwrite', o => o.delete(k));
  const all = s => tx(s, 'readonly', o => o.getAll()), key = (id, n) => id + '/' + String(n).padStart(4, '0');
  const range = id => IDBKeyRange.bound(id + '/', id + '/\uffff');
  const saveBook = b => put('books', { ...b, state: [...b.state] });

  // Cyrillic books can be shown, copied and saved in Latin letters (latin.js). The book itself always stays as it was read: corrections, the training lines and the PDF are Cyrillic.
  const lat = b => !!(b && b.latin && b.lang === 'kaa_cyrl'), out_ = t => lat(B) ? window.KTL.latin(t) : t;

  /* ---------- pictures ---------- */
  const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
  const ctx = c => c.getContext('2d', { willReadFrequently: true });
  function shrink(src, w, h) { const c = canvas(w, h), x = ctx(c); x.imageSmoothingQuality = 'high'; x.drawImage(src, 0, 0, c.width, c.height); return c; }
  function gray(c) { const d = ctx(c).getImageData(0, 0, c.width, c.height).data, g = new Uint8Array(c.width * c.height); for (let i = 0, j = 0; j < g.length; i += 4, j++) g[j] = (d[i] * 77 + d[i + 1] * 150 + d[i + 2] * 29) >> 8; return g; }
  const median = a => { const h = new Uint32Array(256); for (const v of a) h[v]++; let n = a.length / 2, i = 0; while ((n -= h[i]) > 0) i++; return i; };
  const smooth = (v, k) => v.map((_, i) => { let s = 0; for (let j = -k; j <= k; j++) s += v[Math.max(0, Math.min(v.length - 1, i + j))]; return s / (2 * k + 1); });
  function fold(src) {   // where an open book folds: the darkest strip near the centre, or else the emptiest one
    const c = shrink(src, src.width / 4, src.height / 4), g = gray(c), w = c.width, y0 = Math.floor(c.height * .15), y1 = Math.floor(c.height * .85), k = Math.max(3, Math.floor(w / 60)), col = [];
    for (let x = 0; x < w; x++) { const v = new Uint8Array(y1 - y0); for (let y = y0; y < y1; y++) v[y - y0] = g[y * w + x]; col.push(v); }
    const shade = smooth(col.map(median), k), paper = [...shade].sort((a, b) => a - b)[w >> 1], a = Math.floor(w * .4), b = Math.floor(w * .6);
    let best = a, val = 1e9; const min = Math.min(...shade.slice(a, b)), dark = min < paper - 12;
    const ink = dark ? null : smooth(col.map(v => { let n = 0; for (const p of v) if (p < paper - 60) n++; return n / v.length; }), k);
    for (let x = a; x < b; x++) { const s = dark ? shade[x] : ink[x] + .02 * Math.abs(x - w / 2) / w; if (s < val) { val = s; best = x; } }
    return best * 4;
  }
  function straighten(src) {
    const s = shrink(src, src.width / 4, src.height / 4), g0 = gray(s), w = Math.floor(s.width * .8), h = Math.floor(s.height * .88), ox = Math.floor(s.width * .1), oy = Math.floor(s.height * .06), paper = median(g0), xs = [], ys = [];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (g0[(y + oy) * s.width + x + ox] < paper - 55) { xs.push(x - w / 2); ys.push(y); }
    if (xs.length < 200) return src;
    const score = deg => { const t = Math.tan(deg * Math.PI / 180), r = new Float32Array(h + 80); for (let i = 0; i < xs.length; i++) { const y = ys[i] + xs[i] * t + 40, f = Math.floor(y); if (f >= 0 && f < h + 79) { r[f] += 1 - (y - f); r[f + 1] += y - f; } } let q = 0; for (let i = 1; i < r.length; i++) q += (r[i] - r[i - 1]) ** 2; return q; };
    const top = l => l.reduce((a, d) => { const v = score(d); return v > a[1] ? [d, v] : a; }, [0, -1]), seq = (a, b, st) => { const o = []; for (let d = a; d <= b + 1e-9; d += st) o.push(d); return o; };
    const base = score(0), rough = top(seq(-3, 3, .5))[0], [deg, v] = top(seq(rough - .4, rough + .4, .1));
    if (Math.abs(deg) < .15 || v < base * 1.05) return src;
    const c = canvas(src.width, src.height), x = ctx(c); x.fillStyle = `rgb(${paper},${paper},${paper})`; x.fillRect(0, 0, c.width, c.height);
    x.translate(c.width / 2, c.height / 2); x.rotate(deg * Math.PI / 180); x.drawImage(src, -c.width / 2, -c.height / 2); return c;
  }
  // A phone photo is rarely lit evenly, and Tesseract then loses the dark side of the page. The paper is measured on a small copy (brightest spot around each point, smoothed)
  // and every pixel is divided by it. Evenly lit scans come back untouched.
  function light(src) {
    const s = shrink(src, src.width / 8, src.height / 8), g = gray(s), w = s.width, h = s.height; if (w < 12 || h < 12) return src;
    const run = (a, f) => { const o = new Float32Array(w * h); f(a, o); return o; };
    const max = (a, st, lim, at) => run(a, (a, o) => { for (let i = 0; i < o.length; i++) { const p = at(i); let m = 0; for (let k = -4; k <= 4; k++) if (p + k >= 0 && p + k < lim) m = Math.max(m, a[i + k * st]); o[i] = m; } });
    const avg = (a, st, lim, at) => run(a, (a, o) => { for (let i = 0; i < o.length; i++) { const p = at(i); let m = 0, n = 0; for (let k = -6; k <= 6; k++) if (p + k >= 0 && p + k < lim) { m += a[i + k * st]; n++; } o[i] = m / n; } });
    const X = i => i % w, Y = i => Math.floor(i / w); let b = max(max(g, 1, w, X), w, h, Y); b = avg(avg(avg(avg(b, 1, w, X), w, h, Y), 1, w, X), w, h, Y);
    const inner = [...b].filter((_, i) => X(i) > w * .06 && X(i) < w * .94 && Y(i) > h * .06 && Y(i) < h * .94).sort((p, q) => p - q), at = f => inner[Math.floor((inner.length - 1) * f)];
    if (at(.05) > at(.95) * .9 && at(.5) > 195) return src;
    const c = canvas(src.width, src.height), x = ctx(c), o = ctx(src).getImageData(0, 0, src.width, src.height), d = o.data, W = src.width, H = src.height;
    for (let y = 0; y < H; y++) {
      const v = Math.min(h - 1, Math.max(0, (y + .5) * h / H - .5)), v0 = Math.floor(v), v1 = Math.min(h - 1, v0 + 1), fv = v - v0;
      for (let i = 0, p = y * W * 4; i < W; i++, p += 4) {
        const u = Math.min(w - 1, Math.max(0, (i + .5) * w / W - .5)), u0 = Math.floor(u), u1 = Math.min(w - 1, u0 + 1), fu = u - u0;
        const paper = (b[v0 * w + u0] * (1 - fu) + b[v0 * w + u1] * fu) * (1 - fv) + (b[v1 * w + u0] * (1 - fu) + b[v1 * w + u1] * fu) * fv, k = 245 / Math.max(paper, 1);
        d[p] = d[p + 1] = d[p + 2] = Math.min(255, (d[p] * 77 + d[p + 1] * 150 + d[p + 2] * 29) / 256 * k);
      }
    }
    x.putImageData(o, 0, 0); return c;
  }
  const jpeg = (c, q) => new Promise((ok, no) => c.toBlob(b => b ? ok(b) : no(Error('picture')), 'image/jpeg', q));
  function cut(src, x, w) { const c = canvas(w, src.height), t = ctx(c); t.filter = 'grayscale(1)'; t.drawImage(src, x, 0, w, src.height, 0, 0, w, src.height); return c; }
  let _pdf; const pdfjs = () => _pdf || (_pdf = import(CDN + 'pdfjs-dist@4.10.38/build/pdf.min.mjs').then(m => { m.GlobalWorkerOptions.workerSrc = CDN + 'pdfjs-dist@4.10.38/build/pdf.worker.min.mjs'; return m; }).catch(e => { _pdf = null; throw e; }));
  async function openScans(files) {   // → [{ draw: () => canvas }]
    const out = [];
    for (const f of files) {
      if (/\.pdf$/i.test(f.name) || f.type === 'application/pdf') {
        const m = await pdfjs(), doc = await m.getDocument({ data: new Uint8Array(await f.arrayBuffer()) }).promise;
        for (let i = 1; i <= doc.numPages; i++) out.push(async () => { const p = await doc.getPage(i), v = p.getViewport({ scale: 1 }), vp = p.getViewport({ scale: Math.min(DPI / 72, MAXSIDE / Math.max(v.width, v.height)) }), c = canvas(vp.width, vp.height); await p.render({ canvasContext: ctx(c), viewport: vp }).promise; p.cleanup(); return c; });
      } else out.push(async () => { const b = await createImageBitmap(f, { imageOrientation: 'from-image' }), m = Math.max(b.width, b.height), s = m > MAXSIDE ? MAXSIDE / m : m < 1500 ? 2 : 1, c = shrink(b, b.width * s, b.height * s); b.close(); return c; });
    }
    return out;
  }

  /* ---------- reading ---------- */
  let _tess; const tess = () => _tess || (_tess = new Promise((ok, no) => { const s = mk('script'); s.src = D.dir + 'tesseract.min.js?v=' + D.v; s.onload = () => ok(window.Tesseract); s.onerror = () => { _tess = null; no(Error('net')); }; document.head.append(s); }));
  async function hire(l, note) {
    const X = await tess(), w = await X.createWorker(l, 1, { workerPath: D.dir + 'worker.min.js?v=' + D.v, corePath: D.dir.replace(/\/$/, ''), langPath: OWN.includes(l) ? D.dir.replace(/\/$/, '') : `${CDN}@tesseract.js-data/${l}@1.0.0/4.0.0_best_int`, cachePath: OWN.includes(l) ? 'kitap-' + D.v : 'kitap', gzip: true, logger: m => note && note(m), errorHandler: () => {} });
    await w.setParameters({ tessedit_pageseg_mode: '3', user_defined_dpi: String(DPI) }); return w;
  }
  function linesOf(tsv) {
    const L = []; let k = '';
    for (const r of tsv.split('\n')) { const c = r.split('\t'); if (c[0] !== '5' || !(c[11] || '').trim()) continue; const id = c[2] + ',' + c[3] + ',' + c[4]; if (id !== k) { k = id; L.push([]); } L[L.length - 1].push({ t: c[11].trim(), c: +c[10], x: +c[6], y: +c[7], w: +c[8], h: +c[9] }); }
    const out = [];
    for (const ws of L) {
      if (!ws.some(w => /[\p{L}\p{N}]/u.test(w.t)) || Math.max(...ws.map(w => w.c)) < 25) continue;   // specks and page ornaments
      const hs = ws.map(w => w.h).sort((a, b) => a - b), mh = hs[hs.length >> 1], g = ws.filter(w => w.h <= mh * 2.2), q = g.length ? g : ws;
      const x = Math.min(...q.map(w => w.x)), y = Math.min(...q.map(w => w.y));
      out.push({ t: ws.map(w => w.t).join(' '), box: [x, y, Math.max(...q.map(w => w.x + w.w)) - x, Math.max(...q.map(w => w.y + w.h)) - y], u: ws.map((w, i) => w.c < UNSURE ? i : -1).filter(i => i >= 0) });
    }
    const step = out.slice(1).map((b, i) => b.box[1] - out[i].box[1]).filter(d => d > 0).sort((a, b) => a - b), usual = step[Math.floor(step.length / 3)] || 0;
    out.forEach((b, i) => { if (i && usual && b.box[1] - out[i - 1].box[1] > usual * 1.45) b.gap = 1; });
    return out;
  }
  const halves = (c, two) => { if (!two) return [cut(c, 0, c.width)]; const x = fold(c); return [cut(c, 0, x), cut(c, x, c.width - x)]; };
  async function sheet(q) { const s = straighten(light(q)), w = 200 * Math.min(1, s.width / s.height * 1.4), th = shrink(s, w, w * s.height / s.width), p = { img: await jpeg(s, .85), thumb: await jpeg(th, .75), size: [s.width, s.height], lines: null }; s.width = q.width = 1; return p; }
  // One running job at a time: cuts what is not cut yet, reads what is not read yet.
  // halt() stops it at once: the page being read is left for later, a scan being cut is finished first, and the next job waits for that.
  let prior = Promise.resolve();
  function halt(gone) { const J = job; job = null; if (J) { J.stop = true; J.gone = !!gone; J.bell(); } }
  function work(b) {
    halt(); b.paused = false; let bell; const stopped = new Promise(r => { bell = r; }), before = prior;
    const J = job = { id: b.id, b, stop: false, stage: 'open', got: 0, scans: 0, part: 0, bell: () => { bell(); ring(); } }, queue = [], crew = []; let wake = [], cutting = true, wakeLock = null;
    const ring = () => { const w = wake; wake = []; w.forEach(f => f()); }, tell = () => { if (B && B.id === b.id) bar(); };
    try { if (navigator.wakeLock) navigator.wakeLock.request('screen').then(l => { if (J.stop || J.end) l.release(); else wakeLock = l; }).catch(() => {}); } catch { /* not allowed */ }
    const hand = async first => {
      const w = await hire(b.lang, m => { if (first && /loading|initializ/.test(m.status)) { J.part = /language/.test(m.status) ? .5 + m.progress / 2 : m.progress / 2; if (J.stage !== 'read') tell(); } }); crew.push(w);
      if (first) { J.stage = 'read'; tell(); }
      while (!J.stop) {
        const n = queue.shift(); if (n === undefined) { if (!cutting) return; await new Promise(r => wake.push(r)); continue; }
        const p = await get('pages', key(b.id, n)); if (!p || J.stop) continue;
        const r = await Promise.race([w.recognize(p.img, {}, { text: false, tsv: true }), stopped]); if (J.stop) return;
        const now = await get('pages', key(b.id, n)); if (!now || J.stop) return;
        now.lines = linesOf(r.data.tsv); now.checked = false; now.edited = false; await put('pages', now, key(b.id, n)); if (J.stop) return;
        b.state[n] = 1; await saveBook(b); if (B && B.id === b.id) { mark(n); tell(); if (P && P.n === n) turn(n, true); }
      }
    };
    const slice = async () => {
      if (!b.ready) {
        const src = await get('src', b.id); if (!src) throw Error('scan');
        const scans = await openScans(src).catch(e => { throw Error(/fetch|import|network/i.test(e.message) ? 'net' : 'scan'); }); J.scans = b.scans = scans.length; let n = b.state.length;
        for (let i = b.cut || 0; i < scans.length; i++) {
          if (J.stop) return; J.got = i + 1; tell();
          const c = await scans[i](), parts = halves(c, c.width > c.height * 1.15);
          c.width = 1;
          const ps = []; for (const q of parts) ps.push(await sheet(q)); if (J.stop) return;   // from here the scan is finished whole, or a stop would leave half of it twice
          for (const p of ps) { await put('pages', p, key(b.id, n)); b.state[n] = 0; if (b.scan) b.scan[n] = i; queue.push(n); n++; }
          if (J.gone) { await tx('pages', 'readwrite', o => o.delete(range(b.id))); return; }
          b.cut = i + 1; await saveBook(b); if (B && B.id === b.id) { strip(); if (!P) turn(0); } ring(); await new Promise(r => setTimeout(r));
        }
        b.ready = true; await saveBook(b); if (!b.scan) await del('src', b.id);   // the scan stays for recut(); drop() removes it
      }
      cutting = false; ring();
    };
    prior = (async () => {
      await before.catch(() => {}); if (J.stop) return; b.state.forEach((s, n) => { if (!s) queue.push(n); });
      try { const rest = []; await Promise.all([slice(), hand(true).then(() => {}), new Promise(r => setTimeout(r, 1500)).then(() => { for (let i = 1; i < CREW && !J.stop && b.state.length + J.scans > 3; i++) rest.push(hand(false)); return Promise.all(rest); })]); }
      catch (e) { if (!J.stop) { J.stop = true; ring(); const m = e && e.message; J.err = m === 'scan' ? 'fail' : (e && e.name === 'QuotaExceededError') ? 'full' : m === 'net' || !navigator.onLine || J.stage !== 'read' ? 'net' : 'err'; if (window.console) console.warn('kitap', e); if (J.err === 'fail' && !b.state.length) { await drop(b.id); if (B && B.id === b.id) leave(); } if (!B || B.id === b.id) toast(T[J.err]); } }
      finally { J.end = true; crew.forEach(w => w.terminate()); if (wakeLock) wakeLock.release().catch(() => {}); if (job === J) job = null; tell(); }
    })();
  }
  // "This photo shows 1 page | 2 pages": cuts one scan again. The pages after it move by one, all in one database transaction.
  let busy = false;
  async function recut(two) {
    const b = B; await keep(); if (busy || !b || !P || !b.ready || !b.scan) return; const k = b.scan[P.n], a = b.scan.indexOf(k), old = b.scan.filter(x => x === k).length; if ((old > 1) === two) return;
    for (let n = a; n < a + old; n++) { const p = await get('pages', key(b.id, n)); if (p && (p.edited || p.checked)) { if (!await ask(T.cq, T.cp, T.cb)) return foot(); break; } }
    busy = true; if (job && job.id === b.id) halt(); await prior; P = null; cur = -1; $('#ktHl').hidden = true; $('#ktLines').replaceChildren(mk('p', 'kt-empty', T.wait)); foot(); bar();
    try {
      const src = await get('src', b.id), scans = await openScans(src), c = await scans[k](), np = []; for (const q of halves(c, two)) np.push(await sheet(q)); c.width = 1;
      const state = [...b.state], scan = [...b.scan]; state.splice(a, old, ...np.map(() => 0)); scan.splice(a, old, ...np.map(() => k)); const d = await db();
      await new Promise((ok, no) => {
        const t = d.transaction(['pages', 'books'], 'readwrite'), o = t.objectStore('pages'), rest = IDBKeyRange.bound(key(b.id, a), b.id + '/\uffff'), q = o.getAll(rest); t.oncomplete = ok; t.onerror = t.onabort = () => no(t.error || Error('db'));
        q.onsuccess = () => { o.delete(rest); [...np, ...q.result.slice(old)].forEach((p, i) => o.put(p, key(b.id, a + i))); t.objectStore('books').put({ ...b, state, scan }); };
      });
      b.state = state; b.scan = scan;
    } catch (e) { if (window.console) console.warn('kitap', e); toast(e && e.name === 'QuotaExceededError' ? T.full : navigator.onLine ? T.fail : T.net); }
    busy = false; if (B !== b) return; $('#ktStrip').replaceChildren(); strip(); await turn(a); bar(); if (pending(b)) work(b);
  }
  async function pause() { const b = B; if (!b || busy) return; if (job && job.id === b.id) { b.paused = true; halt(); bar(); await prior; if (!job) await saveBook(b); } else work(b); if (B !== b) return; bar(); if (P && !P.lines) turn(P.n, true); }
  const pending = b => !b.ready || b.state.some(s => !s);
  async function drop(id) { if (job && job.id === id) { halt(true); await prior; } await del('books', id); await del('src', id); await tx('pages', 'readwrite', o => o.delete(range(id))); }

  /* ---------- the start block ---------- */
  function choose() { document.querySelectorAll('#ktLangs input').forEach(r => { r.checked = r.value === lang; }); }
  async function shelf() {
    let l = []; try { l = (await all('books')).sort((a, b) => b.made - a.made); } catch { /* no storage: nothing kept */ }
    $('#ktShelf').hidden = !l.length;
    const rows = []; for (const b of l) {
      const r = mk('li'), p = b.state.length ? await get('pages', key(b.id, 0)) : null, im = mk(p ? 'img' : 'span', 'kt-cov'); if (p) { im.src = URL.createObjectURL(p.thumb); im.onload = () => URL.revokeObjectURL(im.src); im.alt = ''; }
      const go = mk('button', 'kt-go'), ck = b.state.filter(s => s === 2).length; go.type = 'button'; go.append(mk('b', '', b.title), mk('span', '', `${T.lang[b.lang]}, ` + (ck ? say('chk', { a: ck, b: b.state.length }) : say('pages', { n: b.state.length })))); go.onclick = () => open(b.id);
      const x = mk('button', 'kt-link', T.del); x.type = 'button'; x.onclick = async () => { if (await ask(T.delq, T.delp, T.del)) { await drop(b.id); shelf(); } }; r.append(im, go, x); rows.push(r);
    } $('#ktBooks').replaceChildren(...rows);
  }
  async function take(list) {
    const fs = [...list].filter(f => GOOD.test(f.name) || /^(image\/(jpeg|png|webp)|application\/pdf)$/.test(f.type)); if (!fs.length) return toast(T.bad);
    fs.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
    const id = crypto.randomUUID ? crypto.randomUUID().slice(0, 13) : String(Date.now()), b = { id, title: fs[0].name.replace(GOOD, '').replace(/_/g, ' ').slice(0, 120) || 'Kitap', lang, made: Date.now(), state: [], scan: [], ready: false, cut: 0 };
    try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); await put('src', fs, id); await saveBook(b); } catch { return toast(T.full); }
    open(id);
  }

  /* ---------- the reader ---------- */
  const TOP = ['#ktRead', '#ktAsk', '#ktToast'].map($);
  let urls = [], pic = '', back = null;
  async function open(id) {
    const b = job && job.id === id ? job.b : await get('books', id); if (!b) return shelf(); B = b; P = null; cur = -1; back = document.activeElement;
    const R = $('#ktRead'); R.hidden = false; document.documentElement.classList.add('kt-lock'); [...document.body.children].forEach(e => { if (!TOP.includes(e) && !e.inert) { e.inert = true; e.dataset.ktInert = 1; } });
    urls.forEach(URL.revokeObjectURL); urls = []; $('#ktStrip').replaceChildren(); $('#ktLines').replaceChildren(mk('p', 'kt-empty', T.opening)); $('#ktPic').removeAttribute('src'); $('#ktHl').hidden = true;
    $('#ktTitle').value = b.title; $('#ktRelang').value = b.lang; foot(); bar(); strip(); $('#ktBack').focus();
    if (history.state !== 'kitap') history.pushState('kitap', '');
    if (b.state.length) await turn(Math.min(+(store.get('kt-at-' + id) || 0), b.state.length - 1));
    if (pending(b) && !b.paused && !(job && job.id === id)) work(b); bar();
  }
  async function leave() { await keep(); if (!B) return; B = P = null; $('#ktRead').hidden = true; document.documentElement.classList.remove('kt-lock'); document.querySelectorAll('[data-kt-inert]').forEach(e => { e.inert = false; delete e.dataset.ktInert; }); await shelf(); if (back && back.isConnected) back.focus(); }
  addEventListener('popstate', () => { if (B) leave(); });
  function bar() {
    if (!B) return; const pr = $('#ktProg'), n = B.state.length, done = B.state.filter(Boolean).length, ck = B.state.filter(s => s === 2).length, J = job && job.id === B.id ? job : null;
    const meter = (t, a, b) => { const i = mk('i'), m = mk('span', 'kt-meter'); i.style.width = 100 * a / Math.max(1, b) + '%'; m.append(i); pr.replaceChildren(mk('span', '', t), m); };
    if (J && J.stage === 'open' && J.part < 1) meter(T.load, J.part, 1); else if (J && !B.ready && J.scans) meter(say('cutting', { a: J.got, b: J.scans }), J.got, J.scans); else if (J && done < n) meter(say('reading', { a: done, b: n }), done, n); else if (!J && B.paused && pending(B)) meter(say('paused', { a: done, b: Math.max(n, B.ready ? 0 : B.scans || 0) }), done, Math.max(n, B.ready ? 0 : B.scans || 0)); else if (n) meter(say('chk', { a: ck, b: n }), ck, n); else pr.textContent = T.opening;
    const pb = $('#ktPause'); pb.hidden = busy || !pending(B); pb.textContent = J ? T.pause : T.resume;
    $('#ktRelang').disabled = $('#ktTwo').disabled = !B.ready || busy;
  }
  const eye = new IntersectionObserver(es => es.forEach(async e => { if (!e.isIntersecting || !B) return; eye.unobserve(e.target); const p = await get('pages', key(B.id, e.target.dataset.n)); if (p) { const u = URL.createObjectURL(p.thumb); urls.push(u); e.target.firstChild.style.backgroundImage = `url(${u})`; } }), { rootMargin: '400px' });
  function mark(n) { const b = $('#ktStrip').children[n]; if (b) { b.classList.toggle('wait', !B.state[n]); b.classList.toggle('ok', B.state[n] === 2); } }
  function strip() { const s = $('#ktStrip'); for (let i = s.children.length; i < B.state.length; i++) { const b = mk('button'); b.type = 'button'; b.dataset.n = i; b.append(mk('span', 'kt-th'), String(i + 1)); b.onclick = () => turn(i); s.append(b); eye.observe(b); } B.state.forEach((_, i) => mark(i)); }
  let tn = 0;
  async function turn(n, same) {
    if (busy) return;
    if (!same) await keep(); const id = B && B.id, my = ++tn, p = id && await get('pages', key(id, n)); if (!p || my !== tn || !B || B.id !== id) return; P = { ...p, n }; cur = -1; store.set('kt-at-' + id, n);
    [...$('#ktStrip').children].forEach((b, i) => { if (i === n) { b.setAttribute('aria-current', 'true'); b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); } else b.removeAttribute('aria-current'); });
    if (pic) URL.revokeObjectURL(pic); pic = URL.createObjectURL(p.img); $('#ktPic').src = pic; $('#ktHl').hidden = true; size(); if (!same) $('#ktScan').scrollTo(0, 0);
    const L = $('#ktLines'); L.scrollTo(0, 0); if (!p.lines || !p.lines.length) L.replaceChildren(mk('p', 'kt-empty', p.lines ? T.blank : B.paused ? T.pwait : T.wait)); else L.replaceChildren(...P.lines.map(line)); foot();
  }
  function line(l, i) {
    const d = mk('div', 'kt-ln' + (l.gap ? ' gap' : '')), c = mk('div', 'kt-crop'), t = mk('div', 'kt-t'); t.contentEditable = 'true'; t.spellcheck = false; t.setAttribute('role', 'textbox'); t.setAttribute('aria-label', say('ln', { n: i + 1 }));
    const ro = lat(B), w = l.t.split(' ').map(out_); if (ro) { t.contentEditable = 'false'; t.tabIndex = 0; t.setAttribute('aria-readonly', 'true'); t.lang = 'kaa-Latn'; } t.replaceChildren(...w.flatMap((x, k) => [l.u.includes(k) ? mk('u', '', x) : x, k < w.length - 1 ? ' ' : '']));
    t.onfocus = () => focus(i); t.onpaste = e => { e.preventDefault(); document.execCommand('insertText', false, e.clipboardData.getData('text/plain').replace(/\s+/g, ' ')); };
    t.oninput = () => { const L = P.lines[i]; if (L.was === undefined) L.was = L.t; L.t = t.textContent.replace(/\s+/g, ' ').trim(); L.u = []; P.edited = dirty = true; t.querySelectorAll('u').forEach(u => { if (u.contains(getSelection().anchorNode)) u.replaceWith(...u.childNodes); }); foot(); later(); };
    t.onkeydown = e => { const go = e.key === 'Enter' || (e.key === 'ArrowDown' && !e.shiftKey) ? 1 : e.key === 'ArrowUp' && !e.shiftKey ? -1 : 0; if (go && !e.isComposing) { e.preventDefault(); const n = $('#ktLines').children[i + go]; if (n) caret(n.querySelector('.kt-t')); } };
    d.append(c, t); return d;
  }
  function caret(t, node) { t.focus(); const r = document.createRange(); r.selectNodeContents(node || t); if (!node) r.collapse(true); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }
  function focus(i) {
    if (cur === i) return; const L = $('#ktLines').children; if (L[cur]) { L[cur].classList.remove('cur'); L[cur].firstChild.style.height = 0; } cur = i;
    const d = L[i], [x, y, w, h] = P.lines[i].box, c = d.firstChild, pad = 16, room = d.clientWidth - 18, s = Math.min(room / (w + pad * 2), .62), m = Math.round(h * .22); d.classList.add('cur');
    Object.assign(c.style, { width: Math.min(room, (w + pad * 2) * s) + 'px', height: (h + m * 2) * s + 'px', backgroundImage: `url(${pic})`, backgroundSize: P.size[0] * s + 'px auto', backgroundPosition: `${-(x - pad) * s}px ${-(y - m) * s}px` }); box();
    const q = $('#ktScan'), k = $('#ktSheet').clientWidth / P.size[0], Y = y * k + $('#ktSheet').offsetTop; if (Y < q.scrollTop + 40 || Y > q.scrollTop + q.clientHeight - 80) q.scrollTo({ top: Y - q.clientHeight / 3 }); setTimeout(() => d.scrollIntoView({ block: 'nearest' }), 170);
  }
  function box() { const b = $('#ktHl'); if (cur < 0 || !P || !P.lines) { b.hidden = true; return; } const k = $('#ktSheet').clientWidth / P.size[0], [x, y, w, h] = P.lines[cur].box; b.hidden = false; Object.assign(b.style, { left: x * k - 7 + 'px', top: y * k - 5 + 'px', width: w * k + 14 + 'px', height: h * k + 10 + 'px' }); }
  function size() { if (!P) return; const q = $('#ktScan'), W = q.clientWidth - 28, H = q.clientHeight - 28, [w, h] = P.size, fit = Math.min(W / w, Math.max(H / h, W / w * .72)); $('#ktSheet').style.width = w * fit * zoom + 'px'; $('#ktSheet').style.aspectRatio = `${w}/${h}`; box(); }
  function foot() { const tw = $('#ktTwo'); tw.hidden = !P || !B || !B.scan; if (!tw.hidden) tw.value = B.scan.filter(x => x === B.scan[P.n]).length > 1 ? '2' : '1'; const us = $('#ktLines').querySelectorAll('u').length, L = P && P.lines, all = L ? L.reduce((a, l) => a + l.t.split(' ').length, 0) : 0, bad = all > 25 && us / all > .55; $('#ktLeft').textContent = L && L.length ? bad ? T.blur : lat(B) ? T.lat : us ? say('left', { n: us }) : T.left0 : ''; $('#ktLeft').classList.toggle('bad', bad); $('#ktCheck').hidden = !L; $('#ktNext').hidden = !L || lat(B); script_(); $('#ktCopy').hidden = !L || !L.length; $('#ktCheck').textContent = P && P.checked ? T.checked + ' ✓' : T.check; $('#ktCheck').classList.toggle('quiet', !!(P && P.checked)); }
  function script_() { const on = lat(B); $('#ktAbc').hidden = !B || B.lang !== 'kaa_cyrl'; $('#ktCy').setAttribute('aria-pressed', !on); $('#ktLa').setAttribute('aria-pressed', on); $('#ktRead').classList.toggle('lat', on); }
  async function letters(on) { const b = B; if (!b || lat(b) === on) return; await keep(); if (B !== b) return; b.latin = on; await saveBook(b); if (B !== b) return; const at = $('#ktLines').scrollTop; if (P) await turn(P.n, true); else foot(); $('#ktLines').scrollTop = at; }
  let lt; const later = () => { clearTimeout(lt); lt = setTimeout(keep, 700); };
  async function keep() { clearTimeout(lt); if (!dirty || !P || !B) return; dirty = false; const { n, ...p } = P; try { await put('pages', p, key(B.id, n)); } catch { dirty = true; toast(T.full); } }
  async function next() {
    const us = [...$('#ktLines').querySelectorAll('u')], a = getSelection().anchorNode, at = a && $('#ktLines').contains(a) ? a : null; let u = us.find(u => !at || (!u.contains(at) && (at.compareDocumentPosition(u) & 4)));
    if (!u) for (let n = P.n + 1; n < B.state.length; n++) if (B.state[n] === 1) { const q = await get('pages', key(B.id, n)); if (q && q.lines && q.lines.some(l => l.u.length)) { await turn(n); u = $('#ktLines u'); break; } }
    u = u || us[0]; if (!u) return toast(T.left0); showText(true); caret(u.closest('.kt-t'), u);
  }
  async function check() { P.checked = !P.checked; dirty = true; await keep(); B.state[P.n] = P.checked ? 2 : 1; const live = B; await saveBook(live); mark(P.n); foot(); bar(); if (P.checked && P.n + 1 < B.state.length) turn(P.n + 1); }
  function showText(on) { $('#ktRead').classList.toggle('pic', !on); $('#ktTabT').setAttribute('aria-pressed', on); $('#ktTabP').setAttribute('aria-pressed', !on); size(); }

  /* ---------- copying: lines are joined into paragraphs, a word cut at the end of a line becomes whole ---------- */
  function flow(lines) {
    const L = (lines || []).filter(l => l.t); if (!L.length) return '';
    const at = (a, f) => a.sort((x, y) => x - y)[Math.floor((a.length - 1) * f)], h = at(L.map(l => l.box[3]), .5), cols = [[]];
    L.forEach((l, i) => { if (i && l.box[1] < L[i - 1].box[1] - h) cols.push([]); cols[cols.length - 1].push(l); });   // back to the top of the page = the next column, with its own edges
    const edge = new Map(); for (const c of cols) { const e = [at(c.map(l => l.box[0]), .2), at(c.map(l => l.box[0] + l.box[2]), .8)]; c.forEach(l => edge.set(l, e)); }
    let o = L[0].t;
    for (let i = 1; i < L.length; i++) {
      const p = L[i - 1], l = L[i], t = l.t, [pl, pr] = edge.get(p), fresh = p.box[0] + p.box[2] < pr - (pr - pl) * .1 || l.box[0] > edge.get(l)[0] + h;   // the line before is short, or this one is indented
      if (/\p{L}[-\u2010\u00ad]$/u.test(o) && /^\p{Ll}/u.test(t)) o = o.slice(0, -1) + t; else o += (l.gap ? '\n\n' : fresh ? '\n' : ' ') + t;
    }
    return o;
  }
  async function toClip(text, done) {   // text: a string, or a promise (Safari wants the clipboard asked for at once, inside the press)
    try {
      if (typeof text === 'string') await navigator.clipboard.writeText(text);
      else if (window.ClipboardItem) await navigator.clipboard.write([new ClipboardItem({ 'text/plain': text.then(t => new Blob([t], { type: 'text/plain' })) })]);
      else await navigator.clipboard.writeText(await text);
      toast(done);
    } catch (e) {
      const a = mk('textarea'); a.value = await text; a.style.cssText = 'position:fixed;top:0;opacity:0'; $('#ktRead').append(a); a.select(); let good = false; try { good = document.execCommand('copy'); } catch { /* not allowed */ } a.remove(); toast(good ? done : T.cperr);
    }
  }
  function copyPage() { const t = P ? out_(flow(P.lines)) : ''; if (!t) return toast(T.cpnone); toClip(t, say('cppage', { n: P.n + 1 })); }
  function copyAll() { shut(); const rest = B.state.filter(s => !s).length, text = (async () => { await keep(); return (await pages(B.id)).map(p => out_(flow(p.lines))).filter(Boolean).join('\n\n'); })(); if (B.state.length === rest) return toast(T.cpnone); toClip(text, rest ? say('cprest', { n: rest }) : T.cpall); }

  /* ---------- saving ---------- */
  async function pages(id) { const o = []; for (let n = 0; n < B.state.length; n++) o.push(await get('pages', key(id, n)) || { lines: [] }); return o; }
  function down(blob, ext) { const a = mk('a'); a.href = URL.createObjectURL(blob); a.download = (B.title.replace(/[^\p{L}\p{N} .()_-]+/gu, ' ').replace(/\s+/g, ' ').trim() || 'Kitap') + ' - text' + ext; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 6e4); toast(say('saved', { f: a.download })); }
  const script = src => new Promise((ok, no) => { const s = mk('script'); s.src = src; s.onload = ok; s.onerror = () => no(Error('net')); document.head.append(s); });
  const OUT = {
    async txt(ps) { down(new Blob([ps.map((p, i) => `[${i + 1}]\n\n` + (p.lines || []).filter(l => l.t).map(l => (l.gap ? '\n' : '') + out_(l.t)).join('\n')).join('\n\n\n') + '\n'], { type: 'text/plain;charset=utf-8' }), (lat(B) ? ' - latin' : '') + '.txt'); },
    async docx(ps) { if (!window.makeDocx) await script(D.docx); const blocks = []; ps.forEach(p => { const L = (p.lines || []).filter(l => l.t); if (!L.length) return; if (blocks.length) blocks.push({ pageBreak: true }); L.forEach((l, i) => blocks.push({ p: out_(l.t), before: l.gap && i ? 10 : 0, after: 0 })); }); down(window.makeDocx({ font: 'Times New Roman', size: 12, blocks }), (lat(B) ? ' - latin' : '') + '.docx'); },
    async pdf(ps) {   // the scan with the (corrected) text laid invisibly over each line
      const [L, fk, ttf] = await Promise.all([import(CDN + 'pdf-lib@1.17.1/+esm'), import(CDN + '@pdf-lib/fontkit@1.1.1/+esm'), fetch(D.ttf).then(r => { if (!r.ok) throw Error('net'); return r.arrayBuffer(); })]);
      const doc = await L.PDFDocument.create(); doc.registerFontkit(fk.default || fk); const font = await doc.embedFont(ttf, { subset: true }), k = 72 / DPI; doc.setTitle(B.title);
      for (const p of ps) {
        if (!p.img) continue; const [w, h] = p.size, pg = doc.addPage([w * k, h * k]); pg.drawImage(await doc.embedJpg(await p.img.arrayBuffer()), { x: 0, y: 0, width: w * k, height: h * k });
        for (const l of p.lines || []) { if (!l.t) continue; const [x, y, W, H] = l.box, s = Math.max(4, H * k * .8), tw = font.widthOfTextAtSize(l.t, s) || 1; pg.pushOperators(L.pushGraphicsState(), L.setTextRenderingMode(L.TextRenderingMode.Invisible), L.setCharacterSqueeze(100 * W * k / tw)); pg.drawText(l.t, { x: x * k, y: (h - y - H * .8) * k, size: s, font }); pg.pushOperators(L.popGraphicsState()); }
      }
      down(new Blob([await doc.save()], { type: 'application/pdf' }), '.pdf');
    }
  };
  async function out(kind) { shut(); await keep(); const rest = B.state.filter(s => !s).length; if ((rest || !B.ready) && !await ask(T.ww, say('remains', { n: rest }), T.anyway)) return; toast(T.making); try { await OUT[kind](await pages(B.id)); } catch (e) { toast(T.net); } }

  /* ---------- lines for training (only after the person agrees) ---------- */
  const AK = 'sb-' + D.sb[0].replace(/^https?:\/\//, '').split('.')[0] + '-auth-token';
  async function token() {
    let s = null; try { s = JSON.parse(localStorage.getItem(AK)); } catch { /* none */ } if (!s || !s.access_token) return null; if (!s.expires_at || s.expires_at * 1e3 > Date.now() + 6e4) return s.access_token;
    const r = await fetch(D.sb[0] + '/auth/v1/token?grant_type=refresh_token', { method: 'POST', headers: { apikey: D.sb[1], 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: s.refresh_token }) }).catch(() => null); if (!r || !r.ok) return null;
    const n = await r.json(); if (!n.expires_at) n.expires_at = Math.floor(Date.now() / 1e3) + (n.expires_in || 3600); store.set(AK, JSON.stringify(n)); return n.access_token;
  }
  async function shareLines() {
    shut(); await keep(); if (!OWN.includes(B.lang)) return toast(T.sh_lang); if (!B.state.includes(2)) return toast(T.sh_none);
    const tk = await token(); if (!tk) return toast(T.sh_login, T.login, () => window.open(D.portal, '_blank', 'noopener'));
    if (!await ask(T.sh_q, T.sh_p, T.sh_go, T.sh_ok)) return; toast(T.making); let sent = 0; const id = B.id, lg = B.lang;
    try {
      for (let n = 0; n < B.state.length; n++) {
        if (B.state[n] !== 2) continue; const p = await get('pages', key(id, n)); if (!p || p.sent) continue;
        const ok = p.lines.filter(l => l.t.length > 3 && l.t.length <= 200 && !/\d{5,}|\d[\d\s()+-]{7,}\d|@/.test(l.t)), pick = [...ok.filter(l => l.was !== undefined && l.was !== l.t), ...ok.filter(l => l.was === undefined || l.was === l.t)].slice(0, 12), im = await createImageBitmap(p.img), rows = [];
        for (const l of pick) { const [x, y, w, h] = l.box, X = Math.max(0, x - 14), Y = Math.max(0, y - 10), W = Math.min(im.width - X, w + 28), H = Math.min(im.height - Y, h + 20), s = Math.min(1, 56 / H, 1800 / W), c = canvas(W * s, H * s); ctx(c).drawImage(im, X, Y, W, H, 0, 0, c.width, c.height); rows.push({ t: l.t, was: l.was === undefined ? null : l.was, img: c.toDataURL('image/jpeg', .7).split(',')[1] }); }
        im.close(); if (rows.length) { const r = await fetch(D.sb[0] + '/rest/v1/rpc/kt_send', { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: D.sb[1], Authorization: 'Bearer ' + tk }, body: JSON.stringify({ p_lang: lg, p_lines: rows }) }), j = await r.json().catch(() => null); if (!r.ok || !j) throw Error('net'); if (!j.ok) { toast(T['sh_e_' + j.error] || T.net); return; } sent += j.added; }
        const now = await get('pages', key(id, n)); now.sent = true; await put('pages', now, key(id, n)); if (P && B && B.id === id && P.n === n) P.sent = true;
      }
      toast(sent ? say('sh_done', { n: sent }) : T.sh_old);
    } catch { toast(T.net); }
  }

  /* ---------- small things ---------- */
  let tt; function toast(m, act, fn) { const t = $('#ktToast'); t.replaceChildren(mk('span', '', m)); if (act) { const b = mk('button', 'kt-link', act); b.type = 'button'; b.onclick = fn; t.append(b); } t.hidden = false; clearTimeout(tt); tt = setTimeout(() => { t.hidden = true; }, act ? 12000 : 6000); }
  function ask(h, p, ok, tick) { const d = $('#ktAsk'), c = $('#ktTick'), b = $('#ktYes'); d.querySelector('h2').textContent = h; d.querySelector('p').textContent = p; b.textContent = ok; c.parentNode.hidden = !tick; c.nextSibling.textContent = tick || ''; c.checked = false; b.disabled = !!tick; c.onchange = () => { b.disabled = !c.checked; }; d.showModal(); $('#ktToast').hidden = true; return new Promise(r => { const end = v => { d.close(); r(v); }; $('#ktNo').onclick = () => end(false); b.onclick = () => end(true); d.oncancel = () => r(false); }); }
  const shut = () => { $('#ktKinds').hidden = true; $('#ktSave').setAttribute('aria-expanded', 'false'); };
  $('#ktPick').onclick = () => $('#ktFile').click(); $('#ktFile').onchange = e => { const l = [...e.target.files]; e.target.value = ''; take(l); };
  document.querySelectorAll('#ktLangs input').forEach(r => { r.onchange = () => { lang = r.value; store.set('kt-lang', lang); }; });
  const drop_ = $('#ktDrop'); let depth = 0; const files = e => e.dataTransfer && [...e.dataTransfer.types].includes('Files');
  addEventListener('dragenter', e => { if (files(e) && !B) { depth++; drop_.classList.add('over'); } }); addEventListener('dragleave', () => { if (depth && !--depth) drop_.classList.remove('over'); }); addEventListener('dragover', e => { if (files(e)) e.preventDefault(); });
  addEventListener('drop', e => { if (!files(e)) return; e.preventDefault(); depth = 0; drop_.classList.remove('over'); if (!B) take(e.dataTransfer.files); });
  $('#ktBack').onclick = () => { if (history.state === 'kitap') history.back(); else leave(); }; $('#ktNext').onclick = next; $('#ktCopy').onclick = copyPage; $('#ktPause').onclick = pause; $('#ktCheck').onclick = check; $('#ktTabT').onclick = () => showText(true); $('#ktTabP').onclick = () => showText(false);
  $('#ktZi').onclick = () => { zoom = Math.min(3, zoom * 1.25); size(); }; $('#ktZo').onclick = () => { zoom = Math.max(.6, zoom / 1.25); size(); }; addEventListener('resize', size);
  $('#ktCy').onclick = () => letters(false); $('#ktLa').onclick = () => letters(true);
  $('#ktTwo').onchange = e => recut(e.target.value === '2');
  $('#ktSave').onclick = e => { e.stopPropagation(); const k = $('#ktKinds'); k.hidden = !k.hidden; $('#ktSave').setAttribute('aria-expanded', String(!k.hidden)); }; document.addEventListener('click', shut); $('#ktRead').addEventListener('keydown', e => { if (e.key === 'Escape') shut(); });
  document.querySelectorAll('#ktKinds [data-k]').forEach(b => { b.onclick = () => b.dataset.k === 'share' ? shareLines() : b.dataset.k === 'copy' ? copyAll() : out(b.dataset.k); });
  $('#ktTitle').onchange = async e => { B.title = e.target.value.trim().slice(0, 120) || B.title; e.target.value = B.title; await saveBook(B); }; $('#ktTitle').onkeydown = e => { if (e.key === 'Enter') e.target.blur(); };
  $('#ktRelang').onchange = async e => { const l = e.target.value; if (!await ask(T.rr, say('rrp', { l: T.lang[l] }), T.rrb)) { e.target.value = B.lang; return; } await keep(); halt(); const b = B; b.lang = l; for (let n = 0; n < b.state.length; n++) if (b.state[n] === 1) { const p = await get('pages', key(b.id, n)); if (p && !p.edited) { p.lines = null; await put('pages', p, key(b.id, n)); b.state[n] = 0; } } await saveBook(b); strip(); if (P) await turn(P.n); if (pending(b)) work(b); };
  addEventListener('pagehide', keep); document.addEventListener('visibilitychange', () => { if (document.hidden) keep(); });
  addEventListener('beforeunload', e => { if (job && !job.end) e.preventDefault(); });
  window.KTX = { flow, fold, light, straighten, linesOf, state: () => ({ B, job, crew: CREW }) };
  document.body.append(...TOP); choose(); shelf();
})();
