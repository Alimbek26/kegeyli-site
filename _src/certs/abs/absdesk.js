/* Absence requests – staff page in the portal (portal/absence-desk.html, built by _src/absdesk.py).
   Signed in with the portal account; data through abs_desk() in portal/sql/82-absence.sql. */
(function () {
  "use strict";
  var CFG = window.ABD_CFG || {}, TX = window.ABD_TX, HEADS = window.ABD_HEADS || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); };
  var LS = {get: function (k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
            set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }, del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }};
  var SS = {get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }, del: function (k) { try { sessionStorage.removeItem(k); } catch (e) {} }};
  var UI = typeof LANG != "undefined" ? LANG : "kaa", LI = {kaa: 0, en: 1, uz: 2, ru: 3};
  function T(k, v) { var a = TX[k], s = a ? (a[LI[UI]] || a[1]) : k; if (v) Object.keys(v).forEach(function (x) { s = String(s).split("{" + x + "}").join(v[x]); }); return s; }
  function today() { var d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); }
  function dm(s) { return s ? String(s).slice(8, 10) + "." + String(s).slice(5, 7) : ""; }
  var ICON = {sick: "🤒", family: "👪", late: "⏰", early: "🚪", past: "📝", unknown: "❓"};

  /* ---------- connection: the portal's database (one function, abs_desk) ---------- */
  var API = {
    call: function (action, data) {
      return sb.rpc("abs_desk", {p_action: action, p_req: data || {}}).then(function (res) {
        if (res.error) throw new Error(res.error.message);
        var r = res.data || {};
        if (!r.ok) {
          if (r.error == "signed_out") { location.replace("/portal/index.html?next=" + encodeURIComponent("/portal/absence-desk.html")); throw new Error(T("again")); }
          throw new Error(r.error == "comment" ? T("why_needed") : r.error);
        }
        return r;
      });
    }
  };
  function toast(m, k) { $$(".toast").forEach(function (o) { o.remove(); }); var t = document.createElement("div"); t.className = "toast " + (k || ""); t.textContent = m; document.body.appendChild(t); setTimeout(function () { t.remove(); }, k == "bad" ? 6000 : 3000); }
  function busy(b, on) { if (!b) return; if (on) { b.dataset.t = b.innerHTML; b.disabled = true; b.innerHTML = '<span class="spin"></span>'; } else { b.disabled = false; if (b.dataset.t) b.innerHTML = b.dataset.t; } }
  function dialog(title, body, buttons) {
    var d = document.createElement("dialog");
    d.innerHTML = '<div class="dh"><span>' + title + '</span><button type="button" aria-label="×">×</button></div><div class="db">' + body + '</div><div class="df"></div>';
    buttons.forEach(function (b) { var x = document.createElement("button"); x.type = "button"; x.className = "btn " + (b.cls || ""); x.innerHTML = b.label; x.onclick = function () { b.click ? b.click(d, x) : d.close(); }; $(".df", d).appendChild(x); });
    $(".dh button", d).onclick = function () { d.close(); };
    d.addEventListener("close", function () { setTimeout(function () { d.remove(); }, 50); });
    document.body.appendChild(d); d.showModal(); return d;
  }

  /* ---------- install as an app (manifest portal/absence.webmanifest; labels app_*, styles aba-) ---------- */
  var APP = (function () {
    var ua = navigator.userAgent || "", IOS = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1), ask = null;
    function standalone() { return (window.matchMedia && matchMedia("(display-mode: standalone)").matches) || navigator.standalone === true; }
    function installed() { return standalone() || LS.get("abd-app-installed", "") === "1"; }
    function refresh() {
      var b = $("#aba-btn"), p = $("#aba-promo");
      if (b) { b.hidden = installed(); b.innerHTML = "⬇ <span>" + T("app_btn") + "</span>"; b.onclick = open; }
      if (!p) return;
      var show = !installed() && LS.get("abd-app-hide", "") !== "1";
      p.hidden = !show;
      p.innerHTML = show ? '<img src="app/abs-icon-192.png" width="44" height="44" alt=""><p><b>' + T("app_name") + "</b><span>" + T("app_promo") + "</span></p>" +
        '<button type="button" class="btn sm" id="aba-go">' + T("app_go") + '</button><button type="button" class="aba-x" id="aba-hide" aria-label="' + esc(T("app_later")) + '">×</button>' : "";
      if (show) { $("#aba-go").onclick = open; $("#aba-hide").onclick = function () { LS.set("abd-app-hide", "1"); refresh(); }; }
    }
    function open() {
      var feats = [["📱", "app_f1", "app_f1d"], ["🔔", "app_f2", "app_f2d"], ["🌐", "app_f3", "app_f3d"]].map(function (f) { return "<li><i>" + f[0] + "</i><p><b>" + T(f[1]) + "</b><span>" + T(f[2]) + "</span></p></li>"; }).join("");
      var steps = ask ? "" : '<h3 class="aba-h">' + T("app_how") + '</h3><ol class="aba-steps">' + (IOS ? ["app_i1", "app_i2", "app_i3"] : ["app_a1", "app_a2"]).map(function (k) { return "<li>" + T(k) + "</li>"; }).join("") + "</ol>" + (IOS ? "" : '<p class="hint">' + T("app_a3") + "</p>");
      var first = ask ? {label: "⬇ " + T("app_go"), click: function (d, b) {
        var p = ask; if (!p) return; b.disabled = true;
        Promise.resolve(p.prompt()).then(function () { return p.userChoice; }).then(function (r) { if (r && r.outcome == "accepted") { ask = null; LS.set("abd-app-installed", "1"); d.close(); refresh(); } b.disabled = false; }).catch(function () { b.disabled = false; });
      }} : {label: "📋 " + T("app_copy"), cls: "alt", click: function () {
        var u = location.origin + location.pathname;
        (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { toast(T("copied"), "ok"); }).catch(function () { window.prompt("", u); });
      }};
      dialog(T("app_btn"), '<div class="aba-hero"><img src="app/abs-icon-192.png" width="84" height="84" alt=""><p>' + T("app_lead") + '</p></div><ul class="aba-feats">' + feats + "</ul>" + steps,
        [first, {label: T("app_later"), cls: "alt"}]);
    }
    // the number of requests waiting for an answer, on the app icon (where the device supports it)
    function badge(n) { try { if (!navigator.setAppBadge) return; if (n > 0) navigator.setAppBadge(n); else navigator.clearAppBadge(); } catch (e) {} }
    window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); ask = e; LS.set("abd-app-installed", "0"); refresh(); });
    window.addEventListener("appinstalled", function () { ask = null; LS.set("abd-app-installed", "1"); $$("dialog[open]").forEach(function (d) { d.close(); }); refresh(); toast(T("app_done"), "ok"); });
    if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) window.addEventListener("load", function () { navigator.serviceWorker.register("sw.js", {scope: "./"}).catch(function () {}); });
    return {refresh: refresh, badge: badge};
  })();

  /* ---------- state ---------- */
  var S = {items: [], loaded: false, tab: "inbox", filter: "New", cls: "", q: "", day: today(), me: "", role: "", tg: false, mine: null};
  function load() {
    return API.call("list").then(function (r) {
      S.items = r.items; S.loaded = true; S.me = r.me; S.role = r.role; S.tg = r.tg; S.mine = r.classes;
      draw();
    }).catch(function (e) { if ($("#ab-body")) $("#ab-body").innerHTML = '<div class="empty">' + esc(e.message) + "</div>"; });
  }
  function counts() { var c = {New: 0, Approved: 0, Rejected: 0, All: S.items.length}; S.items.forEach(function (x) { if (c[x.status] != null) c[x.status]++; }); return c; }

  /* ---------- shell ---------- */
  function render() {
    $("#hd-title").textContent = T("title");
    APP.refresh();
    $("#mode").textContent = S.loaded ? T(S.role == "admin" ? "r_admin" : "r_teacher") : "";
    var tabs = [["inbox", "📥", T("t_inbox")], ["today", "📅", T("t_today")], ["stats", "▥", T("t_stats")], ["settings", "⚙", T("t_settings")]];
    var h = tabs.map(function (t) { return '<button type="button" data-tab="' + t[0] + '" aria-selected="' + (S.tab == t[0]) + '"><span class="ti">' + t[1] + '</span><span class="tl">' + t[2] + "</span>" + (t[0] == "inbox" ? '<span class="ct" hidden></span>' : "") + "</button>"; }).join("");
    $("#tabs").innerHTML = h; $("#btabs").innerHTML = h;
    $$("#tabs button,#btabs button").forEach(function (b) { b.onclick = function () { S.tab = b.dataset.tab; render(); }; });
    if (!S.loaded) { $("#main").innerHTML = '<div class="empty"><span class="spin"></span></div>'; load(); return; }
    draw();
  }
  function draw() {
    var c = counts();
    $$(".ct").forEach(function (b) { b.textContent = c.New; b.hidden = !c.New; });
    document.title = (c.New ? "(" + c.New + ") " : "") + T("title") + " — Kegeyli QM";
    APP.badge(c.New);
    $("#mode").textContent = T(S.role == "admin" ? "r_admin" : "r_teacher");
    $$("#tabs button,#btabs button").forEach(function (b) { b.setAttribute("aria-selected", String(b.dataset.tab == S.tab)); });
    ({inbox: inboxUI, today: todayUI, stats: statsUI, settings: settingsUI})[S.tab]();
  }

  /* ---------- inbox ---------- */
  function classList() { var m = {}; S.items.forEach(function (x) { m[x.cls] = 1; }); return Object.keys(m).sort(function (a, b) { return parseInt(a) - parseInt(b) || a.localeCompare(b); }); }
  function itemHTML(x) {
    var range = x.type == "late" || x.type == "early" ? dm(x.from) + " · " + esc(x.time) : dm(x.from) + (x.to != x.from ? "–" + dm(x.to) : "") + " · " + T("ndays", {n: x.days});
    var acts = x.status == "New" ? '<button class="btn sm ok" data-a="ok">✓ ' + T("approve") + '</button><button class="btn sm alt" data-a="no">' + T("reject") + "</button>"
      : '<span class="by">' + esc(T("decided", {u: x.decidedBy, t: String(x.decidedAt).slice(5, 16)})) + '</span><button class="btn sm alt" data-a="re">' + T("change") + "</button>";
    return '<div class="abi s-' + esc(x.status) + '" id="i-' + esc(x.ref) + '" data-ref="' + esc(x.ref) + '">' +
      '<div class="abh"><span class="abt t-' + esc(x.type) + '">' + ICON[x.type] + " " + esc(T("ty_" + x.type)) + '</span><b class="abn">' + esc(x.student) + '</b><span class="abc">' + esc(x.cls) + "</span>" +
      '<span class="badge b-' + (x.status == "New" ? "Draft" : x.status == "Approved" ? "Valid" : "Revoked") + '">' + esc(T("st_" + x.status)) + "</span></div>" +
      '<div class="abd">📅 ' + range + "</div>" +
      '<div class="abr">💬 ' + esc(x.reason) + "</div>" +
      (x.comment ? '<div class="abm">↩ ' + esc(x.comment) + "</div>" : "") +
      '<div class="abp">' + (x.source == "Teacher" ? "👩‍🏫 " + T("src_Teacher") : "👤 " + esc(x.parent) + (x.relation ? " (" + esc(x.relation) + ")" : "") + (x.phone ? ' · <a href="tel:' + esc(String(x.phone).replace(/\s/g, "")) + '">' + esc(x.phone) + "</a>" : "")) +
      (x.source == "Telegram" || x.pchat ? ' · <span title="Telegram">📲</span>' : "") +
      (x.hasNote ? ' · <button class="lnk" data-a="note">📎 ' + T("note") + "</button>" : "") + '<span class="abs">' + esc(x.ref) + " · " + esc(String(x.submitted).slice(5, 16)) + "</span></div>" +
      '<div class="ia">' + acts + "</div></div>";
  }
  function inboxUI() {
    var c = counts(), cls = classList();
    var rows = S.items.filter(function (x) {
      if (S.filter != "All" && x.status != S.filter) return false;
      if (S.cls && x.cls != S.cls) return false;
      return !S.q || [x.student, x.cls, x.parent, x.reason, x.ref].join(" ").toLowerCase().indexOf(S.q) >= 0;
    });
    $("#main").innerHTML = (S.mine && !S.mine.length && S.role != "admin" ? '<div class="note warn">' + T("no_class") + "</div>" : "") +
      (!S.tg ? '<div class="note">' + T("tg_hint") + ' <button class="lnk" id="go-tg">' + T("tg_connect") + "</button></div>" : "") +
      '<div class="rtools"><div class="fchips">' + ["New", "Approved", "Rejected", "All"].map(function (k) { return '<button type="button" data-f="' + k + '" aria-pressed="' + (S.filter == k) + '">' + T("f_" + k) + "<span>" + c[k] + "</span></button>"; }).join("") + "</div>" +
      (cls.length > 1 ? '<select id="fc" style="width:auto"><option value="">' + T("all_cls") + "</option>" + cls.map(function (k) { return "<option" + (k == S.cls ? " selected" : "") + ">" + k + "</option>"; }).join("") + "</select>" : "") +
      '<input type="search" id="fq" placeholder="' + esc(T("search")) + '" value="' + esc(S.q) + '"><button class="btn alt sm" id="rf">↻</button></div>' +
      '<div class="list" id="ab-body">' + (rows.length ? rows.map(itemHTML).join("") : '<div class="empty">' + (S.filter == "New" ? T("none_new") : T("nothing")) + "</div>") + "</div>";
    $$("[data-f]").forEach(function (b) { b.onclick = function () { S.filter = b.dataset.f; draw(); }; });
    if ($("#fc")) $("#fc").onchange = function () { S.cls = this.value; draw(); };
    $("#fq").oninput = function () { S.q = this.value.trim().toLowerCase(); var p = this.selectionStart; draw(); var q = $("#fq"); q.focus(); q.setSelectionRange(p, p); };
    $("#rf").onclick = function () { S.loaded = false; render(); };
    if ($("#go-tg")) $("#go-tg").onclick = function () { S.tab = "settings"; render(); };
    $$(".abi").forEach(function (el) {
      var x = S.items.filter(function (y) { return y.ref == el.dataset.ref; })[0];
      $$("[data-a]", el).forEach(function (b) { b.onclick = function () { ACT[b.dataset.a](x, b); }; });
    });
    var h = location.hash.slice(1);
    if (h && $("#i-" + h)) { $("#i-" + h).classList.add("hl"); $("#i-" + h).scrollIntoView({block: "center"}); history.replaceState(null, "", location.pathname); }
  }
  var ACT = {
    ok: function (x) { decide(x, "Approved"); },
    no: function (x) { decide(x, "Rejected"); },
    re: function (x) { decide(x, x.status == "Approved" ? "Rejected" : "Approved"); },
    note: function (x, b) {
      busy(b, true);
      API.call("note", {ref: x.ref}).then(function (r) { busy(b, false); dialog(T("note") + " · " + esc(x.ref), '<img src="' + r.data + '" alt="" style="max-width:100%;border-radius:8px">', [{label: T("close"), cls: "alt"}]); })
        .catch(function (e) { busy(b, false); toast(e.message, "bad"); });
    }
  };
  function decide(x, st) {
    var quick = DESK_QUICK[st][LI[UI]];
    var d = dialog((st == "Approved" ? "✓ " + T("approve") : T("reject")) + " · " + esc(x.student),
      "<p>" + esc(x.cls) + " · " + ICON[x.type] + " " + esc(T("ty_" + x.type)) + " · " + dm(x.from) + (x.to != x.from ? "–" + dm(x.to) : "") + "</p>" +
      "<label>" + T("comment") + ' <span class="hint">' + T("comment_h") + '</span></label><textarea id="dc" maxlength="300" rows="3"></textarea>' +
      '<div class="chips">' + quick.map(function (q) { return '<button type="button" class="chip">' + esc(q) + "</button>"; }).join("") + "</div>",
      [{label: T("cancel"), cls: "alt"}, {label: st == "Approved" ? "✓ " + T("approve") : T("reject"), cls: st == "Approved" ? "ok" : "bad", click: function (dd, b) {
        if (st == "Rejected" && $("#dc", dd).value.trim().length < 3) return toast(T("why_needed"), "bad");
        busy(b, true);
        API.call("decide", {ref: x.ref, status: st, comment: $("#dc", dd).value.trim()}).then(function () {
          x.status = st; x.comment = $("#dc", dd).value.trim(); x.decidedBy = S.me; x.decidedAt = new Date(Date.now() + 5 * 3600e3).toISOString().replace("T", " ").slice(0, 16);
          dd.close(); toast(T("saved"), "ok"); draw();
        }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      }}]);
    $$(".chip", d).forEach(function (c) { c.onclick = function () { $("#dc", d).value = c.textContent; }; });
  }

  /* ---------- today ---------- */
  function counted(x) { return x.status != "Rejected" || x.type == "unknown"; }
  function onDay(x, d) { return counted(x) && x.from <= d && (x.to || x.from) >= d; }
  function todayUI() {
    var d = S.day, list = S.items.filter(function (x) { return onDay(x, d); }), by = {};
    list.forEach(function (x) { (by[x.cls] = by[x.cls] || []).push(x); });
    var cls = Object.keys(by).sort(function (a, b) { return parseInt(a) - parseInt(b) || a.localeCompare(b); });
    $("#main").innerHTML = '<div class="rtools"><input type="date" id="dd" value="' + d + '" style="width:auto"><button class="btn alt sm" id="dt">' + T("today") + '</button><b>' + T("absent_n", {n: list.length}) + "</b></div>" +
      (cls.length ? '<div class="sgrid">' + cls.map(function (c) {
        return '<div class="card"><h2>' + esc(c) + (HEADS[c] ? ' <small class="hint">· ' + esc(HEADS[c]) + "</small>" : "") + '</h2><ul class="tdl">' + by[c].map(function (x) {
          return "<li>" + ICON[x.type] + " <b>" + esc(x.student) + "</b> — " + esc(T("ty_" + x.type)) + (x.time ? " " + esc(x.time) : "") + (x.status == "New" ? ' <span class="badge b-Draft">' + T("st_New") + "</span>" : "") + "</li>";
        }).join("") + "</ul></div>";
      }).join("") + "</div>" : '<div class="empty">' + T("none_day") + "</div>");
    $("#dd").onchange = function () { S.day = this.value || today(); draw(); };
    $("#dt").onclick = function () { S.day = today(); draw(); };
  }

  /* ---------- statistics ---------- */
  function bars(rows) {
    if (!rows.length) return '<p class="hint">' + T("no_data") + "</p>";
    var mx = Math.max.apply(null, rows.map(function (r) { return r[1]; })) || 1;
    return '<div class="bars">' + rows.map(function (r) { return '<div class="bar"><span class="bl">' + esc(r[0]) + '</span><span class="bt2"><i style="width:' + Math.max(2, r[1] / mx * 100) + '%"></i></span><span class="bv">' + r[1] + "</span></div>"; }).join("") + "</div>";
  }
  function statsUI() {
    var ym = LS.get("abd_month", today().slice(0, 7));
    var list = S.items.filter(function (x) { return counted(x) && String(x.from).slice(0, 7) == ym; });
    var sum = function (f) { var m = {}; list.forEach(function (x) { var k = f(x); m[k] = (m[k] || 0) + (+x.days || 1); }); return Object.keys(m).map(function (k) { return [k, m[k]]; }).sort(function (a, b) { return b[1] - a[1]; }); };
    var perStu = sum(function (x) { return x.student + " · " + x.cls; });
    var flagged = perStu.filter(function (r) { return r[1] >= 3; });
    var total = list.reduce(function (a, x) { return a + (+x.days || 1); }, 0);
    $("#main").innerHTML = '<div class="rtools"><input type="month" id="sm" value="' + ym + '" style="width:auto"></div>' +
      '<div class="kpis"><div class="kpi"><b>' + list.length + "</b><span>" + T("k_req") + '</span></div><div class="kpi"><b>' + total + "</b><span>" + T("k_days") + '</span></div>' +
      '<div class="kpi draft"><b>' + counts().New + "</b><span>" + T("f_New") + '</span></div><div class="kpi ' + (flagged.length ? "draft" : "ok") + '"><b>' + flagged.length + "</b><span>" + T("k_flag") + "</span></div></div>" +
      '<div class="sgrid"><div class="card"><h2>' + T("by_class") + "</h2>" + bars(sum(function (x) { return x.cls; })) + '</div><div class="card"><h2>' + T("by_type") + "</h2>" + bars(sum(function (x) { return ICON[x.type] + " " + T("ty_" + x.type); })) + "</div>" +
      '<div class="card wide"><h2>' + T("flag_h") + '</h2><p class="hint">' + T("flag_p") + "</p>" + bars(flagged) + "</div>" +
      '<div class="card wide"><div class="acts"><button class="btn alt" id="csv">⬇ ' + T("csv") + "</button></div></div></div>";
    $("#sm").onchange = function () { LS.set("abd_month", this.value); draw(); };
    $("#csv").onclick = function () {
      var cols = ["ref", "submitted", "cls", "student", "type", "from", "to", "days", "time", "reason", "parent", "relation", "phone", "status", "decidedBy", "decidedAt", "comment"];
      var q = function (v) { v = String(v == null ? "" : v); return /[",;\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
      var csv = "﻿" + cols.join(",") + "\n" + S.items.map(function (x) { return cols.map(function (k) { return q(x[k]); }).join(","); }).join("\n");
      var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], {type: "text/csv"})); a.download = "kegeyli-qm-absences-" + today() + ".csv"; a.click();
    };
  }

  /* ---------- settings: Telegram + class teachers ---------- */
  function settingsUI() {
    $("#main").innerHTML = '<div class="grid agrid"><div class="card"><h2>📨 Telegram</h2>' +
      (S.tg ? "<p>✅ " + T("tg_on_p") + "</p>" : "<p>" + T("tg_hint") + " " + T("tg_how") + "</p>") +
      '<div class="acts"><a class="btn ' + (S.tg ? "alt" : "tg") + '" href="profile.html#notify">' + (S.tg ? T("tg_manage") : "✈ " + T("tg_connect")) + "</a></div></div>" +
      '<div class="card"><h2>' + T("acct") + "</h2><p>" + T("signed_p", {u: esc(S.me), r: T(S.role == "admin" ? "r_admin" : "r_teacher")}) + "</p>" +
      (S.mine ? "<p>" + T("my_cls") + ": <b>" + (S.mine.length ? esc(S.mine.join(", ")) : "—") + "</b></p>" : "<p>" + T("all_cls_p") + "</p>") +
      '<div class="acts"><a class="btn alt" href="/absence/" target="_blank" rel="noopener">📝 ' + T("parent_form") + "</a></div></div>" +
      (S.role == "admin" ? '<div class="card wide2"><h2>' + T("cls_h") + '</h2><p class="hint">' + T("cls_p2") + '</p><div id="clt"><span class="spin"></span></div></div>' : "") + "</div>";
    if (S.role == "admin") classUI();
  }
  function classUI() {
    API.call("setup").then(function (r) {
      var cls = Object.keys(HEADS), extra = Object.keys(r.heads).filter(function (c) { return cls.indexOf(c) < 0; });
      cls = cls.concat(extra);
      $("#clt").innerHTML = '<div class="scroll"><table class="bt clst"><thead><tr><th>' + T("cls") + "</th><th>" + T("head") + "</th><th>" + T("acc") + "</th><th>Telegram</th></tr></thead><tbody>" +
        cls.map(function (c) {
          var who = r.heads[c] || [];
          return "<tr><td><b>" + esc(c) + "</b></td><td>" + esc(HEADS[c] || "—") + "</td><td>" +
            (who.length ? '<span class="tgok">✅ ' + who.map(function (w) { return esc(w.name); }).join(", ") + "</span>" : '<span class="tgno">— ' + T("no_acc") + "</span>") + "</td><td>" +
            (who.some(function (w) { return w.tg; }) ? '<span class="tgok">✅</span>' : '<span class="tgno">—</span>') + "</td></tr>";
        }).join("") + "</tbody></table></div>" +
        '<p class="hint">' + T("cls_note2") + '</p><div class="acts"><a class="btn alt" href="admin.html">' + T("to_admin") + "</a></div>";
    }).catch(function (e) { $("#clt").innerHTML = '<p class="hint">' + esc(e.message) + "</p>"; });
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (/^#AB-\d{4}-\d{4}$/.test(location.hash)) S.filter = "All";   // opened from a notice
    (window.DESK_READY || Promise.resolve(true)).then(function (me) {
      if (!me) return;
      render();
      setInterval(function () { if (!document.hidden && S.loaded && !document.querySelector("dialog[open]") && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || "")) load(); }, 60000);
      window.addEventListener("hashchange", function () { S.tab = "inbox"; S.filter = "All"; draw(); });
    });
  });
})();
