/* ===== Make a PDF smaller in the browser (shared: certificate import, student documents) =====
   Big lossless pictures inside the PDF (scans) are re-saved as JPEG with pdf-lib; text and layout stay.
   Returns the original bytes when nothing gets smaller or anything goes wrong. */
const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm';
let _pdflib = null;
async function inflate(u8) {
  const ds = new DecompressionStream('deflate');
  return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(ds)).arrayBuffer());
}
function unpredict(raw, w, h, bpp) {   // PNG row filters (Predictor ≥ 10) → plain pixels
  const row = w * bpp, out = new Uint8Array(row * h);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (row + 1)], src = y * (row + 1) + 1, dst = y * row;
    for (let x = 0; x < row; x++) {
      const a = x >= bpp ? out[dst + x - bpp] : 0, b = y ? out[dst - row + x] : 0, c = (x >= bpp && y) ? out[dst - row + x - bpp] : 0;
      let v = raw[src + x];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      out[dst + x] = v & 255;
    }
  }
  return out;
}
async function compressPdf(bytes, q = 0.72) {
  try {
    if (!_pdflib) _pdflib = await import(PDFLIB);
    const { PDFDocument, PDFName, PDFRawStream, PDFNumber } = _pdflib;
    const doc = await PDFDocument.load(bytes, { updateMetadata: false });
    let changed = 0;
    for (const [ref, obj] of doc.context.enumerateIndirectObjects()) {
      if (!(obj instanceof PDFRawStream)) continue;
      const d = obj.dict, nm = (k) => { const v = d.get(PDFName.of(k)); return v ? v.toString() : ''; };
      if (nm('Subtype') !== '/Image' || nm('Filter') !== '/FlateDecode' || nm('ColorSpace') !== '/DeviceRGB' || nm('BitsPerComponent') !== '8') continue;
      const w = +nm('Width'), h = +nm('Height'); if (w * h < 40000) continue;
      const dp = d.get(PDFName.of('DecodeParms')), pred = dp ? +((dp.get(PDFName.of('Predictor')) || '1').toString()) : 1;
      let px = await inflate(obj.contents);
      if (pred >= 10) px = unpredict(px, w, h, 3); else if (pred !== 1) continue;
      const rgba = new Uint8ClampedArray(w * h * 4);
      for (let i = 0, j = 0; i < w * h; i++, j += 3) { rgba[i * 4] = px[j]; rgba[i * 4 + 1] = px[j + 1]; rgba[i * 4 + 2] = px[j + 2]; rgba[i * 4 + 3] = 255; }
      const cv = document.createElement('canvas'); cv.width = w; cv.height = h; cv.getContext('2d').putImageData(new ImageData(rgba, w, h), 0, 0);
      const jpg = new Uint8Array(await (await new Promise(r => cv.toBlob(r, 'image/jpeg', q))).arrayBuffer());
      const nd = d.clone(doc.context);
      nd.set(PDFName.of('Filter'), PDFName.of('DCTDecode')); nd.delete(PDFName.of('DecodeParms')); nd.set(PDFName.of('Length'), PDFNumber.of(jpg.length));
      doc.context.assign(ref, PDFRawStream.of(nd, jpg)); changed++;
    }
    if (!changed) return bytes;
    const out = await doc.save({ useObjectStreams: true });
    return out.length < bytes.length ? out : bytes;
  } catch (e) { console.warn('compress', e); return bytes; }
}

