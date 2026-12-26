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

const USERS = { admin: { id: 'u-admin', role: 'admin' }, admin2: { id: 'u-admin2', role: 'admin' }, teacher: { id: 'u-teach', role: 'teacher' }, student: { id: 'u-stud', role: 'student' }, dst: { id: 'u-dst', role: 'dastur' }, dst2: { id: 'u-dst2', role: 'dastur' }, hr: { id: 'u-hr', role: 'teacher' }, other: { id: 'u-oth', role: 'student' } };
const DB = { files: [{ id: 'f-sent', key: 'md-sent/2026/12/s.pdf', name: 's.pdf', mime: 'application/pdf', purpose: 'md-sent', visibility: 'private', status: 'ready', owner_id: 'u-dst' }, { id: 'f-les', key: 'lessons/l.pdf', name: 'l.pdf', mime: 'application/pdf', purpose: 'lessons', visibility: 'private', status: 'ready', owner_id: 'u-teach' }, { id: 'f-doc', key: 'student-docs/2026/12/x-mandat.pdf', name: 'mandat.pdf', mime: 'application/pdf', purpose: 'student-docs', visibility: 'private', status: 'ready', owner_id: 'u-admin' },
                     { id: 'f-other', key: 'documents/2026/12/y.pdf', name: 'y.pdf', mime: 'application/pdf', purpose: 'documents', visibility: 'private', status: 'ready', owner_id: 'u-admin' },
                     { id: 'f-ord', key: 'orders/2026/12/b.pdf', name: 'Buyriq-1.pdf', mime: 'application/pdf', purpose: 'orders', visibility: 'private', status: 'ready', owner_id: 'u-hr' }], profiles: Object.values(USERS) };
