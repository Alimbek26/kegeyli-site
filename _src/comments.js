// Comments under news posts and book chapters (kegeyliqm.uz). Data: Supabase functions in portal/sql/12-comment-replies.sql.
// Inlined by news.comments(); the texts come from the JSON block with id "ncm-tx".
(function () {
  var S = document.getElementById('comments'); if (!S) return;
  var T = JSON.parse(document.getElementById('ncm-tx').textContent), P = S.dataset.post, L = S.dataset.lang;
  var SB = 'https://giktgjvhfsijthmogjna.supabase.co', K = 'sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp', AK = 'sb-giktgjvhfsijthmogjna-auth-token';
  var list = S.querySelector('.ncm-list'), cnt = S.querySelector('.ncm-n'), f = S.querySelector('.ncm-f'), m = f.querySelector('.ncm-msg'),
      sortSel = S.querySelector('.ncm-sort'), fresh = S.querySelector('.ncm-fresh'), me = S.querySelector('.ncm-me');
  var data = [], sort = 'old', open = {}, shown = 0, seenMax = 0, staffName = null;
  function ls(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); localStorage.setItem(k, JSON.stringify(v)) } catch (_) { return null } }
  var mine = ls('kq-cmine') || {}, liked = ls('kq-clikes') || {}, voter = ls('kq-voter');
  if (!voter) { voter = 'v' + Math.random().toString(36).slice(2) + Date.now().toString(36); ls('kq-voter', voter) }

  // ----- portal login (staff write with a "School" badge) -----
  function token() {
    var s = ls(AK); if (!s || !s.access_token || !s.refresh_token) return Promise.resolve(null);
    if (!s.expires_at || s.expires_at * 1e3 > Date.now() + 6e4) return Promise.resolve(s.access_token);
    return fetch(SB + '/auth/v1/token?grant_type=refresh_token', { method: 'POST', headers: { apikey: K, 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: s.refresh_token }) })
      .then(function (r) { return r.ok ? r.json() : null }).then(function (n) { if (!n) return null; if (!n.expires_at) n.expires_at = Math.floor(Date.now() / 1e3) + (n.expires_in || 3600); ls(AK, n); return n.access_token }).catch(function () { return null });
  }
  function rpc(fn, body, auth) {
    return (auth ? token() : Promise.resolve(null)).then(function (tk) {
      return fetch(SB + '/rest/v1/rpc/' + fn, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: K, Authorization: 'Bearer ' + (tk || K) }, body: JSON.stringify(body) })
        .then(function (r) { return r.ok ? r.text().then(function (t) { return t ? JSON.parse(t) : null }) : r.text().then(function (t) { throw new Error(t) }) });
    });
  }
  token().then(function (tk) {
    if (!tk) return; var sub = JSON.parse(atob(tk.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).sub;
    fetch(SB + '/rest/v1/profiles?select=full_name,role&id=eq.' + sub, { headers: { apikey: K, Authorization: 'Bearer ' + tk } }).then(function (r) { return r.ok ? r.json() : [] }).then(function (a) {
      var p = a[0]; if (!p || (p.role !== 'teacher' && p.role !== 'admin')) return;
      staffName = p.full_name || ''; me.innerHTML = badge() + ' ' + e(T.as_staff.replace('{n}', staffName)); me.hidden = false;
      if (staffName) { f.n.value = staffName; f.n.readOnly = true }
    }).catch(function () {});
  });

  // ----- helpers -----
  function e(x) { return String(x == null ? '' : x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] }) }
  function br(x) { return e(x).replace(/\n/g, '<br>') }
  function full(x) { try { return new Date(x).toLocaleString({ kaa: 'uz', en: 'en-GB', uz: 'uz', ru: 'ru' }[L], { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' }) } catch (_) { return '' } }
  function ago(x) {
    var s = (Date.now() - new Date(x).getTime()) / 1e3;
    if (s < 60) return T.now; if (s < 3600) return T.min.replace('{n}', Math.floor(s / 60)); if (s < 86400) return T.hour.replace('{n}', Math.floor(s / 3600));
    if (s < 7 * 86400) return T.day.replace('{n}', Math.floor(s / 86400));
    try { return new Date(x).toLocaleDateString({ kaa: 'uz', en: 'en-GB', uz: 'uz', ru: 'ru' }[L], { day: 'numeric', month: 'short', year: 'numeric' }) } catch (_) { return '' }
  }
  function col(n) { var h = 0; for (var i = 0; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) % 360; return 'hsl(' + h + ' 55% 42%)' }
  function badge() { return '<span class="ncm-staff" title="' + e(T.staff_t) + '"><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg>' + e(T.staff) + '</span>' }
  var IC = {
    heart: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg>',
    reply: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14L4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v5"/></svg>',
    flag: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22V4"/><path d="M4 4h13l-2 4 2 4H4"/></svg>'
  };

  // ----- render -----
  function one(c, isReply) {
    var my = mine[c.id], canEdit = my && !c.deleted && (Date.now() - new Date(c.created_at).getTime() < 15 * 6e4);
    var h = '<article class="ncm-c' + (isReply ? ' ncm-rep' : '') + (c.staff ? ' is-staff' : '') + (my ? ' is-mine' : '') + '" id="c-' + c.id + '" data-id="' + c.id + '">'
      + '<div class="ncm-av" aria-hidden="true" style="background:' + (c.deleted ? 'var(--line)' : c.staff ? 'var(--teal)' : col(c.name)) + '">' + (c.deleted ? '–' : e(c.name.trim().charAt(0).toUpperCase())) + '</div><div class="ncm-main">'
      + '<div class="ncm-h">' + (c.deleted ? '<b class="ncm-del-n">—</b>' : '<b>' + e(c.name) + '</b>' + (c.staff ? badge() : '')) + '<a class="ncm-t" href="#c-' + c.id + '" title="' + e(full(c.created_at)) + '"><time datetime="' + e(c.created_at) + '">' + e(ago(c.created_at)) + '</time></a>'
      + (c.edited ? '<small class="ncm-ed">· ' + e(T.edited) + '</small>' : '') + (my ? '<small class="ncm-you">' + e(T.you) + '</small>' : '') + '</div>';
    if (c.deleted) h += '<p class="ncm-del">' + e(T.deleted) + '</p>';
    else h += '<p class="ncm-b">' + (c.reply_to ? '<span class="ncm-at">@' + e(c.reply_to) + '</span> ' : '') + br(c.body) + '</p>';
    if (c.reply) h += '<div class="ncm-r"><b>' + badge() + ' ' + e(T.school) + '</b><p>' + br(c.reply) + '</p></div>';
    if (!c.deleted) h += '<div class="ncm-acts"><button type="button" class="ncm-a ncm-like' + (liked[c.id] ? ' on' : '') + '" data-a="like" aria-pressed="' + !!liked[c.id] + '" aria-label="' + e(T.like) + '">' + IC.heart + '<span>' + (c.likes || '') + '</span></button>'
      + '<button type="button" class="ncm-a" data-a="reply">' + IC.reply + '<span>' + e(T.reply) + '</span></button>'
      + (canEdit ? '<button type="button" class="ncm-a" data-a="edit">' + e(T.edit) + '</button>' : '')
      + (my ? '<button type="button" class="ncm-a" data-a="del">' + e(T.del) + '</button>' : '<button type="button" class="ncm-a ncm-rpt" data-a="report" title="' + e(T.report) + '" aria-label="' + e(T.report) + '">' + IC.flag + '</button>')
      + '</div>';
    return h + '<div class="ncm-slot"></div></div></article>';
  }
  function render() {
    var tops = data.filter(function (c) { return !c.parent_id }), kids = {};
    data.forEach(function (c) { if (c.parent_id) (kids[c.parent_id] = kids[c.parent_id] || []).push(c) });
    tops = tops.filter(function (c) { return !c.deleted || (kids[c.id] || []).length });
    var n = data.filter(function (c) { return !c.deleted }).length;
    cnt.textContent = n; cnt.hidden = !n; sortSel.parentNode.hidden = tops.length < 2;
    if (sort === 'new') tops.sort(function (a, b) { return b.id - a.id });
    else if (sort === 'top') tops.sort(function (a, b) { return (b.likes + (kids[b.id] || []).length) - (a.likes + (kids[a.id] || []).length) || a.id - b.id });
    else tops.sort(function (a, b) { return a.id - b.id });
    if (!tops.length) { list.innerHTML = '<p class="ncm-empty">' + e(T.none) + '</p>'; return }
    list.innerHTML = tops.map(function (c) {
      var k = (kids[c.id] || []).sort(function (a, b) { return a.id - b.id }), hide = k.length > 3 && !open[c.id] ? k.length - 2 : 0;
      return '<div class="ncm-th">' + one(c) + (k.length ? '<div class="ncm-kids">' + (hide ? '<button type="button" class="ncm-more" data-more="' + c.id + '">' + IC.reply + ' ' + e(T.more_r.replace('{n}', hide)) + '</button>' : '')
        + k.slice(hide).map(function (r) { return one(r, true) }).join('') + '</div>' : '') + '</div>';
    }).join('');
  }
  function load(focus) {
    return rpc('news_comment_thread', { p_post: P }).then(function (a) {
      data = a || []; seenMax = data.reduce(function (x, c) { return Math.max(x, c.id) }, 0); fresh.hidden = true;
      var id = focus || (location.hash.match(/^#c-(\d+)$/) || [])[1];
      var to = id && data.filter(function (c) { return c.id === +id })[0]; if (to && to.parent_id) open[to.parent_id] = 1;  // a link to a folded reply opens its thread
      render();
      if (id) { var el = document.getElementById('c-' + id); if (el) { if (!el.offsetParent) { var th = el.closest('.ncm-th'); open[th.querySelector('.ncm-c').dataset.id] = 1; render(); el = document.getElementById('c-' + id) } el.classList.add('ncm-hl'); el.scrollIntoView({ block: 'center', behavior: focus ? 'smooth' : 'auto' }); setTimeout(function () { el.classList.remove('ncm-hl') }, 2600) } }
    }).catch(function () { if (!data.length) list.innerHTML = '<p class="ncm-empty">' + e(T.none) + '</p>' });
  }
  // light check for new comments while the page is open (no re-render: open reply boxes stay)
  setInterval(function () {
    if (document.hidden || !shown) return;
    rpc('news_comment_thread', { p_post: P }).then(function (a) { if ((a || []).some(function (c) { return c.id > seenMax && !mine[c.id] })) fresh.hidden = false }).catch(function () {});
  }, 45000);
  fresh.addEventListener('click', function () { load() });
  sortSel.addEventListener('change', function () { sort = sortSel.value; render() });

  // ----- writing -----
  function err(t) { return /busy/.test(t) ? T.busy : /no_links/.test(t) ? T.links : /bad_name/.test(t) ? T.bad_name : /not_allowed/.test(t) ? T.too_late : T.err }
  function say(el, t, ok) { el.textContent = t; el.className = 'ncm-msg' + (ok ? ' ok' : ' bad'); el.hidden = false }
  function remember(n) { try { localStorage.setItem('kq-cname', n) } catch (_) {} }
  function savedName() { try { return localStorage.getItem('kq-cname') || '' } catch (_) { return '' } }
  function send(name, body, parent, msg, btn, done) {
    if (name.length < 2) return say(msg, T.need_name), false;
    if (body.length < 2) return false;
    if (/(https?:\/\/|www\.|t\.me\/)/i.test(body)) return say(msg, T.links), false;
    btn.disabled = true;
    rpc('post_news_comment', { p_post: P, p_name: name, p_body: body, p_lang: L, p_parent: parent || null }, true).then(function (r) {
      mine[r.id] = r.token; ls('kq-cmine', mine); if (!staffName) { remember(name); if (!f.n.value) f.n.value = name } done(); load(r.id);
    }).catch(function (x) { say(msg, err(x.message)) }).then(function () { btn.disabled = false });
    return true;
  }
  function counter(ta, out) { var u = function () { out.textContent = ta.value.length + '/1000'; out.classList.toggle('warn', ta.value.length > 900) }; ta.addEventListener('input', u); u() }
  function ctrlEnter(ta, form) { ta.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true })) } }) }
  counter(f.b, f.querySelector('.ncm-cc')); ctrlEnter(f.b, f);
  f.addEventListener('submit', function (ev) {
    ev.preventDefault(); if (f.w.value) return; m.hidden = true;
    send(f.n.value.trim(), f.b.value.trim(), null, m, f.querySelector('button[type=submit]'), function () { f.b.value = ''; f.b.dispatchEvent(new Event('input')); say(m, T.ok, 1) });
  });
  if (!f.n.value) f.n.value = savedName();

  function replyBox(c, art) {
    var slot = art.querySelector('.ncm-slot'); if (slot.firstChild) { slot.innerHTML = ''; return }
    S.querySelectorAll('.ncm-slot').forEach(function (s) { s.innerHTML = '' });
    slot.innerHTML = '<form class="ncm-f ncm-rf" novalidate><p class="ncm-to">' + IC.reply + ' ' + e(T.replying.replace('{n}', c.name)) + '</p>'
      + (staffName ? '' : '<input name="n" maxlength="60" required autocomplete="name" placeholder="' + e(T.name) + '" aria-label="' + e(T.name) + '">')
      + '<textarea name="b" rows="3" maxlength="1000" required placeholder="' + e(T.reply_ph) + '" aria-label="' + e(T.reply_ph) + '"></textarea>'
      + '<div class="ncm-act"><button class="btn p sm" type="submit">' + e(T.send) + '</button><button class="btn s sm" type="button" data-cancel>' + e(T.cancel) + '</button><small class="ncm-cc"></small><small class="ncm-kb">' + e(T.kb) + '</small></div><p class="ncm-msg" role="status" hidden></p></form>';
    var rf = slot.firstChild; if (rf.n) rf.n.value = f.n.value || savedName();
    counter(rf.b, rf.querySelector('.ncm-cc')); ctrlEnter(rf.b, rf); (rf.n && !rf.n.value ? rf.n : rf.b).focus();
    rf.querySelector('[data-cancel]').onclick = function () { slot.innerHTML = '' };
    rf.addEventListener('submit', function (ev) {
      ev.preventDefault(); var n = staffName || (rf.n ? rf.n.value.trim() : '');
      send(n, rf.b.value.trim(), c.id, rf.querySelector('.ncm-msg'), rf.querySelector('button[type=submit]'), function () { slot.innerHTML = '' });
    });
  }
  function editBox(c, art) {
    var p = art.querySelector('.ncm-b'); if (!p || art.querySelector('.ncm-ef')) return;
    var fm = document.createElement('form'); fm.className = 'ncm-f ncm-ef';
    fm.innerHTML = '<textarea name="b" rows="3" maxlength="1000" aria-label="' + e(T.edit) + '"></textarea><div class="ncm-act"><button class="btn p sm" type="submit">' + e(T.save) + '</button><button class="btn s sm" type="button" data-cancel>' + e(T.cancel) + '</button><small class="ncm-cc"></small></div><p class="ncm-msg" role="status" hidden></p>';
    fm.b.value = c.body; p.hidden = true; p.after(fm); counter(fm.b, fm.querySelector('.ncm-cc')); ctrlEnter(fm.b, fm); fm.b.focus();
    fm.querySelector('[data-cancel]').onclick = function () { fm.remove(); p.hidden = false };
    fm.addEventListener('submit', function (ev) {
      ev.preventDefault(); var b = fm.b.value.trim(); if (b.length < 2) return;
      rpc('edit_news_comment', { p_id: c.id, p_token: mine[c.id], p_body: b }).then(function () { load(c.id) }).catch(function (x) { say(fm.querySelector('.ncm-msg'), err(x.message)) });
    });
  }
  list.addEventListener('click', function (ev) {
    var mo = ev.target.closest('[data-more]'); if (mo) { open[mo.dataset.more] = 1; render(); return }
    var b = ev.target.closest('[data-a]'); if (!b) return;
    var art = b.closest('.ncm-c'), id = +art.dataset.id, c = data.filter(function (x) { return x.id === id })[0]; if (!c) return;
    var a = b.dataset.a;
    if (a === 'reply') replyBox(c, art);
    else if (a === 'edit') editBox(c, art);
    else if (a === 'like') {
      b.disabled = true;
      rpc('like_news_comment', { p_id: id, p_voter: voter }).then(function (r) {
        c.likes = r.likes; if (r.liked) liked[id] = 1; else delete liked[id]; ls('kq-clikes', liked);
        b.classList.toggle('on', r.liked); b.setAttribute('aria-pressed', r.liked); b.querySelector('span').textContent = r.likes || '';
        if (r.liked) { b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop') }
      }).catch(function () {}).then(function () { b.disabled = false });
    } else if (a === 'del') {
      if (!confirm(T.del_q)) return;
      rpc('delete_news_comment', { p_id: id, p_token: mine[id] }).then(function () { delete mine[id]; ls('kq-cmine', mine); load() }).catch(function () {});
    } else if (a === 'report') {
      if (!confirm(T.report_q)) return;
      rpc('report_news_comment', { p_id: id, p_voter: voter }).then(function () { b.outerHTML = '<small class="ncm-done">' + e(T.reported) + '</small>' }).catch(function () {});
    }
  });
  // relative times stay fresh
  setInterval(function () { S.querySelectorAll('.ncm-t time').forEach(function (t) { t.textContent = ago(t.getAttribute('datetime')) }) }, 60000);
  if ('IntersectionObserver' in window && !/^#c-\d+$/.test(location.hash)) { var o = new IntersectionObserver(function (x) { if (x[0].isIntersecting) { o.disconnect(); shown = 1; load() } }, { rootMargin: '400px' }); o.observe(S) }
  else { shown = 1; load() }
})();
