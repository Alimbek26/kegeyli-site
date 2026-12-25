// Phone journal (ejournal.html). Teachers sign in with their PIIMA account and write grades / absences.
// Stands apart from the portal login on purpose (no Supabase here). Talks only to the school's journal server
// (private repo piima-jurnal-bot, jurnal_api.py on the Oracle server), which talks to PIIMA as the signed-in teacher.
// The server decides what may be written; this page only hides what is closed. ?demo=1 = invented class, no server.
(() => {
'use strict';
const API = 'https://jurnal.kegeyliqm.uz';
const DEMO = !!window.EJ_FORCE_DEMO || new URLSearchParams(location.search).has('demo');
const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} }
};
const I = {
  back: '<path d="m15 5-7 7 7 7"/>', out: '<path d="M14 4h5v16h-5M10 8l-4 4 4 4M6 12h9"/>', reload: '<path d="M20 11a8 8 0 1 0-2.3 6.3M20 5v6h-6"/>',
  lock: '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>', del: '<path d="M9 5h11v14H9l-6-7zM12 9l5 6M17 9l-5 6"/>', go: '<path d="m9 5 7 7-7 7"/>', pen: '<path d="M4 20h4L19 9l-4-4L4 16zM13 7l4 4"/>'
};
const ico = (n, s = 22) => `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[n]}</svg>`;
const MON = { kaa: 'yan fev mar apr may iyn iyl avg sen okt noy dek', en: 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec', uz: 'yan fev mar apr may iyn iyl avg sen okt noy dek', ru: 'янв фев мар апр мая июн июл авг сен окт ноя дек' }[LANG].split(' ');
const WD = { kaa: 'Ek Dú Si Sá Pi Ju Sh', en: 'Sun Mon Tue Wed Thu Fri Sat', uz: 'Ya Du Se Ch Pa Ju Sh', ru: 'Вс Пн Вт Ср Чт Пт Сб' }[LANG].split(' ');
const dOf = (d) => new Date(d + 'T00:00:00');
const nice = (s) => String(s || '').toLocaleLowerCase('uz').replace(/(^|[\s-])(\p{L})/gu, (m, a, b) => a + b.toLocaleUpperCase('uz'));

let DIAG = '';   // short code from the server when no journal was found (for support)
let SID = store.get('ej-sid'), NAME = store.get('ej-name') || '', LIST = null;
let J = null, TERM = 0, LES = null, TAB = 'mark', CUR = null, DRAFT = {}, BUSY = false, NOW = null, FIN = null, SEQ = 0;

/* ---------- server ---------- */
// The journal server did not answer: if this website still answers, the internet is fine and the server is off
// (paused by the bot owner, or restarting) — say so instead of "check your internet".
async function siteUp() {
  const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 6000);
  try { const r = await fetch(location.pathname + '?up=' + Date.now(), { method: 'HEAD', cache: 'no-store', signal: ctl.signal }); return r.ok; }
  catch { return false; } finally { clearTimeout(tm); }
}
async function api(path, body) {
  if (DEMO) return window.EJ_DEMO(path, body || {});
  let r;
  const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 120000);
  try {
    r = await fetch(API + path, { method: 'POST', cache: 'no-store', signal: ctl.signal, body: JSON.stringify(body || {}),
      headers: { 'Content-Type': 'application/json', ...(SID ? { Authorization: 'Bearer ' + SID } : {}) } });
  } catch {
    if (['/save', '/lesson', '/edit'].includes(path)) throw { code: 'unsure' };
    throw { code: (await siteUp()) ? 'paused' : 'net' };
  }
  finally { clearTimeout(tm); }
  if ([502, 503, 504].includes(r.status)) throw { code: 'paused' };   // server switched off (bot owner: /tjurnal off)
  const d = await r.json().catch(() => ({ err: 'other' }));
  if (!r.ok) throw { code: d.err || 'other' };
  return d;
}
const errText = (e) => { const k = 'ej_e_' + (e && e.code); return t(TR[k] ? k : 'ej_e_other'); };
let toastT;
function toast(msg, bad) {
  const el = $('toast'); el.textContent = msg; el.className = 'ej-toast on' + (bad ? ' bad' : '');
  clearTimeout(toastT); toastT = setTimeout(() => { el.className = 'ej-toast'; }, bad ? 7000 : 2600);
}
function fail(e, retry) {
  if (e && e.code === 'session') { SID = null; store.set('ej-sid', null); return viewLogin(errText(e)); }
  if (!(e && e.code)) console.error(e);
  $('view').innerHTML = `<div class="ej-empty"><p>${esc(errText(e))}</p><button class="btn" id="retry">${esc(t('ej_retry'))}</button></div>`;
  $('retry').onclick = retry;
}
const skel = () => { $('view').innerHTML = '<div class="ej-sk"></div>'.repeat(6); $('dock').innerHTML = ''; };

/* ---------- drafts: kept on the phone until saved (pupil numbers and grades only, no names) ---------- */
const dKey = (l) => `ej-d-${J.journal.id}-${l.id}`;
function loadDraft() { DRAFT = {}; if (!LES) return; try { DRAFT = JSON.parse(store.get(dKey(LES)) || '{}') || {}; } catch {} if (!LES.open) DRAFT = {}; }
function keepDraft() { store.set(dKey(LES), Object.keys(DRAFT).length ? JSON.stringify(DRAFT) : null); }
const saved = (sid) => LES.marks[sid] || '';
const val = (sid) => DRAFT[sid] ? DRAFT[sid].v : saved(sid);
function put(sid, v) {
  const was = DRAFT[sid] ? DRAFT[sid].was : saved(sid);
  if (v === saved(sid)) delete DRAFT[sid]; else DRAFT[sid] = { v, was };
  keepDraft();
}

