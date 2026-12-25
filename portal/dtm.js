// DTM tests for teachers of OTHER schools (dtm.html, sql/116). Labels dtm-i18n.js (gx_) + bank-i18n.js (qb_), styles dtm.css (gx-).
// Sign up (e-mail + password, school) → an admin approves (guests.html) → choose parts → booklets, answer sheets, keys (bank-paper.js BP).
// The page reads no table: only gx_* functions. One copy = one booklet credit; credits are added by an admin after a payment.
const $ = (id) => document.getElementById(id);
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const PARTS = ['ona', 'mam', 'tar', 'b1', 'b2'];
let ME = null, OPT = {}, LIST = [], MODE = location.hash === '#signup' ? 'up' : 'in';   // #signup: from the portal's registration page (Guest)
function errText(e) {
  const m = String(e?.message || e || ''), map = [['account not approved', 'gx_e_appr'], ['not enough booklets', 'gx_short'], ['daily limit', 'gx_e_day'], ['too few copies', 'gx_e_min'], ['too many copies', 'gx_e_copies'],
    ['not ready', 'gx_notready'], ['too many versions', 'gx_e_vers'], ['block subjects', 'gx_e_block'], ['school accounts', 'gx_member'], ['name and school', 'gx_e_fields'], ['Invalid login', 'gx_e_login'],
    ['not confirmed', 'gx_e_confirm'], ['no such booklet', 'qb_fx_e_book'], ['no such question', 'qb_fx_e_book'], ['option not found', 'qb_fx_e_opt'], ['already registered', 'gx_e_exists'], ['Password should', 'gx_e_pw'], ['choose a part', 'qb_x_pick']];
  const hit = map.find(([k]) => m.includes(k)); return hit ? t(hit[1]) : niceError(e);
}
const fld = (id, label, type = 'text', extra = '') => `<label class="gx-f">${esc(t(label))}<input id="${id}" type="${type}" ${extra}></label>`;

/* ---------- not signed in: what it is + sign in / create an account ---------- */
function viewOut(note) {
  $('gxOut').hidden = true;
  $('view').innerHTML = `<section class="gx-hero"><h1>${esc(t('gx_title'))}</h1><p>${esc(t('gx_intro'))}</p>
      <ol class="gx-steps">${['gx_s1', 'gx_s2', 'gx_s3', 'gx_s4'].map((k, i) => `<li><b>${i + 1}</b><span>${esc(t(k))}</span></li>`).join('')}</ol></section>
    <section class="card gx-auth"><div class="qb-chips gx-mode" role="group">${['in', 'up'].map(k => `<button type="button" class="chip${MODE === k ? ' on' : ''}" data-m="${k}" aria-pressed="${MODE === k}">${esc(t('gx_' + k))}</button>`).join('')}</div>
      ${note ? `<p class="gx-note">${esc(note)}</p>` : ''}
      <div data-pr-google="dtm.html"></div>
      <form id="gxF" novalidate>${MODE === 'up' ? fld('fN', 'gx_name', 'text', 'autocomplete="name" maxlength="120" required') + fld('fS', 'gx_school', 'text', 'maxlength="160" required')
        + `<div class="gx-2">${fld('fR', 'gx_region', 'text', 'maxlength="120"')}${fld('fP', 'gx_phone', 'tel', 'autocomplete="tel" maxlength="30" placeholder="+998"')}</div>` : ''}
        ${fld('fE', 'gx_email', 'email', 'autocomplete="email" required')}${fld('fW', 'gx_pw', 'password', `autocomplete="${MODE === 'up' ? 'new-password' : 'current-password'}" minlength="8" required`)}
        <p class="ask-err" hidden></p><button class="btn gx-go">${esc(t('gx_' + MODE))}</button>
        ${MODE === 'in' ? `<a class="gx-small" href="forgot.html">${esc(t('gx_forgot'))}</a>` : ''}</form></section>`;
  prMountGoogle();   // Google / Apple / Telegram: the first visit then asks for the name and school (viewDetails)
  document.querySelectorAll('[data-m]').forEach(b => { b.onclick = () => { MODE = b.dataset.m; viewOut(); }; });
  $('gxF').onsubmit = async (e) => {
    e.preventDefault(); const er = e.target.querySelector('.ask-err'), go = e.target.querySelector('.gx-go'), v = (id) => ($(id)?.value || '').trim();
    er.hidden = true; const fail = (x) => { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; go.disabled = false; };
    if (!/^\S+@\S+\.\S+$/.test(v('fE'))) return fail(t('gx_email') + '?');
    if (v('fW').length < 8) return fail(t('gx_e_pw'));
    go.disabled = true;
    if (MODE === 'in') {
      const { error } = await sb.auth.signInWithPassword({ email: v('fE').toLowerCase(), password: $('fW').value }); if (error) return fail(error);
      return start();
    }
    if (v('fN').length < 3 || v('fS').length < 3) return fail(t('gx_e_fields'));
    const { data, error } = await sb.auth.signUp({ email: v('fE').toLowerCase(), password: $('fW').value,
      options: { emailRedirectTo: prUrl('dtm.html'), data: { full_name: v('fN'), phone: v('fP'), gx_school: v('fS'), gx_region: v('fR') } } });
    if (error) return fail(error);
    if (data?.session) return start();   // e-mail confirmation switched off: signed in at once
    MODE = 'in'; viewOut(t('gx_sent'));
  };
}

