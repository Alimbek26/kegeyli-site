// Timetable, bell times and school calendar of the website (sitetime.html, sql/212): administrators change them here, the website build (_src/timelive.py) shows them.
// The page reads no table: everything goes through tc_desk('get' | 'save' | 'drop' | 'version' | 'day' | 'undo'). Labels sitetime-i18n.js (stm_) and siteinfo-i18n.js (sif_);
// styles sitetime.css (stm-) on top of sitenews.css (snw-) and siteinfo.css (sif-). Other files of the page, loaded before this one:
//   sitetime-table.js (STB): the timetable, moving lessons, subjects, Excel     sitetime-day.js (SDY): changes for one day, shown on the website at once
// Addresses: #day | #table | #table2 | #bells | #cal | #cal2. table2 and cal2 = prepared for later; the database puts them in place on their day.
// "Is it online": the build writes portal/data/site-time.json with the numbers of the versions it used; the page compares them.
const $ = (id) => document.getElementById(id);
const SITE_URL = 'https://kegeyliqm.uz/', LG = ['kaa', 'en', 'uz', 'ru'], TABS = ['day', 'table', 'bells', 'cal'], DAYS = ['mon', 'tue', 'wed', 'thu', 'fri'];
let ME = null, S = { docs: {}, log: [], changes: [], heads: {}, people: [] }, D = {}, TAB = 'day', T2 = 'table', C2 = 'cal', ONLINE = null, PUSH = {}, BUSY = false, SHIFT = true, HERE = '';

