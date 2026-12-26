// News and announcements of the website (sitenews.html, sql/207): write, add photos, see how it will look, publish.
// Administrators publish; staff named under "Who can write" send for approval. The page reads no table: everything goes through sn_desk(action, req).
// Labels sitenews-i18n.js (snw_), styles sitenews.css (snw-). The website: _src/newslive.py (news, made by the build) and _src/ann.py (announcements, read live).
// After publishing, the Edge Function storage-monitor (build_site) starts the website build; if it cannot, the nightly build (00:05) brings the change.
const $ = (id) => document.getElementById(id);
const SITE_URL = 'https://kegeyliqm.uz/', LG = ['kaa', 'en', 'uz', 'ru'], SHORT = { kaa: 'QQ', en: 'EN', uz: 'UZ', ru: 'RU' };
const TAGS = { event: ['#2a7fd1', 'calendar'], result: ['#d97706', 'award'], project: ['#7c3aed', 'star'], announce: ['#0b7a8f', 'megaphone'] };   // colours = TAGCOL in _src/news.py
const LOOKS = { info: ['#0b7a8f', 'help'], event: ['#7c3aed', 'calendar'], exam: ['#b45309', 'edit'], urgent: ['#c62828', 'alert'] };           // = KIND in _src/ann.py
const MAX_PH = 20;
let ME = null, ADM = false, ITEMS = [], TAB = 'news', F = 'all', Q = '', E = null, UP = 0, SAVING = false;

