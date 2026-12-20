// Solutions (sql/176) in portal/functions/qb-rate-claude: prompt rules and the reader of Claude's answer. No network.
// Usage: node --experimental-strip-types portal/tests/functions/qb_explain_test.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(HERE, '../../functions/qb-rate-claude/index.ts'), 'utf8').replace(/^import .*$/gm, '').replace(/createClient\(/g, '(() => ({}))(');
const f = join(mkdtempSync(join(tmpdir(), 'xpl-')), 'fn.ts'); writeFileSync(f, src);
globalThis.Deno = { env: { get: () => undefined }, serve: () => {} };
const M = await import(pathToFileURL(f).href);
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL ' + m); } };
ok(/Karakalpak/.test(M.xplSystem('kaa')) && /Uzbek/.test(M.xplSystem('uz')) && /NEVER name an option by its letter/.test(M.xplSystem('kaa')), 'system prompt');
const u = M.xplUser({ id: 1, subject: 'ma', lang: 'uz', prompt: '2+2?', options: ['3', '4', '5', '6'], answer: 1, passage: null });
ok(/Mathematics/.test(u) && /B\) 4/.test(u) && /key says: B/.test(u), 'user text');
let p = M.xplParse('Sure. {"answer": "b", "sure": true, "explain": "2 qo‘shish 2 = $4$."}');
ok(p.a === 1 && p.sure === true && /\$4\$/.test(p.t), 'reads an answer');
p = M.xplParse('{"answer": "E", "sure": "yes", "explain": ""}');
ok(p.a === null && p.sure === false && p.t === null, 'refuses bad values');
ok(M.xplParse('no json').a === null, 'no JSON');
console.log(bad ? `${bad} FAILED` : 'PASS  solutions: prompts and answer reader'); process.exit(bad ? 1 : 0);
