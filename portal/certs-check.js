/* ===== Certificate tracker · Data check (certs.html, tab "Data check") =====
   One screen with everything that is missing or looks wrong, for the whole school, each with a way to fix it.
   What is wrong inside one certificate is decided only in certs-rules.js (CRU). The page never corrects anything itself.
   "It is right" hides a finding for the whole school (sql/191, cc_ok_list / cc_ok_set) until that record changes. Styles: certs-check.css (ccx-). */

let CC = null;
async function ccLoad() {
  const [st, pl, ce, tr, gr, gm, te, lf] = await Promise.all([
    fetchAll(() => sb.from('students').select('id, full_name, current_class_id').eq('status', 'studying').order('id')),
    fetchAll(() => sb.from('cert_plans').select('student_id, block1, block2').order('student_id')),
    fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, cert_type, scope, subject, level, result, issued_by, valid_from, valid_to, note, file_id, file_key, eduerp_id, cert_number').order('id')),
    fetchAll(() => sb.from('cert_tracks').select('student_id, subject, status, exam_date, teacher_slug').order('student_id')),
    sb.from('cert_groups').select('*').order('title'),
    fetchAll(() => sb.from('cert_group_members').select('group_id, student_id').order('group_id')),
    sb.from('teachers').select('slug, full_name, profile_id').neq('kind', 'left').order('full_name'),
    ADMIN ? fetchAll(() => sb.from('students').select('id, full_name, left_on').in('status', ['graduated', 'transferred']).order('id')) : { data: [] }
  ]);
  const err = st.error || pl.error || ce.error || tr.error || gr.error || lf.error;
  if (err) throw err;
  const stu = {}; (st.data || []).forEach(s => { stu[s.id] = { ...s, cls: (CLSBY[s.current_class_id] || {}).name || '', grade: (CLSBY[s.current_class_id] || {}).grade || 0 }; });
  const left = {}; (lf.data || []).forEach(s => { left[s.id] = s; });
  CC = { stu, left, leftCerts: (ce.data || []).filter(c => left[c.student_id]), plans: pl.data || [], certs: (ce.data || []).filter(c => stu[c.student_id]), tracks: (tr.data || []).filter(x => stu[x.student_id]),
    groups: gr.data || [], mem: gm.data || [], teachers: te.data || [], at: new Date() };
  return CC;
}

const CC_GROUPS = { wrong: 'alert', expiry: 'clock', missing: 'file', other: 'users' };
const CC_SAME = 3;   // so many certificates with the same unusual dates = one line: they were probably printed that way
/* Every check: { id, sev hi | mid | lo, g group, ic icon, items }.
   Item: t title, s small line, key (what "It is right" remembers), sid student, cls, cert, now → exp, act/v where "Fix" goes, sub = several records in one line */
