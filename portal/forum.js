let ME = null, CATS = [], PEOPLE = {}, TH = null, POSTS = [], MYLIKES = new Set(), reportPostId = null;
const $ = (id) => document.getElementById(id);
const staff = () => isStaff(ME.profile);
const muted = () => ME.profile.muted_until && new Date(ME.profile.muted_until) > Date.now();
const catName = (c) => (c ? c['name_' + LANG] || c.name_en : '');
const catBySlug = (s) => CATS.find(c => c.slug === s);
const catById = (id) => CATS.find(c => c.id === id);

function timeAgo(d) {
  const s = (Date.now() - new Date(d)) / 1000;
  if (s < 60) return t('just_now');
  if (s < 3600) return t('min_ago', { n: Math.floor(s / 60) });
  if (s < 86400) return t('h_ago', { n: Math.floor(s / 3600) });
  if (s < 2 * 86400) return t('yesterday');
  if (s < 7 * 86400) return t('d_ago', { n: Math.floor(s / 86400) });
  return fmtDate(d);
}
async function loadPeople(ids) {
  const need = [...new Set(ids)].filter(id => id && !PEOPLE[id]);
  if (!need.length) return;
  const { data } = await sb.rpc('member_cards', { ids: need });
  (data || []).forEach(p => { PEOPLE[p.id] = p; });
}
const person = (id) => PEOPLE[id] || { id, full_name: '—', role: 'student' };
// a topic or post written on the public website (sql/38): no portal account, just a name and class
const who = (row) => row.author_id ? person(row.author_id) : { id: null, full_name: row.guest_name || '—', class_name: row.guest_class, role: 'guest' };
const guestTag = (a) => a.role === 'guest' ? `<span class="badge fg-guest" title="${esc(t('fg_guest_t'))}">${icon('globe', 12)} ${esc(t('fg_guest'))}</span>` : '';
const roleTag = (p) => (p.role === 'teacher' || p.role === 'admin') ? `<span class="badge role-teacher">${icon('award', 12)} ${esc(t('teacher'))}</span>` : guestTag(p);

(async () => {
  if (!FEATURES.forum) return location.replace('dashboard.html');
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('forum', ME.profile);
  const { data } = await sb.from('forum_categories').select('*').order('position');
  CATS = data || [];
  window.addEventListener('hashchange', route);
  route();
})();

function route() {
  window.scrollTo({ top: 0 });
  const h = decodeURIComponent(location.hash.slice(1));
  if (h.startsWith('t/')) return openThread(+h.slice(2));
  if (h.startsWith('c/')) return openCategory(h.slice(2));
  if (h.startsWith('new')) return openNew(h.split('/')[1]);
  return openHome();
}

function threadRow(th) {
  const a = who(th), c = catById(th.category_id);
  return `<a class="thread-row" href="#t/${th.id}">
    ${avatarHtml(a)}
    <div style="flex:1;min-width:0">
      <h3>${th.pinned ? `<span class="tag pin">${icon('pinIcon', 12)} ${esc(t('pinned'))}</span>` : ''}${esc(th.title)}
        ${th.solved_post_id ? `<span class="tag solved">${icon('check', 12)} ${esc(t('solved'))}</span>` : ''}
        ${th.locked ? `<span class="tag lock">${icon('lock', 12)}</span>` : ''}${th.hidden ? `<span class="tag hid">${icon('eyeOff', 12)} ${esc(t('hidden'))}</span>` : ''}</h3>
      <div class="meta">${esc(a.full_name)}${a.role === 'guest' ? ' · ' + esc(t('fg_guest')) : ''}${c ? ' · ' + esc(catName(c)) : ''} · ${esc(timeAgo(th.last_activity_at))}</div>
    </div>
    <div class="num"><b>${th.reply_count}</b><small>${esc(t('replies'))}</small></div></a>`;
}

