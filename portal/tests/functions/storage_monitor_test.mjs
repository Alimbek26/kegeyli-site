// Runs portal/functions/storage-monitor/index.ts in Node with a pretend GitHub, R2 and database (no network, invented data).
// Checks what the control panel (sql/150) needs: the watchdog's list and the newest backup file; and who may call the function.
// Usage: node portal/tests/functions/storage_monitor_test.mjs   (Node 22+: TypeScript types are stripped)
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/storage-monitor/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const db = createClient(', 'const db = globalThis.__fakeClient(').replaceAll('new AwsClient(', 'new globalThis.__Aws(');
const file = join(mkdtempSync(join(tmpdir(), 'stmon-')), 'f.ts'); writeFileSync(file, src);

const saved = []; let ISSUES = [], ISSUE_OK = true;
const obj = (k, at, n) => `<Contents><Key>${k}</Key><LastModified>${at}</LastModified><Size>${n}</Size></Contents>`;
let PRIV = [obj('db-backups/kegeyli-portal-2026-12-13.dump', '2026-12-13T09:39:00.000Z', 800), obj('db-backups/kegeyli-portal-2026-12-20.dump', '2026-12-20T00:57:00.000Z', 900),
  obj('db-backups/kegeyli-portal-2026-12-09.dump', '2026-12-09T05:30:00.000Z', 700), obj('student-docs/new.pdf', '2026-12-20T05:00:00.000Z', 50)];
const PUB = [obj('db-backups/not-a-real-one.dump', '2026-12-25T00:00:00.000Z', 1)];
globalThis.__Aws = class { async sign(u) { return { url: u + '&X-Amz-Signature=fake' }; } async fetch(u) { return new Response('<R><IsTruncated>false</IsTruncated>' + (u.includes('kegeyli-private') ? PRIV : PUB).join('') + '</R>'); } };
let USER = null, CAN = false, TGOK = false; const logged = [], canAsked = [];
globalThis.__fakeClient = () => ({
  rpc: async (n, a) => { if (n === 'sd_save') saved.push(a); if (n === 'cp_can_uid') { canAsked.push(a); return { data: CAN, error: null }; } if (n === 'cp_tg_ok') return { data: TGOK && a.p_session === 's1', error: null }; return { data: {}, error: null }; },
  auth: { getUser: async () => ({ data: { user: USER } }) },
  from: (t) => {
    if (t === 'cp_backup_log') return { insert: async (v) => { logged.push(v); return { error: null }; } };
    const q = { select: () => q, eq: () => q, maybeSingle: async () => ({ data: t === 'profiles' ? (USER ? { role: 'admin', full_name: 'Mısal Admin' } : null) : { value: 'secret' } }) }; return q; } });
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

// backups (control panel, sql/153)
PRIV = [obj('db-backups/kegeyli-portal-2026-12-13.dump', '2026-12-13T09:39:00.000Z', 800), obj('db-backups/kegeyli-portal-2026-12-20.dump', '2026-12-20T00:57:00.000Z', 900),
  obj('db-backups/notes.txt', '2026-12-20T05:00:00.000Z', 5)];
const bl = await f.backupList();
ok(bl.files.length === 2 && bl.files[0].key.endsWith('12-20.dump') && bl.can_start === false, 'backups: only .dump files, newest first; no token = cannot start');
ok(/X-Amz-Expires=300/.test(await f.backupUrl('db-backups/kegeyli-portal-2026-12-20.dump')), 'backups: download link lives 5 minutes');
let threw = false; try { await f.backupUrl('../student-docs/x.pdf'); } catch { threw = true; } ok(threw, 'backups: a link is only made for a backup file');
ok((await f.backupNow()).code === 'no_token', 'backups: "make one now" without the GitHub token says so');
const tok = (aal) => 'h.' + btoa(JSON.stringify({ sub: 'u1', aal })).replace(/=+$/, '') + '.s';
ok(f.tokenAal(tok('aal2')) === 'aal2' && f.tokenAal('broken') === 'aal1', 'the 6-digit-code level is read from the token');
const act = (h, body) => handler(new Request('http://x', { method: 'POST', headers: h, body: JSON.stringify(body) }));
ok((await act({ 'X-Storage-Cron': 'secret' }, { action: 'backups' })).status === 403, 'backups: the timer cannot list them');
USER = { id: 'u1' }; CAN = false;
ok((await act({ Authorization: 'Bearer ' + tok('aal1') }, { action: 'backups' })).status === 403 && canAsked.at(-1).p_tool === 'backups' && canAsked.at(-1).p_aal === 'aal1',
  'backups: an admin without the tool (or without the code) is refused by the database rule');
CAN = true;
let res = await act({ Authorization: 'Bearer ' + tok('aal2') }, { action: 'backups' });
ok(res.status === 200 && (await res.json()).files.length === 2, 'backups: an admin with the tool gets the list');
res = await act({ Authorization: 'Bearer ' + tok('aal2') }, { action: 'backup_url', key: 'db-backups/kegeyli-portal-2026-12-20.dump' });
ok(res.status === 200 && (await res.json()).url.includes('Signature') && logged.at(-1).action === 'download' && logged.at(-1).by_name === 'Mısal Admin', 'backups: a download is written into the log');
ok((await act({ Authorization: 'Bearer ' + tok('aal2') }, { action: 'backup_url', key: 'db-backups/nope.dump' })).status === 404, 'backups: an unknown file is refused');
// a sign-in checked with a Telegram code (sql/154) counts as the second step
const tokS = 'h.' + btoa(JSON.stringify({ sub: 'u1', aal: 'aal1', session_id: 's1' })).replace(/=+$/, '') + '.s';
// news published in the portal starts the website build (sitenews.html, sql/207)
ok((await act({ 'X-Storage-Cron': 'secret' }, { action: 'build_site' })).status === 403 && (await act({}, { action: 'build_site' })).status === 403, 'website build: not for the timer or a stranger');
res = await act({ Authorization: 'Bearer ' + tok('aal1') }, { action: 'build_site' }); ok(res.status === 503 && (await res.json()).code === 'no_token', 'website build: an administrator may; without the GitHub token it says so');
TGOK = true; await act({ Authorization: 'Bearer ' + tokS }, { action: 'backups' });
ok(canAsked.at(-1).p_aal === 'aal2', 'a Telegram-checked sign-in is passed on as the second step');
TGOK = false; await act({ Authorization: 'Bearer ' + tokS }, { action: 'backups' });
ok(canAsked.at(-1).p_aal === 'aal1', 'without the Telegram check it stays password-only');
console.log(fails ? `${fails} FAILED` : 'ALL PASSED');
process.exit(fails ? 1 : 0);
