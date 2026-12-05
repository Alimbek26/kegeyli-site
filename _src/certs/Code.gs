/**
 * Kegeyli QM – Certificate Register: web service for kegeyliqm.uz
 * ----------------------------------------------------------------
 * Connects the website to the Google Sheet "Kegeyli QM – Certificate Register".
 *   - Certificate desk (kegeyliqm.uz/cert-desk/): makes drafts, confirms stamped certificates,
 *     cancels and revokes. Every desk action needs the secret ADMIN KEY.
 *   - Verify page (kegeyliqm.uz/verify/): anyone can check a certificate. It only ever receives
 *     the public fields: No., name, award type, reason, issue date, status.
 *
 * Install: open the sheet > Extensions > Apps Script, paste this whole file, Save,
 * run "setup" once (it prints your ADMIN KEY), then Deploy > New deployment > Web app,
 * Execute as: Me, Who has access: Anyone. Full steps: SETUP.md in the website repository.
 */

var SHEET = "Register";
var PREFIX = "KQM";
var SITE = "https://kegeyliqm.uz/verify/";
var PHOTO_FOLDER = "Kegeyli QM – Stamped certificates";
var SHOW_PHOTO_PUBLICLY = true;   // show the photo of the stamped certificate on the verify page

// Column headers. Columns are found by these names, so you may move columns around.
var H = {
  id: "Certificate No.", name: "Student full name", cls: "Class", type: "Award type", reason: "Reason",
  date: "Issue date", by: "Issued by", status: "Status", pub: "Public on website", link: "Verification link",
  notes: "Internal notes",
  // added by setup()
  code: "Check code", lang: "Language", tpl: "Template", created: "Created at", stamped: "Stamped on",
  confirmedBy: "Confirmed by", photo: "Stamp photo", note: "Status note", createdBy: "Created by"
};
var NEW_COLS = ["code", "lang", "tpl", "created", "stamped", "confirmedBy", "photo", "note", "createdBy"];
var STATUSES = ["Draft", "Valid", "Cancelled", "Revoked"];
var TYPES = ["Achievement", "Participation", "Test result", "Olympiad", "University admission", "Leadership", "Other"];
var ISSUERS = ["Alimbek Jumamuratov", "Director"];
var CODE_CHARS = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";   // no 0/O, 1/I – easy to read and type

/* ============================== one-time setup ============================== */
function setup() {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName(SHEET);
  if (!sh) throw new Error('No tab called "' + SHEET + '"');
  // 1. extra columns after the existing ones
  var head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  NEW_COLS.forEach(function (k) {
    if (head.indexOf(H[k]) < 0) {
      var c = sh.getLastColumn() + 1;
      if (c > sh.getMaxColumns()) sh.insertColumnAfter(sh.getMaxColumns());
      sh.getRange(1, c).setValue(H[k]).setFontWeight("bold");
      head.push(H[k]);
    }
  });
  var col = cols_(sh), n = sh.getMaxRows() - 1;
  // 2. Status list gets Draft and Cancelled
  sh.getRange(2, col.status, n).setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList(STATUSES, true).setAllowInvalid(false).build());
  // 3. colours: Draft = yellow, Cancelled = grey
  var rules = sh.getConditionalFormatRules(), L = colLetter_(col.status), all = sh.getRange(2, 1, n, sh.getLastColumn());
  var has = function (txt) { return rules.some(function (r) { var c = r.getBooleanCondition(); return c && String(c.getCriteriaValues()[0]).indexOf(txt) >= 0; }); };
  if (!has('="Draft"')) rules.push(SpreadsheetApp.newConditionalFormatRule().whenFormulaSatisfied("=$" + L + '2="Draft"').setBackground("#fff4cc").setRanges([all]).build());
  if (!has('="Cancelled"')) rules.push(SpreadsheetApp.newConditionalFormatRule().whenFormulaSatisfied("=$" + L + '2="Cancelled"').setBackground("#eeeeee").setFontColor("#888888").setStrikethrough(true).setRanges([all]).build());
  sh.setConditionalFormatRules(rules);
  // 4. verification link includes the check code
  var A = colLetter_(col.id), C = colLetter_(col.code);
  sh.getRange(2, col.link).setFormula('=ARRAYFORMULA(IF(' + A + '2:' + A + '="","","' + SITE + '?id="&' + A + '2:' + A + '&IF(' + C + '2:' + C + '="","","&c="&' + C + '2:' + C + ')))');
  // 5. secret admin key
  var p = PropertiesService.getScriptProperties(), key = p.getProperty("ADMIN_KEY");
  if (!key) { key = randomCode_(6) + "-" + randomCode_(6) + "-" + randomCode_(6); p.setProperty("ADMIN_KEY", key); }
  Logger.log("Setup done. Your ADMIN KEY (keep it secret, type it once in the certificate desk): " + key);
  return key;
}
/** Run this if the key was leaked: makes a new key, the old one stops working. */
function newAdminKey() {
  PropertiesService.getScriptProperties().deleteProperty("ADMIN_KEY");
  return setup();
}

