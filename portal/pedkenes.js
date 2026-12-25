// Pedagogical council (pedkenes.html, sql/94). Labels in pedkenes-i18n.js (prefix pk_; PKM = words of the minutes), styles pk-.
// Managers (admins, the director, the secretary) prepare a meeting, mark attendance, write decisions and print the minutes.
// Other staff read announced and finished meetings. All rules live in the database; the page only mirrors them.
// Views: #  list · #m<id> one meeting · #b<id> minutes · #members
const $ = (id) => document.getElementById(id);
let ME = null, HOME = null, M = null, FIND = '', RUN = 0;
const need = (total, kind) => Math.ceil(total * (kind === 'extra' ? 1 : 2) / 3);   // same as pk_need() in sql/94
const dmy = (d) => String(d || '').slice(0, 10).split('-').reverse().join('.');
const shift = (d, n) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const yesOf = (q, present) => Math.max(0, present - q.votes_no - q.votes_abs);
const resultOf = (q, m) => (!q.vote ? 'none' : m.present < m.need || !m.total ? 'noq' : yesOf(q, m.present) > m.present / 2 ? 'ok' : 'no');
const editable = () => HOME.manage && M && M.status !== 'closed';

function errText(e) {
  const m = String(e?.message || e || '');
  if (/pk_meetings_year_id_no_key|duplicate key/.test(m)) return t('pk_e_no');
  const hit = [['no rights', 'rights'], ['not found', 'found'], ['closed', 'closed'], ['agenda', 'agenda'], ['past', 'past'], ['future', 'future'],
    ['quorum', 'quorum'], ['votes', 'votes'], ['decision', 'decision'], ['date', 'date'], ['announced', 'closed']].find(([k]) => m.includes('pk: ' + k));
  return hit ? t('pk_e_' + hit[1]) : niceError(e);
}
async function call(fn, args) { const { data, error } = await sb.rpc(fn, args); if (error) throw error; return data; }

/* ---------- saving by itself: changes wait 0.7 s, go one after another, and are kept until the database has them ---------- */
const SAVE = (() => {
  let pend = new Map(), timer = null, chain = Promise.resolve(), busy = 0, failed = false;
  const show = () => { const el = $('pkSave'); if (!el) return;
    el.className = 'pk-save' + (failed ? ' bad' : '');
    el.innerHTML = failed ? `${esc(t('pk_unsaved'))} <button type="button" class="btn ghost sm" id="pkRetry">${esc(t('pk_retry'))}</button>` : esc(t(busy || pend.size ? 'pk_saving' : 'pk_saved'));
    const r = $('pkRetry'); if (r) r.onclick = () => flush(); };
  const put = (key, run, patch, now) => {
    const old = pend.get(key);
    pend.set(key, { run, patch: { ...(old?.patch || {}), ...patch } });
    clearTimeout(timer); timer = setTimeout(() => flush(), now ? 0 : 700); show();
  };
  function flush() {
    clearTimeout(timer);
    const work = [...pend]; pend = new Map();
    if (work.length) {
      busy++; failed = false; show();
      chain = chain.then(async () => {
        for (const [key, w] of work) {
          try { await w.run(w.patch); }
          catch (e) {
            const refused = /pk: |duplicate key|violates|invalid input/.test(String(e?.message || ''));   // the database said no: trying again will not help
            if (!refused) { const newer = pend.get(key); pend.set(key, { run: w.run, patch: { ...w.patch, ...(newer?.patch || {}) } }); }
            failed = true; toast(errText(e), 'err');
          }
        }
        busy--; show();
      });
    }
    return chain.then(() => !failed);
  }
  window.addEventListener('beforeunload', (e) => { if (busy || pend.size) { flush(); e.preventDefault(); } });
  return { put, flush, show, reset: () => { failed = false; } };
})();
const saveM = (patch, now) => { const id = M.id; Object.assign(M, patch); SAVE.put('m' + id, (p) => call('pk_save_meeting', { p_id: id, p }), patch, now); };
const saveI = (q, patch, now) => { const id = M.id; Object.assign(q, patch); SAVE.put('i' + q.id, (p) => call('pk_save_item', { p_meeting: id, p_id: q.id, p }), patch, now); };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile) || !requireFeature('pedkenes')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('pk_title', ME.profile);
  window.addEventListener('hashchange', async () => { await SAVE.flush(); SAVE.reset(); route(); window.scrollTo(0, 0); });
  route();
})();

