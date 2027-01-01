// node portal/tests/unit/voice-sound.test.mjs    the sums of the voice recorder with made-up sound
import { createRequire } from 'node:module'; import { readFileSync } from 'node:fs';
const m = { exports: {} }; new Function('module', readFileSync(new URL('../../voice-sound.js', import.meta.url), 'utf8'))(m); const V = m.exports;
let bad = 0; const ok = (c, w) => { console.log((c ? 'PASS  ' : 'FAIL  ') + w); if (!c) bad++; };
const R = 48000, hum = (s, a) => Float32Array.from({ length: s * R }, () => (Math.random() * 2 - 1) * a), tone = (s, a) => Float32Array.from({ length: s * R }, (_, i) => a * Math.sin(i / 30) * (.6 + .4 * Math.sin(i / 4000)));
const join = (...p) => { const o = new Float32Array(p.reduce((n, x) => n + x.length, 0)); let k = 0; for (const x of p) { o.set(x, k); k += x.length; } return o; };
function run(all, o = {}, f = {}) { const e = new V.Ear(R, { noise: -60, ...o }); let st = 'wait', i = 0; for (; i < all.length && !['end', 'silent', 'long'].includes(st); i += 1024) st = e.push(all.subarray(i, i + 1024)); return { st, at: i / R, e, ...V.finish(all.slice(0, i), e, { full: st === 'long', ...f }) }; }
let r = run(join(hum(1, .001), tone(3, .25), hum(3, .001)), {}, { chars: 45 });
ok(r.st === 'end' && Math.abs(r.at - 5.3) < .2, 'stops 1.3 s after the voice: ' + r.at.toFixed(2)); ok(r.warn.length === 0, 'clean: ' + r.warn); ok(Math.abs(r.sec - 3.6) < .15, 'quiet is cut away at both ends: ' + r.sec);
r = run(join(hum(1, .001), tone(1.2, .25), hum(.9, .001), tone(1.2, .25), hum(3, .001)), {}, { chars: 45 }); ok(r.st === 'end' && r.sec > 3.7, 'a comma pause does not stop it: ' + r.sec);
r = run(hum(12, .001)); ok(r.st === 'silent' && !r.pcm && r.at < 8.3, 'nobody speaks');
r = run(join(hum(1, .001), tone(.05, .9), hum(9, .001))); ok(r.st === 'silent', 'a knock is not a voice');
r = run(join(hum(1, .001), tone(3, 1.4).map(x => Math.max(-1, Math.min(1, x))), hum(3, .001)), {}, { chars: 45 }); ok(r.warn.includes('loud'), 'too loud');
r = run(join(hum(1, .0008), tone(3, .007), hum(3, .0008)), {}, { chars: 45 }); ok(r.warn.includes('low'), 'too quiet: ' + r.warn);
r = run(join(hum(1, .00003), tone(3, .03), hum(3, .00003)), { noise: -89 }, { chars: 45 }); { let t = 0; for (const v of r.pcm) t = Math.max(t, Math.abs(v)); ok(r.warn.length === 0 && t > .2 && t < .8, 'a low but clean microphone: no warning, made louder: ' + r.warn + ' ' + t.toFixed(2) + ' +' + r.sound.gain + ' dB'); }
r = run(join(hum(1, .03), tone(3, .12), hum(3, .03)), { noise: -35 }, { chars: 45 }); ok(r.st === 'end' && r.warn.includes('noise'), 'noisy room, still stops: ' + r.warn);
r = run(join(hum(1, .001), tone(40, .2)), {}, { chars: 45 }); ok(r.st === 'long' && r.warn.includes('cut'), 'never longer than 30 s');
r = run(join(hum(1, .001), tone(1, .25), hum(3, .001)), {}, { chars: 60 }); ok(r.warn.includes('fast'), 'words left out');
r = run(join(hum(1, .001), tone(3, .25)), {}, { chars: 45 }); ok(r.warn.includes('cut'), 'stopped while speaking');
const pcm = tone(1, .5), b = V.wav(pcm, R, { INAM: '00000000aa', ICMT: 'Jańa jıl keldi.' }), v = new DataView(b), s = Buffer.from(b);
ok(s.toString('latin1', 0, 4) === 'RIFF' && v.getUint32(4, true) === b.byteLength - 8 && s.includes(Buffer.from('Jańa jıl keldi.')) && v.getUint32(24, true) === R && v.getUint16(34, true) === 16, 'WAV with the sentence inside');
const d = s.indexOf('data'); ok(v.getUint32(d + 4, true) === pcm.length * 2 && d + 8 + pcm.length * 2 === b.byteLength, 'sound part has the right length'); ok(Math.abs(v.getInt16(d + 8 + 2000, true) / 32767 - pcm[1000]) < .001, 'samples are kept exactly');
process.exit(bad ? 1 : 0);
