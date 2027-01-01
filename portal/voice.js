// Voice recorder (voice.html, sql/216 vo_desk, files with the purpose "voice"). One sentence, one big button:
// press, read, it stops by itself, listen, save, next sentence. Each recording waits on this device (IndexedDB) until the school's storage has it.
// The sentences are in voice-texts.json (made by _src/voicetexts.py). The sound work is in voice-sound.js.
const $ = (id) => document.getElementById(id);
const TERMS = 1;                                    // raise this when the meaning of the permission form changes
const PLACES = { nokis: 'Nókis qalası', nokisray: 'Nókis rayonı', amudarya: 'Ámiwdárya', beruniy: 'Beruniy', bozataw: 'Bozataw', ellikqala: 'Ellikqala', kegeyli: 'Kegeyli', moynaq: 'Moynaq', qanlikol: 'Qanlıkól', qaraozek: 'Qaraózek', qonirat: 'Qońırat', shimbay: 'Shımbay', shomanay: 'Shomanay', taqiyatas: 'Taqıyatas', taxtakopir: 'Taxtakópir', tortkul: 'Tórtkúl', xojeli: 'Xojeli' };
const GOAL = 3600, ROOM = 5, NOISY = -42;           // seconds; dB
let ME, D = null, TEXTS = [], Q = [], S = 'load', CUR = null, LET = 'kr', NOTE = '', SHOW = 15, SENDING = false, MEM = false;
let mic = null, room = null, roomNoise = -60, ear = null, buf = [], had = 0, pre = [], preN = 0, recent = [], live = [], take = null, endedAt = 0, player = null, playing = '', lock = null;
const pkey = (k) => 'kq-vo-' + k + '-' + ME.profile.id;
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem(pkey(k))) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(pkey(k), JSON.stringify(v)); } catch { /* private mode */ } } };
const fill = (k, o) => Object.entries(o).reduce((s, [a, b]) => s.replace('{' + a + '}', b), t(k));
const clock = (s) => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
const tday = (d) => new Date(d).toLocaleDateString('en-CA', { timeZone: 'Asia/Tashkent' });

