// Makes the chess puzzles for games/chess/ (daily puzzle). Run by hand, rarely:
//   node _src/chess_puzzles_make.js <seed> <games> /tmp/part-<seed>.json      (saved every 10 games; several seeds can run side by side)
//   node _src/chess_puzzles_make.js --merge /tmp/part-*.json                     → _src/data/chess-puzzles.json
// How: the school's own chess computer plays games against itself; every position is searched for a forced
// checkmate in 1, 2 or 3 moves that has exactly ONE correct move at every step (so the answer is never arguable).
// The puzzles are ours (made here), no outside database is used. Checked again by portal/tests/unit/chess_test.js.
const fs = require('fs'), path = require('path');
const C = require('../portal/chess-core.js'), AI = require('../portal/chess-ai.js');

function forcedAny(g, n) {            // can the side to move force mate in n moves or fewer?
  if (n < 1) return false;
  const ms = g.legal();
  for (const m of ms) {
    g.make(m); const rep = g.legal(); let ok;
    if (!rep.length) ok = g.inCheck();
    else if (n === 1) ok = false;
    else { ok = true; for (const r of rep) { g.make(r); const s = forcedAny(g, n - 1); g.undo(); if (!s) { ok = false; break; } } }
    g.undo(); if (ok) return true;
  }
  return false;
}
function forced(g, n) {               // every first move that forces mate in n moves or fewer
  const out = [];
  for (const m of g.legal()) {
    g.make(m); const rep = g.legal(); let ok;
    if (!rep.length) ok = g.inCheck();
    else if (n === 1) ok = false;
    else { ok = true; for (const r of rep) { g.make(r); const s = forcedAny(g, n - 1); g.undo(); if (!s) { ok = false; break; } } }
    g.undo(); if (ok) out.push(m);
  }
  return out;
}
// the one solution line of an exact mate in n ("solver defender solver …"), or null if any step has a second answer
function line(g, n) {
  if (n > 1 && forcedAny(g, n - 1)) return null;
  const f = forced(g, n); if (f.length !== 1) return null;
  const m = f[0], out = [C.uci(m)];
  if (n === 1) return out;
  g.make(m);
  let best = null;
  for (const r of g.legal()) {        // a defence that holds out the full n-1 moves and leaves the solver one answer each time
    g.make(r); const rest = forcedAny(g, n - 2) ? null : line(g, n - 1); g.undo();
    if (rest) { best = { r, rest }; break; }
  }
  g.undo();
  return best ? out.concat([C.uci(best.r)], best.rest) : null;
}
const VAL = [0, 1, 3, 3, 5, 9, 0];
function info(g) { let w = 0, b = 0, n = 0; for (let s = 0; s < 120; s++) { if (s & 0x88) { s += 7; continue; } const p = g.b[s]; if (!p) continue; n++; if (p < 8) w += VAL[p & 7]; else b += VAL[p & 7]; } return { lead: g.turn ? b - w : w - b, pieces: n }; }
function rng(seed) { let s = seed >>> 0 || 1; return () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296; }

if (process.argv[2] === '--merge') {
  const seen = new Set(); let all = [];
  for (const f of process.argv.slice(3)) for (const p of JSON.parse(fs.readFileSync(f, 'utf8'))) { const k = p.fen.split(' ')[0]; if (!seen.has(k)) { seen.add(k); all.push(p); } }
  // balanced positions first (a lopsided position is a dull puzzle); at most 2 puzzles from one game
  const perGame = {}; all.sort((a, b) => Math.abs(a.lead) - Math.abs(b.lead) || b.pieces - a.pieces);
  all = all.filter(p => p.lead <= 9 && (perGame[p.game] = (perGame[p.game] || 0) + 1) <= 2);
  const want = { 1: 96, 2: 96, 3: 32 }, by = { 1: [], 2: [], 3: [] };
  for (const p of all) if (by[p.n].length < want[p.n]) by[p.n].push(p);
  // a week: Mon–Wed mate in 1, Thu–Sat mate in 2, Sun mate in 3  (puzzle 1 is shown on a Monday)
  const week = [1, 1, 1, 2, 2, 2, 3], out = []; const left = { 1: by[1].slice(), 2: by[2].slice(), 3: by[3].slice() };
  for (let i = 0; i < 400; i++) { const n = week[i % 7], pool = left[n]; if (!pool.length) break; const p = pool.shift(); out.push({ fen: p.fen, sol: p.sol, n: p.n }); }
  fs.writeFileSync(path.join(__dirname, 'data/chess-puzzles.json'), '[\n' + out.map(p => JSON.stringify(p)).join(',\n') + '\n]\n');
  console.error('found', all.length, 'kept', out.length, { m1: by[1].length, m2: by[2].length, m3: by[3].length });
  process.exit(0);
}
const seed = +process.argv[2] || 1, games = +process.argv[3] || 50, R = rng(seed * 7919), out = [];
for (let k = 0; k < games; k++) {
  const g = new C.Game(), lv = [2 + Math.floor(R() * 3), 2 + Math.floor(R() * 3)]; let st = g.status(), ply = 0;
  while (!st.over && ply < 160) {
    if (ply >= 16) {
      const f = g.fen(); let n = 0, sol = null;
      if (forcedAny(g, 1)) { sol = line(g, 1); n = 1; }
      else if (g.legal().some(m => { g.make(m); const c = g.inCheck(); g.undo(); return c; })) {      // mates in 2 and 3 start with a check here (keeps the search quick)
        if (forcedAny(g, 2)) { sol = line(g, 2); n = 2; } else if (ply % 2 === k % 2 && forcedAny(g, 3)) { sol = line(g, 3); n = 3; }
      }
      if (sol) { const i = info(g); out.push({ fen: f, sol: sol.join(' '), n, lead: i.lead, pieces: i.pieces, game: seed + ':' + k }); }
    }
    const mv = ply < 6 ? (() => { const ms = g.legal(); return C.uci(ms[Math.floor(R() * ms.length)]); })() : AI.think(g, lv[ply % 2], { rand: R }).move;
    g.make(g.fromUci(mv)); st = g.status(); ply++;
  }
  if (k % 10 === 9) { console.error('seed', seed, 'games', k + 1, 'puzzles', out.length); if (process.argv[4]) fs.writeFileSync(process.argv[4], JSON.stringify(out)); }
}
if (process.argv[4]) fs.writeFileSync(process.argv[4], JSON.stringify(out)); else console.log(JSON.stringify(out));
