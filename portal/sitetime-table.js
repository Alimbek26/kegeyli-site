// The timetable of sitetime.html: now on the website (table) and prepared for later (table2). Loaded before sitetime.js, uses its helpers (D, S, sn, nm, sheet ...).
// A lesson = [[subject key, teacher slug], ...] at classes[class][day][number]; more than one pair = groups. "Kelajak soati" (Monday, lesson 1) is put in by the website
// with the class teacher, so it is only shown here (auto). Moving works by dragging and by tapping (MV). Clashes are shown, never blocked.
const STB = (() => {
  let DRAG = false, BY = 'class', CLS = '', TCH = '', DAY = 'mon', MV = null, STEPS = [], IDX = {};
  const KEL = 'Kelajak soati', XLS = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js', FIRST = [3, 11, 19, 27, 35], LEN = [8, 8, 8, 8, 7];   // the school's own sheet: day columns D, L, T, AB, AJ
  const all = () => D[T2].classes, list = () => Object.keys(all()).sort(byClass), at = (c, d, p, w = all()) => w[c]?.[d]?.[p] || [];
  const auto = (c, d, p, w) => d === 'mon' && +p === 1 && !at(c, d, p, w).length && S.heads[c] ? [[KEL, S.heads[c]]] : [];
  const eff = (c, d, p, w = all()) => { const x = at(c, d, p, w); return x.length ? x : auto(c, d, p, w); };
  const put = (c, d, p, x) => { const k = all()[c]; if (x.length) (k[d] ||= {})[p] = x; else if (k[d]) { delete k[d][p]; if (!Object.keys(k[d]).length) delete k[d]; } };
  const step = () => { STEPS.push(copy(D[T2])); if (STEPS.length > 40) STEPS.shift(); };
  const forget = () => { STEPS = []; MV = null; };
  const maxIn = (w) => Math.max(0, ...Object.values(w).flatMap(c => Object.values(c).flatMap(d => Object.keys(d).map(Number))));
  const maxLesson = () => Math.max(...['table', 'table2'].map(k => Math.max(S.docs[k] ? maxIn(S.docs[k].data.classes) : 0, D[k] ? maxIn(D[k].classes) : 0)));
  const rowsN = () => Array.from({ length: bells().length }, (_, i) => i + 1);
  const say = (x) => x.map(([s, t]) => sn(s) + (t ? ` (${nm(t)})` : '')).join(' / ');
  const place = (d, p) => `${dayName(DAYS.indexOf(d) + 1)}, ${tf('stm_les', { n: p })}`;
  // who is where: index[day][number][teacher] = classes
  function index(w) { const o = {}; for (const c of Object.keys(w)) for (const d of DAYS) for (const p of rowsN()) for (const [, t] of eff(c, d, p, w)) if (t) { const x = ((o[d] ||= {})[p] ||= {}); (x[t] ||= []).includes(c) || x[t].push(c); } return o; }
  const busy = (t, d, p, but, ix = IDX) => (ix[d]?.[p]?.[t] || []).filter(c => c !== but);

  function diff(a, b, k) {
    const out = [], A = a.classes, B = b.classes;
    if (k === 'table2' && a.from !== b.from) out.push([t('stm_from'), a.from ? wday(a.from, true) : t('stm_draft'), b.from ? wday(b.from, true) : t('stm_draft')]);
    Object.keys(B).filter(c => !A[c]).sort(byClass).forEach(c => out.push([tf('stm_cls_new', { c }), '', tf('stm_hours', { n: hours(B, c) })]));
    Object.keys(A).filter(c => !B[c]).sort(byClass).forEach(c => out.push([tf('stm_cls_gone', { c }), tf('stm_hours', { n: hours(A, c) }), '']));
    Object.keys(B).filter(c => A[c]).sort(byClass).forEach(c => DAYS.forEach(d => { for (let p = 1; p <= 10; p++) { const x = at(c, d, p, A), y = at(c, d, p, B); if (!same(x, y)) out.push([`${c} · ${place(d, p)}`, x.length ? say(x) : '', y.length ? say(y) : '']); } }));
    return out;
  }
  const hours = (w, c) => DAYS.reduce((n, d) => n + rowsN().filter(p => eff(c, d, p, w).length).length, 0);

  // what a person should look at; `clash` first
  function issues() {
    const o = [], w = all(); const ix = index(w);
    DAYS.forEach(d => rowsN().forEach(p => Object.entries(ix[d]?.[p] || {}).forEach(([x, cs]) => { if (cs.length > 1) o.push({ k: 'clash', c: cs[0], d, p, x, say: tf('stm_i_clash', { x: nm(x), c: cs.sort(byClass).join(', '), d: place(d, p) }) }); })));
    list().forEach(c => DAYS.forEach(d => {
      const n = rowsN().filter(p => eff(c, d, p).length); if (!n.length) return;
      for (let p = n[0]; p < n.at(-1); p++) if (!n.includes(p)) o.push({ k: 'gap', c, d, p, say: tf('stm_i_gap', { c, d: place(d, p) }) });
      n.forEach(p => at(c, d, p).forEach(([s, x]) => { if (!x) o.push({ k: 'none', c, d, p, say: tf('stm_i_none', { c, s: sn(s), d: place(d, p) }) }); else if (who(x) && !who(x).here) o.push({ k: 'left', c, d, p, say: tf('stm_i_left', { x: nm(x), c, d: place(d, p) }) }); }));
    }));
    return o;
  }

  /* ---------- the page ---------- */
  function draw(box) {
    const doc = D[T2], cs = list(); IDX = index(all()); if (!cs.includes(CLS)) CLS = cs[0] || '';
    const ts = staff().filter(p => 1); if (!TCH) TCH = Object.keys(load())[0] || ts[0]?.slug || '';
    box.innerHTML = `<div class="stm-pick"><div class="snw-seg"><button type="button" data-t="table" aria-pressed="${T2 === 'table'}">${esc(t('stm_t_now'))}</button>${D.table2 ? `<button type="button" data-t="table2" aria-pressed="${T2 === 'table2'}">${esc(t('stm_t_new'))}</button>` : ''}</div>
        ${D.table2 ? '' : btn('tNew', 'stm_t_make', 'ghost sm', 'plus')}
        ${T2 === 'table2' ? `<label class="stm-from">${esc(t('stm_from'))} <input type="date" id="tFrom" min="${today()}" value="${esc(doc.from || '')}"></label>${btn('tToday', 'stm_t_today', 'ghost sm')}${btn('tDrop', 'stm_drop_b', 'ghost sm', 'trash')}` : ''}<span class="stm-sp"></span>${btn('tBack', 'stm_back', 'ghost sm', 'reply')}</div>
      <div class="stm-tools"><div class="snw-seg" id="tBy">${['class', 'teacher', 'day'].map(k => `<button type="button" data-by="${k}" aria-pressed="${BY === k}">${esc(t('stm_by_' + k))}</button>`).join('')}</div>
        <span class="stm-sp"></span>${btn('tSub', 'stm_subjects', 'ghost sm', 'book')}${btn('tCls', 'stm_classes', 'ghost sm', 'users')}${btn('tIn', 'stm_xls_in', 'ghost sm', 'upload')}${btn('tOut', 'stm_xls_out', 'ghost sm', 'download')}</div>
      <div id="tPick"></div><div id="tMv" role="status"></div><div class="stm-wrap" id="tG"></div><div class="stm-two stm-under"><section class="snw-box" id="tI"></section><section class="snw-box" id="tL"></section></div>`;
    box.querySelectorAll('[data-t]').forEach(b => { b.onclick = () => { forget(); go(b.dataset.t); }; }); box.querySelectorAll('[data-by]').forEach(b => { b.onclick = () => { BY = b.dataset.by; MV = null; draw(box); $('tBy').querySelector('[aria-pressed=true]').focus(); }; });
    if ($('tNew')) $('tNew').onclick = makeDlg; if ($('tDrop')) $('tDrop').onclick = () => drop('table2');
    if ($('tFrom')) { $('tFrom').onchange = (e) => { doc.from = e.target.value; state(); touched(); }; $('tToday').onclick = () => { doc.from = $('tFrom').value = today(); state(); touched(); save(); }; }
    $('tBack').hidden = !STEPS.length; $('tBack').onclick = () => { D[T2] = STEPS.pop(); MV = null; draw(box); touched(); };
    $('tSub').onclick = subjDlg; $('tCls').onclick = classDlg; $('tIn').onclick = () => xlsIn(); $('tOut').onclick = xlsOut;
    pick(box); grid(); under();
  }
  const again = () => { draw($('body')); touched(); };
  function pick(box) {
    const p = $('tPick'), chips = (l, cur, f) => `<div class="stm-chips">${l.map(([k, x]) => `<button type="button" class="chip${k === cur ? ' on' : ''}" aria-pressed="${k === cur}" data-p="${k}">${esc(x)}</button>`).join('')}</div>`;
    if (BY === 'teacher') { const h = load(), ts = S.people.filter(x => x.here || h[x.slug]); p.innerHTML = `<label class="stm-who">${esc(t('stm_by_teacher'))} <select id="tWho">${ts.map(x => `<option value="${x.slug}"${x.slug === TCH ? ' selected' : ''}>${esc(x.la)}${h[x.slug] ? ` (${h[x.slug]})` : ''}</option>`).join('')}</select></label>`; $('tWho').onchange = (e) => { TCH = e.target.value; MV = null; grid(); }; return; }
    p.innerHTML = BY === 'class' ? chips(list().map(c => [c, c]), CLS) : chips(DAYS.map((d, i) => [d, dayName(i + 1)]), DAY);
    p.querySelectorAll('[data-p]').forEach(b => { b.onclick = () => { if (BY === 'class') CLS = b.dataset.p; else DAY = b.dataset.p; MV = null; pick(box); grid(); p.querySelector('.on').focus(); }; });
  }
  const load = () => { const h = {}; DAYS.forEach(d => rowsN().forEach(p => Object.keys(IDX[d]?.[p] || {}).forEach(x => { h[x] = (h[x] || 0) + 1; }))); return h; };

  // one square of the grid: class c, day d, lesson p
  function cell(c, d, p, o = {}) {
    const x = at(c, d, p), a = x.length ? [] : auto(c, d, p), v = x.length ? x : a, mark = v.some(([, w]) => w && busy(w, d, p, c).length), nobody = x.some(([, w]) => !w);
    const l = `${c}, ${place(d, p)}: ${v.length ? say(v) : t('stm_empty')}`;
    if (a.length) return `<div class="stm-c auto" style="--c:${sc(KEL)}" title="${esc(t('stm_auto'))}"><b>${esc(o.cls ? c : sn(KEL))}</b><span>${esc(o.cls ? sn(KEL) : nm(a[0][1]))}</span></div>`;
    const inner = !x.length ? `<i>${ic('plus', 16)}</i>` : same([...new Set(x.map(y => y[0]))].length, 1) ? `<b>${esc(o.cls ? c : sn(x[0][0]))}</b><span>${esc(o.cls ? sn(x[0][0]) : x.map(y => y[1] ? nm(y[1]) : t('stm_nobody')).join(', '))}</span>` : x.map(y => `<b>${esc(o.cls ? c : sn(y[0]))}</b><span>${esc(o.cls ? sn(y[0]) : y[1] ? nm(y[1]) : t('stm_nobody'))}</span>`).join('');
    return `<button type="button" class="stm-c${x.length ? '' : ' no'}${mark ? ' clash' : ''}${nobody ? ' nob' : ''}" data-c="${c}" data-d="${d}" data-n="${p}" style="--c:${x.length ? sc(x[0][0]) : 'var(--line)'}"${x.length ? ' draggable="true"' : ''} aria-label="${esc(l)}" title="${esc(l)}">${inner}</button>`;
  }
  function grid() {
    const g = $('tG'), B = bells(), head = (l) => `<thead><tr><th></th>${l.map(x => `<th scope="col">${esc(x)}</th>`).join('')}</tr></thead>`;
    const num = (p) => `<th scope="row"><b>${p}</b><small>${B[p - 1].map(x => x.replace(/^0/, '')).join('<br>')}</small></th>`;
    if (BY === 'day') g.innerHTML = `<table class="stm-g day">${head(rowsN().map(p => `${p}`))}<tbody>${list().map(c => `<tr><th scope="row"><b>${c}</b></th>${rowsN().map(p => `<td data-d="${DAY}" data-n="${p}" data-row="${c}" data-label="${p} · ${B[p - 1][0].replace(/^0/, '')}">${cell(c, DAY, p)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
    else g.innerHTML = `<table class="stm-g no-cards">${head(DAYS.map((_, i) => dayName(i + 1)))}<tbody>${rowsN().map(p => `<tr>${num(p)}${DAYS.map(d => { const cs = BY === 'class' ? [CLS] : IDX[d]?.[p]?.[TCH] || []; return `<td data-d="${d}" data-n="${p}">${BY === 'class' && !CLS ? '' : cs.map(c => cell(c, d, p, { cls: BY === 'teacher' })).join('') || '<div class="stm-c free"></div>'}</td>`; }).join('')}</tr>`).join('')}</tbody></table>`;
    g.querySelectorAll('button.stm-c').forEach(b => {
      const m = { c: b.dataset.c, d: b.dataset.d, p: +b.dataset.n };
      b.onclick = () => { if (MV) return target(b.closest('td')); lessonDlg(m); };
      b.ondragstart = (e) => { MV = m; DRAG = true;   // no banner now: the grid must not jump under the finger
        e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', ''); setTimeout(paint); };
      b.ondragend = () => { DRAG = false; if (MV) { MV = null; paint(); } };
    });
    g.querySelectorAll('td').forEach(td => { td.ondragover = (e) => { if (MV && fits(td)) { e.preventDefault(); td.classList.add('over'); } }; td.ondragleave = () => td.classList.remove('over'); td.ondrop = (e) => { e.preventDefault(); target(td); }; if (BY === 'teacher') td.onclick = (e) => { if (MV && !e.target.closest('button')) target(td); }; });
    paint();
  }
  const fits = (td) => MV && (!td.dataset.row || td.dataset.row === MV.c) && !(td.dataset.d === MV.d && +td.dataset.n === MV.p) && !auto(MV.c, td.dataset.d, td.dataset.n).length;
  // would a teacher be in two places after the change of places?
  const hurts = (d, p) => at(MV.c, MV.d, MV.p).some(([, x]) => x && busy(x, d, p, MV.c).length) || at(MV.c, d, p).some(([, x]) => x && busy(x, MV.d, MV.p, MV.c).length);
  function paint() {
    $('tG').classList.toggle('moving', !!MV);
    $('tG').querySelectorAll('td').forEach(td => { const f = MV && fits(td); td.className = !MV ? '' : td.dataset.d === MV.d && +td.dataset.n === MV.p && (!td.dataset.row || td.dataset.row === MV.c) ? 'from' : !f ? 'off' : hurts(td.dataset.d, +td.dataset.n) ? 'bad' : 'ok'; });
    $('tMv').innerHTML = MV && !DRAG ? `<div class="stm-mv">${ic('up', 18)}<p><b>${esc(`${MV.c}, ${place(MV.d, MV.p)}: ${say(at(MV.c, MV.d, MV.p))}`)}</b> ${esc(t('stm_mv'))} <span class="ok">${esc(t('stm_mv_ok'))}</span> <span class="bad">${esc(t('stm_mv_bad'))}</span></p>${btn('mvX', 'cancel', 'ghost sm')}</div>` : '';
    if ($('mvX')) $('mvX').onclick = () => { MV = null; paint(); };
  }
  function target(td) {
    if (!fits(td)) { if (td.classList.contains('from')) { MV = null; paint(); } return; }
    DRAG = false; const { c, d, p } = MV, d2 = td.dataset.d, p2 = +td.dataset.n, a = at(c, d, p), b = at(c, d2, p2); step(); put(c, d2, p2, a); put(c, d, p, b); MV = null; again(); toast(t(b.length ? 'stm_mv_sw' : 'stm_mv_done'));
  }

  /* ---------- one lesson ---------- */
  function teacherOpts(cur, s, d, p, c) {
    const does = new Set(); Object.values(all()).forEach(k => Object.values(k).forEach(x => Object.values(x).forEach(l => l.forEach(([q, w]) => { if (q === s) does.add(w); }))));
    const one = (x) => { const b = busy(x.slug, d, p, c); return `<option value="${x.slug}"${x.slug === cur ? ' selected' : ''}>${esc(x.la)}${b.length ? ` (${esc(tf('stm_busy', { c: b.join(', ') }))})` : ''}</option>`; };
    const l = S.people.filter(x => x.here || x.slug === cur), free = (x) => busy(x.slug, d, p, c).length ? 1 : 0, by = (a, b) => free(a) - free(b), A = l.filter(x => does.has(x.slug)).sort(by), B = l.filter(x => !does.has(x.slug)).sort(by);
    return `<option value="">${esc(t('stm_nobody'))}</option>${A.length ? `<optgroup label="${esc(t('stm_g_same'))}">${A.map(one).join('')}</optgroup>` : ''}<optgroup label="${esc(t('stm_g_other'))}">${B.map(one).join('')}</optgroup>`;
  }
  const subjOpts = (cur) => `<option value="">${esc(t('stm_choose'))}</option>` + D.subj.list.map(x => [x[0], sn(x[0])]).sort((a, b) => a[1].localeCompare(b[1])).map(([k, x]) => `<option value="${esc(k)}"${k === cur ? ' selected' : ''}>${esc(x)}</option>`).join('');
  async function lessonDlg({ c, d, p }) {
    const was = at(c, d, p); let l = copy(was); if (!l.length) l = [['', '']];
    const r = await sheet(`<h2>${esc(`${c} · ${place(d, p)}`)}</h2><div id="lR"></div><p class="stm-row">${btn('lAdd', 'stm_group', 'ghost sm', 'plus')}</p>`, t('stm_ok'), {
      left: was.length ? `<span class="stm-left">${btn('lDel', 'stm_del', 'ghost', 'trash')}${btn('lMv', 'stm_move', 'ghost', 'up')}</span>` : '',
      ready: (g) => {
        const rows = () => {
          $('lR').innerHTML = l.map(([s, x], i) => `<div class="stm-lr">${l.length > 1 ? `<b>${esc(tf('stm_grp', { n: i + 1 }))}</b><button type="button" class="stm-x" data-i="${i}" aria-label="${esc(t('stm_del'))}">${ic('x', 16)}</button>` : ''}<label>${esc(t('stm_subj'))}<select data-s="${i}">${subjOpts(s)}</select></label><label>${esc(t('stm_teacher'))}<select data-w="${i}">${teacherOpts(x, s, d, p, c)}</select></label><small></small></div>`).join('');
          $('lAdd').hidden = l.length >= 4; g.querySelectorAll('.stm-lr').forEach((r, i) => { const b = l[i][1] ? busy(l[i][1], d, p, c) : []; r.querySelector('small').textContent = b.length ? tf('stm_busy_w', { x: nm(l[i][1]), c: b.join(', ') }) : ''; });
          g.querySelectorAll('[data-s]').forEach(e => { e.onchange = () => { l[+e.dataset.s][0] = e.value; rows(); g.querySelector(`[data-w="${e.dataset.s}"]`).focus(); }; }); g.querySelectorAll('[data-w]').forEach(e => { e.onchange = () => { l[+e.dataset.w][1] = e.value; rows(); g.querySelector(`[data-w="${e.dataset.w}"]`).focus(); }; });
          g.querySelectorAll('.stm-x').forEach(e => { e.onclick = () => { l.splice(+e.dataset.i, 1); rows(); }; });
        };
        rows(); $('lAdd').onclick = () => { l.push([l.at(-1)[0], '']); rows(); };
        if ($('lDel')) { $('lDel').onclick = () => g.done('del'); $('lMv').onclick = () => g.done('mv'); }
      }, read: () => { if (l.some(x => !x[0])) { toast(t('stm_x_subject'), 'err'); return false; } return 'ok'; }
    });
    if (r === 'mv') { MV = { c, d, p }; if (BY === 'teacher') { BY = 'class'; CLS = c; draw($('body')); } else paint(); $('tMv').scrollIntoView({ block: 'nearest' }); return; }
    if (r === 'del') l = []; else if (r !== 'ok' || same(l, was)) return;
    step(); put(c, d, p, l); again();
  }

  /* ---------- below the grid: what to look at, hours ---------- */
  function under() {
    const o = issues(), h = load(), top = Object.entries(h).sort((a, b) => b[1] - a[1]), cs = list();
    $('tI').innerHTML = `<h2>${ic(o.length ? 'alert' : 'check', 20)} ${esc(o.length ? tf('stm_i_h', { n: o.length }) : t('stm_i_ok'))}</h2>${o.length ? `<ul class="stm-is">${o.slice(0, 60).map((x, i) => `<li class="${x.k}"><button type="button" data-g="${i}">${esc(x.say)}</button></li>`).join('')}</ul>` : `<p class="snw-hint">${esc(t('stm_i_ok_h'))}</p>`}`;
    $('tI').querySelectorAll('[data-g]').forEach(b => { b.onclick = () => { const x = o[+b.dataset.g]; BY = 'class'; CLS = x.c; draw($('body')); const e = $('tG').querySelector(`td[data-d="${x.d}"][data-n="${x.p}"]`); e.scrollIntoView({ block: 'center', inline: 'center' }); e.classList.add('look'); e.querySelector('button')?.focus({ preventScroll: true }); }; });
    const bar = (l, max) => `<ul class="stm-h">${l.map(([a, n]) => `<li><span>${esc(a)}</span><i style="--w:${n / max * 100}%"></i><b>${n}</b></li>`).join('')}</ul>`;
    $('tL').innerHTML = `<h2>${ic('chart', 20)} ${esc(t('stm_h'))}</h2><details open><summary>${esc(t('stm_h_c'))}</summary>${bar(cs.map(c => [c, hours(all(), c)]), Math.max(1, ...cs.map(c => hours(all(), c))))}</details><details><summary>${esc(tf('stm_h_t', { n: top.length }))}</summary>${bar(top.map(([x, n]) => [nm(x), n]), top[0]?.[1] || 1)}</details>`;
  }

  /* ---------- a new timetable, classes, subjects ---------- */
  async function makeDlg() {
    const from = D.cal2 && calOk(D.cal2) ? D.cal2.terms[0][0] : '';
    const r = await sheet(`<h2>${esc(t('stm_t_make'))}</h2><p>${esc(t('stm_mk_p'))}</p><div class="snw-kinds stm-mk">${['copy', 'xls', 'none'].map((k, i) => `<label style="--c:var(--teal)"><input type="radio" name="mk" value="${k}"${i ? '' : ' checked'}><span><b>${esc(t('stm_mk_' + k))}</b></span></label>`).join('')}</div>
      <label class="stm-l" for="mkF">${esc(t('stm_from'))}</label><input type="date" id="mkF" min="${today()}" value="${from}"><small class="stm-s">${esc(t('stm_mk_f'))}</small>`, t('stm_mk_b'), { read: (g) => ({ k: g.querySelector('[name=mk]:checked').value, f: $('mkF').value }) });
    if (!r) return; forget();
    D.table2 = { from: r.f, classes: r.k === 'copy' ? copy(D.table.classes) : Object.fromEntries(Object.keys(D.table.classes).map(c => [c, {}])) }; go('table2'); if (r.k === 'xls') xlsIn();
  }
  async function classDlg() {
    let l = list(); const add = () => { const v = $('cN').value.trim().toUpperCase().replace(/^(\d+)\s*-?\s*([A-Z])$/, '$1-$2'); if (!/^([1-9]|1[01])-[A-Z]$/.test(v) || l.includes(v)) { toast(t('stm_x_class'), 'err'); return; } l = [...l, v].sort(byClass); $('cN').value = ''; rows(); };
    const rows = () => { $('cL').innerHTML = l.map(c => `<li><b>${c}</b><span>${esc(tf('stm_hours', { n: all()[c] ? hours(all(), c) : 0 }))}</span><button type="button" class="stm-x" data-c="${c}" aria-label="${esc(t('stm_del') + ' ' + c)}">${ic('x', 16)}</button></li>`).join(''); $('cL').querySelectorAll('[data-c]').forEach(b => { b.onclick = () => { l = l.filter(c => c !== b.dataset.c); rows(); }; }); };
    const r = await sheet(`<h2>${esc(t('stm_classes'))}</h2><p class="snw-hint">${esc(t('stm_cls_h'))}</p><ul class="stm-cl" id="cL"></ul><div class="stm-row"><input id="cN" placeholder="5-A" maxlength="5" aria-label="${esc(t('stm_cls_add'))}">${btn('cP', 'stm_cls_add', 'ghost', 'plus')}</div>`, t('stm_ok'), { ready: () => { rows(); $('cP').onclick = add; $('cN').onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); add(); } }; }, read: () => { if (!l.length) { toast(t('stm_x_class'), 'err'); return false; } return true; } });
    if (!r || same(l, list())) return; step(); D[T2].classes = Object.fromEntries(l.map(c => [c, all()[c] || {}])); again();
  }
  const used = (k) => ['table', 'table2'].some(d => [D[d], S.docs[d]?.data].some(x => x && Object.values(x.classes).some(c => Object.values(c).some(w => Object.values(w).some(l => l.some(y => y[0] === k))))));
  async function subjDlg() {
    const l = copy(D.subj.list), head = [t('sif_kaa'), t('sif_en'), t('sif_uz'), t('sif_ru')];
    const rows = () => { $('sL').innerHTML = l.map((x, i) => `<li><input type="color" data-i="${i}" data-j="5" value="${x[5]}" aria-label="${esc(t('stm_color'))}">${[1, 2, 3, 4].map(j => `<input data-i="${i}" data-j="${j}" maxlength="60" value="${esc(x[j])}" placeholder="${esc(head[j - 1])}" aria-label="${esc(head[j - 1])}">`).join('')}<button type="button" class="stm-x" data-r="${i}" aria-label="${esc(t('stm_del'))}"${x[0] === KEL || used(x[0]) ? ` disabled title="${esc(t('stm_x_used'))}"` : ''}>${ic('x', 16)}</button></li>`).join('');
      $('sL').querySelectorAll('[data-j]').forEach(e => { e.oninput = () => { l[+e.dataset.i][+e.dataset.j] = e.value; }; }); $('sL').querySelectorAll('[data-r]').forEach(b => { b.onclick = () => { l.splice(+b.dataset.r, 1); rows(); }; }); };
    const r = await sheet(`<h2>${esc(t('stm_subjects'))}</h2><p class="snw-hint">${esc(t('stm_sub_h'))}</p><ul class="stm-sl" id="sL"></ul><p class="stm-row">${btn('sP', 'stm_sub_add', 'ghost sm', 'plus')}</p>`, t('sif_save'), { cls: 'stm-wide', ready: () => { rows(); $('sP').onclick = () => { l.push(['', '', '', '', '', '#0b7a55']); rows(); $('sL').lastElementChild.querySelector('[data-j="1"]').focus(); }; },
      read: () => { l.forEach(x => { for (const j of [1, 2, 3, 4]) x[j] = x[j].trim(); }); if (l.some(x => !x[1])) { toast(t('stm_x_subj'), 'err'); return false; }
        l.forEach(x => { if (!x[0]) { const b = 'x-' + (plain(x[1]).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 30) || 'subject'); let k = b, n = 1; while (l.some(y => y[0] === k)) k = b + '-' + ++n; x[0] = k; } }); return true; } });
    if (!r || same(l, D.subj.list)) return; D.subj.list = l; if (!await saveDoc('subj')) fresh('subj');
  }

  /* ---------- Excel: the school's own sheet (one line = teacher + subject, the class stands in the lesson's column) ---------- */
  const CYR = { а: 'a', ә: 'a', б: 'b', в: 'v', г: 'g', ғ: 'g', д: 'd', е: 'e', ё: 'yo', ж: 'j', з: 'z', и: 'i', й: 'y', к: 'k', қ: 'q', л: 'l', м: 'm', н: 'n', ң: 'n', о: 'o', ө: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ү: 'u', ў: 'w', ф: 'f', х: 'x', ҳ: 'h', ц: 'c', ч: 'ch', ш: 'sh', щ: 'sh', ъ: '', ы: 'i', ь: '', э: 'e', ю: 'yu', я: 'ya' };
  const plain = (s) => String(s).toLowerCase().replace(/[а-яёәғқңөүўҳ]/g, c => CYR[c] ?? c).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i').replace(/[’‘'ʻʼ`]/g, '');
  const skel = (s) => plain(s).replace(/q/g, 'k').replace(/x/g, 'h').replace(/w/g, 'v').replace(/[^a-z ]/g, ' ').replace(/[aeiouy]/g, '').replace(/(.)\1+/g, '$1');
  function findTeacher(name) {
    const n = plain(name).replace(/[^a-z ]/g, ' ').trim().split(/\s+/), all = S.people, one = (l) => l.length === 1 ? l[0].slug : '';
    const w = (p) => plain(p.la).split(/\s+/); const short = one(all.filter(p => p.short && plain(p.short) === n.join(' '))); if (short) return short;
    const ini = (p) => !n[1] || (w(p)[1] || '').startsWith(n[1]) || n[1].startsWith((w(p)[1] || '?').slice(0, n[1].length));
    return one(all.filter(p => w(p)[0] === n[0] && ini(p))) || one(all.filter(p => p.here && skel(w(p)[0]) === skel(n[0]) && (!n[1] || skel((w(p)[1] || '')[0] || '') === skel(n[1][0]) && (w(p)[1] || '')[0] === n[1][0])));
  }
  const findSubj = (s) => D.subj.list.find(x => x.slice(0, 5).some(y => plain(y) === plain(s)))?.[0] || '';
  function readSheet(rows) {
    const out = [], n = bells().length; let far = 0;
    rows.forEach((r) => { if (!r || !/^\d+$/.test(String(r[0] ?? '').trim()) || !r[1] || !r[2]) return; const w = String(r[1]).trim(), s = String(r[2]).trim(); FIRST.forEach((c0, i) => { for (let k = 0; k < LEN[i]; k++) { const v = r[c0 + k]; if (v == null || v === '') continue; String(v).split(/[,;/+]/).forEach(x => { const c = x.trim().toUpperCase().replace(/^(\d+)\s*-?\s*([A-Z])$/, '$1-$2'); if (!/^([1-9]|1[01])-[A-Z]$/.test(c)) return; if (k + 1 > n) far++; else out.push([c, DAYS[i], k + 1, s, w]); }); } }); });
    return { out, far };
  }
  const lib = () => window.XLSX ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = XLS; s.onload = ok; s.onerror = () => no(new Error('xlsx')); document.head.appendChild(s); });
  function xlsIn() {
    const f = document.createElement('input'); f.type = 'file'; f.accept = '.xlsx,.xls'; f.id = 'xFile'; f.hidden = true; document.body.appendChild(f);
    f.onchange = async () => { const x = f.files[0]; f.remove(); if (!x) return; try { await lib(); const wb = XLSX.read(await x.arrayBuffer(), { type: 'array' }); await xlsDlg(XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, raw: true })); } catch (e) { console.warn(e); toast(t('stm_x_xls'), 'err'); } };
    f.click();
  }
  async function xlsDlg(rows) {
    const { out, far } = readSheet(rows); if (!out.length) return toast(t('stm_x_xls'), 'err');
    const W = new Map(), J = new Map(); out.forEach(([, , , s, w]) => { W.has(w) || W.set(w, findTeacher(w)); J.has(s) || J.set(s, findSubj(s)); });
    const w0 = [...W].filter(x => !x[1]).map(x => x[0]), s0 = [...J].filter(x => !x[1]).map(x => x[0]), cs = [...new Set(out.map(x => x[0]))].sort(byClass);
    const r = await sheet(`<h2>${esc(t('stm_xls_h'))}</h2><p>${esc(tf('stm_xls_n', { c: cs.length, n: new Set(out.map(x => x.slice(0, 3).join())).size, w: W.size }))}</p><p class="snw-hint">${esc(cs.join(', '))}</p>${far ? `<p class="sif-paper">${ic('alert', 18)}<span>${esc(tf('stm_xls_far', { n: far }))}</span></p>` : ''}
      ${s0.length ? `<h3>${esc(t('stm_xls_s'))}</h3>${s0.map((s, i) => `<label class="stm-map"><span>${esc(s)}</span><select data-s="${i}">${subjOpts('')}</select></label>`).join('')}` : ''}
      ${w0.length ? `<h3>${esc(t('stm_xls_w'))}</h3>${w0.map((s, i) => `<label class="stm-map"><span>${esc(s)}</span><select data-w="${i}"><option value="">${esc(t('stm_xls_hide'))}</option>${staff().map(p => `<option value="${p.slug}">${esc(p.la)}</option>`).join('')}</select></label>`).join('')}` : ''}
      <p class="sif-paper">${ic('help', 18)}<span>${esc(tf('stm_xls_all', { x: t(T2 === 'table' ? 'stm_t_now' : 'stm_t_new') }))}</span></p>`, t('stm_xls_use'), { read: (g) => { g.querySelectorAll('[data-s]').forEach(e => J.set(s0[+e.dataset.s], e.value)); g.querySelectorAll('[data-w]').forEach(e => W.set(w0[+e.dataset.w], e.value)); if ([...J.values()].some(x => !x)) { toast(t('stm_x_subject'), 'err'); return false; } return true; } });
    if (!r) return; step(); const o = Object.fromEntries(cs.map(c => [c, {}]));
    out.forEach(([c, d, p, s, w]) => { const l = ((o[c][d] ||= {})[p] ||= []), x = [J.get(s), W.get(w)]; if (x[0] === KEL && d === 'mon' && p === 1) return; if (l.length < 4) l.push(x); });
    for (const c of cs) for (const d of DAYS) { for (const p in o[c][d] || {}) if (!o[c][d][p].length) delete o[c][d][p]; if (o[c][d] && !Object.keys(o[c][d]).length) delete o[c][d]; }
    D[T2].classes = o; CLS = cs[0]; again(); toast(t('stm_xls_ok'));
  }
  async function xlsOut() {
    try { await lib(); } catch { return toast(t('stm_x_xls'), 'err'); }
    const m = new Map(), w = all(); list().forEach(c => DAYS.forEach((d, i) => rowsN().forEach(p => at(c, d, p).forEach(([s, x]) => { if (p > LEN[i]) return; const col = FIRST[i] + p - 1; let n = 0, k; do k = `${x ? nm(x) : 'Vakant'}|${s}|${n++}`; while (m.get(k)?.[col]); (m.get(k) || m.set(k, []).get(k))[col] = c; }))));
    const rows = [[], ['', 'Kegeyli QM', '', D[T2].from], [], [], [], [], [], [], ['№', 'Muǵallim', 'Pán'], ['', '', '']]; DAYS.forEach((d, i) => { rows[8][FIRST[i]] = WEEKDAYS.kaa[i + 1]; for (let k = 0; k < LEN[i]; k++) rows[9][FIRST[i] + k] = k + 1; });
    [...m].sort((a, b) => a[0].localeCompare(b[0])).forEach(([k, r], i) => { const [x, s] = k.split('|'); r[0] = i + 1; r[1] = x; r[2] = s; rows.push(r); });
    const c2 = [['', '', ...DAYS.map((_, i) => dayName(i + 1))]]; list().forEach(c => rowsN().forEach(p => c2.push([p === 1 ? c : '', p, ...DAYS.map(d => { const x = eff(c, d, p, w); return x.length ? say(x) : ''; })])));
    const wb = XLSX.utils.book_new(), a = XLSX.utils.aoa_to_sheet(rows), b = XLSX.utils.aoa_to_sheet(c2); a['!cols'] = [{ wch: 4 }, { wch: 24 }, { wch: 18 }, ...Array(39).fill({ wch: 5 })]; b['!cols'] = [{ wch: 6 }, { wch: 4 }, ...Array(5).fill({ wch: 34 })];
    XLSX.utils.book_append_sheet(wb, a, 'Sabaq keste'); XLSX.utils.book_append_sheet(wb, b, 'Klasslar'); XLSX.writeFile(wb, `sabaq-keste-${D[T2].from || today()}.xlsx`);
  }
  return { draw, diff, issues, forget, maxLesson, eff, index, busy, teachers: findTeacher, readSheet };
})();
