/* Chess page, part: LESSONS for beginners (mode "ln"). Lessons come from _src/chess_lessons.py (CZD.lessons).
   Two kinds of task: "stars" (walk one piece over all the stars; Black never moves) and "move" (find one move).
   Progress is kept on the device (localStorage cz_learn_v1). */
(function () {
  'use strict';
  var X = window.CZX, T = X.T, D = X.D, C = X.C, G = X.G, $ = X.$, esc = X.esc;
  var LS = D.lessons || [], LN = { les: null, i: 0, piece: -1, left: [], n: 0, ok: false, fails: 0, msg: '', busy: false };
  function prog() { return X.ls('cz_learn_v1') || {}; }
  function setProg(id, n) { var p = prog(); if ((p[id] || 0) < n) { p[id] = n; X.ls('cz_learn_v1', p); } }
  function doneCount() { var p = prog(); return LS.filter(function (l) { return (p[l.id] || 0) >= l.tasks.length; }).length; }
  function task() { return LN.les ? LN.les.tasks[LN.i] : null; }

  function openLesson(l, i) { LN.les = l; LN.i = Math.min(i || 0, l.tasks.length - 1); startTask(); }
  function startTask() {
    var t = task(); LN.ok = false; LN.fails = 0; LN.msg = ''; LN.n = 0; LN.busy = false;
    X.setGame('', t.fen); G.orient = 0;
    if (t.t === 'stars') { LN.piece = C.sqOf(t.piece); LN.left = t.stars.map(C.sqOf); marks(); }
    X.render(); draw();
  }
  function marks() { G.marks = {}; LN.left.forEach(function (s) { G.marks[s] = 'star'; }); }
  function legal() {
    var t = task(), ms = G.g.legal();
    if (t && t.t === 'stars') { var bk = G.g.ksq[1]; ms = ms.filter(function (m) { return C.from(m) === LN.piece && C.to(m) !== bk && (!C.promo(m) || C.promo(m) === 5); }); }
    return ms;
  }
  function win() {
    LN.ok = true; LN.msg = ''; X.sound('end'); setProg(LN.les.id, LN.i + 1); tile();
    var w = $('czWrap'), i, s; for (i = 0; i < 8; i++) { s = document.createElement('i'); s.className = 'cz-conf'; s.textContent = '⭐'; s.style.left = (8 + Math.random() * 84) + '%'; s.style.animationDelay = (Math.random() * 0.4) + 's'; w.appendChild(s); (function (e) { setTimeout(function () { e.remove(); }, 2200); })(s); }
  }
  function human(m) {
    var t = task(), u = C.uci(m);
    if (t.t === 'stars') {
      X.play(m); LN.n++; LN.piece = C.to(m);
      G.g.turn = 0; G.g.ep = -1;                    // Black never moves in these tasks
      var k = LN.left.indexOf(LN.piece); if (k >= 0) { LN.left.splice(k, 1); X.sound('check'); }
      marks(); if (!LN.left.length) win();
      X.render(); draw(); return;
    }
    X.play(m);
    var st = G.st, good = t.accept === 'any' ? true : t.accept === 'mate' ? st.reason === 'mate' : t.accept === 'check' ? st.check : t.accept.indexOf(u) >= 0;
    if (good) { win(); X.render(); draw(); return; }
    LN.fails++; LN.busy = true; LN.msg = st.reason === 'stalemate' ? T.ln_stale : T.ln_wrong; draw();
    var w = $('czWrap'); w.classList.remove('cz-shake'); void w.offsetWidth; w.classList.add('cz-shake');
    setTimeout(function () { if (X.mode() !== 'ln' || task() !== t) return; X.setGame('', t.fen); LN.busy = false; if (LN.fails >= 2) hint(); X.render(); draw(); }, 900);
  }
  function hint() {            // after two wrong tries: show the piece to move
    var t = task(), g = G.g, ms = g.legal(), i, m = 0;
    for (i = 0; i < ms.length && !m; i++) {
      if (t.accept === 'any') m = ms[i];
      else if (typeof t.accept === 'string') { g.make(ms[i]); var s = g.status(); g.undo(); if (t.accept === 'mate' ? s.reason === 'mate' : s.check) m = ms[i]; }
      else if (t.accept.indexOf(C.uci(ms[i])) >= 0) m = ms[i];
    }
    if (m) { G.marks = {}; G.marks[C.from(m)] = 'hint'; if (LN.fails >= 3) G.arrows = [[C.from(m), C.to(m), '#16a34a']]; }
  }
  function draw() {
    var box = $('czLn'), p = prog(), h;
    if (X.mode() !== 'ln') return;
    $('czTop').classList.toggle('cz-lobby', !LN.les);
    if (!LN.les) {
      var dn = doneCount();
      h = '<p>' + esc(T.ln_lead) + '</p><div class="cz-prog big"><i style="width:' + Math.round(dn / LS.length * 100) + '%"></i></div><p class="cz-note">' + esc(T.ln_done.replace('{n}', dn).replace('{m}', LS.length)) + '</p><div class="cz-lessons">'
        + LS.map(function (l, k) { var n = Math.min(p[l.id] || 0, l.tasks.length), full = n >= l.tasks.length;
          return '<button type="button" class="cz-lesson' + (full ? ' done' : '') + '" data-ln="open" data-k="' + k + '"><span class="ic">' + l.icon + '</span><b>' + (k + 1) + '. ' + esc(l.title) + '</b><small>' + (full ? '✅ ' + esc(T.ln_full) : n + ' / ' + l.tasks.length) + '</small></button>'; }).join('') + '</div>';
      box.innerHTML = h; return;
    }
    var l = LN.les, t = task(), last = LN.i === l.tasks.length - 1, k = LS.indexOf(l);
    h = '<div class="cz-lnhead"><span class="ic">' + l.icon + '</span><div><b>' + esc(l.title) + '</b><small>' + esc(T.ln_task.replace('{n}', LN.i + 1).replace('{m}', l.tasks.length)) + '</small></div></div>'
      + '<div class="cz-pzdots" aria-hidden="true">' + l.tasks.map(function (x, j) { return '<i class="' + (j < LN.i || (j === LN.i && LN.ok) ? 'ok' : j === LN.i ? 'cur' : '') + '"></i>'; }).join('') + '</div>'
      + (LN.i === 0 ? '<p class="cz-lnintro">' + esc(l.intro) + '</p>' : '')
      + '<p class="cz-lnsay">👉 ' + esc(t.say) + '</p>';
    if (t.t === 'stars' && !LN.ok) h += '<p class="cz-note">⭐ ' + esc(T.ln_left.replace('{n}', LN.left.length)) + '</p>';
    if (LN.ok) h += '<div class="cz-banner ok"><span>🎉 ' + esc(last ? T.ln_lesson_done : T.ln_good) + (t.t === 'stars' ? ' · ' + esc(T.ln_moves.replace('{n}', LN.n)) : '') + '</span></div>';
    else if (LN.msg) h += '<p class="cz-pzmsg bad">✖ ' + esc(LN.msg) + '</p>';
    h += '<div class="cz-row">' + (LN.ok ? (last ? (k < LS.length - 1 ? '<button type="button" class="cz-b p" data-ln="nextles">' + esc(T.ln_next_lesson) + ' →</button>' : '') : '<button type="button" class="cz-b p" data-ln="next">' + esc(T.ln_next) + ' →</button>') : '')
      + '<button type="button" class="cz-b" data-ln="again">↺ ' + esc(T.ln_again) + '</button><button type="button" class="cz-b" data-ln="list">☰ ' + esc(T.ln_list) + '</button></div>';
    box.innerHTML = h;
  }
  function tile() { var el = $('czTileLn'); if (el) el.querySelector('small').textContent = T.tl_ln_sub.replace('{n}', doneCount()).replace('{m}', LS.length); }
  $('czLn').addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-ln]'); if (!b) return; var a = b.dataset.ln, k;
    if (a === 'open') { var l = LS[+b.dataset.k], n = prog()[l.id] || 0; openLesson(l, n >= l.tasks.length ? 0 : n); $('czTop').scrollIntoView({ block: 'start', behavior: 'smooth' }); }
    else if (a === 'next') { LN.i++; startTask(); }
    else if (a === 'nextles') { k = LS.indexOf(LN.les); openLesson(LS[k + 1], 0); }
    else if (a === 'again') startTask();
    else if (a === 'list') { LN.les = null; X.setGame(''); X.render(); draw(); }
  });
  X.MODES.ln = {
    enter: function () { if (LN.les) startTask(); else { X.setGame(''); X.render(); draw(); } },
    leave: function () { $('czTop').classList.remove('cz-lobby'); },
    canMove: function () { return !!LN.les && !LN.ok && !LN.busy; },
    human: human, legal: legal, noNav: true,
    noBoard: function () { return !LN.les; },
    names: function () { return [{ name: T.you, sub: '' }, { name: LN.les ? LN.les.title : T.m_ln, sub: '' }]; },
    say: function () { var t = task(); return t ? (LN.ok ? '🎉 ' + T.ln_good : '👉 ' + t.say) : ''; },
    status: function () { return ''; }
  };
  tile();
  X.learn = { state: function () { return LN; }, lessons: LS };
})();
