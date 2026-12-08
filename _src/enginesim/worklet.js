// Engine simulator sound output (lab/engine/). Runs on the browser's audio thread, so drawing the page can never
// interrupt the sound. The engine worker sends 44.1 kHz pieces straight here through a MessagePort; this keeps a
// small buffer, tells the worker how full it is (so the engine makes exactly as much sound as is played), and fades
// out gently instead of clicking if the buffer ever runs dry.
class EsOut extends AudioWorkletProcessor {
  constructor() {
    super();
    this.buf = new Float32Array(1 << 16); this.r = 0; this.w = 0; this.n = 0;
    this.playing = false; this.last = 0; this.src = null; this.tick = 0;
    this.port.onmessage = e => { if (e.data && e.data.port) { this.src = e.data.port; this.src.onmessage = m => this.push(m.data.f); } };
  }
  push(f) {
    if (!f) return;
    const cap = this.buf.length;
    for (let i = 0; i < f.length; i++) {
      if (this.n >= cap - 1) { this.r = (this.r + 1) & (cap - 1); this.n--; }   // full: drop the oldest sample
      this.buf[this.w] = f[i]; this.w = (this.w + 1) & (cap - 1); this.n++;
    }
  }
  process(inputs, outputs) {
    const o = outputs[0][0], cap = this.buf.length, PRE = 2600; // ~60 ms before (re)starting
    if (!this.playing && this.n >= PRE) this.playing = true;
    for (let i = 0; i < o.length; i++) {
      if (this.playing && this.n > 0) { this.last = this.buf[this.r]; this.r = (this.r + 1) & (cap - 1); this.n--; o[i] = this.last; }
      else { this.playing = false; this.last *= 0.995; o[i] = this.last; }       // ran dry: fade, no click
    }
    if (this.src && ++this.tick % 6 === 0) this.src.postMessage({ b: this.n });   // every ~17 ms
    return true;
  }
}
registerProcessor('es-out', EsOut);
