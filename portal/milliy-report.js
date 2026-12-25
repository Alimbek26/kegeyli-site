// Milliy dástúr, part 4 (sql/197): tab #report (month, school year or year; Word and print) and the alerts switch on the dashboard. Loaded BEFORE milliy.js, uses its helpers.
// What the paper says comes from milliy-report-core.js (MRC), always in Uzbek. Labels mq_p_* (report), mq_e_* is taken, mq_z_* (alerts); styles mq-pp*. MRP.notes = null while sql/197 is not run: no tab, no switch.
const MRP = (() => {
  const M = { notes: null }, DOCX = 'docx-write.js?v=20261217or'; let P = null, AL = null;
  M.load = async () => {
    const a = await fetchAll(() => sb.from('md_report_notes').select('*').order('period'));
    if (a.error) { if (/PGRST205|42P01|does not exist|not found/.test((a.error.code || '') + a.error.message)) { M.notes = null; return; } throw a.error; }
    M.notes = a.data; const r = await sb.rpc('md_alert_me'); AL = r.error ? null : r.data;
  };
  const data = () => ({ students: STU, scores: SCORES, meets: MEETS, att: ATT, tasks: TASKS, prog: PROG, apps: MAPP.rows, unis: MAPP.unis?.(), rating: MRAT.rows, notes: M.notes.find(n => n.period === P), me: ME.profile?.full_name || '' });
  const first = () => [...MEETS.map(m => m.held_on), ...TASKS.map(x => String(x.created_at || '').slice(0, 10)), ...PROG.map(p => p.taken_on)].filter(x => /^20\d\d-/.test(x) && x <= today()).sort()[0] || today();
  const lines = (s) => esc(s).replace(/\n/g, '<br>');
  const html = (b) => (b.h ? `<h3>${esc(b.h)}</h3>` : b.t ? `<div class="mq-pp-t"><table class="no-cards${b.t.head.length > 6 ? ' wide' : ''}"><colgroup>${b.t.w.map(w => `<col style="width:${w}%">`).join('')}</colgroup><thead><tr>${b.t.head.map(x => `<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${b.t.rows.map(r => `<tr>${r.map((x, i) => `<td class="${b.t.a[i]}">${lines(x)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
    : b.sign ? `<div class="mq-pp-s"><span>${esc(b.sign[0])}</span><span>____________________</span><span>${esc(b.sign[1])}</span></div><p>${esc(b.on)}</p>` : `<p class="${b.c ? 'c' : ''}${b.b ? ' b' : ''}${b.s ? ' s' : ''}">${lines(b.p)}</p>`);
  const load1 = (src) => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => no(new Error('network')); document.head.appendChild(s); });
  const file = () => `Milliy_dastur_hisobot_${P.replace('/', '-')}`;
  M.word = (B) => {
    const W = 9350, blocks = B.flatMap(b => (b.h ? [{ p: b.h, b: true, before: 10, after: 4 }] : b.t ? [{ table: { widths: b.t.w.map(w => Math.round(w / 100 * W)), head: b.t.head, rows: b.t.rows, align: b.t.a, size: b.t.head.length > 6 ? 9 : 11 } }]
      : b.sign ? [{ p: `${b.sign[0]}  ____________________  ${b.sign[1]}`, before: 24, after: 4 }, { p: b.on }] : [{ p: b.p, b: b.b, align: b.c ? 'center' : b.s ? 'left' : 'both', size: b.s ? 10 : undefined, after: b.c ? 2 : 6 }]));
    return makeDocx({ blocks, title: file(), font: 'Times New Roman', size: 12 });
  };
  M.view = () => {
    const L1 = MRC.periods(first(), today()); if (!P || ![...L1.month, ...L1.school, ...L1.year].includes(P)) P = L1.month[0];
    act(`<button class="btn ghost" id="aPr">${icon('file', 16)} ${esc(t('mq_p_print'))}</button><button class="btn" id="aWord">${icon('download', 16)} ${esc(t('mq_p_word'))}</button>`);
    const n = M.notes.find(x => x.period === P) || {}, opt = (k) => `<optgroup label="${esc(t('mq_p_' + k))}">${L1[k].map(v => `<option value="${v}"${v === P ? ' selected' : ''}>${esc(MRC.range(v).name)}</option>`).join('')}</optgroup>`;
    $('view').innerHTML = `<div class="card mq-pp-c"><div class="un-f"><label class="un-wide">${esc(t('mq_p_period'))}<select id="ppP">${opt('month')}${opt('school')}${opt('year')}</select></label>
        ${area('done', 'mq_p_done', n.done, 4000)}${area('problems', 'mq_p_prob', n.problems, 4000)}${area('plans', 'mq_p_plan', n.plans, 4000)}</div><p class="muted">${esc(t('mq_p_how'))}</p><p class="err" role="alert" hidden></p><button type="button" class="btn" id="ppS" disabled>${icon('check', 16)} ${esc(t('save'))}</button></div>
      <article class="mq-pp" lang="uz" id="ppPaper"></article>`;
    const c = $('view').querySelector('.mq-pp-c'), box = [...c.querySelectorAll('textarea')], btn = $('ppS'), get = () => Object.fromEntries(box.map(b => [b.name, b.value.trim() || null]));
    const was = JSON.stringify(get()), dirty = () => JSON.stringify(get()) !== was;
    const build = () => MRC.build({ ...data(), notes: get() }, P, today()), draw = () => { $('ppPaper').innerHTML = build().map(html).join(''); btn.disabled = !dirty(); };
    box.forEach(b => { b.oninput = draw; }); draw();
    const save = async () => { const { error } = await sb.from('md_report_notes').upsert({ period: P, ...get() }, { onConflict: 'period' }); if (error) { const e = c.querySelector('.err'); e.textContent = errText(error); e.hidden = false; return false; } return true; };
    btn.onclick = async () => { btn.disabled = true; if (await save()) { toast(t('saved')); await reload(); } else btn.disabled = false; };
    // typed words are saved before another period opens or a file is made: the file and the portal always agree
    $('ppP').onchange = async (e) => { const v = e.target.value; if (dirty() && !await save()) { e.target.value = P; return; } P = v; await reload(); };
    $('aPr').onclick = async () => { if (dirty() && !await save()) return; const T = document.title; document.title = file(); window.print(); document.title = T; btn.disabled = true; };
    $('aWord').onclick = async () => { if (dirty() && !await save()) return; btn.disabled = true; try { if (!window.makeDocx) await load1(DOCX); downloadBlob(M.word(build()), file() + '.docx'); } catch (x) { toast(niceError(x), 'err'); } };
  };
  M.home = () => (!M.notes || !AL ? '' : `<div class="card mq-z"><div><h2>${icon('bell', 18)} ${esc(t('mq_z_t'))}</h2><p class="muted">${esc(t(AL.on ? (AL.tg ? 'mq_z_on' : 'mq_z_notg') : 'mq_z_off'))}${AL.on && !AL.tg ? ` <a href="profile.html#notify">${esc(t('mq_z_link'))}</a>` : ''}</p>${AL.on ? `<p class="mq-pre">${esc(AL.today || t('mq_z_none'))}</p>` : ''}</div><button type="button" class="btn ${AL.on ? 'ghost' : ''}" data-alon="${AL.on ? 0 : 1}">${esc(t(AL.on ? 'mq_z_b0' : 'mq_z_b1'))}</button></div>`);
  M.wire = () => on('[data-alon]', async (b) => { b.disabled = true; const r = await sb.rpc('md_alert_set', { p_on: b.dataset.alon === '1' }); if (r.error) { toast(errText(r.error), 'err'); b.disabled = false; return; } AL = r.data; toast(t('saved')); route(); });
  return M;
})();