/* ================================ web entry ================================ */
function doGet(e) {
  var p = e.parameter || {};
  if (p.action == "verify") return out_(verify_(p.id, p.c), p.callback);
  return out_({ok: true, service: "Kegeyli QM certificate register"}, p.callback);
}
function doPost(e) {
  var req;
  try { req = JSON.parse(e.postData.contents); } catch (x) { return out_({ok: false, error: "bad_request"}); }
  if (req.action == "verify") return out_(verify_(req.id, req.c));
  if (req.action == "login") return out_(login_(req));
  if (req.action == "logout") { dropToken_(req.token); return out_({ok: true}); }
  if (typeof ABS_PUBLIC != "undefined" && ABS_PUBLIC[req.action]) {   // absence requests from parents (Absence.gs)
    try { return out_(ABS_PUBLIC[req.action](req)); } catch (x) { return out_({ok: false, error: String(x.message || x)}); }
  }
  var who = checkKey_(req.key) ? "admin key" : userOf_(req.token);
  if (!who) { Utilities.sleep(1000); return out_({ok: false, error: req.token ? "signed_out" : "wrong_key"}); }
  req.who = who; req.role = who == "admin key" ? "admin" : roleOf_(who);
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);
    var fn = {ping: ping_, issue: issue_, list: list_, get: get_, confirm: confirm_, cancel: cancel_, revoke: revoke_, edit: edit_,
              getConfig: getConfig_, setConfig: setConfig_, log: logList_, backupNow: backupNow_, backupInfo: backupInfo_, setBackup: setBackup_}[req.action] ||
             (typeof ABS_ACTIONS != "undefined" ? ABS_ACTIONS[req.action] : null);
    if (!fn) return out_({ok: false, error: "unknown_action"});
    if (req.role != "admin" && (ADMIN_ONLY.indexOf(req.action) >= 0 || (typeof ABS_ADMIN_ONLY != "undefined" && ABS_ADMIN_ONLY.indexOf(req.action) >= 0))) return out_({ok: false, error: "Only an administrator can do this"});
    return out_(fn(req));
  } catch (x) {
    return out_({ok: false, error: String(x.message || x)});
  } finally { lock.releaseLock(); }
}

/* ================================ public ================================ */
function verify_(id, code) {
  id = normId_(id);
  if (!/^KQM-\d{4}-\d{4}$/.test(id)) return {ok: true, status: "invalid"};
  var sh = sheet_(), col = cols_(sh), r = findRow_(sh, col, id);
  if (!r) return {ok: true, status: "notfound", id: id};
  var v = rowObj_(sh, col, r);
  if (v.status == "Draft") return {ok: true, status: "draft", id: id};
  if (v.status == "Cancelled") return {ok: true, status: "cancelled", id: id};
  if (v.pub !== true) return {ok: true, status: "private", id: id};
  // certificates made by the desk have a check code: it must match (stops guessing other numbers)
  if (v.code && normCode_(code) != v.code) return {ok: true, status: code ? "badcode" : "needcode", id: id};
  var res = {ok: true, status: v.status == "Valid" ? "valid" : "revoked", id: id,
    cert: {id: id, name: v.name, type: v.type, reason: v.reason, date: iso_(v.date), lang: v.lang || "",
           stamped: iso_(v.stamped)}};
  if (res.status == "revoked") res.cert.revoked = iso_(v.noteDate) || "";
  if (SHOW_PHOTO_PUBLICLY && res.status == "valid" && v.photo) res.cert.photo = photoUrl_(v.photo);
  return res;
}

