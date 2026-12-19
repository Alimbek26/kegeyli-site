// Formulas in the questions of the DTM bank (bank.html, dtm.html, student.html). A formula is written between two $ signs in LaTeX, for example
// $\frac{1}{2}$ or $\sqrt{x+1}$, in the question, an option or the solution. Drawn with KaTeX, which this file fetches from jsdelivr only when a formula turns up; until
// it arrives (or when it cannot be fetched) the text is shown as it was typed. Everything else is escaped here: this is the only place where question text becomes HTML.
// A $ counts as a formula only when no space follows the opening sign or comes before the closing one and no digit follows the closing one,
// so "$5 and $10" stays money.
const QM = (() => {
  const E = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const RE = () => /\$(?=\S)((?:[^$\\]|\\.)+?)(?<=\S)\$(?!\d)/g;
  const KV = '0.19.1', CSS = `https://cdn.jsdelivr.net/npm/katex@${KV}/dist/katex.min.css`;
  const has = (s) => RE().test(String(s ?? ''));
  const draw = (K, tex, raw) => { try { return K.renderToString('\\displaystyle ' + tex, { throwOnError: false, output: 'html', strict: false, trust: false, maxExpand: 200 }); } catch { return E(raw); } };
  // KaTeX is fetched only when a formula turns up (most pages never need it); what was shown as typed is redrawn when it arrives
  let wait = null;
  function load() {
    if (wait) return wait;
    if (globalThis.katex || typeof document === 'undefined') return wait = Promise.resolve();
    return wait = new Promise(done => {
      const c = document.createElement('link'); c.rel = 'stylesheet'; c.href = CSS; document.head.appendChild(c);
      const j = document.createElement('script'); j.src = `https://cdn.jsdelivr.net/npm/katex@${KV}/dist/katex.min.js`; j.async = true;
      j.onload = () => { document.querySelectorAll('.qm-w').forEach(x => { x.outerHTML = draw(globalThis.katex, x.dataset.t, x.textContent); }); done(); };
      j.onerror = done; document.head.appendChild(j);
    });
  }
  const ready = (ms = 5000) => Promise.race([load(), new Promise(r => setTimeout(r, ms))]);
  function math(tex, raw) {
    if (globalThis.katex) return draw(globalThis.katex, tex, raw);
    load(); return `<span class="qm-w" data-t="${E(tex)}">${E(raw)}</span>`;
  }
  // o.br: line breaks become <br>; o.pre: a change of the plain text between formulas (before escaping)
  function html(s, o = {}) {
    s = String(s ?? ''); let out = '', last = 0;
    const plain = (x) => { x = E(o.pre ? o.pre(x) : x); return o.br ? x.replace(/\n/g, '<br>') : x; };
    for (const m of s.matchAll(RE())) { out += plain(s.slice(last, m.index)) + math(m[1], m[0]); last = m.index + m[0].length; }
    return out + plain(s.slice(last));
  }
  // how long the text looks on paper, roughly (a formula counts by its letters and digits; a fraction or root never fits four in a row)
  const len = (s) => String(s ?? '').replace(RE(), (m, tex) => /\\(d?frac|sqrt|begin|sum|int|lim)/.test(tex) ? 'x'.repeat(9) : 'x'.repeat(Math.max(2, tex.replace(/\\[a-zA-Z]+|[{}^_\\ ]/g, '').length + 1))).length;
  // the fonts of the formulas, loaded before a booklet is measured
  const fonts = (doc) => Promise.all(['16px KaTeX_Main', 'italic 16px KaTeX_Math', '16px KaTeX_Size1', '16px KaTeX_Size2', '16px KaTeX_AMS'].map(f => doc.fonts.load(f, 'x1=+√').catch(() => {})));
  return { html, has, len, fonts, ready, CSS, E };
})();
if (typeof module !== 'undefined') module.exports = QM;
