/* Chess page, part: TOURNAMENTS ("arena", inside the Online tab). Database: portal/sql/73-chess-plus.sql.
   Admins and teachers create a tournament; players join, press Play and are paired by the database with somebody
   who is also waiting. The page only asks chess_tour() every 3 seconds; when a game appears it opens it. */
(function () {
  'use strict';
  var X = window.CZX, T = X.T, D = X.D, $ = X.$, esc = X.esc, ON = X.ON;
  var TR = { id: null, st: null, list: null, listAt: 0, form: false, tab: 'table', err: '', pub: null };
  function when(iso) { try { return new Date(iso).toLocaleString(D.lang === 'kaa' ? 'ru' : D.lang, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); } catch (e) { return iso; } }
  function dur(s) { s = Math.max(0, s | 0); var d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60); return d ? d + ' ' + T.tr_d + ' ' + h + ' ' + T.tr_h : h ? h + ' ' + T.tr_h + ' ' + m + ' ' + T.min : m ? m + ' ' + T.min : s + ' s'; }
  function clock(s) { s = Math.max(0, s | 0); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
  function stateChip(t) { return t.state === 'running' ? '<span class="cz-chipst run">● ' + esc(T.tr_running) + ' · ' + clock(t.left) + '</span>' : t.state === 'planned' ? '<span class="cz-chipst">' + esc(T.tr_in.replace('{t}', dur(t.starts_in))) + '</span>' : '<span class="cz-chipst done">' + esc(T.tr_done) + '</span>'; }

  /* ----- list inside the lobby ----- */
  function loadList(force) {
    if (!force && Date.now() - TR.listAt < 15000) return drawList();
    TR.listAt = Date.now();
    X.rpcA('chess_tours_list').then(function (j) { TR.list = j; drawList(); }).catch(function () { TR.list = TR.list || null; drawList(); });
  }
  function drawList() {
    var el = $('czTours'); if (!el) return; var L = TR.list;
    if (!L) { el.innerHTML = ''; return; }
    var h = '<h4>🏆 ' + esc(T.tr_h4) + '</h4>';
    h += L.list.length ? '<ul class="cz-list">' + L.list.map(function (t) {
      return '<li' + (t.state === 'running' ? ' class="hot"' : '') + '><span><b>' + esc(t.name) + '</b><br><small>' + esc(when(t.starts_at)) + ' · ' + t.minutes + ' ' + esc(T.min) + ' · ' + X.tcText(t.base, t.inc) + ' · 👥 ' + t.players
        + (t.winner ? ' · 🥇 ' + esc(t.winner) : '') + '</small><br>' + stateChip(t) + '</span><button type="button" class="cz-b sm' + (t.state === 'running' ? ' p' : '') + '" data-act="tour" data-id="' + t.id + '">' + esc(t.state === 'done' ? T.view : t.joined ? T.tr_open : T.tr_join) + '</button></li>'; }).join('') + '</ul>'
      : '<p class="cz-note">' + esc(T.tr_none) + '</p>';
    if (L.staff) h += TR.form ? form() : '<div class="cz-row" style="margin-top:8px"><button type="button" class="cz-b sm t" data-act="tourform">＋ ' + esc(T.tr_new) + '</button></div>';
    el.innerHTML = h;
  }
  function pad(n) { return ('0' + n).slice(-2); }
  function form() {
    var d = new Date(Date.now() + 3600e3); d.setMinutes(0, 0, 0);
    var v = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + 'T' + pad(d.getHours()) + ':' + pad(d.getMinutes());
    var opt = function (a, sel) { return a.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === sel ? ' selected' : '') + '>' + esc(x[1]) + '</option>'; }).join(''); };
    return '<div class="cz-form" id="czTourForm"><label>' + esc(T.tr_f_name) + '<input class="cz-in" id="czTfName" maxlength="60" placeholder="' + esc(T.tr_f_ph) + '"></label>'
      + '<label>' + esc(T.tr_f_start) + '<input class="cz-in" id="czTfStart" type="datetime-local" value="' + v + '"></label>'
      + '<div class="cz-form2"><label>' + esc(T.tr_f_len) + '<select class="cz-in" id="czTfMin">' + opt([[20, '20 ' + T.min], [30, '30 ' + T.min], [45, '45 ' + T.min], [60, '60 ' + T.min], [90, '90 ' + T.min]], 45) + '</select></label>'
      + '<label>' + esc(T.time) + '<select class="cz-in" id="czTfTc">' + opt([['180+2', '3+2'], ['300+0', '5+0'], ['600+0', '10+0']], '300+0') + '</select></label></div>'
      + '<div class="cz-row"><button type="button" class="cz-b p" data-act="toursave">' + esc(T.tr_f_save) + '</button><button type="button" class="cz-b" data-act="tourform">' + esc(T.cancel) + '</button></div></div>';
  }

  /* ----- one tournament ----- */
  function open(id) { TR.id = id; TR.st = null; TR.err = ''; TR.tab = 'table'; X.onDraw(); poll(); }
  function close() { TR.id = null; TR.st = null; X.onDraw(); loadList(true); }
  function poll() {
    var id = TR.id; if (!id || ON.gid || X.mode() !== 'on') return;
    X.rpcA('chess_tour', { p_id: id }).then(function (j) {
      if (TR.id !== id) return;
      if (!j) { X.toast(T.gone); return close(); }
      apply(j);
    }).catch(function (e) { if (TR.id === id && !TR.st) { TR.err = X.errText(e); X.onDraw(); } });
  }
  function apply(j) {
    TR.st = j; TR.at = Date.now();
    if (j.me && j.me.game && !ON.gid) { X.sound('check'); X.openGame(j.me.game); return; }
    if (!ON.gid) X.onDraw();
  }
  function left() { var t = TR.st, gone = Math.floor((Date.now() - TR.at) / 1000); return { left: t.left - gone, in: t.starts_in - gone }; }
  X.tourDraw = function (box) {
    if (!TR.id) return false;
    var t = TR.st, h;
    if (TR.err) { box.innerHTML = '<p>' + esc(TR.err) + '</p><button type="button" class="cz-b" data-act="tourback">' + esc(T.lobby) + '</button>'; return true; }
    if (!t) { box.innerHTML = '<p>…</p>'; return true; }
    var L = left(), me = t.me;
    h = '<div class="cz-trhead"><b>🏆 ' + esc(t.name) + '</b><small>' + esc(when(t.starts_at)) + ' · ' + t.minutes + ' ' + esc(T.min) + ' · ' + X.tcText(t.base, t.inc) + (t.by ? ' · ' + esc(t.by) : '') + '</small></div>';
    if (t.state === 'planned') h += '<div class="cz-count"><b id="czTrClock">' + esc(dur(L.in)) + '</b><small>' + esc(T.tr_starts) + '</small></div>';
    else if (t.state === 'running') h += '<div class="cz-count run"><b id="czTrClock">' + clock(L.left) + '</b><small>' + esc(T.tr_left) + '</small></div>';
    else h += '<div class="cz-count done"><b>' + esc(t.state === 'cancelled' ? T.by_admin : T.tr_done) + '</b><small>' + (t.table[0] && t.state === 'done' ? '🥇 ' + esc(t.table[0].name) : '') + '</small></div>';
    if (t.state === 'planned' || t.state === 'running') {
      if (!me) h += '<div class="cz-row"><button type="button" class="cz-b p" data-act="tourjoin">✋ ' + esc(T.tr_join) + '</button></div>';
      else if (t.state === 'planned') h += '<p class="cz-note">✅ ' + esc(T.tr_joined) + '</p><div class="cz-row"><button type="button" class="cz-b sm" data-act="tourleave">' + esc(T.tr_leave) + '</button></div>';
      else if (me.waiting) h += '<div class="cz-banner"><span class="cz-pulse">⏳ ' + esc(T.tr_wait) + '</span><button type="button" class="cz-b sm" data-act="tourpause">' + esc(T.tr_pause) + '</button></div>';
      else h += '<div class="cz-row"><button type="button" class="cz-b p cz-big" data-act="tourplay">▶ ' + esc(T.tr_play) + '</button></div><p class="cz-note">' + esc(T.tr_how) + '</p>';
    }
    if (me) h += '<p class="cz-note" style="margin-top:8px">' + esc(T.tr_my.replace('{p}', +me.score).replace('{g}', me.games)) + '</p>';
    h += '<div class="cz-tabs" style="margin-top:10px"><button type="button" class="cz-chip" data-act="tourtab" data-id="table" aria-pressed="' + (TR.tab === 'table') + '">' + esc(T.tr_table) + '</button>'
      + '<button type="button" class="cz-chip" data-act="tourtab" data-id="classes" aria-pressed="' + (TR.tab === 'classes') + '">' + esc(T.lb_class) + '</button>'
      + (t.live.length ? '<button type="button" class="cz-chip" data-act="tourtab" data-id="live" aria-pressed="' + (TR.tab === 'live') + '">' + esc(T.live_h) + ' (' + t.live.length + ')</button>' : '') + '</div>';
    if (TR.tab === 'live' && t.live.length) h += '<ul class="cz-list">' + t.live.map(function (g) { return '<li><span>' + esc(g.white.name) + ' – ' + esc(g.black.name) + '</span><button type="button" class="cz-b sm" data-act="open" data-id="' + g.id + '">👀 ' + esc(T.watch) + '</button></li>'; }).join('') + '</ul>';
    else if (TR.tab === 'classes') h += classTable(t.classes);
    else h += standings(t.table, X.myId());
    h += '<div class="cz-row" style="margin-top:12px"><button type="button" class="cz-b" data-act="tourback">← ' + esc(T.lobby) + '</button>'
      + (t.mine && (t.state === 'planned' || t.state === 'running') ? '<button type="button" class="cz-b sm" data-act="tourcancel">' + esc(T.tr_cancel) + '</button>' : '') + '</div>';
    box.innerHTML = h; return true;
  };
  function standings(rows, me) {
    if (!rows.length) return '<p class="cz-note">' + esc(T.tr_nobody) + '</p>';
    return '<div class="cz-tw"><table class="cz-t"><thead><tr><th>#</th><th>' + esc(T.lb_name) + '</th><th>' + esc(T.lb_cls) + '</th><th class="num">' + esc(T.lb_pts) + '</th><th class="num">' + esc(T.games) + '</th></tr></thead><tbody>'
      + rows.map(function (r, k) { return '<tr' + (r.id === me ? ' class="me"' : '') + '><td>' + (k < 3 && +r.score > 0 ? ['🥇', '🥈', '🥉'][k] : k + 1) + '</td><td class="n">' + esc(r.name) + (r.playing ? ' <span title="' + esc(T.live_h) + '">♟</span>' : r.waiting ? ' <span title="' + esc(T.tr_wait) + '">⏳</span>' : '') + '</td><td>' + esc(X.clsName(r.cls)) + '</td><td class="num r">' + (+r.score) + '</td><td class="num">' + r.games + '</td></tr>'; }).join('') + '</tbody></table></div>';
  }
  function classTable(rows) {
    if (!rows.length) return '<p class="cz-note">' + esc(T.tr_nobody) + '</p>';
    return '<div class="cz-tw"><table class="cz-t"><thead><tr><th>#</th><th>' + esc(T.lb_cls) + '</th><th class="num">' + esc(T.lb_pts) + '</th><th class="num">' + esc(T.lb_players) + '</th></tr></thead><tbody>'
      + rows.map(function (r, k) { return '<tr><td>' + (k < 3 && +r.pts > 0 ? ['🥇', '🥈', '🥉'][k] : k + 1) + '</td><td class="n">' + esc(r.cls) + '</td><td class="num r">' + (+r.pts) + '</td><td class="num">' + r.players + '</td></tr>'; }).join('') + '</tbody></table></div><p class="cz-note" style="margin-top:6px">' + esc(T.tr_classnote) + '</p>';
  }
  X.tourClick = function (a, id, b) {
    var fail = function (e) { X.toast(X.errText(e)); };
    if (a === 'tour' || a === 'totour') { if (ON.gid) { X.toLobby(); } open(id); }
    else if (a === 'tourback') close();
    else if (a === 'tourform') { TR.form = !TR.form; drawList(); }
    else if (a === 'toursave') {
      var nm = $('czTfName').value.trim(), st = new Date($('czTfStart').value), tc = $('czTfTc').value.split('+');
      if (nm.length < 3) { $('czTfName').focus(); return true; }
      if (isNaN(st)) { $('czTfStart').focus(); return true; }
      X.rpcA('chess_tour_new', { p_name: nm, p_starts: st.toISOString(), p_minutes: +$('czTfMin').value, p_base: +tc[0], p_inc: +tc[1] }).then(function (nid) { TR.form = false; TR.pub = null; open(nid); })
        .catch(function (e) { X.toast(e && e.message === 'bad_start' ? T.tr_e_start : X.errText(e)); });
    }
    else if (a === 'tourjoin') X.rpcA('chess_tour_join', { p_id: TR.id, p_on: true }).then(poll, fail);
    else if (a === 'tourleave') X.rpcA('chess_tour_join', { p_id: TR.id, p_on: false }).then(poll, fail);
    else if (a === 'tourplay') X.rpcA('chess_tour_ready', { p_id: TR.id, p_on: true }).then(apply, fail);
    else if (a === 'tourpause') X.rpcA('chess_tour_ready', { p_id: TR.id, p_on: false }).then(apply, fail);
    else if (a === 'tourtab') { TR.tab = id; X.onDraw(); }
    else if (a === 'tourcancel') { if (window.confirm(T.tr_cancel_q)) X.rpcA('chess_tour_cancel', { p_id: TR.id }).then(close, fail); }
    else if (a === 'lobby' && TR.id && ON.st && ON.st.tour) { X.toLobby(); return true; }      // after a tournament game: back to the tournament
    else return false;
    return true;
  };
  X.HOOKS.lobby.push(function () { loadList(false); });
  $('czTileTr').addEventListener('click', function () { var id = this.dataset.tid; if (id && X.signedIn() && !ON.gid) open(id); });
  X.HOOKS.mode.push(function (m) { if (m !== 'on') return; var q = /[?&]t=([0-9a-f-]{36})/i.exec(location.search); if (q && !TR.used) { TR.used = true; TR.id = q[1]; } });
  setInterval(function () {
    if (X.mode() !== 'on' || document.hidden || !TR.id || ON.gid) return;
    var c = $('czTrClock'), t = TR.st;
    if (c && t) { var L = left(); c.textContent = t.state === 'running' ? clock(L.left) : dur(L.in); if ((t.state === 'running' && L.left <= 0) || (t.state === 'planned' && L.in <= 0)) return poll(); }
    if (!TR.tick) TR.tick = 0; if (++TR.tick % 3 === 0) poll();
  }, 1000);

  /* ----- public: leaderboard tab + the strip at the top ----- */
  function pub() { if (TR.pub && Date.now() - TR.pub.at < 30000) return Promise.resolve(TR.pub.j); return X.call('chess_tour_public', {}).then(function (j) { TR.pub = { at: Date.now(), j: j }; return j; }); }
  X.LBX.tour = function (box) {
    box.innerHTML = '<p style="margin:12px">…</p>';
    pub().then(function (t) {
      if (X.LB.tab !== 'tour') return;
      if (!t) { box.innerHTML = '<p style="margin:12px">' + esc(T.tr_none) + '</p>'; return; }
      box.innerHTML = '<div class="cz-trpub"><b>🏆 ' + esc(t.name) + '</b> ' + stateChip(t) + '<br><small>' + esc(when(t.starts_at)) + ' · ' + t.minutes + ' ' + esc(T.min) + ' · ' + X.tcText(t.base, t.inc) + '</small></div>'
        + standings(t.table, X.myId()).replace('class="cz-tw"', 'class="cz-tw cz-flat"') + (t.classes.length ? '<h4 class="cz-h4">' + esc(T.lb_class) + '</h4>' + classTable(t.classes).replace('class="cz-tw"', 'class="cz-tw cz-flat"') : '');
    }).catch(function () { if (X.LB.tab === 'tour') box.innerHTML = '<p style="margin:12px">' + esc(T.tr_none) + '</p>'; });
  };
  X.tourTile = function () {
    pub().then(function (t) {
      var el = $('czTileTr'); if (!el || !t) return;
      el.querySelector('b').textContent = t.name;
      el.querySelector('small').textContent = t.state === 'running' ? '● ' + T.tr_running + ' · ' + clock(t.left) : t.state === 'planned' ? T.tr_in.replace('{t}', dur(t.starts_in)) : '🥇 ' + (t.table[0] ? t.table[0].name : T.tr_done);
      el.classList.toggle('live', t.state === 'running'); el.dataset.tid = t.id;
    }).catch(function () { /* the tile keeps its plain text */ });
  };
})();
