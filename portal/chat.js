/* ===== Student chat (chat.html, sql/40) =====
   Rooms: my class, school topics, private chats between students. Every rule is in the database (chat_* functions):
   this page only shows what chat_rooms_list() / chat_messages_list() return and calls chat_send() etc.
   Hash: #r<id> open a room · #r<id>/m<msg> open and jump to a message · #new pick a student · #reports (moderators).
   New messages: Supabase Realtime on chat_messages, plus a check every 8 s while the page is visible. */
let ME = null, ROOMS = [], ROOM = null, MSGS = [], MUTED = null, BLOCKS = new Set(), REPLY = null, CH = null, POLL = null, LISTPOLL = null, BUSY = false, AGAIN = false, NOMORE = false;
const $ = (id) => document.getElementById(id);
// a date as YYYY-MM-DD in school time (Asia/Tashkent, UTC+5)
const tashDay = (d) => new Date(new Date(d).getTime() + 5 * 3600000).toISOString().slice(0, 10);
const isStudent = () => ME && ME.profile.role === 'student';
const missing = (e) => !!e && (e.code === 'PGRST202' || e.code === 'PGRST205' || e.code === '42P01' || /does not exist|schema cache/i.test(e.message || ''));

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ch_title', ME.profile);
  $('chRules').textContent = t('ch_rules');
  $('chList').setAttribute('aria-label', t('ch_back'));
  window.addEventListener('hashchange', route);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { loadRooms(); if (ROOM) fetchNew().then(markRead); } });   // read now: messages that came while the page was hidden
  await loadRooms();
  route();
  LISTPOLL = setInterval(() => { if (!document.hidden) loadRooms(); }, 20000);
})();

/* ---------- rooms ---------- */
async function loadRooms() {
  const { data, error } = await sb.rpc('chat_rooms_list');
  if (error) {
    $('chList').innerHTML = `<div class="card">${emptyState('shield', missing(error) ? t('ch_not_ready') : niceError(error))}</div>`;
    hydrateIcons(); return false;
  }
  ROOMS = data || [];
  const [mu, bl] = await Promise.all([
    sb.from('chat_mutes').select('until').eq('profile_id', ME.user.id).gt('until', new Date().toISOString()).maybeSingle(),
    sb.from('chat_blocks').select('blocked').eq('blocker', ME.user.id)]);
  MUTED = mu.data ? mu.data.until : null;
  BLOCKS = new Set((bl.data || []).map(x => x.blocked));
  drawList();
  return true;
}
const roomName = (r) => r ? (r.kind === 'topic' ? (r.names && (r.names[LANG] || r.names.en)) || r.slug : r.name || '—') : '';
const roomIcon = (r) => r.kind === 'dm' ? `<span class="ct-ava" style="--h:${hue(r.name)}">${esc(initials(r.name || '?'))}</span>` : `<span class="ct-ric" aria-hidden="true">${esc(r.icon || '💬')}</span>`;
function hue(n) { let h = 0; n = String(n || ''); for (let i = 0; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) % 360; return h; }
function drawList() {
  const cur = ROOM ? ROOM.id : null, mod = ROOMS.some(r => r.mod);
  const group = (label, rows) => rows.length ? `<h3 class="ct-gh">${esc(label)}</h3>` + rows.map(r =>
    `<a class="ct-room${r.id === cur ? ' on' : ''}" href="#r${r.id}">${roomIcon(r)}<span class="ct-rb"><b>${esc(roomName(r))}</b><small>${esc(r.preview || '')}</small></span>
      ${r.unread ? `<span class="ct-unread" aria-label="${r.unread}">${r.unread > 99 ? '99+' : r.unread}</span>` : r.last ? `<span class="ct-when">${esc(when(r.last, true))}</span>` : ''}</a>`).join('') : '';
  $('chList').innerHTML =
    (isStudent() ? `<a class="btn sm ct-newdm" href="#new">${icon('plus', 15)} ${esc(t('ch_new_dm'))}</a>` : '') +
    (mod ? `<a class="ct-room ct-rep${location.hash === '#reports' ? ' on' : ''}" href="#reports"><span class="ct-ric" aria-hidden="true">🚩</span><span class="ct-rb"><b>${esc(t('ch_reports'))}</b></span></a>` : '') +
    group(t('ch_g_class'), ROOMS.filter(r => r.kind === 'class').sort((a, b) => String(a.name).localeCompare(String(b.name), undefined, { numeric: true }))) +
    group(t('ch_g_topic'), ROOMS.filter(r => r.kind === 'topic')) +
    group(t('ch_g_dm'), ROOMS.filter(r => r.kind === 'dm' && !r.watch)) +
    group(t('ch_g_watch'), ROOMS.filter(r => r.kind === 'dm' && r.watch));
  hydrateIcons($('chList'));
  const total = ROOMS.reduce((s, r) => s + (r.watch ? 0 : r.unread || 0), 0);
  if (typeof drawChatN === 'function') { CHAT_N = total; drawChatN(); }
  document.title = (total ? `(${total}) ` : '') + t('ch_title') + ' · ' + t('portal');
}

