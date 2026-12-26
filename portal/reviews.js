// Reviews of the school (reviews.html, sql/204 + 213), administrators only: check what visitors wrote on kegeyliqm.uz/reviews/, publish, reply.
// Labels reviews-i18n.js (rvp_), styles orders.css (or-) + reviews.css (rvp-). The page reads no table: everything goes through rv_desk(action, req).
// The reasons for not publishing are fixed (REASONS = the check in sql/204 = the promise on the website): criticism is never one of them.
const $ = (id) => document.getElementById(id);
const TABS = ['new', 'shown', 'hidden'], REASONS = ['spam', 'insult', 'private', 'other', 'twice'], HOME_MIN = 3, HOME_MAX = 3;   // HOME_MIN = MIN in _src/reviews.py; HOME_MAX = the limit in sql/213 (chosen for the home page)
const URL_SITE = 'https://kegeyliqm.uz/reviews/';
let ME = null, ITEMS = [], TAB = 'new', Q = '';
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const key = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f‘’'`ʻʼ]/g, '').replace(/ı/g, 'i');
const when = (d) => new Intl.DateTimeFormat('ru-RU', { timeZone: 'Asia/Tashkent', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }).format(new Date(d)).replace(',', '');
const STAR = 'M12 2.6l2.9 5.9 6.5.95-4.7 4.6 1.1 6.45L12 17.45 6.2 20.5l1.1-6.45-4.7-4.6 6.5-.95z';
const stars = (n) => `<span class="rvp-s" role="img" aria-label="${esc(fill(t('rvp_stars'), { n }))}">${[1, 2, 3, 4, 5].map(k => `<svg viewBox="0 0 24 24"${k <= n ? ' class="on"' : ''}><path d="${STAR}"/></svg>`).join('')}</span>`;
const oops = (e) => e?.rv ? t(TR['rvp_x_' + e.rv] ? 'rvp_x_' + e.rv : 'rvp_x_found') : /rv_desk/.test(e?.message || '') && /PGRST202|find the function/.test((e.code || '') + e.message) ? t('rvp_x_setup') : niceError(e);
async function desk(action, req) {
  const { data, error } = await sb.rpc('rv_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { rv: data.error });
  ITEMS = data.items;
}
async function busy(b, fn) { if (b.disabled) return; b.disabled = true; try { await fn(); } catch (e) { console.warn(e); toast(oops(e), 'err'); if (e.rv === 'found') load(); } if (b.isConnected) b.disabled = false; }

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (ME.profile.role !== 'admin' || !requireFeature('reviews')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('rvp_title', ME.profile);
  load();
})();
async function load() {
  try { await desk('list'); if (!ITEMS.some(x => x.status === 'new') && ITEMS.some(x => x.status === 'shown')) TAB = 'shown'; view(); }
  catch (e) { $('view').innerHTML = `<div class="card">${emptyState('alert', oops(e))}<p class="or-center"><button type="button" class="btn ghost" id="again">${esc(t('rvp_again'))}</button></p></div>`; $('again').onclick = load; }
}

