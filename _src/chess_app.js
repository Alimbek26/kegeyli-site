/* Chess page code (games/chess/). Inlined into the page by _src/chess.py; rules come from /portal/chess-core.js (CHESS).
   Parts: pieces + board · moves and replay · computer (Web Worker) · two players · online (database functions of
   portal/sql/72-chess.sql, live updates through Supabase Realtime with plain polling underneath) · leaderboard · admin. */
(function () {
  'use strict';
  var D = window.CZD, T = D.t, C = window.CHESS;
  function $(id) { return document.getElementById(id); }
  function esc(x) { return String(x == null ? '' : x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ls(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  var toastT = 0;
  function toast(x) { var e = $('czToast'); e.textContent = x; clearTimeout(toastT); toastT = setTimeout(function () { e.textContent = ''; }, 3800); }

  /* ---------- pieces (drawn here, our own simple set) ---------- */
  function pieceSvg(p) {
    var t = p & 7, w = p < 8, F = w ? '#fdfdfd' : '#1f2937', S = w ? '#1f2937' : '#05080c', A = w ? '#1f2937' : '#e5e7eb';
    var g = '<g fill="' + F + '" stroke="' + S + '" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">', d = '';
    var base = '<path d="M11 38.5h23v-2.6c0-1.3-1-2.3-2.3-2.3H13.3c-1.3 0-2.3 1-2.3 2.3z"/>';
    if (t === 1) d = '<path d="M16.500 33.600c0-6.400 3.600-8.400 4-12.600h4c.400 4.200 4 6.200 4 12.600z"/><path d="M17.200 21.200h10.600"/><circle cx="22.500" cy="14.300" r="5.400"/>'
      + '<path d="M12.500 38.500h20v-2.600c0-1.300-1-2.300-2.300-2.300H14.800c-1.300 0-2.300 1-2.300 2.300z"/>';
    else if (t === 4) d = '<path d="M15 33.6l1.400-14.600h12.200L30 33.600z"/><path d="M13 19v-9.500h4.200v3.200h3.200V9.500h4.200v3.200h3.200V9.500H32V19z"/>' + base;
    else if (t === 2) d = '<path d="M15.500 33.600c0-6.800 4.300-9.300 5.700-13.200-2.700 1.500-5 3.300-7.700 2.800-2.200-.4-3.200-2.600-2-4.300l5.700-7.400c0-1.800.5-3.500 1.600-5.100l2.700 2.900c6.800.2 11.200 5.800 11.200 14.700 0 3.700-.5 6.600-1.200 9.600z"/>'
      + '<circle cx="19.500" cy="14.800" r="1.200" fill="' + A + '" stroke="none"/><path d="M12.800 20.400l1.200.9" stroke="' + A + '" fill="none"/>' + base;
    else if (t === 3) d = '<path d="M16 33.600c0-4.300 3.200-4.800 3.500-8h6c.3 3.200 3.500 3.700 3.500 8z"/><path d="M22.500 9c-5.600 4.400-7.200 9-7.200 12 0 3.400 3.100 5.300 7.200 5.300s7.200-1.900 7.200-5.300c0-3-1.600-7.600-7.200-12z"/>'
      + '<circle cx="22.500" cy="7" r="2.100"/><path d="M24.600 14l-4 5.800" stroke="' + A + '" fill="none" stroke-width="1.700"/>' + base;
    else if (t === 5) d = '<path d="M13.500 33.600L9.500 16l5.200 7.600L16 12.400l3.600 10.800L22.500 11l2.900 12.200L29 12.400l1.300 11.200L35.500 16l-4 17.600z"/>'
      + '<circle cx="9.500" cy="14.300" r="1.900"/><circle cx="16" cy="10.600" r="1.900"/><circle cx="22.500" cy="9.200" r="1.900"/><circle cx="29" cy="10.600" r="1.900"/><circle cx="35.500" cy="14.300" r="1.900"/>'
      + '<path d="M13.800 29.500h17.400" stroke="' + A + '" fill="none" stroke-width="1.200"/>' + base;
    else d = '<path d="M22.500 22.500V7.500M19 11h7" fill="none" stroke-width="2.600" stroke="' + S + '"/>'
      + '<path d="M14 33.600c-3.800-5.200-5-11 -1.200-13.700 3.600-2.500 8.200-.8 9.700 3.600 1.500-4.400 6.100-6.100 9.700-3.600 3.800 2.700 2.600 8.500-1.200 13.700z"/>'
      + '<path d="M22.500 23.500v9.500M14.500 29.500h16" stroke="' + A + '" fill="none" stroke-width="1.200"/>' + base;
    return '<svg viewBox="5 3 35 38" aria-hidden="true">' + g + d + '</g></svg>';
  }
  var FIG = { K: '♚', Q: '♛', R: '♜', B: '♝', N: '♞' };
  function fig(san) { return san.replace(/[KQRBN]/g, function (c) { return FIG[c]; }); }

  /* ---------- the game on screen ---------- */
  var mode = 'ai';
  var G = { g: new C.Game(), mv: [], san: [], st: null, view: -1, orient: 0, sel: -1, legal: [], hint: null, end: null, endShown: false, fen0: null, ply0: 0, arrows: [], marks: {} };
  var X; var MODES = {}, HOOKS = { render: [], lobby: [], mode: [] }, LBX = {};      // extra modes and hooks come from the other chess_*.js parts
  G.st = G.g.status();
  var shownCache = { n: -2, g: null };
  function uciList() { return G.mv.map(C.uci); }
  // puts a game on the board: moves ("e2e4 e7e5 …") played from the start, or from the position `fen`
  function setGame(moves, fen) {
    var pb = $('czPromo'); if (pb) pb.remove();      // an open "choose a piece" box belongs to the old position
    var a = typeof moves === 'string' ? moves.trim().split(/\s+/).filter(Boolean) : (moves || []), g = new C.Game(fen || C.START), san = [], ok = true, i, m, st = g.status();
    G.ply0 = (g.full - 1) * 2 + g.turn;
    for (i = 0; i < a.length; i++) { if (st.over) break; m = g.fromUci(a[i]); if (!m) { ok = false; break; } san.push(g.san(m)); g.make(m); st = g.status(); }
    G.g = g; G.fen0 = fen || null; G.mv = g.history(); G.san = san; G.st = st; G.view = -1; G.sel = -1; G.hint = null; G.end = null; G.endShown = false; G.arrows = []; G.marks = {}; G.tags = null;
    shownCache.n = -2;
    return { ok: ok, status: st };
  }
  function shown() {            // the position on the board (an earlier one while looking back)
    if (G.view < 0 || G.view >= G.mv.length) return G.g;
    if (shownCache.n === G.view && shownCache.len === G.mv.length) return shownCache.g;
    var x = new C.Game(G.fen0 || C.START), i; for (i = 0; i < G.view; i++) x.make(G.mv[i]);
    shownCache = { n: G.view, len: G.mv.length, g: x }; return x;
  }
  function canMove() {
    if (G.view >= 0 && G.view < G.mv.length) return false;
    if (MODES[mode]) return MODES[mode].canMove();
    if (G.st.over || G.end) return false;
    if (mode === 'ai') return G.g.turn === AI.my && !AI.thinking;
    if (mode === 'two') return true;
    return !!(ON.st && ON.st.status === 'live' && ON.side === G.g.turn && !ON.sending);
  }

  /* sound: tiny beeps, no files */
  var actx = null, mute = !!ls('cz_mute');
  function sound(kind) {
    if (mute) return;
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      var o = actx.createOscillator(), g = actx.createGain(), t = actx.currentTime;
      var f = { move: 420, cap: 250, check: 660, end: 520 }[kind] || 420, len = kind === 'end' ? 0.5 : 0.09;
      o.type = kind === 'cap' ? 'square' : 'triangle'; o.frequency.setValueAtTime(f, t);
      if (kind === 'end') o.frequency.linearRampToValueAtTime(780, t + 0.4);
      g.gain.setValueAtTime(0.12, t); g.gain.exponentialRampToValueAtTime(0.001, t + len);
      o.connect(g); g.connect(actx.destination); o.start(t); o.stop(t + len + 0.02);
    } catch (e) { /* no sound on this device */ }
  }

  var START_COUNT = [0, 8, 2, 2, 2, 1, 0], PVAL = [0, 1, 3, 3, 5, 9, 0], CAPG = ['', '♟', '♞', '♝', '♜', '♛'];
  function captured(g) {        // pieces each side has lost + who is ahead
    var cnt = [[0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0]], s, p, out = ['', ''], mat = [0, 0], c, t, k, miss;
    for (s = 0; s < 120; s++) { if (s & 0x88) { s += 7; continue; } p = g.b[s]; if (p) { cnt[p >> 3][p & 7]++; mat[p >> 3] += PVAL[p & 7]; } }
    for (c = 0; c < 2; c++) for (t = 5; t >= 1; t--) { miss = START_COUNT[t] - cnt[c][t]; for (k = 0; k < miss; k++) out[c ^ 1] += CAPG[t]; }
    return { taken: out, lead: mat[0] - mat[1] };
  }
  function names() {            // [white, black] → { name, sub }
    if (MODES[mode] && MODES[mode].names) return MODES[mode].names();
    if (mode === 'ai') { var me = { name: T.you, sub: '' }, co = { name: T.comp, sub: T.level + ' ' + AI.level + ' · ' + T['lv' + AI.level] }; return AI.my === 0 ? [me, co] : [co, me]; }
    if (mode === 'on' && ON.st && ON.st.white && ON.st.black) return [ON.st.white, ON.st.black].map(function (w, i) {
      var r = ON.st.status === 'live' || !ON.st[i ? 'b_rating' : 'w_rating'] ? w.rating : ON.st[i ? 'b_rating' : 'w_rating'];
      return { name: w.name, sub: clsName(w.cls) + ' · ' + r }; });
    return [{ name: T.white, sub: '' }, { name: T.black, sub: '' }];
  }
  function clsName(c) { return c === 'teacher' || c === 'admin' ? T.teacher : c === 'student' ? T.student : c; }

  function render(animate) {
    var g = shown(), live = g === G.g, b = g.b, html = '', r, f, s, p, row, col, cls;
    var hist = g.history ? g.history() : [], lastM = hist.length ? hist[hist.length - 1] : 0;
    var lf = lastM ? C.from(lastM) : -1, lt = lastM ? C.to(lastM) : -1, chk = g.inCheck() ? g.ksq[g.turn] : -1;
    var tg = {}, i;
    if (live && G.sel >= 0) for (i = 0; i < G.legal.length; i++) if (C.from(G.legal[i]) === G.sel) tg[C.to(G.legal[i])] = 1;
    for (row = 0; row < 8; row++) for (col = 0; col < 8; col++) {
      r = G.orient ? row : 7 - row; f = G.orient ? 7 - col : col; s = r * 16 + f; p = b[s];
      cls = 'cz-sq' + ((r + f) & 1 ? '' : ' d') + (s === lf || s === lt ? ' last' : '') + (live && s === G.sel ? ' sel' : '') + (s === chk ? ' chk' : '')
        + (tg[s] ? ' tg' + (p || (g.ep === s && (b[G.sel] & 7) === 1) ? ' cp' : '') : '') + (G.hint && live && (s === G.hint[0] || s === G.hint[1]) ? ' hnt' : '') + (animate && s === lt ? ' mv' : '') + (G.marks[s] ? ' mk-' + G.marks[s] : '');
      html += '<div class="' + cls + '" data-s="' + s + '">' + (col === 0 ? '<span class="cz-co r">' + (r + 1) + '</span>' : '') + (row === 7 ? '<span class="cz-co f">' + 'abcdefgh'.charAt(f) + '</span>' : '') + (p ? pieceSvg(p) : '') + '</div>';
    }
    var grid = $('czGrid'); grid.innerHTML = html; arrows();
    if (animate && lastM && live) {       // slide the piece from where it came
      var to = grid.querySelector('[data-s="' + lt + '"] svg'), a = grid.querySelector('[data-s="' + lf + '"]'), z = grid.querySelector('[data-s="' + lt + '"]');
      if (to && a && z) { var ra = a.getBoundingClientRect(), rz = z.getBoundingClientRect(); to.style.transition = 'none'; to.style.transform = 'translate(' + (ra.left - rz.left) + 'px,' + (ra.top - rz.top) + 'px)'; void to.offsetWidth; to.style.transition = ''; to.style.transform = ''; }
    }
    // player bars: the top one is the side at the top of the board
    var nm = names(), cap = captured(g), top = G.orient ? 0 : 1;
    [['czPT', top], ['czPB', top ^ 1]].forEach(function (x) {
      var el = $(x[0]), c = x[1], lead = c === 0 ? cap.lead : -cap.lead;
      el.querySelector('.cz-dot').className = 'cz-dot' + (c ? ' b' : '');
      el.querySelector('b').textContent = nm[c].name; el.querySelector('small').textContent = nm[c].sub;
      el.querySelector('.cz-cap').innerHTML = esc(cap.taken[c]) + (lead > 0 ? '<i>+' + lead + '</i>' : '');
      el.dataset.c = c;
    });
    // move list
    var m = '', n = G.san.length, cur = G.view < 0 ? n : G.view;
    for (i = 0; i < n; i++) m += ((i + G.ply0) % 2 ? (i ? '' : '<i>' + ((G.ply0 >> 1) + 1) + '.</i><span>…</span>') : '<i>' + (((i + G.ply0) >> 1) + 1) + '.</i>') + '<button type="button" data-ply="' + (i + 1) + '" class="' + (cur === i + 1 ? 'on' : '') + (G.tags && G.tags[i] ? ' tg-' + G.tags[i] : '') + '">' + esc(fig(G.san[i])) + (G.tags && G.tags[i] ? '<sup>' + { b: '??', m: '?', i: '?!' }[G.tags[i]] + '</sup>' : '') + '</button>';
    var mvEl = $('czMoves'); mvEl.innerHTML = m || '<p style="grid-column:1/-1;margin:0;color:var(--soft)">' + esc(T.nomoves) + '</p>';
    var on = mvEl.querySelector('.on'); if (on && mvEl.scrollHeight > mvEl.clientHeight) mvEl.scrollTop = on.offsetTop - mvEl.offsetTop - mvEl.clientHeight / 2;
    $('czFirst').disabled = $('czPrev').disabled = cur === 0; $('czNext').disabled = $('czLast').disabled = cur === n;
    status(); endCard(); clocks();
    var say = MODES[mode] && MODES[mode].say ? MODES[mode].say() : ''; $('czSay').textContent = say; $('czSay').hidden = !say;
    for (i = 0; i < HOOKS.render.length; i++) HOOKS.render[i]();
  }
  function sqXY(s) { var f = s & 7, r = s >> 4; return [(G.orient ? 7 - f : f) * 12.5 + 6.25, (G.orient ? r : 7 - r) * 12.5 + 6.25]; }
  function arrows() {           // G.arrows = [[from, to, colour], …] drawn over the board (hint, review, puzzle answer)
    var old = $('czArr'); if (old) old.remove(); if (!G.arrows.length) return;
    var h = '<svg id="czArr" class="cz-arr" viewBox="0 0 100 100" aria-hidden="true">', i, a, p, q, dx, dy, L, ux, uy;
    for (i = 0; i < G.arrows.length; i++) {
      a = G.arrows[i]; p = sqXY(a[0]); q = sqXY(a[1]); dx = q[0] - p[0]; dy = q[1] - p[1]; L = Math.sqrt(dx * dx + dy * dy) || 1; ux = dx / L; uy = dy / L;
      var ex = q[0] - ux * 4.2, ey = q[1] - uy * 4.2;
      h += '<g fill="' + a[2] + '" stroke="' + a[2] + '" opacity=".82"><line x1="' + (p[0] + ux * 3) + '" y1="' + (p[1] + uy * 3) + '" x2="' + ex + '" y2="' + ey + '" stroke-width="2.3" stroke-linecap="round"/>'
        + '<polygon stroke="none" points="' + q[0] + ',' + q[1] + ' ' + (ex - uy * 2.9) + ',' + (ey + ux * 2.9) + ' ' + (ex + uy * 2.9) + ',' + (ey - ux * 2.9) + '"/></g>';
    }
    $('czWrap').insertAdjacentHTML('beforeend', h + '</svg>');
  }
  function resultText() {       // { title, sub } for a finished game, from the viewer's side
    if (MODES[mode]) return null;
    var e = G.end || (G.st.over ? { result: G.st.result, reason: G.st.reason } : null); if (!e) return null;
    var mine = mode === 'ai' ? AI.my : mode === 'on' ? ON.side : -1, title;
    if (!e.result) title = T['by_' + e.reason] || e.reason;
    else if (e.result === '1/2-1/2') title = T.r_d;
    else if (mine >= 0) title = (e.result === '1-0') === (mine === 0) ? T.r_win : T.r_lose;
    else title = e.result === '1-0' ? T.r_w : T.r_b;
    return { title: title, sub: e.result ? (e.result === '1/2-1/2' ? '½–½' : e.result) + ' · ' + (T['by_' + e.reason] || e.reason) : '', delta: e.delta };
  }
  function status() {
    var el = $('czStatus'), rt = resultText(), x;
    if (MODES[mode] && MODES[mode].status) { x = MODES[mode].status(); el.textContent = x; el.className = 'cz-status'; el.parentNode.hidden = !x; return; }
    if (G.view >= 0 && G.view < G.mv.length) x = '👀 ' + T.s_view;
    else if (rt) x = '🏁 ' + rt.title + (rt.sub ? ' (' + rt.sub + ')' : '');
    else if (mode === 'ai') x = AI.thinking ? '🤔 ' + T.s_think : '👉 ' + T.s_you;
    else if (mode === 'on' && ON.st && ON.st.status === 'live' && ON.side >= 0) x = ON.side === G.g.turn ? '👉 ' + T.s_you : '⏳ ' + T.s_opp;
    else if (mode === 'on' && !(ON.st && ON.st.status === 'live')) x = '';
    else x = G.g.turn ? '⚫ ' + T.s_b : '⚪ ' + T.s_w;
    if (!rt && G.st.check && !(G.view >= 0 && G.view < G.mv.length)) x = T.s_check + ' ' + x;
    el.textContent = x; el.className = 'cz-status' + (G.st.check && !rt ? ' chk' : '');
    el.parentNode.hidden = !x;
  }
  function endCard() {
    var old = $('czEnd'); if (old) old.remove();
    var rt = resultText(); if (!rt || G.endShown || (G.view >= 0 && G.view < G.mv.length)) return;
    var d = document.createElement('div'); d.className = 'cz-end'; d.id = 'czEnd';
    d.innerHTML = '<b>' + esc(rt.title) + '</b><span>' + esc(rt.sub) + '</span>' + (rt.delta ? '<em class="' + (rt.delta > 0 ? 'up' : 'dn') + '">' + esc(T.rating) + ' ' + (rt.delta > 0 ? '+' : '') + rt.delta + '</em>' : '');
    d.onclick = function () { G.endShown = true; d.remove(); };
    $('czWrap').appendChild(d);
  }

  function play(m) {            // make a legal move on the real game
    var cap = G.g.b[C.to(m)] || C.flag(m) === 2, s = G.g.san(m);
    G.g.make(m); G.mv.push(m); G.san.push(s); G.st = G.g.status(); G.view = -1; G.sel = -1; G.hint = null; G.arrows = []; G.tags = null;
    sound(G.st.over ? 'end' : G.st.check ? 'check' : cap ? 'cap' : 'move');
    render(true);
  }
  function human(m) {
    if (mode === 'ai') { play(m); aiSave(); if (G.st.over) aiEnd(); else aiGo(); }
    else if (mode === 'two') { play(m); ls('cz_two_v1', { m: uciList().join(' ') }); if ($('czAuto').checked && !G.st.over) setTimeout(function () { if (mode === 'two') { G.orient = G.g.turn; render(); } }, 350); }
    else if (MODES[mode]) MODES[mode].human(m);
    else onMove(m);
  }
  function tryTo(s) {           // a move from the selected square to s, if there is one
    var c = G.legal.filter(function (m) { return C.from(m) === G.sel && C.to(m) === s; });
    if (!c.length) return false;
    if (c.length === 1) { human(c[0]); return true; }
    var box = document.createElement('div'); box.className = 'cz-promo'; box.id = 'czPromo';
    box.innerHTML = '<span>' + esc(T.promo) + '</span><div>' + [5, 4, 3, 2].map(function (t) { return '<button type="button" data-pr="' + t + '" aria-label="' + esc(T['pc_' + ' pnbrq'.charAt(t)]) + '">' + pieceSvg(t + G.g.turn * 8) + '</button>'; }).join('') + '</div>';
    box.onclick = function (ev) {
      var bt = ev.target.closest('button'); box.remove();
      if (bt) { var pr = +bt.dataset.pr, mm = c.filter(function (x) { return C.promo(x) === pr; })[0]; if (mm) human(mm); } else { G.sel = -1; render(); }
    };
    $('czWrap').appendChild(box); return true;
  }
  function select(s) { G.sel = s; G.legal = MODES[mode] && MODES[mode].legal ? MODES[mode].legal() : G.g.legal(); render(); }

  /* pointer: tap-tap or drag */
  var drag = null;
  function sqAt(x, y) {
    var r = $('czGrid').getBoundingClientRect(), col = Math.floor((x - r.left) / r.width * 8), row = Math.floor((y - r.top) / r.height * 8);
    if (col < 0 || col > 7 || row < 0 || row > 7) return -1;
    return (G.orient ? row : 7 - row) * 16 + (G.orient ? 7 - col : col);
  }
  function down(ev) {
    if (ev.button > 0 || $('czPromo')) return;
    var e0 = $('czEnd'); if (e0 && e0.contains(ev.target)) return;
    if (!canMove()) return;
    var s = sqAt(ev.clientX, ev.clientY); if (s < 0) return;
    ev.preventDefault();
    var p = G.g.b[s], own = p && (p >> 3) === G.g.turn;
    if (G.sel >= 0 && s !== G.sel && !own) { if (!tryTo(s)) { G.sel = -1; render(); } return; }
    if (!own) { if (G.sel >= 0) { G.sel = -1; render(); } return; }
    var again = s === G.sel; select(s);
    drag = { s: s, x: ev.clientX, y: ev.clientY, el: null, again: again, id: ev.pointerId, p: p };
    try { $('czWrap').setPointerCapture(ev.pointerId); } catch (e) { /* older browsers */ }
  }
  function move(ev) {
    if (!drag || ev.pointerId !== drag.id) return;
    if (!drag.el) {
      if (Math.abs(ev.clientX - drag.x) + Math.abs(ev.clientY - drag.y) < 7) return;
      var w = $('czGrid').getBoundingClientRect().width / 8, d = document.createElement('div');
      d.className = 'cz-ghost'; d.style.width = d.style.height = w + 'px'; d.innerHTML = pieceSvg(drag.p); document.body.appendChild(d); drag.el = d;
      var q = $('czGrid').querySelector('[data-s="' + drag.s + '"]'); if (q) q.classList.add('lift');
    }
    drag.el.style.left = ev.clientX + 'px'; drag.el.style.top = ev.clientY + 'px';
  }
  function up(ev) {
    if (!drag || ev.pointerId !== drag.id) return;
    var d = drag; drag = null;
    if (d.el) {
      d.el.remove(); var s = sqAt(ev.clientX, ev.clientY);
      if (s >= 0 && s !== d.s && G.sel === d.s && tryTo(s)) return;
      render();
    } else if (d.again) { G.sel = -1; render(); }
  }
  function goto(n) { if (MODES[mode] && MODES[mode].noNav) return; n = Math.max(0, Math.min(G.mv.length, n)); G.view = n === G.mv.length ? -1 : n; G.sel = -1; G.arrows = []; if (X.onView) X.onView(n); render(); }

  /* ---------- computer ---------- */
  var AI = { level: ls('cz_lv') || 2, pick: ls('cz_col') || 'w', my: 0, thinking: false, req: 0, w: null, hintId: 0 };
  function worker() {
    if (AI.w) return AI.w;
    AI.w = new Worker(D.ai);
    AI.w.onmessage = function (ev) {
      var d = ev.data || {};
      if (typeof d.id === 'string' && d.id.charAt(0) === 'r') { if (X.onReview) X.onReview(d); return; }
      if (d.id === 'h' + AI.hintId) { if (d.move && mode !== 'on' && canMove()) { var hm = G.g.fromUci(d.move); if (hm) { G.hint = [C.from(hm), C.to(hm)]; G.arrows = [[C.from(hm), C.to(hm), '#16a34a']]; render(); } } return; }
      if (d.id !== AI.req || mode !== 'ai' || !AI.thinking) return;
      var wait = Math.max(0, 420 - (Date.now() - AI.t0));
      setTimeout(function () {
        if (d.id !== AI.req || mode !== 'ai' || !AI.thinking) return;
        AI.thinking = false; var m = d.move && G.g.fromUci(d.move);
        if (!m) { render(); return; }
        play(m); aiSave(); if (G.st.over) aiEnd();
      }, wait);
    };
    AI.w.onerror = function () { AI.thinking = false; render(); };
    return AI.w;
  }
  function aiGo() { AI.thinking = true; AI.t0 = Date.now(); AI.req++; status(); try { worker().postMessage({ id: AI.req, moves: uciList().join(' '), level: AI.level }); } catch (e) { AI.thinking = false; } }
  function aiSave() { ls('cz_ai_v1', { m: uciList().join(' '), lv: AI.level, my: AI.my }); }
  function aiEnd() {
    if (G.st.result && G.st.result !== '1/2-1/2' && (G.st.result === '1-0') === (AI.my === 0)) { var b = ls('cz_beat_v1') || {}; b[AI.level] = 1; ls('cz_beat_v1', b); }
    aiPanel();
  }
  function aiNew() {
    AI.req++; AI.thinking = false; setGame('');
    AI.my = AI.pick === 'r' ? (Math.random() < 0.5 ? 0 : 1) : AI.pick === 'b' ? 1 : 0; G.orient = AI.my;
    aiSave(); render(); aiPanel(); if (G.g.turn !== AI.my) aiGo();
  }
  function aiLoad() {
    var s = ls('cz_ai_v1'); AI.req++; AI.thinking = false;
    if (s && typeof s.m === 'string') { var r = setGame(s.m); if (!r.ok) setGame(''); AI.my = s.my ? 1 : 0; if (s.lv >= 1 && s.lv <= 6) AI.level = s.lv; }
    else { setGame(''); AI.my = AI.pick === 'b' ? 1 : 0; }
    G.orient = AI.my; render(); aiPanel(); if (!G.st.over && G.g.turn !== AI.my) aiGo();
  }
  function aiUndo() {
    if (!G.mv.length) return;
    AI.req++; AI.thinking = false;
    var keep = G.mv.length - 1; while (keep > 0 && keep % 2 !== AI.my) keep--;       // back to my turn
    if (keep % 2 !== AI.my) keep = AI.my === 0 ? 0 : Math.min(1, G.mv.length);
    setGame(uciList().slice(0, keep).join(' ')); G.orient = AI.my; aiSave(); render(); if (G.g.turn !== AI.my && !G.st.over) aiGo();
  }
  function aiPanel() {
    [].forEach.call($('czLv').children, function (b) { b.setAttribute('aria-pressed', +b.dataset.lv === AI.level ? 'true' : 'false'); });
    [].forEach.call($('czCol').children, function (b) { b.setAttribute('aria-pressed', b.dataset.col === AI.pick ? 'true' : 'false'); });
    var bt = ls('cz_beat_v1') || {}, n = Object.keys(bt).length;
    [].forEach.call($('czLv').children, function (b) { var sm = b.querySelector('small'); if (bt[b.dataset.lv] && sm.textContent.indexOf('★') < 0) sm.textContent = '★ ' + sm.textContent; });
    $('czBeat').textContent = n ? '★ ' + T.beaten.replace('{n}', n) : '';
  }

  /* ---------- two players on one device ---------- */
  function twoLoad() { var s = ls('cz_two_v1'); var r = setGame(s && typeof s.m === 'string' ? s.m : ''); if (!r.ok) setGame(''); G.orient = $('czAuto').checked ? G.g.turn : 0; render(); }

  /* ---------- online ---------- */
  var AK = 'sb-' + D.sb[0].replace(/^https?:\/\//, '').split('.')[0] + '-auth-token';
  var ON = { st: null, gid: null, side: -1, lobby: null, poll: 0, rt: null, chan: null, rtOk: false, refDown: false, judged: {}, sending: false, clk: null, tc: ls('cz_tc') || '300+0', col: 'r', rated: true, sayAt: 0, flagAt: 0, firstFor: null, err: '' };
  function lsg(k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }
  function token() {            // the portal sign-in kept by this browser (same as study/, see acct.py)
    var s = lsg(AK); if (!s || !s.access_token || !s.refresh_token) return Promise.resolve(null);
    if (!s.expires_at || s.expires_at * 1e3 > Date.now() + 6e4) return Promise.resolve(s.access_token);
    return fetch(D.sb[0] + '/auth/v1/token?grant_type=refresh_token', { method: 'POST', headers: { apikey: D.sb[1], 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: s.refresh_token }) })
      .then(function (r) { return r.ok ? r.json() : (r.status >= 500 ? 'keep' : null); })
      .then(function (n) { if (n === 'keep') return s.access_token; if (!n) return null; if (!n.expires_at) n.expires_at = Math.floor(Date.now() / 1e3) + (n.expires_in || 3600); try { localStorage.setItem(AK, JSON.stringify(n)); } catch (e) { /* private mode */ } return n.access_token; })
      .catch(function () { return s.access_token; });
  }
  function call(f, a, tk) {
    return fetch(D.sb[0] + '/rest/v1/rpc/' + f, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: D.sb[1], Authorization: 'Bearer ' + (tk || D.sb[1]) }, body: JSON.stringify(a || {}) })
      .then(function (r) { if (!r.ok) return r.json().then(function (j) { throw j; }, function () { throw { message: 'http_' + r.status }; }); return r.text().then(function (x) { return x ? JSON.parse(x) : null; }); });
  }
  function rpcA(f, a) { return token().then(function (tk) { if (!tk) throw { message: 'not_signed_in' }; return call(f, a, tk); }); }
  function signedIn() { var s = lsg(AK); return !!(s && s.access_token); }
  function myId() { return ON.lobby && ON.lobby.me ? ON.lobby.me.id : (lsg('kq-me') || {}).id; }
  function errText(e) {
    var m = e && e.message || '';
    if (m === 'busy') return T.e_busy; if (m === 'slow_down') return T.e_slow; if (m === 'gone' || m === 'not_invited' || m === 'own_game') return T.gone;
    if (m === 'blocked') return T.on_blocked; if (m === 'not_member') return T.on_wait;
    if (/chess_|schema cache|PGRST202|42883/.test(m + ' ' + (e && e.code || ''))) return T.on_nosql;
    return T.on_err;
  }
  function tcText(base, inc) { return (base / 60) + '+' + inc; }
  function whoHtml(w) { return w ? '<b>' + esc(w.name) + '</b> <small>' + esc(clsName(w.cls)) + ' · ' + w.rating + '</small>' : '—'; }

  function onStart() {
    var q = /[?&]g=([0-9a-f-]{36})/i.exec(location.search);
    if (q && !ON.gid && !ON.usedLink) { ON.usedLink = true; ON.gid = q[1]; }
    if (!signedIn()) { onDraw(); return; }
    if (ON.gid) { subscribe(); fetchGame(); } else fetchLobby();
    rtInit(); schedule();
  }
  function onStop() { clearTimeout(ON.poll); }
  function schedule() {
    clearTimeout(ON.poll); if (mode !== 'on' || !signedIn()) return;
    var live = ON.st && (ON.st.status === 'live' || ON.st.status === 'open');
    var ms = ON.gid ? (live ? (ON.rtOk ? 9000 : 2500) : 0) : 5000; if (!ms) return;
    ON.poll = setTimeout(function () { if (document.hidden) return schedule(); (ON.gid ? fetchGame() : fetchLobby()); }, ms);
  }
  function fetchLobby() {
    return rpcA('chess_lobby').then(function (j) {
      ON.err = ''; ON.lobby = j;
      if (j.mine && !ON.gid) { openGame(j.mine); return; }
      if (!ON.gid) onDraw(); schedule();
    }).catch(function (e) { ON.err = e && e.message === 'not_signed_in' ? '' : errText(e); if (e && e.message === 'not_signed_in') { try { localStorage.removeItem(AK); } catch (x) { /* ignore */ } } onDraw(); schedule(); });
  }
  function openGame(id) { ON.gid = id; ON.st = null; ON.firstFor = null; ON.clk = null; subscribe(); return fetchGame(); }
  function toLobby() { ON.gid = null; ON.st = null; ON.side = -1; ON.clk = null; unsubscribe(); if (mode === 'on') { setGame(''); G.orient = 0; render(); } onDraw(); fetchLobby(); if (/[?&]g=/.test(location.search)) history.replaceState(null, '', location.pathname); }
  function fetchGame() {
    var id = ON.gid; if (!id || mode !== 'on') return Promise.resolve();      // another tab of the page is open: its board must stay
    return rpcA('chess_game', { p_id: id }).then(function (j) {
      if (ON.gid !== id || mode !== 'on') return;
      if (!j) { toast(T.gone); toLobby(); return; }
      applyOn(j); schedule();
    }).catch(function (e) { if (ON.gid !== id) return; if (!ON.st) { ON.err = errText(e); ON.gid = null; onDraw(); } schedule(); });
  }
  function applyOn(st, fromMove) {
    if (ON.sending && !fromMove) return;
    if (ON.st && ON.st.id === st.id && st.ply < ON.st.ply) return;        // an older answer arriving late
    if (mode !== 'on') { ON.st = st; return; }      // the answer to a move, after going to another tab: shown on the way back
    var was = ON.st, me = myId(); ON.st = st; ON.err = '';
    ON.side = st.white && st.white.id === me ? 0 : st.black && st.black.id === me ? 1 : -1;
    if (st.status === 'open') { onDraw(); return; }
    var first = ON.firstFor !== st.id; if (first) { ON.firstFor = st.id; G.orient = ON.side === 1 ? 1 : 0; }
    if (first || st.moves !== uciList().join(' ')) {
      var before = G.mv.length, viewing = G.view, r = setGame(st.moves);
      if (!first && G.mv.length > before) { sound(r.status.over ? 'end' : r.status.check ? 'check' : 'move'); }
      else if (!first && viewing >= 0 && viewing < G.mv.length) G.view = viewing;
      if (!r.ok && st.status === 'live') referee(true);
      ON.anim = !first && G.mv.length === before + 1;
    } else ON.anim = false;
    ON.clk = st.status === 'live' ? { w: st.w_ms, b: st.b_ms, run: st.ply % 2, at: performance.now() - st.spent } : { w: st.w_ms, b: st.b_ms, run: -1, at: 0 };
    if (st.status === 'live') { G.end = null; if (G.st.over) referee(false); }
    else {
      var d = ON.side === 0 ? st.w_delta : ON.side === 1 ? st.b_delta : 0;
      G.end = { result: st.result, reason: st.reason, delta: d };
      if (was && was.status === 'live') { sound('end'); lbLoad(true); }
    }
    render(ON.anim); onDraw();
  }
  function onMove(m) {
    var id = ON.gid, ply = G.mv.length, u = C.uci(m), now = performance.now(), k = ON.clk;
    if (k && k.run >= 0) { var key = k.run ? 'b' : 'w'; k[key] = Math.max(0, k[key] - (now - k.at)) + ON.st.inc * 1000; k.run ^= 1; k.at = now; }
    play(m); ON.sending = true;
    rpcA('chess_move', { p_id: id, p_ply: ply, p_uci: u }).then(function (j) { ON.sending = false; if (ON.gid === id && j) applyOn(j, true); schedule(); })
      .catch(function (e) { ON.sending = false; if (e && e.message !== 'not_your_turn') toast(errText(e)); if (ON.gid === id) { ON.st = null; ON.firstFor = null; fetchGame(); } });
  }
  // the game looks finished (or a move is impossible): ask the referee; if it cannot be reached, use the spare road
  function referee(illegal) {
    var id = ON.gid, ply = ON.st.ply, key = id + ':' + ply + (illegal ? 'x' : ''); if (ON.judged[key] || ON.side < 0) return; ON.judged[key] = 1;
    var res = G.st.result, why = G.st.reason;
    function spare() {
      ON.refDown = true;
      (illegal ? rpcA('chess_dispute', { p_id: id }) : rpcA('chess_claim', { p_id: id, p_ply: ply, p_result: res, p_reason: why }))
        .then(function (j) { if (ON.gid === id && j) applyOn(j, true); }).catch(function () { delete ON.judged[key]; });
    }
    if (ON.refDown) return spare();
    token().then(function (tk) {
      return fetch(D.sb[0] + '/functions/v1/chess-referee', { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: D.sb[1], Authorization: 'Bearer ' + tk }, body: JSON.stringify({ id: id }) });
    }).then(function (r) { if (!r.ok) throw r; return r.json(); }).then(function (j) { if (!j || !j.ok) throw j; fetchGame(); }).catch(spare);
  }
  function fmt(ms) { ms = Math.max(0, ms); var s = Math.floor(ms / 1000), m = Math.floor(s / 60); s -= m * 60; return ms < 10000 ? m + ':' + (s < 10 ? '0' : '') + s + '.' + Math.floor(ms % 1000 / 100) : m + ':' + (s < 10 ? '0' : '') + s; }
  function clocks() {
    var k = mode === 'on' && ON.st && ON.st.status !== 'open' ? ON.clk : null, now = performance.now();
    ['czPT', 'czPB'].forEach(function (id) {
      var el = $(id), c = +el.dataset.c, ck = el.querySelector('.cz-clock');
      if (!k || k.w == null) { ck.hidden = true; return; }
      var ms = (c ? k.b : k.w) - (k.run === c ? now - k.at : 0);
      ck.hidden = false; ck.textContent = fmt(ms); ck.className = 'cz-clock' + (k.run === c ? (ms < 20000 ? ' low' : ' run') : '');
      if (k.run === c && ms <= 0 && now - ON.flagAt > 2500) { ON.flagAt = now; fetchGame(); }
    });
  }
  setInterval(function () { if (mode === 'on' && ON.clk && ON.clk.run >= 0) clocks(); }, 200);

  /* live updates (optional: everything also works with the polling above) */
  function rtInit() {
    if (ON.rt !== null) return; ON.rt = false;
    var s = document.createElement('script'); s.src = D.sbjs; s.async = true;
    s.onload = function () { try { ON.rt = window.supabase.createClient(D.sb[0], D.sb[1], { accessToken: function () { return token(); } }); subscribe(); } catch (e) { ON.rt = false; } };
    document.head.appendChild(s);
  }
  function unsubscribe() { if (ON.rt && ON.chan) { try { ON.rt.removeChannel(ON.chan); } catch (e) { /* ignore */ } } ON.chan = null; ON.rtOk = false; }
  function subscribe() {
    if (!ON.rt || !ON.gid) return; unsubscribe(); var id = ON.gid;
    try {
      ON.chan = ON.rt.channel('chess-' + id)
        .on('postgres_changes', { event: '*', schema: 'public', table: 'chess_games', filter: 'id=eq.' + id }, function () { if (ON.gid === id) fetchGame(); })
        .on('broadcast', { event: 'say' }, function (p) { if (ON.gid === id && p && p.payload) showSay(p.payload); })
        .subscribe(function (s) { ON.rtOk = s === 'SUBSCRIBED'; if (ON.gid === id) onDraw(); });
    } catch (e) { ON.chan = null; }
  }
  function showSay(p) {
    var k = +p.k, c = +p.s; if (!(k >= 1 && k <= 4) || (c !== 0 && c !== 1)) return;
    var el = $('czPT').dataset.c == c ? $('czPT') : $('czPB'), old = el.querySelector('.cz-say'); if (old) old.remove();
    var b = document.createElement('span'); b.className = 'cz-say'; b.textContent = T['say' + k]; el.appendChild(b); setTimeout(function () { b.remove(); }, 4500);
  }

  function lobbyLook() { $('czTop').classList.toggle('cz-lobby', (mode === 'on' && !(ON.st && ON.st.status !== 'open')) || !!(MODES[mode] && MODES[mode].noBoard && MODES[mode].noBoard())); }
  function onDraw() {
    var box = $('czOn'), h = '', L = ON.lobby, st = ON.st, i;
    lobbyLook();
    if (/^czTf/.test((document.activeElement || {}).id || '')) return;      // somebody is typing in the tournament form: do not redraw under their fingers
    if (signedIn() && !ON.gid && X.tourDraw && X.tourDraw(box)) return;
    if (!signedIn()) { box.innerHTML = '<p>' + esc(T.on_out) + '</p><a class="cz-b p" href="/portal/index.html?lang=' + D.lang + '&next=' + encodeURIComponent(location.pathname + location.search) + '">' + esc(T.on_in) + '</a>'; return; }
    if (ON.err && !st) { box.innerHTML = '<p>' + esc(ON.err) + '</p><button type="button" class="cz-b" data-act="retry">↻</button>'; return; }
    if (ON.gid && !st) { box.innerHTML = '<p>…</p>'; return; }
    if (st && st.status === 'open') {
      var mineOpen = st.host === myId();
      if (mineOpen) h = '<p><b>' + esc(st.invited ? T.waiting_for.replace('{n}', (L && (L.open.filter(function (o) { return o.id === st.id; })[0] || {}).invited || {}).name || '…') : T.waiting) + '</b><br>' + tcText(st.base, st.inc) + ' · ' + esc(st.rated ? T.rated_y : T.rated_n) + '</p>'
        + '<div class="cz-row"><button type="button" class="cz-b t" data-act="copy">🔗 ' + esc(T.copy) + '</button><button type="button" class="cz-b" data-act="cancel">' + esc(T.cancel) + '</button></div>';
      else h = '<div class="cz-banner"><span>' + esc(T.join_q.replace('{n}', st.host_who ? st.host_who.name : '…')) + ' · ' + tcText(st.base, st.inc) + ' · ' + esc(st.rated ? T.rated_y : T.rated_n) + '</span></div>'
        + '<div class="cz-row"><button type="button" class="cz-b p" data-act="join" data-id="' + st.id + '">▶ ' + esc(T.play) + '</button><button type="button" class="cz-b" data-act="lobby">' + esc(T.lobby) + '</button></div>';
      box.innerHTML = h; return;
    }
    if (st) {
      var live = st.status === 'live', mine = ON.side >= 0, my = ON.side === 0 ? 'w' : 'b';
      h = '<p class="cz-note">' + tcText(st.base, st.inc) + ' · ' + esc(st.rated ? T.rated_y : T.rated_n) + (!mine ? ' · 👀 ' + esc(T.spect) : '') + '</p>';
      if (live && mine) {
        if (st.draw_by && st.draw_by !== my) h += '<div class="cz-banner"><span>🤝 ' + esc(T.draw_q) + '</span><button type="button" class="cz-b sm t" data-act="draw" data-do="accept">' + esc(T.accept) + '</button><button type="button" class="cz-b sm" data-act="draw" data-do="decline">' + esc(T.decline) + '</button></div>';
        h += '<div class="cz-row"><button type="button" class="cz-b" data-act="resign">🏳️ ' + esc(st.ply < 2 ? T.abort : T.resign) + '</button>'
          + (st.ply >= 2 ? '<button type="button" class="cz-b" data-act="draw" data-do="offer"' + (st.draw_by === my ? ' disabled' : '') + '>🤝 ' + esc(st.draw_by === my ? T.draw_sent : T.draw) + '</button>' : '') + '</div>';
      }
      if (mine && ON.chan && ON.rtOk) h += '<div class="cz-row">' + [1, 2, 3, 4].map(function (k) { return '<button type="button" class="cz-b sm" data-act="say" data-k="' + k + '">' + esc(T['say' + k]) + '</button>'; }).join('') + '</div>';
      if (!live) {
        var opp = ON.side === 0 ? st.black : st.white;
        h += '<div class="cz-row">' + (st.tour ? '<button type="button" class="cz-b p" data-act="totour" data-id="' + st.tour + '">🏆 ' + esc(T.tr_back) + '</button>' : mine && opp ? '<button type="button" class="cz-b p" data-act="rematch" data-id="' + opp.id + '">↻ ' + esc(T.rematch) + '</button>' : '') + '<button type="button" class="cz-b" data-act="lobby">' + esc(T.lobby) + '</button></div>';
      } else if (!mine) h += '<div class="cz-row"><button type="button" class="cz-b" data-act="lobby">' + esc(T.lobby) + '</button></div>';
      box.innerHTML = h; return;
    }
    if (!L) { box.innerHTML = '<p>…</p>'; return; }
    if (L.me.blocked) { box.innerHTML = '<p>' + esc(T.on_blocked) + '</p>'; return; }
    var rec = L.me.record || { w: 0, d: 0, l: 0 };
    h = '<p style="margin-bottom:8px">' + whoHtml(L.me) + '</p><div class="cz-me"><div><b>' + L.me.rating + '</b><small>' + esc(T.rating) + '</small></div><div><b>' + (L.me.games ? '#' + L.me.rank : '—') + '</b><small>' + esc(T.rank) + '</small></div>'
      + '<div><b>' + rec.w + ' / ' + rec.d + ' / ' + rec.l + '</b><small>' + esc(T.wdl) + '</small></div></div>';
    var hot = L.open.filter(function (o) { return o.for_me; });
    for (i = 0; i < hot.length; i++) h += '<div class="cz-banner" style="margin-top:8px"><span>⚔️ ' + esc(hot[i].who.name) + ' ' + esc(T.for_you) + ' · ' + tcText(hot[i].base, hot[i].inc) + '</span><button type="button" class="cz-b sm p" data-act="join" data-id="' + hot[i].id + '">' + esc(T.play) + '</button><button type="button" class="cz-b sm" data-act="decl" data-id="' + hot[i].id + '">' + esc(T.decline) + '</button></div>';
    h += '<div id="czTours"></div><h4>' + esc(T.create) + '</h4><div class="cz-chips" id="czTc">' + [['180+2', '3+2'], ['300+0', '5+0'], ['600+0', '10+0'], ['900+10', '15+10']].map(function (x) { return '<button type="button" class="cz-chip" data-act="tc" data-tc="' + x[0] + '" aria-pressed="' + (ON.tc === x[0]) + '">' + x[1] + '<small>' + esc(T.min) + '</small></button>'; }).join('') + '</div>'
      + '<div class="cz-chips" style="margin-top:6px">' + [['r', T.random], ['w', T.white], ['b', T.black]].map(function (x) { return '<button type="button" class="cz-chip" data-act="oc" data-c="' + x[0] + '" aria-pressed="' + (ON.col === x[0]) + '">' + esc(x[1]) + '</button>'; }).join('') + '</div>'
      + '<label class="cz-chk"><input type="checkbox" id="czRated"' + (ON.rated ? ' checked' : '') + '> ' + esc(T.rated) + '</label>'
      + '<div class="cz-row" style="margin-top:4px"><button type="button" class="cz-b p" data-act="create">▶ ' + esc(T.create) + '</button></div>';
    h += '<h4>' + esc(T.find) + '</h4><input class="cz-in" id="czFind" type="search" autocomplete="off" placeholder="' + esc(T.find_ph) + '"><ul class="cz-list" id="czFound" style="margin-top:6px!important"></ul>';
    var open = L.open.filter(function (o) { return !o.for_me; });
    h += '<h4>' + esc(T.open_h) + '</h4>' + (open.length ? '<ul class="cz-list">' + open.map(function (o) {
      return '<li><span>' + whoHtml(o.who) + '<br><small>' + tcText(o.base, o.inc) + ' · ' + esc(o.rated ? T.rated_y : T.rated_n) + '</small></span>' + (o.mine ? '<button type="button" class="cz-b sm" data-act="open" data-id="' + o.id + '">' + esc(T.waiting) + '</button>' : '<button type="button" class="cz-b sm p" data-act="join" data-id="' + o.id + '">' + esc(T.play) + '</button>') + '</li>'; }).join('') + '</ul>' : '<p class="cz-note">' + esc(T.open_none) + '</p>');
    if (L.live.length) h += '<h4>' + esc(T.live_h) + '</h4><ul class="cz-list">' + L.live.map(function (o) { return '<li><span>' + esc(o.white.name) + ' – ' + esc(o.black.name) + '<br><small>' + tcText(o.base, o.inc) + ' · ' + o.white.rating + ' / ' + o.black.rating + '</small></span><button type="button" class="cz-b sm" data-act="open" data-id="' + o.id + '">👀 ' + esc(T.watch) + '</button></li>'; }).join('') + '</ul>';
    h += '<h4>' + esc(T.hist_h) + '</h4><div id="czHist"><button type="button" class="cz-b sm" data-act="hist">📜 ' + esc(T.hist_h) + '</button></div>';
    if (L.me.admin) h += '<h4>' + esc(T.ad_h) + '</h4><div id="czAdmin"><button type="button" class="cz-b sm" data-act="admin">⚙️ ' + esc(T.ad_h) + '</button></div>';
    // keep what is being typed in the search box
    var f0 = $('czFind'), fv = f0 ? f0.value : '', had = f0 && document.activeElement === f0, found = $('czFound') ? $('czFound').innerHTML : '';
    var hist = $('czHist') && $('czHist').dataset.open ? $('czHist').innerHTML : '', adm = $('czAdmin') && $('czAdmin').dataset.open ? $('czAdmin').innerHTML : '';
    box.innerHTML = h;
    if (fv) { $('czFind').value = fv; $('czFound').innerHTML = found; } if (had) $('czFind').focus();
    if (hist) { $('czHist').innerHTML = hist; $('czHist').dataset.open = 1; } if (adm && $('czAdmin')) { $('czAdmin').innerHTML = adm; $('czAdmin').dataset.open = 1; }
    for (i = 0; i < HOOKS.lobby.length; i++) HOOKS.lobby[i]();
  }
  function create(invite) {
    var p = ON.tc.split('+');
    rpcA('chess_new', { p_base: +p[0], p_inc: +p[1], p_color: ON.col, p_rated: ON.rated, p_invite: invite || null }).then(function (id) { openGame(id); fetchLobbyQuiet(); if (invite) token().then(function (tk) { fetch(D.sb[0] + '/functions/v1/notify', { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: D.sb[1], Authorization: 'Bearer ' + tk }, body: JSON.stringify({ action: 'flush' }) }).catch(function () { /* the timer sends it later */ }); }); }).catch(function (e) { toast(errText(e)); if (!ON.gid && !ON.st) { if (G.mv.length) toLobby(); else fetchLobby(); } });
  }
  function fetchLobbyQuiet() { rpcA('chess_lobby').then(function (j) { ON.lobby = j; if (ON.st && ON.st.status === 'open') onDraw(); }).catch(function () { /* next poll */ }); }
  var findT = 0;
  function onInput(ev) {
    if (ev.target.id === 'czRated') { ON.rated = ev.target.checked; return; }
    if (ev.target.id !== 'czFind') return;
    clearTimeout(findT); var q = ev.target.value.trim();
    if (q.length < 2) { $('czFound').innerHTML = ''; return; }
    findT = setTimeout(function () {
      rpcA('chess_find', { p_q: q }).then(function (a) {
        if (!$('czFound') || $('czFind').value.trim() !== q) return;
        $('czFound').innerHTML = a.length ? a.map(function (w) { return '<li><span>' + whoHtml(w) + '</span><button type="button" class="cz-b sm p" data-act="invite" data-id="' + w.id + '">⚔️ ' + esc(T.challenge) + '</button></li>'; }).join('') : '<li><small>' + esc(T.find_none) + '</small></li>';
      }).catch(function () { /* keep typing */ });
    }, 350);
  }
  function onClick(ev) {
    var b = ev.target.closest('[data-act]'); if (!b) return; var a = b.dataset.act, id = b.dataset.id;
    if (X.tourClick && X.tourClick(a, id, b)) return;
    if (a === 'retry') { ON.err = ''; onStart(); }
    else if (a === 'tc') { ON.tc = b.dataset.tc; ls('cz_tc', ON.tc); onDraw(); }
    else if (a === 'oc') { ON.col = b.dataset.c; onDraw(); }
    else if (a === 'create') create(null);
    else if (a === 'invite') create(id);
    else if (a === 'join') rpcA('chess_join', { p_id: id }).then(function (j) { ON.gid = id; ON.st = null; ON.firstFor = null; subscribe(); applyOn(j, true); schedule(); }).catch(function (e) { toast(errText(e)); if (ON.gid) toLobby(); else fetchLobby(); });
    else if (a === 'decl') rpcA('chess_cancel', { p_id: id }).then(fetchLobby, fetchLobby);
    else if (a === 'open') openGame(id);
    else if (a === 'cancel') rpcA('chess_cancel', { p_id: ON.gid }).then(toLobby, toLobby);
    else if (a === 'lobby') toLobby();
    else if (a === 'copy') { var url = location.origin + location.pathname + '?g=' + ON.gid; (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(function () { toast(T.copied); }, function () { window.prompt(T.copy, url); }); }
    else if (a === 'resign') { if (ON.st.ply < 2 || window.confirm(T.resign_q)) rpcA('chess_resign', { p_id: ON.gid }).then(function (j) { applyOn(j, true); }).catch(function (e) { toast(errText(e)); }); }
    else if (a === 'draw') rpcA('chess_draw', { p_id: ON.gid, p_do: b.dataset.do }).then(function (j) { applyOn(j, true); }).catch(function (e) { toast(errText(e)); });
    else if (a === 'say') { var now = Date.now(); if (now - ON.sayAt < 3000 || !ON.chan) return; ON.sayAt = now; var p = { k: +b.dataset.k, s: ON.side }; try { ON.chan.send({ type: 'broadcast', event: 'say', payload: p }); } catch (e) { /* ignore */ } showSay(p); }
    else if (a === 'rematch') { var s0 = ON.st; ON.tc = s0.base + '+' + s0.inc; ON.rated = true; ON.col = 'r'; ON.gid = null; ON.st = null; unsubscribe(); create(id); }
    else if (a === 'hist') rpcA('chess_history', { p_limit: 20 }).then(function (h) {
      var el = $('czHist'); if (!el) return; el.dataset.open = 1;
      el.innerHTML = h.length ? '<ul class="cz-list">' + h.map(function (x) {
        var sc = x.result === '1/2-1/2' ? 0 : ((x.result === '1-0') === x.white ? 1 : -1);
        return '<li><span>' + (sc > 0 ? '✅ ' + esc(T.won) : sc < 0 ? '❌ ' + esc(T.lost) : '🤝 ' + esc(T.drew)) + ' · ' + esc(x.opp ? x.opp.name : '—') + '<br><small>' + tcText(x.base, x.inc) + ' · ' + esc(T['by_' + x.reason] || x.reason) + ' · ' + new Date(x.at).toLocaleDateString(D.lang === 'kaa' ? 'ru' : D.lang) + '</small></span>'
          + (x.delta ? '<em class="' + (x.delta > 0 ? 'up' : 'dn') + '">' + (x.delta > 0 ? '+' : '') + x.delta + '</em>' : '') + '<button type="button" class="cz-b sm" data-act="open" data-id="' + x.id + '">' + esc(T.view) + '</button></li>'; }).join('') + '</ul>' : '<p class="cz-note">' + esc(T.hist_none) + '</p>';
    }).catch(function (e) { toast(errText(e)); });
    else if (a === 'admin') adminLoad();
    else if (a === 'void') { if (window.confirm(T.ad_void_q)) rpcA('chess_admin_void', { p_id: id }).then(function () { adminLoad(); lbLoad(true); }).catch(function (e) { toast(errText(e)); }); }
    else if (a === 'block') rpcA('chess_admin_block', { p_who: id, p_on: b.dataset.on === '1' }).then(function () { adminLoad(); lbLoad(true); }).catch(function (e) { toast(errText(e)); });
  }
  function adminLoad() {
    rpcA('chess_admin_data').then(function (d) {
      var el = $('czAdmin'); if (!el) return; el.dataset.open = 1;
      var pl = function (w) { return w ? esc(w.name) + ' <button type="button" class="cz-b sm" data-act="block" data-on="1" data-id="' + w.id + '" title="' + esc(T.ad_block) + '">🚫</button>' : '—'; };
      el.innerHTML = '<ul class="cz-list">' + d.games.map(function (g) {
        return '<li' + (g.reason === 'dispute' ? ' class="hot"' : '') + '><span>' + pl(g.white) + ' – ' + pl(g.black) + '<br><small>' + esc(g.status === 'live' ? '▶ ' + T.live_h : (g.result || '—') + ' · ' + (T['by_' + g.reason] || g.reason || '')) + ' · ' + g.ply + (g.rated ? ' · ' + (g.w_delta > 0 ? '+' : '') + g.w_delta + ' / ' + (g.b_delta > 0 ? '+' : '') + g.b_delta : '')
          + (g.reported_by ? ' · ' + esc(T.ad_reported) + ': ' + esc(g.reported_by === (g.white || {}).id ? g.white.name : (g.black || {}).name) : '') + '</small></span>'
          + '<button type="button" class="cz-b sm" data-act="open" data-id="' + g.id + '">' + esc(T.view) + '</button>' + (g.status === 'done' || g.status === 'live' ? '<button type="button" class="cz-b sm" data-act="void" data-id="' + g.id + '">' + esc(T.ad_void) + '</button>' : '') + '</li>'; }).join('') + '</ul>'
        + (d.blocked.length ? '<h4>' + esc(T.ad_blocked) + '</h4><ul class="cz-list">' + d.blocked.map(function (w) { return '<li><span>' + whoHtml(w) + '</span><button type="button" class="cz-b sm" data-act="block" data-on="0" data-id="' + w.id + '">' + esc(T.ad_unblock) + '</button></li>'; }).join('') + '</ul>' : '');
    }).catch(function (e) { toast(errText(e)); });
  }

  /* ---------- leaderboard (public) ---------- */
  var LB = { tab: 'rating', cache: {} };
  function lbLoad(force) {
    var tab = LB.tab, box = $('czLbBox'), c = LB.cache[tab];
    if (LBX[tab]) return LBX[tab](box, force);
    if (c && !force && Date.now() - c.at < 60000) return lbDraw(c.rows);
    if (!c) box.innerHTML = '<p style="margin:12px">…</p>';
    (tab === 'class' ? call('chess_top_classes', { p_period: 'month' }) : call('chess_top', { p_board: tab, p_limit: 50 }))
      .then(function (rows) { LB.cache[tab] = { at: Date.now(), rows: rows || [] }; if (LB.tab === tab) lbDraw(rows || []); })
      .catch(function () { if (LB.tab === tab && !c) box.innerHTML = '<p style="margin:12px">' + esc(T.lb_err) + '</p>'; });
  }
  function lbDraw(rows) {
    var box = $('czLbBox'), me = myId(), medal = function (k) { return k < 3 ? ['🥇', '🥈', '🥉'][k] : k + 1; };
    if (!rows.length) { box.innerHTML = '<p style="margin:12px">' + esc(T.lb_none) + '</p>'; return; }
    if (LB.tab === 'class') box.innerHTML = '<table class="cz-t"><thead><tr><th>#</th><th>' + esc(T.lb_cls) + '</th><th class="num">' + esc(T.lb_pts) + '</th><th class="num">' + esc(T.lb_players) + '</th><th class="num">' + esc(T.games) + '</th><th class="num">' + esc(T.lb_best) + '</th></tr></thead><tbody>'
      + rows.map(function (r, k) { return '<tr><td>' + medal(k) + '</td><td class="n">' + esc(r.cls) + '</td><td class="num r">' + (+r.pts) + '</td><td class="num">' + r.players + '</td><td class="num">' + r.games + '</td><td class="num">' + r.best + '</td></tr>'; }).join('') + '</tbody></table>';
    else box.innerHTML = '<table class="cz-t"><thead><tr><th>#</th><th>' + esc(T.lb_name) + '</th><th>' + esc(T.lb_cls) + '</th><th class="num">' + esc(LB.tab === 'rating' ? T.rating : T.lb_pts) + '</th><th class="num">' + esc(T.games) + '</th><th class="num">' + esc(T.wdl) + '</th>' + (LB.tab === 'rating' ? '' : '<th class="num">' + esc(T.rating) + '</th>') + '</tr></thead><tbody>'
      + rows.map(function (r, k) { return '<tr' + (r.id === me ? ' class="me"' : '') + '><td>' + medal(k) + '</td><td class="n">' + esc(r.name) + '</td><td>' + esc(clsName(r.cls)) + '</td><td class="num r">' + (LB.tab === 'rating' ? r.rating : +r.pts) + '</td><td class="num">' + r.games + '</td><td class="num">' + r.wins + ' / ' + r.draws + ' / ' + r.losses + '</td>'
        + (LB.tab === 'rating' ? '' : '<td class="num">' + r.rating + ' <small>(' + (r.delta > 0 ? '+' : '') + r.delta + ')</small></td>') + '</tr>'; }).join('') + '</tbody></table>';
  }

  /* ---------- wiring ---------- */
  var PANELS = { ai: 'czPai', two: 'czPtwo', on: 'czPon', pz: 'czPpz', ln: 'czPln' };
  function setMode(m, keep, arg) {
    if (!PANELS[m]) m = 'ai';
    if (mode === 'ai') { AI.req++; AI.thinking = false; }
    if (mode === 'on') onStop();
    if (MODES[mode] && MODES[mode].leave) MODES[mode].leave();
    mode = m; if (!keep) ls('cz_mode', m);
    [].forEach.call(document.querySelectorAll('.cz-mode'), function (b) { b.setAttribute('aria-selected', b.dataset.mode === m ? 'true' : 'false'); });
    for (var k in PANELS) $(PANELS[k]).hidden = k !== m;
    G.tags = null; lobbyLook(); $('czTop').dataset.mode = m;
    for (var i = 0; i < HOOKS.mode.length; i++) HOOKS.mode[i](m);
    if (m === 'ai') aiLoad(); else if (m === 'two') twoLoad();
    else if (MODES[m]) MODES[m].enter(arg);
    else { if (ON.st && ON.st.status !== 'open') { var s = ON.st; ON.st = null; ON.firstFor = null; applyOn(s, true); } else { setGame(''); G.orient = 0; render(); } onDraw(); onStart(); }
  }
  document.querySelector('.cz-modes').addEventListener('click', function (ev) { var b = ev.target.closest('.cz-mode'); if (b && b.dataset.mode !== mode) setMode(b.dataset.mode); });
  var wrap = $('czWrap');
  wrap.addEventListener('pointerdown', down); wrap.addEventListener('pointermove', move); wrap.addEventListener('pointerup', up);
  wrap.addEventListener('pointercancel', function () { if (drag) { if (drag.el) drag.el.remove(); drag = null; render(); } });
  wrap.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
  $('czFlip').onclick = function () { G.orient ^= 1; render(); };
  $('czSnd').onclick = function () { mute = !mute; ls('cz_mute', mute ? 1 : 0); this.textContent = mute ? '🔇' : '🔊'; if (!mute) sound('move'); };
  $('czSnd').textContent = mute ? '🔇' : '🔊';
  $('czFirst').onclick = function () { goto(0); }; $('czLast').onclick = function () { goto(G.mv.length); };
  $('czPrev').onclick = function () { goto((G.view < 0 ? G.mv.length : G.view) - 1); }; $('czNext').onclick = function () { goto((G.view < 0 ? G.mv.length : G.view) + 1); };
  $('czMoves').addEventListener('click', function (ev) { var b = ev.target.closest('[data-ply]'); if (b) goto(+b.dataset.ply); });
  document.addEventListener('keydown', function (ev) {
    if (/INPUT|TEXTAREA|SELECT/.test((ev.target.tagName || '')) || ev.altKey || ev.ctrlKey || ev.metaKey) return;
    if (ev.key === 'ArrowLeft') $('czPrev').click(); else if (ev.key === 'ArrowRight') $('czNext').click();
  });
  $('czLv').addEventListener('click', function (ev) { var b = ev.target.closest('[data-lv]'); if (!b) return; AI.level = +b.dataset.lv; ls('cz_lv', AI.level); aiSave(); aiPanel(); render(); });
  $('czCol').addEventListener('click', function (ev) { var b = ev.target.closest('[data-col]'); if (!b) return; AI.pick = b.dataset.col; ls('cz_col', AI.pick); aiPanel(); if (!G.mv.length) aiNew(); });
  $('czNew').onclick = function () { if (G.mv.length > 1 && !G.st.over && !window.confirm(T.newq)) return; aiNew(); };
  $('czUndo').onclick = aiUndo;
  $('czHint').onclick = function () { if (!canMove()) return; AI.hintId++; try { worker().postMessage({ id: 'h' + AI.hintId, moves: uciList().join(' '), level: 5, opt: { ms: 400 } }); } catch (e) { /* no worker */ } };
  $('czNew2').onclick = function () { if (G.mv.length > 1 && !G.st.over && !window.confirm(T.newq)) return; ls('cz_two_v1', { m: '' }); twoLoad(); };
  $('czUndo2').onclick = function () { if (!G.mv.length) return; var m = uciList().slice(0, -1).join(' '); ls('cz_two_v1', { m: m }); twoLoad(); };
  $('czAuto').onchange = function () { if (mode === 'two') { G.orient = this.checked ? G.g.turn : 0; render(); } };
  $('czOn').addEventListener('click', onClick); $('czOn').addEventListener('input', onInput);
  $('czLbTabs').addEventListener('click', function (ev) { var b = ev.target.closest('[data-lb]'); if (!b) return; LB.tab = b.dataset.lb; [].forEach.call(this.children, function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); lbLoad(); });
  document.addEventListener('visibilitychange', function () { if (!document.hidden && mode === 'on' && signedIn()) { if (ON.gid) fetchGame(); else fetchLobby(); } });
  window.addEventListener('resize', function () { if (drag && drag.el) { drag.el.remove(); drag = null; render(); } });

  var THEMES = ['teal', 'green', 'wood', 'night'], theme = ls('cz_theme') || 'teal';
  function setTheme(t) { theme = THEMES.indexOf(t) >= 0 ? t : 'teal'; $('czTop').dataset.theme = theme; }
  setTheme(theme);
  $('czTheme').onclick = function () { setTheme(THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length]); ls('cz_theme', theme); };
  [].forEach.call(document.querySelectorAll('[data-go]'), function (el) { el.addEventListener('click', function () { setMode(el.dataset.go); $('czTop').scrollIntoView({ block: 'start', behavior: 'smooth' }); }); });

  // what the other parts (puzzle, lessons, review, tournaments) may use
  X = window.CZX = { D: D, T: T, C: C, G: G, $: $, esc: esc, ls: ls, toast: toast, MODES: MODES, HOOKS: HOOKS, LBX: LBX, LB: LB, ON: ON, AI: AI,
    setGame: setGame, render: render, play: play, sound: sound, pieceSvg: pieceSvg, fig: fig, uciList: uciList, goto: goto, worker: worker,
    call: call, rpcA: rpcA, token: token, signedIn: signedIn, myId: myId, clsName: clsName, whoHtml: whoHtml, errText: errText, tcText: tcText, fmt: fmt,
    mode: function () { return mode; }, setMode: setMode, openGame: openGame, toLobby: toLobby, onDraw: onDraw, lbLoad: lbLoad, canMove: canMove,
    rpcMaybe: function (f, a) { return (signedIn() ? token() : Promise.resolve(null)).then(function (tk) { return call(f, a, tk || undefined); }); },
    start: function () {
      var q = location.search, start = /[?&]g=[0-9a-f-]{36}/i.test(q) ? 'on' : /[?&]puzzle\b/.test(q) ? 'pz' : /[?&]learn\b/.test(q) ? 'ln' : (ls('cz_mode') || 'ai');
      setMode(PANELS[start] ? start : 'ai', true); lbLoad();
    } };
  window.CZ = { state: function () { return { mode: mode, fen: G.g.fen(), moves: uciList().join(' '), over: G.st.over, result: G.st.result, thinking: AI.thinking, my: AI.my, orient: G.orient, on: ON }; }, setMode: setMode };
})();
