/* ===== Certificate rules for the Data check (certs-check.js) =====
   Plain JS without a page or database, tested in tests/unit/cert_rules_test.js.
   CRU.check(cert, today) → [{ code, now, exp }]: what looks wrong in ONE certificate record.
   It only points at a record; a person compares it with the PDF and corrects it. */
var CRU = (function () {
  // score → level. nat = national subject certificate, lang = national language certificate (CEFR)
  var BANDS = {
    nat: [[70, 'A+'], [65, 'A'], [60, 'B+'], [55, 'B'], [50, 'C+'], [46, 'C']],
    lang: [[65, 'C1'], [51, 'B2'], [38, 'B1']],
    ielts: [[8.5, 'C2'], [7, 'C1'], [5.5, 'B2'], [4, 'B1']]
  };
  var YEARS = { nat: 3, lang: 2, ielts: 2 };
  function kind(c) {
    var s = (c.cert_type || '').toLowerCase();
    if (/ielts/.test(s)) return 'ielts';
    if (/\bsat\b|scholastic/.test(s)) return 'sat';
    if (/^chet til/.test(s)) return 'lang';
    if (/^umumta/.test(s)) return 'nat';
    return 'other';
  }
  function num(v) { var s = String(v == null ? '' : v).trim().replace(',', '.'); return /^\d+(\.\d+)?$/.test(s) ? +s : null; }
  function level(k, n) { var b = BANDS[k]; if (!b || n == null) return null; for (var i = 0; i < b.length; i++) if (n >= b[i][0]) return b[i][1]; return null; }
  function utc(d) { return Date.parse(String(d).slice(0, 10) + 'T00:00:00Z'); }
  // last valid day: N years after the first day, minus one day
  function endOf(from, years) { var x = new Date(utc(from)); x.setUTCFullYear(x.getUTCFullYear() + years); x.setUTCDate(x.getUTCDate() - 1); return x.toISOString().slice(0, 10); }
  function inRange(k, n, c) {
    if (k === 'ielts') return n >= 0 && n <= 9 && n * 2 === Math.round(n * 2);
    // a SAT record copied from EduERP under Maths holds only the Math section (200–800)
    if (k === 'sat') return n % 10 === 0 && (/matem|math|математ/i.test(c.subject || '') ? n >= 200 && n <= 800 : n >= 400 && n <= 1600);
    return n >= 0 && n <= 100;
  }
  function check(c, today) {
    var k = kind(c), n = num(c.result), lv = (c.level || '').trim(), out = [];
    var add = function (code, now, exp) { out.push({ code: code, now: now || '', exp: exp || '' }); };
    if (k !== 'other' && n != null && !inRange(k, n, c)) add('range', String(c.result));
    else if (k === 'sat') { if (lv) add('level', c.result + ' · ' + lv, String(c.result)); }
    else if (k !== 'other' && n != null && lv) { var w = level(k, n); if (w && w !== lv.toUpperCase()) add('band', c.result + ' · ' + lv, c.result + ' · ' + w); }
    if (c.valid_from && c.valid_from > today) add('future', c.valid_from);
    if (YEARS[k] && c.valid_from && c.valid_to) { var e = endOf(c.valid_from, YEARS[k]); if (Math.abs(utc(c.valid_to) - utc(e)) > 86400000) add('dates', c.valid_to, e); }   // one day of difference is normal
    if (k !== 'other' && (!String(c.cert_number || '').trim() || (!String(c.result || '').trim() && !lv) || !c.valid_from)) add('empty');
    return out;
  }
  function normNo(s) { return String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); }
  return { check: check, kind: kind, level: level, endOf: endOf, normNo: normNo };
})();
if (typeof module !== 'undefined') module.exports = CRU;
