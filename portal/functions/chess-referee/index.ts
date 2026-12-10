// @ts-nocheck  (the rules below are plain JavaScript, copied from portal/chess-core.js)
// Supabase Edge Function "chess-referee": the referee for online chess on kegeyliqm.uz (games/chess/).
// A player's browser calls it when it sees the game end (checkmate, stalemate, draw by rule) or sees a move that
// is not possible. The referee reads the moves from the database, plays the whole game again with the school's
// own chess rules and, if the game really is over (or somebody cheated), tells the database: chess_judge().
// Only this function can call chess_judge (service key), so nobody can simply announce "I won".
//
// Deploy: Supabase → Edge Functions → Deploy a new function, name `chess-referee`, paste this file, keep
// "Verify JWT" ON (only signed-in portal members play). No secrets to add.
// Request (POST JSON): { id: "<game id>" }
// Answer: { ok: true, status: "live"|"done"|…, verdict: null | { result: "1-0"|"0-1"|"1/2-1/2", reason } }
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

// >>> chess-core.js (exact copy; refresh with: node portal/tests/unit/chess_test.js --sync)
// Chess rules for kegeyliqm.uz (games/chess/). One file, no dependencies, used in four places:
//   the page (_src/chess.py), the computer opponent (portal/chess-ai.js, a Web Worker),
//   the referee Edge Function (a copy sits inside portal/functions/chess-referee/index.ts) and the tests.
// If you change this file, run:  node portal/tests/unit/chess_test.js   (it also checks the referee's copy).
// Board: "0x88" array (square = rank*16 + file, a1 = 0). Pieces: P1 N2 B3 R4 Q5 K6, black = +8.
// A move is one number: from | to<<7 | promotion<<14 | flag<<17 (flag 1 double push, 2 en passant, 3 O-O, 4 O-O-O).
var CHESS = (function () {
  'use strict';
  var START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
  var LET = ' PNBRQK', SYM = { p: 1, n: 2, b: 3, r: 4, q: 5, k: 6 };
  var N_OFF = [-33, -31, -18, -14, 14, 18, 31, 33], K_OFF = [-17, -16, -15, -1, 1, 15, 16, 17];
  var B_OFF = [-17, -15, 15, 17], R_OFF = [-16, -1, 1, 16];
  // castling rights lost when a piece leaves or lands on these squares (bits: 1 K, 2 Q, 4 k, 8 q)
  var CMASK = new Int8Array(128); for (var i = 0; i < 128; i++) CMASK[i] = 15;
  CMASK[4] = 12; CMASK[0] = 13; CMASK[7] = 14; CMASK[116] = 3; CMASK[112] = 7; CMASK[119] = 11;
  // position keys (two 32-bit halves), fixed numbers so every device computes the same key
  var seed = 0x2F6E2B1;
  function rnd() { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return (t ^ t >>> 14) | 0; }
  var ZL = new Int32Array(16 * 128), ZH = new Int32Array(16 * 128), ZX = new Int32Array(64);
  for (i = 0; i < 16 * 128; i++) { ZL[i] = rnd(); ZH[i] = rnd(); }
  for (i = 0; i < 64; i++) ZX[i] = rnd();       // 0-1 turn, 2-33 castling (lo/hi), 34-49 en-passant file (lo/hi)

  function sqName(s) { return 'abcdefgh'.charAt(s & 7) + ((s >> 4) + 1); }
  function sqOf(n) { return (n.charCodeAt(1) - 49) * 16 + (n.charCodeAt(0) - 97); }
  function mFrom(m) { return m & 127; } function mTo(m) { return (m >> 7) & 127; }
  function mPromo(m) { return (m >> 14) & 7; } function mFlag(m) { return m >> 17; }
  function uci(m) { return sqName(m & 127) + sqName((m >> 7) & 127) + (mPromo(m) ? ' pnbrqk'.charAt(mPromo(m)) : ''); }

  function Game(fen) { this.b = new Int8Array(128); this.st = []; this.keys = []; this.load(fen || START); }
  var G = Game.prototype;

  G.load = function (fen) {
    var p = String(fen).trim().split(/\s+/), rows = (p[0] || '').split('/'), b = this.b, r, f, c, k;
    if (rows.length !== 8) throw new Error('bad_fen');
    for (k = 0; k < 128; k++) b[k] = 0;
    this.ksq = [-1, -1];
    for (r = 0; r < 8; r++) {
      f = 0;
      for (k = 0; k < rows[r].length; k++) {
        c = rows[r].charAt(k);
        if (c >= '1' && c <= '8') f += +c;
        else {
          var t = SYM[c.toLowerCase()]; if (!t || f > 7) throw new Error('bad_fen');
          var s = (7 - r) * 16 + f, col = c === c.toLowerCase() ? 1 : 0;
          b[s] = t + col * 8; if (t === 6) this.ksq[col] = s; f++;
        }
      }
      if (f !== 8) throw new Error('bad_fen');
    }
    if (this.ksq[0] < 0 || this.ksq[1] < 0) throw new Error('bad_fen');
    this.turn = p[1] === 'b' ? 1 : 0;
    this.cas = 0; var cs = p[2] || '-';
    if (cs.indexOf('K') >= 0) this.cas |= 1; if (cs.indexOf('Q') >= 0) this.cas |= 2;
    if (cs.indexOf('k') >= 0) this.cas |= 4; if (cs.indexOf('q') >= 0) this.cas |= 8;
    this.ep = p[3] && p[3] !== '-' && /^[a-h][36]$/.test(p[3]) ? sqOf(p[3]) : -1;
    this.half = parseInt(p[4], 10) || 0; this.full = parseInt(p[5], 10) || 1;
    this.st.length = 0; this.keys.length = 0; this.rehash();
    return this;
  };
  G.rehash = function () {
    var l = 0, h = 0, b = this.b, s;
    for (s = 0; s < 120; s++) if (!(s & 0x88) && b[s]) { l ^= ZL[b[s] * 128 + s]; h ^= ZH[b[s] * 128 + s]; }
    if (this.turn) { l ^= ZX[0]; h ^= ZX[1]; }
    l ^= ZX[2 + this.cas]; h ^= ZX[18 + this.cas];
    if (this.ep >= 0) { l ^= ZX[34 + (this.ep & 7)]; h ^= ZX[42 + (this.ep & 7)]; }
    this.hl = l; this.hh = h;
  };
  G.fen = function () {
    var o = '', r, f, e, p, b = this.b;
    for (r = 7; r >= 0; r--) {
      e = 0;
      for (f = 0; f < 8; f++) {
        p = b[r * 16 + f];
        if (!p) e++; else { if (e) { o += e; e = 0; } var ch = LET.charAt(p & 7); o += p & 8 ? ch.toLowerCase() : ch; }
      }
      if (e) o += e; if (r) o += '/';
    }
    var c = (this.cas & 1 ? 'K' : '') + (this.cas & 2 ? 'Q' : '') + (this.cas & 4 ? 'k' : '') + (this.cas & 8 ? 'q' : '');
    return o + (this.turn ? ' b ' : ' w ') + (c || '-') + ' ' + (this.ep >= 0 ? sqName(this.ep) : '-') + ' ' + this.half + ' ' + this.full;
  };
  G.get = function (s) { return this.b[s]; };

  // is square s attacked by colour `by`?
  G.attacked = function (s, by) {
    var b = this.b, o = by * 8, i, t, d, p;
    if (by === 0) { t = s - 15; if (!(t & 0x88) && b[t] === 1) return true; t = s - 17; if (!(t & 0x88) && b[t] === 1) return true; }
    else { t = s + 15; if (!(t & 0x88) && b[t] === 9) return true; t = s + 17; if (!(t & 0x88) && b[t] === 9) return true; }
    for (i = 0; i < 8; i++) {
      t = s + N_OFF[i]; if (!(t & 0x88) && b[t] === 2 + o) return true;
      t = s + K_OFF[i]; if (!(t & 0x88) && b[t] === 6 + o) return true;
    }
    for (i = 0; i < 4; i++) {
      d = B_OFF[i]; t = s + d;
      while (!(t & 0x88)) { p = b[t]; if (p) { if (p === 3 + o || p === 5 + o) return true; break; } t += d; }
      d = R_OFF[i]; t = s + d;
      while (!(t & 0x88)) { p = b[t]; if (p) { if (p === 4 + o || p === 5 + o) return true; break; } t += d; }
    }
    return false;
  };
  G.inCheck = function () { return this.attacked(this.ksq[this.turn], this.turn ^ 1); };

  // every move that follows how the pieces move; the king may still be left in check (see legal())
  G.gen = function (capsOnly) {
    var b = this.b, us = this.turn, o = us * 8, out = [], s, p, t, i, d, q, offs;
    for (s = 0; s < 120; s++) {
      if (s & 0x88) { s += 7; continue; }
      p = b[s]; if (!p || (p >> 3) !== us) continue;
      switch (p & 7) {
        case 1:
          var up = us ? -16 : 16, r = s >> 4, last = us ? 1 : 6, first = us ? 6 : 1;
          t = s + up;
          if (!b[t]) {
            if (r === last) { out.push(s | t << 7 | 5 << 14); if (!capsOnly) out.push(s | t << 7 | 2 << 14, s | t << 7 | 4 << 14, s | t << 7 | 3 << 14); }
            else if (!capsOnly) { out.push(s | t << 7); if (r === first && !b[t + up]) out.push(s | (t + up) << 7 | 1 << 17); }
          }
          for (i = -1; i <= 1; i += 2) {
            t = s + up + i; if (t & 0x88) continue; q = b[t];
            if (q && (q >> 3) !== us) {
              if (r === last) out.push(s | t << 7 | 5 << 14, s | t << 7 | 2 << 14, s | t << 7 | 4 << 14, s | t << 7 | 3 << 14);
              else out.push(s | t << 7);
            } else if (t === this.ep) out.push(s | t << 7 | 2 << 17);
          }
          break;
        case 2: case 6:
          offs = (p & 7) === 2 ? N_OFF : K_OFF;
          for (i = 0; i < 8; i++) { t = s + offs[i]; if (t & 0x88) continue; q = b[t]; if (!q ? !capsOnly : (q >> 3) !== us) out.push(s | t << 7); }
          break;
        default:
          for (i = 0; i < 8; i++) {
            if (i < 4) { if ((p & 7) === 4) continue; d = B_OFF[i]; } else { if ((p & 7) === 3) continue; d = R_OFF[i - 4]; }
            t = s + d;
            while (!(t & 0x88)) { q = b[t]; if (!q) { if (!capsOnly) out.push(s | t << 7); } else { if ((q >> 3) !== us) out.push(s | t << 7); break; } t += d; }
          }
      }
    }
    if (!capsOnly) {
      var k = us ? 116 : 4, them = us ^ 1;
      if (this.ksq[us] === k && (this.cas & (us ? 12 : 3)) && !this.attacked(k, them)) {
        if ((this.cas & (us ? 4 : 1)) && b[k + 3] === 4 + o && !b[k + 1] && !b[k + 2] && !this.attacked(k + 1, them) && !this.attacked(k + 2, them)) out.push(k | (k + 2) << 7 | 3 << 17);
        if ((this.cas & (us ? 8 : 2)) && b[k - 4] === 4 + o && !b[k - 1] && !b[k - 2] && !b[k - 3] && !this.attacked(k - 1, them) && !this.attacked(k - 2, them)) out.push(k | (k - 2) << 7 | 4 << 17);
      }
    }
    return out;
  };

  G.make = function (m) {
    var b = this.b, f = m & 127, t = (m >> 7) & 127, pr = (m >> 14) & 7, fl = m >> 17, p = b[f], cap = b[t], us = this.turn, l = this.hl, h = this.hh;
    this.st.push(m, cap, this.cas, this.ep, this.half, l, h); this.keys.push(l, h);
    l ^= ZX[2 + this.cas]; h ^= ZX[18 + this.cas];
    if (this.ep >= 0) { l ^= ZX[34 + (this.ep & 7)]; h ^= ZX[42 + (this.ep & 7)]; }
    l ^= ZL[p * 128 + f]; h ^= ZH[p * 128 + f];
    if (cap) { l ^= ZL[cap * 128 + t]; h ^= ZH[cap * 128 + t]; }
    b[f] = 0; var np = pr ? pr + us * 8 : p; b[t] = np; l ^= ZL[np * 128 + t]; h ^= ZH[np * 128 + t];
    this.ep = -1;
    if (fl === 1) { this.ep = (f + t) >> 1; }
    else if (fl === 2) { var cs = t + (us ? 16 : -16), cp = b[cs]; b[cs] = 0; l ^= ZL[cp * 128 + cs]; h ^= ZH[cp * 128 + cs]; }
    else if (fl === 3) { var r1 = b[t + 1]; b[t + 1] = 0; b[t - 1] = r1; l ^= ZL[r1 * 128 + t + 1] ^ ZL[r1 * 128 + t - 1]; h ^= ZH[r1 * 128 + t + 1] ^ ZH[r1 * 128 + t - 1]; }
    else if (fl === 4) { var r2 = b[t - 2]; b[t - 2] = 0; b[t + 1] = r2; l ^= ZL[r2 * 128 + t - 2] ^ ZL[r2 * 128 + t + 1]; h ^= ZH[r2 * 128 + t - 2] ^ ZH[r2 * 128 + t + 1]; }
    if ((p & 7) === 6) this.ksq[us] = t;
    this.cas &= CMASK[f] & CMASK[t];
    this.half = (p & 7) === 1 || cap || fl === 2 ? 0 : this.half + 1;
    if (us) this.full++;
    this.turn = us ^ 1;
    l ^= ZX[0]; h ^= ZX[1]; l ^= ZX[2 + this.cas]; h ^= ZX[18 + this.cas];
    if (this.ep >= 0) { l ^= ZX[34 + (this.ep & 7)]; h ^= ZX[42 + (this.ep & 7)]; }
    this.hl = l; this.hh = h;
  };
  G.undo = function () {
    var st = this.st, b = this.b;
    this.hh = st.pop(); this.hl = st.pop(); this.half = st.pop(); this.ep = st.pop(); this.cas = st.pop();
    var cap = st.pop(), m = st.pop(); this.keys.length -= 2;
    var f = m & 127, t = (m >> 7) & 127, pr = (m >> 14) & 7, fl = m >> 17, us = this.turn ^ 1, p = b[t];
    this.turn = us; if (us) this.full--;
    if (pr) p = 1 + us * 8;
    b[f] = p; b[t] = cap;
    if (fl === 2) b[t + (us ? 16 : -16)] = 1 + (us ^ 1) * 8;
    else if (fl === 3) { b[t + 1] = b[t - 1]; b[t - 1] = 0; }
    else if (fl === 4) { b[t - 2] = b[t + 1]; b[t + 1] = 0; }
    if ((p & 7) === 6) this.ksq[us] = f;
    return m;
  };
  // null move (the engine "passes"); undoNull() takes it back
  G.makeNull = function () {
    this.st.push(0, 0, this.cas, this.ep, this.half, this.hl, this.hh); this.keys.push(this.hl, this.hh);
    if (this.ep >= 0) { this.hl ^= ZX[34 + (this.ep & 7)]; this.hh ^= ZX[42 + (this.ep & 7)]; this.ep = -1; }
    this.hl ^= ZX[0]; this.hh ^= ZX[1]; this.turn ^= 1; this.half++;
  };
  G.undoNull = function () {
    var st = this.st; this.hh = st.pop(); this.hl = st.pop(); this.half = st.pop(); this.ep = st.pop(); this.cas = st.pop(); st.pop(); st.pop();
    this.keys.length -= 2; this.turn ^= 1;
  };

  G.legal = function () {
    var ms = this.gen(false), out = [], us = this.turn, i;
    for (i = 0; i < ms.length; i++) { this.make(ms[i]); if (!this.attacked(this.ksq[us], us ^ 1)) out.push(ms[i]); this.undo(); }
    return out;
  };
  G.fromUci = function (u) {
    if (!/^[a-h][1-8][a-h][1-8][qrbn]?$/.test(u)) return 0;
    var f = sqOf(u), t = sqOf(u.slice(2)), pr = u.length > 4 ? SYM[u.charAt(4)] : 0, ms = this.legal(), i;
    for (i = 0; i < ms.length; i++) if ((ms[i] & 127) === f && ((ms[i] >> 7) & 127) === t && ((ms[i] >> 14) & 7) === pr) return ms[i];
    return 0;
  };
  // how many times the current position has happened (counting now)
  G.repeats = function () {
    var n = 1, k = this.keys, i, lim = k.length - 2 * this.half;
    for (i = k.length - 4; i >= 0 && i >= lim; i -= 4) if (k[i] === this.hl && k[i + 1] === this.hh) n++;
    return n;
  };
  G.insufficient = function () {
    var b = this.b, s, p, minors = 0, bl = 0, bd = 0;
    for (s = 0; s < 120; s++) {
      if (s & 0x88) { s += 7; continue; }
      p = b[s] & 7; if (!p || p === 6) continue;
      if (p === 1 || p === 4 || p === 5) return false;
      minors++; if (p === 3) { if (((s >> 4) + (s & 7)) & 1) bl++; else bd++; }
    }
    return minors <= 1 || (minors === bl + bd && (!bl || !bd));
  };
  // { over, result: '1-0' | '0-1' | '1/2-1/2', reason: mate | stalemate | material | repetition | fifty, check }
  G.status = function () {
    var n = this.legal().length, chk = this.inCheck();
    if (!n) return chk ? { over: true, result: this.turn ? '1-0' : '0-1', reason: 'mate', check: true } : { over: true, result: '1/2-1/2', reason: 'stalemate', check: false };
    if (this.insufficient()) return { over: true, result: '1/2-1/2', reason: 'material', check: chk };
    if (this.repeats() >= 3) return { over: true, result: '1/2-1/2', reason: 'repetition', check: chk };
    if (this.half >= 100) return { over: true, result: '1/2-1/2', reason: 'fifty', check: chk };
    return { over: false, result: null, reason: null, check: chk };
  };
  // short notation of a legal move in the current position (Nf3, exd5, O-O, e8=Q+, Qh4#)
  G.san = function (m) {
    var f = m & 127, t = (m >> 7) & 127, pr = (m >> 14) & 7, fl = m >> 17, p = this.b[f] & 7, cap = this.b[t] || fl === 2, s, i;
    if (fl === 3) s = 'O-O'; else if (fl === 4) s = 'O-O-O';
    else {
      s = '';
      if (p === 1) { if (cap) s = 'abcdefgh'.charAt(f & 7); }
      else {
        s = LET.charAt(p);
        var ms = this.legal(), sameF = false, sameR = false, any = false;
        for (i = 0; i < ms.length; i++) {
          var o = ms[i] & 127;
          if (o !== f && ((ms[i] >> 7) & 127) === t && (this.b[o] & 7) === p) { any = true; if ((o & 7) === (f & 7)) sameF = true; if ((o >> 4) === (f >> 4)) sameR = true; }
        }
        if (any) { if (!sameF) s += 'abcdefgh'.charAt(f & 7); else if (!sameR) s += (f >> 4) + 1; else s += sqName(f); }
      }
      if (cap) s += 'x';
      s += sqName(t); if (pr) s += '=' + LET.charAt(pr);
    }
    this.make(m);
    if (this.inCheck()) s += this.legal().length ? '+' : '#';
    this.undo();
    return s;
  };
  G.history = function () { var o = [], i; for (i = 0; i < this.st.length; i += 7) o.push(this.st[i]); return o; };

  // Replays a list of moves ("e2e4 e7e5 …") from the start. Used by the referee and for showing saved games.
  // → { ok, ply (moves played), illegalAt (-1 or the index of the first impossible move), status, game, san[] }
  function replay(list, withSan) {
    var g = new Game(), a = typeof list === 'string' ? list.trim().split(/\s+/).filter(Boolean) : list, san = [], i, m, st = g.status();
    for (i = 0; i < a.length; i++) {
      if (st.over) break;
      m = g.fromUci(a[i]);
      if (!m) return { ok: false, ply: i, illegalAt: i, status: st, game: g, san: san };
      if (withSan) san.push(g.san(m));
      g.make(m); st = g.status();
    }
    return { ok: true, ply: i, illegalAt: -1, status: st, game: g, san: san };
  }

  return { Game: Game, START: START, replay: replay, uci: uci, sqName: sqName, sqOf: sqOf, from: mFrom, to: mTo, promo: mPromo, flag: mFlag };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = CHESS;
// <<< chess-core.js

const env = (k: string, d?: string) => Deno.env.get(k) ?? d ?? "";
const SITE = "https://kegeyliqm.uz";
const ORIGINS = [/^https:\/\/(www\.)?kegeyliqm\.uz$/, /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/];
function cors(req: Request) {
  const o = req.headers.get("origin") ?? "";
  return {
    "Access-Control-Allow-Origin": ORIGINS.some((r) => r.test(o)) ? o : SITE,
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}
function serverKey(): string {
  try {
    const keys = JSON.parse(env("SUPABASE_SECRET_KEYS", "{}"));
    const v = keys.default ?? Object.values(keys)[0];
    if (typeof v === "string" && v) return v;
  } catch { /* ignore */ }
  return env("SUPABASE_SERVICE_ROLE_KEY");
}
const admin = createClient(env("SUPABASE_URL"), serverKey(), { auth: { persistSession: false, autoRefreshToken: false } });

// What do the rules say about this list of moves? null = the game goes on.
export function verdict(moves: string): { result: string; reason: string } | null {
  const r = CHESS.replay(moves || "", false);
  if (!r.ok) return { result: r.illegalAt % 2 === 0 ? "0-1" : "1-0", reason: "illegal" };   // the player who made it loses
  if (r.status.over) return { result: r.status.result, reason: r.status.reason };
  return null;
}

export async function handle(req: Request, db = admin): Promise<Response> {
  const headers = { ...cors(req), "Content-Type": "application/json" };
  const out = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers });
  if (req.method === "OPTIONS") return new Response("ok", { headers });
  if (req.method !== "POST") return out(405, { ok: false, reason: "method" });
  let id = "";
  try { id = String((await req.json())?.id ?? ""); } catch { /* handled below */ }
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id)) return out(400, { ok: false, reason: "bad_id" });
  const { data: g, error } = await db.from("chess_games").select("id,status,moves").eq("id", id).maybeSingle();
  if (error) return out(500, { ok: false, reason: "database" });
  if (!g) return out(404, { ok: false, reason: "no_game" });
  if (g.status !== "live") return out(200, { ok: true, status: g.status, verdict: null });
  const v = verdict(g.moves);
  if (!v) return out(200, { ok: true, status: "live", verdict: null });
  const { error: e2 } = await db.rpc("chess_judge", { p_id: id, p_result: v.result, p_reason: v.reason });
  if (e2) return out(500, { ok: false, reason: "database" });
  return out(200, { ok: true, status: "done", verdict: v });
}

Deno.serve((req) => handle(req));
