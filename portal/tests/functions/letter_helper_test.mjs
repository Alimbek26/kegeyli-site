// Runs portal/functions/letter-helper/index.ts in Node with a fake database and a fake Claude (no network, invented text).
// Usage: node --experimental-strip-types portal/tests/functions/letter_helper_test.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/letter-helper/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace(/createClient\(/g, 'globalThis.__client(');
const dir = mkdtempSync(join(tmpdir(), 'letter-')), file = join(dir, 'fn.ts');
writeFileSync(file, src);

let lhBegin = { data: { id: 5, model: 'claude-sonnet-5-5', lang: 'kaa', name: 'SINAQOVA AYGÚL QIZI', grade: 11, subject: 'Fizika', body: null, answers: { pron: 'she', known: '3 jıl', best: 'Aygúl fizikaǵa sheber', story: 'Aygúldiń nátiyjesi basqasha shıqtı' } }, error: null }, lhFin = { ok: true };
let handler, finished = [], calls = [], reply = null;
const ENV = { SUPABASE_URL: 'https://x.supabase.co', SUPABASE_SERVICE_ROLE_KEY: 'srv', SUPABASE_ANON_KEY: 'anon', ANTHROPIC_API_KEY: 'k' };
globalThis.Deno = { env: { get: (k) => ENV[k] }, serve: (f) => { handler = f; } };
globalThis.__client = (url, key, opt) => ({ rpc: async (fn, a) => {
  if (fn === 'lh_begin') { calls.push({ key, auth: opt?.global?.headers?.Authorization, a }); return lhBegin; }
  if (fn === 'lh_finish') { finished.push({ ...a, key }); return { data: lhFin, error: null }; }
  throw new Error('unexpected ' + fn);
} });
const sent = [];
globalThis.fetch = async (u, o) => { sent.push({ u, body: JSON.parse(o.body), h: o.headers }); return reply(); };
const M = await import(pathToFileURL(file).href);
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL ' + m); } };
const req = (body, h) => new Request('https://f/letter-helper', { method: 'POST', headers: { origin: 'https://kegeyliqm.uz', ...h }, body: JSON.stringify(body) });
// ---------- recommendation letters (sql/209) ----------
{
const n = M.nameParts('SINAQOVA AYGÚL QIZI');
ok(n.first === 'Aygúl' && n.full === 'Aygúl Sinaqova', 'name: given name first, no patronymic: ' + JSON.stringify(n));
const hid = M.hideName("Aygúldiń dápteri. Aygul's book. Sınaqova Aygúl keldi. Айгул келди. ol aygúl gúlin berdi.", n.parts);
ok(hid === "STUDENTdiń dápteri. STUDENT's book. STUDENT_FULL keldi. STUDENT келди. ol aygúl gúlin berdi.", 'the name is hidden in every spelling, endings stay: ' + hid);
ok(M.showName('STUDENT_FULL came. STUDENT\'s work.', n) === "Aygúl Sinaqova came. Aygúl's work.", 'the name comes back');
ok(M.cleanLetter('{"letter":"Hi there","back":""}', 'draft') === null, 'no letter without a translation');
ok(M.cleanLetter('{"letter":"","asks":[]}', 'draft') === null && M.cleanLetter('{"letter":"","asks":[{"q":"zzz","text":"Qashan?"}]}', 'draft').asks[0].q === 'story', 'only questions are fine, an unknown one goes to the story');
const h = { Authorization: 'Bearer tok', apikey: 'anon' };
const answer = (o, st = 200) => () => new Response(JSON.stringify({ content: [{ type: 'text', text: JSON.stringify(o) }], stop_reason: 'end_turn', usage: { input_tokens: 10, output_tokens: 20 } }), { status: st });
reply = answer({ letter: 'I teach STUDENT_FULL.\n\nSTUDENT is good.', back: 'Men STUDENTti oqıtaman.\n\nSTUDENT jaqsı.', asks: [] });
finished.length = 0; sent.length = 0;
let r = await handler(req({ letter: 3, mode: 'draft' }, h)), j = await r.json();
ok(j.ok && j.wrote && finished[0].p_result.letter.startsWith('I teach Aygúl Sinaqova.'), 'draft is saved with the name');
ok(!/ayg[uú]l|s[ıi]naqova/i.test(JSON.stringify(sent[0].body)), 'the name never goes to Claude');
ok(sent[0].body.system.includes('Karakalpak') && /she \/ her/.test(sent[0].body.messages[0].content), 'language and pronoun are sent');
lhBegin.data.body = 'I teach Aygúl Sinaqova. Aygúl is good.'; finished.length = 0;
await handler(req({ letter: 3, mode: 'change', wish: 'Aygúl 11-klass' }, h));
ok(sent.at(-1).body.messages[0].content.includes('I teach STUDENT_FULL. STUDENT is good.') && sent.at(-1).body.messages[0].content.includes('<wish>\nSTUDENT 11-klass'), 'a change sends the letter and the wish without the name');
r = await handler(req({ letter: 3, mode: 'change', wish: '' }, h)); ok(r.status === 400, 'an empty wish is refused');
r = await handler(req({ letter: 3, mode: 'steal' }, h)); ok(r.status === 400, 'an unknown mode is refused');
lhFin = { ok: false }; r = await handler(req({ letter: 3, mode: 'draft' }, h)); ok(r.status === 409, 'a late answer says so');
lhFin = { ok: true }; finished.length = 0; reply = () => new Response(JSON.stringify({ content: [{ text: 'secret text' }], stop_reason: 'end_turn' }));
r = await handler(req({ letter: 3, mode: 'draft' }, h)); ok(r.status === 502 && !JSON.stringify(finished).includes('secret'), 'a broken answer is not kept in the log');
lhBegin = { data: null, error: { message: 'day limit' } }; j = await (await handler(req({ letter: 3, mode: 'draft' }, h))).json(); ok(j.reason === 'day limit', 'the limit reaches the page');
}
ok(calls[0].key === 'anon' && calls[0].auth === 'Bearer tok', 'rights are asked as the user');
ok((await handler(req({ letter: 3, mode: 'draft' }, {}))).status === 401, 'no login, no letter');
console.log(bad ? `${bad} FAILED` : 'PASS  letter-helper function: name hidden, shape, modes, limits, errors'); process.exit(bad ? 1 : 0);
