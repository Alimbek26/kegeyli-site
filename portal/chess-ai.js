// The computer opponent for games/chess/ (kegeyliqm.uz). Runs in a Web Worker so the page never freezes.
// Needs chess-core.js (rules). Message in:  { id, fen, moves: "e2e4 e7e5 …", level: 1..6 }
//                              Message out: { id, move: "g1f3", score, depth, nodes }
// Levels: 1-2 look one or two moves ahead and often choose a weaker move on purpose (for beginners),
// 3-4 play steadily, 5-6 think against the clock (about 0.6 s and 1.5 s) and are hard to beat.
// Tested by node portal/tests/unit/chess_test.js.
if (typeof importScripts === 'function' && typeof CHESS === 'undefined') {
  var q = (self.location && self.location.search) || '';
  importScripts('chess-core.js' + q);
}
var CHESS_AI = (function (C) {
  'use strict';
  var VAL = [0, 100, 320, 330, 500, 900, 0], MATE = 30000, INF = 32000;
  // piece-square tables, written from White's side with rank 8 first (classic "simplified evaluation" values)
  var PST = [null,
    [0, 0, 0, 0, 0, 0, 0, 0, 50, 50, 50, 50, 50, 50, 50, 50, 10, 10, 20, 30, 30, 20, 10, 10, 5, 5, 10, 25, 25, 10, 5, 5, 0, 0, 0, 20, 20, 0, 0, 0, 5, -5, -10, 0, 0, -10, -5, 5, 5, 10, 10, -20, -20, 10, 10, 5, 0, 0, 0, 0, 0, 0, 0, 0],
    [-50, -40, -30, -30, -30, -30, -40, -50, -40, -20, 0, 0, 0, 0, -20, -40, -30, 0, 10, 15, 15, 10, 0, -30, -30, 5, 15, 20, 20, 15, 5, -30, -30, 0, 15, 20, 20, 15, 0, -30, -30, 5, 10, 15, 15, 10, 5, -30, -40, -20, 0, 5, 5, 0, -20, -40, -50, -40, -30, -30, -30, -30, -40, -50],
    [-20, -10, -10, -10, -10, -10, -10, -20, -10, 0, 0, 0, 0, 0, 0, -10, -10, 0, 5, 10, 10, 5, 0, -10, -10, 5, 5, 10, 10, 5, 5, -10, -10, 0, 10, 10, 10, 10, 0, -10, -10, 10, 10, 10, 10, 10, 10, -10, -10, 5, 0, 0, 0, 0, 5, -10, -20, -10, -10, -10, -10, -10, -10, -20],
    [0, 0, 0, 0, 0, 0, 0, 0, 5, 10, 10, 10, 10, 10, 10, 5, -5, 0, 0, 0, 0, 0, 0, -5, -5, 0, 0, 0, 0, 0, 0, -5, -5, 0, 0, 0, 0, 0, 0, -5, -5, 0, 0, 0, 0, 0, 0, -5, -5, 0, 0, 0, 0, 0, 0, -5, 0, 0, 0, 5, 5, 0, 0, 0],
    [-20, -10, -10, -5, -5, -10, -10, -20, -10, 0, 0, 0, 0, 0, 0, -10, -10, 0, 5, 5, 5, 5, 0, -10, -5, 0, 5, 5, 5, 5, 0, -5, 0, 0, 5, 5, 5, 5, 0, -5, -10, 5, 5, 5, 5, 5, 0, -10, -10, 0, 5, 0, 0, 0, 0, -10, -20, -10, -10, -5, -5, -10, -10, -20],
    [-30, -40, -40, -50, -50, -40, -40, -30, -30, -40, -40, -50, -50, -40, -40, -30, -30, -40, -40, -50, -50, -40, -40, -30, -30, -40, -40, -50, -50, -40, -40, -30, -20, -30, -30, -40, -40, -30, -30, -20, -10, -20, -20, -20, -20, -20, -20, -10, 20, 20, 0, 0, 0, 0, 20, 20, 20, 30, 10, 0, 0, 10, 30, 20]];
  var KEND = [-50, -40, -30, -20, -20, -30, -40, -50, -30, -20, -10, 0, 0, -10, -20, -30, -30, -10, 20, 30, 30, 20, -10, -30, -30, -10, 30, 40, 40, 30, -10, -30, -30, -10, 30, 40, 40, 30, -10, -30, -30, -10, 20, 30, 30, 20, -10, -30, -30, -30, 0, 0, 0, 0, -30, -30, -50, -30, -30, -30, -30, -30, -30, -50];
  var PASSED = [0, 5, 10, 20, 35, 60, 100, 0];     // bonus for a passed pawn by how far it has walked

  // score of the position for the side to move, in hundredths of a pawn
  function evaluate(g) {
    var b = g.b, s, p, t, r, f, mg = 0, eg = 0, npm = 0, wb = 0, bb = 0, idx, v;
    var wp = [0, 0, 0, 0, 0, 0, 0, 0], bp = [0, 0, 0, 0, 0, 0, 0, 0];
    var wmax = [-1, -1, -1, -1, -1, -1, -1, -1], wmin = [8, 8, 8, 8, 8, 8, 8, 8], bmax = [-1, -1, -1, -1, -1, -1, -1, -1], bmin = [8, 8, 8, 8, 8, 8, 8, 8];
    for (s = 0; s < 120; s++) {
      if (s & 0x88) { s += 7; continue; }
      p = b[s]; if (!p) continue;
      t = p & 7; r = s >> 4; f = s & 7;
      if (p < 8) {
        idx = (7 - r) * 8 + f; v = VAL[t] + PST[t][idx];
        if (t === 6) { mg += PST[6][idx]; eg += KEND[idx]; } else { mg += v; eg += v; }
        if (t === 1) { wp[f]++; if (r > wmax[f]) wmax[f] = r; if (r < wmin[f]) wmin[f] = r; } else if (t !== 6) { npm += VAL[t]; if (t === 3) wb++; }
      } else {
        idx = r * 8 + f; v = VAL[t] + PST[t][idx];
        if (t === 6) { mg -= PST[6][idx]; eg -= KEND[idx]; } else { mg -= v; eg -= v; }
        if (t === 1) { bp[f]++; if (r < bmin[f]) bmin[f] = r; if (r > bmax[f]) bmax[f] = r; } else if (t !== 6) { npm += VAL[t]; if (t === 3) bb++; }
      }
    }
    if (wb >= 2) { mg += 30; eg += 40; } if (bb >= 2) { mg -= 30; eg -= 40; }
    for (f = 0; f < 8; f++) {
      if (wp[f] > 1) { mg -= 12; eg -= 20; } if (bp[f] > 1) { mg += 12; eg += 20; }
      // passed pawn: no enemy pawn in front of it on its own file or the two next to it
      if (wp[f]) { r = wmax[f]; if (bmax[f] < r && (f === 0 || bmax[f - 1] <= r) && (f === 7 || bmax[f + 1] <= r)) { mg += PASSED[r] >> 1; eg += PASSED[r]; } }
      if (bp[f]) { r = bmin[f]; if (wmin[f] > r && (f === 0 || wmin[f - 1] >= r) && (f === 7 || wmin[f + 1] >= r)) { mg -= PASSED[7 - r] >> 1; eg -= PASSED[7 - r]; } }
    }
    var ph = npm > 6200 ? 6200 : npm, sc = Math.round((mg * ph + eg * (6200 - ph)) / 6200);
    return (g.turn ? -sc : sc) + 8;
  }

  function Searcher(g) {
    this.g = g; this.tt = new Map(); this.nodes = 0; this.stop = false; this.deadline = 0;
    this.killers = []; this.hist = new Int32Array(16 * 128);
  }
  var S = Searcher.prototype;
  S.order = function (ms, ttm, ply) {
    var b = this.g.b, k = this.killers[ply] || [0, 0], sc = new Array(ms.length), i, m, to, v, a;
    for (i = 0; i < ms.length; i++) {
      m = ms[i]; to = (m >> 7) & 127; v = b[to] & 7;
      if (m === ttm) a = 1e7;
      else if (v || (m >> 17) === 2) a = 1e6 + (v || 1) * 100 - (b[m & 127] & 7);
      else if ((m >> 14) & 7) a = 9e5 + ((m >> 14) & 7);
      else if (m === k[0]) a = 8e5; else if (m === k[1]) a = 7e5;
      else a = this.hist[b[m & 127] * 128 + to];
      sc[i] = a;
    }
    return sc;
  };
  function pick(ms, sc, i) {       // move the best remaining move to position i
    var best = i, j, t;
    for (j = i + 1; j < ms.length; j++) if (sc[j] > sc[best]) best = j;
    if (best !== i) { t = ms[i]; ms[i] = ms[best]; ms[best] = t; t = sc[i]; sc[i] = sc[best]; sc[best] = t; }
    return ms[i];
  }
  S.tick = function () {
    if ((++this.nodes & 1023) === 0 && this.deadline && Date.now() > this.deadline) this.stop = true;
  };
  S.qs = function (alpha, beta, ply) {
    this.tick(); if (this.stop) return 0;
    var g = this.g, stand = evaluate(g);
    if (stand >= beta) return stand;
    if (stand > alpha) alpha = stand;
    if (ply > 40) return stand;
    var ms = g.gen(true), sc = this.order(ms, 0, ply), us = g.turn, i, m, v;
    for (i = 0; i < ms.length; i++) {
      m = pick(ms, sc, i);
      if (stand + VAL[g.b[(m >> 7) & 127] & 7] + 200 < alpha && !((m >> 14) & 7)) continue;
      g.make(m);
      if (g.attacked(g.ksq[us], us ^ 1)) { g.undo(); continue; }
      v = -this.qs(-beta, -alpha, ply + 1); g.undo();
      if (this.stop) return 0;
      if (v > alpha) { alpha = v; if (v >= beta) return v; }
    }
    return alpha;
  };
  S.search = function (depth, alpha, beta, ply, canNull) {
    this.tick(); if (this.stop) return 0;
    var g = this.g, us = g.turn;
    if (ply > 0 && (g.half >= 100 || g.repeats() >= 2 || g.insufficient())) return 0;
    var chk = g.inCheck(); if (chk) depth++;
    if (depth <= 0) return this.qs(alpha, beta, ply);
    var key = g.hl, e = this.tt.get(key), ttm = 0;
    if (e && e.h === g.hh) {
      ttm = e.m;
      if (ply > 0 && e.d >= depth) {
        if (e.f === 0) return e.s;
        if (e.f === 1 && e.s >= beta) return e.s;
        if (e.f === 2 && e.s <= alpha) return e.s;
      }
    }
    if (canNull && !chk && depth >= 3 && ply > 0 && beta < MATE - 1000) {
      var b = g.b, s, big = false;
      for (s = 0; s < 120 && !big; s++) { if (s & 0x88) { s += 7; continue; } var p = b[s]; if (p && (p >> 3) === us && (p & 7) > 1 && (p & 7) < 6) big = true; }
      if (big) {
        g.makeNull(); var nv = -this.search(depth - 3, -beta, -beta + 1, ply + 1, false); g.undoNull();
        if (this.stop) return 0;
        if (nv >= beta) return beta;
      }
    }
    var ms = g.gen(false), sc = this.order(ms, ttm, ply), a0 = alpha, best = -INF, bm = 0, n = 0, i, m, v, quiet;
    for (i = 0; i < ms.length; i++) {
      m = pick(ms, sc, i);
      quiet = !(g.b[(m >> 7) & 127]) && !((m >> 14) & 7) && (m >> 17) !== 2;
      g.make(m);
      if (g.attacked(g.ksq[us], us ^ 1)) { g.undo(); continue; }
      n++;
      if (n === 1) v = -this.search(depth - 1, -beta, -alpha, ply + 1, true);
      else {
        var red = depth >= 3 && n > 4 && quiet && !chk ? 1 : 0;
        v = -this.search(depth - 1 - red, -alpha - 1, -alpha, ply + 1, true);
        if (v > alpha && (red || v < beta)) v = -this.search(depth - 1, -beta, -alpha, ply + 1, true);
      }
      g.undo();
      if (this.stop) return 0;
      if (v > best) { best = v; bm = m; }
      if (v > alpha) {
        alpha = v;
        if (v >= beta) {
          if (quiet) {
            var k = this.killers[ply] || (this.killers[ply] = [0, 0]);
            if (k[0] !== m) { k[1] = k[0]; k[0] = m; }
            this.hist[g.b[m & 127] * 128 + ((m >> 7) & 127)] += depth * depth;
          }
          break;
        }
      }
    }
    if (!n) return chk ? -MATE + ply : 0;
    if (best > -MATE + 1000 && best < MATE - 1000) {
      if (this.tt.size > 300000) this.tt.clear();
      this.tt.set(key, { h: g.hh, d: depth, s: best, f: best >= beta ? 1 : best <= a0 ? 2 : 0, m: bm });
    }
    return best;
  };

  var LEVELS = [null,
    { depth: 1, noise: 220, random: 0.30 },
    { depth: 2, noise: 120, random: 0.12 },
    { depth: 2, noise: 50, random: 0.04 },
    { depth: 3, noise: 20, random: 0 },
    { ms: 600, max: 7 },
    { ms: 1500, max: 12 }];

  // best move for the side to move. opt.rand: a function like Math.random (tests pass a fixed one)
  function think(g, level, opt) {
    opt = opt || {};
    var L = LEVELS[level] || LEVELS[3], rand = opt.rand || Math.random, root = g.legal(), S1 = new Searcher(g), i, m, v;
    if (!root.length) return null;
    if (root.length === 1) return { move: C.uci(root[0]), score: 0, depth: 0, nodes: 0 };
    if (L.depth) {
      if (rand() < L.random) { m = root[Math.floor(rand() * root.length)]; return { move: C.uci(m), score: 0, depth: 0, nodes: 0 }; }
      var bestM = root[0], bestV = -Infinity, real = 0;
      for (i = 0; i < root.length; i++) {
        g.make(root[i]); v = -S1.search(L.depth - 1, -INF, INF, 1, true); g.undo();
        if (v > MATE - 1000 && level >= 2) { bestM = root[i]; real = v; break; }       // never miss a checkmate
        var noisy = v + (rand() + rand() + rand() - 1.5) * L.noise;
        if (noisy > bestV) { bestV = noisy; bestM = root[i]; real = v; }
      }
      return { move: C.uci(bestM), score: real, depth: L.depth, nodes: S1.nodes };
    }
    S1.deadline = Date.now() + (opt.ms || L.ms);
    var best = root[0], score = 0, d, done = 0;
    for (d = 1; d <= (opt.max || L.max); d++) {
      var alpha = -INF, cur = 0, sc = S1.order(root, best, 0);
      for (i = 0; i < root.length; i++) {
        m = pick(root, sc, i);
        g.make(m);
        if (i === 0) v = -S1.search(d - 1, -INF, -alpha, 1, true);
        else { v = -S1.search(d - 1, -alpha - 1, -alpha, 1, true); if (v > alpha && !S1.stop) v = -S1.search(d - 1, -INF, -alpha, 1, true); }
        g.undo();
        if (S1.stop) break;
        if (v > alpha) { alpha = v; cur = m; }
      }
      if (S1.stop) { if (cur && i > 0) { best = cur; score = alpha; } break; }
      best = cur; score = alpha; done = d;
      if (alpha > MATE - 1000 || alpha < -MATE + 1000) break;
    }
    return { move: C.uci(best), score: score, depth: done, nodes: S1.nodes };
  }

  return { think: think, evaluate: evaluate, LEVELS: LEVELS };
})(typeof CHESS !== 'undefined' ? CHESS : require('./chess-core.js'));

if (typeof module !== 'undefined' && module.exports) module.exports = CHESS_AI;
else if (typeof self !== 'undefined' && typeof importScripts === 'function') {
  self.onmessage = function (ev) {
    var d = ev.data || {}, out = { id: d.id, move: null };
    try {
      var g = new CHESS.Game(d.fen || CHESS.START), a = (d.moves || '').split(/\s+/).filter(Boolean), i, m;
      for (i = 0; i < a.length; i++) { m = g.fromUci(a[i]); if (!m) throw new Error('bad_move ' + a[i]); g.make(m); }
      var r = CHESS_AI.think(g, d.level || 3, d.opt);
      if (r) { out.move = r.move; out.score = r.score; out.depth = r.depth; out.nodes = r.nodes; }
    } catch (e) { out.error = String(e && e.message || e); }
    self.postMessage(out);
  };
}
