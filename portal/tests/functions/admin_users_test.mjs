// Runs portal/functions/admin-users/index.ts in Node with a fake Supabase (no network).
// Usage: node portal/tests/functions/admin_users_test.mjs   (Node 22+: TypeScript types are stripped)
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/admin-users/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const admin = createClient(', 'const admin = globalThis.__fakeClient(');
const dir = mkdtempSync(join(tmpdir(), 'admusr-')); const file = join(dir, 'f.ts');
writeFileSync(file, src);

const ADMIN = '00000000-0000-0000-0000-0000000000a1', KID = '00000000-0000-0000-0000-0000000000d1', TEACH = '00000000-0000-0000-0000-0000000000c1';
const roles = { [ADMIN]: 'admin', [KID]: 'student', [TEACH]: 'teacher' };
const tokens = { 'tok-admin': ADMIN, 'tok-teacher': TEACH };
const log = [];
globalThis.Deno = { env: { get: () => undefined }, serve: () => {} };
globalThis.__fakeClient = () => ({
  auth: {
    getUser: async (t) => ({ data: { user: tokens[t] ? { id: tokens[t] } : null } }),
    admin: {
      getUserById: async (id) => roles[id] ? { data: { user: { id, email: 'x@example.com', user_metadata: { full_name: 'Testova Aygúl' } } } } : { data: null, error: { message: 'no' } },
      updateUserById: async (id, u) => { log.push(['update', id, u]); return { error: null }; },
      deleteUser: async (id) => { log.push(['delete', id]); return { error: null }; },
    },
  },
  from: () => { const f = {}; const q = { select: () => q, eq: (c, v) => { f[c] = v; return q; }, maybeSingle: async () => ({ data: { role: roles[f.id] } }) }; return q; },
  rpc: async (n, a) => { log.push(['rpc', n, a]); return n === 'admin_stale_unconfirmed' ? { data: ['00000000-0000-0000-0000-0000000000f1', '00000000-0000-0000-0000-0000000000f2'], error: null } : { error: null }; },
});
const { handle, tempPassword } = await import(file);
const call = (tok, body) => handle(new Request('https://x/admin-users', { method: 'POST', headers: { Authorization: 'Bearer ' + tok }, body: JSON.stringify(body) }));

assert.equal((await call('nope', { action: 'reset', user_id: KID })).status, 401, 'no login');
assert.equal((await call('tok-teacher', { action: 'reset', user_id: KID })).status, 403, 'teacher may not reset');
assert.equal((await call('tok-admin', { action: 'reset', user_id: ADMIN })).status, 400, 'not own account');
assert.equal((await call('tok-admin', { action: 'reset', user_id: 'x' })).status, 400, 'bad id');
const r = await call('tok-admin', { action: 'reset', user_id: KID });
assert.equal(r.status, 200);
const out = await r.json();
assert.match(out.password, /^Kq-[a-z]{4}-[2-9]{4}$/);
const up = log.find(x => x[0] === 'update');
assert.equal(up[1], KID); assert.equal(up[2].password, out.password);
assert.equal(up[2].user_metadata.pw_temp, true); assert.equal(up[2].user_metadata.full_name, 'Testova Aygúl', 'keeps other metadata');
assert.ok(log.some(x => x[0] === 'rpc' && x[1] === 'admin_end_sessions' && x[2].p_user === KID), 'old logins ended');
const seen = new Set(Array.from({ length: 200 }, () => tempPassword())); assert.ok(seen.size > 190, 'passwords differ');
assert.equal((await call('tok-teacher', { action: 'cleanup' })).status, 403, 'teacher may not clean up');
const dry = await (await call('tok-admin', { action: 'cleanup', dry: true, days: 3 })).json();
assert.equal(dry.count, 2); assert.equal(dry.days, 7, 'at least 7 days');
assert.ok(!log.some(x => x[0] === 'delete'), 'dry run deletes nothing');
const del = await (await call('tok-admin', { action: 'cleanup' })).json();
assert.equal(del.deleted, 2); assert.equal(log.filter(x => x[0] === 'delete').length, 2);
console.log('admin-users function OK');
