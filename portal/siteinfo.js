// Contact details and admission dates of the website (siteinfo.html, sql/208): administrators change them here, the website build (_src/infolive.py) puts them on every page.
// The page reads no table: everything goes through si_desk('get' | 'save'). Labels siteinfo-i18n.js (sif_); styles siteinfo.css (sif-) on top of sitenews.css (snw-).
// After saving, the Edge Function storage-monitor (build_site) starts the build; if it cannot, the nightly build (00:05) brings the change.
// "Is it online": the build writes portal/data/site-info.json with the numbers of the versions it used; the page compares them.
const $ = (id) => document.getElementById(id);
const SITE_URL = 'https://kegeyliqm.uz/', LG = ['kaa', 'en', 'uz', 'ru'], SHORT = { kaa: 'QQ', en: 'EN', uz: 'UZ', ru: 'RU' }, SECT = ['contact', 'admission'];
let ME = null, INFO = {}, LOG = [], D = {}, TAB = 'contact', PL = 'kaa', PH = 'b', ONLINE = null, PUSH = {}, SAVING = false, TM = null;

const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const ic = (n, s = 17) => icon(n, s), W = (k) => TR[k][PL];
const copy = (x) => JSON.parse(JSON.stringify(x));
// school time (Tashkent), whatever the clock of this device says
const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Tashkent' }).format(new Date());
const plus = (d, n) => { const x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };   // calendar days only, no clock
const nextYear = (d) => (+d.slice(0, 4) + 1) + (d.slice(4) === '-02-29' ? '-02-28' : d.slice(4));
const gap = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5);
const btn = (id, label, cls = '', i = '') => `<button type="button" class="btn ${cls}" id="${id}">${i ? ic(i) : ''}<span>${esc(t(label))}</span></button>`;
// dates the way the website writes them (schoolcal.fdate)
const MN = { kaa: MONTHS.kaa, uz: MONTHS.uz, en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], ru: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'] };
const wday = (d, l, year) => { const [y, m, n] = d.split('-').map(Number), e = l === 'en' || l === 'ru'; return `${n}${e ? ' ' : '-'}${MN[l][m - 1]}${year ? (e ? ' ' : ', ') + y : ''}`; };
const wspan = (a, b, l, year) => !b || a === b ? wday(a, l, year) : a.slice(0, 7) === b.slice(0, 7) ? `${+a.slice(8)}–${wday(b, l, year)}` : `${wday(a, l)} – ${wday(b, l, year)}`;
const digits = (s) => { const n = String(s || '').replace(/\D/g, ''); return n.length === 9 ? '998' + n : n; };
const phoneTxt = (s) => { const n = digits(s); return /^998\d{9}$/.test(n) ? `+998 ${n.slice(3, 5)} ${n.slice(5, 8)} ${n.slice(8, 10)} ${n.slice(10)}` : String(s || ''); };
const tgName = (s) => String(s || '').trim().replace(/^(https?:\/\/)?(t\.me\/|telegram\.me\/)?@?/, '').replace(/\/+$/, '');
const oops = (e) => e?.si ? t(TR['sif_x_' + e.si] ? 'sif_x_' + e.si : /^tg/.test(e.si) ? 'sif_x_tg' : e.si === 'hot' ? 'sif_x_phone' : /^addr/.test(e.si) ? 'sif_x_addr' : /^(apply|mygov)$/.test(e.si) ? 'sif_x_link' : 'something_wrong')
  : /PGRST202|find the function/.test((e?.code || '') + (e?.message || '')) ? t('sif_x_setup') : niceError(e);

