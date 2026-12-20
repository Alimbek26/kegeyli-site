// Runs portal/functions/storage-monitor/index.ts in Node with a pretend GitHub, R2 and database (no network, invented data).
// Checks what the control panel (sql/150) needs: the watchdog's list and the newest backup file; and who may call the function.
// Usage: node portal/tests/functions/storage_monitor_test.mjs   (Node 22+: TypeScript types are stripped)
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/storage-monitor/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const db = createClient(', 'const db = globalThis.__fakeClient(').replace('new AwsClient(', 'new globalThis.__Aws(');
const file = join(mkdtempSync(join(tmpdir(), 'stmon-')), 'f.ts'); writeFileSync(file, src);

const saved = []; let ISSUES = [], ISSUE_OK = true;
const obj = (k, at, n) => `<Contents><Key>${k}</Key><LastModified>${at}</LastModified><Size>${n}</Size></Contents>`;
let PRIV = [obj('db-backups/kegeyli-portal-2026-12-13.dump', '2026-12-13T09:39:00.000Z', 800), obj('db-backups/kegeyli-portal-2026-12-20.dump', '2026-12-20T00:57:00.000Z', 900),
  obj('db-backups/kegeyli-portal-2026-12-09.dump', '2026-12-09T05:30:00.000Z', 700), obj('student-docs/new.pdf', '2026-12-20T05:00:00.000Z', 50)];
const PUB = [obj('db-backups/not-a-real-one.dump', '2026-12-25T00:00:00.000Z', 1)];
globalThis.__Aws = class { async fetch(u) { return new Response('<R><IsTruncated>false</IsTruncated>' + (u.includes('kegeyli-private') ? PRIV : PUB).join('') + '</R>'); } };
globalThis.__fakeClient = () => ({
  rpc: async (n, a) => { if (n === 'sd_save') saved.push(a); return { data: {}, error: null }; },
  auth: { getUser: async () => ({ data: { user: null } }) },
  from: () => { const q = { select: () => q, eq: () => q, maybeSingle: async () => ({ data: { value: 'secret' } }) }; return q; } });
globalThis.fetch = async (u) => {
  if (u.includes('/issues?')) return ISSUE_OK ? Response.json(ISSUES) : new Response('', { status: 403 });
  if (u.includes('/artifacts')) return Response.json({ artifacts: [] });
  if (u.includes('/runs?')) return Response.json({ workflow_runs: [{ name: 'Build site', status: 'completed', conclusion: 'success', updated_at: '2026-12-20T07:00:00Z', html_url: 'https://github.com/x' }] });
  return Response.json({ size: 10, private: false, pushed_at: '2026-12-20T07:00:00Z' });
};
let handler;
globalThis.Deno = { env: { get: (k) => ({ SUPABASE_URL: 'http://x', R2_ACCOUNT_ID: 'acc' })[k] }, serve: (h) => { handler = h; } };
const f = await import(file);
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };

ok((await f.github()).watch.n === 0, 'no open issue = no problems');
ISSUES = [{ html_url: 'https://github.com/x/issues/1', body: 'text\n<!-- keep:[["link", "/en/x/", "HTTP 404 (linked from /en/)"]] -->\n' }];
let w = (await f.github()).watch;
ok(w.n === 1 && !w.main && w.items[0] === '/en/x/: HTTP 404 (linked from /en/)' && w.url.endsWith('/1'), 'a broken link: one problem, not a main page');
ISSUES[0].body = '<!-- keep:[["key", "/", "HTTP 500"], ["link", "/b", "HTTP 404"]] -->';
w = (await f.github()).watch; ok(w.n === 2 && w.main, 'a main page is marked');
ISSUES[0].body = 'changed by hand'; w = (await f.github()).watch; ok(w.n === 1 && !w.items.length, 'an unreadable list still counts as a problem');
ISSUE_OK = false; const g = await f.github(); ok(!('watch' in g) && g.repos.length === 1, 'GitHub refuses the list: no light, the rest is kept');
let r = await f.r2();
ok(r.backup.at === '2026-12-20T00:57:00.000Z' && r.backup.bytes === 900 && r.backup.n === 3, 'newest backup file of the private bucket, others ignored');
PRIV = []; r = await f.r2(); ok(r.backup.at === null && r.backup.n === 0, 'no backup files at all');
const call = (h) => handler(new Request('http://x', { method: 'POST', headers: h, body: '{"action":"collect"}' }));
ok((await call({})).status === 403 && (await call({ 'X-Storage-Cron': 'wrong' })).status === 403 && !saved.length, 'strangers are refused, nothing is saved');
ok((await call({ 'X-Storage-Cron': 'secret' })).status === 200 && saved.length === 3, 'the timer saves three snapshots');
process.exit(fails ? 1 : 0);
