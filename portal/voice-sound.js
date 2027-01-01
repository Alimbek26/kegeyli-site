// Sound part of the voice recorder (voice.html): the microphone, "when does the person speak", the checks and the WAV file.
// The microphone is taken as it is: no echo or noise "improvement" and no automatic loudness, because they change a voice.
// VSound has no page and no words in it, so tests/unit/voice-sound.test.mjs can run its sums with numbers.
const VSound = (() => {
  const FRAME = .05;                                   // one loudness number for every 50 ms
  const db = (x) => (x > 1e-5 ? 20 * Math.log10(x) : -100);
  const median = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[s.length >> 1] : -100; };
  const WORKLET = 'class T extends AudioWorkletProcessor{constructor(){super();this.b=new Float32Array(1024);this.n=0}process(i){const c=i[0];if(c&&c[0]){for(let k=0;k<c[0].length;k++){this.b[this.n++]=c[0][k];if(this.n===1024){this.port.postMessage(this.b.slice());this.n=0}}}return true}}registerProcessor("vo-tap",T)';

  // Listens to a stream of samples and decides: has the person started, is he quiet again? Used live and in tests.
  class Ear {
    constructor(rate, o = {}) {
      this.rate = rate; this.noise = o.noise ?? -60; this.quiet = o.quiet ?? 1.3; this.wait = o.wait ?? 8; this.max = o.max ?? 30;
      this.size = Math.round(rate * FRAME); this.sum = 0; this.peak = 0; this.n = 0; this.frames = []; this.run = 0; this.first = -1; this.last = -1;
    }
    // the voice must stand clearly above the sound of the room
    get line() { return Math.min(-26, Math.max(-60, this.noise + 9)); }
    push(a) {
      for (let i = 0; i < a.length; i++) {
        const v = Math.abs(a[i]); this.sum += v * v; if (v > this.peak) this.peak = v;
        if (++this.n === this.size) { this.frame(db(Math.sqrt(this.sum / this.n)), this.peak); this.sum = this.peak = this.n = 0; }
      }
      return this.state();
    }
    frame(d, peak) {
      const k = this.frames.length; this.frames.push([d, peak]);
      if (d > this.line) { this.run++; if (this.run >= 3) { if (this.first < 0) this.first = k - 2; this.last = k; } } else this.run = 0;   // three loud frames = speech, one knock is not
    }
    state() {
      const t = this.frames.length * FRAME;
      if (this.first < 0) return t >= this.wait ? 'silent' : 'wait';
      if (t >= this.max) return 'long';
      return t - (this.last + 1) * FRAME >= this.quiet ? 'end' : 'speak';
    }
  }

  // Cuts the quiet at both ends (0.25 s before and 0.35 s after the voice stay) and says what is wrong with the recording.
  function finish(all, ear, { pre = 0, chars = 0, full = false } = {}) {
    const r = ear.rate, F = ear.size;
    if (ear.first < 0) return { warn: ['silent'], pcm: null };
    const a = Math.max(0, pre + ear.first * F - Math.round(.25 * r)), b = Math.min(all.length, pre + (ear.last + 1) * F + Math.round(.35 * r));
    const pcm = all.slice(a, b), said = ear.frames.slice(ear.first, ear.last + 1).filter(f => f[0] > ear.line);
    let top = 0, hit = 0; for (let i = 0; i < pcm.length; i++) { const v = Math.abs(pcm[i]); if (v > top) top = v; if (v >= .985) hit++; }
    const level = db(Math.sqrt(said.reduce((s, f) => s + 10 ** (f[0] / 10), 0) / said.length)), speech = (ear.last - ear.first + 1) * FRAME, warn = [];
    if (hit >= 4) warn.push('loud');
    else if (level < -42 && level - ear.noise < 30) warn.push('low');   // a microphone that gives a low but clean sound is fine: it is made louder below
    if (level - ear.noise < 18) warn.push('noise');
    if (full || ear.frames.length - ear.last <= 3 || (pre === 0 && ear.first === 0)) warn.push('cut');
    if (chars && chars / speech > 24) warn.push('fast');                       // too short for these words: something was left out
    if (chars && chars / speech < 5.5) warn.push('slow');
    // Every file gets the same loudness: one plain multiplication (the voice itself does not change), before the sound is rounded to 16 bits
    const gain = Math.max(0, Math.min(36, -20 - level, -2 - db(top))), m = 10 ** (gain / 20);
    if (gain) for (let i = 0; i < pcm.length; i++) pcm[i] *= m;
    return { pcm, warn, sec: Math.round(pcm.length / r * 100) / 100, sound: { top: +db(top).toFixed(1), level: +level.toFixed(1), noise: +ear.noise.toFixed(1), gain: +gain.toFixed(1), warn } };
  }

  // 16-bit mono WAV. The sentence, its number in the list, the reader and the day are written into the file too (INFO chunk, UTF-8).
  function wav(pcm, rate, info = {}) {
    const enc = new TextEncoder(), tags = Object.entries(info).filter(([, v]) => v).map(([k, v]) => { const t = enc.encode(v + '\0'); return [k, t, t.length + (t.length & 1)]; });
    const list = tags.length ? 4 + tags.reduce((s, t) => s + 8 + t[2], 0) : 0, data = pcm.length * 2, size = 44 + data + (list ? 8 + list : 0);
    const v = new DataView(new ArrayBuffer(size)); let p = 0;
    const s = (x) => { for (const c of x) v.setUint8(p++, c.charCodeAt(0)); }, u4 = (x) => { v.setUint32(p, x, true); p += 4; }, u2 = (x) => { v.setUint16(p, x, true); p += 2; };
    s('RIFF'); u4(size - 8); s('WAVEfmt '); u4(16); u2(1); u2(1); u4(rate); u4(rate * 2); u2(2); u2(16);
    if (list) { s('LIST'); u4(list); s('INFO'); for (const [k, t, n] of tags) { s(k); u4(t.length); new Uint8Array(v.buffer, p, t.length).set(t); p += n; } }
    s('data'); u4(data);
    for (let i = 0; i < pcm.length; i++) { const x = Math.max(-1, Math.min(1, pcm[i])); v.setInt16(p, Math.round(x < 0 ? x * 32768 : x * 32767), true); p += 2; }
    return v.buffer;
  }

  // The open microphone: on(samples) is called about 45 times a second
  class Mic {
    async open(on, gone) {
      if (!navigator.mediaDevices?.getUserMedia || !window.AudioWorkletNode) throw Object.assign(new Error('old'), { name: 'OldBrowser' });
      const C = window.AudioContext; this.ctx = new C({ latencyHint: 'interactive' }); const woke = this.ctx.resume();   // must start inside the press (iPhone)
      try {
        this.stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
        await woke; this.rate = this.ctx.sampleRate;
        const url = URL.createObjectURL(new Blob([WORKLET], { type: 'text/javascript' }));
        try { await this.ctx.audioWorklet.addModule(url); } finally { URL.revokeObjectURL(url); }
        const src = this.ctx.createMediaStreamSource(this.stream), tap = new AudioWorkletNode(this.ctx, 'vo-tap', { numberOfInputs: 1, numberOfOutputs: 1, channelCount: 1, channelCountMode: 'explicit' }), off = this.ctx.createGain();
        off.gain.value = 0; src.connect(tap); tap.connect(off); off.connect(this.ctx.destination);   // silent way out: some browsers run only what reaches the speaker
        tap.port.onmessage = (e) => on(e.data);
        this.stream.getAudioTracks()[0].onended = () => gone?.(); this.keep = [src, tap, off];
        this.ctx.onstatechange = () => { if (this.ctx && this.ctx.state !== 'running') gone?.(); };   // a phone call, Siri
      } catch (e) { this.close(); throw e; }
    }
    close() { const c = this.ctx; this.ctx = null; if (c) { c.onstatechange = null; c.close().catch(() => {}); } this.stream?.getTracks().forEach(t => { t.onended = null; t.stop(); }); this.stream = null; }
  }
  return { Ear, finish, wav, Mic, db, median, FRAME };
})();
if (typeof module !== 'undefined') module.exports = VSound;
