// Test results of the page siteresults.html (RTS): school year × term × grade, reading the Excel file of the test platform (siteresults-xls.js), one test as a table.
const RTS = (() => {
  const XLS = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js', GR = [5, 6, 7, 8, 9, 10, 11];
  let YEAR = '', Q = '', C = '';
  const idOf = (y, n, g) => `t-${y.slice(0, 4)}-${n}-${g}`, part = (k) => { const [, y, n, g] = k.split('-').map(Number); return { y: `${y}/${y + 1}`, n, g }; };
  const name = (k) => { const p = part(k); return `${tf('srs_grade', { n: p.g })}, ${tf('srs_term', { n: RN[p.n] })}`; };
  const all = () => Object.keys(S.docs).filter(isTest), avg = (l) => l.length ? Math.round(l.reduce((s, r) => s + r.t, 0) / l.length * 10) / 10 : 0;
  const sn = (k) => RLS.subj[k]?.[LI()] || k, order = (rows) => Object.keys(RLS.subj).filter(k => rows.some(r => k in r.s));
  const nowName = (r) => S.pupils.find(p => p.id === r.i)?.n || r.n;

  function diff(a, b) {
    const out = [], key = (r) => r.i || r.c + r.n, A = Object.fromEntries(a.rows.map(r => [key(r), r])), B = Object.fromEntries(b.rows.map(r => [key(r), r]));
    const say = (r) => `${pct(r.t)} (${Object.entries(r.s).map(([k, v]) => sn(k) + ' ' + v).join(', ')})`;
    if (a.d !== b.d) out.push([t('srs_date'), fmtDate(a.d), isDay(b.d) ? fmtDate(b.d) : '?']);
    b.rows.forEach(r => { const o = A[key(r)]; if (!o) out.push([nowName(r), '', say(r)]); else if (!same(o, r)) out.push([nowName(r), say(o), say(r)]); });
    a.rows.forEach(r => { if (!B[key(r)]) out.push([nowName(r), say(r), '']); });
    return out;
  }

  /* ---------- all tests of a year ---------- */
  function draw(box) {
    if (DOC) return FULL[DOC]?.rev === S.docs[DOC].rev ? one(box) : (box.innerHTML = '<div class="card skel" style="height:260px"></div>', openTest(DOC).then(() => { fresh(DOC); draw_(); }).catch(e => toast(oops(e), 'err')));
    const years = [...new Set([S.year, ...all().map(k => part(k).y)].filter(Boolean))].sort().reverse(); if (!years.includes(YEAR)) YEAR = years[0];
    const cell = (n, g) => {
      const k = idOf(YEAR, n, g), x = S.docs[k];
      if (!x) return `<td><button type="button" class="srs-t no" data-n="${n}" data-g="${g}" aria-label="${esc(tf('srs_add_a', { x: name(k) }))}">${ic('plus', 18)}</button></td>`;
      return `<td><button type="button" class="srs-t${x.live ? '' : ' off'}" data-k="${k}"><b>${pct(x.data.avg)}</b><small>${esc(tf('srs_n_pup', { n: x.data.count }))}</small>${x.live ? '' : `<em>${ic('lock', 12)} ${esc(t('srs_off_s'))}</em>`}</button></td>`;
    };
    box.innerHTML = `<div class="srs-row"><div class="snw-seg">${years.map(y => `<button type="button" data-y="${y}" aria-pressed="${y === YEAR}">${esc(y)}</button>`).join('')}</div>${btn('tNew', 'srs_up', '', 'upload')}</div>
      <p class="snw-hint">${esc(t('srs_t_hint'))}</p>
      <div class="srs-wrap"><table class="srs-tt no-cards"><thead><tr><th><span class="sif-vh">${esc(t('srs_term_h'))}</span></th>${GR.map(g => `<th scope="col">${esc(tf('srs_grade', { n: g }))}</th>`).join('')}</tr></thead>
      <tbody>${[1, 2, 3, 4].map(n => `<tr><th scope="row">${esc(tf('srs_term', { n: RN[n] }))}</th>${GR.map(g => cell(n, g)).join('')}</tr>`).join('')}</tbody></table></div>`;
    box.querySelectorAll('[data-y]').forEach(b => { b.onclick = () => { YEAR = b.dataset.y; draw_(); }; });
    box.querySelectorAll('[data-k]').forEach(b => { b.onclick = () => go(b.dataset.k); });
    box.querySelectorAll('[data-g]').forEach(b => { b.onclick = () => file({ y: YEAR, n: +b.dataset.n, g: +b.dataset.g }); });
    $('tNew').onclick = () => file({ y: YEAR });
  }
  const draw_ = () => window.draw();

  /* ---------- one test ---------- */
  function one(box) {
    const k = DOC, d = D[k], p = part(k), live = isLive(k), cl = [...new Set(d.rows.map(r => r.c))].sort(byClass), sj = order(d.rows); if (!cl.includes(C)) C = '';
    box.innerHTML = `<button type="button" class="snw-backl srs-back" id="tBack">${ic('down', 16)} ${esc(t('srs_back_t'))}</button>
      <div class="srs-h"><h2>${esc(name(k))} <small>${esc(p.y)}</small></h2><div class="srs-row">${btn('tFile', 'srs_up_new', 'ghost sm', 'upload')}${live ? btn('tHide', 'srs_hide', 'ghost sm', 'lock') : btn('tDrop', 'srs_drop', 'ghost sm', 'trash') + btn('tPub', 'srs_pub', 'sm', 'globe')}</div></div>
      <div class="sif-state" id="state" role="status"></div>
      <div class="srs-sum"><label>${esc(t('srs_date'))}<input type="date" id="tD" value="${esc(d.d)}"></label><div><b>${d.rows.length}</b><span>${esc(t('srs_pupils'))}</span></div><div><b>${pct(avg(d.rows))}</b><span>${esc(t('srs_avg'))}</span></div>
        <ul>${cl.map(c => { const a = avg(d.rows.filter(r => r.c === c)); return `<li><b>${c}</b><i><u style="width:${a}%"></u></i><span>${pct(a)}</span></li>`; }).join('')}</ul></div>
      <div class="snw-tools"><input type="search" id="tQ" value="${esc(Q)}" placeholder="${esc(t('srs_find'))}" aria-label="${esc(t('srs_find'))}"><div class="srs-chips">${['', ...cl].map(c => `<button type="button" class="chip" data-c="${c}" aria-pressed="${C === c}">${esc(c || t('srs_all'))}</button>`).join('')}</div></div>
      <div class="srs-wrap"><table class="srs-rt no-cards"><thead><tr><th>${esc(t('srs_name'))}</th><th>${esc(t('srs_class'))}</th><th class="n">${esc(t('srs_total'))}</th>${sj.map(s => `<th class="n" style="--c:${RLS.subj[s][4]}">${esc(sn(s))}</th>`).join('')}</tr></thead><tbody id="tB"></tbody></table></div>`;
    $('tBack').onclick = () => { YEAR = p.y; go('tests'); }; $('tFile').onclick = () => file(p);
    if ($('tHide')) $('tHide').onclick = () => setLive(k, false); if ($('tPub')) $('tPub').onclick = () => setLive(k, true); if ($('tDrop')) $('tDrop').onclick = () => dropDoc(k);
    $('tD').onchange = (e) => { d.d = e.target.value; touched(); };
    $('tQ').oninput = (e) => { Q = e.target.value; list(); };
    box.querySelectorAll('[data-c]').forEach(b => { b.onclick = () => { C = b.dataset.c; box.querySelectorAll('[data-c]').forEach(x => x.setAttribute('aria-pressed', x === b)); list(); }; });
    const list = () => {
      const q = norm(Q), l = d.rows.map((r, i) => [r, i]).filter(([r]) => (!C || r.c === C) && (!q || norm(nowName(r)).includes(q))).sort((a, b) => b[0].t - a[0].t);
      $('tB').innerHTML = l.map(([r, i]) => { const h = r.i && S.pupils.find(x => x.id === r.i)?.hidden; return `<tr><td><button type="button" class="srs-nm" data-r="${i}">${esc(nowName(r))}</button>${h ? ` <em class="srs-tag">${ic('lock', 12)} ${esc(t('srs_p_off'))}</em>` : ''}</td><td>${esc(r.c)}</td><td class="n"><b>${pct(r.t)}</b></td>${sj.map(s => `<td class="n">${r.s[s] ?? '–'}</td>`).join('')}</tr>`; }).join('') || `<tr><td colspan="${3 + sj.length}">${esc(t('srs_none'))}</td></tr>`;
      $('tB').querySelectorAll('[data-r]').forEach(b => { b.onclick = () => row(d, +b.dataset.r, sj); });
    };
    list();
  }
  async function row(d, i, sj) {
    const r = d.rows[i], f = (n, l, v, max) => `<label>${esc(l)}<input name="${n}" inputmode="decimal" maxlength="5" value="${v ?? ''}" data-max="${max}"></label>`;
    const x = await sheet(`<h2>${esc(nowName(r))}</h2><p class="snw-hint">${esc(r.c)}</p><div class="srs-nums">${f('t', t('srs_total') + ', %', r.t, 100)}${f('ok', t('srs_ok'), r.ok, 999)}${f('qn', t('srs_qn'), r.qn, 999)}</div><h3>${esc(t('srs_by_subj'))}</h3><div class="srs-nums">${sj.map(s => f('s_' + s, sn(s), r.s[s], 100)).join('')}</div>`, t('srs_done'), {
      left: `<button type="button" class="snw-ln srs-del" id="rDel">${esc(t('srs_r_del'))}</button>`, ready: (g) => { $('rDel').onclick = () => g.done('del'); }, read: (g) => {
        const o = { ...r, s: {} }; for (const e of g.querySelectorAll('input')) { const v = e.value.trim() === '' ? null : RXL.num(e.value); if (e.value.trim() !== '' && (v == null || v > +e.dataset.max) || e.name === 't' && v == null) return wrong(g, e.name, 'srs_x_score'); if (e.name.startsWith('s_')) { if (v != null) o.s[e.name.slice(2)] = v; } else if (v == null) delete o[e.name]; else o[e.name] = v; }
        return o.ok != null && o.qn != null && o.ok > o.qn ? wrong(g, 'ok', 'srs_x_score') : o;
      } });
    if (!x) return; if (x === 'del') d.rows.splice(i, 1); else d.rows[i] = x; const y = scrollY; draw_(); scrollTo(0, y);
  }

  /* ---------- the Excel file ---------- */
  const lib = () => window.XLSX ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = XLS; s.onload = ok; s.onerror = () => no(new Error('xlsx')); document.head.appendChild(s); });
  function file(at) {
    const f = document.createElement('input'); f.type = 'file'; f.accept = '.xlsx,.xls,.csv'; f.hidden = true; document.body.appendChild(f);
    f.onchange = async () => {
      const x = f.files[0]; f.remove(); if (!x) return;
      try {
        await lib(); const wb = XLSX.read(await x.arrayBuffer(), { type: 'array' });
        // the sheet with the most students
        const l = wb.SheetNames.map(n => { const rows = XLSX.utils.sheet_to_json(wb.Sheets[n], { header: 1, raw: true }), r = RXL.read(rows); return r && { rows, r }; }).filter(Boolean).sort((a, b) => b.rows.length - a.rows.length)[0];
        if (!l) return toast(t('srs_x_xls'), 'err');
        await columns(l, at, x.name);
      } catch (e) { console.warn(e); toast(t('srs_x_xls'), 'err'); }
    };
    f.click();
  }
  // step 1: which column is what
  async function columns({ rows, r }, at, title) {
    const kinds = [['', t('srs_k_no')], ['name', t('srs_name')], ['last', t('srs_k_last')], ['first', t('srs_k_first')], ['cls', t('srs_class')], ['t', t('srs_total') + ', %'], ['ok', t('srs_ok')], ['qn', t('srs_qn')], ...Object.keys(RLS.subj).map(k => [k, sn(k) + ', %'])];
    const map = Object.fromEntries(r.cols.map(c => [c.i, c.kind]));
    const x = await sheet(`<h2>${esc(t('srs_c_h'))}</h2><p class="snw-hint">${esc(tf('srs_c_p', { x: title }))}</p><ul class="srs-cols">${r.cols.map(c => `<li class="${c.kind ? 'on' : ''}"><span><b>${esc(c.title || tf('srs_c_n', { n: c.i + 1 }))}</b><small>${esc(c.sample.slice(0, 2).join(' · ') || '–')}</small></span><select data-i="${c.i}" aria-label="${esc(c.title)}">${opts(kinds, c.kind)}</select></li>`).join('')}</ul>`, t('srs_next'), { cls: 'srs-mid', ready: (g) => {
      g.querySelectorAll('select').forEach(s => { s.onchange = () => { if (s.value) g.querySelectorAll('select').forEach(o => { if (o !== s && o.value === s.value) { o.value = ''; map[o.dataset.i] = ''; o.closest('li').className = ''; } }); map[s.dataset.i] = s.value; s.closest('li').className = s.value ? 'on' : ''; }; });
    }, read: () => { const v = Object.values(map); if (!v.includes('name') && !(v.includes('last') && v.includes('first'))) { toast(t('srs_x_noname'), 'err'); return false; } if (!v.some(k => k && !/^(name|last|first|cls|ok|qn)$/.test(k)) && !(v.includes('ok') && v.includes('qn'))) { toast(t('srs_x_noscore'), 'err'); return false; } return true; } });
    if (!x) return; const l = RXL.rows(rows, r.from, map); if (!l.length) return toast(t('srs_x_xls'), 'err');
    await people(l, at);
  }
  // step 2: who is who, and which test it is
  async function people(l, at) {
    const G = {}; l.forEach(r => { const g = parseInt(r.c); if (g) G[g] = (G[g] || 0) + 1; });
    let g0 = +Object.keys(G).sort((a, b) => G[b] - G[a])[0] || 0; if (!g0) { const m = {}; l.forEach(r => { const p = RXL.match(r.n, '', S.pupils); if (p.sure) m[parseInt(p.p.c)] = (m[parseInt(p.p.c)] || 0) + 1; }); g0 = +Object.keys(m).sort((a, b) => m[b] - m[a])[0] || at.g || 5; }
    const cur = at.y === S.year, pool = cur ? S.pupils.filter(p => parseInt(p.c) === g0) : S.pupils, used = {};
    l = l.filter(r => !r.c || parseInt(r.c) === g0);
    l.forEach(r => { const m = RXL.match(r.n, r.c, pool); r.p = m.p; r.sure = m.sure; if (m.p) (used[m.p.id] ||= []).push(r); });
    Object.values(used).forEach(a => { if (a.length > 1) a.sort((x, y) => RXL.alike(y.n, y.p.n) - RXL.alike(x.n, x.p.n)).forEach((r, i) => { if (i) { r.p = null; r.sure = false; } }); });
    const hard = l.filter(r => !r.sure), good = l.length - hard.length, miss = () => { const s = new Set(l.filter(r => r.p && !r.out).map(r => r.p.id)); return pool.filter(p => !s.has(p.id)); };
    const months = +today().slice(5, 7), n0 = at.n || (months >= 9 && months <= 11 ? 1 : months === 12 || months === 1 ? 2 : months < 4 ? 3 : 4), years = [...new Set([S.year, at.y].filter(Boolean))].sort().reverse();
    const pickOf = (r) => [['', t('srs_m_as')], ['-', t('srs_m_out')], ...pool.slice().sort((a, b) => RXL.alike(r.n, b.n) - RXL.alike(r.n, a.n)).map(p => [p.id, `${p.n}, ${p.c}`])];
    const x = await sheet(`<h2>${esc(tf('srs_m_h', { g: tf('srs_grade', { n: g0 }) }))}</h2>
      <div class="srs-when"><label>${esc(t('srs_year'))}<select name="y">${opts(years.map(y => [y, y]), at.y)}</select></label><label>${esc(t('srs_term_h'))}<select name="n">${opts([1, 2, 3, 4].map(n => [String(n), tf('srs_term', { n: RN[n] })]), String(n0))}</select></label><label>${esc(t('srs_date'))}<input type="date" name="d" value="${today()}" max="${today()}"></label></div>
      <p class="srs-ok">${ic('check', 20)} <b>${esc(tf('srs_m_ok', { n: good, k: l.length }))}</b></p>
      ${hard.length ? `<h3>${esc(tf('srs_m_look', { n: hard.length }))}</h3><p class="snw-hint">${esc(t('srs_m_look_p'))}</p><ul class="srs-who">${hard.map((r, i) => `<li><span><b>${esc(r.n)}</b><small>${esc(r.c)} · ${pct(r.t)}</small></span><select data-h="${i}" aria-label="${esc(r.n)}">${opts(pickOf(r), r.p?.id || '')}</select></li>`).join('')}</ul>` : ''}
      ${cur ? `<details class="srs-miss"><summary id="mS"></summary><p id="mP"></p></details>` : ''}<p class="sif-paper" id="mW" hidden>${ic('alert', 18)}<span>${esc(t('srs_m_over'))}</span></p>`, t('srs_m_go'), { cls: 'srs-mid', ready: (g) => {
      const say = () => { if (cur) { const m = miss(); $('mS').textContent = tf('srs_m_miss', { n: m.length }); $('mP').textContent = m.map(p => `${p.n} (${p.c})`).join(', ') || '–'; } $('mW').hidden = !S.docs[idOf(g.querySelector('[name=y]').value, +g.querySelector('[name=n]').value, g0)]; };
      g.querySelectorAll('[data-h]').forEach(s => { s.onchange = () => { const r = hard[+s.dataset.h]; r.out = s.value === '-'; r.p = pool.find(p => p.id === s.value) || null; if (r.p) g.querySelectorAll('[data-h]').forEach(o => { if (o !== s && o.value === s.value) { o.value = ''; hard[+o.dataset.h].p = null; } }); say(); }; });
      g.querySelectorAll('.srs-when select').forEach(s => { s.onchange = say; }); say();
    }, read: (g) => { const d = g.querySelector('[name=d]').value; return isDay(d) ? { y: g.querySelector('[name=y]').value, n: +g.querySelector('[name=n]').value, d } : wrong(g, 'd', 'srs_x_date'); } });
    if (!x) return;
    const out = l.filter(r => !r.out), rows = out.map(r => { const c = r.c || r.p?.c || ''; const o = { n: r.p?.n || r.n, c, t: r.t, s: r.s }; if (r.p) o.i = r.p.id; if (r.ok != null && r.qn != null) { o.ok = r.ok; o.qn = r.qn; } return o; });
    if (rows.some(r => !r.c)) return toast(t('srs_x_name'), 'err');
    const k = idOf(x.y, x.n, g0); YEAR = x.y;
    if (S.docs[k]) { if (!FULL[k] || FULL[k].rev !== S.docs[k].rev) await openTest(k); fresh(k); D[k] = { ...D[k], d: x.d, rows }; return go(k); }   // a newer file of the same test: "before and after" first
    if (await saveDoc(k, false, { d: x.d, rows })) go(k);
  }
  return { draw, diff };
})();
