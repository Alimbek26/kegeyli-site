/* A tiny stand-in for Google Apps Script (SpreadsheetApp etc.), used for
   (1) the certificate desk's DEMO mode, before the real Google Sheet is connected, and
   (2) automatic tests. It runs the real Code.gs against an in-memory "sheet". */
var FAKEGAS = (function () {
  function make(store) {
    // store: {rows: [[...]], props: {}, files: []}; dates kept as {"$d": iso}
    var S = store;
    function val(v) { return v && typeof v == "object" && v.$d ? new Date(v.$d) : v; }
    function put(v) { return v instanceof Date ? {$d: v.toISOString()} : v; }
    function makeSheet(get) {
      function rows() { return get(); }
      function ensure(r, c) {
        var R = rows(); while (R.length < r) R.push([]);
        var row = R[r - 1]; while (row.length < c) row.push("");
      }
      function Range(r, c, nr, nc) {
        nr = nr || 1; nc = nc || 1;
        return {
          getValues: function () {
            var out = [], R = rows();
            for (var i = 0; i < nr; i++) { var row = []; for (var j = 0; j < nc; j++) { var x = (R[r - 1 + i] || [])[c - 1 + j]; row.push(x == null ? "" : val(x)); } out.push(row); }
            return out;
          },
          setValue: function (v) { ensure(r, c); rows()[r - 1][c - 1] = put(v); return this; },
          getValue: function () { return this.getValues()[0][0]; },
          setValues: function (a) { for (var i = 0; i < a.length; i++) for (var j = 0; j < a[i].length; j++) Range(r + i, c + j).setValue(a[i][j]); return this; },
          setFormula: function () { return this; }, setNumberFormat: function () { return this; },
          setDataValidation: function () { return this; }, setFontWeight: function () { return this; },
          clearContent: function () { for (var i = 0; i < nr; i++) for (var j = 0; j < nc; j++) { var R = rows(); if (R[r - 1 + i]) R[r - 1 + i][c - 1 + j] = ""; } return this; }
        };
      }
      return {
        getRange: function (r, c, nr, nc) { return Range(r, c, nr, nc); },
        getLastRow: function () { var R = rows(); for (var i = R.length; i > 0; i--) if ((R[i - 1] || []).some(function (x) { return x !== "" && x != null; })) return i; return 0; },
        getLastColumn: function () { return (rows()[0] || []).length; },
        getMaxRows: function () { return Math.max(1000, rows().length); }, getMaxColumns: function () { return Math.max(26, (rows()[0] || []).length); },
        insertColumnAfter: function () {}, insertRowsAfter: function () {}, setFrozenRows: function () {},
        appendRow: function (a) { var n = this.getLastRow() + 1; Range(n, 1, 1, a.length).setValues([a]); },
        getConditionalFormatRules: function () { return []; }, setConditionalFormatRules: function () {}
      };
    }
    var sheet = makeSheet(function () { return S.rows; });
    S.sh = S.sh || {};
    var named = {};
    function other(n) { S.sh[n] = S.sh[n] || []; if (!named[n]) named[n] = makeSheet(function () { S.sh[n] = S.sh[n] || []; return S.sh[n]; }); var o = named[n]; o.setName = function (x) { S.sh[x] = S.sh[n]; named[x] = o; }; return o; }
    var book = {getSheets: function () { return [other("Sheet1")]; }, getSheetByName: function (n) { return S.sh[n] ? other(n) : null; },
      insertSheet: function (n) { S.sh[n] = []; return other(n); }, getId: function () { return "absbook"; }, getUrl: function () { return "https://docs.google.com/abs"; }};
    var logSheet = makeSheet(function () { return S.log; });
    function chain() { var o = {}; ["requireValueInList", "setAllowInvalid", "whenFormulaSatisfied", "setBackground", "setFontColor", "setStrikethrough", "setRanges"].forEach(function (k) { o[k] = function () { return o; }; }); o.build = function () { return {getBooleanCondition: function () { return null; }}; }; return o; }
    var env = {
      SpreadsheetApp: {create: function () { return book; }, openById: function (id) { if (id != "absbook" || !S.sh.Requests) throw new Error("no"); return book; }, getActiveSpreadsheet: function () { return {getSheetByName: function (n) { return n == "Register" ? sheet : (n == "Log" && S.log) ? logSheet : null; },
                         insertSheet: function (n) { S.log = S.log || []; return logSheet; }, getName: function () { return "Register"; }, getId: function () { return "ss"; }}; },
                       newDataValidation: chain, newConditionalFormatRule: chain},
      PropertiesService: {getScriptProperties: function () { return {
        getProperty: function (k) { return S.props[k] || null; }, getProperties: function () { return Object.assign({}, S.props); }, setProperty: function (k, v) { S.props[k] = v; }, deleteProperty: function (k) { delete S.props[k]; }, getKeys: function () { return Object.keys(S.props); }}; }},
      LockService: {getScriptLock: function () { return {waitLock: function () {}, tryLock: function () { return true; }, releaseLock: function () {}}; }},
      Logger: {log: function () {}},
      UrlFetchApp: {fetch: function (url, o) { o = o || {}; S.tg = S.tg || []; var m = url.split("/").pop(), p = typeof o.payload == "string" ? JSON.parse(o.payload || "{}") : o.payload || {}; S.tg.push([m, p]);
        var out = m == "getMe" ? {ok: true, result: {username: "kegeyliqm_bot"}} : m == "getUpdates" ? (function () { var r = (S.tgUpdates || []).splice(0); if (!r.length && p.timeout && S.cache) delete S.cache.conv_live; return {ok: true, result: r}; })() : {ok: true, result: {}};
        return {getContentText: function () { return m == "roster.json" ? JSON.stringify(S.roster || {}) : JSON.stringify(out); }, getBlob: function () { return {getBytes: function () { return [1, 2, 3]; }}; }}; }},
      Session: {getScriptTimeZone: function () { return "Asia/Tashkent"; }, getEffectiveUser: function () { return {getEmail: function () { return "owner"; }}; }},
      ScriptApp: {WeekDay: {SUNDAY: 0, SATURDAY: 6}, getProjectTriggers: function () { return (S.triggers || []).map(function (h) { return {getHandlerFunction: function () { return h; }}; }); },
        deleteTrigger: function (t) { S.triggers = (S.triggers || []).filter(function (h) { return h != t.getHandlerFunction(); }); },
        newTrigger: function (h) { var o = {timeBased: function () { return o; }, onWeekDay: function () { return o; }, atHour: function () { return o; }, everyMinutes: function () { return o; }, nearMinute: function () { return o; }, everyDays: function () { return o; }, inTimezone: function () { return o; }, create: function () { S.triggers = (S.triggers || []).concat([h]); }}; return o; }},
      CacheService: {getScriptCache: function () { S.cache = S.cache || {}; return {
        get: function (k) { return S.cache[k] == null ? null : S.cache[k]; }, put: function (k, v) { S.cache[k] = v; }, remove: function (k) { delete S.cache[k]; }}; }},
      Utilities: {
        sleep: function () {},
        base64Encode: function (b) { return typeof b == "string" ? b : Buffer.from(b.map(function (x) { return x & 255; })).toString("base64"); },
        DigestAlgorithm: {SHA_256: "sha256", MD5: "md5"}, Charset: {UTF_8: "utf8"},
        computeDigest: function (alg, txt) { var c = typeof require == "function" ? require("crypto") : null; if (!c) throw new Error("not in demo"); return Array.prototype.slice.call(c.createHash("sha256").update(String(txt), "utf8").digest()); },
        base64EncodeWebSafe: function (b) { return Buffer.from(b.map(function (x) { return x & 255; })).toString("base64").replace(/\+/g, "-").replace(/\//g, "_"); },
        base64Decode: function (s) { return {length: Math.floor(s.length * 3 / 4), b64: s}; },
        newBlob: function (b, type, name) { return {b64: b.b64, type: type, name: name}; },
        formatDate: function (d, tz, f) { var t = new Date(d.getTime() + 5 * 3600e3).toISOString(); f = f || "yyyy-MM-dd";
          return f.replace("yyyy", t.slice(0, 4)).replace("yy", t.slice(2, 4)).replace("MM", t.slice(5, 7)).replace("dd", t.slice(8, 10)).replace("HH", t.slice(11, 13)).replace("mm", t.slice(14, 16)); }
      },
      DriveApp: {
        Access: {ANYONE_WITH_LINK: 1}, Permission: {VIEW: 1},
        getFoldersByName: function () { return {hasNext: function () { return false; }}; },
        getFileById: function (id) { return {getBlob: function () { var f = (S.files || []).filter(function (x) { return x.id == id; })[0] || {}; var m = String(f.url || "data:image/jpeg;base64,").match(/^data:([^;]+);base64,(.*)$/); return {getContentType: function () { return m[1]; }, getBytes: function () { return m[2]; }}; }, makeCopy: function (name) { S.backups = (S.backups || []).concat([name]); return {getName: function () { return name; }}; }}; },
        createFolder: function () { return {getUrl: function () { return "https://drive.google.com/demo"; },
          getFiles: function () { var a = (S.backups || []).slice(), i = 0; return {hasNext: function () { return i < a.length; }, next: function () { var n = a[i++]; return {getName: function () { return n; }, getDateCreated: function () { return new Date(); }, getUrl: function () { return "#"; }, setTrashed: function () {}}; }}; },
          createFile: function (blob) {
          var id = "demo" + Math.random().toString(36).slice(2) + "xxxxxxxxxxxxxxxxxxxxxxxx";
          S.files = S.files || [];
          S.files.push({id: id, name: blob.name, url: "data:" + blob.type + ";base64," + blob.b64});
          return {setSharing: function () {}, getId: function () { return id; }, getUrl: function () { return "https://drive.google.com/file/d/" + id + "/view"; }};
        }}; }
      },
      ContentService: {MimeType: {JSON: 1, JAVASCRIPT: 2}, createTextOutput: function (s) { return {setMimeType: function () { return {text: s}; }}; }}
    };
    return env;
  }
  // Runs Code.gs source in a sandbox with the fake services; returns {post(obj), get(params), setup()}
  function service(codeSrc, store) {
    var env = make(store), names = Object.keys(env);
    var fn = new Function(names.join(","), codeSrc + "\nreturn {doGet: doGet, doPost: doPost, setup: setup, photoUrl_: photoUrl_, setUser: setUser, run: function (n) { return eval(n)(); }};");
    var api = fn.apply(null, names.map(function (k) { return env[k]; }));
    return {
      post: function (o) { return JSON.parse(api.doPost({postData: {contents: JSON.stringify(o)}}).text); },
      get: function (p) { return JSON.parse(api.doGet({parameter: p}).text); },
      setup: function () { return api.setup(); },
      setUser: function (n, p, r) { return api.setUser(n, p, r); },
      run: function (n) { return api.run(n); },
      store: store
    };
  }
  var HEAD = ["Certificate No.", "Student full name", "Class", "Award type", "Reason", "Issue date", "Issued by", "Status", "Public on website", "Verification link", "Internal notes"];
  function newStore() { return {rows: [HEAD.slice()], props: {}, files: []}; }
  return {service: service, newStore: newStore};
})();
if (typeof module != "undefined") module.exports = FAKEGAS;
