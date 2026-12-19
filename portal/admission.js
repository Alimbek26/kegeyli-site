// Admission requests (admission.html, sql/146), administrators only: the pre-registrations from the form on the website in one list.
// Labels admission-i18n.js (ik_), styles orders.css (or-) + admission.css (ik-). Views: # list · #a<id> one request. Excel through certs-xlsx.js.
// The page reads no table: everything goes through ik_desk(action, req).
const $ = (id) => document.getElementById(id);
const ST = ['new', 'contacted', 'review', 'accepted', 'rejected'];
let ME = null, ITEMS = [], F = { st: '', g: '', q: '' }, RUN = 0;
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
// for searching: capitals, ı/i, accents and apostrophes make no difference
const key = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f‘’'`ʻʼ]/g, '').replace(/ı/g, 'i');
const digits = (s) => String(s || '').replace(/\D/g, '');
const tel9 = (s) => digits(s).slice(-9);
const fmtTel = (s) => { const m = digits(s).match(/^(?:998)?(\d\d)(\d{3})(\d\d)(\d\d)$/); return m ? `+998 ${m[1]} ${m[2]} ${m[3]} ${m[4]}` : s; };
const callTel = (s) => (/^\d{9}$/.test(digits(s)) ? '+998' : s.startsWith('+') || digits(s).startsWith('998') ? '+' : '') + digits(s);
const when = (d) => new Intl.DateTimeFormat('ru-RU', { timeZone: 'Asia/Tashkent', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }).format(new Date(d)).replace(',', '');
const code = (c) => c.slice(0, 4) + '-' + c.slice(4);
const badge = (s) => `<span class="or-badge ik-b ik-${s}">${esc(t('ik_s_' + s))}</span>`;
const oops = (e) => e?.ik ? t(TR['ik_e_' + e.ik] ? 'ik_e_' + e.ik : 'ik_e_found') : /ik_desk/.test(e?.message || '') && /PGRST202|find the function/.test((e.code || '') + e.message) ? t('ik_e_setup') : niceError(e);
async function desk(action, req) {
  const { data, error } = await sb.rpc('ik_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { ik: data.error });
  return data;
}
async function busy(b, fn) { if (b.disabled) return; b.disabled = true; try { await fn(); } catch (e) { console.warn(e); toast(oops(e), 'err'); } if (b.isConnected) b.disabled = false; }

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (ME.profile.role !== 'admin' || !requireFeature('admission')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ik_title', ME.profile);
  window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });
  route();
})();

