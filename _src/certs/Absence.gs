/**
 * Kegeyli QM – Absence requests (kegeyliqm.uz/absence/ and the staff page kegeyliqm.uz/absence-desk/)
 * ------------------------------------------------------------------------------------------------
 * Parents report a sick day, a family reason, a late arrival / early leave, or explain a past absence.
 * The class teacher gets a Telegram message and approves or rejects on the staff page; the parent
 * follows the answer with a private link. Doctor's notes are health information: they are stored in a
 * PRIVATE Google Drive folder and only signed-in staff can open them.
 * Data lives in its own spreadsheet "Kegeyli QM – Absences" (made automatically, tabs "Requests" and "Classes").
 * This file works together with Code.gs (sign-in, roles, log) in the same Apps Script project.
 */
var ABS_BOOK = "Kegeyli QM – Absences", ABS_NOTES = "Kegeyli QM – Absence notes (private)";
var ABS_TYPES = ["sick", "family", "late", "early", "past"];
var ABS_H = ["Ref", "Submitted", "Class", "Student", "Parent", "Relation", "Phone", "Type", "From", "To", "Days", "Time",
             "Reason", "Note file", "Status", "Decided by", "Decided at", "Comment to parent", "Key", "Parent chat", "Source"];
var ABS_CH = ["Class", "Class teacher", "Desk user", "Telegram chat", "Telegram name", "Linked on"];
var ABS_DAILY_PER_PHONE = 6, ABS_DAILY_TOTAL = 400;

