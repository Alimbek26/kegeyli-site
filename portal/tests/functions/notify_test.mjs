// Runs portal/functions/notify/index.ts in Node with a fake database and a fake Telegram (no network).
// Usage: node portal/tests/functions/notify_test.mjs   (Node 22+: TypeScript types are stripped)
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
let src = readFileSync(process.env.NOTIFY_SRC || join(HERE, '../../functions/notify/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const admin = createClient(', 'const admin = globalThis.__fakeClient(');
const dir = mkdtempSync(join(tmpdir(), 'notify-')); const file = join(dir, 'notify.ts');
writeFileSync(file, src);

// ---- fakes ----
const DB = { cron_secrets: [{ name: 'notify', value: 'k'.repeat(64) }],
  notifications: [1, 2, 3].map(i => ({ id: i, user_id: 'u1', kind: 'cert_exam', title: 'Exam ' + i, body: null, link: null, tg_sent_at: null, created_at: new Date().toISOString() }))
    // u2 has not connected Telegram; u3's messages meet a Telegram that is down, then one that refuses, then a block
    .concat([4, 5].map(i => ({ id: i, user_id: 'u2', kind: 'task_new', title: 'Task ' + i, body: null, link: null, tg_sent_at: null, created_at: new Date().toISOString() }))),
  telegram_links: [{ profile_id: 'u1', chat_id: 99 }] };
const sent = [];
let TG = () => ({ ok: true });   // what the pretend Telegram answers
globalThis.fetch = async (url, o) => { const body = JSON.parse(o.body); sent.push(body); await new Promise(r => setTimeout(r, 5)); const a = TG(body); if (a === 'down') throw new Error('network'); return { json: async () => a }; };
globalThis.__fakeClient = () => ({
  auth: { getUser: async () => ({ data: { user: null } }) },
  from(t) {
    // filters are checked when the query runs, all at once, like a real database (that is what makes a claim safe)
    const f = []; let patch = null;
    const q = {
      select() { return q; }, order() { return q; }, limit() { return q; }, gte() { return q; }, delete() { return q; }, upsert() { return q; },
      eq(c, v) { f.push(r => r[c] === v); return q; }, in(c, vs) { f.push(r => vs.includes(r[c])); return q; },
      is(c, v) { f.push(r => r[c] === v); return q; }, update(p) { patch = p; return q; },
      maybeSingle() { return Promise.resolve({ data: DB[t].find(r => f.every(g => g(r))) || null }); },
      then(ok) {
        const rows = DB[t].filter(r => f.every(g => g(r)));
        if (patch) rows.forEach(r => Object.assign(r, patch));
        return Promise.resolve({ data: rows.map(r => ({ ...r })), error: null }).then(ok);
      } };
    return q;
  } });
let handler;
globalThis.Deno = { env: { get: k => ({ TELEGRAM_BOT_TOKEN: 'T', TG_WEBHOOK_SECRET: 'H', SUPABASE_URL: 'http://x' })[k] }, serve: h => { handler = h; } };
await import(file);

let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const call = (key, body) => handler(new Request('http://x/notify', { method: 'POST', headers: key === undefined ? {} : { 'X-Notify-Cron': key }, body: JSON.stringify(body) }));

ok((await call('wrong'.padEnd(64, 'x'), { action: 'flush' })).status === 403, 'the timer with a wrong key is refused');
ok((await call('short', { action: 'flush' })).status === 403, 'a key of the wrong length is refused');
ok((await call('k'.repeat(64), { action: 'setup' })).status === 400, 'the timer can only ask to send messages, nothing else');
ok(sent.length === 0, 'nothing was sent by refused calls');
const [a, b] = await Promise.all([call('k'.repeat(64), { action: 'flush' }), call('k'.repeat(64), { action: 'flush' })]);
const na = (await a.json()).sent, nb = (await b.json()).sent;
ok(a.status === 200 && b.status === 200, 'the timer with the right key is accepted');
ok(sent.length === 3 && na + nb === 3, `two flushes at the same moment send each message once (sent ${sent.length})`);
ok(DB.notifications.filter(n => n.user_id === 'u1').every(n => n.tg_sent_at), 'every sent message is marked as sent');
ok(DB.notifications.filter(n => n.user_id === 'u2').every(n => n.tg_sent_at === null), 'notices of a person without Telegram stay waiting');
// the person connects: the waiting notices now arrive
DB.telegram_links.push({ profile_id: 'u2', chat_id: 77 });
let r = await (await call('k'.repeat(64), { action: 'flush' })).json();
ok(r.sent === 2 && sent.filter(m => m.chat_id === 77).length === 2, 'after connecting, the person gets the notices that waited');
// Telegram is down: the notice is given back and sent by the next run
const add = (id, user) => DB.notifications.push({ id, user_id: user, kind: 'task_new', title: 'T' + id, body: null, link: null, tg_sent_at: null, created_at: new Date().toISOString() });
const row = id => DB.notifications.find(n => n.id === id);
add(6, 'u1'); TG = () => 'down';
r = await (await call('k'.repeat(64), { action: 'flush' })).json();
ok(r.sent === 0 && row(6).tg_sent_at === null, 'when Telegram cannot be reached, the notice stays waiting');
ok(row(6).tg_status === 'retry', 'notice log (sql/153): the notice is marked "retry"');
TG = () => ({ ok: false, error_code: 502 });
r = await (await call('k'.repeat(64), { action: 'flush' })).json();
ok(r.sent === 0 && row(6).tg_sent_at === null, 'a Telegram server error also keeps the notice waiting');
TG = () => ({ ok: true });
r = await (await call('k'.repeat(64), { action: 'flush' })).json();
ok(r.sent === 1 && row(6).tg_sent_at, 'the next run sends it');
ok(row(6).tg_status === 'sent' && row(1).tg_status === 'sent', 'notice log: sent notices are marked "sent"');
// a refusal that would repeat forever is not retried
add(7, 'u1'); TG = () => ({ ok: false, error_code: 400, description: 'Bad Request: message is too long' });
await call('k'.repeat(64), { action: 'flush' });
ok(row(7).tg_sent_at, 'a message Telegram refuses (400) is not tried again');
ok(row(7).tg_status === 'refused' && /too long/.test(row(7).tg_note), 'notice log: a refusal is kept with Telegram\'s reason');
ok((await call(undefined, { action: 'flush' })).status === 401, 'without a key or a sign-in, nothing happens');
console.log(fails ? `${fails} FAILED` : 'ALL PASSED'); process.exit(fails ? 1 : 0);
