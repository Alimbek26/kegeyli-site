/* School profile for universities (sql/214, 215): counsellors and administrators. Rules and layout: schoolprofile-core.js (SPC), labels schoolprofile-i18n.js.
   Reads: students, classes, teachers, student_exam_certificates, uni_applications, the journal of grade 11 (pj_*), data/timetable.json and
   data/profile-base.json (figures already published on the website, _src/profilebase.py). The texts typed here: localStorage `kq-spr-v1`.
   Saved versions keep texts AND numbers, so an old PDF can be made again: spr_desk() when sql/214 is run, before that localStorage `kq-spr-old`. */
const SPR = (() => {
  const KEY = 'kq-spr-v1', OLD = 'kq-spr-old', $ = (id) => document.getElementById(id);
  const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm', FONTKIT = 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm', FF = '/files/fonts/fira-anton/';
  const FONT = { r: ['SprR', FF + 'FiraSans-Regular.ttf'], b: ['SprB', FF + 'FiraSans-Bold.ttf'], c: ['SprC', FF + 'FiraSansCondensed-ExtraBold.ttf'] }, IMG = { logo: 'app/sp-logo.png', photo: 'app/sp-school.jpg' };
  const PARTS = ['journal', 'tests', 'nat', 'grads', 'offers', 'chsb', 'olymp'], TEXTS = ['about', 'admission', 'curriculum', 'graduation', 'rank'];
  let ME = null, BASE = {}, M = null, F = null, VERS = [], DB = false, old = null, R = null, timer = 0;
  const store = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } return null; };
  const cv = document.createElement('canvas').getContext('2d'), memo = new Map(); try { cv.fontKerning = 'none'; } catch { /* old browser */ }
  // width of a text in points, measured once at 100 pt
  const measure = (s, f, z) => { const k = f + s; let w = memo.get(k); if (w == null) { cv.font = `100px ${FONT[f][0]}`; w = cv.measureText(s).width / 100; memo.set(k, w); } return w * z; };
  const get = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + u); return r; };

  async function journal(classes) {   // marks of grade 11: { student, subject, grade, max }; null when they cannot be read
    const ids = classes.filter(c => c.grade === 11).map(c => c.id); if (!ids.length || !FEATURES.journal) return null;
    const js = await sb.from('pj_journals').select('id, subject, assessed').in('class_id', ids); if (js.error) return null;
    const J = {}; (js.data || []).forEach(j => { if (j.assessed !== false) J[j.id] = j.subject; });
    const jid = Object.keys(J).map(Number); if (!jid.length) return null;
    const ls = await fetchAll(() => sb.from('pj_lessons').select('id, journal_id, max_score').in('journal_id', jid).order('id')); if (ls.error) return null;
    const by = {}; (ls.data || []).forEach(l => { by[l.id] = l; }); const lid = Object.keys(by).map(Number), jobs = [], out = [];
    for (let i = 0; i < lid.length; i += 150) jobs.push(lid.slice(i, i + 150));
    for (let i = 0; i < jobs.length; i += 5) {
      const rs = await Promise.all(jobs.slice(i, i + 5).map(part => fetchAll(() => sb.from('pj_marks').select('lesson_id, piima_student_id, grade, absent').in('lesson_id', part).order('lesson_id').order('piima_student_id'))));
      for (const r of rs) { if (r.error) return null; r.data.forEach(m => { const l = by[m.lesson_id]; if (l && !m.absent) out.push({ student: m.piima_student_id, subject: J[l.journal_id], grade: m.grade, max: l.max_score || 10 }); }); }
    }
    return out;
  }
  async function read() {
    const [base, tt, st, tc, ce, ap, yr] = await Promise.all([get('data/profile-base.json').then(r => r.json()), get('data/timetable.json').then(r => r.json()).catch(() => null),
      fetchAll(() => sb.from('students').select('id, status, current_class_id, left_on').order('id')), sb.from('teachers').select('slug, kind').eq('kind', 'teacher'),
      fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, cert_type, subject, level, result').order('id')), fetchAll(() => sb.from('uni_applications').select('id, student_id, stage').eq('stage', 'enrolled').order('id')),
      sb.from('academic_years').select('id, is_current')]);
    if (st.error) throw st.error; if (ce.error) throw ce.error; BASE = base;
    const cur = (yr.data || []).find(y => y.is_current), cq = await (cur ? sb.from('classes').select('id, name, grade').eq('year_id', cur.id) : sb.from('classes').select('id, name, grade')); if (cq.error) throw cq.error;
    const left = {}; st.data.forEach(s => { if (s.left_on) left[s.id] = +String(s.left_on).slice(0, 4); });
    const seen = {}, enrolled = {}; (ap.data || []).forEach(a => { const y = left[a.student_id]; if (y && !seen[a.student_id]) { seen[a.student_id] = 1; enrolled[y] = (enrolled[y] || 0) + 1; } });
    return SPC.numbers({ base, tt, students: st.data, classes: cq.data, teachers: (tc.data || []).length, certs: ce.data, enrolled, journal: await journal(cq.data).catch(() => null), asof: localDay() });
  }
  async function versions() {
    const { data, error } = await sb.rpc('spr_desk', { action: 'list', req: {} }); DB = !error && !!data?.items; VERS = DB ? data.items : store(OLD) || [];
  }

  /* ---------- drawing ---------- */
  const img = (k) => IMG[k];
  function svg(p, n) {
    const a = { l: 'start', r: 'end', c: 'middle' }, f1 = (v) => Math.round(v * 100) / 100;
    return `<figure><svg viewBox="0 0 ${p.w} ${p.h}" role="img" aria-label="${esc(t('spr_page', { n }))}">${p.ops.map(o => o[0] === 'a' ? '' : o[0] === 'r' ? `<rect x="${f1(o[1])}" y="${f1(o[2])}" width="${f1(o[3])}" height="${f1(o[4])}" fill="${o[5]}"/>`
      : o[0] === 'i' ? `<image href="${img(o[1])}" x="${f1(o[2])}" y="${f1(o[3])}" width="${f1(o[4])}" height="${f1(o[5])}" preserveAspectRatio="xMidYMid slice"/>`
      : `<text x="${f1(o[1])}" y="${f1(o[2])}" font-family="${FONT[o[4]][0]}" font-size="${f1(o[5])}" fill="${o[6]}" text-anchor="${a[o[7]]}">${esc(o[3])}</text>`).join('')}</svg><figcaption>${esc(t('spr_page', { n }))}</figcaption></figure>`;
  }
  const now = () => old ? { F: old.data.F, M: old.data.M, code: old.code } : { F, M };
  const opts = (v) => ({ measure, code: v.code, qr: QR.matrix, ghost: !v.code });
  function paint() {
    const v = now(); R = SPC.layout(v.M, v.F, opts(v)); $('sprP').innerHTML = R.pages.map((p, i) => svg(p, i + 1)).join('');
    $('sprL').hidden = !R.over; document.querySelectorAll('[data-size]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.size === v.F.size))); if (!old) check();
  }
  const soon = () => { clearTimeout(timer); timer = setTimeout(() => { store(KEY, F); paint(); }, 180); };

  // the PDF of a saved version carries its QR code; plain = a draft without a code, nothing is saved
  async function pdf(b, plain) {
    const was = b.innerHTML; b.disabled = true; b.textContent = t('spr_making');
    try {
      const v = now(); if (!old && !plain && !/^20\d\d[–-]20\d\d$/.test(F.year)) throw new Error(t('spr_year_bad'));
      if (!old && !plain) v.code = await save();
      const [lib, fk, ...bin] = await Promise.all([import(PDFLIB), import(FONTKIT), ...['r', 'b', 'c'].map(k => get(FONT[k][1]).then(r => r.arrayBuffer())), ...['logo', 'photo'].map(k => get(IMG[k]).then(r => r.arrayBuffer()))]);
      const doc = await lib.PDFDocument.create(); doc.registerFontkit(fk.default || fk); const E = {};
      for (const [i, k] of ['r', 'b', 'c'].entries()) E[k] = await doc.embedFont(bin[i], { subset: true, features: { liga: false, kern: false } });
      const I = { logo: await doc.embedPng(bin[3]), photo: await doc.embedJpg(bin[4]) }, col = (h) => lib.rgb(...[1, 3, 5].map(i => parseInt(h.substr(i, 2), 16) / 255));
      doc.setTitle(`School Profile ${v.F.year} · Kegeyli District Specialized School`, { showInWindowTitleBar: true }); doc.setAuthor('Kegeyli District Specialized School'); doc.setLanguage('en'); doc.setCreator('Kegeyli QM portal');
      SPC.layout(v.M, v.F, { ...opts(v), ghost: false }).pages.forEach(p => {
        const pg = doc.addPage([p.w, p.h]);
        p.ops.forEach(o => {
          if (o[0] === 'r') pg.drawRectangle({ x: o[1], y: p.h - o[2] - o[4], width: o[3], height: o[4], color: col(o[5]) });
          else if (o[0] === 'a') pg.node.addAnnot(doc.context.register(doc.context.obj({ Type: 'Annot', Subtype: 'Link', Rect: [o[1], p.h - o[2] - o[4], o[1] + o[3], p.h - o[2]], Border: [0, 0, 0], A: { Type: 'Action', S: 'URI', URI: lib.PDFString.of(o[5]) } })));
          else if (o[0] === 'i') { const m = I[o[1]], s = Math.max(o[4] / m.width, o[5] / m.height), w = m.width * s, h = m.height * s; pg.pushOperators(lib.pushGraphicsState(), lib.rectangle(o[2], p.h - o[3] - o[5], o[4], o[5]), lib.clip(), lib.endPath()); pg.drawImage(m, { x: o[2] - (w - o[4]) / 2, y: p.h - o[3] - o[5] - (h - o[5]) / 2, width: w, height: h }); pg.pushOperators(lib.popGraphicsState()); }
          else { const w = o[7] === 'l' ? 0 : E[o[4]].widthOfTextAtSize(o[3], o[5]); pg.drawText(o[3], { x: o[1] - (o[7] === 'r' ? w : w / 2 * (o[7] === 'c')), y: p.h - o[2], size: o[5], font: E[o[4]], color: col(o[6]) }); }
        });
      });
      const u = URL.createObjectURL(new Blob([await doc.save()], { type: 'application/pdf' })), a = document.createElement('a'); a.href = u; a.download = `kegeyli-school-profile-${v.F.year.replace(/[^\d]+/g, '-')}${v.F.size === 'Letter' ? '-letter' : ''}${v.code ? '' : '-draft'}.pdf`; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 30000); toast(v.code ? t('spr_done_qr', { c: v.code.replace(/(.{4})(?=.)/g, '$1-') }) : t('spr_done'));
    } catch (e) { console.error(e); toast(niceError(e), 'err'); }
    b.disabled = false; b.innerHTML = was;
  }

  /* ---------- the form ---------- */
  function check() {
    const l = SPC.checks(M, F), bad = l.filter(c => c.s !== 'ok'), ok = l.filter(c => c.s === 'ok');
    const say = (c) => { const k = 'spr_c_' + c.k + (c.k === 'ceeb' && c.s === 'ok' ? '_ok' : c.s === 'miss' && TR['spr_c_' + c.k + '_miss'] ? '_miss' : ''); return esc(t(k, { ...c, f: c.f ? t('spr_f_' + c.f) : '' })); };
    const to = (c) => c.k.startsWith('ceeb') ? 'ceeb' : c.k === 'text' ? c.f : /^grad/.test(c.k) ? 'g' : '';
    const li = (c) => `<li class="${c.s}">${icon(c.s === 'ok' ? 'check' : 'alert', 18)}<span>${to(c) && c.s !== 'ok' ? `<button type="button" class="spr-jump" data-to="${to(c)}">${say(c)}</button>` : say(c)}</span></li>`, open = $('sprC').querySelector('details')?.open;
    $('sprC').innerHTML = `<h2>${esc(t('spr_chk'))}</h2>${bad.length ? `<ul>${bad.map(li).join('')}</ul>` : `<ul><li class="ok">${icon('check', 18)}<span>${esc(t('spr_all_ok'))}</span></li></ul>`}<details${open ? ' open' : ''}><summary>${esc(t('spr_ready', { n: ok.length }))}</summary><ul>${ok.map(li).join('')}</ul></details>`;
  }
  const inp = (k, x = '') => `<label class="spr-f">${esc(t('spr_f_' + k))}<input data-f="${k}" value="${esc(F[k])}" ${x}></label>`;
  const sec = (id, ttl, inner, open) => `<details class="card spr-sec" id="s-${id}"${open ? ' open' : ''}><summary>${esc(t(ttl))}${icon('chevDown', 18)}</summary><div class="spr-in">${inner}</div></details>`;
  function gradsForm() {
    const y0 = +String(F.year).slice(0, 4), list = SPC.gradYears(M, F); if (y0 && !list.some(g => g.y === y0)) list.push({ y: y0, n: '', uni: '', col: '' });
    return `<p>${esc(t('spr_grads_p'))}</p><table class="spr-gt no-cards"><thead><tr>${['y', 'n', 'uni', 'col'].map(k => `<th>${esc(t('spr_t_' + k))}</th>`).join('')}</tr></thead><tbody>${list.map(g => `<tr><td>${g.y}</td>${['n', 'uni', 'col'].map(k => `<td><input inputmode="numeric" maxlength="3" data-g="${g.y}|${k}" value="${esc(g[k])}" aria-label="${g.y}, ${esc(t('spr_t_' + k))}"></td>`).join('')}</tr>`).join('')}</tbody></table>`;
  }
  const verList = () => `${DB ? '' : `<p>${esc(t('spr_local'))}</p>`}${VERS.length ? `<ul class="spr-v">${VERS.map(v => `<li><span><b>${esc(v.year)}</b><small>${esc(fmtDate(v.at))}${v.by ? ' · ' + esc(v.by) : ''}${v.code ? `<br>${esc(v.code.replace(/(.{4})(?=.)/g, '$1-'))}` : ''}</small></span><button type="button" class="btn ghost sm" data-v="${esc(v.id)}">${esc(t('spr_v_open'))}</button></li>`).join('')}</ul>` : `<p>${esc(t('spr_v_none'))}</p>`}`;
  function draw() {
    const on = $('view').querySelector('.spr')?.dataset.on || 'edit';
    $('go').hidden = false; $('go').innerHTML = `${old ? '' : `<button type="button" class="btn ghost" data-a="draft">${icon('file', 17)} ${esc(t('spr_draft'))}</button>`}<button type="button" class="btn" id="sprPdf" data-a="pdf">${icon('download', 17)} ${esc(t('spr_pdf'))}</button>`;
    const side = old ? `<div class="card spr-old">${esc(t('spr_v_old', { d: fmtDate(old.at) }))}<button type="button" class="btn sm" data-a="back">${esc(t('spr_v_back'))}</button></div>`
      : `<section class="card spr-chk" id="sprC"></section>
        ${sec('code', 'spr_g_code', `<div class="spr-2">${inp('ceeb', 'inputmode="numeric" maxlength="6" placeholder="123456"')}${inp('year', 'maxlength="9"')}</div>${inp('ceeb_note', 'maxlength="40"')}<div class="spr-2">${inp('counselor', 'maxlength="60"')}${inp('counselor_role', 'maxlength="40"')}</div>${inp('director', 'maxlength="60"')}<div class="spr-2">${inp('email', 'type="email" maxlength="60"')}${inp('phone', 'maxlength="24"')}</div>${inp('address', 'maxlength="140"')}`, true)}
        ${sec('text', 'spr_g_text', `<p>${esc(t('spr_bold'))}</p>${TEXTS.map(k => `<label class="spr-f">${esc(t('spr_f_' + k))}<textarea lang="en" data-f="${k}" maxlength="900">${esc(F[k])}</textarea></label>`).join('')}<button type="button" class="btn ghost sm" data-a="reset">${esc(t('spr_reset'))}</button>`)}
        ${sec('parts', 'spr_g_parts', `<div class="spr-parts">${PARTS.map(k => `<label class="spr-sw">${esc(t('spr_p_' + k))}<input type="checkbox" role="switch" data-p="${k}"${F.off[k] ? '' : ' checked'}></label>`).join('')}</div>`)}
        ${sec('g', 'spr_g_grads', gradsForm())}`;
    $('view').innerHTML = `<div class="spr" data-on="${on}"><div class="spr-seg spr-mob" role="group">${['edit', 'look'].map(k => `<button type="button" data-on="${k}" aria-pressed="${k === on}">${esc(t('spr_' + k))}</button>`).join('')}</div><div class="spr-side">${side}${sec('v', 'spr_g_vers', `<div id="sprV">${verList()}</div>`, !!old)}</div>
      <div class="spr-main"><div class="spr-bar"><span>${esc(t('spr_paper'))}</span><div class="spr-seg" role="group" aria-label="${esc(t('spr_paper'))}">${[['A4', 'A4'], ['Letter', 'US Letter']].map(([k, n]) => `<button type="button" data-size="${k}">${n}</button>`).join('')}</div></div><p class="spr-long" id="sprL" hidden>${esc(t('spr_long'))}</p><div class="spr-pages" id="sprP"></div></div></div>`;
    paint();
  }
  async function save() {
    const data = { F, M };
    if (DB) { const { data: r, error } = await sb.rpc('spr_desk', { action: 'save', req: { year: F.year, data } }); if (error) throw error; VERS = r.items; $('sprV').innerHTML = verList(); return r.code || null; }
    else { VERS = [{ id: 'L' + Date.now(), year: F.year, at: new Date().toISOString(), by: ME.profile.full_name || '', data: JSON.parse(JSON.stringify(data)) }, ...VERS].slice(0, 12); store(OLD, VERS); }
    $('sprV').innerHTML = verList(); return null;
  }
  async function open(id) {
    let v = VERS.find(x => String(x.id) === id); if (!v) return;
    if (!v.data) { const { data, error } = await sb.rpc('spr_desk', { action: 'get', req: { id: +id } }); if (error || !data?.item) return toast(niceError(error), 'err'); v = data.item; }
    old = v; draw(); window.scrollTo({ top: 0 });
  }
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('button'); if (!b || !F) return; const d = b.dataset;
    if (d.a === 'pdf') return pdf(b); if (d.a === 'draft') return pdf(b, true); if (d.a === 'back') { old = null; return draw(); } if (d.v) return open(d.v);
    if (d.a === 'reset') { if (await ask(t('spr_reset_q'), { danger: true, ok: t('spr_reset') })) { const x = SPC.defaults(BASE); TEXTS.forEach(k => { F[k] = x[k]; }); store(KEY, F); draw(); $('s-text').open = true; } return; }
    if (d.size) { if (old) old = { ...old, data: { ...old.data, F: { ...old.data.F, size: d.size } } }; else { F.size = d.size; store(KEY, F); } return paint(); }
    if (b.closest('.spr-mob')) { const box = b.closest('.spr'); box.dataset.on = d.on; box.querySelectorAll('.spr-mob button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); return; }
    if (d.to) { const el = d.to === 'g' ? $('s-g').querySelector('tr:last-child input') : document.querySelector(`[data-f="${d.to}"]`); el.closest('details').open = true; el.scrollIntoView({ block: 'center' }); el.focus(); }
  });
  document.addEventListener('input', (e) => {
    const x = e.target, d = x.dataset; if (!F || old) return;
    if (d.f) F[d.f] = d.f === 'ceeb' ? x.value.replace(/\D/g, '') : x.value; else if (d.p) F.off[d.p] = !x.checked;
    else if (d.g) { const [y, k] = d.g.split('|'), v = x.value.replace(/\D/g, ''); if (v !== x.value) x.value = v; (F.grads[y] ||= {})[k] = v === '' ? undefined : +v; } else return;
    soon();
  });
  (async () => {
    ME = await getMe(); if (!ME) return location.replace('index.html');
    if (!isStaff(ME.profile) || !requireFeature('schoolprofile')) return location.replace('dashboard.html');
    applyI18n(); fillUser(ME.profile, ME.user); $('nav').innerHTML = navHtml('spr_title', ME.profile);
    if (ME.profile.role !== 'admin') { const { data } = await sb.rpc('cns_is'); if (!data) { $('view').innerHTML = `<div class="card">${emptyState('lock', t('spr_no'))}</div>`; return; } }
    try { const [m] = await Promise.all([read(), versions(), ...Object.values(FONT).map(([n]) => document.fonts.load(`20px ${n}`, 'Aıǵ'))]); M = m; } catch (e) { console.error(e); $('view').innerHTML = `<div class="card">${emptyState('alert', niceError(e))}</div>`; return; }
    const d = SPC.defaults(BASE), s = store(KEY) || {}; F = { ...d, ...s, off: { ...s.off }, grads: { ...s.grads } }; draw();
  })();
  return { state: () => ({ F, M, R, VERS, DB, old }) };
})();