/* ================================ desk actions ================================ */
function ping_(req) { return {ok: true, types: TYPES, issuers: ISSUERS, user: req.who, role: req.role}; }
// teachers may make, print and fix drafts; only administrators confirm, cancel, revoke and change settings
var ADMIN_ONLY = ["confirm", "cancel", "revoke", "setConfig", "log", "backupNow", "backupInfo", "setBackup"];
function roleOf_(name) { var u = users_()[name]; return u && u.role == "teacher" ? "teacher" : "admin"; }

/* ============================ activity log (tab "Log") ============================ */
function logSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName("Log");
  if (!sh) { sh = ss.insertSheet("Log"); sh.getRange(1, 1, 1, 5).setValues([["Time", "User", "Action", "Certificate", "Details"]]).setFontWeight("bold"); sh.setFrozenRows(1); }
  return sh;
}
function log_(who, action, id, details) {
  try { logSheet_().appendRow([new Date(), who || "", action, id || "", clean_(details, 300)]); } catch (x) {}
}
function logList_(req) {
  var sh = logSheet_(), n = sh.getLastRow() - 1;
  if (n < 1) return {ok: true, log: []};
  var k = Math.min(n, 400), v = sh.getRange(n - k + 2, 1, k, 5).getValues();
  return {ok: true, log: v.reverse().map(function (r) { return {t: r[0] instanceof Date ? Utilities.formatDate(r[0], Session.getScriptTimeZone() || "Asia/Tashkent", "yyyy-MM-dd HH:mm") : String(r[0]), u: r[1], a: r[2], id: r[3], d: r[4]}; })};
}

/* ============================ certificate texts (editable from the desk) ============================ */
var TEXT_KEYS = ["school", "region", "title", "leadTop", "leadBot", "cls", "date", "place", "no", "code", "verify", "seal", "dirRole", "dirName", "cslRole", "cslName",
                 "sub_Achievement", "sub_Participation", "sub_Test result", "sub_Olympiad", "sub_University admission", "sub_Leadership", "sub_Other"];
function getConfig_() { var t; try { t = JSON.parse(PropertiesService.getScriptProperties().getProperty("TEXTS") || "{}"); } catch (x) { t = {}; } return {ok: true, texts: t}; }
function setConfig_(req) {
  var src = req.texts || {}, out = {};
  Object.keys(src).forEach(function (k) {
    if (TEXT_KEYS.indexOf(k) < 0 || !src[k]) return;
    var v = {}; ["kaa", "en", "uz", "ru"].forEach(function (l) { var x = clean_(src[k][l], 140); if (x) v[l] = x; });
    if (Object.keys(v).length) out[k] = v;
  });
  PropertiesService.getScriptProperties().setProperty("TEXTS", JSON.stringify(out));
  log_(req.who, "Texts changed", "", Object.keys(out).join(", "));
  return {ok: true, texts: out};
}