/* ---------- the waiting line on this device ---------- */
const box = {
  db: null,
  open() { return new Promise((ok) => { try { const r = indexedDB.open('kq-voice', 1); r.onupgradeneeded = () => r.result.createObjectStore('q', { keyPath: 'key' }); r.onsuccess = () => { box.db = r.result; ok(); }; r.onerror = r.onblocked = () => ok(); } catch { ok(); } }); },
  run(mode, f) { return new Promise((ok, bad) => { const x = box.db.transaction('q', mode), r = f(x.objectStore('q')); x.oncomplete = () => ok(r.result); x.onerror = x.onabort = () => bad(x.error); }); },
  async all() { return box.db ? (await box.run('readonly', s => s.getAll())).filter(x => x.who === ME.profile.id) : []; },
  async put(x) { if (box.db) { try { return await box.run('readwrite', s => s.put(x)); } catch { /* full or blocked */ } } MEM = true; },
  async del(k) { if (box.db) await box.run('readwrite', s => s.delete(k)).catch(() => {}); }
};
async function desk(action, req) {
  const { data, error } = await sb.rpc('vo_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data?.ok) throw Object.assign(new Error(data?.error || 'x'), { why: data?.error });
  return data;
}
// One after another; whatever fails stays in the line and is tried again (internet is back, every 30 seconds, next visit)
async function send() {
  if (SENDING || !Q.length || navigator.onLine === false) return drawWait();
  SENDING = true; drawWait();
  const work = async () => {
    for (const x of [...Q]) {
      if (!Q.includes(x)) continue;
      try {
        if (!x.file) { const f = await r2Upload(new File([x.wav], 'voice.wav', { type: 'audio/wav' }), { purpose: 'voice' }); x.file = f.id; await box.put(x); }
        const d = await desk('save', { file: x.file, text: x.text, words: x.words, letters: x.letters, sec: x.sec, rate: x.rate, sound: x.sound, at: x.at });
        Object.assign(D, { n: d.n, sec: d.sec, today: d.today, points: d.points }); D.clips.unshift({ id: d.id, text: x.text, words: x.words, file: x.file, sec: x.sec, warn: x.sound.warn, at: x.at });
      } catch (e) {
        if (e.why === 'twice') filesApi({ action: 'delete', id: x.file }).catch(() => {});       // read on another device already
        else if (e.why === 'data') { filesApi({ action: 'delete', id: x.file }).catch(() => {}); toast(t('vo_e_bad'), 'err'); }
        else { if (e.why === 'file') { x.file = null; await box.put(x); } break; }
      }
      Q = Q.filter(y => y !== x); await box.del(x.key); drawWait(); drawStats(); drawList();
    }
  };
  // two open tabs must not send the same recording
  try { if (navigator.locks) await navigator.locks.request('kq-voice', { ifAvailable: true }, async (l) => { if (l) await work(); }); else await work(); } finally { SENDING = false; drawWait(); drawStats(); drawList(); }
}

/* ---------- which sentence is next ---------- */
function next() {
  const done = new Set([...D.clips.map(c => c.text), ...Q.map(x => x.text)]), skip = store.get('skip', []), left = TEXTS.filter(x => !done.has(x[0]));
  let n = left.find(x => !skip.includes(x[0]) && x !== CUR);
  if (!n && left.length) { store.set('skip', []); n = left.find(x => x !== CUR) || left[0]; }    // the skipped ones come back at the end
  CUR = n || null; take = null; NOTE = ''; go(CUR ? 'ready' : 'done');
}

/* ---------- microphone ---------- */
async function openMic() {
  mic?.close(); mic = new VSound.Mic();
  try { await mic.open(onSound, micGone); } catch (e) {
    mic = null; console.error(e);
    NOTE = e.name === 'NotFoundError' ? t('vo_m_none') : e.name === 'OldBrowser' ? t('vo_m_old') : e.name === 'NotAllowedError' ? t('vo_m_no') + '. ' + t('vo_m_no_p') : niceError(e);
    return false;
  }
  try { lock = await navigator.wakeLock?.request('screen'); } catch { /* the screen may go dark */ }
  return true;
}
function closeMic() { mic?.close(); mic = null; lock?.release?.().catch(() => {}); lock = null; }
function micGone() { if (!mic) return; closeMic(); if (['rec', 'ready', 'room'].includes(S)) { ear = null; NOTE = t('vo_m_gone'); go(S === 'room' ? 'check' : 'ready'); } }
function onSound(a) {
  if (S === 'room') {
    room.push(a); const s = room.frames.length * VSound.FRAME; drawRoom(Math.min(1, s / ROOM)); push(a);
    if (s >= ROOM) roomDone();
    return;
  }
  if (S === 'rec') {
    buf.push(a); had += a.length; push(a); const st = ear.push(a);
    if (st === 'end' || st === 'silent' || st === 'long') stop(st === 'long');
    return;
  }
  // between recordings: keep the last 0.3 s (so the first sound is never cut off) and follow the sound of the room
  pre.push(a); preN += a.length; while (preN - pre[0].length > mic.rate * .3) preN -= pre.shift().length;
  let q = 0; for (const v of a) q += v * v; recent.push(VSound.db(Math.sqrt(q / a.length))); if (recent.length > 130) recent.shift();
}
function push(a) { let m = 0; for (const v of a) { const x = Math.abs(v); if (x > m) m = x; } live.push(m); if (live.length > 400) live.shift(); drawWave(); }
function roomDone() {
  const f = room.frames.slice(10), top = Math.max(...room.frames.map(x => x[1])); roomNoise = VSound.median(f.map(x => x[0])); live = []; pre = []; preN = 0; recent = [];
  if (top < 2e-5) { closeMic(); NOTE = t('vo_r_dead'); return go('check'); }
  if (roomNoise > NOISY) { NOTE = ''; return go('noisy'); }
  next();
}
async function startRoom() { NOTE = ''; $('main').disabled = true; if (!await openMic()) return go('check'); room = new VSound.Ear(mic.rate); live = []; go('room'); }
async function record() {
  if (!CUR) return;
  stopPlay();
  if (!mic) { $('main').disabled = true; if (!await openMic()) return go('ready'); pre = []; preN = 0; recent = []; }
  const low = [...recent].sort((a, b) => a - b)[Math.floor(recent.length / 5)] ?? roomNoise;
  ear = new VSound.Ear(mic.rate, { noise: Math.min(roomNoise + 12, Math.max(roomNoise, low)) });
  buf = [...pre]; had = preN; ear.pre = preN; live = []; NOTE = ''; take = null; go('rec');
}
function stop(full) {
  if (S !== 'rec') return;
  const all = new Float32Array(had); let p = 0; for (const a of buf) { all.set(a, p); p += a.length; }
  const r = VSound.finish(all, ear, { pre: ear.pre, chars: CUR[1].length, full }); buf = []; had = 0; pre = []; preN = 0; recent = []; endedAt = Date.now();
  if (!r.pcm) { NOTE = t('vo_w_silent'); return go('ready'); }
  const at = new Date().toISOString();
  take = { ...r, at, rate: mic.rate, wav: VSound.wav(r.pcm, mic.rate, { INAM: CUR[0], IART: D.signed.name, ICMT: CUR[1], ICRD: tday(at), ISRC: 'alem24.uz/' + CUR[3] }) };
  go('review');
}
async function save() {
  if (!take) return;
  const x = { key: CUR[0] + '-' + Date.now(), who: ME.profile.id, text: CUR[0], words: CUR[1], letters: LET, wav: take.wav, sec: take.sec, rate: take.rate, sound: take.sound, at: take.at, file: null };
  stopPlay(); take = null; Q.push(x); const put = box.put(x); next(); drawStats(); drawList(); await put; send();
}
function skip() { if (S === 'rec') { ear = null; buf = []; had = 0; } stopPlay(); store.set('skip', [...store.get('skip', []), CUR[0]].slice(-2000)); next(); }

/* ---------- listening ---------- */
function stopPlay() { if (player) { player.pause(); if (player.src.startsWith('blob:')) URL.revokeObjectURL(player.src); player = null; } playing = ''; drawPlay(); }
async function play(key, src) {
  if (playing === key) return stopPlay();
  stopPlay(); const a = player = new Audio(); playing = key; drawPlay();
  a.onended = () => { if (player === a) { stopPlay(); if (key === 'hear') { HEARD = D.hear?.id; drawHear(); } } }; a.ontimeupdate = () => { if (key === 'take') drawWave(a.currentTime / (a.duration || 1)); };
  try { const u = await src(); if (player !== a) return; a.src = u; await a.play(); } catch (e) { if (player === a) { stopPlay(); toast(niceError(e), 'err'); } }
}
function drawPlay() {
  document.querySelectorAll('[data-play]').forEach(b => { const on = b.dataset.play === playing; b.innerHTML = icon(on ? 'pause' : 'play', 18) + (b.dataset.play === 'take' ? `<span>${esc(t(on ? 'vo_pause' : 'vo_listen'))}</span>` : ''); b.setAttribute('aria-label', t(on ? 'vo_pause' : 'vo_listen')); });
  if (S === 'review' && !playing) drawWave(1);
}

/* ---------- the screen ---------- */
function go(s) { S = s; draw(); }
const sentence = () => esc(CUR ? CUR[LET === 'kr' ? 2 : 1] : '');
function draw() {
  const b = (id, cls, ic, label) => `<button type="button" class="vo-side ${cls}" id="${id}">${ic ? icon(ic, 20) : ''}<span>${esc(t(label))}</span></button>`;
  const bad = take?.warn?.length, redo = bad && take.warn.some(w => ['loud', 'low', 'cut', 'fast'].includes(w));
  const say = { check: t('vo_r_p'), room: t('vo_r_now'), noisy: t('vo_r_bad_p'), ready: t('vo_hint'), rec: t('vo_read') }[S];
  const main = { check: ['mic', 'vo_r_go'], room: ['mic', 'vo_r_now'], noisy: ['mic', 'vo_r_again'], ready: ['mic', mic ? 'vo_rec' : 'vo_go'], rec: ['stop', 'vo_stop'], review: redo ? ['redo', 'vo_again'] : ['check', 'vo_save'] }[S];
  const text = S === 'done' ? t('vo_done') : S === 'check' || S === 'room' ? t('vo_r_h') : S === 'noisy' ? t('vo_r_bad') : '';
  const msg = S === 'review' ? (bad ? take.warn.map(w => t('vo_w_' + w)).join(' ') : t('vo_good')) : NOTE || say || '';
  const st = $('stage'); st.dataset.s = S; st.dataset.warn = S === 'review' ? (bad ? 1 : 0) : NOTE ? 1 : '';
  st.innerHTML = `<div class="vo-text${text ? ' own' : ''}"${text ? '' : ' lang="kaa"'}><p class="${!text && CUR?.[1].length > 85 ? 'long' : ''}">${text ? esc(text) : sentence()}</p></div>
    <canvas class="vo-wave" id="wave" aria-hidden="true"></canvas>
    <p class="vo-msg" id="msg" role="status">${S === 'review' ? icon(bad ? 'alert' : 'check', 18) : ''}<span>${esc(msg)}</span></p>
    ${main ? `<div class="vo-ctl">
      <div>${S === 'review' ? (redo ? b('bSave', '', 'check', 'vo_save') : b('bAgain', '', 'redo', 'vo_again')) : S === 'noisy' ? b('bAny', '', '', 'vo_r_any') : ''}</div>
      <div class="vo-mid"><button type="button" class="vo-main" id="main" aria-label="${esc(t(main[1]))}"${S === 'room' ? ' disabled' : ''}><svg class="vo-ring" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="47" pathLength="100" id="ring"/></svg>${icon(main[0], 38)}</button><span>${esc(t(main[1]))}</span></div>
      <div>${S === 'review' ? `<button type="button" class="vo-side" data-play="take"></button>` : S === 'ready' || S === 'rec' ? b('bSkip', '', 'arrowRight', 'vo_skip') : ''}</div></div>
      <p class="vo-keys">${S === 'ready' || S === 'rec' || S === 'review' ? esc(t('vo_keys')) : ''}</p>` : ''}`;
  drawPlay(); drawWave(1);
  const m = $('main'); if (m && !document.querySelector('dialog[open]')) m.focus({ preventScroll: true });
  if (m) m.onclick = press;
  const on = (id, f) => { const e = $(id); if (e) e.onclick = f; };
  on('bSave', save); on('bAgain', record); on('bSkip', skip); on('bAny', next);
  const p = st.querySelector('[data-play]'); if (p) p.onclick = () => play('take', async () => URL.createObjectURL(new Blob([take.wav], { type: 'audio/wav' })));
}
// The big button always does the sensible next thing; the space bar presses it
function press() {
  if (S === 'check' || S === 'noisy') return startRoom();
  if (S === 'ready') return record();
  if (S === 'rec') return stop(false);
  if (S === 'review' && Date.now() - endedAt > 500) return $('bSave') ? record() : save();   // a late "stop" must not save
}
document.addEventListener('keydown', (e) => {
  if (e.code !== 'Space' || e.repeat || e.ctrlKey || e.metaKey || document.querySelector('dialog[open]')) return;
  const a = document.activeElement; if (a && a.id !== 'main' && a.closest('input,textarea,select,button,a,summary,[contenteditable]')) return;
  const m = $('main'); if (m && !m.disabled) { e.preventDefault(); press(); }
});
document.addEventListener('keyup', (e) => { if (e.code === 'Space' && document.activeElement?.id === 'main') e.preventDefault(); });
function drawRoom(p) { const r = $('ring'); if (r) r.style.strokeDashoffset = 100 - p * 100; const m = $('msg'); if (m) m.lastElementChild.textContent = t('vo_r_now') + ' · ' + Math.max(1, Math.ceil(ROOM * (1 - p))); }
// live: bars that run to the left while the person speaks; after that the whole recording, the played part in colour
function drawWave(part = 1) {
  const c = $('wave'); if (!c) return;
  const w = c.clientWidth, h = c.clientHeight, k = Math.min(3, devicePixelRatio || 1); if (c.width !== Math.round(w * k)) { c.width = Math.round(w * k); c.height = Math.round(h * k); }
  const g = c.getContext('2d'), cs = getComputedStyle(c), step = 5, n = Math.floor(w / step); g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h);
  let v;
  if (S === 'review' && take) { const q = take.pcm, s = q.length / n; v = Array.from({ length: n }, (_, i) => { let m = 0; for (let j = Math.floor(i * s); j < (i + 1) * s; j += 3) { const x = Math.abs(q[j] || 0); if (x > m) m = x; } return m; }); }
  else { v = S === 'rec' || S === 'room' ? live.slice(-n) : []; v = [...Array(n - v.length).fill(0), ...v]; part = 1; }
  v.forEach((x, i) => { const y = Math.max(3, Math.min(1, Math.sqrt(x) * 1.15) * h); g.fillStyle = x && i / n <= part ? cs.color : cs.borderTopColor; g.beginPath(); g.roundRect ? g.roundRect(i * step + 1, (h - y) / 2, 3, y, 1.5) : g.rect(i * step + 1, (h - y) / 2, 3, y); g.fill(); });
  const m = $('main'); if (m && S === 'rec') m.style.setProperty('--lv', Math.min(1, Math.sqrt(live[live.length - 1] || 0) * 1.3).toFixed(2));
}
function drawStats() {
  const q = Q.reduce((s, x) => s + x.sec, 0), now = tday(Date.now()), all = +D.sec + q, today = +D.today + Q.filter(x => tday(x.at) === now).reduce((s, x) => s + x.sec, 0), hours = Math.floor(all / GOAL) + 1, pc = Math.min(100, all / (hours * GOAL) * 100);
  const pts = +D.points + Q.reduce((s, x) => s + (x.sound.warn.length ? 0 : 2), 0);
  $('stats').innerHTML = `<div class="vo-bar" role="progressbar" aria-valuemin="0" aria-valuemax="${hours * 60}" aria-valuenow="${Math.floor(all / 60)}" aria-label="${esc(t('vo_all'))}"><i style="width:${pc.toFixed(2)}%"></i></div>
    <p><span>${esc(t('vo_today'))} <b>${clock(today)}</b></span><span>${esc(t('vo_all'))} <b>${clock(all)}</b> · ${esc(fill('vo_n', { n: +D.n + Q.length }))}</span><span title="${esc(t('vo_pts_h'))}">${esc(t('vo_pts'))} <b>${pts}</b></span><span class="vo-goal">${esc(hours === 1 ? t('vo_goal') : fill('vo_goal_n', { n: hours }))}</span></p>`;
}
function drawWait() {
  const w = $('wait'); if (!w) return;
  w.hidden = !Q.length && !MEM; const off = navigator.onLine === false || !SENDING;
  w.innerHTML = (Q.length ? icon(off ? 'cloud' : 'upload', 18) + `<span>${esc(fill(SENDING ? 'vo_sending' : 'vo_wait', { n: Q.length }))}</span>` + (SENDING ? '' : `<button type="button" class="btn ghost sm" id="bSend">${esc(t('vo_wait_go'))}</button>`) : '') + (MEM ? `<span class="vo-mem">${esc(t('vo_mem'))}</span>` : '');
  const b = $('bSend'); if (b) b.onclick = send;
}
function drawList() {
  const by = Object.fromEntries(TEXTS.map(x => [x[0], x[2]])), words = (c) => esc(LET === 'kr' ? by[c.text] || c.words : c.words), l = D.clips.slice(0, SHOW);
  $('list').innerHTML = `<h2>${esc(t('vo_list'))}</h2>` + (D.clips.length ? `<ul>${l.map(c => `<li><button type="button" class="vo-ib" data-play="c${+c.id}"></button><p lang="kaa">${words(c)}<small>${clock(+c.sec)} · ${esc(fmtDate(c.at))}${c.warn?.length ? ' · <i>' + c.warn.map(w => esc(t('vo_w_' + w))).join(' ') + '</i>' : ''}${c.said < 0 ? ' · <i>' + esc(t('vo_said_no')) + '</i>' : ''}</small></p><button type="button" class="vo-ib del" data-del="${+c.id}" aria-label="${esc(t('vo_del'))}">${icon('trash', 18)}</button></li>`).join('')}</ul>${D.clips.length > SHOW ? `<button type="button" class="btn ghost sm" id="bMore">${esc(t('vo_more'))}</button>` : ''}` : `<p class="vo-none">${esc(t('vo_none'))}</p>`)
    + `<p class="vo-signed">${esc(fill('vo_signed', { d: fmtDate(D.signed.at) }))} <button type="button" id="bForm">${esc(t('vo_signed_ch'))}</button></p>`;
  const find = (id) => D.clips.find(c => String(c.id) === id);
  $('list').querySelectorAll('[data-play]').forEach(b => { b.onclick = () => { if (S === 'rec' || S === 'room') return; const c = find(b.dataset.play.slice(1)); play(b.dataset.play, async () => (await filesApi({ action: 'sign-download', id: c.file })).url); }; });
  $('list').querySelectorAll('[data-del]').forEach(b => { b.onclick = async () => {
    if (S === 'rec' || !await ask(t('vo_del_q'), { danger: true, ok: t('vo_del') })) return;
    try { stopPlay(); const c = find(b.dataset.del), d = await desk('delete', { id: c.id }); await filesApi({ action: 'delete', id: d.file }).catch(() => {}); D.clips = D.clips.filter(x => x !== c); D.n--; D.sec -= c.sec; D.points = Math.max(0, D.points - (c.warn?.length || c.said < 0 ? 0 : 2)); if (tday(c.at) === tday(Date.now())) D.today -= c.sec; drawStats(); drawList(); toast(t('vo_deleted')); if (S === 'done') next(); } catch (e) { toast(niceError(e), 'err'); }
  }; });
  const m = $('bMore'); if (m) m.onclick = () => { SHOW += 50; drawList(); };
  $('bForm').onclick = () => { if (S === 'rec' || S === 'room') return; stopPlay(); closeMic(); form(); };
  drawPlay();
}

