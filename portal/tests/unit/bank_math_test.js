// Formulas in bank questions (portal/bank-math.js): what counts as a formula, escaping, and the spare road without KaTeX.
// Run: node portal/tests/unit/bank_math_test.js   (with KaTeX: NODE_PATH=/tmp/pdflib/node_modules, after `npm i katex` there)
const assert = require('assert');
const QM = require('../../bank-math.js');
let n = 0; const ok = (c, m) => { n++; assert.ok(c, m); };
// without KaTeX: text as typed, always escaped
ok(QM.html('<b>7</b> < 8 & "x"') === '&lt;b&gt;7&lt;/b&gt; &lt; 8 &amp; &quot;x&quot;', 'plain text is escaped');
ok(QM.html('a\nb', { br: 1 }) === 'a<br>b' && QM.html('a\nb') === 'a\nb', 'line breaks only when asked');
ok(QM.html('$\\frac{1}{2}$ <i>') === '<span class="qm-w" data-t="\\frac{1}{2}">$\\frac{1}{2}$</span> &lt;i&gt;', 'no KaTeX: the formula stays as typed, escaped, marked for later');
ok(QM.html('$<script>"$').indexOf('<script') < 0, 'the mark is escaped too');
// what is a formula
ok(QM.has('$x^2$') && QM.has('find $\\sqrt{16}$.') && QM.has('$a$ and $b$'), 'formulas are found');
ok(!QM.has('$5 and $10') && !QM.has('costs $5') && !QM.has('$ x $') && !QM.has('5$ + 6$7') && !QM.has(''), 'money is not a formula');
ok(QM.has('$a\\$b$'), 'an escaped dollar inside a formula');
ok(QM.html('1 000 so‘m', { pre: (s) => s.replace(/(\d) (?=\d{3})/g, '$1\u00a0') }) === '1\u00a0000 so‘m', 'pre changes plain text');
ok(QM.len('abc') === 3 && QM.len('$\\frac{1}{2}$') >= 7 && QM.len('$x^2$') <= 4 && QM.len('$12$ sm') <= 7, 'lengths for the layout of options');
// with KaTeX (if installed)
let K = null; try { K = require('katex'); } catch {}
if (K) {
  globalThis.katex = K;
  const h = QM.html('<u>x</u> $\\frac{1}{2}$ and $<script>$', { br: 1 });
  ok(h.includes('class="katex"') && h.startsWith('&lt;u&gt;x&lt;/u&gt; ') && !h.includes('<script>'), 'KaTeX draws the formula, the rest is escaped');
  ok(QM.html('$\\href{javascript:alert(1)}{x}$').indexOf('href="javascript') < 0, 'no links from formulas');
  ok(QM.html('$\\badcommand{$').length > 0, 'a broken formula does not throw');
} else console.log('(KaTeX not installed: the drawing part was skipped)');
console.log(`ALL PASSED (${n} checks)`);
