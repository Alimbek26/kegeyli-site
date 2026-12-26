// Students, test results, graduates, admissions abroad and homepage figures of the website (siteresults.html, sql/213): administrators change them here,
// the website build (_src/resultlive.py) shows them. The page reads no table: everything goes through wr_desk('get' | 'doc' | 'save' | 'show' | 'drop' | 'version' | 'pupil').
// Labels siteresults-i18n.js (srs_) and siteinfo-i18n.js (sif_); styles siteresults.css (srs-) on top of sitenews.css (snw-) and siteinfo.css (sif-); lists to choose from result-lists.js (RLS).
// Other files of the page, loaded before this one: siteresults-xls.js (RXL: reading an Excel file, no page), siteresults-tests.js (RTS), siteresults-grads.js (RGR), siteresults-more.js (RMO: abroad, figures).
// Addresses: #pupils | #tests, #t-2026-1-5 | #grads, #g-2026 | #abroad | #figs.
// "Is it online": the build writes portal/data/site-results.json with n = the number of the last change it used; the page compares it with the history.
const $ = (id) => document.getElementById(id);
const SITE_URL = 'https://kegeyliqm.uz/', LG = ['kaa', 'en', 'uz', 'ru'], TABS = ['pupils', 'tests', 'grads', 'abroad', 'figs'];
let ME = null, S = { docs: {}, log: [], pupils: [], grads: [], people: [] }, D = {}, FULL = {}, TAB = 'pupils', DOC = '', ONLINE = null, WEB = {}, PUSH = {}, BUSY = false, HERE = '';

const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const tf = (k, v) => fill(t(k), v), ic = (n, s = 17) => icon(n, s), copy = (x) => JSON.parse(JSON.stringify(x)), LI = () => Math.max(LG.indexOf(LANG), 0);
const btn = (id, label, cls = '', i = '') => `<button type="button" class="btn ${cls}" id="${id}">${i ? ic(i) : ''}<span>${esc(t(label))}</span></button>`;
// the same thing written in another order of keys is the same thing (the database orders the keys its own way)
const canon = (x) => Array.isArray(x) ? '[' + x.map(canon).join() + ']' : x && typeof x === 'object' ? '{' + Object.keys(x).filter(k => x[k] != null).sort().map(k => JSON.stringify(k) + ':' + canon(x[k])).join() + '}' : JSON.stringify(x ?? null);
const same = (a, b) => canon(a) === canon(b);
const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Tashkent' }).format(new Date());
const isDay = (s) => /^20\d\d-\d\d-\d\d$/.test(s || '');
const oops = (e) => e?.wr ? t(TR['srs_x_' + e.wr] ? 'srs_x_' + e.wr : TR['sif_x_' + e.wr] ? 'sif_x_' + e.wr : 'something_wrong')
  : /PGRST202|find the function/.test((e?.code || '') + (e?.message || '')) ? t('srs_x_setup') : niceError(e);
const four = (v) => v?.[LI()] || v?.[0] || '';                    // a text in 4 languages, in the language of the page
const RN = ['', 'I', 'II', 'III', 'IV'], byClass = (a, b) => parseInt(a) - parseInt(b) || (a < b ? -1 : a > b ? 1 : 0);
const pct = (n) => (LANG === 'en' ? String(n) : String(n).replace('.', ',')) + '%';