/* ---------- Home: categories + latest ---------- */
async function openHome() {
  const h0 = location.hash;
  const { data } = await sb.from('forum_threads').select('*').order('last_activity_at', { ascending: false }).limit(300);
  const threads = data || [];
  await loadPeople(threads.map(x => x.author_id));   // all of them: the search shows topics from the whole list
  if (location.hash !== h0) return;   // another page was opened meanwhile
  const count = {}, last = {};
  threads.forEach(x => { count[x.category_id] = (count[x.category_id] || 0) + 1; if (!last[x.category_id]) last[x.category_id] = x; });
  $('main').innerHTML = `
    <div class="page-h"><div><h1>${esc(t('forum'))}</h1><p class="muted">${esc(t('forum_sub'))}</p></div>
      <div class="filters"><div class="search"><span>${icon('search', 16)}</span><input id="q" placeholder="${esc(t('search_topics'))}" aria-label="${esc(t('search_topics'))}" style="width:220px"></div>
        ${muted() ? '' : `<a class="btn" href="#new">${icon('plus', 17)} ${esc(t('new_topic'))}</a>`}</div></div>
    ${muted() ? `<div class="notice-bar">${icon('mute', 17)} <span>${esc(t('you_are_muted', { x: fmtDate(ME.profile.muted_until) }))}</span></div>` : ''}
    ${ME.profile.role === 'admin' ? `<div class="card fg-switch" id="fgSwitch"></div>` : ''}
    <div class="cat-grid">${CATS.map(c => `<a class="card cat-card" href="#c/${esc(c.slug)}">
      <div class="ic">${icon(c.icon, 24)}</div>
      <div style="flex:1;min-width:0"><h3>${esc(catName(c))}</h3>
        <div class="muted small">${esc(t('n_topics', { n: count[c.id] || 0 }))}${last[c.id] ? ' · ' + esc(timeAgo(last[c.id].last_activity_at)) : ''}</div>
        ${last[c.id] ? `<div class="small" style="margin-top:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(last[c.id].title)}</div>` : ''}</div></a>`).join('')}</div>
    <div class="card mt"><div class="card-h"><h2><span class="ic">${icon('clock', 20)}</span> ${esc(t('latest_topics'))}</h2></div>
      <div class="threads" id="latest"></div></div>`;
  const renderLatest = () => {
    const q = $('q').value.trim().toLowerCase();
    const list = threads.filter(x => !q || x.title.toLowerCase().includes(q)).slice(0, 30);
    $('latest').innerHTML = list.length ? list.map(threadRow).join('') : emptyState('chat', q ? t('no_match') : t('no_topics'));
    fillAvatars($('latest'));
  };
  $('q').addEventListener('input', renderLatest);
  renderLatest();
  if ($('fgSwitch')) guestSwitch();
}

/* ---------- Admin: how posts from the public website appear (sql/38 forum_settings) ---------- */
async function guestSwitch() {
  const box = $('fgSwitch');
  const { data, error } = await sb.from('forum_settings').select('guest_mode').eq('id', 1).maybeSingle();
  if (error || !data) { box.remove(); return; }
  const draw = (m) => {
    box.innerHTML = `<div class="fg-sw-h">${icon('globe', 18)} <b>${esc(t('fg_site'))}</b> <a href="/${{ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG] || ''}forum/" target="_blank" rel="noopener">${esc(t('fg_open'))} →</a></div>
      <p class="muted small">${esc(t('fg_site_p'))}</p>
      <div class="fg-modes" role="radiogroup">${['instant', 'approve', 'off'].map(k => `<label class="fg-mode"><input type="radio" name="fgm" value="${k}" ${m === k ? 'checked' : ''}><span><b>${esc(t('fg_m_' + k))}</b><small>${esc(t('fg_m_' + k + '_p'))}</small></span></label>`).join('')}</div>`;
    hydrateIcons(box);
    box.querySelectorAll('input[name=fgm]').forEach(r => r.onchange = async () => {
      const { error: e } = await sb.from('forum_settings').update({ guest_mode: r.value, updated_at: new Date().toISOString() }).eq('id', 1);
      if (e) { toast(niceError(e), 'err'); return draw(m); }
      toast(t('fg_saved')); draw(r.value);
    });
  };
  draw(data.guest_mode);
}

