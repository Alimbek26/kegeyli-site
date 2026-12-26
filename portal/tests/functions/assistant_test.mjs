// Runs portal/functions/assistant/index.ts in Node with a fake database, a fake Claude and the website read from disk
// (no network). Needs a build (search-en.json and en/admission/ in the repo folder).
// Usage: node --experimental-strip-types portal/tests/functions/assistant_test.mjs
import { readFileSync, writeFileSync, mkdtempSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url)), ROOT = process.env.SITE_DIR || join(HERE, '../../..');   // SITE_DIR = a build in another folder
if (!existsSync(join(ROOT, 'search-en.json'))) { console.log('SKIP: build the site first (python3 _src/build.py)'); process.exit(0); }
const src = readFileSync(join(HERE, '../../functions/assistant/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const RULES', 'const Anthropic = globalThis.__Anthropic;\nconst RULES').replace('const db = createClient(', 'const db = globalThis.__fakeClient(');
const dir = mkdtempSync(join(tmpdir(), 'assistant-')); const file = join(dir, 'assistant.ts');
writeFileSync(file, src);

// ---- fakes ----
let limit = { ok: true, left: 5 }, hits = [];
globalThis.__fakeClient = () => ({ rpc: async (fn, a) => { hits.push(a.p_visitor); return { data: limit, error: null }; } });
const calls = []; let script = [];
class APIError extends Error { constructor(status) { super('status ' + status); this.status = status; } }
class RateLimitError extends APIError {}
class APIConnectionError extends APIError {}
globalThis.__Anthropic = class {
  static APIError = APIError; static RateLimitError = RateLimitError; static APIConnectionError = APIConnectionError;
  constructor(o) { this.o = o; }
  messages = { create: async (body, opt) => {
    calls.push({ body: structuredClone(body), opt, client: this.o });
    const next = script.shift();
    if (next === 429) throw new RateLimitError(429);
    if (typeof next === 'number') throw new APIError(next);
    const content = Array.isArray(next) ? next : next.content;
    return { content, stop_reason: next.stop_reason ?? (content.some(b => b.type === 'tool_use') ? 'tool_use' : 'end_turn') };
  } };
};
const say = text => ({ type: 'text', text }), use = (id, name, input) => ({ type: 'tool_use', id, name, input });
globalThis.fetch = async (url) => {
  url = String(url);
  const u = new URL(url);
  if (u.origin !== 'https://kegeyliqm.uz') throw new Error('unexpected fetch ' + url);
  const p = join(ROOT, u.pathname, u.pathname.endsWith('/') ? 'index.html' : '');
  return existsSync(p) ? new Response(readFileSync(p)) : new Response('no', { status: 404 });
};
let handler;
const ENV = { ANTHROPIC_API_KEY: 'k', SUPABASE_URL: 'http://x' };
globalThis.Deno = { env: { get: k => ENV[k] }, serve: h => { handler = h; } };
const mod = await import(file);

let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const ask = (body, headers = {}) => handler(new Request('http://x/assistant', { method: 'POST', headers: { 'x-forwarded-for': '10.0.0.1', origin: 'https://kegeyliqm.uz', ...headers }, body: JSON.stringify(body) }));

// search on the real index
const idx = JSON.parse(readFileSync(join(ROOT, 'search-en.json'), 'utf8')).p.map(([u, t, s, d, h, x]) => ({ u, t, s, d, h, x, nt: mod.norm(t), n: mod.norm([t, s, d, h, x].join(' ')) }));
ok(mod.search(idx, 'admission').some(p => p.u === '/en/admission/'), 'search finds the admission page');
ok(mod.search(idx, 'how do I').length === 0, 'a question of only small words finds nothing (no random pages)');
ok(mod.norm('Qabıl O‘qish') === 'qabil oqish', 'letters are normalised like the site search');

// hidden lines are not read as today's truth, hidden panels stay
// the dates come from the portal (sql/208): the closing day of this build
const LAST = new Date(JSON.parse(readFileSync(join(ROOT, 'portal/data/site-info.json'), 'utf8')).admission.close).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', timeZone: 'UTC' });
const adm = mod.pageText(readFileSync(join(ROOT, 'en/admission/index.html'), 'utf8'));
ok(!/have closed|Applications are open/.test(adm) && new RegExp('\\b' + LAST + '\\b').test(adm) && /birth certificate/i.test(adm), 'admission page: no "open"/"closed" message for another day, dates and documents stay');
ok(mod.pageText('<main><div class="p" hidden><p>5-A list</p></div><p aria-hidden="true">shown</p></main>').replace(/\s+/g, ' ') === '5-A list shown', 'hidden panels with real content stay');

// one-step answer (no tool call)
script = [[{ type: 'thinking', thinking: '', signature: 's' }, say('Apply in May. See [Admission](/en/admission/) and [Fake](/en/nope/).')]];
let r = await ask({ q: 'How to apply?', lang: 'en', page: '/en/' });
let j = await r.json();
ok(r.status === 200 && j.ok && j.text.startsWith('Apply'), 'a simple question gets an answer (a thinking part is left out)');
ok(j.links.length === 1 && j.links[0].u === '/en/admission/', 'only links to pages really found are listed');
ok(calls.length === 1 && /Site search results/.test(calls[0].body.messages.at(-1).content), 'the first search is sent with the question');
ok(calls[0].body.model === 'claude-haiku-5-5', 'the model is Claude Haiku');
ok(!['temperature', 'top_p', 'top_k'].some(k => k in calls[0].body), 'no settings that Haiku 5.5 refuses');
ok(calls[0].client.timeout <= 20000 && calls[0].opt.signal instanceof AbortSignal, 'every call has a time limit');
const sys1 = calls[0].body.system;
ok(sys1[0].cache_control && !/Today is|English version/.test(sys1[0].text), 'the cached rules hold nothing that changes');
ok(/English/.test(sys1[1].text), 'the model is told the visitor\'s language');
ok(r.headers.get('access-control-allow-origin') === 'https://kegeyliqm.uz', 'the school website may call it');

// agent loop: read a page, then answer; the portal is refused
calls.length = 0;
const turn = [{ type: 'thinking', thinking: '', signature: 'x' }, use('a', 'read_page', { path: '/en/admission/' }), use('b', 'read_page', { path: '/portal/students.html' })];
script = [turn, [say('Done.')]];
r = await ask({ q: 'Admission dates?', lang: 'en', history: [{ r: 'a', t: 'odd start' }, { r: 'u', t: 'hi' }, { r: 'a', t: 'hello' }, { r: 'u', t: 'unanswered' }, { r: 'x', t: 'bad' }] });
j = await r.json();
const resp = calls[1].body.messages.at(-1).content;
ok(j.ok && j.text === 'Done.' && calls.length === 2, 'the model can read a page and then answer');
ok(resp.map(x => x.tool_use_id).join() === 'a,b', 'every tool call gets its result, in one message');
ok(JSON.stringify(calls[1].body.messages.at(-2).content) === JSON.stringify(turn), 'the model\'s own turn is sent back unchanged');
ok(JSON.parse(resp[0].content).text.length > 200, 'a public page is read as text');
ok(/Only public pages/.test(resp[1].content), 'portal pages cannot be read');
const hist = calls[0].body.messages.slice(0, -1).map(c => c.role).join(',');
ok(hist === 'user,assistant', 'history is cleaned: starts with the visitor, ends with an answer, odd items dropped (' + hist + ')');

// the last turn must answer; a refusal is reported, not shown as an empty answer
calls.length = 0;
script = [1, 2, 3].map(i => [use('t' + i, 'search_site', { query: 'x' + i })]).concat([[say('Enough.')]]);
r = await ask({ q: 'endless?', lang: 'en' }); j = await r.json();
ok(j.text === 'Enough.' && calls.map(c => c.body.tool_choice.type).join() === 'auto,auto,auto,none', 'after three searches it has to answer');
script = [{ content: [], stop_reason: 'refusal' }];
r = await ask({ q: 'something bad', lang: 'en' }); j = await r.json();
ok(r.status === 502 && !j.ok, 'a refused question gives the normal "no answer" message');

// limits and errors
limit = { ok: false, reason: 'visitor' };
r = await ask({ q: 'again?', lang: 'en' }); j = await r.json();
ok(r.status === 429 && j.reason === 'visitor', 'the daily limit per visitor is respected');
ok(hits.every(h => h.length === 40 && !h.includes('10.0.0.1')), 'visitors are counted by a hash, not the address');
limit = { ok: true, left: 1 };
for (const code of [429, 529, 503]) {
  script = [code]; r = await ask({ q: 'busy?', lang: 'en' }); j = await r.json();
  ok(r.status === 429 && j.reason === 'busy', code + ' from the AI is reported as busy');
}
script = [400]; r = await ask({ q: 'broken?', lang: 'en' }); j = await r.json();
ok(r.status === 502 && j.reason === 'error', 'another mistake (for example no credit left) is an error, not "busy"');
r = await ask({ q: 'x', lang: 'en' }); ok(r.status === 400, 'an empty question is refused');
ENV.ANTHROPIC_API_KEY = '';
r = await handler(new Request('http://x/assistant', { method: 'POST', body: '{"q":"hello"}' }));
ok(r.status === 503 && (await r.json()).reason === 'setup', 'without the API key it says it is not set up');

console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
