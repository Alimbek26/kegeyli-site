/* Certificate PDF with REAL text (CERTPDF.make): the frame, logos and QR are a picture, every line of text is drawn on
   top as text in the certificate's own fonts, so it stays sharp at any zoom and can be searched and copied.
   How: the desk renders the certificate (toCanvas), this file measures each line of text in the page (place, size,
   font, colour, letter spacing), hides the text, lets html2canvas take the picture, then writes the PDF with pdf-lib.
   Fonts (static TTF, by alphabet part) come from the Fontsource CDN and are kept for the page's life.
   Anything unexpected (a letter no font has, the CDN is down) throws: the desk then makes the old picture PDF. */
var CERTPDF = (function () {
  var PDFLIB = "https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm", FONTKIT = "https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm";
  var FONTS = "https://cdn.jsdelivr.net/fontsource/fonts/";
  var FAM = {"noto serif": "noto-serif", "inter": "inter", "noto sans mono": "noto-sans-mono"}, SUBS = ["latin", "latin-ext", "cyrillic"];
  var WEIGHTS = {"noto-serif": [400, 700], "inter": [400, 500, 600, 700], "noto-sans-mono": [700]};
  var PX = 72 / 96, lib = null, files = {};
  function tools() {
    if (lib) return Promise.resolve(lib);
    return Promise.all([import(PDFLIB), import(FONTKIT)]).then(function (m) { lib = Object.assign({}, m[0], {fontkit: m[1].default || m[1]}); return lib; });
  }
  // one font file: {bytes, fk (for "has this letter?")}
  function file(id, sub, w, it) {
    var k = id + "@latest/" + sub + "-" + w + "-" + (it ? "italic" : "normal") + ".ttf";
    if (!files[k]) files[k] = fetch(FONTS + k).then(function (r) { if (!r.ok) throw new Error("font " + k + ": HTTP " + r.status); return r.arrayBuffer(); })
      .then(function (b) { var u = new Uint8Array(b); return {key: k, bytes: u, fk: lib.fontkit.create(u)}; });
    return files[k];
  }
  function face(st) {   // computed style -> Fontsource family, weight, italic
    var fam = (st.fontFamily.split(",")[0] || "").replace(/["']/g, "").trim().toLowerCase(), id = FAM[fam];
    if (!id) throw new Error("no PDF font for " + fam);
    var want = parseInt(st.fontWeight, 10) || 400, ws = WEIGHTS[id], w = ws.reduce(function (a, b) { return Math.abs(b - want) < Math.abs(a - want) ? b : a; });
    return {id: id, w: w, it: id == "noto-serif" && st.fontStyle == "italic"};
  }
  function rgba(c) { var m = String(c).match(/[\d.]+/g) || [0, 0, 0]; return {r: m[0] / 255, g: m[1] / 255, b: m[2] / 255, a: m[3] == null ? 1 : +m[3]}; }

  // every visible line of text in the certificate: [{t, x, base, w, size, ls, st: face, col, op}] in CSS px from its corner
  function measure(el) {
    var out = [], o = el.getBoundingClientRect(), tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), n, rg = document.createRange(), nodes = [], hide = [];
    while ((n = tw.nextNode())) nodes.push(n);
    nodes.forEach(function (n) {
      var p = n.parentElement;
      if (!p || !n.nodeValue.trim() || p.closest("svg, .wm, .rb, .seal")) return;   // these stay in the picture (turned or decorative)
      var cs = getComputedStyle(p); if (cs.display == "none" || cs.visibility == "hidden") return;
      var op = 1, clip = null, a;
      for (a = p; a && a != el; a = a.parentElement) {
        var s = getComputedStyle(a); op *= parseFloat(s.opacity);
        if (!clip && s.overflow != "visible") clip = a.getBoundingClientRect();
      }
      // baseline of the node's first line: an empty inline-block sits exactly on it
      var probe = document.createElement("span"); probe.style.cssText = "display:inline-block;width:0;height:0;padding:0;margin:0;border:0";
      p.insertBefore(probe, n); var base0 = probe.getBoundingClientRect().bottom, top0 = null; p.removeChild(probe);
      var txt = n.nodeValue, up = cs.textTransform == "uppercase", lines = [], cur = null;
      for (var i = 0; i < txt.length; i++) {
        var len = txt.charCodeAt(i) >= 0xD800 && txt.charCodeAt(i) < 0xDC00 ? 2 : 1;
        rg.setStart(n, i); rg.setEnd(n, i + len); var r = rg.getClientRects()[0], ch = txt.substr(i, len); i += len - 1;
        if (!r || r.width <= 0) continue;
        // cut off like the page does: letters past the side edges, and whole lines below or above the box
        if (clip && (r.right > clip.right + 0.5 || r.left < clip.left - 0.5 || (r.top + r.bottom) / 2 > clip.bottom || (r.top + r.bottom) / 2 < clip.top)) continue;
        if (top0 == null) top0 = r.top;
        if (!cur || Math.abs(r.top - cur.top) > 1) { cur = {top: r.top, x: r.left, x1: r.right, t: ""}; lines.push(cur); }
        cur.t += /\s/.test(ch) ? " " : ch; if (!/\s/.test(ch)) cur.x1 = r.right; else if (!cur.t.trim()) { cur.x = r.right; cur.t = ""; }
      }
      var f = face(cs), col = rgba(cs.color);
      lines.forEach(function (l) {
        var t = l.t.replace(/\s+$/, ""); if (!t) return;
        out.push({t: up ? t.toUpperCase() : t, x: l.x - o.left, base: base0 + (l.top - top0) - o.top, w: l.x1 - l.x, size: parseFloat(cs.fontSize),
                  ls: parseFloat(cs.letterSpacing) || 0, st: f, col: col, op: op * col.a});
      });
      hide.push(p);
    });
    // the picture is taken without this text (elements with their own colour keep it); only now, so that two pieces of
    // text in one element are both measured with the real colour
    hide.forEach(function (p) { p.style.color = "transparent"; });
    return out;
  }

  // split a line into parts by the font file that has each letter
  function parts(run) {
    var chars = Array.from(run.t), res = [], i = 0;
    function next() {
      if (i >= chars.length) return Promise.resolve(res);
      var cp = chars[i].codePointAt(0), s = 0;
      function tryOne() {
        if (s >= SUBS.length) return Promise.reject(new Error("no font has the letter " + chars[i] + " (U+" + cp.toString(16) + ")"));
        return file(run.st.id, SUBS[s], run.st.w, run.st.it).then(function (f) {
          if (!f.fk.hasGlyphForCodePoint(cp)) { s++; return tryOne(); }
          var last = res[res.length - 1];
          // "fi", "fl", "ff" would be joined into one sign by the PDF library and leave a gap: keep the letters apart
          var lig = last && /f$/.test(last.t) && /[fijl]/.test(chars[i]);
          if (last && last.f == f && !lig) last.t += chars[i]; else res.push({f: f, t: chars[i]});
          i++; return next();
        });
      }
      return tryOne();
    }
    return next();
  }

  // list: certificate data; toCanvas(d, prep, scale) -> canvas, calling prep(el) just before the picture is taken
  function make(list, toCanvas, onStep, meta) {
    return tools().then(function (L) {
      return L.PDFDocument.create().then(function (doc) {
        doc.registerFontkit(L.fontkit);
        var emb = {}, i = 0;
        // the whole font file is embedded: fontkit's subsetting loses letters built from parts (ǵ, ń)
        function font(f) { if (!emb[f.key]) emb[f.key] = doc.embedFont(f.bytes, {subset: false}); return emb[f.key]; }
        function one() {
          if (i >= list.length) return null;
          var d = list[i], runs = null, por = CERT.portrait(d), W = por ? 595.28 : 841.89, H = por ? 841.89 : 595.28;
          if (onStep) onStep(i + 1, list.length);
          return toCanvas(d, function (el) { runs = measure(el); }, 2.6).then(function (c) {
            return doc.embedJpg(c.toDataURL("image/jpeg", 0.9)).then(function (img) {
              c.width = c.height = 0;
              var page = doc.addPage([W, H]); page.drawImage(img, {x: 0, y: 0, width: W, height: H});
              var k = 0;
              function line() {
                if (k >= runs.length) return null;
                var r = runs[k++];
                return parts(r).then(function (ps) {
                  return Promise.all(ps.map(function (p) { return font(p.f); })).then(function (fs) {
                    var size = r.size * PX, ls = r.ls * PX, nat = 0, ws = ps.map(function (p, j) { var w = fs[j].widthOfTextAtSize(p.t, size) + ls * Array.from(p.t).length; nat += w; return w; });
                    var sq = nat > 0 && r.w > 0 ? (r.w * PX) / nat : 1; if (sq < 0.8 || sq > 1.25) sq = 1;   // browser and PDF space letters a little differently
                    var x = r.x * PX, y = H - r.base * PX;
                    page.pushOperators(L.setCharacterSpacing(ls), L.setCharacterSqueeze(sq * 100));
                    ps.forEach(function (p, j) {
                      page.drawText(p.t, {x: x, y: y, size: size, font: fs[j], color: L.rgb(r.col.r, r.col.g, r.col.b), opacity: r.op < 1 ? r.op : undefined});
                      x += ws[j] * sq;
                    });
                    page.pushOperators(L.setCharacterSpacing(0), L.setCharacterSqueeze(100));
                    return line();
                  });
                });
              }
              return Promise.resolve(line()).then(function () { i++; return one(); });
            });
          });
        }
        return Promise.resolve(one()).then(function () {
          meta = meta || {};
          if (meta.title) doc.setTitle(meta.title);
          doc.setCreator("Kegeyli QM certificate desk"); doc.setProducer("Kegeyli QM certificate desk");
          return doc.save();
        });
      });
    });
  }
  return {make: make, measure: measure};
})();
