/* Certificate desk – kegeyliqm.uz/cert-desk/
   Create certificates (drafts) -> print -> director signs & stamps -> confirm here -> valid on the verify page.
   Interface texts: i18n.js (Karakalpak, English, Uzbek, Russian). */
(function () {
  "use strict";
  var CFG = window.DESK_CFG || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); };
  var LS = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
    del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }
  };
  var SS = {
    get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} },
    del: function (k) { try { sessionStorage.removeItem(k); } catch (e) {} }
  };
  function today() { var d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); }
  var TYPES = ["Achievement", "Participation", "Test result", "Olympiad", "University admission", "Leadership", "Other"];
  // Leadership (from the website's Leadership list) and teachers. "Director" stays a fixed value for old drafts.
  var LDR = window.DESK_LEADERS || [{n: "Alimbek Jumamuratov", ru: "Алимбек Жумамуратов", r: {}}];
  var ISSUERS = ["Director"].concat(LDR.map(function (l) { return l.n; })), TCH = window.DESK_TEACHERS || [];
  var DEFAULT_BY = ISSUERS.indexOf("Alimbek Jumamuratov") >= 0 ? "Alimbek Jumamuratov" : ISSUERS[0];
  function teacherOf(name) { return TCH.filter(function (t) { return t.n == name; })[0]; }
  function leaderOf(name) { return LDR.filter(function (l) { return l.n == name; })[0]; }
  function issuerName(n) { return n == "Director" ? "Direktor (F. Nizamatdinova)" : n; }
  function issuerOpts(sel) { return opts(ISSUERS, sel, function (n) { var r = n == "Director" ? "" : roleOf(n); return issuerName(n) + (r ? " — " + r : ""); }); }
  function roleOf(name) { var l = leaderOf(name), t = teacherOf(name); return l ? (l.r[UI] || l.r.en || "") : t ? (t.s[UI] || t.s.en || "") : ""; }
  function byOpts(sel) {
    var has = !sel || ISSUERS.indexOf(sel) >= 0 || teacherOf(sel);
    return '<optgroup label="' + esc(T("grp_staff")) + '">' + issuerOpts(sel) + "</optgroup>" +
      (TCH.length ? '<optgroup label="' + esc(T("grp_tch")) + '">' + TCH.map(function (t) { var s = t.s[UI] || t.s.en || ""; return '<option value="' + esc(t.n) + '"' + (t.n == sel ? " selected" : "") + ">" + esc(t.n) + (s ? " — " + esc(s) : "") + "</option>"; }).join("") + "</optgroup>" : "") +
      (has ? "" : '<option value="' + esc(sel) + '" selected>' + esc(sel) + "</option>");
  }
  // the second signature: "Director + leadership" uses the chosen leader, "Director + teacher" the chosen teacher
  function withTeacher(d) {
    var t = teacherOf(d.by), l = leaderOf(d.by);
    if (d.signers == 2 && l) {
      var L0 = d.lang || "kaa", q = (L0 == "ru" ? l.ru : l.n).split(/\s+/);   // leaders are written "Name Surname"
      d.tName = q.length > 1 ? q[0].charAt(0) + ". " + q.slice(1).join(" ") : q[0];
      d.tRole = l.r[L0] || l.r.en || "";
    }
    if (d.signers == 3 && t) {
      var L = d.lang || "kaa", p = (L == "ru" ? t.ru : t.n).split(/\s+/);
      d.tName = p.length > 1 ? p[1].charAt(0) + ". " + p[0] : p[0];
      var subj = t.s[L] || t.s.en || "";
      d.tRole = subj ? DESK_TX.tch_role[LI[L]].replace("{s}", L == "ru" ? subj.toLowerCase() : subj) : "";
    }
    return d;
  }
  var LANGS = [["kaa", "Qaraqalpaqsha"], ["en", "English"], ["uz", "O‘zbekcha"], ["ru", "Русский"]];
  var UI = CFG.portal && typeof LANG != "undefined" ? LANG : LS.get("desk_ui", "kaa"), LI = {kaa: 0, en: 1, uz: 2, ru: 3};
  function T(k, v) {
    var a = DESK_TX[k], s = a ? (a[LI[UI]] || a[1]) : k;
    if (v) Object.keys(v).forEach(function (x) { s = String(s).split("{" + x + "}").join(v[x]); });
    return s;
  }
  function TY(t) { return (DESK_TYPES[t] || DESK_TYPES.Other)[LI[UI]]; }
  CERT.setLogo(CFG.logo || "/logo-512.png");

  /* ============================ connection ============================ */
  // Portal mode (CFG.portal): the register is in Supabase (portal/sql/29-cert-desk.sql) and the portal account signs in.
  var PORTAL = CFG.portal ? {me: null, role: "teacher"} : null;
  function dataUrlBlob(u) {
    var m = String(u).match(/^data:(image\/(jpeg|png|webp));base64,(.+)$/); if (!m) throw new Error("Photo must be a JPEG, PNG or WebP image");
    var b = atob(m[3]), a = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i);
    return {blob: new Blob([a], {type: m[1]}), ext: m[2] == "jpeg" ? "jpg" : m[2], type: m[1]};
  }
  function portalCall(action, data) {
    var body = Object.assign({}, data || {}), up = Promise.resolve();
    if (action == "confirm" && body.photo) {   // the stamp photo goes to Cloudflare R2 first (portal "files" service); the register keeps its address
      var f = dataUrlBlob(body.photo), file = new File([f.blob], body.id + "." + f.ext, {type: f.type});
      delete body.photo;
      up = r2Upload(file, {visibility: "public", purpose: "cert-stamps"})
        .then(function (r) { body.photo_file = r.id; body.photo_url = r.public_url; });
    }
    return up.then(function () { return sb.rpc("cert_desk", {p_action: action, p_req: body}); }).then(function (res) {
      if (res.error) throw new Error(res.error.message);
      var r = res.data || {};
      if (!r.ok) {
        if (r.error == "signed_out") { location.replace("/portal/index.html?next=" + encodeURIComponent("/portal/cert-desk.html")); throw new Error(T("need_login")); }
        throw new Error(r.error);
      }
      return r;
    });
  }
  var API = {
    url: function () { return PORTAL ? "portal" : LS.get("desk_api", "") || CFG.api || ""; },
    demo: function () { return !API.url(); },
    key: function () { return PORTAL ? "" : SS.get("desk_key") || LS.get("desk_key", ""); },
    setKey: function (k, remember) { SS.set("desk_key", k); if (remember) LS.set("desk_key", k); else LS.del("desk_key"); },
    token: function () { return PORTAL ? "" : SS.get("desk_token") || LS.get("desk_token", ""); },
    user: function () { return PORTAL ? (PORTAL.me ? PORTAL.me.profile.full_name || "" : "") : SS.get("desk_user") || LS.get("desk_user", ""); },
    setToken: function (t, u, remember) { SS.set("desk_token", t); SS.set("desk_user", u); if (remember) { LS.set("desk_token", t); LS.set("desk_user", u); } else { LS.del("desk_token"); LS.del("desk_user"); } },
    role: function () { if (PORTAL) return PORTAL.role; return API.demo() || API.key() ? "admin" : (LS.get("desk_role", "") || SS.get("desk_role") || "admin"); },
    setRole: function (r) { r = r == "teacher" ? "teacher" : "admin"; if (PORTAL) { PORTAL.role = r; return; } SS.set("desk_role", r); LS.set("desk_role", r); },
    admin: function () { return API.role() == "admin"; },
    authed: function () { return PORTAL ? !!PORTAL.me : API.demo() || !!(API.key() || API.token()); },
    forget: function () { ["desk_key", "desk_token", "desk_user", "desk_role"].forEach(function (k) { SS.del(k); LS.del(k); }); },
    _demo: null,
    demoSvc: function () {
      if (API._demo) return API._demo;
      var st = LS.get("desk_demo_store", null) || FAKEGAS.newStore();
      var svc = FAKEGAS.service(window.DESK_CODE, st);
      if (!st.props.ADMIN_KEY) svc.setup();
      API._demo = svc; return svc;
    },
    call: function (action, data) {
      if (PORTAL) return portalCall(action, data);
      var body = Object.assign({action: action}, data || {});
      if (API.demo()) {
        return new Promise(function (ok, no) {
          setTimeout(function () {
            var svc = API.demoSvc(); body.key = svc.store.props.ADMIN_KEY;
            var r = svc.post(body); LS.set("desk_demo_store", svc.store);
            r.ok ? ok(r) : no(new Error(r.error));
          }, 200);
        });
      }
      if (action != "login") { if (API.token()) body.token = API.token(); else body.key = API.key(); }
      return fetch(API.url(), {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: JSON.stringify(body), redirect: "follow"})
        .then(function (r) { if (!r.ok) throw new Error("Server error " + r.status); return r.json(); })
        .then(function (r) {
          if (!r.ok) {
            if (r.error == "wrong_key" || r.error == "signed_out") { API.forget(); showLock(); throw new Error(T(r.error == "signed_out" ? "again" : "need_login")); }
            throw new Error(r.error);
          }
          return r;
        });
    }
  };

  /* ============================ small UI helpers ============================ */
  function toast(msg, kind) {
    $$(".toast").forEach(function (o) { o.remove(); });
    var t = document.createElement("div"); t.className = "toast " + (kind || ""); t.textContent = msg;
    document.body.appendChild(t); setTimeout(function () { t.remove(); }, kind == "bad" ? 6000 : 3200);
  }
  function busy(btn, on, txt) {
    if (!btn) return;
    if (on) { btn.dataset.t = btn.innerHTML; btn.disabled = true; btn.innerHTML = '<span class="spin"></span> ' + (txt || T("wait")); }
    else { btn.disabled = false; if (btn.dataset.t) btn.innerHTML = btn.dataset.t; }
  }
  function dialog(title, body, buttons) {
    var d = document.createElement("dialog");
    d.innerHTML = '<div class="dh"><span>' + title + '</span><button type="button" aria-label="' + T("close") + '">×</button></div><div class="db">' + body + '</div><div class="df"></div>';
    buttons.forEach(function (b) {
      var x = document.createElement("button"); x.type = "button"; x.className = "btn " + (b.cls || ""); x.innerHTML = b.label;
      x.addEventListener("click", function () { b.click ? b.click(d, x) : d.close(); });
      $(".df", d).appendChild(x);
    });
    $(".dh button", d).addEventListener("click", function () { d.close(); });
    d.addEventListener("close", function () { setTimeout(function () { d.remove(); }, 50); });
    document.body.appendChild(d); d.showModal();
    return d;
  }
  function opts(list, sel, lab) { return list.map(function (x) { var v = Array.isArray(x) ? x[0] : x, l = Array.isArray(x) ? x[1] : (lab ? lab(x) : x); return '<option value="' + esc(v) + '"' + (v == sel ? " selected" : "") + ">" + esc(l) + "</option>"; }).join(""); }
  // stored in the register's "tpl" field: design|signers|seal mark|title|subtitle|emblem watermark|no lead lines
  function packTpl(f) { return [f.tpl, f.signers, f.mark ? 1 : 0, f.title || "", f.sub || "", f.bg == null ? "" : f.bg ? 1 : 0, f.nl ? 1 : ""].map(function (x) { return String(x).replace(/\|/g, "/"); }).join("|"); }
  function unpackTpl(s) {
    var p = String(s || "").split("|");
    var tpl = TPLS.indexOf(p[0]) >= 0 ? p[0] : "classic";
    return {tpl: tpl, signers: p[1] == "1" ? 1 : p[1] == "3" ? 3 : 2, mark: p[2] !== "0", title: p[3] || "", sub: p[4] || "",
            bg: p[5] == "1" ? true : p[5] == "0" ? false : CERT.bgDefault(tpl), nl: p[6] == "1"};
  }
  function certData(c) { var t = unpackTpl(c.tpl); return withTeacher(Object.assign(t, {lang: c.lang || "kaa", type: c.type, name: c.name, cls: c.cls, reason: c.reason, date: c.date, id: c.id, code: c.code, by: c.by, void: dead(c) ? c.status : ""})); }
  // a cancelled or revoked certificate is never printed or downloaded as a normal one: only as an archive copy with a mark across it
  function dead(c) { return c.status == "Cancelled" || c.status == "Revoked"; }
  function designs() { return [["classic", T("d_classic"), T("d_classic_h")], ["modern", T("d_modern"), T("d_modern_h")], ["gold", T("d_gold"), T("d_gold_h")], ["uni", T("d_uni"), T("d_uni_h")], ["portrait", T("d_portrait"), T("d_portrait_h")],
    ["emblem", T("d_emblem"), T("d_emblem_h")], ["minimal", T("d_minimal"), T("d_minimal_h")], ["ribbon", T("d_ribbon"), T("d_ribbon_h")], ["laurel", T("d_laurel"), T("d_laurel_h")], ["ornament", T("d_ornament"), T("d_ornament_h")], ["stars", T("d_stars"), T("d_stars_h")], ["military", T("d_military"), T("d_military_h")]]; }
  var TPLS = CERT.DESIGNS.map(function (x) { return x.id; });
  // The school's standard set is shown first; the other designs sit behind "More designs" (a chosen one always stays visible).
  var STD = ["classic", "gold", "uni", "military", "stars"];
  function designsOrdered() { var all = designs(); return STD.map(function (id) { return all.filter(function (d) { return d[0] == id; })[0]; }).filter(Boolean).concat(all.filter(function (d) { return STD.indexOf(d[0]) < 0; })); }
  function designsMore() {
    var box = $("#f-tpl"), b = $("#f-tpl-more"); if (!box || !b) return;
    var open = box.classList.contains("all");
    b.textContent = open ? T("d_less") : T("d_more", {n: designs().length - STD.length});
    b.setAttribute("aria-expanded", open);
    b.onclick = function () { box.classList.toggle("all"); LS.set("desk_designs_all", box.classList.contains("all")); designsMore(); };
  }

  /* ============================ printing ============================ */
  function whenReady(box) {
    var imgs = $$("img", box).map(function (i) { return i.decode ? i.decode().catch(function () {}) : null; });
    return Promise.all(imgs.concat([document.fonts ? document.fonts.ready : null]));
  }
  function printCerts(list) {
    var box = $("#print"); box.innerHTML = "";
    box.style.cssText = "display:block;position:absolute;left:-99999px;top:0";
    var els = list.map(function (d) { var el = CERT.render(d); box.appendChild(el); return el; });
    return whenReady(box).then(function () {
      els.forEach(CERT.fit);
      box.style.cssText = "";
      setTimeout(function () { window.print(); }, 60);
    });
  }

  /* ============================ download / share (PDF and image) ============================ */
  function loadLib(src, ok) {
    if (ok()) return Promise.resolve();
    return new Promise(function (res, rej) {
      var s = document.createElement("script"); s.src = src; s.async = true;
      s.onload = function () { ok() ? res() : rej(new Error(T("lib_err"))); }; s.onerror = function () { rej(new Error(T("lib_err"))); };
      document.head.appendChild(s);
    });
  }
  function libs(pdf) {
    var a = loadLib("https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js", function () { return !!window.html2canvas; });
    return pdf ? a.then(function () { return loadLib("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js", function () { return !!(window.jspdf && window.jspdf.jsPDF); }); }) : a;
  }
  // The school logo file has a white background. On screen and in print CSS blends it away (mix-blend-mode), but html2canvas
  // cannot, so on cream or gold paper the PDF showed a white square. Here white becomes see-through before the picture is taken.
  function clearWhite(im) {
    return new Promise(function (done) {
      try {
        if (getComputedStyle(im).mixBlendMode != "multiply" || !im.naturalWidth) return done();
        var c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight;
        var x = c.getContext("2d"); x.drawImage(im, 0, 0);
        var d = x.getImageData(0, 0, c.width, c.height), p = d.data;
        for (var i = 0; i < p.length; i += 4) {
          var a = (255 - Math.min(p[i], p[i + 1], p[i + 2])) / 255;
          if (a <= 0.004) { p[i + 3] = 0; continue; }
          for (var k = 0; k < 3; k++) p[i + k] = Math.max(0, Math.min(255, (p[i + k] - 255 * (1 - a)) / a));
          p[i + 3] = Math.round(p[i + 3] * a);
        }
        x.putImageData(d, 0, 0);
        im.onload = im.onerror = function () { done(); }; im.style.mixBlendMode = "normal"; im.src = c.toDataURL("image/png");
      } catch (e) { done(); }
    });
  }
  // prep(el): called when the certificate is laid out, just before the picture is taken (pdftext.js measures and hides the text there)
  function toCanvas(d, prep, scale) {
    var box = document.createElement("div");
    var por = CERT.portrait(d);
    box.style.cssText = "position:fixed;left:-99999px;top:0;width:" + (por ? "210mm" : "297mm") + ";height:" + (por ? "297mm" : "210mm") + ";overflow:hidden";
    document.body.appendChild(box);
    var el = CERT.render(d); el.classList.add("cert-raster"); box.appendChild(el);
    return whenReady(box).then(function () { return Promise.all($$("img.lg", el).map(clearWhite)); }).then(function () {
      CERT.fit(el);
      if (prep) prep(el);
      return window.html2canvas(el, {scale: scale || 3.125,   // 300 dpi on A4 (was 230), so the small text stays sharp in the picture PDF
         backgroundColor: "#ffffff", useCORS: true, logging: false});
    }).then(function (c) { box.remove(); return c; }, function (e) { box.remove(); throw e; });
  }
  function fileName(d, ext) { return (d.id || "certificate") + "-" + String(d.name || "").replace(/[^\wÀ-žЀ-ӿ]+/g, "-").replace(/^-|-$/g, "") + "." + ext; }
  function saveBlob(blob, name) {
    var a = document.createElement("a"), u = URL.createObjectURL(blob);
    a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 4000);
  }
  /* PDF bytes for one or many certificates (a page each).
     First choice: real text on a picture of the frame (pdftext.js). If that fails for any reason (fonts not reachable,
     a letter no font has), the old way: the whole certificate as one picture (jsPDF). */
  function picturePdf(list, onStep) {
    var pdf = null, i = 0;
    var step = function () {
      if (i >= list.length) return null;
      var d = list[i]; if (onStep) onStep(i + 1, list.length);
      return toCanvas(d).then(function (c) {
        var por = CERT.portrait(d), o = por ? "portrait" : "landscape";
        if (!pdf) pdf = new window.jspdf.jsPDF({orientation: o, unit: "mm", format: "a4", compress: true}); else pdf.addPage("a4", o);
        pdf.addImage(c.toDataURL("image/jpeg", 0.92), "JPEG", 0, 0, por ? 210 : 297, por ? 297 : 210);
        c.width = c.height = 0; i++;
        return step();
      });
    };
    return libs(true).then(step).then(function () { pdf.setProperties({title: pdfTitle(list), creator: "Kegeyli QM certificate desk"}); return pdf.output("arraybuffer"); });
  }
  function pdfTitle(list) { return list.length == 1 ? (list[0].id || "") + " " + (list[0].name || "") : T("desk") + " · " + list.length; }
  function pdfBytes(list, onStep) {
    if (!window.CERTPDF || LS.get("desk_pdf_picture", false)) return picturePdf(list, onStep);
    return libs(false).then(function () { return CERTPDF.make(list, toCanvas, onStep, {title: pdfTitle(list)}); })
      .catch(function (e) { if (window.console) console.warn("Text PDF failed, making a picture PDF instead:", e); return picturePdf(list, onStep); });
  }
  function downloadPDF(d, btn) {
    busy(btn, true, T("making"));
    return pdfBytes([d]).then(function (b) {
      saveBlob(new Blob([b], {type: "application/pdf"}), fileName(d, "pdf"));
      busy(btn, false); toast(T("downloaded"), "ok");
    }).catch(function (e) { busy(btn, false); toast(e.message, "bad"); });
  }
  // several certificates in ONE PDF, a page each (a class set for the printer)
  function downloadAllPDF(list, btn) {
    var old = btn ? btn.innerHTML : "";
    return pdfBytes(list, function (i, n) { if (btn) { btn.disabled = true; btn.textContent = T("pdf_n", {i: i, n: n}); } }).then(function (b) {
      saveBlob(new Blob([b], {type: "application/pdf"}), "certificates-" + today() + "-" + list.length + ".pdf");
      if (btn) { btn.disabled = false; btn.innerHTML = old; } toast(T("downloaded"), "ok");
    }).catch(function (e) { if (btn) { btn.disabled = false; btn.innerHTML = old; } toast(e.message, "bad"); });
  }
  function pdfFile(d) {
    return pdfBytes([d]).then(function (b) { return new File([b], fileName(d, "pdf"), {type: "application/pdf"}); });
  }
  function sendMsg(d) { return T("send_msg", {name: d.name, school: T("brand"), id: d.id, url: CERT.verifyUrl(d)}); }
  function sendDialog(d) {
    var msg = sendMsg(d);
    var dl = dialog(T("send_h", {id: esc(d.id)}), "<p>" + T("send_p") + '</p><div class="sendopts">' +
      '<a class="btn tg" target="_blank" rel="noopener" href="https://t.me/share/url?url=' + encodeURIComponent(CERT.verifyUrl(d)) + "&text=" + encodeURIComponent(msg.replace(CERT.verifyUrl(d), "").trim()) + '">✈ ' + T("send_tg") + "</a>" +
      '<button type="button" class="btn alt" id="sd-pdf">📄 ' + T("send_pdf") + "</button>" +
      '<button type="button" class="btn alt" id="sd-img">🖼 ' + T("send_img") + "</button>" +
      '<button type="button" class="btn alt" id="sd-copy">📋 ' + T("send_copy") + '</button></div><p class="hint sendmsg">' + esc(msg) + "</p>",
      [{label: T("close"), cls: "alt"}]);
    $("#sd-img", dl).onclick = function () { shareCert(d, this); };
    $("#sd-copy", dl).onclick = function () { (navigator.clipboard ? navigator.clipboard.writeText(msg) : Promise.reject()).then(function () { toast(T("copied"), "ok"); }).catch(function () { window.prompt("", msg); }); };
    $("#sd-pdf", dl).onclick = function () {
      var b = this; busy(b, true, T("making"));
      pdfFile(d).then(function (f) {
        busy(b, false);
        if (navigator.canShare && navigator.canShare({files: [f]})) return navigator.share({files: [f], title: d.id, text: msg}).catch(function () {});
        saveBlob(f, f.name); toast(T("downloaded"), "ok");
      }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
    };
  }
  function shareCert(d, btn) {
    busy(btn, true, T("making"));
    var url = CERT.verifyUrl(d), text = T("share_text", {name: d.name, id: d.id, url: url});
    return libs(false).then(function () { return toCanvas(d); }).then(function (c) {
      return new Promise(function (ok) { c.toBlob(ok, "image/jpeg", 0.9); });
    }).then(function (blob) {
      busy(btn, false);
      var file = new File([blob], fileName(d, "jpg"), {type: "image/jpeg"});
      if (navigator.canShare && navigator.canShare({files: [file]})) {
        return navigator.share({files: [file], title: d.id, text: text}).catch(function () {});
      }
      saveBlob(blob, file.name); toast(T("downloaded"), "ok");
    }).catch(function (e) { busy(btn, false); toast(e.message, "bad"); });
  }
  function copyLink(d) {
    var u = CERT.verifyUrl(d);
    (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { toast(T("copied"), "ok"); }).catch(function () { window.prompt("", u); });
  }

  /* ============================ CREATE ============================ */
  var F = Object.assign({lang: "kaa", tpl: "classic", type: "Achievement", title: "", sub: "", name: "", cls: "", reason: "", date: today(),
    signers: 2, mark: true, by: DEFAULT_BY, notes: "", mode: "one", list: ""}, LS.get("desk_form", {}));
  F.date = today(); F.name = ""; F.list = ""; F.cls = ""; F.title = ""; F.sub = ""; F.reason = ""; F.notes = "";
  var pvPage = 0, STU = window.DESK_STUDENTS || {};
  function nameOrder(n) { if (!LS.get("desk_first", true)) return n; var p = String(n).trim().split(/\s+/); return p.length > 1 ? p.slice(1).join(" ") + " " + p[0] : n; }
  function stuIndex() { var m = {}; Object.keys(STU).forEach(function (c) { STU[c].forEach(function (n) { m[nameOrder(n)] = c; }); }); return m; }
  function pickDialog() {
    var cls = Object.keys(STU); if (!cls.length) return;
    var cur = LS.get("desk_pick_cls", cls[0]); if (cls.indexOf(cur) < 0) cur = cls[0];
    var d = dialog(T("pick_h"), '<div class="row2"><div><label>' + T("pick_cls") + '</label><select id="pk-c">' + opts(cls, cur) + '</select></div><div><label class="chk" style="margin-top:30px"><input type="checkbox" id="pk-all"> ' + T("pick_all") + "</label></div></div>" +
      '<label class="chk"><input type="checkbox" id="pk-o"' + (LS.get("desk_first", true) ? " checked" : "") + "> " + T("pick_order") + '</label><div class="picklist" id="pk-l"></div><p class="hint">' + T("pick_src") + "</p>",
      [{label: T("cancel"), cls: "alt"}, {label: T("pick_add", {n: 0}), click: function (dd) {
        var c = $("#pk-c", dd).value, names = $$("#pk-l input:checked", dd).map(function (x) { return x.value; });
        if (!names.length) return;
        var lines = names.map(function (n) { return nameOrder(n) + "; " + c; }).join("\n");
        F.list = (F.list.trim() ? F.list.replace(/\s+$/, "") + "\n" : "") + lines; $("#f-list").value = F.list; changed("list"); dd.close();
      }}]);
    var addBtn = $(".df .btn:not(.alt)", d);
    function draw() {
      var c = $("#pk-c", d).value; LS.set("desk_pick_cls", c);
      $("#pk-l", d).innerHTML = (STU[c] || []).map(function (n, i) { return '<label class="chk"><input type="checkbox" value="' + esc(n) + '"> ' + esc(nameOrder(n)) + "</label>"; }).join("");
      $("#pk-all", d).checked = false; cnt();
      $$("#pk-l input", d).forEach(function (x) { x.onchange = cnt; });
    }
    function cnt() { addBtn.textContent = T("pick_add", {n: $$("#pk-l input:checked", d).length}); }
    $("#pk-c", d).onchange = draw;
    $("#pk-all", d).onchange = function () { var on = this.checked; $$("#pk-l input", d).forEach(function (x) { x.checked = on; }); cnt(); };
    $("#pk-o", d).onchange = function () { LS.set("desk_first", this.checked); draw(); };
    draw();
  }

  function createUI() {
    var p = $("#p-create");
    p.innerHTML =
      '<ol class="steps"><li><b>1</b>' + T("st1") + "</li><li><b>2</b>" + T("st2") + "</li><li><b>3</b>" + T("st3") + "</li><li><b>4</b>" + T("st4") + "</li></ol>" +
      '<div class="grid cgrid"><div class="card fcard">' +
      "<h2>" + T("new_cert") + "</h2>" +
      '<div class="seg" id="f-mode"><button type="button" data-v="one">' + T("one") + '</button><button type="button" data-v="list">' + T("many") + "</button></div>" +
      (TPLS_READY.length ? "<label>" + T("tpls") + ' <span class="hint">' + T("tpls_h") + '</span></label><div class="tpls" id="f-tpls">' +
        TPLS_READY.map(function (x) { return '<button type="button" data-id="' + x.id + '"' + (F.tplId == x.id ? ' class="on"' : "") + '><span class="ic">' + x.ic + "</span>" + esc(x.name[LI[UI]] || x.name[1]) + "</button>"; }).join("") + "</div>" : "") +
      "<label>" + T("cert_lang") + '</label><div class="seg" id="f-lang">' + LANGS.map(function (l) { return '<button type="button" data-v="' + l[0] + '">' + l[1] + "</button>"; }).join("") + "</div>" +
      "<label>" + T("design") + '</label><div class="designs' + (LS.get("desk_designs_all", false) ? " all" : "") + '" id="f-tpl">' + designsOrdered().map(function (d) { return '<button type="button" data-v="' + d[0] + '"' + (STD.indexOf(d[0]) < 0 ? ' class="dz-ex"' : "") + '><div class="sw sw-' + d[0] + '"></div><b>' + d[1] + "</b><span>" + d[2] + "</span></button>"; }).join("") + "</div>" +
      '<button type="button" class="dz-more" id="f-tpl-more"></button>' +
      '<label for="f-type">' + T("type") + '</label><select id="f-type">' + opts(TYPES, F.type, TY) + "</select>" +
      '<div class="row2"><div><label for="f-title">' + T("title") + ' <span class="hint">' + T("auto") + '</span></label><input type="text" id="f-title" maxlength="40"></div>' +
      '<div><label for="f-sub">' + T("subtitle") + ' <span class="hint">' + T("auto") + '</span></label><input type="text" id="f-sub" maxlength="80"></div></div>' +
      '<div id="one-box"><div class="row2 nrow"><div><label for="f-name">' + T("name") + '</label><input type="text" id="f-name" maxlength="80" autocomplete="off" list="stu-dl" placeholder="' + esc(T("name_ph")) + '"><datalist id="stu-dl"></datalist></div>' +
      '<div><label for="f-cls">' + T("cls") + ' <span class="hint">' + T("optional") + '</span></label><input type="text" id="f-cls" maxlength="6" placeholder="11A"></div></div></div>' +
      '<div id="list-box"><label for="f-list">' + T("list_lbl") + ' <span class="hint">' + T("list_hint") + "</span></label>" +
      (Object.keys(STU).length ? '<button type="button" class="btn alt sm" id="b-pick" style="margin-bottom:8px">' + T("from_cls") + "</button>" : "") +
      '<textarea id="f-list" rows="7" placeholder="Ayjamal Abdullaeva; 11A\nGulnur Abdullaeva; 10B; ..."></textarea><div id="list-info"></div></div>' +
      '<label for="f-reason">' + T("reason") + ' <span class="hint" id="reason-hint"></span></label><textarea id="f-reason" maxlength="400" rows="4"></textarea><div class="cnt" id="r-cnt"></div>' +
      '<div class="chips" id="ideas"></div>' +
      '<div class="row2"><div><label for="f-date">' + T("date") + '</label><input type="date" id="f-date"></div>' +
      '<div><label for="f-by-b">' + T("by") + '</label><select id="f-by" hidden>' + byOpts(F.by) + '</select><button type="button" class="pickbtn" id="f-by-b"></button></div></div>' +
      "<label>" + T("sign") + '</label><div class="seg" id="f-signers"><button type="button" data-v="2">' + T("sign2") + '</button><button type="button" data-v="3">' + T("sign3") + '</button><button type="button" data-v="1">' + T("sign1") + '</button></div><div class="hint" id="sg-h"></div>' +
      '<label class="chk"><input type="checkbox" id="f-mark"> ' + T("seal_chk") + "</label>" +
      '<label class="chk"><input type="checkbox" id="f-bg"> ' + T("bg_chk") + "</label>" +
      '<label for="f-notes">' + T("note") + ' <span class="hint">' + T("note_h") + '</span></label><input type="text" id="f-notes" maxlength="200">' +
      '<div class="acts sticky-acts"><button type="button" class="btn" id="b-save">' + T("save") + '</button><button type="button" class="btn alt" id="b-sample">' + T("sample") + "</button></div>" +
      '<div class="note">' + T("save_note") + "</div>" +
      "</div>" +
      '<div class="pv"><div class="pvbar"><h2 style="margin:0">' + T("preview") + '</h2><div class="pg" id="pv-pg"></div></div><div class="pvbox" id="pvbox"><div class="pvscale" id="pvscale"></div></div>' +
      '<div class="note">' + T("pv_note") + "</div></div></div>";

    function seg(id, key, cast) {
      $$("#" + id + " button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.dataset.v == String(F[key])));
        b.onclick = function () { F[key] = cast ? cast(b.dataset.v) : b.dataset.v; $$("#" + id + " button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); changed(key); };
      });
    }
    seg("f-mode", "mode"); seg("f-lang", "lang"); seg("f-tpl", "tpl"); seg("f-signers", "signers", Number); designsMore();
    $$("#f-tpls button").forEach(function (b) { b.onclick = function () { applyTemplate(b.dataset.id); }; });
    var fields = {"f-type": "type", "f-title": "title", "f-sub": "sub", "f-name": "name", "f-cls": "cls", "f-list": "list", "f-reason": "reason", "f-date": "date", "f-by": "by", "f-notes": "notes"};
    Object.keys(fields).forEach(function (id) {
      var el = $("#" + id), k = fields[id]; el.value = F[k];
      var on = function () { if (F[k] === el.value) return; F[k] = el.value; if (k == "by") autoSign(); changed(k); };
      el.addEventListener("input", on); el.addEventListener("change", on);   // some phones only send "change" for lists
    });
    // "Issued by": a searchable list (works the same on every computer and phone)
    function byLabel() { var s = roleOf(F.by); return esc(F.by == "Director" ? "Direktor" : F.by) + (s ? '<small>' + esc(s) + "</small>" : ""); }
    $("#f-by-b").innerHTML = byLabel();
    $("#f-by-b").onclick = function () {
      var all = ISSUERS.map(function (n) { return {n: n, s: n == "Director" ? "" : roleOf(n), g: 0}; }).concat(TCH.map(function (t) { return {n: t.n, s: t.s[UI] || t.s.en || "", g: 1}; }));
      var d = dialog(T("by"), '<input type="search" id="by-q" placeholder="' + esc(T("search")) + '" autocomplete="off"><div class="bylist" id="by-l"></div>', [{label: T("close"), cls: "alt"}]);
      function draw() {
        var q = $("#by-q", d).value.trim().toLowerCase(), g = -1, h = "";
        all.filter(function (x) { return !q || (x.n + " " + x.s).toLowerCase().indexOf(q) >= 0; }).forEach(function (x) {
          if (x.g != g) { g = x.g; h += '<div class="byg">' + T(g ? "grp_tch" : "grp_staff") + "</div>"; }
          h += '<button type="button" class="byi' + (x.n == F.by ? " on" : "") + '" data-v="' + esc(x.n) + '"><b>' + esc(x.n == "Director" ? "Direktor (F. Nizamatdinova)" : x.n) + "</b>" + (x.s ? "<span>" + esc(x.s) + "</span>" : "") + "</button>";
        });
        $("#by-l", d).innerHTML = h || '<p class="hint">' + T("nothing") + "</p>";
        $$("#by-l .byi", d).forEach(function (b) { b.onclick = function () {
          F.by = b.dataset.v; $("#f-by").innerHTML = byOpts(F.by); $("#f-by-b").innerHTML = byLabel(); autoSign(); changed("by"); d.close();
        }; });
      }
      $("#by-q", d).oninput = draw; draw(); if (window.innerWidth > 760) $("#by-q", d).focus();
    };
    // choosing a teacher in "Issued by" switches the signatures to "Director + teacher" (and back)
    function autoSign() {
      var want = teacherOf(F.by) ? 3 : leaderOf(F.by) && F.signers != 1 ? 2 : (F.signers == 3 ? 2 : F.signers);
      if (want == F.signers) return;
      F.signers = want; $$("#f-signers button").forEach(function (x) { x.setAttribute("aria-pressed", String(x.dataset.v == String(want))); });
    }
    $("#f-mark").checked = F.mark; $("#f-mark").onchange = function () { F.mark = this.checked; changed("mark"); };
    if (F.bg == null) F.bg = CERT.bgDefault(F.tpl);
    $("#f-bg").checked = F.bg; $("#f-bg").onchange = function () { F.bg = this.checked; changed("bg"); };
    $("#b-sample").onclick = function () { var l = formCerts(true); if (l.length) printCerts(l); };
    $("#b-save").onclick = saveDrafts;
    if ($("#b-pick")) $("#b-pick").onclick = pickDialog;
    var idx = stuIndex();
    $("#stu-dl").innerHTML = Object.keys(idx).map(function (n) { return '<option value="' + esc(n) + '">' + esc(idx[n]) + "</option>"; }).join("");
    $("#f-name").addEventListener("change", function () { var c = stuIndex()[this.value.trim()]; if (c && !F.cls) { F.cls = c; $("#f-cls").value = c; changed("cls"); } });
    changed("init");
  }
  function placeholders() {
    $("#f-title").placeholder = CERT.TX.title[F.lang];
    $("#f-sub").placeholder = (CERT.SUB[F.type] || CERT.SUB.Other)[F.lang];
    var idea = (CERT.IDEAS[F.type] || CERT.IDEAS.Other)[F.lang];
    $("#ideas").innerHTML = '<button type="button" class="chip">' + T("use") + esc(idea) + "</button>";
    $("#ideas .chip").onclick = function () { F.reason = idea; $("#f-reason").value = idea; changed("reason"); var t = $("#f-reason"); t.focus(); var i = idea.indexOf("___"); if (i >= 0) t.setSelectionRange(i, i + 3); };
    $("#reason-hint").textContent = F.mode == "list" ? T("reason_h2") : T("reason_h1");
  }
  function parseList() {
    var rows = [], errs = [];
    String(F.list || "").split(/\r?\n/).forEach(function (line, i) {
      if (!line.trim()) return;
      var p = (line.indexOf("\t") >= 0 ? line.split("\t") : line.split(";")).map(function (x) { return x.trim(); });
      var name = p[0] || "", cls = p[1] || "", reason = p.slice(2).join("; ").trim();
      if (name.length < 3) errs.push(T("line_short", {i: i + 1}));
      else if (cls && cls.length > 6) errs.push(T("line_cls", {i: i + 1, c: cls}));
      rows.push({name: name, cls: cls, reason: reason});
    });
    return {rows: rows, errs: errs};
  }
  /* ---------- ready-made templates (templates.js) ---------- */
  var TPLS_READY = window.DESK_TEMPLATES || [];
  function tplText(x, k, lang) { return x[k] ? (x[k][LI[lang]] || x[k][1] || "") : ""; }
  function applyTemplate(id) {
    var x = TPLS_READY.filter(function (t) { return t.id == id; })[0]; if (!x) return;
    F.tplId = id; F.tplLang = F.lang; F.tpl = x.tpl; F.type = x.type; F.nl = !!x.nl; F.bg = CERT.bgDefault(x.tpl);
    F.title = tplText(x, "title", F.lang); F.sub = tplText(x, "sub", F.lang); F.reason = tplText(x, "reason", F.lang);
    createUI();
    toast(T("tpl_done", {t: x.name[LI[UI]] || x.name[1]}), "ok");
    var r = $("#f-reason"), i = F.reason.indexOf("___"); if (r && i >= 0 && window.innerWidth > 760) { r.focus(); r.setSelectionRange(i, i + 3); }
  }
  // the certificate language changed: texts still as the template wrote them follow the new language
  function retranslate() {
    var x = TPLS_READY.filter(function (t) { return t.id == F.tplId; })[0]; if (!x || F.tplLang == F.lang) return;
    [["title", "f-title"], ["sub", "f-sub"], ["reason", "f-reason"]].forEach(function (k) {
      if (F[k[0]] == tplText(x, k[0], F.tplLang)) { F[k[0]] = tplText(x, k[0], F.lang); $("#" + k[1]).value = F[k[0]]; }
    });
    F.tplLang = F.lang;
  }
  function formCerts(sample) {
    var base = {lang: F.lang, tpl: F.tpl, type: F.type, title: F.title.trim(), sub: F.sub.trim(), date: F.date || today(), signers: F.signers, mark: F.mark, bg: F.bg, nl: F.nl, sample: sample, by: F.by};
    if (F.mode == "one") return [withTeacher(Object.assign({}, base, {name: F.name.trim(), cls: F.cls.trim(), reason: F.reason.trim()}))];
    return parseList().rows.map(function (r) { return withTeacher(Object.assign({}, base, {name: r.name, cls: r.cls, reason: r.reason || F.reason.trim()})); });
  }
  var pvTimer;
  function changed(k) {
    if (k == "tpl") { F.bg = CERT.bgDefault(F.tpl); if ($("#f-bg")) $("#f-bg").checked = F.bg; }
    if (k == "lang") retranslate();
    if (k == "type" && F.tplId) { F.tplId = null; F.nl = false; $$("#f-tpls button").forEach(function (b) { b.classList.remove("on"); }); }   // own choice: back to a normal certificate   // each design starts with its own emblem setting
    LS.set("desk_form", {lang: F.lang, tpl: F.tpl, type: F.type, signers: F.signers, mark: F.mark, bg: F.bg, by: F.by, mode: F.mode});
    $("#one-box").hidden = F.mode != "one"; $("#list-box").hidden = F.mode != "list";
    if ($("#sg-h")) $("#sg-h").textContent = F.signers == 3 && !teacherOf(F.by) ? T("sign3_h") : F.signers == 2 && !leaderOf(F.by) ? T("sign2_h") : "";
    if (k == "type" || k == "lang" || k == "mode" || k == "init") placeholders();
    if (F.mode == "list") {
      var pl = parseList();
      $("#list-info").innerHTML = '<div class="note' + (pl.errs.length ? " warn" : "") + '"><b>' + T("n_students", {n: pl.rows.length}) + "</b>" +
        (pl.errs.length ? "<br>" + pl.errs.slice(0, 5).map(esc).join("<br>") : "") + "</div>";
    }
    var n = (F.reason || "").length; $("#r-cnt").textContent = n + " / 400"; $("#r-cnt").className = "cnt" + (n > 300 ? " hi" : "");
    clearTimeout(pvTimer); pvTimer = setTimeout(preview, k == "init" ? 0 : 120);
  }
  function preview() {
    var list = formCerts(true);
    if (!list.length) list = [{name: "", lang: F.lang, tpl: F.tpl, type: F.type, signers: F.signers, mark: F.mark, date: F.date, sample: true}];
    if (pvPage >= list.length) pvPage = list.length - 1; if (pvPage < 0) pvPage = 0;
    var sc = $("#pvscale"); sc.innerHTML = "";
    var el = CERT.render(list[pvPage]); sc.appendChild(el); CERT.fit(el); scalePreview();
    $("#pv-pg").innerHTML = list.length > 1 ? '<button type="button" class="btn alt sm" id="pv-prev" aria-label="‹">‹</button>' + (pvPage + 1) + " / " + list.length + '<button type="button" class="btn alt sm" id="pv-next" aria-label="›">›</button>' : "";
    if (list.length > 1) {
      $("#pv-prev").onclick = function () { pvPage = (pvPage - 1 + list.length) % list.length; preview(); };
      $("#pv-next").onclick = function () { pvPage = (pvPage + 1) % list.length; preview(); };
    }
  }
  function scalePreview() {
    var box = $("#pvbox"), sc = $("#pvscale"), c = sc && $(".cert", sc); if (!c || !box || !box.clientWidth) return;
    var pad = window.innerWidth < 760 ? 12 : 28, w = box.clientWidth - pad, s = w / c.offsetWidth;
    sc.style.transform = "scale(" + s + ")"; sc.style.height = "0"; box.style.height = (c.offsetHeight * s + pad) + "px";
  }
  function saveDrafts() {
    var list = formCerts(false), btn = $("#b-save");
    if (!list.length || list.some(function (c) { return c.name.length < 3; })) return toast(F.mode == "one" ? T("e_name") : T("e_list"), "bad");
    if (F.mode == "list" && parseList().errs.length) return toast(T("e_lines"), "bad");
    if (list.some(function (c) { return !c.reason; })) return toast(T("e_reason"), "bad");
    if (list.some(function (c) { return c.reason.indexOf("___") >= 0; })) return toast(T("e_blank"), "bad");
    var payload = list.map(function (c) { return {name: c.name, cls: c.cls, type: F.type, reason: c.reason, date: c.date, by: F.by, lang: F.lang, tpl: packTpl(F), notes: F.notes.trim()}; });
    var go = function () {
      busy(btn, true, T("saving"));
      API.call("issue", {certs: payload}).then(function (r) {
        busy(btn, false);
        var done = r.certs.map(function (x, i) { return Object.assign({}, list[i], {id: x.id, code: x.code, sample: false}); });
        if (F.reqId && done.length == 1 && window.DESK_HOOK && DESK_HOOK.issued) DESK_HOOK.issued(F.reqId, done[0].id);
        F.reqId = null;
        REG.loaded = false;
        F.name = ""; F.cls = ""; F.list = ""; $("#f-name").value = ""; $("#f-cls").value = ""; $("#f-list").value = ""; changed("name");
        var d = dialog(T("saved_h", {n: done.length}),
          "<p>" + T("saved_p") + '</p><table class="bt"><tr><th>' + T("no") + "</th><th>" + T("code") + "</th><th>" + T("k_name") + "</th><th></th></tr>" +
          done.map(function (x, i) { return "<tr><td><b>" + x.id + "</b></td><td>" + x.code + "</td><td>" + esc(x.name) + '</td><td><button type="button" class="btn alt sm" data-pdf="' + i + '">PDF</button></td></tr>'; }).join("") + "</table>" +
          '<div class="note">' + T("next") + "</div>",
          (done.length > 1 ? [{label: T("pdf_all"), cls: "alt", click: function (dd, x) { downloadAllPDF(done, x); }}] : []).concat(
          [{label: T("print_now"), click: function (dd) { dd.close(); printCerts(done); }}, {label: T("later"), cls: "alt"}]));
        $$("[data-pdf]", d).forEach(function (b) { b.onclick = function () { downloadPDF(done[+b.dataset.pdf], b); }; });
      }).catch(function (e) { busy(btn, false); toast(e.message, "bad"); });
    };
    var ask = function () {
      if (list.length > 1) dialog(T("confirm_many", {n: list.length}), "<p>" + T("confirm_many_p") + "</p>", [{label: T("cancel"), cls: "alt"}, {label: T("save"), click: function (d) { d.close(); go(); }}]);
      else go();
    };
    var dups = findDups(list);
    if (dups.length) dialog(T("dup_h", {n: dups.length}), "<p>" + T("dup_p") + '</p><ul class="dups">' +
      dups.map(function (x) { return "<li>" + esc(x.name) + " — " + (x.id ? "<b>" + esc(x.id) + "</b>" : T("dup_twice")) + "</li>"; }).join("") + "</ul>",
      [{label: T("cancel"), cls: "alt"}, {label: T("dup_go"), click: function (d) { d.close(); ask(); }}]);
    else ask();
  }
  // same student + same reason as a certificate already in the register (not cancelled/revoked), or twice in this list
  function dupKey(c) { var n = function (v) { return String(v || "").toLowerCase().replace(/\s+/g, " ").trim(); }; return n(c.name) + "|" + n(c.reason); }
  function findDups(list) {
    var seen = {}, out = [];
    (REG.all || []).forEach(function (x) { if (x.status != "Cancelled" && x.status != "Revoked") seen[dupKey(x)] = x.id; });
    list.forEach(function (c) { var k = dupKey(c); if (seen[k]) out.push({name: c.name, id: seen[k] === true ? "" : seen[k]}); else seen[k] = true; });
    return out;
  }

  /* ============================ REGISTER ============================ */
  var REG = {all: [], loaded: false, filter: "Draft", q: "", sel: {}};
  function registerUI() {
    var p = $("#p-register");
    p.innerHTML = '<div class="rtools"><div class="fchips" id="r-f"></div><input type="search" id="r-q" placeholder="' + esc(T("search")) + '">' +
      '<button type="button" class="btn alt sm" id="r-reload">↻ ' + T("refresh") + "</button>" +
      (API.admin() ? '<button type="button" class="btn alt sm" id="r-book">📖 ' + T("bk_btn") + "</button>" : "") + ("BarcodeDetector" in window ? '<button type="button" class="btn alt sm" id="r-scan">📷 ' + T("scan") + "</button>" : "") + "</div>" +
      '<div class="list" id="r-list"><div class="empty"><span class="spin"></span> ' + T("loading") + '</div></div><div id="r-sel"></div>';
    $("#r-q").value = REG.q;
    $("#r-q").oninput = function () { REG.q = this.value.trim().toLowerCase(); drawList(); };
    $("#r-reload").onclick = function () { loadReg(true); };
    if ($("#r-book")) $("#r-book").onclick = bookDialog;
    if ($("#r-scan")) $("#r-scan").onclick = scanQR;
    if (REG.loaded) drawList();
  }
  /* Register book: every certificate of a year except drafts, as a printed list for the director to sign and file.
     It goes through the browser's print window (choose "Save as PDF" there for a PDF), so the text is real text. */
  function certYear(x) { return String(x.id || "").slice(4, 8); }
  function bookDialog() {
    var ys = {}; REG.all.forEach(function (x) { if (x.status != "Draft") ys[certYear(x)] = 1; });
    var years = Object.keys(ys).sort().reverse();
    if (!years.length) return toast(T("bk_none"), "bad");
    dialog(T("bk_h"), "<p>" + T("bk_p") + "</p><label>" + T("bk_year") + '</label><select id="bk-y">' + years.map(function (y) { return "<option>" + esc(y) + "</option>"; }).join("") + "</select>",
      [{label: T("cancel"), cls: "alt"}, {label: T("print_now"), click: function (dd) { var y = $("#bk-y", dd).value; dd.close(); printBook(y); }}]);
  }
  function printBook(year) {
    var rows = REG.all.filter(function (x) { return x.status != "Draft" && certYear(x) == year; }).sort(function (a, b) { return a.id < b.id ? -1 : 1; });
    var n = {Valid: 0, Revoked: 0, Cancelled: 0}; rows.forEach(function (x) { if (n[x.status] != null) n[x.status]++; });
    var th = ["#", T("no"), T("k_name"), T("pick_cls"), T("k_type"), T("k_reason"), T("date"), T("bk_status"), T("k_stamped")];
    var box = $("#print");
    box.innerHTML = '<div class="book"><h1>' + esc(T("bk_title", {y: year})) + '</h1><div class="bk-sub">' + esc(CERT.school(UI)) + " · " + esc(T("bk_printed", {d: CERT.fmtDate(today())})) + "</div>" +
      "<table><colgroup>" + th.map(function (h, i) { return '<col class="c' + (i + 1) + '">'; }).join("") + "</colgroup><thead><tr>" + th.map(function (h) { return "<th>" + esc(h) + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (x, i) {
        return "<tr><td>" + (i + 1) + '</td><td class="bk-no">' + esc(x.id) + "</td><td>" + esc(x.name) + "</td><td>" + esc(x.cls || "") + "</td><td>" + esc(TY(x.type)) + "</td><td>" + esc(x.reason) +
          "</td><td>" + esc(CERT.fmtDate(x.date)) + "</td><td>" + esc(T("s_" + x.status)) + (x.status != "Valid" && x.noteDate ? " " + esc(CERT.fmtDate(x.noteDate)) : "") +
          "</td><td>" + (x.stamped ? esc(CERT.fmtDate(x.stamped.slice(0, 10))) + (x.confirmedBy ? ", " + esc(x.confirmedBy) : "") : "") + "</td></tr>";
      }).join("") + "</tbody></table>" +
      '<div class="bk-foot"><div>' + esc(T("bk_total", {n: rows.length})) + " · " + esc(T("s_Valid")) + ": " + n.Valid + " · " + esc(T("s_Revoked")) + ": " + n.Revoked + " · " + esc(T("s_Cancelled")) + ": " + n.Cancelled +
      "</div><div>" + esc(T("bk_gap")) + '</div><div class="bk-sign"><span>' + esc(CERT.TX.dirRole[UI]) + ": <i>&nbsp;</i> " + esc(CERT.TX.dirName[UI]) + "</span><span>" + esc(CERT.TX.seal[UI]) + "</span><span>" + esc(T("bk_date")) + ": <i>&nbsp;</i></span></div></div></div>";
    setTimeout(function () { window.print(); }, 60);
  }
  function loadReg(force) {
    if (REG.loaded && !force) { drawList(); return Promise.resolve(); }
    if ($("#r-list")) $("#r-list").innerHTML = '<div class="empty"><span class="spin"></span> ' + T("loading") + "</div>";
    return API.call("list").then(function (r) { REG.all = r.certs; REG.loaded = true; REG.sel = {}; drawList(); if ($("#p-stats") && !$("#p-stats").hidden) statsUI(); })
      .catch(function (e) { if ($("#r-list")) $("#r-list").innerHTML = '<div class="empty">' + esc(T("load_err", {e: e.message})) + "</div>"; });
  }
  function counts() { var c = {All: REG.all.length, Draft: 0, Valid: 0, Cancelled: 0, Revoked: 0}; REG.all.forEach(function (x) { if (c[x.status] != null) c[x.status]++; }); return c; }
  function drawList() {
    if (!$("#r-list")) return;
    var c = counts();
    $$(".tab-reg .ct").forEach(function (b) { b.textContent = c.Draft; b.hidden = !c.Draft; });
    $("#r-f").innerHTML = ["Draft", "Valid", "Revoked", "Cancelled", "All"].map(function (k) { return '<button type="button" data-v="' + k + '" aria-pressed="' + (REG.filter == k) + '">' + T("f_" + k) + "<span>" + c[k] + "</span></button>"; }).join("");
    $$("#r-f button").forEach(function (b) { b.onclick = function () { REG.filter = b.dataset.v; REG.sel = {}; drawList(); }; });
    var rows = REG.all.filter(function (x) {
      if (REG.filter != "All" && x.status != REG.filter) return false;
      if (!REG.q) return true;
      return [x.id, x.name, x.cls, x.reason, x.type, TY(x.type)].join(" ").toLowerCase().indexOf(REG.q) >= 0;
    });
    if (!rows.length) {
      $("#r-list").innerHTML = '<div class="empty">' + (REG.filter == "Draft" && !REG.q ? T("none_wait") : T("nothing")) + "</div>";
    } else {
      $("#r-list").innerHTML = rows.map(function (x) {
        var a = [];
        if (x.status == "Draft") a = [API.admin() ? '<button class="btn sm ok" data-a="confirm">' + T("a_confirm") + "</button>" : "", '<button class="btn sm alt" data-a="print">' + T("a_print") + "</button>", '<button class="btn sm alt" data-a="pdf">PDF</button>', (API.admin() || x.mine ? '<button class="btn sm alt" data-a="edit">' + T("a_edit") + "</button>" : ""), (API.admin() || x.mine ? '<button class="btn sm alt" data-a="cancel">' + T("a_cancel") + "</button>" : "")];
        else if (x.status == "Valid") a = ['<button class="btn sm ok" data-a="send">✈ ' + T("a_send") + "</button>", '<button class="btn sm alt" data-a="pdf">PDF</button>', '<button class="btn sm alt" data-a="view">' + T("a_view") + "</button>", '<button class="btn sm alt" data-a="print">' + T("a_print2") + "</button>", API.admin() ? '<button class="btn sm alt" data-a="revoke">' + T("a_revoke") + "</button>" : ""];
        if (x.status == "Draft" && PORTAL && !API.admin() && x.mine) a.splice(1, 0, x.req ? '<span class="asked">' + T("asked") + "</span>" : '<button class="btn sm ok" data-a="ask">' + T("a_ask") + "</button>");
        if (x.status == "Cancelled" && API.admin()) a.push('<button class="btn sm alt" data-a="del">' + T("a_del") + "</button>");
        a.push('<button class="btn sm alt" data-a="details">' + T("a_details") + "</button>");
        return '<div class="it' + (REG.sel[x.id] ? " sel" : "") + '" data-id="' + esc(x.id) + '"><input type="checkbox" aria-label="' + esc(x.id) + '"' + (REG.sel[x.id] ? " checked" : "") + ">" +
          '<div class="id">' + esc(x.id) + "<small>" + esc(CERT.fmtDate(x.date)) + "</small></div>" +
          '<div class="who"><span class="nm">' + esc(x.name) + "</span>" + (x.cls ? " · " + esc(x.cls) : "") + '<span class="badge b-' + esc(x.status) + '">' + esc(T("s_" + x.status)) + "</span>" + (x.status == "Draft" && x.req && API.admin() ? '<span class="badge b-req">' + esc(T("req_badge")) + "</span>" : "") +
          '<div class="ds">' + esc(TY(x.type)) + " — " + esc(x.reason) + "</div></div>" +
          '<div class="ia">' + a.join("") + "</div></div>";
      }).join("");
      $$("#r-list .it").forEach(function (it) {
        var x = find(it.dataset.id);
        $("input", it).onchange = function () { if (this.checked) REG.sel[x.id] = x; else delete REG.sel[x.id]; it.classList.toggle("sel", this.checked); selBar(); };
        $$("[data-a]", it).forEach(function (b) { b.onclick = function () { ACT[b.dataset.a](x, b); }; });
      });
    }
    selBar();
  }
  function find(id) { return REG.all.filter(function (y) { return y.id == id; })[0]; }
  function selBar() {
    var s = Object.keys(REG.sel).map(function (k) { return REG.sel[k]; }), drafts = s.filter(function (x) { return x.status == "Draft"; }),
        gone = s.filter(function (x) { return x.status == "Cancelled"; }), live = s.filter(function (x) { return !dead(x); });
    $("#r-sel").innerHTML = s.length ? '<div class="selbar"><b>' + T("selected", {n: s.length}) + "</b>" +
      (live.length ? '<button class="btn sm alt" id="s-print">' + T("sel_print", {n: live.length}) + "</button>" : "") +
      (live.length > 1 ? '<button class="btn sm alt" id="s-pdf">' + T("sel_pdf", {n: live.length}) + "</button>" : "") +
      (drafts.length && API.admin() ? '<button class="btn sm ok" id="s-conf">' + T("sel_conf", {n: drafts.length}) + "</button>" : "") +
      (gone.length && API.admin() ? '<button class="btn sm bad" id="s-del">' + T("sel_del", {n: gone.length}) + "</button>" : "") +
      '<button class="btn sm alt" id="s-clear">' + T("sel_clear") + "</button>" +
      (live.length < s.length ? '<span class="selnote">' + T("sel_dead", {n: s.length - live.length}) + "</span>" : "") + "</div>" : "";
    if (!s.length) return;
    if ($("#s-print")) $("#s-print").onclick = function () { printCerts(live.map(certData)); };
    if ($("#s-pdf")) $("#s-pdf").onclick = function () { downloadAllPDF(live.map(certData), this); };
    $("#s-clear").onclick = function () { REG.sel = {}; drawList(); };
    if ($("#s-del")) $("#s-del").onclick = function () { askDelete(gone); };
    if ($("#s-conf")) $("#s-conf").onclick = function () { bulkConfirm(drafts); };
  }
  function replace(cert) { REG.all = REG.all.map(function (x) { return x.id == cert.id ? cert : x; }); delete REG.sel[cert.id]; drawList(); }
  function kv(x) {
    return '<dl class="kv"><dt>' + T("k_no") + "</dt><dd>" + esc(x.id) + "</dd><dt>" + T("k_code") + "</dt><dd>" + esc(x.code || "—") + "</dd><dt>" + T("k_name") + "</dt><dd>" + esc(x.name) + (x.cls ? " · " + esc(x.cls) : "") +
      "</dd><dt>" + T("k_type") + "</dt><dd>" + esc(TY(x.type)) + "</dd><dt>" + T("k_reason") + "</dt><dd>" + esc(x.reason) + "</dd><dt>" + T("k_date") + "</dt><dd>" + esc(CERT.fmtDate(x.date)) + "</dd></dl>";
  }
  function compress(file) {
    return new Promise(function (ok, no) {
      var img = new Image(), url = URL.createObjectURL(file);
      img.onload = function () {
        var m = 1600, w = img.naturalWidth, h = img.naturalHeight, s = Math.min(1, m / Math.max(w, h)), c = document.createElement("canvas");
        c.width = Math.round(w * s); c.height = Math.round(h * s); c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url); ok(c.toDataURL("image/jpeg", 0.82));
      };
      img.onerror = function () { no(new Error("?")); };
      img.src = url;
    });
  }
  /* Actions that cannot be undone (revoke a valid certificate, delete) ask for the admin's own portal password again.
     The password is checked by the login service with a throw-away client, so the page's own session is not touched and
     nothing is kept. This stops a person at an open computer; it is a check in the page, not in the database. */
  function pwField() {
    if (!PORTAL) return "";
    return "<label for=\"v-pw\">" + T("pw_label") + ' <span class="hint">' + T("pw_hint") + '</span></label><input type="password" id="v-pw" autocomplete="off" readonly maxlength="200">';
  }
  function pwWire(dd) { var f = $("#v-pw", dd); if (f) f.addEventListener("focus", function () { f.removeAttribute("readonly"); }); }   // readonly until touched: browsers do not prefill it
  function pwCheck(dd) {
    var f = $("#v-pw", dd); if (!f) return Promise.resolve();
    var pw = f.value; if (!pw) return Promise.reject(new Error(T("pw_need")));
    return sb.auth.getSession().then(function (res) {
      var u = res && res.data && res.data.session && res.data.session.user;
      if (!u) throw new Error(T("pw_bad"));
      if (!u.email) throw new Error(T("pw_none"));
      var tmp = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY, {auth: {persistSession: false, autoRefreshToken: false, detectSessionInUrl: false, storageKey: "kq-pwcheck"}});
      return tmp.auth.signInWithPassword({email: u.email, password: pw}).then(function (r) {
        f.value = "";
        if (r.error || !r.data || !r.data.user || r.data.user.id != u.id) {
          var m = String(r.error && (r.error.message || "") || "").toLowerCase(), st = r.error && r.error.status;
          throw new Error(st == 429 || m.indexOf("rate") >= 0 || m.indexOf("too many") >= 0 ? T("pw_wait") : T("pw_bad"));
        }
        try { tmp.auth.signOut({scope: "local"}).catch(function () {}); } catch (e) {}   // ends only this extra sign-in, never the page's session
      });
    });
  }
  var ACT = {
    print: function (x) { printCerts([certData(x)]); },
    pdf: function (x, b) { downloadPDF(certData(x), b); },
    share: function (x, b) { shareCert(certData(x), b); },
    send: function (x) { sendDialog(certData(x)); },
    view: function (x) { window.open(CERT.verifyUrl(x), "_blank", "noopener"); },
    // a teacher tells the admin "the paper is signed and stamped, please confirm" (portal/sql/76-cert-stamp-request.sql)
    ask: function (x) {
      dialog(T("ask_h", {id: esc(x.id)}), "<p>" + T("ask_p") + "</p>" + kv(x),
        [{label: T("cancel"), cls: "alt"}, {label: T("ask_go"), cls: "ok", click: function (dd, b) {
          busy(b, true);
          API.call("request", {id: x.id}).then(function () { x.req = true; dd.close(); drawList(); toast(T("ask_done"), "ok"); })
            .catch(function (e) { busy(b, false); toast(e.message, "bad"); });
        }}]);
    },
    details: function (x) {
      var t = unpackTpl(x.tpl), dn = {}; designs().forEach(function (d) { dn[d[0]] = d[1]; });
      var d = dialog(esc(x.id) + ' <span class="badge b-' + esc(x.status) + '">' + esc(T("s_" + x.status)) + "</span>", kv(x) +
        '<dl class="kv" style="margin-top:10px"><dt>' + T("k_lang") + "</dt><dd>" + esc(x.lang || "—") + "</dd><dt>" + T("k_design") + "</dt><dd>" + esc(dn[t.tpl]) + " · " + (t.signers == 1 ? T("sign1") : t.signers == 3 ? T("sign3") : T("sign2")) +
        "</dd><dt>" + T("k_by") + "</dt><dd>" + esc(x.by || "—") + "</dd><dt>" + T("k_created") + "</dt><dd>" + esc(x.created || "—") + "</dd><dt>" + T("k_stamped") + "</dt><dd>" + esc(x.stamped || "—") + (x.confirmedBy ? " · " + esc(x.confirmedBy) : "") +
        "</dd><dt>" + T("k_pub") + "</dt><dd>" + (x.pub ? T("yes") : "—") + "</dd><dt>" + T("k_photo") + "</dt><dd>" + (x.photo ? '<a href="' + esc(x.photo) + '" target="_blank" rel="noopener">' + T("open") + "</a>" : "—") +
        "</dd><dt>" + T("k_note") + "</dt><dd>" + esc(x.notes || "—") + "</dd><dt>" + T("k_snote") + "</dt><dd>" + esc(x.note || "—") + "</dd></dl>" +
        (x.status == "Valid" ? '<div class="acts"><button class="btn sm alt" id="dd-link">🔗 ' + T("a_link") + "</button></div>" : "") +
        (dead(x) && x.name != "—" ? '<div class="acts"><button class="btn sm alt" id="dd-arch">🗄 ' + T("a_archive") + '</button></div><p class="hint">' + T("a_archive_h") + "</p>" : ""), [{label: T("close"), cls: "alt"}]);
      if ($("#dd-link", d)) $("#dd-link", d).onclick = function () { copyLink(x); };
      if ($("#dd-arch", d)) $("#dd-arch", d).onclick = function () { d.close(); printCerts([certData(x)]); };
    },
    confirm: function (x) {
      var photo = null;
      var d = dialog(T("c_title"), kv(x) +
        '<label class="chk big"><input type="checkbox" id="c-ok"> <span>' + T("c_chk", {id: esc(x.id)}) + "</span></label>" +
        '<label for="c-by">' + T("c_by") + '</label><select id="c-by">' + issuerOpts("Director") + "</select>" +
        '<label for="c-ph">' + T("c_photo") + ' <span class="hint">' + T("c_photo_h") + '</span></label><input type="file" id="c-ph" accept="image/*" capture="environment"><img id="c-pv" class="photo-pv" hidden alt="">' +
        '<label class="chk"><input type="checkbox" id="c-pub" checked> ' + T("c_pub") + "</label>",
        [{label: T("cancel"), cls: "alt"}, {label: T("c_go"), cls: "ok", click: function (dd, b) {
          if (!$("#c-ok", dd).checked) return toast(T("c_tick"), "bad");
          busy(b, true);
          API.call("confirm", {id: x.id, code: x.code, by: $("#c-by", dd).value, pub: $("#c-pub", dd).checked, photo: photo})
            .then(function (r) { dd.close(); replace(r.cert); toast(T("c_done", {id: x.id}), "ok"); if (r.cert.pub) sendDialog(certData(r.cert)); })
            .catch(function (e) { busy(b, false); toast(e.message, "bad"); });
        }}]);
      $("#c-ph", d).onchange = function () {
        var f = this.files[0]; if (!f) { photo = null; $("#c-pv", d).hidden = true; return; }
        compress(f).then(function (u) { photo = u; $("#c-pv", d).src = u; $("#c-pv", d).hidden = false; }).catch(function (e) { toast(e.message, "bad"); });
      };
    },
    edit: function (x) {
      var t = unpackTpl(x.tpl);
      setTimeout(function () { var sel = $("dialog #e-tpl"); if (sel) sel.addEventListener("change", function () { $("dialog #e-bg").checked = CERT.bgDefault(sel.value); }); }, 0);
      dialog(T("edit_h", {id: esc(x.id)}), '<div class="note warn">' + T("edit_warn") + "</div>" +
        "<label>" + T("name") + '</label><input type="text" id="e-name" maxlength="80" value="' + esc(x.name) + '">' +
        '<div class="row2"><div><label>' + T("cls") + '</label><input type="text" id="e-cls" maxlength="6" value="' + esc(x.cls) + '"></div><div><label>' + T("date") + '</label><input type="date" id="e-date" value="' + esc(x.date) + '"></div></div>' +
        "<label>" + T("type") + '</label><select id="e-type">' + opts(TYPES, x.type, TY) + "</select>" +
        "<label>" + T("reason") + '</label><textarea id="e-reason" maxlength="400" rows="4">' + esc(x.reason) + "</textarea>" +
        '<div class="row2"><div><label>' + T("cert_lang") + '</label><select id="e-lang">' + opts(LANGS, x.lang || "kaa") + "</select></div><div><label>" + T("design") + '</label><select id="e-tpl">' + opts(designs().map(function (d) { return [d[0], d[1]]; }), t.tpl) + "</select></div></div>" +
        '<div class="row2"><div><label>' + T("by") + '</label><select id="e-by">' + byOpts(x.by) + "</select></div><div><label>" + T("sign") + '</label><select id="e-sg">' + opts([[2, T("sign2")], [3, T("sign3")], [1, T("sign1")]], t.signers) + "</select></div></div>" +
        '<label class="chk"><input type="checkbox" id="e-bg"' + (t.bg ? " checked" : "") + "> " + T("bg_chk") + "</label>",
        [{label: T("cancel"), cls: "alt"}, {label: T("save_ch"), click: function (dd, b) {
          var g = function (i) { return $(i, dd).value.trim(); };
          if (g("#e-name").length < 3) return toast(T("e_name"), "bad");
          t.tpl = g("#e-tpl"); t.signers = Number(g("#e-sg")) || 2; t.bg = $("#e-bg", dd).checked; busy(b, true, T("saving"));
          API.call("edit", {id: x.id, cert: {name: g("#e-name"), cls: g("#e-cls"), date: g("#e-date"), type: g("#e-type"), reason: g("#e-reason"), lang: g("#e-lang"), by: g("#e-by"), tpl: packTpl(t)}})
            .then(function (r) { dd.close(); replace(r.cert); toast(T("saved"), "ok"); })
            .catch(function (e) { busy(b, false); toast(e.message, "bad"); });
        }}]);
    },
    del: function (x) { askDelete([x]); },
    cancel: function (x) {
      dialog(T("x_title", {id: esc(x.id)}), "<p>" + T("x_p", {id: esc(x.id)}) + "</p>" +
        "<label>" + T("why") + '</label><input type="text" id="x-r" maxlength="150">',
        [{label: T("keep"), cls: "alt"}, {label: T("x_go"), cls: "bad", click: function (dd, b) {
          busy(b, true); API.call("cancel", {id: x.id, reason: $("#x-r", dd).value}).then(function (r) { dd.close(); replace(r.cert); toast(T("x_done", {id: x.id})); })
            .catch(function (e) { busy(b, false); toast(e.message, "bad"); });
        }}]);
    },
    revoke: function (x) {
      var rd = dialog(T("r_title", {id: esc(x.id)}), '<div class="note bad">' + T("r_warn") + "</div>" + kv(x) +
        "<label>" + T("r_reason") + '</label><input type="text" id="v-r" maxlength="150">' +
        "<label>" + T("r_type", {id: esc(x.id)}) + '</label><input type="text" id="v-id" autocomplete="off" autocapitalize="characters">' + pwField(),
        [{label: T("r_keep"), cls: "alt"}, {label: T("r_go"), cls: "bad", click: function (dd, b) {
          if ($("#v-id", dd).value.trim().toUpperCase() != x.id) return toast(T("r_mismatch"), "bad");
          if ($("#v-r", dd).value.trim().length < 3) return toast(T("e_reason"), "bad");
          var reason = $("#v-r", dd).value;
          busy(b, true); pwCheck(dd).then(function () { return API.call("revoke", {id: x.id, reason: reason}); }).then(function (r) { dd.close(); replace(r.cert); toast(T("r_done", {id: x.id})); })
            .catch(function (e) { busy(b, false); toast(e.message, "bad"); });
        }}]);
      pwWire(rd);
    }
  };
  // cancelled certificates only (admin): erased from the register for good; the number stays taken (portal/sql/74-cert-delete.sql)
  function askDelete(list) {
    var dd0 = dialog(T("del_h", {n: list.length}), '<div class="note bad">' + T("del_p") + "</div>" +
      '<table class="bt"><tr><th>' + T("no") + "</th><th>" + T("k_name") + "</th></tr>" + list.map(function (x) { return "<tr><td>" + esc(x.id) + "</td><td>" + esc(x.name) + "</td></tr>"; }).join("") + "</table>" + pwField(),
      [{label: T("cancel"), cls: "alt"}, {label: T("sel_del", {n: list.length}), cls: "bad", click: function (dd, b) {
        busy(b, true);
        pwCheck(dd).then(function () { return API.call("delete", {ids: list.map(function (x) { return x.id; })}); }).then(function (r) {
          var gone = {}; (r.deleted || []).forEach(function (id) { gone[id] = 1; });
          REG.all = REG.all.filter(function (x) { return !gone[x.id]; }); Object.keys(gone).forEach(function (id) { delete REG.sel[id]; });
          dd.close(); drawList(); toast(T("del_done", {n: (r.deleted || []).length}), "ok");
        }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      }}]);
    pwWire(dd0);
  }
  function bulkConfirm(list) {
    dialog(T("c_bulk", {n: list.length}),
      '<table class="bt"><tr><th>' + T("no") + "</th><th>" + T("k_name") + "</th></tr>" + list.map(function (x) { return "<tr><td>" + esc(x.id) + "</td><td>" + esc(x.name) + "</td></tr>"; }).join("") + "</table>" +
      '<label class="chk big"><input type="checkbox" id="m-ok"> <span>' + T("c_bulk_chk", {n: list.length}) + "</span></label>" +
      "<label>" + T("c_by") + '</label><select id="m-by">' + issuerOpts("Director") + '</select><div class="note">' + T("c_bulk_tip") + '</div><div id="m-pr"></div>',
      [{label: T("cancel"), cls: "alt"}, {label: T("c_all"), cls: "ok", click: function (dd, b) {
        if (!$("#m-ok", dd).checked) return toast(T("c_tick"), "bad");
        busy(b, true); var i = 0, fails = [];
        (function next() {
          if (i >= list.length) {
            dd.close(); REG.sel = {}; loadReg(true);
            return toast(fails.length ? T("c_some", {ok: list.length - fails.length, bad: fails.length, ids: fails.join(", ")}) : T("c_all_ok", {n: list.length}), fails.length ? "bad" : "ok");
          }
          var x = list[i++]; $("#m-pr", dd).innerHTML = '<div class="note">' + i + " / " + list.length + " … " + esc(x.id) + "</div>";
          API.call("confirm", {id: x.id, code: x.code, by: $("#m-by", dd).value, pub: true}).catch(function () { fails.push(x.id); }).then(next);
        })();
      }}]);
  }
  function openConfirm(id) {
    var tried = false, go = function () {
      var x = find(id);
      if (!x && !tried) { tried = true; return loadReg(true).then(go); }
      if (!x) return toast(T("not_in_reg", {id: id}), "bad");
      tab("register"); REG.filter = "All"; REG.q = id.toLowerCase(); $("#r-q").value = id; drawList();
      if (x.status == "Draft") ACT.confirm(x);
    };
    REG.loaded ? go() : loadReg(true).then(go);
  }
  function scanQR() {
    var stream, stop = false;
    var d = dialog(T("scan_h"), '<video class="scan" playsinline muted></video><p class="hint">' + T("scan_p") + "</p>", [{label: T("close"), cls: "alt"}]);
    d.addEventListener("close", function () { stop = true; if (stream) stream.getTracks().forEach(function (t) { t.stop(); }); });
    var det = new window.BarcodeDetector({formats: ["qr_code"]}), v = $("video", d);
    navigator.mediaDevices.getUserMedia({video: {facingMode: "environment"}}).then(function (s) {
      stream = s; v.srcObject = s; v.play();
      (function loop() {
        if (stop) return;
        det.detect(v).then(function (r) {
          var m = r.length && String(r[0].rawValue).match(/id=(KQM-\d{4}-\d{4})/i);
          if (!m) return setTimeout(loop, 250);
          d.close(); openConfirm(m[1].toUpperCase());
        }).catch(function () { setTimeout(loop, 400); });
      })();
    }).catch(function () { d.close(); toast(T("no_cam"), "bad"); });
  }

  /* ============================ STATISTICS ============================ */
  function bars(rows, total) {
    if (!rows.length) return '<p class="hint">' + T("no_data") + "</p>";
    var max = Math.max.apply(null, rows.map(function (r) { return r[1]; })) || 1;
    return '<div class="bars">' + rows.map(function (r) {
      return '<div class="st-bar"><span class="bl">' + esc(r[0]) + '</span><span class="bt2"><i style="width:' + Math.max(2, r[1] / max * 100) + '%"></i></span><span class="bv">' + r[1] + "</span></div>";
    }).join("") + "</div>";
  }
  function tally(list, key) { var m = {}; list.forEach(function (x) { var k = key(x); if (k) m[k] = (m[k] || 0) + 1; }); return Object.keys(m).map(function (k) { return [k, m[k]]; }).sort(function (a, b) { return b[1] - a[1]; }); }
  function statsUI() {
    var p = $("#p-stats");
    if (!REG.loaded) { p.innerHTML = '<div class="empty"><span class="spin"></span> ' + T("loading") + "</div>"; loadReg(true); return; }
    var issued = REG.all.filter(function (x) { return x.status == "Valid" || x.status == "Revoked"; }), c = counts();
    var now = new Date(), y = String(now.getFullYear()), ym = y + "-" + ("0" + (now.getMonth() + 1)).slice(-2);
    var monthN = issued.filter(function (x) { return String(x.date).slice(0, 7) == ym; }).length, yearN = issued.filter(function (x) { return String(x.date).slice(0, 4) == y; }).length;
    var months = DESK_TX.months[LI[UI]].map(function (m, i) { var k = y + "-" + ("0" + (i + 1)).slice(-2); return [m, issued.filter(function (x) { return String(x.date).slice(0, 7) == k; }).length]; });
    var recent = REG.all.slice().sort(function (a, b) { return String(b.stamped || b.created).localeCompare(String(a.stamped || a.created)); }).slice(0, 8);
    p.innerHTML = '<div class="kpis">' +
      [[c.Valid, T("k_valid"), "ok"], [c.Draft, T("k_wait"), "draft"], [monthN, T("k_month"), ""], [yearN, T("k_year"), ""]].map(function (k) { return '<div class="kpi ' + k[2] + '"><b>' + k[0] + "</b><span>" + k[1] + "</span></div>"; }).join("") + "</div>" +
      '<div class="sgrid">' +
      '<div class="card"><h2>' + T("by_type") + "</h2>" + bars(tally(issued, function (x) { return TY(x.type); })) + "</div>" +
      '<div class="card"><h2>' + T("by_month", {y: y}) + '</h2><div class="months">' + months.map(function (m) { var mx = Math.max.apply(null, months.map(function (z) { return z[1]; })) || 1; return '<div class="mo"><span class="mv">' + (m[1] || "") + '</span><i style="height:' + (m[1] / mx * 100) + '%"></i><span class="ml">' + m[0] + "</span></div>"; }).join("") + "</div></div>" +
      '<div class="card"><h2>' + T("by_class") + "</h2>" + bars(tally(issued, function (x) { return String(x.cls || "").toUpperCase(); }).slice(0, 12)) + "</div>" +
      '<div class="card"><h2>' + T("by_who") + "</h2>" + bars(tally(issued, function (x) { return issuerName(x.confirmedBy || ""); })) + "</div>" +
      '<div class="card wide"><h2>' + T("recent") + "</h2>" + (recent.length ? '<table class="bt"><tbody>' + recent.map(function (x) {
        return "<tr><td><b>" + esc(x.id) + "</b></td><td>" + esc(x.name) + '</td><td><span class="badge b-' + esc(x.status) + '">' + esc(T("s_" + x.status)) + "</span></td><td>" + esc(CERT.fmtDate(String(x.stamped || x.created || "").slice(0, 10))) + "</td></tr>";
      }).join("") + "</tbody></table>" : '<p class="hint">' + T("no_data") + "</p>") +
      '<div class="acts"><button class="btn alt" id="st-csv">⬇ ' + T("export") + '</button></div><p class="hint">' + T("stats_note") + "</p></div>" +
      (API.admin() ? '<div class="card wide"><h2>' + T("log_h") + '</h2><p class="hint">' + T("log_p") + '</p><div id="st-log"><button class="btn alt" id="st-logb">' + T("log_load") + "</button></div></div>" : "") + "</div>";
    $("#st-csv").onclick = exportCSV;
    if ($("#st-logb")) $("#st-logb").onclick = function () {
      var b = this; busy(b, true);
      API.call("log").then(function (r) {
        $("#st-log").innerHTML = r.log.length ? '<input type="search" id="lg-q" placeholder="' + esc(T("search")) + '"><div class="scroll"><table class="bt lg"><thead><tr><th>' + T("log_time") + "</th><th>" + T("log_user") + "</th><th>" + T("log_act") + "</th><th>" + T("k_no") + "</th><th>" + T("log_det") + "</th></tr></thead><tbody>" +
          r.log.map(function (x) { return "<tr><td>" + esc(x.t) + "</td><td>" + esc(x.u) + "</td><td>" + esc(x.a) + "</td><td>" + esc(x.id) + "</td><td>" + esc(x.d) + "</td></tr>"; }).join("") + "</tbody></table></div>" : '<p class="hint">' + T("no_data") + "</p>";
        if ($("#lg-q")) $("#lg-q").oninput = function () { var q = this.value.toLowerCase(); $$("#st-log tbody tr").forEach(function (tr) { tr.hidden = q && tr.textContent.toLowerCase().indexOf(q) < 0; }); };
      }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
    };
  }
  function exportCSV() {
    var cols = ["id", "name", "cls", "type", "reason", "date", "by", "status", "pub", "code", "lang", "created", "stamped", "confirmedBy", "photo", "notes", "note"];
    var q = function (v) { v = String(v == null ? "" : v); return /[",;\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    var csv = "﻿" + cols.join(",") + "\n" + REG.all.slice().reverse().map(function (x) { return cols.map(function (k) { return q(x[k]); }).join(","); }).join("\n");
    saveBlob(new Blob([csv], {type: "text/csv;charset=utf-8"}), "kegeyli-qm-certificates-" + today() + ".csv");
  }

  /* ============================ ACCOUNT / HELP ============================ */
  function settingsUI() {
    var demo = API.demo(), signed = !demo && (API.token() || API.key() || PORTAL);
    var acct = PORTAL ? '<div class="card"><h2>' + T("signed_h") + "</h2><p>" + T("p_acct", {u: esc(API.user() + " · " + T(API.admin() ? "role_admin" : "role_teacher"))}) + "</p>" +
        (API.admin() ? "" : '<div class="note">' + T("teacher_note") + "</div>") +
        '<div class="note">' + T("p_roles") + "</div>" +
        '<div class="acts"><a class="btn alt" href="/portal/dashboard.html">' + T("p_back") + "</a></div></div>"
      : demo ? '<div class="card"><h2>' + T("demo_h") + '</h2><div class="note warn">' + T("demo_p") + "</div>" +
        '<div class="acts"><button class="btn alt" id="s-reset">' + T("demo_reset") + "</button></div></div>"
      : signed ? '<div class="card"><h2>' + T("signed_h") + "</h2><p>" + T(LS.get("desk_token", "") ? "signed_p30" : "signed_p12", {u: esc((API.user() || "admin key") + " · " + T(API.admin() ? "role_admin" : "role_teacher"))}) + "</p>" +
        (API.admin() ? "" : '<div class="note">' + T("teacher_note") + "</div>") +
        '<div class="acts"><button class="btn alt" id="s-logout">' + T("signout") + "</button></div>" +
        '<div class="note">' + T("users_note", {s: esc(CFG.sheet || "#")}) + "</div></div>"
      : '<div class="card lock"><h2>' + T("login_h") + "</h2>" +
        '<div class="note" style="margin:0 0 6px">' + T("staff_only") + "</div>" +
        '<form id="s-form" autocomplete="on"><label for="s-user">' + T("user") + '</label><input type="text" id="s-user" name="username" autocomplete="username" autocapitalize="none" spellcheck="false" required>' +
        '<label for="s-pass">' + T("pass") + '</label><input type="password" id="s-pass" name="password" autocomplete="current-password" required>' +
        '<label class="chk"><input type="checkbox" id="s-rem"> ' + T("stay") + "</label>" +
        '<div class="acts"><button class="btn wide" type="submit" id="s-in">' + T("signin") + "</button></div></form>" +
        '<div class="note">' + T("no_acct") + "</div>" +
        '<details style="margin-top:12px"><summary>' + T("use_key") + '</summary><label for="s-key">' + T("key") + '</label><input type="password" id="s-key" autocomplete="off">' +
        '<div class="acts"><button class="btn alt" type="button" id="s-keybtn">' + T("key_go") + "</button></div></details></div>";
    $("#p-settings").innerHTML = '<div class="grid agrid">' + acct +
      '<div class="card help"><h2>' + T("how_h") + "</h2><ol>" + DESK_TX.how[LI[UI]].map(function (x) { return "<li>" + x + "</li>"; }).join("") + "</ol>" +
      "<p>" + T("mistake") + "</p>" + (CFG.sheet && signed ? '<p><a href="' + esc(CFG.sheet) + '" target="_blank" rel="noopener">' + T("sheet_link") + "</a></p>" : "") + "</div>" +
      ((signed || demo) && API.admin() ? (PORTAL ? '<div class="card"><h2>' + T("bk_h") + '</h2><p class="hint">' + T("p_bk") + '</p><div class="acts"><button class="btn alt" id="p-csv">⬇ ' + T("export") + "</button></div></div>" : '<div class="card" id="bk-card"><h2>' + T("bk_h") + '</h2><p class="hint">' + T("bk_p") + '</p><div id="bk-body"><span class="spin"></span></div></div>') +
        '<div class="card wide2" id="tx-card"><h2>' + T("tx_h") + '</h2><p class="hint">' + T("tx_p") + '</p><div id="tx-body"></div></div>' : "") + "</div>";
    if ($("#tx-card")) textsUI();
    if ($("#bk-card")) backupUI();
    if ($("#p-csv")) $("#p-csv").onclick = function () { (REG.loaded ? Promise.resolve() : loadReg(true)).then(exportCSV); };
    if ($("#s-reset")) $("#s-reset").onclick = function () { LS.del("desk_demo_store"); API._demo = null; REG.loaded = false; REG.all = []; toast("✓"); };
    if ($("#s-logout")) $("#s-logout").onclick = function () {
      var t = API.token(); API.forget(); REG.all = []; REG.loaded = false;
      if (t) fetch(API.url(), {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: JSON.stringify({action: "logout", token: t})}).catch(function () {});
      toast(T("signed_out")); boot();
    };
    if ($("#s-form")) {
      if (window.innerWidth > 760) setTimeout(function () { $("#s-user").focus(); }, 50);
      $("#s-form").onsubmit = function (e) {
        e.preventDefault();
        var b = $("#s-in"), u = $("#s-user").value.trim(), pw = $("#s-pass").value, rem = $("#s-rem").checked;
        if (!u || !pw) return toast(T("e_login"), "bad");
        busy(b, true, T("signing"));
        API.call("login", {user: u, pass: pw, remember: rem}).then(function (r) {
          busy(b, false); API.setToken(r.token, r.user, rem); API.setRole(r.role); toast(T("welcome", {u: r.user}), "ok"); REG.loaded = false; boot("create");
        }).catch(function (e) { busy(b, false); $("#s-pass").value = ""; toast(e.message, "bad"); });
      };
      $("#s-keybtn").onclick = function () {
        var k = $("#s-key").value.trim(), b = this; if (!k) return toast(T("key"), "bad");
        API.setKey(k, false); busy(b, true);
        API.call("ping").then(function () { busy(b, false); toast(T("connected"), "ok"); boot("create"); }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      };
    }
  }
  function showLock() { if (PORTAL) return location.replace("/portal/index.html?next=" + encodeURIComponent("/portal/cert-desk.html")); tab("settings"); }
  var TEXTS = {};
  function loadTexts() {
    return API.call("getConfig").then(function (r) { TEXTS = r.texts || {}; CERT.setTexts(TEXTS); if ($("#pvscale")) preview(); }).catch(function () {});
  }
  function textsUI() {
    var lang = LS.get("desk_txl", UI), D = CERT.defaults();
    function def(k, l) {
      if (k == "school") return D.SCHOOL[l]; if (k == "region") return D.REGION[l];
      if (k.indexOf("sub_") == 0) return (D.SUB[k.slice(4)] || {})[l] || "";
      return (D.TX[k] || {})[l] || "";
    }
    function draw() {
      $("#tx-body").innerHTML = '<label>' + T("tx_lang") + '</label><div class="seg" id="tx-l">' + LANGS.map(function (l) { return '<button type="button" data-v="' + l[0] + '" aria-pressed="' + (l[0] == lang) + '">' + l[1] + "</button>"; }).join("") + "</div>" +
        '<div class="txgrid">' + DESK_TXKEYS.map(function (k) {
          var v = (TEXTS[k[0]] || {})[lang] || "";
          return '<label for="tx-' + k[0].replace(/\W/g, "_") + '">' + esc(UI == "kaa" ? k[1] : k[2]) + '</label><input type="text" maxlength="140" data-k="' + esc(k[0]) + '" id="tx-' + k[0].replace(/\W/g, "_") + '" value="' + esc(v) + '" placeholder="' + esc(def(k[0], lang)) + '">';
        }).join("") + '</div><div class="acts"><button class="btn" id="tx-save">' + T("tx_save") + '</button><button class="btn alt" id="tx-reset">' + T("tx_reset") + "</button></div>";
      $$("#tx-l button").forEach(function (b) { b.onclick = function () { collect(); lang = b.dataset.v; LS.set("desk_txl", lang); draw(); }; });
      $("#tx-save").onclick = function () {
        collect(); var b = this; busy(b, true, T("saving"));
        API.call("setConfig", {texts: TEXTS}).then(function (r) { TEXTS = r.texts; CERT.setTexts(TEXTS); busy(b, false); toast(T("tx_saved"), "ok"); preview(); }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      };
      $("#tx-reset").onclick = function () { $$("#tx-body input[data-k]").forEach(function (x) { x.value = ""; }); };
    }
    function collect() {
      $$("#tx-body input[data-k]").forEach(function (x) { var k = x.dataset.k; TEXTS[k] = TEXTS[k] || {}; if (x.value.trim()) TEXTS[k][lang] = x.value.trim(); else delete TEXTS[k][lang]; });
    }
    draw();
  }
  function backupUI() {
    var body = $("#bk-body");
    function show(r) {
      body.innerHTML = '<div class="bkrow"><span>' + T("bk_weekly") + ': <b class="' + (r.weekly ? "on" : "") + '">' + T(r.weekly ? "bk_on" : "bk_off") + '</b></span><button class="btn alt sm" id="bk-t">' + T(r.weekly ? "bk_turn_off" : "bk_turn_on") + "</button></div>" +
        '<div class="acts"><button class="btn" id="bk-n">' + T("bk_now") + "</button>" + (r.folder ? '<a class="btn alt" href="' + esc(r.folder) + '" target="_blank" rel="noopener">' + T("bk_folder") + "</a>" : "") + "</div>" +
        (r.files.length ? '<ul class="bklist">' + r.files.map(function (f) { return "<li>" + esc(f.date) + "</li>"; }).join("") + "</ul>" : '<p class="hint">' + T("bk_none") + "</p>");
      $("#bk-n").onclick = function () { var b = this; busy(b, true); API.call("backupNow").then(function (x) { toast(T("bk_done"), "ok"); show(x); }).catch(err(b)); };
      $("#bk-t").onclick = function () { var b = this; busy(b, true); API.call("setBackup", {on: !r.weekly}).then(show).catch(err(b)); };
    }
    function err(b) { return function (e) { busy(b, false); toast(/permission|ScriptApp|authoriz/i.test(e.message) ? T("bk_perm") : e.message, "bad"); }; }
    API.call("backupInfo").then(show).catch(function (e) { body.innerHTML = '<p class="hint">' + esc(/permission|ScriptApp|authoriz/i.test(e.message) ? T("bk_perm") : e.message) + "</p>"; });
  }

  /* ============================ shell: header, tabs, language ============================ */
  var CUR = "create";
  function shell() {
    document.documentElement.lang = UI == "kaa" ? "kaa" : UI;
    document.title = T("desk") + " — Kegeyli QM";
    $("#hd-title").textContent = T("desk");
    var authed = API.authed(), tabs = [["create", "＋", T("t_create")], ["register", "☰", T("t_reg")], ["stats", "▥", T("t_stats")], ["settings", "👤", authed ? T("t_acct") : T("t_signin")]];
    var html = tabs.map(function (t) {
      return '<button type="button" role="tab" data-tab="' + t[0] + '" class="' + (t[0] == "register" ? "tab-reg" : "") + '" aria-selected="' + (CUR == t[0]) + '"><span class="ti">' + t[1] + "</span><span class=\"tl\">" + t[2] + "</span>" + (t[0] == "register" ? '<span class="ct" hidden>0</span>' : "") + "</button>";
    }).join("");
    $("#tabs").innerHTML = html; $("#btabs").innerHTML = html;
    $$(".dk-tabs button, .btabs button").forEach(function (b) { b.onclick = function () { if (!API.authed() && b.dataset.tab != "settings") return toast(T("need_login"), "bad"); tab(b.dataset.tab); }; });
    $("#ui-lang").innerHTML = LANGS.map(function (l) { return '<option value="' + l[0] + '"' + (l[0] == UI ? " selected" : "") + ">" + l[1] + "</option>"; }).join("");
    $("#ui-lang").setAttribute("aria-label", T("ui_lang"));
    var demo = API.demo();
    $("#mode").className = "mode" + (demo ? " demo" : "");
    $("#mode").textContent = demo ? T("demo_mode") : (authed ? T("signed_as", {u: API.user() || "admin"}) : T("not_signed"));
  }
  function tab(name) {
    CUR = name;
    $$(".dk-tabs button, .btabs button").forEach(function (b) { b.setAttribute("aria-selected", String(b.dataset.tab == name)); });
    $$(".panel").forEach(function (p) { p.hidden = p.id != "p-" + name; });
    if (name == "register") loadReg(false);
    if (name == "create") setTimeout(scalePreview, 0);
    if (name == "stats") statsUI();
    if (name == "settings") settingsUI();
    window.scrollTo(0, 0);
  }
  function boot(go) {
    shell();
    if (!API.authed()) return tab("settings");
    if (!REG.loaded) { loadReg(true); loadTexts(); if (API.token() || PORTAL) API.call("ping").then(function (r) { if (r.role && r.role != API.role()) { API.setRole(r.role); shell(); drawList(); } }).catch(function () {}); }
    tab(go || (CUR == "settings" ? "create" : CUR));
    var m = location.hash.match(/confirm=(KQM-\d{4}-\d{4})/i);
    if (m) { history.replaceState(null, "", location.pathname); openConfirm(m[1].toUpperCase()); }
  }
  function rebuild() { createUI(); registerUI(); boot(CUR); }
  // used by courseq.js (certificate requests from the website course): fill the form with the "course" template
  window.DESK_HOOK = Object.assign(window.DESK_HOOK || {}, {
    T: T, toast: toast, esc: esc, ui: function () { return UI; }, admin: function () { return API.admin(); },
    fill: function (o) {
      if (o.lang && LANGS.some(function (l) { return l[0] == o.lang; })) F.lang = o.lang;
      F.mode = "one"; applyTemplate("course");
      F.name = o.name || ""; F.cls = ""; F.notes = o.notes || ""; F.reqId = o.id;
      if (o.course) F.reason = F.reason.split("___").join(o.course);
      createUI(); tab("create");
    }
  });
  document.addEventListener("DOMContentLoaded", function () {
    $("#ui-lang").onchange = function () { UI = this.value; LS.set("desk_ui", UI); rebuild(); };
    window.addEventListener("resize", scalePreview);
    window.addEventListener("hashchange", function () { var m = location.hash.match(/confirm=(KQM-\d{4}-\d{4})/i); if (m && API.authed()) { history.replaceState(null, "", location.pathname); openConfirm(m[1].toUpperCase()); } });
    if (!PORTAL) { createUI(); registerUI(); boot(); return; }
    (window.DESK_READY || Promise.resolve(null)).then(function (me) {
      if (!me) return;
      PORTAL.me = me;
      return API.call("ping").then(function (r) { API.setRole(r.role); }).catch(function (e) { toast(e.message, "bad"); })
        .then(function () { createUI(); registerUI(); boot(); });
    });
  });
})();
