// Engine simulator worker (STEM lab, lab/engine/). Runs AngeTheGreat's engine-sim (MIT licence), compiled to
// WebAssembly (enginesim.js/.wasm/.data), off the page's main thread and sends the sound back in small pieces.
// Messages in: ping (answered with pong), hang {ms} (tests only), hint {q} (starting quality for weak devices), pause {v}, port {port} (MessagePort to worklet.js), pick {path}, throttle {v}, starter {v}, ignition {v}, gear {v}, clutch {v}, dyno {v}, hold {v, rpm}.
// Messages out: prog {p: 0..1 download}, crash {e}, ready, loaded {rc,name,cyl,disp,red,gears}, audio {f: Float32Array}, stat {...}, geom {g: Float64Array (es_geom), sc: Float64Array (es_scope, 8 numbers per sample), fi: Int32Array (es_fires)}.
// ?v=<version>&s=<wasm bytes>,<data bytes>: the page passes a version (from the files' contents) so the big files are
// kept in the browser's Cache Storage and loaded from there next time (works offline too); a new version replaces them.
const P = new URL(self.location.href).searchParams, VER = P.get('v') || '0', SIZES = (P.get('s') || '').split(',').map(Number);
importScripts('enginesim.js?v=' + VER);
let aport = null, abuf = 0, asent = 0, aheard = 0, adrain = 0;   // line to the sound thread (AudioWorklet); adrain = last time its buffer went down
let played = 0, rateT = 0, slowUntil = 0, lowSeen = true;   // samples the sound thread actually played in the last second
let lastGeom = 0, startQ = 1, paused = false, loadedAt = 0, simT = 0;   // simT: simulated seconds since the engine was loaded
let M = null, running = false, last = 0, busy = 0.5, buf = 0, load = null, quality = 1, baseFreq = 0, lastAdj = 0;
const got = [0, 0];   // bytes received so far, for the progress bar
function prog() { const tot = (SIZES[0] || 570000) + (SIZES[1] || 835000); postMessage({ t: 'prog', p: Math.min(1, (got[0] + got[1]) / tot) }); }
async function getFile(name, k) {
  const url = name + '?v=' + VER; let cache = null;
  try { cache = await caches.open('es-files-' + VER); const hit = await cache.match(url); if (hit) { const b = await hit.arrayBuffer(); got[k] = b.byteLength; prog(); return b; } } catch (e) { cache = null; }
  const r = await fetch(url); if (!r.ok) throw new Error(name + ' ' + r.status);
  let b;
  if (r.body && r.body.getReader) {   // read piece by piece, so the page can show how much has arrived
    const rd = r.body.getReader(), parts = []; let n = 0, lastP = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; got[k] = n; if (n - lastP > 60000) { lastP = n; prog(); } }
    const u = new Uint8Array(n); let o = 0; for (const x of parts) { u.set(x, o); o += x.length; } b = u.buffer;
  } else b = await r.arrayBuffer();
  got[k] = b.byteLength; prog();
  if (cache) cache.put(url, new Response(b.slice(0))).catch(() => {});
  return b;
}
async function boot() {
  let wasm = null, data = null;
  try { [wasm, data] = await Promise.all([getFile('enginesim.wasm', 0), getFile('enginesim.data', 1)]); } catch (e) { wasm = data = null; }   // fall back to the normal loading
  try { caches.keys().then(ks => ks.forEach(k => { if (k.startsWith('es-files-') && k !== 'es-files-' + VER) caches.delete(k); })).catch(() => {}); } catch (e) {}   // old versions
  const opt = { print: () => {}, printErr: () => {}, locateFile: f => f + '?v=' + VER };
  if (wasm && data) { opt.wasmBinary = wasm; opt.getPreloadedPackage = () => data; }
  M = await EngineSim(opt); load = M.cwrap('es_load', 'number', ['string']); buf = M._malloc(8192 * 2);
  postMessage({ t: 'ready' });
}
boot().catch(e => postMessage({ t: 'crash', e: String(e) }));
// never below what the engine needs to keep running (big slow engines like the Merlin stop working below ~3.5 kHz)
function setQ(q) { quality = q; M._es_set_frequency(Math.round(Math.max(Math.min(baseFreq, Math.max(3600, baseFreq * 0.45)), baseFreq * q))); }
function pick(path) {
  // "file.mr" has its own main(); older scripts are "file.mr|engine_node" (engine only, the default car is used)
  const parts = path.split('|'), body = parts[1] ? 'set_engine(' + parts[1] + '())' : 'main()';
  M.FS.writeFile('/assets/sel.mr', 'import "engine_sim.mr"\nimport "themes/default.mr"\nimport "' + parts[0] + '"\n\nuse_default_theme()\n' + body + '\n');
  let rc;
  try { rc = load('assets/sel.mr'); } catch (e) { rc = 9; }   // a script error: the page shows "could not be loaded"
  simT = 0;
  baseFreq = M._es_frequency(); quality = startQ; busy = 0.5; loadedAt = performance.now();
  if (quality < 1) setQ(quality);
  postMessage({ t: 'loaded', rc, name: rc ? '' : M.UTF8ToString(M._es_name()), cyl: M._es_cylinders(), disp: M._es_displacement_l(),
    red: M._es_redline(), gears: M._es_gear_count(), freq: baseFreq });
  if (!running && !rc) { running = true; last = performance.now(); setTimeout(tick, 0); }
}
// the loop must never die silently: an unexpected error is reported (once a second at most) and the loop goes on
let lastErr = 0;
function tick() {
  if (!running) return;
  try { step(); } catch (e) {
    const n = performance.now(); if (n - lastErr > 1000) { lastErr = n; postMessage({ t: 'warn', e: String(e && e.stack || e) }); }
    setTimeout(tick, 20);
  }
}
function step() {
  if (paused) { last = performance.now(); setTimeout(tick, 50); return; }   // page hidden: the engine waits, no battery used
  const now = performance.now(), wall = Math.min(0.05, (now - last) / 1000); last = now;
  // with a sound thread: make exactly as much sound as it needs to stay ~150 ms ahead (no gaps, no pile-up)
  let dt = wall;
  // if the sound thread stops asking (audio paused by the browser, no tap yet), the engine keeps running on the clock
  // judged only over a second when the sound thread had plenty to play (buffer never near empty), so a normal start-up
  // or a short gap never counts as "slow"
  if (now - rateT > 1000) { if (aport && !lowSeen && now - aheard < 250 && played < 0.5 * 44100 * (now - rateT) / 1000) slowUntil = now + 3000; played = 0; rateT = now; lowSeen = false; }
  const live = aport && now - aheard < 250 && now - adrain < 300 && now > slowUntil;   // the sound thread answers AND really plays at full speed
  // too much sound waiting (e.g. after a pause or a slow spell): cut it to ~100 ms instead of stopping the engine until it plays out
  if (aport && now - aheard < 250 && abuf + asent > 13200) { aport.postMessage({ trim: 4400 }); abuf = 4400; asent = 0; }
  if (live) { const need = 6600 - (abuf + asent); dt = Math.max(0, Math.min(0.025, need / 44100)); if (dt < 0.003) { busy *= 0.99; setTimeout(tick, 4); return; } }
  const t0 = performance.now();
  try { M._es_frame(dt); } catch (e) { running = false; postMessage({ t: 'crash', e: String(e) }); return; }   // never freeze silently
  simT += dt;
  const work = (performance.now() - t0) / 1000;
  busy = busy * 0.95 + 0.05 * (wall > 0 ? Math.min(2, work / Math.max(wall, dt)) : 0);
  // this computer is too slow: lower the physics rate step by step (the sound gets a little rougher)
  if ((busy > 0.85 || (live && abuf + asent < 900)) && quality > 0.3 && now - lastAdj > (now - loadedAt < 4000 ? 400 : 1000)) { setQ(quality * 0.85); lastAdj = now; busy = 0.6; }
  else if (busy < 0.45 && quality < 1 && now - lastAdj > 3000) { setQ(Math.min(1, quality / 0.85)); lastAdj = now; }
  let n; const out = [];
  while ((n = M._es_read_audio(8192, buf)) > 0) out.push(M.HEAP16.slice(buf >> 1, (buf >> 1) + n));
  if (out.length) {
    const len = out.reduce((a, b) => a + b.length, 0), f = new Float32Array(len); let k = 0;
    for (const a of out) for (let i = 0; i < a.length; i++) f[k++] = a[i] / 32768;
    if (aport) { asent += f.length; aport.postMessage({ f }, [f.buffer]); } else postMessage({ t: 'audio', f }, [f.buffer]);
  }
  if (now - lastGeom > 15) {   // the moving parts, ~60 times a second, for the engine picture
    lastGeom = now; const gp = M._es_geom(), gn = M._es_geom_size();
    const g = M.HEAPF64.slice(gp >> 3, (gp >> 3) + gn);
    const sp = M._es_scope(), sn = M._es_scope_size(), sc = M.HEAPF64.slice(sp >> 3, (sp >> 3) + sn);   // fast measurements since last time
    const fp = M._es_fires(), fn = M._es_fires_size(), fi = M.HEAP32.slice(fp >> 2, (fp >> 2) + fn);   // cylinders that fired, in order
    postMessage({ t: 'geom', g, sc, fi }, [g.buffer, sc.buffer, fi.buffer]);
  }
  postMessage({ t: 'stat', rpm: M._es_rpm(), map: M._es_manifold_kpa(), tq: M._es_torque_nm(), kw: M._es_power_kw(), busy, q: quality,
    freq: M._es_frequency(), ign: M._es_ignition_on(), gear: M._es_gear_get(), clutch: M._es_clutch_get(), kmh: M._es_speed_kmh(),
    dyno: M._es_dyno_on(), dynoRpm: M._es_dyno_rpm(), ab: aport ? abuf : -1,
    afr: M._es_afr(), o2: M._es_o2(), fuel: M._es_fuel_l(), adv: M._es_timing_deg(), simT });
  setTimeout(tick, 4);
}
onmessage = e => {
  const d = e.data;
  if (d.t === 'port') { aport = d.port; aport.onmessage = m => { const t = performance.now(); if (m.data.b < abuf + asent) { adrain = t; played += abuf + asent - m.data.b; } abuf = m.data.b; asent = 0; aheard = t; if (abuf < 3000) lowSeen = true; }; aheard = adrain = performance.now(); return; }
  if (d.t === 'ping') { postMessage({ t: 'pong' }); return; }   // the page asks "are you alive?" before replacing this worker
  if (d.t === 'hang') { const end = performance.now() + (d.ms || 0); while (performance.now() < end); return; }   // tests only: freeze this worker on purpose
  if (d.t === 'hint') { startQ = Math.max(0.3, Math.min(1, d.q || 1)); return; }
  if (!M) return;
  if (d.t === 'pick') pick(d.path);
  else if (!running) return;
  else if (d.t === 'throttle') M._es_throttle(d.v);
  else if (d.t === 'starter') M._es_starter(d.v ? 1 : 0);
  else if (d.t === 'ignition') M._es_ignition(d.v ? 1 : 0);
  else if (d.t === 'gear') M._es_gear(d.v);
  else if (d.t === 'clutch') M._es_clutch(d.v);
  else if (d.t === 'dyno') M._es_dyno(d.v ? 1 : 0);
  else if (d.t === 'pause') paused = !!d.v;
  else if (d.t === 'fuelreset') M._es_fuel_reset();
  else if (d.t === 'hold') M._es_dyno_hold(d.v ? 1 : 0, d.rpm || 0);
};