/* ============================ backups (copies of this spreadsheet in Google Drive) ============================ */
var BACKUP_FOLDER = "Kegeyli QM – Backups", KEEP_BACKUPS = 12;
function backupFolder_() { var it = DriveApp.getFoldersByName(BACKUP_FOLDER); return it.hasNext() ? it.next() : DriveApp.createFolder(BACKUP_FOLDER); }
function backupNow() {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), f = backupFolder_();
  var name = ss.getName() + " – backup " + Utilities.formatDate(new Date(), Session.getScriptTimeZone() || "Asia/Tashkent", "yyyy-MM-dd HH-mm");
  var copy = DriveApp.getFileById(ss.getId()).makeCopy(name, f);
  var files = [], it = f.getFiles();
  while (it.hasNext()) files.push(it.next());
  files.sort(function (a, b) { return b.getDateCreated() - a.getDateCreated(); });
  files.slice(KEEP_BACKUPS).forEach(function (x) { x.setTrashed(true); });
  PropertiesService.getScriptProperties().setProperty("LAST_BACKUP", new Date().toISOString());
  return copy;
}
function weeklyBackup() { backupNow(); log_("automatic", "Backup", "", "weekly"); }
function backupNow_(req) { var c = backupNow(); log_(req.who, "Backup", "", c.getName()); return backupInfo_(req); }
function backupOn_() { return ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() == "weeklyBackup"; }); }
function setBackup_(req) {
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() == "weeklyBackup") ScriptApp.deleteTrigger(t); });
  if (req.on) ScriptApp.newTrigger("weeklyBackup").timeBased().onWeekDay(ScriptApp.WeekDay.SUNDAY).atHour(3).create();
  log_(req.who, "Weekly backup " + (req.on ? "on" : "off"), "", "");
  return backupInfo_(req);
}
function backupInfo_() {
  var f = backupFolder_(), it = f.getFiles(), files = [];
  while (it.hasNext()) { var x = it.next(); files.push({name: x.getName(), date: Utilities.formatDate(x.getDateCreated(), Session.getScriptTimeZone() || "Asia/Tashkent", "yyyy-MM-dd HH:mm"), url: x.getUrl()}); }
  files.sort(function (a, b) { return a.date < b.date ? 1 : -1; });
  var on = false; try { on = backupOn_(); } catch (x) {}
  return {ok: true, weekly: on, folder: f.getUrl(), files: files.slice(0, KEEP_BACKUPS)};
}
/** Run once from the editor (or the sheet menu) to switch on the Sunday-night backup. */
function turnOnWeeklyBackup() { setBackup_({on: true, who: Session.getEffectiveUser().getEmail()}); backupNow(); }

/* ============================ desk users (login + password) ============================
   Users are added from the sheet: menu "Certificate desk" > "Add or change a desk user".
   Passwords are stored only as salted hashes. A sign-in lasts 12 hours, or 30 days with "stay signed in". */