function ccChecks() {
  const { stu, plans, certs, tracks, groups, mem, teachers } = CC, today = localDay(), soon = localDay(90);
  const hasPlan = new Set(plans.filter(p => p.block1 || p.block2).map(p => p.student_id));
  const S = (id) => stu[id] || {};
  const nmS = (id) => `${S(id).full_name} · ${S(id).cls}`;
  const line = (c) => [c.subject, { ielts: 'IELTS', sat: 'SAT' }[CRU.kind(c)], c.level, fmtD(c.valid_from)].filter((x, i, a) => x && a.indexOf(x) === i).join(' · ');
  const print = (c) => [c.level, c.result, c.valid_from, c.valid_to, c.cert_number].join('|');
  const ofCert = (code, c, x = {}) => ({ t: nmS(c.student_id), s: line(c), sid: c.student_id, cls: S(c.student_id).cls, cert: c, act: 'cert', v: c.id, key: `${code}:${c.id}:${print(c)}`, ...x });
  const out = [], add = (id, sev, g, ic, items, n) => out.push({ id, sev, g, ic, items, ...(n == null ? {} : { n }) });

  // 1. wrong inside one certificate
  const found = { level: [], band: [], range: [], future: [], dates: [], empty: [] };
  certs.forEach(c => CRU.check(c, today).forEach(p => {
    const day = p.code === 'dates' || p.code === 'future';
    found[p.code].push(ofCert(p.code, c, { now: day ? fmtD(p.now) : p.now, exp: day ? fmtD(p.exp) : p.exp }));
  }));
  const same = {}; found.dates.forEach(it => { const k = [CRU.kind(it.cert), it.cert.valid_from, it.cert.valid_to].join('|'); (same[k] = same[k] || []).push(it); });
  const dates = Object.values(same).flatMap(l => l.length < CC_SAME ? l
    : [{ t: t('cc_same_n', { n: l.length }), s: t('cc_same_d', { d: fmtD(l[0].cert.valid_from) }), now: l[0].now, exp: l[0].exp, sub: l }]);
  // the same number on certificates of two students
  const byNo = {}; certs.forEach(c => { const k = CRU.normNo(c.cert_number); if (k.length > 4) (byNo[k] = byNo[k] || []).push(c); });
  const nums = Object.values(byNo).filter(l => new Set(l.map(c => c.student_id)).size > 1).flat();
  add('band', 'hi', 'wrong', 'alert', found.band);
  add('range', 'hi', 'wrong', 'alert', found.range);
  add('samenum', 'hi', 'wrong', 'paste', nums.map(c => ofCert('samenum', c, { now: c.cert_number })));
  add('future', 'hi', 'wrong', 'calendar', found.future);
  add('level', 'mid', 'wrong', 'award', found.level);
  add('dates', 'mid', 'wrong', 'calendar', dates);
  const seen = {}, dup = [];
  certs.forEach(c => { const k = [c.student_id, CRU.kind(c), (c.subject || '').slice(0, 5).toLowerCase(), c.valid_from].join('|'); if (seen[k]) dup.push(c); else seen[k] = c; });
  add('dup', 'mid', 'wrong', 'paste', dup.map(c => ofCert('dup', c)));

  // 2. running out. No end date written on an IELTS: two years after the test
  const ielts = (c) => CRU.kind(c) === 'ielts', end = (c) => c.valid_to || (ielts(c) && c.valid_from ? addYears(c.valid_from, 2) : '');
  const col = (c) => CRU.kind(c) === 'sat' ? 'sat' : CERT.colOf(c.subject, c.cert_type) || c.subject;
  const last = {}; certs.forEach(c => { const k = c.student_id + '|' + col(c), e = end(c) || '9999'; if (!last[k] || e > last[k].e) last[k] = { e, c }; });
  const gone = Object.values(last).filter(x => x.e < today).map(x => x.c).sort((a, b) => S(b.student_id).grade - S(a.student_id).grade);
  add('expired', 'hi', 'expiry', 'clock', gone.map(c => ofCert('expired', c, { now: fmtD(end(c)), late: true })));
  const longer = (c) => certs.some(x => x !== c && x.student_id === c.student_id && col(x) === col(c) && CRU.kind(x) === CRU.kind(c) && (end(x) || '9999') > soon);
  const ending = certs.filter(c => end(c) && end(c) >= today && end(c) <= soon && !longer(c)).sort((a, b) => end(a).localeCompare(end(b)));
  const days = (c) => Math.round((Date.parse(end(c)) - Date.parse(today)) / 864e5);
  const endItem = (code) => (c) => ofCert(code, c, { now: t('cc_days', { n: days(c) }), s: line(c) + ' → ' + fmtD(end(c)) });
  add('ielts', 'mid', 'expiry', 'clock', ending.filter(ielts).map(endItem('ielts')));
  add('expiring', 'mid', 'expiry', 'clock', ending.filter(c => !ielts(c)).map(endItem('expiring')));

  // 3. missing
  const nf = Object.values(stu).filter(s => s.grade >= 10 && !hasPlan.has(s.id)).sort((a, b) => a.cls.localeCompare(b.cls, undefined, { numeric: true }) || a.full_name.localeCompare(b.full_name));
  add('nofield', 'hi', 'missing', 'flag', nf.map(s => ({ t: nmS(s.id), s: '', sid: s.id, cls: s.cls, act: 'cls', v: s.current_class_id, f: 'nofield' })));
  const past = tracks.filter(x => x.status === 'registered' && x.exam_date && x.exam_date < today);
  add('pastexam', 'hi', 'missing', 'calendar', past.map(x => ({ t: nmS(x.student_id), s: colName(x.subject), now: fmtD(x.exam_date), sid: x.student_id, cls: S(x.student_id).cls, act: 'cls', v: S(x.student_id).current_class_id })));
  add('empty', 'mid', 'missing', 'edit', found.empty);
  add('nofile', 'mid', 'missing', 'file', certs.filter(c => !c.file_id && !c.file_key).map(c => ofCert('nofile', c)));
  // graduates and former students: a level without a score first; a record stands in one of the two lists only
  if (ADMIN) {
    const noScore = (c) => CRU.kind(c) !== 'other' && !String(c.result || '').trim(), old = (code) => (c) => { const s = CC.left[c.student_id], y = String(s.left_on || '').slice(0, 4);
      return { t: s.full_name + (y ? ' · ' + y : ''), s: line(c), cls: y, cert: c, act: 'cert', v: c.id, key: `${code}:${c.id}:${print(c)}` }; };
    add('noscoreleft', 'hi', 'missing', 'alert', CC.leftCerts.filter(noScore).map(old('noscoreleft')));
    add('nofileleft', 'mid', 'missing', 'file', CC.leftCerts.filter(c => !noScore(c) && !c.file_id && !c.file_key).map(old('nofileleft')));
  }

  // 4. groups and accounts
  const cnt = {}; mem.forEach(m => { cnt[m.group_id] = (cnt[m.group_id] || 0) + 1; });
  const gi = groups.filter(g => g.active && (!g.days || !g.days.length || !g.start_time || (g.place === 'school' && !g.room) || (g.place === 'outside' && !g.centre) || (!g.teacher_slug && !g.tutor)));
  add('groupinfo', 'mid', 'other', 'calendar', gi.map(g => ({ t: g.title, s: [colName(g.subject), !g.days || !g.days.length || !g.start_time ? t('cc_need_time') : '', (g.place === 'school' && !g.room) || (g.place === 'outside' && !g.centre) ? t('cc_need_place') : '', !g.teacher_slug && !g.tutor ? t('cc_need_teacher') : ''].filter(Boolean).join(' · '), act: 'grp', v: g.id })));
  add('groupempty', 'lo', 'other', 'users', groups.filter(g => g.active && !cnt[g.id]).map(g => ({ t: g.title, s: colName(g.subject), act: 'grp', v: g.id })));
  add('teachers', 'lo', 'other', 'user', teachers.filter(x => !x.profile_id).map(x => ({ t: x.full_name, s: '', act: ADMIN ? 'admin' : '', v: x.slug })));
  return out;
}