/* ---------- signed in, but no details yet (account made elsewhere) ---------- */
function viewDetails(meta) {
  $('view').innerHTML = `<section class="card gx-auth"><h2>${esc(t('gx_reg_h'))}</h2><form id="gxD" novalidate>
      ${fld('fN', 'gx_name', 'text', 'maxlength="120" required')}${fld('fS', 'gx_school', 'text', 'maxlength="160" required')}
      <div class="gx-2">${fld('fR', 'gx_region', 'text', 'maxlength="120"')}${fld('fP', 'gx_phone', 'tel', 'maxlength="30" placeholder="+998"')}</div>
      <p class="ask-err" hidden></p><button class="btn">${esc(t('save'))}</button></form></section>`;
  $('fN').value = meta.full_name || ''; $('fP').value = meta.phone || '';
  $('gxD').onsubmit = async (e) => { e.preventDefault(); const er = e.target.querySelector('.ask-err');
    try { await rpc('gx_register', { p_name: $('fN').value, p_school: $('fS').value, p_region: $('fR').value || null, p_phone: $('fP').value || null }); start(); }
    catch (x) { er.textContent = errText(x); er.hidden = false; } };
}
const msg = (ic, h, p) => { $('view').innerHTML = `<section class="card gx-msg">${emptyState(ic, h)}${p ? `<p class="muted">${p}</p>` : ''}</section>`; hydrateIcons($('view')); };

