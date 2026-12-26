// Admissions abroad and homepage figures of the page siteresults.html (RMO).
// Abroad: offers of universities + international programmes; the website and the QS place belong to the university (document abroad, unis: name → [website, number, "=203"]).
// Figures: six tiles; uni | certs | exams | teach are counted by the website build (numbers from site-results.json, "auto"), own = typed here.
const RMO = (() => {
  const cn = (k) => { const c = RLS.country[k]; return c ? `${c[0]} ${c[LI() + 1]}` : k; }, again = () => { const y = scrollY; window.draw(); scrollTo(0, y); };
  const money = (n) => '$' + String(n).replace(/\B(?=(\d{3})+$)/g, ' '), clean = (o) => { Object.keys(o).forEach(k => { if (o[k] == null || o[k] === '') delete o[k]; }); return o; };
  const day = (d) => isDay(d) ? fmtDate(d) : d || '', termN = (x) => { const m = /^(\d{4})-(fall|spring)$/.exec(x || ''); return m ? tf('srs_o_' + m[2], { y: m[1] }) : ''; };
  const people = () => [...S.pupils.filter(p => !p.hidden).map(p => ({ n: p.n, c: p.c, y: gradYear(p.c) })), ...S.grads.filter(g => !g.hidden).map(g => ({ n: g.n, c: (g.c || '').replace(/\s|-/g, '').replace(/^(\d+)/, '$1-'), y: g.y }))];
  const gradYear = (c) => +S.year.slice(5) + 11 - parseInt(c);                  // the year in which a class leaves the school
  const ly = (y) => y ? `${y - 1}/${y}` : '';

  /* ---------- offers and programmes ---------- */
  function abroad(box) {
    const d = D.abroad, by = {}; d.offers.forEach((o, i) => (by[four(o.student)] ||= []).push([o, i]));
    box.innerHTML = `<div class="srs-h"><h2>${esc(t('srs_o_h'))} <small>${d.offers.length}</small></h2>${btn('oNew', 'srs_o_new', 'sm', 'plus')}</div><div class="sif-state" id="state" role="status"></div>
      <div class="srs-offs">${Object.entries(by).map(([n, l]) => `<section><h3>${esc(n)} <small>${esc([l[0][0].cls, l[0][0].grad].filter(Boolean).join(' · '))}</small></h3><ul>${l.map(([o, i]) => `<li><button type="button" data-o="${i}"><span><b>${esc(o.uni)}</b><small>${esc([cn(o.country), four(o.prog), termN(o.term), o.term && !isDay(o.date) ? '' : day(o.date)].filter(Boolean).join(' · '))}</small></span>${o.grant ? `<em>${money(o.grant)}</em>` : ''}${ic('edit', 16)}</button></li>`).join('')}</ul></section>`).join('') || `<div class="card">${emptyState('globe', t('srs_none'))}</div>`}</div>
      <div class="srs-h srs-gap"><h2>${esc(t('srs_o_progs'))} <small>${d.progs.length}</small></h2>${btn('pNew', 'srs_o_pnew', 'sm', 'plus')}</div>
      <div class="srs-offs"><section><ul>${d.progs.map((o, i) => `<li><button type="button" data-g="${i}">${o.photo ? `<img src="${esc(src(o.photo))}" alt="" loading="lazy" data-f>` : ''}<span><b>${esc(four(o.name))}</b><small>${esc([four(o.student), cn(o.country), o.year].filter(Boolean).join(' · '))}</small></span>${ic('edit', 16)}</button></li>`).join('') || `<li><p class="snw-hint">${esc(t('srs_none'))}</p></li>`}</ul></section></div>`;
    $('oNew').onclick = () => offer(d, null); $('pNew').onclick = () => prog(d, null);
    box.querySelectorAll('[data-o]').forEach(b => { b.onclick = () => offer(d, +b.dataset.o); }); box.querySelectorAll('[data-g]').forEach(b => { b.onclick = () => prog(d, +b.dataset.g); });
  }
  // the student: one name to choose, the four spellings under it
  const who = (o) => `<label>${esc(t('srs_o_who'))}<input name="who" list="oW" autocomplete="off" value="${esc(o.student?.[0] || '')}" placeholder="${esc(t('srs_o_who_h'))}"></label><datalist id="oW">${people().map(p => `<option value="${esc(p.n)}">${esc(p.c)}</option>`).join('')}</datalist>
    <details class="srs-more"><summary>${esc(t('srs_o_spell'))}</summary>${fourHtml('student', o.student, 80)}</details>
    <div class="srs-two"><label>${esc(t('srs_class'))}<input name="cls" maxlength="4" value="${esc(o.cls || '')}" placeholder="11-A"></label><label>${esc(t('srs_o_grad'))}<select name="grad">${opts([['', t('srs_choose')], ...grads(o.grad)], o.grad)}</select></label></div>`;
  const grads = (x) => { const y = +S.year.slice(5), l = []; for (let i = y + 6; i >= 2023; i--) l.push(ly(i)); if (x && !l.includes(x)) l.push(x); return l.map(v => [v, v]); };
  function whoOn(g) {
    const E = (n) => g.querySelector(`[name="${n}"]`);
    E('who').addEventListener('input', () => { const v = E('who').value.trim(), p = people().find(q => q.n === v); [0, 1, 2].forEach(i => { E('student.' + i).value = v; }); E('student.3').value = RGR.cyr(v); if (p) { E('cls').value = p.c; E('grad').value = ly(p.y); } });
  }
  function whoRead(g) {
    const s = fours(g, 'student'), cls = g.querySelector('[name=cls]').value.trim(), c = cls && RXL.cls(cls); if (!s || !s[0]) return wrong(g, 'who', 'srs_x_name'); if (cls && !c) return wrong(g, 'cls', 'srs_x_class'); if (!g.querySelector('[name=grad]').value) return wrong(g, 'grad', 'srs_x_grad');
    return { student: s, cls: c, grad: g.querySelector('[name=grad]').value };
  }
  const more = (f, v, max, long) => `<details class="srs-more"${v ? ' open' : ''}><summary>${esc(t('srs_o_' + f))}</summary>${fourHtml(f, v, max, long)}</details>`;
  const kaa = (g, o, l) => l.find(f => o[f] && !o[f][0]), land = (o) => `<label>${esc(t('srs_o_land'))}<select name="country">${opts([['', t('srs_choose')], ...Object.keys(RLS.country).map(k => [k, cn(k)])], o.country)}</select></label>`;
  const del = (i, f) => i == null ? '' : `<button type="button" class="snw-ln srs-del" id="oDel">${esc(t(f))}</button>`, delOn = (g) => { if ($('oDel')) $('oDel').onclick = () => g.done('del'); };
  async function offer(d, i) {
    const o = i == null ? {} : d.offers[i], u = d.unis[o.uni] || [], y = +S.year.slice(5), terms = []; for (let k = y + 2; k >= 2024; k--) terms.push(`${k}-fall`, `${k}-spring`); if (o.term && !terms.includes(o.term)) terms.push(o.term);
    const x = await sheet(`<h2>${esc(o.uni || t('srs_o_new'))}</h2>${who(o)}
      <label>${esc(t('srs_o_uni'))}<input name="uni" maxlength="120" list="oU" autocomplete="off" value="${esc(o.uni || '')}" lang="en"></label><datalist id="oU">${Object.keys(d.unis).map(k => `<option value="${esc(k)}">`).join('')}</datalist>
      <div class="srs-two">${land(o)}<label>${esc(t('srs_o_city'))}<input name="city" maxlength="80" value="${esc(o.city || '')}" lang="en"></label><label>${esc(t('srs_o_web'))}<input name="web" type="url" maxlength="250" value="${esc(u[0] || '')}" placeholder="https://"></label><label>${esc(t('srs_o_qs'))}<input name="qs" maxlength="20" value="${esc(u[2] || '')}" placeholder="203"></label>
      <label>${esc(t('srs_o_year'))}<input name="year" inputmode="numeric" maxlength="4" value="${esc((o.date || '').slice(0, 4))}"></label><label>${esc(t('srs_o_date'))}<input name="date" type="date" value="${isDay(o.date) ? o.date : ''}"></label><label>${esc(t('srs_o_term'))}<select name="term">${opts([['', '–'], ...terms.map(v => [v, termN(v)])], o.term)}</select></label><label>${esc(t('srs_o_grant'))}<input name="grant" inputmode="numeric" maxlength="9" value="${o.grant ?? ''}"></label></div>
      ${more('prog', o.prog, 160)}${more('award', o.award, 160)}${more('via', o.via, 240)}${more('status', o.status, 60)}`, t('srs_done'), { cls: 'srs-wide', left: del(i, 'srs_o_del'), ready: (g) => {
        whoOn(g); delOn(g); const E = (n) => g.querySelector(`[name="${n}"]`);
        E('uni').addEventListener('change', () => { const v = d.unis[E('uni').value.trim()], w = d.offers.find(q => q.uni === E('uni').value.trim()); if (v) { E('web').value = v[0] || ''; E('qs').value = v[2] || ''; } if (w) { E('country').value ||= w.country; E('city').value ||= w.city || ''; } }); E('date').addEventListener('change', () => { if (E('date').value) E('year').value = E('date').value.slice(0, 4); });
      }, read: (g) => {
        const v = (n) => g.querySelector(`[name="${n}"]`).value.trim().replace(/\s+/g, ' '), w = whoRead(g); if (!w) return false; if (!v('uni')) return wrong(g, 'uni', 'srs_x_uni'); if (!v('country')) return wrong(g, 'country', 'srs_x_country');
        if (v('web') && !/^https?:\/\/[A-Za-z0-9._~/?=&%-]{4,250}$/.test(v('web'))) return wrong(g, 'web', 'srs_x_web'); const qs = v('qs') && /\d{1,4}/.exec(v('qs')); if (v('qs') && !qs) return wrong(g, 'qs', 'srs_x_qs');
        if (!/^20\d\d$/.test(v('year'))) return wrong(g, 'year', 'srs_x_date'); const gr = v('grant').replace(/[\s$,]/g, ''); if (!/^\d{0,7}$/.test(gr)) return wrong(g, 'grant', 'srs_x_offer');
        const r = clean({ ...w, uni: v('uni'), country: v('country'), city: v('city'), term: v('term'), grant: gr ? +gr : null, date: v('date') && v('date').startsWith(v('year')) ? v('date') : v('year'), prog: fours(g, 'prog'), award: fours(g, 'award'), via: fours(g, 'via'), status: fours(g, 'status') }), b = kaa(g, r, ['prog', 'award', 'via', 'status']);
        return b ? wrong(g, b + '.0', 'srs_x_kaa') : { r, u: [v('web') || null, qs ? +qs[0] : null, v('qs') || null] };
      } });
    if (!x) return; if (x === 'del') d.offers.splice(i, 1); else { d.unis[x.r.uni] = x.u; if (i == null) d.offers.push(x.r); else d.offers[i] = x.r; }
    if (o.uni && !d.offers.some(q => q.uni === o.uni)) delete d.unis[o.uni]; again();
  }
  async function prog(d, i) {
    const o = i == null ? {} : d.progs[i]; let photo = o.photo;
    const x = await sheet(`<h2>${esc(four(o.name) || t('srs_o_pnew'))}</h2>${who(o)}<h3>${esc(t('srs_o_name'))}</h3>${fourHtml('name', o.name, 160)}<div class="srs-two">${land(o)}<label>${esc(t('srs_o_year'))}<input name="year" inputmode="numeric" maxlength="4" value="${esc(o.year || '')}"></label></div>${more('note', o.note, 700, true)}<h3>${esc(t('srs_g_photo'))}</h3><div class="srs-pics" id="pics"></div>`, t('srs_done'), { cls: 'srs-wide', left: del(i, 'srs_o_pdel'), ready: (g) => {
      whoOn(g); delOn(g); const show = (up) => { $('pics').innerHTML = `${photo ? `<figure><img src="${esc(src(photo))}" alt=""><button type="button" id="picX" aria-label="${esc(t('sst_ph_del'))}">${ic('trash', 16)}</button></figure>` : ''}${up ? `<p class="snw-up">${esc(t('sst_ph_up'))}</p>` : `<button type="button" class="btn ghost sm" id="picA">${ic('camera', 16)}<span>${esc(t(photo ? 'sst_ph_new' : 'sst_ph_add'))}</span></button>`}`; g.querySelector('[type=submit]').disabled = !!up;
        if ($('picX')) $('picX').onclick = () => { photo = null; show(); }; if ($('picA')) $('picA').onclick = async () => { const u = await groupPhoto(() => show(true)); if (u) photo = u; if ($('pics')) show(); }; }; show();
    }, read: (g) => {
      const w = whoRead(g), v = (n) => g.querySelector(`[name="${n}"]`).value.trim(); if (!w) return false; const name = fours(g, 'name'), note = fours(g, 'note'); if (!name || !name[0]) return wrong(g, 'name.0', 'srs_x_kaa'); if (note && !note[0]) return wrong(g, 'note.0', 'srs_x_kaa'); if (!v('country')) return wrong(g, 'country', 'srs_x_country'); if (!/^(20\d\d)?$/.test(v('year'))) return wrong(g, 'year', 'srs_x_date');
      return clean({ ...w, name, country: v('country'), year: v('year'), photo, note });
    } });
    if (!x) return; if (x === 'del') d.progs.splice(i, 1); else if (i == null) d.progs.unshift(x); else d.progs[i] = x; again();
  }
  // lists without a number of their own: what is only in one of them is new or gone; a changed line is both
  function diffAbroad(a, b) {
    const out = [], say = (o) => o.uni ? [cn(o.country), o.city, four(o.prog), termN(o.term), o.grant ? money(o.grant) : '', day(o.date), four(o.award), four(o.via), four(o.status)].filter(Boolean).join(', ') : [four(o.student), cn(o.country), o.year, four(o.note).slice(0, 80)].filter(Boolean).join(', ');
    for (const f of ['offers', 'progs']) {
      const title = (o) => f === 'offers' ? `${four(o.student)}, ${o.uni}` : four(o.name), A = a[f].filter(o => !b[f].some(q => same(o, q))), B = b[f].filter(o => !a[f].some(q => same(o, q)));
      B.forEach(o => { const i = A.findIndex(q => title(q) === title(o)), p = i < 0 ? null : A.splice(i, 1)[0]; out.push([title(o), p ? say(p) : '', say(o)]); }); A.forEach(o => out.push([title(o), say(o), '']));
    }
    Object.keys(b.unis).forEach(k => { if (a.unis[k] && !same(a.unis[k], b.unis[k])) out.push([k, [a.unis[k][0], a.unis[k][2] && 'QS ' + a.unis[k][2]].filter(Boolean).join(', '), [b.unis[k][0], b.unis[k][2] && 'QS ' + b.unis[k][2]].filter(Boolean).join(', ')]); });
    return out;
  }

  /* ---------- homepage figures ---------- */
  const KIND = ['uni', 'certs', 'exams', 'teach'], isNum = (v) => /^[\d.,\s]+%?$/.test(v || '');
  const auto = (k) => { const x = ONLINE?.auto?.[k]?.[LI()]; return k === 'teach' ? [String(S.people.filter(p => p.here).length), x?.[1] || t('srs_f_teach')] : x || ['…', t('srs_f_' + k)]; };
  const show = (x) => x.k !== 'own' ? auto(x.k) : [isNum(x.v) ? x.v : four(x.vt) || x.v || '?', four(x.t) || t('srs_f_empty')];
  function figs(box) {
    const d = D.figs;
    box.innerHTML = `<div class="sif-state" id="state" role="status"></div><p class="snw-hint">${esc(t('srs_f_p'))}</p>
      <div class="srs-figs"><ol id="fL">${d.tiles.map((x, i) => `<li><button type="button" class="srs-fig" data-t="${i}"><strong></strong><span></span><em>${ic(x.k === 'own' ? 'edit' : 'check', 14)} ${esc(t(x.k === 'own' ? 'srs_f_own_s' : 'srs_f_auto'))}</em></button><div><button type="button" data-u="${i}" aria-label="${esc(t('srs_f_up'))}"${i ? '' : ' disabled'}>${ic('arrowLeft', 16)}</button><small>${i < 3 ? esc(t('srs_f_top')) : ''}</small><button type="button" data-d="${i}" aria-label="${esc(t('srs_f_down'))}"${i < 5 ? '' : ' disabled'}>${ic('arrowRight', 16)}</button></div></li>`).join('')}</ol></div>
      <div class="snw-box srs-fn"><h2>${esc(t('srs_f_note'))}</h2>${fourHtml('note', d.note, 300, true)}<label>${esc(t('srs_f_asof'))}<input type="month" name="asof" value="${esc(d.asof)}" max="${today().slice(0, 7)}"></label><small>${esc(t('srs_f_asof_h'))}</small></div>`;
    numbers(); const mv = (i, j) => { [d.tiles[i], d.tiles[j]] = [d.tiles[j], d.tiles[i]]; again(); };
    box.querySelectorAll('[data-t]').forEach(b => { b.onclick = () => tile(d, +b.dataset.t); }); box.querySelectorAll('[data-u]').forEach(b => { b.onclick = () => mv(+b.dataset.u, +b.dataset.u - 1); }); box.querySelectorAll('[data-d]').forEach(b => { b.onclick = () => mv(+b.dataset.d, +b.dataset.d + 1); });
    box.querySelectorAll('.srs-fn textarea').forEach(e => { e.oninput = () => { d.note = fours(box, 'note'); touched(); }; }); box.querySelector('[name=asof]').onchange = (e) => { d.asof = e.target.value; touched(); };
  }
  function numbers() { $('fL')?.querySelectorAll('.srs-fig').forEach((b, i) => { const [v, x] = show(D.figs.tiles[i]); b.querySelector('strong').textContent = v; b.querySelector('span').textContent = x; }); }
  async function tile(d, i) {
    const o = d.tiles[i], used = d.tiles.filter((_, j) => j !== i).map(x => x.k); let k = o.k;
    const x = await sheet(`<h2>${esc(tf('srs_f_h', { n: i + 1 }))}</h2><div class="srs-kinds">${[...KIND, 'own'].map(q => `<label><input type="radio" name="k" value="${q}"${q === k ? ' checked' : ''}${q !== 'own' && used.includes(q) ? ' disabled' : ''}><span><b>${esc(t('srs_f_k_' + q))}</b><small>${esc(q === 'own' ? t('srs_f_k_own_p') : used.includes(q) ? t('srs_f_used') : auto(q).join(' · '))}</small></span></label>`).join('')}</div>
      <div id="fO"><label>${esc(t('srs_f_v'))}<input name="v" maxlength="14" value="${esc(o.v || '')}"></label><small>${esc(t('srs_f_v_h'))}</small><div id="fV"><h3>${esc(t('srs_f_vt'))}</h3>${fourHtml('vt', o.vt, 14)}</div><h3>${esc(t('srs_f_t'))}</h3>${fourHtml('t', o.t, 200, true)}<h3>${esc(t('srs_f_s'))}</h3><p class="snw-hint">${esc(t('srs_f_s_h'))}</p>${fourHtml('s', o.s, 60)}</div>`, t('srs_done'), { cls: 'srs-wide', ready: (g) => {
      const see = () => { k = g.querySelector('[name=k]:checked').value; $('fO').hidden = k !== 'own'; const v = g.querySelector('[name=v]').value.trim(); $('fV').hidden = !v || isNum(v); }; g.querySelectorAll('[name=k]').forEach(e => { e.onchange = see; }); g.querySelector('[name=v]').addEventListener('input', see); see();
    }, read: (g) => {
      if (k !== 'own') return { k }; const v = g.querySelector('[name=v]').value.trim(), T = fours(g, 't'), s = fours(g, 's'), vt = isNum(v) ? null : fours(g, 'vt'); if (!v) return wrong(g, 'v', 'srs_x_figure'); if (!T || !T[0]) return wrong(g, 't.0', 'srs_x_kaa'); if (vt && !vt[0]) return wrong(g, 'vt.0', 'srs_x_kaa'); if ((s || i < 3) && !s?.[0]) return wrong(g, 's.0', 'srs_x_short3');
      return clean({ k, v, t: T, s, vt });
    } });
    if (x) { d.tiles[i] = x; again(); }
  }
  function diffFigs(a, b) {
    const out = [], say = (x) => show(x).join(' · '); b.tiles.forEach((x, i) => { if (!same(x, a.tiles[i])) out.push([tf('srs_f_h', { n: i + 1 }), say(a.tiles[i]), say(x)]); });
    if (!same(a.note, b.note)) out.push([t('srs_f_note'), four(a.note), four(b.note) || '?']); if (a.asof !== b.asof) out.push([t('srs_f_asof'), a.asof, b.asof || '?']); return out;
  }
  function bad(k) { if (k !== 'figs') return ''; const d = D.figs; return d.tiles.slice(0, 3).some(x => x.k === 'own' && !x.s?.[0]) ? t('srs_x_short3') : !d.note?.[0] ? t('srs_x_note') : !/^20\d\d-\d\d$/.test(d.asof) ? t('srs_x_asof') : ''; }
  return { abroad, figs, diffAbroad, diffFigs, bad, numbers };
})();