function view() {
  const of = (s) => ITEMS.filter(x => x.status === s), pub = of('shown');
  const avg = pub.length ? (pub.reduce((a, x) => a + x.stars, 0) / pub.length).toFixed(1).replace('.', document.documentElement.lang === 'en' ? '.' : ',') : '–';
  $('view').innerHTML = `<div class="or-head"><div><h1>${esc(t('rvp_title'))}</h1><p class="muted">${esc(t('rvp_sub'))}</p></div>
      <div class="or-acts"><a class="btn ghost" href="${URL_SITE}" target="_blank" rel="noopener">${icon('globe', 17)} ${esc(t('rvp_page'))}</a><button type="button" class="btn" id="vPoster">${icon('download', 17)} ${esc(t('rvp_poster'))}</button></div></div>
    <div class="rvp-tiles" role="group">${TABS.map(s => `<button type="button" class="rvp-tile rvp-t-${s}" data-tab="${s}" aria-pressed="${s === TAB}"><b>${of(s).length}</b><span>${esc(t('rvp_' + s))}</span></button>`).join('')}
      <div class="rvp-tile rvp-t-avg"><b>${avg}</b><span>${esc(t('rvp_avg'))}</span></div></div>
    ${homeLine(pub)}
    ${ITEMS.length > 5 ? `<input type="search" class="rvp-find" id="vQ" placeholder="${esc(t('rvp_find'))}" aria-label="${esc(t('rvp_find'))}" value="${esc(Q)}">` : ''}
    <div class="rvp-l" id="vL" aria-live="polite"></div>`;
  $('view').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => { TAB = b.dataset.tab; view(); $('view').querySelector(`[data-tab=${TAB}]`).focus(); }; });
  if ($('vQ')) $('vQ').oninput = (e) => { Q = e.target.value; draw(); };
  $('vPoster').onclick = poster;
  draw();
}
// one sentence about the home page: what stands there now (x.home is missing while sql/213 is not run)
function homeLine(pub) {
  const on = pub.filter(x => x.home).length, k = on ? 'rvp_home_n' : pub.length < HOME_MIN ? 'rvp_few' : pub.some(x => 'home' in x) ? 'rvp_home_0' : '';
  return k ? `<p class="rvp-few">${esc(fill(t(k), { n: on || HOME_MIN, m: pub.length, x: HOME_MAX }))}</p>` : '';
}
function draw() {
  const q = key(Q.trim()), l = ITEMS.filter(x => x.status === TAB && (!q || key(x.name + ' ' + x.body + ' ' + x.reply).includes(q)));
  $('vL').innerHTML = l.map(card).join('') || `<div class="card">${emptyState(q ? 'search' : 'star', t(q ? 'rvp_none' : 'rvp_e_' + TAB))}</div>`;
  $('vL').querySelectorAll('[data-do]').forEach(b => {
    const x = ITEMS.find(o => o.id === +b.closest('[data-id]').dataset.id);
    b.onclick = { show: () => busy(b, async () => { await desk('show', { id: x.id }); toast(t('rvp_ok_show')); after(); }), home: () => busy(b, async () => { await desk('home', { id: x.id, on: !x.home }); toast(t(x.home ? 'rvp_ok_home0' : 'rvp_ok_home')); after(); $('vL').querySelector(`[data-id="${x.id}"] [data-do=home]`)?.focus(); }), hide: () => hideDlg(x), reply: () => replyDlg(x), del: () => delDlg(x) }[b.dataset.do];
  });
}
const after = () => { view(); };
function card(x) {
  const who = t('rvp_k_' + x.kind) + (x.detail ? ', ' + (x.kind === 'student' ? fill(t('rvp_grade'), { n: x.detail }) : x.detail) : '');
  const act = (d, k, cls, ic) => `<button type="button" class="btn ${cls}" data-do="${d}">${icon(ic, 16)} ${esc(t(k))}</button>`;
  return `<article class="card rvp-c" data-id="${x.id}"><div class="rvp-h">${stars(x.stars)}<b>${esc(x.name)}</b><small>${esc(who)}</small>${x.home ? `<span class="rvp-hm">${icon('home', 14)} ${esc(t('rvp_home_on'))}</span>` : ''}<time>${esc(when(x.at))}</time></div>
    <p class="rvp-b">${esc(x.body)}</p>${x.reply ? `<div class="rvp-r"><b>${esc(t('rvp_reply_l'))}</b><p>${esc(x.reply)}</p></div>` : ''}
    ${x.decided_at ? `<p class="rvp-by">${esc([x.reason && t('rvp_r_' + x.reason), x.decided_by, when(x.decided_at)].filter(Boolean).join(' · '))}</p>` : ''}
    <div class="rvp-a">${x.status !== 'shown' ? act('show', 'rvp_show', '', 'check') : 'home' in x ? act('home', x.home ? 'rvp_home_off' : 'rvp_home', 'ghost', 'home') : ''}${x.status !== 'hidden' ? act('reply', x.reply ? 'rvp_reply_e' : 'rvp_reply', 'ghost', 'reply') : ''}
      ${x.status !== 'hidden' ? act('hide', x.status === 'new' ? 'rvp_hide' : 'rvp_off', 'ghost rvp-last', 'eyeOff') : act('del', 'rvp_del', 'ghost or-red rvp-last', 'trash')}</div></article>`;
}
function dialog(html, onsend) {
  const g = document.createElement('dialog');
  g.innerHTML = `<form novalidate>${html}</form>`; document.body.appendChild(g); g.showModal();
  g.addEventListener('close', () => g.remove()); g.querySelector('[data-x]').onclick = () => g.close();
  g.querySelector('form').onsubmit = (e) => { e.preventDefault(); busy(g.querySelector('[type=submit]'), async () => { if (await onsend(g) === false) return; g.close(); after(); }); };
  return g;
}
const foot = (label, cls = '') => `<div class="or-acts or-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn ${cls}">${esc(label)}</button></div>`;
function hideDlg(x) {
  dialog(`<h2>${esc(t('rvp_why'))}</h2><p class="muted">${esc(t('rvp_why_h'))}</p><fieldset class="rvp-re">${REASONS.map(r => `<label><input type="radio" name="r" value="${r}"> ${esc(t('rvp_r_' + r))}</label>`).join('')}</fieldset>${foot(t(x.status === 'new' ? 'rvp_hide' : 'rvp_off'))}`,
    async (g) => { const r = g.querySelector('[name=r]:checked')?.value; if (!r) { toast(t('rvp_x_reason'), 'err'); return false; } await desk('hide', { id: x.id, reason: r }); toast(t('rvp_ok')); });
}
function replyDlg(x) {
  const g = dialog(`<h2>${esc(t(x.reply ? 'rvp_reply_e' : 'rvp_reply'))}</h2><p class="rvp-b muted">${esc(x.body.length > 220 ? x.body.slice(0, 220) + '…' : x.body)}</p><label for="dR">${esc(t('rvp_reply_l'))}</label><textarea id="dR" rows="5" maxlength="600"></textarea>${x.reply ? `<small class="muted">${esc(t('rvp_reply_h'))}</small>` : ''}${foot(t('save'))}`,
    async () => { await desk('reply', { id: x.id, text: $('dR').value }); toast(t('rvp_ok')); });
  g.querySelector('#dR').value = x.reply; g.querySelector('#dR').focus();
}
function delDlg(x) { dialog(`<h2>${esc(t('rvp_del'))}</h2><p>${esc(t('rvp_del_q'))}</p>${foot(t('rvp_del'), 'or-redb')}`, async () => { await desk('delete', { id: x.id }); toast(t('rvp_ok')); }); }