/* ---------- pieces ---------- */
function cls(v, max) {
  if (v === '') return ''; if (v === 'N') return 'nb'; if (v === 'S') return 'ex';
  const x = Number(v) * 10 / (max || 10); return x >= 8.5 ? 'g5' : x >= 7 ? 'g4' : x >= 5 ? 'g3' : 'g2';
}
const txt = (v) => v === 'N' ? t('ej_nb_s') : v === 'S' ? t('ej_ex_s') : v;
function top(title, sub, back) {
  $('top').innerHTML = `${back ? `<button class="ej-ib" id="bk" aria-label="${esc(t('ej_back'))}">${ico('back')}</button>` : '<img src="/logo-80.png" alt="" width="38" height="38">'}
    <div class="ej-tt"><b>${esc(title)}</b><small>${esc(sub)}</small></div>
    ${SID || DEMO ? `<button class="ej-ib" id="rl" aria-label="${esc(t('ej_reload'))}">${ico('reload', 20)}</button>` : ''}
    ${back || !SID ? '' : `<button class="ej-ib" id="ot" aria-label="${esc(t('ej_out'))}">${ico('out', 20)}</button>`}`;
  if (back) $('bk').onclick = back;
  if ($('rl')) $('rl').onclick = () => { if (!BUSY) (J ? openJournal(J.journal.id, true) : viewList(true)); };
  if ($('ot')) $('ot').onclick = async () => { try { await api('/logout'); } catch {} SID = null; LIST = null; store.set('ej-sid', null); store.set('ej-name', null); location.hash = ''; viewLogin(); };
}
const demoBar = () => DEMO ? `<p class="ej-demo">${esc(t('ej_demo'))}</p>` : '';
const langBar = () => `<div class="ej-lang">${Object.keys(LANG_SHORT).map(l => `<button type="button" data-l="${l}" lang="${l}" aria-pressed="${l === LANG}">${LANG_NAMES[l]}</button>`).join('')}</div>`;
document.addEventListener('click', (e) => {
  const l = e.target.closest('.ej-lang [data-l]')?.dataset.l;
  if (l && l !== LANG) { store.set('portal-lang', l); const u = new URL(location.href); u.searchParams.delete('lang'); if (u.href === location.href) location.reload(); else location.replace(u.href); }
});

/* ---------- installable app (ejournal.webmanifest, the portal's sw.js): one tap where the browser allows it, steps elsewhere ---------- */
const UA = navigator.userAgent || '', IOS = /iPad|iPhone|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
const inApp = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
const APP_ON = !window.EJ_FORCE_DEMO;   // not in the single-file demo
let ask = null;
const appCard = () => `<div id="app">${appHtml()}</div>`;
function appHtml() {
  if (!APP_ON || inApp() || store.get('ej-app') === 'on' || store.get('ej-app') === 'hide') return '';
  return `<div class="ej-app"><img src="app/ej-icon-192.png" width="48" height="48" alt=""><p><b>${esc(t('ej_app_t'))}</b><span>${esc(t('ej_app_p'))}</span></p><button type="button" class="btn" data-app="go">${esc(t('ej_app_go'))}</button><button type="button" class="ej-ib" data-app="hide" aria-label="${esc(t('ej_close'))}">${ico('x', 18)}</button></div>`;
}
const appDraw = () => { if ($('app')) $('app').innerHTML = appHtml(); };
function appSteps() {
  const dl = document.createElement('dialog'); dl.className = 'ej-dlg';
  dl.innerHTML = `<form method="dialog"><h2>${esc(t('ej_app_how'))}</h2><ol class="ej-steps">${(IOS ? ['ej_app_i1', 'ej_app_i2', 'ej_app_i3'] : ['ej_app_a1', 'ej_app_a2']).map(k => `<li>${esc(t(k))}</li>`).join('')}</ol><p class="ej-note">${esc(t(IOS ? 'ej_app_tgi' : 'ej_app_tga'))}</p><button class="btn ej-big">${esc(t('ej_close'))}</button></form>`;
  dl.onclose = () => dl.remove(); document.body.append(dl); dl.showModal();
}
if (APP_ON) {
  if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => { navigator.serviceWorker.register('sw.js', { scope: './' }).catch(() => {}); });
  addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); ask = e; if (store.get('ej-app') === 'on') store.set('ej-app', null); appDraw(); });
  addEventListener('appinstalled', () => { ask = null; store.set('ej-app', 'on'); appDraw(); toast(t('ej_app_done')); });
  document.addEventListener('click', async (e) => {
    const k = e.target.closest('[data-app]')?.dataset.app; if (!k) return;
    if (k === 'hide') { store.set('ej-app', 'hide'); return appDraw(); }
    if (!ask) return appSteps();
    const p = ask; ask = null; try { p.prompt(); const r = await p.userChoice; if (r && r.outcome === 'accepted') store.set('ej-app', 'on'); } catch {} appDraw();
  });
}