async function route() {
  const run = ++RUN, [, kind, id] = location.hash.match(/^#([mb])(\d+)$/) || [];   // a slow answer never draws over a page opened after it
  try {
    const home = await call('pk_home'); if (run !== RUN) return;
    HOME = home;
    if (kind) { const m = await call('pk_get', { p_id: +id }); if (run !== RUN) return; M = m; FIND = ''; return kind === 'b' ? viewMinutes() : viewMeeting(); }
    M = null;
    if (location.hash === '#members' && HOME.manage) return viewMembers();
    viewList();
  } catch (e) {
    if (run !== RUN) return;
    $('view').innerHTML = `<div class="card">${emptyState('alert', errText(e))}<p class="pk-center"><a class="btn ghost" href="#">${esc(t('pk_all'))}</a></p></div>`;
  }
}
const badge = (st) => `<span class="pk-badge pk-${st}">${esc(t('pk_st_' + st))}</span>`;
const secNote = () => (HOME.manage && HOME.secretary && !HOME.secretary.account ? `<p class="pk-note">${esc(t('pk_sec_noacc', { x: HOME.secretary.name }))}</p>` : '');

/* ---------- list ---------- */
function viewList() {
  const years = [...new Set(HOME.meetings.map(m => m.year))];
  $('view').innerHTML = `<div class="pk-head"><div><h1>${esc(t('pk_title'))}</h1><p class="muted">${esc(t('pk_sub'))}</p></div>
    ${HOME.manage ? `<div class="pk-acts"><a class="btn ghost" href="#members">${icon('users', 17)} ${esc(t('pk_members'))}</a><button type="button" class="btn" id="pkNew">${icon('plus', 17)} ${esc(t('pk_new'))}</button></div>` : ''}</div>
    ${secNote()}
    ${years.length ? years.map(y => `<h2 class="pk-year">${esc(y.replace('-', '–'))}</h2><div class="card pk-list">${HOME.meetings.filter(m => m.year === y).map(m => `
      <a class="pk-row" href="#m${m.id}"><span class="pk-num">№ ${m.no}</span>
        <span class="pk-row-t"><b>${esc(fmtDate(m.held_on))}, ${esc(m.held_at)}</b><small>${esc([t('pk_' + m.kind), m.place, t('pk_items_n', { n: m.items })].filter(Boolean).join(' · '))}</small></span>
        ${badge(m.status)}</a>`).join('')}</div>`).join('')
      : `<div class="card">${emptyState('megaphone', t(HOME.manage ? 'pk_empty_m' : 'pk_empty_s'))}</div>`}`;
  if ($('pkNew')) $('pkNew').onclick = newDlg;
}

function newDlg() {
  const day = localDay(8), yr = (d) => { const [y, m] = d.split('-').map(Number); return m >= 8 ? `${y}-${y + 1}` : `${y - 1}-${y}`; };
  const next = (d) => Math.max(0, ...HOME.meetings.filter(m => m.year === yr(d)).map(m => m.no)) + 1;
  const d = document.createElement('dialog');
  d.className = 'pk-dlg';
  d.innerHTML = `<form method="dialog" novalidate><h2>${esc(t('pk_new'))}</h2>
    <div class="pk-grid">
      <div><label for="nKind">${esc(t('pk_kind'))}</label><select id="nKind"><option value="regular">${esc(t('pk_regular'))}</option><option value="extra">${esc(t('pk_extra'))}</option></select></div>
      <div><label for="nNo">${esc(t('pk_no'))}</label><input id="nNo" type="number" min="1" max="99" inputmode="numeric" value="${next(day)}"></div>
      <div><label for="nDay">${esc(t('pk_date'))}</label><input id="nDay" type="date" value="${day}"></div>
      <div><label for="nAt">${esc(t('pk_time'))}</label><input id="nAt" type="time" value="15:00"></div>
    </div>
    <label for="nPlace">${esc(t('pk_place'))}</label><input id="nPlace" maxlength="200">
    <p class="muted pk-small">${esc(t('pk_no_help'))}</p>
    <p class="pk-err" role="alert" hidden></p>
    <div class="pk-acts pk-end"><button type="button" class="btn ghost" id="nX">${esc(t('cancel'))}</button><button type="submit" class="btn">${esc(t('pk_create'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal();
  const q = (s) => d.querySelector(s); let touched = false;
  q('#nNo').oninput = () => { touched = true; };
  q('#nDay').onchange = () => { if (!touched && q('#nDay').value) q('#nNo').value = next(q('#nDay').value); };
  q('#nX').onclick = () => d.close(); d.addEventListener('close', () => d.remove());
  q('form').onsubmit = async (e) => {
    e.preventDefault(); const b = q('button[type=submit]'); b.disabled = true;
    try {
      const id = await call('pk_save_meeting', { p_id: null, p: { kind: q('#nKind').value, no: +q('#nNo').value || null, held_on: q('#nDay').value || null, held_at: q('#nAt').value || null, place: q('#nPlace').value } });
      d.close(); location.hash = '#m' + id;
    } catch (x) { b.disabled = false; const p = q('.pk-err'); p.textContent = errText(x); p.hidden = false; }
  };
}

/* ---------- one meeting ---------- */
function viewMeeting() {
  const head = `<a class="pk-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('pk_all'))}</a>
    <div class="pk-head"><div><h1>${esc(t('pk_meeting_n', { n: M.no }))} ${badge(M.status)}</h1>
      <p class="muted" id="pkWhen">${esc(whenText())}</p></div>
      ${HOME.manage ? `<div class="pk-acts">${editable() ? '<span class="pk-save" id="pkSave" role="status"></span>' : ''}<a class="btn" href="#b${M.id}">${icon('file', 17)} ${esc(t('pk_minutes'))}</a></div>` : ''}</div>`;
  if (!editable()) return viewRead(head);
  $('view').innerHTML = `${head}${secNote()}
    <section class="card pk-card"><div class="pk-grid pk-grid4">
      <div><label for="mKind">${esc(t('pk_kind'))}</label><select id="mKind" data-m="kind">${['regular', 'extra'].map(k => `<option value="${k}"${M.kind === k ? ' selected' : ''}>${esc(t('pk_' + k))}</option>`).join('')}</select></div>
      <div><label for="mNo">${esc(t('pk_no'))}</label><input id="mNo" data-m="no" type="number" min="1" max="99" inputmode="numeric" value="${M.no}"></div>
      <div><label for="mDay">${esc(t('pk_date'))}</label><input id="mDay" data-m="held_on" type="date" value="${esc(M.held_on)}"></div>
      <div><label for="mAt">${esc(t('pk_time'))}</label><input id="mAt" data-m="held_at" type="time" value="${esc(M.held_at)}"></div></div>
      <div class="pk-grid"><div><label for="mPlace">${esc(t('pk_place'))}</label><input id="mPlace" data-m="place" maxlength="200" value="${esc(M.place)}"></div>
      <div><label for="mGuests">${esc(t('pk_guests'))}</label><input id="mGuests" data-m="guests" maxlength="1000" placeholder="${esc(t('pk_guests_ph'))}" value="${esc(M.guests)}"></div>
      <div><label for="mChair">${esc(t('pk_chair'))}</label><input id="mChair" data-m="chair" maxlength="120" value="${esc(M.chair)}"></div>
      <div><label for="mSec">${esc(t('pk_secretary'))}</label><input id="mSec" data-m="secretary" maxlength="120" value="${esc(M.secretary)}"></div></div>
      <div class="pk-notice" id="pkNotice"></div></section>
    <div class="pk-cols"><section class="pk-main"><h2>${esc(t('pk_agenda'))}</h2><div id="pkItems"></div>
        <button type="button" class="btn ghost" id="pkAdd">${icon('plus', 17)} ${esc(t('pk_add'))}</button></section>
      <section class="card pk-card pk-att"><h2>${esc(t('pk_att'))}</h2><div id="pkQ"></div>
        <div class="pk-acts"><button type="button" class="btn ghost sm" id="pkAll">${esc(t('pk_allin'))}</button><button type="button" class="btn ghost sm" id="pkNone">${esc(t('pk_clear'))}</button></div>
        <input id="pkFind" type="search" aria-label="${esc(t('pk_find'))}" placeholder="${esc(t('pk_find'))}"><div id="pkPeople"></div></section></div>
    <div class="pk-foot"><button type="button" class="btn" id="pkClose">${icon('check', 17)} ${esc(t('pk_close'))}</button>
      ${M.status === 'draft' ? `<button type="button" class="btn danger" id="pkDel">${icon('trash', 17)} ${esc(t('pk_del'))}</button>` : ''}</div>`;
  SAVE.show(); drawNotice(); drawItems(); drawAtt();
  $('view').querySelectorAll('[data-m]').forEach(el => {
    const k = el.dataset.m;
    const go = () => {
      let v = el.value; if (k === 'no') { v = parseInt(v, 10); if (!(v >= 1 && v <= 99)) return; }
      if ((k === 'held_on' || k === 'held_at') && !v) return;
      if (M[k] === v) return;
      saveM({ [k]: v }, el.tagName === 'SELECT');
      M.need = need(M.total, M.kind); $('pkWhen').textContent = whenText(); drawNotice();
      if (k === 'kind') { drawQ(); refreshVotes(); }
    };
    el.addEventListener(el.type === 'text' ? 'input' : 'change', go);
  });
  $('pkAdd').onclick = async () => { try { const id = await call('pk_save_item', { p_meeting: M.id, p_id: null, p: {} });
    M.items.push({ id, pos: M.items.length + 1, title: '', vote: true, votes_no: 0, votes_abs: 0, private: false }); drawItems(); $('iT' + id).focus(); } catch (e) { toast(errText(e), 'err'); } };
  $('pkAll').onclick = () => markAll(true);
  $('pkNone').onclick = async () => { if (!M.present || await ask(t('pk_clear_q'), { danger: true })) markAll(false); };
  $('pkFind').oninput = (e) => { FIND = norm(e.target.value); drawPeople(); };
  $('pkClose').onclick = async () => {
    if (!await SAVE.flush()) return;
    if (!await ask(t('pk_close_q'), { danger: false, ok: t('pk_close') })) return;
    try { await call('pk_close', { p_id: M.id }); location.hash = '#b' + M.id; } catch (e) { toast(errText(e), 'err'); }
  };
  if ($('pkDel')) $('pkDel').onclick = async () => { if (!await ask(t('pk_del_q'), { danger: true })) return; await SAVE.flush();
    try { await call('pk_delete', { p_id: M.id }); location.hash = ''; } catch (e) { toast(errText(e), 'err'); } };
}
const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ‘’ʻʼ'`]/g, '').replace(/ı/g, 'i').toLowerCase().trim();
const whenText = () => [fmtDate(M.held_on), M.held_at, M.place, t('pk_' + M.kind)].filter(Boolean).join(' · ');

