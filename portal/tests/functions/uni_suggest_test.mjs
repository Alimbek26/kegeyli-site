// Runs portal/functions/uni-suggest/index.ts in Node with a fake database and a fake Claude (no network, invented data).
// Usage: node --experimental-strip-types portal/tests/functions/uni_suggest_test.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const file = join(mkdtempSync(join(tmpdir(), 'usug-')), 'fn.ts');
writeFileSync(file, readFileSync(join(HERE, '../../functions/uni-suggest/index.ts'), 'utf8').replace(/^import .*$/gm, '').replace(/createClient\(/g, 'globalThis.__client('));
const GOOD = { data: { id: 5, model: 'claude-haiku-5-5', facts: { grade: 11 }, universities: [{ id: 1, name: 'A' }, { id: 2, name: 'B' }, { id: 3, name: 'C' }] }, error: null };
let handler, begin = GOOD, calls = [], fin = [], sent = [], reply;
const ENV = { SUPABASE_URL: 'https://x.supabase.co', SUPABASE_SERVICE_ROLE_KEY: 'srv', SUPABASE_ANON_KEY: 'anon', ANTHROPIC_API_KEY: 'k' };
globalThis.Deno = { env: { get: (k) => ENV[k] }, serve: (f) => { handler = f; } };
globalThis.__client = (u, key, o) => ({ rpc: async (fn, a) => { if (fn === 'us_begin') { calls.push({ key, auth: o?.global?.headers?.Authorization, a }); return begin; } if (fn === 'um_finish') { fin.push({ key, a }); return { data: {} }; } throw new Error(fn); } });
globalThis.fetch = async (u, o) => { sent.push(JSON.parse(o.body)); return reply(); };
await import(pathToFileURL(file).href);
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL ' + m); } };
const claude = (x) => () => new Response(JSON.stringify({ content: [{ type: 'text', text: typeof x === 'string' ? x : JSON.stringify(x) }], usage: { input_tokens: 10, output_tokens: 5 } }));
const go = async (body, h = { Authorization: 'Bearer tok' }) => { calls = []; fin = []; sent = []; const r = await handler(new Request('https://f/x', { method: 'POST', headers: { origin: 'https://kegeyliqm.uz', ...h }, body: JSON.stringify(body) })); return [r.status, await r.json()]; };

reply = claude({ summary: 'ok', picks: [{ id: 2, fit: 'reach', why: 'w', basis: 'general' }, { id: 1, fit: 'safety', why: 'w', basis: 'recorded' }, { id: 99, fit: 'match', why: 'invented' }, { id: 1, fit: 'match' }, { id: 3, fit: 'sure' }], missing: ['a', 'b', 'c', 'd'], x: 1 });
let [s, j] = await go({ student: 'u-1', prefs: { subjects: ['it', 5], countries: 'x', scholarship: 'full', more: 1 }, lang: 'ru' });
ok(s === 200 && j.ok && j.result.picks.map(p => p.id + p.fit).join() === '1safety,2reach,3unknown', 'invented and double universities dropped, order by fit ' + JSON.stringify(j));
ok(j.result.missing.length === 3 && !('x' in j.result) && j.result.picks[2].basis === 'general', 'only the known shape');
ok(calls[0].key === 'anon' && calls[0].auth === 'Bearer tok' && calls[0].a.p_student === 'u-1' && calls[0].a.p_gm === null && JSON.stringify(calls[0].a.p_prefs) === '{"subjects":["it"],"countries":[],"scholarship":"full","more":false}', 'rights are asked as the user');
ok(fin[0].key === 'srv' && fin[0].a.p_id === 5 && fin[0].a.p_in === 10, 'saved with the server key'); ok(/Russian/.test(sent[0].system) && sent[0].messages[0].content.includes('<candidates>'), 'prompt');
[s, j] = await go({ guest: true, student: 11 }); ok(calls[0].a.p_gm === 11 && calls[0].a.p_student === null && /simple, clear English/.test(sent[0].system), 'guest');
reply = claude('sorry'); [s, j] = await go({ student: 'u' }); ok(s === 502 && j.reason === 'ai' && fin[0].a.p_result === null && /unreadable/.test(fin[0].a.p_err), 'unreadable answer is saved as failed');
reply = claude({ picks: [{ id: 99 }] }); [s, j] = await go({ student: 'u' }); ok(s === 502, 'only invented universities = failed');
reply = () => new Response('{"error":{"message":"overloaded"}}', { status: 529 }); [s, j] = await go({ student: 'u' }); ok(s === 502 && /529/.test(fin[0].a.p_err), 'Claude is down');
begin = { data: null, error: { message: 'no universities' } }; [s, j] = await go({ student: 'u' }); ok(s === 400 && j.reason === 'no universities' && !sent.length && !fin.length, 'nothing fits: no Claude call');
[s, j] = await go({ student: 'u' }, {}); ok(s === 401 && !calls.length, 'no login');
console.log(bad ? bad + ' FAILED' : 'PASS  uni-suggest function: rights, shape, invented universities, errors'); process.exit(bad ? 1 : 0);