var MAX_FAILS = 5, LOCK_MIN = 15;
function onOpen() {
  SpreadsheetApp.getUi().createMenu("Certificate desk")
    .addItem("Add or change a desk user", "menuAddUser")
    .addItem("Remove a desk user", "menuRemoveUser")
    .addItem("List desk users", "menuListUsers")
    .addSeparator()
    .addItem("Sign out all devices", "menuSignOutAll")
    .addSeparator()
    .addItem("Back up now", "menuBackup")
    .addItem("Turn on weekly backup", "turnOnWeeklyBackup")
    .addSeparator()
    .addItem("Absences: set Telegram bot", "menuTelegram")
    .addToUi();
}
function users_() { try { return JSON.parse(PropertiesService.getScriptProperties().getProperty("USERS") || "{}"); } catch (x) { return {}; } }
function saveUsers_(u) { PropertiesService.getScriptProperties().setProperty("USERS", JSON.stringify(u)); }
function hash_(salt, pass) {
  var h = salt + "|" + pass;
  for (var i = 0; i < 300; i++) h = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, h + "|" + salt, Utilities.Charset.UTF_8));
  return h;
}
function setUser(name, pass, role) {
  name = String(name || "").trim().toLowerCase();
  if (!/^[a-z0-9._-]{3,30}$/.test(name)) throw new Error("Username: 3–30 letters/digits, no spaces");
  if (String(pass || "").length < 8) throw new Error("Password: at least 8 characters");
  var u = users_(), salt = randomCode_(16);
  u[name] = {salt: salt, hash: hash_(salt, pass), added: iso_(new Date()), role: role == "teacher" ? "teacher" : "admin"};
  saveUsers_(u); signOutUser_(name);
  return name;
}
function menuAddUser() {
  var ui = SpreadsheetApp.getUi();
  var a = ui.prompt("Desk user", "Username (for example: alimbek). If it exists, its password is changed.", ui.ButtonSet.OK_CANCEL);
  if (a.getSelectedButton() != ui.Button.OK) return;
  var b = ui.prompt("Password for " + a.getResponseText().trim(), "At least 8 characters. Tip: close this window's view from others while typing.", ui.ButtonSet.OK_CANCEL);
  if (b.getSelectedButton() != ui.Button.OK) return;
  var c = ui.alert("Role", "Is this person an ADMINISTRATOR?\n\nYES = administrator: can confirm stamped certificates, cancel, revoke and change settings.\nNO = teacher: can only make and print drafts.", ui.ButtonSet.YES_NO);
  try { var n = setUser(a.getResponseText(), b.getResponseText(), c == ui.Button.NO ? "teacher" : "admin"); ui.alert("Saved. “" + n + "” (" + (c == ui.Button.NO ? "teacher" : "administrator") + ") can now sign in at kegeyliqm.uz/cert-desk/"); }
  catch (x) { ui.alert(x.message); }
}
function menuBackup() { var c = backupNow(); log_(Session.getEffectiveUser().getEmail(), "Backup", "", c.getName()); SpreadsheetApp.getUi().alert("Saved a copy in Google Drive, folder “" + BACKUP_FOLDER + "”."); }
function menuRemoveUser() {
  var ui = SpreadsheetApp.getUi(), a = ui.prompt("Remove a desk user", "Username to remove:", ui.ButtonSet.OK_CANCEL);
  if (a.getSelectedButton() != ui.Button.OK) return;
  var n = a.getResponseText().trim().toLowerCase(), u = users_();
  if (!u[n]) return ui.alert("No such user.");
  delete u[n]; saveUsers_(u); signOutUser_(n); ui.alert("Removed “" + n + "”.");
}
function menuListUsers() {
  var u = users_(), k = Object.keys(u);
  SpreadsheetApp.getUi().alert(k.length ? "Desk users:\n" + k.map(function (n) { return "• " + n + " — " + (u[n].role == "teacher" ? "teacher" : "administrator") + " (since " + u[n].added + ")"; }).join("\n") : "No desk users yet. Use “Add or change a desk user”.");
}
function menuSignOutAll() {
  var p = PropertiesService.getScriptProperties(), all = p.getProperties();
  Object.keys(all).forEach(function (k) { if (k.indexOf("T_") == 0) p.deleteProperty(k); });
  SpreadsheetApp.getUi().alert("All devices are signed out.");
}
function login_(req) {
  var name = String(req.user || "").trim().toLowerCase(), c = CacheService.getScriptCache(), fk = "fail_" + name;
  var fails = +(c.get(fk) || 0);
  if (fails >= MAX_FAILS) return {ok: false, error: "Too many wrong passwords. Try again in " + LOCK_MIN + " minutes."};
  var u = users_()[name];
  if (!u || hash_(u.salt, String(req.pass || "")) != u.hash) {
    c.put(fk, String(fails + 1), LOCK_MIN * 60); log_(name, "Sign-in failed", "", ""); Utilities.sleep(1200);
    return {ok: false, error: "Wrong username or password"};
  }
  c.remove(fk);
  var p = PropertiesService.getScriptProperties(), tok = randomCode_(32), days = req.remember ? 30 : 0.5;
  cleanTokens_();
  p.setProperty("T_" + tokHash_(tok), JSON.stringify({u: name, exp: Date.now() + days * 864e5}));
  log_(name, "Signed in", "", req.remember ? "30 days" : "12 hours");
  return {ok: true, token: tok, user: name, days: days, role: u.role == "teacher" ? "teacher" : "admin"};
}
function tokHash_(t) { return Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(t), Utilities.Charset.UTF_8)).slice(0, 40); }
function userOf_(tok) {
  if (!tok || typeof tok != "string") return "";
  var v = PropertiesService.getScriptProperties().getProperty("T_" + tokHash_(tok));
  if (!v) return "";
  try { v = JSON.parse(v); } catch (x) { return ""; }
  if (v.exp < Date.now() || !users_()[v.u]) { dropToken_(tok); return ""; }
  return v.u;
}
function dropToken_(tok) { if (tok) PropertiesService.getScriptProperties().deleteProperty("T_" + tokHash_(tok)); }
function signOutUser_(name) {
  var p = PropertiesService.getScriptProperties(), all = p.getProperties();
  Object.keys(all).forEach(function (k) { if (k.indexOf("T_") == 0) { try { if (JSON.parse(all[k]).u == name) p.deleteProperty(k); } catch (x) {} } });
}
function cleanTokens_() {
  var p = PropertiesService.getScriptProperties(), all = p.getProperties(), now = Date.now();
  Object.keys(all).forEach(function (k) { if (k.indexOf("T_") == 0) { try { if (JSON.parse(all[k]).exp < now) p.deleteProperty(k); } catch (x) { p.deleteProperty(k); } } });
}

