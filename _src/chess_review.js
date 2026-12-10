/* Chess page, part: GAME REVIEW. After a game is over the computer (the same Web Worker as the opponent) looks at
   every position, and the page shows: a chart of who was winning, each side's accuracy, and the mistakes with the
   better move as a green arrow. Never offered while an online game is still being played. Nothing is sent anywhere. */
(function () {
  'use strict';
  var X = window.CZX, T = X.T, C = X.C, G = X.G, $ = X.$, esc = X.esc;
  var R = { key: '', run: 0, n: 0, ev: [], best: [], res: null, busy: false };
  var MS = 170;
  function finished() {
    var m = X.mode();
    if (m === 'pz' || m === 'ln' || G.mv.length < 4 || G.fen0) return false;
    if (m === 'on') return !!(X.ON.st && X.ON.st.status !== 'live' && X.ON.st.status !== 'open');
    return G.st.over;
  }
  function wp(cp) { return 1 / (1 + Math.exp(-Math.max(-2500, Math.min(2500, cp)) / 260)); }      // chance to win, from a score in hundredths of a pawn
  function start() {
    var moves = X.uciList(); R.key = moves.join(' '); R.run++; R.n = 0; R.ev = []; R.best = []; R.res = null; R.busy = true;
    draw(); step(R.run, moves);
  }
  function step(run, moves) {
    if (run !== R.run) return;
    if (R.n > moves.length) return finish(moves);
    if (R.n === moves.length && G.st.over) {          // the last position of a finished game needs no search
      R.ev.push(G.st.result === '1/2-1/2' ? 0 : -29000); R.best.push(null); R.n++; return step(run, moves);
    }
    try { X.worker().postMessage({ id: 'r' + run + ':' + R.n, moves: moves.slice(0, R.n).join(' '), level: 5, opt: { ms: MS, max: 9 } }); } catch (e) { R.busy = false; draw(); }
  }
  X.onReview = function (d) {
    var p = String(d.id).slice(1).split(':'); if (+p[0] !== R.run || +p[1] !== R.n) return;
    R.ev.push(d.move ? d.score : 0); R.best.push(d.move || null); R.n++; bar();
    step(R.run, R.key ? R.key.split(' ') : []);
  };
  function finish(moves) {
    var g = new C.Game(), tags = [], rows = [], acc = [[], []], i, side, before, after, loss, tag, m, sanBest;
    for (i = 0; i < moves.length; i++) {
      side = i % 2; before = wp(R.ev[i]); after = 1 - wp(R.ev[i + 1]); loss = Math.max(0, before - after);
      if (R.best[i] === moves[i]) loss = 0;
      tag = loss >= 0.25 ? 'b' : loss >= 0.12 ? 'm' : loss >= 0.06 ? 'i' : '';
      tags.push(tag); acc[side].push(Math.max(0, 100 - loss * 220));
      m = g.fromUci(moves[i]);
      if (tag && R.best[i]) { var bm = g.fromUci(R.best[i]); sanBest = bm ? g.san(bm) : ''; rows.push({ ply: i, tag: tag, san: g.san(m), best: sanBest, bu: R.best[i] }); }
      g.make(m);
    }
    var avg = function (a) { return a.length ? Math.round(a.reduce(function (x, y) { return x + y; }, 0) / a.length) : 0; };
    R.res = { tags: tags, rows: rows, acc: [avg(acc[0]), avg(acc[1])], line: R.ev.map(function (e, k) { return k % 2 ? 1 - wp(e) : wp(e); }) };
    R.busy = false; G.tags = tags; G.endShown = true; X.render(); draw();
  }
  function bar() { var b = $('czRevBar'); if (b) b.style.width = Math.round(R.n / (R.key.split(' ').length + 1) * 100) + '%'; }
  function chart() {
    var L = R.res.line, n = L.length, W = 300, H = 70, pts = '', i, cur = G.view < 0 ? G.mv.length : G.view;
    for (i = 0; i < n; i++) pts += (i / (n - 1) * W).toFixed(1) + ',' + ((1 - L[i]) * H).toFixed(1) + ' ';
    var dots = R.res.rows.map(function (r) { var k = r.ply + 1; return '<circle cx="' + (k / (n - 1) * W).toFixed(1) + '" cy="' + ((1 - L[k]) * H).toFixed(1) + '" r="3.2" class="t' + r.tag + '"/>'; }).join('');
    return '<svg class="cz-chart" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none" role="img" aria-label="' + esc(T.rv_chart) + '">'
      + '<rect width="' + W + '" height="' + H + '" class="bg"/><polygon class="w" points="0,' + H + ' ' + pts + W + ',' + H + '"/>'
      + '<line x1="0" y1="' + H / 2 + '" x2="' + W + '" y2="' + H / 2 + '" class="mid"/>' + dots
      + '<line x1="' + (cur / (n - 1) * W).toFixed(1) + '" y1="0" x2="' + (cur / (n - 1) * W).toFixed(1) + '" y2="' + H + '" class="cur"/></svg>';
  }
  function draw() {
    var card = $('czRev'), box = $('czRevBox'), ok = finished();
    card.hidden = !ok; if (!ok) return;
    var same = R.key === X.uciList().join(' ');
    if (R.busy && same) { box.innerHTML = '<p>' + esc(T.rv_busy) + '</p><div class="cz-prog"><i id="czRevBar"></i></div>'; bar(); return; }
    if (!R.res || !same) { box.innerHTML = '<p>' + esc(T.rv_intro) + '</p><button type="button" class="cz-b t" data-rv="go">🔍 ' + esc(T.rv_go) + '</button>'; return; }
    var nm = { b: T.rv_b, m: T.rv_m, i: T.rv_i }, cnt = function (side, t) { return R.res.rows.filter(function (r) { return r.ply % 2 === side && r.tag === t; }).length; };
    var h = '<div class="cz-acc">' + [0, 1].map(function (s) {
      return '<div><span class="cz-dot' + (s ? ' b' : '') + '"></span><b>' + R.res.acc[s] + '%</b><small>' + esc(T.rv_acc) + '</small><em>' + cnt(s, 'b') + ' ?? · ' + cnt(s, 'm') + ' ? · ' + cnt(s, 'i') + ' ?!</em></div>'; }).join('') + '</div>' + chart();
    h += R.res.rows.length ? '<ul class="cz-list cz-rvl">' + R.res.rows.map(function (r) {
      var no = ((r.ply + G.ply0) >> 1) + 1 + (r.ply % 2 ? '…' : '.');
      return '<li class="t' + r.tag + '"><button type="button" data-rv="at" data-ply="' + r.ply + '"><b>' + no + ' ' + esc(X.fig(r.san)) + { b: '??', m: '?', i: '?!' }[r.tag] + '</b> <small>' + esc(nm[r.tag]) + (r.best ? ' · ' + esc(T.rv_better) + ' <u>' + esc(X.fig(r.best)) + '</u>' : '') + '</small></button></li>'; }).join('') + '</ul>'
      : '<p class="cz-note">👏 ' + esc(T.rv_none) + '</p>';
    box.innerHTML = h + '<p class="cz-note" style="margin-top:8px">' + esc(T.rv_note) + '</p>';
  }
  // while looking at the position before a marked move: green arrow = the better move, red = the move played
  X.onView = function (n) {
    if (!R.res || R.key !== X.uciList().join(' ')) return;
    var r = R.res.rows.filter(function (x) { return x.ply === n; })[0]; if (!r) return;
    var g = new C.Game(), i, mv = G.mv; for (i = 0; i < n; i++) g.make(mv[i]);
    var bm = g.fromUci(r.bu), a = [[C.from(mv[n]), C.to(mv[n]), '#dc2626']]; if (bm) a.push([C.from(bm), C.to(bm), '#16a34a']);
    G.arrows = a;
  };
  $('czRev').addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-rv]'), sv = ev.target.closest('svg.cz-chart');
    if (b && b.dataset.rv === 'go') start();
    else if (b && b.dataset.rv === 'at') { X.goto(+b.dataset.ply); $('czWrap').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
    else if (sv && R.res) { var r = sv.getBoundingClientRect(); X.goto(Math.round((ev.clientX - r.left) / r.width * (R.res.line.length - 1))); }
  });
  var lastKey = null, lastView = null, lastOk = null;
  X.HOOKS.render.push(function () {
    var key = X.uciList().join(' ') + '|' + X.mode(), ok = finished();
    if (R.res && R.key === X.uciList().join(' ') && ok) G.tags = R.res.tags; 
    if (key !== lastKey || ok !== lastOk || (R.res && G.view !== lastView)) { if (key !== lastKey && R.busy && R.key !== X.uciList().join(' ')) { R.run++; R.busy = false; } lastKey = key; lastOk = ok; lastView = G.view; draw(); }
  });
  X.review = { state: function () { return R; }, start: start };
})();