async function desk(action, req) {
  const { data, error } = await sb.rpc('wr_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { wr: data.error });
  if (action !== 'version' && action !== 'doc') S = data;
  return data;
}

/* ---------- start and addresses ---------- */
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (ME.profile.role !== 'admin' || !requireFeature('siteresults')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('srs_title', ME.profile);
  addEventListener('hashchange', () => { if (location.hash !== HERE) { route(); draw(); scrollTo(0, 0); } });
  addEventListener('beforeunload', (e) => { if (Object.keys(D).some(dirty)) { e.preventDefault(); e.returnValue = ''; } });
  fetch('/bd-students.json').then(r => r.ok ? r.json() : {}).then(x => { WEB = x; if (TAB === 'pupils' && S.docs.figs) draw(); }).catch(() => {});   // photos and addresses of today's website
  load();
})();
async function load() {
  try { await desk('get'); } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState(e.wr === 'rights' ? 'lock' : 'alert', oops(e))}${e.wr === 'rights' ? '' : `<p class="snw-c">${btn('again', 'sif_again', 'ghost')}</p>`}</div>`;
    if ($('again')) $('again').onclick = load; return;
  }
  Object.keys(S.docs).forEach(fresh); route(); draw(); look();
}
const isTest = (k) => k.startsWith('t-'), isYear = (k) => k.startsWith('g-');
const orig = (k) => isTest(k) ? FULL[k]?.data : S.docs[k]?.data;    // a test is read when it is opened
const fresh = (k) => { const x = orig(k); if (x) D[k] = copy(x); else delete D[k]; };
function route() {
  const h = location.hash.slice(1); HERE = location.hash; DOC = '';
  if (isTest(h)) { TAB = 'tests'; if (S.docs[h]) DOC = h; } else if (isYear(h)) { TAB = 'grads'; if (D[h]) DOC = h; } else TAB = TABS.includes(h) ? h : 'pupils';
  if (TAB === 'abroad' || TAB === 'figs') DOC = TAB;
  if (TAB === 'grads' && !DOC) DOC = Object.keys(D).filter(isYear).sort().at(-1) || '';
}
function go(h) { HERE = '#' + h; history.pushState(null, '', HERE); route(); draw(); scrollTo(0, 0); }

/* ---------- what is different from the saved version: [what, before, now] ---------- */
const dirty = (k) => !!D[k] && !same(D[k], orig(k));
function changes(k) {
  if (!dirty(k)) return [];
  const a = orig(k), b = D[k];
  if (isTest(k)) return RTS.diff(a, b); if (isYear(k)) return RGR.diff(a, b, k); if (k === 'abroad') return RMO.diffAbroad(a, b); if (k === 'figs') return RMO.diffFigs(a, b);
  return [[t('srs_insts'), '', '']];
}

/* ---------- the page ---------- */
function draw() {
  const k = DOC, page = { pupils: 'classes/', tests: 'results/', grads: 'alumni/', abroad: 'achievements/offers/', figs: '' }[TAB];
  document.body.classList.toggle('snw-open', !!k);
  $('view').innerHTML = `<header class="snw-top"><div><h1>${esc(t('srs_title'))}</h1><p>${esc(t('srs_sub'))}</p></div></header>
    <div class="snw-bar"><div class="snw-tabs" role="tablist">${TABS.map(s => `<button type="button" role="tab" aria-selected="${s === TAB}" data-tab="${s}">${esc(t('srs_t_' + s))}<i class="sif-dot" hidden></i></button>`).join('')}</div>
      <a class="snw-out" href="${SITE_URL}${page}" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('sif_page'))}</a></div>
    <div id="body"></div>
    ${k ? `<footer class="snw-foot"><div><span class="sif-n" id="nCh"></span>${btn('bUndo', 'sif_undo', 'ghost')}${btn('bSave', 'sif_save', '', 'check')}</div></footer>` : ''}`;
  $('view').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => { go(b.dataset.tab); $('view').querySelector(`[data-tab=${TAB}]`).focus(); }; });
  const bar = $('view').querySelector('.snw-tabs'), on = bar.querySelector('[aria-selected=true]'); bar.scrollLeft = on.offsetLeft + on.offsetWidth / 2 - bar.clientWidth / 2;   // phone: the open tab is in sight
  if (k) { $('bUndo').onclick = undoAll; $('bSave').onclick = () => save(k); }
  ({ pupils: drawPupils, tests: RTS.draw, grads: RGR.draw, abroad: RMO.abroad, figs: RMO.figs })[TAB]($('body'));
  state(); touched();
}
function undoAll() { const k = DOC; fresh(k); if (!D[k]) return go(TAB); draw(); }
const tabOf = (k) => isTest(k) ? 'tests' : isYear(k) || k === 'insts' ? 'grads' : k;
function touched() {
  TABS.forEach(s => { const x = $('view').querySelector(`[data-tab=${s}] .sif-dot`); if (x) x.hidden = !Object.keys(D).some(k => tabOf(k) === s && dirty(k)); });
  if (!DOC || !$('nCh')) return;
  const n = changes(DOC).length; $('nCh').textContent = n ? tf('sif_n', { n }) : t('sif_same'); $('nCh').classList.toggle('on', !!n);
  $('bSave').disabled = !n || BUSY; $('bUndo').hidden = !n; $('bSave').querySelector('span').textContent = t(isLive(DOC) ? 'sif_save' : 'srs_keep');
}
const isLive = (k) => !!S.docs[k]?.live;

/* ---------- is it online ---------- */
async function look() {
  try { const r = await fetch('/portal/data/site-results.json?t=' + Date.now(), { cache: 'no-store' }); ONLINE = r.ok ? await r.json() : null; } catch { ONLINE = null; }
  state(); if (TAB === 'figs' && ONLINE?.auto) RMO.numbers();
}
const lastOf = (k) => Math.max(0, ...S.log.filter(x => x.doc === k || isYear(k) && x.doc === 'insts').map(x => x.id));
const isOn = (k) => (ONLINE?.n || 0) >= (k === 'pupils' ? S.n : lastOf(k));
function state() {
  if (!$('state')) return;
  const d = DOC || 'pupils', x = S.docs[d], off = x && !x.live || DOC && !x, on = !off && isOn(d), p = PUSH[d], k = off ? 'two' : on ? 'on' : p === 'go' ? 'going' : p === 'night' ? 'night' : ONLINE ? 'old' : '';
  $('state').innerHTML = `${k ? `<span class="sif-st sif-st-${k}">${ic(on ? 'check' : off ? 'lock' : k === 'going' ? 'globe' : 'clock', 16)} ${esc(off ? t('srs_off') : t('sif_' + k))}</span>${k === 'old' ? `<button type="button" class="snw-ln" id="bPush">${esc(t('sif_send'))}</button>` : ''}` : ''}
    ${x ? `<span class="sif-by">${esc(x.by ? tf('sif_last', { d: fmtDateTime(x.at), x: x.by }) : t('sif_first'))}</span><button type="button" class="snw-ln" id="bHist">${esc(t('sif_hist'))}</button>` : ''}`;
  if ($('bHist')) $('bHist').onclick = () => histDlg(d); if ($('bPush')) $('bPush').onclick = async (e) => { e.target.disabled = true; await push(d); };
}
let WT = null;
async function push(k) { const ok = await buildSite(); PUSH[k] = ok ? 'go' : 'night'; state(); if (ok) watch(0); return ok; }
// looks every 30 seconds, for 12 minutes at most
function watch(n) {
  clearTimeout(WT); const wait = () => Object.keys(PUSH).filter(k => PUSH[k] === 'go' && !isOn(k));
  if (n > 24) { wait().forEach(k => { delete PUSH[k]; }); return state(); }
  WT = setTimeout(async () => { const was = wait(); await look(); if (was.length && was.every(isOn)) { was.forEach(k => { delete PUSH[k]; }); return toast(t('srs_online')); } if (was.length) watch(n + 1); }, 30000);
}
// starts the website build; false = could not (no key yet, no network): the nightly build does it
async function buildSite() {
  try {
    const { data: { session } } = await sb.auth.getSession();
    const r = await fetch(SUPABASE_URL + '/functions/v1/storage-monitor', { method: 'POST', headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'build_site' }) });
    return r.ok && (await r.json()).ok === true;
  } catch { return false; }
}

/* ---------- save ---------- */
const diffHtml = (c) => `<dl class="sif-diff">${c.slice(0, 40).map(([a, b, n]) => `<div><dt>${esc(a)}</dt><dd>${b ? `<del><span class="sif-vh">${esc(t('sif_c_was'))}: </span>${esc(b)}</del>` : ''}<ins><span class="sif-vh">${esc(t('sif_c_now'))}: </span>${esc(n || t(b ? 'srs_gone' : 'srs_changed'))}</ins></dd></div>`).join('')}</dl>${c.length > 40 ? `<p class="snw-hint">${esc(tf('srs_more', { n: c.length - 40 }))}</p>` : ''}`;
async function save(k, live) {
  const c = changes(k), pub = live && !isLive(k); if (!c.length && !pub || BUSY) return;
  const bad = isYear(k) ? RGR.bad(D[k]) : k === 'abroad' || k === 'figs' ? RMO.bad(k) : '';
  if (bad) return toast(bad, 'err');
  const on = live ?? isLive(k);
  if (await sheet(`<h2>${esc(t(pub ? 'srs_pub_h' : 'sif_c_h'))}</h2>${pub ? `<p>${esc(t(isYear(k) ? 'srs_pub_g' : 'srs_pub_t'))}</p>` : ''}${c.length ? diffHtml(c) : ''}`, t(pub ? 'srs_pub' : on ? 'sif_save' : 'srs_keep'))) await saveDoc(k, live);
}
async function saveDoc(k, live, data) {
  BUSY = true; if ($('bSave')) touched();
  try {
    await desk('save', { doc: k, rev: S.docs[k]?.rev || 0, data: data || D[k], ...(live == null ? {} : { live }) });
    BUSY = false; if (isTest(k)) await openTest(k); fresh(k); draw();
    if (k !== 'insts' && !isLive(k)) toast(t('srs_kept')); else toast(t((await push(k === 'insts' ? DOC : k)) ? 'sif_ok_5' : 'sif_ok_n'));
    return true;
  } catch (e) { console.warn(e); BUSY = false; if ($('bSave')) touched(); toast(oops(e), 'err'); return false; }
}
async function openTest(k) { const x = await desk('doc', { doc: k }); FULL[k] = { data: x.data, rev: x.rev }; }
// a test or a class: on the website or only in the portal
async function setLive(k, on) {
  if (dirty(k)) return save(k, on);
  if (!await sheet(`<h2>${esc(t(on ? 'srs_pub_h' : 'srs_hide_h'))}</h2><p>${esc(t(on ? (isYear(k) ? 'srs_pub_g' : 'srs_pub_t') : 'srs_hide_p'))}</p>`, t(on ? 'srs_pub' : 'srs_hide'))) return;
  try { await desk('show', { doc: k, rev: S.docs[k].rev, live: on }); draw(); toast(t((await push(k)) ? 'sif_ok_5' : 'sif_ok_n')); } catch (e) { toast(oops(e), 'err'); }
}
async function dropDoc(k) {
  if (!await sheet(`<h2>${esc(t(isYear(k) ? 'srs_drop_g' : 'srs_drop_t'))}</h2><p>${esc(t('srs_drop_p'))}</p>`, t('srs_drop'), { red: true })) return;
  if (S.docs[k]) try { await desk('drop', { doc: k, rev: S.docs[k].rev }); } catch (e) { return toast(oops(e), 'err'); }
  delete D[k]; delete FULL[k]; go(tabOf(k)); toast(t('srs_dropped'));
}

/* ---------- windows ---------- */
function sheet(html, ok, o = {}) {
  return new Promise((res) => {
    const g = document.createElement('dialog'); g.className = 'snw-dlg sif-dlg ' + (o.cls || ''); let v = false;
    g.innerHTML = `<form novalidate>${html}<div class="snw-end">${o.left || ''}<button type="button" class="btn ghost" data-x>${esc(ok ? t('cancel') : t('sif_close_b'))}</button>${ok ? `<button type="submit" class="btn${o.red ? ' srs-red' : ''}">${esc(ok)}</button>` : ''}</div></form>`;
    document.body.appendChild(g); g.showModal(); g.addEventListener('close', () => { g.remove(); res(v); });
    g.querySelector('[data-x]').onclick = () => g.close();
    g.done = (x) => { v = x; g.close(); };
    g.querySelector('form').onsubmit = (e) => { e.preventDefault(); const x = o.read ? o.read(g) : true; if (x) g.done(x); };
    o.ready?.(g);
  });
}
function histDlg(k) {
  const l = S.log.filter(x => x.doc === k);
  sheet(`<h2>${esc(t('sif_hist'))}</h2><p class="snw-hint">${esc(t('sif_hist_h'))}</p><ol class="snw-hist">${l.map((x, i) => `<li><span><b>${esc(x.by || t('sif_hist_0'))}</b><small>${esc(fmtDateTime(x.at))}</small></span>${i ? `<button type="button" class="btn ghost sm" data-h="${x.id}">${esc(t('sif_hist_use'))}</button>` : `<em class="sif-cur">${esc(t('sif_hist_now'))}</em>`}</li>`).join('')}</ol>`, '', { ready: (g) => {
    g.querySelectorAll('[data-h]').forEach(b => { b.onclick = async () => { b.disabled = true; try { D[k] = (await desk('version', { id: +b.dataset.h })).data; g.close(); draw(); toast(t('sif_hist_ok')); } catch (e) { b.disabled = false; toast(oops(e), 'err'); } }; });
  } });
}
// four fields, one for each language; read back with fours(g, name)
const fourHtml = (name, v, max, long) => `<div class="srs-four">${LG.map((l, i) => `<label>${esc(t('sif_' + l))}${i ? '' : ' *'}<${long ? 'textarea rows="3"' : 'input'} name="${name}.${i}" lang="${l}" maxlength="${max}"${long ? `>${esc(v?.[i] || '')}</textarea>` : ` value="${esc(v?.[i] || '')}">`}</label>`).join('')}</div>`;
const fours = (g, name) => { const a = [0, 1, 2, 3].map(i => g.querySelector(`[name="${name}.${i}"]`).value.trim()); return a.some(Boolean) ? a : null; };
const wrong = (g, name, key) => { const x = g.querySelector(`[name="${name}"]`); x.setAttribute('aria-invalid', 'true'); x.closest('details')?.setAttribute('open', ''); x.focus(); x.oninput = x.onchange = () => x.removeAttribute('aria-invalid'); toast(t(key), 'err'); return false; };
const opts = (list, on) => list.map(([v, n]) => `<option value="${esc(v)}"${v === (on || '') ? ' selected' : ''}>${esc(n)}</option>`).join('');

/* ---------- photos ---------- */
const src = (p) => !p ? '' : p.startsWith('https://') ? p : '/' + p;
const face = (name, p, big) => `<span class="srs-f${big ? ' big' : ''}"><b>${esc(name.split(' ').slice(0, 2).map(w => w[0] || '').join('') || '?')}</b>${p ? `<img src="${esc(src(p))}" alt="" loading="lazy" data-f>` : ''}</span>`;
document.addEventListener('error', (e) => { if (e.target.matches?.('img[data-f]')) e.target.remove(); }, true);
function pick() { return new Promise((res) => { const f = document.createElement('input'); f.type = 'file'; f.accept = 'image/*'; f.hidden = true; document.body.appendChild(f); f.onchange = () => { res(f.files[0]); f.remove(); }; f.oncancel = () => { res(null); f.remove(); }; f.click(); }); }
const put = (cv, name) => new Promise((ok, no) => cv.toBlob(b => (b ? ok(b) : no(new Error('image'))), 'image/jpeg', .88)).then(b => r2Upload(new File([b], name, { type: 'image/jpeg' }), { visibility: 'public', purpose: 'site', name })).then(r => r.public_url);
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
// a photo of a class: made smaller, nothing cut off
async function groupPhoto(on) {
  const f = await pick(); if (!f) return null; let b; try { b = await createImageBitmap(f, { imageOrientation: 'from-image' }); } catch { toast(t('sst_ph_bad'), 'err'); return null; }
  const k = Math.min(1, 1600 / Math.max(b.width, b.height)), c = canvas(Math.round(b.width * k), Math.round(b.height * k)); c.getContext('2d').drawImage(b, 0, 0, c.width, c.height);
  on?.(); try { return await put(c, 'class.jpg'); } catch (e) { toast(niceError(e), 'err'); return null; }
}
// a photo of a person: kinds = 'p' (3:4) and 's' (square), cut out by hand; gives {p, s} or null. on(true) while it is being sent
async function portrait(kinds, on) {
  const f = await pick(); if (!f) return null; let bmp; try { bmp = await createImageBitmap(f, { imageOrientation: 'from-image' }); } catch { toast(t('sst_ph_bad'), 'err'); return null; }
  const W = bmp.width, H = bmp.height, big = Math.min(W, H * .75), C = { p: { r: 4 / 3, max: big, w: big, x: W / 2, y: big * 2 / 3 }, s: { r: 1, max: Math.min(W, H), w: Math.min(big * .78, H), x: W / 2, y: big * .56 } };
  const keep = (c) => { c.w = Math.min(c.w, c.max); const h = c.w * c.r; c.x = Math.min(Math.max(c.x, c.w / 2), W - c.w / 2); c.y = Math.min(Math.max(c.y, h / 2), H - h / 2); };
  const paint = (cv, c) => { keep(c); const g = cv.getContext('2d'), h = c.w * c.r; g.fillStyle = '#fff'; g.fillRect(0, 0, cv.width, cv.height); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, c.x - c.w / 2, c.y - h / 2, c.w, h, 0, 0, cv.width, cv.height); };
  const yes = await sheet(`<h2>${esc(t('sst_cr_h'))}</h2><p class="snw-hint">${esc(t('sst_cr_p'))}</p><div class="srs-crop n${kinds.length}">${kinds.map(k => `<figure><figcaption>${esc(t(k === 'p' ? 'sst_cr_big' : 'sst_cr_face'))}</figcaption><canvas id="cv_${k}" width="480" height="${k === 'p' ? 640 : 480}" tabindex="0"></canvas><label>${ic('image', 15)}<input type="range" id="rg_${k}" min="0" max="100" value="${Math.round((1 - (C[k].w / C[k].max - .2) / .8) * 100)}" aria-label="${esc(t('sst_cr_size'))}">${ic('image', 23)}</label></figure>`).join('')}</div><p class="sif-paper" id="crS" hidden>${ic('alert', 18)}<span>${esc(t('sst_cr_small'))}</span></p>`, t('sst_cr_ok'), { cls: 'srs-mid', ready: () => {
    for (const k of kinds) {
      const c = C[k], cv = $('cv_' + k), show = () => { paint(cv, c); $('crS').hidden = C[kinds[0]].w >= 420; }; let from = null;
      cv.onpointerdown = (ev) => { cv.setPointerCapture(ev.pointerId); from = [ev.clientX, ev.clientY, c.x, c.y]; };
      cv.onpointermove = (ev) => { if (!from) return; const z = c.w / cv.clientWidth; c.x = from[2] - (ev.clientX - from[0]) * z; c.y = from[3] - (ev.clientY - from[1]) * z; show(); };
      cv.onpointerup = cv.onpointercancel = () => { from = null; };
      cv.onkeydown = (ev) => { const m = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.key]; if (m) { ev.preventDefault(); c.x -= m[0] * c.w * .03; c.y -= m[1] * c.w * .03; show(); } };
      $('rg_' + k).oninput = (ev) => { c.w = c.max * (.2 + .8 * (1 - ev.target.value / 100)); show(); }; show();
    }
  } });
  if (!yes) { bmp.close?.(); return null; }
  on?.(true);
  try { const o = {}; await Promise.all(kinds.map(async k => { const cv = canvas(k === 'p' ? 960 : 480, k === 'p' ? 1280 : 480); paint(cv, C[k]); o[k] = await put(cv, k === 'p' ? 'portrait.jpg' : 'face.jpg'); })); return o; } catch (e) { toast(niceError(e), 'err'); return null; } finally { on?.(false); bmp.close?.(); }
}

/* ---------- students: the list comes from the Students page by itself; here only the photo and "not on the website" ---------- */
let PF = { q: '', c: '', h: false };
const norm = (s) => RXL.key(s);
const webOf = (p) => WEB[p.c + '|' + p.n] || [];
function drawPupils(box) {
  const cls = [...new Set(S.pupils.map(p => p.c))].sort(byClass), hid = S.pupils.filter(p => p.hidden).length, all = S.pupils.length;
  box.innerHTML = `<div class="sif-state" id="state" role="status"></div>
    <section class="srs-lead"><p>${ic('users', 22)}<span><b>${esc(tf('srs_p_auto', { n: all, k: cls.length }))}</b> ${esc(t('srs_p_auto_p'))}</span></p><a class="btn ghost" href="students.html">${esc(t('srs_p_open'))}</a></section>
    <div class="snw-tools"><input type="search" id="pQ" value="${esc(PF.q)}" placeholder="${esc(t('srs_find'))}" aria-label="${esc(t('srs_find'))}">${hid ? `<button type="button" class="chip" id="pH" aria-pressed="${PF.h}">${ic('lock', 15)} ${esc(tf('srs_p_hid', { n: hid }))}</button>` : ''}</div>
    <div class="srs-chips">${[['', t('srs_all')], ...cls.map(c => [c, c])].map(([v, n]) => `<button type="button" class="chip" data-c="${v}" aria-pressed="${PF.c === v}">${esc(n)}</button>`).join('')}</div>
    <div id="pL"></div>`;
  $('pQ').oninput = (e) => { PF.q = e.target.value; list(); };
  if ($('pH')) $('pH').onclick = () => { PF.h = !PF.h; drawPupils(box); state(); };
  box.querySelectorAll('[data-c]').forEach(b => { b.onclick = () => { PF.c = b.dataset.c; const x = box.querySelector('.srs-chips').scrollLeft; drawPupils(box); state(); box.querySelector('.srs-chips').scrollLeft = x; }; });
  const list = () => {
    const q = norm(PF.q), l = S.pupils.filter(p => (!PF.c || p.c === PF.c || q) && (!PF.h || p.hidden) && (!q || norm(p.n).includes(q)));
    const by = cls.map(c => [c, l.filter(p => p.c === c)]).filter(x => x[1].length), short = !PF.c && !q && !PF.h;
    $('pL').innerHTML = !l.length ? `<div class="card">${emptyState('search', t('srs_none'))}</div>` : by.map(([c, x]) => `<section class="srs-cls"><h2>${esc(c)} <small>${esc(tf('srs_n_pup', { n: x.length }))}</small>${short ? `<button type="button" class="snw-ln" data-o="${c}">${esc(t('srs_show'))}</button>` : ''}</h2>${short ? `<div class="srs-mini" aria-hidden="true">${x.slice(0, 12).map(p => face(p.n, p.photo?.s || webOf(p)[1])).join('')}${x.length > 12 ? `<i>+${x.length - 12}</i>` : ''}</div>`
      : `<div class="srs-grid">${x.map(p => `<button type="button" class="srs-card${p.hidden ? ' off' : ''}" data-p="${p.id}">${face(p.n, p.photo?.s || webOf(p)[1])}<span><b>${esc(p.n)}</b>${p.hidden ? `<em class="h">${ic('lock', 13)} ${esc(t('srs_p_off'))}</em>` : p.photo ? `<em>${ic('camera', 13)} ${esc(t('srs_p_own'))}</em>` : ''}</span></button>`).join('')}</div>`}</section>`).join('');
    $('pL').querySelectorAll('[data-p]').forEach(b => { b.onclick = () => pupil(S.pupils.find(p => p.id === b.dataset.p)); });
    $('pL').querySelectorAll('[data-o]').forEach(b => { b.onclick = () => { PF.c = b.dataset.o; drawPupils(box); state(); scrollTo(0, 0); }; });
  };
  list();
}
async function pupil(p) {
  const w = webOf(p); let photo = p.photo;
  const x = await sheet(`<div class="srs-one"><div class="srs-ph" id="ph"></div><div><h2>${esc(p.n)}</h2><p class="snw-hint">${esc(p.c)}${p.a && p.a !== p.n ? ' · ' + esc(tf('srs_p_addr', { x: p.a })) : ''}</p>
      <label class="snw-sw"><input type="checkbox" name="hide"${p.hidden ? ' checked' : ''}><span><b>${esc(t('srs_p_hide'))}</b><small>${esc(t('srs_p_hide_p'))}</small></span></label>
      <p class="srs-links">${w[0] && !p.hidden ? `<a href="${SITE_URL}${w[0]}" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('srs_p_web'))}</a>` : ''}<a href="student.html?id=${p.id}">${ic('edit', 16)} ${esc(t('srs_p_name'))}</a></p></div></div>`, t('sif_save'), { cls: 'srs-mid', ready: (g) => {
    const ph = (up) => {
      $('ph').innerHTML = `${face(p.n, photo?.p || (p.photo ? '' : w[1]), true)}${up ? `<p class="snw-up">${esc(t('sst_ph_up'))}</p>` : `<button type="button" class="btn ghost sm" id="phN">${ic('camera', 16)}<span>${esc(t(photo || w[1] ? 'sst_ph_new' : 'sst_ph_add'))}</span></button>${photo ? `<button type="button" class="snw-ln" id="phX">${esc(t('srs_ph_back'))}</button>` : ''}`}`;
      g.querySelector('[type=submit]').disabled = !!up;
      if ($('phN')) $('phN').onclick = async () => { const o = await portrait(['p', 's'], ph); if (o) photo = o; if ($('ph')) ph(); }; if ($('phX')) $('phX').onclick = () => { photo = null; ph(); };
    }; ph();
  }, read: (g) => ({ hidden: g.querySelector('[name=hide]').checked }) });
  if (!x || same(photo || null, p.photo || null) && x.hidden === p.hidden) return;
  try { await desk('pupil', { id: p.id, photo: photo || null, hidden: x.hidden }); const y = scrollY; draw(); scrollTo(0, y); toast(t((await push('pupils')) ? 'sif_ok_5' : 'sif_ok_n')); } catch (e) { toast(oops(e), 'err'); }
}
