// The lists of the portal page Teachers and staff are the same in three places: the code of the website (_src), portal/staff-lists.js and sql/211.
// node portal/tests/unit/staff_lists_test.js
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), root = path.join(__dirname, '../../..');
let bad = 0; const ok = (c, w) => { console.log((c ? 'PASS  ' : 'FAIL  ') + w); if (!c) bad++; };
const js = fs.readFileSync(path.join(root, 'portal/staff-lists.js'), 'utf8'), sql = fs.readFileSync(path.join(root, 'portal/sql/211-site-staff.sql'), 'utf8');
ok(execFileSync('python3', ['_src/stafflive.py', 'lists'], { cwd: root, stdio: ['ignore', 'pipe', 'ignore'] }).toString() === js, 'portal/staff-lists.js is fresh (python3 _src/stafflive.py lists > portal/staff-lists.js)');
const L = new Function(js + 'return STFL')(), arr = (after) => sql.slice(sql.indexOf(after)).match(/array\[([^\]]*)\]/)[1].replace(/'/g, '').split(', ').sort().join();
for (const [k, after] of [['role', "f -> 'role', array"], ['subj', "f -> 'subj', array"], ['uni', "x -> 1, array"], ['spec', "f -> 'spec', array"]]) ok(sql.includes(after) && arr(after) === Object.keys(L[k]).sort().join(), `sql/211 knows every ${k}`);
for (const k of ['subj', 'role']) ok(Object.entries(L[k]).every(([id, v]) => sql.includes(`when '${id}' then '${v[0]}'`)), `sql/211 has the names of every ${k}`);
ok(['subj', 'role', 'cat', 'uni', 'spec', 'deg'].every(k => Object.values(L[k]).every(v => v.length === 4 && v.every(Boolean))), 'four languages everywhere');
process.exit(bad ? 1 : 0);