// Make drafts: gets the next numbers and check codes. Nothing becomes valid here.
function issue_(req) {
  var sh = sheet_(), col = cols_(sh), list = req.certs || [];
  if (!list.length || list.length > 200) throw new Error("Send 1–200 certificates");
  var ids = colValues_(sh, col.id), year = new Date().getFullYear(), next = 0, last = 1;
  ids.forEach(function (x, i) {
    var m = String(x).match(/^KQM-(\d{4})-(\d{4})$/);
    if (m && +m[1] == year) next = Math.max(next, +m[2]);
    if (String(x).trim()) last = i + 2;
  });
  var now = new Date(), done = [];
  list.forEach(function (c, i) {
    if (!c.name || !String(c.name).trim()) throw new Error("Row " + (i + 1) + ": name is empty");
    next++;
    if (next > 9999) throw new Error("No numbers left this year");
    var id = PREFIX + "-" + year + "-" + ("000" + next).slice(-4), code = randomCode_(4), row = last + 1 + i;
    if (row > sh.getMaxRows()) sh.insertRowsAfter(sh.getMaxRows(), 50);
    var d = c.date ? new Date(c.date + "T00:00:00") : now;
    setRow_(sh, col, row, {id: id, name: clean_(c.name, 120), cls: clean_(c.cls, 10), type: TYPES.indexOf(c.type) >= 0 ? c.type : "Other",
      reason: clean_(c.reason, 500), date: d, by: clean_(c.by, 60) || ISSUERS[0], status: "Draft", pub: false,
      notes: clean_(c.notes, 300), code: code, lang: clean_(c.lang, 5), tpl: clean_(c.tpl, 200), created: now, createdBy: req.who});
    log_(req.who, "Draft made", id, clean_(c.name, 120));
    done.push({id: id, code: code, row: row, name: clean_(c.name, 120), url: SITE + "?id=" + id + "&c=" + code});
  });
  return {ok: true, certs: done};
}

function list_(req) {
  var sh = sheet_(), col = cols_(sh), n = sh.getLastRow() - 1, out = [];
  if (n < 1) return {ok: true, certs: []};
  var data = sh.getRange(2, 1, n, sh.getLastColumn()).getValues();
  data.forEach(function (r, i) {
    if (!String(r[col.id - 1]).trim()) return;
    out.push(fromArr_(col, r, i + 2));
  });
  out.reverse();   // newest first
  return {ok: true, certs: out};
}

function get_(req) {
  var sh = sheet_(), col = cols_(sh), r = findRow_(sh, col, normId_(req.id));
  if (!r) throw new Error("Not found");
  return {ok: true, cert: rowObj_(sh, col, r, true)};
}

// The director has signed and stamped the paper: make it valid and public.
function confirm_(req) {
  var sh = sheet_(), col = cols_(sh), id = normId_(req.id), r = findRow_(sh, col, id);
  if (!r) throw new Error("Not found");
  var v = rowObj_(sh, col, r);
  if (v.status != "Draft") throw new Error("Only a draft can be confirmed (this one is " + v.status + ")");
  if (req.code && v.code && normCode_(req.code) != v.code) throw new Error("Check code does not match this certificate");
  var upd = {status: "Valid", pub: req.pub === false ? false : true, stamped: new Date(), confirmedBy: clean_(req.by, 60) || req.who || ISSUERS[0]};
  if (req.photo) upd.photo = savePhoto_(id, req.photo);
  setRow_(sh, col, r, upd);
  log_(req.who, "Confirmed stamped", id, (upd.photo ? "with photo" : "no photo") + (upd.pub ? "" : ", hidden"));
  return {ok: true, cert: rowObj_(sh, col, r, true)};
}

