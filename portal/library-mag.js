// The magazine «Jıldırım» in the library (library.html#jildirim, sql/183). Loaded BEFORE library.js, uses its helpers ($, dlg, rpc, errText).
// Addresses: #jildirim = all issues, #jildirim-5 = one issue (wall of copies), #j5-7 = issue 5, copy 7 (the QR code on the sticker).
// Labels library-mag-i18n.js (lm_), styles library-mag.css (lm-). Without sql/183 the tab is simply not there.
const LMG = (() => {
  let D = null, SEL = new Set(), FL = 'all', NO = null;
  const ST = ['shelf', 'archive', 'loan', 'class', 'gift', 'lost'];
  const IC = { shelf: 'book', archive: 'lock', loan: 'user', class: 'users', gift: 'gift', lost: 'alert' };
  const BOLT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>';
  const code = (no, n) => `J${no}-${String(n).padStart(2, '0')}`;
  const cc = (c) => code(c.no, c.copy);
  const issue = (no) => D.issues.find(i => i.no === no);
  const of = (no) => D.copies.filter(c => c.no === no);
  const late = (c) => c.st === 'loan' && c.due < localDay();
  // the months as people say them here: MONTHS of config.js
  const when = (i) => { const y = i.pub.slice(0, 4), m = LANG === 'ru' || LANG === 'en' ? new Intl.DateTimeFormat(LANG, { month: 'long' }).format(new Date(i.pub + 'T00:00:00')) : MONTHS[LANG][+i.pub.slice(5, 7) - 1]; return LANG === 'kaa' ? `${y}-jıl, ${m}` : LANG === 'uz' ? `${y}-yil, ${m}` : `${m} ${y}`; };
  const count = (list) => Object.fromEntries(ST.map(s => [s, list.filter(c => c.st === s).length]));
  const money = (x, cur) => (cur === 'UZS' ? Math.round(x).toLocaleString('ru-RU') + ' so‘m' : '$' + x.toFixed(2).replace(/\.00$/, ''));
  const mdate = (d) => fmtDate(d);

  function err(e) {
    const m = String(e?.message || e || '');
    const map = [['the last copy stays', 'lm_e_last'], ['archive copies are locked', 'lm_e_locked'], ['not on the shelf', 'lm_e_taken'], ['cannot be changed like that', 'lm_e_taken'],
      ['date is in the', 'lm_e_past'], ['already in use', 'lm_e_used'], ['number of copies', 'lm_e_n'], ['more archive', 'lm_e_n'], ['who takes the copy', 'lm_e_need'], ['number and month', 'lm_e_issue']];
    const hit = map.find(([k]) => m.includes(k));
    return hit ? t(hit[1]) : errText(e);
  }
  async function load() {
    const { data, error } = await sb.rpc('lib_mag_home');
    D = error || !data?.issues ? null : { copies: [], batches: [], classes: [], mine: [], ...data };
    if (D?.lib) await LMK.load();   // saved shelf checks (library-mag-check.js, sql/185)
    return !!D;
  }
  async function run(btn, fn, ok) {
    if (btn) btn.disabled = true;
    try { const r = await fn(); if (ok) toast(typeof ok === 'function' ? ok(r) : ok); SEL.clear(); await load(); route(); return true; }
    catch (e) { toast(err(e), 'err'); if (/not on the shelf|cannot be changed/.test(e?.message || '')) { await load(); route(); } return false; }
    finally { if (btn) btn.disabled = false; }
  }

  /* ---------- pieces ---------- */
  const cover = (i, cls = '') => `<span class="lm-cv ${cls}" style="--jc:${esc(i.color)}"><span class="lm-cv-t"><b>JÍLDÍRÍM</b><i>№${i.no}</i></span>${i.cover ? `<img src="${esc(i.cover)}" alt="" loading="lazy" onerror="this.remove()">` : ''}</span>`;
  function bar(n, total) {
    return `<span class="lm-bar" aria-hidden="true">${ST.filter(s => n[s]).map(s => `<i class="lm-${s}" style="flex:${n[s]}"></i>`).join('') || '<i style="flex:1"></i>'}</span>`;
  }
  const legend = (n) => `<span class="lm-leg">${ST.filter(s => n[s]).map(s => `<span><i class="lm-${s}"></i>${esc(t('lm_s_' + s))} <b>${n[s]}</b></span>`).join('')}</span>`;

  /* ---------- top ---------- */
  function acts() {
    if (!D.lib) return '';
    return `<button type="button" class="btn sm" id="mGive">${icon('arrowRight', 16)} ${esc(t('lm_give'))}</button>
      <button type="button" class="btn sm ghost" id="mPrint">${icon('plus', 16)} ${esc(t('lm_print'))}</button>
      <button type="button" class="btn sm ghost" id="mStick">${icon('table', 16)} ${esc(t('lm_stickers'))}</button>
      <a class="btn sm ghost" id="mGuide" href="mag-guide.html" title="${esc(t('lm_guide_t'))}">${icon('help', 16)} ${esc(t('lm_guide'))}</a>`;
  }
  function wireActs() {
    if (!D.lib) return;
    $('mGive').onclick = () => giveDlg(NO);
    $('mPrint').onclick = () => printDlg(NO);
    $('mStick').onclick = () => stickerDlg(NO);
  }

  /* ---------- shelf: all issues ---------- */
  function viewShelf() {
    NO = null; SEL.clear();
    const n = count(D.copies), out = n.loan + n.class;
    const fig = (v, k, c = '') => `<div class="${c}"><b>${v}</b><span>${esc(t(k))}</span></div>`;
    const card = (i) => {
      const list = of(i.no), c = count(list), here = c.shelf + c.archive;
      const foot = D.lib
        ? (list.length ? `${bar(c)}${legend(c)}${here <= 2 ? `<span class="lm-few">${icon('lock', 13)} ${esc(t('lm_few', { n: here }))}</span>` : ''}` : `<span class="muted small">${esc(t('lm_none_yet'))}</span>`)
        : `<span class="lm-free ${i.shelf ? 'ok' : ''}">${icon('book', 14)} ${esc(i.shelf ? t('lm_free_n', { n: i.shelf }) : t('lm_free_0'))}</span>`;
      const open = D.lib ? `<a class="lm-card-l" href="#jildirim-${i.no}">` : '<div class="lm-card-l">';
      return `<article class="lm-card" style="--jc:${esc(i.color)}">${open}${cover(i)}
          <span class="lm-ci"><b class="lm-n">№${i.no}</b><span class="muted">${esc(when(i))}${i.pages ? ' · ' + esc(t('lm_pages', { n: i.pages })) : ''}</span>
          ${D.lib && !i.shown ? `<span class="badge lb-b-off">${icon('eyeOff', 12)} ${esc(t('lm_hidden'))}</span>` : ''}${foot}</span>${D.lib ? '</a>' : '</div>'}
        <div class="lm-card-a">${D.lib ? (list.length ? `<a class="btn sm" href="#jildirim-${i.no}">${esc(t('lm_open'))}</a>` : `<button type="button" class="btn sm" data-add="${i.no}">${icon('plus', 14)} ${esc(t('lm_add_copies'))}</button>`) : ''}
          ${i.read ? `<a class="btn sm ghost" href="${esc(i.read)}" target="_blank" rel="noopener">${icon('eye', 14)} ${esc(t('lm_read'))}</a>` : ''}</div></article>`;
    };
    $('view').innerHTML = `<section class="lm-hero"><div class="lm-hero-t"><span class="lm-kick">${BOLT}${esc(t('lm_kick'))}</span><h2>JÍLDÍRÍM</h2><p>${esc(t(D.lib ? 'lm_lead_lib' : 'lm_lead'))}</p></div>
        ${D.lib ? `<div class="lm-figs">${fig(D.copies.length, 'lm_total')}${fig(n.shelf, 'lm_s_shelf')}${fig(out, 'lm_out')}${fig(n.lost, 'lm_s_lost', n.lost ? 'bad' : '')}</div>` : ''}</section>
      ${D.mine.length ? `<div class="card lb-card lm-gap"><div class="card-h"><h2>${icon('book', 18)} ${esc(t('lm_mine_t'))}</h2></div>${D.mine.map(m => { const l = m.due < localDay();
        return `<div class="lm-out${l ? ' late' : ''}"><span class="lm-tag lm-loan">${code(m.no, m.copy)}</span><span class="lm-out-w"><b>Jıldırım №${m.no}</b></span><span class="lm-out-d">${esc(l ? t('lm_late', { n: -daysLeft(m.due) }) : t('lm_due', { d: mdate(m.due) }))}</span></div>`; }).join('')}</div>` : ''}
      <div class="lm-grid">${D.issues.map(card).join('') || `<div class="card lb-wide">${emptyState('book', t('lm_empty'))}</div>`}</div>
      ${D.lib ? outCard(D.copies) + LMK.card() : ''}`;
    $('view').querySelectorAll('[data-add]').forEach(b => { b.onclick = () => printDlg(+b.dataset.add, true); });
    wireOut(); LMK.wire();
  }
  function outCard(list) {
    const out = list.filter(c => c.st === 'loan' || c.st === 'class').sort((a, b) => (a.due || '9999').localeCompare(b.due || '9999') || a.no - b.no || a.copy - b.copy);
    return `<div class="card lb-card lm-gap"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('lm_out_t'))}${out.length ? ` · ${out.length}` : ''}</h2></div>
      ${out.length ? out.map(c => `<div class="lm-out${late(c) ? ' late' : ''}"><button type="button" class="lm-tag lm-${c.st}" data-copy="${c.id}">${cc(c)}</button>
          <span class="lm-out-w"><b>${esc(nameCase(c.who))}</b>${c.cls && c.cls !== c.who ? ` <small class="muted">${esc(c.cls)}</small>` : ''}${c.note ? `<small class="muted lm-note">${esc(c.note)}</small>` : ''}</span>
          <span class="lm-out-d">${esc(late(c) ? t('lm_late', { n: -daysLeft(c.due) }) : c.due ? t('lm_due', { d: mdate(c.due) }) : t('lm_since', { d: mdate(c.since) }))}</span>
          <button type="button" class="btn sm ghost" data-back="${c.id}">${icon('check', 14)} ${esc(t('lm_return'))}</button></div>`).join('') : emptyState('check', t('lm_out_none'))}</div>`;
  }
  function wireOut() {
    $('view').querySelectorAll('[data-back]').forEach(b => { b.onclick = () => run(b, () => rpc('lib_mag_set', { p_ids: [+b.dataset.back], p_to: 'shelf' }), t('lm_h_shelf')); });
    $('view').querySelectorAll('[data-copy]').forEach(b => { b.onclick = () => copyDlg(+b.dataset.copy); });
  }

  /* ---------- one issue: the wall of copies ---------- */
  function viewIssue(no) {
    if (NO !== no) { SEL.clear(); FL = 'all'; }
    NO = no;
    const i = issue(no), list = of(no), n = count(list);
    const runs = D.batches.filter(b => b.no === no);
    $('view').innerHTML = `<a class="lm-backl" href="#jildirim">${icon('arrowLeft', 16)} ${esc(t('lm_back'))}</a>
      <section class="lm-one card" style="--jc:${esc(i.color)}">${cover(i, 'big')}
        <div class="lm-one-i"><h2>№${no}</h2><p class="muted">${esc(when(i))}${i.pages ? ' · ' + esc(t('lm_pages', { n: i.pages })) : ''} · ${esc(t('lm_copies_n', { n: list.length }))}${i.shown ? '' : ` <span class="badge lb-b-off">${esc(t('lm_hidden'))}</span>`}</p>
          ${bar(n)}${legend(n)}
          <div class="lm-one-a"><button type="button" class="btn sm ghost" id="mEdit">${icon('edit', 14)} ${esc(t('lm_edit'))}</button>${i.read ? `<a class="btn sm ghost" href="${esc(i.read)}" target="_blank" rel="noopener">${icon('eye', 14)} ${esc(t('lm_read'))}</a>` : ''}</div></div>
        ${runs.length ? `<div class="lm-runs"><h3>${esc(t('lm_runs'))}</h3>${runs.map((b, k) => `<div><span><b>${esc(t('lm_copies_n', { n: b.n }))}</b> · ${esc(t('lm_run_' + b.kind))}, ${esc(mdate(b.on))}
            ${b.cost ? `<small>${esc(money(+b.cost, b.cur))} · ${esc(t('lm_each', { x: money(b.cost / b.n, b.cur) }))}</small>` : ''}${b.note ? `<small>${esc(b.note)}</small>` : ''}</span>
            ${k === 0 && of(no).filter(c => c.b === b.id).every(c => ['shelf', 'archive'].includes(c.st)) ? `<button type="button" class="iconbtn" data-undo="${b.id}" data-n="${b.n}" title="${esc(t('lm_run_undo'))}" aria-label="${esc(t('lm_run_undo'))}">${icon('trash', 15)}</button>` : ''}</div>`).join('')}</div>` : ''}</section>
      <div class="card lb-card lm-gap"><div class="card-h"><h2>${icon('layers', 18)} ${esc(t('lm_wall'))}</h2>${n.shelf ? `<button type="button" class="lb-link" id="mAllFree">${esc(t('lm_sel_free'))}</button>` : ''}</div>
        ${list.length ? `<p class="muted small">${esc(t('lm_wall_p'))}</p>
          <div class="lm-chips"><button type="button" class="chip${FL === 'all' ? ' on' : ''}" data-fl="all">${esc(t('lm_s_all'))} · ${list.length}</button>${ST.filter(s => n[s]).map(s => `<button type="button" class="chip${FL === s ? ' on' : ''}" data-fl="${s}"><i class="lm-${s}"></i>${esc(t('lm_s_' + s))} · ${n[s]}</button>`).join('')}</div>
          <div class="lm-wall" id="mWall"></div>`
          : `${emptyState('book', t('lm_none_yet'))}<p class="lm-center"><button type="button" class="btn" id="mFirst">${icon('plus', 16)} ${esc(t('lm_add_copies'))}</button></p>`}</div>
      <div class="lm-act" id="mBar" hidden></div>`;
    $('mEdit').onclick = () => issueDlg(i);
    if ($('mFirst')) $('mFirst').onclick = () => printDlg(no, true);
    if ($('mAllFree')) $('mAllFree').onclick = () => { FL = 'all'; SEL = new Set(list.filter(c => c.st === 'shelf').map(c => c.id)); viewIssue(no); };
    $('view').querySelectorAll('[data-fl]').forEach(b => { b.onclick = () => { FL = b.dataset.fl; SEL.clear(); viewIssue(no); }; });
    $('view').querySelectorAll('[data-undo]').forEach(b => { b.onclick = async () => {
      if (await ask(t('lm_run_undo_q', { n: b.dataset.n }), { danger: true })) run(b, () => rpc('lib_mag_print_undo', { p_batch: +b.dataset.undo }), t('saved'));
    }; });
    if (list.length) drawWall(list);
  }
  function drawWall(list) {
    $('mWall').innerHTML = list.filter(c => FL === 'all' || c.st === FL).map(c => {
      const sub = c.st === 'loan' || c.st === 'class' || c.st === 'gift' || (c.st === 'lost' && c.who) ? nameCase(c.who) : t('lm_s_' + c.st);
      return `<button type="button" class="lm-copy lm-${c.st}${late(c) ? ' late' : ''}" data-id="${c.id}" aria-pressed="${SEL.has(c.id)}" aria-label="${esc(`${cc(c)}, ${t('lm_s_' + c.st)}${c.who ? ', ' + c.who : ''}`)}">
        <span class="lm-copy-h"><b>${String(c.copy).padStart(2, '0')}</b>${icon(IC[c.st], 15)}</span><small>${esc(sub)}</small><em>${late(c) ? esc(t('lm_late', { n: -daysLeft(c.due) })) : c.due ? esc(t('lm_due', { d: mdate(c.due) })) : c.cls && c.cls !== c.who ? esc(c.cls) : ''}</em></button>`;
    }).join('');
    $('mWall').querySelectorAll('[data-id]').forEach(b => { b.onclick = () => {
      const id = +b.dataset.id; if (SEL.has(id)) SEL.delete(id); else SEL.add(id);
      b.setAttribute('aria-pressed', SEL.has(id)); drawBar();
    }; });
    drawBar();
  }
  function drawBar() {
    const el = $('mBar'); if (!el) return;
    const cs = D.copies.filter(c => SEL.has(c.id)), sts = [...new Set(cs.map(c => c.st))];
    el.hidden = !cs.length;
    if (!cs.length) return;
    const b = (id, ic, k, c = 'ghost') => `<button type="button" class="btn sm ${c}" data-do="${id}">${icon(ic, 14)} ${esc(t(k))}</button>`;
    const same = sts.length === 1 ? sts[0] : null;
    const by = { shelf: b('give', 'arrowRight', 'lm_give', '') + b('archive', 'lock', 'lm_to_archive') + b('lost', 'alert', 'lm_lost', 'danger'),
      archive: b('unlock', 'key', 'lm_unlock') + b('lost', 'alert', 'lm_lost', 'danger'),
      loan: b('shelf', 'check', 'lm_return', '') + b('extend', 'calendar', 'lm_extend') + b('lost', 'alert', 'lm_lost', 'danger'),
      class: b('shelf', 'check', 'lm_return', '') + b('lost', 'alert', 'lm_lost', 'danger'),
      gift: b('ungift', 'reply', 'lm_ungift'), lost: b('shelf', 'check', 'lm_found', '') }[same];
    el.innerHTML = `<b class="lm-act-n">${esc(cs.length === 1 ? cc(cs[0]) : t('lm_sel_n', { n: cs.length }))}</b>${by || `<span class="small">${esc(t('lm_mixed'))}</span>`}
      ${cs.length === 1 ? b('history', 'clock', 'lm_history') : ''}${b('stick', 'table', 'lm_stickers')}<button type="button" class="iconbtn" data-do="clear" aria-label="${esc(t('lm_clear'))}">${icon('x', 16)}</button>`;
    el.querySelectorAll('[data-do]').forEach(x => { x.onclick = () => doAct(x.dataset.do, cs, x); });
  }
  async function doAct(k, cs, btn) {
    const ids = cs.map(c => c.id), set = (to, msg) => run(btn, () => rpc('lib_mag_set', { p_ids: ids, p_to: to }), msg);
    const names = cs.length > 4 ? t('lm_copies_n', { n: cs.length }) : cs.map(cc).join(', ');
    if (k === 'clear') { SEL.clear(); $('mWall').querySelectorAll('[aria-pressed="true"]').forEach(x => x.setAttribute('aria-pressed', 'false')); return drawBar(); }
    if (k === 'give') return giveDlg(NO, ids);
    if (k === 'history') return copyDlg(ids[0]);
    if (k === 'stick') return stickerDlg(NO, ids);
    if (k === 'extend') return extendDlg2(ids);
    if (k === 'shelf') return set('shelf', t('lm_h_shelf'));
    if (k === 'archive') return set('archive', t('saved'));
    if (k === 'unlock' && await ask(t('lm_unlock_q'), { danger: false })) return set('shelf', t('saved'));
    if (k === 'ungift' && await ask(t('lm_ungift_q'), { danger: false })) return set('shelf', t('saved'));
    if (k === 'lost' && await ask(t('lm_lost_q', { x: names }), { danger: true })) return set('lost', t('saved'));
  }

  /* ---------- one copy: what happened to it (also opened by the QR code) ---------- */
  async function copyDlg(id) {
    const c = D.copies.find(x => x.id === id); if (!c) return;
    const i = issue(c.no);
    const d = dlg(`<div class="lb-dlg-in"><button type="button" class="iconbtn lb-x" data-close aria-label="${esc(t('lb_close'))}">${icon('x', 18)}</button>
      <div class="lb-one">${cover(i)}<div><h2 class="lm-code">${cc(c)}</h2><p><span class="lm-tag lm-${c.st}">${icon(IC[c.st], 13)} ${esc(t('lm_s_' + c.st))}</span></p>
        ${c.who ? `<p><b>${esc(nameCase(c.who))}</b>${c.cls && c.cls !== c.who ? ` · ${esc(c.cls)}` : ''}</p>` : ''}${c.due ? `<p class="${late(c) ? 'lb-red' : 'muted'}">${esc(late(c) ? t('lm_late', { n: -daysLeft(c.due) }) : t('lm_due', { d: mdate(c.due) }))}</p>` : ''}</div></div>
      <div class="lm-dlg-a" id="cActs"></div><h3 class="lb-h3">${esc(t('lm_history'))}</h3><ol class="lm-hist" id="cHist">${skel(3)}</ol></div>`);
    const b = (k, ic, l, cl = 'ghost') => `<button type="button" class="btn sm ${cl}" data-do="${k}">${icon(ic, 14)} ${esc(t(l))}</button>`;
    $('cActs').innerHTML = { shelf: b('give', 'arrowRight', 'lm_give', ''), loan: b('shelf', 'check', 'lm_return', '') + b('extend', 'calendar', 'lm_extend'), class: b('shelf', 'check', 'lm_return', ''), lost: b('shelf', 'check', 'lm_found', '') }[c.st] || '';
    d.querySelectorAll('[data-do]').forEach(x => { x.onclick = async () => {
      if (x.dataset.do === 'give') { d.close(); return giveDlg(c.no, [c.id]); }
      if (x.dataset.do === 'extend') { d.close(); return extendDlg2([c.id]); }
      if (await run(x, () => rpc('lib_mag_set', { p_ids: [c.id], p_to: 'shelf' }), t('lm_h_shelf'))) d.close();
    }; });
    const { data } = await sb.rpc('lib_mag_history', { p_copy: id });
    if (!d.isConnected) return;
    d.querySelector('#cHist').innerHTML = (data || []).map(h => `<li class="lm-${h.what === 'added' || h.what === 'extend' ? 'shelf' : h.what}"><b>${esc(t({ added: 'lm_h_added', shelf: 'lm_h_shelf', extend: 'lm_h_extend' }[h.what] || 'lm_s_' + h.what))}</b>${h.who ? ` · ${esc(nameCase(h.who))}${h.cls && h.cls !== h.who ? ` (${esc(h.cls)})` : ''}` : ''}${h.due ? ` · ${esc(t('lm_due', { d: mdate(h.due) }))}` : ''}
      <small>${esc(fmtDateTime(h.at))}${h.by ? ' · ' + esc(h.by) : ''}${h.note ? ' · ' + esc(h.note) : ''}</small></li>`).join('');
  }
  function extendDlg2(ids) {
    const d = dlg(`<form method="dialog" class="lb-form"><h2>${esc(t('lm_extend'))}</h2><label>${esc(t('lm_g_due'))}</label><input type="date" name="due" value="${localDay(7)}" min="${localDay()}">
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="mxSave">${esc(t('save'))}</button></div></form>`);
    const f = d.querySelector('form');
    f.onsubmit = async (e) => { e.preventDefault(); if (await run($('mxSave'), () => rpc('lib_mag_extend', { p_ids: ids, p_due: f.due.value || null }), t('saved'))) d.close(); };
  }

  /* ---------- hand out: one form for lending, classrooms and gifts ---------- */
  function giveDlg(no, ids) {
    const can = D.issues.filter(i => of(i.no).some(c => c.st === 'shelf'));
    if (!can.length) return toast(t('lm_st_none'), 'err');
    let cur = no && can.some(i => i.no === no) ? no : can[0].no, kind = 'loan', who = [], tm;
    const pool = () => { const f = of(cur).filter(c => c.st === 'shelf'); return ids ? f.filter(c => ids.includes(c.id)) : f; };
    const d = dlg(`<form method="dialog" class="lb-form" novalidate><h2>${esc(t('lm_g_title'))}</h2>
      <div class="lm-pick" id="gIss"></div>
      <div class="lm-kinds" role="radiogroup">${['loan', 'class', 'gift'].map(k => `<label><input type="radio" name="kind" value="${k}"${k === kind ? ' checked' : ''}><span>${icon(IC[k], 18)}<b>${esc(t('lm_k_' + k))}</b><small>${esc(t('lm_kh_' + k))}</small></span></label>`).join('')}</div>
      <div id="gWho"></div><div class="lm-people" id="gList"></div>
      <div id="gDue"><label>${esc(t('lm_g_due'))}</label><div class="lb-row lm-due"><input type="date" name="due" value="${localDay(3)}" min="${localDay()}">${[3, 7, 14].map(n => `<button type="button" class="chip" data-days="${n}">${esc(t('lb_days', { n }))}</button>`).join('')}</div></div>
      <label>${esc(t('lb_f_note'))}</label><input name="note" maxlength="300">
      <p class="ask-err" id="gErr" hidden></p>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="gSave"></button></div></form>`, 'lm-dlg');
    const f = d.querySelector('form');
    const fail = (m) => { $('gErr').textContent = m; $('gErr').hidden = false; };
    d.querySelectorAll('[data-days]').forEach(c => { c.onclick = () => { f.due.value = localDay(+c.dataset.days); }; });
    d.querySelectorAll('[name=kind]').forEach(r => { r.onchange = () => { kind = r.value; who = []; drawWho(); drawList(); }; });
    function drawIss() {
      $('gIss').innerHTML = can.map(i => `<button type="button" data-no="${i.no}" class="${i.no === cur ? 'on' : ''}" aria-pressed="${i.no === cur}"${ids && i.no !== cur ? ' hidden' : ''}>${cover(i, 'xs')}<span><b>№${i.no}</b><small>${ids ? esc(ids.length > 3 ? t('lm_copies_n', { n: ids.length }) : pool().map(cc).join(', ')) : esc(t('lm_g_free', { n: of(i.no).filter(c => c.st === 'shelf').length }))}</small></span></button>`).join('');
      $('gIss').querySelectorAll('[data-no]').forEach(b => { b.onclick = () => { cur = +b.dataset.no; drawIss(); drawList(); }; });
    }
    function add(p) { if (!who.some(x => (p.id && x.id === p.id) || (!p.id && kind !== 'class' && !x.id && x.name === p.name))) who.push(p); $('gErr').hidden = true; drawList(); }
    function drawWho() {
      $('gDue').hidden = kind !== 'loan';
      if (kind === 'class') {
        $('gWho').innerHTML = `<label>${esc(t('lm_g_cls'))}</label>${D.classes.length ? `<div class="lm-cls">${D.classes.map(c => `<button type="button" class="chip" data-cls="${esc(c)}">${esc(c)}</button>`).join('')}</div>` : ''}<input id="gCls" maxlength="20" placeholder="${esc(t('lm_g_cls_ph'))}">`;
        $('gWho').querySelectorAll('[data-cls]').forEach(b => { b.onclick = () => add({ name: b.dataset.cls, cls: b.dataset.cls }); });
        $('gCls').onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); const v = e.target.value.trim(); if (v) { add({ name: v, cls: v }); e.target.value = ''; } } };
        return;
      }
      $('gWho').innerHTML = `<label for="gQ">${esc(t('lm_g_who'))}</label><input id="gQ" type="search" autocomplete="off" placeholder="${esc(t('lm_g_ph'))}"><div class="lb-res" id="gRes"></div><p class="small muted">${esc(t('lm_g_multi'))}</p>`;
      const q = $('gQ'), clear = () => { q.value = ''; $('gRes').innerHTML = ''; q.focus(); };
      const draw = (v, rows) => {
        $('gRes').innerHTML = rows.map((x, k) => `<button type="button" data-i="${k}"><b>${esc(nameCase(x.name))}</b><small>${esc(x.cls || t(x.kind === 'staff' ? 'lb_staff' : 'lb_pupil'))}</small></button>`).join('') + `<button type="button" class="lm-other" data-other><b>${icon('plus', 14)} ${esc(t('lm_g_other', { x: v }))}</b></button>`;
        $('gRes').querySelectorAll('[data-i]').forEach(b => { b.onclick = () => { const x = rows[+b.dataset.i]; add({ id: x.id, kind: x.kind, name: nameCase(x.name), cls: x.cls }); clear(); }; });
        $('gRes').querySelector('[data-other]').onclick = () => { add({ name: v }); clear(); };
      };
      q.oninput = () => { clearTimeout(tm); const v = q.value.trim(); if (v.length < 2) { $('gRes').innerHTML = ''; return; }
        tm = setTimeout(async () => { const { data } = await sb.rpc('lib_readers', { q: v }); if ($('gQ')?.value.trim() === v) draw(v, (data || []).slice(0, 8)); }, 220); };
      q.onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); $('gRes').querySelector('button')?.click(); } };
      setTimeout(() => q.focus(), 40);
    }
    function drawList() {
      const p = pool();
      $('gList').innerHTML = who.map((w, k) => `<div><span class="lm-tag lm-${p[k] ? kind : 'lost'}">${p[k] ? cc(p[k]) : '—'}</span><b>${esc(w.name)}</b>${w.cls && w.cls !== w.name ? `<small class="muted">${esc(w.cls)}</small>` : ''}<button type="button" class="iconbtn" data-rm="${k}" aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></div>`).join('');
      $('gList').querySelectorAll('[data-rm]').forEach(b => { b.onclick = () => { who.splice(+b.dataset.rm, 1); drawList(); }; });
      if (who.length > p.length) fail(t('lm_e_enough', { n: p.length })); else $('gErr').hidden = true;
      $('gSave').innerHTML = `${icon('arrowRight', 16)} ${esc(who.length > 1 ? t('lm_g_btn', { n: who.length }) : t('lm_give'))}`;
    }
    drawIss(); drawWho(); drawList();
    f.onsubmit = async (e) => {
      e.preventDefault();
      // a name typed but not added yet still counts
      if (!who.length) { const v = ($('gCls') || $('gQ'))?.value.trim(); if (v && v.length >= 2) add(kind === 'class' ? { name: v, cls: v } : { name: v }); }
      const p = pool();
      if (!who.length) return fail(t('lm_e_need'));
      if (who.length > p.length) return fail(t('lm_e_enough', { n: p.length }));
      const items = who.map((w, k) => ({ copy: p[k].id, ...(w.kind === 'student' ? { student: w.id } : w.kind === 'staff' ? { profile: w.id } : { name: w.name, cls: w.cls }) }));
      if (await run($('gSave'), () => rpc('lib_mag_give', { p_kind: kind, p_items: items, p_due: kind === 'loan' ? f.due.value || null : null, p_note: f.note.value.trim() || null }), t('lm_g_ok', { n: items.length }))) d.close();
    };
  }

  /* ---------- issue fields (used by "edit" and by "new issue") ---------- */
  const fields = (i) => `<div class="two"><div><label>${esc(t('lm_i_no'))} *</label><input name="no" type="number" min="1" max="999" value="${i.no || ''}"${i.saved ? ' readonly' : ''}></div>
      <div><label>${esc(t('lm_i_pub'))} *</label><input name="pub" type="month" value="${(i.pub || localDay()).slice(0, 7)}" pattern="\\d{4}-\\d{2}" placeholder="2026-12"></div>
      <div><label>${esc(t('lm_i_pages'))}</label><input name="pages" type="number" min="1" max="500" value="${i.pages || ''}"></div>
      <div><label>${esc(t('lm_i_color'))}</label><input name="color" type="color" value="${esc(i.color || '#0b2a6b')}"></div></div>
      <label>${esc(t('lm_i_cover'))}</label><input type="file" id="icFile" accept="image/*"><input type="hidden" name="cover" value="${esc(i.cover || '')}">
      <label>${esc(t('lm_i_read'))}</label><input name="read" type="url" value="${esc(i.read || '')}" placeholder="https://…">
      <label class="lm-check"><input type="checkbox" name="shown"${i.shown ? ' checked' : ''}> ${esc(t('lm_i_shown'))}</label>`;
  const wireCover = (f) => { $('icFile').onchange = async (e) => {
    const file = e.target.files[0]; if (!file) return;
    try {
      const small = await compressImage(file, 900, 0.84);
      const up = await r2Upload(small, { visibility: 'public', purpose: 'library', name: 'jildirim.' + ((small.type || '').split('/')[1] || 'jpg') });
      if (!up.public_url) throw new Error(t('something_wrong'));
      f.elements.cover.value = up.public_url; toast(t('lb_cover_ok'));
    } catch (x) { toast(niceError(x), 'err'); }
  }; };
  const issueArg = (E) => ({ no: +E.no.value, pub: E.pub.value + '-01', pages: E.pages.value ? +E.pages.value : null, color: E.color.value, cover: E.cover.value,
    read: /^(https:\/\/|\/jildirim\/)/.test(E.read.value.trim()) ? E.read.value.trim() : '', shown: E.shown.checked });
  const okIssue = (E) => +E.no.value >= 1 && +E.no.value <= 999 && /^\d{4}-\d{2}$/.test(E.pub.value);
  function issueDlg(i) {
    const d = dlg(`<form method="dialog" class="lb-form" novalidate><h2>${esc(t('lm_edit'))} · №${i.no}</h2>${fields({ ...i, saved: true })}<p class="ask-err" id="ieErr" hidden></p>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="ieSave">${esc(t('save'))}</button></div></form>`);
    const f = d.querySelector('form'); wireCover(f);
    f.onsubmit = async (e) => { e.preventDefault();
      if (!okIssue(f.elements)) { $('ieErr').textContent = t('lm_e_issue'); $('ieErr').hidden = false; return; }
      if (await run($('ieSave'), () => rpc('lib_mag_issue_save', { p: issueArg(f.elements) }), t('saved'))) d.close(); };
  }

  /* ---------- a print run (or old copies that are already here) ---------- */
  function printDlg(no, old) {
    const top = Math.max(0, ...D.issues.map(i => i.no));
    let made = false;   // the new issue was saved but its copies were not (a retry must not ask for it again)
    const d = dlg(`<form method="dialog" class="lb-form" novalidate><h2>${esc(t('lm_p_title'))}</h2>
      <label>${esc(t('lm_p_issue'))}</label><select name="iss">${D.issues.map(i => `<option value="${i.no}"${i.no === no ? ' selected' : ''}>№${i.no} · ${esc(when(i))}</option>`).join('')}<option value="new"${no ? '' : ' selected'}>${esc(t('lm_p_new'))}</option></select>
      <div class="lm-newi" id="pNew">${fields({ no: top + 1 })}</div>
      <label>${esc(t('lm_p_kind'))}</label><div class="lm-kinds two2">${['print', 'found'].map(k => `<label><input type="radio" name="kind" value="${k}"${(old ? 'found' : 'print') === k ? ' checked' : ''}><span>${icon(k === 'print' ? 'file' : 'book', 18)}<b>${esc(t('lm_p_k' + k))}</b></span></label>`).join('')}</div>
      <div class="two"><div><label>${esc(t('lm_p_n'))} *</label><input name="n" type="number" min="1" max="500" value="${old ? 1 : 25}"></div>
        <div><label>${esc(t('lm_p_arch'))}</label><input name="arch" type="number" min="0" max="500" value="${old ? 1 : 2}"></div>
        <div><label>${esc(t('lm_p_on'))}</label><input name="on" type="date" value="${localDay()}" max="${localDay()}"></div>
        <div id="pCost"><label>${esc(t('lm_p_cost'))}</label><div class="lb-row"><input name="cost" type="number" min="0" step="0.01" inputmode="decimal"><select name="cur"><option value="USD">$</option><option value="UZS">so‘m</option></select></div></div></div>
      <label>${esc(t('lm_p_note'))}</label><input name="note" maxlength="300">
      <p class="lm-prev" id="pPrev"></p><p class="lm-warn100" id="pWarn" hidden></p><p class="ask-err" id="pErr" hidden></p>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="pSave">${esc(t('lm_p_save'))}</button></div></form>`, 'lm-dlg');
    const f = d.querySelector('form'), E = f.elements; wireCover(f);
    const fail = (k) => { $('pErr').textContent = t(k); $('pErr').hidden = false; };
    const target = () => (E.iss.value === 'new' ? +E.no.value : +E.iss.value);
    function draw() {
      const isNew = E.iss.value === 'new', tn = target(), n = +E.n.value || 0, have = of(tn), from = Math.max(0, ...have.map(c => c.copy)) + 1;
      $('pNew').hidden = !isNew; $('pCost').hidden = E.kind.value === 'found'; $('pErr').hidden = true;
      $('pPrev').innerHTML = tn && n > 0 && n <= 500 ? `${icon('layers', 16)} <span>${esc(t('lm_p_prev', { a: code(tn, from), b: code(tn, from + n - 1) }))}${E.kind.value === 'print' && +E.cost.value ? ` · ${esc(t('lm_each', { x: money(+E.cost.value / n, E.cur.value) }))}` : ''}</span>` : '';
      $('pWarn').hidden = have.length + n < 100; $('pWarn').textContent = t('lm_p_100', { n: have.length + n });
    }
    f.oninput = draw; f.onchange = draw; draw();
    f.onsubmit = async (e) => {
      e.preventDefault();
      const n = +E.n.value, a = +E.arch.value || 0, isNew = E.iss.value === 'new';
      if (isNew && (!okIssue(E) || (!made && issue(+E.no.value)))) return fail('lm_e_issue');
      if (!(n >= 1 && n <= 500) || !Number.isInteger(n) || a > n) return fail('lm_e_n');
      const found = E.kind.value === 'found';
      const ok = await run($('pSave'), async () => {
        if (isNew) { await rpc('lib_mag_issue_save', { p: issueArg(E) }); made = true; }
        return rpc('lib_mag_print', { p_no: target(), p_n: n, p_on: E.on.value || null, p_archive: a, p_kind: found ? 'found' : 'print', p_cost: !found && E.cost.value ? +E.cost.value : null, p_cur: E.cur.value, p_note: E.note.value.trim() || null });
      }, (r) => t('lm_p_ok', { a: code(target(), r.from), b: code(target(), r.to) }));
      if (ok) { const tn = target(); d.close(); location.hash = 'jildirim-' + tn; }
    };
  }

  /* ---------- QR stickers: 24 on an A4 sheet, always Karakalpak (they go into the magazine) ---------- */
  function stickerDlg(no, ids) {
    const have = D.issues.filter(i => of(i.no).some(c => !['gift', 'lost'].includes(c.st)));
    if (!have.length) return toast(t('lm_st_none'), 'err');
    const cur = have.some(i => i.no === no) ? no : have[0].no;
    const d = dlg(`<form method="dialog" class="lb-form"><h2>${esc(t('lm_stickers'))}</h2><div class="lm-st-demo">${sticker({ no: cur, copy: ids ? D.copies.find(c => c.id === ids[0]).copy : 7 })}</div><p class="muted small">${esc(t('lm_st_p'))}</p>
      <label>${esc(t('lm_st_which'))}</label><select name="w">${ids ? `<option value="sel">${esc(t('lm_st_sel', { n: ids.length }))}</option>` : ''}${have.map(i => `<option value="${i.no}"${!ids && i.no === cur ? ' selected' : ''}>№${i.no} · ${esc(t('lm_st_all', { n: of(i.no).filter(c => !['gift', 'lost'].includes(c.st)).length }))}</option>`).join('')}</select>
      <label>${esc(t('lm_st_skip'))}</label><input name="s" type="number" min="1" max="24" value="1">
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn">${icon('file', 16)} ${esc(t('lm_st_go'))}</button></div></form>`);
    const f = d.querySelector('form');
    f.onsubmit = (e) => { e.preventDefault();
      const list = f.w.value === 'sel' ? D.copies.filter(c => ids.includes(c.id)) : of(+f.w.value).filter(c => !['gift', 'lost'].includes(c.st));
      const skip = Math.min(Math.max((+f.s.value || 1) - 1, 0), 23);
      d.close(); printSheets(list, skip); };
  }
  const sticker = (c) => `<div class="lm-stk"><div class="lm-stk-q">${QR.svg(`https://kegeyliqm.uz/portal/library.html#j${c.no}-${c.copy}`, { ecl: 'M', border: 1 })}</div>
    <div><i>JÍLDÍRÍM</i><b>${cc(c)}</b><p>Kegeyli rayonı qánigelestirilgen mektebi kitapxanası</p><small>Oqıp bolıp, kitapxanaǵa qaytarıń</small></div></div>`;
  function printSheets(list, skip) {
    let box = $('lmPrint'); if (!box) { box = document.createElement('div'); box.id = 'lmPrint'; document.body.appendChild(box); }
    const cells = Array(skip).fill('<div></div>').concat(list.map(sticker)), pages = [];
    for (let k = 0; k < cells.length; k += 24) pages.push(`<section>${cells.slice(k, k + 24).join('')}</section>`);
    box.innerHTML = pages.join('');
    document.body.classList.add('lm-printing');
    window.addEventListener('afterprint', () => { document.body.classList.remove('lm-printing'); box.innerHTML = ''; }, { once: true });
    setTimeout(() => window.print(), 60);
  }

  /* ---------- called by library.js ---------- */
  const mine = (h) => h === 'jildirim' || /^jildirim-\d+$/.test(h) || /^j\d+-\d+$/.test(h);
  function view(h) {
    $('acts').innerHTML = acts();
    const one = /^jildirim-(\d+)$/.exec(h), cp = /^j(\d+)-(\d+)$/.exec(h);
    if (cp) {
      history.replaceState(null, '', D.lib && issue(+cp[1]) ? '#jildirim-' + cp[1] : '#jildirim');
      if (D.lib && issue(+cp[1])) viewIssue(+cp[1]); else viewShelf();
      wireActs();
      if (D.lib) { const c = D.copies.find(x => x.no === +cp[1] && x.copy === +cp[2]); if (c) copyDlg(c.id); else toast(t('lm_e_nocopy', { x: code(+cp[1], +cp[2]) }), 'err'); }
      return;
    }
    if (one && D.lib && issue(+one[1])) viewIssue(+one[1]); else viewShelf();
    wireActs();
  }
  return { kit: { get D() { return D; }, code, cc, of, err }, load, view, mine, on: () => !!D, lateN: () => (D ? (D.lib ? D.copies.filter(late).length : 0) : 0) };
})();
