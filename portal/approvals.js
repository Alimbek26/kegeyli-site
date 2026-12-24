/* ===== Approvals (approvals.html, administrators): everything that waits for a yes, in one place =====
   AP.kinds is the list of what can be approved here. A kind has: icon, label, load() → { wait, past }, card(item) → the line in the list,
   open(item, box) → the detail with its own buttons. First kind: certificates sent in by students (sql/190: cu_queue, cu_review).
   To add another kind, add an entry to AP.kinds and its number to menu_counts(); work that still has its own page is shown as links (MENU_AT, config.js).
   The checks are those of the Import tab: warnsOf / attachTo / dupOf / loadStudents of certs-import.js. Labels ap_* and cu_* in cert-up-i18n.js, styles cert-up.css. */
const $ = (id) => document.getElementById(id);
// what certs-import.js expects from certs.js
const fmtD = (d) => (d ? String(d).slice(0, 10).split('-').reverse().join('.') : '');
let ME = null, ADMIN = true, MYHEAD = [], CLSBY = {}, CUR = null;
const AP = { kinds: {}, kind: 'cert', view: 'wait', data: { wait: [], past: [] }, id: null, busy: false };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (ME.profile.role !== 'admin') return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ap_title', ME.profile);
  elsewhere(); document.addEventListener('kq-menu-n', elsewhere);
  $('apTabs').addEventListener('click', (e) => { const b = e.target.closest('[data-v]'); if (b && !AP.busy) { AP.view = b.dataset.v; AP.id = null; draw(); } });
  $('apList').addEventListener('click', (e) => { const b = e.target.closest('[data-i]'); if (b && !AP.busy) pick(b.dataset.i, true); });
  $('apBack').onclick = () => { document.body.classList.remove('ap-open'); $('apList').querySelector('.on')?.focus(); };
  await reload();
})();