function cancel_(req) {
  var sh = sheet_(), col = cols_(sh), r = findRow_(sh, col, normId_(req.id));
  if (!r) throw new Error("Not found");
  if (rowObj_(sh, col, r).status != "Draft") throw new Error("Only a draft can be cancelled. Use Revoke for a valid certificate.");
  setRow_(sh, col, r, {status: "Cancelled", pub: false, note: stamp_("Cancelled", req.reason)});
  log_(req.who, "Cancelled", normId_(req.id), req.reason);
  return {ok: true, cert: rowObj_(sh, col, r, true)};
}

function revoke_(req) {
  var sh = sheet_(), col = cols_(sh), r = findRow_(sh, col, normId_(req.id));
  if (!r) throw new Error("Not found");
  if (rowObj_(sh, col, r).status != "Valid") throw new Error("Only a valid certificate can be revoked");
  if (!req.reason || String(req.reason).trim().length < 3) throw new Error("Write the reason for revoking");
  setRow_(sh, col, r, {status: "Revoked", note: stamp_("Revoked", req.reason)});
  log_(req.who, "Revoked", normId_(req.id), req.reason);
  return {ok: true, cert: rowObj_(sh, col, r, true)};
}

// Fix a typo in a DRAFT (before it is printed again and stamped).
function edit_(req) {
  var sh = sheet_(), col = cols_(sh), r = findRow_(sh, col, normId_(req.id));
  if (!r) throw new Error("Not found");
  if (rowObj_(sh, col, r).status != "Draft") throw new Error("Only a draft can be edited. A stamped certificate must be revoked and made again.");
  var c = req.cert || {}, u = {};
  if (c.name) u.name = clean_(c.name, 120);
  if (c.cls != null) u.cls = clean_(c.cls, 10);
  if (c.type && TYPES.indexOf(c.type) >= 0) u.type = c.type;
  if (c.reason != null) u.reason = clean_(c.reason, 500);
  if (c.date) u.date = new Date(c.date + "T00:00:00");
  if (c.by) u.by = clean_(c.by, 60);
  if (c.notes != null) u.notes = clean_(c.notes, 300);
  if (c.lang) u.lang = clean_(c.lang, 5);
  if (c.tpl) u.tpl = clean_(c.tpl, 200);
  setRow_(sh, col, r, u);
  log_(req.who, "Draft edited", normId_(req.id), Object.keys(u).join(", "));
  return {ok: true, cert: rowObj_(sh, col, r, true)};
}

