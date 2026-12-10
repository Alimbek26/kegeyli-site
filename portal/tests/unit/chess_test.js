// Chess rules (portal/chess-core.js) and the computer opponent (portal/chess-ai.js). Run: node portal/tests/unit/chess_test.js
const fs = require('fs'), path = require('path');
const C = require('../../chess-core.js'), AI = require('../../chess-ai.js');
let fails = 0;
function ok(cond, msg) { if (!cond) { fails++; console.log('FAIL', msg); } else console.log('ok  ', msg); }

// 1. Move counting ("perft") against the published numbers: proves castling, en passant, promotion, pins and checks.
function perft(g, d) { const ms = g.legal(); if (d === 1) return ms.length; let n = 0; for (const m of ms) { g.make(m); n += perft(g, d - 1); g.undo(); } return n; }
[[C.START, 4, 197281, 'start position'],
 ['r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1', 3, 97862, 'castling + pins'],
 ['8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1', 4, 43238, 'en passant pins'],
 ['r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1', 3, 9467, 'promotions'],
 ['rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8', 3, 62379, 'promotion with check'],
].forEach(([fen, d, want, name]) => { const g = new C.Game(fen), n = perft(g, d); ok(n === want && g.fen() === fen, `perft ${name}: ${n} (expected ${want})`); });

// 2. Position keys stay right while moves are made and taken back (they decide "threefold repetition").
(function () {
  let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  let bad = 0, plies = 0;
  for (let k = 0; k < 30; k++) {
    const g = new C.Game();
    for (let i = 0; i < 120; i++) {
      const ms = g.legal(); if (!ms.length) break;
      g.make(ms[Math.floor(rnd() * ms.length)]); plies++;
      const l = g.hl, h = g.hh, f = g.fen(); g.rehash(); if (g.hl !== l || g.hh !== h) bad++;
      if (new C.Game(f).fen() !== f) bad++;
    }
    while (g.st.length) g.undo();
    if (g.fen() !== C.START) bad++;
  }
  ok(bad === 0 && plies > 2000, `keys and FEN stay correct over ${plies} random moves and when everything is taken back`);
})();

// 3. Game endings
const play = s => C.replay(s, true);
let r = play('f2f3 e7e5 g2g4 d8h4');
ok(r.ok && r.status.over && r.status.result === '0-1' && r.status.reason === 'mate' && r.san.join(' ') === 'f3 e5 g4 Qh4#', "fool's mate: Black wins, written Qh4#");
r = play('e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7');
ok(r.status.result === '1-0' && r.san[6] === 'Qxf7#', "scholar's mate: White wins, written Qxf7#");
ok(new C.Game('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1').status().reason === 'stalemate', 'stalemate is a draw');
ok(new C.Game('8/8/4k3/8/8/2N5/4K3/8 w - - 0 1').status().reason === 'material', 'king + knight against king: draw');
ok(new C.Game('8/8/4k3/8/8/2B1b3/4K3/8 w - - 0 1').status().reason === 'material', 'bishops on the same colour: draw');   // c3 and e3 are both dark
ok(!new C.Game('8/8/4k3/8/8/2B2b2/4K3/8 w - - 0 1').status().over, 'bishops on different colours: play goes on');
ok(!new C.Game('8/8/4k3/8/8/2P5/4K3/8 w - - 0 1').status().over, 'king + pawn: play goes on');
r = play('g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8');
ok(r.status.over && r.status.reason === 'repetition', 'same position three times: draw');
r = play('g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1');
ok(!r.status.over, 'same position only twice: not yet a draw');
ok(new C.Game('8/8/4k3/8/8/2R5/4K3/8 w - - 100 80').status().reason === 'fifty', '50 moves without a capture or pawn move: draw');
r = play('e2e4 e7e5 e1e3');
ok(!r.ok && r.illegalAt === 2, 'an impossible move (king jumps two squares) is caught at the right place');
r = play('e2e4 e7e5 d1h5 e8e7');
ok(r.ok, 'walking the king is allowed when the square is safe');
r = play('e2e4 d7d5 f1b5 b8a6');
ok(!r.ok && r.illegalAt === 3, 'a move that leaves your own king in check is refused');
r = play('f2f3 e7e5 g2g4 d8h4 a2a3');
ok(r.ok && r.ply === 4 && r.status.result === '0-1', 'moves sent after checkmate are ignored');