async function route() {
  const run = ++RUN, id = (location.hash.match(/^#a(\d+)$/) || [])[1];
  try {
    ITEMS = (await desk('list')).items;
    const one = id && await desk('get', { id });
    if (run !== RUN) return;
    if (one) viewOne(one); else viewList();
  } catch (e) {
    if (run !== RUN) return;
    $('view').innerHTML = `<div class="card">${emptyState('alert', oops(e))}<p class="or-center">${id ? `<a class="btn ghost" href="#">${esc(t('ik_all'))}</a>` : `<button type="button" class="btn ghost" id="again">${esc(t('ik_again'))}</button>`}</p></div>`;
    if ($('again')) $('again').onclick = route;
  }
}

/* ---------- the list ---------- */
const shown = () => {
  const q = key(F.q.trim()), d = digits(F.q), c = F.q.replace(/[\s-]/g, '').toUpperCase();
  return ITEMS.filter(o => (!F.st || o.status === F.st) && (!F.g || o.grade === +F.g)
    && (!q || q.split(/\s+/).every(w => key(o.student).includes(w)) || (d.length > 2 && digits(o.phone).includes(d)) || (c.length > 3 && o.code.includes(c))));
};
function viewList() {
  const grades = [...new Set(ITEMS.map(o => o.grade))].sort((a, b) => a - b);
  if (F.g && !grades.includes(+F.g)) F.g = '';
  $('view').innerHTML = `<div class="or-head"><div><h1>${esc(t('ik_title'))}</h1><p class="muted">${esc(t('ik_sub'))}</p></div>
      <div class="or-acts">${ITEMS.length ? `<button type="button" class="btn ghost" id="iXls">${icon('download', 17)} ${esc(t('ik_xls'))}</button>` : ''}<button type="button" class="btn" id="iAdd">${icon('plus', 17)} ${esc(t('ik_add'))}</button></div></div>
    ${ITEMS.length ? `<div class="ik-tiles" role="group" aria-label="${esc(t('ik_status'))}">${['', ...ST].map(s => `<button type="button" class="ik-tile ik-${s || 'every'}" data-st="${s}"><b>${s ? ITEMS.filter(o => o.status === s).length : ITEMS.length}</b><span>${esc(t(s ? 'ik_s_' + s : 'ik_every'))}</span></button>`).join('')}</div>
    <div class="ik-tools"><input type="search" id="iQ" placeholder="${esc(t('ik_find'))}" aria-label="${esc(t('ik_find'))}" value="${esc(F.q)}">
      ${grades.length > 1 ? `<select id="iG" aria-label="${esc(t('ik_grade'))}"><option value="">${esc(t('ik_grades'))}</option>${grades.map(g => `<option value="${g}"${+F.g === g ? ' selected' : ''}>${esc(fill(t('ik_to'), { n: g }))}</option>`).join('')}</select>` : ''}</div>` : ''}
    <section class="card or-list" id="iList" aria-live="polite"></section>`;
  const draw = () => {
    const l = shown();
    $('view').querySelectorAll('[data-st]').forEach(b => b.setAttribute('aria-pressed', b.dataset.st === F.st));
    $('iList').innerHTML = l.map(o => `<a class="or-row ik-row" href="#a${o.id}"><span class="ik-g" title="${esc(fill(t('ik_to'), { n: o.grade }))}">${o.grade}</span>
        <span class="or-row-t"><b>${esc(o.student)}</b><small>${esc(fmtTel(o.phone))} · ${esc(when(o.at))}${o.notes ? ` · ${esc(t('ik_notes'))}: ${o.notes}` : ''}</small></span>${badge(o.status)}</a>`).join('')
      || (ITEMS.length ? emptyState('search', t('ik_none')) + `<p class="or-center"><button type="button" class="btn ghost" id="iClear">${esc(t('ik_clear'))}</button></p>` : emptyState('grad', t('ik_empty')));
    if ($('iClear')) $('iClear').onclick = () => { F = { st: '', g: '', q: '' }; viewList(); };
  };
  draw();
  $('view').querySelectorAll('[data-st]').forEach(b => { b.onclick = () => { F.st = F.st === b.dataset.st ? '' : b.dataset.st; draw(); }; });
  if ($('iQ')) $('iQ').oninput = (e) => { F.q = e.target.value; draw(); };
  if ($('iG')) $('iG').onchange = (e) => { F.g = e.target.value; draw(); };
  $('iAdd').onclick = addDlg;
  if ($('iXls')) $('iXls').onclick = excel;
}
function excel() {
  const l = shown(); if (!l.length) return toast(t('ik_none'), 'err');
  const head = ['№', 'ik_name', 'ik_grade', 'ik_phone', 'ik_status', 'ik_sent', 'ik_from', 'ik_code', 'ik_msg'].map((k, i) => ({ v: i ? t(k) : k, s: 1 }));
  const rows = [[{ v: t('ik_title') + ' · ' + localDay().split('-').reverse().join('.'), s: 2 }], [], head,
    ...l.map((o, i) => [{ n: i + 1 }, { v: o.student }, { n: o.grade }, { v: fmtTel(o.phone) }, { v: t('ik_s_' + o.status) }, { v: when(o.at) }, { v: t('ik_src_' + o.source) }, { v: code(o.code) }, { v: o.message }])];
  const a = document.createElement('a'); a.href = URL.createObjectURL(CT_XLSX.book([{ name: t('ik_title').slice(0, 30), rows, widths: [5, 34, 8, 20, 20, 18, 20, 12, 60], freeze: [2, 3], filterRow: 3 }]));
  a.download = `Qabillaw arzalari ${localDay()}.xlsx`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
function dialog(html) {
  const g = document.createElement('dialog'); g.innerHTML = html; document.body.appendChild(g); g.showModal();
  g.addEventListener('close', () => g.remove()); g.querySelector('[data-x]').onclick = () => g.close(); return g;
}
function addDlg() {
  const g = dialog(`<form novalidate><h2>${esc(t('ik_add'))}</h2><label for="nS">${esc(t('ik_name'))}</label><input id="nS" maxlength="100" autocomplete="off">
    <label for="nP">${esc(t('ik_phone'))}</label><input id="nP" type="tel" maxlength="24" placeholder="+998 90 123 45 67" autocomplete="off">
    <label for="nG">${esc(t('ik_grade'))}</label><select id="nG"><option value=""></option>${[5, 6, 7, 8, 9, 10, 11].map(x => `<option>${x}</option>`).join('')}</select>
    <label for="nM">${esc(t('ik_msg_o'))}</label><textarea id="nM" rows="3" maxlength="1000"></textarea>
    <div class="or-acts or-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn">${esc(t('save'))}</button></div></form>`);
  g.querySelector('form').onsubmit = (e) => { e.preventDefault(); busy(g.querySelector('[type=submit]'), async () => {
    const r = await desk('add', { student: $('nS').value, phone: $('nP').value, grade: $('nG').value, message: $('nM').value, lang: document.documentElement.lang });
    g.close(); toast(t('ik_saved')); location.hash = '#a' + r.id;
  }); };
}

/* ---------- one request ---------- */
function viewOne({ item: o, log }) {
  const same = ITEMS.filter(x => x.id !== o.id && tel9(x.phone) === tel9(o.phone));
  const LG = { kaa: 'Qaraqalpaqsha', en: 'English', uz: 'O‘zbekcha', ru: 'Русский' };
  const rows = [['ik_grade', fill(t('ik_to'), { n: o.grade })], ['ik_phone', fmtTel(o.phone)], ['ik_sent', when(o.at)], ['ik_from', t('ik_src_' + o.source)], ['ik_lang', o.source === 'website' ? LG[o.lang] : ''], ['ik_code', code(o.code)]];
  const line = (h) => h.action === 'note' ? `<p>${esc(h.details)}</p>` : h.action === 'status' ? `<p>${h.details.split('>').map(badge).join(` ${icon('arrowRight', 14)} `)}</p>` : `<p>${esc(t('ik_h_' + h.action))}</p>`;
  $('view').innerHTML = `<a class="or-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('ik_all'))}</a><div class="or-head"><h1>${esc(o.student)} ${badge(o.status)}</h1>
      <div class="or-acts"><a class="btn" href="tel:${esc(callTel(o.phone))}">${esc(t('ik_call'))}</a><button type="button" class="btn ghost" id="oCopy">${esc(t('ik_copy'))}</button></div></div>
    <div class="ik-cols"><div>
      <section class="card or-card"><h2>${esc(t('ik_status'))}</h2><div class="ik-steps" role="group">${ST.map(s => `<button type="button" class="ik-${s}" data-s="${s}" aria-pressed="${s === o.status}">${esc(t('ik_s_' + s))}</button>`).join('')}</div></section>
      <section class="card or-card"><dl class="or-dl">${rows.filter(r => r[1]).map(([k, v]) => `<dt>${esc(t(k))}</dt><dd>${esc(v)}</dd>`).join('')}</dl>${o.message ? `<div class="ik-msg"><small>${esc(t('ik_msg'))}</small><p>${esc(o.message)}</p></div>` : ''}</section>
      ${same.length ? `<section class="card or-card"><h2>${esc(t('ik_same'))}</h2><div>${same.map(x => `<a class="or-row" href="#a${x.id}"><span class="ik-g">${x.grade}</span><span class="or-row-t"><b>${esc(x.student)}</b><small>${esc(when(x.at))}</small></span>${badge(x.status)}</a>`).join('')}</div></section>` : ''}
      </div>
      <section class="card or-card"><h2>${esc(t('ik_hist'))}</h2><form id="oNote"><label for="oTx">${esc(t('ik_note'))}</label><textarea id="oTx" rows="3" maxlength="1000" aria-describedby="oTxH"></textarea>
        <div class="or-acts"><button type="submit" class="btn">${esc(t('ik_note_add'))}</button><small class="muted" id="oTxH">${esc(t('ik_note_h'))}</small></div></form>
        <ol class="ik-log">${log.map(h => `<li class="ik-l-${h.action}">${line(h)}<small>${esc([h.who, when(h.at)].filter(Boolean).join(' · '))}</small></li>`).join('')}</ol></section></div>
    <div class="or-acts or-end"><button type="button" class="btn ghost or-red" id="oDel">${icon('trash', 16)} ${esc(t('ik_del'))}</button></div>`;
  const redraw = (r) => { const x = $('oTx')?.value || ''; viewOne(r); $('oTx').value = x; };   // a half-written note stays when the status changes
  $('view').querySelectorAll('[data-s]').forEach(b => { b.onclick = () => busy(b, async () => { if (b.dataset.s === o.status) return; redraw(await desk('status', { id: o.id, status: b.dataset.s })); toast(t('ik_saved')); $('view').querySelector('[data-s][aria-pressed=true]').focus(); }); });
  $('oCopy').onclick = async () => { try { await navigator.clipboard.writeText(callTel(o.phone)); toast(t('ik_copied')); } catch { toast(fmtTel(o.phone)); } };
  $('oNote').onsubmit = (e) => { e.preventDefault(); busy(e.target.querySelector('button'), async () => { const r = await desk('note', { id: o.id, text: $('oTx').value }); viewOne(r); toast(t('ik_saved')); }); };
  $('oDel').onclick = () => {
    const g = dialog(`<form><h2>${esc(t('ik_del'))}</h2><p><b>${esc(o.student)}</b></p><p>${esc(t('ik_del_q'))}</p><div class="or-acts or-end"><button type="button" class="btn ghost" data-x autofocus>${esc(t('cancel'))}</button><button type="submit" class="btn or-redb">${esc(t('ik_del'))}</button></div></form>`);
    g.querySelector('form').onsubmit = (e) => { e.preventDefault(); busy(g.querySelector('[type=submit]'), async () => { await desk('delete', { id: o.id }); g.close(); toast(t('ik_deleted')); location.hash = '#'; }); };
  };
}