/* ---------- sign in ---------- */
function viewLogin(msg) {
  SEQ++; J = null; LES = null; $('dock').innerHTML = '';
  top(t('school'), t('ej_title'));
  $('view').innerHTML = `<form class="ej-login" id="lf">
    <h1>${esc(t('ej_login_t'))}</h1><p>${esc(t('ej_login_p'))}</p>
    <p class="ej-err" id="le" role="alert" ${msg ? '' : 'hidden'}>${esc(msg || '')}</p>
    <label>${esc(t('ej_user'))}<input id="lu" autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false" required></label>
    <label>${esc(t('password'))}<input id="lp" type="password" autocomplete="current-password" required></label>
    <button type="button" class="ej-show" id="ls" aria-pressed="false">${esc(t('show_password'))}</button>
    <button class="btn ej-big" id="lb">${esc(t('ej_enter'))}</button>
    <p class="ej-safe">${ico('lock', 18)}<span>${esc(t('ej_safe'))}</span></p></form>${appCard()}${langBar()}`;
  $('ls').onclick = () => { const on = $('lp').type === 'password'; $('lp').type = on ? 'text' : 'password'; $('ls').setAttribute('aria-pressed', on); };
  $('lf').onsubmit = async (ev) => {
    ev.preventDefault();
    const b = $('lb'); b.disabled = true; b.classList.add('wait'); $('le').hidden = true;
    try {
      const d = await api('/login', { username: $('lu').value.trim(), password: $('lp').value });
      SID = d.sid; NAME = d.name; LIST = null; store.set('ej-sid', SID); store.set('ej-name', NAME);
      route();
    } catch (e) {
      $('le').textContent = errText(e); $('le').hidden = false; b.disabled = false; b.classList.remove('wait');
    }
  };
}

/* ---------- my journals ---------- */
async function viewList(fresh) {
  J = null; LES = null; $('dock').innerHTML = '';
  top(nice(NAME) || t('ej_title'), t('ej_mine'));
  const seq = ++SEQ;
  if (!LIST || fresh) {
    skel();
    try { const d = await api('/journals', { fresh: !!fresh }); if (seq !== SEQ) return; LIST = d.journals; DIAG = d.diag || ''; NAME = d.name || NAME; top(nice(NAME), t('ej_mine')); }
    catch (e) { if (seq === SEQ) fail(e, () => viewList(true)); return; }
  }
  const by = new Map(); LIST.forEach(j => { if (!by.has(j.cls)) by.set(j.cls, []); by.get(j.cls).push(j); });
  $('view').innerHTML = demoBar() + appCard() + (LIST.length ? `<div class="ej-classes">${[...by].map(([c, js]) => `<section class="ej-class"><h2>${esc(c)}</h2><div>
    ${js.map(j => `<a href="#j-${j.id}"><span><b>${esc(j.subject)}</b>${j.group ? `<small>${esc(t('ej_group', { n: j.group }))}</small>` : ''}</span>${ico('go', 18)}</a>`).join('')}</div></section>`).join('')}</div>`
    : `<div class="ej-empty"><p>${esc(t('ej_none'))}</p>${DIAG ? `<small class="muted">kod: ${esc(DIAG)}</small>` : ''}</div>`) + langBar();
}

/* ---------- one journal ---------- */
async function openJournal(id, keep) {
  const seq = ++SEQ, old = keep && LES ? LES.id : null;
  FIN = null; if (!keep) { TAB = 'mark'; TERM = 0; NOW = null; PLAN = false; }
  const m = (LIST || []).find(x => x.id === id);
  J = J && J.journal.id === id ? J : null; CUR = null;
  top(m ? `${m.cls} · ${m.subject}` : t('ej_title'), '', () => { location.hash = ''; });
  skel();
  try { const d = await api('/journal', { id }); if (seq !== SEQ) return; setJournal(d, old); }
  catch (e) { if (seq === SEQ) fail(e, () => openJournal(id)); return; }
  loadNow(id);
}
// lessons that may be added, the calendar plan and the lesson types (comes a moment after the journal itself)
async function loadNow(id) {
  const seq = SEQ;
  try { const n = await api('/now', { id }); if (seq !== SEQ || !J || J.journal.id !== id) return; NOW = n; if (TAB === 'topics') paneTopics(); else if (!CUR) bars(); } catch {}
}
function setJournal(d, lid) {
  J = d;
  const past = d.lessons.filter(l => l.date <= d.today);
  if (!TERM) TERM = (past[past.length - 1] || d.lessons[0] || {}).term || 1;
  const inT = d.lessons.filter(l => l.term === TERM);
  LES = d.lessons.find(l => l.id === lid) || inT.filter(l => l.date <= d.today).pop() || inT[0] || null;
  loadDraft();
  draw();
}
const inTerm = () => J.lessons.filter(l => l.term === TERM);
function draw() {
  const j = J.journal, terms = [...new Set(J.lessons.map(l => l.term).filter(Boolean))].sort();
  top(`${j.cls} · ${j.subject}`, j.group ? t('ej_group', { n: j.group }) : nice(NAME), () => { location.hash = ''; });
  $('view').innerHTML = `${demoBar()}<div class="ej-bar"><div class="ej-tabs" role="tablist">${['mark', 'table', 'topics', 'final'].map(k => `<button role="tab" aria-selected="${TAB === k}" data-tab="${k}">${esc(t('ej_tab_' + k))}</button>`).join('')}</div></div>
    <select id="tm" aria-label="${esc(t('ej_term_l'))}">${terms.map(n => `<option value="${n}" ${n === TERM ? 'selected' : ''}>${esc(t('ej_term', { n }))}</option>`).join('')}</select>
    <div id="bars"></div>
    <div id="pane"></div>`;
  $('tm').onchange = () => { TERM = Number($('tm').value); CUR = null; setJournal(J); };
  $('view').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => { TAB = b.dataset.tab; CUR = null; draw(); }; });
  $('top').querySelector('.ej-tt').after($('tm')); bars();
  ({ mark: paneMark, table: paneTable, topics: paneTopics, final: paneFinal })[TAB]();
}
// above the pane: the lesson running now, and how many lessons still can be added
function bars() {
  const box = $('bars'); if (!box) return;
  const add = NOW ? NOW.add : [], run = add.filter(a => a.kind === 'now'), miss = add.filter(a => a.kind !== 'now' && a.open);
  box.innerHTML = run.map(a => `<button class="ej-add" data-add="${esc(a.key)}">${ico('plus')}<span><b>${esc(t('ej_add', { n: a.no }))}</b><small>${esc(t('ej_add_p', { a: a.start, b: a.end }))}</small></span></button>`).join('')
    + (miss.length && TAB === 'mark' ? `<button class="ej-missbar">${ico('plus', 18)}<span>${esc(t('ej_missing', { n: miss.length }))}</span>${ico('go', 18)}</button>` : '');
  box.querySelectorAll('[data-add]').forEach(b => { b.onclick = () => lessonSheet(NOW.add.find(a => a.key === b.dataset.add)); });
  const mb = box.querySelector('.ej-missbar'); if (mb) mb.onclick = () => { TAB = 'topics'; PLAN = false; if (!miss.some(a => a.term === TERM)) TERM = miss[0].term; CUR = null; draw(); };
}
function pick(id) { LES = J.lessons.find(l => l.id === id); CUR = null; loadDraft(); TAB = 'mark'; draw(); }