// 4. Writing moves
let g = new C.Game('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1');
ok(g.san(g.fromUci('e1g1')) === 'O-O' && g.san(g.fromUci('e1c1')) === 'O-O-O', 'castling is written O-O and O-O-O');
g = new C.Game('4k3/8/8/8/8/8/8/RN2K1NR w - - 0 1'); g.load('4k3/8/8/8/8/5N2/8/1N2K3 w - - 0 1');
ok(g.san(g.fromUci('b1d2')) === 'Nbd2' && g.san(g.fromUci('f3d2')) === 'Nfd2', 'two knights can reach one square: Nbd2 / Nfd2');
g = new C.Game('4k3/P7/8/8/8/8/8/4K3 w - - 0 1');
ok(g.san(g.fromUci('a7a8q')) === 'a8=Q+' && g.fromUci('a7a8') === 0 && g.fromUci('a7a8k') === 0, 'promotion: a8=Q+, and a pawn must become a piece');
g = new C.Game(); 'e2e4 a7a6 e4e5 d7d5'.split(' ').forEach(u => g.make(g.fromUci(u)));
ok(g.san(g.fromUci('e5d6')) === 'exd6' && (g.make(g.fromUci('e5d6')), g.get(C.sqOf('d5')) === 0), 'en passant takes the pawn that just passed');

// 5. The computer
const fixed = () => { let s = 11; return () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff; };
const M1 = '6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1';      // Ra8#
for (let lv = 2; lv <= 6; lv++) {
  let found = 0; const rr = fixed(), tries = lv < 4 ? 10 : 1;
  // random numbers kept above 0.31, so the weak levels do not pick their deliberate random move here
  for (let k = 0; k < tries; k++) if (AI.think(new C.Game(M1), lv, { rand: () => 0.31 + 0.69 * rr() }).move === 'a1a8') found++;
  ok(found === tries, `level ${lv} plays checkmate in one when it is not making a deliberate slip`);
}
r = AI.think(new C.Game('r1b2k1r/ppp1bppp/8/1B1Q4/5q2/2P5/PPP2PPP/R3R1K1 w - - 1 1'), 5, { ms: 1500 });
ok(r.move === 'd5d8', 'level 5 finds a checkmate in two (queen sacrifice Qd8+) — played ' + r.move);
r = AI.think(new C.Game('rnb1kbnr/pppp1ppp/8/4p1q1/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3'), 4, { rand: () => 0.5 });
ok(r.move === 'f3g5', 'level 4 takes a queen left hanging — played ' + r.move);
(function () {
  const rr = fixed(), gm = new C.Game(); let st = gm.status(), n = 0;
  while (!st.over && n < 200) { const lv = gm.turn === 0 ? 5 : 1; const mv = AI.think(gm, lv, { rand: rr, ms: 60, max: 4 }); gm.make(gm.fromUci(mv.move)); st = gm.status(); n++; }
  ok(st.over && st.result === '1-0', `the strong level (White) beats level 1 (Black): ${st.result || 'unfinished'} by ${st.reason} in ${n} half-moves`);
})();
ok(AI.think(new C.Game('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1'), 3) === null, 'no move is returned when the game is over');

