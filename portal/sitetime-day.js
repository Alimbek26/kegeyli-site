// Changes for one day (sitetime.html#day): a teacher is away, a substitute, a lesson that does not happen, moves or is added. tc_desk('day' | 'undo') saves them;
// the website, the portal's timetable and the "Today" card read them live (tc_changes), so there is no website build here. Loaded before sitetime.js, uses its helpers.
// The words of a change are public: the note must not say why a person is away. Free teachers are only suggested; a person chooses.
const SDY = (() => {
  let DAY = '', ALL = false;
  const table = (d) => (S.docs.table2?.data.from && S.docs.table2.data.from <= d ? S.docs.table2 : S.docs.table).data.classes, key = (d) => DAYS[dow(d) - 1];
  const of = (d) => S.changes.filter(x => x.d === d), nums = () => bells().map((_, i) => i + 1);
  const next = (d) => { let x = d, n = 0; do x = plus(x, 1); while (closed(x) && ++n < 130); return x; };
  // the lessons of a day with the changes: plan[class][number] = [{s, t, was, st: '' | sub | cancel | gone | new | open, id}]
  function plan(d) {
    const w = table(d), k = key(d), ch = of(d), o = {}, away = ch.filter(x => x.k === 'away').map(x => x.t);
    for (const c of Object.keys(w).sort(byClass)) { o[c] = {}; for (const p of nums()) o[c][p] = STB.eff(c, k, p, w).map(([s, x]) => ({ s, t: x, st: '' })); }
    ch.filter(x => x.k !== 'away' && o[x.c]).forEach(x => {
      const l = o[x.c][x.p]; if (!l) return;
      if (x.k === 'sub') { const y = l.find(z => !x.o || z.t === x.o) || l[0]; if (y) Object.assign(y, { was: y.t, t: x.t, st: 'sub', id: x.id, s: x.s || y.s }); }
      if (x.k === 'cancel') l.forEach(y => Object.assign(y, { st: 'cancel', id: x.id }));
      if (x.k === 'move') { l.forEach(y => { (o[x.c][x.q] ||= []).push({ ...y, st: 'new', id: x.id }); }); l.forEach(y => Object.assign(y, { st: 'gone', q: x.q, id: x.id })); }
      if (x.k === 'add') l.push({ s: x.s, t: x.t, st: 'new', id: x.id });
    });
    Object.values(o).forEach(c => Object.values(c).forEach(l => l.forEach(y => { if (!y.st && away.includes(y.t)) y.st = 'open'; })));
    return { o, away };
  }
  const live = (y) => !['cancel', 'gone', 'open'].includes(y.st);
  // teachers who are free at lesson p: same subject first, then those who are at school that day anyway, then the fewest lessons
  function free(P, d, p, s, not) {
    const busy = new Set(), day = {}, does = new Set(); Object.values(table(d)).forEach(c => Object.values(c).forEach(x => Object.values(x).forEach(l => l.forEach(([q, w]) => { if (q === s) does.add(w); }))));
    Object.values(P.o).forEach(c => nums().forEach(n => c[n].forEach(y => { if (!live(y) || !y.t) return; day[y.t] = (day[y.t] || 0) + 1; if (n === +p) busy.add(y.t); })));
    const l = staff().filter(x => !busy.has(x.slug) && !P.away.includes(x.slug) && x.slug !== not).map(x => ({ ...x, n: day[x.slug] || 0 })), by = (a, b) => !a.n - !b.n || a.n - b.n || a.la.localeCompare(b.la);
    return [l.filter(x => does.has(x.slug)).sort(by), l.filter(x => !does.has(x.slug)).sort(by)];
  }
  const opts = ([a, b], cur) => { const one = (x) => `<option value="${x.slug}"${x.slug === cur ? ' selected' : ''}>${esc(x.la)} (${esc(x.n ? tf('stm_d_has', { n: x.n }) : t('stm_d_nohas'))})</option>`; return `${a.length ? `<optgroup label="${esc(t('stm_g_free1'))}">${a.map(one).join('')}</optgroup>` : ''}<optgroup label="${esc(t('stm_g_free2'))}">${b.map(one).join('')}</optgroup>`; };

  function words(x) {   // one change as a sentence
    const n = x.n ? ` (${x.n})` : ''; if (x.k === 'away') return tf('stm_m_away', { t: nm(x.t) }) + n;
    const was = STB.eff(x.c, key(x.d), x.p, table(x.d)), s = x.s || (x.k === 'sub' && x.o ? was.find(y => y[1] === x.o)?.[0] : was[0]?.[0]);
    return `${x.c}, ${tf('stm_les', { n: x.p })}: ` + tf('stm_m_' + (x.k === 'sub' && !x.o ? 'sub1' : x.k === 'add' && !x.t ? 'add1' : x.k), { s: s ? sn(s) : '', t: x.t ? nm(x.t) : '', o: x.o ? nm(x.o) : '', q: x.q }) + n;
  }

  function draw(box) {
    const now = today(); if (!DAY || DAY < now) DAY = closed(now) ? next(now) : now;
    const days = []; let x = closed(now) ? next(now) : now; while (days.length < 10 && days.length < 11) { days.push(x); const y = next(x); if (y <= x || gap(now, y) > 120) break; x = y; }
    if (!days.includes(DAY)) days.push(DAY);
    const why = closed(DAY), l = of(DAY), k = `${dayName(dow(DAY))}, ${wday(DAY)}`;
    box.innerHTML = `<p class="stm-live">${ic('check', 17)} <span>${esc(t('stm_d_live'))}</span></p>
      <div class="stm-days" role="group" aria-label="${esc(t('stm_date'))}">${days.map(d => { const n = of(d).length; return `<button type="button" data-d="${d}" aria-pressed="${d === DAY}"><small>${esc(d === now ? t('sif_l_today') : dayName(dow(d)))}</small><b>${esc(wday(d))}</b>${n ? `<em>${n}<span class="sif-vh"> ${esc(t('stm_t_day'))}</span></em>` : ''}</button>`; }).join('')}<label>${esc(t('stm_d_other'))}<input type="date" id="dD" min="${now}" max="${plus(now, 120)}" value="${DAY}"></label></div>
      ${why ? `<div class="card">${emptyState('sun', tf('stm_d_closed', { d: k, x: why }))}</div>` : `<div class="stm-do"><button type="button" class="snw-new" id="dAway"><span class="snw-new-i">${ic('user', 24)}</span><b>${esc(t('stm_d_away'))}</b></button><p>${esc(t('stm_d_tap'))}</p></div>
        ${l.length ? `<section class="snw-box stm-list"><h2>${esc(tf('stm_d_list', { d: k }))}</h2><ul>${l.map(c => `<li><span>${esc(words(c))}<small>${esc(c.by || '')}</small></span><button type="button" class="btn ghost sm" data-u="${c.id}">${esc(t('stm_undo'))}</button></li>`).join('')}</ul><p class="stm-row">${btn('dMsg', 'stm_msg', 'ghost sm', 'send')}</p></section>` : ''}
        <h2 class="stm-h2">${esc(k)}${l.length ? ` <label class="stm-only"><input type="checkbox" id="dAll"${ALL ? '' : ' checked'}> ${esc(t('stm_d_only'))}</label>` : ''}</h2><div class="stm-wrap" id="dG"></div>`}`;
    box.querySelectorAll('[data-d]').forEach(b => { b.onclick = () => { DAY = b.dataset.d; draw(box); box.querySelector('.stm-days [aria-pressed=true]').focus(); }; });
    $('dD').onchange = (e) => { if (isDay(e.target.value) && e.target.value >= now && e.target.value <= plus(now, 120)) { DAY = e.target.value; draw(box); } };
    if (why) return;
    $('dAway').onclick = () => awayDlg(); box.querySelectorAll('[data-u]').forEach(b => { b.onclick = () => undo([+b.dataset.u], b); });
    if ($('dMsg')) $('dMsg').onclick = msgDlg; if ($('dAll')) $('dAll').onchange = (e) => { ALL = !e.target.checked; grid(); };
    grid();
  }
  function grid() {
    const P = plan(DAY), n = nums(), hit = (c) => n.some(p => P.o[c][p].some(y => y.st)), some = of(DAY).length && !ALL, cs = Object.keys(P.o).filter(c => !some || hit(c)), B = bells();
    $('dG').innerHTML = `<table class="stm-g day"><thead><tr><th></th>${n.map(p => `<th scope="col">${p}<small>${B[p - 1][0].replace(/^0/, '')}</small></th>`).join('')}</tr></thead><tbody>${cs.map(c => `<tr><th scope="row"><b>${c}</b></th>${n.map(p => {
      const l = P.o[c][p], x = l.map(y => `<b>${esc(sn(y.s))}</b><span>${y.st === 'sub' && y.was ? `<del>${esc(nm(y.was))}</del> ` : ''}${esc(y.t ? nm(y.t) : t('stm_nobody'))}</span>`).join(''), st = l.find(y => y.st)?.st || '', tag = { cancel: 'stm_s_cancel', open: 'stm_s_open', new: 'stm_s_new', sub: 'stm_s_sub', gone: 'stm_s_gone' }[st], q = l.find(y => y.q)?.q;
      return `<td data-label="${p} · ${B[p - 1][0].replace(/^0/, '')}"><button type="button" class="stm-c ${l.length ? '' : 'no'} ${st ? 's-' + st : ''}" data-c="${c}" data-n="${p}" style="--c:${l.length ? sc(l[0].s) : 'var(--line)'}" aria-label="${esc(`${c}, ${tf('stm_les', { n: p })}: ${l.length ? l.map(y => sn(y.s) + ' ' + (y.t ? nm(y.t) : '')).join(', ') : t('stm_empty')}${tag ? '. ' + tf(tag, { q }) : ''}`)}">${l.length ? x : `<i>${ic('plus', 16)}</i>`}${tag ? `<em>${esc(tf(tag, { q }))}</em>` : ''}</button></td>`;
    }).join('')}</tr>`).join('')}</tbody></table>`;
    $('dG').querySelectorAll('button').forEach(b => { b.onclick = () => lessonDlg(b.dataset.c, +b.dataset.n, P); });
  }

  async function send(items) {
    try { await desk('day', { items }); draw($('body')); toast(t('stm_d_ok')); } catch (e) { console.warn(e); toast(oops(e), 'err'); }
  }
  async function undo(ids, b) { if (b) b.disabled = true; try { await desk('undo', { ids }); draw($('body')); toast(t('stm_d_undone')); } catch (e) { if (b) b.disabled = false; toast(oops(e), 'err'); } }
  const noteRow = (id) => `<label class="stm-l" for="${id}">${esc(t('stm_note'))}</label><input id="${id}" maxlength="120" autocomplete="off"><small class="stm-s">${esc(t('stm_note_h'))}</small>`;

  /* ---------- a teacher is away: every lesson of the day gets a substitute, is cancelled or stays open ---------- */
  async function awayDlg() {
    const P = plan(DAY), les = (x) => Object.entries(P.o).flatMap(([c, l]) => nums().flatMap(p => l[p].filter(y => y.t === x && !['cancel', 'gone'].includes(y.st)).map(y => ({ c, p, s: y.s, n: l[p].length })))).sort((a, b) => a.p - b.p), has = staff().filter(x => les(x.slug).length); let L = [];
    const items = await sheet(`<h2>${esc(t('stm_d_away'))}</h2><p class="snw-hint">${esc(`${dayName(dow(DAY))}, ${wday(DAY)}`)}</p><label class="stm-l" for="aW">${esc(t('stm_teacher'))}</label><select id="aW"><option value="">${esc(t('stm_choose'))}</option>${has.map(x => `<option value="${x.slug}">${esc(x.la)} (${les(x.slug).length})</option>`).join('')}</select><div id="aL"></div>${noteRow('aN')}`, t('stm_d_put'), { cls: 'stm-mid',
      ready: (g) => { $('aW').onchange = () => { const w = $('aW').value; L = w ? les(w) : [];
        $('aL').innerHTML = L.length ? `<p class="stm-l">${esc(t('stm_d_who'))}</p><ul class="stm-aw">${L.map((x, i) => { const f = free(P, DAY, x.p, x.s, w); return `<li><b>${x.p}</b><span>${esc(x.c)}<small>${esc(sn(x.s))}</small></span><select data-i="${i}" aria-label="${esc(`${x.c}, ${tf('stm_les', { n: x.p })}`)}"><option value="">${esc(t('stm_d_later'))}</option>${x.n === 1 ? `<option value="-">${esc(t('stm_d_cancel'))}</option>` : ''}${opts(f)}</select></li>`; }).join('')}</ul>` : '';
        // one person cannot take two lessons at the same time
        g.querySelectorAll('[data-i]').forEach(e => { e.onchange = () => { const x = L[+e.dataset.i], two = e.value.length > 1 && [...g.querySelectorAll('[data-i]')].some(o => o !== e && o.value === e.value && L[+o.dataset.i].p === x.p); if (two) { e.value = ''; toast(t('stm_x_two'), 'err'); } }; }); }; },
      read: (g) => { const w = $('aW').value, n = $('aN').value.trim(); if (!w) { toast(t('stm_x_teacher'), 'err'); $('aW').focus(); return false; }
        return [{ d: DAY, k: 'away', t: w, n }, ...[...g.querySelectorAll('[data-i]')].filter(e => e.value).map(e => { const x = L[+e.dataset.i]; return e.value === '-' ? { d: DAY, k: 'cancel', c: x.c, p: x.p } : { d: DAY, k: 'sub', c: x.c, p: x.p, t: e.value, o: w }; })]; } });
    if (items) await send(items);
  }

  /* ---------- one lesson ---------- */
  async function lessonDlg(c, p, P) {
    const l = P.o[c][p], base = STB.eff(c, key(DAY), p, table(DAY)), ids = [...new Set(l.map(y => y.id).filter(Boolean))], kinds = base.length ? ['sub', 'cancel', 'move'] : ['add']; let K = kinds[0], O = base[0]?.[1] || '';
    const open = l.find(y => y.st === 'open'); if (open) O = open.t;
    const r = await sheet(`<h2>${esc(`${c}, ${tf('stm_les', { n: p })}`)}</h2><p class="snw-hint">${esc(`${wday(DAY)} · ${bells()[p - 1].join('–')}`)}${base.length ? ` · ${esc(base.map(([s, x]) => sn(s) + (x ? ` (${nm(x)})` : '')).join(' / '))}` : ''}</p>
      ${kinds.length > 1 ? `<div class="snw-kinds">${kinds.map(k => `<label style="--c:var(--teal)"><input type="radio" name="k" value="${k}"${k === K ? ' checked' : ''}><span>${esc(t('stm_k_' + k))}</span></label>`).join('')}</div>` : ''}<div id="oF"></div>${noteRow('oN')}`, t('stm_d_put'), {
      left: ids.length ? `<span class="stm-left">${btn('oU', 'stm_undo_c', 'ghost', 'reply')}</span>` : '',
      ready: (g) => {
        const s0 = () => base.find(x => x[1] === O)?.[0] || base[0]?.[0] || '';
        const form = () => { const F = $('oF');
          if (K === 'cancel') F.innerHTML = '';
          if (K === 'move') F.innerHTML = `<label class="stm-l" for="oQ">${esc(t('stm_d_to'))}</label><select id="oQ">${nums().filter(q => q !== p).map(q => { const x = P.o[c][q].filter(live); return `<option value="${q}">${esc(tf('stm_les', { n: q }))}: ${esc(x.length ? x.map(y => sn(y.s)).join(' / ') : t('stm_empty'))}</option>`; }).join('')}</select>`;
          if (K === 'sub') F.innerHTML = `${base.length > 1 ? `<label class="stm-l" for="oO">${esc(t('stm_d_inst'))}</label><select id="oO">${base.map(([s, x]) => `<option value="${x}"${x === O ? ' selected' : ''}>${esc(nm(x))} (${esc(sn(s))})</option>`).join('')}</select>` : ''}<label class="stm-l" for="oT">${esc(t('stm_d_sub'))}</label><select id="oT"><option value="">${esc(t('stm_choose'))}</option>${opts(free(P, DAY, p, s0(), O))}</select>`;
          if (K === 'add') { const s = $('oS')?.value || ''; F.innerHTML = `<label class="stm-l" for="oS">${esc(t('stm_subj'))}</label><select id="oS"><option value="">${esc(t('stm_choose'))}</option>${D.subj.list.map(x => `<option value="${esc(x[0])}"${x[0] === s ? ' selected' : ''}>${esc(sn(x[0]))}</option>`).join('')}</select><label class="stm-l" for="oT">${esc(t('stm_teacher'))}</label><select id="oT"><option value="">${esc(t('stm_nobody'))}</option>${opts(free(P, DAY, p, s, ''))}</select>`; $('oS').onchange = form; }
          if ($('oO')) $('oO').onchange = (e) => { O = e.target.value; form(); }; };
        g.querySelectorAll('[name=k]').forEach(b => { b.onchange = () => { K = b.value; form(); }; }); form(); if ($('oU')) $('oU').onclick = () => g.done('undo');
      }, read: () => { const x = { d: DAY, k: K, c, p, n: $('oN').value.trim() }; if (K === 'sub') { x.t = $('oT').value; if (O) x.o = O; if (!x.t) { toast(t('stm_x_teacher'), 'err'); return false; } } if (K === 'move') x.q = +$('oQ').value; if (K === 'add') { x.s = $('oS').value; if ($('oT').value) x.t = $('oT').value; if (!x.s) { toast(t('stm_x_subject'), 'err'); return false; } } return [x]; } });
    if (r === 'undo') return undo(ids); if (r) await send(r);
  }

  function msgDlg() {   // for the teachers' group in Telegram
    const x = `${tf('stm_msg_h', { d: `${dayName(dow(DAY))}, ${wday(DAY)}` })}\n\n${of(DAY).map(c => '• ' + words(c)).join('\n')}\n\n${SITE_URL}${LANG === 'kaa' ? '' : LANG + '/'}timetable/`;
    sheet(`<h2>${esc(t('stm_msg'))}</h2><textarea id="mT" rows="10" readonly>${esc(x)}</textarea><p class="stm-row">${btn('mC', 'stm_copy', '', 'paste')}</p>`, '', { ready: () => { $('mC').onclick = async () => { try { await navigator.clipboard.writeText(x); } catch { $('mT').select(); document.execCommand('copy'); } toast(t('stm_copied')); }; } });
  }
  return { draw, plan, free };
})();
