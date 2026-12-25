// Milliy dástúr, part 3 (tab #rating, sql/196): the programme's rating, 10 categories and 100 points. Loaded BEFORE milliy.js, uses its helpers ($, t, dlg, inp, pick, area, val, av …).
// The points are only copied from the platform by hand, never worked out here. What to do next: MDC.rateTodo(). Labels mq_k_*, styles mq-rt*. MRAT.rows = null while sql/196 is not run (no tab then).
const MRAT = (() => {
  const M = { rows: null }, STATES = ['collect', 'review', 'approved', 'rejected'], IC = { collect: 'edit', review: 'clock', approved: 'check', rejected: 'x' };
  M.load = async () => {
    const a = await fetchAll(() => sb.from('md_rating').select('*').order('id'));
    if (a.error) { if (/PGRST205|42P01|does not exist|not found/.test((a.error.code || '') + a.error.message)) { M.rows = null; return; } throw a.error; }
    M.rows = a.data;
  };
  const cat = (c) => t('mq_k_' + c), of = (sid) => (M.rows || []).filter(r => r.student_id === sid), card = (sid, c) => of(sid).find(r => r.category === c);
  const todo = (s) => MDC.rateTodo(of(s.id), SCORES.filter(c => c.student_id === s.id), today());
  M.urgent = () => (M.rows ? active().filter(s => todo(s).some(x => ['fix', 'date', 'add'].includes(x.k))).map(s => s.id) : []);
  const pts = (v) => (v == null ? '—' : String(+v));
  const why = (x) => t('mq_k_do_' + x.k, { n: x.n, d: x.d && fmtDate(x.d) });
  const cell = (s, c) => {
    const r = card(s.id, c), v = r?.state === 'approved' && r.points != null ? +r.points : null, lab = `${s.full_name}, ${cat(c)}: ${r ? t('mq_k_s_' + r.state) + (v != null ? ', ' + t('mq_k_p', { n: v }) : '') : t('mq_k_empty')}`;
    return `<button type="button" class="mq-rt-c ${r ? r.state : ''}" data-rate="${s.id}:${c}" title="${esc(lab)}" aria-label="${esc(lab)}">${r ? (v != null ? `<b>${v}</b>` : icon(IC[r.state], 16)) : icon('plus', 14)}</button>`;
  };
  const total = (v) => `<span class="mq-rt-t"><b>${pts(v)}</b><small>/ 100</small></span>`;
  M.wire = () => on('[data-rate]', (b) => { const [sid, c] = b.dataset.rate.split(':'); openCard(stu(+sid), c); });
  M.card = (s) => {   // on the student's page
    if (!M.rows) return '';
    const l = MDC.RCATS.map(c => card(s.id, c)).filter(Boolean), td = todo(s), v = MDC.points(l);
    return `<div class="card"><div class="card-h"><h2>${icon('star', 18)} ${esc(t('mq_k_title'))}</h2>${total(v)}</div>
      ${td.length ? `<ul class="mq-why mq-rt-w">${td.map(x => `<li><b>${esc(cat(x.cat))}</b>: ${esc(why(x))}</li>`).join('')}</ul>` : ''}
      ${l.map(r => `<button type="button" class="mq-rt-r" data-rate="${s.id}:${r.category}"><span><b>${esc(cat(r.category))}</b><small>${[r.items.length && r.items.map(i => i.t).join(', '), r.reply].filter(Boolean).map(esc).join(' · ')}</small></span><em class="mq-rt-s ${r.state}">${icon(IC[r.state], 14)} ${esc(t('mq_k_s_' + r.state))}</em><strong>${r.state === 'approved' ? pts(r.points) : '—'}</strong></button>`).join('')}
      <div class="mq-rt-add">${MDC.RCATS.filter(c => !card(s.id, c)).map(c => `<button type="button" class="mq-chip" data-rate="${s.id}:${c}">${icon('plus', 13)} ${esc(cat(c))}</button>`).join('')}</div></div>`;
  };
  M.view = () => {
    const l = active(), rows = M.rows.filter(r => l.some(s => s.id === r.student_id)), n = (k) => rows.filter(r => r.state === k).length, box = (v, k) => `<div><b>${v}</b><span>${esc(t(k))}</span></div>`;
    const do1 = l.map(s => ({ s, td: todo(s) })).filter(x => x.td.length), bare = l.filter(s => !of(s.id).length && !todo(s).length), sum = MDC.points(rows);
    const order = l.slice().sort((a, b) => (MDC.points(of(b.id)) ?? -1) - (MDC.points(of(a.id)) ?? -1) || a.full_name.localeCompare(b.full_name));
    if (!l.length) { $('view').innerHTML = empty('users', 'mq_no_students'); return; }
    $('view').innerHTML = `<div class="card mq-sum">${box(pts(sum), 'mq_k_t1')}${box(n('approved'), 'mq_k_s_approved')}${box(n('review'), 'mq_k_s_review')}${box(n('rejected'), 'mq_k_s_rejected')}${box(n('collect'), 'mq_k_s_collect')}</div>
      <div class="card"><div class="card-h"><h2>${icon('flag', 18)} ${esc(t('mq_k_next'))}</h2></div>${do1.map(({ s, td }) => `<div class="mq-rt-do"><a href="#s${s.id}">${av(s)}<b>${esc(s.full_name)}</b></a><div>${td.map(x => `<button type="button" class="mq-rt-x k-${x.k}" data-rate="${s.id}:${x.cat}"><b>${esc(cat(x.cat))}</b> ${esc(why(x))}</button>`).join('')}</div></div>`).join('') || `<p class="muted">${esc(t('mq_k_next_no'))}</p>`}
        ${bare.length ? `<p class="mq-rt-b">${esc(t('mq_k_bare'))}</p><div>${bare.map(s => chip(s.id)).join('')}</div>` : ''}</div>
      <div class="card"><div class="card-h"><h2>${icon('star', 18)} ${esc(t('mq_k_table'))}</h2></div><p class="mq-rt-l">${STATES.map(k => `<span><i class="mq-rt-c ${k}">${icon(IC[k], 13)}</i> ${esc(t('mq_k_s_' + k))}</span>`).join('')}</p>
        <div class="tbl-wrap" tabindex="0" role="region" aria-label="${esc(t('mq_k_table'))}"><table class="mq-tb mq-rt no-cards"><thead><tr><th>${esc(t('mq_name'))}</th><th>${esc(t('mq_k_sum'))}</th>${MDC.RCATS.map(c => `<th>${esc(cat(c))}</th>`).join('')}</tr></thead><tbody>${order.map(s => `<tr><th scope="row"><a href="#s${s.id}">${esc(s.full_name)}</a></th><td>${total(MDC.points(of(s.id)))}</td>${MDC.RCATS.map(c => `<td>${cell(s, c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
        <p class="muted">${esc(t('mq_k_src'))}</p></div>`;
    M.wire();
  };
  const itRow = (x, i) => `<div class="mq-rt-i"><label class="w">${esc(t('mq_k_i_t'))}<input data-t name="it${i}" maxlength="200" value="${esc(x.t || '')}" autocomplete="off"></label><label>${esc(t('mq_k_i_d'))}<input data-d name="id${i}" type="date" value="${esc(x.d || '')}"></label><label class="mq-ck"><input data-p name="ip${i}" type="checkbox"${x.p ? ' checked' : ''}> ${esc(t('mq_k_i_p'))}</label><button type="button" class="iconbtn sm" data-rm aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></div>`;
  function openCard(s, c) {
    const r = card(s.id, c), x = r || { state: 'collect', items: [] }; let n = 0;
    const sc = !r && ['ielts', 'sat'].includes(c) ? MDC.latest(SCORES.filter(y => y.student_id === s.id), c) : null;
    const items = r ? r.items : [sc ? { t: `${c.toUpperCase()} ${+sc.score}`, d: sc.on_date, p: false } : {}];
    const d = dlg('star', `${cat(c)} · ${s.full_name}`, `<p class="muted">${esc(t('mq_k_h_' + c))}</p><div class="un-f">
      <fieldset class="un-wide mq-rt-f"><legend>${esc(t('mq_k_items'))}</legend><div data-its>${items.map(i => itRow(i, n++)).join('')}</div><button type="button" class="btn ghost sm" data-add>${icon('plus', 14)} ${esc(t('mq_k_i_add'))}</button></fieldset>
      ${pick('state', 'mq_k_state', STATES, x.state, v => t('mq_k_s_' + v))}${inp('sent_on', 'mq_k_sent', x.sent_on, 'type="date"')}
      <div class="un-wide mq-rt-d" data-dec><div class="un-f">${inp('points', 'mq_k_points', x.points == null ? '' : +x.points, 'type="number" min="0" max="100" step="any" inputmode="decimal"')}${inp('decided_on', 'mq_k_dec', x.decided_on, 'type="date"')}${area('reply', 'mq_k_reply', x.reply, 1000, 2)}</div></div>
      ${area('note', 'mq_note', x.note, 1000, 2)}<p class="muted un-wide">${esc(t('mq_k_priv'))}</p></div>`,
    async (f) => {
      const st = f.state.value, p = num(val(f, 'points')), done = ['approved', 'rejected'].includes(st);
      const its = [...d.querySelectorAll('.mq-rt-i')].map(e => ({ t: e.querySelector('[data-t]').value.trim(), d: e.querySelector('[data-d]').value || null, p: e.querySelector('[data-p]').checked }));
      if (its.some(i => !i.t && (i.d || i.p))) throw t('mq_k_e_t');
      if (its.length > 30) throw t('mq_k_e_n');
      if (st === 'approved' && p != null && !(p >= 0 && p <= 100)) throw t('mq_k_points') + ': 0–100';
      if ([f.sent_on.value, done && f.decided_on.value].some(v => v && v > today())) throw t('mq_k_e_f');
      const v = { state: st, items: its.filter(i => i.t), points: st === 'approved' ? p : null, sent_on: val(f, 'sent_on') || (st === 'review' && r?.state !== 'review' ? today() : null), decided_on: done ? val(f, 'decided_on') : null, reply: val(f, 'reply'), note: val(f, 'note') };
      return r ? sb.from('md_rating').update(v).eq('id', r.id) : sb.from('md_rating').insert({ ...v, student_id: s.id, category: c });
    }, r && { q: t('mq_k_del'), run: () => sb.from('md_rating').delete().eq('id', r.id) });
    const f = d.querySelector('form').elements, box = d.querySelector('[data-its]'), sync = () => { d.querySelector('[data-dec]').hidden = !['approved', 'rejected'].includes(f.state.value) && !x.reply; f.points.closest('label').hidden = f.state.value !== 'approved'; };
    f.state.addEventListener('change', sync); sync();
    d.querySelector('[data-add]').onclick = () => { box.insertAdjacentHTML('beforeend', itRow({}, n++)); box.lastElementChild.querySelector('input').focus(); };
    box.onclick = (e) => { const b = e.target.closest('[data-rm]'); if (b) b.closest('.mq-rt-i').remove(); };
  }
  return M;
})();