/* ---------- Category ---------- */
async function openCategory(slug) {
  const c = catBySlug(slug);
  if (!c) return openHome();
  const h0 = location.hash;
  const { data } = await sb.from('forum_threads').select('*').eq('category_id', c.id)
    .order('pinned', { ascending: false }).order('last_activity_at', { ascending: false }).limit(200);
  const threads = data || [];
  await loadPeople(threads.map(x => x.author_id));
  if (location.hash !== h0) return;
  const canPost = !muted() && (!c.staff_only || staff());
  $('main').innerHTML = `
    <div class="page-h"><div><a href="#" class="back-link">${icon('arrowLeft', 16)} ${esc(t('forum'))}</a>
      <h1>${esc(catName(c))}</h1></div>
      ${canPost ? `<a class="btn" href="#new/${esc(c.slug)}">${icon('plus', 17)} ${esc(t('new_topic'))}</a>` : ''}</div>
    <div class="card"><div class="threads">${threads.length ? threads.map(threadRow).join('') : emptyState('chat', t('no_topics'))}</div></div>`;
  fillAvatars($('main'));
}

/* ---------- New topic ---------- */
function openNew(slug) {
  if (muted()) return openHome();
  const cats = CATS.filter(c => !c.staff_only || staff());
  $('main').innerHTML = `
    <div class="page-h"><div><a href="#" class="back-link">${icon('arrowLeft', 16)} ${esc(t('forum'))}</a><h1>${esc(t('new_topic'))}</h1></div></div>
    <div class="grid cols-main">
      <div class="card"><div class="fgrid one">
        <div><label for="nCat">${esc(t('category'))}</label><select id="nCat">${cats.map(c => `<option value="${c.id}" ${c.slug === slug ? 'selected' : ''}>${esc(catName(c))}</option>`).join('')}</select></div>
        <div><label for="nTitle">${esc(t('topic_title'))}</label><input id="nTitle" maxlength="160" placeholder="${esc(t('topic_title_ph'))}"></div>
        <div><label for="nBody">${esc(t('message'))}</label><textarea id="nBody" style="min-height:200px" maxlength="5000" placeholder="${esc(t('topic_body_ph'))}"></textarea>
          <div class="hint">${esc(t('format_hint'))}</div></div>
        <div style="text-align:right"><button class="btn" id="nGo">${icon('send', 17)} ${esc(t('post_topic'))}</button></div>
      </div></div>
      <aside class="card rules"><b>${esc(t('rules_h'))}</b><ul>${['rule1', 'rule2', 'rule3', 'rule4'].map(k => `<li>${esc(t(k))}</li>`).join('')}</ul></aside>
    </div>`;
  $('nGo').addEventListener('click', async () => {
    const title = $('nTitle').value.trim(), body = $('nBody').value.trim();
    if (title.length < 3) { $('nTitle').focus(); return toast(t('v_topic_title'), 'err'); }
    if (!body) { $('nBody').focus(); return toast(t('empty_message'), 'err'); }
    $('nGo').disabled = true;
    const { data, error } = await sb.from('forum_threads').insert({ category_id: +$('nCat').value, title }).select('id').single();
    if (error) { $('nGo').disabled = false; return toast(niceError(error), 'err'); }
    const r = await sb.from('forum_posts').insert({ thread_id: data.id, body, is_first: true });
    if (r.error) { await sb.from('forum_threads').delete().eq('id', data.id); $('nGo').disabled = false; return toast(niceError(r.error), 'err'); }
    location.hash = '#t/' + data.id;
  });
}

