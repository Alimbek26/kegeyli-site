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

let umBegin = { data: { id: 4, model: 'claude-haiku-5-5', facts: { grade: 11, certificates: [{ type: 'IELTS (Academic)', result: '6.5' }], averages: [], applications: [{ id: 21, university: 'Test Uni' }, { id: 22, university: 'Other Uni' }] } }, error: null };
let ixBegin = { data: { id: 11, model: 'claude-sonnet-5-5', today: '2026-12-21' }, error: null };
let rdBegin = { data: { id: 7, model: 'claude-sonnet-5-5', facts: { period_from: '2026-09-01', grade11: { pupils: 30 }, classes: [{ class: '10-A', pupils: 20 }] } }, error: null };
let handler, begin = { data: { id: 9, model: 'claude-haiku-5-5', uni: 'Test University · CS' }, error: null }, finished = [], calls = [], reply = null;
const ENV = { SUPABASE_URL: 'https://x.supabase.co', SUPABASE_SERVICE_ROLE_KEY: 'srv', SUPABASE_ANON_KEY: 'anon', ANTHROPIC_API_KEY: 'k' };
globalThis.Deno = { env: { get: (k) => ENV[k] }, serve: (f) => { handler = f; } };
globalThis.__client = (url, key, opt) => ({ rpc: async (fn, a) => {
  if (fn === 'ec_begin') { calls.push({ fn, key, auth: opt?.global?.headers?.Authorization, a }); return begin; }
  if (fn === 'ix_read_begin') { calls.push({ fn, key, a }); return ixBegin; }
  if (fn === 'ix_read_finish') { finished.push(a); return { data: { ok: true }, error: null }; }
  if (fn === 'rd_begin') { calls.push({ fn, key, a }); return rdBegin; }
  if (fn === 'rd_finish') { finished.push(a); return { data: { ok: true }, error: null }; }
  if (fn === 'um_begin') { calls.push({ fn, key, a }); return umBegin; }
  if (fn === 'um_finish') { finished.push(a); return { data: { ok: true }, error: null }; }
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

// ---- university match ----
const MATCH = { summary: 'Balanced.', profile: 'Strong maths.', apps: [{ id: 21, fit: 'match', why: 'IELTS fits.', missing: ['SAT'], next: 'Book SAT' }, { id: 22, fit: 'weird', why: 'x' }, { id: 99, fit: 'reach' }, { id: 21, fit: 'safety' }], gaps: ['Add a safety'] };
const m = M.cleanMatch(JSON.stringify(MATCH), [21, 22]);
ok(m && m.apps.length === 2 && m.apps[0].fit === 'match' && m.apps[1].fit === 'unknown' && m.apps[0].missing[0] === 'SAT', 'cleanMatch: only known ids, once, fit checked');
ok(M.cleanMatch('{"apps": [{"id": 5}]}', [21]) === null && M.cleanMatch('nope', [21]) === null, 'cleanMatch refuses');
ok(/"safety"/.test(M.matchSystem('kaa')) && /Karakalpak/.test(M.matchSystem('kaa')) && /Never guess/.test(M.matchSystem('en')), 'match system prompt');
ok(/typed it in/.test(M.matchSystem('en', true)) && /Kegeyli/.test(M.matchSystem('en', true)) && /"safety"/.test(M.matchSystem('uz', true)) && !/typed it in/.test(M.matchSystem('en')), 'match system prompt for a guest counsellor (sql/182)');
calls = []; finished = []; sent.length = 0;
reply = () => new Response(JSON.stringify({ content: [{ type: 'text', text: JSON.stringify(MATCH) }], usage: { input_tokens: 900, output_tokens: 400 } }), { status: 200 });
r = await handler(req({ action: 'match', student: 's1', lang: 'uz' })); j = await r.json();
ok(r.status === 200 && j.ok && j.id === 4 && j.result.apps.length === 2, 'match answers');
ok(calls[0].fn === 'um_begin' && calls[0].key === 'anon' && calls[0].a.p_lang === 'uz', 'um_begin as the user');
ok(/Test Uni/.test(sent[0].body.messages[0].content) && /Uzbek/.test(sent[0].body.system) && /Today: \d{4}-\d{2}-\d{2}/.test(sent[0].body.messages[0].content), 'facts + date sent');
ok(finished[0].p_id === 4 && finished[0].p_result.apps.length === 2, 'match saved');
umBegin = { data: null, error: { message: 'no applications' } }; sent.length = 0;
r = await handler(req({ action: 'match', student: 's1' })); j = await r.json();
ok(r.status === 400 && j.reason === 'no applications' && sent.length === 0, 'no applications → no Claude call');

// ---- report drafts (sql/178) ----
const REP = { title: 'Esabat', blocks: [{ t: 'h', text: 'Kirisiw' }, { t: 'p', text: '  Bir   gáp.  ' }, { t: 'list', text: '- birinshi\n2) ekinshi\n\n• úshinshi' }, { t: 'x', text: 'odd kind' }, { t: 'p', text: '' }] };
const cr = M.cleanReport('Here: ' + JSON.stringify(REP) + ' ok');
ok(cr && cr.title === 'Esabat' && cr.blocks.length === 4 && cr.blocks[1].text === 'Bir gáp.' && cr.blocks[2].text === 'birinshi\nekinshi\núshinshi' && cr.blocks[3].t === 'p', 'cleanReport: kinds, spaces, list signs, empty blocks');
ok(M.cleanReport('{"blocks": []}') === null && M.cleanReport('nope') === null, 'cleanReport refuses');
ok(/ONLY the numbers/.test(M.reportSystem('career', 'uz')) && /Uzbek/.test(M.reportSystem('career', 'uz')) && /career guidance/.test(M.reportSystem('career', 'uz')) && /"__"/.test(M.reportSystem('qx', 'kaa')), 'report system prompt');
calls = []; finished = []; sent.length = 0;
reply = () => new Response(JSON.stringify({ content: [{ type: 'text', text: JSON.stringify(REP) }], usage: { input_tokens: 1200, output_tokens: 900 } }), { status: 200 });
r = await handler(req({ action: 'report', kind: 'career', from: '2026-09-01', to: 'bad', lang: 'kaa', model: 'claude-sonnet-5-5' })); j = await r.json();
ok(r.status === 200 && j.ok && j.id === 7 && j.result.blocks.length === 4 && j.facts.classes, 'report answers');
ok(calls[0].fn === 'rd_begin' && calls[0].key === 'anon' && calls[0].a.p_kind === 'career' && calls[0].a.p_from === '2026-09-01' && calls[0].a.p_to === null && calls[0].a.p_exam === null, 'rd_begin as the user, bad date dropped');
ok(/10-A/.test(sent[0].body.messages[0].content) && /Karakalpak/.test(sent[0].body.system), 'numbers + language sent');
ok(finished[0].p_id === 7 && finished[0].p_result.blocks.length === 4 && finished[0].p_in === 1200, 'report saved');
rdBegin = { data: null, error: { message: 'no test' } }; sent.length = 0;
r = await handler(req({ action: 'report', kind: 'qx' })); j = await r.json();
ok(r.status === 400 && j.reason === 'no test' && sent.length === 0, 'no test → no Claude call');

// ---- incoming letters (sql/179) ----
const IXR = { sender: 'Agentlik', sender_no: '№ 03-15-4354-son', sent_on: '2026-12-19', doc_code: 'TB0000', title: 'Qishki ta\'til', kind: 'odd', urgent: 'yes',
  due_on: '2026-13-40', summary: { kaa: 'Qısqa', uz: 'Qisqa', en: 'Short', xx: 'drop' },
  dates: [{ d: '2026-12-21', to: '2027-01-17', what: 'Qısqı dem alıs' }, { d: 'soon', what: 'x' }],
  refs: [{ no: '03-15/1-4321-son', action: 'cancel', what: 'choraklik' }, { no: '', action: 'cancel' }, { no: '128', action: 'odd' }],
  tasks: [{ text: 'Muǵallimlerge xabar beriw', who: 'direktor orınbasarı', due_on: null }, { text: '' }], unclear: ['bet 2 jarım'], reply_needed: true, text: 'Birinshi   qatar\r\n\n\n\nEkinshi' };
const ci = M.cleanInbox('ok ' + JSON.stringify(IXR));
ok(ci && ci.sender_no === '03-15-4354' && ci.kind === 'other' && ci.urgent === false && ci.due_on === null && !('xx' in ci.summary)
  && ci.dates.length === 1 && ci.dates[0].to === '2027-01-17' && ci.refs.length === 2 && ci.refs[0].no === '03-15/1-4321' && ci.refs[0].action === 'cancel'
  && ci.refs[1].action === 'refer' && ci.tasks.length === 1 && ci.unclear.length === 1 && ci.reply_needed === true && ci.text === 'Birinshi qatar\n\nEkinshi', 'cleanInbox: numbers, kinds, dates, refs, tasks cleaned');
ok(M.cleanInbox('{}') === null && M.cleanInbox('nope') === null, 'cleanInbox refuses');
ok(/e'tiborsiz/.test(M.inboxSystem('kaa', '2026-12-21')) && /2026-12-21/.test(M.inboxSystem('kaa', '2026-12-21')) && /Uzbek/.test(M.inboxSystem('uz', '2026-12-21')), 'inbox system prompt');
calls = []; finished = []; sent.length = 0;
reply = () => new Response(JSON.stringify({ content: [{ type: 'text', text: JSON.stringify(IXR) }], usage: { input_tokens: 3000, output_tokens: 800 } }), { status: 200 });
r = await handler(req({ action: 'inbox', lang: 'kaa', pages: [{ type: 'image/jpeg', data: 'AAAA' }, { type: 'application/pdf', data: 'BBBB' }, { type: 'text/html', data: 'CCCC' }] })); j = await r.json();
ok(r.status === 200 && j.ok && j.result.sender === 'Agentlik', 'inbox answers');
ok(calls[0].fn === 'ix_read_begin' && calls[0].key === 'anon' && calls[0].a.p_pages === 2, 'ix_read_begin as the user, only allowed page types count');
const cont = sent[0].body.messages[0].content;
ok(cont[0].type === 'image' && cont[0].source.media_type === 'image/jpeg' && cont[1].type === 'document' && cont[2].type === 'text' && /2026-12-21/.test(sent[0].body.system) && sent[0].body.max_tokens === 16000, 'pages sent as image + PDF, room for the full text');
ok(finished[0].p_id === 11 && finished[0].p_ok === true && finished[0].p_in === 3000 && !('p_result' in finished[0]), 'only the cost is kept');
sent.length = 0;
r = await handler(req({ action: 'inbox', pages: [] })); j = await r.json();
ok(r.status === 400 && j.reason === 'bad pages' && sent.length === 0, 'no pages → no Claude call');
ixBegin = { data: null, error: { message: 'day limit' } };
r = await handler(req({ action: 'inbox', pages: [{ type: 'image/png', data: 'AAAA' }] })); j = await r.json();
ok(r.status === 400 && j.reason === 'day limit' && sent.length === 0, 'day limit → no Claude call');

console.log(bad ? `${bad} FAILED` : 'PASS  essay-coach function: essays + university match + report drafts + incoming letters, rights, limits, errors'); process.exit(bad ? 1 : 0);
