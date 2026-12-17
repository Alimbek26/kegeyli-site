// Reads the photos of answer sheets apart from the page, so that the page does not freeze. Started by bank-scan.js with ?v=.
const v = new URL(location.href).searchParams.get('v') || '';
importScripts('https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js', 'bank-paper.js?v=' + v, 'bank-reader.js?v=' + v);
onmessage = (e) => { const { id, buf, w, h } = e.data; try { postMessage({ id, r: BR.readSheet(new Uint8ClampedArray(buf), w, h, jsQR) }); } catch (x) { postMessage({ id, r: { error: 'photo' } }); } };
