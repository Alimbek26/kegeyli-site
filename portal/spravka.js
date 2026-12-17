// Maǵlıwmatnama (spravka.html, sql/109), admins only: proof that a pupil studies here or a person works here.
// Labels spravka-i18n.js (spv_), words of the paper spravka-doc.js (SPD), PDF and Word orders-doc.js (ORD), styles orders.css (or-) + spravka.css (spv-).
// Views: # register · #new form with a live preview · #p<id> one paper. Nothing is saved before the number is given; after that the text never changes.
// All rules live in the database; birth date, class and school year are read there again.
const $ = (id) => document.getElementById(id);
let ME = null, HOME = null, PEOPLE = null, FIND = '', GROUP = '';
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const dmy = (d) => ORD.dmy(d);
const ERR = { 'no rights': 'rights', 'not found': 'found', person: 'person', birth: 'birth', job: 'job', name: 'name', since: 'since', number: 'number', 'number taken': 'taken', reason: 'reason', closed: 'closed' };
const errText = (e) => { const m = String(e?.message || e || '').match(/spv: ([a-z ]+)/); return m && ERR[m[1].trim()] ? t('spv_e_' + ERR[m[1].trim()]) : niceError(e); };
async function call(fn, args) { const { data, error } = await sb.rpc(fn, args); if (error) throw error; return data; }
const busy = (b, fn) => { if (b) b.onclick = async () => { if (b.disabled) return; b.disabled = true; try { await fn(b); } catch (e) { console.warn(e); toast(errText(e), 'err'); } if (b.isConnected) b.disabled = false; }; };
const badge = (s) => `<span class="or-badge ${s === 'issued' ? 'or-signed' : 'or-cancelled'}">${esc(t('spv_st_' + s))}</span>`;
const back = () => `<a class="or-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('spv_all'))}</a>`;
const what = (o) => [t('spv_' + o.kind), o.data.cls || o.data.job].filter(Boolean).join(' · ');
// for searching: capitals, ı/i and apostrophes make no difference
const key = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f‘’'`ʻʼ]/g, '').replace(/ı/g, 'i');

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (ME.profile.role !== 'admin' || !requireFeature('spravka')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('spv_title', ME.profile);
  window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });
  route();
})();