/* ---------- "It is right": shared by the whole school (sql/191) ----------
   CC_OK: key → { who, at }. Key = check : certificate : its values. Without sql/191 the marks stay on this device (localStorage cc-ok). */
let CC_OK = new Map(), CC_SHARED = false;
const ccLocal = () => { try { return JSON.parse(localStorage.getItem('cc-ok') || '[]'); } catch { return []; } };
const ccLocalSet = (l) => { try { l.length ? localStorage.setItem('cc-ok', JSON.stringify(l)) : localStorage.removeItem('cc-ok'); } catch {} };
const ccParts = (key) => { const [k, c, ...s] = key.split(':'); return { c: +c, k, s: s.join(':') }; };
async function ccOkLoad() {
  const { data, error } = await sb.rpc('cc_ok_list'), mine = ccLocal();
  CC_SHARED = !error && Array.isArray(data);
  if (!CC_SHARED) { CC_OK = new Map(mine.map(k => [k, {}])); return; }
  CC_OK = new Map(data.map(r => [`${r.k}:${r.c}:${r.s}`, r]));
  if (!mine.length) return;
  // marks made on this device before 191 become shared once
  const now = new Set(ccChecks().flatMap(c => ccFlat(c.items)).filter(it => it.key && ccMark(it)).map(it => it.key)), send = mine.filter(k => now.has(k) && !CC_OK.has(k));
  if (!send.length || await ccOkPut(send, true)) ccLocalSet([]);
}
async function ccOkPut(keys, on) {
  if (CC_SHARED) {
    const { error } = await sb.rpc('cc_ok_set', { p_rows: keys.map(ccParts), p_on: on });
    if (error) { toast(niceError(error), 'err'); return false; }
  }
  keys.forEach(k => on ? CC_OK.set(k, { who: ME.profile.full_name, at: localDay() }) : CC_OK.delete(k));
  if (!CC_SHARED) ccLocalSet([...CC_OK.keys()]);
  return true;
}
const SEV_ORDER = { hi: 0, mid: 1, lo: 2 };
const CCF = { g: '', q: '', cls: '', by: 'check', hid: false, open: {} };
try { const v = JSON.parse(localStorage.getItem('cc-view') || '{}'); if (v.by === 'stu') CCF.by = 'stu'; } catch {}