/* ---------- Thread ---------- */
async function openThread(id) {
  const h0 = location.hash;
  const [th, ps] = await Promise.all([
    sb.from('forum_threads').select('*').eq('id', id).maybeSingle(),
    sb.from('forum_posts').select('*').eq('thread_id', id).order('created_at')
  ]);
  if (location.hash !== h0) return;   // another page was opened meanwhile
  if (!th.data) { $('main').innerHTML = `<div class="card">${emptyState('lock', t('not_available_l'))}</div>`; return; }
  TH = th.data; POSTS = ps.data || [];
  const ids = POSTS.map(p => p.id);
  const lk = ids.length ? await sb.from('forum_likes').select('post_id').eq('user_id', ME.user.id).in('post_id', ids) : { data: [] };
  MYLIKES = new Set((lk.data || []).map(x => x.post_id));
  await loadPeople([TH.author_id, ...POSTS.map(p => p.author_id)]);
  if (location.hash !== h0) return;
  renderThread();
}

function postHtml(p) {
  const a = who(p), mine = !!p.author_id && p.author_id === ME.user.id;
  const isBest = TH.solved_post_id === p.id;
  const canBest = !p.is_first && (TH.author_id === ME.user.id || staff());
  return `<article class="card post ${isBest ? 'best' : ''} ${p.hidden ? 'is-hidden' : ''}" id="p${p.id}" data-pid="${p.id}">
    ${a.id ? `<a href="profile.html?id=${a.id}">${avatarHtml(a)}</a>` : avatarHtml(a)}
    <div style="min-width:0">
      <div class="post-head">${a.id ? `<a href="profile.html?id=${a.id}">${esc(a.full_name)}</a>` : `<b>${esc(a.full_name)}</b>`}${roleTag(a)}
        ${a.class_name && (a.role === 'student' || a.role === 'guest') ? `<span class="muted">${esc(a.class_name)}</span>` : ''}
        <span class="muted">· ${esc(timeAgo(p.created_at))}${p.edited_at ? ' · ' + esc(t('edited')) : ''}</span>
        ${isBest ? `<span class="best-label">${icon('check', 14)} ${esc(t('best_answer'))}</span>` : ''}
        ${p.hidden ? `<span class="tag hid">${icon('eyeOff', 12)} ${esc(t('hidden'))}</span>` : ''}</div>
      <div class="rich" data-body>${richText(p.body)}</div>
      <div class="post-acts">
        <button class="act ${MYLIKES.has(p.id) ? 'liked' : ''}" data-act="like">${icon('heart', 15)} ${p.like_count || ''}</button>
        ${!TH.locked && !muted() ? `<button class="act" data-act="reply">${icon('reply', 15)} ${esc(t('reply'))}</button>` : ''}
        ${canBest ? `<button class="act" data-act="best">${icon('check', 15)} ${esc(t(isBest ? 'unmark_best' : 'mark_best'))}</button>` : ''}
        ${mine && !muted() ? `<button class="act" data-act="edit">${icon('edit', 15)} ${esc(t('edit'))}</button>` : ''}
        ${!mine ? `<button class="act danger" data-act="report">${icon('flag', 15)} ${esc(t('report'))}</button>` : ''}
        ${staff() ? `<button class="act danger" data-act="hide">${icon('eyeOff', 15)} ${esc(t(p.hidden ? 'unhide' : 'hide'))}</button>` : ''}
        ${(mine && !p.is_first) || (staff() && !p.is_first) ? `<button class="act danger" data-act="del">${icon('trash', 15)} ${esc(t('delete'))}</button>` : ''}
      </div>
    </div></article>`;
}