/* ---------- routing ---------- */
function route() {
  const h = location.hash.slice(1);
  stopLive();
  document.body.classList.toggle('ct-in-room', !!h);
  if (h === 'new') return pickStudent();
  if (h === 'reports') return reports();
  const m = h.match(/^r(\d+)(?:\/m(\d+))?$/);
  if (m) return openRoom(+m[1], m[2] ? +m[2] : null);
  ROOM = null; drawList();
  $('chRoom').innerHTML = `<div class="ct-blank">${emptyState('chat', t('ch_choose'))}</div>`;
  hydrateIcons($('chRoom'));
}

/* ---------- one room ---------- */
async function openRoom(id, jump) {
  let r = ROOMS.find(x => x.id === id);
  if (!r) { await loadRooms(); r = ROOMS.find(x => x.id === id); }
  if (!r) { location.hash = ''; return; }
  const typed = ROOM && ROOM.id === id && $('chText') ? $('chText').value : '';   // the same room drawn again (a quote was pressed): keep the text
  ROOM = r; MSGS = []; REPLY = null; NOMORE = false; drawList();
  const blocked = r.kind === 'dm' && r.other && BLOCKS.has(r.other);
  $('chRoom').innerHTML = `
    <div class="ct-head"><a class="ct-back" href="#">${icon('up', 16)} <span>${esc(t('ch_back'))}</span></a>${roomIcon(r)}<b class="ct-title">${esc(roomName(r))}</b>
      ${r.kind === 'dm' && r.other && !r.watch ? `<button class="btn ghost sm" type="button" id="chBlock">${esc(t(blocked ? 'ch_unblock' : 'ch_block'))}</button>` : ''}</div>
    <div class="ct-msgs" id="chMsgs" aria-live="polite"><div class="card skel" style="height:80px"></div></div>
    ${r.watch ? `<p class="ct-note">${icon('shield', 15)} ${esc(t('ch_watch_note'))}</p>`
      : blocked ? `<p class="ct-note">${esc(t('ch_blocked'))}</p>`
      : MUTED ? `<p class="ct-note">${esc(t('ch_muted', { t: fmtDateTime(MUTED) }))}</p>`
      : `<form class="ct-form" id="chForm"><div class="ct-replybar" id="chReplyBar" hidden></div>
          <div class="ct-in"><textarea id="chText" rows="1" maxlength="2000" placeholder="${esc(t('ch_ph'))}" aria-label="${esc(t('ch_ph'))}"></textarea>
          <button class="btn ct-send" type="submit" aria-label="${esc(t('ch_send'))}" title="${esc(t('ch_enter'))}">${icon('send', 18)}</button></div>
          <p class="ct-err" id="chErr" role="alert" hidden></p></form>`}`;
  hydrateIcons($('chRoom'));
  if ($('chBlock')) $('chBlock').onclick = async () => {
    const on = !BLOCKS.has(r.other);
    if (on && !confirm(t('ch_block_q'))) return;
    const { error } = await sb.rpc('chat_block', { p_who: r.other, p_on: on });
    if (error) return toast(niceError(error), 'err');
    await loadRooms(); openRoom(r.id);
  };
  if ($('chForm')) { wireForm(); if (typed) { $('chText').value = typed; $('chText').dispatchEvent(new Event('input')); } }
  const { data, error } = await sb.rpc('chat_messages_list', { p_room: id });
  if (ROOM !== r) return;
  if (error) { $('chMsgs').innerHTML = `<div class="card">${emptyState('alert', niceError(error))}</div>`; return hydrateIcons($('chMsgs')); }
  MSGS = data || [];
  drawMsgs(true);
  if (jump) { const el = document.getElementById('m' + jump); if (el) { el.scrollIntoView({ block: 'center' }); el.classList.add('ct-flash'); } }
  markRead();
  startLive();
  if ($('chText') && matchMedia('(pointer:fine)').matches) $('chText').focus();
}
function when(ts, short) {
  const d = new Date(ts), now = new Date(), day = tashDay;
  const hm = d.toLocaleTimeString(LANG === 'en' ? 'en-GB' : 'ru-RU', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Tashkent' });
  if (day(d) === day(now)) return hm;
  return short ? d.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', timeZone: 'Asia/Tashkent' }) : fmtDateTime(d);
}
function dayLabel(ts) {
  const d = new Date(ts), today = tashDay(Date.now()), y = tashDay(Date.now() - 86400000), k = tashDay(d);
  return k === today ? t('ch_today') : k === y ? t('ch_yesterday') : d.toLocaleDateString(LANG === 'en' ? 'en-GB' : 'ru-RU', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Tashkent' });
}
// links become clickable; everything else is escaped
const linkify = (s) => esc(s).replace(/(https?:\/\/[^\s<]+[^\s<.,!?:;)"'])/g, (u) => `<a href="${u}" target="_blank" rel="noopener nofollow">${u}</a>`).replace(/\n/g, '<br>');
function msgHtml(m, prev) {
  const mine = m.author === ME.user.id, staff = m.role === 'teacher' || m.role === 'admin';
  const grouped = prev && prev.author === m.author && tashDay(prev.at) === tashDay(m.at) && (new Date(m.at) - new Date(prev.at)) < 5 * 60000;
  const tag = m.role === 'admin' ? `<span class="ct-tag">${esc(t('ch_admin'))}</span>` : staff ? `<span class="ct-tag">${esc(t('ch_teacher'))}</span>` : '';
  return `<div class="ct-msg${mine ? ' mine' : ''}${grouped ? ' grp' : ''}${m.hidden ? ' hid' : ''}${m.deleted ? ' del' : ''}" id="m${m.id}" data-id="${m.id}">
    ${mine || grouped ? '' : `<span class="ct-ava" style="--h:${hue(m.name)}">${esc(initials(m.name || '?'))}</span>`}
    <div class="ct-bub">
      ${mine || grouped ? '' : `<div class="ct-who"><b>${esc(m.name || '—')}</b>${m.cls ? ` <span>${esc(m.cls)}</span>` : ''}${tag}</div>`}
      ${m.reply && m.reply_body ? `<a class="ct-quote" href="#r${ROOM.id}/m${m.reply}"><b>${esc(m.reply_name || '')}</b> ${esc(m.reply_body)}</a>` : ''}
      <div class="ct-text">${m.deleted ? `<i>${esc(t('ch_deleted'))}</i>` : linkify(m.body || '')}</div>
      ${m.hidden ? `<div class="ct-hidnote">${icon('eye', 12)} ${esc(t('ch_hidden'))}</div>` : ''}
      <div class="ct-meta">${m.reports ? `<span class="ct-reps">🚩 ${esc(t('ch_n_reports', { n: m.reports }))}</span>` : ''}<time datetime="${esc(m.at)}">${esc(when(m.at))}</time>
        ${m.deleted ? '' : `<button type="button" class="ct-more" aria-label="${esc(t('nav_more'))}" aria-haspopup="true">⋯</button>`}</div>
    </div></div>`;
}
function drawMsgs(toBottom) {
  const box = $('chMsgs'); if (!box) return;
  const nearBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 120;
  let html = MSGS.length >= 60 && !NOMORE ?`<p class="ct-older"><button class="btn ghost sm" type="button" id="chOlder">${esc(t('ch_older'))}</button></p>` : '';
  let lastDay = '';
  MSGS.forEach((m, i) => {
    const d = tashDay(m.at);
    if (d !== lastDay) { html += `<div class="ct-day"><span>${esc(dayLabel(m.at))}</span></div>`; lastDay = d; }
    html += msgHtml(m, i && d === tashDay(MSGS[i - 1].at) ? MSGS[i - 1] : null);
  });
  box.innerHTML = html || `<div class="ct-blank">${emptyState('chat', t('ch_empty'))}</div>`;
  hydrateIcons(box);
  if (toBottom || nearBottom) box.scrollTop = box.scrollHeight;
  if ($('chOlder')) $('chOlder').onclick = older;
  box.querySelectorAll('.ct-more').forEach(b => b.onclick = (e) => menu(e, MSGS.find(x => x.id === +b.closest('.ct-msg').dataset.id)));
}
async function older() {
  const first = MSGS[0]; if (!first) return;
  const box = $('chMsgs'), h0 = box.scrollHeight, r = ROOM, btn = $('chOlder');
  if (btn) btn.disabled = true;   // a second press would add the same page twice
  const { data, error } = await sb.rpc('chat_messages_list', { p_room: r.id, p_before: first.id });
  if (ROOM !== r) return;   // another room was opened meanwhile
  if (error) { if ($('chOlder')) $('chOlder').disabled = false; return toast(niceError(error), 'err'); }
  NOMORE = !data || data.length < 60;
  const have = new Set(MSGS.map(x => x.id));
  MSGS = (data || []).filter(x => !have.has(x.id)).concat(MSGS); drawMsgs(false);
  box.scrollTop = box.scrollHeight - h0;
}
async function fetchNew() {
  if (!ROOM) return;
  if (BUSY) { AGAIN = true; return; }   // something new came during a request: ask once more after it
  BUSY = true;
  const r = ROOM, last = MSGS.length ? MSGS[MSGS.length - 1].id : null;
  const { data } = await sb.rpc('chat_messages_list', { p_room: r.id, p_after: last });
  BUSY = false;
  if (ROOM === r && data && data.length) {
    const have = new Set(MSGS.map(x => x.id));
    if (last && data.length >= 60) { MSGS = data; NOMORE = false; }   // the database gives the newest 60: with more than that new, "Older" brings the ones between
    else MSGS = MSGS.concat(data.filter(x => !have.has(x.id)));
    drawMsgs(false); markRead();
  }
  if (AGAIN) { AGAIN = false; await fetchNew(); }
}
async function refreshAll() {   // after an edit (delete / hide) somebody else made
  if (!ROOM) return;
  const r = ROOM, { data } = await sb.rpc('chat_messages_list', { p_room: r.id });
  if (ROOM === r && data) { const keepOld = MSGS.filter(m => data.length && m.id < data[0].id); MSGS = keepOld.concat(data); drawMsgs(false); }
}
function markRead() {
  if (!ROOM || !MSGS.length || document.hidden) return;
  const last = MSGS[MSGS.length - 1].id;
  sb.rpc('chat_read', { p_room: ROOM.id, p_last: last }).then(() => { const r = ROOMS.find(x => x.id === ROOM?.id); if (r && r.unread) { r.unread = 0; drawList(); } });
}
function startLive() {
  stopLive();   // a room drawn again (block, mute) must not leave a second timer running
  const id = ROOM.id;
  try {
    CH = sb.channel('chat-' + id).on('postgres_changes', { event: '*', schema: 'public', table: 'chat_messages', filter: 'room_id=eq.' + id },
      (p) => { if (p.eventType === 'INSERT') fetchNew(); else refreshAll(); }).subscribe();
  } catch (_) { CH = null; }
  POLL = setInterval(() => { if (!document.hidden) fetchNew(); }, 8000);
}
function stopLive() {
  if (CH) { try { sb.removeChannel(CH); } catch (_) {} CH = null; }
  if (POLL) { clearInterval(POLL); POLL = null; }
}

/* ---------- writing ---------- */
function wireForm() {
  const ta = $('chText'), err = (m) => { $('chErr').textContent = m || ''; $('chErr').hidden = !m; };
  const grow = () => { ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight, 160) + 'px'; };
  ta.addEventListener('input', () => { grow(); err(''); });
  ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && matchMedia('(pointer:fine)').matches) { e.preventDefault(); $('chForm').requestSubmit(); } });
  $('chForm').onsubmit = async (e) => {
    e.preventDefault();
    const btn = $('chForm').querySelector('button[type=submit]');
    const body = ta.value.trim(); if (!body || btn.disabled) return;   // Enter submits even while the button is off: the message went twice
    btn.disabled = true;
    const { error } = await sb.rpc('chat_send', { p_room: ROOM.id, p_body: body, p_reply: REPLY ? REPLY.id : null });
    btn.disabled = false;
    if (!ta.isConnected) return error ? toast(niceError(error), 'err') : undefined;   // another room is open now
    if (error) {
      const m = error.message || '';
      if (/muted/i.test(m)) { await loadRooms(); return openRoom(ROOM.id); }
      return err(/phone/i.test(m) ? t('ch_err_phone') : /polite/i.test(m) ? t('ch_err_words') : /too many/i.test(m) ? t('ch_err_fast') : /link/i.test(m) ? t('ch_err_links') : /blocked/i.test(m) ? t('ch_blocked') : niceError(error));
    }
    const now = ta.value.trimStart();   // words typed while it was sending stay in the box
    ta.value = now.startsWith(body) ? now.slice(body.length).trimStart() : now; grow(); setReply(null);
    await fetchNew();
    const box = $('chMsgs'); if (box) box.scrollTop = box.scrollHeight;
  };
}
function setReply(m) {
  REPLY = m; const bar = $('chReplyBar'); if (!bar) return;
  bar.hidden = !m;
  bar.innerHTML = m ? `<span>${icon('reply', 14)} ${esc(t('ch_replying', { n: m.name || '' }))}: <i>${esc((m.body || '').slice(0, 80))}</i></span><button type="button" class="iconbtn" id="chReplyX" aria-label="×">${icon('x', 14)}</button>` : '';
  if (m) { hydrateIcons(bar); $('chReplyX').onclick = () => setReply(null); $('chText').focus(); }
}