let me = null; const ORS = [];
const R2 = {}; globalThis.__R2 = R2;   // the bucket: address → bytes
globalThis.__fakeR2 = () => ({ sign: async (r) => ({ url: r.url + '&signed=1' }), fetch: async (url, o = {}) => {
  const k = String(url).split('/').slice(3).join('/'), m = o.method || 'GET';
  if (m === 'PUT') { R2[k] = o.body; return new Response(null, { status: 200 }); }
  if (m === 'DELETE') { delete R2[k]; return new Response(null, { status: 204 }); }
  return R2[k] ? new Response(m === 'HEAD' ? null : R2[k], { status: 200, headers: { 'content-length': String(R2[k].length) } }) : new Response(null, { status: 404 });
} });
globalThis.__fakeClient = () => ({
  auth: { getUser: async () => ({ data: { user: me ? { id: me.id } : null }, error: me ? null : { message: 'no' } }) },
  // stands for the database function ord_file (sql/107): the HR specialist and one admin may open the order f-ord
  // and cu_file (sql/205): the student u-stud may upload and open own files, admins open all, f-cu is waiting
  rpc: async (fn, a) => fn === 'cu_file' ? { data: { upload: a.p_user === 'u-stud', used: a.p_file === 'f-cu', open: ['u-admin', 'u-admin2'].includes(a.p_user) || DB.files.find(f => f.id === a.p_file)?.owner_id === a.p_user }, error: null } : fn === 'md_can_send' ? { data: ['u-dst'].includes(a.p_user), error: null } : fn === 'md_sent_used' ? { data: a.p_file === 'f-sent', error: null } : ({ data: { upload: ['u-hr', 'u-admin', 'u-admin2'].includes(a.p_user), used: a.p_file === 'f-ord', open: a.p_file === 'f-ord' && ['u-hr', 'u-admin'].includes(a.p_user) }, error: null }),
  from(t) {
    const f = []; let patch = null, ins = null, del = false;
    const q = {
      select() { return q; }, order() { return q; }, limit() { return q; }, or(x) { ORS.push(x); return q; }, in() { return q; },
      eq(c, v) { f.push(r => r[c] === v); return q; }, insert(v) { ins = v; return q; }, update(p) { patch = p; return q; }, delete() { del = true; return q; },
      single() { return q.maybeSingle(); },
      maybeSingle() {
        if (ins) { const row = { id: 'f-new', status: 'pending', ...ins }; DB[t].push(row); return Promise.resolve({ data: row, error: null }); }
        const r = DB[t].find(x => f.every(g => g(x))) || null; return Promise.resolve({ data: r, error: null });
      },
      then(ok) { const rows = DB[t].filter(x => f.every(g => g(x))); if (patch) rows.forEach(r => Object.assign(r, patch)); if (del) DB[t] = DB[t].filter(x => !rows.includes(x)); return Promise.resolve({ data: rows, error: null }).then(ok); }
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
ok(/not\.in\.\([^)]*md-sent,student-docs,orders,cert-upload\)/.test(ORS[0]) && /purpose\.neq\.orders/.test(ORS[1]), 'the file list leaves out student documents (teachers) and orders (everyone)');
// certificates sent in by students (sql/205)
const cu = { action: 'sign-upload', name: 'sertifikat.pdf', mime: 'application/pdf', size: 300000, purpose: 'cert-upload' };
const body = async (who, b) => { me = USERS[who]; const r = await handler(new Request('http://x/files', { method: 'POST', headers: { Authorization: 'Bearer t' }, body: JSON.stringify(b) })); return { ...(await r.json()), status: r.status }; };
ok(await call('teacher', cu) === 403 && await call('other', cu) === 403, 'cert-upload: only an account that cu_file allows');
ok(await call('student', { ...cu, visibility: 'public' }) === 403 && await call('student', { ...cu, size: 11 * 1024 * 1024 }) === 400 && await call('student', { ...cu, name: 'a.zip', mime: 'application/zip' }) === 400
  && await call('student', { ...cu, name: 'a.zip' }) === 400, 'cert-upload: private PDF, JPG or PNG up to 10 MB only');
ok(await call('student', { ...cu, purpose: 'exam-certs' }) === 403, 'cert-upload: a student still cannot write among the approved certificates');
const put = async (bytes) => { DB.files = DB.files.filter(f => f.id !== 'f-new'); await call('student', cu); const f = DB.files.find(f => f.id === 'f-new'); const at = 'kegeyli-private/' + f.key; R2[at] = bytes; return { f, at }; };
const enc = (s) => new TextEncoder().encode(s);
let u1 = await put(enc('<html><script>1</script>'));
ok((await body('student', { action: 'confirm', id: 'f-new' })).status === 400 && !DB.files.some(f => f.id === 'f-new') && !R2[u1.at], 'cert-upload: a web page named .pdf is refused and removed');
u1 = await put(enc('%PDF-1.7 real'));
ok((await body('other', { action: 'confirm', id: 'f-new' })).status === 404, 'cert-upload: another student cannot confirm it');
ok((await body('student', { action: 'confirm', id: 'f-new' })).status === 200 && u1.f.status === 'ready' && 'kegeyli-private/' + u1.f.key !== u1.at && !R2[u1.at], 'cert-upload: the checked file moves to a new address');
R2[u1.at] = enc('%PDF-1.7 swapped');
await call('student', { action: 'confirm', id: 'f-new' });
ok(new TextDecoder().decode(R2['kegeyli-private/' + u1.f.key]) === '%PDF-1.7 real', 'cert-upload: a file sent later through the old link does not replace it');
u1 = await put(new Uint8Array([0xff, 0xd8, 0xff, 0xe0, 1]));
await call('student', { action: 'confirm', id: 'f-new' });
ok(u1.f.mime === 'image/jpeg' && /\.jpg$/.test(u1.f.key) && /\.jpg$/.test(u1.f.name), 'cert-upload: the type comes from the file itself');
u1 = await put(new Uint8Array(11 * 1024 * 1024));
ok((await body('student', { action: 'confirm', id: 'f-new' })).status === 400, 'cert-upload: a file bigger than it said is refused');
DB.files.push({ id: 'f-cu', key: 'cert-upload/2026/12/z.pdf', name: 'z.pdf', mime: 'application/pdf', purpose: 'cert-upload', visibility: 'private', status: 'ready', owner_id: 'u-stud' });
const see = { action: 'sign-download', id: 'f-cu' };
ok(await call('student', see) === 200 && await call('admin', see) === 200, 'cert-upload: the sender and an admin open it');
ok(await call('other', see) === 403 && await call('teacher', see) === 403, 'cert-upload: another student and a teacher cannot, even with its id');
ok(await call('student', { action: 'delete', id: 'f-cu' }) === 409, 'cert-upload: a waiting file is not deleted behind the list');
console.log(fails ? fails + ' FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