const ccFlat = (items) => items.flatMap(it => it.sub || [it]);
// what is shown now: hidden ones out (or only them), then class and name
function ccPick(list) {
  const q = normName(CCF.q), okIt = (it) => CC_OK.has(it.key) === CCF.hid && (!CCF.cls || it.cls === CCF.cls) && (!q || nameMatches(normName(it.t), CCF.q));
  return list.map(c => ({ ...c, items: c.items.flatMap(it => {
    if (!it.sub) return okIt(it) ? [it] : [];
    const sub = it.sub.filter(okIt);
    return !sub.length ? [] : sub.length < CC_SAME ? sub : [{ ...it, sub, t: t('cc_same_n', { n: sub.length }) }];
  }) }));
}
const ccMark = (it) => ADMIN || (it.sid && MYHEAD.includes((CC.stu[it.sid] || {}).current_class_id));   // may say "It is right"
const ccCan = (it) => ADMIN || (ccMark(it) && !it.cert?.eduerp_id);   // a class teacher cannot change records copied from EduERP (database rule)
const ccIni = (n) => n.split(' ').slice(0, 2).map(x => x[0] || '').join('').toUpperCase();

// "Make it a task" (task-make.js): the task remembers check + record, never a name
function ccTask(it, c) {
  if (typeof TKM === 'undefined' || CCF.hid || !(it.cert || it.sid || it.v)) return '';
  const nm = it.t.split(' · ')[0];
  return TKM.btn(`${c.id}.${it.cert ? it.cert.id : it.sid || it.v}`, () => ({ title: `${t('cc_' + c.id)}: ${nm}`, text: [it.t, it.s, it.now ? it.now + (it.exp ? ' → ' + it.exp + ' (' + t('cc_expected') + ')' : '') : '', t('cc_' + c.id + '_d')].filter(Boolean).join('\n') }), true);
}
function ccRow(it, label, c) {
  if (it.sub) return `<li class="ccx-same"><details><summary><span class="ccx-av ccx-n">${it.sub.length}</span><span class="ccx-who"><b>${esc(it.t)}</b><small>${esc(it.s)}</small></span>${ccDiff(it)}
      <span class="ccx-go">${!it.sub.every(ccMark) ? '' : `<button type="button" class="btn ghost sm" data-okall="${esc(it.sub.map(x => x.key).join('\n'))}">${icon(CCF.hid ? 'eye' : 'check', 15)} ${esc(t(CCF.hid ? 'cc_unhide_all' : 'cc_right_all'))}</button>`}<span class="ccx-chev">${icon('chevDown', 18)}</span></span></summary>
      <ul>${it.sub.map(x => ccRow(x, '', c)).join('')}</ul></details></li>`;
  const [nm] = it.t.split(' · '), pdf = it.cert && (it.cert.file_id || it.cert.file_key);
  const fix = it.act && (it.act !== 'cert' || ccCan(it)), ok = CCF.hid && CC_OK.get(it.key), by = ok && ok.who ? t('cc_ok_by', { w: ok.who, d: fmtD(ok.at) }) : '';
  return `<li>${label ? '' : `<span class="ccx-av" aria-hidden="true">${esc(ccIni(nm))}</span>`}<span class="ccx-who">${label ? `<b>${esc(label)}</b>` : `<b>${esc(it.cls ? nm : it.t)}${it.cls ? ` <i class="ccx-cls">${esc(it.cls)}</i>` : ''}</b>`}${it.s ? `<small>${esc(it.s)}</small>` : ''}${by ? `<small class="ccx-by">${icon('check', 13)} ${esc(by)}</small>` : ''}</span>${ccDiff(it)}
    <span class="ccx-go">${pdf ? `<button type="button" class="btn ghost sm" data-pdf="${it.cert.id}">${icon('file', 15)} PDF</button>` : ''}${ccTask(it, c)}${it.key && ccMark(it) ? `<button type="button" class="ccx-ok" data-ok="${esc(it.key)}" title="${esc(t(CCF.hid ? 'cc_unhide' : 'cc_right'))}" aria-label="${esc(t(CCF.hid ? 'cc_unhide' : 'cc_right') + ': ' + it.t)}">${icon(CCF.hid ? 'eye' : 'check', 17)}</button>` : ''}${fix ? `<button type="button" class="btn sm" data-act="${it.act}" data-v="${esc(String(it.v))}"${it.f ? ` data-f="${it.f}"` : ''}>${esc(t('cc_fix'))}</button>` : ''}</span></li>`;
}
function ccDiff(it) {
  if (!it.now) return '';
  return `<span class="ccx-diff${it.late ? ' late' : ''}"><span class="${it.exp ? 'was' : ''}">${esc(it.now)}</span>${it.exp ? `${icon('arrowRight', 14)}<span class="exp" title="${esc(t('cc_expected'))}">${esc(it.exp)}</span>` : ''}</span>`;
}