/* ---------- approved: balance, a new test, my tests ---------- */
const kindTxt = (k) => t('gx_k_' + k);
function viewMain() {
  const a = ME.account, pay = (ME.pay_text || '').trim();
  $('view').innerHTML = `<section class="gx-top">
      <div class="card gx-bal"><span class="muted">${esc(t('gx_bal'))}</span><b id="gxCr">${a.credits}</b><small class="muted">${esc(t('gx_bal_p', { a: a.today, b: ME.per_day }))}</small>
        <small class="muted">${esc(a.school)}</small></div>
      <div class="card gx-buy"><h2>${esc(t('gx_buy'))}</h2><p class="gx-pay">${pay ? esc(pay).replace(/\n/g, '<br>') : esc(t('gx_buy_none'))}</p>
        ${ME.ledger?.length ? `<details class="qb-out"><summary>${esc(t('gx_hist'))}</summary>${ME.ledger.map(l => `<div><b>${l.delta > 0 ? '+' : ''}${l.delta}</b> · ${esc(kindTxt(l.kind))}${l.test ? ` № G${l.test}` : ''} · <span class="muted">${esc(fmtDateTime(l.at))}</span></div>`).join('')}</details>` : ''}</div>
    </section>
    <section class="card" id="gxNew"></section>
    <section class="card"><h2>${esc(t('gx_mine'))}</h2><div id="gxList"><div class="card skel" style="height:90px"></div></div></section>
    <section class="card gx-set" id="gxSet"></section>`;
  welcome(); newForm(); loadList(); setCard();
}
// once, after the admin approved the account: what they got and where to start
function welcome() {
  const a = ME.account, k = 'kq-gx-hi-' + (a.decided_at || '');
  try { if (!a.decided_at || localStorage.getItem(k)) return; } catch { return; }
  $('view').insertAdjacentHTML('afterbegin', `<section class="card gx-hi" role="status"><span class="gx-hi-i">${icon('check', 26)}</span><div><h2>${esc(t('gx_hi_h'))}</h2>
    <p>${esc(t('gx_hi_p', { n: a.credits }))}</p></div><button type="button" class="btn sm ghost" id="gxHi">${esc(t('gx_hi_ok'))}</button></section>`);
  hydrateIcons($('view'));
  $('gxHi').onclick = () => { try { localStorage.setItem(k, '1'); } catch {} $('gxHi').closest('.gx-hi').remove(); };
}
// the guest's own logo on the papers and Telegram notices (sql/119)
function setCard() {
  const a = ME.account, box = $('gxSet');
  box.innerHTML = `<h2>${esc(t('gx_set_h'))}</h2><div class="gx-setg">
    <div class="gx-logo"><span class="gx-lp">${a.logo ? `<img src="${esc(a.logo)}" alt="">` : icon('image', 28)}</span><div><b>${esc(t('gx_logo'))}</b><small class="muted">${esc(t('gx_logo_p'))}</small>
      <div class="gx-acts"><label class="btn sm ghost qb-file">${esc(t(a.logo ? 'gx_logo_ch' : 'gx_logo_add'))}<input type="file" id="gxLogo" accept="image/png,image/jpeg,image/webp"></label>${a.logo ? `<button type="button" class="btn sm ghost danger" id="gxLogoX">${esc(t('gx_logo_rm'))}</button>` : ''}</div></div></div>
    <div class="gx-logo"><span class="gx-lp tg">${icon('send', 26)}</span><div><b>${esc(t(a.tg ? 'gx_tg_on' : 'gx_tg'))}</b><small class="muted">${esc(t('gx_tg_p'))}</small>
      <div class="gx-acts">${a.tg ? `<button type="button" class="btn sm ghost" id="gxTgX">${esc(t('gx_tg_off'))}</button>` : `<button type="button" class="btn sm" id="gxTg">${esc(t('gx_tg_go'))}</button><button type="button" class="btn sm ghost" id="gxTgR" hidden>${esc(t('gx_tg_chk'))}</button>`}</div></div></div></div>`;
  hydrateIcons(box);
  const again = async () => { ME = await rpc('gx_me'); setCard(); };
  $('gxLogo').onchange = async (e) => { const f = e.target.files[0]; if (!f) return;
    try { await rpc('gx_set_logo', { p_logo: await shrink(f) }); toast(t('saved')); await again(); } catch (x) { toast(errText(x), 'err'); } };
  if ($('gxLogoX')) $('gxLogoX').onclick = async () => { try { await rpc('gx_set_logo', { p_logo: null }); await again(); } catch (x) { toast(errText(x), 'err'); } };
  if ($('gxTgX')) $('gxTgX').onclick = async () => { try { await rpc('gx_tg_off'); await again(); } catch (x) { toast(errText(x), 'err'); } };
  if ($('gxTgR')) $('gxTgR').onclick = again;
  if ($('gxTg')) $('gxTg').onclick = async () => {
    const w = window.open('', '_blank');
    try {
      const { data: { session } } = await sb.auth.getSession();
      const [bot, code] = await Promise.all([fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'bot' }),
        headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' } }).then(r => r.json()), rpc('gx_tg_code')]);
      if (!bot.username) throw new Error(t('gx_tg_no'));
      w.location = `https://t.me/${bot.username}?start=${code}`; $('gxTgR').hidden = false;
    } catch (x) { w?.close(); toast(errText(x), 'err'); }
  };
}
// a logo becomes a small picture (at most 240 px) kept as text in the database
async function shrink(file) {
  const im = await createImageBitmap(file), z = Math.min(1, 240 / Math.max(im.width, im.height)), c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(im.width * z)); c.height = Math.max(1, Math.round(im.height * z)); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
  let u = c.toDataURL('image/png'); if (u.length > 80000) u = c.toDataURL('image/jpeg', .85); if (u.length > 88000) throw new Error(t('gx_logo_big'));
  return u;
}
function newForm() {
  const box = $('gxNew'), d0 = new Date(Date.now() + 5 * 36e5).toISOString().slice(0, 10);   // Tashkent day
  const S = { parts: ['mam'], lang: 'uz' };   // the bank is fullest in Uzbek
  box.innerHTML = `<h2>${esc(t('qb_x_new'))}</h2><form id="gxM" novalidate>
      <div class="gx-2"><label class="gx-f">${esc(t('qb_x_title'))}<input name="nm" maxlength="120" value="${esc(t('qb_x_title_d'))}"></label><label class="gx-f">${esc(t('qb_x_date'))}<input name="dt" type="date" value="${d0}"></label></div>
      <label class="gx-f">${esc(t('qb_x_lang'))}<select name="lg">${['uz', 'kaa', 'ru'].map(l => `<option value="${l}"${l === S.lang ? ' selected' : ''}>${esc(t('qb_l_' + l))}</option>`).join('')}</select></label>
      <fieldset><legend>${esc(t('qb_x_parts'))}</legend><div class="qb-chips" id="gxP"></div></fieldset>
      <div class="gx-2" id="gxB"></div>
      <div class="gx-2"><label class="gx-f">${esc(t('qb_x_vers'))}<select name="vr">${Array.from({ length: Math.min(6, ME.max_versions || 6) }, (_, i) => i + 1).map(n => `<option${n === Math.min(4, ME.max_versions || 4) ? ' selected' : ''}>${n}</option>`).join('')}</select><small class="muted">${esc(t('qb_x_vers_p'))}</small></label>
        <label class="gx-f">${esc(t('gx_copies'))}<input name="cp" type="number" min="1" max="${ME.max_copies}" value="30" inputmode="numeric"></label></div>
      <p class="gx-sum" id="gxSum"></p><p class="ask-err" hidden></p><button class="btn" id="gxGo">${esc(t('gx_make'))}</button></form>`;
  const f = $('gxM'), E = f.elements, er = f.querySelector('.ask-err');
  const draw = () => {
    const o = OPT[S.lang] || { m: [], b: [] }, okP = (p) => p[0] === 'b' ? o.b.length > (p === 'b2' ? 1 : 0) : o.m.includes(p);
    S.parts = S.parts.filter(okP);
    ['b1', 'b2'].forEach(k => { if (!S.parts.includes(k) || !o.b.includes(S[k])) S[k] = ''; });   // not a subject that this language does not have (the box would show nothing chosen)
    $('gxP').innerHTML = PARTS.map(p => `<button type="button" class="chip${S.parts.includes(p) ? ' on' : ''}" data-p="${p}" aria-pressed="${S.parts.includes(p)}"${okP(p) ? '' : ` disabled title="${esc(t('gx_notready'))}"`}>${esc(t('qb_p_' + p))}</button>`).join('');
    const bsel = (k) => S.parts.includes(k) ? `<label class="gx-f">${esc(t('gx_' + k))}<select name="${k}"><option value="">${esc(t('gx_pick'))}</option>${o.b.map(s => `<option value="${s}"${S[k] === s ? ' selected' : ''}>${esc(t('qb_s_' + s))}</option>`).join('')}</select></label>` : '';
    $('gxB').innerHTML = bsel('b1') + bsel('b2');
    $('gxP').querySelectorAll('[data-p]').forEach(b => { b.onclick = () => { const p = b.dataset.p, i = S.parts.indexOf(p); i < 0 ? S.parts.push(p) : S.parts.splice(i, 1); draw(); }; });
    f.querySelectorAll('[name=b1],[name=b2]').forEach(x => { x.onchange = () => { S[x.name] = x.value; sum(); }; });
    sum();
  };
  const sum = () => {
    const ps = PARTS.filter(p => S.parts.includes(p)), n = Math.max(0, Math.floor(+E.cp.value || 0)), cr = ME.account.credits, mn = (ME.min_per_version || 1) * (+E.vr.value || 1);   // sql/121: at least N copies for every version
    $('gxSum').innerHTML = ps.length ? `${esc(t('qb_x_sum', { q: BP.total(ps), m: BP.minutes(ps), p: BP.num(BP.maxPts(ps)) }))}<br><b>${esc(t('gx_cost', { n, m: cr }))}</b>${n < mn ? `<br><span class="gx-warn">${esc(t('gx_min', { n: mn, v: +E.vr.value, k: ME.min_per_version || 1 }))}</span>` : ''}${n > cr ? `<br><span class="gx-warn">${esc(t('gx_short'))}</span>` : ''}` : esc(t('qb_x_pick'));
    $('gxGo').disabled = !ps.length || n < 1 || n < mn || n > cr || n > ME.max_copies || ME.account.today >= ME.per_day;
    $('gxGo').textContent = `${t('gx_make')}${n > 0 ? ` (${n})` : ''}`;
  };
  // a failed load is not remembered: choosing the language again asks again
  const load = async () => { const l = S.lang; if (!OPT[l]) { try { OPT[l] = await rpc('gx_options', { p_lang: l }); if (er.dataset.load) { er.hidden = true; delete er.dataset.load; } } catch (x) { er.textContent = errText(x); er.hidden = false; er.dataset.load = '1'; } } draw(); };
  E.lg.onchange = () => { S.lang = E.lg.value; load(); }; E.cp.oninput = sum; E.vr.onchange = sum;
  f.onsubmit = async (e) => {
    e.preventDefault(); er.hidden = true; const go = $('gxGo'); if (go.disabled) return; go.disabled = true;
    const ps = PARTS.filter(p => S.parts.includes(p));
    try {
      const id = await rpc('gx_make', { p_title: E.nm.value.trim() || t('qb_x_title_d'), p_date: E.dt.value || null, p_parts: ps, p_lang: S.lang, p_b1: S.b1 || null, p_b2: S.b2 || null,
        p_versions: +E.vr.value, p_copies: Math.floor(+E.cp.value) });
      toast(t('gx_made')); ME = await rpc('gx_me'); viewMain(); setTimeout(() => document.querySelector(`[data-t="${id}"]`)?.scrollIntoView({ block: 'center' }), 400);
    } catch (x) { er.textContent = errText(x); er.hidden = false; go.disabled = false; }
  };
  ME.account.today >= ME.per_day && (er.textContent = t('gx_e_day'), er.hidden = false);
  load();
}
async function loadList() {
  try { LIST = await rpc('gx_list') || []; } catch (x) { $('gxList').innerHTML = `<p class="qb-note">${esc(errText(x))}</p>`; return; }
  const sub = (x) => [fmtDate(x.held_on), x.parts.map(p => p[0] === 'b' ? t('qb_s_' + x[p]) : t('qb_rs_' + p)).join(', '), t('qb_l_' + x.lang), t('gx_vers_n', { n: x.versions }), t('gx_copies_n', { n: x.copies })].join(' · ');
  $('gxList').innerHTML = LIST.length ? `<p class="muted small">${esc(t('gx_print_how'))}</p>` + LIST.map(x => `<div class="gx-test" data-t="${x.id}"><div><b>№ G${x.id} · ${esc(x.title)}</b><small class="muted">${esc(sub(x))}</small></div>
      <div class="gx-acts">${Array.from({ length: x.versions }, (_, i) => `<button type="button" class="btn sm ghost" data-o="booklet" data-i="${i}">${esc(t('qb_x_book', { n: i + 1 }))}</button>`).join('')}
        <a class="btn sm" href="#t${x.id}/scan">${esc(t('gx_scan', { n: x.results || 0 }))}</a>
        <button type="button" class="btn sm ghost" data-o="sheets">${esc(t('qb_x_sheets'))}</button><button type="button" class="btn sm ghost" data-o="keys">${esc(t('qb_x_keys'))}</button></div></div>`).join('')
    : `<p class="muted">${esc(t('gx_none'))}</p>`;
  $('gxList').querySelectorAll('[data-o]').forEach(b => { b.onclick = async () => {
    const id = +b.closest('[data-t]').dataset.t; b.disabled = true;
    try { const D = await rpc('gx_get', { p_id: id }); const k = b.dataset.o;
      await (k === 'booklet' ? BP.open('booklet', { ...D, one: D.booklets[+b.dataset.i] }, t) : BP.open(k, D, t)); }
    catch (x) { toast(errText(x), 'err'); } finally { b.disabled = false; }
  }; });
}

