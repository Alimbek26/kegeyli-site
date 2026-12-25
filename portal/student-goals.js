/* Student page, tab "Keyingi qádem": "My universities" (sql/195 uni_goals): up to three universities, how far IELTS and SAT are from each.
   Needed score = the student's own target or the minimum saved for the university, whichever is higher; nothing saved = said so, never guessed.
   UGL.load / UGL.scores also feed the steps (student-next.js, dash-next.js). Before sql/195 is run load() gives null and the section is not shown.
   Read by RLS (student, class teacher, admin), written only through ug_save(). Labels ugl_* in next-i18n.js, un_co_* in uni-i18n.js; styles ugl- in student-next.css. */
const UGL = (function () {
  const COLS = 'id, name, country, city, ielts_min, sat_min, deadline, tests', MAX = 3;
  const CO = { 'south korea': 'kr', turkey: 'tr', kazakhstan: 'kz', china: 'cn', hungary: 'hu', india: 'in', japan: 'jp', germany: 'de', italy: 'it', bulgaria: 'bg', kyrgyzstan: 'kg', 'saudi arabia': 'sa',
    'united arab emirates': 'ae', 'hong kong': 'hk', qatar: 'qa', lithuania: 'lt', estonia: 'ee', azerbaijan: 'az', 'united states': 'us', uzbekistan: 'uz' };
  const country = (c) => { const k = CO[String(c || '').trim().toLowerCase()] || (/^o.?zbeki?st/i.test(c || '') ? 'uz' : ''), l = k && t('un_co_' + k); return l && l !== 'un_co_' + k ? l : String(c || ''); };
  const where = (u) => [country(u.country), u.city].filter(Boolean).join(' · ');
  const num = (v) => (v == null || v === '' ? null : +v);
  const day = (d) => fmtDate(d + 'T00:00:00');
  let ALL = null;

  async function load(student) {
    const g = await sb.from('uni_goals').select('university_id, place, ielts_goal, sat_goal').eq('student_id', student).order('place');
    if (g.error) return null;
    const rows = (g.data || []).slice().sort((a, b) => a.place - b.place), ids = rows.map(x => x.university_id);
    if (!ids.length) return [];
    const [u, a] = await Promise.all([sb.from('universities').select(COLS).in('id', ids), sb.from('uni_applications').select('university_id, stage').eq('student_id', student).in('university_id', ids)]);
    if (u.error) return null;
    return rows.map(x => { const q = (u.data || []).find(v => v.id === x.university_id); if (!q) return null;
      return { ...q, own: { ielts: num(x.ielts_goal), sat: num(x.sat_goal) }, ielts: Math.max(num(x.ielts_goal) || 0, num(q.ielts_min) || 0) || null, sat: Math.max(num(x.sat_goal) || 0, num(q.sat_min) || 0) || null,
        sent: (a.data || []).some(v => v.university_id === q.id && !['considering', 'preparing', 'withdrawn'].includes(v.stage)) }; }).filter(Boolean);
  }
  // best valid IELTS and SAT total; a Math-only SAT record is not a total. old = there is one, but it has expired
  function scores(certs) {
    const all = Object.values(certs || {}).flat(), today = localDay();
    const f = (k) => { const l = all.filter(c => CERT.kind(c) === k && new RegExp(k, 'i').test(c.type || '') && !(k === 'sat' && CERT.satMath(c)) && isFinite(parseFloat(c.result)));
      const ok = l.filter(c => !c.valid_to || c.valid_to >= today).map(c => parseFloat(c.result)); return { v: ok.length ? Math.max(...ok) : null, old: !ok.length && l.length > 0 }; };
    return { ielts: f('ielts'), sat: f('sat') };
  }

  const RANGE = { ielts: [4, 9], sat: [800, 1600] }, NAME = { ielts: 'IELTS', sat: 'SAT' };
  function meter(u, k, s) {
    const need = u[k], [a, b] = RANGE[k], pc = (v) => Math.max(0, Math.min(100, (v - a) / (b - a) * 100)), ok = need && s.v != null && s.v >= need;
    const src = need && (num(u[k + '_min']) || 0) >= need ? 'ugl_min' : 'ugl_own', now = s.v != null ? String(s.v) : t(s.old ? 'ugl_old' : 'ugl_nores');
    const say = !need ? t('ugl_nomin') : `${t(src)} · ${ok ? t('ugl_ok') : s.v != null ? t('ugl_left', { n: Math.round((need - s.v) * 10) / 10 }) : now}`;
    return `<div class="ugl-m${ok ? ' ok' : ''}"><p><b>${NAME[k]}</b><span>${s.v != null ? `<strong>${esc(now)}</strong>` : `<em>${esc(now)}</em>`}${need ? ` <i>/ ${need}</i>` : ''}</span></p>
      ${need ? `<div class="ugl-bar" aria-hidden="true"><i style="width:${s.v != null ? Math.max(3, pc(s.v)) : 0}%"></i><u style="left:${pc(need)}%"></u></div>` : ''}<small>${esc(say)}</small></div>`;
  }
  function dl(u, grade) {
    if (u.sent) return ['ok', t('ugl_sent')];
    if (!u.deadline) return ['', t('ugl_dl_no')];
    const n = NXC.days(localDay(), u.deadline), d = day(u.deadline);
    return grade < 11 ? ['', t('ugl_dl_year', { d })] : n < 0 ? ['', t('ugl_dl_past', { d })] : [n <= 14 ? 'hot' : '', t('ugl_dl', { d })];
  }
  function card(u, i, sc, grade) {
    const [c, w] = dl(u, grade), k = ['ielts', 'sat'].filter(x => u[x]), done = k.length && k.every(x => sc[x].v != null && sc[x].v >= u[x]);
    return `<article class="ugl-c${done ? ' done' : ''}"><header><span class="ugl-no">${done ? icon('check', 18) : i + 1}</span><div><h3>${esc(u.name)}</h3><p>${esc(where(u))}</p></div></header>
      ${done ? `<p class="ugl-ready">${esc(t('ugl_ready'))}</p>` : ''}${meter(u, 'ielts', sc.ielts)}${meter(u, 'sat', sc.sat)}
      <p class="ugl-dl ${c}">${icon(c === 'ok' ? 'check' : 'calendar', 16)} ${esc(w)}</p>
      ${u.tests ? `<details><summary>${esc(t('ugl_note'))}</summary><p lang="kaa">${esc(u.tests)}</p></details>` : ''}</article>`;
  }
  function html(list, sc, grade) {
    if (!list) return '';
    const may = own || canEdit;
    if (!list.length) return may ? `<section class="ugl-empty ugl-h"><span>${icon('globe', 30)}</span><div><h2>${esc(t('ugl_empty'))}</h2><p>${esc(t('ugl_empty_d'))}</p></div><button type="button" class="btn" data-ugl>${icon('plus', 16)} ${esc(t('ugl_choose'))}</button></section>` : '';
    return `<section><div class="nx-h ugl-h"><div><h2>${esc(t(own ? 'ugl_h' : 'ugl_h_staff'))}</h2><p>${esc(t('ugl_p'))}</p></div>${may ? `<button type="button" class="btn ghost" data-ugl>${icon('edit', 16)} ${esc(t('ugl_change'))}</button>` : ''}</div>
      <div class="ugl-g">${list.map((u, i) => card(u, i, sc, grade)).join('')}</div></section>`;
  }

  /* ---------- choosing ---------- */
  async function edit(student, list, saved) {
    if (!ALL) { const r = await sb.from('universities').select(COLS).order('name'); if (r.error) return toast(niceError(r.error), 'err'); ALL = r.data || []; }
    let pick = (list || []).map(u => ({ u: ALL.find(x => x.id === u.id) || u, ielts: u.own.ielts, sat: u.own.sat })), q = '';
    const d = document.createElement('dialog'); d.className = 'ugl-dlg'; d.setAttribute('aria-labelledby', 'uglT');
    d.innerHTML = `<div class="ugl-dh"><div><h2 id="uglT">${esc(t('ugl_choose'))}</h2><p id="uglN" aria-live="polite"></p></div><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
      <div class="ugl-db"><ol id="uglP"></ol><label class="ugl-q">${icon('search', 18)}<input id="uglQ" type="search" autocomplete="off" placeholder="${esc(t('ugl_search'))}" aria-label="${esc(t('ugl_search'))}"></label><p class="ugl-full" id="uglF" hidden>${esc(t('ugl_full'))}</p><ul id="uglL"></ul></div>
      <div class="ugl-df"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="button" class="btn" id="uglS">${esc(t('save'))}</button></div>`;
    document.body.appendChild(d); const el = (i) => d.querySelector('#' + i);
    const opts = (k, x) => { const min = num(x.u[k + '_min']), cur = x[k], out = []; const [a, b, st] = k === 'ielts' ? [4.5, 9, .5] : [900, 1600, 50];
      for (let v = a; v <= b; v += st) if (!min || v > min) out.push(v);
      if (cur && !out.includes(cur) && !(min && cur <= min)) out.push(cur);
      return `<option value="">${esc(min ? t('ugl_auto', { n: min }) : t('ugl_nogoal'))}</option>` + out.sort((m, n) => m - n).map(v => `<option${v === cur ? ' selected' : ''}>${v}</option>`).join(''); };
    const draw = () => {
      el('uglN').textContent = t('ugl_n', { n: pick.length }); el('uglF').hidden = pick.length < MAX;
      el('uglP').innerHTML = pick.map((x, i) => `<li><span class="ugl-no">${i + 1}</span><div class="ugl-pn"><b>${esc(x.u.name)}</b><small>${esc(where(x.u))}</small></div><button type="button" class="iconbtn" data-rm="${i}" aria-label="${esc(t('ugl_remove', { u: x.u.name }))}">${icon('x', 16)}</button>
        <div class="ugl-ps">${['ielts', 'sat'].map(k => `<label>${esc(t('ugl_goal', { x: NAME[k] }))}<select data-i="${i}" data-k="${k}">${opts(k, x)}</select></label>`).join('')}</div></li>`).join('');
      const f = normName(q).split(' ').filter(Boolean), hit = ALL.filter(u => { const h = normName([u.name, u.city, u.country, country(u.country)].filter(Boolean).join(' ')); return f.every(w => h.includes(w)); });
      el('uglL').innerHTML = hit.length ? hit.map(u => { const on = pick.some(x => x.u.id === u.id); return `<li><button type="button" data-u="${u.id}" aria-pressed="${on}"${!on && pick.length >= MAX ? ' disabled' : ''}><span><b>${esc(u.name)}</b><small>${esc(where(u))}</small></span>
        <em>${esc([u.ielts_min ? 'IELTS ' + u.ielts_min : '', u.sat_min ? 'SAT ' + u.sat_min : ''].filter(Boolean).join(' · '))}</em>${icon(on ? 'check' : 'plus', 18)}</button></li>`; }).join('') : `<li class="ugl-no0">${esc(t('ugl_nothing'))}</li>`;
    };
    d.addEventListener('close', () => d.remove());
    d.addEventListener('change', (e) => { const s = e.target.closest('select[data-k]'); if (s) pick[+s.dataset.i][s.dataset.k] = num(s.value); });
    el('uglQ').oninput = (e) => { q = e.target.value; draw(); };
    d.addEventListener('click', (e) => {
      if (e.target === d || e.target.closest('[data-x]')) return d.close();
      const r = e.target.closest('[data-rm]'), b = e.target.closest('[data-u]');
      if (r) { pick.splice(+r.dataset.rm, 1); draw(); el('uglQ').focus(); }
      if (b) { const id = +b.dataset.u, i = pick.findIndex(x => x.u.id === id), top = el('uglL').scrollTop; if (i >= 0) pick.splice(i, 1); else if (pick.length < MAX) pick.push({ u: ALL.find(x => x.id === id), ielts: null, sat: null }); draw(); el('uglL').scrollTop = top; d.querySelector(`[data-u="${id}"]`)?.focus({ preventScroll: true }); }
    });
    el('uglS').onclick = async () => {
      el('uglS').disabled = true;
      const { error } = await sb.rpc('ug_save', { p_student: student, p_list: pick.map(x => ({ u: x.u.id, ielts: x.ielts, sat: x.sat })) });
      if (error) { el('uglS').disabled = false; return toast(niceError(error), 'err'); }
      d.close(); toast(t('ugl_saved')); await saved();
    };
    draw(); d.showModal();
  }
  return { load, scores, html, edit };
})();
