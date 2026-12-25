/* Chess page, part: DAILY PUZZLE (mode "pz"). The answer never reaches the page: every move is sent to
   chess_puzzle_move() (portal/sql/73-chess-plus.sql), which says right/wrong and gives the defender's reply.
   Visitors may solve too (their streak is kept on the device); members get points and a place on the board. */
(function () {
  'use strict';
  var X = window.CZX, T = X.T, D = X.D, C = X.C, G = X.G, $ = X.$, esc = X.esc;
  var PZ = { data: null, day: null, step: 0, busy: false, done: false, shown: false, mistakes: 0, moves: [], err: '', last: null, rq: 0 };
  var LK = 'cz_pz_v1';
  function local() { return X.ls(LK) || { d: {} }; }
  function saveLocal(day, o) { var l = local(); l.d[day] = o; var k = Object.keys(l.d).sort(); while (k.length > 120) delete l.d[k.shift()]; X.ls(LK, l); }
  function addDays(day, n) { var d = new Date(day + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }
  function localStreak(today) { var l = local().d, d = l[today] && l[today].ok ? today : addDays(today, -1), n = 0; while (l[d] && l[d].ok) { n++; d = addDays(d, -1); } return n; }
  function niceDay(day) { try { return new Date(day + 'T12:00:00Z').toLocaleDateString(D.lang === 'kaa' ? 'ru' : D.lang, { day: 'numeric', month: 'long', timeZone: 'UTC' }); } catch (e) { return day; } }

  // an answer that comes after another puzzle was opened, or after going to another tab (its board must stay)
  function away(rq) { return rq !== PZ.rq || X.mode() !== 'pz'; }
  function load(day) {
    var rq = ++PZ.rq; PZ.busy = true; PZ.err = ''; PZ.data = null; draw();
    return X.rpcMaybe('chess_puzzle', { p_day: day || null }).then(function (j) {
      if (away(rq)) return;
      PZ.busy = false;
      if (!j) { PZ.err = T.pz_none; draw(); return; }
      PZ.data = j; PZ.day = j.day; PZ.shown = false; PZ.last = null; PZ.points = null;
      var mine = j.mine, loc = local().d[j.day], played = mine ? mine.played : (loc && loc.m) || '';
      PZ.moves = played ? played.split(' ') : []; PZ.step = Math.ceil(PZ.moves.length / 2);
      PZ.mistakes = mine ? mine.mistakes : (loc && loc.x) || 0;
      PZ.done = mine ? (mine.solved || mine.gave_up) : !!(loc && (loc.ok || loc.up));
      PZ.shown = mine ? mine.gave_up : !!(loc && loc.up);
      X.setGame(PZ.moves.join(' '), j.fen); G.orient = new C.Game(j.fen).turn; X.render(); draw(); tile();
    }).catch(function (e) { if (away(rq)) return; PZ.busy = false; PZ.err = /chess_puzzle|schema cache|PGRST202|42883/.test((e && e.message || '') + (e && e.code || '')) ? T.pz_none : T.on_err; draw(); });
  }
  function keep(ok, up) { if (!PZ.data.member || PZ.day !== PZ.data.today) saveLocal(PZ.day, { m: PZ.moves.join(' '), x: PZ.mistakes, ok: !!ok, up: !!up }); }
  function human(m) {
    var u = C.uci(m), step = PZ.step, day = PZ.day, rq = PZ.rq;
    X.play(m); PZ.busy = true; draw();
    X.rpcMaybe('chess_puzzle_move', { p_day: day, p_step: step, p_uci: u }).then(function (j) {
      if (rq !== PZ.rq) return;
      if (X.mode() !== 'pz') {         // gone to another tab: only remember the result
        if (j.ok) { PZ.moves.push(u); if (!j.done && j.reply) PZ.moves.push(j.reply); } else PZ.mistakes++;
        keep(j.ok && j.done); return;
      }
      if (!j.ok) {
        PZ.mistakes++; PZ.last = 'bad'; X.sound('cap');
        var w = $('czWrap'); w.classList.remove('cz-shake'); void w.offsetWidth; w.classList.add('cz-shake');
        setTimeout(function () { if (away(rq)) return; X.setGame(PZ.moves.join(' '), PZ.data.fen); PZ.busy = false; X.render(); draw(); }, 550);
        keep(false); return;
      }
      PZ.moves.push(u); PZ.step++; PZ.last = 'ok';
      if (j.done) {
        PZ.done = true; PZ.busy = false; PZ.points = j.points; if (j.streak != null) PZ.data.streak = j.streak;
        if (PZ.data.mine) { PZ.data.mine.solved = true; PZ.data.mine.points = j.points || PZ.data.mine.points; }
        keep(true); X.sound('end'); party(); X.render(); draw(); tile(); if (j.points) { X.LB.cache.pz = null; if (X.LB.tab === 'pz') X.lbLoad(true); }
        return;
      }
      setTimeout(function () {
        if (rq !== PZ.rq) return;
        if (X.mode() !== 'pz') { PZ.moves.push(j.reply); keep(false); return; }
        var r = G.g.fromUci(j.reply); if (r) { X.play(r); PZ.moves.push(j.reply); }
        PZ.busy = false; keep(false); X.render(); draw();
      }, 420);
    }).catch(function () { if (away(rq)) return; X.setGame(PZ.moves.join(' '), PZ.data.fen); PZ.busy = false; X.toast(T.on_err); X.render(); draw(); });
  }
  function showAnswer() {
    var day = PZ.day, today = day === PZ.data.today, rq = PZ.rq;
    if (today && PZ.data.member && !PZ.done && !window.confirm(T.pz_show_q)) return;
    PZ.busy = true;
    X.rpcMaybe('chess_puzzle_show', { p_day: day }).then(function (sol) {
      if (away(rq)) return;
      var all = String(sol).split(' '), i = PZ.moves.length;
      PZ.done = true; PZ.shown = true; if (PZ.data.mine && !PZ.data.mine.solved) PZ.data.mine.gave_up = true;
      (function next() {
        if (away(rq)) return;
        if (i >= all.length) { PZ.busy = false; PZ.moves = all; if (!local().d[day] || !local().d[day].ok) keep(false, true); X.render(); draw(); return; }
        var m = G.g.fromUci(all[i++]); if (m) X.play(m); setTimeout(next, 700);
      })();
    }).catch(function () { if (away(rq)) return; PZ.busy = false; X.toast(T.on_err); });
  }
  function party() {           // a few falling stars on the board when a puzzle is solved
    var w = $('czWrap'), i, s; for (i = 0; i < 14; i++) { s = document.createElement('i'); s.className = 'cz-conf'; s.textContent = ['⭐', '✨', '🎉'][i % 3]; s.style.left = (6 + Math.random() * 86) + '%'; s.style.animationDelay = (Math.random() * 0.5) + 's'; w.appendChild(s); (function (e) { setTimeout(function () { e.remove(); }, 2300); })(s); }
  }
  function streak() { return PZ.data ? (PZ.data.member ? PZ.data.streak || 0 : localStreak(PZ.data.today)) : 0; }
  function untilNext() {       // time left to the next puzzle (midnight in Tashkent, UTC+5)
    var now = new Date(), t = new Date(now.getTime() + 5 * 3600e3), left = 86400 - (t.getUTCHours() * 3600 + t.getUTCMinutes() * 60 + t.getUTCSeconds());
    return Math.floor(left / 3600) + ':' + ('0' + Math.floor(left % 3600 / 60)).slice(-2);
  }
  function draw() {
    var box = $('czPz'), d = PZ.data, h = '';
    if (X.mode() !== 'pz') return;
    if (PZ.err) { box.innerHTML = '<p>' + esc(PZ.err) + '</p><button type="button" class="cz-b" data-pz="retry">↻</button>'; return; }
    if (!d) { box.innerHTML = '<p>…</p>'; return; }
    var today = d.day === d.today, side = new C.Game(d.fen).turn, st = streak();
    h += '<div class="cz-pzhead"><div><b>#' + d.no + '</b><small>' + esc(today ? T.pz_today : niceDay(d.day)) + '</small></div>'
      + '<div class="cz-fire' + (st ? ' on' : '') + '"><b>🔥 ' + st + '</b><small>' + esc(T.pz_streak) + '</small></div></div>';
    h += '<p class="cz-pzgoal"><span class="cz-dot' + (side ? ' b' : '') + '"></span> <b>' + esc(side ? T.pz_b : T.pz_w) + '</b> — ' + esc(T['pz_m' + d.mate]) + '</p>';
    var dots = ''; for (var i = 0; i < d.mate; i++) dots += '<i class="' + (i < PZ.step ? 'ok' : '') + '"></i>';
    h += '<div class="cz-pzdots" aria-hidden="true">' + dots + '</div>';
    if (PZ.done && !PZ.shown) {
      var pts = d.mine && today ? (PZ.points || d.mine.points) : 0;
      h += '<div class="cz-banner ok"><span>✅ ' + esc(T.pz_solved) + (pts ? ' <b>+' + pts + '</b> ' + esc(T.pz_pts) : '') + (PZ.mistakes ? ' · ' + esc(T.pz_mist.replace('{n}', PZ.mistakes)) : ' · ' + esc(T.pz_clean)) + '</span></div>';
    } else if (PZ.shown) h += '<div class="cz-banner"><span>👀 ' + esc(T.pz_shown) + '</span></div>';
    else if (PZ.last === 'bad') h += '<p class="cz-pzmsg bad">✖ ' + esc(T.pz_wrong) + '</p>';
    else if (PZ.last === 'ok') h += '<p class="cz-pzmsg ok">✔ ' + esc(T.pz_right) + '</p>';
    else h += '<p class="cz-pzmsg">' + esc(T.pz_hint) + '</p>';
    if (PZ.done && today) h += '<p class="cz-note">⏳ ' + esc(T.pz_next.replace('{t}', untilNext())) + '</p>';
    if (!d.member) h += '<p class="cz-note">' + esc(X.signedIn() ? T.on_wait : T.pz_guest) + (X.signedIn() ? '' : ' <a href="/portal/index.html?lang=' + D.lang + '&next=' + encodeURIComponent(location.pathname + '?puzzle') + '">' + esc(T.on_in) + '</a>') + '</p>';
    h += '<div class="cz-row">' + (PZ.done ? '' : '<button type="button" class="cz-b" data-pz="show"' + (PZ.busy ? ' disabled' : '') + '>👀 ' + esc(T.pz_show) + '</button>')
      + (PZ.done && !today ? '<button type="button" class="cz-b" data-pz="again">↺ ' + esc(T.pz_again) + '</button>' : '') + '</div>';
    h += '<div class="cz-pznav"><button type="button" class="cz-ib" data-pz="prev"' + (d.day <= d.first ? ' disabled' : '') + ' aria-label="' + esc(T.pz_prev) + '">◀</button>'
      + '<span>' + esc(niceDay(d.day)) + '</span><button type="button" class="cz-ib" data-pz="next"' + (today ? ' disabled' : '') + ' aria-label="' + esc(T.pz_nextd) + '">▶</button>'
      + (today ? '' : '<button type="button" class="cz-b sm t" data-pz="today">' + esc(T.pz_today) + '</button>') + '</div>'
      + '<p class="cz-note" style="margin-top:10px">' + esc(T.pz_rules) + '</p>';
    box.innerHTML = h;
  }
  function tile() {            // the "today" strip at the top of the page
    var el = $('czTilePz'); if (!el || !PZ.data || PZ.data.day !== PZ.data.today) return;
    var done = PZ.done && !PZ.shown;
    el.querySelector('small').textContent = (done ? '✅ ' + T.pz_solved : T['pz_m' + PZ.data.mate]) + (streak() ? ' · 🔥 ' + streak() : '');
  }
  $('czPz').addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-pz]'); if (!b || b.disabled) return; var a = b.dataset.pz;
    if (a === 'retry' || a === 'today') load(null);
    else if (a === 'prev') load(addDays(PZ.day, -1)); else if (a === 'next') load(addDays(PZ.day, 1));
    else if (a === 'show') showAnswer();
    else if (a === 'again') { saveLocal(PZ.day, { m: '', x: 0 }); load(PZ.day); }
  });
  X.MODES.pz = {
    enter: function () { X.setGame(''); X.render(); load(PZ.day && PZ.data && PZ.day !== PZ.data.today ? PZ.day : null); },
    canMove: function () { return !!PZ.data && !PZ.busy && !PZ.done; },
    human: human,
    names: function () { var me = { name: T.you, sub: '' }, co = { name: T.pz_title, sub: PZ.data ? '#' + PZ.data.no : '' }; return G.orient === 0 ? [me, co] : [co, me]; },
    say: function () { var d = PZ.data; if (!d) return ''; return PZ.done ? (PZ.shown ? '👀 ' + T.pz_shown : '✅ ' + T.pz_solved) : '🧩 ' + (new C.Game(d.fen).turn ? T.pz_b : T.pz_w) + ' — ' + T['pz_m' + d.mate]; },
    status: function () { return ''; }
  };
  // leaderboard tab
  X.LBX.pz = function (box, force) {
    var c = X.LB.cache.pz; if (c && !force && Date.now() - c.at < 60000) return table(box, c.rows);
    if (!c) box.innerHTML = '<p style="margin:12px">…</p>';
    X.call('chess_puzzle_top', { p_period: 'month', p_limit: 50 }).then(function (rows) { X.LB.cache.pz = { at: Date.now(), rows: rows || [] }; if (X.LB.tab === 'pz') table(box, rows || []); })
      .catch(function () { if (X.LB.tab === 'pz' && !c) box.innerHTML = '<p style="margin:12px">' + esc(T.lb_err) + '</p>'; });
  };
  function table(box, rows) {
    var me = X.myId();
    if (!rows.length) { box.innerHTML = '<p style="margin:12px">' + esc(T.lb_none) + '</p>'; return; }
    box.innerHTML = '<table class="cz-t"><thead><tr><th>#</th><th>' + esc(T.lb_name) + '</th><th>' + esc(T.lb_cls) + '</th><th class="num">' + esc(T.lb_pts) + '</th><th class="num">' + esc(T.pz_col_solved) + '</th><th class="num">' + esc(T.pz_col_clean) + '</th><th class="num">🔥</th></tr></thead><tbody>'
      + rows.map(function (r, k) { return '<tr' + (r.id === me ? ' class="me"' : '') + '><td>' + (k < 3 ? ['🥇', '🥈', '🥉'][k] : k + 1) + '</td><td class="n">' + esc(r.name) + '</td><td>' + esc(X.clsName(r.cls)) + '</td><td class="num r">' + r.pts + '</td><td class="num">' + r.solved + '</td><td class="num">' + r.clean + '</td><td class="num">' + r.streak + '</td></tr>'; }).join('') + '</tbody></table>';
  }
  // the top strip shows today's puzzle even before the puzzle tab is opened
  X.puzzleTile = function () {
    X.rpcMaybe('chess_puzzle', { p_day: null }).then(function (j) {
      var el = $('czTilePz'); if (!j || !el) return;
      var loc = local().d[j.day], done = j.mine ? j.mine.solved : !!(loc && loc.ok), st = j.member ? j.streak || 0 : localStreak(j.today);
      el.querySelector('small').textContent = (done ? '✅ ' + T.pz_solved : T['pz_m' + j.mate]) + (st ? ' · 🔥 ' + st : '');
    }).catch(function () { /* the tile keeps its plain text */ });
  };
})();