/* ---------- message menu ---------- */
function menu(e, m) {
  e.stopPropagation();
  document.querySelectorAll('.ct-pop').forEach(x => x.remove());
  if (!m) return;
  const mine = m.author === ME.user.id, mod = ROOM.mod, acts = [];
  if (!ROOM.watch && ROOM.write && !MUTED) acts.push(['reply', 'reply', 'ch_reply']);
  if (!mine) acts.push(['report', 'flag', 'ch_report']);
  if (mine || mod) acts.push(['delete', 'trash', 'ch_delete']);
  if (mod && !mine) acts.push(['hide', 'eye', m.hidden ? 'ch_unhide' : 'ch_hide']);
  if (isStaff(ME.profile) && !mine && m.role === 'student') acts.push(['mute', 'mute', 'ch_mute']);
  const pop = document.createElement('div');
  pop.className = 'ct-pop'; pop.setAttribute('role', 'menu');
  pop.innerHTML = acts.map(([k, ic, lbl]) => `<button type="button" role="menuitem" data-a="${k}">${icon(ic, 15)} ${esc(t(lbl))}</button>`).join('');
  e.currentTarget.closest('.ct-bub').appendChild(pop);
  hydrateIcons(pop);
  pop.querySelector('button')?.focus();
  const close = () => { pop.remove(); document.removeEventListener('click', close); };
  setTimeout(() => document.addEventListener('click', close), 0);
  pop.onclick = async (ev) => {
    const b = ev.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a; close();
    if (a === 'reply') return setReply(m);
    if (a === 'report') {
      const why = prompt(t('ch_report_q')); if (why === null) return;
      const { error } = await sb.rpc('chat_report', { p_msg: m.id, p_reason: why });
      return error ? toast(niceError(error), 'err') : toast(t('ch_reported'));
    }
    if (a === 'delete') {
      if (!confirm(t('ch_delete_q'))) return;
      const { error } = await sb.rpc('chat_delete', { p_msg: m.id });
      if (error) return toast(niceError(error), 'err');
      return refreshAll();
    }
    if (a === 'hide') {
      const { error } = await sb.rpc('chat_hide', { p_msg: m.id, p_hide: !m.hidden });
      if (error) return toast(niceError(error), 'err');
      return location.hash === '#reports' ? reports() : refreshAll();
    }
    if (a === 'mute') {
      const h = prompt(t('ch_mute_q'), '24'); if (h === null) return;
      const { error } = await sb.rpc('chat_mute', { p_who: m.author, p_minutes: Math.round((parseFloat(h) || 0) * 60), p_reason: null });
      return error ? toast(niceError(error), 'err') : toast(t('ch_muted_ok'));
    }
  };
}