function ccHero(all) {
  const bad = new Set(all.filter(c => c.id !== 'expired' && c.id !== 'ielts' && c.id !== 'expiring').flatMap(c => ccFlat(c.items)).filter(it => it.cert && CC.stu[it.cert.student_id] && !CC_OK.has(it.key)).map(it => it.cert.id));   // the ring counts only those who study now
  const n = CC.certs.length, pct = n ? Math.floor((n - bad.size) / n * 100) : 100, R = 46, L0 = 2 * Math.PI * R;
  const vis = (sev) => all.filter(c => c.sev === sev).reduce((a, c) => a + ccPickOpen(c).length, 0), hi = vis('hi'), mid = vis('mid');
  return `<section class="ccx-hero"><div class="ccx-ring" role="img" aria-label="${esc(t('cc_ring', { a: n - bad.size, b: n }))}"><svg viewBox="0 0 108 108"><circle cx="54" cy="54" r="${R}"/><circle class="on" cx="54" cy="54" r="${R}" stroke-dasharray="${L0 * pct / 100} ${L0}"/></svg><b>${pct}<small>%</small></b></div>
    <div class="ccx-sum"><h2>${esc(hi + mid ? t('cc_head_n', { n: hi + mid }) : t('cc_head_ok'))}</h2><p>${esc(t('cc_ring', { a: n - bad.size, b: n }))}</p>
      <div class="ccx-sev">${hi ? `<span class="hi">${esc(t('cc_sev_hi', { n: hi }))}</span>` : ''}${mid ? `<span class="mid">${esc(t('cc_sev_mid', { n: mid }))}</span>` : ''}</div></div>
    <div class="ccx-act"><button type="button" class="btn" id="ccRe">${icon('check', 16)} ${esc(t('cc_recheck'))}</button><button type="button" class="btn ghost" id="ccXl">${icon('download', 16)} Excel</button>
      <small>${esc(t('cc_at', { h: CC.at.toTimeString().slice(0, 5) }))}</small></div></section>`;
}
// open findings of one check, without the page's filters; several records in one line count once
const ccPickOpen = (c) => c.items.filter(it => it.sub ? it.sub.some(x => !CC_OK.has(x.key)) : !CC_OK.has(it.key));