// 6. The referee function carries a copy of the rules: it must be the same text.
//    `node portal/tests/unit/chess_test.js --sync` writes the fresh copy into the function file.
(function () {
  const f = path.join(__dirname, '../../functions/chess-referee/index.ts');
  if (!fs.existsSync(f)) return ok(false, 'referee function file is missing');
  let ts = fs.readFileSync(f, 'utf8'); const core = fs.readFileSync(path.join(__dirname, '../../chess-core.js'), 'utf8');
  const A = '// >>> chess-core.js', B = '// <<< chess-core.js';
  const cut = () => { const a = ts.indexOf(A), b = ts.indexOf(B); return a >= 0 && b > a ? [ts.indexOf('\n', a) + 1, b] : null; };
  let c = cut();
  if (c && process.argv.includes('--sync')) { ts = ts.slice(0, c[0]) + core.trim() + '\n' + ts.slice(c[1]); fs.writeFileSync(f, ts); c = cut(); }
  ok(!!c && ts.slice(c[0], c[1]).trim() === core.trim(), 'the referee holds an exact copy of chess-core.js (refresh it with --sync)');
})();
// 7. Daily puzzles (_src/data/chess-puzzles.json and the copy inside portal/sql/73-chess-plus.sql): every solution is
//    legal, ends in checkmate, and at each step the solver has exactly ONE move that still forces mate in time.
(function () {
  const list = JSON.parse(fs.readFileSync(path.join(__dirname, '../../../_src/data/chess-puzzles.json'), 'utf8'));
  const sql = fs.readFileSync(path.join(__dirname, '../../sql/73-chess-plus.sql'), 'utf8');
  function forcedAny(g, n) { if (n < 1) return false; for (const m of g.legal()) { g.make(m); const rep = g.legal(); let okk; if (!rep.length) okk = g.inCheck(); else if (n === 1) okk = false; else { okk = true; for (const r of rep) { g.make(r); const s = forcedAny(g, n - 1); g.undo(); if (!s) { okk = false; break; } } } g.undo(); if (okk) return true; } return false; }
  function winners(g, n) { return g.legal().filter(m => { g.make(m); const rep = g.legal(); let okk; if (!rep.length) okk = g.inCheck(); else if (n === 1) okk = false; else okk = rep.every(r => { g.make(r); const s = forcedAny(g, n - 1); g.undo(); return s; }); g.undo(); return okk; }); }
  let bad = [], inSql = 0; const seen = new Set();
  list.forEach((p, k) => {
    const g = new C.Game(p.fen), sol = p.sol.split(' '); let left = p.n, okk = sol.length === 2 * p.n - 1 && !seen.has(p.fen);
    seen.add(p.fen);
    for (let i = 0; okk && i < sol.length; i++) {
      if (i % 2 === 0) { const w = winners(g, left); if (w.length !== 1 || C.uci(w[0]) !== sol[i]) okk = false; left--; }
      const m = g.fromUci(sol[i]); if (!m) okk = false; else g.make(m);
    }
    if (okk && g.status().reason !== 'mate') okk = false;
    if (!okk) bad.push(k + 1);
    if (sql.includes(`(${k + 1}, '${p.fen}', '${p.sol}', ${p.n})`)) inSql++;
  });
  ok(list.length >= 150 && bad.length === 0, `${list.length} daily puzzles: each has one right move at every step and ends in checkmate` + (bad.length ? ' — wrong: ' + bad.join(',') : ''));
  ok(inSql === list.length, 'the SQL file holds the same puzzles as the list (' + inSql + '/' + list.length + ')');
})();

// 8. Lessons (_src/chess_lessons.py): every task can be done.
(function () {
  const out = require('child_process').execFileSync('python3', ['-c', 'import sys, json; sys.path.insert(0, sys.argv[1]); import chess_lessons as L; print(json.dumps(L.for_lang(1)))', path.join(__dirname, '../../../_src')], { encoding: 'utf8' });
  const lessons = JSON.parse(out), bad = []; let n = 0;
  for (const l of lessons) l.tasks.forEach((t, k) => {
    n++; const g = new C.Game(t.fen), id = l.id + '#' + (k + 1);
    if (g.turn !== 0) return bad.push(id + ' not White to move');
    if (t.t === 'stars') {
      let at = C.sqOf(t.piece), todo = t.stars.map(C.sqOf); if (!g.get(at) || g.get(at) > 7) return bad.push(id + ' no white piece on ' + t.piece);
      // walk the stars in the given order, each time by the shortest way (Black never moves)
      for (const star of todo) {
        const seenSq = new Set([g.fen()]); let frontier = [[g.fen(), at]], found = null;
        for (let depth = 0; depth < 6 && !found; depth++) {
          const next = [];
          for (const [f, sq] of frontier) { const h = new C.Game(f); for (const m of h.legal()) { if (C.from(m) !== sq || C.to(m) === h.ksq[1] || (C.promo(m) && C.promo(m) !== 5)) continue; h.make(m); h.turn = 0; h.ep = -1; const nf = h.fen(); if (C.to(m) === star) { found = nf; break; } if (!seenSq.has(nf)) { seenSq.add(nf); next.push([nf, C.to(m)]); } h.load(f); } if (found) break; }
          frontier = next;
        }
        if (!found) return bad.push(id + ' star cannot be reached');
        g.load(found); at = star;
      }
    } else {
      const ms = g.legal(), good = ms.filter(m => { if (t.accept === 'any') return true; if (Array.isArray(t.accept)) return t.accept.includes(C.uci(m)); g.make(m); const s = g.status(); g.undo(); return t.accept === 'mate' ? s.reason === 'mate' : s.check; });
      if (!good.length || (Array.isArray(t.accept) && good.length !== t.accept.length)) bad.push(id + ' has no legal answer');
      if (t.accept !== 'any' && good.length === ms.length) bad.push(id + ' every move is right');
    }
  });
  ok(lessons.length === 12 && n >= 28 && bad.length === 0, `${lessons.length} lessons, ${n} tasks: every task can be done` + (bad.length ? ' — ' + bad.join('; ') : ''));
})();
process.exit(fails ? 1 : 0);