const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const key = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f‘’'`ʻʼ]/g, '').replace(/ı/g, 'i');
// school time (Tashkent, UTC+5 all year), whatever the clock of this device says: "2026-12-28 08:00"
const tk = (d = new Date()) => { const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Tashkent', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(d).map(x => [x.type, x.value])); return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute}`; };
const today = (n = 0) => tk(new Date(Date.now() + n * 864e5)).slice(0, 10);
const day = (d) => fmtDate(String(d).slice(0, 10));
const dayTime = (s) => `${day(s)}, ${String(s).slice(11, 16)}`;
const any = (o) => o?.[LANG] || o?.kaa || LG.map(l => o?.[l]).find(Boolean) || '';
const ic = (n, s = 17) => icon(n, s);
const btn = (id, label, cls = '', i = '') => `<button type="button" class="btn ${cls}" id="${id}">${i ? ic(i) : ''}<span>${esc(t(label))}</span></button>`;
const oops = (e) => e?.sn ? t(TR['snw_x_' + e.sn] ? 'snw_x_' + e.sn : 'something_wrong') : /PGRST202|find the function/.test((e?.code || '') + (e?.message || '')) ? t('snw_x_setup') : niceError(e);
async function desk(action, req) {
  const { data, error } = await sb.rpc('sn_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { sn: data.error });
  if (data.items) { ITEMS = data.items; ADM = data.admin; }
  return data;
}

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (!isStaff(ME.profile) || !requireFeature('sitenews')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('snw_title', ME.profile);
  $('picIn').onchange = (e) => { addPhotos([...e.target.files]); e.target.value = ''; };
  addEventListener('hashchange', route);
  addEventListener('beforeunload', (e) => { if (E?.dirty) { e.preventDefault(); e.returnValue = ''; } });
  await load();
})();
async function load() {
  try { await desk('list'); } catch (e) { return broken(e); }
  route();
}
function broken(e) {
  $('view').innerHTML = `<div class="card">${emptyState(e.sn === 'rights' ? 'lock' : 'alert', oops(e))}${e.sn === 'rights' ? '' : `<p class="snw-c">${btn('again', 'snw_again', 'ghost')}</p>`}</div>`;
  if ($('again')) $('again').onclick = load;
}
let LAST = '';
async function route() {
  const h = location.hash.slice(1);
  if (h === LAST && E) return;
  if (E?.dirty && !(await ask(t('snw_leave')))) { history.replaceState(null, '', '#' + LAST); return; }
  if (E?.dirty) forget(E);
  LAST = h; E = null; document.body.classList.remove('snw-open', 'snw-seeing');
  const m = /^i(\d+)$/.exec(h);
  if (m) return openItem(+m[1]);
  if (h === 'new-news' || h === 'new-notice') return editor(fresh(h.slice(4)));
  if (h === 'notices' || h === 'news') TAB = h === 'notices' ? 'notice' : 'news';
  list(); scrollTo(0, 0);
}
const go = (h) => { if (location.hash === '#' + h) { LAST = ''; route(); } else location.hash = h; };

/* ---------- the list ---------- */
const nowS = () => tk();
const phase = (x) => x.status !== 'shown' ? x.status : x.kind === 'news' ? (x.date > today() ? 'later' : 'shown') : x.starts > nowS() ? 'soon' : x.ends <= nowS() ? 'ended' : 'shown';
const stText = (x) => { const p = phase(x); return p === 'later' ? fill(t('snw_s_later'), { d: day(x.date) }) : p === 'soon' ? fill(t('snw_s_soon'), { d: dayTime(x.starts) }) : t('snw_s_' + p); };
const badge = (x) => `<span class="snw-st snw-st-${phase(x)}">${esc(stText(x))}</span>`;
const langs = (l) => `<span class="snw-lg" aria-hidden="true">${LG.map(k => `<i class="${(l || []).includes(k) ? 'on' : ''}">${SHORT[k]}</i>`).join('')}</span>`;
const mark = (x, size = 20) => x.kind === 'news' && x.photo ? `<img src="${esc(x.photo.t)}" alt="" loading="lazy" style="object-position:50% ${+x.photo.y || 50}%">`
  : (([c, i]) => `<span class="snw-ic" style="--c:${c}">${ic(i, size)}</span>`)(x.kind === 'news' ? TAGS[x.tag] || TAGS.event : LOOKS[x.look] || LOOKS.info);
const pageOf = (x) => x.kind === 'news' ? SITE_URL + 'news/' + x.slug + '/' : SITE_URL + 'announcements/#n' + x.id;

function list() {
  const of = ITEMS.filter(x => x.kind === TAB), wait = ADM ? ITEMS.filter(x => x.status === 'waiting') : [];
  const is = { all: () => true, shown: x => x.status === 'shown', work: x => ['draft', 'waiting', 'returned'].includes(x.status), hidden: x => x.status === 'hidden' };
  $('view').innerHTML = `<header class="snw-top"><div><h1>${esc(t('snw_title'))}</h1><p>${esc(t('snw_sub'))}</p></div>${ADM ? btn('bPeople', 'snw_people', 'ghost', 'users') : ''}</header>
    <div class="snw-make">
      <a class="snw-new" href="#new-news"><span class="snw-new-i">${ic('edit', 24)}</span><b>${esc(t('snw_write_news'))}</b></a>
      <a class="snw-new snw-new-2" href="#new-notice"><span class="snw-new-i">${ic('megaphone', 24)}</span><b>${esc(t('snw_write_notice'))}</b></a></div>
    ${wait.length ? `<section class="snw-wait"><h2>${esc(t('snw_wait_h'))} <b>${wait.length}</b></h2>${wait.map(x => `<a href="#i${x.id}">${mark(x)}<span><b>${esc(any(x.title))}</b><small>${esc([x.author, day(x.updated_at)].join(' · '))}</small></span><em>${esc(t('snw_wait_open'))} ${ic('chevRight', 16)}</em></a>`).join('')}</section>` : ''}
    <div class="snw-bar"><div class="snw-tabs" role="tablist">${['news', 'notice'].map(k => `<button type="button" role="tab" aria-selected="${k === TAB}" data-tab="${k}">${esc(t(k === 'news' ? 'snw_news' : 'snw_notices'))} <b>${ITEMS.filter(x => x.kind === k).length}</b></button>`).join('')}</div>
      <a class="snw-out" href="${SITE_URL}${TAB === 'news' ? 'news/' : 'announcements/'}" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('snw_page'))}</a></div>
    ${of.length ? `<div class="snw-tools"><input type="search" id="q" placeholder="${esc(t('snw_find'))}" aria-label="${esc(t('snw_find'))}" value="${esc(Q)}">
      <div class="snw-fs">${Object.keys(is).map(k => [k, of.filter(is[k]).length]).filter(([k, n]) => k === 'all' || n).map(([k, n]) => `<button type="button" class="chip${k === F ? ' on' : ''}" data-f="${k}" aria-pressed="${k === F}">${esc(t('snw_f_' + k))} ${n}</button>`).join('')}</div></div>` : ''}
    <div class="snw-list" id="rows"></div>${TAB === 'news' ? `<p class="snw-old">${esc(t('snw_old'))}</p>` : ''}`;
  const draw = () => {
    const q = key(Q.trim()), l = of.filter(is[F] || is.all).filter(x => !q || key(LG.map(k => x.title?.[k]).join(' ') + ' ' + x.author).includes(q));
    if (TAB === 'news') l.sort((a, b) => (b.date || '').localeCompare(a.date || '') || b.id - a.id);
    $('rows').innerHTML = l.map(x => `<a class="snw-row" href="#i${x.id}">${mark(x, 24)}<span class="snw-row-m"><b>${esc(any(x.title) || '—')}</b>
        <small>${esc(x.kind === 'news' ? [day(x.date), t('snw_tag_' + x.tag), ADM && x.author].filter(Boolean).join(' · ') : [t('snw_look_' + x.look), fill(t('snw_until'), { d: dayTime(x.ends) }), ADM && x.author].filter(Boolean).join(' · '))}</small>
        ${x.status === 'returned' && x.note ? `<small class="snw-note">${ic('reply', 14)} ${esc(x.note)}</small>` : ''}</span>${langs(x.langs)}${badge(x)}</a>`).join('')
      || `<div class="card">${of.length ? emptyState('search', t('snw_none')) : emptyState(TAB === 'news' ? 'edit' : 'megaphone', t(TAB === 'news' ? 'snw_e_news' : 'snw_e_notices'), { hint: t(TAB === 'news' ? 'snw_e_news_h' : 'snw_e_notices_h') })}</div>`;
  };
  if (!of.some(is[F] || is.all)) F = 'all';
  draw();
  $('view').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => { TAB = b.dataset.tab; F = 'all'; Q = ''; LAST = TAB === 'news' ? 'news' : 'notices'; history.replaceState(null, '', '#' + LAST); list(); $('view').querySelector(`[data-tab=${TAB}]`).focus(); }; });
  $('view').querySelectorAll('[data-f]').forEach(b => { b.onclick = () => { F = b.dataset.f; list(); $('view').querySelector(`[data-f=${F}]`)?.focus(); }; });
  if ($('q')) $('q').oninput = (e) => { Q = e.target.value; draw(); };
  if ($('bPeople')) $('bPeople').onclick = peopleDlg;
}

