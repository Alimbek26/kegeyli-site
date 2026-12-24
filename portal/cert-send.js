/* ===== A student sends in a certificate (profile.html#certificates) =====
   sql/190: cu_send / cu_withdraw; the record is taken from the account in the database, never from this page. Files: r2Upload with purpose
   cert-upload (private; the files function looks at the bytes). An administrator answers on approvals.html. Labels cu_* in cert-up-i18n.js,
   styles cert-up.css, shared parts cert-up-core.js (CUP). mountCertSend(box, ME) is called by profile.js. */
const CS = { box: null, me: null, sid: null, name: '', rows: [], d: null, dlg: null, busy: false };
async function mountCertSend(box, me) {
  CS.box = box; CS.me = me;
  const [st, up] = await Promise.all([sb.from('students').select('id, full_name').eq('profile_id', me.user.id).maybeSingle(), readSent()]);
  if (up.error) return;   // sql/190 has not been run: the page stays as it was
  CS.sid = st.data?.id || null; CS.name = st.data?.full_name || ''; CS.rows = up.data || [];
  drawSent(); box.hidden = false;
  box.addEventListener('click', onSentClick);
  if (new URLSearchParams(location.search).get('add') === '1' && CS.sid) openSend();
}
const readSent = () => sb.from('cert_uploads').select('*').eq('profile_id', CS.me.user.id).order('created_at', { ascending: false });
function drawSent() {
  const old = localDay(-30), rows = CS.rows.filter(r => r.status !== 'approved' || String(r.reviewed_at).slice(0, 10) >= old);   // approved ones are in the list of certificates; here only the news
  const ic = { waiting: 'clock', approved: 'check', returned: 'reply' };
  CS.box.innerHTML = `<div class="cu-hero"><span class="cu-hero-ic">${icon('upload', 24)}</span><div><h3>${esc(t('cu_h'))}</h3><p>${esc(t(CS.sid ? 'cu_p' : 'cu_nolink'))}</p></div>
      ${CS.sid ? `<button type="button" class="btn" data-cu="add">${icon('plus', 17)} ${esc(t('cu_add'))}</button>` : ''}</div>
    ${rows.length ? `<h3 class="oc-h">${icon('send', 16)} ${esc(t('cu_mine'))} <small class="muted">${rows.length}</small></h3><ul class="cu-list">${rows.map(r => `<li class="cu-it s-${esc(r.status)}">
      <span class="cu-st">${icon(ic[r.status], 15)} ${esc(t('cu_st_' + r.status))}</span>
      <div class="cu-it-m"><b>${esc(CUP.title({ ...r, from: r.valid_from }))}</b><small class="muted">${esc(t('cu_sent_on', { d: fmtDate(r.created_at) }))}${r.sent ? ' · ' + esc(t('cu_fixed')) : ''}</small></div>
      ${r.status === 'returned' && r.review_note ? `<p class="cu-note">${esc(r.review_note)}</p>` : ''}
      <div class="cu-it-a">${r.status !== 'approved' && r.file_id ? `<button type="button" class="btn ghost sm" data-cu="see" data-id="${r.id}">${icon('eye', 14)} ${esc(t('cu_see'))}</button>` : ''}
        ${r.status === 'returned' ? `<button type="button" class="btn sm" data-cu="again" data-id="${r.id}">${icon('upload', 14)} ${esc(t('cu_again'))}</button>` : ''}
        ${r.status === 'waiting' ? `<button type="button" class="btn ghost sm" data-cu="back" data-id="${r.id}">${esc(t('cu_back'))}</button>` : ''}</div></li>`).join('')}</ul>` : ''}
    <p class="muted small cu-priv">${icon('lock', 14)} ${esc(t('cu_priv'))}</p>`;
}
async function onSentClick(e) {
  const b = e.target.closest('[data-cu]'); if (!b) return;
  const a = b.dataset.cu, r = CS.rows.find(x => String(x.id) === b.dataset.id);
  if (a === 'add') return openSend();
  if (a === 'see') { const w = window.open('', '_blank'); try { const u = await signedUrl('r2:' + r.file_id); if (w) w.location.href = u; else location.href = u; } catch (err) { w?.close(); toast(CUP.why(err), 'err'); } return; }
  if (a === 'again') return openSend(r);
  if (a === 'back' && await ask(t('cu_back_q'), { danger: true, ok: t('cu_back') })) {
    b.disabled = true;
    try { await takeBack(r.id); toast(t('cu_backed')); } catch (err) { toast(CUP.why(err), 'err'); }
    refreshSent();
  }
}
async function takeBack(id) {
  const { data, error } = await sb.rpc('cu_withdraw', { p_id: id }); if (error) throw error;
  if (data) filesApi({ action: 'delete', id: data }).catch(() => {});
}
async function refreshSent() { const { data } = await readSent(); if (data) { CS.rows = data; drawSent(); } }