// Somebody else's recording: the answers open only after it was heard to the end
let HEARD = 0;
function drawHear() {
  const h = D.hear, e = $('hear'); if (!e) return; e.hidden = !h; if (!h) { e.innerHTML = ''; return; }
  const x = TEXTS.find(y => y[0] === h.text), off = HEARD === h.id ? '' : ' disabled';
  e.innerHTML = `<h2>${esc(t('vo_h_h'))}</h2><p class="vo-h-p">${esc(t('vo_h_p'))} ${esc(fill('vo_h_n', { n: +D.hear_n }))}</p><div class="vo-h-row"><button type="button" class="vo-ib" data-play="hear"></button><p lang="kaa">${esc(LET === 'kr' && x ? x[2] : h.words)}</p></div>
    <div class="vo-h-b"><button type="button" class="btn ghost" id="hNo"${off}>${icon('x', 18)} ${esc(t('vo_h_no'))}</button><button type="button" class="btn ghost" id="hYes"${off}>${icon('check', 18)} ${esc(t('vo_h_yes'))}</button></div>`;
  e.querySelector('[data-play]').onclick = () => { if (S !== 'rec' && S !== 'room') play('hear', async () => (await filesApi({ action: 'sign-download', id: h.file })).url); };
  const say = (good) => async () => { $('hNo').disabled = $('hYes').disabled = true; try { const d = await desk('check', { id: h.id, good }); Object.assign(D, { hear: d.hear, hear_n: d.hear_n, points: d.points }); drawStats(); } catch (x) { if (x.why !== 'found') toast(niceError(x), 'err'); const d = await desk('home').catch(() => null); if (d) { D.hear = d.hear; D.hear_n = d.hear_n; } } drawHear(); };
  $('hNo').onclick = say(false); $('hYes').onclick = say(true); drawPlay();
}
function drawHelp() {
  const e = $('help'), l = D.helpers || []; e.hidden = !l.length;
  e.innerHTML = l.length ? `<h2>${esc(t('vo_help_h'))}</h2><p class="vo-h-p">${esc(t('vo_pts_h'))}</p><ol>${l.map(h => `<li><span>${esc(h.name)}</span><small>${esc(fill('vo_n', { n: +h.n }))}</small><b>${+h.points}</b></li>`).join('')}</ol>` : '';
}