/* ---------- the editor ---------- */
const blank4 = () => ({ kaa: '', en: '', uz: '', ru: '' });
function fresh(kind) {
  const e = { id: null, rev: null, kind, status: 'new', log: [], lang: 'kaa', pv: 'card', dirty: false,
    d: kind === 'news' ? { title: blank4(), text: blank4(), link: '', date: today(), tag: 'event', video: '', photos: [] }
      : { title: blank4(), text: blank4(), link: '', look: 'info', starts: nowS(), ends: today(1) + ' 18:00', bar: true } };
  return restore(e);
}
async function openItem(id) {
  $('view').innerHTML = '<div class="card skel" style="height:260px"></div>';
  let r; try { r = await desk('get', { id }); } catch (e) { return broken(e); }
  const x = r.item;
  editor(restore({ id: x.id, rev: x.rev, kind: x.kind, status: x.status, slug: x.slug, note: x.note, author: x.author_name, was: !!x.published_at, log: r.log, lang: 'kaa', pv: 'card', dirty: false,
    d: { ...x.data, title: { ...blank4(), ...x.data.title }, text: { ...blank4(), ...x.data.text } } }));
}
// what was typed but not saved stays on this device (a closed tab, a flat battery)
const keepKey = (e) => `snw-${ME.user.id.slice(0, 8)}-${e.id || 'new-' + e.kind}`;
const forget = (e) => { try { localStorage.removeItem(keepKey(e)); } catch {} };
function restore(e) {
  try { const k = JSON.parse(localStorage.getItem(keepKey(e)) || 'null'); if (k && k.rev === e.rev && canEdit(e)) { e.d = k.d; e.dirty = true; setTimeout(() => toast(t('snw_kept')), 50); } else if (k) forget(e); } catch {}
  return e;
}
let KT = null;
function touched() {
  E.dirty = true; clearTimeout(KT); const e = E;
  KT = setTimeout(() => { if (e.dirty) try { localStorage.setItem(keepKey(e), JSON.stringify({ rev: e.rev, d: e.d })); } catch {} }, 400);
  preview(); marks();
}
const canEdit = (e) => ADM || ['new', 'draft', 'returned'].includes(e.status);