function renderThread() {
  const typed = $('replyBox')?.dataset.th === String(TH.id) ? $('replyText').value : '';   // a reply being written survives edit / hide / best answer
  const c = catById(TH.category_id);
  const first = POSTS.find(p => p.is_first);
  const replies = POSTS.filter(p => !p.is_first);
  const best = replies.find(p => p.id === TH.solved_post_id);
  const canDelThread = staff() || (TH.author_id === ME.user.id && TH.reply_count === 0);
  $('main').innerHTML = `
    <div class="lesson-view" style="max-width:900px">
      <a href="${c ? '#c/' + esc(c.slug) : '#'}" class="back-link">${icon('arrowLeft', 16)} ${esc(c ? catName(c) : t('forum'))}</a>
      <div class="lv-head"><div>
        <h1 style="margin:4px 0">${esc(TH.title)}</h1>
        <div class="qc-meta">${TH.pinned ? `<span class="tag pin">${icon('pinIcon', 12)} ${esc(t('pinned'))}</span>` : ''}
          ${TH.solved_post_id ? `<span class="tag solved">${icon('check', 12)} ${esc(t('solved'))}</span>` : ''}
          ${TH.locked ? `<span class="tag lock">${icon('lock', 12)} ${esc(t('locked'))}</span>` : ''}
          ${TH.hidden ? `<span class="tag hid">${icon('eyeOff', 12)} ${esc(t('hidden'))}</span>` : ''}
          <span>${icon('chat', 14)} ${esc(t('n_replies', { n: TH.reply_count }))}</span></div></div>
        ${staff() || canDelThread ? `<div class="mod-bar">
          ${staff() ? `<button class="btn ghost sm" data-tact="pin">${icon('pinIcon', 15)} ${esc(t(TH.pinned ? 'unpin' : 'pin'))}</button>
            <button class="btn ghost sm" data-tact="lock">${icon('lock', 15)} ${esc(t(TH.locked ? 'unlock' : 'lock'))}</button>
            <button class="btn ghost sm" data-tact="hideT">${icon('eyeOff', 15)} ${esc(t(TH.hidden ? 'unhide' : 'hide'))}</button>` : ''}
          ${canDelThread ? `<button class="btn danger sm" data-tact="delT">${icon('trash', 15)} ${esc(t('delete'))}</button>` : ''}</div>` : ''}
      </div>
      ${first ? postHtml(first) : ''}
      ${best ? `<div class="best-label">${icon('check', 15)} ${esc(t('best_answer'))}</div>${postHtml(best)}` : ''}
      ${replies.length ? `<h3 style="font-family:Inter;font-size:15px;margin:6px 0 0">${esc(t('n_replies', { n: replies.length }))}</h3>` : ''}
      ${replies.filter(p => p !== best).map(postHtml).join('')}
      ${TH.locked ? `<div class="notice-bar">${icon('lock', 17)} <span>${esc(t('thread_locked'))}</span></div>`
        : muted() ? `<div class="notice-bar">${icon('mute', 17)} <span>${esc(t('you_are_muted', { x: fmtDate(ME.profile.muted_until) }))}</span></div>`
        : `<div class="card reply-box" id="replyBox" data-th="${TH.id}"><label for="replyText">${esc(t('your_reply'))}</label>
            <textarea id="replyText" maxlength="5000" placeholder="${esc(t('reply_ph'))}"></textarea>
            <div class="row-between mt"><span class="hint">${esc(t('format_hint'))}</span>
            <button class="btn" id="sendReply">${icon('send', 16)} ${esc(t('reply'))}</button></div></div>`}
    </div>`;
  fillAvatars($('main'));
  if (typed && $('replyText')) $('replyText').value = typed;
  $('sendReply')?.addEventListener('click', sendReply);
}

