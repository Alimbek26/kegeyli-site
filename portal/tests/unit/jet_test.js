// Jet engine simulator physics (_src/jet.py, MODEL). Run: node portal/tests/unit/jet_test.js
const { execFileSync } = require('child_process');
const path = require('path');
const src = execFileSync('python3', ['-c', 'import sys; sys.path.insert(0, "_src"); import jet; print(jet.MODEL)'], { cwd: path.join(__dirname, '..', '..', '..') }).toString();
const M = new Function(src + '; return JETM;')();
let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
function run(s, c, sec, log) { const ev = []; let peakT = 0, minN = 9; for (let t = 0; t < sec; t += 0.002) { ev.push(...M.step(s, c, 0.002)); peakT = Math.max(peakT, s.t4); } return { ev, peakT }; }
const C = (o) => Object.assign({ pla: 0, mode: 'fadec', cutout: 0.45, abReq: false }, o);

// 1. normal start with FADEC reaches idle, no overheating, no surge
let s = M.fresh(), c = C({}); M.start(s);
let r = run(s, c, 25);
ok(s.lit && Math.abs(s.n - 0.52) < 0.02, `FADEC start reaches idle (N=${(s.n*100).toFixed(1)}%, ${s.time.toFixed(0)} s)`);
ok(r.ev.includes('light') && !r.ev.includes('surge') && !s.burnt, 'lights up, no surge, no damage');
ok(r.peakT < 1250, `start peak temperature under the limit (${r.peakT.toFixed(0)} K)`);
ok(s.thrust > 0.1 && s.thrust < 1.5, `idle thrust is small (${s.thrust.toFixed(2)} kN)`);
let tIdle = s.time;
// how long the start took
s = M.fresh(); M.start(s); let tt = 0; while (!(s.lit && s.n > 0.51) && tt < 60) { M.step(s, c, 0.002); tt += 0.002; }
ok(tt > 5 && tt < 25, `start takes a realistic time (${tt.toFixed(1)} s)`);

// 2. full throttle with FADEC: reaches ~100 %, ~13 kN, no surge, temperature below limit
c.pla = 1; r = run(s, c, 15);
ok(s.n > 0.97 && s.n < 1.02, `FADEC full throttle N=${(s.n*100).toFixed(1)}%`);
ok(Math.abs(s.thrust - 13) < 1.2, `full thrust ≈ 13 kN (${s.thrust.toFixed(1)})`);
ok(!r.ev.includes('surge'), 'FADEC slam from idle: no surge');
ok(r.peakT < 1250, `FADEC slam peak temperature ${r.peakT.toFixed(0)} K < 1250`);
const ffMax = s.ff, fMax = s.thrust;
// 3. afterburner: more thrust, much more fuel
c.abReq = true; r = run(s, c, 3);
ok(s.ab && r.ev.includes('ab'), 'afterburner lights at full speed');
ok(s.thrust / fMax > 1.4 && s.ff / ffMax > 2.5, `afterburner: thrust ×${(s.thrust/fMax).toFixed(2)}, fuel ×${(s.ff/ffMax).toFixed(2)}`);
c.abReq = false; c.pla = 0.5; run(s, c, 8);
ok(!s.ab && s.n < 0.9, 'afterburner off when throttle comes back');

// 4. mechanical control: slam from idle → surge
s = M.fresh(); c = C({ mode: 'mech' }); M.start(s); run(s, c, 25);
ok(s.lit && Math.abs(s.n - 0.52) < 0.03, `mechanical start reaches idle (N=${(s.n*100).toFixed(1)}%)`);
c.pla = 1; r = run(s, c, 10);
ok(r.ev.includes('surge'), `mechanical slam → surge (${s.surges} surges)`);
ok(s.lit && !s.burnt, 'the engine survives the surge');
// slow throttle with mechanical control: no surge
s = M.fresh(); c = C({ mode: 'mech' }); M.start(s); run(s, c, 25); let surge = false;
for (let k = 0; k <= 100; k++) { c.pla = k / 100; if (run(s, c, 0.25).ev.includes('surge')) surge = true; }
ok(!surge, 'mechanical control, slow throttle: no surge');

// 5. hung start: cut-out 30 % with mechanical control → hangs, overheats, damage
s = M.fresh(); c = C({ mode: 'mech', cutout: 0.30 }); M.start(s); r = run(s, c, 40);
ok(r.ev.includes('hung') || s.msg === 'm_hung' || s.burnt, `mechanical, cut-out 30%: hung start (N=${(s.n*100).toFixed(1)}%, msg=${s.msg})`);
ok(s.n < 0.45, 'never reaches idle');
ok(r.peakT > 1250, `temperature goes over the limit (${r.peakT.toFixed(0)} K)`);
// same with FADEC → aborted, no damage
s = M.fresh(); c = C({ mode: 'fadec', cutout: 0.30 }); M.start(s); r = run(s, c, 40);
ok(r.ev.includes('abort') && !s.burnt && !s.lit, `FADEC aborts the hung start (msg=${s.msg})`);

// 6. shutdown: rotor stops; fuel runs out → flameout
s = M.fresh(); c = C({}); M.start(s); run(s, c, 25); M.stop(s); run(s, c, 40);
ok(!s.lit && s.n < 0.01, `shutdown: rotor stops (N=${(s.n*100).toFixed(2)}%)`);
s = M.fresh(); c = C({ pla: 1 }); s.fuel = 3; M.start(s); r = run(s, c, 40);
ok(r.ev.includes('empty') && !s.lit, 'out of fuel → flameout');
// 7. fuel use numbers: full tank at max dry lasts 10–25 minutes
const mins = M.TANK / ffMax / 60; ok(mins > 10 && mins < 25, `full tank at max lasts ${mins.toFixed(1)} min`);
// 8. start button does nothing when burnt or running
s = M.fresh(); s.burnt = true; ok(!M.start(s), 'cannot start a damaged engine');

console.log(fails ? `${fails} FAILED` : 'ALL PASSED (jet engine physics)');
process.exit(fails ? 1 : 0);