function editor(e) {
  E = e; const d = e.d, news = e.kind === 'news', ro = !canEdit(e);
  document.body.classList.add('snw-open');
  const sel = (map, pre, cur) => `<div class="snw-kinds" role="radiogroup">${Object.entries(map).map(([k, [c, i]]) => `<label style="--c:${c}"><input type="radio" name="kind" value="${k}"${k === cur ? ' checked' : ''}><span>${ic(i, 18)} ${esc(t(pre + k))}</span></label>`).join('')}</div>`;
  const words = `<section class="snw-box"><h2>${esc(t('snw_h_text'))}</h2>
      <div class="snw-langs" role="tablist">${LG.map(l => `<button type="button" role="tab" data-l="${l}" aria-selected="${l === e.lang}"><i></i><span>${esc(t('snw_' + l))}${l === 'kaa' ? `<em title="${esc(t('snw_need'))}">*</em>` : ''}</span></button>`).join('')}</div>
      <div id="words"></div></section>`;
  const link = `<div><label for="fLink">${esc(t('snw_d_link'))}</label><input id="fLink" inputmode="url" maxlength="300" placeholder="admission/  ·  https://…" value="${esc(d.link)}"></div>`;
  const form = news ? `${words}
    <section class="snw-box"><h2>${esc(t('snw_h_photos'))}</h2><div id="photos"></div></section>
    <section class="snw-box"><h2>${esc(t('snw_h_more'))}</h2><p class="snw-lab">${esc(t('snw_d_tag'))}</p>${sel(TAGS, 'snw_tag_', d.tag)}
      <div class="snw-g2"><div><label for="fDate">${esc(t('snw_d_date'))}</label><input type="date" id="fDate" min="2022-01-01" value="${esc(d.date)}"><small>${esc(t('snw_d_date_h'))}</small></div>${link}
      <div><label for="fVid">${esc(t('snw_d_video'))}</label><input id="fVid" inputmode="url" maxlength="200" placeholder="https://youtu.be/…" value="${d.video ? 'https://youtu.be/' + esc(d.video) : ''}"></div></div></section>`
    : `<section class="snw-box"><h2>${esc(t('snw_d_tag'))}</h2>${sel(LOOKS, 'snw_look_', d.look)}</section>${words}
    <section class="snw-box"><h2>${esc(t('snw_h_when'))}</h2><div class="snw-fs">${['today', 'tomorrow', '3', '7'].map(k => `<button type="button" class="chip" data-q="${k}">${esc(t('snw_q_' + k))}</button>`).join('')}</div>
      <div class="snw-g2"><div><label for="fFrom">${esc(t('snw_d_from'))}</label><input type="datetime-local" id="fFrom" value="${esc(d.starts.replace(' ', 'T'))}"></div><div><label for="fTo">${esc(t('snw_d_to'))}</label><input type="datetime-local" id="fTo" value="${esc(d.ends.replace(' ', 'T'))}"></div>${link}</div>
      <label class="snw-sw"><input type="checkbox" id="fBar"${d.bar ? ' checked' : ''}><span><b>${esc(t('snw_d_bar'))}</b><small>${esc(t('snw_d_bar_h'))}</small></span></label></section>`;
  const say = e.status === 'returned' && e.note ? `<div class="snw-say bad">${ic('reply', 18)}<p><b>${esc(t('snw_s_returned'))}</b>${esc(e.note)}</p></div>`
    : ro ? `<div class="snw-say">${ic(e.status === 'waiting' ? 'clock' : 'lock', 18)}<p>${esc(t(e.status === 'waiting' ? 'snw_wait_me' : 'snw_locked'))}</p></div>` : '';
  const x = { kind: e.kind, status: e.status, date: d.date, starts: d.starts, ends: d.ends };
  $('view').innerHTML = `<header class="snw-eh"><a class="snw-backl" href="#${news ? 'news' : 'notices'}">${ic('arrowLeft', 18)} ${esc(t('snw_back'))}</a>
      <div class="snw-eh-t"><h1>${esc(e.id ? any(d.title) || '—' : t(news ? 'snw_new_news' : 'snw_new_notice'))}</h1>${e.id ? badge(x) : ''}</div>
      ${e.id ? `<p>${esc(fill(t('snw_by'), { x: e.author || '—' }))}${e.status === 'shown' ? ` · <a href="${esc(pageOf({ kind: e.kind, slug: e.slug, id: e.id }))}" target="_blank" rel="noopener">${esc(t('snw_page'))}</a>` : ''}${e.log.length ? ` · <button type="button" class="snw-ln" id="bHist">${esc(t('snw_hist'))}</button>` : ''}</p>` : ''}</header>${say}
    <div class="snw-cols"><form class="snw-form" id="form" novalidate><fieldset${ro ? ' disabled' : ''}>${form}</fieldset></form>
      <aside class="snw-pv"><div class="snw-pv-h"><h2>${esc(t('snw_pv'))}</h2>${news ? `<div class="snw-seg">${['card', 'page'].map(k => `<button type="button" data-pv="${k}" aria-pressed="${k === e.pv}">${esc(t('snw_pv_' + k))}</button>`).join('')}</div>` : ''}</div><div class="snw-pv-b" id="pv" aria-live="off"></div></aside></div>
    <footer class="snw-foot"><div>${foot(e)}</div></footer>`;
  drawWords(); if (news) drawPhotos(); preview(); marks(); wire(ro);
  if (!e.id && !e.dirty) $('wT').focus({ preventScroll: true });
  scrollTo(0, 0);
}
function foot(e) {
  const pv = `<button type="button" class="btn ghost snw-only-s" id="bSee">${ic('eye')}<span>${esc(t('snw_pv_open'))}</span></button>`;
  if (!canEdit(e)) return pv + (e.status === 'waiting' ? btn('bBack', 'snw_takeback', 'ghost', 'reply') : '');
  const del = e.id && !e.was ? `<button type="button" class="btn ghost snw-red" id="bDel" aria-label="${esc(t('snw_del'))}" title="${esc(t('snw_del'))}">${ic('trash')}</button>` : '';
  if (!ADM) return del + pv + btn('bSave', 'snw_save', 'ghost') + btn('bGo', 'snw_send', '', 'send');
  if (e.status === 'shown') return btn('bHide', 'snw_hide', 'ghost snw-red', 'eyeOff') + pv + btn('bGo', 'snw_pub_x', '', 'check');
  if (e.status === 'waiting') return pv + btn('bRet', 'snw_ret', 'ghost', 'reply') + btn('bGo', 'snw_pub', '', 'check');
  return del + pv + btn('bSave', e.status === 'hidden' ? 'snw_save_x' : 'snw_save', 'ghost') + btn('bGo', 'snw_pub', '', 'check');
}
function drawWords() {
  const l = E.lang, news = E.kind === 'news', d = E.d, src = d.text.kaa.trim() || d.title.kaa.trim();
  $('words').innerHTML = `${l === 'kaa' ? '' : `<p class="snw-hint">${esc(t('snw_empty_lang'))}${src ? ` <button type="button" class="snw-ln" id="bTr">${ic('lang', 15)} ${esc(t('snw_tr'))}</button> ${esc(t('snw_tr_h'))}` : ''}</p>`}
    <label for="wT">${esc(t('snw_t_title'))} <span class="snw-n" id="nT"></span></label><textarea id="wT" class="snw-title" rows="2" maxlength="160" lang="${l}" placeholder="${esc(l === 'kaa' ? t('snw_t_title_h') : d.title.kaa)}"></textarea>
    <label for="wB">${esc(t(news ? 'snw_t_text_news' : 'snw_t_text_notice'))} <span class="snw-n" id="nB"></span></label><textarea id="wB" rows="${news ? 11 : 4}" maxlength="${news ? 8000 : 600}" lang="${l}" placeholder="${esc(l === 'kaa' ? '' : d.text.kaa.slice(0, 300))}"></textarea>
    ${news ? `<small>${esc(t('snw_t_text_h'))}</small>` : ''}`;
  $('wT').value = d.title[l]; $('wB').value = d.text[l];
  const n = () => { $('nT').textContent = `${$('wT').value.length} / 160`; $('nB').textContent = news ? '' : `${$('wB').value.length} / 600`; };
  $('wT').oninput = () => { d.title[l] = $('wT').value.replace(/\n/g, ' '); n(); touched(); }; $('wB').oninput = () => { d.text[l] = $('wB').value; n(); touched(); }; n();
  // the best source for a translation that is already there: Uzbek is known better than Karakalpak
  if ($('bTr')) $('bTr').onclick = () => { const from = l !== 'uz' && d.text.uz.trim() ? 'uz' : 'kaa'; open(`https://translate.google.com/?sl=${from === 'uz' ? 'uz' : 'auto'}&tl=${l}&op=translate&text=${encodeURIComponent((d.title[from] + '\n\n' + d.text[from]).slice(0, 4500))}`, '_blank', 'noopener'); };
}
const full = (l) => !!(E.d.title[l].trim() && E.d.text[l].trim());
function marks() {
  $('form').querySelectorAll('[data-l]').forEach(b => { b.setAttribute('aria-selected', b.dataset.l === E.lang); b.classList.toggle('ok', full(b.dataset.l)); b.classList.toggle('half', !full(b.dataset.l) && !!(E.d.title[b.dataset.l].trim() || E.d.text[b.dataset.l].trim())); });
}
function wire(ro) {
  const d = E.d, on = (id, ev, fn) => { if ($(id)) $(id)[ev] = fn; };
  $('form').onsubmit = (e) => e.preventDefault();
  $('form').querySelectorAll('[data-l]').forEach(b => { b.onclick = () => { E.lang = b.dataset.l; drawWords(); marks(); preview(); }; });
  if (ro) $('form').querySelectorAll('.snw-langs button').forEach(b => { b.disabled = false; });
  $('form').querySelectorAll('[name=kind]').forEach(r => { r.onchange = () => { d[E.kind === 'news' ? 'tag' : 'look'] = r.value; touched(); }; });
  on('fLink', 'oninput', (e) => { d.link = e.target.value.trim().replace(/^https?:\/\/(www\.)?kegeyliqm\.uz\/(en\/|uz\/|ru\/)?(?=[a-z0-9])/, ''); touched(); });
  on('fDate', 'onchange', (e) => { d.date = e.target.value; touched(); });
  on('fVid', 'oninput', (e) => { const v = e.target.value.trim(); d.video = v ? youtubeId(v) || '?' : ''; touched(); });
  on('fBar', 'onchange', (e) => { d.bar = e.target.checked; touched(); });
  const from = (v) => { d.starts = v; $('fFrom').value = v.replace(' ', 'T'); }, to = (v) => { d.ends = v; $('fTo').value = v.replace(' ', 'T'); };
  on('fFrom', 'onchange', (e) => { d.starts = e.target.value.replace('T', ' '); touched(); }); on('fTo', 'onchange', (e) => { d.ends = e.target.value.replace('T', ' '); touched(); });
  $('form').querySelectorAll('[data-q]').forEach(b => { b.onclick = () => { const k = b.dataset.q; from(k === 'tomorrow' ? today(1) + ' 00:00' : nowS()); to(k === 'today' ? today() + ' 23:59' : k === 'tomorrow' ? today(1) + ' 23:59' : today(+k) + ' 18:00'); touched(); }; });
  $('view').querySelectorAll('[data-pv]').forEach(b => { b.onclick = () => { E.pv = b.dataset.pv; $('view').querySelectorAll('[data-pv]').forEach(o => o.setAttribute('aria-pressed', o === b)); preview(); }; });
  on('bSee', 'onclick', () => { const s = document.body.classList.toggle('snw-seeing'); $('bSee').querySelector('span').textContent = t(s ? 'snw_pv_edit' : 'snw_pv_open'); scrollTo(0, 0); });
  on('bSave', 'onclick', () => run($('bSave'), () => save('draft')));
  on('bGo', 'onclick', () => run($('bGo'), () => finish(ADM ? 'publish' : 'send')));
  on('bRet', 'onclick', returnDlg); on('bHist', 'onclick', histDlg);
  on('bHide', 'onclick', async () => { if (await ask(t('snw_hide_q'), { ok: t('snw_hide') })) run($('bHide'), async () => { await desk('hide', { id: E.id, rev: E.rev }); done(); buildSite(); toast(t('snw_ok_done')); }); });
  on('bBack', 'onclick', () => run($('bBack'), async () => { await desk('back', { id: E.id, rev: E.rev }); E.dirty = false; openItem(E.id); }));
  on('bDel', 'onclick', async () => { if (await ask(t('snw_del_q'), { ok: t('snw_del'), danger: true })) run($('bDel'), async () => { await desk('delete', { id: E.id, rev: E.rev }); done(); toast(t('snw_ok_done')); }); });
}
function done() { const k = E.kind; E.dirty = false; clearTimeout(KT); forget(E); E = null; LAST = ''; go(k === 'news' ? 'news' : 'notices'); }
async function run(b, fn) {
  if (SAVING || b.disabled) return;
  if (UP) return toast(t('snw_x_wait'), 'err');
  SAVING = true; b.disabled = true;
  try { await fn(); } catch (e) { console.warn(e); toast(oops(e), 'err'); wrong(e.sn); }
  SAVING = false; if (b.isConnected) b.disabled = false;
}
// show the field that has to be corrected
function wrong(w) {
  if (!E) return;
  document.body.classList.remove('snw-seeing'); if ($('bSee')) $('bSee').querySelector('span').textContent = t('snw_pv_open');
  if (['title', 'text', 'empty'].includes(w) && E.lang !== 'kaa') { E.lang = 'kaa'; drawWords(); marks(); preview(); }
  const el = $({ title: 'wT', empty: 'wT', text: 'wB', link: 'fLink', video: 'fVid', date: 'fDate', when: 'fFrom', order: 'fTo' }[w] || ''); if (el) { el.focus(); el.scrollIntoView({ block: 'center' }); }
}
async function save(then) {
  const e = E; clearTimeout(KT);
  const r = await desk('save', { id: e.id, rev: e.rev, kind: e.kind, then, data: e.d });
  forget(e); e.dirty = false;
  if (then !== 'draft') return r;
  toast(t('snw_ok_save')); LAST = 'i' + r.id; history.replaceState(null, '', '#' + LAST);
  const y = scrollY, lang = e.lang, pv = e.pv; await openItem(r.id); if (E) { E.lang = lang; E.pv = pv; drawWords(); marks(); preview(); $('view').querySelectorAll('[data-pv]').forEach(o => o.setAttribute('aria-pressed', o.dataset.pv === pv)); scrollTo(0, y); }
  return r;
}
// ask once before publishing, with what is still missing
async function finish(then) {
  const d = E.d, e = E, news = e.kind === 'news', bad = (w) => { throw Object.assign(new Error(w), { sn: w }); };
  if (d.title.kaa.trim().length < 5) bad('title'); if (d.text.kaa.trim().length < 10) bad('text'); if (news && !d.date) bad('date'); if (!news && !(d.ends > d.starts)) bad('order');
  if (d.video === '?') bad('video'); if (d.link && !/^(https:\/\/[^\s"'<>\\]+|[a-z0-9][a-z0-9_/#.-]*)$/.test(d.link)) bad('link');
  const no = LG.filter(l => !full(l)), line = (ok, x) => `<li class="${ok ? 'ok' : ''}">${ic(ok ? 'check' : 'alert', 18)}<span>${esc(x)}</span></li>`;
  const li = [no.length ? line(0, fill(t('snw_c_lang'), { x: no.map(l => t('snw_' + l).toLowerCase()).join(', ') })) : line(1, t('snw_c_lang_ok'))];
  if (news) { li.push(d.photos.length ? line(0, fill(t('snw_c_photo_ok'), { n: d.photos.length })) : line(0, t('snw_c_photo'))); if (d.date > today()) li.push(line(1, fill(t('snw_c_date'), { d: day(d.date) }))); }
  else if (d.ends <= nowS()) li.push(line(0, t('snw_c_ended')));
  const yes = await sheet(`<h2>${esc(t(then === 'send' ? 'snw_c_h2' : 'snw_c_h'))}</h2><ul class="snw-chk">${li.join('')}</ul>`, t(then === 'send' ? 'snw_send' : e.status === 'shown' ? 'snw_pub_x' : 'snw_pub'));
  if (!yes) return;
  const r = await save(then), x = ITEMS.find(i => i.id === r.id);
  done();
  if (then === 'send') return toast(t('snw_ok_send'));
  const b = buildSite(), later = phase(x);
  if (news && later === 'later') return okDlg(x, fill(t('snw_ok_day'), { d: day(x.date) }));
  if (!news) return okDlg(x, later === 'soon' ? fill(t('snw_ok_soon_h'), { d: dayTime(x.starts) }) : later === 'ended' ? t('snw_c_ended') : t('snw_ok_notice_h'));
  okDlg(x, t((await b) ? 'snw_ok_5' : 'snw_ok_night'));
}
// starts the website build; false = could not (no key yet, no network): the nightly build does it
async function buildSite() {
  try {
    const { data: { session } } = await sb.auth.getSession();
    const r = await fetch(SUPABASE_URL + '/functions/v1/storage-monitor', { method: 'POST', headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'build_site' }) });
    return r.ok && (await r.json()).ok === true;
  } catch { return false; }
}

/* ---------- photos ---------- */
// two JPEGs per photo: 1600 px for the page, 640 px for cards (Safari cannot write WebP)
async function shrink(bmp, side) {
  const k = Math.min(1, side / Math.max(bmp.width, bmp.height)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(bmp.width * k)); c.height = Math.max(1, Math.round(bmp.height * k));
  const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, 0, 0, c.width, c.height);
  return new Promise((ok, no) => c.toBlob(b => (b ? ok(b) : no(new Error('image'))), 'image/jpeg', side > 1000 ? .84 : .8));
}
async function putPhoto(blob, name) { return (await r2Upload(new File([blob], name, { type: 'image/jpeg' }), { visibility: 'public', purpose: 'site', name })).public_url; }
async function addPhotos(files) {
  if (!E || E.kind !== 'news') return; const e = E; files = files.filter(f => /^image\//.test(f.type)).slice(0, MAX_PH - e.d.photos.length); if (!files.length) return;
  UP++;
  for (const [i, f] of files.entries()) {
    if (E === e) { $('phS').hidden = false; $('phS').textContent = fill(t('snw_ph_up'), { i: i + 1, n: files.length }); }
    let bmp; try { bmp = await createImageBitmap(f, { imageOrientation: 'from-image' }); } catch { toast(fill(t('snw_ph_bad'), { x: f.name }), 'err'); continue; }
    try { const [b, s] = [await shrink(bmp, 1600), await shrink(bmp, 640)], [u, th] = await Promise.all([putPhoto(b, 'photo.jpg'), putPhoto(s, 'photo-t.jpg')]); e.d.photos.push({ u, t: th, y: bmp.height > bmp.width ? 30 : 50 }); if (E === e) { drawPhotos(); touched(); $('phS').hidden = false; } }
    catch (x) { toast(niceError(x), 'err'); }
    bmp.close?.();
  }
  UP--; if (E === e) drawPhotos();
}
function drawPhotos() {
  const p = E.d.photos, b = (act, k, i, off) => `<button type="button" data-p="${act}" aria-label="${esc(t(k))}" title="${esc(t(k))}"${off ? ' disabled' : ''}>${ic(i, 16)}</button>`;
  $('photos').innerHTML = `${p.length ? `<ul class="snw-ph">${p.map((x, i) => `<li data-i="${i}" draggable="true"><img src="${esc(x.t)}" alt="" style="object-position:50% ${+x.y}%">${i ? '' : `<b>${esc(t('snw_ph_cover'))}</b>`}<div>${i ? b('first', 'snw_ph_make', 'star') : ''}${b('left', 'snw_ph_left', 'chevLeft', !i)}${b('right', 'snw_ph_right', 'chevRight', i === p.length - 1)}${b('del', 'snw_ph_del', 'trash')}</div></li>`).join('')}</ul>
      <div class="snw-fy"><label for="fY">${esc(t('snw_ph_focus'))}</label><input type="range" id="fY" min="0" max="100" step="5" value="${+p[0].y}"></div>` : ''}
    <button type="button" class="snw-drop" id="bPic"${p.length >= MAX_PH ? ' hidden' : ''}>${ic('image', 26)}<b>${esc(t('snw_ph_add'))}</b><small>${esc(t('snw_ph_drop'))}</small></button>
    <p class="snw-up" id="phS" role="status" hidden></p><p class="snw-kids">${ic('shield', 16)} ${esc(t('snw_ph_kids'))}</p>`;
  $('bPic').onclick = () => $('picIn').click();
  const dz = $('photos'); dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('over'); }; dz.ondragleave = () => dz.classList.remove('over');
  let from = null; const move = (a, z) => { const [x] = p.splice(a, 1); p.splice(z, 0, x); drawPhotos(); touched(); };
  dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove('over'); if (e.dataTransfer.files.length) return addPhotos([...e.dataTransfer.files]); const li = e.target.closest('li[data-i]'); if (li && from !== null && +li.dataset.i !== from) move(from, +li.dataset.i); };
  dz.querySelectorAll('li').forEach(li => { li.ondragstart = () => { from = +li.dataset.i; }; });
  dz.querySelectorAll('[data-p]').forEach(k => { k.onclick = () => { const i = +k.closest('li').dataset.i, a = k.dataset.p; if (a === 'del') { p.splice(i, 1); drawPhotos(); touched(); } else move(i, a === 'first' ? 0 : a === 'left' ? i - 1 : i + 1); }; });
  if ($('fY')) $('fY').oninput = (e) => { p[0].y = +e.target.value; dz.querySelector('li img').style.objectPosition = `50% ${p[0].y}%`; touched(); };
}