async function desk(action, req) {
  const { data, error } = await sb.rpc('si_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { si: data.error });
  INFO = data.info; LOG = data.log; return data;
}

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (ME.profile.role !== 'admin' || !requireFeature('siteinfo')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user); PL = LG.includes(LANG) ? LANG : 'kaa';
  $('nav').innerHTML = navHtml('sif_title', ME.profile);
  addEventListener('hashchange', () => { const h = location.hash.slice(1); if (SECT.includes(h) && h !== TAB) { TAB = h; draw(); scrollTo(0, 0); } });
  addEventListener('beforeunload', (e) => { if (SECT.some(s => changes(s).length)) { e.preventDefault(); e.returnValue = ''; } });
  if (SECT.includes(location.hash.slice(1))) TAB = location.hash.slice(1);
  load();
})();
async function load() {
  try { await desk('get'); } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState(e.si === 'rights' ? 'lock' : 'alert', oops(e))}${e.si === 'rights' ? '' : `<p class="snw-c">${btn('again', 'sif_again', 'ghost')}</p>`}</div>`;
    if ($('again')) $('again').onclick = load; return;
  }
  SECT.forEach(s => { D[s] = shown(s, INFO[s].data); });
  const a = INFO.admission.data, n = today(); PH = n < a.open ? 'b' : n <= a.close ? 'o' : 'c';
  draw(); look();
}
// what stands in the fields (phones with spaces, one field for the point) and back
function shown(s, d) { d = copy(d); if (s === 'contact') { d.phone = phoneTxt(d.phone); d.hot = phoneTxt(d.hot); d.point = `${d.lat}, ${d.lng}`; delete d.lat; delete d.lng; } delete d.rev; return d; }
function typed(s) {
  const d = copy(D[s]); if (s !== 'contact') return d;
  const p = /^\s*\(?\s*(\d{2}(?:\.\d+)?)\s*[,; ]\s*(\d{2}(?:\.\d+)?)\s*\)?\s*$/.exec(d.point); delete d.point;
  return { ...d, lat: p ? String(+(+p[1]).toFixed(6)) : '', lng: p ? String(+(+p[2]).toFixed(6)) : '' };
}
// [label, before, now] of every field that differs from what is saved
const NAMES = { contact: ['phone', 'email', 'tg', 'tg2', 'hot', 'form', 'addr', 'point', 'map', 'days', 'from', 'to'], admission: ['open', 'close', 'official', 'test', 'test_to', 'result', 'official2', 'apply', 'mygov'] };
const LABEL = { official: 'sif_off1', official2: 'sif_h_test', open: 'sif_l_open', close: 'sif_l_close', from: 'sif_from', to: 'sif_to' };
function changes(s) {
  if (!INFO[s] || !D[s]) return [];
  const was = shown(s, INFO[s].data), now = D[s], out = [], one = (k, a, b, label) => { if (norm(k, a) !== norm(k, b)) out.push([label || t(LABEL[k] || 'sif_' + k), say(k, a), say(k, b), k]); };
  NAMES[s].forEach(k => k === 'addr' ? LG.forEach(l => one(k, was.addr[l], now.addr[l], `${t('sif_h_addr')}, ${t('sif_' + l).toLowerCase()}`)) : one(k, was[k], now[k]));
  return out;
}
const norm = (k, v) => k === 'phone' || k === 'hot' ? digits(v) : k === 'tg' || k === 'tg2' ? tgName(v) : k === 'point' ? String(v).replace(/[\s()]/g, '') : k === 'email' || k === 'form' ? String(v).trim().toLowerCase() : String(v).trim();
const say = (k, v) => typeof v === 'boolean' ? t(v ? 'sif_c_yes' : 'sif_c_no') + ` (${t(v ? 'sif_w_conf' : 'sif_l_exp').replace('.', '').toLowerCase()})` : !String(v).trim() ? t('sif_c_empty') : /^\d{4}-\d\d-\d\d$/.test(v) ? wday(v, LANG, true) : k === 'days' ? t('sif_' + v) : k === 'tg' || k === 'tg2' ? '@' + tgName(v) : String(v).trim();

/* ---------- the page ---------- */
function draw() {
  const adm = TAB === 'admission';
  document.body.classList.add('snw-open'); document.body.classList.remove('snw-seeing');
  $('view').innerHTML = `<header class="snw-top"><div><h1>${esc(t('sif_title'))}</h1><p>${esc(t('sif_sub'))}</p></div></header>
    <div class="snw-bar"><div class="snw-tabs" role="tablist">${SECT.map(s => `<button type="button" role="tab" aria-selected="${s === TAB}" data-tab="${s}">${esc(t('sif_' + s))}<i class="sif-dot"${changes(s).length ? '' : ' hidden'}></i></button>`).join('')}</div>
      <a class="snw-out" href="${SITE_URL}${adm ? 'admission/' : 'contact/'}" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('sif_page'))}</a></div>
    <div class="sif-state" id="state" role="status"></div>
    ${adm ? '<div id="season"></div>' : ''}
    <div class="snw-cols"><form class="snw-form" id="form" novalidate><fieldset>${adm ? admForm() : ctForm()}</fieldset></form>
      <aside class="snw-pv"><div class="snw-pv-h"><h2>${esc(t('sif_pv'))}</h2><div class="snw-seg" id="pl">${LG.map(l => `<button type="button" data-pl="${l}" aria-pressed="${l === PL}" aria-label="${esc(t('sif_' + l))}">${SHORT[l]}</button>`).join('')}</div></div>
        <div class="snw-pv-b" id="pv"></div></aside></div>
    <footer class="snw-foot"><div><span class="sif-n" id="nCh"></span><button type="button" class="btn ghost snw-only-s" id="bSee">${ic('eye')}<span>${esc(t('sif_pv_open'))}</span></button>${btn('bUndo', 'sif_undo', 'ghost')}${btn('bSave', 'sif_save', '', 'check')}</div></footer>`;
  wire(); state(); touched(true);
}
const field = (k, o = {}) => `<div class="${o.cls || ''}"><label for="f_${k}">${esc(t(o.label || 'sif_' + k))}</label>${o.pre ? `<span class="sif-pre"><i>${o.pre}</i>` : ''}<input id="f_${k}" data-k="${k}" type="${o.type || 'text'}" ${o.attr || ''} value="${esc(o.v ?? D[TAB][k])}">${o.pre ? '</span>' : ''}${o.hint ? `<small>${esc(t(o.hint))}</small>` : ''}</div>`;
const sw = (k, a, b) => `<label class="snw-sw"><input type="checkbox" id="f_${k}" data-k="${k}"${D.admission[k] ? ' checked' : ''}><span><b>${esc(t(a))}</b><small>${esc(t(b))}</small></span></label>`;
function ctForm() {
  const d = D.contact;
  return `<section class="snw-box"><h2>${ic('phone', 20)} ${esc(t('sif_h_call'))}</h2><div class="snw-g2 sif-g0">
      ${field('phone', { type: 'tel', attr: 'inputmode="tel" autocomplete="off" maxlength="24"' })}${field('email', { type: 'email', attr: 'autocomplete="off" maxlength="100"' })}
      ${field('tg', { pre: 't.me/', attr: 'autocomplete="off" spellcheck="false" maxlength="80"' })}${field('hot', { type: 'tel', attr: 'inputmode="tel" autocomplete="off" maxlength="24"' })}
      ${field('tg2', { pre: 't.me/', attr: 'autocomplete="off" spellcheck="false" maxlength="80"', hint: 'sif_tg2_h' })}${field('form', { attr: 'autocomplete="off" spellcheck="false" maxlength="40"', hint: 'sif_form_h' })}</div></section>
    <section class="snw-box"><h2>${ic('pin', 20)} ${esc(t('sif_h_addr'))}</h2><p class="snw-hint">${esc(t('sif_addr_h'))}</p><div class="sif-addr">${LG.map(l => `<label for="f_addr_${l}">${esc(t('sif_' + l))}</label><input id="f_addr_${l}" data-a="${l}" maxlength="160" lang="${l}" value="${esc(d.addr[l])}">`).join('')}</div></section>
    <section class="snw-box"><h2>${ic('compass', 20)} ${esc(t('sif_h_map'))}</h2>${field('point', { attr: 'inputmode="decimal" autocomplete="off" maxlength="60"', hint: 'sif_point_h' })}
      <p class="sif-here">${btn('bHere', 'sif_here', 'ghost sm', 'pin')}</p>${field('map', { type: 'url', attr: 'autocomplete="off" maxlength="300" placeholder="https://maps.app.goo.gl/…"', hint: 'sif_map_h' })}</section>
    <section class="snw-box"><h2>${ic('clock', 20)} ${esc(t('sif_h_hours'))}</h2><div class="snw-kinds" role="radiogroup" aria-label="${esc(t('sif_days'))}">${['sat', 'fri'].map(k => `<label style="--c:var(--teal)"><input type="radio" name="days" value="${k}"${d.days === k ? ' checked' : ''}><span>${esc(t('sif_' + k))}</span></label>`).join('')}</div>
      <div class="snw-g2">${field('from', { type: 'time' })}${field('to', { type: 'time' })}</div></section>`;
}
function admForm() {
  const min = 'min="2026-01-01"';
  return `<section class="snw-box"><h2>${ic('send', 20)} ${esc(t('sif_h_apply'))}</h2><div class="snw-g2 sif-g0">${field('open', { type: 'date', attr: min })}${field('close', { type: 'date', attr: min })}</div>
      <p class="sif-long" id="long"></p>${sw('official', 'sif_off1', 'sif_off1_h')}</section>
    <section class="snw-box"><h2>${ic('edit', 20)} ${esc(t('sif_h_test'))}</h2><p class="snw-hint">${esc(t('sif_test_none'))}</p><div class="snw-g2 sif-g0">${field('test', { type: 'date', attr: min })}${field('test_to', { type: 'date', attr: min })}${field('result', { type: 'date', attr: min })}</div>
      <p class="sif-here">${btn('bClr', 'sif_clear', 'ghost sm', 'x')}</p>${sw('official2', 'sif_off1', 'sif_off1_h')}</section>
    <section class="snw-box"><h2>${ic('globe', 20)} ${esc(t('sif_h_links'))}</h2><p class="snw-hint">${esc(t('sif_links_h'))}</p><div class="snw-g2 sif-g0">${field('apply', { type: 'url', attr: 'autocomplete="off" maxlength="200"' })}${field('mygov', { type: 'url', attr: 'autocomplete="off" maxlength="200"' })}</div></section>`;
}
function wire() {
  const f = $('form'), d = D[TAB];
  f.onsubmit = (e) => e.preventDefault();
  $('view').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => { TAB = b.dataset.tab; history.replaceState(null, '', '#' + TAB); draw(); $('view').querySelector(`[data-tab=${TAB}]`).focus(); }; });
  f.querySelectorAll('[data-k]').forEach(i => {
    i.oninput = () => { d[i.dataset.k] = i.type === 'checkbox' ? i.checked : i.value; i.removeAttribute('aria-invalid'); touched(); };
    if (i.type === 'tel') i.onblur = () => { i.value = d[i.dataset.k] = phoneTxt(i.value); };
    if (/^tg/.test(i.dataset.k)) i.onblur = () => { i.value = d[i.dataset.k] = tgName(i.value); touched(); };
  });
  f.querySelectorAll('[data-a]').forEach(i => { i.oninput = () => { d.addr[i.dataset.a] = i.value; i.removeAttribute('aria-invalid'); if (PL !== i.dataset.a) { PL = i.dataset.a; flags(); } touched(); }; });
  f.querySelectorAll('[name=days]').forEach(i => { i.onchange = () => { d.days = i.value; touched(); }; });
  $('pl').onclick = (e) => { const b = e.target.closest('[data-pl]'); if (b) { PL = b.dataset.pl; flags(); preview(); } };
  $('pv').onclick = (e) => { const b = e.target.closest('[data-ph]'); if (b) { PH = b.dataset.ph; preview(); $('pv').querySelector(`[data-ph=${PH}]`).focus(); } };
  $('bSee').onclick = () => { const s = document.body.classList.toggle('snw-seeing'); $('bSee').querySelector('span').textContent = t(s ? 'sif_pv_edit' : 'sif_pv_open'); preview(); scrollTo(0, 0); };
  $('bUndo').onclick = () => { D[TAB] = shown(TAB, INFO[TAB].data); draw(); };
  $('bSave').onclick = save;
  if ($('bClr')) $('bClr').onclick = () => { Object.assign(d, { test: '', test_to: '', result: '', official2: false }); draw(); };
  if ($('bHere')) $('bHere').onclick = () => navigator.geolocation ? navigator.geolocation.getCurrentPosition(
    (g) => { $('f_point').value = d.point = `${g.coords.latitude.toFixed(6)}, ${g.coords.longitude.toFixed(6)}`; touched(); toast(t('sif_here_ok')); }, () => toast(t('sif_here_no'), 'err'), { enableHighAccuracy: true, timeout: 15000 }) : toast(t('sif_here_no'), 'err');
}
const flags = () => $('pl').querySelectorAll('[data-pl]').forEach(b => b.setAttribute('aria-pressed', b.dataset.pl === PL));
function touched(first) {
  const n = changes(TAB).length;
  $('nCh').textContent = n ? fill(t('sif_n'), { n }) : t('sif_same'); $('nCh').classList.toggle('on', !!n);
  $('bSave').disabled = !n || SAVING; $('bUndo').hidden = !n;
  $('view').querySelector(`[data-tab=${TAB}] .sif-dot`).hidden = !n;
  if (TAB === 'admission') { season(); const d = D.admission; $('long').textContent = d.open && d.close && d.close > d.open ? fill(t('sif_long'), { n: gap(d.open, d.close) + 1 }) : ''; $('f_official2').disabled = !(d.test || d.result); $('bClr').hidden = !(d.test || d.test_to || d.result); }
  if (!first || $('pv')) preview();
}

/* ---------- the year of admission as one line ---------- */
function season() {
  const d = D.admission, now = today(), ok = /^\d{4}-\d\d-\d\d$/, x = [];
  if (!ok.test(d.open) || !ok.test(d.close) || d.close <= d.open) { $('season').innerHTML = ''; return; }
  const y = d.close.slice(0, 4), st = now < d.open ? 'before' : now <= d.close ? 'now' : 'wait';
  x.push(['strip', plus(d.open, -30), '', 1], ['open', d.open, '', d.official], ['close', d.close, '', d.official], ['test', d.test, d.test_to, d.official2], ['result', d.result, '', d.official2]);
  const known = x.filter(i => i[1]), end = known.map(i => i[2] || i[1]).sort().pop(), over = now > plus(end, end === d.close ? 60 : 14);
  const next = x.find(i => i[1] && i[1] > now)?.[0];
  $('season').innerHTML = `${over && !changes('admission').length ? `<div class="snw-say sif-over">${ic('calendar', 20)}<p><b>${esc(fill(t('sif_next'), { y }))}</b>${esc(t('sif_next_h'))}</p>${btn('bNext', 'sif_next_b', '', 'arrowRight')}</div>` : ''}
    <section class="sif-line"><h2>${esc(fill(t('sif_w_adm'), { y }))} <span class="sif-now sif-now-${st}">${esc(fill(t('sif_l_' + st), { n: gap(now, st === 'before' ? d.open : d.close) }))}</span></h2>
      <ol>${x.map(([k, a, b, o]) => `<li class="${!a ? 'no' : (b || a) < now ? 'done' : k === next ? 'next' : ''}"><i></i><b>${esc(a ? wspan(a, b, LANG) : t('sif_l_unknown'))}</b><span>${esc(t('sif_l_' + k))}</span>${a && !o ? `<em>${esc(t('sif_l_exp'))}</em>` : ''}</li>`).join('')}</ol></section>`;
  if ($('bNext')) $('bNext').onclick = () => { Object.assign(d, { open: nextYear(d.open), close: nextYear(d.close), official: false, test: '', test_to: '', result: '', official2: false }); PH = 'b'; draw(); };
}

/* ---------- how it will look: the same shapes and colours as the website (.sfcontact, .ctq, .ast, .admcd, .hp-steps) ---------- */
const li = (i, x, k) => `<li class="${CH.has(k) ? 'new' : ''}">${ic(i, 17)}<span>${esc(x)}</span></li>`;
let CH = new Set(), MAPS = '';
function preview() {
  if (!$('pv')) return; CH = new Set(changes(TAB).map(c => c[3]));
  if (TAB === 'contact') {
    const d = D.contact, p = typed('contact'), h = fill(W('sif_w_hours'), { d: W('sif_w_' + d.days), h: `${d.from}–${d.to}` }), src = p.lat ? `https://maps.google.com/maps?q=${p.lat},${p.lng}&z=16&hl=${PL === 'kaa' ? 'uz' : PL}&output=embed` : '';
    const q = [['phone', W('sif_w_call'), phoneTxt(d.phone), 'phone'], ['send', 'Telegram', '@' + tgName(d.tg), 'tg'], ['mail', W('sif_w_mail'), d.email.trim(), 'email'], ['pin', W('sif_w_map'), '', 'map']];
    // the map is loaded again only when the point changes
    if (!$('pvA')) $('pv').innerHTML = `<div id="pvA"></div><div class="sif-map" id="pvM"></div>`;
    $('pvA').innerHTML = `<p class="sif-cap">${esc(t('sif_pv_foot'))}</p><div class="sif-foot"><h4>${esc(W('sif_w_contact'))}</h4><ul>${li('pin', d.addr[PL], 'addr')}${li('phone', phoneTxt(d.phone), 'phone')}${li('mail', d.email.trim(), 'email')}${li('clock', h, CH.has('days') ? 'days' : CH.has('from') ? 'from' : 'to')}</ul></div>
      <p class="sif-cap">${esc(t('sif_pv_ct'))}</p><div class="sif-q">${q.map(([i, a, b, k]) => `<div class="${CH.has(k) ? 'new' : ''}">${ic(i, 20)}<b>${esc(a)}</b><small>${esc(b)}</small></div>`).join('')}</div>`;
    if (src !== MAPS || !$('pvM').firstChild) { MAPS = src; clearTimeout(TM); TM = setTimeout(() => { if ($('pvM')) $('pvM').innerHTML = src ? `<iframe title="${esc(t('sif_h_map'))}" src="${esc(src)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>` : `<p>${esc(t('sif_x_point'))}</p>`; }, 500); }
    return;
  }
  const d = D.admission, ok = /^\d{4}-\d\d-\d\d$/; if (!ok.test(d.open) || !ok.test(d.close) || d.close <= d.open) { $('pv').innerHTML = `<div class="card">${emptyState('calendar', t('sif_x_order'))}</div>`; return; }
  const y = d.close.slice(0, 4), now = today(), star = (o) => o ? '' : ' *', two = [];
  if (d.test) two.push([W('sif_l_test'), wspan(d.test, d.test_to, PL, true), d.official2]); if (d.result) two.push([W('sif_l_result'), wday(d.result, PL, true), d.official2]);
  const exp = !d.official || two.some(x => !x[2]), n = PH === 'b' ? Math.max(gap(now, d.open), 0) : PH === 'o' ? (now >= d.open && now <= d.close ? gap(now, d.close) : gap(d.open, d.close)) : 0, unit = (v, k) => `<div><b>${v}</b><small>${esc(W('sif_w_' + k))}</small></div>`;
  const strip = PH === 'c' ? '' : `<div class="sif-strip"><i></i><p><b>${esc(fill(W('sif_w_adm'), { y }))}:</b> ${esc(PH === 'b' ? fill(W('sif_w_sb'), { d: wspan(d.open, d.close, PL, true).replace(/^(\d+)–/, (m, a) => a + '–') }) : fill(W('sif_w_so'), { d: wday(d.close, PL) }))}${PH === 'b' && !d.official ? ` (${esc(W('sif_l_exp'))})` : ''}</p></div>`;
  const steps = [[W('sif_w_s1'), `${wday(d.open, PL)} – ${wday(d.close, PL)}`, d.official], [W('sif_w_s2'), d.test ? wspan(d.test, d.test_to, PL, true) : W('sif_w_s2d'), d.test && d.official2], [W('sif_w_s3'), d.result ? wday(d.result, PL, true) : W('sif_w_s3d'), d.result && d.official2]];
  $('pv').innerHTML = `<div class="snw-seg sif-ph" role="group">${['b', 'o', 'c'].map(k => `<button type="button" data-ph="${k}" aria-pressed="${k === PH}">${esc(t('sif_p_' + k))}</button>`).join('')}</div>
    ${strip ? `<p class="sif-cap">${esc(t('sif_pv_strip'))}${PH === 'b' && now < plus(d.open, -30) ? ` · ${esc(fill(t('sif_pv_strip0'), { d: wday(plus(d.open, -30), LANG) }))}` : ''}</p>${strip}` : ''}
    <p class="sif-cap">${esc(t('sif_pv_adm'))}</p><div class="sif-adm"><span>${esc(fill(W('sif_w_adm'), { y }))}</span>${PH === 'o' ? `<h3>${esc(W('sif_w_open'))}</h3>` : ''}
      ${PH === 'c' ? `<p>${esc(fill(W('sif_w_closed'), { y }))} ${esc(two.length ? '' : W('sif_w_usual'))}</p>` : `<p>${esc(W(PH === 'o' ? 'sif_w_left' : 'sif_w_before'))}</p><div class="sif-u">${unit(n, 'd')}${unit('08', 'h')}${unit('30', 'm')}</div>`}
      <p><b>${esc(W('sif_w_dates'))}:</b> ${esc(wday(d.open, PL) + ' – ' + wday(d.close, PL, true) + star(d.official))}</p>${two.map(x => `<p><b>${esc(x[0])}:</b> ${esc(x[1] + star(x[2]))}</p>`).join('')}
      <small>${esc(exp ? '* ' + W('sif_w_exp') : W('sif_w_conf'))}</small><div class="sif-b">${PH === 'c' ? '' : `<em>${esc(W('sif_w_apply'))} →</em>`}<em>${esc(W('sif_w_how'))} →</em></div></div>
    <p class="sif-cap">${esc(t('sif_pv_home'))}</p><div class="sif-steps"><h3>${esc(fill(W('sif_w_steps'), { y }))}</h3><ol>${steps.map(([a, b, o]) => `<li><b>${esc(a)}</b><span>${esc(b)}${o ? '' : '<sup>*</sup>'}</span></li>`).join('')}</ol></div>`;
}