/* ---------- new private chat (students only) ---------- */
function pickStudent() {
  ROOM = null; drawList();
  if (!isStudent()) { $('chRoom').innerHTML = `<div class="ct-blank">${emptyState('shield', t('ch_dm_only'))}</div>`; return hydrateIcons($('chRoom')); }
  $('chRoom').innerHTML = `<div class="ct-head"><a class="ct-back" href="#">${icon('up', 16)} <span>${esc(t('ch_back'))}</span></a><b class="ct-title">${esc(t('ch_new_dm'))}</b></div>
    <div class="ct-pick"><label class="ct-search">${icon('search', 16)}<input id="chQ" type="search" placeholder="${esc(t('ch_pick_ph'))}" aria-label="${esc(t('ch_pick'))}"></label>
    <p class="muted small">${esc(t('ch_dm_only'))}</p><div id="chPeople" class="ct-people"></div></div>`;
  hydrateIcons($('chRoom'));
  let tm = null;
  const find = async () => {
    const q = $('chQ').value.trim();
    const { data, error } = await sb.rpc('chat_students', { p_q: q || null });
    if (!$('chPeople') || $('chQ').value.trim() !== q) return;   // an answer to an older search
    if (error) { $('chPeople').innerHTML = `<p class="muted">${esc(niceError(error))}</p>`; return; }
    $('chPeople').innerHTML = (data || []).length ? data.map(p => `<button type="button" class="ct-person" data-p="${p.id}"><span class="ct-ava" style="--h:${hue(p.full_name)}">${esc(initials(p.full_name))}</span><span><b>${esc(p.full_name)}</b><small>${esc(p.class_name || '')}</small></span></button>`).join('')
      : `<p class="muted">${esc(t('ch_pick_none'))}</p>`;
    $('chPeople').querySelectorAll('[data-p]').forEach(b => b.onclick = async () => {
      b.disabled = true;
      const { data: rid, error: e2 } = await sb.rpc('chat_dm', { p_other: b.dataset.p });
      if (e2) { b.disabled = false; return toast(niceError(e2), 'err'); }
      await loadRooms(); location.hash = 'r' + rid;
    });
  };
  $('chQ').addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(find, 250); });
  $('chQ').focus(); find();
}