/* ---------- A4 poster for the school door and parents' meetings: always in Karakalpak, with Uzbek and Russian lines ---------- */
function posterHtml() {
  const five = `<svg viewBox="0 0 24 24"><path d="${STAR}"/></svg>`.repeat(5);
  return `<!DOCTYPE html><html lang="kaa"><head><meta charset="utf-8"><title>Pikirler QR plakat</title><style>@page{size:A4;margin:0}*{box-sizing:border-box;margin:0}
body{width:210mm;height:296mm;padding:20mm 18mm 16mm;font-family:"Inter Tight",Inter,Arial,sans-serif;color:#0e1b24;display:flex;flex-direction:column;align-items:center;text-align:center;-webkit-print-color-adjust:exact;print-color-adjust:exact;border-top:9mm solid #0b5f78}
header{display:flex;align-items:center;gap:5mm;font-size:15pt;font-weight:600;text-align:left}header img{width:20mm;height:20mm}
.s{margin-top:13mm}.s svg{width:15mm;height:15mm;fill:#f2b230;margin:0 .8mm}h1{font-size:38pt;line-height:1.1;margin-top:6mm;text-wrap:balance}.p{font-size:16pt;line-height:1.4;margin-top:4mm;color:#34474f}
.q{margin-top:10mm;padding:6mm;border:1.2mm solid #f2b230;border-radius:7mm}.q svg{display:block;width:78mm;height:78mm}.u{margin-top:5mm;font-size:21pt;font-weight:700;color:#0b5f78}
.o{margin-top:auto;font-size:13pt;line-height:1.55;color:#34474f}</style></head><body>
<header><img src="${location.origin}/logo-512.png" alt=""><span>Kegeyli rayonı<br>qánigelestirilgen mektebi</span></header><div class="s">${five}</div>
<h1>Mektebimiz haqqında pikirińizdi jazıń</h1><p class="p">Telefon kamerasın QR kodqa qaratıń.<br>Akkaunt kerek emes, eki minut jetedi.</p>
<div class="q">${QR.svg(URL_SITE + '#write', { ecl: 'M', border: 1, dark: '#0e1b24' })}</div><p class="u">kegeyliqm.uz/reviews</p>
<p class="o">Maktabimiz haqida fikringizni yozing: telefon kamerasini QR kodga qarating.<br>Оставьте отзыв о нашей школе: наведите камеру телефона на QR-код.</p></body></html>`;
}
function poster() {
  const f = document.createElement('iframe'); f.style.cssText = 'position:fixed;right:0;bottom:0;width:1px;height:1px;border:0;opacity:0'; f.title = t('rvp_poster');
  f.onload = () => { setTimeout(() => { f.contentWindow.focus(); f.contentWindow.print(); }, 250); f.contentWindow.onafterprint = () => setTimeout(() => f.remove(), 500); };
  f.srcdoc = posterHtml(); document.body.appendChild(f);
}