function drawNotice() {
  const by = shift(M.held_on, -7), sent = M.notice_at;
  const text = sent ? t('pk_sent', { d: fmtDateTime(sent) }) : by >= localDay() ? t('pk_by', { d: dmy(by) }) : t('pk_late');
  $('pkNotice').classList.toggle('ok', !!sent);
  $('pkNotice').innerHTML = `<p>${esc(text)}</p><div class="pk-acts"><button type="button" class="btn ghost sm" id="pkCopy">${icon('paste', 15)} ${esc(t('pk_copy'))}</button>
    <button type="button" class="btn sm" id="pkSend">${icon('send', 15)} ${esc(t(sent ? 'pk_resend' : 'pk_send'))}</button></div>`;
  $('pkCopy').onclick = async () => { try { await navigator.clipboard.writeText(noticeText()); toast(t('pk_copied')); } catch { toast(t('something_wrong'), 'err'); } };
  $('pkSend').onclick = async () => {
    if (!await SAVE.flush()) return;
    if (!await ask(t('pk_send_q'), { danger: false, ok: t('pk_send') })) return;
    try { const n = await call('pk_announce', { p_id: M.id }); toast(t('pk_sent_n', { n })); M = await call('pk_get', { p_id: M.id }); viewMeeting(); } catch (e) { toast(errText(e), 'err'); }
  };
}
// text for the teachers' Telegram group; private items are left out
function noticeText() {
  const W = PKM[mLang()], open = M.items.filter(q => q.title && !q.private);
  return fill(W.notice, { d: dmy(M.held_on), t: M.held_at, p: M.place ? ', ' + M.place : '' }) + (open.length ? `\n\n${W.agenda}\n` + open.map((q, i) => `${i + 1}. ${q.title}`).join('\n') : '');
}