function ccDraw() {
  const all = ccChecks(), box = $('viewC'), hidN = all.flatMap(c => ccFlat(c.items)).filter(it => it.key && CC_OK.has(it.key)).length;
  if (!hidN) CCF.hid = false;
  const total = all.filter(c => c.sev !== 'lo').reduce((a, c) => a + ccPickOpen(c).length, 0);
  $('ccN').hidden = !total; $('ccN').textContent = total;
  const gN = (g) => all.filter(c => !g || c.g === g).reduce((a, c) => a + ccPickOpen(c).length, 0);
  const tile = (g, ic) => `<button type="button" class="ccx-tile g-${g || 'all'}" data-g="${g}" aria-pressed="${CCF.g === g}"><span>${icon(ic, 19)}</span><b>${gN(g) || '✓'}</b><small>${esc(t('cc_g_' + (g || 'all')))}</small></button>`;
  const clss = [...new Set(Object.values(CC.stu).map(s => s.cls))].filter(Boolean).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
  box.innerHTML = ccHero(all) + `<div class="ccx-tiles" role="group">${tile('', 'layers')}${Object.entries(CC_GROUPS).map(([g, ic]) => tile(g, ic)).join('')}</div>
    <div class="ccx-bar"><div class="search grow"><span>${icon('search', 16)}</span><input id="ccQ" type="search" autocomplete="off" placeholder="${esc(t('ct_search'))}" aria-label="${esc(t('ct_search'))}" value="${esc(CCF.q)}"></div>
      <select id="ccCls" aria-label="${esc(t('ct_class'))}"><option value="">${esc(t('cc_all_cls'))}</option>${clss.map(c => `<option${c === CCF.cls ? ' selected' : ''}>${esc(c)}</option>`).join('')}</select>
      <div class="ccx-seg" role="group">${['check', 'stu'].map(b => `<button type="button" data-by="${b}" aria-pressed="${CCF.by === b}">${esc(t('cc_by_' + b))}</button>`).join('')}</div>
      ${hidN ? `<button type="button" class="ccx-hid" id="ccHid" aria-pressed="${CCF.hid}">${icon('eyeOff', 16)} ${esc(t('cc_hidden', { n: hidN }))}</button>` : ''}</div>
    ${CCF.hid ? `<p class="ccx-note">${esc(t(CC_SHARED ? 'cc_hidden_all' : 'cc_hidden_d'))}</p>` : ''}<div class="cc-list" id="ccList" aria-live="polite"></div>`;
  ccList(all);
  $('ccRe').onclick = () => checkView();
  $('ccXl').onclick = () => ccExcel(ccPick(ccChecks()).filter(c => !CCF.g || c.g === CCF.g));
  $('ccQ').oninput = (e) => { CCF.q = e.target.value; ccList(all); };
  $('ccCls').onchange = (e) => { CCF.cls = e.target.value; ccList(all); };
  if ($('ccHid')) $('ccHid').onclick = () => { CCF.hid = !CCF.hid; ccDraw(); };
}
function ccList(all) {
  const list = ccPick(all).filter(c => !CCF.g || c.g === CCF.g), full = list.filter(c => c.items.length).sort((a, b) => SEV_ORDER[a.sev] - SEV_ORDER[b.sev]);
  const filtered = CCF.q || CCF.cls || CCF.hid;
  let h = '';
  if (CCF.by === 'stu') {
    const by = {}; full.forEach(c => ccFlat(c.items).forEach(it => { if (it.sid) (by[it.sid] = by[it.sid] || []).push([c, it]); }));
    const rows = Object.entries(by).sort((a, b) => Math.min(...a[1].map(x => SEV_ORDER[x[0].sev])) - Math.min(...b[1].map(x => SEV_ORDER[x[0].sev])) || b[1].length - a[1].length || CC.stu[a[0]].full_name.localeCompare(CC.stu[b[0]].full_name));
    h = rows.map(([sid, l]) => `<section class="card ccx-stu"><header><span class="ccx-av">${esc(ccIni(CC.stu[sid].full_name))}</span><a href="student.html?id=${encodeURIComponent(sid)}">${esc(CC.stu[sid].full_name)}</a><i class="ccx-cls">${esc(CC.stu[sid].cls)}</i></header><ul class="ccx-ul">${l.map(([c, it]) => ccRow(it, t('cc_' + c.id), c)).join('')}</ul></section>`).join('');
  } else {
    h = full.map((c, i) => { const op = CCF.open[c.id] ?? (filtered || CCF.g || c.sev === 'hi' || i === 0);
      return `<details class="card ccx sev-${c.sev}" data-id="${c.id}"${op ? ' open' : ''}><summary><span class="ccx-ic">${icon(c.ic, 19)}</span><span class="ccx-t"><b>${esc(t('cc_' + c.id))}</b><small>${esc(t('cc_' + c.id + '_d'))}</small></span><em>${c.items.length}</em><span class="ccx-chev">${icon('chevDown', 18)}</span></summary>
        <ul class="ccx-ul">${c.items.slice(0, 80).map(it => ccRow(it, '', c)).join('')}</ul>${c.items.length > 80 ? `<p class="muted small ccx-more">${esc(t('ct_more', { n: c.items.length - 80 }))}</p>` : ''}</details>`; }).join('');
    const okd = filtered ? [] : list.filter(c => !c.items.length);
    if (okd.length) h += `<div class="ccx-good"><b>${icon('check', 16)} ${esc(t('cc_good', { n: okd.length }))}</b>${okd.map(c => `<span>${esc(t('cc_' + c.id))}</span>`).join('')}</div>`;
  }
  $('ccList').innerHTML = h || emptyState(filtered ? 'search' : 'check', t(filtered ? 'cc_none_f' : 'cc_head_ok'));
  $('ccList').querySelectorAll('details.ccx').forEach(d => { d.ontoggle = () => { CCF.open[d.dataset.id] = d.open; }; });
}
function ccExcel(list) {
  const rows = [[t('cc_tab') + ' · ' + fmtD(localDay())], [], [t('cc_x_what'), t('ct_student'), t('ct_class'), t('cc_x_rec'), t('cc_x_now'), t('cc_expected')]];
  list.forEach(c => ccFlat(c.items).forEach(it => rows.push([t('cc_' + c.id), it.cls ? it.t.split(' · ')[0] : it.t, it.cls || '', it.s || '', it.now || '', it.exp || ''])));
  const a = document.createElement('a'); a.href = URL.createObjectURL(CT_XLSX.book([{ name: t('cc_tab').slice(0, 30), rows, widths: [40, 32, 8, 44, 18, 18], freeze: [0, 3], filterRow: 3 }]));
  a.download = 'data-check-' + localDay() + '.xlsx'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
async function checkView(quiet) {
  if (!quiet) { const tb = $('tabC'), bar = tb.parentElement; bar.scrollLeft = tb.offsetLeft - bar.offsetLeft - (bar.clientWidth - tb.offsetWidth) / 2; }   // the open tab in sight
  if (!quiet && !CC) $('viewC').innerHTML = `<div class="ccx-hero">${skel(3)}</div>${skel(4, 54)}`;
  try { await ccLoad(); await ccOkLoad(); } catch (e) { if (!quiet) $('viewC').innerHTML = emptyState('shield', niceError(e)); return; }
  if (quiet && $('viewC').hidden) { const n = ccChecks().filter(c => c.sev !== 'lo').reduce((a, c) => a + ccPickOpen(c).length, 0); $('ccN').hidden = !n; $('ccN').textContent = n; return; }
  if (typeof TKM !== 'undefined') { if (!CC_TK) { CC_TK = 1; await TKM.load('certs.html#check', ME.user.id); TKM.wire($('viewC'), () => { const y = scrollY; ccDraw(); scrollTo(0, y); }); } }
  ccDraw();
  if (CC_TK === 1) { CC_TK = 2; if (typeof TKM !== 'undefined') TKM.show($('viewC'), START_HASH); }
}
let CC_TK = 0;
// after a certificate was saved in the "Fix" window (certs-add.js)
function ccSaved() { if (!$('viewC').hidden) checkView(true); }

$('viewC').addEventListener('click', async (e) => {
  const b = e.target.closest('button'); if (!b || !CC) return;
  const d = b.dataset;
  if (b.closest('summary')) e.preventDefault();   // a button in a heading must not open or close it
  if ('g' in d) { CCF.g = d.g; ccDraw(); $('viewC').querySelector(`[data-g="${d.g}"]`)?.focus(); }
  else if (d.by) { CCF.by = d.by; try { localStorage.setItem('cc-view', JSON.stringify({ by: d.by })); } catch {} ccDraw(); }
  else if (d.ok || d.okall) {
    const y = scrollY, on = !CCF.hid; b.disabled = true;
    if (!await ccOkPut((d.ok || d.okall).split('\n'), on)) { b.disabled = false; return; }
    toast(t(!on ? 'cc_back' : CC_SHARED ? 'cc_hid_all' : 'cc_hid_ok')); ccDraw(); scrollTo(0, y);
  } else if (d.pdf) {
    const w = window.open('', '_blank'); b.disabled = true;
    try { const j = await filesApi({ action: 'cert-download', cert_id: +d.pdf }); if (w) w.location.href = j.url; else location.href = j.url; }
    catch { if (w) w.close(); toast(t('sp_cert_pdf_err'), 'err'); } finally { b.disabled = false; }
  } else if (d.act) {
    const v = d.v;
    if (d.act === 'cert') { const c = [...CC.certs, ...CC.leftCerts].find(x => String(x.id) === v), s = c && (CC.stu[c.student_id] || CC.left[c.student_id]); if (s) openCertAdd({ id: s.id, name: s.full_name, cls: s.cls || String(s.left_on || '').slice(0, 4) }, null, c); }
    else if (d.act === 'cls') { showTab('s'); FL.flags.clear(); if (d.f) FL.flags.add(d.f); openClass(+v); }
    else if (d.act === 'grp') { showTab('g'); setTimeout(() => { const g = GRP.find(x => x.id === +v); if (g && canEditGroup(g)) groupEditor(g); else document.querySelector(`#groups [data-g="${v}"]`)?.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 600); }
    else if (d.act === 'stu') location.href = 'student.html?id=' + encodeURIComponent(v);
    else if (d.act === 'admin') location.href = 'teacher.html?s=' + encodeURIComponent(v);
  }
});
// the number on the tab, shortly after the page opens
setTimeout(() => { if (!CC && typeof CLSBY !== 'undefined' && Object.keys(CLSBY).length) checkView(true).catch(() => {}); }, 2500);
