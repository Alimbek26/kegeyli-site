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
  notifications: [1, 2, 3].map(i => ({ id: i, user_id: 'u1', kind: 'cert_exam', title: 'Exam ' + i, body: null, link: null, tg_sent_at: null, created_at: new Date().toISOString() })),
  telegram_links: [{ profile_id: 'u1', chat_id: 99 }] };
const sent = [];
globalThis.fetch = async (url, o) => { sent.push(JSON.parse(o.body)); await new Promise(r => setTimeout(r, 5)); return { json: async () => ({ ok: true }) }; };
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
ok(DB.notifications.every(n => n.tg_sent_at), 'every message is marked as sent');
ok((await call(undefined, { action: 'flush' })).status === 401, 'without a key or a sign-in, nothing happens');
console.log(fails ? `${fails} FAILED` : 'ALL PASSED'); process.exit(fails ? 1 : 0);