/* ---------- the permission form (signed once) ---------- */
function form() {
  const s = D.signed || {}, r = (v, a, b) => `<label class="vo-opt"><input type="radio" name="use" value="${v}"${s.use === v ? ' checked' : ''}><span><b>${esc(t(a))}</b><small>${esc(t(b))}</small></span></label>`;
  $('view').innerHTML = `<form class="card vo-form" id="fm" novalidate><div class="vo-f-ic">${icon('mic', 30)}</div><h1>${esc(t('vo_f_h'))}</h1><p>${esc(t('vo_f_p'))}</p><p>${esc(t('vo_f_p2'))}</p>
    <label class="vo-lb" for="fN">${esc(t('vo_f_name'))}</label><input id="fN" maxlength="120" autocomplete="name" value="${esc(s.name || D.name || '')}">
    <div class="vo-two"><div><label class="vo-lb" for="fA">${esc(t('vo_f_age'))}</label><input id="fA" inputmode="numeric" maxlength="3" value="${esc(s.age || '')}"></div>
    <fieldset><legend class="vo-lb">${esc(t('vo_f_sex'))}</legend><div class="vo-sex">${[['m', 'vo_f_m'], ['f', 'vo_f_f']].map(([v, k]) => `<label class="vo-opt"><input type="radio" name="sex" value="${v}"${s.sex === v ? ' checked' : ''}><b>${esc(t(k))}</b></label>`).join('')}</div></fieldset></div>
    <label class="vo-lb" for="fP">${esc(t('vo_f_place'))}</label><select id="fP"><option value="">${esc(t('vo_f_pick'))}</option>${Object.entries({ ...PLACES, other: t('vo_f_other') }).map(([k, v]) => `<option value="${k}"${s.place === k ? ' selected' : ''}>${esc(v)}</option>`).join('')}</select>
    <fieldset><legend class="vo-lb">${esc(t('vo_f_use'))}</legend>${r('free', 'vo_f_free', 'vo_f_free_h')}${r('sell', 'vo_f_sell', 'vo_f_sell_h')}</fieldset>
    <label class="vo-ok"><input type="checkbox" id="fOk"${s.at ? ' checked' : ''}><span>${esc(t('vo_f_ok'))}</span></label><label class="vo-ok"><input type="checkbox" id="fS"${s.show ? ' checked' : ''}><span>${esc(t('vo_f_show'))}</span></label><p class="vo-err" id="fE" role="alert" hidden>${esc(t('vo_f_miss'))}</p>
    <div class="vo-f-b"><button class="btn" id="fGo">${esc(t('vo_f_go'))}</button>${s.at ? `<button type="button" class="btn ghost" id="fBack">${esc(t('cancel'))}</button>` : ''}</div></form>`;
  const back = $('fBack'); if (back) back.onclick = desktop;
  $('fm').onsubmit = async (e) => {
    e.preventDefault(); const name = $('fN').value.trim().replace(/\s+/g, ' '), use = $('fm').use.value, sex = $('fm').sex.value, place = $('fP').value, age = $('fA').value.trim(), young = /^\d{1,2}$/.test(age) && +age < 18, miss = name.length < 5 || !use || !sex || !place || !/^\d{2,3}$/.test(age) || +age > 110 || young || !$('fOk').checked;
    $('fE').textContent = t(young ? 'vo_f_18' : 'vo_f_miss'); $('fE').hidden = !miss; if (miss) return;
    $('fGo').disabled = true;
    try { D = await desk('agree', { name, age: +age, sex, place, use, show: $('fS').checked, terms: TERMS }); desktop(); } catch (x) { $('fGo').disabled = false; toast(niceError(x), 'err'); }
  };
}
function desktop() {
  $('view').innerHTML = `<div class="vo-top"><div><h1>${esc(t('vo_title'))}</h1><p>${esc(t('vo_sub'))}</p></div>
    <div class="vo-let" role="group" aria-label="${esc(t('vo_letters'))}"><button type="button" data-l="kr">Кирилл</button><button type="button" data-l="la">Latın</button></div></div>
    <section class="card vo-stage" id="stage"></section><div class="vo-wait" id="wait" hidden></div><section class="vo-stats" id="stats"></section><section class="card vo-hear" id="hear" hidden></section><section class="card vo-list" id="list"></section><section class="card vo-help" id="help" hidden></section>`;
  const lets = () => document.querySelectorAll('[data-l]').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === LET)); lets();
  document.querySelectorAll('[data-l]').forEach(b => { b.onclick = () => { LET = b.dataset.l; store.set('let', LET); lets(); drawList(); drawHear(); const p = $('stage').querySelector('[lang=kaa] p'); if (p) p.innerHTML = sentence(); $('main')?.focus({ preventScroll: true }); }; });
  drawStats(); drawList(); drawWait(); drawHear(); drawHelp(); CUR = null; take = null; NOTE = ''; go('check');
}