function paneMark() {
  const ls = inTerm();
  if (!LES) { $('pane').innerHTML = `<div class="ej-empty"><p>${esc(t('ej_no_lessons'))}</p></div>`; return dock(); }
  $('pane').innerHTML = `<div class="ej-days" id="days">${ls.map(l => { const d = dOf(l.date); return `<button data-l="${l.id}" class="${l.open ? '' : 'shut'}${['3', '4'].includes(l.code) ? ' big' : ''}" ${l.id === LES.id ? 'aria-current="true"' : ''}>
      <small>${WD[d.getDay()]}</small><b>${d.getDate()}</b><small>${MON[d.getMonth()]}</small></button>`; }).join('')}</div>
    <div class="ej-les"><p class="ej-ml">${[LES.date === J.today ? t('ej_today') : '', LES.no ? t('ej_lesson_no', { n: LES.no }) : '', LES.type, t('ej_max', { n: LES.max })].filter(Boolean).map(esc).join(' · ')}</p>
      <div class="ej-th"><h2>${esc(LES.topic || '—')}</h2>${LES.open ? `<button class="ej-ib" id="ed" aria-label="${esc(t('ej_edit'))}">${ico('pen', 20)}</button>` : ''}</div>${LES.hw ? `<p class="ej-hw">${esc(t('ej_hw'))}: ${esc(LES.hw)}</p>` : ''}
      ${LES.open ? '' : `<p class="ej-lock">${ico('lock', 18)}<span>${esc(t('ej_locked'))}</span></p>`}</div>
    <p class="ej-count" id="cnt"></p><ol class="ej-st" id="st"></ol>`;
  $('days').onclick = (e) => { const b = e.target.closest('[data-l]'); if (b && !BUSY) pick(Number(b.dataset.l)); };
  const on = $('days').querySelector('[aria-current]');
  if (on) $('days').scrollLeft = on.offsetLeft - ($('days').clientWidth - on.offsetWidth) / 2;
  $('st').onclick = (e) => { const b = e.target.closest('[data-s]'); if (b && LES.open && !BUSY) { CUR = Number(b.dataset.s); TYPED = null; rows(); dock(); reveal(); } };
  if ($('ed')) $('ed').onclick = () => lessonSheet(null, LES);
  rows(); dock();
}
function rows() {
  const ss = J.students;
  $('cnt').textContent = t('ej_graded', { a: ss.filter(s => val(s.id) !== '').length, b: ss.length });
  $('st').innerHTML = ss.map((s, i) => { const v = val(s.id);
    return `<li><button data-s="${s.id}" ${LES.open ? '' : 'disabled'} class="${s.id === CUR ? 'on' : ''}"><i>${i + 1}</i><span>${esc(nice(s.name))}</span><b class="ej-m ${cls(v, LES.max)}${DRAFT[s.id] ? ' new' : ''}">${esc(txt(v)) || (LES.open ? '+' : '–')}</b></button></li>`; }).join('');
}
function reveal() {
  const el = $('st')?.querySelector('.on'); if (!el) return;
  const r = el.getBoundingClientRect(), pad = $('dock').firstElementChild?.offsetHeight || 0, hi = $('top').offsetHeight + 8, lo = innerHeight - pad - 12;
  if (r.top < hi || r.bottom > lo) scrollBy({ top: r.top - (hi + (lo - hi) * .45), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}

/* ---------- the pad: one tap = grade, then the next pupil ---------- */
function dock() {
  const n = Object.keys(DRAFT).length, st = CUR && J.students.find(s => s.id === CUR);
  document.body.classList.toggle('ej-haspad', !!st); document.body.classList.toggle('ej-hasbar', !st && n > 0 && TAB === 'mark');
  if (TAB !== 'mark' || !LES || (!st && !n)) { $('dock').innerHTML = ''; return; }
  const saveB = n ? `<button class="btn gold" data-k="save" ${BUSY ? 'disabled' : ''}>${esc(BUSY ? t('ej_saving') : t('ej_save', { n }))}</button>` : '';
  if (!st) {
    $('dock').innerHTML = `<div class="ej-save"><span>${esc(t('ej_unsaved', { n }))}</span><button class="ej-undo" data-k="undo" ${BUSY ? 'disabled' : ''}>${esc(t('ej_undo'))}</button>${saveB}</div>`;
  } else {
    const v = val(CUR), small = LES.max <= 10;
    const key = (k, lab, c = '', aria = '') => `<button data-k="${k}" class="${c}${v === k ? ' sel' : ''}" ${aria ? `aria-label="${esc(aria)}"` : ''}>${lab}</button>`;
    const nums = small ? Array.from({ length: LES.max }, (_, i) => LES.max - i).map(x => key(String(x), x, cls(String(x), LES.max))).join('')
      : [1, 2, 3, 'bksp', 4, 5, 6, 0, 7, 8, 9, '.'].map(x => x === 'bksp' ? key('bksp', ico('del'), '', t('ej_bksp')) : `<button data-k="d${x}"${x === '.' ? ` aria-label="${esc(t('ej_point'))}"` : ''}>${x}</button>`).join('');
    $('dock').innerHTML = `<div class="ej-pad"><div class="ej-ph"><button class="ej-ib" data-k="close" aria-label="${esc(t('ej_close'))}">${ico('x', 20)}</button>
      <b>${esc(nice(st.name))}</b>${small ? '' : `<span class="ej-big-v">${esc((TYPED && TYPED.s === CUR ? TYPED.x : txt(v)) || '0')}<small>/${LES.max}</small></span>`}${saveB}</div>
      <div class="ej-keys ${small ? 'k5' : 'k4'}">${nums}</div>
      <div class="ej-keys ${small ? 'k3' : 'k4'} ej-low">${key('N', esc(t('ej_nb')), 'nb')}${key('S', esc(t('ej_ex')), 'ex')}<button data-k="clear">${esc(t('ej_clear'))}</button>${small ? '' : key('next', ico('go'), 'go', t('ej_next'))}</div></div>`;
  }
}
function next() { const i = J.students.findIndex(s => s.id === CUR); CUR = J.students[i + 1]?.id || null; }
let TYPED = null;   // {s: pupil, x: text so far} while a test grade is typed, e.g. "20." (the first digit replaces the old grade)
const plain = (x) => /\./.test(x) ? x.replace(/0+$/, '').replace(/\.$/, '') : x;
$('dock').addEventListener('click', (e) => {
  const k = e.target.closest('[data-k]')?.dataset.k; if (!k || BUSY) return;
  if (k === 'save') return save();
  if (k === 'undo') { if (confirm(t('ej_drop'))) { DRAFT = {}; keepDraft(); rows(); dock(); } return; }
  if (k === 'close') CUR = null;
  else if (k === 'next') next();
  else if (k === 'clear') put(CUR, '');
  else if (k === 'bksp') { const o = TYPED ? TYPED.x : val(CUR); TYPED = { s: CUR, x: /^\d/.test(o) ? o.slice(0, -1) : '' }; put(CUR, Number(TYPED.x) > 0 ? plain(TYPED.x) : ''); }
  else if (k[0] === 'd') {
    const c = k.slice(1), o = TYPED ? TYPED.x : '', x = c === '.' ? (o || '0') + '.' : o === '0' ? c : o + c;
    if (!/^\d{1,3}(\.\d{0,2})?$/.test(x)) return;
    if (Number(x) > LES.max) return toast(t('ej_max', { n: LES.max }), true);
    TYPED = { s: CUR, x }; put(CUR, Number(x) > 0 ? plain(x) : '');
  } else { put(CUR, k); next(); }
  if (TYPED && (TYPED.s !== CUR || ['clear', 'N', 'S'].includes(k))) TYPED = null;
  rows(); dock(); if (CUR) reveal();
});
async function save() {
  if (BUSY) return;
  const l = LES, jid = J.journal.id, marks = Object.entries(DRAFT).map(([s, d]) => ({ s: Number(s), v: d.v, was: d.was }));
  if (!marks.length) return;
  BUSY = true; dock();
  try {
    const r = await api('/save', { journal: jid, lesson: l.id, marks });
    BUSY = false;
    FIN = null;   // term grades may have changed: read them again
    // what PIIMA did not save stays on the phone, also when the teacher opened another lesson or journal while saving
    const left = Object.fromEntries(marks.filter(m => r.failed.includes(m.s)).map(m => [m.s, { v: m.v, was: m.was }]));
    store.set(`ej-d-${jid}-${l.id}`, Object.keys(left).length ? JSON.stringify(left) : null);
    if (!J || J.journal.id !== jid) { if (r.failed.length) toast(t('ej_failed', { n: r.failed.length }), true); return; }
    CUR = null; setJournal(r.data, l.id);
    if (r.conflict.length) toast(t('ej_conflict', { n: r.conflict.length }), true);
    else if (r.failed.length) toast(t('ej_failed', { n: r.failed.length }), true);
    else toast(t('ej_saved'));
  } catch (e) {
    BUSY = false;
    if (e && e.code === 'session') return fail(e);
    if (J) dock(); toast(errText(e), true);
  }
}

/* ---------- table and topics ---------- */
function paneTable() {
  dock();
  const ls = inTerm();
  if (!ls.length) { $('pane').innerHTML = `<div class="ej-empty"><p>${esc(t('ej_no_lessons'))}</p></div>`; return; }
  const avg = (s) => { const v = ls.map(l => [l.marks[s.id], l.max]).filter(([m]) => /^\d/.test(m || '')).map(([m, x]) => Number(m) * 10 / x); return v.length ? (v.reduce((a, b) => a + b, 0) / v.length).toFixed(1) : '–'; };
  $('pane').innerHTML = `<div class="ej-tw" id="tw" tabindex="0"><table><thead><tr><th scope="col">${esc(t('ej_student'))}</th><th scope="col">${esc(t('ej_avg'))}</th>${ls.map(l => `<th scope="col"><button data-l="${l.id}" class="${['3', '4'].includes(l.code) ? 'big' : ''}">${l.date.slice(8)}<br>${l.date.slice(5, 7)}</button></th>`).join('')}</tr></thead>
    <tbody>${J.students.map(s => `<tr><th scope="row">${esc(nice(s.name).split(' ').slice(0, 2).join(' '))}</th><td class="av">${avg(s)}</td>${ls.map(l => { const v = l.marks[s.id] || ''; return `<td>${v ? `<b class="ej-m ${cls(v, l.max)}">${esc(txt(v))}</b>` : ''}</td>`; }).join('')}</tr>`).join('')}</tbody></table></div>`;
  $('tw').scrollLeft = $('tw').scrollWidth;
  $('tw').onclick = (e) => { const b = e.target.closest('[data-l]'); if (b) pick(Number(b.dataset.l)); };
}
// Topics: lessons not in the journal yet (PIIMA's rules decide which may be added), lessons already taught, and the calendar plan
let PLAN = false;
const when = (x) => { const d = dOf(x.date); return `${d.getDate()} ${MON[d.getMonth()]}, ${WD[d.getDay()]}`; };
const addHtml = (a) => `<li><button class="ej-miss" data-add="${esc(a.key)}" ${a.open ? '' : 'disabled'}><span>${when(a)}<small>${a.no ? esc(t('ej_lesson_no', { n: a.no })) : ''}</small></span>
  <span><b>${esc(t(a.open ? 'ej_add_this' : 'ej_add_closed'))}</b></span>${ico(a.open ? 'plus' : 'lock', 20)}</button></li>`;
function paneTopics() {
  dock();
  const ls = inTerm().slice().reverse(), adds = (NOW ? NOW.add : []).filter(a => a.term === TERM && a.kind !== 'now');
  const byPlan = new Map(J.lessons.filter(l => l.plan).map(l => [l.plan, l]));
  const seg = `<div class="ej-seg" role="group">${[[0, 'ej_done'], [1, 'ej_plan_t']].map(([v, k]) => `<button data-p="${v}" aria-pressed="${!!v === PLAN}">${esc(t(k))}</button>`).join('')}</div>`;
  let h;
  if (PLAN) {
    // PIIMA sends only the topics that are still left; the taught ones come from the lessons themselves
    const done = inTerm().filter(l => l.plan).map(l => ({ id: l.plan, topic: l.topic, hw: l.hw })), ids = new Set(done.map(p => p.id));
    const ps = NOW ? done.concat(NOW.plan.filter(p => (!p.term || p.term === TERM) && !ids.has(p.id))) : [];
    h = !NOW ? '<div class="ej-sk"></div>'.repeat(4) : ps.length ? `<p class="ej-count">${esc(t('ej_plan_n', { a: ps.filter(p => byPlan.has(p.id)).length, b: ps.length }))}</p>
      <ul class="ej-topics">${ps.map((p, i) => { const l = byPlan.get(p.id); return `<li class="ej-pl${l ? ' ok' : ''}"><span>${i + 1}<small>${l ? `${dOf(l.date).getDate()} ${MON[dOf(l.date).getMonth()]}` : ''}</small></span><span><b>${esc(p.topic || '—')}</b>${p.hw ? `<small>${esc(t('ej_hw'))}: ${esc(p.hw)}</small>` : ''}</span></li>`; }).join('')}</ul>`
      : `<div class="ej-empty"><p>${esc(t('ej_no_plan'))}</p></div>`;
  } else {
    h = `${adds.length ? `<h3 class="ej-h3">${esc(t('ej_missing', { n: adds.length }))}</h3><ul class="ej-topics">${adds.map(addHtml).join('')}</ul><h3 class="ej-h3">${esc(t('ej_in_journal'))}</h3>` : ''}
      ${ls.length ? `<ul class="ej-topics">${ls.map(l => `<li class="ej-tr"><button data-l="${l.id}"><span>${when(l)}<small>${esc(l.type)}</small></span><span><b>${esc(l.topic || '—')}</b>${l.hw ? `<small>${esc(t('ej_hw'))}: ${esc(l.hw)}</small>` : ''}</span></button>
        ${l.open ? `<button class="ej-ib" data-e="${l.id}" aria-label="${esc(t('ej_edit'))}: ${esc(l.topic)}">${ico('pen', 20)}</button>` : ''}</li>`).join('')}</ul>` : `<div class="ej-empty"><p>${esc(t('ej_no_lessons'))}</p></div>`}`;
  }
  $('pane').innerHTML = seg + h;
  $('pane').onclick = (e) => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.p) { PLAN = b.dataset.p === '1'; paneTopics(); }
    else if (b.dataset.l) pick(Number(b.dataset.l));
    else if (b.dataset.e) lessonSheet(null, J.lessons.find(l => l.id === Number(b.dataset.e)));
    else if (b.dataset.add) lessonSheet(NOW.add.find(x => x.key === b.dataset.add));
  };
}