/* ---------------- storage ---------------- */
var ABS_SS_ = null;   // opened once per run
function absBook_() {
  if (ABS_SS_) return ABS_SS_;
  var P = PropertiesService.getScriptProperties(), id = P.getProperty("ABS_BOOK"), ss = null;
  if (id) { try { ss = SpreadsheetApp.openById(id); } catch (x) { ss = null; } }
  if (!ss) {
    ss = SpreadsheetApp.create(ABS_BOOK);
    var r = ss.getSheets()[0]; r.setName("Requests");
    r.getRange(1, 1, 1, ABS_H.length).setValues([ABS_H]).setFontWeight("bold"); r.setFrozenRows(1);
    var c = ss.insertSheet("Classes");
    c.setFrozenRows(1);
    P.setProperty("ABS_BOOK", ss.getId());
  }
  var rq = ss.getSheetByName("Requests");
  if (rq.getRange(1, ABS_H.length).getValue() != ABS_H[ABS_H.length - 1]) rq.getRange(1, 1, 1, ABS_H.length).setValues([ABS_H]).setFontWeight("bold");
  if (!ss.getSheetByName("Parents")) ss.insertSheet("Parents").getRange(1, 1, 1, 6).setValues([["Phone", "Telegram chat", "Name", "Relation", "Language", "Since"]]).setFontWeight("bold");
  var cs = ss.getSheetByName("Classes");
  if (cs.getRange(1, 4).getValue() != ABS_CH[3]) cs.getRange(1, 1, 1, ABS_CH.length).setValues([ABS_CH]).setFontWeight("bold");
  ABS_SS_ = ss;
  return ss;
}
function absReq_() { return absBook_().getSheetByName("Requests"); }
function absRows_() {
  var sh = absReq_(), n = sh.getLastRow() - 1;
  if (n < 1) return [];
  return sh.getRange(2, 1, n, ABS_H.length).getValues().map(function (r, i) {
    var o = {row: i + 2};
    ["ref", "submitted", "cls", "student", "parent", "relation", "phone", "type", "from", "to", "days", "time", "reason", "note", "status", "decidedBy", "decidedAt", "comment", "key", "pchat", "source"]
      .forEach(function (k, j) { o[k] = r[j]; });
    ["from", "to"].forEach(function (k) { o[k] = iso_(o[k]); });
    ["submitted", "decidedAt"].forEach(function (k) { if (o[k] instanceof Date) o[k] = Utilities.formatDate(o[k], Session.getScriptTimeZone() || "Asia/Tashkent", "yyyy-MM-dd HH:mm"); });
    if (o.time instanceof Date) o.time = Utilities.formatDate(o.time, Session.getScriptTimeZone() || "Asia/Tashkent", "HH:mm");
    if (typeof o.phone == "number") o.phone = "+" + o.phone;
    o.time = String(o.time || "").replace(/^'/, ""); o.pchat = o.pchat ? String(o.pchat) : "";
    o.hasNote = !!o.note; delete o.note;
    return o;
  }).filter(function (o) { return o.ref; });
}
function absClasses_() {
  var sh = absBook_().getSheetByName("Classes"), n = sh.getLastRow() - 1, m = {};
  if (n > 0) sh.getRange(2, 1, n, ABS_CH.length).getValues().forEach(function (r) {
    if (r[0]) m[String(r[0])] = {teacher: r[1], user: String(r[2] || "").toLowerCase(), tg: String(r[3] || ""), tgName: String(r[4] || ""), linked: r[5] instanceof Date ? iso_(r[5]) : String(r[5] || "")};
  });
  return m;
}
function absSaveClasses_(m) {   // m: {cls: {teacher, user, tg, tgName, linked}}
  var sh = absBook_().getSheetByName("Classes"), keys = Object.keys(m).sort(function (a, b) { return parseInt(a) - parseInt(b) || a.localeCompare(b); });
  if (sh.getLastRow() > 1) sh.getRange(2, 1, sh.getLastRow() - 1, ABS_CH.length).clearContent();
  if (keys.length) sh.getRange(2, 1, keys.length, ABS_CH.length).setValues(keys.map(function (c) { var x = m[c]; return [c, x.teacher || "", x.user || "", x.tg || "", x.tgName || "", x.linked || ""]; }));
}
function absMyClasses_(req) {
  if (req.role == "admin") return null;   // null = all classes
  var m = absClasses_(), out = [];
  Object.keys(m).forEach(function (c) { if (m[c].user && m[c].user == String(req.who).toLowerCase()) out.push(c); });
  return out;
}

/* ---------------- public: parents ---------------- */
function absReport_(req, internal) {   // internal: {pchat, source} — only from the bot, never from the website
  internal = internal || {};
  var f = req.form || {};
  if (f.website) return {ok: true, ref: "AB-0000-0000", key: "x"};          // honeypot: bots fill hidden fields
  var cls = clean_(f.cls, 6), student = clean_(f.student, 80), parent = clean_(f.parent, 80), phone = String(f.phone || "").replace(/[^\d+]/g, "").slice(0, 16);
  var type = ABS_TYPES.indexOf(f.type) >= 0 ? f.type : "";
  if (!/^\d{1,2}-[A-Z]$/.test(cls)) return {ok: false, error: "class"};
  if (student.length < 3) return {ok: false, error: "student"};
  if (parent.length < 3) return {ok: false, error: "parent"};
  if (phone.replace(/\D/g, "").length < 9) return {ok: false, error: "phone"};
  if (!type) return {ok: false, error: "type"};
  var from = String(f.from || "").slice(0, 10), to = String(f.to || f.from || "").slice(0, 10);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(from) || !/^\d{4}-\d{2}-\d{2}$/.test(to) || to < from) return {ok: false, error: "dates"};
  var days = absSchoolDays_(from, to);
  if (days > 30) return {ok: false, error: "dates"};
  var time = type == "late" || type == "early" ? clean_(f.time, 5) : "";
  var reason = clean_(f.reason, 400);
  if (reason.length < 3) return {ok: false, error: "reason"};
  if (type == "sick" && days >= 3 && !f.photo) return {ok: false, error: "note"};
  // limits
  var c = CacheService.getScriptCache(), pk = "absp_" + phone, tk = "abst_" + Utilities.formatDate(new Date(), "Asia/Tashkent", "yyyyMMdd");
  var pn = +(c.get(pk) || 0), tn = +(c.get(tk) || 0);
  if (pn >= ABS_DAILY_PER_PHONE || tn >= ABS_DAILY_TOTAL) return {ok: false, error: "limit"};
  c.put(pk, String(pn + 1), 21600); c.put(tk, String(tn + 1), 21600);
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var sh = absReq_(), now = new Date(), ym = Utilities.formatDate(now, "Asia/Tashkent", "yyMM"), seq = 0;
    var refs = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues() : [];
    refs.forEach(function (r) { var m = String(r[0]).match(/^AB-(\d{4})-(\d{4})$/); if (m && m[1] == ym) seq = Math.max(seq, +m[2]); });
    var ref = "AB-" + ym + "-" + ("000" + (seq + 1)).slice(-4), key = randomCode_(8);
    var note = f.photo ? absSaveNote_(ref, f.photo) : "";
    sh.appendRow([ref, now, cls, student, parent, clean_(f.relation, 20), phone, type, absDate_(from), absDate_(to), days, "'" + time, reason, note, "New", "", "", "", key, internal.pchat || "", internal.source || "Website"]);
    sh.getRange(sh.getLastRow(), 9, 1, 2).setNumberFormat("dd.mm.yyyy");
    log_("parent", "Absence reported", ref, cls + " · " + student + " · " + type);
    try { absNotify_({ref: ref, cls: cls, student: student, parent: parent, relation: clean_(f.relation, 20), phone: phone, type: type, from: from, to: to, days: days, time: time, reason: reason, noteId: note, pchat: internal.pchat}); } catch (x) {}
    try { absFrequent_(cls, student); } catch (x) {}
    var bot = PropertiesService.getScriptProperties().getProperty("TG_BOT");
    return {ok: true, ref: ref, key: key, days: days, tg: bot ? "https://t.me/" + bot + "?start=P" + ref.replace(/-/g, "") + key : ""};
  } finally { lock.releaseLock(); }
}
function absStatus_(req) {
  var ref = String(req.ref || "").toUpperCase().trim(), key = String(req.k || "").toUpperCase().trim();
  var r = absRows_().filter(function (x) { return x.ref == ref; })[0];
  if (!r || !key || String(r.key).toUpperCase() != key) return {ok: true, found: false};
  return {ok: true, found: true, req: {ref: r.ref, cls: r.cls, student: r.student, type: r.type, from: r.from, to: r.to, days: r.days, time: r.time,
    status: r.status, decidedAt: r.decidedAt, comment: r.comment, submitted: r.submitted}};
}
function absDate_(s) { return new Date(s + "T00:00:00"); }
function absSchoolDays_(from, to) {   // Monday–Saturday count (the school works six days)
  var d = new Date(from + "T12:00:00"), e = new Date(to + "T12:00:00"), n = 0;
  while (d <= e && n < 400) { if (d.getDay() != 0) n++; d.setDate(d.getDate() + 1); }
  return n;
}
function absSaveNote_(ref, dataUrl) {
  var m = String(dataUrl).match(/^data:(image\/(jpeg|png|webp));base64,(.+)$/);
  if (!m) return "";
  var bytes = Utilities.base64Decode(m[3]);
  if (bytes.length > 4 * 1024 * 1024) return "";
  var it = DriveApp.getFoldersByName(ABS_NOTES), folder = it.hasNext() ? it.next() : DriveApp.createFolder(ABS_NOTES);
  var f = folder.createFile(Utilities.newBlob(bytes, m[1], ref + "." + (m[2] == "jpeg" ? "jpg" : m[2])));   // private: never shared
  return f.getId();
}

