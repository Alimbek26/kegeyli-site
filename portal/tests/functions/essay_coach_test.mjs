// Runs portal/functions/essay-coach/index.ts in Node with a fake database and a fake Claude (no network, invented text).
// Usage: node --experimental-strip-types portal/tests/functions/essay_coach_test.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/essay-coach/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace(/createClient\(/g, 'globalThis.__client(');
const dir = mkdtempSync(join(tmpdir(), 'essay-')), file = join(dir, 'fn.ts');
writeFileSync(file, src);

let handler, begin = { data: { id: 9, model: 'claude-haiku-5-5', uni: 'Test University · CS' }, error: null }, finished = [], calls = [], reply = null;
const ENV = { SUPABASE_URL: 'https://x.supabase.co', SUPABASE_SERVICE_ROLE_KEY: 'srv', SUPABASE_ANON_KEY: 'anon', ANTHROPIC_API_KEY: 'k' };
globalThis.Deno = { env: { get: (k) => ENV[k] }, serve: (f) => { handler = f; } };
globalThis.__client = (url, key, opt) => ({ rpc: async (fn, a) => {
  if (fn === 'ec_begin') { calls.push({ fn, key, auth: opt?.global?.headers?.Authorization, a }); return begin; }
  if (fn === 'ec_finish') { finished.push(a); return { data: { ok: true }, error: null }; }
  throw new Error('unexpected ' + fn);
} });
const sent = [];
globalThis.fetch = async (u, o) => { sent.push({ u, body: JSON.parse(o.body), h: o.headers }); return reply(); };
const M = await import(pathToFileURL(file).href);

let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL ' + m); } };
const GOOD = { overall: 'A clear story.', fit: 'partly', fit_note: 'Mostly.', scores: { prompt: 3, story: 4, structure: 3, voice: 2, language: 4 },
  strengths: ['Strong opening', 'b', 'c', 'd'], priorities: [{ title: 'Show change', why: 'w', how: 'h' }], notes: [{ quote: 'I like science', comment: 'too general' }, { quote: 'x' }],
  questions: ['What did you feel?'], extra: '<script>' };
const req = (body, h = { Authorization: 'Bearer tok' }) => new Request('https://f/essay-coach', { method: 'POST', headers: { origin: 'https://kegeyliqm.uz', ...h }, body: JSON.stringify(body) });
const ESSAY = 'I like science because it explains the world around me. '.repeat(6);

// clean(): shape, limits, rejects broken answers
const c = M.clean('Here: ```json\n' + JSON.stringify(GOOD) + '\n```');
ok(c && c.strengths.length === 3 && c.notes.length === 1 && !('extra' in c) && c.fit === 'partly', 'clean keeps only the shape');
ok(M.clean(JSON.stringify({ ...GOOD, scores: { ...GOOD.scores, voice: 9 } })) === null, 'clean refuses a score out of 1-5');
ok(M.clean('no json here') === null && M.clean('{bad') === null, 'clean refuses non-JSON');
ok(M.clean(JSON.stringify({ ...GOOD, fit: 'maybe' })).fit === 'partly', 'unknown fit → partly');
ok(/Karakalpak/.test(M.system('kaa')) && /Never rewrite/.test(M.system('en')), 'system prompt: language + no ghost-writing');
const u = M.userText({ uni: 'U', prompt: 'Q?', limit: 100, essay: 'one two three' });
ok(/Word limit: 100 \(the draft has 3 words\)/.test(u) && /<essay>\none two three\n<\/essay>/.test(u), 'user text');

// a good check
reply = () => new Response(JSON.stringify({ content: [{ type: 'text', text: JSON.stringify(GOOD) }], usage: { input_tokens: 1200, output_tokens: 900 }, stop_reason: 'end_turn' }), { status: 200 });
let r = await handler(req({ student: 's1', app: 5, prompt: 'Describe a challenge', essay: ESSAY, limit: 650, lang: 'uz', model: 'claude-haiku-5-5' }));
let j = await r.json();
ok(r.status === 200 && j.ok && j.id === 9 && j.feedback.scores.story === 4, 'good check answers');
ok(calls[0].key === 'anon' && calls[0].auth === 'Bearer tok' && calls[0].a.p_app === 5 && calls[0].a.p_limit === 650, 'ec_begin runs as the user');
ok(sent[0].body.model === 'claude-haiku-5-5' && /Uzbek/.test(sent[0].body.system) && !/Invented|s1/.test(sent[0].body.messages[0].content) && /Test University/.test(sent[0].body.messages[0].content), 'Claude gets essay + university, no student id');
ok(finished[0].p_id === 9 && finished[0].p_in === 1200 && finished[0].p_feedback && finished[0].p_err === null, 'saved');
ok(r.headers.get('access-control-allow-origin') === 'https://kegeyliqm.uz', 'CORS');

// unreadable answer → saved as failed, 502
finished = []; reply = () => new Response(JSON.stringify({ content: [{ type: 'text', text: 'LEVEL: 3' }], usage: { input_tokens: 10, output_tokens: 2 }, stop_reason: 'max_tokens' }), { status: 200 });
r = await handler(req({ student: 's1', essay: ESSAY })); j = await r.json();
ok(r.status === 502 && j.reason === 'ai' && finished[0].p_feedback === null && /unreadable/.test(finished[0].p_err), 'bad answer → failed');
// API error
finished = []; reply = () => new Response(JSON.stringify({ error: { message: 'overloaded' } }), { status: 529 });
r = await handler(req({ student: 's1', essay: ESSAY })); j = await r.json();
ok(j.reason === 'ai' && /api 529/.test(finished[0].p_err), 'API error → failed');
// limits from the database are passed on, Claude is not called
sent.length = 0; begin = { data: null, error: { message: 'day limit' } };
r = await handler(req({ student: 's1', essay: ESSAY })); j = await r.json();
ok(r.status === 400 && j.reason === 'day limit' && sent.length === 0, 'day limit');
begin = { data: null, error: { message: 'not allowed' } };
r = await handler(req({ student: 's1', essay: ESSAY })); j = await r.json();
ok(j.reason === 'not allowed' && sent.length === 0, 'not allowed');
// no token
r = await handler(req({ student: 's1', essay: ESSAY }, {})); ok(r.status === 401, 'no token → 401');
r = await handler(new Request('https://f/', { method: 'OPTIONS', headers: { origin: 'http://localhost:8000' } }));
ok(r.status === 200 && r.headers.get('access-control-allow-origin') === 'http://localhost:8000', 'preflight');

console.log(bad ? `${bad} FAILED` : 'PASS  essay-coach function: shape, rights, limits, errors'); process.exit(bad ? 1 : 0);