/* ---------- term grades (only shown: PIIMA works them out) ---------- */
async function paneFinal() {
  dock();
  const jid = J.journal.id;
  if (!FIN) {
    $('pane').innerHTML = '<div class="ej-sk"></div>'.repeat(5);
    try { const d = await api('/final', { id: jid }); if (!J || J.journal.id !== jid) return; FIN = d; }
    catch (e) { if (e && e.code === 'session') return fail(e); if (J && J.journal.id === jid && TAB === 'final') { $('pane').innerHTML = `<div class="ej-empty"><p>${esc(errText(e))}</p></div>`; } return; }
    if (TAB !== 'final') return;
  }
  const f = (v) => v === null || v === undefined ? '–' : String(Math.round(v * 10) / 10);
  const any = FIN.students.some(s => Object.values(FIN.finals[s.id]?.[TERM] || {}).some(v => v !== null));
  $('pane').innerHTML = !any ? `<div class="ej-empty"><p>${esc(t('ej_no_final'))}</p></div>` : `<div class="ej-tw ej-fin" tabindex="0"><table><thead><tr><th scope="col">${esc(t('ej_student'))}</th><th scope="col">FB</th><th scope="col">BSB</th><th scope="col">ChSB</th><th scope="col">${esc(t('ej_total'))}</th></tr></thead>
    <tbody>${FIN.students.map(s => { const x = FIN.finals[s.id]?.[TERM] || {}; return `<tr><th scope="row">${esc(nice(s.name).split(' ').slice(0, 2).join(' '))}</th><td>${f(x.fb)}</td><td>${f(x.bsb)}</td><td>${f(x.chsb)}</td><td class="av">${f(x.score)}</td></tr>`; }).join('')}</tbody></table></div><p class="ej-note">${esc(t('ej_final_p'))}</p>`;
}