/* ---------- how it will look: the same shapes and colours as the website (.ncard, .npost, .anitem) ---------- */
function preview() {
  if (!E || !$('pv')) return;
  const d = E.d, l = E.lang, tx = (o) => o[l].trim() || o.kaa.trim(), lost = l !== 'kaa' && !full(l) && (d.title.kaa || d.text.kaa) ? `<p class="snw-pv-n">${esc(t('snw_pv_kaa'))}</p>` : '';
  const title = tx(d.title) || t('snw_pv_title'), text = tx(d.text) || t('snw_pv_text'), W = (k) => TR[k][l];
  let h;
  if (E.kind === 'news') {
    const [c, i] = TAGS[d.tag] || TAGS.event, p = d.photos, tag = `<span class="snw-w-tag">${ic(i, 14)}${esc(W('snw_tag_' + d.tag))}</span>`, date = `<time>${esc(d.date ? d.date.split('-').reverse().join('.') : '')}</time>`;
    h = E.pv === 'card' ? `<div class="snw-w-card" style="--mc:${c}"><div class="snw-w-ph">${p[0] ? `<img src="${esc(p[0].t)}" alt="" style="object-position:50% ${+p[0].y}%">` : ic('image', 34)}</div><div class="snw-w-b"><div class="snw-w-m">${tag}${date}</div><h3>${esc(title)}</h3><p>${esc(text)}</p><span class="snw-w-l">${esc(W('snw_pv_more'))} →</span></div></div>`
      : `<article class="snw-w-page" style="--mc:${c}"><div class="snw-w-m">${tag}${date}</div><h3>${esc(title)}</h3>${p[0] ? `<img class="snw-w-big" src="${esc(p[0].u)}" alt="">` : ''}${text.split('\n').map(x => x.trim()).filter(Boolean).map(x => `<p>${esc(x.replace(/^[-*•]\s+/, '• '))}</p>`).join('')}
        ${d.video && d.video !== '?' ? `<div class="snw-w-vid">${ic('play', 30)} YouTube</div>` : ''}${p.length > 1 ? `<div class="snw-w-gal">${p.map(x => `<img src="${esc(x.t)}" alt="">`).join('')}</div>` : ''}${d.link ? `<span class="snw-w-btn">${esc(W('snw_pv_more'))} →</span>` : ''}</article>`;
  } else {
    const [c, i] = LOOKS[d.look] || LOOKS.info;
    h = `${d.bar ? `<div class="snw-w-bar" style="--ac:${c}"><i></i><b>${esc(title)}</b></div>` : ''}<div class="snw-w-an" style="--ac:${c}"><span>${ic(i, 22)}</span><div><em>${esc(W('snw_look_' + d.look))}</em><h3>${esc(title)}</h3><p>${esc(text)}</p><small>${esc(d.ends ? fill(W('snw_until'), { d: dayTime(d.ends) }) : '')}</small></div></div>`;
  }
  $('pv').innerHTML = lost + h;
}