ICONS.stop ||= '<rect x="6" y="6" width="12" height="12" rx="2.5" fill="currentColor"/>';
ICONS.pause ||= '<path d="M8 5v14M16 5v14"/>';
ICONS.redo ||= '<path d="M3.5 12a8.5 8.5 0 1 0 2.8-6.3M3.5 3.5v5h5"/>';
(async () => {
  ME = await getMe(); if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  if (!requireFeature('voice')) return;
  fillUser(ME.profile, ME.user); $('nav').innerHTML = navHtml('vo_title', ME.profile);
  LET = store.get('let', 'kr') === 'la' ? 'la' : 'kr';
  const no = (k) => { $('view').innerHTML = `<div class="card">${emptyState(t(k), 'mic')}</div>`; };
  try {
    const [d, x] = await Promise.all([desk('home'), fetch('voice-texts.json?v=20270102vo').then(r => { if (!r.ok) throw new Error('texts'); return r.json(); }), box.open()]);
    D = d; TEXTS = x.items;
  } catch (e) { return no(e.why === 'rights' ? 'vo_e_rights' : e.code === 'PGRST202' ? 'vo_e_setup' : 'something_wrong'); }
  MEM = !box.db; Q = await box.all().catch(() => []);
  D.agreed ? desktop() : form();
  send(); addEventListener('online', send); addEventListener('offline', drawWait); setInterval(send, 30000);
  document.addEventListener('visibilitychange', () => { if (document.hidden && mic) micGone(); });
  addEventListener('beforeunload', (e) => { if (S === 'review' || (MEM && Q.length)) e.preventDefault(); }); addEventListener('pagehide', closeMic);
  addEventListener('resize', () => drawWave(1));
})();