const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const tf = (k, v) => fill(t(k), v), ic = (n, s = 17) => icon(n, s), copy = (x) => JSON.parse(JSON.stringify(x)), LI = () => Math.max(LG.indexOf(LANG), 0);
const btn = (id, label, cls = '', i = '') => `<button type="button" class="btn ${cls}" id="${id}">${i ? ic(i) : ''}<span>${esc(t(label))}</span></button>`;
// the same thing written in another order of keys is the same thing (the database orders the keys its own way)
const canon = (x) => Array.isArray(x) ? '[' + x.map(canon).join() + ']' : x && typeof x === 'object' ? '{' + Object.keys(x).sort().map(k => JSON.stringify(k) + ':' + canon(x[k])).join() + '}' : JSON.stringify(x ?? null);
const same = (a, b) => canon(a) === canon(b);
// calendar days only, no clock; "today" is the day at school (Tashkent)
const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Tashkent' }).format(new Date());
const isDay = (s) => /^20\d\d-\d\d-\d\d$/.test(s || '');
const plus = (d, n) => { const x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };
const gap = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5), dow = (d) => new Date(d + 'T00:00:00Z').getUTCDay();   // 0 = Sunday
const MN = { ...MONTHS, en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'] };
const wday = (d, year) => { const [y, m, n] = d.split('-').map(Number), e = LANG === 'en' || LANG === 'ru'; return `${n}${e ? ' ' : '-'}${MN[LANG][m - 1]}${year ? (e ? ' ' : ', ') + y : ''}`; };
const dayName = (i) => WEEKDAYS[LANG][i];   // 1 = Monday
const mins = (s) => +s.slice(0, 2) * 60 + +s.slice(3), hhmm = (n) => `${String(Math.floor(n / 60)).padStart(2, '0')}:${String(n % 60).padStart(2, '0')}`;
const oops = (e) => e?.tc ? t(TR['stm_x_' + e.tc] ? 'stm_x_' + e.tc : TR['sif_x_' + e.tc] ? 'sif_x_' + e.tc : 'something_wrong')
  : /PGRST202|find the function/.test((e?.code || '') + (e?.message || '')) ? t('stm_x_setup') : niceError(e);

async function desk(action, req) {
  const { data, error } = await sb.rpc('tc_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { tc: data.error });
  if (action !== 'version') S = data;
  return data;
}

/* ---------- people, subjects, days ---------- */
const who = (slug) => S.people.find(p => p.slug === slug);
const nm = (slug) => { const p = who(slug); if (!p) return slug || ''; if (p.short) return p.short; const w = p.la.split(' '); return w[0] + (w[1] ? ' ' + w[1].slice(0, /^(Sh|Ch)/.test(w[1]) ? 2 : 1) : ''); };
const staff = () => S.people.filter(p => p.here);
const subjRow = (k) => (D.subj || S.docs.subj?.data)?.list.find(x => x[0] === k);
const sn = (k) => { const r = subjRow(k); return r ? r[1 + LI()] || r[1] : k; }, sc = (k) => subjRow(k)?.[5] || '#5a6c74';
const byClass = (a, b) => parseInt(a) - parseInt(b) || (a < b ? -1 : 1);
const bells = () => S.docs.bells.data.list;
// the calendar of a day: '' = lessons, else why there are none
function closed(d) {
  if ([0, 6].includes(dow(d))) return t('stm_weekend');
  for (const k of ['cal', 'cal2']) {
    const c = S.docs[k]?.data; if (!c || d < c.terms[0][0] && k === 'cal2' || d > c.terms[3][1] && k === 'cal' && S.docs.cal2) continue;
    const off = c.off.find(x => x.d === d); if (off) return offName(off);
    return c.terms.some(([a, b]) => a <= d && d <= b) ? '' : t('stm_holiday');
  }
  return t('stm_holiday');
}

/* ---------- start and addresses ---------- */
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (ME.profile.role !== 'admin' || !requireFeature('sitetime')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('stm_title', ME.profile);
  addEventListener('hashchange', () => { if (location.hash !== HERE) { route(); draw(); scrollTo(0, 0); } });
  addEventListener('beforeunload', (e) => { if (Object.keys(D).some(dirty)) { e.preventDefault(); e.returnValue = ''; } });
  load();
})();
async function load() {
  try { await desk('get'); } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState(e.tc === 'rights' ? 'lock' : 'alert', oops(e))}${e.tc === 'rights' ? '' : `<p class="snw-c">${btn('again', 'sif_again', 'ghost')}</p>`}</div>`;
    if ($('again')) $('again').onclick = load; return;
  }
  Object.keys(S.docs).forEach(fresh); route(); draw(); look();
}
const fresh = (k) => { if (S.docs[k]) D[k] = copy(S.docs[k].data); else delete D[k]; };
function route() {
  const h = location.hash.slice(1); HERE = location.hash;
  if (h === 'table2' || h === 'table') { TAB = 'table'; T2 = h === 'table2' && D.table2 ? h : 'table'; } else if (h === 'cal2' || h === 'cal') { TAB = 'cal'; C2 = h === 'cal2' && D.cal2 ? h : 'cal'; } else TAB = TABS.includes(h) ? h : 'day';
}
const docNow = () => ({ table: T2, cal: C2, bells: 'bells' })[TAB] || '';
function go(h) { HERE = '#' + h; history.pushState(null, '', HERE); route(); draw(); }

/* ---------- what is different from the saved version: [what, before, now] ---------- */
const dirty = (k) => !!D[k] && (!S.docs[k] || !same(D[k], S.docs[k].data));
function changes(k) {
  if (!dirty(k)) return [];
  const a = S.docs[k]?.data, b = D[k], out = [];
  if (!a) return [[t(k === 'table2' ? 'stm_new_t' : 'stm_new_c'), '', k === 'table2' ? (b.from ? wday(b.from, true) : t('stm_draft')) : b.year]];
  if (k === 'table' || k === 'table2') return STB.diff(a, b, k);
  if (k === 'subj') return [[t('stm_subjects'), '', '']];
  if (k === 'bells') { for (let i = 0; i < Math.max(a.list.length, b.list.length); i++) { const x = a.list[i], y = b.list[i]; if (!same(x, y)) out.push([tf('stm_les', { n: i + 1 }), x ? x.join('–') : '', y ? y.join('–') : '']); } return out; }
  if (a.year !== b.year) out.push([t('stm_year'), a.year, b.year]);
  b.terms.forEach((x, i) => { if (!same(x, a.terms[i])) out.push([tf('stm_term', { n: i + 1 }), ...[a.terms[i], x].map(([p, q]) => `${isDay(p) ? wday(p) : '?'} – ${isDay(q) ? wday(q) : '?'}`)]); });
  a.off.filter(x => !b.off.some(y => same(x, y))).forEach(x => out.push([wday(x.d), offName(x), '']));
  b.off.filter(x => !a.off.some(y => same(x, y))).forEach(x => out.push([isDay(x.d) ? wday(x.d) : t('stm_x_day'), '', offName(x)]));
  return out;
}

/* ---------- the page ---------- */
function draw() {
  const k = docNow(), page = { day: 'timetable/', table: 'timetable/', bells: 'timetable/', cal: 'calendar/' }[TAB];
  document.body.classList.toggle('snw-open', !!k);
  $('view').innerHTML = `<header class="snw-top"><div><h1>${esc(t('stm_title'))}</h1><p>${esc(t('stm_sub'))}</p></div></header>
    <div class="snw-bar"><div class="snw-tabs" role="tablist">${TABS.map(s => `<button type="button" role="tab" aria-selected="${s === TAB}" data-tab="${s}">${esc(t('stm_t_' + s))}<i class="sif-dot" hidden></i></button>`).join('')}</div>
      <a class="snw-out" href="${SITE_URL}${page}" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('sif_page'))}</a></div>
    ${k ? '<div class="sif-state" id="state" role="status"></div>' : ''}<div id="body"></div>
    ${k ? `<footer class="snw-foot"><div><span class="sif-n" id="nCh"></span>${btn('bUndo', 'sif_undo', 'ghost')}${btn('bSave', 'sif_save', '', 'check')}</div></footer>` : ''}`;
  $('view').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => { const s = b.dataset.tab; go(s === 'table' ? T2 : s === 'cal' ? C2 : s); $('view').querySelector(`[data-tab=${TAB}]`).focus(); }; });
  const bar = $('view').querySelector('.snw-tabs'), on = bar.querySelector('[aria-selected=true]'); bar.scrollLeft = on.offsetLeft + on.offsetWidth / 2 - bar.clientWidth / 2;   // phone: the open tab is in sight
  if (k) { $('bUndo').onclick = undoAll; $('bSave').onclick = save; }
  ({ day: SDY.draw, table: STB.draw, bells: drawBells, cal: drawCal })[TAB]($('body'));
  state(); touched();
}
// a prepared one that was never saved disappears with "Undo changes"
function undoAll() { const k = docNow(); fresh(k); STB.forget(); if (!D[k]) { T2 = 'table'; C2 = 'cal'; return go(TAB); } draw(); }
const later = (k) => k === 'cal2' || k === 'table2' && !(D.table2?.from && D.table2.from <= today());
function touched() {
  const k = docNow(); TABS.forEach(s => { const x = $('view').querySelector(`[data-tab=${s}] .sif-dot`); if (x) x.hidden = !(s === 'table' ? dirty('table') || dirty('table2') : s === 'cal' ? dirty('cal') || dirty('cal2') : dirty(s)); });
  if (!k) return;
  const n = changes(k).length; $('nCh').textContent = n ? tf('sif_n', { n }) : t('sif_same'); $('nCh').classList.toggle('on', !!n);
  $('bSave').disabled = !n || BUSY; $('bUndo').hidden = !n; $('bSave').querySelector('span').textContent = t(later(k) ? 'stm_keep' : 'sif_save');
}

/* ---------- is it online ---------- */
async function look() {
  try { const r = await fetch('/portal/data/site-time.json?t=' + Date.now(), { cache: 'no-store' }); ONLINE = r.ok ? await r.json() : null; } catch { ONLINE = null; }
  state();
}
const isOn = (k) => ONLINE?.[k]?.rev === S.docs[k]?.rev && (k !== 'table' || ONLINE.subj?.rev === S.docs.subj.rev);
function state() {
  const d = docNow(); if (!d || !$('state')) return;
  const x = S.docs[d], two = d === 'table2' || d === 'cal2', on = !two && isOn(d), p = PUSH[d], k = two ? 'two' : on ? 'on' : p === 'go' ? 'going' : p === 'night' ? 'night' : ONLINE ? 'old' : '';
  const say = k === 'two' ? (d === 'cal2' ? tf('stm_two_c', { d: wday(S.docs.cal.data.terms[3][1], true) }) : D.table2.from ? tf('stm_two_t', { d: wday(D.table2.from, true) }) : t('stm_two_0')) : k && t('sif_' + k);
  $('state').innerHTML = `${k ? `<span class="sif-st sif-st-${k}">${ic(on ? 'check' : k === 'going' ? 'globe' : 'clock', 16)} ${esc(say)}</span>${k === 'old' ? `<button type="button" class="snw-ln" id="bPush">${esc(t('sif_send'))}</button>` : ''}` : ''}
    ${x ? `<span class="sif-by">${esc(x.by ? tf('sif_last', { d: fmtDateTime(x.at), x: x.by }) : t('sif_first'))}</span><button type="button" class="snw-ln" id="bHist">${esc(t('sif_hist'))}</button>` : ''}`;
  if ($('bHist')) $('bHist').onclick = histDlg; if ($('bPush')) $('bPush').onclick = async (e) => { e.target.disabled = true; await push([d]); };
}
let WT = null;
async function push(list) { const ok = await buildSite(); list.forEach(s => { PUSH[s] = ok ? 'go' : 'night'; }); state(); if (ok) watch(0); return ok; }
// looks every 30 seconds, for 12 minutes at most
function watch(n) {
  clearTimeout(WT); const wait = () => Object.keys(PUSH).filter(k => PUSH[k] === 'go' && !isOn(k));
  if (n > 24) { wait().forEach(k => { delete PUSH[k]; }); return state(); }
  WT = setTimeout(async () => { const was = wait(); await look(); if (was.length && was.every(isOn)) { was.forEach(k => { delete PUSH[k]; }); return toast(t('stm_online')); } if (was.length) watch(n + 1); }, 30000);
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
const diffHtml = (c) => `<dl class="sif-diff">${c.slice(0, 40).map(([a, b, n]) => `<div><dt>${esc(a)}</dt><dd>${b ? `<del><span class="sif-vh">${esc(t('sif_c_was'))}: </span>${esc(b)}</del>` : ''}<ins><span class="sif-vh">${esc(t('sif_c_now'))}: </span>${esc(n || t(b ? 'stm_gone' : 'stm_changed'))}</ins></dd></div>`).join('')}</dl>${c.length > 40 ? `<p class="snw-hint">${esc(tf('stm_more', { n: c.length - 40 }))}</p>` : ''}`;
async function save() {
  const k = docNow(), c = changes(k); if (!c.length || BUSY) return;
  const bad = k === 'table' || k === 'table2' ? STB.issues().filter(x => x.k === 'clash').length : 0;
  const yes = await sheet(`<h2>${esc(t(later(k) ? 'stm_c_later' : 'sif_c_h'))}</h2>${diffHtml(c)}${bad ? `<p class="sif-paper">${ic('alert', 18)}<span>${esc(tf('stm_c_clash', { n: bad }))}</span></p>` : ''}`, t(later(k) ? 'stm_keep' : 'sif_save'));
  if (yes) await saveDoc(k);
}
async function saveDoc(k) {
  const was = S.docs.table?.rev, data = copy(D[k]);
  if (k === 'table' && !same(data.classes, S.docs.table.data.classes)) data.from = today();   // "timetable of ..." on the website
  BUSY = true; touched();
  try {
    await desk('save', { doc: k, rev: S.docs[k]?.rev || 0, data });
    BUSY = false; fresh(k); STB.forget();
    // "from today": the prepared timetable has become the current one
    if (k === 'table2' && !S.docs.table2) { fresh('table'); T2 = 'table'; history.replaceState(null, '', HERE = '#table'); }
    draw();
    const live = k === 'table2' ? S.docs.table.rev !== was && 'table' : k === 'cal2' ? '' : k === 'subj' ? 'table' : k;
    if (!live) toast(t('stm_kept')); else toast(t((await push([live])) ? 'sif_ok_5' : 'sif_ok_n'));
    return true;
  } catch (e) { console.warn(e); BUSY = false; touched(); toast(oops(e), 'err'); return false; }
}
async function drop(k) {   // throw the prepared one away; a saved one stays in the history
  if (!await sheet(`<h2>${esc(t(k === 'cal2' ? 'stm_drop_c' : 'stm_drop_t'))}</h2><p>${esc(t(S.docs[k] ? 'stm_drop_p' : 'stm_drop_p0'))}</p>`, t('stm_drop_b'), { red: true })) return;
  if (S.docs[k]) try { await desk('drop', { doc: k, rev: S.docs[k].rev }); } catch (e) { return toast(oops(e), 'err'); }
  delete D[k]; STB.forget(); T2 = 'table'; C2 = 'cal'; go(k === 'cal2' ? 'cal' : 'table');
}

/* ---------- windows ---------- */
function sheet(html, ok, o = {}) {
  return new Promise((res) => {
    const g = document.createElement('dialog'); g.className = 'snw-dlg sif-dlg ' + (o.cls || ''); let v = false;
    g.innerHTML = `<form novalidate>${html}<div class="snw-end">${o.left || ''}<button type="button" class="btn ghost" data-x>${esc(ok ? t('cancel') : t('sif_close_b'))}</button>${ok ? `<button type="submit" class="btn${o.red ? ' stm-red' : ''}">${esc(ok)}</button>` : ''}</div></form>`;
    document.body.appendChild(g); g.showModal(); g.addEventListener('close', () => { g.remove(); res(v); });
    g.querySelector('[data-x]').onclick = () => g.close();
    g.done = (x) => { v = x; g.close(); };
    g.querySelector('form').onsubmit = (e) => { e.preventDefault(); const x = o.read ? o.read(g) : true; if (x) g.done(x); };
    o.ready?.(g);
  });
}
function histDlg() {
  const k = docNow(), l = S.log.filter(x => x.doc === k);
  sheet(`<h2>${esc(t('sif_hist'))}</h2><p class="snw-hint">${esc(t('sif_hist_h'))}</p><ol class="snw-hist">${l.map((x, i) => `<li><span><b>${esc(x.by || t('sif_hist_0'))}</b><small>${esc(fmtDateTime(x.at))}</small></span>${i || S.docs[k].rev !== x.rev ? `<button type="button" class="btn ghost sm" data-h="${x.id}">${esc(t('sif_hist_use'))}</button>` : `<em class="sif-cur">${esc(t('sif_hist_now'))}</em>`}</li>`).join('')}</ol>`, '', { ready: (g) => {
    g.querySelectorAll('[data-h]').forEach(b => { b.onclick = async () => { b.disabled = true; try { D[k] = (await desk('version', { id: +b.dataset.h })).data; g.close(); STB.forget(); draw(); toast(t('sif_hist_ok')); } catch (e) { b.disabled = false; toast(oops(e), 'err'); } }; });
  } });
}

/* ---------- bell times ---------- */
function drawBells(box) {
  box.innerHTML = `<div class="stm-two"><section class="snw-box"><h2>${ic('bell', 20)} ${esc(t('stm_b_h'))}</h2><p class="snw-hint">${esc(t('stm_b_p'))}</p>
      <label class="snw-sw stm-shift"><input type="checkbox" id="bShift"${SHIFT ? ' checked' : ''}><span><b>${esc(t('stm_b_shift'))}</b><small>${esc(t('stm_b_shift_h'))}</small></span></label><ol class="stm-bells" id="bl"></ol>
      <p class="stm-row">${btn('bAdd', 'stm_b_add', 'ghost sm', 'plus')}${btn('bDel', 'stm_b_del', 'ghost sm', 'x')}</p></section>
    <aside class="snw-box stm-side"><h2>${esc(t('stm_b_day'))}</h2><div id="bDay"></div></aside></div>`;
  $('bShift').onchange = (e) => { SHIFT = e.target.checked; };
  $('bAdd').onclick = () => { const l = D.bells.list, z = mins(l.at(-1)[1]) + 5; l.push([hhmm(z), hhmm(z + 45)]); rows(); };
  $('bDel').onclick = () => { D.bells.list.pop(); rows(); };
  const used = STB.maxLesson();
  const rows = () => {
    const l = D.bells.list;
    $('bl').innerHTML = l.map(([a, b], i) => `<li><b>${i + 1}</b><input type="time" data-i="${i}" data-j="0" value="${a}" aria-label="${esc(tf('stm_b_from', { n: i + 1 }))}"><i>–</i><input type="time" data-i="${i}" data-j="1" value="${b}" aria-label="${esc(tf('stm_b_to', { n: i + 1 }))}"><small></small></li>`).join('');
    $('bAdd').hidden = l.length >= 10; $('bDel').hidden = l.length <= Math.max(4, used);
    $('bl').querySelectorAll('input').forEach(x => { x.onchange = () => {
      const i = +x.dataset.i, j = +x.dataset.j; if (!x.value) { x.value = l[i][j]; return; }
      const n = mins(x.value) - mins(l[i][j]); l[i][j] = x.value;
      if (SHIFT) { const f = (s) => hhmm(Math.min(Math.max(mins(s) + n, 0), 1439)); if (!j) l[i][1] = f(l[i][1]); for (let q = i + 1; q < l.length; q++) l[q] = l[q].map(f); }
      const at = `[data-i="${i}"][data-j="${j}"]`; rows(); $('bl').querySelector(at).focus();
    }; });
    marks();
  };
  const marks = () => {
    const l = D.bells.list; $('bl').querySelectorAll('li').forEach((li, i) => {
      const [a, b] = l[i].map(mins), prev = i ? mins(l[i - 1][1]) : 0, bad = b <= a || a < prev; li.classList.toggle('bad', bad);
      li.querySelector('small').textContent = bad ? t('stm_b_bad') : tf('stm_min', { n: b - a }) + (i ? ' · ' + tf('stm_b_br', { n: a - prev }) : '');
    });
    const A = mins(l[0][0]), Z = Math.max(mins(l.at(-1)[1]), A + 60), ok = l.every(([a, b], i) => b > a && (!i || a >= l[i - 1][1]));
    $('bDay').innerHTML = !ok ? `<p class="snw-hint">${esc(t('stm_b_bad'))}</p>` : `<div class="stm-day">${l.map(([a, b], i) => { const h = mins(b) - mins(a), g = i < l.length - 1 ? mins(l[i + 1][0]) - mins(b) : 0; return `<div class="l" style="--h:${h}"><b>${i + 1}</b><span>${a.replace(/^0/, '')} – ${b.replace(/^0/, '')}</span></div>${g ? `<div class="g${g >= 20 ? ' big' : ''}" style="--h:${g}"><span>${esc(tf(g >= 20 ? 'stm_b_long' : 'stm_min', { n: g }))}</span></div>` : ''}`; }).join('')}</div><p class="snw-hint">${esc(tf('stm_b_sum', { a: l[0][0].replace(/^0/, ''), b: l.at(-1)[1], n: Math.floor((Z - A) / 60), m: (Z - A) % 60 }))}</p>`;
    touched();
  };
  rows();
}

/* ---------- school calendar ---------- */
// days off that can be chosen: the same keys and names as OFF in _src/schoolcal.py and tc_clean() of sql/212 (change all three)
const OFF = {
  teachers: ['Muǵallimler hám ustazlar kúni', 'Teachers’ and Mentors’ Day', 'O‘qituvchi va murabbiylar kuni', 'День учителей и наставников'], constitution: ['Konstituciya kúni', 'Constitution Day', 'Konstitutsiya kuni', 'День Конституции'],
  ny_extra: ['Qosımsha dem alıs kúni (Jańa jıl)', 'Extra day off (New Year)', 'Qo‘shimcha dam olish kuni (Yangi yil)', 'Дополнительный выходной (Новый год)'], newyear: ['Jańa jıl', 'New Year', 'Yangi yil', 'Новый год'], ny_off: ['Jańa jıl dem alısı', 'New Year day off', 'Yangi yil dam olish kuni', 'Новогодний выходной'],
  women: ['Xalıqaralıq hayal-qızlar kúni', 'International Women’s Day', 'Xalqaro xotin-qizlar kuni', 'Международный женский день'], navruz: ['Nawrız bayramı', 'Navruz', 'Navro‘z bayrami', 'Навруз'], memory: ['Eske alıw hám húrmet kúni', 'Day of Remembrance and Honour', 'Xotira va qadrlash kuni', 'День памяти и почестей'],
  ramadan: ['Ramazan hayt', 'Ramazan Hayit (Eid al-Fitr)', 'Ramazon hayit', 'Рамазан-хайит'], qurban: ['Qurban hayt', 'Qurban Hayit (Eid al-Adha)', 'Qurbon hayit', 'Курбан-хайит'], independence: ['Ǵárezsizlik kúni', 'Independence Day', 'Mustaqillik kuni', 'День независимости'],
  defenders: ['Watan qorǵawshıları kúni', 'Defenders of the Motherland Day', 'Vatan himoyachilari kuni', 'День защитников Родины'], extra: ['Qosımsha dem alıs kúni', 'Extra day off', 'Qo‘shimcha dam olish kuni', 'Дополнительный выходной']
};
const offName = (x) => x.k ? OFF[x.k][LI()] : x.n?.[LI()] || x.n?.[0] || '…';
const lessonDays = (c, a, b) => { let n = 0; for (let d = a; d <= b; d = plus(d, 1)) if (![0, 6].includes(dow(d)) && !c.off.some(x => x.d === d)) n++; return n; };
const calOk = (c) => c.terms.every(([a, b], i) => isDay(a) && isDay(b) && a < b && (!i || a > c.terms[i - 1][1]));
function drawCal(box) {
  const c = D[C2], y = +c.year.slice(0, 4);
  box.innerHTML = `<div class="stm-pick"><div class="snw-seg"><button type="button" data-c="cal" aria-pressed="${C2 === 'cal'}">${esc(D.cal.year)}</button>${D.cal2 ? `<button type="button" data-c="cal2" aria-pressed="${C2 === 'cal2'}">${esc(D.cal2.year)}</button>` : ''}</div>
      ${D.cal2 ? '' : btn('cNew', 'stm_c_new', 'ghost sm', 'plus')}${C2 === 'cal2' ? btn('cDrop', 'stm_drop_b', 'ghost sm', 'trash') : ''}</div>
    <div id="cRib"></div>
    <div class="stm-two stm-cal"><section class="snw-box"><h2>${ic('calendar', 20)} ${esc(t('stm_terms'))}</h2><p class="snw-hint">${esc(t('stm_terms_h'))}</p><div id="cT"></div></section>
      <section class="snw-box"><h2>${ic('gift', 20)} ${esc(t('stm_off'))}</h2><p class="snw-hint">${esc(t('stm_off_h'))}</p><ul class="stm-off" id="cO"></ul><p class="stm-row">${btn('cAdd', 'stm_off_add', 'ghost sm', 'plus')}</p></section></div>
      <section class="snw-box stm-look"><h2>${ic('eye', 20)} ${esc(t('stm_look'))}</h2><p class="stm-key"><span class="t">${esc(t('stm_k_l'))}</span><span class="h">${esc(t('stm_k_h'))}</span><span class="o">${esc(t('stm_k_o'))}</span></p><div class="stm-ms" id="cM"></div></section>`;
  box.querySelectorAll('[data-c]').forEach(b => { b.onclick = () => go(b.dataset.c); });
  if ($('cNew')) $('cNew').onclick = () => { D.cal2 = nextCal(D.cal); go('cal2'); }; if ($('cDrop')) $('cDrop').onclick = () => drop('cal2');
  const lim = `min="${y}-08-15" max="${y + 1}-08-31"`;
  $('cT').innerHTML = c.terms.map(([a, b], i) => `<div class="stm-term"><b>${esc(tf('stm_term', { n: i + 1 }))}</b><input type="date" ${lim} data-i="${i}" data-j="0" value="${a}" aria-label="${esc(tf('stm_term', { n: i + 1 }) + ': ' + t('stm_first'))}"><i>–</i><input type="date" ${lim} data-i="${i}" data-j="1" value="${b}" aria-label="${esc(tf('stm_term', { n: i + 1 }) + ': ' + t('stm_last'))}"><small></small></div>`).join('');
  $('cT').querySelectorAll('input').forEach(x => { x.onchange = () => { c.terms[x.dataset.i][x.dataset.j] = x.value; show(); }; });
  const offs = (focus) => {
    $('cO').innerHTML = c.off.map((x, i) => `<li data-n="${i}"><input type="date" ${lim} value="${x.d}" aria-label="${esc(t('stm_date'))}"><select aria-label="${esc(t('stm_why'))}">${Object.keys(OFF).map(k => `<option value="${k}"${x.k === k ? ' selected' : ''}>${esc(OFF[k][LI()])}</option>`).join('')}<option value=""${x.k ? '' : ' selected'}>${esc(t('stm_own'))}</option></select><button type="button" class="stm-x" aria-label="${esc(t('stm_del'))}" title="${esc(t('stm_del'))}">${ic('x', 16)}</button>
      ${x.k ? '' : `<div class="stm-four">${LG.map((l, j) => `<label>${esc(t('sif_' + l))}<input maxlength="80" lang="${l}" data-l="${j}" value="${esc(x.n[j] || '')}"></label>`).join('')}</div>`}</li>`).join('') || `<li class="none">${esc(t('stm_off_0'))}</li>`;
    $('cO').querySelectorAll('[data-n]').forEach(li => {
      const x = c.off[+li.dataset.n]; li.querySelector('[type=date]').onchange = (e) => { x.d = e.target.value; show(); };
      li.querySelector('select').onchange = (e) => { if (e.target.value) { x.k = e.target.value; delete x.n; } else { delete x.k; x.n = ['', '', '', '']; } offs(x); show(); };
      li.querySelectorAll('[data-l]').forEach(f => { f.oninput = () => { x.n[+f.dataset.l] = f.value; show(); }; });
      li.querySelector('.stm-x').onclick = () => { c.off.splice(c.off.indexOf(x), 1); offs(); show(); };
      if (x === focus) (li.querySelector('[data-l]') || li.querySelector('select')).focus();
    });
  };
  const add = (d) => { const x = { d, k: 'extra' }; c.off.push(x); c.off.sort((p, q) => p.d < q.d ? -1 : 1); offs(x); show(); };
  $('cAdd').onclick = () => add(today() > c.terms[0][0] && today() < c.terms[3][1] ? today() : c.terms[0][0]);
  const show = () => {
    const ok = calOk(c); ribbon(c, ok);
    $('cT').querySelectorAll('.stm-term').forEach((r, i) => { const [a, b] = c.terms[i], bad = !isDay(a) || !isDay(b) || a >= b || i && a <= c.terms[i - 1][1]; r.classList.toggle('bad', !!bad); r.querySelector('small').textContent = bad ? t('stm_x_terms') : tf('stm_days', { n: lessonDays(c, a, b), w: Math.ceil((gap(a, b) + 1) / 7) }); });
    $('cM').innerHTML = !ok ? `<p class="snw-hint">${esc(t('stm_x_terms'))}</p>` : months(c, y);
    $('cM').querySelectorAll('[data-d]').forEach(b => { b.onclick = () => { const i = c.off.findIndex(x => x.d === b.dataset.d); if (i < 0) add(b.dataset.d); else { const f = $('cO').querySelectorAll('[data-n]')[i]; f.scrollIntoView({ block: 'center' }); f.querySelector('select').focus({ preventScroll: true }); } }; });
    touched();
  };
  offs(); show();
}
// the whole year as one line: terms and holidays in their real length
function ribbon(c, ok) {
  if (!ok) { $('cRib').innerHTML = ''; return; }
  const T = c.terms, A = T[0][0], Z = T[3][1], seg = [], n = T.reduce((s, [a, b]) => s + lessonDays(c, a, b), 0), now = today();
  T.forEach(([a, b], i) => { seg.push(['t', gap(a, b) + 1, tf('stm_term', { n: i + 1 }), `${wday(a)} – ${wday(b)}`]); if (i < 3) { const g = gap(b, T[i + 1][0]) - 1; if (g > 0) seg.push(['h', g, tf('stm_hol', { n: g }), `${wday(plus(b, 1))} – ${wday(plus(T[i + 1][0], -1))}`]); } });
  $('cRib').innerHTML = `<section class="stm-rib"><h2>${esc(tf('stm_yr', { y: c.year }))} <span class="sif-now">${esc(tf('stm_total', { n }))}</span></h2><div class="stm-line">${seg.map(([k, w, a, b]) => `<div class="${k}" style="flex-grow:${w}"><i></i><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join('')}${now >= A && now <= Z ? `<em style="left:${gap(A, now) / gap(A, Z) * 100}%"><span class="sif-vh">${esc(t('sif_l_today'))}</span></em>` : ''}</div><p class="stm-hols">${seg.filter(x => x[0] === 'h').map(x => `<span>${esc(x[3])} <small>${esc(x[2])}</small></span>`).join('')}</p></section>`;
}
function months(c, y) {
  const last = +c.terms[3][1].slice(5, 7), out = [], first = +c.terms[0][0].slice(5, 7);
  for (let m = first; m <= 12 + last; m++) {
    const Y = m > 12 ? y + 1 : y, M = (m - 1) % 12 + 1, p = `${Y}-${String(M).padStart(2, '0')}`, one = p + '-01', n = gap(one, plus(one, 31).slice(0, 7) + '-01'), pad = (dow(one) + 6) % 7; let h = '<i></i>'.repeat(pad);
    for (let d = 1; d <= n; d++) {
      const iso = `${p}-${String(d).padStart(2, '0')}`, w = [0, 6].includes(dow(iso)), off = c.off.find(x => x.d === iso), l = c.terms.some(([a, b]) => a <= iso && iso <= b);
      h += w && !off ? `<i class="w">${d}</i>` : `<button type="button" data-d="${iso}" class="${off ? 'o' : l ? 't' : 'h'}" title="${esc(off ? offName(off) : t(l ? 'stm_k_l' : 'stm_k_h'))}" aria-label="${esc(wday(iso) + ': ' + (off ? offName(off) : t(l ? 'stm_k_l' : 'stm_k_h')))}">${d}</button>`;
    }
    out.push(`<div><h3>${esc(MN[LANG][M - 1])} <small>${Y}</small></h3><div class="stm-m">${[1, 2, 3, 4, 5, 6, 0].map(q => `<u>${esc(WEEKDAYS[LANG][q].slice(0, 2))}</u>`).join('')}${h}</div></div>`);
  }
  return out.join('');
}
// next school year: the same weekdays (52 weeks later); fixed days off move a year, moon holidays and extra days are decided every year
function nextCal(c) {
  const y = +c.year.slice(0, 4) + 1, yr = (d) => (+d.slice(0, 4) + 1) + (d.slice(4) === '-02-29' ? '-02-28' : d.slice(4));
  return { year: `${y}/${y + 1}`, terms: c.terms.map(x => x.map(d => plus(d, 364))), off: c.off.filter(x => x.k && !['ramadan', 'qurban', 'extra', 'ny_extra', 'ny_off'].includes(x.k)).map(x => ({ d: yr(x.d), k: x.k })) };
}
