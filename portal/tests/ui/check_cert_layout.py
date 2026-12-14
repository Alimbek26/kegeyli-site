"""Certificate designs (_src/certs/cert.js + cert.css) in headless Chrome: layout guard.
Why: in Dec 2026 the portal stylesheet's own `.mt` rule pushed the certificate's small security line into the logos.
Checks, for every design x 4 languages x 1/2/3 signatures:
  1. the certificate is laid out the same with and without portal/style.css (no style leaking in);
  2. the small security line does not touch the logo, sash, rosette, medal, wreath, badge or corner ornaments;
  3. the stamp guide does not cross the signer's name; nothing is wider than the Modern design's side panel.
Usage: python3 portal/tests/ui/check_cert_layout.py"""
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()

def page(portal):
    return ('<!doctype html><meta charset="utf-8"><style>' + (rd('portal/style.css') if portal else '') + '</style><style>body{margin:0}' +
            rd('_src/certs/cert.css') + (rd('_src/certs/desk.css') if portal else '') + '</style><div id="r"></div><script>' +
            rd('_src/certs/qr.js') + '</script><script>' + rd('_src/certs/cert.js') + '</script>')

JS = r"""
() => { const mm = 96 / 25.4, geo = {}, bad = [];
  const box = x => { const b = x.getBoundingClientRect(); return {l: b.left, t: b.top, r: b.right, b: b.bottom}; };
  const hit = (a, b, pad) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > pad && Math.min(a.b, b.b) - Math.max(a.t, b.t) > pad;
  CERT.setLogo('data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==');
  CERT.DESIGNS.forEach(ds => ['kaa', 'en', 'uz', 'ru'].forEach(L => [1, 2, 3].forEach(sg => {
    const k = ds.id + '/' + L + '/' + sg;
    const el = CERT.render({tpl: ds.id, lang: L, type: 'Achievement', name: 'Aruwxan Seytova', cls: '11A', reason: 'for testing the layout',
      date: '2026-12-14', signers: sg, tName: 'A. Teacher', tRole: 'Teacher', id: 'KQM-2026-0001', code: 'ABCD'});
    const r = document.getElementById('r'); r.innerHTML = ''; r.appendChild(el); CERT.fit(el);
    const o = el.getBoundingClientRect();
    geo[k] = [...el.querySelectorAll('.mt,.hd,.tt,.nm,.rs,.ft,.dt,.sg,.vf,.seal,.md,.rs2,.rb,.cn,.mle,.sd')].map(x => { const b = x.getBoundingClientRect();
      return x.className + ':' + [b.left - o.left, b.top - o.top, b.width, b.height].map(v => (v / mm).toFixed(1)).join(','); }).join(' | ');
    el.querySelectorAll('.mt').forEach(m => { if (getComputedStyle(m).display == 'none') return; const a = box(m);
      el.querySelectorAll('.lg,.rs2,.md,.wr,.mle,.cn').forEach(x => { if (hit(a, box(x), 0.2 * mm)) bad.push(k + ': security line touches .' + x.className); });
      const sash = el.querySelector('.rb');   // rotated 45 degrees: use the band, not its bounding box
      if (sash) { const b = sash.getBoundingClientRect(), cx = (b.left + b.right) / 2, cy = (b.top + b.bottom) / 2, h = sash.offsetHeight / 2;
        if (Math.abs((a.l - cx) + (a.t - cy)) / Math.SQRT2 < h && m.classList.contains('mt-t')) bad.push(k + ': security line runs under the corner sash'); } });
    const seal = el.querySelector('.seal'), sgn = seal && seal.closest('.sg').querySelector('.sgn');
    if (seal && sgn) { const q = document.createRange(); q.selectNodeContents(sgn); const t = q.getBoundingClientRect();
      if (hit(box(seal), {l: t.left, t: t.top + 0.8 * mm, r: t.right, b: t.bottom}, 0)) bad.push(k + ': stamp guide crosses the signer name'); }
    const sd = el.querySelector('.sd'), sdn = el.querySelector('.sdn');
    if (sd && sdn) { const q = document.createRange(); q.selectNodeContents(sdn); const t = q.getBoundingClientRect(), s = box(sd);
      if (t.left < s.l + 2 * mm || t.right > s.r - 3 * mm) bad.push(k + ': school name too wide for the side panel'); }
  })));
  return {geo, bad}; }
"""
problems = []
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    res = []
    for portal in (False, True):
        pg = br.new_page(viewport={'width': 1300, 'height': 1000}); pg.set_content(page(portal)); res.append(pg.evaluate(JS)); pg.close()
    br.close()
alone, inside = res
for k, v in alone['geo'].items():
    if inside['geo'].get(k) != v:
        a, b = v.split(' | '), inside['geo'].get(k, '').split(' | ')
        d = [f'{x}  ->  {y}' for x, y in zip(a, b) if x != y][:2]
        problems.append(f'{k}: laid out differently inside the portal (a portal style leaks into .cert): ' + '; '.join(d))
problems += inside['bad']
print(f"certificate layouts checked: {len(alone['geo'])}")
if problems:
    print(f'{len(problems)} problem(s):'); [print(' -', x) for x in problems[:40]]; sys.exit(1)
print('OK')
