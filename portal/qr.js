/* Small QR code generator (byte mode, versions 1-10, error correction M or Q).
   Based on the public QR Code standard (ISO/IEC 18004). No external libraries.
   Usage: QR.svg(text, {ecl: "M", dark: "#000", light: "#fff", border: 2}) -> SVG string
          QR.matrix(text, ecl) -> array of rows of true/false                     */
var QR = (function () {
  // index 0 is unused; versions 1..10
  var ECC = {M: [-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26], Q: [-1, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24]};
  var BLK = {M: [-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5], Q: [-1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8]};
  var FMT = {M: 0, Q: 3};

  function rawModules(v) {
    var r = (16 * v + 128) * v + 64;
    if (v >= 2) { var n = Math.floor(v / 7) + 2; r -= (25 * n - 10) * n - 55; if (v >= 7) r -= 36; }
    return r;
  }
  function dataCodewords(v, e) { return Math.floor(rawModules(v) / 8) - ECC[e][v] * BLK[e][v]; }
  function gmul(x, y) {
    var z = 0;
    for (var i = 7; i >= 0; i--) { z = (z << 1) ^ ((z >>> 7) * 0x11D); z ^= ((y >>> i) & 1) * x; }
    return z & 0xFF;
  }
  function rsDivisor(deg) {
    var r = []; for (var i = 0; i < deg - 1; i++) r.push(0); r.push(1);
    var root = 1;
    for (i = 0; i < deg; i++) {
      for (var j = 0; j < r.length; j++) { r[j] = gmul(r[j], root); if (j + 1 < r.length) r[j] ^= r[j + 1]; }
      root = gmul(root, 2);
    }
    return r;
  }
  function rsRemainder(data, div) {
    var r = div.map(function () { return 0; });
    data.forEach(function (b) {
      var f = b ^ r.shift(); r.push(0);
      div.forEach(function (c, i) { r[i] ^= gmul(c, f); });
    });
    return r;
  }
  function utf8(s) {
    var out = [], b = unescape(encodeURIComponent(s));
    for (var i = 0; i < b.length; i++) out.push(b.charCodeAt(i));
    return out;
  }
  function alignPos(v, size) {
    if (v == 1) return [];
    var n = Math.floor(v / 7) + 2, step = Math.floor((v * 8 + n * 3 + 5) / (n * 4 - 4)) * 2, r = [6];
    for (var p = size - 7; r.length < n; p -= step) r.splice(1, 0, p);
    return r;
  }

  function matrix(text, e) {
    e = e || "M";
    var bytes = utf8(text), v;
    for (v = 1; v <= 10; v++) {
      var cc = v < 10 ? 8 : 16;
      if (4 + cc + bytes.length * 8 <= dataCodewords(v, e) * 8) break;
    }
    if (v > 10) throw new Error("Text too long for QR code");
    var size = v * 4 + 17, cap = dataCodewords(v, e) * 8;
    // --- data bits
    var bits = [];
    function put(val, len) { for (var i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1); }
    put(4, 4); put(bytes.length, v < 10 ? 8 : 16);
    bytes.forEach(function (b) { put(b, 8); });
    put(0, Math.min(4, cap - bits.length));
    put(0, (8 - bits.length % 8) % 8);
    for (var pad = 0xEC; bits.length < cap; pad ^= 0xEC ^ 0x11) put(pad, 8);
    var data = [];
    for (var i = 0; i < bits.length; i += 8) { var x = 0; for (var j = 0; j < 8; j++) x = (x << 1) | bits[i + j]; data.push(x); }
    // --- error correction + interleave
    var nb = BLK[e][v], el = ECC[e][v], raw = Math.floor(rawModules(v) / 8);
    var nshort = nb - raw % nb, slen = Math.floor(raw / nb), div = rsDivisor(el), blocks = [], k = 0;
    for (i = 0; i < nb; i++) {
      var dat = data.slice(k, k + slen - el + (i < nshort ? 0 : 1)); k += dat.length;
      var ecc = rsRemainder(dat, div);
      if (i < nshort) dat.push(0);
      blocks.push(dat.concat(ecc));
    }
    var all = [];
    for (i = 0; i < blocks[0].length; i++)
      blocks.forEach(function (b, j) { if (i != slen - el || j >= nshort) all.push(b[i]); });
    // --- function patterns
    var M = [], F = [];
    for (i = 0; i < size; i++) { M.push(new Array(size).fill(false)); F.push(new Array(size).fill(false)); }
    function setF(x, y, d) { M[y][x] = d; F[y][x] = true; }
    for (i = 0; i < size; i++) { setF(6, i, i % 2 == 0); setF(i, 6, i % 2 == 0); }
    function finder(cx, cy) {
      for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) {
        var d = Math.max(Math.abs(dx), Math.abs(dy)), xx = cx + dx, yy = cy + dy;
        if (xx >= 0 && xx < size && yy >= 0 && yy < size) setF(xx, yy, d != 2 && d != 4);
      }
    }
    finder(3, 3); finder(size - 4, 3); finder(3, size - 4);
    var ap = alignPos(v, size), na = ap.length;
    for (i = 0; i < na; i++) for (j = 0; j < na; j++) {
      if ((i == 0 && j == 0) || (i == 0 && j == na - 1) || (i == na - 1 && j == 0)) continue;
      for (var dy = -2; dy <= 2; dy++) for (var dx = -2; dx <= 2; dx++)
        setF(ap[i] + dx, ap[j] + dy, Math.max(Math.abs(dx), Math.abs(dy)) != 1);
    }
    function format(mask) {
      var d = FMT[e] << 3 | mask, r = d;
      for (var i = 0; i < 10; i++) r = (r << 1) ^ ((r >>> 9) * 0x537);
      var b = (d << 10 | r) ^ 0x5412, g = function (i) { return ((b >>> i) & 1) != 0; };
      for (i = 0; i <= 5; i++) setF(8, i, g(i));
      setF(8, 7, g(6)); setF(8, 8, g(7)); setF(7, 8, g(8));
      for (i = 9; i < 15; i++) setF(14 - i, 8, g(i));
      for (i = 0; i < 8; i++) setF(size - 1 - i, 8, g(i));
      for (i = 8; i < 15; i++) setF(8, size - 15 + i, g(i));
      setF(8, size - 8, true);
    }
    format(0);
    if (v >= 7) {
      var r = v;
      for (i = 0; i < 12; i++) r = (r << 1) ^ ((r >>> 11) * 0x1F25);
      var vb = v << 12 | r;
      for (i = 0; i < 18; i++) {
        var bit = ((vb >>> i) & 1) != 0, a = size - 11 + i % 3, b2 = Math.floor(i / 3);
        setF(a, b2, bit); setF(b2, a, bit);
      }
    }
    // --- place data
    var n = 0;
    for (var right = size - 1; right >= 1; right -= 2) {
      if (right == 6) right = 5;
      for (var vert = 0; vert < size; vert++) for (j = 0; j < 2; j++) {
        var x2 = right - j, up = ((right + 1) & 2) == 0, y2 = up ? size - 1 - vert : vert;
        if (!F[y2][x2] && n < all.length * 8) { M[y2][x2] = ((all[n >>> 3] >>> (7 - (n & 7))) & 1) != 0; n++; }
      }
    }
    // --- masks
    function inv(m, x, y) {
      switch (m) {
        case 0: return (x + y) % 2 == 0; case 1: return y % 2 == 0; case 2: return x % 3 == 0;
        case 3: return (x + y) % 3 == 0; case 4: return (Math.floor(x / 3) + Math.floor(y / 2)) % 2 == 0;
        case 5: return x * y % 2 + x * y % 3 == 0; case 6: return (x * y % 2 + x * y % 3) % 2 == 0;
        default: return ((x + y) % 2 + x * y % 3) % 2 == 0;
      }
    }
    function apply(m) { for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) if (!F[y][x] && inv(m, x, y)) M[y][x] = !M[y][x]; }
    function penalty() {
      var p = 0, dark = 0, x, y;
      for (y = 0; y < size; y++) {            // runs in rows and columns
        for (var dir = 0; dir < 2; dir++) {
          var run = 1;
          for (x = 1; x < size; x++) {
            var a = dir ? M[x][y] : M[y][x], b = dir ? M[x - 1][y] : M[y][x - 1];
            if (a == b) { run++; if (run == 5) p += 3; else if (run > 5) p++; } else run = 1;
          }
        }
      }
      for (y = 0; y < size - 1; y++) for (x = 0; x < size - 1; x++) {
        var c = M[y][x];
        if (c == M[y][x + 1] && c == M[y + 1][x] && c == M[y + 1][x + 1]) p += 3;
      }
      for (y = 0; y < size; y++) for (x = 0; x < size; x++) if (M[y][x]) dark++;
      var tot = size * size;
      return p + (Math.ceil(Math.abs(dark * 20 - tot * 10) / tot) - 1) * 10;
    }
    var best = 0, bestP = Infinity;
    for (var m = 0; m < 8; m++) {
      apply(m); format(m);
      var pp = penalty(); if (pp < bestP) { bestP = pp; best = m; }
      apply(m);
    }
    apply(best); format(best);
    return M;
  }

  function svg(text, o) {
    o = o || {};
    var M = matrix(text, o.ecl || "M"), b = o.border == null ? 2 : o.border, s = M.length + b * 2, d = "";
    for (var y = 0; y < M.length; y++) for (var x = 0; x < M.length; x++) if (M[y][x]) d += "M" + (x + b) + " " + (y + b) + "h1v1h-1z";
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + s + " " + s + '" shape-rendering="crispEdges"' + (o.attrs || "") + '>' +
      '<rect width="100%" height="100%" fill="' + (o.light || "#fff") + '"/><path d="' + d + '" fill="' + (o.dark || "#000") + '"/></svg>';
  }
  return {matrix: matrix, svg: svg};
})();
if (typeof module != "undefined") module.exports = QR;
