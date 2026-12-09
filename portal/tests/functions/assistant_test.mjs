// Runs portal/functions/assistant/index.ts in Node with a fake database, a fake Gemini and the website read from disk
// (no network). Needs a build (search-en.json and en/admission/ in the repo folder).
// Usage: node --experimental-strip-types portal/tests/functions/assistant_test.mjs
import { readFileSync, writeFileSync, mkdtempSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url)), ROOT = join(HERE, '../../..');
if (!existsSync(join(ROOT, 'search-en.json'))) { console.log('SKIP: build the site first (python3 _src/build.py)'); process.exit(0); }
const src = readFileSync(join(HERE, '../../functions/assistant/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const db = createClient(', 'const db = globalThis.__fakeClient(');
const dir = mkdtempSync(join(tmpdir(), 'assistant-')); const file = join(dir, 'assistant.ts');
writeFileSync(file, src);

// ---- fakes ----
let limit = { ok: true, left: 5 }, hits = [];
globalThis.__fakeClient = () => ({ rpc: async (fn, a) => { hits.push(a.p_visitor); return { data: limit, error: null }; } });
const gemCalls = []; let script = [];
globalThis.fetch = async (url, o) => {
  url = String(url);
  if (url.startsWith('https://generativelanguage.googleapis.com/')) {
    const body = JSON.parse(o.body); gemCalls.push(body);
    const next = script.shift();
    if (next === 429 || next === 503) return new Response('{}', { status: next });
    return new Response(JSON.stringify({ candidates: [{ content: { role: 'model', parts: next } }] }));
  }
  const u = new URL(url);
  if (u.origin !== 'https://kegeyliqm.uz') throw new Error('unexpected fetch ' + url);
  const p = join(ROOT, u.pathname, u.pathname.endsWith('/') ? 'index.html' : '');
  return existsSync(p) ? new Response(readFileSync(p)) : new Response('no', { status: 404 });
};
let handler;
const ENV = { GEMINI_API_KEY: 'g', SUPABASE_URL: 'http://x' };
globalThis.Deno = { env: { get: k => ENV[k] }, serve: h => { handler = h; } };
const mod = await import(file);

let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const call = (body, headers = {}) => handler(new Request('http://x/assistant', { method: 'POST', headers: { 'x-forwarded-for': '10.0.0.1', origin: 'https://kegeyliqm.uz', ...headers }, body: JSON.stringify(body) }));

// search on the real index
const idx = JSON.parse(readFileSync(join(ROOT, 'search-en.json'), 'utf8')).p.map(([u, t, s, d, h, x]) => ({ u, t, s, d, h, x, nt: mod.norm(t), n: mod.norm([t, s, d, h, x].join(' ')) }));
ok(mod.search(idx, 'admission').some(p => p.u === '/en/admission/'), 'search finds the admission page');
ok(mod.search(idx, 'how do I').length === 0, 'a question of only small words finds nothing (no random pages)');
ok(mod.norm('Qabıl O‘qish') === 'qabil oqish', 'letters are normalised like the site search');

// one-step answer (no tool call)
script = [[{ text: 'Apply in May. See [Admission](/en/admission/) and [Fake](/en/nope/).' }]];
let r = await call({ q: 'How to apply?', lang: 'en', page: '/en/' });
let j = await r.json();
ok(r.status === 200 && j.ok && j.text.startsWith('Apply'), 'a simple question gets an answer');
ok(j.links.length === 1 && j.links[0].u === '/en/admission/', 'only links to pages really found are listed');
ok(gemCalls.length === 1 && /Site search results/.test(gemCalls[0].contents.at(-1).parts[0].text), 'the first search is sent with the question');
ok(/English/.test(gemCalls[0].systemInstruction.parts[0].text), 'the model is told the visitor\'s language');
ok(r.headers.get('access-control-allow-origin') === 'https://kegeyliqm.uz', 'the school website may call it');

// agent loop: read a page, then answer; the portal is refused
gemCalls.length = 0;
script = [[{ functionCall: { name: 'read_page', args: { path: '/en/admission/' } } }, { functionCall: { name: 'read_page', args: { path: '/portal/students.html' } } }],
          [{ text: 'Done.' }]];
r = await call({ q: 'Admission dates?', lang: 'en', history: [{ r: 'a', t: 'odd start' }, { r: 'u', t: 'hi' }, { r: 'a', t: 'hello' }, { r: 'u', t: 'unanswered' }, { r: 'x', t: 'bad' }] });
j = await r.json();
const resp = gemCalls[1].contents.at(-1).parts;
ok(j.ok && j.text === 'Done.' && gemCalls.length === 2, 'the model can read a page and then answer');
ok(resp[0].functionResponse.response.text.length > 200, 'a public page is read as text');
ok(/Only public pages/.test(resp[1].functionResponse.response.text), 'portal pages cannot be read');
const hist = gemCalls[0].contents.slice(0, -1).map(c => c.role).join(',');
ok(hist === 'user,model', 'history is cleaned: starts with the visitor, ends with an answer, odd items dropped (' + hist + ')');

// limits and errors
limit = { ok: false, reason: 'visitor' };
r = await call({ q: 'again?', lang: 'en' }); j = await r.json();
ok(r.status === 429 && j.reason === 'visitor', 'the daily limit per visitor is respected');
ok(hits.every(h => h.length === 40 && !h.includes('10.0.0.1')), 'visitors are counted by a hash, not the address');
limit = { ok: true, left: 1 }; gemCalls.length = 0; script = [503, 503, [{ text: 'Light answer.' }]];
r = await call({ q: 'busy?', lang: 'en' }); j = await r.json();
ok(j.ok && j.text === 'Light answer.', 'when Gemini is overloaded it tries again, then the lighter model answers');
script = [429, 503, 503];
r = await call({ q: 'busy?', lang: 'en' }); j = await r.json();
ok(r.status === 429 && j.reason === 'busy', 'when every model is busy it is reported as busy');
r = await call({ q: 'x', lang: 'en' }); ok(r.status === 400, 'an empty question is refused');
ENV.GEMINI_API_KEY = '';
r = await handler(new Request('http://x/assistant', { method: 'POST', body: '{"q":"hello"}' }));
ok(r.status === 503 && (await r.json()).reason === 'setup', 'without the Gemini key it says it is not set up');

console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
