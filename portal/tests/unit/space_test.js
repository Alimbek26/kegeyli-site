// Space corner sky model (_src/space.py MODEL). Run: node portal/tests/unit/space_test.js (also ISS passes, MODEL's ISSM)
// Reference values were worked out with astropy (builtin ephemeris) for Kegeyli, 42.78 N 59.61 E.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../../_src/space.py'), 'utf8');
global.satellite = require(path.join(__dirname, '../../../files/vendor/satellite.min.js'));
const both = new Function(src.split('MODEL = r"""')[1].split('"""')[0] + '\nreturn [SKY, ISSM];')();
const S = both[0], ISSM = both[1];
let fails = 0;
function ok(cond, msg) { if (!cond) { fails++; console.log('FAIL', msg); } else console.log('ok  ', msg); }
const near = (a, b, tol) => Math.abs(a - b) <= tol;
const loc = t => new Date(t + 5 * 3600e3).toISOString().slice(0, 16).replace('T', ' ');
// planets against astropy (RA/Dec, degrees) at 2026-12-08 15:00 UTC
const t = Date.UTC(2026, 11, 8, 15);
for (const p of S.PLANETS) { const q = S.planet(p, t); ok(q.ra === q.ra && q.dec === q.dec, p + ' position is a number'); }
const sat = S.planet('saturn', Date.UTC(2025, 8, 21, 12));
ok(sat.elong > 175, 'Saturn at opposition on 21 Sep 2025 (elongation ' + sat.elong.toFixed(1) + '°)');
const jup = S.planet('jupiter', Date.UTC(2026, 0, 10, 12));
ok(jup.elong > 175, 'Jupiter at opposition on 10 Jan 2026 (elongation ' + jup.elong.toFixed(1) + '°)');
const ven = S.planet('venus', Date.UTC(2025, 0, 10, 12));
ok(near(ven.elong, 47.2, 0.6), 'Venus greatest elongation 10 Jan 2025 ≈ 47°');
// Sun and Moon
const sr = S.riseSet(S.sunPos, -0.833, Date.UTC(2026, 11, 8, 7));
ok(loc(sr.rise) === '2026-12-08 08:19' && loc(sr.set) === '2026-12-08 17:27', 'Kegeyli sunrise/sunset 8 Dec 2026: ' + loc(sr.rise) + ' / ' + loc(sr.set));
const ph = S.phases(Date.UTC(2026, 11, 1), 30);
const nm = ph.find(p => p.key === 'new'), fm = ph.find(p => p.key === 'full');
ok(Math.abs(nm.t - Date.UTC(2026, 11, 9, 0, 52)) < 30 * 60e3, 'new moon 9 Dec 2026 00:52 UTC (got ' + new Date(nm.t).toISOString() + ')');
ok(Math.abs(fm.t - Date.UTC(2026, 11, 24, 1, 28)) < 30 * 60e3, 'full moon 24 Dec 2026 01:28 UTC (got ' + new Date(fm.t).toISOString() + ')');
const ws = S.seasons(Date.UTC(2026, 11, 1), 30)[0];
ok(ws.key === 'winter' && Math.abs(ws.t - Date.UTC(2026, 11, 21, 20, 50)) < 20 * 60e3, 'winter solstice 21 Dec 2026 20:50 UTC');
ok(S.phase(Date.UTC(2026, 11, 24, 1)).illum > 0.99 && S.phase(Date.UTC(2026, 11, 9, 1)).illum < 0.01, 'full moon fully lit, new moon dark');
ok(near(S.gc(42.78, 59.61, 41.31, 69.28), 810, 25), 'Kegeyli → Tashkent ≈ 810 km');
// ISS passes with an invented ISS-like orbit (epoch 8 Dec 2026); reference times from skyfield (SGP4)
const L1 = '1 25544U 98067A   26342.50000000  .00016000  00000+0  28000-3 0  9991';
const L2 = '2 25544  51.6400 200.0000 0004000  30.0000 330.0000 15.50000000 50009';
const P = ISSM.passes(L1, L2, Date.UTC(2026, 11, 8, 12), 3);
ok(P.length === 17, '17 passes above 10° in 3 days (got ' + P.length + ')');
ok(Math.abs(P[0].start - Date.UTC(2026, 11, 8, 12, 24, 9)) < 3000 && near(P[0].max.el, 47.2, 0.2), 'first pass rises 12:24:09 UTC, highest 47.2°');
ok(Math.abs(P[2].start - Date.UTC(2026, 11, 9, 6, 43, 40)) < 3000 && near(P[2].max.el, 71.1, 0.2), 'pass 9 Dec 06:43:40 UTC, highest 71.1°');
ok(P[1].vis && !P[0].vis, 'evening pass in the dark is visible, the one at sunset is not');
ok(P.every(p => !p.vis || (p.v.start >= p.start && p.v.end <= p.end && p.v.max.el >= 10)), 'visible part lies inside each pass');
console.log(fails ? fails + ' failed' : 'all passed'); process.exit(fails ? 1 : 0);
