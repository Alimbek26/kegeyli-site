// Backpropagation lesson maths (_src/aihub.py MODEL). Run: node portal/tests/unit/backprop_test.js
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../../_src/aihub.py'), 'utf8');
const model = src.split('MODEL = r"""')[1].split('"""')[0];
const M = new Function(model + '\nreturn BPM;')();
let fails = 0;
function ok(cond, msg) { if (!cond) { fails++; console.log('FAIL', msg); } else console.log('ok  ', msg); }
const near = (a, b, tol) => Math.abs(a - b) <= tol;
for (const seed of [7, 123, 4567]) {
  const net = M.make(seed), a = M.forward(net, M.X);
  ok(near(a[3][0], 0.22, 1e-9) && near(M.loss(a[3], M.Y), 0.7829, 1e-3), `seed ${seed}: starts at prediction 0.22, loss 0.78`);
  const g = M.backward(net, a, M.Y); let worst = 0;      // slopes from backpropagation = slopes measured by nudging each weight
  for (let l = 0; l < 3; l++) for (let j = 0; j < net.W[l].length; j++) for (let i = 0; i < net.W[l][j].length; i++) {
    const w = net.W[l][j][i], e = 1e-6;
    net.W[l][j][i] = w + e; const up = M.loss(M.forward(net, M.X)[3], M.Y);
    net.W[l][j][i] = w - e; const dn = M.loss(M.forward(net, M.X)[3], M.Y);
    net.W[l][j][i] = w; worst = Math.max(worst, Math.abs((up - dn) / (2 * e) - g.W[l][j][i]));
  }
  ok(worst < 1e-7, `seed ${seed}: all 36 slopes match a numeric check`);
  let prev = M.loss(a[3], M.Y), down = true, e92 = 0;
  for (let e = 1; e <= 200; e++) {
    let b = M.forward(net, M.X); M.apply(net, M.backward(net, b, M.Y), 0.5); b = M.forward(net, M.X);
    const Lv = M.loss(b[3], M.Y); if (Lv > prev + 1e-12) down = false; prev = Lv; if (!e92 && b[3][0] >= 0.92) e92 = e;
  }
  ok(down, `seed ${seed}: the loss falls every epoch at η = 0.5`);
  ok(e92 > 20 && e92 < 120, `seed ${seed}: prediction reaches 0.92 in ${e92} epochs`);
}
ok(near(M.HILL.g(0.4), -1.8, 1e-12) && near(M.HILL.step(0.4, 0.1), 0.58, 1e-12), 'hill: w 0.40, slope −1.80, η 0.10 → 0.58 (the video)');
let w = 0.4; for (let n = 0; n < 60; n++) w = M.HILL.step(w, 0.1);
ok(near(w, 1, 1e-6), 'hill: small steps reach the valley');
w = 0.4; for (let n = 0; n < 6; n++) w = M.HILL.step(w, 0.75);
ok(Math.abs(w - 1) > 0.6, 'hill: η = 0.75 moves away from the valley');
process.exit(fails ? 1 : 0);