function drawItems() {
  $('pkItems').innerHTML = M.items.map((q, i) => {
    const area = (k, key, label, ph, max) => `<div><label for="i${k}${q.id}">${esc(label)}</label><textarea id="i${k}${q.id}" data-f="${key}" rows="2" maxlength="${max}" placeholder="${esc(ph)}">${esc(q[key])}</textarea></div>`;
    const count = (key, label) => `<div class="pk-cnt"><span>${esc(label)}</span><div><button type="button" data-v="${key}" data-by="-1" aria-label="${esc(t('pk_less', { x: label }))}">−</button><b data-n="${key}">${q[key]}</b><button type="button" data-v="${key}" data-by="1" aria-label="${esc(t('pk_more', { x: label }))}">+</button></div></div>`;
    return `<article class="card pk-card pk-item" data-id="${q.id}">
      <div class="pk-item-h"><b>${i + 1}</b><span class="pk-res"></span><span class="pk-tools">
        <button type="button" class="iconbtn" data-a="up" aria-label="${esc(t('pk_up'))}" title="${esc(t('pk_up'))}"${i ? '' : ' disabled'}>${icon('up', 17)}</button>
        <button type="button" class="iconbtn" data-a="down" aria-label="${esc(t('pk_down'))}" title="${esc(t('pk_down'))}"${i < M.items.length - 1 ? '' : ' disabled'}>${icon('down', 17)}</button>
        <button type="button" class="iconbtn" data-a="del" aria-label="${esc(t('pk_del_i'))}" title="${esc(t('pk_del_i'))}">${icon('trash', 17)}</button></span></div>
      <div class="pk-grid"><div><label for="iT${q.id}">${esc(t('pk_title_i'))}</label><input id="iT${q.id}" data-f="title" maxlength="300" value="${esc(q.title)}"></div>
        <div><label for="iS${q.id}">${esc(t('pk_speaker'))}</label><input id="iS${q.id}" data-f="speaker" maxlength="200" list="pkNames" value="${esc(q.speaker)}"></div></div>
      <div class="pk-grid">${area('H', 'heard', t('pk_heard'), t('pk_heard_ph'), 5000)}${area('P', 'spoke', t('pk_spoke'), t('pk_spoke_ph'), 5000)}</div>
      ${area('D', 'decision', t('pk_decision'), '', 3000)}
      <div class="pk-grid"><div><label for="iR${q.id}">${esc(t('pk_resp'))}</label><input id="iR${q.id}" data-f="resp" maxlength="300" list="pkNames" value="${esc(q.resp)}"></div>
        <div><label for="iU${q.id}">${esc(t('pk_due'))}</label><input id="iU${q.id}" data-f="due_on" type="date" value="${esc(q.due_on)}"></div></div>
      <div class="pk-votes"${q.vote ? '' : ' hidden'}><div class="pk-cnt"><span>${esc(t('pk_yes'))}</span><b class="pk-yes"></b></div>${count('votes_no', t('pk_against'))}${count('votes_abs', t('pk_abs'))}</div>
      <div class="pk-checks"><label><input type="checkbox" data-c="vote"${q.vote ? ' checked' : ''}> ${esc(t('pk_vote'))}</label>
        <label><input type="checkbox" data-c="private"${q.private ? ' checked' : ''}> ${esc(t('pk_private'))}</label></div></article>`;
  }).join('') + `<datalist id="pkNames">${(HOME.people || []).map(p => `<option value="${esc(p.name)}">`).join('')}</datalist>`;
  $('pkItems').querySelectorAll('.pk-item').forEach(el => {
    const q = M.items.find(x => x.id === +el.dataset.id);
    el.querySelectorAll('[data-f]').forEach(x => x.addEventListener(x.type === 'date' ? 'change' : 'input', () => saveI(q, { [x.dataset.f]: x.value })));
    el.querySelectorAll('[data-c]').forEach(x => { x.onchange = () => { saveI(q, { [x.dataset.c]: x.checked }, true); el.querySelector('.pk-votes').hidden = !q.vote; refreshVotes(); }; });
    el.querySelectorAll('[data-v]').forEach(b => { b.onclick = () => { const k = b.dataset.v, v = q[k] + +b.dataset.by, other = k === 'votes_no' ? q.votes_abs : q.votes_no;
      if (v < 0 || (+b.dataset.by > 0 && v + other > M.present)) return; saveI(q, { [k]: v }); refreshVotes(); }; });
    el.querySelectorAll('[data-a]').forEach(b => { b.onclick = async () => {
      const a = b.dataset.a;
      if (a === 'del' && (q.title || q.decision || q.heard || q.spoke) && !await ask(t('pk_del_iq'), { danger: true })) return;
      if (!await SAVE.flush()) return;
      try {
        if (a === 'del') { await call('pk_del_item', { p_meeting: M.id, p_id: q.id }); M.items = M.items.filter(x => x !== q); }
        else { await call('pk_move_item', { p_meeting: M.id, p_id: q.id, p_up: a === 'up' }); const i = M.items.indexOf(q), j = i + (a === 'up' ? -1 : 1); [M.items[i], M.items[j]] = [M.items[j], M.items[i]]; }
        drawItems();
      } catch (e) { toast(errText(e), 'err'); }
    }; });
  });
  refreshVotes();
}
const RES = { ok: 'pk_passed', no: 'pk_failed', noq: 'pk_noq', none: 'pk_heard_only' };
function refreshVotes() {
  document.querySelectorAll('.pk-item').forEach(el => {
    const q = M.items.find(x => x.id === +el.dataset.id); if (!q) return;
    const r = resultOf(q, M), over = q.vote && q.votes_no + q.votes_abs > M.present && M.present > 0;
    el.querySelector('.pk-res').innerHTML = `<span class="pk-badge pk-r-${over ? 'no' : r}">${esc(over ? t('pk_e_votes') : t(RES[r]))}</span>`;
    if (el.querySelector('.pk-yes')) el.querySelector('.pk-yes').textContent = yesOf(q, M.present);
    el.querySelectorAll('[data-n]').forEach(b => { b.textContent = q[b.dataset.n]; });
  });
}