/* ---------- a mistake in a question of my test (sql/125): the same tool as the school's fixCard in bank-tests.js, with gx_find / gx_fix ---------- */
function gxFixCard(id) {
  if (!$('view') || $('gxFix')) return;
  $('view').insertAdjacentHTML('beforeend', `<div class="card mt" id="gxFix"><h2>${esc(t('qb_fx_title'))}</h2><p class="muted">${esc(t('qb_fx_p'))}</p>
    <form class="qb-fxf" id="gxFxF"><label>${esc(t('qb_r_bk'))}<input name="bk" type="number" min="1" max="6" inputmode="numeric" required></label><label>${esc(t('qb_fx_n'))}<input name="n" type="number" min="1" max="90" inputmode="numeric" required></label><button class="btn">${icon('search', 15)} ${esc(t('qb_fx_find'))}</button></form><div id="gxFxOut"></div></div>`);
  hydrateIcons($('gxFix'));
  $('gxFxF').onsubmit = (e) => { e.preventDefault(); const f = e.target.elements; gxFixShow(id, +f.bk.value, +f.n.value); };
}
async function gxFixShow(id, bk, n) {
  const out = $('gxFxOut'); if (!out) return; out.innerHTML = `<div class="card skel" style="height:120px"></div>`;
  let R; try { R = await rpc('gx_find', { p_test: id, p_booklet: bk, p_n: n }); } catch (x) { out.innerHTML = `<p class="qb-note">${esc(errText(x))}</p>`; return; }
  const it = R.item, LT = 'ABCD', fixed = 'a0' in it || it.v;
  out.innerHTML = `<div class="qb-fx">
      <p class="muted small">${esc(t('qb_x_book', { n: R.booklet }))} · ${esc(t('qb_fx_no', { n: it.n }))} · ${esc(t('qb_p_' + it.part))}</p>
      ${it.xt ? `<div class="qb-px open">${QM.html(it.xt, { br: 1 })}</div>` : ''}<p class="qb-fxq">${QM.html(it.p, { br: 1 })}</p>${it.g ? `<img class="qb-img" src="${esc(it.g)}" alt="">` : ''}
      <ol class="qb-fxo">${it.o.map((o, i) => `<li class="${!it.v && i === it.a ? 'ok' : ''}${'a0' in it && i === it.a0 ? ' was' : ''}"><b>${LT[i]})</b> ${QM.html(o)}${!it.v && i === it.a ? ` <span class="qb-tag">${esc(t('qb_fx_right'))}</span>` : ''}${'a0' in it && i === it.a0 && i !== it.a ? ` <small class="muted">${esc(t('qb_fx_was'))}</small>` : ''}</li>`).join('')}</ol>
      ${it.v ? `<p class="qb-note">${icon('alert', 16)} ${esc(t('qb_fx_voided'))}</p>` : ''}
      <p class="muted small">${esc(t('qb_fx_count', { b: R.booklets, r: R.results }))}</p>
      <div class="qb-fxa"><button type="button" class="btn sm" data-fx="key">${esc(t('qb_fx_key'))}</button>
        ${it.v ? '' : `<button type="button" class="btn sm ghost danger" data-fx="void">${esc(t('qb_fx_void'))}</button>`}
        ${fixed ? `<button type="button" class="btn sm ghost" data-fx="undo">${esc(t('qb_fx_undo'))}</button>` : ''}</div>
      ${R.fixes.length ? `<details class="qb-out"><summary>${esc(t('qb_fx_hist', { n: R.fixes.length }))}</summary>${R.fixes.map(f => `<div><b>${esc(t('qb_fx_a_' + f.action))}</b>${f.answer ? ': ' + esc(f.answer) : ''} · ${esc(fmtDateTime(f.at))}<br><span class="muted">${esc(t('qb_fx_done', { r: f.results, c: f.changed }))}${f.note ? ' · ' + esc(f.note) : ''}</span></div>`).join('')}</details>` : ''}
    </div>`;
  // after a fix the keys and the points changed: read the test again, then show the question once more
  const run = async (action, letter, note) => {
    try { const r = await rpc('gx_fix', { p_test: id, p_booklet: bk, p_n: n, p_action: action, p_letter: letter ?? null, p_note: note || null });
      toast(t('qb_fx_done', { r: r.results, c: r.changed })); await viewScan(id); gxFixCard(id); gxFixShow(id, bk, n); } catch (x) { toast(errText(x), 'err'); }
  };
  out.querySelectorAll('[data-fx]').forEach(b => { b.onclick = async () => {
    const k = b.dataset.fx;
    if (k === 'undo') { if (await ask(t('qb_fx_undo_q'))) run('undo'); return; }
    if (k === 'void') { if (await ask(t('qb_fx_void_q', { r: R.results }), { danger: true })) run('void'); return; }
    const d = document.createElement('dialog'); d.className = 'qb-dlg';
    d.innerHTML = `<form method="dialog"><h2>${esc(t('qb_fx_key'))}</h2><p class="muted">${esc(t('qb_fx_key_p', { n: R.booklet }))}</p>
      ${it.o.map((o, i) => `<label class="qb-fxr"><input type="radio" name="k" value="${i}"${!it.v && i === it.a ? ' checked' : ''}> <b>${LT[i]})</b> ${QM.html(o)}</label>`).join('')}
      <label>${esc(t('qb_fx_note'))}<input name="nt" maxlength="300"></label>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" value="ok">${esc(t('save'))}</button></div></form>`;
    document.body.appendChild(d); d.addEventListener('close', () => d.remove());
    d.querySelector('[data-close]').onclick = () => d.close();
    d.querySelector('form').onsubmit = (e) => { e.preventDefault(); const f = e.target.elements; if (!f.k.value) return; d.close(); run('key', +f.k.value, f.nt.value); };
    d.showModal();
  }; });
  hydrateIcons(out);
}