/* ---------- reports (moderators) ---------- */
async function reports() {
  ROOM = null; drawList();
  $('chRoom').innerHTML = `<div class="ct-head"><a class="ct-back" href="#">${icon('up', 16)} <span>${esc(t('ch_back'))}</span></a><b class="ct-title">🚩 ${esc(t('ch_reports'))}</b></div><div class="ct-msgs" id="chRep"><div class="card skel" style="height:80px"></div></div>`;
  hydrateIcons($('chRoom'));
  const { data, error } = await sb.rpc('chat_report_list');
  if (!$('chRep')) return;
  if (error) { $('chRep').innerHTML = `<p class="muted">${esc(niceError(error))}</p>`; return; }
  const L = data || [];
  $('chRep').innerHTML = L.length ? L.map(x => {
    const r = ROOMS.find(y => y.id === x.room);
    return `<div class="card ct-repc"><div class="ct-who"><b>${esc(x.author_name || '—')}</b> · ${esc(roomName(r) || '')} · ${esc(fmtDateTime(x.at))} · 🚩 ${esc(t('ch_n_reports', { n: x.n }))}</div>
      <p class="ct-text">${linkify(x.body || '')}</p>${(x.reasons || []).length ? `<p class="muted small">${x.reasons.map(esc).join(' · ')}</p>` : ''}
      <div class="ct-repa"><a class="btn ghost sm" href="#r${x.room}/m${x.msg}">${esc(t('ch_open'))}</a>
      <button class="btn ghost sm" type="button" data-hide="${x.msg}" data-h="${x.hidden ? 0 : 1}">${esc(t(x.hidden ? 'ch_unhide' : 'ch_hide'))}</button>
      <button class="btn ghost sm" type="button" data-del="${x.msg}">${icon('trash', 14)} ${esc(t('ch_delete'))}</button></div></div>`;
  }).join('') : `<div class="ct-blank">${emptyState('check', t('ch_reports_none'))}</div>`;
  hydrateIcons($('chRep'));
  $('chRep').querySelectorAll('[data-hide]').forEach(b => b.onclick = async () => {
    const { error: e } = await sb.rpc('chat_hide', { p_msg: +b.dataset.hide, p_hide: b.dataset.h === '1' }); if (e) return toast(niceError(e), 'err'); reports();
  });
  $('chRep').querySelectorAll('[data-del]').forEach(b => b.onclick = async () => {
    if (!confirm(t('ch_delete_q'))) return;
    const { error: e } = await sb.rpc('chat_delete', { p_msg: +b.dataset.del }); if (e) return toast(niceError(e), 'err'); reports();
  });
}