/* ---------- attendance ---------- */
function drawQ() {
  const ok = M.total > 0 && M.present >= M.need, pc = (n) => (M.total ? n / M.total * 100 : 0);
  $('pkQ').innerHTML = `<p class="pk-big"><b>${M.present}</b> ${esc(t('pk_of', { n: M.total }))}</p>
    <div class="pk-bar" aria-hidden="true"><i class="${ok ? 'ok' : ''}" style="width:${pc(M.present)}%"></i><s style="left:${pc(M.need)}%"></s></div>
    <p class="pk-q ${ok ? 'ok' : ''}" role="status">${esc(ok ? t('pk_q_ok', { n: M.need }) : t('pk_q_no', { n: Math.max(0, M.need - M.present) }))}</p>`;
}
function drawPeople() {
  const list = M.people.filter(p => !FIND || norm(p.name + ' ' + (p.role || '')).includes(FIND));
  $('pkPeople').innerHTML = list.map(p => `<button type="button" class="pk-person" data-s="${esc(p.slug)}" aria-pressed="${p.present}"><span><b>${esc(nameCase(p.name))}</b><small>${esc(p.role || '')}</small></span>
    <span class="pk-badge pk-r-${p.present ? 'ok' : 'none'}">${esc(t(p.present ? 'pk_came' : 'pk_away'))}</span></button>`).join('');
  $('pkPeople').querySelectorAll('button').forEach(b => { b.onclick = () => {
    const p = M.people.find(x => x.slug === b.dataset.s), id = M.id; p.present = !p.present; M.present = M.people.filter(x => x.present).length;
    SAVE.put('p' + p.slug, (v) => call('pk_mark', { p_meeting: id, p_slug: p.slug, p_present: v.present }), { present: p.present });
    b.setAttribute('aria-pressed', String(p.present));
    const s = b.querySelector('.pk-badge'); s.className = `pk-badge pk-r-${p.present ? 'ok' : 'none'}`; s.textContent = t(p.present ? 'pk_came' : 'pk_away');
    drawQ(); refreshVotes();
  }; });
}
function drawAtt() { drawQ(); drawPeople(); }
async function markAll(v) {
  if (!await SAVE.flush()) return;
  try { await call('pk_mark', { p_meeting: M.id, p_slug: null, p_present: v }); M.people.forEach(p => { p.present = v; }); M.present = v ? M.people.length : 0; drawAtt(); refreshVotes(); } catch (e) { toast(errText(e), 'err'); }
}

