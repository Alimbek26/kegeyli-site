// Incoming letters (inbox.html, sql/179). Labels inbox-i18n.js (ix_), styles inbox.css (ix-).
// "office" (the Orders people: admins, director, HR specialist) sees and writes everything; "doer" (a staff member responsible for a task)
// sees only letters with own tasks and marks them done. All rules live in the database; the page only mirrors them.
// Views: #  register (#late = overdue only) · #new add a letter (pages → Claude reads → form) · #l<id> one letter · #e<id> edit · #report[-YYYY-MM] monthly report.
// Part 2 (sql/180): reply record (ix_reply), full text (body), announcement for Telegram (no AI, made here), "Make an order" (sessionStorage kq-ix-order → orders.js),
// deadline reminders (database timer ix_remind; switch in the settings card), letter dates in the school calendar (calendar.js ← ix_calendar).
// Claude reads through the Edge Function essay-coach (action "inbox"); NOTHING is kept until a person presses Save.
// Pages are R2 files, purpose "orders" (private; ord_file() of sql/179 decides who opens them).
const $ = (id) => document.getElementById(id);
let ME = null, H = null, DRAFT = null, DIRTY = false;
const F = { q: '', st: 'open', year: '' };
const KINDS = ['instruction', 'request', 'report', 'invitation', 'info', 'other'];
const SUMLANG = () => (LANG === 'uz' ? 'uz' : LANG === 'kaa' ? 'kaa' : 'en');
// language of the letter itself (no column): Karakalpak letters have ı ń á ó ú ǵ, Uzbek ones o‘ g‘; Cyrillic ones with ў қ ғ ҳ too
const LETLANG = (l) => { const s = String((l.title || '') + ' ' + String(l.body || '').slice(0, 3000));
  return /[ıńáóúǵ]/i.test(s) ? 'kaa' : /[a-z]/i.test(s) || /[ўқғҳ]/i.test(s) ? 'uz' : ''; };
// the summary to show first: the letter's own language (owner: Claude's Karakalpak is weaker than the original Uzbek), else the page language
const SUMOF = (l) => { const k = LETLANG(l); return k && l.summary?.[k] ? k : SUMLANG(); };
const TYPES = /^(image\/(jpeg|png|webp|heic|heif)|application\/pdf)$/;
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const dmy = (d) => (d ? String(d).slice(0, 10).split('-').reverse().join('.') : '');
const dts = (ts) => (ts ? dmy(TODAY_TZ(ts)) : '');   // a timestamp (UTC) → its date in Tashkent
const today = () => H?.today || localDay();
const daysTo = (d) => Math.round((Date.parse(d + 'T12:00:00Z') - Date.parse(today() + 'T12:00:00Z')) / 864e5);
const office = () => H?.role === 'office';
const ERR = { 'no rights': 'rights', 'not found': 'found', sender: 'sender', title: 'title', date: 'date', future: 'future', who: 'who', files: 'files', tasks: 'tasks' };
const errText = (e) => { const m = String(e?.message || e || '').match(/ix: ([a-z ]+)/); return m && ERR[m[1].trim()] ? t('ix_e_' + ERR[m[1].trim()]) : niceError(e); };
async function call(fn, args) { const { data, error } = await sb.rpc(fn, args); if (error) throw error; return data; }
const busy = (b, fn) => { if (b) b.onclick = async (e) => { e.preventDefault(); if (b.disabled) return; b.disabled = true; try { await fn(b); } catch (x) { console.warn(x); toast(errText(x), 'err'); } if (b.isConnected) b.disabled = false; }; };
const regNo = (l) => `${l.reg_no}/${String(l.year).slice(2)}`;
const nameNo = (l) => (l.sender_no ? '№ ' + l.sender_no : t('ix_reg', { n: regNo(l) }));

/* ---------- what a letter needs now ---------- */
function facts(l) {
  const open = l.tasks.filter(k => !k.done_at), done = l.tasks.length - open.length;
  const dues = [l.status !== 'done' ? l.due_on : null, ...open.map(k => k.due_on)].filter(Boolean).sort();
  const due = l.status === 'done' ? null : dues[0] || null;
  const cancelled = l.links.find(x => x.dir === 'in' && x.kind === 'cancels');
  return { open, done, due, late: !!due && daysTo(due) < 0, soon: !!due && daysTo(due) >= 0 && daysTo(due) <= 7, cancelled };
}
function dueChip(d, done) {
  if (!d) return '';
  if (done) return `<span class="ix-due">${icon('calendar', 14)} ${esc(dmy(d))}</span>`;
  const n = daysTo(d);
  const cls = n < 0 ? 'late' : n <= 2 ? 'soon' : n <= 7 ? 'week' : '';
  const txt = n < 0 ? t('ix_late_d', { n: -n }) : n === 0 ? t('ix_today') : t('ix_left_d', { n });
  return `<span class="ix-due ${cls}" title="${esc(dmy(d))}">${icon('clock', 14)} ${esc(dmy(d))} · ${esc(txt)}</span>`;
}
const stBadge = (s) => `<span class="ix-badge ix-st-${s}">${esc(t('ix_st_' + s))}</span>`;
const kindChip = (k) => `<span class="ix-kind ix-k-${k}">${esc(t('ix_k_' + k))}</span>`;
const bar = (a, b) => b ? `<span class="ix-bar" role="img" aria-label="${esc(t('ix_tasks_n', { a, b }))}"><i style="width:${Math.round(a / b * 100)}%"></i></span><small>${esc(t('ix_tasks_n', { a, b }))}</small>` : `<small class="muted">${esc(t('ix_no_tasks'))}</small>`;

/* ---------- start ---------- */
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile) || !requireFeature('inbox')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ix_title', ME.profile);
  window.addEventListener('hashchange', () => { if (DIRTY && !confirm(t('ix_leave_q'))) { history.replaceState(null, '', DRAFT?.here || '#'); return; } DIRTY = false; route(); window.scrollTo(0, 0); });
  window.addEventListener('beforeunload', (e) => { if (DIRTY) { e.preventDefault(); e.returnValue = ''; } });
  route();
})();