/* ---------- windows ---------- */
function sheet(html, ok, o = {}) {
  return new Promise((res) => {
    const g = document.createElement('dialog'); g.className = 'snw-dlg'; let v = false;
    g.innerHTML = `<form novalidate>${html}<div class="snw-end">${o.one ? '' : `<button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button>`}${ok ? `<button type="submit" class="btn">${esc(ok)}</button>` : ''}</div></form>`;
    document.body.appendChild(g); g.showModal(); g.addEventListener('close', () => { g.remove(); res(v); });
    if (g.querySelector('[data-x]')) g.querySelector('[data-x]').onclick = () => g.close();
    g.querySelector('form').onsubmit = async (e) => { e.preventDefault(); if (o.go && (await o.go(g)) === false) return; v = true; g.close(); };
    o.ready?.(g);
  });
}
function returnDlg() {
  sheet(`<h2>${esc(t('snw_ret'))}</h2><label for="dN">${esc(t('snw_ret_h'))}</label><textarea id="dN" rows="4" maxlength="400"></textarea>`, t('snw_ret'), { ready: () => $('dN').focus(), go: async () => {
    if ($('dN').value.trim().length < 3) { toast(t('snw_x_note'), 'err'); $('dN').focus(); return false; }
    try { await desk('return', { id: E.id, rev: E.rev, note: $('dN').value }); } catch (e) { toast(oops(e), 'err'); return false; }
    done(); toast(t('snw_ok_done'));
  } });
}
function okDlg(x, text) {
  const u = pageOf(x), news = x.kind === 'news';
  sheet(`<div class="snw-yes">${ic('check', 34)}</div><h2 class="snw-c">${esc(t(news ? 'snw_ok_news' : 'snw_ok_notice'))}</h2><p class="snw-c">${esc(text)}</p>
    <div class="snw-addr"><small>${esc(t('snw_ok_addr'))}</small><a href="${esc(u)}" target="_blank" rel="noopener">${esc(u.replace('https://', ''))}</a><button type="button" class="btn ghost sm" id="dCopy">${esc(t('snw_ok_copy'))}</button></div>`, t('snw_ok_close'), { one: true, ready: () => { $('dCopy').onclick = async () => { try { await navigator.clipboard.writeText(u); $('dCopy').textContent = t('snw_copied'); } catch { getSelection().selectAllChildren(document.querySelector('.snw-addr a')); } }; } });
}
function histDlg() {
  const e = E;
  sheet(`<h2>${esc(t('snw_hist'))}</h2><p class="snw-hint">${esc(t('snw_hist_h'))}</p><ol class="snw-hist">${e.log.map((g, i) => `<li><span><b>${esc(g.by)}</b> ${esc(t('snw_a_' + g.action))}<small>${esc(fmtDateTime(g.at))}</small></span>${g.data && i && canEdit(e) ? `<button type="button" class="btn ghost sm" data-h="${i}">${esc(t('snw_hist_use'))}</button>` : ''}</li>`).join('')}</ol>`, '', { ready: (g) => {
    g.querySelector('[data-x]').textContent = t('snw_ok_close');
    g.querySelectorAll('[data-h]').forEach(b => { b.onclick = () => { const o = e.log[+b.dataset.h].data; e.d = { ...e.d, ...o, title: { ...blank4(), ...o.title }, text: { ...blank4(), ...o.text } }; g.close(); editor(e); touched(); toast(t('snw_hist_ok')); }; });
  } });
}
async function peopleDlg() {
  let l; try { l = (await desk('people')).people; } catch (e) { return toast(oops(e), 'err'); }
  const draw = (g) => {
    const w = l.filter(p => p.writer && !p.admin), rest = l.filter(p => !p.writer && !p.admin);
    g.querySelector('#dP').innerHTML = `<h3>${esc(t('snw_people_w'))}</h3>${w.length ? `<ul>${w.map(p => `<li><span class="snw-ava">${esc(initials(p.name))}</span><b>${esc(p.name)}</b><button type="button" class="iconbtn" data-off="${esc(p.id)}" aria-label="${esc(t('delete'))}: ${esc(p.name)}" title="${esc(t('delete'))}">${ic('x', 16)}</button></li>`).join('')}</ul>` : `<p class="snw-hint">${esc(t('snw_people_0'))}</p>`}
      <select id="dAdd" aria-label="${esc(t('snw_people_add'))}"><option value="">+ ${esc(t('snw_people_add'))}</option>${rest.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('')}</select>
      <h3>${esc(t('snw_people_adm'))}</h3><p class="snw-adm">${l.filter(p => p.admin).map(p => esc(p.name)).join(', ')}</p>`;
    const set = async (a, id) => { try { l = (await desk(a, { profile: id })).people; draw(g); } catch (e) { toast(oops(e), 'err'); } };
    g.querySelector('#dAdd').onchange = (e) => e.target.value && set('writer_add', e.target.value);
    g.querySelectorAll('[data-off]').forEach(b => { b.onclick = () => set('writer_del', b.dataset.off); });
  };
  sheet(`<h2>${esc(t('snw_people'))}</h2><p class="snw-hint">${esc(t('snw_people_h'))}</p><div id="dP" class="snw-ppl"></div>`, '', { ready: (g) => { g.querySelector('[data-x]').textContent = t('snw_ok_close'); draw(g); } });
}