/* ---------- reading (other staff; everybody after the meeting is finished) ---------- */
function viewRead(head) {
  const done = M.status === 'closed';
  $('view').innerHTML = `${head}
    <section class="card pk-card"><h2>${esc(t(done ? 'pk_agenda' : 'pk_agenda_s'))}</h2>
    ${done ? `<p class="pk-q ok">${esc(t('pk_att'))}: ${M.present} ${esc(t('pk_of', { n: M.total }))}</p>` : `<p class="muted">${esc(t('pk_wait'))}</p>`}
    <ol class="pk-ol">${M.items.map(q => {
      if (q.private && !HOME.manage) return `<li class="muted">${icon('lock', 15)} ${esc(t('pk_private_s'))}</li>`;
      const r = done ? resultOf(q, M) : '';
      return `<li><b>${esc(q.title)}</b>${q.speaker ? `<small>${esc(t('pk_speaker'))}: ${esc(q.speaker)}</small>` : ''}
        ${done && q.decision ? `<p class="pk-pre">${esc(q.decision)}</p>` : ''}
        ${done && (q.resp || q.due_on) ? `<small>${esc([q.resp && t('pk_resp') + ': ' + q.resp, q.due_on && t('pk_due') + ': ' + dmy(q.due_on)].filter(Boolean).join(' · '))}</small>` : ''}
        ${done && q.vote ? `<small>${esc(`${t('pk_yes')} ${yesOf(q, M.present)} · ${t('pk_against')} ${q.votes_no} · ${t('pk_abs')} ${q.votes_abs}`)}</small> <span class="pk-badge pk-r-${r}">${esc(t(RES[r]))}</span>` : ''}</li>`;
    }).join('')}</ol></section>
    ${done && HOME.admin ? `<div class="pk-foot"><button type="button" class="btn ghost" id="pkRe">${icon('edit', 17)} ${esc(t('pk_reopen'))}</button></div>` : ''}`;
  if ($('pkRe')) $('pkRe').onclick = async () => { if (!await ask(t('pk_reopen_q'), { danger: false })) return; try { await call('pk_reopen', { p_id: M.id }); route(); } catch (e) { toast(errText(e), 'err'); } };
}

