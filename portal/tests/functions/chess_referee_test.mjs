// Runs portal/functions/chess-referee/index.ts in Node with a fake Supabase (no network).
// Usage: node portal/tests/functions/chess_referee_test.mjs   (Node 22+: TypeScript types are stripped)
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/chess-referee/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const admin = createClient(', 'const admin = globalThis.__fakeClient(');
const dir = mkdtempSync(join(tmpdir(), 'chessref-')); const file = join(dir, 'f.ts');
writeFileSync(file, src);

const ID = n => `00000000-0000-4000-8000-00000000000${n}`;
const games = {
  [ID(1)]: { id: ID(1), status: 'live', moves: 'f2f3 e7e5 g2g4 d8h4' },                 // fool's mate: Black won
  [ID(2)]: { id: ID(2), status: 'live', moves: 'e2e4 e7e5 g1f3' },                      // still being played
  [ID(3)]: { id: ID(3), status: 'live', moves: 'e2e4 e7e5 e1e3 a7a6' },                 // White's king jumped two squares
  [ID(4)]: { id: ID(4), status: 'live', moves: 'e2e4 e8e4' },                           // Black's king flew across the board
  [ID(5)]: { id: ID(5), status: 'done', moves: 'e2e4' },
  [ID(6)]: { id: ID(6), status: 'live', moves: 'g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8' },   // same position three times
};
const log = [];
globalThis.Deno = { env: { get: () => undefined }, serve: () => {} };
globalThis.__fakeClient = () => ({
  from: () => { const f = {}; const q = { select: () => q, eq: (c, v) => { f[c] = v; return q; }, maybeSingle: async () => ({ data: games[f.id] || null, error: null }) }; return q; },
  rpc: async (n, a) => { log.push([n, a]); return { error: null }; },
});
const { handle, verdict } = await import(file);
const call = async (body, method = 'POST') => { const r = await handle(new Request('https://x/chess-referee', { method, body: method === 'POST' ? JSON.stringify(body) : undefined })); return [r.status, await r.json().catch(() => null)]; };

assert.equal((await call({ id: 'x' }))[0], 400, 'bad id');
assert.equal((await call({ id: ID(9) }))[0], 404, 'unknown game');
assert.equal((await call({}, 'GET'))[0], 405, 'only POST');
let [s, b] = await call({ id: ID(1) });
assert.deepEqual([s, b.verdict], [200, { result: '0-1', reason: 'mate' }], 'checkmate is confirmed');
assert.deepEqual(log.pop(), ['chess_judge', { p_id: ID(1), p_result: '0-1', p_reason: 'mate' }]);
[s, b] = await call({ id: ID(2) });
assert.deepEqual([s, b.verdict, log.length], [200, null, 0], 'a game that is still going is left alone');
[s, b] = await call({ id: ID(3) });
assert.deepEqual(b.verdict, { result: '0-1', reason: 'illegal' }, 'White made an impossible move: Black wins');
[s, b] = await call({ id: ID(4) });
assert.deepEqual(b.verdict, { result: '1-0', reason: 'illegal' }, 'Black made an impossible move: White wins');
log.length = 0;
[s, b] = await call({ id: ID(5) });
assert.deepEqual([b.status, b.verdict, log.length], ['done', null, 0], 'a finished game is not judged again');
[s, b] = await call({ id: ID(6) });
assert.deepEqual(b.verdict, { result: '1/2-1/2', reason: 'repetition' }, 'threefold repetition is a draw');
assert.equal(verdict(''), null, 'no moves: the game goes on');
console.log('chess referee: all checks passed');
