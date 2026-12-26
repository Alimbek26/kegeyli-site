// Runs portal/functions/files/index.ts in Node with a fake database and a fake R2 signer (no network).
// Checks the access rules of the "student-docs" folder (sql/35). Usage: node --experimental-strip-types portal/tests/functions/files_test.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(process.env.FILES_SRC || join(HERE, '../../functions/files/index.ts'), 'utf8')
  .replace(/^import .*$/gm, '').replace('const admin = createClient(', 'const admin = globalThis.__fakeClient(')
  .replace('const r2 = new AwsClient(', 'const r2 = globalThis.__fakeR2(');
const file = join(mkdtempSync(join(tmpdir(), 'files-')), 'files.ts'); writeFileSync(file, src);

const USERS = { admin: { id: 'u-admin', role: 'admin' }, admin2: { id: 'u-admin2', role: 'admin' }, teacher: { id: 'u-teach', role: 'teacher' }, student: { id: 'u-stud', role: 'student' }, dst: { id: 'u-dst', role: 'dastur' }, dst2: { id: 'u-dst2', role: 'dastur' }, hr: { id: 'u-hr', role: 'teacher' } };
const DB = { files: [{ id: 'f-sent', key: 'md-sent/2026/12/s.pdf', name: 's.pdf', mime: 'application/pdf', purpose: 'md-sent', visibility: 'private', status: 'ready', owner_id: 'u-dst' }, { id: 'f-les', key: 'lessons/l.pdf', name: 'l.pdf', mime: 'application/pdf', purpose: 'lessons', visibility: 'private', status: 'ready', owner_id: 'u-teach' }, { id: 'f-doc', key: 'student-docs/2026/12/x-mandat.pdf', name: 'mandat.pdf', mime: 'application/pdf', purpose: 'student-docs', visibility: 'private', status: 'ready', owner_id: 'u-admin' },
                     { id: 'f-other', key: 'documents/2026/12/y.pdf', name: 'y.pdf', mime: 'application/pdf', purpose: 'documents', visibility: 'private', status: 'ready', owner_id: 'u-admin' },
                     { id: 'f-ord', key: 'orders/2026/12/b.pdf', name: 'Buyriq-1.pdf', mime: 'application/pdf', purpose: 'orders', visibility: 'private', status: 'ready', owner_id: 'u-hr' }], profiles: Object.values(USERS) };
let me = null; const ORS = [];
globalThis.__fakeR2 = () => ({ sign: async (r) => ({ url: r.url + '&signed=1' }) });
globalThis.__fakeClient = () => ({
  auth: { getUser: async () => ({ data: { user: me ? { id: me.id } : null }, error: me ? null : { message: 'no' } }) },
  // stands for the database function ord_file (sql/107): the HR specialist and one admin may open the order f-ord
  rpc: async (fn, a) => fn === 'md_can_send' ? { data: ['u-dst'].includes(a.p_user), error: null } : fn === 'md_sent_used' ? { data: a.p_file === 'f-sent', error: null } : ({ data: { upload: ['u-hr', 'u-admin', 'u-admin2'].includes(a.p_user), used: a.p_file === 'f-ord', open: a.p_file === 'f-ord' && ['u-hr', 'u-admin'].includes(a.p_user) }, error: null }),
  from(t) {
    const f = []; let patch = null, ins = null;
    const q = {
      select() { return q; }, order() { return q; }, limit() { return q; }, or(x) { ORS.push(x); return q; }, in() { return q; },
      eq(c, v) { f.push(r => r[c] === v); return q; }, insert(v) { ins = v; return q; }, update(p) { patch = p; return q; }, delete() { return q; },
      single() { return q.maybeSingle(); },
      maybeSingle() {
        if (ins) { const row = { id: 'f-new', status: 'pending', ...ins }; DB[t].push(row); return Promise.resolve({ data: row, error: null }); }
        const r = DB[t].find(x => f.every(g => g(x))) || null; return Promise.resolve({ data: r, error: null });
      },
      then(ok) { const rows = DB[t].filter(x => f.every(g => g(x))); if (patch) rows.forEach(r => Object.assign(r, patch)); return Promise.resolve({ data: rows, error: null }).then(ok); }
    };
    return q;
  } });
let handler;
globalThis.Deno = { env: { get: k => ({ R2_ACCOUNT_ID: 'acc', R2_ACCESS_KEY_ID: 'k', R2_SECRET_ACCESS_KEY: 's', SUPABASE_URL: 'http://x' })[k] }, serve: h => { handler = h; } };
await import(file);

let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const call = async (who, body) => { me = USERS[who]; const r = await handler(new Request('http://x/files', { method: 'POST', headers: { Authorization: 'Bearer t' }, body: JSON.stringify(body) })); return r.status; };
const up = { action: 'sign-upload', name: 'spravka.pdf', mime: 'application/pdf', size: 200000, purpose: 'student-docs' };