/* ---------- add a lesson (a = entry from the server's list) or correct one (l = lesson) ---------- */
function lessonSheet(a, l) {
  if (!NOW || BUSY) return;
  const { types } = NOW, plan = l && l.plan && !NOW.plan.some(p => p.id === l.plan) ? [{ id: l.plan, type: l.typeId, topic: l.topic, cw: l.cw, hw: l.hw }, ...NOW.plan] : NOW.plan, jid = J.journal.id, usedIds = new Set(J.lessons.filter(x => x.plan && x !== l).map(x => x.plan));
  const hasMarks = l && Object.keys(l.marks).length > 0, left = l ? l.left : a.left, codeOf = (id) => types.find(x => x.id === id)?.code;
  const type0 = l ? l.typeId : types.find(x => x.code === '1')?.id;
  if (!l && !type0) return toast(t('ej_e_other'), true);
  const typeSel = !hasMarks && types.some(x => x.id === type0);
  const dl = document.createElement('dialog'); dl.className = 'ej-dlg';
  dl.innerHTML = `<form><h2>${esc(t(l ? 'ej_edit' : 'ej_add_t'))}</h2><p class="ej-ml">${[when(l || a), (l || a).no ? t('ej_lesson_no', { n: (l || a).no }) : '', a && a.start ? `${a.start}–${a.end}` : '', l ? l.type : ''].filter(Boolean).map(esc).join(' · ')}</p>
    ${typeSel ? `<div class="ej-two"><label>${esc(t('ej_type'))}<select id="ay">${types.map(x => `<option value="${x.id}" ${x.id === type0 ? 'selected' : ''}>${esc(x.name)}</option>`).join('')}</select></label>
      <label id="aml">${esc(t('ej_max_l'))}<input id="am" type="number" inputmode="numeric" min="1" step="1" required></label></div><p class="ej-note" id="an" hidden></p>` : ''}
    <label id="apl">${esc(t('ej_plan'))}<select id="ap"></select></label>
    <label>${esc(t('ej_topic'))}<textarea id="at" rows="2" maxlength="500" required></textarea></label>
    <label>${esc(t('ej_cw'))}<input id="ac" maxlength="500" required></label><label>${esc(t('ej_hw'))}<input id="ah" maxlength="500" required></label>
    <p class="ej-err" id="ae" role="alert" hidden></p>
    <div class="ej-da"><button type="button" class="btn ghost" id="ax">${esc(t('cancel'))}</button><button class="btn" id="ag">${esc(t(l ? 'ej_edit_go' : 'ej_add_go'))}</button></div></form>`;
  document.body.append(dl);
  const q = (x) => dl.querySelector(x), typeNow = () => typeSel ? Number(q('#ay').value) : type0;
  const fill = () => { const p = plan.find(x => String(x.id) === q('#ap').value); if (p) { q('#at').value = p.topic; q('#ac').value = p.cw; q('#ah').value = p.hw; } };
  const planFor = (keepId) => {
    const ps = plan.filter(p => !p.type || p.type === typeNow() || p.id === keepId), nx = keepId ? null : ps.find(p => !usedIds.has(p.id) && (!p.term || p.term === a?.term)) || ps.find(p => !usedIds.has(p.id));
    q('#apl').hidden = !ps.length;
    q('#ap').innerHTML = `<option value="">—</option>${ps.map(p => `<option value="${p.id}" ${p.id === keepId || p === nx ? 'selected' : ''}>${usedIds.has(p.id) ? '✓ ' : ''}${esc((p.n ? p.n + '. ' : '') + p.topic)}</option>`).join('')}`;
  };
  const ball = (first) => {
    if (!typeSel) return; const c = codeOf(typeNow()), m = q('#am'), over = c === '3' && left < 1;
    m.max = c === '3' ? Math.max(1, left) : c === '4' ? 40 : 10; m.readOnly = c !== '3';
    m.value = first && l ? l.max : m.max; q('#aml').hidden = c === '1';
    q('#an').hidden = c !== '3'; q('#an').textContent = t(over ? 'ej_bsb_none' : 'ej_bsb_left', { n: left }); q('#ag').disabled = over;
  };
  planFor(l ? l.plan : null); ball(true);
  if (l) { q('#at').value = l.topic; q('#ac').value = l.cw; q('#ah').value = l.hw; } else fill();
  q('#ap').onchange = fill;
  if (typeSel) q('#ay').onchange = () => { planFor(l ? l.plan : null); ball(); if (!l) fill(); };
  q('#ax').onclick = () => dl.close(); dl.onclose = () => dl.remove();
  dl.addEventListener('cancel', (e) => { if (q('#ag').classList.contains('wait')) e.preventDefault(); });
  q('form').onsubmit = async (ev) => {
    ev.preventDefault(); const b = q('#ag'); b.disabled = q('#ax').disabled = true; b.classList.add('wait'); q('#ae').hidden = true;
    const changedType = typeSel && (!l || typeNow() !== l.typeId || Number(q('#am').value) !== l.max);
    const f = { journal: jid, plan: Number(q('#ap').value) || null, topic: q('#at').value, cw: q('#ac').value, hw: q('#ah').value, type: changedType ? typeNow() : null, max: changedType ? Number(q('#am').value) : null };
    try {
      const r = l ? await api('/edit', { ...f, lesson: l.id, was: { topic: l.topic, cw: l.cw, hw: l.hw } }) : await api('/lesson', { ...f, key: a.key });
      dl.close(); if (!J || J.journal.id !== jid) return;
      if (a && NOW) NOW.add = NOW.add.filter(x => x !== a);
      const nl = r.data.lessons.find(x => x.id === r.lesson); if (a) { TAB = 'mark'; if (nl) TERM = nl.term || TERM; }
      CUR = null; setJournal(r.data, a || TAB === 'mark' ? r.lesson : LES?.id); toast(t(l ? 'ej_edited' : 'ej_added')); loadNow(jid);
    } catch (e) {
      if (e && e.code === 'session') { dl.close(); return fail(e); }
      q('#ae').textContent = errText(e); q('#ae').hidden = false; b.disabled = q('#ax').disabled = false; b.classList.remove('wait'); q('#ae').scrollIntoView({ block: 'nearest' });
    }
  };
  dl.showModal(); if (!l) q('#at').blur();
}