/* ---------------- staff ---------------- */
function absList_(req) {
  var mine = absMyClasses_(req), rows = absRows_();
  if (mine) rows = rows.filter(function (r) { return mine.indexOf(String(r.cls)) >= 0; });
  rows.forEach(function (r) { delete r.key; r.pchat = !!r.pchat; });
  return {ok: true, items: rows.reverse(), classes: mine, me: req.who, role: req.role, tg: absTgOf_(req.who) ? true : false, bot: PropertiesService.getScriptProperties().getProperty("TG_BOT") || ""};
}
function absDecide_(req) {
  var ref = String(req.ref || "").toUpperCase(), st = req.status == "Approved" ? "Approved" : req.status == "Rejected" ? "Rejected" : "";
  if (!st) throw new Error("status");
  var r = absRows_().filter(function (x) { return x.ref == ref; })[0];
  if (!r) throw new Error("Not found");
  var mine = absMyClasses_(req);
  if (mine && mine.indexOf(String(r.cls)) < 0) throw new Error("Only the class teacher or an administrator can answer this request");
  var sh = absReq_();
  sh.getRange(r.row, 15, 1, 4).setValues([[st, req.who, new Date(), clean_(req.comment, 300)]]);
  log_(req.who, "Absence " + st.toLowerCase(), ref, clean_(req.comment, 120));
  try { absTellParent_(r, st, req.who, clean_(req.comment, 300)); } catch (x) {}
  return {ok: true, ref: ref, status: st};
}
function absNote_(req) {
  var ref = String(req.ref || "").toUpperCase(), sh = absReq_(), rows = absRows_(), r = rows.filter(function (x) { return x.ref == ref; })[0];
  if (!r) throw new Error("Not found");
  var mine = absMyClasses_(req);
  if (mine && mine.indexOf(String(r.cls)) < 0) throw new Error("Not your class");
  var id = sh.getRange(r.row, 14).getValue();
  if (!id) throw new Error("No note");
  var b = DriveApp.getFileById(id).getBlob();
  log_(req.who, "Opened doctor's note", ref, "");
  return {ok: true, data: "data:" + b.getContentType() + ";base64," + Utilities.base64Encode(b.getBytes())};
}
function absSetup_(req) {   // admin: class list with class teacher names and desk users
  var u = users_(), users = Object.keys(u).map(function (n) { return {n: n, role: u[n].role || "admin", tg: !!u[n].tg}; });
  if (req.classes) {
    var old = absClasses_(), m = {};
    req.classes.forEach(function (c) { if (/^\d{1,2}-[A-Z]$/.test(c.cls)) { var o = old[c.cls] || {}; m[c.cls] = {teacher: clean_(c.teacher, 80), user: clean_(c.user, 30).toLowerCase(), tg: o.tg, tgName: o.tgName, linked: o.linked}; } });
    Object.keys(old).forEach(function (c) { if (!m[c] && old[c].tg) m[c] = old[c]; });
    absSaveClasses_(m);
    log_(req.who, "Class teachers saved", "", Object.keys(m).length + " classes");
  }
  var P = PropertiesService.getScriptProperties();
  var cl = absClasses_(); Object.keys(cl).forEach(function (c) { cl[c].tg = !!cl[c].tg; });
  var w = absWatchers_(), watch = Object.keys(w).map(function (k) { return {id: k, name: w[k].name, since: w[k].since}; });
  return {ok: true, classes: cl, users: users, bot: P.getProperty("TG_BOT") || "", book: absBook_().getUrl(), auto: absTriggersOn_(), watchers: watch};
}

