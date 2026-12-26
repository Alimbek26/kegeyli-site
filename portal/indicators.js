/* Reports → "Indicator tables" (reports.html#tables), admins only: the agency's key-indicator tables filled from the portal.
   Rules indicators-core.js (INC), layout indicators-sheets.js (INS), Excel indicators-xlsx.js (INX). Only reads the database: students (graduates),
   student_exam_certificates, uni_applications. What is typed here (tables 6 and 9) and the choices stay in localStorage `kq-ind-v1` on this device. */
const IND = (function () {
  const KEY = 'kq-ind-v1', TAB = ['kpi', '1', '2', '3', 'f', '6', '9'], FIELD = { org: 4, pos: 5, area: 6, year: 7 };
  let D = null, box = null, st = null, O = null, SH = [], cur = 0, onlyUnk = false;
  const load0 = () => { let v = {}; try { v = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch {} return { t: Object.fromEntries(TAB.map(k => [k, 1])), lists: true, dir: 'Ф.Низаматдинова', job: {}, olymp: {}, last: 0, ...v }; };
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch {} };

  async function read() {
    const s = await fetchAll(() => sb.from('students').select('id, full_name, father_name, left_on, left_reason').eq('status', 'graduated').order('id'));
    if (s.error) throw s.error;
    const [c, a] = await Promise.all([fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, cert_type, subject, level, result').order('id')), fetchAll(() => sb.from('uni_applications').select('id, student_id, stage').eq('stage', 'enrolled').order('id'))]);
    if (c.error) throw c.error;
    const ids = new Set((s.data || []).map(x => x.id));
    return { students: s.data || [], certs: (c.data || []).filter(x => ids.has(x.student_id)), enrolled: (a.data || []).map(x => x.student_id) };
  }
  const yearsOf = () => [...new Set(D.students.map(s => +String(s.left_on || '').slice(0, 4)).filter(Boolean))].sort((a, b) => b - a);
  function work() { O = INC.build({ ...D, last: st.last, job: st.job, olymp: st.olymp }); SH = INS.make(O, { t: st.t, lists: st.lists, dir: st.dir }); if (cur >= SH.length) cur = 0; }

  async function view(el) {
    box = el; st = st || load0(); el.innerHTML = '<div class="card skel" style="height:260px"></div>';
    try { D = D || await read(); if (typeof TKM !== 'undefined') await TKM.load('reports.html#tables', ME.user.id); } catch (e) { el.innerHTML = `<div class="card">${emptyState('alert', niceError(e))}</div>`; return; }
    if (!yearsOf().includes(st.last)) st.last = yearsOf()[0] || new Date().getFullYear();
    work();
    el.innerHTML = `<div class="ind"><section class="card ind-set"><div class="ind-top"><div><h2>${esc(t('ind_h'))}</h2><p>${esc(t('ind_p'))}</p></div>
        <div class="ind-go"><button type="button" class="btn" data-a="xls">${icon('download', 17)} ${esc(t('ind_xls'))}</button><button type="button" class="btn ghost" data-a="print">${icon('file', 17)} ${esc(t('ind_print'))}</button></div></div>
      <fieldset><legend>${esc(t('ind_which'))}</legend>${TAB.map(k => `<label class="ind-ck"><input type="checkbox" data-t="${k}"${st.t[k] ? ' checked' : ''}><span>${esc(t('ind_t_' + k))}</span></label>`).join('')}</fieldset>
      <div class="ind-row"><label>${esc(t('ind_last'))}<select data-s="last">${yearsOf().map(y => `<option value="${y}"${y === st.last ? ' selected' : ''}>${INC.schoolYear(y)}</option>`).join('')}</select></label>
        <label>${esc(t('ind_dir'))}<input data-s="dir" maxlength="60" value="${esc(st.dir)}"></label>
        <label class="ind-sw"><input type="checkbox" data-s="lists"${st.lists ? ' checked' : ''}> ${esc(t('ind_lists'))}</label></div></section>
      <section id="indW"></section><nav class="ind-tabs" id="indT" aria-label="${esc(t('ind_which'))}"></nav><section class="ind-paper" id="indP"></section></div>`;
    el.onclick = click; el.onchange = change;
    const ref = location.hash.split('/')[1] || ''; if (/^job\./.test(ref)) cur = Math.max(0, SH.findIndex(s => s.id === 'nine'));
    paint(); if (typeof TKM !== 'undefined') { TKM.wire(el, paint); TKM.show(el); }
  }
  function warn() {
    const W = O.warn, names = (l) => l.map(x => `<li>${esc(x.name)} <small>${INC.schoolYear(x.y)}${x.what ? ' · ' + esc(x.what) : ''}</small></li>`).join(''), rows = [];
    const task = (k, l, s) => typeof TKM === 'undefined' ? '' : TKM.btn(`${k}.${st.last}`, () => ({ title: s, text: l.slice(0, 60).map(x => `- ${x.name}, ${INC.schoolYear(x.y)}${x.what ? ' · ' + x.what : ''}`).join('\n') + (l.length > 60 ? `\n+ ${l.length - 60}` : '') }));
    if (st.t[9] && W.job.length) rows.push(['bad', t('ind_w_job', { n: W.job.length }), names(W.job), `${task('wjob', W.job, t('ind_w_job', { n: W.job.length }))}<button type="button" class="btn sm" data-a="unk">${esc(t('ind_w_job_b'))}</button>`]);
    if (st.t[6] && !O.years.some(y => (st.olymp[y.y] || []).some(Boolean))) rows.push(['bad', t('ind_w_ol'), '', `${task('wol', [], t('ind_w_ol'))}<button type="button" class="btn sm" data-a="six">${esc(t('ind_w_job_b'))}</button>`]);
    if ((st.t[1] || st.t.f) && W.nolevel.length) rows.push(['', t('ind_w_nolevel', { n: W.nolevel.length }), names(W.nolevel), task('wlevel', W.nolevel, t('ind_w_nolevel', { n: W.nolevel.length }))]);
    if ((st.t[2] || st.t[3]) && W.score.length) rows.push(['', t('ind_w_score', { n: W.score.length }), names(W.score), task('wscore', W.score, t('ind_w_score', { n: W.score.length }))]);
    if (st.t[1] && W.other.length) rows.push(['', t('ind_w_other', { n: W.other.length }), names(W.other)]);
    return rows.length ? `<div class="card ind-w"><h3>${icon('alert', 18)} ${esc(t('ind_chk'))}</h3><ul>${rows.map(r => `<li class="${r[0]}">${r[2] ? `<details><summary>${esc(r[1])}</summary><ol>${r[2]}</ol></details>` : `<span>${esc(r[1])}</span>`}${r[3] ? `<span class="ind-wb">${r[3]}</span>` : ''}</li>`).join('')}</ul></div>`
      : `<p class="card ind-ok">${icon('check', 18)} ${esc(t('ind_ok'))}</p>`;
  }
  // one grid as a table; ed = the cells of tables 6 and 9 can be typed in (screen only)
  function grid(s, ed) {
    const latin = Object.fromEntries(D.students.map(x => [x.id, x.full_name]));
    const body = s.rows.map(r => {
      if (ed && onlyUnk && s.id === 'nine' && r[3] && r[3].k !== 'th' && r[3].job && r[3].job.st && !r[3].job.typed) return '';
      if (!r.length) return `<tr class="gap"><td colspan="${s.cols}"></td></tr>`;
      return `<tr>${r.map(q => {
        const tag = q.k === 'th' ? 'th' : 'td', span = (q.c > 1 ? ` colspan="${q.c}"` : '') + (q.r > 1 ? ` rowspan="${q.r}"` : ''); let v = esc(q.v == null ? '' : q.v).replace(/\n/g, '<br>');
        if (ed && q.job && !q.edit) v = `<select data-job="${esc(q.job.id)}" aria-label="${esc(q.job.name)}"><option value="">${esc(t('ind_choose'))}</option>${INC.JOB.map(j => `<option${j === q.job.st ? ' selected' : ''}>${j}</option>`).join('')}</select>`;
        else if (ed && q.edit && (q.edit[0] === 'o' || (q.job.st && q.job.st !== INC.JOB[1]))) v = `<textarea rows="${q.edit[0] === 'o' ? 2 : 1}" data-e="${esc(q.edit.join('|'))}" placeholder="${esc(q.edit[0] === 'o' ? q.v : '—')}" maxlength="160" aria-label="${esc((q.job ? q.job.name : q.edit[1]) + ' · ' + (q.job ? s.rows[3][FIELD[q.edit[2]]].v : s.rows[3][2 + q.edit[2]].v))}">${esc(q.raw)}</textarea>`;
        if (ed && s.id === 'nine' && q.k === 'name' && r[3] && r[3].job && typeof TKM !== 'undefined') { const j = r[3].job; v = TKM.btn('job.' + j.id, () => ({ title: t('tkm_job_t', { n: latin[j.id] || j.name }), text: t('tkm_job_d', { y: r[2].v, s: j.st || t('tkm_job_no') }) }), true) + v; }
        return `<${tag} class="i-${q.k}"${span}>${v}</${tag}>`; }).join('')}</tr>`; }).join('');
    return `<table class="ind-g${s.cols > 40 ? ' wide' : ''}"><colgroup>${s.widths.map(w => `<col style="width:${(w / s.widths.reduce((a, b) => a + b, 0) * 100).toFixed(2)}%">`).join('')}</colgroup><tbody>${body}</tbody></table>`;
  }
  function paint() {
    box.querySelector('#indW').innerHTML = warn();
    box.querySelector('#indT').innerHTML = SH.map((s, i) => `<button type="button" data-i="${i}" aria-pressed="${i === cur}">${esc(s.name)}</button>`).join('');
    const s = SH[cur];
    box.querySelector('#indP').innerHTML = !s ? emptyState('file', t('ind_none')) : `${s.id ? `<div class="ind-ed"><span>${icon('edit', 15)} ${esc(t('ind_local'))}</span>${s.id === 'nine' ? `<label><input type="checkbox" data-u${onlyUnk ? ' checked' : ''}> ${esc(t('ind_unk'))}</label>` : ''}</div>` : ''}<div class="ind-scroll" tabindex="0">${grid(s, true)}</div>`;
  }
  function open(id) { cur = Math.max(0, SH.findIndex(s => s.id === id)); paint(); box.querySelector('#indT').scrollIntoView({ block: 'start', behavior: 'smooth' }); const b = box.querySelector('#indT [aria-pressed="true"]'); if (b) b.scrollIntoView({ block: 'nearest', inline: 'center' }); }
  function click(e) {
    const a = e.target.closest('[data-a]'), i = e.target.closest('#indT [data-i]');
    if (i) { cur = +i.dataset.i; onlyUnk = false; const x = box.querySelector('#indT').scrollLeft; paint(); box.querySelector('#indT').scrollLeft = x; return; }
    if (!a) return;
    if (a.dataset.a === 'unk') { onlyUnk = true; return open('nine'); } if (a.dataset.a === 'six') return open('six');
    work(); if (!SH.length) return toast(t('ind_none'), 'err');
    if (a.dataset.a === 'xls') { const u = document.createElement('a'); u.href = URL.createObjectURL(INX.book(SH)); u.download = `Kegeyli IM korsatkichlar ${localDay()}.xlsx`; document.body.appendChild(u); u.click(); u.remove(); setTimeout(() => URL.revokeObjectURL(u.href), 4000); toast(t('ind_done')); }
    else { const p = document.getElementById('printArea'); p.innerHTML = `<div class="ind-print">${SH.map(s => `<section>${grid(s, false)}</section>`).join('')}</div>`; document.body.classList.add('print-slip', 'print-ind'); setTimeout(() => window.print(), 60); }
  }
  function change(e) {
    const q = e.target;
    if (q.dataset.t) st.t[q.dataset.t] = q.checked ? 1 : 0;
    else if (q.dataset.s) st[q.dataset.s] = q.type === 'checkbox' ? q.checked : q.dataset.s === 'last' ? +q.value : q.value.trim();
    else if ('u' in q.dataset) { onlyUnk = q.checked; return paint(); }
    else if (q.dataset.job) { const j = st.job[q.dataset.job] = st.job[q.dataset.job] || {}; if (q.value) j.st = q.value; else delete st.job[q.dataset.job]; }
    else if (q.dataset.e) { const [k, id, f] = q.dataset.e.split('|'); if (k === 'o') { (st.olymp[id] = st.olymp[id] || ['', '', '', ''])[+f] = q.value.trim(); } else (st.job[id] = st.job[id] || {})[f] = q.value.trim(); }
    else return;
    const name = SH[cur] && SH[cur].name, sc = box.querySelector('.ind-scroll'), pos = sc ? [sc.scrollLeft, sc.scrollTop] : null, foc = q.dataset.job;
    keep(); work(); cur = Math.max(0, SH.findIndex(s => s.name === name)); paint();
    const s2 = box.querySelector('.ind-scroll'); if (pos && s2) [s2.scrollLeft, s2.scrollTop] = pos;
    if (foc) box.querySelector(`[data-job="${CSS.escape(foc)}"]`)?.focus({ preventScroll: true });
  }
  window.addEventListener('afterprint', () => document.body.classList.remove('print-ind'));
  return { view, state: () => ({ O, SH, st }) };
})();