/* ---------- is it online ---------- */
async function look() {
  try { const r = await fetch('/portal/data/site-info.json?t=' + Date.now(), { cache: 'no-store' }); ONLINE = r.ok ? await r.json() : null; } catch { ONLINE = null; }
  state();
}
const isOn = (s) => ONLINE?.[s]?.rev === INFO[s].rev;
function state() {
  if (!$('state') || !INFO[TAB]) return;
  const x = INFO[TAB], on = isOn(TAB), p = PUSH[TAB], k = on ? 'on' : p === 'go' ? 'going' : p === 'night' ? 'night' : ONLINE ? 'old' : '';
  $('state').innerHTML = `${k ? `<span class="sif-st sif-st-${k}">${ic(on ? 'check' : k === 'going' ? 'globe' : 'clock', 16)} ${esc(t('sif_' + k))}</span>${k === 'old' ? `<button type="button" class="snw-ln" id="bPush">${esc(t('sif_send'))}</button>` : ''}` : ''}
    <span class="sif-by">${esc(x.by ? fill(t('sif_last'), { d: fmtDateTime(x.at), x: x.by }) : t('sif_first'))}</span><button type="button" class="snw-ln" id="bHist">${esc(t('sif_hist'))}</button>`;
  $('bHist').onclick = histDlg; if ($('bPush')) $('bPush').onclick = async (e) => { e.target.disabled = true; await push([TAB]); };
}
let WT = null;
async function push(list) {
  const ok = await buildSite(); list.forEach(s => { PUSH[s] = ok ? 'go' : 'night'; }); state();
  if (ok) watch(0); return ok;
}
// looks every 30 seconds, for 12 minutes at most
function watch(n) {
  clearTimeout(WT); if (n > 24) { SECT.forEach(s => { if (PUSH[s] === 'go' && !isOn(s)) delete PUSH[s]; }); return state(); }
  WT = setTimeout(async () => { const was = SECT.filter(s => PUSH[s] === 'go' && !isOn(s)); await look(); if (was.length && was.every(isOn)) { was.forEach(s => { delete PUSH[s]; }); return toast(t('sif_online')); } if (was.length) watch(n + 1); }, 30000);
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
function wrong(w) {
  document.body.classList.remove('snw-seeing'); $('bSee').querySelector('span').textContent = t('sif_pv_open');
  const el = $('f_' + ({ order: 'close', hours: 'to', date: ['open', 'close', 'test', 'test_to', 'result'].find(k => D.admission[k] && !/^20\d\d-\d\d-\d\d$/.test(D.admission[k])) || (D.admission.open ? 'close' : 'open') }[w] || w));
  if (el) { el.setAttribute('aria-invalid', 'true'); el.focus({ preventScroll: true }); el.scrollIntoView({ block: 'center' }); }
}
async function save() {
  const s = TAB, c = changes(s); if (!c.length || SAVING) return;
  const paper = s === 'contact' ? c.some(x => /^(phone|email|tg|addr|map|point|days|from|to|hot)$/.test(x[3])) && 'sif_c_paper1' : c.some(x => /^(open|close)$/.test(x[3])) && 'sif_c_paper2';
  const yes = await sheet(`<h2>${esc(t('sif_c_h'))}</h2><dl class="sif-diff">${c.map(([a, b, n]) => `<div><dt>${esc(a)}</dt><dd><del><span class="sif-vh">${esc(t('sif_c_was'))}: </span>${esc(b)}</del><ins><span class="sif-vh">${esc(t('sif_c_now'))}: </span>${esc(n)}</ins></dd></div>`).join('')}</dl>${paper ? `<p class="sif-paper">${ic('alert', 18)}<span>${esc(t(paper))}</span></p>` : ''}`, t('sif_save'));
  if (!yes) return;
  SAVING = true; $('bSave').disabled = true;
  try {
    await desk('save', { section: s, rev: INFO[s].rev, data: typed(s) });
    SAVING = false; D[s] = shown(s, INFO[s].data); draw(); scrollTo(0, 0);
    toast(t((await push([s])) ? 'sif_ok_5' : 'sif_ok_n'));
  } catch (e) { console.warn(e); SAVING = false; $('bSave').disabled = false; toast(oops(e), 'err'); if (e.si) wrong(e.si); }
}

/* ---------- windows ---------- */
function sheet(html, ok, o = {}) {
  return new Promise((res) => {
    const g = document.createElement('dialog'); g.className = 'snw-dlg sif-dlg'; let v = false;
    g.innerHTML = `<form novalidate>${html}<div class="snw-end"><button type="button" class="btn ghost" data-x>${esc(ok ? t('cancel') : t('sif_close_b'))}</button>${ok ? `<button type="submit" class="btn">${esc(ok)}</button>` : ''}</div></form>`;
    document.body.appendChild(g); g.showModal(); g.addEventListener('close', () => { g.remove(); res(v); });
    g.querySelector('[data-x]').onclick = () => g.close();
    g.querySelector('form').onsubmit = (e) => { e.preventDefault(); v = true; g.close(); };
    o.ready?.(g);
  });
}
function histDlg() {
  const s = TAB, l = LOG.filter(x => x.section === s);
  sheet(`<h2>${esc(t('sif_hist'))}</h2><p class="snw-hint">${esc(t('sif_hist_h'))}</p><ol class="snw-hist">${l.map((x, i) => `<li><span><b>${esc(x.by || t('sif_hist_0'))}</b><small>${esc(fmtDateTime(x.at))} · ${esc(s === 'contact' ? [phoneTxt(x.data.phone), x.data.email].join(' · ') : wday(x.data.open, LANG) + ' – ' + wday(x.data.close, LANG, true))}</small></span>${i ? `<button type="button" class="btn ghost sm" data-h="${i}">${esc(t('sif_hist_use'))}</button>` : `<em class="sif-cur">${esc(t('sif_hist_now'))}</em>`}</li>`).join('')}</ol>`, '', { ready: (g) => {
    g.querySelectorAll('[data-h]').forEach(b => { b.onclick = () => { D[s] = shown(s, l[+b.dataset.h].data); g.close(); draw(); toast(t('sif_hist_ok')); }; });
  } });
}
