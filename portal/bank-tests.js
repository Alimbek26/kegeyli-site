// Test builder: tab "Tests" of bank.html, admins only (sql/111). Loaded before bank.js and uses its helpers (rpc, esc, errText, refresh). Papers: bank-paper.js (BP).
let XF = null, CLS = null, ALLST = null, ALLSF = null;   // ALLSF = staff from qx_staff (sql/181); null = not loaded, [] with ALLSF.off = 181 not run
// names are matched without the marks of Karakalpak/Uzbek letters (a = á, i = ı, o‘ = o), word by word, in any order; a class name ("9-A", "9a") lists the whole class
const stNorm = (v) => String(v || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i').replace(/[‘’'`ʻʼ]/g, '').replace(/\s+/g, ' ').trim();
const clsKey = (v) => stNorm(v).replace(/[^a-z0-9а-я]/g, '');
// list of tests: search, class, archive; grouped by month; every row shows how far scanning got, the average and whether students see the results
const XL = { q: '', cls: '', arch: false };
async function viewTests() {
  const id = +(location.hash.split('/')[1] || 0); if (id) return /\/scan$/.test(location.hash) ? viewScan(id) : viewTest(id);
  const R = await rpc('qx_list'); if (location.hash !== '#tests') return;   // another page was opened while this one was loading
  $('acts').innerHTML = `<button type="button" class="btn" id="xNew">${icon('plus', 16)} ${esc(t('qb_x_new'))}</button>`; $('xNew').onclick = () => newTest().catch(e => toast(errText(e), 'err'));
  if (!R.length) { $('view').innerHTML = `<div class="card">${emptyState('quiz', t('qb_x_none'))}<p class="qb-center muted">${esc(t('qb_x_none_p'))}</p></div>`; hydrateIcons($('view')); return; }
  const cls = [...new Set(R.flatMap(x => (x.classes || '').split(', ').filter(Boolean)))].sort((a, b) => parseInt(a) - parseInt(b) || a.localeCompare(b)), nArch = R.filter(x => x.archived).length;
  if (XL.cls && !cls.includes(XL.cls)) XL.cls = '';
  $('view').innerHTML = `<div class="qb-xbar"><input type="search" id="xlQ" placeholder="${esc(t('qb_xl_q'))}" aria-label="${esc(t('qb_xl_q'))}" value="${esc(XL.q)}" autocomplete="off">
      <select id="xlC" aria-label="${esc(t('qb_x_class'))}"><option value="">${esc(t('qb_xl_allc'))}</option>${cls.map(c => `<option${c === XL.cls ? ' selected' : ''}>${esc(c)}</option>`).join('')}</select>
      <div class="qb-chips" role="group">${[[false, t('qb_xl_now', { n: R.length - nArch })], [true, t('qb_xl_arch', { n: nArch })]].map(([v, l]) => `<button type="button" class="chip${XL.arch === v ? ' on' : ''}" data-arch="${v}" aria-pressed="${XL.arch === v}">${esc(l)}</button>`).join('')}</div></div>
    <div id="xlL"></div>`;
  const draw = () => {
    const q = stNorm(XL.q), L = R.filter(x => !!x.archived === XL.arch && (!XL.cls || (x.classes || '').split(', ').includes(XL.cls)) && (!q || q.split(' ').every(w => stNorm(`${x.title} ${x.classes || ''} ${x.id}`).includes(w))));
    const by = new Map(); L.forEach(x => { const k = String(x.held_on).slice(0, 7); by.set(k, [...(by.get(k) || []), x]); });
    $('xlL').innerHTML = L.length ? [...by].map(([k, xs]) => `<section class="qb-xm"><h3>${esc(MONTHS[LANG][+k.slice(5) - 1])} ${k.slice(0, 4)} <span class="muted">· ${xs.length}</span></h3><div class="card qb-xcards">${xs.map(row).join('')}</div></section>`).join('')
      : `<div class="card">${emptyState('search', t(XL.arch ? 'qb_xl_arch0' : 'qb_xl_none'))}</div>`;
    hydrateIcons($('xlL'));
  };
  const row = (x) => { const pc = x.students ? Math.round(x.results * 100 / x.students) : 0, day = new Date(x.held_on + 'T00:00');
    return `<a class="qb-xc" href="#tests/${x.id}"><span class="qb-xd"><b>${day.getDate()}</b><small>${esc(monShort(day.getMonth()))}</small></span>
      <span class="qb-xt"><b>${esc(x.title)}</b><small class="muted">${esc(x.one ? t('qb_xl_one') : (x.classes || ''))} · ${esc(x.parts.map(p => t('qb_rs_' + p)).join(', '))}</small>
        <span class="qb-xbadges">${x.published_at ? `<span class="qb-tag ok">${icon('eye', 12)} ${esc(t('qb_xl_pub'))}</span>` : x.results ? `<span class="qb-tag">${esc(t('qb_xl_unpub'))}</span>` : ''}</span></span>
      <span class="qb-xs"><span class="qb-xp" title="${esc(t('qb_r_of', { a: x.results, b: x.students }))}"><i style="width:${pc}%"></i></span><small>${x.results}/${x.students}</small></span>
      <span class="qb-xa">${x.avg_pct == null ? '—' : `<b>${Math.round(x.avg_pct)}%</b>`}<small class="muted">${esc(t('qb_xl_avg'))}</small></span></a>`; };
  let tm; $('xlQ').oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { XL.q = e.target.value; draw(); }, 150); };
  $('xlC').onchange = (e) => { XL.cls = e.target.value; draw(); };
  $('view').querySelectorAll('[data-arch]').forEach(b => { b.onclick = () => { XL.arch = b.dataset.arch === 'true'; $('view').querySelectorAll('[data-arch]').forEach(y => { const on = y === b; y.classList.toggle('on', on); y.setAttribute('aria-pressed', on); }); draw(); }; });
  draw();
}
const sumLine = (parts) => t('qb_x_sum', { q: BP.total(parts), m: BP.minutes(parts), p: BP.num(BP.maxPts(parts)) });
// "Maths + Physics · maths, history": the blocks by subject, the compulsory ones by name (only when some students have less than the whole test)
const grpName = (g, all) => [[g.b1 && (all && !g.b2 && all.includes('b2') ? `${t('qb_rs_b1')}: ${sName(g.b1)}` : sName(g.b1)), g.b2 && (all && !g.b1 && all.includes('b1') ? `${t('qb_rs_b2')}: ${sName(g.b2)}` : sName(g.b2))].filter(Boolean).join(' + '),
  g.parts && all && g.parts.length < all.length ? g.parts.filter(p => p[0] !== 'b').map(p => t('qb_rs_' + p)).join(', ') : '', lName(g.lang)].filter(Boolean).join(' · ');
const certTxt = (certs) => Object.entries(certs || {}).map(([k, c]) => `${t('qb_rs_' + k)} ${BP.num(c.p)}${c.l ? ` (${c.l})` : ''}${c.s ? '' : ' · ' + t('qb_c_sits')}`).join('; ');
const BLK = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];   // Block subjects that can be chosen by name
async function newTest() {
  if (!CLS) { const { data, error } = await sb.from('classes').select('id, name, grade, letter, year_id').order('grade').order('letter'); if (error) throw error;
    const yr = (data || []).map(c => c.year_id).sort().pop(); CLS = (data || []).filter(c => c.year_id === yr && c.grade >= 9); }
  const d0 = new Date(Date.now() + 5 * 36e5).toISOString().slice(0, 10);   // Tashkent day
  XF = { classes: [], parts: ['mam'], lang: 'uz', mode: 'all', certs: null, who: 'classes', students: [], others: [], b1: '', b2: '' };
  const d = document.createElement('dialog'); d.className = 'qb-dlg qb-xdlg';
  d.innerHTML = `<form novalidate><h2>${esc(t('qb_x_new'))}</h2><div class="qb-f2"><label>${esc(t('qb_x_title'))}<input name="nm" maxlength="120" value="${esc(t('qb_x_title_d'))}"></label><label>${esc(t('qb_x_date'))}<input name="dt" type="date" value="${d0}"></label></div>
    <fieldset><legend>${esc(t('qb_x_who'))}</legend><div class="qb-chips qb-who" role="group">${['classes', 'students'].map(k => `<button type="button" class="chip${k === 'classes' ? ' on' : ''}" data-who="${k}" aria-pressed="${k === 'classes'}">${esc(t('qb_x_who_' + k))}</button>`).join('')}</div>
      <div class="qb-chips mt" id="xCls">${CLS.map(c => `<button type="button" class="chip" data-c="${c.id}" aria-pressed="false">${esc(c.name)}</button>`).join('')}</div>
      <div id="xSt" hidden><input type="search" id="xStQ" placeholder="${esc(t('qb_x_st_q'))}" aria-label="${esc(t('qb_x_st_q'))}" autocomplete="off"><div id="xStR" class="qb-str"></div><div id="xStC" class="qb-chips"></div><p class="muted small" id="xStH" hidden>${esc(t('qb_x_oth_p'))}</p></div></fieldset>
    <fieldset><legend>${esc(t('qb_x_parts'))}</legend><div class="qb-chips">${BP.ORDER.map(p => `<button type="button" class="chip${p === 'mam' ? ' on' : ''}" data-p="${p}" aria-pressed="${p === 'mam'}">${esc(t('qb_p_' + p))}</button>`).join('')}</div><div class="qb-f2 even mt" id="xBlk"></div></fieldset>
    <div class="qb-f2 even"><label>${esc(t('qb_x_lang'))}<select name="lg"><option value="">${esc(t('qb_x_own'))}</option>${['uz', 'kaa', 'ru'].map(l => `<option value="${l}"${l === 'uz' ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label>
      <label>${esc(t('qb_x_vers'))}<select name="vr">${[1, 2, 3, 4, 5, 6].map(n => `<option${n === 4 ? ' selected' : ''}>${n}</option>`).join('')}</select><small class="muted">${esc(t('qb_x_vers_p'))}</small></label></div>
    <label>${esc(t('qb_c_mode'))}<select name="cm">${['all', 'full', 'none'].map(m => `<option value="${m}">${esc(t(m === 'all' ? 'qb_c_mode_all' : 'qb_c_' + m))}</option>`).join('')}</select><small class="muted" id="xCm"></small></label>
    <div id="xLook" aria-live="polite"></div><p class="ask-err" hidden></p><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" data-ok disabled>${esc(t('qb_x_make'))}</button></div></form>`;
  document.body.appendChild(d); d.addEventListener('close', () => d.remove()); d.querySelector('[data-close]').onclick = () => d.close();
  const f = d.querySelector('form'), E = f.elements, ok = d.querySelector('[data-ok]'), er = d.querySelector('.ask-err'); let seq = 0;
  const look = async () => {
    const my = ++seq, box = d.querySelector('#xLook'); ok.disabled = true; er.hidden = true; XF.lang = E.lg.value; XF.mode = E.cm.value; d.querySelector('#xCm').textContent = XF.mode === 'none' ? '' : t('qb_c_rule', { d: fmtDate(BC.day()) });
    if ((XF.who === 'students' ? !XF.students.length && !XF.others.length : !XF.classes.length) || !XF.parts.length) { box.innerHTML = `<p class="qb-note">${esc(t(XF.who === 'students' ? 'qb_x_pick_s' : 'qb_x_pick'))}</p>`; return; }
    try {
      if (XF.mode !== 'none') { await BC.load(XF.classes); if (my !== seq) return; }
      const certs = BC.build(XF.classes, XF.parts, XF.lang, XF.mode), r = await rpc('qx_check', { p_classes: XF.classes, p_parts: XF.parts, p_lang: XF.lang || null, p_certs: certs, p_students: stIds(), p_b1: XF.b1 || null, p_b2: XF.b2 || null, ...othArg() }); if (my !== seq) return; XF.certs = certs;
      const miss = r.need.filter(n => n.ready < n.places || n.planned !== n.places), few = r.ok && r.least < +E.vr.value;
      box.innerHTML = `<div class="qb-look"><p><b>${esc(t('qb_x_st', { n: r.students }))}</b>${r.others ? ` <span class="muted">(${esc(t('qb_x_oth_n', { n: r.others }))})</span>` : ''} · ${esc(sumLine(XF.parts))}</p>${r.groups.length > 1 || r.groups.some(g => g.b1 || g.b2) ? `<details class="qb-out"${r.groups.length < 7 ? ' open' : ''}><summary>${esc(t('qb_x_groups'))} (${r.groups.length})</summary><ul>${r.groups.map(g => `<li>${esc(grpName(g, XF.parts))}: ${g.n}</li>`).join('')}</ul></details>` : ''}</div>
        ${r.skip?.length ? `<details class="qb-out"><summary>${esc(t('qb_c_n', { n: r.skip.length }))}</summary>${r.skip.map(o => `<div><b>${esc(o.name)}</b> · ${esc(o.class)}${o.free ? ` <span class="qb-tag">${esc(t('qb_c_free'))}</span>` : ''}<br><span class="muted">${esc(certTxt(o.certs))}</span></div>`).join('')}</details>` : ''}
        ${miss.length ? `<div class="qb-fixn col"><b>${esc(t('qb_x_miss'))}</b>${miss.map(n => `<span>${esc(t('qb_p_' + n.part))}${n.level === 'b' ? ': ' + esc(sName(n.subject)) : ''}, ${esc(lName(n.lang))}: ${esc(t('qb_x_miss1', { a: n.ready, b: n.places }))}</span>`).join('')}</div>` : ''}
        ${few ? `<p class="qb-note">${esc(t('qb_x_few', { n: r.least }))}</p>` : ''}
        ${r.out.length ? `<details class="qb-out"><summary>${esc(t('qb_x_out', { n: r.out.length }))}</summary><p class="muted small">${esc(t('qb_x_fixplan'))}</p>${r.out.map(o => `<div>${esc(o.name)} · ${esc(o.class)} <span class="muted">${esc(t('qb_x_w_' + o.why))}</span></div>`).join('')}</details>` : ''}`;
      ok.disabled = !r.ok;
    } catch (e) { if (my === seq) { er.textContent = errText(e); er.hidden = false; } }
  };
  const tog = (list, v, b) => { const i = list.indexOf(v); i < 0 ? list.push(v) : list.splice(i, 1); b.classList.toggle('on', i < 0); b.setAttribute('aria-pressed', i < 0); look(); };
  // Block I / II: each student's own subject (cert_plans) or one subject by name for everybody (sql/118)
  const blk = () => { const box = d.querySelector('#xBlk'); ['b1', 'b2'].forEach(k => { if (!XF.parts.includes(k)) XF[k] = ''; });
    box.innerHTML = ['b1', 'b2'].filter(k => XF.parts.includes(k)).map(k => `<label>${esc(t('qb_x_bsubj_' + k))}<select data-bs="${k}"><option value="">${esc(t('qb_x_bown'))}</option>${BLK.map(s => `<option value="${s}"${XF[k] === s ? ' selected' : ''}>${esc(sName(s))}</option>`).join('')}</select></label>`).join('');
    box.querySelectorAll('[data-bs]').forEach(x => { x.onchange = () => { XF[x.dataset.bs] = x.value; look(); }; }); };
  d.querySelectorAll('[data-c]').forEach(b => { b.onclick = () => tog(XF.classes, +b.dataset.c, b); }); d.querySelectorAll('[data-p]').forEach(b => { b.onclick = () => { const k = b.dataset.p; if (k in XF) XF[k] = ''; tog(XF.parts, k, b); blk(); }; });   // the block's subject goes before the check runs
  E.lg.onchange = look; E.vr.onchange = look; E.cm.onchange = look;
  // one student (or a few) instead of whole classes: the classes of the chosen students go to the database too
  const stIds = () => XF.who === 'students' ? XF.students.map(x => x.id) : null;
  // staff and typed-in guests (sql/181): sent only when somebody is chosen, so the page keeps working before 181 is run
  const othArg = () => XF.who === 'students' && XF.others.length ? { p_others: XF.others.map(o => o.k === 'staff' ? { k: 'staff', id: o.id } : { k: 'guest', name: o.name }) } : {};
  const stDraw = () => { XF.classes = [...new Set(XF.students.map(x => x.cls))];
    d.querySelector('#xStC').innerHTML = XF.students.map((x, i) => `<button type="button" class="chip on" data-rm="${i}" aria-label="${esc(t('qb_pp_rm'))}: ${esc(x.name)}">${esc(x.name)} · ${esc(x.cn)} ✕</button>`).join('')
      + XF.others.map((x, i) => `<button type="button" class="chip on qb-och" data-rmo="${i}" aria-label="${esc(t('qb_pp_rm'))}: ${esc(x.name)}">${esc(x.name)} · ${esc(t(x.k === 'staff' ? 'qb_x_staff' : 'qb_x_guest'))} ✕</button>`).join('');
    d.querySelectorAll('#xStC [data-rm]').forEach(b => { b.onclick = () => { XF.students.splice(+b.dataset.rm, 1); stDraw(); }; });
    d.querySelectorAll('#xStC [data-rmo]').forEach(b => { b.onclick = () => { XF.others.splice(+b.dataset.rmo, 1); stDraw(); }; });
    const hint = d.querySelector('#xStH'); if (hint) hint.hidden = !XF.others.length; look(); };
  d.querySelectorAll('[data-who]').forEach(b => { b.onclick = async () => {
    XF.who = b.dataset.who; d.querySelectorAll('[data-who]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });
    d.querySelector('#xCls').hidden = XF.who !== 'classes'; d.querySelector('#xSt').hidden = XF.who !== 'students';
    if (XF.who === 'classes') { XF.classes = [...d.querySelectorAll('[data-c].on')].map(x => +x.dataset.c); look(); return; }
    if (!ALLST) { try {   // every class of this school year (also grades 5–8), not only the classes offered above
      const yr = CLS.length ? CLS[0].year_id : null, c = await sb.from('classes').select('id, name, grade, letter').eq('year_id', yr).order('grade').order('letter'); if (c.error) throw c.error;
      const ALLC = c.data || [], r = await fetchAll(() => sb.from('students').select('id, full_name, current_class_id').in('current_class_id', ALLC.map(x => x.id)).eq('status', 'studying').order('full_name')); if (r.error) throw r.error;
      ALLST = (r.data || []).map(x => { const k = ALLC.find(c => c.id === x.current_class_id) || {}; return { id: x.id, name: x.full_name || '—', cls: x.current_class_id, cn: k.name || '', g: k.grade || 0, key: stNorm(x.full_name), ck: clsKey(k.name) }; }); } catch (x) { toast(errText(x), 'err'); return; } }
    if (!ALLSF) { const r = await sb.rpc('qx_staff'); ALLSF = r.error ? Object.assign([], { off: true }) : (r.data || []).map(x => ({ k: 'staff', id: x.id, name: x.full_name, job: x.job || '', key: stNorm(x.full_name) })); }
    if (XF.who !== 'students') return;   // back to whole classes while the list was loading
    d.querySelector('#xStQ').placeholder = t(ALLSF.off ? 'qb_x_st_q' : 'qb_x_st_q2');
    d.querySelector('#xStQ').focus(); stDraw(); }; });
  d.querySelector('#xStQ').oninput = (e) => { const q = stNorm(e.target.value), box = d.querySelector('#xStR'), words = q.split(' ').filter(Boolean), ck = clsKey(q), free = (x) => !XF.students.some(y => y.id === x.id);
    const byCls = ck && /\d/.test(ck) ? (ALLST || []).filter(x => x.ck === ck && free(x)) : [];
    const hit = byCls.length ? byCls : q.length < 2 ? [] : (ALLST || []).filter(x => free(x) && words.every(w => x.key.includes(w))).slice(0, 30);
    // staff (whole name words) and, for any name typed, "add as a guest"
    const sf = byCls.length || q.length < 2 || !ALLSF ? [] : ALLSF.filter(x => !XF.others.some(y => y.k === 'staff' && y.id === x.id) && words.every(w => x.key.includes(w))).slice(0, 15);
    const typed = e.target.value.replace(/[<>]/g, '').replace(/\s+/g, ' ').trim(), same = [...hit, ...sf].some(x => x.key === q);
    const gst = ALLSF && !ALLSF.off && !byCls.length && typed.length >= 3 && typed.length <= 80 && !same && !XF.others.some(y => y.k === 'guest' && stNorm(y.name) === q);
    box.innerHTML = hit.map(x => `<button type="button" class="qb-strow" data-add="${esc(x.id)}"><b>${esc(x.name)}</b> <span class="muted">${esc(x.cn)}</span></button>`).join('')
      + sf.map(x => `<button type="button" class="qb-strow" data-sf="${esc(x.id)}"><b>${esc(x.name)}</b> <span class="qb-tag">${esc(t('qb_x_staff'))}</span>${x.job ? ` <span class="muted">${esc(x.job === 'admin' ? t('qb_x_admin') : x.job)}</span>` : ''}</button>`).join('')
      + (gst ? `<button type="button" class="qb-strow qb-strow-g" data-guest>${icon('plus', 15)} ${esc(t('qb_x_guest_add', { n: typed }))}</button>` : '')
      || (q.length >= 2 ? `<p class="muted small">${esc(t('qb_x_st_none'))}</p>` : '');
    const done = () => { e.target.value = ''; box.innerHTML = ''; e.target.focus(); stDraw(); };
    box.querySelectorAll('[data-add]').forEach(b => { b.onclick = () => { XF.students.push(ALLST.find(x => x.id === b.dataset.add)); done(); }; });
    box.querySelectorAll('[data-sf]').forEach(b => { b.onclick = () => { if (XF.others.length >= 50) { toast(t('qb_x_oth_max'), 'err'); return; } XF.others.push(ALLSF.find(x => x.id === b.dataset.sf)); done(); }; });
    const gb = box.querySelector('[data-guest]'); if (gb) gb.onclick = () => { if (XF.others.length >= 50) { toast(t('qb_x_oth_max'), 'err'); return; } XF.others.push({ k: 'guest', name: typed }); done(); }; };
  f.onsubmit = async (e) => { e.preventDefault(); if (ok.disabled) return; if (E.nm.value.trim().length < 3 || !E.dt.value) { er.textContent = t('qb_e_fields'); er.hidden = false; return; } ok.disabled = true;
    try { const id = await rpc('qx_make', { p_title: E.nm.value.trim(), p_date: E.dt.value, p_classes: XF.classes, p_parts: BP.ORDER.filter(p => XF.parts.includes(p)), p_lang: XF.lang || null, p_versions: +E.vr.value, p_certs: XF.certs, p_mode: XF.mode, p_students: stIds(), p_b1: XF.b1 || null, p_b2: XF.b2 || null, ...othArg() }); d.close(); toast(t('saved')); location.hash = '#tests/' + id; }
    catch (x) { er.textContent = errText(x); er.hidden = false; ok.disabled = false; } };
  d.showModal(); look();
}
// solutions (sql/176): how many questions of this test have a checked explanation; flagged = Claude disagrees with the key or is unsure
async function solLine(id) {
  const box = $('xSol'); if (!box) return;
  let x; try { x = await rpc('qb_xpl_exam', { p_exam: id }); } catch (e) { box.querySelector('small').textContent = t('qb_xs_none'); return; }   // sql/176 not run
  const sm = box.querySelector('small');
  sm.textContent = t('qb_xs_n', { a: x.ok, b: x.total }) + (x.waiting ? ' · ' + t('qb_xs_wait_n', { n: x.waiting }) : '') + (x.flag ? ' · ' + t('qb_xs_flag_n', { n: x.flag }) : '');
  if (x.flag) sm.insertAdjacentHTML('beforeend', `<br><span class="qb-xs-fl">${esc(t('qb_xs_flags'))} ${x.flags.map(q => `<button type="button" class="qb-tag qb-xs-q" data-xq="${q}">№ ${q}</button>`).join(' ')}</span>`);
  if (x.none) sm.insertAdjacentHTML('beforeend', ` <button type="button" class="btn ghost sm" id="xSolGo">${esc(t('qb_xs_go', { n: x.none }))}</button>`);
  sm.querySelectorAll('[data-xq]').forEach(b => { b.onclick = () => (typeof ACH !== 'undefined' && ACH.showQ ? ACH.showQ(+b.dataset.xq) : null); });
  const go = $('xSolGo'); if (go) go.onclick = async () => { go.disabled = true; try { await rpc('qb_xpl_exam_queue', { p_exam: id }); toast(t('qb_xs_queued')); solLine(id); } catch (e) { toast(errText(e), 'err'); } };
}
async function viewTest(id) {
  const D = await rpc('qx_get', { p_id: id }); if (!D || !D.exam) { location.hash = '#tests'; return; }
  const got = (await rpc('qx_results_list', { p_exam: id })).length; if (location.hash !== '#tests/' + id) return;
  const e = D.exam, B = D.booklets || [], S = D.sheets || []; D.booklets = B; D.sheets = S.filter(s => s.booklet);   // D is what gets printed: without students who have nothing to sit
  const N = D.sheets.length, own = S.filter(s => Object.keys(s.certs || {}).length), odd = B.some(b => b.parts && b.parts.length < e.parts.length);
  const item = (ic, h, p, k, extra = '') => `<div class="qb-row"><span class="qb-xi">${icon(ic, 20)}</span><span><b>${h}</b><small class="muted">${p}</small></span>${extra}<button type="button" class="btn sm" data-open="${k}">${esc(t('qb_x_open'))}</button></div>`;
  $('view').innerHTML = `<a class="qb-backl" href="#tests">${icon('arrowLeft', 15)} ${esc(t('qb_x_back'))}</a>
    <div class="card"><h2>${esc(e.title)}</h2><p class="muted">${esc(fmtDate(e.held_on))} · ${esc(t('qb_x_st', { n: S.length }))} · ${esc(sumLine(e.parts))}<br>${esc(e.parts.map(p => t('qb_p_' + p)).join(', '))}</p>
      ${own.length ? `<details class="qb-out"><summary>${esc(t('qb_c_n', { n: own.length }))}</summary>${own.map(s => `<div><b>${esc(s.name)}</b> · ${esc(s.class)}${s.booklet ? '' : ` <span class="qb-tag">${esc(t('qb_c_free'))}</span>`}<br><span class="muted">${esc(certTxt(s.certs))}</span></div>`).join('')}</details>` : ''}</div>
    <div class="card mt"><h2>${esc(t('qb_x_print_t'))}</h2>
      ${item('book', esc(t('qb_x_all')), esc(t('qb_x_all_p', { n: N })), 'all')}
      ${item('idcard', esc(t('qb_x_sheets')), esc(t('qb_x_sheets_p', { n: N })), 'sheets')}${item('users', esc(t('qb_x_seats')), esc(t('qb_x_seats_p')), 'seats')}${item('shield', esc(t('qb_x_keys')), esc(t('qb_x_secret')), 'keys')}
      <div id="xSol">${item('quiz', esc(t('qb_xs_title')), esc(t('qb_xs_wait')), 'solutions')}</div>
      <details class="qb-out mt"${B.length < 7 ? ' open' : ''}><summary>${esc(t('qb_x_single', { n: B.length }))}</summary>${B.map((b, i) => item('book', esc(t('qb_x_book', { n: b.no })), esc([grpName(b, odd ? e.parts : null), t('qb_x_copies', { n: b.students })].filter(Boolean).join(' · ')), 'b' + i)).join('')}</details></div>
    <div class="card mt"><h2>${esc(t('qb_r_title'))}</h2><div class="qb-row"><span class="qb-xi">${icon('camera', 20)}</span><span><b>${esc(t('qb_r_of', { a: got, b: N }))}</b><small class="muted">${esc(t('qb_r_title_p'))}</small></span><a class="btn sm" href="#tests/${id}/scan">${esc(t('qb_x_open'))}</a></div></div>
    <div class="card mt qb-pub"><div class="qb-row"><span class="qb-xi">${icon('eye', 20)}</span><span><b>${esc(t(e.published_at ? 'qb_pub_on' : 'qb_pub_off'))}</b><small class="muted">${esc(e.published_at ? t('qb_pub_on_p', { d: fmtDateTime(e.published_at) }) : t('qb_pub_off_p'))}</small></span>
      <button type="button" class="btn sm${e.published_at ? ' ghost' : ''}" id="xPub"${!got && !e.published_at ? ' disabled' : ''}>${esc(t(e.published_at ? 'qb_pub_hide' : 'qb_pub_do'))}</button></div></div>
    <div class="card mt" id="xFix"></div>
    <p class="qb-center"><button type="button" class="btn ghost" id="xArch">${icon('file', 15)} ${esc(t(e.archived ? 'qb_xl_unarch' : 'qb_xl_toarch'))}</button> <button type="button" class="btn ghost danger" id="xDel">${esc(t('qb_x_del'))}</button></p>`;
  $('view').querySelectorAll('[data-open]').forEach(b => { b.onclick = async () => { const k = b.dataset.open;
    if (k === 'solutions') { try { D.xpl = await rpc('qb_xpl_exam', { p_exam: id }); } catch (x) { return toast(errText(x), 'err'); } }
    (k[0] === 'b' ? BP.open('booklet', { ...D, one: B[+k.slice(1)] }, t) : BP.open(k, D, t)).catch(x => toast(errText(x), 'err')); }; });
  solLine(id);
  $('xPub').onclick = async () => { const on = !e.published_at; if (on && !(await ask(t(e.told_at ? 'qb_pub_q2' : 'qb_pub_q', { n: got })))) return;
    try { const r = await rpc('qx_set', { p_exam: id, p_published: on }); toast(on ? (r.again ? t('qb_pub_again') : t('qb_pub_told', { n: r.told })) : t('saved')); viewTest(id); } catch (x) { toast(errText(x), 'err'); } };
  $('xArch').onclick = async () => { try { await rpc('qx_set', { p_exam: id, p_archived: !e.archived }); toast(t('saved')); location.hash = '#tests'; } catch (x) { toast(errText(x), 'err'); } };
  $('xDel').onclick = async () => { if (!(await ask((got ? t('qb_r_del_all', { n: got }) + ' ' : '') + t('qb_x_del_q'), { danger: true }))) return; try { await rpc('qx_delete', { p_id: id }); toast(t('saved')); location.hash = '#tests'; } catch (x) { toast(errText(x), 'err'); } };
  fixCard(id);
  hydrateIcons($('view'));
}

/* ===== A mistake in a question of this test (sql/114): find it by booklet + number, then fix the bank and/or this test ===== */
function fixCard(id) {
  const box = $('xFix'); if (!box) return;
  box.innerHTML = `<h2>${esc(t('qb_fx_title'))}</h2><p class="muted">${esc(t('qb_fx_p'))}</p>
    <form class="qb-fxf" id="fxF"><label>${esc(t('qb_r_bk'))}<input name="bk" type="number" min="1" inputmode="numeric" required></label><label>${esc(t('qb_fx_n'))}<input name="n" type="number" min="1" max="90" inputmode="numeric" required></label><button class="btn">${icon('search', 15)} ${esc(t('qb_fx_find'))}</button></form><div id="fxOut"></div>`;
  $('fxF').onsubmit = (e) => { e.preventDefault(); const f = e.target.elements; fixShow(id, +f.bk.value, +f.n.value); };
}
async function fixShow(id, bk, n) {
  const out = $('fxOut'); out.innerHTML = `<div class="card skel" style="height:120px"></div>`;
  let R; try { R = await rpc('qx_find', { p_exam: id, p_booklet: bk, p_n: n }); } catch (x) { out.innerHTML = `<p class="qb-note">${esc(errText(x))}</p>`; return; }
  const it = R.item, q = R.bank, LT = 'ABCD', fixed = 'a0' in it || it.v, act = (it.v ? 'void' : 'a0' in it ? 'key' : '');
  out.innerHTML = `<div class="qb-fx">
      <p class="muted small">${esc(t('qb_x_book', { n: R.booklet }))} · ${esc(t('qb_fx_no', { n: it.n }))} · ${esc(t('qb_p_' + it.part))}${q ? ` · № ${q.id} · ${esc(q.topic)}` : ''}</p>
      ${it.xt ? `<div class="qb-px open">${QM.html(it.xt, { br: 1 })}</div>` : ''}<p class="qb-fxq">${QM.html(it.p, { br: 1 })}</p>${it.g ? `<img class="qb-img" src="${esc(it.g)}" alt="">` : ''}
      <ol class="qb-fxo">${it.o.map((o, i) => `<li class="${!it.v && i === it.a ? 'ok' : ''}${'a0' in it && i === it.a0 ? ' was' : ''}"><b>${LT[i]})</b> ${QM.html(o)}${!it.v && i === it.a ? ` <span class="qb-tag">${esc(t('qb_fx_right'))}</span>` : ''}${'a0' in it && i === it.a0 && i !== it.a ? ` <small class="muted">${esc(t('qb_fx_was'))}</small>` : ''}</li>`).join('')}</ol>
      ${it.v ? `<p class="qb-note">${icon('alert', 16)} ${esc(t('qb_fx_voided'))}</p>` : ''}
      <p class="muted small">${esc(t('qb_fx_count', { b: R.booklets, r: R.results }))}</p>
      <div class="qb-fxa">
        ${q ? `<button type="button" class="btn sm ghost" data-fx="bank">${icon('edit', 15)} ${esc(t('qb_fx_bank'))}</button>` : ''}
        <button type="button" class="btn sm" data-fx="key">${esc(t('qb_fx_key'))}</button>
        ${it.v ? '' : `<button type="button" class="btn sm ghost danger" data-fx="void">${esc(t('qb_fx_void'))}</button>`}
        ${fixed ? `<button type="button" class="btn sm ghost" data-fx="undo">${esc(t('qb_fx_undo'))}</button>` : ''}
      </div>
      ${q && q.changed ? `<p class="muted small">${esc(t('qb_fx_bank_new'))}</p>` : ''}
      ${R.fixes.length ? `<details class="qb-out"><summary>${esc(t('qb_fx_hist', { n: R.fixes.length }))}</summary>${R.fixes.map(f => `<div><b>${esc(t('qb_fx_a_' + f.action))}</b>${f.answer ? ': ' + esc(f.answer) : ''} · ${esc(fmtDateTime(f.at))}${f.by ? ' · ' + esc(f.by) : ''}<br><span class="muted">${esc(t('qb_fx_done', { r: f.results, c: f.changed }))}${f.note ? ' · ' + esc(f.note) : ''}</span></div>`).join('')}</details>` : ''}
    </div>`;
  const run = async (action, letter, note) => {
    try { const r = await rpc('qx_fix', { p_exam: id, p_booklet: bk, p_n: n, p_action: action, p_letter: letter ?? null, p_note: note || null });
      toast(t('qb_fx_done', { r: r.results, c: r.changed })); fixShow(id, bk, n); } catch (x) { toast(errText(x), 'err'); }
  };
  out.querySelectorAll('[data-fx]').forEach(b => { b.onclick = async () => {
    const k = b.dataset.fx;
    if (k === 'bank') { F = { ...F, subject: q.subject, level: q.level, lang: '', status: '', topic: 0, q: '№' + q.id }; location.hash = '#questions'; return; }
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