async function load() { H = await call('ix_home'); }
async function route() {
  try {
    await load();
    const h = location.hash;
    if (h === '#new') { if (!office()) throw new Error('ix: no rights'); return viewNew(); }
    if (h === '#late') { F.st = 'late'; return viewList(); }
    const rm = h.match(/^#report(?:-(\d{4}-\d{2}))?$/);
    if (rm) { if (!office()) throw new Error('ix: no rights'); return viewReport(rm[1] || today().slice(0, 7)); }
    const e = (h.match(/^#e(\d+)$/) || [])[1];
    if (e) { if (!office()) throw new Error('ix: no rights'); const l = H.letters.find(x => x.id === +e); if (!l) throw new Error('ix: not found'); return viewEdit(l); }
    const id = (h.match(/^#l(\d+)$/) || [])[1];
    if (id) { const l = H.letters.find(x => x.id === +id); if (!l) throw new Error('ix: not found'); return viewLetter(l); }
    viewList();
  } catch (x) {
    console.warn(x);
    $('view').innerHTML = `<div class="card">${emptyState('alert', errText(x))}<p class="ix-center"><a class="btn ghost" href="#">${esc(t('ix_back'))}</a></p></div>`;
    if (/no rights/.test(String(x?.message))) $('view').querySelector('.ix-center').innerHTML = `<a class="btn ghost" href="dashboard.html">${esc(t('dashboard'))}</a>`;
  }
}
const back = () => `<a class="ix-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('ix_back'))}</a>`;

/* ---------- the register ---------- */
function viewList() {
  const L0 = H.letters.map(l => ({ l, f: facts(l) }));
  const years = [...new Set(H.letters.map(l => l.year))].sort((a, b) => b - a);
  if (F.year && !years.includes(+F.year)) F.year = '';
  const openL = L0.filter(x => x.l.status !== 'done');
  const st = {
    open: openL.length,
    tasks: openL.reduce((n, x) => n + x.f.open.length, 0),
    late: openL.filter(x => x.f.late).length,
    week: openL.filter(x => x.f.soon).length,
  };
  const tile = (k, ic, n, f) => `<button type="button" class="ix-tile ix-t-${k}" data-f="${f}" aria-pressed="${F.st === f}"><span class="ix-tile-ic">${icon(ic, 20)}</span><b>${n}</b><small>${esc(t('ix_s_' + k))}</small></button>`;
  $('view').innerHTML = `<div class="ix-head"><div><h1>${icon('inbox', 26)} ${esc(t('ix_title'))}</h1><p class="muted">${esc(t(office() ? 'ix_sub' : 'ix_doer_h'))}</p></div>
      ${office() ? `<div class="ix-acts"><a class="btn ghost" href="#report">${icon('chart', 17)} ${esc(t('ix_report'))}</a><button type="button" class="btn ghost" id="ixCsv">${icon('download', 17)} ${esc(t('ix_csv'))}</button><a class="btn ix-cta" href="#new">${icon('camera', 18)} ${esc(t('ix_new'))}</a></div>` : ''}</div>
    ${H.letters.length ? `<div class="ix-tiles">${tile('open', 'inbox', st.open, 'open')}${tile('tasks', 'check', st.tasks, 'open')}${tile('late', 'alert', st.late, 'late')}${tile('week', 'clock', st.week, 'week')}</div>` : ''}
    ${H.letters.length ? `<div class="ix-tools">
      <div class="ix-chips" role="group">${['open', 'late', ...(office() && H.letters.some(l => l.reply_needed) ? ['reply'] : []), 'done', 'all'].map(f => `<button type="button" data-f="${f}" aria-pressed="${F.st === f}">${esc(t('ix_f_' + f))}</button>`).join('')}</div>
      <input type="search" id="ixFind" class="ix-find" placeholder="${esc(t('ix_find'))}" aria-label="${esc(t('ix_find'))}" value="${esc(F.q)}">
      ${years.length > 1 ? `<select id="ixYear" aria-label="${esc(t('ix_year'))}"><option value="">${esc(t('ix_years_all'))}</option>${years.map(y => `<option ${+F.year === y ? 'selected' : ''}>${y}</option>`).join('')}</select>` : ''}
    </div>` : ''}
    <section class="ix-list" id="ixList"></section>
    ${office() && H.admin && H.ai ? setCard() : ''}`;
  const draw = () => {
    const q = F.q.trim().toLowerCase();
    const l = L0.filter(({ l, f }) => (!F.year || l.year === +F.year)
      && (F.st === 'all' || (F.st === 'open' && l.status !== 'done') || (F.st === 'done' && l.status === 'done') || (F.st === 'late' && l.status !== 'done' && f.late) || (F.st === 'week' && l.status !== 'done' && f.soon) || (F.st === 'reply' && l.reply_needed && !l.reply_on))
      && (!q || [l.sender, l.sender_no, l.title, l.doc_code, String(l.reg_no), ...Object.values(l.summary || {}), ...l.tasks.flatMap(k => [k.text, k.who_name, k.who_text]), l.reply_no, l.body].some(x => String(x || '').toLowerCase().includes(q))))
      .sort((a, b) => F.st === 'done' || F.st === 'all' ? 0 : (a.f.due || '9999').localeCompare(b.f.due || '9999'));
    $('view').querySelectorAll('[data-f]').forEach(b => b.setAttribute('aria-pressed', b.dataset.f === F.st));
    $('ixList').innerHTML = l.map(({ l, f }) => `<a class="ix-row card${f.late ? ' is-late' : ''}${f.cancelled ? ' is-cancelled' : ''}" href="#l${l.id}">
        <span class="ix-no"><b>${l.reg_no}</b><small>${l.year}</small></span>
        <span class="ix-row-m">
          <span class="ix-row-top"><span class="ix-from">${esc(l.sender)}</span>${l.sender_no ? `<span class="ix-num">№ ${esc(l.sender_no)}</span>` : ''}${l.sent_on ? `<span class="muted">${esc(dmy(l.sent_on))}</span>` : ''}</span>
          <b class="ix-row-t">${esc(l.title)}</b>
          ${l.summary?.[SUMOF(l)] ? `<span class="ix-row-s">${esc(l.summary[SUMOF(l)])}</span>` : ''}
          <span class="ix-row-chips">${stBadge(l.status)}${kindChip(l.kind)}${l.urgent && l.status !== 'done' ? `<span class="ix-urgent">${icon('alert', 13)} ${esc(t('ix_urgent'))}</span>` : ''}${f.cancelled ? `<span class="ix-cxl">${esc(t('ix_cancelled_by', { n: f.cancelled.sender_no || regNo(f.cancelled) }))}</span>` : ''}${dueChip(f.due, l.status === 'done')}${replyChip(l)}${q && String(l.body || '').toLowerCase().includes(q) && ![l.sender, l.sender_no, l.title].some(x => String(x || '').toLowerCase().includes(q)) ? `<span class="ix-hit">${icon('search', 13)} ${esc(t('ix_found_in'))}</span>` : ''}${!office() && l.tasks.some(k => !k.done_at) ? `<span class="ix-mine">${icon('user', 13)} ${esc(t('ix_mine'))}</span>` : ''}</span>
        </span>
        <span class="ix-row-p">${bar(f.done, l.tasks.length)}</span></a>`).join('')
      || `<div class="card">${emptyState('inbox', t(H.letters.length ? 'ix_none' : 'ix_empty'), office() && !H.letters.length ? { href: '#new', label: t('ix_new') } : {})}</div>`;
  };
  draw();
  $('view').querySelectorAll('[data-f]').forEach(b => { b.onclick = () => { F.st = b.dataset.f; draw(); }; });
  if ($('ixFind')) $('ixFind').oninput = (e) => { F.q = e.target.value; draw(); };
  if ($('ixYear')) $('ixYear').onchange = (e) => { F.year = e.target.value; draw(); };
  if ($('ixCsv')) $('ixCsv').onclick = csv;
  wireSet();
}
function csv() {
  const q = (x) => { const s = String(x ?? ''); return /[;"\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const rows = H.letters.filter(l => !F.year || l.year === +F.year).sort((a, b) => a.year - b.year || a.reg_no - b.reg_no)
    .map(l => ['№ ' + regNo(l), dmy(l.received_on), l.sender, l.sender_no ? '№ ' + l.sender_no : '',   // with №: Excel turns a bare 5/26 into a date
       dmy(l.sent_on), l.title, t('ix_k_' + l.kind), dmy(facts(l).due || l.due_on), t('ix_st_' + l.status), t('ix_tasks_n', { a: facts(l).done, b: l.tasks.length }), l.reply_on ? [l.reply_no ? '№ ' + l.reply_no : '', dmy(l.reply_on)].filter(Boolean).join(' · ') : l.reply_needed ? t('ix_reply_need') : ''].map(q).join(';'));
  const blob = new Blob(['\ufeff' + [t('ix_csv_h2'), ...rows].join('\r\n')], { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `kelgen-xatlar-${F.year || today().slice(0, 4)}.csv`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
function setCard() {
  const a = H.ai;
  return `<details class="card ix-set"><summary>${icon('sliders', 17)} ${esc(t('ix_set'))} <small class="muted">${esc(t('ix_spent', { n: Number(a.month_spent).toFixed(2) }))}</small></summary>
    <form id="ixSet" class="ix-grid3"><label>${esc(t('ix_set_model'))}<select name="m"><option value="claude-sonnet-5-5" ${a.model === 'claude-sonnet-5-5' ? 'selected' : ''}>${esc(t('ix_m_sonnet'))}</option><option value="claude-haiku-5-5" ${a.model === 'claude-haiku-5-5' ? 'selected' : ''}>${esc(t('ix_m_haiku'))}</option></select></label>
    <label>${esc(t('ix_set_day'))}<input name="d" type="number" min="1" max="300" value="${a.day_n}"></label>
    <label>${esc(t('ix_set_month'))}<input name="u" type="number" min="0.5" max="50" step="0.5" value="${a.month_usd}"></label>
    <label class="ix-check ix-check-ok ix-wide"><input type="checkbox" name="r" ${a.remind !== false ? 'checked' : ''}> ${icon('bell', 15)} <span>${esc(t('ix_remind'))}<small class="muted">${esc(t('ix_remind_h'))}</small></span></label>
    <div><button class="btn" type="submit">${esc(t('ix_save'))}</button></div></form></details>`;
}
function wireSet() {
  const f = $('ixSet'); if (!f) return;
  f.onsubmit = async (e) => { e.preventDefault(); try { await call('ix_settings_set', { p_model: f.m.value, p_day_n: +f.d.value, p_month_usd: +f.u.value, p_remind: f.r.checked }); toast(t('ix_saved')); await load(); } catch (x) { toast(errText(x), 'err'); } };
}

/* ---------- one letter ---------- */
function viewLetter(l) {
  const f = facts(l), off = office();
  const sl = SUMOF(l), langs = ['kaa', 'uz', 'en'].filter(k => l.summary?.[k]);
  const cur = langs.includes(sl) ? sl : langs[0];
  const linkRow = (x) => `<li><span class="ix-lk ix-lk-${x.kind}-${x.dir}">${esc(t(x.dir === 'out' ? (x.kind === 'cancels' ? 'ix_l_cancels' : 'ix_l_refers') : (x.kind === 'cancels' ? 'ix_l_cancelled' : 'ix_l_referred')))}</span>
      <a href="#l${x.id}"><b>${esc(x.sender_no ? '№ ' + x.sender_no : t('ix_reg', { n: regNo(x) }))}</b> ${esc(x.title)}</a>
      ${off ? `<button type="button" class="ix-x" data-unlink="${x.id}" title="${esc(t('ix_link_rm'))}" aria-label="${esc(t('ix_link_rm'))}">${icon('x', 15)}</button>` : ''}</li>`;
  const missing = (l.refs || []).filter(r => !l.links.some(x => x.dir === 'out' && (x.sender_no || '').replace(/\s/g, '').toLowerCase() === r.no.replace(/\s/g, '').toLowerCase()));
  const dates = [...(l.dates || []).map(d => ({ ...d, k: 'd' })), ...l.tasks.filter(k => k.due_on && !k.done_at).map(k => ({ d: k.due_on, what: k.text, k: 't' }))].sort((a, b) => a.d.localeCompare(b.d));
  $('view').innerHTML = `${back()}
    <div class="ix-head ix-head-l"><div>
      <p class="ix-eyebrow"><span class="ix-regbig">${esc(t('ix_reg', { n: regNo(l) }))}</span> · ${esc(dmy(l.received_on))}</p>
      <h1>${esc(l.title)}</h1>
      <p class="ix-row-chips">${kindChip(l.kind)}${l.urgent && l.status !== 'done' ? `<span class="ix-urgent">${icon('alert', 13)} ${esc(t('ix_urgent'))}</span>` : ''}${dueChip(f.due, l.status === 'done')}</p></div>
      ${off ? `<div class="ix-seg" role="group" aria-label="${esc(t('ix_status'))}">${['new', 'working', 'done'].map(s => `<button type="button" data-st="${s}" aria-pressed="${l.status === s}">${esc(t('ix_st_' + s))}</button>`).join('')}</div>` : stBadge(l.status)}
    </div>
    ${f.cancelled ? `<p class="ix-note bad">${icon('alert', 18)} <span>${esc(t('ix_cancel_warn', { n: f.cancelled.sender_no ? '№ ' + f.cancelled.sender_no : regNo(f.cancelled) }))} <a href="#l${f.cancelled.id}">${esc(f.cancelled.title)}</a></span></p>` : ''}
    <div class="ix-cols">
      <div class="ix-main">
        ${langs.length ? `<section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_summary'))}</h2>${langs.length > 1 ? `<div class="ix-tabs" role="tablist">${langs.map(k => `<button type="button" role="tab" data-sl="${k}" aria-selected="${k === cur}">${k === 'kaa' ? 'QQ' : k.toUpperCase()}</button>`).join('')}</div>` : ''}</div>
          <p class="ix-sum" id="ixSum">${esc(l.summary[cur])}</p></section>` : ''}
        <section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_tasks'))}</h2><span class="ix-prog">${bar(f.done, l.tasks.length)}</span></div>
          ${l.tasks.length ? `<ol class="ix-tasks">${l.tasks.map(k => taskRow(k, l)).join('')}</ol>` : `<p class="muted">${esc(t('ix_no_tasks'))}</p>`}
        </section>
        ${replyCard(l)}
        ${dates.length ? `<section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_dates'))}</h2><button type="button" class="btn ghost sm" id="ixIcs">${icon('calendar', 16)} ${esc(t('ix_ics'))}</button></div>
          <ul class="ix-dates">${dates.map(d => `<li class="${d.k === 't' ? 'is-task' : ''} ${daysTo(d.to || d.d) < 0 ? 'is-past' : ''}"><span class="ix-cal"><b>${esc(d.d.slice(8))}</b><small>${esc(dmy(d.d).slice(3))}</small></span><span><b>${esc(d.what)}</b>${d.to ? `<small>${esc(dmy(d.d))} – ${esc(dmy(d.to))}</small>` : ''}${d.k === 't' ? `<small>${esc(t('ix_tasks'))}</small>` : ''}</span>${dueChip(d.to || d.d, false)}</li>`).join('')}</ul></section>` : ''}
        ${off || l.links.length ? `<section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_links'))}</h2>${off && H.letters.length > 1 ? `<button type="button" class="btn ghost sm" id="ixLink">${icon('plus', 16)} ${esc(t('ix_link_add'))}</button>` : ''}</div>
          ${l.links.length ? `<ul class="ix-links">${l.links.map(linkRow).join('')}</ul>` : `<p class="muted">${esc(t('ix_no_links'))}</p>`}
          ${missing.length ? `<ul class="ix-links ix-missing">${missing.map(r => `<li><span class="ix-lk ix-lk-${r.action === 'cancel' ? 'cancels' : 'refers'}-out">${esc(t(r.action === 'cancel' ? 'ix_l_cancels' : 'ix_l_refers'))}</span><span><b>№ ${esc(r.no)}</b>${r.date ? ' · ' + esc(dmy(r.date)) : ''} ${esc(r.what || '')} <small class="muted">(${esc(t('ix_ref_missing'))})</small></span></li>`).join('')}</ul>` : ''}
        </section>` : ''}
        ${l.body ? `<details class="card ix-card ix-bodyc"><summary><h2>${icon('file', 18)} ${esc(t('ix_body'))}</h2><small class="muted">${esc(t('ix_body_h'))}</small></summary>
          <div class="ix-acts"><button type="button" class="btn ghost sm" id="ixCopyBody">${icon('paste', 15)} ${esc(t('ix_copy'))}</button></div><div class="ix-body" id="ixBody"></div></details>` : ''}
      </div>
      <aside class="ix-side">
        <section class="card ix-card"><dl class="ix-dl">
          <dt>${esc(t('ix_sender'))}</dt><dd>${esc(l.sender)}</dd>
          ${l.sender_no ? `<dt>${esc(t('ix_sender_no'))}</dt><dd>№ ${esc(l.sender_no)}</dd>` : ''}
          ${l.sent_on ? `<dt>${esc(t('ix_sent_on'))}</dt><dd>${esc(dmy(l.sent_on))}</dd>` : ''}
          <dt>${esc(t('ix_received'))}</dt><dd>${esc(dmy(l.received_on))}</dd>
          ${l.due_on ? `<dt>${esc(t('ix_due_on'))}</dt><dd>${esc(dmy(l.due_on))}</dd>` : ''}
          ${l.to_whom ? `<dt>${esc(t('ix_to_whom'))}</dt><dd>${esc(l.to_whom)}</dd>` : ''}
          ${l.signed_by ? `<dt>${esc(t('ix_signed'))}</dt><dd>${esc(l.signed_by)}</dd>` : ''}
          ${l.contact ? `<dt>${esc(t('ix_contact'))}</dt><dd>${esc(l.contact)}</dd>` : ''}
          ${l.doc_code ? `<dt>${esc(t('ix_doc_code'))}</dt><dd class="ix-mono">${esc(l.doc_code)}</dd>` : ''}
        </dl></section>
        ${l.files.length ? `<section class="card ix-card"><h2>${esc(t('ix_pages'))}</h2><div class="ix-thumbs" id="ixThumbs">${l.files.map((p, i) => `<button type="button" class="ix-th" data-file="${esc(p)}" aria-label="${esc(t('ix_page_n', { n: i + 1 }))}"><span class="ix-th-ph">${icon('file', 22)}</span><small>${esc(t('ix_page_n', { n: i + 1 }))}</small></button>`).join('')}</div></section>` : ''}
        ${off && l.note ? `<section class="card ix-card ix-notec"><h2>${esc(t('ix_note'))}</h2><p>${esc(l.note)}</p></section>` : ''}
        ${off ? `<section class="card ix-card ix-actcard"><h2>${esc(t('ix_more_acts'))}</h2><div class="ix-actgrid">
            <button type="button" class="ix-act" id="ixAnn"><span class="ix-act-ic">${icon('megaphone', 18)}</span>${esc(t('ix_ann'))}</button>
            ${canOrder() ? `<button type="button" class="ix-act" id="ixOrd"><span class="ix-act-ic">${icon('stamp', 18)}</span>${esc(t('ix_order'))}</button>` : ''}
            <a class="ix-act" href="#e${l.id}"><span class="ix-act-ic">${icon('edit', 18)}</span>${esc(t('ix_edit'))}</a>
            <button type="button" class="ix-act ix-act-red" id="ixDel"><span class="ix-act-ic">${icon('trash', 18)}</span>${esc(t('ix_delete'))}</button></div>
          <p class="muted ix-small">${esc(t('ix_by', { w: l.by || '—', d: dts(l.created_at) }))}</p></section>` : ''}
      </aside>
    </div>`;
  // summary language
  $('view').querySelectorAll('[data-sl]').forEach(b => { b.onclick = () => { $('view').querySelectorAll('[data-sl]').forEach(x => x.setAttribute('aria-selected', x === b)); $('ixSum').textContent = l.summary[b.dataset.sl]; }; });
  // status
  $('view').querySelectorAll('[data-st]').forEach(b => busy(b, async () => { await call('ix_status', { p_id: l.id, p_status: b.dataset.st }); await refresh(l.id); }));
  // tasks
  $('view').querySelectorAll('[data-done]').forEach(b => { b.onclick = () => doneDlg(l, l.tasks.find(k => k.id === +b.dataset.done)); });
  $('view').querySelectorAll('[data-undo]').forEach(b => busy(b, async () => { await call('ix_task_set', { p_id: +b.dataset.undo, p_done: false }); await refresh(l.id); }));
  // links
  $('view').querySelectorAll('[data-unlink]').forEach(b => busy(b, async () => { await call('ix_link', { p_a: l.id, p_b: +b.dataset.unlink, p_kind: 'refers', p_on: false }); await refresh(l.id); }));
  if ($('ixLink')) $('ixLink').onclick = () => linkDlg(l);
  if ($('ixIcs')) $('ixIcs').onclick = () => ics(l, dates);
  if ($('ixDel')) busy($('ixDel'), async () => {
    if (!await ask(t('ix_del_q', { n: nameNo(l) }), { danger: true, ok: t('ix_delete') })) return;
    const files = await call('ix_delete', { p_id: l.id });
    for (const p of files || []) if (isR2(p)) filesApi({ action: 'delete', id: p.slice(3) }).catch(() => {});
    toast(t('ix_deleted')); location.hash = '#';
  });
  if ($('ixBody')) { highlightBody(l.body); $('ixCopyBody').onclick = () => copyText(l.body); if (F.q.trim() && String(l.body).toLowerCase().includes(F.q.trim().toLowerCase())) $('ixBody').closest('details').open = true; }
  if ($('ixAnn')) $('ixAnn').onclick = () => annDlg(l);
  if ($('ixOrd')) $('ixOrd').onclick = () => makeOrder(l);
  wireReply(l);
  thumbs();
}
async function refresh(id) { await load(); const l = H.letters.find(x => x.id === id); if (l) viewLetter(l); else location.hash = '#'; }
function taskRow(k, l) {
  const may = office() || k.mine;
  return `<li class="ix-task${k.done_at ? ' is-done' : ''}${k.mine ? ' is-mine' : ''}">
    <span class="ix-tick" aria-hidden="true">${k.done_at ? icon('check', 16) : ''}</span>
    <div class="ix-task-m"><p>${esc(k.text)}</p>
      <p class="ix-task-meta">${k.who_name || k.who_text ? `<span class="ix-who">${icon('user', 13)} ${esc(k.who_name || k.who_text)}</span>` : ''}${dueChip(k.due_on, !!k.done_at)}</p>
      ${k.done_at ? `<p class="ix-task-done">${esc(t('ix_done_by', { w: k.done_by || '—', d: dts(k.done_at) }))}${k.done_note ? ` · <i>${esc(k.done_note)}</i>` : ''}</p>` : ''}</div>
    ${may && l.status !== 'done' || may && k.done_at ? (k.done_at ? `<button type="button" class="btn ghost sm" data-undo="${k.id}">${esc(t('ix_undo'))}</button>` : `<button type="button" class="btn sm ix-donebtn" data-done="${k.id}">${icon('check', 15)} ${esc(t('ix_done_btn'))}</button>`) : ''}</li>`;
}
function doneDlg(l, k) {
  const d = document.createElement('dialog'); d.className = 'ix-dlg';
  d.innerHTML = `<form method="dialog" novalidate><h2>${icon('check', 20)} ${esc(t('ix_done_btn'))}</h2><p class="ix-dlg-t">${esc(k.text)}</p>
    <label for="dNote">${esc(t('ix_done_note'))}</label><textarea id="dNote" maxlength="500" rows="3"></textarea>
    <div class="ix-acts ix-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn">${esc(t('ix_done_btn'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal(); d.querySelector('textarea').focus();
  const end = () => { d.close(); d.remove(); };
  d.querySelector('[data-x]').onclick = end; d.addEventListener('cancel', end);
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); const b = d.querySelector('[type=submit]'); b.disabled = true;
    try {
      const r = await call('ix_task_set', { p_id: k.id, p_done: true, p_note: d.querySelector('textarea').value });
      end();
      if (office() && r?.left === 0 && l.status !== 'done' && await ask(t('ix_all_done_q'), { danger: false, ok: t('ix_close') })) await call('ix_status', { p_id: l.id, p_status: 'done' });
      await refresh(l.id);
    } catch (x) { toast(errText(x), 'err'); b.disabled = false; }
  };
}
function linkDlg(l) {
  const others = H.letters.filter(x => x.id !== l.id && !l.links.some(y => y.id === x.id));
  const d = document.createElement('dialog'); d.className = 'ix-dlg';
  d.innerHTML = `<form novalidate><h2>${esc(t('ix_link_add'))}</h2>
    <label for="lkW">${esc(t('ix_link_pick'))}</label><select id="lkW">${others.map(x => `<option value="${x.id}">${esc(regNo(x))} · ${esc(x.sender_no ? '№ ' + x.sender_no + ' · ' : '')}${esc(x.title.slice(0, 70))}</option>`).join('')}</select>
    <label for="lkK">${esc(t('ix_link_how'))}</label><select id="lkK"><option value="cancels">${esc(t('ix_ref_cancel'))}</option><option value="refers">${esc(t('ix_ref_refer'))}</option></select>
    <div class="ix-acts ix-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn" ${others.length ? '' : 'disabled'}>${esc(t('ix_save'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal();
  const end = () => { d.close(); d.remove(); };
  d.querySelector('[data-x]').onclick = end; d.addEventListener('cancel', end);
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    try { await call('ix_link', { p_a: l.id, p_b: +d.querySelector('#lkW').value, p_kind: d.querySelector('#lkK').value, p_on: true }); end(); await refresh(l.id); }
    catch (x) { toast(errText(x), 'err'); }
  };
}
function ics(l, dates) {
  const z = (s) => String(s).replace(/[\\;,]/g, (m) => '\\' + m).replace(/\n/g, '\\n');
  const d8 = (d) => d.replace(/-/g, '');
  const next = (d) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + 1); return x.toISOString().slice(0, 10).replace(/-/g, ''); };
  const ev = dates.map((d, i) => ['BEGIN:VEVENT', `UID:ix-${l.id}-${i}-${d8(d.d)}@kegeyliqm.uz`, `DTSTAMP:${new Date().toISOString().replace(/[-:]/g, '').slice(0, 15)}Z`,
    `DTSTART;VALUE=DATE:${d8(d.d)}`, `DTEND;VALUE=DATE:${next(d.to || d.d)}`, `SUMMARY:${z(d.what)}`, `DESCRIPTION:${z((l.sender_no ? '№ ' + l.sender_no + ' · ' : '') + l.title)}`, 'END:VEVENT'].join('\r\n'));
  const blob = new Blob([['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Kegeyli QM//Incoming letters//EN', ...ev, 'END:VCALENDAR'].join('\r\n')], { type: 'text/calendar' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `xat-${l.reg_no}-${l.year}.ics`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
// saved pages: a picture when the file is a picture, otherwise the file sign; a press opens the page
async function thumbs() {
  for (const b of document.querySelectorAll('.ix-th[data-file]')) {
    b.onclick = async () => { const w = window.open('', '_blank'); try { const u = await signedUrl(b.dataset.file); if (w) w.location = u; else location.href = u; } catch (e) { w?.close(); toast(niceError(e), 'err'); } };
    try {
      const u = await signedUrl(b.dataset.file);
      const img = new Image(); img.alt = ''; img.loading = 'lazy';
      img.onload = () => { const ph = b.querySelector('.ix-th-ph'); if (ph) ph.replaceWith(img); };
      img.src = u;
    } catch (e) { /* the sign stays */ }
  }
}

/* ---------- add / edit ---------- */
const blank = () => ({ received_on: today(), sender: '', sender_no: '', sent_on: '', doc_code: '', to_whom: '', title: '', kind: 'instruction', urgent: false, status: 'new', due_on: '', signed_by: '', contact: '',
  summary: { kaa: '', uz: '', en: '' }, dates: [], refs: [], tasks: [], note: '', files: [], body: '', reply_needed: false });
function viewNew() {
  DRAFT = { id: null, back: '#', here: '#new', pages: [], d: blank(), ai: null, read: false, removed: [] };
  DIRTY = false;
  drawForm();
}
function viewEdit(l) {
  DRAFT = { id: l.id, back: '#l' + l.id, here: '#e' + l.id, pages: l.files.map(p => ({ saved: p })), d: JSON.parse(JSON.stringify({ ...blank(), ...l, summary: { ...blank().summary, ...(l.summary || {}) } })), ai: null, read: true, removed: [] };
  DIRTY = false;
  drawForm();
}
function drawForm() {
  const D = DRAFT, d = D.d, edit = !!D.id, showForm = edit || D.read;
  const ai = H.ai || {};
  $('view').innerHTML = `<a class="ix-backl" href="${D.back}">${icon('arrowLeft', 16)} ${esc(t(edit ? 'ix_back' : 'ix_back'))}</a>
    <div class="ix-head"><div><h1>${esc(edit ? t('ix_edit') + ' · ' + t('ix_reg', { n: regNo(H.letters.find(x => x.id === D.id)) }) : t('ix_new'))}</h1>${edit ? '' : `<p class="muted">${esc(t('ix_read_h'))}</p>`}</div></div>
    <section class="card ix-card ix-pages-card">
      <div class="ix-card-h"><h2>${icon('file', 18)} ${esc(t('ix_up_t'))}</h2><small class="muted">${D.pages.length} / 8</small></div>
      <div class="ix-drop" id="ixDrop">
        <div class="ix-pages" id="ixPages"></div>
        <div class="ix-drop-in"><span class="ix-drop-ic">${icon('upload', 26)}</span><p>${esc(t('ix_up_h'))}</p>
          <div class="ix-acts ix-center-row">
            <label class="btn ix-file">${icon('camera', 17)} ${esc(t('ix_cam'))}<input type="file" id="ixCam" accept="image/*" capture="environment"></label>
            <label class="btn ghost ix-file">${icon('upload', 17)} ${esc(t('ix_up_btn'))}<input type="file" id="ixPick" accept="image/jpeg,image/png,image/webp,image/heic,application/pdf" multiple></label>
          </div><small class="muted ix-drop-hint">${esc(t('ix_drop'))}</small></div>
      </div>
      ${edit ? '' : `<div class="ix-readbar" id="ixReadBar">
        <button type="button" class="btn ix-cta ix-ai-btn" id="ixRead" ${D.pages.length ? '' : 'disabled'}>${icon('star', 18)} ${esc(t('ix_read'))}</button>
        ${showForm ? '' : `<button type="button" class="btn ghost" id="ixHand">${icon('edit', 17)} ${esc(t('ix_hand'))}</button>`}
        ${ai.day_left != null ? `<small class="muted">${esc(t('ix_ai_left', { n: ai.day_left }))}</small>` : ''}
      </div>`}
      <div id="ixReading" hidden></div>
    </section>
    <div id="ixFormBox">${showForm ? formHtml() : ''}</div>`;
  drawPages();
  const add = (files) => addFiles([...files]);
  $('ixCam').onchange = (e) => { add(e.target.files); e.target.value = ''; };
  $('ixPick').onchange = (e) => { add(e.target.files); e.target.value = ''; };
  const drop = $('ixDrop');
  ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('is-over'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove('is-over'); }));
  drop.addEventListener('drop', (e) => add(e.dataTransfer.files));
  if ($('ixRead')) $('ixRead').onclick = readAI;
  if ($('ixHand')) $('ixHand').onclick = () => { D.read = true; drawForm(); $('fSender')?.focus(); };
  if (showForm) wireForm();
}
function addFiles(list) {
  const D = DRAFT;
  for (const f of list) {
    if (!TYPES.test(f.type) && !/\.(heic|heif)$/i.test(f.name)) { toast(t('ix_e_type'), 'err'); continue; }
    if (D.pages.length >= 8) { toast(t('ix_e_many'), 'err'); break; }
    D.pages.push({ file: f, url: f.type.startsWith('image/') ? URL.createObjectURL(f) : null });
  }
  DIRTY = true; drawPages();
  if ($('ixRead')) $('ixRead').disabled = !D.pages.some(p => p.file);
}
function drawPages() {
  const D = DRAFT, box = $('ixPages'); if (!box) return;
  box.innerHTML = D.pages.map((p, i) => `<figure class="ix-pg">
      <div class="ix-pg-img">${p.url ? `<img src="${p.url}" alt="">` : p.saved ? `<span class="ix-th-ph" data-saved="${esc(p.saved)}">${icon('file', 24)}</span>` : `<span class="ix-th-ph ix-pdf">${icon('file', 24)}<b>PDF</b></span>`}</div>
      <figcaption><span>${esc(t('ix_page_n', { n: i + 1 }))}</span>
        <span class="ix-pg-b"><button type="button" data-mv="${i}:-1" ${i ? '' : 'disabled'} aria-label="${esc(t('ix_move_l'))}" title="${esc(t('ix_move_l'))}">${icon('chevLeft', 15)}</button><button type="button" data-mv="${i}:1" ${i < D.pages.length - 1 ? '' : 'disabled'} aria-label="${esc(t('ix_move_r'))}" title="${esc(t('ix_move_r'))}">${icon('chevRight', 15)}</button><button type="button" data-rm="${i}" aria-label="${esc(t('ix_remove'))}" title="${esc(t('ix_remove'))}">${icon('x', 15)}</button></span></figcaption></figure>`).join('');
  box.closest('.ix-drop').classList.toggle('has-pages', D.pages.length > 0);
  const cnt = box.closest('.ix-card').querySelector('.ix-card-h small'); if (cnt) cnt.textContent = D.pages.length + ' / 8';
  box.querySelectorAll('[data-mv]').forEach(b => { b.onclick = () => { const [i, s] = b.dataset.mv.split(':').map(Number); const p = D.pages; [p[i], p[i + s]] = [p[i + s], p[i]]; DIRTY = true; drawPages(); }; });
  box.querySelectorAll('[data-rm]').forEach(b => { b.onclick = () => { const [p] = D.pages.splice(+b.dataset.rm, 1); if (p.url) URL.revokeObjectURL(p.url); if (p.saved) D.removed.push(p.saved); DIRTY = true; drawPages(); if ($('ixRead')) $('ixRead').disabled = !D.pages.some(x => x.file); }; });
  box.querySelectorAll('[data-saved]').forEach(async (s) => { try { const u = await signedUrl(s.dataset.saved); const img = new Image(); img.alt = ''; img.onload = () => s.replaceWith(img); img.src = u; } catch (e) { /* sign stays */ } });
}
const b64 = (blob) => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(',')[1] || ''); r.onerror = no; r.readAsDataURL(blob); });
async function readAI() {
  const D = DRAFT, pages = D.pages.filter(p => p.file);
  if (!pages.length) return toast(t('ix_e_nopages'), 'err');
  const { data: { session } } = await sb.auth.getSession(); if (!session) return toast(t('ix_e_login'), 'err');
  const box = $('ixReading'), btn = $('ixRead'); btn.disabled = true; $('ixReadBar').hidden = true; box.hidden = false;
  const steps = ['ix_rs1', 'ix_rs2', 'ix_rs3', 'ix_rs4'];
  let s = 0;
  box.innerHTML = `<div class="ix-scan"><div class="ix-scan-doc">${pages[0].url ? `<img src="${pages[0].url}" alt="">` : `<span class="ix-th-ph ix-pdf">${icon('file', 30)}<b>PDF</b></span>`}<i class="ix-scan-line"></i></div>
    <div><p class="ix-scan-t" id="ixScanT">${esc(t('ix_reading', { s: 0 }))}</p><ul class="ix-steps">${steps.map((k, i) => `<li data-i="${i}">${esc(t(k))}</li>`).join('')}</ul></div></div>`;
  const tick = () => { $('ixScanT') && ($('ixScanT').textContent = t('ix_reading', { s })); box.querySelectorAll('.ix-steps li').forEach(li => { const i = +li.dataset.i, at = Math.min(3, Math.floor(s / 5)); li.className = i < at ? 'is-done' : i === at ? 'is-now' : ''; }); };
  tick(); const timer = setInterval(() => { s++; tick(); }, 1000);
  let res = null, status = 0;
  try {
    const out = [];
    for (const p of pages) {
      let f = p.file;
      if (f.type === 'application/pdf') { if (f.size > 9 * 1048576) throw new Error('big'); }
      else { f = await compressImage(f, 1600, 0.85); if (!/^image\/(jpeg|png|webp)$/.test(f.type)) throw new Error('type'); }
      out.push({ type: f.type, data: await b64(f) });
    }
    if (out.reduce((n, x) => n + x.data.length, 0) > 14e6) throw new Error('big');
    const r = await fetch(SUPABASE_URL + '/functions/v1/essay-coach', { method: 'POST',
      headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'inbox', lang: LANG === 'ru' ? 'ru' : LANG, pages: out }) });
    status = r.status; res = await r.json().catch(() => ({}));
  } catch (e) { res = { ok: false, reason: e.message === 'big' ? 'too big' : e.message === 'type' ? 'type' : 'ai' }; }
  clearInterval(timer);
  if (DRAFT !== D || !box.isConnected) return;   // the person went to another page meanwhile
  if (res?.ok && res.result) {
    const a = res.result;
    D.ai = a; D.read = true; DIRTY = true;
    Object.assign(D.d, { sender: a.sender || '', sender_no: a.sender_no || '', sent_on: a.sent_on || '', doc_code: a.doc_code || '', to_whom: a.to_whom || '', title: a.title || '',
      kind: KINDS.includes(a.kind) ? a.kind : 'other', urgent: !!a.urgent, reply_needed: !!a.reply_needed || ['request', 'report'].includes(a.kind), body: a.text || '', due_on: a.due_on || '', signed_by: a.signed_by || '', contact: a.contact || '',
      summary: { kaa: a.summary?.kaa || '', uz: a.summary?.uz || '', en: a.summary?.en || '' },
      dates: (a.dates || []).map(x => ({ d: x.d, to: x.to || '', what: x.what })), refs: (a.refs || []).map(x => ({ no: x.no, date: x.date || '', action: x.action, what: x.what || '' })),
      tasks: (a.tasks || []).map(x => ({ text: x.text, who_slug: guessWho(x.who), who_text: guessWho(x.who) ? '' : x.who || '', due_on: x.due_on || '' })) });
    if (H.ai) H.ai.day_left = Math.max(0, (H.ai.day_left || 1) - 1);
    drawForm(); toast(t('ix_read_ok'));
    $('ixFormBox').scrollIntoView({ behavior: 'smooth', block: 'start' });
  } else {
    box.hidden = true; $('ixReadBar').hidden = false; btn.disabled = false;
    toast(t(status === 404 && !res?.reason ? 'ix_e_fn' : ({ 'day limit': 'ix_e_day', 'month limit': 'ix_e_month', busy: 'ix_e_busy', 'too big': 'ix_e_big', 'bad pages': 'ix_e_type', type: 'ix_e_type', 'not allowed': 'ix_e_rights', login: 'ix_e_login' }[res?.reason] || 'ix_e_ai')), 'err');
  }
}
// "director" → the director, when the staff list has exactly one person whose job says so; otherwise the words stay as a group
function guessWho(w) {
  const s = String(w || '').toLowerCase(); if (!s) return '';
  const want = /direktor orınbas|direktor o.?rinbos|deputy|заместител/.test(s) ? null : /direktor|director|директор/.test(s) ? /direktor|director|директор/ : /kadr|hr|кадр/.test(s) ? /kadr/ : null;
  if (!want) return '';
  const hit = H.staff.filter(p => want.test(String(p.job || '').toLowerCase()) && !/orınbas|o.?rinbos|zam/i.test(p.job || ''));
  return hit.length === 1 ? hit[0].slug : '';
}
function formHtml() {
  const d = DRAFT.d, A = !!DRAFT.ai;
  const aiM = (v) => A && v ? ' ix-ai' : '';
  const inp = (id, k, lab, o = {}) => `<label class="ix-f${aiM(d[k])}${o.wide ? ' ix-wide' : ''}" for="${id}"><span>${esc(t(lab))}${o.req ? ' <span class="ix-req">*</span>' : ''}</span>
      ${o.area ? `<textarea id="${id}" data-k="${k}" rows="${o.rows || 2}" maxlength="${o.max || 400}">${esc(d[k] || '')}</textarea>` : `<input id="${id}" data-k="${k}" type="${o.type || 'text'}" maxlength="${o.max || 300}" value="${esc(d[k] || '')}" ${o.req ? 'required' : ''}>`}</label>`;
  const staffOpts = (sel) => `<option value="">${esc(t('ix_who_pick'))}</option>${H.staff.map(p => `<option value="${esc(p.slug)}" ${p.slug === sel ? 'selected' : ''}>${esc(p.name)}${p.job ? ' · ' + esc(p.job) : ''}${p.account ? '' : ' ⚠'}</option>`).join('')}`;
  const dup = d.sender_no && H.letters.find(x => x.id !== DRAFT.id && (x.sender_no || '').replace(/\s/g, '') === d.sender_no.replace(/\s/g, '') && (!d.sent_on || !x.sent_on || x.sent_on === d.sent_on));
  return `<form id="ixForm" class="ix-form" novalidate>
    ${A ? `<p class="ix-note ok">${icon('star', 18)} <span>${esc(t('ix_read_ok'))}</span></p>` : ''}
    ${A && DRAFT.ai.unclear?.length ? `<div class="ix-note">${icon('alert', 18)} <div><b>${esc(t('ix_unclear'))}</b><ul>${DRAFT.ai.unclear.map(u => `<li>${esc(u)}</li>`).join('')}</ul></div></div>` : ''}
    ${dup ? `<p class="ix-note bad">${icon('alert', 18)} <span>${esc(t('ix_dup', { n: t('ix_reg', { n: regNo(dup) }) }))} <a href="#l${dup.id}">${esc(dup.title)}</a></span></p>` : ''}
    <section class="card ix-card"><h2>${esc(t('ix_sender'))}</h2>
      <div class="ix-grid">
        ${inp('fSender', 'sender', 'ix_sender', { req: true, wide: true })}
        ${inp('fNo', 'sender_no', 'ix_sender_no', { max: 80 })}
        ${inp('fSent', 'sent_on', 'ix_sent_on', { type: 'date' })}
        ${inp('fRec', 'received_on', 'ix_received', { type: 'date' })}
        ${inp('fTitle', 'title', 'ix_title_f', { req: true, wide: true, max: 400 })}
        <label class="ix-f${aiM(d.kind)}" for="fKind">${esc(t('ix_kind'))}<select id="fKind" data-k="kind">${KINDS.map(k => `<option value="${k}" ${d.kind === k ? 'selected' : ''}>${esc(t('ix_k_' + k))}</option>`).join('')}</select></label>
        ${inp('fDue', 'due_on', 'ix_due_on', { type: 'date' })}
        <label class="ix-check"><input type="checkbox" id="fUrg" data-k="urgent" ${d.urgent ? 'checked' : ''}> ${icon('alert', 15)} ${esc(t('ix_urgent'))}</label>
        <label class="ix-check ix-check-ok${A && d.reply_needed ? ' ix-ai' : ''}"><input type="checkbox" id="fRep" data-k="reply_needed" ${d.reply_needed ? 'checked' : ''}> ${icon('send', 15)} ${esc(t('ix_reply_toggle'))}</label>
      </div>
      <details class="ix-more" ${d.to_whom || d.signed_by || d.contact || d.doc_code ? 'open' : ''}><summary>${esc(t('ix_more'))}</summary><div class="ix-grid">
        ${inp('fTo', 'to_whom', 'ix_to_whom', { wide: true })}${inp('fSig', 'signed_by', 'ix_signed', { max: 200 })}${inp('fCon', 'contact', 'ix_contact', { max: 200 })}${inp('fCode', 'doc_code', 'ix_doc_code', { max: 80 })}
      </div></details>
    </section>
    <section class="card ix-card"><h2>${esc(t('ix_summary'))}</h2>
      <div class="ix-grid3">${['kaa', 'uz', 'en'].map(k => `<label class="ix-f${A && d.summary[k] ? ' ix-ai' : ''}" for="fS${k}">${k === 'kaa' ? 'Qaraqalpaqsha' : k === 'uz' ? 'O‘zbekcha' : 'English'}<textarea id="fS${k}" data-sum="${k}" rows="5" maxlength="2000">${esc(d.summary[k] || '')}</textarea></label>`).join('')}</div>
    </section>
    <section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_tasks'))}</h2><button type="button" class="btn ghost sm" data-add="tasks">${icon('plus', 15)} ${esc(t('ix_task_add'))}</button></div>
      <ol class="ix-ed-tasks">${d.tasks.map((k, i) => `<li class="ix-ed${A ? ' ix-ai' : ''}">
        <textarea data-t="${i}:text" rows="2" maxlength="600" aria-label="${esc(t('ix_task_text'))}" placeholder="${esc(t('ix_task_text'))}">${esc(k.text || '')}</textarea>
        <div class="ix-ed-row"><select data-t="${i}:who_slug" aria-label="${esc(t('ix_task_who'))}">${staffOpts(k.who_slug)}</select>
          <input data-t="${i}:who_text" maxlength="120" value="${esc(k.who_text || '')}" placeholder="${esc(t('ix_who_text'))}" aria-label="${esc(t('ix_who_text'))}" ${k.who_slug ? 'hidden' : ''}>
          <input type="date" data-t="${i}:due_on" value="${esc(k.due_on || '')}" aria-label="${esc(t('ix_due_on'))}">
          <button type="button" class="ix-x" data-del="tasks:${i}" aria-label="${esc(t('ix_remove'))}">${icon('trash', 15)}</button></div>
        ${k.who_slug && !H.staff.find(p => p.slug === k.who_slug)?.account ? `<small class="muted">⚠ ${esc(t('ix_no_acc'))}</small>` : ''}
        ${k.done_at ? `<small class="ix-ok">${icon('check', 13)} ${esc(t('ix_done_by', { w: k.done_by || '—', d: dts(k.done_at) }))}</small>` : ''}</li>`).join('')}</ol>
    </section>
    <section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_dates'))}</h2><button type="button" class="btn ghost sm" data-add="dates">${icon('plus', 15)} ${esc(t('ix_date_add'))}</button></div>
      <ul class="ix-ed-list">${d.dates.map((x, i) => `<li class="ix-ed-row${A ? ' ix-ai' : ''}"><input type="date" data-dt="${i}:d" value="${esc(x.d || '')}" aria-label="${esc(t('ix_dates'))}"><span class="muted">–</span><input type="date" data-dt="${i}:to" value="${esc(x.to || '')}" aria-label="${esc(t('ix_date_to'))}">
        <input data-dt="${i}:what" maxlength="300" value="${esc(x.what || '')}" placeholder="${esc(t('ix_date_what'))}" aria-label="${esc(t('ix_date_what'))}" class="ix-grow"><button type="button" class="ix-x" data-del="dates:${i}" aria-label="${esc(t('ix_remove'))}">${icon('trash', 15)}</button></li>`).join('')}</ul>
    </section>
    <section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_refs'))}</h2><button type="button" class="btn ghost sm" data-add="refs">${icon('plus', 15)} ${esc(t('ix_ref_add'))}</button></div>
      <ul class="ix-ed-list">${d.refs.map((x, i) => `<li class="ix-ed-row${A ? ' ix-ai' : ''}"><input data-rf="${i}:no" maxlength="80" value="${esc(x.no || '')}" placeholder="${esc(t('ix_ref_no'))}" aria-label="${esc(t('ix_ref_no'))}" class="ix-no-in">
        <select data-rf="${i}:action" aria-label="${esc(t('ix_link_how'))}"><option value="cancel" ${x.action === 'cancel' ? 'selected' : ''}>${esc(t('ix_ref_cancel'))}</option><option value="refer" ${x.action !== 'cancel' ? 'selected' : ''}>${esc(t('ix_ref_refer'))}</option></select>
        <input data-rf="${i}:what" maxlength="300" value="${esc(x.what || '')}" class="ix-grow" aria-label="${esc(t('ix_date_what'))}"><button type="button" class="ix-x" data-del="refs:${i}" aria-label="${esc(t('ix_remove'))}">${icon('trash', 15)}</button></li>`).join('')}</ul>
    </section>
    <details class="card ix-card ix-bodyc" ${d.body ? '' : ''}><summary><h2>${icon('file', 18)} ${esc(t('ix_body'))}</h2><small class="muted">${esc(t('ix_body_h'))}</small></summary>
      <textarea id="fBody" data-k="body" rows="14" maxlength="30000" class="ix-body-ed${A && d.body ? ' ix-aiarea' : ''}" aria-label="${esc(t('ix_body'))}">${esc(d.body || '')}</textarea></details>
    <section class="card ix-card">${inp('fNote', 'note', 'ix_note', { area: true, rows: 3, max: 2000, wide: true })}</section>
    <div class="ix-savebar"><small class="muted" id="ixPct" role="status"></small><a class="btn ghost" href="${DRAFT.back}" id="ixCancel">${esc(t('cancel'))}</a><button type="submit" class="btn ix-cta" id="ixSave">${icon('check', 17)} ${esc(t('ix_save'))}</button></div>
  </form>`;
}
// form → DRAFT.d (kept while lists are redrawn)
function collect() {
  const f = $('ixForm'), d = DRAFT.d; if (!f) return d;
  f.querySelectorAll('[data-k]').forEach(el => { d[el.dataset.k] = el.type === 'checkbox' ? el.checked : el.value; });
  f.querySelectorAll('[data-sum]').forEach(el => { d.summary[el.dataset.sum] = el.value; });
  f.querySelectorAll('[data-t]').forEach(el => { const [i, k] = el.dataset.t.split(':'); d.tasks[+i][k] = el.value; });
  f.querySelectorAll('[data-dt]').forEach(el => { const [i, k] = el.dataset.dt.split(':'); d.dates[+i][k] = el.value; });
  f.querySelectorAll('[data-rf]').forEach(el => { const [i, k] = el.dataset.rf.split(':'); d.refs[+i][k] = el.value; });
  return d;
}
function redrawForm() { collect(); const y = window.scrollY; $('ixFormBox').innerHTML = formHtml(); wireForm(); window.scrollTo(0, y); }
function wireForm() {
  const f = $('ixForm');
  f.addEventListener('input', (e) => { DIRTY = true; const l = e.target.closest('.ix-ai'); if (l) l.classList.remove('ix-ai'); });
  f.addEventListener('change', (e) => {
    DIRTY = true;
    if (e.target.matches('[data-t$=":who_slug"]')) redrawForm();
    if (e.target.id === 'fNo' || e.target.id === 'fSent') redrawForm();
    if (e.target.id === 'fKind' && ['request', 'report'].includes(e.target.value) && $('fRep')) $('fRep').checked = true;
  });
  f.querySelectorAll('[data-add]').forEach(b => { b.onclick = () => { collect(); const k = b.dataset.add; DRAFT.d[k].push(k === 'tasks' ? { text: '', who_slug: '', who_text: '', due_on: '' } : k === 'dates' ? { d: '', to: '', what: '' } : { no: '', action: 'refer', what: '' }); DIRTY = true; redrawForm(); const all = $('ixForm').querySelectorAll(k === 'tasks' ? '[data-t$=":text"]' : k === 'dates' ? '[data-dt$=":d"]' : '[data-rf$=":no"]'); all[all.length - 1]?.focus(); }; });
  f.querySelectorAll('[data-del]').forEach(b => { b.onclick = () => { collect(); const [k, i] = b.dataset.del.split(':'); DRAFT.d[k].splice(+i, 1); DIRTY = true; redrawForm(); }; });
  $('ixCancel').onclick = (e) => { if (DIRTY && !confirm(t('ix_leave_q'))) { e.preventDefault(); return; } DIRTY = false; };
  f.onsubmit = (e) => { e.preventDefault(); save(); };
}
async function save() {
  const D = DRAFT, d = collect(), btn = $('ixSave');
  if (!d.sender.trim()) { toast(t('ix_e_sender'), 'err'); return $('fSender').focus(); }
  if (!d.title.trim()) { toast(t('ix_e_title'), 'err'); return $('fTitle').focus(); }
  btn.disabled = true; btn.innerHTML = `${icon('clock', 17)} ${esc(t('ix_saving'))}`;
  const fresh = [];
  try {
    const neu = D.pages.filter(p => p.file && !p.saved);
    let n = 0;
    for (const p of neu) {
      const f = p.file.type.startsWith('image/') ? await compressImage(p.file, 2200, 0.85) : p.file;
      if (!/^(application\/pdf|image\/(jpeg|png|webp))$/.test(f.type) || f.size > 20 * 1048576) throw new Error(t('ix_e_type'));
      const up = await r2Upload(f, { purpose: 'orders', name: `kelgen-xat-${d.sender_no || 'x'}-${n + 1}.${f.type === 'application/pdf' ? 'pdf' : 'jpg'}`.replace(/[^\w.-]+/g, '-'),
        onPct: (x) => { $('ixPct').textContent = t('ix_up_pct', { p: Math.round(((n + x) / neu.length) * 100) }); } });
      p.saved = 'r2:' + up.id; fresh.push(up.id); n++;
    }
    $('ixPct').textContent = '';
    const payload = { ...d, id: D.id, files: D.pages.map(p => p.saved).filter(Boolean),
      tasks: d.tasks.filter(k => (k.text || '').trim()).map(k => ({ id: k.id || null, text: k.text, who_slug: k.who_slug || null, who_text: k.who_slug ? '' : k.who_text, due_on: k.due_on || null })),
      dates: d.dates.filter(x => x.d), refs: d.refs.filter(x => (x.no || '').trim()) };
    delete payload.links; delete payload.by; ['reply_no', 'reply_on', 'reply_note', 'reply_file'].forEach(k => delete payload[k]);
    const told = payload.tasks.some(k => k.who_slug && !d.tasks.find(x => x.id && x.id === k.id && x.told));
    const r = await call('ix_save', { p: payload });
    for (const p of D.removed) if (isR2(p)) filesApi({ action: 'delete', id: p.slice(3) }).catch(() => {});
    D.pages.forEach(p => { if (p.url) URL.revokeObjectURL(p.url); delete p.file; });
    DIRTY = false; toast(t(told ? 'ix_saved_told' : 'ix_saved'));
    location.hash = '#l' + r.id;
  } catch (x) {
    console.warn(x);
    for (const id of fresh) filesApi({ action: 'delete', id }).catch(() => {});
    D.pages.forEach(p => { if (p.saved && fresh.includes(p.saved.slice(3))) delete p.saved; });
    toast(errText(x), 'err'); btn.disabled = false; btn.innerHTML = `${icon('check', 17)} ${esc(t('ix_save'))}`; $('ixPct').textContent = '';
  }
}

/* ---------- part 2 (sql/180) ---------- */
const replyChip = (l) => !l.reply_needed ? '' : l.reply_on ? `<span class="ix-rep ok">${icon('send', 13)} ${esc(t('ix_replied', { d: dmy(l.reply_on) }))}</span>`
  : `<span class="ix-rep">${icon('send', 13)} ${esc(t('ix_reply_need'))}</span>`;
// orders: admins, and the director / HR specialist (ordRole of config.js, sql/107)
const canOrder = () => FEATURES.orders && (ME?.profile?.role === 'admin' || !!ordRole());
async function copyText(s) {
  try { await navigator.clipboard.writeText(s); toast(t('ix_copied')); }
  catch { const a = document.createElement('textarea'); a.value = s; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); toast(t('ix_copied')); }
}
// the full text, with the words searched for in the register marked
function highlightBody(body) {
  const box = $('ixBody'), q = F.q.trim(); box.textContent = '';
  if (!q) { box.textContent = body; return; }
  const low = body.toLowerCase(), ql = q.toLowerCase(); let i = 0, j;
  while ((j = low.indexOf(ql, i)) >= 0) { box.append(body.slice(i, j)); const m = document.createElement('mark'); m.textContent = body.slice(j, j + q.length); box.append(m); i = j + q.length; }
  box.append(body.slice(i));
  box.querySelector('mark')?.scrollIntoView?.({ block: 'center' });
}

/* the school's answer */
function replyCard(l) {
  const off = office();
  if (!off) return l.reply_needed ? `<section class="card ix-card ix-replyc"><div class="ix-card-h"><h2>${icon('send', 18)} ${esc(t('ix_reply_t'))}</h2>${replyChip(l)}</div></section>` : '';
  const R = l.reply_on;
  return `<section class="card ix-card ix-replyc${l.reply_needed && !R ? ' is-wait' : ''}${R ? ' is-done' : ''}" id="ixReply">
    <div class="ix-card-h"><h2>${icon('send', 18)} ${esc(t('ix_reply_t'))}</h2>
      <label class="ix-switch"><input type="checkbox" id="rpNeed" ${l.reply_needed ? 'checked' : ''}><span>${esc(t('ix_reply_toggle'))}</span></label></div>
    ${!l.reply_needed && !R ? '' : R ? `<div class="ix-replied"><span class="ix-replied-ic">${icon('check', 20)}</span><div>
        <b>${esc(t('ix_replied', { d: dmy(l.reply_on) }))}${l.reply_no ? ' · № ' + esc(l.reply_no) : ''}</b>${l.reply_note ? `<p>${esc(l.reply_note)}</p>` : ''}
        <div class="ix-acts">${l.reply_file ? `<button type="button" class="btn ghost sm" id="rpOpen">${icon('file', 15)} ${esc(t('ix_reply_open'))}</button>` : ''}
          <button type="button" class="btn ghost sm" id="rpEdit">${icon('edit', 15)} ${esc(t('ix_reply_edit'))}</button>
          <button type="button" class="btn ghost sm ix-red" id="rpClear">${icon('trash', 15)} ${esc(t('ix_reply_clear'))}</button></div></div></div>` : ''}
    <form id="rpForm" class="ix-grid ix-rpform" ${R || !l.reply_needed ? 'hidden' : ''} novalidate>
      <p class="muted ix-wide">${esc(t('ix_reply_h'))}</p>
      <label class="ix-f" for="rpNo"><span>${esc(t('ix_reply_no'))}</span><input id="rpNo" maxlength="80" value="${esc(l.reply_no || '')}"></label>
      <label class="ix-f" for="rpOn"><span>${esc(t('ix_reply_on'))} <span class="ix-req">*</span></span><input id="rpOn" type="date" max="${today()}" value="${esc(l.reply_on || today())}"></label>
      <label class="ix-f ix-wide" for="rpNote"><span>${esc(t('ix_reply_note'))}</span><textarea id="rpNote" rows="2" maxlength="1000">${esc(l.reply_note || '')}</textarea></label>
      <div class="ix-wide ix-acts"><label class="btn ghost ix-file">${icon('upload', 16)} <span id="rpFileL">${esc(t('ix_reply_file'))}</span><input type="file" id="rpFile" accept="application/pdf,image/jpeg,image/png,image/webp"></label>
        <button type="submit" class="btn ix-cta">${icon('check', 16)} ${esc(t('ix_reply_save'))}</button><small class="muted" id="rpPct" role="status"></small></div>
    </form></section>`;
}
function wireReply(l) {
  if (!$('ixReply')) return;
  const send = async (p, old) => { await call('ix_reply', { p_id: l.id, p }); if (old && old !== p.file) filesApi({ action: 'delete', id: old.slice(3) }).catch(() => {}); await refresh(l.id); };
  $('rpNeed').onchange = async (e) => { try { await send({ needed: e.target.checked, on: l.reply_on, no: l.reply_no, note: l.reply_note, file: l.reply_file }, null); } catch (x) { toast(errText(x), 'err'); e.target.checked = !e.target.checked; } };
  if ($('rpOpen')) $('rpOpen').onclick = async () => { const w = window.open('', '_blank'); try { const u = await signedUrl(l.reply_file); if (w) w.location = u; else location.href = u; } catch (e) { w?.close(); } };
  if ($('rpEdit')) $('rpEdit').onclick = () => { $('rpForm').hidden = false; $('rpEdit').closest('.ix-replied').hidden = true; $('rpNo').focus(); };
  if ($('rpClear')) busy($('rpClear'), async () => { if (!await ask(t('ix_reply_q'), { danger: true, ok: t('ix_reply_clear') })) return; await send({ needed: true, on: null }, l.reply_file); });
  if ($('rpFile')) $('rpFile').onchange = (e) => { const f = e.target.files[0]; $('rpFileL').textContent = f ? f.name : t('ix_reply_file'); };
  $('rpForm').onsubmit = async (e) => {
    e.preventDefault(); const b = $('rpForm').querySelector('[type=submit]'); if (b.disabled) return;
    if (!$('rpOn').value) return toast(t('ix_reply_e_on'), 'err');
    b.disabled = true; let up = null;
    try {
      let file = l.reply_file;
      const f0 = $('rpFile').files[0];
      if (f0) {
        const f = f0.type.startsWith('image/') ? await compressImage(f0, 2200, 0.85) : f0;
        if (!/^(application\/pdf|image\/(jpeg|png|webp))$/.test(f.type) || f.size > 20 * 1048576) throw new Error(t('ix_e_type'));
        up = await r2Upload(f, { purpose: 'orders', name: `juwap-${l.reg_no}-${l.year}.${f.type === 'application/pdf' ? 'pdf' : 'jpg'}`, onPct: (x) => { $('rpPct').textContent = Math.round(x * 100) + '%'; } });
        file = 'r2:' + up.id;
      }
      await send({ needed: true, on: $('rpOn').value, no: $('rpNo').value, note: $('rpNote').value, file }, f0 ? l.reply_file : null);
      toast(t('ix_saved'));
    } catch (x) { if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {}); toast(errText(x), 'err'); b.disabled = false; }
  };
}

/* announcement for Telegram: made here from the letter (no AI, nothing saved) */
const ANN = {
  kaa: { hi: { t: 'Húrmetli muǵallimler!', p: 'Húrmetli ata-analar!', b: 'Húrmetli muǵallimler hám ata-analar!' }, dates: 'Áhmiyetli sáneler:', tasks: 'Orınlaw ushın:', src: 'Tiykar', sign: 'Kegeyli rayonı qánigelestirilgen mektebi administraciyası' },
  uz: { hi: { t: 'Hurmatli ustozlar!', p: 'Hurmatli ota-onalar!', b: 'Hurmatli ustozlar va ota-onalar!' }, dates: 'Muhim sanalar:', tasks: 'Bajarish uchun:', src: 'Asos', sign: 'Kegeyli tumani ixtisoslashtirilgan maktabi ma’muriyati' },
};
function annText(l, who, lang) {
  const A = ANN[lang], sum = l.summary?.[lang] || l.summary?.uz || l.summary?.kaa || l.summary?.en || l.title;
  const dates = (l.dates || []).filter(d => daysTo(d.to || d.d) >= 0).map(d => `• ${dmy(d.d)}${d.to ? ' – ' + dmy(d.to) : ''}: ${d.what}`);
  const tasks = who === 't' ? l.tasks.filter(k => !k.done_at).map(k => `• ${k.text}${k.due_on ? ' (' + dmy(k.due_on) + ')' : ''}`) : [];
  return [`📢 ${A.hi[who]}`, '', sum, ...(dates.length ? ['', `📅 ${A.dates}`, ...dates] : []), ...(tasks.length ? ['', `✅ ${A.tasks}`, ...tasks] : []),
    '', `📄 ${A.src}: ${l.sender}${l.sent_on ? ', ' + dmy(l.sent_on) : ''}${l.sender_no ? ', № ' + l.sender_no : ''}`, '', A.sign].join('\n');
}
function annDlg(l) {
  let who = 'b', lang = LANG === 'uz' ? 'uz' : 'kaa';
  const d = document.createElement('dialog'); d.className = 'ix-dlg ix-dlg-wide';
  d.innerHTML = `<form novalidate><h2 class="ix-dlg-h">${icon('megaphone', 20)} ${esc(t('ix_ann_t'))}</h2>
    <div class="ix-dlg-row"><div class="ix-chips" role="group" aria-label="${esc(t('ix_ann_who'))}">${[['t', 'ix_ann_teach'], ['p', 'ix_ann_par'], ['b', 'ix_ann_both']].map(([k, lab]) => `<button type="button" data-who="${k}" aria-pressed="${k === who}">${esc(t(lab))}</button>`).join('')}</div>
      <div class="ix-chips" role="group" aria-label="${esc(t('ix_ann_lang'))}">${[['kaa', 'QQ'], ['uz', 'UZ']].map(([k, lab]) => `<button type="button" data-lg="${k}" aria-pressed="${k === lang}">${lab}</button>`).join('')}</div></div>
    <p class="muted ix-small-l">${esc(t('ix_ann_h'))}</p>
    <textarea id="annT" rows="14" class="ix-ann-t"></textarea>
    <div class="ix-acts ix-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="button" class="btn ghost" id="annCopy">${icon('paste', 16)} ${esc(t('ix_copy'))}</button>
      <a class="btn ix-cta" id="annTg" target="_blank" rel="noopener">${icon('send', 16)} ${esc(t('ix_ann_share'))}</a></div></form>`;
  document.body.appendChild(d); d.showModal();
  const ta = d.querySelector('#annT'), tg = d.querySelector('#annTg');
  const draw = () => { ta.value = annText(l, who, lang); link(); d.querySelectorAll('[data-who]').forEach(b => b.setAttribute('aria-pressed', b.dataset.who === who)); d.querySelectorAll('[data-lg]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lg === lang)); };
  const link = () => { tg.href = 'https://t.me/share/url?url=' + encodeURIComponent('https://kegeyliqm.uz') + '&text=' + encodeURIComponent(ta.value); };
  d.querySelectorAll('[data-who]').forEach(b => { b.onclick = () => { who = b.dataset.who; draw(); }; });
  d.querySelectorAll('[data-lg]').forEach(b => { b.onclick = () => { lang = b.dataset.lg; draw(); }; });
  ta.oninput = link;
  d.querySelector('#annCopy').onclick = () => copyText(ta.value);
  const end = () => { d.close(); d.remove(); };
  d.querySelector('[data-x]').onclick = end; d.addEventListener('cancel', end);
  draw();
}

/* "Make an order": the letter's words go to a new draft on the Orders page (always Karakalpak there) */
function makeOrder(l) {
  const no = l.sender_no ? '№ ' + l.sender_no : t('ix_reg', { n: regNo(l) });
  const pts = l.tasks.filter(k => !k.done_at).map(k => [k.text.replace(/[.\s]+$/, '') + '.', k.who_name || k.who_text ? `Juwapker: ${k.who_name || k.who_text}.` : '', k.due_on ? `Múddeti: ${dmy(k.due_on)}.` : ''].filter(Boolean).join(' '));
  const seed = { kind: 'general', id: l.id, no,
    title: `«${l.title}» xatın orınlaw haqqında`,
    intro: `${l.sender} tárepinen jiberilgen${l.sent_on ? ' ' + dmy(l.sent_on) + ' kúngi' : ''}${l.sender_no ? ' № ' + l.sender_no : ''} xat tiykarında`,
    points: pts, basis: `${l.sender}${l.sent_on ? ', ' + dmy(l.sent_on) : ''}${l.sender_no ? ', № ' + l.sender_no : ''} xat.` };
  try { sessionStorage.setItem('kq-ix-order', JSON.stringify(seed)); } catch { /* the page opens with the empty draft */ }
  location.href = 'orders.html#new-general';
}

/* monthly report (office), made from the register the page already has */
function viewReport(m) {
  const months = [...new Set([today().slice(0, 7), ...H.letters.map(l => l.received_on.slice(0, 7)), ...H.letters.flatMap(l => l.tasks.map(k => (k.due_on || '').slice(0, 7)))].filter(Boolean))].sort().reverse();
  const MON = { kaa: 'Yanvar Fevral Mart Aprel May Iyun Iyul Avgust Sentyabr Oktyabr Noyabr Dekabr', uz: 'Yanvar Fevral Mart Aprel May Iyun Iyul Avgust Sentabr Oktabr Noyabr Dekabr',
    en: 'January February March April May June July August September October November December', ru: 'Январь Февраль Март Апрель Май Июнь Июль Август Сентябрь Октябрь Ноябрь Декабрь' }[LANG] || '';
  const mName = (x) => `${(MON.split(' ')[+x.slice(5, 7) - 1]) || x.slice(5, 7)} ${x.slice(0, 4)}`;
  const inM = H.letters.filter(l => l.received_on.startsWith(m));
  const closed = inM.filter(l => l.status === 'done').length;
  const tasks = H.letters.flatMap(l => l.tasks.map(k => ({ ...k, l }))).filter(k => (k.due_on || '').startsWith(m));
  const dday = (x) => (x ? TODAY_TZ(x) : null);
  const state = (k) => k.done_at ? (dday(k.done_at) <= k.due_on ? 'ontime' : 'late') : k.due_on < today() ? 'overdue' : 'waiting';
  const cnt = { ontime: 0, late: 0, overdue: 0, waiting: 0 }; tasks.forEach(k => cnt[state(k)]++);
  const finished = cnt.ontime + cnt.late + cnt.overdue, rate = finished ? Math.round(cnt.ontime / finished * 100) : null;
  const group = (arr, f) => Object.entries(arr.reduce((a, x) => { const k = f(x); a[k] = (a[k] || 0) + 1; return a; }, {})).sort((a, b) => b[1] - a[1]);
  const bars = (rows) => { const max = Math.max(1, ...rows.map(r => r[1])); return `<ul class="ix-bars">${rows.map(([k, n]) => `<li><span>${esc(k)}</span><i style="--w:${Math.round(n / max * 100)}%"></i><b>${n}</b></li>`).join('')}</ul>`; };
  const people = Object.values(tasks.reduce((a, k) => { const w = k.who_name || k.who_text || t('ix_nobody'); (a[w] ||= { w, ontime: 0, late: 0, overdue: 0, waiting: 0 })[state(k)]++; return a; }, {})).sort((a, b) => (b.overdue + b.late) - (a.overdue + a.late) || a.w.localeCompare(b.w));
  const bad = tasks.filter(k => ['late', 'overdue'].includes(state(k))).sort((a, b) => a.due_on.localeCompare(b.due_on));
  const rep = inM.filter(l => l.reply_needed), repd = rep.filter(l => l.reply_on).length;
  const ring = rate == null ? '' : `<div class="ix-ring" style="--p:${rate}"><b>${rate}%</b><small>${esc(t('ix_rep_rate'))}</small></div>`;
  $('view').innerHTML = `${back()}<div class="ix-head ix-rephead"><div><h1>${icon('chart', 26)} ${esc(t('ix_report'))}</h1><p class="muted ix-print-only">${esc(t('ix_rep_title', { m: mName(m) }))}</p></div>
      <div class="ix-acts ix-noprint"><select id="repM" aria-label="${esc(t('ix_rep_month'))}">${months.map(x => `<option value="${x}" ${x === m ? 'selected' : ''}>${esc(mName(x))}</option>`).join('')}</select>
        <button type="button" class="btn ghost" id="repCsv">${icon('download', 16)} CSV</button><button type="button" class="btn ix-cta" id="repPrint">${icon('file', 16)} ${esc(t('ix_print'))}</button></div></div>
    ${!inM.length && !tasks.length ? `<div class="card">${emptyState('chart', t('ix_rep_none'))}</div>` : `
    <div class="ix-tiles ix-reptiles">
      <div class="ix-tile"><span class="ix-tile-ic">${icon('inbox', 20)}</span><b>${inM.length}</b><small>${esc(t('ix_rep_in'))}</small></div>
      <div class="ix-tile ix-t-tasks"><span class="ix-tile-ic">${icon('check', 20)}</span><b>${closed}</b><small>${esc(t('ix_rep_closed'))}</small></div>
      <div class="ix-tile ix-t-week"><span class="ix-tile-ic">${icon('clock', 20)}</span><b>${inM.length - closed}</b><small>${esc(t('ix_rep_open'))}</small></div>
      <div class="ix-tile"><span class="ix-tile-ic">${icon('send', 20)}</span><b>${repd}/${rep.length}</b><small>${esc(t('ix_rep_reply'))}</small></div></div>
    <div class="ix-cols ix-repcols"><div class="ix-main">
      <section class="card ix-card"><div class="ix-card-h"><h2>${esc(t('ix_rep_tasks'))}</h2><small class="muted">${tasks.length}</small></div>
        <div class="ix-repsum">${ring}<ul class="ix-legend">${['ontime', 'late', 'overdue', 'waiting'].map(k => `<li class="ix-lg-${k}"><i></i>${esc(t('ix_rep_' + k))}<b>${cnt[k]}</b></li>`).join('')}</ul></div>
        ${tasks.length ? `<div class="ix-stack" role="img" aria-label="${esc(t('ix_rep_tasks'))}">${['ontime', 'late', 'overdue', 'waiting'].map(k => cnt[k] ? `<i class="ix-lg-${k}" style="flex:${cnt[k]}"></i>` : '').join('')}</div>` : ''}</section>
      ${people.length ? `<section class="card ix-card"><h2>${esc(t('ix_rep_people'))}</h2><div class="ix-tablewrap"><table class="ix-table no-cards"><thead><tr><th></th>${['ontime', 'late', 'overdue', 'waiting'].map(k => `<th><i class="ix-dot ix-lg-${k}"></i>${esc(t('ix_rep_' + k))}</th>`).join('')}</tr></thead>
        <tbody>${people.map(p => `<tr><th>${esc(p.w)}</th>${['ontime', 'late', 'overdue', 'waiting'].map(k => `<td class="${p[k] && (k === 'late' || k === 'overdue') ? 'ix-bad' : ''}">${p[k] || '·'}</td>`).join('')}</tr>`).join('')}</tbody></table></div></section>` : ''}
      ${bad.length ? `<section class="card ix-card"><h2>${esc(t('ix_rep_late_list'))}</h2><ol class="ix-badlist">${bad.map(k => `<li><a href="#l${k.l.id}"><b>${esc(k.text)}</b><small>${esc(k.who_name || k.who_text || t('ix_nobody'))} · ${esc(nameNo(k.l))}</small></a><span class="ix-due late">${icon('clock', 14)} ${esc(dmy(k.due_on))}</span>${k.done_at ? `<small class="muted">${esc(t('ix_done_by', { w: k.done_by || '—', d: dts(k.done_at) }))}</small>` : ''}</li>`).join('')}</ol></section>` : ''}
    </div><aside class="ix-side">
      ${inM.length ? `<section class="card ix-card"><h2>${esc(t('ix_rep_from'))}</h2>${bars(group(inM, l => l.sender))}</section>
      <section class="card ix-card"><h2>${esc(t('ix_rep_kind'))}</h2>${bars(group(inM, l => t('ix_k_' + l.kind)))}</section>` : ''}
      ${rep.length ? `<section class="card ix-card"><h2>${esc(t('ix_rep_reply'))}</h2><p>${esc(t('ix_rep_reply_n', { a: repd, b: rep.length }))}</p><ul class="ix-mini">${rep.map(l => `<li><a href="#l${l.id}">${esc(nameNo(l))}</a> ${replyChip(l)}</li>`).join('')}</ul></section>` : ''}
    </aside></div>`}`;
  $('repM').onchange = (e) => { location.hash = '#report-' + e.target.value; };
  $('repPrint').onclick = () => window.print();
  $('repCsv').onclick = () => {
    const q = (x) => { const s = String(x ?? ''); return /[;"\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
    const rows = [[t('ix_task_text'), t('ix_task_who'), t('ix_due_on'), t('ix_status'), t('ix_sender_no')].join(';'),
      ...tasks.map(k => [k.text, k.who_name || k.who_text || '', dmy(k.due_on), t('ix_rep_' + state(k)), nameNo(k.l)].map(q).join(';'))];
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + rows.join('\r\n')], { type: 'text/csv;charset=utf-8' })); a.download = `kelgen-xatlar-esabat-${m}.csv`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
}
// a timestamp → its Tashkent calendar day (YYYY-MM-DD)
function TODAY_TZ(ts) { return new Date(new Date(ts).getTime() + 5 * 3600e3).toISOString().slice(0, 10); }