async function sendReply() {
  const body = $('replyText').value.trim();
  if (!body) return toast(t('empty_message'), 'err');
  $('sendReply').disabled = true;
  const { error } = await sb.from('forum_posts').insert({ thread_id: TH.id, body });
  if (error) { if ($('sendReply')) $('sendReply').disabled = false; return toast(niceError(error), 'err'); }
  if ($('replyText')) $('replyText').value = '';
  await openThread(TH.id);
  document.querySelector('.post:last-of-type')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

$('main').addEventListener('click', async (e) => {
  const tb = e.target.closest('[data-tact]');
  if (tb) return threadAction(tb.dataset.tact);
  const b = e.target.closest('[data-act]'); if (!b) return;
  const pid = +b.closest('[data-pid]').dataset.pid, p = POSTS.find(x => x.id === pid);
  switch (b.dataset.act) {
    case 'like': {
      const liked = MYLIKES.has(pid);
      const r = liked ? await sb.from('forum_likes').delete().eq('post_id', pid).eq('user_id', ME.user.id)
                      : await sb.from('forum_likes').insert({ post_id: pid });
      if (r.error) return toast(niceError(r.error), 'err');
      liked ? MYLIKES.delete(pid) : MYLIKES.add(pid);
      p.like_count = (p.like_count || 0) + (liked ? -1 : 1);
      b.classList.toggle('liked', !liked);
      b.innerHTML = icon('heart', 15) + ' ' + (p.like_count || '');
      return;
    }
    case 'reply': {
      const box = $('replyText'); if (!box) return;
      const name = who(p).full_name;
      box.value = (box.value ? box.value + '\n' : '') + '@' + name + ', ';
      box.focus(); box.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    case 'best': {
      const { error } = await sb.from('forum_threads').update({ solved_post_id: TH.solved_post_id === pid ? null : pid }).eq('id', TH.id);
      if (error) return toast(niceError(error), 'err');
      return openThread(TH.id);
    }
    case 'edit': {
      const bodyEl = b.closest('.post').querySelector('[data-body]');
      bodyEl.innerHTML = `<textarea maxlength="5000" style="min-height:120px">${esc(p.body)}</textarea>
        <div class="filters mt"><button class="btn sm" data-save>${esc(t('save'))}</button><button class="btn ghost sm" data-cancel>${esc(t('cancel'))}</button></div>`;
      bodyEl.querySelector('[data-cancel]').onclick = () => renderThread();
      bodyEl.querySelector('[data-save]').onclick = async () => {
        const body = bodyEl.querySelector('textarea').value.trim();
        if (!body) return toast(t('empty_message'), 'err');
        const { error } = await sb.from('forum_posts').update({ body }).eq('id', pid);
        if (error) return toast(niceError(error), 'err');
        openThread(TH.id);
      };
      return;
    }
    case 'report':
      reportPostId = pid; $('reportReason').value = ''; $('reportDlg').showModal(); return;
    case 'hide': {
      const { error } = await sb.from('forum_posts').update({ hidden: !p.hidden }).eq('id', pid);
      if (error) return toast(niceError(error), 'err');
      return openThread(TH.id);
    }
    case 'del': {
      if (!(await ask(t('confirm_del_post'), { key: 'confirm_del_post' }))) return;
      const { error } = await sb.from('forum_posts').delete().eq('id', pid);
      if (error) return toast(niceError(error), 'err');
      return openThread(TH.id);
    }
  }
});

async function threadAction(kind) {
  if (kind === 'delT') {
    if (!(await ask(t('confirm_del_topic'), { key: 'confirm_del_topic' }))) return;
    const { error } = await sb.from('forum_threads').delete().eq('id', TH.id);
    if (error) return toast(niceError(error), 'err');
    const c = catById(TH.category_id); location.hash = c ? '#c/' + c.slug : '';
    return;
  }
  const field = { pin: 'pinned', lock: 'locked', hideT: 'hidden' }[kind];
  const { error } = await sb.from('forum_threads').update({ [field]: !TH[field] }).eq('id', TH.id);
  if (error) return toast(niceError(error), 'err');
  openThread(TH.id);
}

$('reportForm').addEventListener('submit', async (e) => {
  if (e.submitter?.value !== 'save') return;
  e.preventDefault();
  const { error } = await sb.from('forum_reports').insert({ post_id: reportPostId, reason: $('reportReason').value.trim() || null });
  $('reportDlg').close();
  if (error && !/duplicate|unique/i.test(error.message)) return toast(niceError(error), 'err');
  toast(t('report_sent'));
});
