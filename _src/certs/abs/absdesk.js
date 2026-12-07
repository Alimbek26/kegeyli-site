/* Absence requests – staff page (kegeyliqm.uz/absence-desk/). Uses the same sign-in as the certificate desk. */
(function () {
  "use strict";
  var CFG = window.ABD_CFG || {}, TX = window.ABD_TX, HEADS = window.ABD_HEADS || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); };
  var LS = {get: function (k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
            set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }, del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }};
  var SS = {get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }, del: function (k) { try { sessionStorage.removeItem(k); } catch (e) {} }};
  var UI = LS.get("desk_ui", "kaa"), LI = {kaa: 0, en: 1, uz: 2, ru: 3};
  function T(k, v) { var a = TX[k], s = a ? (a[LI[UI]] || a[1]) : k; if (v) Object.keys(v).forEach(function (x) { s = String(s).split("{" + x + "}").join(v[x]); }); return s; }
  function today() { var d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); }
  function dm(s) { return s ? String(s).slice(8, 10) + "." + String(s).slice(5, 7) : ""; }
  var ICON = {sick: "🤒", family: "👪", late: "⏰", early: "🚪", past: "📝", unknown: "❓"};

  /* ---------- connection (same sign-in as the certificate desk) ---------- */
  var API = {
    token: function () { return SS.get("desk_token") || LS.get("desk_token", ""); },
    user: function () { return SS.get("desk_user") || LS.get("desk_user", ""); },
    role: function () { return LS.get("desk_role", "") || SS.get("desk_role") || "admin"; },
    setToken: function (t, u, rem, role) { SS.set("desk_token", t); SS.set("desk_user", u); SS.set("desk_role", role); LS.set("desk_role", role); if (rem) { LS.set("desk_token", t); LS.set("desk_user", u); } else { LS.del("desk_token"); LS.del("desk_user"); } },
    forget: function () { ["desk_token", "desk_user", "desk_role", "desk_key"].forEach(function (k) { SS.del(k); LS.del(k); }); },
    call: function (action, data) {
      var body = Object.assign({action: action}, data || {});
      if (action != "login") body.token = API.token();
      return fetch(CFG.api, {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: JSON.stringify(body)})
        .then(function (r) { if (!r.ok) throw new Error("Server " + r.status); return r.json(); })
        .then(function (r) {
          if (!r.ok) { if (r.error == "signed_out" || r.error == "wrong_key") { API.forget(); render(); throw new Error(T("again")); } throw new Error(r.error); }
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

  /* ---------- state ---------- */
  var S = {items: [], loaded: false, tab: "inbox", filter: "New", cls: "", q: "", day: today(), me: "", role: "", tg: false, bot: "", mine: null};
  function load() {
    return API.call("absList").then(function (r) {
      S.items = r.items; S.loaded = true; S.me = r.me; S.role = r.role; S.tg = r.tg; S.bot = r.bot; S.mine = r.classes;
      draw();
    }).catch(function (e) { if ($("#ab-body")) $("#ab-body").innerHTML = '<div class="empty">' + esc(e.message) + "</div>"; });
  }
  function counts() { var c = {New: 0, Approved: 0, Rejected: 0, All: S.items.length}; S.items.forEach(function (x) { if (c[x.status] != null) c[x.status]++; }); return c; }

  /* ---------- shell ---------- */
  function render() {
    document.documentElement.lang = UI;
    $("#hd-title").textContent = T("title");
    $("#ui-lang").value = UI;
    var signed = !!API.token();
    $("#mode").textContent = signed ? T("signed", {u: API.user() || ""}) : T("not_signed");
    var tabs = signed ? [["inbox", "📥", T("t_inbox")], ["today", "📅", T("t_today")], ["stats", "▥", T("t_stats")], ["settings", "⚙", T("t_settings")]] : [];
    var h = tabs.map(function (t) { return '<button type="button" data-tab="' + t[0] + '" aria-selected="' + (S.tab == t[0]) + '"><span class="ti">' + t[1] + '</span><span class="tl">' + t[2] + "</span>" + (t[0] == "inbox" ? '<span class="ct" hidden></span>' : "") + "</button>"; }).join("");
    $("#tabs").innerHTML = h; $("#btabs").innerHTML = h;
    $$(".tabs button,.btabs button").forEach(function (b) { b.onclick = function () { S.tab = b.dataset.tab; render(); }; });
    if (!signed) return loginUI();
    if (!S.loaded) { $("#main").innerHTML = '<div class="empty"><span class="spin"></span></div>'; load(); return; }
    draw();
  }
  function draw() {
    var c = counts();
    $$(".ct").forEach(function (b) { b.textContent = c.New; b.hidden = !c.New; });
    document.title = (c.New ? "(" + c.New + ") " : "") + T("title") + " — Kegeyli QM";
    $$(".tabs button,.btabs button").forEach(function (b) { b.setAttribute("aria-selected", String(b.dataset.tab == S.tab)); });
    ({inbox: inboxUI, today: todayUI, stats: statsUI, settings: settingsUI})[S.tab]();
  }

  /* ---------- sign in ---------- */
  function loginUI() {
    $("#main").innerHTML = '<div class="card lock" style="max-width:460px;margin:30px auto"><h2>' + T("login_h") + '</h2><div class="note" style="margin:0 0 6px">' + T("staff_only") + "</div>" +
      '<form id="lf"><label for="lu">' + T("user") + '</label><input type="text" id="lu" autocomplete="username" autocapitalize="none" spellcheck="false">' +
      '<label for="lp">' + T("pass") + '</label><input type="password" id="lp" autocomplete="current-password">' +
      '<label class="chk"><input type="checkbox" id="lr"> ' + T("stay") + '</label><div class="acts"><button class="btn wide" id="lb">' + T("signin") + "</button></div></form>" +
      '<div class="note">' + T("no_acct") + "</div></div>";
    $("#lf").onsubmit = function (e) {
      e.preventDefault(); var b = $("#lb"); busy(b, true);
      API.call("login", {user: $("#lu").value.trim(), pass: $("#lp").value, remember: $("#lr").checked}).then(function (r) {
        API.setToken(r.token, r.user, $("#lr").checked, r.role); S.loaded = false; S.tab = "inbox"; render();
      }).catch(function (e) { busy(b, false); $("#lp").value = ""; toast(e.message, "bad"); });
    };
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
      API.call("absNote", {ref: x.ref}).then(function (r) { busy(b, false); dialog(T("note") + " · " + esc(x.ref), '<img src="' + r.data + '" alt="" style="max-width:100%;border-radius:8px">', [{label: T("close"), cls: "alt"}]); })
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
        API.call("absDecide", {ref: x.ref, status: st, comment: $("#dc", dd).value.trim()}).then(function () {
          x.status = st; x.comment = $("#dc", dd).value.trim(); x.decidedBy = S.me; x.decidedAt = new Date().toISOString().replace("T", " ").slice(0, 16);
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
    $("#main").innerHTML = '<div class="grid agrid"><div class="card"><h2>📨 Telegram</h2><div id="tgb"></div></div>' +
      '<div class="card"><h2>' + T("acct") + "</h2><p>" + T("signed_p", {u: esc(S.me), r: T(S.role == "admin" ? "r_admin" : "r_teacher")}) + "</p>" +
      (S.mine ? "<p>" + T("my_cls") + ": <b>" + (S.mine.length ? esc(S.mine.join(", ")) : "—") + "</b></p>" : "<p>" + T("all_cls_p") + "</p>") +
      '<div class="acts"><button class="btn alt" id="so">' + T("signout") + '</button><a class="btn alt" href="/portal/cert-desk.html">🎓 ' + T("cert_desk") + "</a></div></div>" +
      (S.role == "admin" ? '<div class="card wide2"><h2>' + T("cls_h") + '</h2><p class="hint">' + T("cls_p") + '</p><div id="clt"><span class="spin"></span></div></div>' +
        '<div class="card"><h2>👔 ' + T("adm_h") + '</h2><p class="hint">' + T("adm_p") + '</p><div id="wtl"><span class="spin"></span></div></div>' +
        '<div class="card"><h2>🤖 ' + T("bot_h") + '</h2><div id="botb"><span class="spin"></span></div></div>' : "") + "</div>";
    $("#so").onclick = function () { var t = API.token(); API.forget(); if (t) fetch(CFG.api, {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: JSON.stringify({action: "logout", token: t})}).catch(function () {}); S.loaded = false; render(); };
    tgUI();
    if (S.role == "admin") classUI();
  }
  function tgUI() {
    var b = $("#tgb");
    if (!S.bot) { b.innerHTML = '<div class="note warn">' + T("tg_nobot") + "</div>"; return; }
    if (S.tg) {
      b.innerHTML = "<p>✅ " + T("tg_on", {b: "@" + esc(S.bot)}) + '</p><div class="acts"><button class="btn alt sm" id="tgoff">' + T("tg_off") + "</button></div>";
      $("#tgoff").onclick = function () { API.call("absTgOff").then(function () { S.tg = false; tgUI(); }); };
      return;
    }
    b.innerHTML = "<ol class=\"tgsteps\"><li>" + T("tg_s1") + "</li><li>" + T("tg_s2", {b: "@" + esc(S.bot)}) + "</li><li>" + T("tg_s3") + "</li></ol>" +
      '<div class="acts"><button class="btn tg" id="tg1">✈ ' + T("tg_connect") + '</button><button class="btn alt" id="tg2" disabled>' + T("tg_check") + "</button></div>";
    $("#tg1").onclick = function () {
      var w = window.open("about:blank", "_blank");
      API.call("absTgLink").then(function (r) { if (w) w.location = r.url; else location.href = r.url; $("#tg2").disabled = false; })
        .catch(function (e) { if (w) w.close(); toast(e.message == "no_bot" ? T("tg_nobot") : e.message, "bad"); });
    };
    $("#tg2").onclick = function () {
      var x = this; busy(x, true);
      API.call("absTgCheck").then(function (r) { busy(x, false); if (r.linked) { S.tg = true; toast(T("tg_done"), "ok"); tgUI(); } else toast(T("tg_wait"), "bad"); })
        .catch(function (e) { busy(x, false); toast(e.message, "bad"); });
    };
  }
  function shareDialog(title, intro, url, text) {
    dialog(title, "<p>" + intro + '</p><input readonly class="invurl" value="' + esc(url) + '" onclick="this.select()">',
      [{label: "✈️ " + T("share_tg"), click: function () { window.open("https://t.me/share/url?url=" + encodeURIComponent(url) + "&text=" + encodeURIComponent(text), "_blank"); }},
       {label: "📋 " + T("copy"), cls: "alt", click: function () { var m = text + "\n" + url; (navigator.clipboard ? navigator.clipboard.writeText(m) : Promise.reject()).then(function () { toast(T("copied"), "ok"); }).catch(function () { $(".invurl").select(); document.execCommand("copy"); toast(T("copied"), "ok"); }); }},
       {label: T("close"), cls: "alt", click: function (d) { d.close(); classUI(); }}]);
  }
  function adminUI(r) {
    var w = r.watchers || [];
    $("#wtl").innerHTML = (w.length ? '<ul class="wl">' + w.map(function (x) { return '<li><span>✅ <b>' + esc(x.name) + '</b> <small class="hint">' + esc(x.since) + '</small></span><button type="button" class="btn sm alt" data-wrm="' + esc(x.id) + '">' + T("remove") + "</button></li>"; }).join("") + "</ul>" : '<p class="hint">' + T("adm_none") + "</p>") +
      '<div class="acts"><button type="button" class="btn sm" id="w-inv">🔗 ' + T("adm_inv") + "</button></div>";
    $("#w-inv").onclick = function () { var b = this; busy(b, true); API.call("absWatchInvite").then(function (x) { busy(b, false); shareDialog(T("adm_inv"), T("adm_p2"), x.url, T("adm_msg")); }).catch(function (e) { busy(b, false); toast(e.message, "bad"); }); };
    $$("[data-wrm]").forEach(function (b) { b.onclick = function () { if (!confirm(T("remove") + "?")) return; busy(b, true); API.call("absWatchRemove", {id: b.dataset.wrm}).then(function () { classUI(); }).catch(function (e) { busy(b, false); toast(e.message, "bad"); }); }; });
    var pu = "https://t.me/" + r.bot + "?start=report";
    $("#botb").innerHTML = "<p>" + T("bot_p") + '</p><input readonly class="invurl" value="' + esc(pu) + '" onclick="this.select()"><div class="acts"><a class="btn sm" href="https://t.me/share/url?url=' + encodeURIComponent(pu) + '" target="_blank" rel="noopener">✈️ ' + T("share_tg") + '</a><a class="btn sm alt" href="' + esc(pu) + '" target="_blank" rel="noopener">@' + esc(r.bot) + "</a></div>";
  }
  function classUI() {
    API.call("absSetup").then(function (r) {
      var users = r.users, cls = Object.keys(HEADS);
      if (!r.bot) { $("#clt").innerHTML = $("#wtl").innerHTML = $("#botb").innerHTML = '<p class="hint">' + T("tg_nobot") + "</p>"; return; }
      adminUI(r);
      $("#clt").innerHTML = '<div class="scroll"><table class="bt clst"><thead><tr><th>' + T("cls") + "</th><th>" + T("head") + "</th><th>Telegram</th><th></th></tr></thead><tbody>" +
        cls.map(function (c) {
          var x = r.classes[c] || {};
          return "<tr><td><b>" + esc(c) + "</b></td><td>" + esc(HEADS[c]) + "</td><td>" +
            (x.tg ? '<span class="tgok">✅<span class="tgl"> ' + esc(x.tgName || T("linked")) + "</span></span>" : '<span class="tgno">—<span class="tgl"> ' + T("not_linked") + "</span></span>") + '</td><td class="tga">' +
            '<button type="button" class="btn sm" data-inv="' + esc(c) + '">🔗 ' + T("inv") + "</button>" +
            (x.tg ? '<button type="button" class="btn sm alt" data-unl="' + esc(c) + '">' + T("unlink") + "</button>" : "") + "</td></tr>";
        }).join("") + "</tbody></table></div>" +
        (r.auto ? "" : '<p class="hint">ℹ️ ' + T("auto_off") + "</p>") +
        '<details class="adv"><summary>' + T("adv") + '</summary><div class="scroll"><table class="bt"><thead><tr><th>' + T("cls") + "</th><th>" + T("desk_user") + "</th></tr></thead><tbody>" +
        cls.map(function (c) {
          var cur = (r.classes[c] || {}).user || "";
          return "<tr><td><b>" + esc(c) + '</b></td><td><select data-c="' + esc(c) + '"><option value="">—</option>' + users.map(function (x) { return '<option value="' + esc(x.n) + '"' + (x.n == cur ? " selected" : "") + ">" + esc(x.n) + (x.tg ? " ✅" : "") + "</option>"; }).join("") + "</select></td></tr>";
        }).join("") + "</tbody></table></div>" +
        '<div class="acts"><button class="btn" id="cls-s">' + T("save") + "</button></div></details>" +
        '<p class="hint">' + T("cls_note") + "</p>" +
        (r.book ? '<div class="acts"><a class="btn alt" href="' + esc(r.book) + '" target="_blank" rel="noopener">' + T("sheet") + " ↗</a></div>" : "");
      $("#cls-s").onclick = function () {
        var b = this; busy(b, true);
        API.call("absSetup", {classes: cls.map(function (c) { return {cls: c, teacher: HEADS[c], user: $('select[data-c="' + c + '"]').value}; })})
          .then(function () { busy(b, false); toast(T("saved"), "ok"); S.loaded = false; load(); }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      };
      $$("[data-inv]").forEach(function (b) { b.onclick = function () {
        var c = b.dataset.inv; busy(b, true);
        API.call("absInvite", {cls: c, teacher: HEADS[c]}).then(function (x) {
          busy(b, false);
          var msg = T("inv_msg", {c: c}) + "\n" + x.url;
          dialog(T("inv_h", {c: esc(c)}), "<p>" + T("inv_p", {t: esc(HEADS[c] || c), c: esc(c)}) + '</p><input readonly class="invurl" value="' + esc(x.url) + '" onclick="this.select()">',
            [{label: "✈️ " + T("share_tg"), click: function () { window.open("https://t.me/share/url?url=" + encodeURIComponent(x.url) + "&text=" + encodeURIComponent(T("inv_msg", {c: c})), "_blank"); }},
             {label: "📋 " + T("copy"), cls: "alt", click: function () { (navigator.clipboard ? navigator.clipboard.writeText(msg) : Promise.reject()).then(function () { toast(T("copied"), "ok"); }).catch(function () { $(".invurl").select(); document.execCommand("copy"); toast(T("copied"), "ok"); }); }},
             {label: T("close"), cls: "alt", click: function (d) { d.close(); classUI(); }}]);
        }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      }; });
      $$("[data-unl]").forEach(function (b) { b.onclick = function () {
        var c = b.dataset.unl;
        if (!confirm(T("unlink_q", {c: c}))) return;
        busy(b, true);
        API.call("absUnlink", {cls: c}).then(function () { toast(T("saved"), "ok"); classUI(); }).catch(function (e) { busy(b, false); toast(e.message, "bad"); });
      }; });
    }).catch(function (e) { $("#clt").innerHTML = '<p class="hint">' + esc(e.message) + "</p>"; });
  }


  document.addEventListener("DOMContentLoaded", function () {
    $("#ui-lang").onchange = function () { UI = this.value; LS.set("desk_ui", UI); render(); };
    if (/^#AB-\d{4}-\d{4}$/.test(location.hash)) S.filter = "All";   // opened from a Telegram message
    render();
    setInterval(function () { if (!document.hidden && API.token() && S.loaded && !document.querySelector("dialog[open]") && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || "")) load(); }, 60000);
    window.addEventListener("hashchange", function () { S.tab = "inbox"; S.filter = "All"; draw(); });
  });
})();