/* ---------------- Telegram ---------------- */
// Make a bot with @BotFather, then in the register sheet: menu "Certificate desk" > "Absences: set Telegram bot".
function menuTelegram() {
  var ui = SpreadsheetApp.getUi(), a = ui.prompt("Telegram bot", "Paste the bot token from @BotFather (looks like 123456789:AA...):", ui.ButtonSet.OK_CANCEL);
  if (a.getSelectedButton() != ui.Button.OK) return;
  var tok = a.getResponseText().trim(), r = tg_("getMe", {}, tok);
  if (!r || !r.ok) return ui.alert("That token did not work. Copy it again from @BotFather.");
  var P = PropertiesService.getScriptProperties(); P.setProperty("TG_TOKEN", tok); P.setProperty("TG_BOT", r.result.username);
  ui.alert("Connected to @" + r.result.username + ". Each class teacher now presses “Connect Telegram” on kegeyliqm.uz/absence-desk/.");
}
function tg_(method, payload, token) {
  token = token || PropertiesService.getScriptProperties().getProperty("TG_TOKEN");
  if (!token) return null;
  var res = UrlFetchApp.fetch("https://api.telegram.org/bot" + token + "/" + method, {method: "post", contentType: "application/json", payload: JSON.stringify(payload || {}), muteHttpExceptions: true});
  try { return JSON.parse(res.getContentText()); } catch (x) { return null; }
}
function absTgOf_(name) { var u = users_()[String(name || "").toLowerCase()]; return u && u.tg ? u.tg : ""; }
function absTgLink_(req) {
  var bot = PropertiesService.getScriptProperties().getProperty("TG_BOT");
  if (!bot) throw new Error("no_bot");
  var code = randomCode_(10); CacheService.getScriptCache().put("tgl_" + code, req.who, 900);
  return {ok: true, url: "https://t.me/" + bot + "?start=" + code, code: code, bot: bot};
}
function absTgCheck_(req) {   // the staff page's "I pressed Start" button: read Telegram now
  if (!CacheService.getScriptCache().get("polling")) absPollOnce_(0); else Utilities.sleep(4000);
  return {ok: true, linked: !!absTgOf_(req.who)};
}
function absTgOff_(req) { var u = users_(); if (u[req.who]) { delete u[req.who].tg; saveUsers_(u); } return {ok: true}; }