// numbers of the other pages with waiting work: the same as in the menu
function elsewhere() {
  const rows = Object.entries(MENU_AT).filter(([href]) => href !== 'approvals.html').map(([href, key]) => {
    const n = +(MENU_N[key] || 0), a = document.querySelector(`#nav a[href="${href}"]`);
    return n && a ? `<a href="${href}">${a.querySelector('svg')?.outerHTML || ''}<span>${esc(a.querySelector('span')?.textContent.trim() || href)}</span><b>${n > 99 ? '99+' : n}</b></a>` : '';
  }).join('');
  $('apElse').innerHTML = rows ? `<h2>${esc(t('ap_elsewhere'))}</h2><div>${rows}</div>` : ''; $('apElse').hidden = !rows;
}
async function reload(keep) {
  try { AP.data = await AP.kinds[AP.kind].load(); }
  catch (e) { $('apMain').hidden = true; $('apOff').hidden = false; $('apOff').innerHTML = emptyState('alert', /cu_queue|PGRST202|schema cache/.test(String(e.message || e) + e.code) ? t('ap_off') : niceError(e)); return; }
  if (!keep) AP.id = null;
  draw();
}
const items = () => AP.data[AP.view];
function draw() {
  const k = AP.kinds[AP.kind], l = items();
  $('apTabs').innerHTML = ['wait', 'past'].map(v => `<button type="button" role="tab" aria-selected="${v === AP.view}" class="${v === AP.view ? 'on' : ''}" data-v="${v}">${esc(t('ap_' + v))}${v === 'wait' ? ` <b>${AP.data.wait.length}</b>` : ''}</button>`).join('');
  $('apKind').innerHTML = `${icon(k.icon, 17)} ${esc(t(k.label))}`;
  $('apList').innerHTML = l.map(x => `<li><button type="button" class="ap-row${String(x.id) === String(AP.id) ? ' on' : ''}" data-i="${x.id}"${String(x.id) === String(AP.id) ? ' aria-current="true"' : ''}>${k.card(x)}</button></li>`).join('');
  $('apMain').classList.toggle('none', !l.length);
  $('apEmpty').hidden = !!l.length;
  $('apEmpty').innerHTML = l.length ? '' : AP.view === 'wait' ? emptyState('check', t('ap_none'), { hint: t('ap_none_h') }) : emptyState('clock', t('ap_past_none'));
  if (!l.some(x => String(x.id) === String(AP.id))) { AP.id = null; document.body.classList.remove('ap-open'); $('apBox').innerHTML = ''; if (l.length && matchMedia('(min-width: 901px)').matches) pick(l[0].id); }
}
function pick(id, press) {
  AP.id = id; const x = items().find(i => String(i.id) === String(id)); if (!x) return;
  $('apList').querySelectorAll('.ap-row').forEach(b => { const on = b.dataset.i === String(id); b.classList.toggle('on', on); on ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'); });
  if (press) { document.body.classList.add('ap-open'); if (matchMedia('(max-width: 900px)').matches) scrollTo(0, 0); }
  AP.kinds[AP.kind].open(x, $('apBox'));
}
// after an answer: the next one that waits, on a phone back to the list when none is left
async function next(id) {
  const i = AP.data.wait.findIndex(x => x.id === id), n = AP.data.wait[i + 1] || AP.data.wait[i - 1], open = document.body.classList.contains('ap-open');
  await reload(true); menuCounts().catch(() => {});
  if (n && AP.view === 'wait' && AP.data.wait.some(x => x.id === n.id)) pick(n.id, open);
}

/* ---------- certificates sent in by students ---------- */
const CERTQ = { seen: new Map() };   // id → what was read from the file (kept while the page is open)
const dayAge = (d) => (Date.now() - new Date(d)) / 864e5;
AP.kinds.cert = {
  icon: 'award', label: 'ap_k_cert',
  async load() {
    const [{ data, error }, cls] = await Promise.all([sb.rpc('cu_queue'), sb.from('classes').select('id, name')]);
    if (error) throw error;
    CLSBY = Object.fromEntries((cls.data || []).map(c => [c.id, c])); await loadStudents();
    const l = (data || []).map(x => ({ ...x, d: { kind: x.kind, subject: x.subject, level: x.level || '', result: x.result || '', number: x.cert_number || '', from: x.valid_from || '', to: x.valid_to || '' } }));
    const wait = l.filter(x => x.status === 'waiting');
    // the rows as the Import tab knows them, so that its checks also compare the waiting ones with each other
    IM.rows = wait.map(x => rowOf(x));
    return { wait, past: l.filter(x => x.status !== 'waiting') };
  },
  card(x) {
    return `<span class="ap-ava">${esc(initials(x.student))}</span><span class="ap-row-m"><b>${esc(x.student)}</b><small>${esc([x.class, CUP.title(x.d)].filter(Boolean).join(' · ')) }</small></span>
      <span class="ap-row-r">${x.status === 'waiting' ? esc(ago(x.created_at)) : `<i class="s-${x.status}">${icon(x.status === 'approved' ? 'check' : 'reply', 15)}</i>`}</span>`;
  },
  open: openCert
};
const ago = (d) => { const n = Math.floor(dayAge(String(d).slice(0, 10) + 'T00:00:00')); return n <= 0 ? t('today') : fmtDate(d); };
function rowOf(x) {
  const r = IM.rows.find(o => o.id === x.id) || { id: x.id, on: true, blob: true };   // blob: a file is there, so attachTo() may offer an old record without one
  const got = CERTQ.seen.get(x.id)?.got;
  return Object.assign(r, x.d, { level: x.d.kind === 'ielts' ? CUP.payload(x.d).level : x.d.level, sid: x.student_id, fname: `${x.student} · ${CUP.title(x.d)}`, fam: got?.fam || '', giv: got?.giv || '', hash: CERTQ.seen.get(x.id)?.hash });
}
async function openCert(x, box) {
  const wait = x.status === 'waiting', fresh = x.joined && dayAge(x.joined) < 14;
  box.innerHTML = `<header class="ap-h"><span class="ap-ava big">${esc(initials(x.student))}</span><div><h2><a href="student.html?id=${esc(x.student_id)}">${esc(x.student)}</a></h2>
      <p>${esc([x.class ? t('class_n', { c: x.class }) : '', t('cu_sent_on', { d: fmtDate(x.created_at) })].filter(Boolean).join(' · '))}</p>
      <p class="ap-acc${wait && fresh ? ' new' : ''}">${icon('user', 14)} <span>${esc(t('ap_acc'))}: ${esc(x.email || '—')}${x.joined ? ' · ' + esc(t('ap_joined', { d: fmtDate(x.joined) })) : ''}</span></p></div></header>
    <div class="ap-two"><div class="ap-file"><div class="ap-pages" id="apPages"><div class="cu-wait"><span class="cu-spin"></span><p>${esc(t('cu_reading'))}</p></div></div>
      <div class="ap-file-a"><span class="muted small">${esc(t('ap_zoom'))}</span><button type="button" class="btn ghost sm" id="apTab">${icon('eye', 14)} ${esc(t('ap_newtab'))}</button></div></div>
    <div class="ap-side">${wait ? `<section><h3>${esc(t('ap_checks'))}</h3><ul class="ap-ch" id="apCh" aria-live="polite"></ul></section>
      <section><h3>${esc(t('ap_details'))}</h3><div class="cu-fields" id="apForm"></div></section>` : pastHtml(x)}</div></div>
    ${wait ? `<footer class="ap-foot"><div class="ap-ret" id="apRet" hidden><label for="apWhy">${esc(t('ap_no_h'))}</label><div class="ap-why">${[1, 2, 3, 4].map(i => `<button type="button" class="chip" data-why="${i}">${esc(t('ap_r' + i))}</button>`).join('')}</div>
        <textarea id="apWhy" maxlength="300" rows="2"></textarea></div><p class="cu-err" id="apErr" role="alert" hidden></p>
      <div class="ap-btns"><button type="button" class="btn ghost" id="apNo">${icon('reply', 17)} <span>${esc(t('ap_no'))}</span></button><button type="button" class="btn" id="apOk">${icon('check', 18)} <span>${esc(t('ap_ok'))}</span></button></div></footer>` : ''}`;
  if (wait) {
    CUP.form($('apForm'), x.d, () => { rowOf(x); $('apErr').hidden = true; checks(x); }); checks(x);
    $('apOk').onclick = () => ($('apRet').hidden ? approve(x) : shut());
    $('apNo').onclick = () => ($('apRet').hidden ? askWhy() : giveBack(x));
    $('apRet').querySelectorAll('[data-why]').forEach(b => { b.onclick = () => { $('apWhy').value = t('ap_r' + b.dataset.why); say(''); $('apWhy').focus(); }; });
    $('apWhy').oninput = () => say('');
  }
  await showFile(x);
}
function pastHtml(x) {
  const f = [['cu_kind', t('cu_k_' + x.kind)], ['cu_subject', x.kind === 'nat' || x.kind === 'lang' ? CUP.subjName(x.subject) : ''], ['cu_level', x.level], ['cu_result', x.result], ['cu_number', x.cert_number], ['cu_from', fmtD(x.valid_from)], ['cu_to', fmtD(x.valid_to)]];
  return `<p class="ap-ans s-${esc(x.status)}">${icon(x.status === 'approved' ? 'check' : 'reply', 17)} <span><b>${esc(t('cu_st_' + x.status))}</b> ${esc(t('ap_by', { n: x.reviewer || '—', d: fmtDateTime(x.reviewed_at) }))}</span></p>${x.review_note ? `<p class="cu-note">${esc(x.review_note)}</p>` : ''}
    <dl class="ap-dl">${f.filter(a => a[1]).map(([k, v]) => `<div><dt>${esc(t(k))}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>`;
}
// the file: PDF pages are drawn here (nothing inside a PDF can run), photos are shown as they are
async function showFile(x) {
  const mine = () => String(AP.id) === String(x.id), box = $('apPages');
  try {
    if (!x.file_id) throw new Error('cu: file');
    const j = x.cert_id && x.status === 'approved' ? await filesApi({ action: 'cert-download', cert_id: x.cert_id }) : await filesApi({ action: 'sign-download', id: x.file_id });
    if (!mine()) return;
    $('apTab').onclick = async () => { const w = window.open('', '_blank'); const u = await signedUrl('r2:' + x.file_id).catch(() => j.url); if (w) w.location.href = u; else location.href = u; };
    if (/^image\//.test(x.file_mime || '')) {
      const im = new Image(); im.alt = x.file_name || ''; im.className = 'cu-page'; im.src = j.url; await im.decode(); if (!mine()) return;
      box.replaceChildren(im); saw(x, { photo: true });
    } else {
      let bytes = null; try { const r = await fetch(j.url); if (r.ok) bytes = new Uint8Array(await r.arrayBuffer()); } catch { /* shown in a frame below */ }
      if (!mine()) return;
      if (!bytes) { box.innerHTML = `<iframe class="ap-frame" title="PDF" src="${esc(j.url)}"></iframe>`; saw(x, {}); return; }
      const hold = document.createElement('div'); await CUP.drawPdf(bytes, hold, 1300); if (!mine()) return;
      box.replaceChildren(...hold.children);
      const got = await CUP.readPdf(bytes).catch(() => null), hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(b => b.toString(16).padStart(2, '0')).join('');
      saw(x, { got, hash });
    }
    box.querySelectorAll('.cu-page').forEach(p => { p.tabIndex = 0; p.setAttribute('role', 'button'); p.setAttribute('aria-label', t('ap_zoom')); const z = () => box.classList.toggle('zoom'); p.onclick = z; p.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); z(); } }; });
  } catch (e) { if (mine()) { box.innerHTML = `<p class="cu-err">${icon('alert', 17)} <span>${esc(CUP.why(e))}</span></p>`; saw(x, {}); } }
}
function saw(x, what) { CERTQ.seen.set(x.id, what); if (x.status !== 'waiting') return; rowOf(x); if (String(AP.id) === String(x.id) && $('apCh')) checks(x); }

// what differs between the form and the PDF: [field, value in the PDF]
function diffs(x) {
  const g = CERTQ.seen.get(x.id)?.got; if (!g) return [];
  const p = CUP.payload(x.d), n = (v) => String(v || '').replace(/\s/g, '').toUpperCase();
  return [['kind', g.kind !== x.d.kind], ['subject', g.subject && nameKey(g.subject) !== nameKey(x.d.subject)], ['level', g.level && g.kind !== 'ielts' && n(g.level) !== n(p.level)], ['result', g.result && CUP.num(g.result) !== CUP.num(p.result)],
    ['number', g.number && n(g.number) !== n(p.number)], ['from', g.from && g.from !== p.from], ['to', g.to && x.d.kind !== 'sat' && g.to !== p.to]].filter(a => a[1]).map(a => [a[0], g[a[0]]]);
}
const shown = (k, v) => (k === 'kind' ? t('cu_k_' + v) : k === 'subject' ? CUP.subjName(v) : k === 'from' || k === 'to' ? fmtD(v) : v);
function checks(x) {
  const r = rowOf(x), s = CERTQ.seen.get(x.id), warns = warnsOf(r), need = warns.filter(w => w.ask), to = attachTo(r), df = diffs(x), li = (c, ic, txt, more = '') => `<li class="${c}">${icon(ic, 17)}<span>${esc(txt)}${more}</span></li>`, out = [];
  if (!x.linked) out.push(li('bad', 'alert', t('ap_unlinked')));
  if (!s) out.push(li('note', 'clock', t('cu_reading')));
  else if (s.photo) out.push(li('ask', 'eye', t('ap_c_photo')));
  else if (!s.got) out.push(li('ask', 'eye', t('ap_c_noread')));
  else {
    if (!warns.some(w => w.k === 'name')) out.push(li('ok', 'check', t('ap_c_name', { p: `${s.got.fam} ${s.got.giv}`.trim() })));
    out.push(df.length ? li('bad', 'alert', t('ap_c_diff', { x: df.map(([k, v]) => t({ from: x.d.kind === 'sat' ? 'cu_from_sat' : 'cu_from', kind: 'cu_kind', subject: 'cu_subject', level: 'cu_level', result: 'cu_result', number: 'cu_number', to: 'cu_to' }[k]) + ' ' + shown(k, v)).join(', ') }), ` <button type="button" class="btn sm" data-use>${esc(t('ap_use'))}</button>`) : li('ok', 'check', t('ap_c_same')));
  }
  warns.forEach(w => out.push(li(w.ask ? 'bad' : 'note', w.ask ? 'alert' : 'clock', t('ci_w_' + w.k, w.v))));
  if (to) out.push(li('note', 'file', t('ap_c_attach', { c: certName(to) })));
  else if (!warns.some(w => ['dup', 'number', 'empty', 'near', 'twice'].includes(w.k))) out.push(li('ok', 'check', t('ap_c_new')));
  if (x.joined && dayAge(x.joined) < 14) out.push(li('ask', 'user', t('ap_new_acc')));
  out.push(li('note', 'help', t('ap_c_qr')));
  const sig = need.length ? sigOf(need, r) : '', okd = !need.length || x.okd === sig;
  $('apCh').innerHTML = out.join('') + (need.length ? `<li class="ap-sure"><label><input type="checkbox" id="apSure"${okd ? ' checked' : ''}> <span>${esc(t('ap_sure'))}</span></label></li>` : '');
  if ($('apSure')) $('apSure').onchange = (e) => { x.okd = e.target.checked ? sig : null; checks(x); $('apSure')?.focus(); };
  const use = $('apCh').querySelector('[data-use]'); if (use) use.onclick = () => { df.forEach(([k, v]) => { x.d[k] = v; }); CUP.form($('apForm'), x.d, () => { rowOf(x); $('apErr').hidden = true; checks(x); }); rowOf(x); checks(x); };
  $('apForm').querySelectorAll('[data-f]').forEach(el => el.classList.toggle('diff', df.some(d => d[0] === el.dataset.f)));
  if ($('apRet').hidden) $('apOk').disabled = AP.busy || !x.linked || !s || !okd;
}
const say = (m) => { $('apErr').textContent = m; $('apErr').hidden = !m; };
function okLook(back) { $('apOk').innerHTML = `${back ? icon('arrowLeft', 17) : icon('check', 18)} <span>${esc(t(back ? 'cancel' : 'ap_ok'))}</span>`; $('apOk').classList.toggle('ghost', back); }
function askWhy() { $('apRet').hidden = false; $('apNo').classList.add('red'); $('apNo').querySelector('span').textContent = t('ap_no_go'); okLook(true); $('apOk').disabled = false; $('apWhy').focus(); }
function shut() { const x = items().find(i => String(i.id) === String(AP.id)); $('apRet').hidden = true; say(''); $('apNo').classList.remove('red'); $('apNo').querySelector('span').textContent = t('ap_no'); okLook(false); checks(x); }
async function answer(x, args, ok) {
  AP.busy = true; $('apOk').disabled = $('apNo').disabled = true; say('');
  try {
    if (args.p_ok) {   // the portal may have changed since the page was opened
      const plan = () => { const r = rowOf(x), l = asks(r); return (l.length ? sigOf(l, r) : '') + '|' + (attachTo(r)?.id || ''); }, was = plan();
      await loadStudents(); if (plan() !== was) { x.okd = null; AP.busy = false; $('apNo').disabled = false; checks(x); return say(t('ap_changed')); }
      args.p_attach = attachTo(rowOf(x))?.id || null;
    }
    const { error } = await sb.rpc('cu_review', { p_id: x.id, p: null, p_note: null, p_attach: null, p_sure: false, ...args }); if (error) throw error;
    toast(t(ok, { s: x.student })); AP.busy = false; await next(x.id);
  } catch (e) {
    AP.busy = false; const m = String(e.message || e);
    if (/cu: (gone|already)/.test(m)) { toast(CUP.why(e), 'err'); return reload(); }
    if (/cu: duplicate/.test(m)) await loadStudents().catch(() => {});
    if ($('apNo')) { $('apNo').disabled = false; if ($('apRet').hidden) checks(x); else $('apOk').disabled = false; say(CUP.why(e)); }
  }
}
function approve(x) {
  const bad = CUP.problem(x.d); if (bad) { say(t(bad[0])); return CUP.mark($('apForm'), bad[1]); }
  return answer(x, { p_ok: true, p: CUP.payload(x.d), p_sure: asks(rowOf(x)).length > 0 }, 'ap_done_ok');
}
function giveBack(x) {
  const why = $('apWhy').value.trim(); if (why.length < 3) { say(t('ap_e_reason')); return $('apWhy').focus(); }
  return answer(x, { p_ok: false, p_note: why }, 'ap_done_no');
}