/* ---------- the window: 1 file, 2 details, then "sent" ---------- */
function openSend(old) {
  CS.d = { kind: old?.kind || 'nat', subject: old?.subject || '', level: old?.level || '', result: old?.result || '', number: old?.cert_number || '', from: old?.valid_from || '', to: old?.valid_to || '', old: old?.id || null };
  let g = CS.dlg;
  if (!g) {
    g = CS.dlg = document.createElement('dialog'); g.className = 'cu-dlg'; g.setAttribute('aria-labelledby', 'cuT'); document.body.append(g);
    g.addEventListener('cancel', (e) => { if (CS.busy) e.preventDefault(); });
    g.addEventListener('close', () => { if (CS.d?.url) URL.revokeObjectURL(CS.d.url); CS.d = null; g.innerHTML = ''; });
    ['dragenter', 'dragover'].forEach(k => g.addEventListener(k, (e) => { e.preventDefault(); g.querySelector('.cu-pick')?.classList.add('on'); }));
    ['dragleave', 'drop'].forEach(k => g.addEventListener(k, (e) => { e.preventDefault(); g.querySelector('.cu-pick')?.classList.remove('on'); }));
    g.addEventListener('drop', (e) => { if (g.querySelector('.cu-pick') && e.dataTransfer.files[0]) takeFile(e.dataTransfer.files[0]); });
  }
  step1(); if (!g.open) g.showModal();
}
const cuHead = (n, k) => `<header class="cu-head"><div><small>${esc(t('cu_step', { a: n, b: 2 }))}</small><h2 id="cuT">${esc(t(k))}</h2></div><button type="button" class="iconbtn" data-x aria-label="${esc(t('cu_close'))}">${icon('x', 20)}</button><i class="cu-bar"><b style="width:${n * 50}%"></b></i></header>`;
function closeOn(g) { g.querySelectorAll('[data-x]').forEach(b => { b.onclick = () => { if (!CS.busy) g.close(); }; }); }
function step1(err) {
  const g = CS.dlg;
  g.innerHTML = `${cuHead(1, 'cu_t1')}<div class="cu-body">
    ${err ? `<p class="cu-err" role="alert">${icon('alert', 17)} ${esc(err)}</p>` : ''}
    <div class="cu-pick"><label class="cu-big cam"><input type="file" accept="image/*" capture="environment">${icon('camera', 30)}<b>${esc(t('cu_photo'))}</b></label>
      <label class="cu-big"><input type="file" accept="application/pdf,image/jpeg,image/png,.pdf,.jpg,.jpeg,.png">${icon('file', 30)}<b>${esc(t('cu_file'))}</b><small>${esc(t('cu_file_s'))}</small></label>
      <span class="cu-drop">${esc(t('cu_drop'))}</span></div>
    <ul class="cu-tips"><li>${icon('star', 16)} <span>${esc(t('cu_tip1'))}</span></li><li>${icon('sun', 16)} <span>${esc(t('cu_tip2'))}</span></li></ul></div>`;
  closeOn(g); g.querySelectorAll('input[type=file]').forEach(i => { i.onchange = () => { if (i.files[0]) takeFile(i.files[0]); }; });
}
async function takeFile(f) {
  const d = CS.d, g = CS.dlg, pdf = f.type === 'application/pdf' || /\.pdf$/i.test(f.name), pic = /^image\//.test(f.type) || /\.(jpe?g|png|heic|heif|webp)$/i.test(f.name);
  if (!pdf && !pic) return step1(t('cu_e_type'));
  if (f.size > (pdf ? CUP.MAX : 40 * 1048576)) return step1(t('cu_e_big'));   // photos become smaller below
  g.querySelector('.cu-body').innerHTML = `<div class="cu-wait"><span class="cu-spin"></span><p>${esc(t('cu_reading'))}</p></div>`;
  if (d.url) URL.revokeObjectURL(d.url);
  Object.assign(d, { url: null, raw: null, pdf: null, small: false, got: null, turn: 0 });
  try {
    if (pdf) {
      const bytes = new Uint8Array(await f.arrayBuffer()), page = document.createElement('div');
      await CUP.drawPdf(bytes, page, 900, 1);   // also shows that it is a PDF that opens
      d.got = await CUP.readPdf(bytes).catch(() => null);
      const small = await compressPdf(bytes); d.file = new File([small], f.name, { type: 'application/pdf' }); d.pdf = page;
      if (d.got) ['kind', 'subject', 'level', 'result', 'number', 'from', 'to'].forEach(k => { d[k] = d.got[k] || ''; });
    } else { d.raw = f; await setPhoto(); }
  } catch (e) { if (CS.d === d && g.open) step1(t('cu_e_open')); return; }
  if (CS.d === d && g.open) step2();
}
async function setPhoto() {
  const d = CS.d, p = await CUP.photo(d.raw, d.turn);
  if (d.url) URL.revokeObjectURL(d.url);
  d.file = p.file; d.small = p.small; d.url = URL.createObjectURL(p.file);
}
function step2(err) {
  const d = CS.d, g = CS.dlg, inPdf = d.got ? `${d.got.fam} ${d.got.giv}`.trim() : '', other = inPdf && CS.name && namePair(inPdf, CS.name) < NAME_OK;
  g.innerHTML = `${cuHead(2, 'cu_t2')}<div class="cu-body two">
    <div class="cu-prev"><div class="cu-prev-p">${d.url ? `<img src="${d.url}" alt="">` : ''}</div><div class="cu-prev-a">
      ${d.url ? `<button type="button" class="btn ghost sm" data-turn>${icon('reply', 14)} ${esc(t('cu_turn'))}</button>` : ''}<button type="button" class="btn ghost sm" data-other>${esc(t('cu_other'))}</button></div></div>
    <div class="cu-form"><p class="cu-say${d.got ? ' ok' : ''}">${icon(d.got ? 'check' : 'edit', 16)} <span>${esc(t(d.got ? 'cu_got' : 'cu_notgot'))}</span></p>
      ${other ? `<p class="cu-err">${icon('alert', 17)} <span>${esc(t('cu_name', { p: inPdf }))}</span></p>` : ''}${d.small ? `<p class="cu-warn">${icon('alert', 17)} <span>${esc(t('cu_small'))}</span></p>` : ''}
      <div class="cu-fields"></div></div></div>
    <footer class="cu-foot"><p class="cu-err" role="alert" id="cuErr" hidden></p><button type="button" class="btn" data-send>${icon('send', 17)} <span>${esc(t('cu_send'))}</span></button></footer>`;
  if (d.pdf) g.querySelector('.cu-prev-p').append(d.pdf);
  CUP.form(g.querySelector('.cu-fields'), d, () => { $('cuErr').hidden = true; });
  if (err) { $('cuErr').textContent = err; $('cuErr').hidden = false; }
  closeOn(g);
  g.querySelector('[data-other]').onclick = () => { if (!CS.busy) step1(); };
  const turn = g.querySelector('[data-turn]'); if (turn) turn.onclick = async () => { if (CS.busy) return; turn.disabled = true; d.turn = (d.turn + 1) % 4; await setPhoto(); g.querySelector('.cu-prev-p img').src = d.url; turn.disabled = false; };
  g.querySelector('[data-send]').onclick = sendIt;
}
async function sendIt() {
  const d = CS.d, g = CS.dlg, b = g.querySelector('[data-send]'), lab = b.querySelector('span'), bad = CUP.problem(d);
  if (CS.busy) return;
  const say = (m) => { $('cuErr').textContent = m; $('cuErr').hidden = false; };
  if (bad) { say(t(bad[0])); return CUP.mark(g, bad[1]); }
  if (d.file.size > CUP.MAX) return say(t('cu_e_big'));
  CS.busy = true; b.disabled = true; $('cuErr').hidden = true; g.classList.add('busy');
  let up = null;
  try {
    lab.textContent = t('cu_sending', { p: 0 });
    up = await r2Upload(d.file, { purpose: 'cert-upload', name: d.file.name, onPct: (p) => { lab.textContent = t('cu_sending', { p: Math.min(99, Math.round(p * 100)) }); } });
    const { error } = await sb.rpc('cu_send', { p_file: up.id, p: CUP.payload(d) }); if (error) throw error;
    if (d.old) await takeBack(d.old).catch(() => {});   // the returned one is replaced
    done();
  } catch (e) {
    if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {});
    say(CUP.why(e)); b.disabled = false; lab.textContent = t('cu_send');
  } finally { CS.busy = false; g.classList.remove('busy'); }
  refreshSent();
}
function done() {
  const g = CS.dlg;
  g.innerHTML = `<div class="cu-body cu-done"><span class="cu-tick">${icon('check', 40)}</span><h2 id="cuT">${esc(t('cu_done_h'))}</h2><p>${esc(t('cu_done_p'))}</p>
    <div><button type="button" class="btn" data-x>${esc(t('cu_close'))}</button><button type="button" class="btn ghost" data-more>${icon('plus', 16)} ${esc(t('cu_more'))}</button></div></div>`;
  closeOn(g); g.querySelector('[data-more]').onclick = () => openSend(); g.querySelector('[data-x]').focus();
}