/* ---------- start: who is this? ---------- */
async function start() {
  const { data: { session } } = await sb.auth.getSession();
  if (!session) return viewOut();
  $('gxOut').hidden = false;
  try { ME = await rpc('gx_me'); } catch (x) { return msg('alert', errText(x)); }
  if (['student', 'teacher', 'admin'].includes(ME.role)) return msg('quiz', t('gx_member'), ME.role !== 'student' ? `<a class="btn" href="bank.html">${esc(t('qb_title'))}</a>` : '');
  if (ME.role === 'blocked' || ME.account?.status === 'blocked') return msg('lock', t('gx_blocked'));
  if (!ME.account) {
    const m = session.user.user_metadata || {};
    if (m.gx_school) { try { await rpc('gx_register', { p_name: m.full_name || '', p_school: m.gx_school, p_region: m.gx_region || null, p_phone: m.phone || null, p_match: !!m.gm_match }); return start(); } catch (x) { if (!/name and school/.test(x.message)) return msg('alert', errText(x)); } }
    return viewDetails(m);
  }
  if (ME.account.status === 'waiting') return msg('clock', t('gx_wait_h'), esc(t('gx_wait_p', { n: ME.trial })) + `<br><b>${esc(ME.account.school)}</b>`);
  route();
}
// #t<id>/scan = photos of the answer sheets and the results (bank-scan.js with the gx_* functions of sql/117)
const SC_GX = { get: 'gx_get', list: 'gx_results_list', save: 'gx_save_result', del: 'gx_result_delete', arg: 'p_test', back: () => '#', name: 'gx_sheet_name' };
function route() {
  const m = location.hash.match(/^#t(\d+)\/scan$/);
  if (!m) return viewMain();
  SC.api = SC_GX; viewScan(+m[1]).then(() => { if (location.hash === m[0]) gxFixCard(+m[1]); }).catch(x => msg('alert', errText(x)));
}
window.addEventListener('hashchange', () => { if (ME?.account?.status === 'approved') route(); });
applyI18n();   // the header labels are in dtm-i18n.js, loaded after i18n.js
$('gxOut').onclick = async () => { await sb.auth.signOut(); ME = null; MODE = 'in'; viewOut(); };
start();