/* ---------- start ---------- */
document.title = t('ej_title') + ' · ' + t('portal');   // i18n.js runs before the ej_ labels are loaded
function route() {
  if (!SID && !DEMO) return viewLogin();
  document.body.classList.remove('ej-haspad', 'ej-hasbar');
  const m = /^#j-(\d+)$/.exec(location.hash);
  scrollTo(0, 0);
  return m ? openJournal(Number(m[1])) : viewList();
}
addEventListener('hashchange', () => { if (SID || DEMO) route(); });
addEventListener('beforeunload', (e) => { if (BUSY) e.preventDefault(); });
/* The journal server can be switched off by the bot owner (/tjurnal off, or /pauza): then Caddy answers 502 and the
   page says so plainly instead of offering a sign-in that cannot work. No answer at all (offline) = start as usual. */
async function serverPaused() {
  const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 8000);
  try { const r = await fetch(API + '/health', { cache: 'no-store', signal: ctl.signal }); return [502, 503, 504].includes(r.status); }
  catch { return siteUp(); }   // Caddy's 502 has no CORS header, so the browser reports it as a network error
  finally { clearTimeout(tm); }
}
function viewPaused() {
  $('dock').innerHTML = '';
  $('view').innerHTML = `<div class="ej-empty"><p>${esc(t('ej_e_paused'))}</p><button class="btn" id="retry">${esc(t('ej_retry'))}</button></div>`;
  $('retry').onclick = () => location.reload();
}
if (DEMO && !window.EJ_DEMO) { const s = document.createElement('script'); s.src = 'ejournal-demo.js?v=20261216h'; s.onload = route; document.head.append(s); }
else if (DEMO) route();
else serverPaused().then(p => p ? viewPaused() : route());
})();