/* ================================ helpers ================================ */
function sheet_() { return SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET); }
function cols_(sh) {
  var head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0], c = {};
  Object.keys(H).forEach(function (k) { var i = head.indexOf(H[k]); if (i >= 0) c[k] = i + 1; });
  ["id", "name", "status", "pub"].forEach(function (k) { if (!c[k]) throw new Error('Column "' + H[k] + '" is missing'); });
  if (!c.code) throw new Error("Run setup() once in the Apps Script editor first");
  var P = PropertiesService.getScriptProperties();
  if (c.by && !P.getProperty("BY_OPEN")) {   // "Issued by" may now be any teacher, not only the two names in the old list
    try { sh.getRange(2, c.by, sh.getMaxRows() - 1).setDataValidation(null); } catch (x) {}
    P.setProperty("BY_OPEN", "1");
  }
  NEW_COLS.forEach(function (k) {   // columns added by later versions appear by themselves
    if (!c[k]) { var n = sh.getLastColumn() + 1; if (n > sh.getMaxColumns()) sh.insertColumnAfter(sh.getMaxColumns()); sh.getRange(1, n).setValue(H[k]).setFontWeight("bold"); c[k] = n; }
  });
  return c;
}
function colValues_(sh, c) {
  var n = sh.getLastRow() - 1;
  return n < 1 ? [] : sh.getRange(2, c, n).getValues().map(function (r) { return r[0]; });
}
function findRow_(sh, col, id) {
  var v = colValues_(sh, col.id);
  for (var i = 0; i < v.length; i++) if (String(v[i]).trim().toUpperCase() == id) return i + 2;
  return 0;
}
function rowObj_(sh, col, r, full) {
  return fromArr_(col, sh.getRange(r, 1, 1, sh.getLastColumn()).getValues()[0], r, full);
}
function fromArr_(col, a, r, full) {
  var o = {row: r};
  Object.keys(col).forEach(function (k) { o[k] = a[col[k] - 1]; });
  o.id = String(o.id).trim().toUpperCase();
  o.code = normCode_(o.code);
  o.pub = o.pub === true || String(o.pub).toUpperCase() == "TRUE";
  var m = String(o.note || "").match(/(\d{4}-\d{2}-\d{2})/); o.noteDate = m ? m[1] : "";
  if (full !== false) ["date", "created", "stamped"].forEach(function (k) { if (o[k] instanceof Date) o[k] = iso_(o[k]); });
  return o;
}
function setRow_(sh, col, r, obj) {
  Object.keys(obj).forEach(function (k) {
    if (!col[k] || k == "link") return;       // never write into the formula column
    sh.getRange(r, col[k]).setValue(obj[k]);
  });
  if (obj.date && col.date) sh.getRange(r, col.date).setNumberFormat("dd.mm.yyyy");
  if (obj.created && col.created) sh.getRange(r, col.created).setNumberFormat("dd.mm.yyyy hh:mm");
  if (obj.stamped && col.stamped) sh.getRange(r, col.stamped).setNumberFormat("dd.mm.yyyy hh:mm");
}
function savePhoto_(id, dataUrl) {
  var m = String(dataUrl).match(/^data:(image\/(jpeg|png|webp));base64,(.+)$/);
  if (!m) throw new Error("Photo must be a JPEG, PNG or WebP image");
  var bytes = Utilities.base64Decode(m[3]);
  if (bytes.length > 4 * 1024 * 1024) throw new Error("Photo is larger than 4 MB");
  var it = DriveApp.getFoldersByName(PHOTO_FOLDER), folder = it.hasNext() ? it.next() : DriveApp.createFolder(PHOTO_FOLDER);
  var f = folder.createFile(Utilities.newBlob(bytes, m[1], id + "." + (m[2] == "jpeg" ? "jpg" : m[2])));
  if (SHOW_PHOTO_PUBLICLY) f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return f.getUrl();
}
function photoUrl_(u) {
  var m = String(u).match(/[-\w]{25,}/);
  return m ? "https://drive.google.com/thumbnail?id=" + m[0] + "&sz=w1600" : "";
}
function checkKey_(k) {
  var key = PropertiesService.getScriptProperties().getProperty("ADMIN_KEY");
  return !!key && typeof k == "string" && k.trim().toUpperCase() == key;
}
function normId_(id) { return String(id || "").trim().toUpperCase().replace(/\s+/g, "").replace(/[–—]/g, "-"); }
function normCode_(c) { return String(c || "").trim().toUpperCase().replace(/[^A-Z0-9]/g, ""); }
function randomCode_(n) { var s = ""; for (var i = 0; i < n; i++) s += CODE_CHARS.charAt(Math.floor(Math.random() * CODE_CHARS.length)); return s; }
function clean_(s, max) { return String(s == null ? "" : s).replace(/[\u0000-\u001f]/g, " ").replace(/^[=+\-@]+/, "").trim().slice(0, max || 200); }
function stamp_(what, reason) { return what + " " + iso_(new Date()) + (reason ? ": " + clean_(reason, 200) : ""); }
function iso_(d) {
  if (!d) return "";
  if (!(d instanceof Date)) { var s = String(d); return /^\d{4}-\d{2}-\d{2}/.test(s) ? s.slice(0, 10) : s; }
  return Utilities.formatDate(d, Session.getScriptTimeZone() || "Asia/Tashkent", "yyyy-MM-dd");
}
function colLetter_(n) { var s = ""; while (n > 0) { var m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; }
function out_(obj, cb) {
  var s = JSON.stringify(obj);
  if (cb && /^[A-Za-z_$][\w$]{0,40}$/.test(cb))
    return ContentService.createTextOutput(cb + "(" + s + ")").setMimeType(ContentService.MimeType.JAVASCRIPT);
  return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.JSON);
}