/* ---- class teachers without an account: invite link per class ---- */
function absInvite_(req) {   // admin: personal t.me link for one class; the teacher taps it and presses Start
  var bot = PropertiesService.getScriptProperties().getProperty("TG_BOT");
  if (!bot) throw new Error("no_bot");
  var cls = clean_(req.cls, 6);
  if (!/^\d{1,2}-[A-Z]$/.test(cls)) throw new Error("class");
  var P = PropertiesService.getScriptProperties(), code = "C" + randomCode_(11);
  P.getKeys().forEach(function (k) { if (k.indexOf("INV_") == 0) { try { var v = JSON.parse(P.getProperty(k)); if (v.cls == cls || Date.now() - v.t > 14 * 864e5) P.deleteProperty(k); } catch (x) { P.deleteProperty(k); } } });
  P.setProperty("INV_" + code, JSON.stringify({cls: cls, t: Date.now(), by: req.who, teacher: clean_(req.teacher, 80)}));
  absEnsureTriggers_();
  log_(req.who, "Telegram invite made", cls, "");
  return {ok: true, url: "https://t.me/" + bot + "?start=" + code, bot: bot, cls: cls};
}
function absUnlink_(req) {   // admin: stop sending a class's requests to its linked Telegram
  var cls = clean_(req.cls, 6), m = absClasses_();
  if (m[cls] && m[cls].tg) {
    try { tg_("sendMessage", {chat_id: m[cls].tg, text: "ℹ️ " + cls + ": kelmew arzaları endi bul chatqa kelmeydi.\n" + cls + ": absence requests will no longer come here."}); } catch (x) {}
    m[cls].tg = ""; m[cls].tgName = ""; m[cls].linked = ""; absSaveClasses_(m);
    log_(req.who, "Telegram unlinked", cls, "");
  }
  return {ok: true};
}

/* ---------------- wiring into Code.gs ---------------- */
var ABS_PUBLIC = {absReport: absReport_, absStatus: absStatus_};
var ABS_ACTIONS = {absWatchInvite: absWatchInvite_, absWatchRemove: absWatchRemove_, absInvite: absInvite_, absUnlink: absUnlink_, absList: absList_, absDecide: absDecide_, absNote: absNote_, absSetup: absSetup_, absTgLink: absTgLink_, absTgCheck: absTgCheck_, absTgOff: absTgOff_};
var ABS_ADMIN_ONLY = ["absSetup", "absInvite", "absUnlink", "absWatchInvite", "absWatchRemove"];