ok(await call('teacher', up) === 403, 'a teacher cannot upload into student documents');
ok(await call('student', up) === 403, 'a student cannot upload into student documents');
ok(await call('admin', { ...up, visibility: 'public' }) === 403, 'student documents can never be public');
ok(await call('admin', up) === 200, 'an admin can upload a student document');
ok(await call('teacher', { action: 'sign-download', id: 'f-doc' }) === 403, 'a teacher cannot open a student document, even with its id');
ok(await call('student', { action: 'sign-download', id: 'f-doc' }) === 403, 'a student cannot open it');
ok(await call('admin2', { action: 'sign-download', id: 'f-doc' }) === 200, 'another admin can open it');
ok(await call('teacher', { action: 'sign-download', id: 'f-other' }) === 200, 'other private staff files work as before (teacher opens a "documents" file)');
const pic = { action: 'sign-upload', name: 'lab.jpg', mime: 'image/jpeg', size: 900000, purpose: 'blog', visibility: 'public' };
ok(await call('student', pic) === 200, 'a student can upload a public picture for a blog post');
ok(await call('student', { ...pic, name: 'notes.pdf', mime: 'application/pdf' }) === 400, 'the blog folder takes pictures only');
ok(await call('student', { ...pic, size: 9 * 1024 * 1024 }) === 400, 'blog pictures are at most 8 MB');
ok(await call('student', { ...up, purpose: 'general', name: 'x.jpg', mime: 'image/jpeg', visibility: 'public' }) === 403, 'students still cannot make other files public');
const scan = { action: 'sign-upload', name: 'Buyriq-2.pdf', mime: 'application/pdf', size: 300000, purpose: 'orders' }, open = { action: 'sign-download', id: 'f-ord' };
ok(await call('hr', scan) === 200 && await call('admin', scan) === 200, 'orders: the HR specialist and an admin upload a signed copy');
ok(await call('teacher', scan) === 403 && await call('student', scan) === 403, 'orders: a teacher and a student cannot');
ok(await call('hr', { ...scan, visibility: 'public' }) === 400 && await call('hr', { ...scan, size: 21 * 1024 * 1024 }) === 400 && await call('hr', { ...scan, name: 'a.docx', mime: 'application/msword' }) === 400, 'orders: private PDF or picture up to 20 MB only');
ok(await call('hr', open) === 200 && await call('admin', open) === 200, 'orders: people who see the order open its copy');
ok(await call('teacher', open) === 403 && await call('student', open) === 403 && await call('admin2', open) === 403, 'orders: a teacher, a student, and an admin who does not see that staff order cannot');
ok(await call('hr', { action: 'delete', id: 'f-ord' }) === 409 && await call('admin', { action: 'delete', id: 'f-ord' }) === 409, 'orders: the copy of a closed order is not deleted');
const sent = { action: 'sign-upload', name: 'ielts.pdf', mime: 'application/pdf', size: 300000, purpose: 'md-sent' }, sOpen = { action: 'sign-download', id: 'f-sent' };
ok(await call('dst', sent) === 200 && await call('dst2', sent) === 403 && await call('student', sent) === 403 && await call('teacher', sent) === 403, 'sent documents: only a connected programme student uploads');
ok(await call('dst', { ...sent, visibility: 'public' }) === 403 && await call('dst', { ...sent, name: 'a.docx', mime: 'application/msword' }) === 400 && await call('dst', { ...sent, size: 21 * 1024 * 1024 }) === 400, 'sent documents: private, PDF or picture, max 20 MB');
ok(await call('dst', { ...sent, purpose: 'general' }) === 403 && await call('dst', { ...pic }) === 403 && await call('dst', { action: 'list' }) === 403 && await call('dst', { action: 'cert-download', cert_id: 1 }) === 403, 'a programme student has no other folder and no list');
ok(await call('dst', sOpen) === 200 && await call('admin', sOpen) === 200 && await call('dst2', sOpen) === 404 && await call('teacher', sOpen) === 403 && await call('student', sOpen) === 403, 'sent documents: the sender and admins open them');
ok(await call('dst', { action: 'sign-download', id: 'f-les' }) === 404 && await call('dst', { action: 'sign-download', id: 'f-doc' }) === 404 && await call('student', { action: 'sign-download', id: 'f-les' }) === 200, 'a programme student opens nothing of the school');
ok(await call('dst', { action: 'delete', id: 'f-sent' }) === 409 && await call('dst2', { action: 'delete', id: 'f-sent' }) === 404 && await call('teacher', { action: 'delete', id: 'f-sent' }) === 403, 'a sent document is not deleted behind the counsellor’s back');
await call('teacher', { action: 'list' }); await call('admin', { action: 'list' });
ok(/not\.in\.\([^)]*md-sent,student-docs,orders\)/.test(ORS[0]) && /purpose\.neq\.orders/.test(ORS[1]), 'the file list leaves out student documents (teachers) and orders (everyone)');
console.log(fails ? fails + ' FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
