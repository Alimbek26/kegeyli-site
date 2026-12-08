// Electric circuit builder physics (_src/circuit.py MODEL). Run: node portal/tests/unit/circuit_test.js
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../../_src/circuit.py'), 'utf8');
const model = src.split('MODEL = r"""')[1].split('"""')[0];
const M = new Function('module', model + '\nreturn CKM;')({});
let fails = 0;
function ok(cond, msg) { if (!cond) { fails++; console.log('FAIL', msg); } else console.log('ok  ', msg); }
const near = (a, b, tol) => Math.abs(a - b) <= tol;
function loop(extra) {          // battery on the bottom, wires round a rectangle, top row given by `extra`
  const c = {};
  for (let y = 1; y < 4; y++) { c['v,1,' + y] = M.make('wire'); c['v,5,' + y] = M.make('wire'); }
  ['h,1,4', 'h,3,4', 'h,4,4'].forEach(k => c[k] = M.make('wire'));
  c['h,2,4'] = M.make('battery');
  ['h,1,1', 'h,2,1', 'h,3,1', 'h,4,1'].forEach((k, i) => c[k] = M.make(extra[i] || 'wire'));
  return c;
}
let c = M.solve(loop(['wire', 'bulb']));
ok(near(Math.abs(c['h,2,1'].i), 3 / 10.17, 0.003), 'one 10 Ω bulb on 3 V: I ≈ 0.298 A');
c = M.solve(loop(['bulb', 'bulb']));
ok(near(Math.abs(c['h,1,1'].i), Math.abs(c['h,2,1'].i), 1e-9) && near(Math.abs(c['h,1,1'].i), 3 / 20.07, 0.002), 'series: same current, R adds');
c = M.solve(loop(['wire', 'switch']));
ok(Math.abs(c['h,2,1'].i) < 1e-6, 'open switch: no current');
c['h,2,1'].closed = true; M.solve(c);
ok(Math.abs(c['h,2,4'].iabs) > 3, 'closed switch with no load: short circuit');
c = loop(['wire', 'bulb']); c['h,2,4'].v = 12; M.solve(c);
ok(c['h,2,1'].blown === true && Math.abs(c['h,2,1'].i) < 1e-6, '12 V burns out a 10 Ω bulb and opens the loop');
c = loop(['wire', 'resistor']); M.solve(c);
ok(near(Math.abs(c['h,2,1'].i), 0.15, 0.002), '3 V on 20 Ω resistor ≈ 0.15 A');
// parallel: two bulbs between the left and right columns
c = loop(['wire', 'bulb']); ['h,1,2', 'h,3,2', 'h,4,2'].forEach(k => c[k] = M.make('wire')); c['h,2,2'] = M.make('bulb'); M.solve(c);
ok(near(Math.abs(c['h,2,4'].iabs), Math.abs(c['h,2,1'].i) + Math.abs(c['h,2,2'].i), 0.002) && near(Math.abs(c['h,2,1'].dv), Math.abs(c['h,2,2'].dv), 0.02), 'parallel: currents add, same voltage');
process.exit(fails ? 1 : 0);