/* ---------- minutes: the same blocks make the page, the print and the Word file ---------- */
const mLang = () => { try { const v = localStorage.getItem('pk-mlang'); if (PKM[v]) return v; } catch {} return 'kaa'; };
function minutesBlocks(m, lang) {
  const W = PKM[lang], ok = m.total > 0 && m.present >= m.need, b = [];
  const line = (label, text) => ({ p: [{ t: label + ': ', b: true }, { t: text }], align: 'both', after: 4 });
  if (m.status !== 'closed') b.push({ p: W.draft, align: 'right', b: true, after: 0 });
  b.push({ p: W.school, align: 'center', b: true, after: 4 }, { p: W.org + '\n' + fill(W.no, { n: m.no }), align: 'center', b: true, size: 15, after: 8, h: 1 },
    { p: `${dmy(m.held_on)}, ${m.held_at}${m.place ? ', ' + m.place : ''}\n${W.city}. ${W[m.kind]}.`, after: 6 },
    { p: `${W.members}: ${m.total}. ${W.present}: ${m.present}. ${W.quorum}: ${fill(ok ? W.has : W.hasnt, { n: m.need })}.`, after: 2 },
    { p: `${W.chair}: ${m.chair || '________________'}. ${W.sec}: ${m.secretary || '________________'}.`, after: 2 });
  if (m.guests) b.push({ p: `${W.guests}: ${m.guests}.`.replace('..', '.'), after: 2 });
  b.push({ p: W.agenda, align: 'center', b: true, before: 8, after: 4 });
  m.items.forEach((q, i) => b.push({ p: `${i + 1}. ${q.title}`, after: 2 }));
  m.items.forEach((q, i) => {
    b.push({ p: `${i + 1}. ${q.title}`, b: true, before: 10, after: 4 });
    if (q.speaker || q.heard) b.push(line(W.heard, [q.speaker, q.heard].filter(Boolean).join(': ')));
    if (q.spoke) b.push(line(W.spoke, q.spoke));
    if (q.decision) b.push(line(W.decided, q.decision));
    if (q.resp || q.due_on) b.push({ p: [q.resp && `${W.resp}: ${q.resp}.`, q.due_on && `${W.due}: ${dmy(q.due_on)}.`].filter(Boolean).join(' '), after: 4 });
    if (q.vote) { b.push({ p: fill(W.vote, { y: yesOf(q, m.present), n: q.votes_no, a: q.votes_abs }), after: 4 }); if (resultOf(q, m) === 'no') b.push({ p: W.failed, after: 4 }); }
  });
  b.push({ p: `${W.sChair}: ____________________  ${m.chair || ''}`, before: 22, after: 14 }, { p: `${W.sSec}: ____________________  ${m.secretary || ''}`, after: 6 }, { pageBreak: true },
    { p: W.att, b: true, align: 'center', after: 8 },
    { table: { widths: [700, 4300, 3100, 1537], head: W.cols, rows: (m.people || []).map((p, i) => [String(i + 1), nameCase(p.name), p.role || '', p.present ? W.yes : W.noShow]), size: 11 } });
  return b;
}
const blockHtml = (b) => {
  if (b.pageBreak) return '<div class="pk-break"></div>';
  if (b.table) return `<table><thead><tr>${b.table.head.map(x => `<th scope="col">${esc(x)}</th>`).join('')}</tr></thead><tbody>${b.table.rows.map(r => `<tr>${r.map(x => `<td>${esc(x)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
  const runs = Array.isArray(b.p) ? b.p : [{ t: b.p }], tag = b.h ? 'h1' : 'p';
  return `<${tag} style="text-align:${b.align === 'both' ? 'justify' : b.align || 'left'};font-weight:${b.b ? 700 : 400};${b.size ? `font-size:${b.size}pt;` : ''}margin:${b.before || 0}pt 0 ${b.after ?? 6}pt">${runs.map(r => (r.b ? `<b>${esc(r.t)}</b>` : esc(r.t))).join('')}</${tag}>`;
};
function viewMinutes() {
  if (!HOME.manage) { location.hash = '#m' + M.id; return; }
  const draw = () => { $('pkPaper').lang = mLang(); $('pkPaper').innerHTML = minutesBlocks(M, mLang()).map(blockHtml).join(''); };
  $('view').innerHTML = `<div class="pk-noprint"><a class="pk-backl" href="#m${M.id}">${icon('arrowLeft', 16)} ${esc(t('pk_back'))}</a>
    <div class="pk-head"><h1>${esc(t('pk_minutes'))} № ${M.no} ${badge(M.status)}</h1><div class="pk-acts">
      <select id="pkLang" aria-label="${esc(t('pk_mlang'))}"><option value="kaa">Qaraqalpaqsha</option><option value="uz">O‘zbekcha</option></select>
      <button type="button" class="btn ghost" id="pkWord">${icon('download', 17)} ${esc(t('pk_word'))}</button><button type="button" class="btn" id="pkPrint">${icon('file', 17)} ${esc(t('pk_print'))}</button></div></div></div>
    <article class="pk-paper" id="pkPaper"></article>`;
  draw();
  $('pkLang').value = mLang();
  $('pkLang').onchange = (e) => { try { localStorage.setItem('pk-mlang', e.target.value); } catch {} draw(); };
  $('pkPrint').onclick = () => window.print();
  $('pkWord').onclick = () => downloadBlob(makeDocx({ size: 12, title: fill(PKM[mLang()].no, { n: M.no }), blocks: minutesBlocks(M, mLang()) }), `Ped-kenes-${M.no}-${M.held_on}.docx`);
}

/* ---------- members ---------- */
function viewMembers() {
  const P = HOME.people || [], n = () => P.filter(p => p.member).length;
  const group = (title, list) => `<h2>${esc(title)}</h2><div class="pk-mem">${list.map(p => `<label><input type="checkbox" data-s="${esc(p.slug)}"${p.member ? ' checked' : ''}><span><b>${esc(nameCase(p.name))}</b><small>${esc(p.role || '')}</small></span></label>`).join('')}</div>`;
  $('view').innerHTML = `<a class="pk-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('pk_all'))}</a><div class="pk-head"><div><h1>${esc(t('pk_members'))}</h1><p class="muted" id="pkMemN" role="status"></p></div></div>
    ${secNote()}<section class="card pk-card"><p class="muted">${esc(t('pk_mem_help'))}</p>
    ${HOME.admin ? `<div class="pk-secsel"><label for="pkSec">${esc(t('pk_secretary'))}</label><select id="pkSec">${P.map(p => `<option value="${esc(p.slug)}"${HOME.secretary?.slug === p.slug ? ' selected' : ''}>${esc(nameCase(p.name))}${p.role ? ' · ' + esc(p.role) : ''}</option>`).join('')}</select></div>` : ''}
    ${group(t('pk_leaders'), P.filter(p => p.kind === 'leader'))}${group(t('pk_teachers'), P.filter(p => p.kind !== 'leader'))}</section>`;
  const count = () => { $('pkMemN').textContent = t('pk_mem_n', { n: n(), a: need(n(), 'regular'), b: need(n(), 'extra') }); };
  count();
  $('view').querySelectorAll('[data-s]').forEach(x => { x.onchange = async () => { const p = P.find(y => y.slug === x.dataset.s); x.disabled = true;
    try { await call('pk_set_member', { p_slug: p.slug, p_member: x.checked }); p.member = x.checked; } catch (e) { x.checked = p.member; toast(errText(e), 'err'); } x.disabled = false; count(); }; });
  if ($('pkSec')) { if (!HOME.secretary) $('pkSec').selectedIndex = -1; $('pkSec').onchange = async (e) => { try { await call('pk_set_secretary', { p_slug: e.target.value }); toast(t('pk_saved')); } catch (x) { toast(errText(x), 'err'); } route(); }; }
}