async function route() {
  try {
    const at = location.hash;
    HOME = await call('spv_home');
    if (at === '#new') { PEOPLE ||= await call('spv_people'); if (location.hash === at) viewNew(); return; }
    const id = (at.match(/^#p(\d+)$/) || [])[1];
    if (location.hash !== at) return;
    if (!id) return viewList();
    const o = HOME.papers.find(x => x.id === +id);
    if (!o) throw new Error('spv: not found');
    viewPaper(o);
  } catch (e) { $('view').innerHTML = `<div class="card">${emptyState('alert', errText(e))}<p class="or-center"><a class="btn ghost" href="#">${esc(t('spv_all'))}</a></p></div>`; }
}

/* ---------- the register ---------- */
function viewList() {
  const both = ['student', 'staff'].every(k => HOME.papers.some(o => o.kind === k)); if (!both) GROUP = '';
  $('view').innerHTML = `<div class="or-head"><div><h1>${esc(t('spv_title'))}</h1><p class="muted">${esc(t('spv_sub'))}</p></div><a class="btn" href="#new">${icon('plus', 17)} ${esc(t('spv_new'))}</a></div>
    ${HOME.papers.length > 5 ? `<input type="search" id="sFind" class="or-find" placeholder="${esc(t('spv_find'))}" aria-label="${esc(t('spv_find'))}" value="${esc(FIND)}">` : ''}
    ${both ? `<div class="or-chips" role="group">${['student', 'staff'].map(g => `<button type="button" data-g="${g}">${esc(t('spv_' + g))}</button>`).join('')}</div>` : ''}<section class="card or-list" id="sList"></section>`;
  const draw = () => {
    const q = key(FIND.trim()), l = HOME.papers.filter(o => (!GROUP || o.kind === GROUP) && (!q || [o.no, o.data.name, o.data.cls, o.data.job, o.data.place].some(x => key(x).includes(q))));
    $('view').querySelectorAll('[data-g]').forEach(b => b.setAttribute('aria-pressed', b.dataset.g === GROUP));
    $('sList').innerHTML = l.map(o => `<a class="or-row" href="#p${o.id}"><span class="or-num">№ ${o.no}</span><span class="or-row-t"><b>${esc(o.data.name)}</b><small>${esc([what(o), dmy(o.day)].join(' · '))}</small></span>${badge(o.status)}</a>`).join('')
      || emptyState('certDoc', t(HOME.papers.length ? 'spv_none' : 'spv_empty'));
  };
  draw();
  $('view').querySelectorAll('[data-g]').forEach(b => { b.onclick = () => { GROUP = GROUP === b.dataset.g ? '' : b.dataset.g; draw(); }; });
  if ($('sFind')) $('sFind').oninput = (e) => { FIND = e.target.value; draw(); };
}

/* ---------- a new paper ---------- */
const sheet = (o) => SPD.blocks(o).map(k => {
  const rich = (r) => r.map(x => (x.b ? `<b>${esc(x.t)}</b>` : esc(x))).join('');
  return k.h1 ? `<h3>${esc(k.h1)}</h3>` : k.mid ? `<p class="c">${esc(k.mid)}</p>` : k.bar ? `<p class="r">${k.bar.map(x => `<span>${esc(x)}</span>`).join('')}</p>` : k.p ? `<p>${rich(k.p)}</p>` : k.sign !== undefined ? `<p class="r s"><span>${k.lines.map(esc).join('<br>')}</span><span>${esc(k.sign)}</span></p>` : '';
}).join('');
function viewNew() {
  const S = { kind: 'student', p: null, name: '', job: '', typed: false, since: '', place: '', lang: 'kaa' };
  $('view').innerHTML = `${back()}<div class="or-head"><h1>${esc(t('spv_new'))}</h1></div><div class="spv-cols"><div>
    <section class="card or-card"><h2>${esc(t('spv_s1'))}</h2><div class="or-chips" role="group" style="margin:0">${['student', 'staff'].map(k => `<button type="button" data-k="${k}">${esc(t('spv_' + k))}</button>`).join('')}</div><div id="nWho"></div></section>
    <div id="nRest" hidden></div></div><aside class="spv-side"><section class="card" id="nPrev" hidden><h2>${esc(t('spv_preview'))}</h2><div class="spv-sheet" id="nSheet"></div></section>
    <section class="card or-law"><h2>${esc(t('spv_priv_h'))}</h2><p>${esc(t('spv_priv'))}</p></section></aside></div>`;
  const paper = () => ({ kind: S.kind, day: HOME.today, data: { name: S.name.trim() || '—', birth: S.p.birth, cls: S.p.cls, year: PEOPLE.year, job: S.job.trim() || '________', since: S.since || null, place: S.place.trim(), lang: S.lang, director: PEOPLE.director } });
  const prev = () => { const ok = S.p && S.p.birth; $('nPrev').hidden = !ok; if (ok) $('nSheet').innerHTML = sheet(paper()); };
  const pick = (p) => { S.p = p; S.name = p ? SPD.fullName(p) : ''; S.job = p ? SPD.job(p, S.lang) : ''; S.typed = false; S.since = p?.since || ''; who(); rest(); prev(); };
  function who() {
    $('view').querySelectorAll('[data-k]').forEach(b => { b.setAttribute('aria-pressed', b.dataset.k === S.kind); b.onclick = () => { if (S.kind === b.dataset.k) return; S.kind = b.dataset.k; pick(null); $('nQ').focus(); }; });
    if (S.p) { $('nWho').innerHTML = `<div class="or-acts"><b>${esc(SPD.nice(S.p.name))}</b> <span class="muted">${esc(S.p.cls || '')}</span><button type="button" class="btn ghost sm" id="nOther">${esc(t('spv_change'))}</button></div>`; $('nOther').onclick = () => { pick(null); $('nQ').focus(); }; return; }
    $('nWho').innerHTML = `<div class="spv-field"><label for="nQ">${esc(t('spv_who'))}</label><input type="search" id="nQ" autocomplete="off" aria-describedby="nQh"><small id="nQh" role="status">${esc(t('spv_who_h'))}</small></div><div class="spv-hits" id="nHits" hidden></div>`;
    $('nQ').oninput = (e) => {
      const w = key(e.target.value).split(/\s+/).filter(Boolean), on = w.join('').length > 1;
      const l = on ? PEOPLE[S.kind].filter(p => w.every(x => key(`${p.name} ${p.cls || ''}`).includes(x))) : [], top = l.slice(0, 8);
      $('nHits').hidden = !top.length; $('nHits').innerHTML = top.map((p, i) => `<button type="button" data-i="${i}"><span>${esc(SPD.nice(p.name))}</span><small>${esc(p.cls || p.jobs?.[0]?.job || '')}</small></button>`).join('');
      $('nQh').textContent = !on ? t('spv_who_h') : !l.length ? t('spv_none') : l.length > 8 ? fill(t('spv_more'), { n: l.length - 8 }) : '';
      $('nHits').querySelectorAll('[data-i]').forEach(b => { b.onclick = () => { pick(top[b.dataset.i]); $('fName')?.focus(); }; });
    };
  }
  function rest() {
    const p = S.p, el = $('nRest'), staff = S.kind === 'staff'; el.hidden = !p; if (!p) { el.innerHTML = ''; return; }
    if (!p.birth) { el.innerHTML = `<p class="or-note bad">${esc(t('spv_e_birth'))}</p>`; return; }
    const uz = (p.jobs || []).map(j => [j.job, j.emp].filter(Boolean).join(' (') + (j.emp ? ')' : '')).join(', ');
    const hint = p.father && !SPD.isPatr(p.father) ? fill(t('spv_father'), { x: p.father }) : t('spv_name_h');
    el.innerHTML = `<section class="card or-card"><h2>${esc(t('spv_s2'))}</h2>
      <div class="spv-field"><label for="fName">${esc(t('spv_name'))}</label><input id="fName" maxlength="120" value="${esc(S.name)}" aria-describedby="fNameH"><small id="fNameH">${esc(hint)}</small></div>
      <dl class="or-dl"><dt>${esc(t('spv_birth'))}</dt><dd>${dmy(p.birth)}</dd>${staff ? '' : `<dt>${esc(t('spv_cls'))}</dt><dd>${esc(p.cls)}</dd>`}</dl>
      ${staff ? `<div class="spv-field"><label for="fJob">${esc(t('spv_job'))}</label><input id="fJob" maxlength="150" value="${esc(S.job)}" aria-describedby="fJobH"><small id="fJobH">${esc(uz ? fill(t('spv_job_h'), { x: uz }) : t('spv_job_no'))}</small></div><p class="or-note info">${esc(t('spv_check'))}</p>` : ''}
      <div class="or-grid"><div class="spv-field"><label for="fSince">${esc(t('spv_since_' + S.kind))}</label><input type="date" id="fSince" max="${HOME.today}" value="${esc(S.since)}"></div>
        <div class="spv-field"><label for="fLang">${esc(t('spv_lang'))}</label><select id="fLang">${['kaa', 'uz'].map(l => `<option value="${l}"${l === S.lang ? ' selected' : ''}>${esc(t('spv_l_' + l))}</option>`).join('')}</select></div></div>
      <div class="spv-field"><label for="fPlace">${esc(t('spv_place'))}</label><input id="fPlace" maxlength="150" value="${esc(S.place)}" aria-describedby="fPlaceH"><small id="fPlaceH">${esc(t('spv_place_h'))}</small></div></section>
      <section class="card or-card"><h2>${esc(t('spv_s3'))}</h2>${HOME.next ? '' : `<p class="or-note info">${esc(t('spv_no_first'))}</p>`}<div class="spv-field" style="max-width:240px"><label for="fNo">${esc(t('spv_no'))}</label><input id="fNo" inputmode="numeric" maxlength="5" value="${HOME.next || ''}" aria-describedby="fNoH"></div><small class="muted" id="fNoH">${esc(fill(t('spv_no_h'), { d: dmy(HOME.today) }))}</small>
      <div class="or-acts"><button type="button" class="btn" id="fGo">${icon('certDoc', 17)} ${esc(t('spv_issue'))}</button><small class="muted">${esc(t('spv_issue_h'))}</small></div></section>`;
    const on = (id, f) => { $(id).oninput = (e) => { f(e.target.value); prev(); }; };
    on('fName', v => { S.name = v; }); on('fSince', v => { S.since = v; }); on('fPlace', v => { S.place = v; });
    if (staff) on('fJob', v => { S.job = v; S.typed = true; });
    // another language brings the job in that language, unless the person typed their own words
    $('fLang').onchange = (e) => { S.lang = e.target.value; if (staff && !S.typed) { S.job = SPD.job(p, S.lang); $('fJob').value = S.job; } prev(); };
    busy($('fGo'), async () => {
      const id = await call('spv_issue', { p: { kind: S.kind, id: String(p.id), no: $('fNo').value.trim(), lang: S.lang, name: S.name, job: staff ? S.job : null, since: S.since || null, place: S.place } });
      location.hash = '#p' + id;
    });
  }
  pick(null);
}

/* ---------- one paper ---------- */
function viewPaper(o) {
  const d = o.data, rows = [['spv_' + o.kind, d.name], ['spv_birth', dmy(d.birth)], ['spv_cls', d.cls], ['spv_job', d.job], ['spv_since', d.since && dmy(d.since)], ['spv_to', d.place], ['spv_lang', t('spv_l_' + d.lang)], ['spv_date', dmy(o.day)], ['spv_by', o.by], ['spv_why', o.cancel_note]];
  $('view').innerHTML = `${back()}<div class="or-head"><h1>${esc(t('spv_paper'))} № ${o.no} ${badge(o.status)}</h1></div><div class="spv-cols"><div>
    ${o.status === 'issued' ? `<section class="card or-card"><h2>${esc(t('spv_print'))}</h2><p>${esc(t('spv_print_h'))}</p><div class="or-acts"><button type="button" class="btn" data-make="pdf">${icon('file', 16)} PDF</button><button type="button" class="btn ghost" data-make="docx">${icon('download', 16)} Word</button></div></section>` : ''}
    <section class="card or-card"><dl class="or-dl">${rows.filter(r => r[1]).map(([k, v]) => `<dt>${esc(t(k))}</dt><dd>${esc(v)}</dd>`).join('')}</dl>
      <div class="or-qr">${QR.svg(SPD.URLV + o.code, { ecl: 'M', border: 1 })}<div><b>${esc(ORD.fmtCode(o.code))}</b><a href="/verify/spravka/?c=${esc(o.code)}" target="_blank" rel="noopener">${esc(t('spv_qr'))}</a></div></div></section>
    ${o.status === 'issued' ? `<div class="or-acts or-end"><button type="button" class="btn ghost or-red" id="pCancel">${esc(t('spv_cancel'))}</button></div>` : ''}</div>
    <aside class="spv-side"><section class="card"><div class="spv-sheet">${sheet(o)}</div></section></aside></div>`;
  $('view').querySelectorAll('[data-make]').forEach(btn => busy(btn, async () => {
    const kind = btn.dataset.make, old = btn.innerHTML, win = kind === 'pdf' ? window.open('', '_blank') : null;   // opened at the press, or the browser blocks it
    btn.textContent = t('spv_making');
    try {
      const title = `${t('spv_paper')} № ${o.no}`, file = `Maglumatnama-${o.no}-${o.day}.${kind}`;
      if (kind === 'docx') downloadBlob(await ORD.toWord([SPD.blocks(o)], title), file);
      else { const blob = new Blob([await ORD.toPdf([SPD.blocks(o)], title)], { type: 'application/pdf' }); if (win && !win.closed) win.location = URL.createObjectURL(blob); else downloadBlob(blob, file); }
    } catch (e) { win?.close(); throw e; } finally { btn.innerHTML = old; }
  }));
  if ($('pCancel')) $('pCancel').onclick = () => {
    const g = document.createElement('dialog');
    g.innerHTML = `<form novalidate><h2>${esc(t('spv_cancel'))}: № ${o.no}</h2><p class="muted">${esc(t('spv_cancel_h'))}</p><label for="cWhy">${esc(t('spv_why'))}</label><textarea id="cWhy" maxlength="300" rows="3"></textarea>
      <div class="or-acts or-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn or-redb">${esc(t('spv_cancel'))}</button></div></form>`;
    document.body.appendChild(g); g.showModal(); g.addEventListener('close', () => g.remove()); g.querySelector('[data-x]').onclick = () => g.close();
    g.querySelector('form').onsubmit = async (e) => { e.preventDefault(); const b = g.querySelector('[type=submit]'); b.disabled = true;
      try { await call('spv_cancel', { p_id: o.id, p_note: $('cWhy').value }); g.close(); await route(); } catch (x) { toast(errText(x), 'err'); b.disabled = false; } };
  };
}
