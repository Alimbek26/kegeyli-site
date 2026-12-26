/* Key indicators: the sheets as plain grids, one source for the page, the print and the Excel file (indicators-xlsx.js), so all three always agree.
   Layout, order and wording follow the agency's workbook (always Uzbek Cyrillic); do not translate or reorder columns here.
   A cell = { v, k, c, r }: value, kind (title | no | th | td | name | sum | bad | sign | note), columns and rows it covers; null = left out (covered or empty). */
var INS = (function () {
  var S = 'Кегейли тумани ихтисослаштирилган мактаби', DIR = S + ' директори';
  var SUBN = { ma: 'математика', fiz: 'физика', kim: 'кимё', bio: 'биология', inf: 'информатика', ona: 'она тили ва адабиёти', tar: 'ўзбекистон тарихи' }, NONE = 'мавжуд эмас';
  var LANG = [[/ingliz|english/i, 'Инглиз тили'], [/turk/i, 'Турк тили'], [/nemis/i, 'Немис тили'], [/fran/i, 'Француз тили'], [/arab/i, 'Араб тили'], [/koreys/i, 'Корейс тили'], [/xitoy/i, 'Хитой тили'], [/yapon/i, 'Япон тили'], [/fors/i, 'Форс тили']];
  var c = function (v, k, cs, rs) { return { v: v, k: k || 'td', c: cs || 1, r: rs || 1 }; }, th = function (v, cs, rs) { return c(v, 'th', cs, rs); }, yl = function (y) { return y.label + ' ўқув йили'; };
  var dash = function (y) { return y.label.replace('/', '-') + '-ўқув йилида '; };
  function frame(name, no, title, n, widths, rows, dir, extra) {
    var out = [[c(no, 'no', n)], [c(title, 'title', n)], []].concat(rows, extra || [], [[], [c(DIR, 'sign', Math.max(1, Math.ceil(n / 2))), c('_____________' + dir, 'sign', Math.max(1, Math.floor(n / 2)))]]);
    return { name: name, no: no, widths: widths, cols: n, rows: out };
  }
  var IEH = ['5.5', '6', '6.5', '7', '7.5', '8', '8.5', '9'], SATH = ['1000 дан паст', '1000 +', '1200 +', '1400 +', '1500 +'];

  /* o = INC.build(), p = { t: { kpi, 1, 2, 3, f, 6, 9 }, lists: bool, dir: 'Ф.Низаматдинова' } → [sheet] */
  function make(o, p) {
    var Y = o.years, D = p.dir, out = [], T = p.t, res = 'НАТИЖАЛАРИ';
    var list = function (rows, n) { return rows.length ? rows : [[c(''), c(NONE, 'name', n - 1)]]; };
    if (T.kpi) { var k = INC.kpis(o), rows = [[th('№'), th('Кўрсаткич'), th('Манба')].concat(Y.map(function (y) { return th(yl(y)); }))];
      k.forEach(function (r, i) { if (i === 0) rows.push([c('Таълим сифати самарадорлиги', 'group', 7)]); if (i === 13) rows.push([c('Битирувчиларнинг иш билан таъминланганлиги', 'group', 7)]);
        rows.push([c(i + 1), c(r[0], 'name'), c(r[1])].concat(r[2].map(function (v) { return c(v == null ? '' : v); }))); });
      out.push(frame('Кўрсаткичлар', '', 'Мактаб фаолияти самарадорлигининг АСОСИЙ КЎРСАТКИЧЛАРИ\n' + S, 7, [5, 62, 11, 14, 14, 14, 14], rows, D)); }
    if (T[1]) { var h1 = [th('Ўқув йиллар', 1, 3), th('Жами битирувчи', 1, 3)], h2 = [], h3 = [];
      INC.SUBJ.forEach(function (s) { h1.push(th(SUBN[s].toUpperCase(), 7)); h2.push(th('Иштирок этганлар', 1, 2), th('Баҳолаш натижалари', 6)); INC.LV.forEach(function (l) { h3.push(th(l)); }); });
      out.push(frame('1-ж', '1-жадвал', S + ' ўқувчиларининг миллий сертификати\n' + res, 51, [14, 10].concat(INC.SUBJ.reduce(function (a) { return a.concat([9, 4, 4, 4, 4, 4, 4]); }, [])), [h1, h2, h3].concat(Y.map(function (y) {
        return [c(yl(y), 'name'), c(y.total)].concat(INC.SUBJ.reduce(function (a, s) { return a.concat([c(y.natN[s], 'sum')], y.nat[s].map(function (v) { return c(v); })); }, [])); })), D));
      if (p.lists) Y.forEach(function (y, i) { out.push(frame('1.' + (i + 1) + '-ж ' + y.label.replace('/', '-'), '1.' + (i + 1) + '-жадвал', dash(y) + S + ' ўқувчиларининг миллий сертификати\n' + res, 9, [5, 42, 13, 13, 13, 13, 13, 15, 15],
        [[th('№', 1, 2), th('Ўқувчининг Ф.И.Ш.', 1, 2), th('Фанлар бўйича олинган даража (A+, A, B+, B, C+, C)', 7)], INC.SUBJ.map(function (s) { return th(SUBN[s]); })]
          .concat(list(y.lists.nat.map(function (r, n) { return [c(n + 1), c(r.name, 'name')].concat(INC.SUBJ.map(function (s) { return c(r.lv[s] || ''); })); }), 9), [[c(''), c('Жами (иштирок этганлар)', 'sum')].concat(INC.SUBJ.map(function (s) { return c(y.natN[s], 'sum'); }))]), D)); }); }
    if (T[2]) { out.push(frame('2-ж', '2-жадвал', S + ' ўқувчиларининг IELTS имтиҳони\n' + res, 11, [22, 12, 8, 8, 8, 8, 8, 8, 8, 8, 11], [[th('Ўқув йиллар', 1, 2), th('Жами битирувчи', 1, 2), th('IELTS кўрсаткичлари', 8), th('Ўртача балл', 1, 2)], IEH.map(function (v) { return th(v); })]
        .concat(Y.map(function (y) { return [c(yl(y), 'name'), c(y.total)].concat(y.ielts.map(function (v) { return c(v); }), [c(y.ieltsAvg == null ? '' : y.ieltsAvg.toFixed(2), 'sum')]); })), D));
      if (p.lists) Y.forEach(function (y, i) { out.push(frame('2.' + (i + 1) + '-ж ' + y.label.replace('/', '-'), '2.' + (i + 1) + '-жадвал', dash(y) + S + ' ўқувчиларининг IELTS имтиҳони\n' + res, 10, [5, 42, 8, 8, 8, 8, 8, 8, 8, 8],
        [[th('№', 1, 2), th('Ўқувчининг Ф.И.Ш.', 1, 2), th('IELTS кўрсаткичлари', 8)], IEH.map(function (v) { return th(v); })].concat(list(y.lists.ielts.map(function (r, n) { return [c(n + 1), c(r.name, 'name')].concat(IEH.map(function (_, j) { return c(j === r.i ? 1 : ''); })); }), 10),
          [[c(''), c('Жами (ўқувчилар)', 'sum')].concat(y.ielts.map(function (v) { return c(v, 'sum'); }))]), D)); }); }
    if (T.f) { out.push(frame('Chet tili йиғма', '___-жадвал', S + ' ўқувчиларининг чет тилини билиш даражасини аниқлаш бўйича миллий сертификат\n' + res, 7, [22, 12, 10, 10, 10, 18, 20], [[th('Ўқув йиллар', 1, 2), th('Жами битирувчи', 1, 2), th('Миллий сертификат даражалари', 3), th('Жами сертификат олганлар', 1, 2), th('Сертификат олганлар улуши, %', 1, 2)], INC.CE.map(function (v) { return th(v); })]
        .concat(Y.map(function (y) { return [c(yl(y), 'name'), c(y.total)].concat(y.cefr.map(function (v) { return c(v); }), [c(y.cefrN, 'sum'), c(y.total ? (Math.round(y.cefrN / y.total * 1000) / 10).toFixed(1) + '%' : '', 'sum')]); })), D));
      if (p.lists) Y.forEach(function (y, i) { out.push(frame('Chet tili ' + y.label.replace('/', '-'), '___.' + (i + 1) + '-жадвал', dash(y) + S + ' ўқувчиларининг чет тилини билиш даражасини аниқлаш бўйича миллий сертификат\n' + res, 6, [5, 42, 18, 10, 10, 10],
        [[th('№', 1, 2), th('Ўқувчининг Ф.И.Ш.', 1, 2), th('Чет тили', 1, 2), th('Миллий сертификат даражалари', 3)], INC.CE.map(function (v) { return th(v); })].concat(list(y.lists.cefr.map(function (r, n) { var l = LANG.filter(function (q) { return q[0].test(r.lang); })[0];
          return [c(n + 1), c(r.name, 'name'), c(l ? l[1] : r.lang)].concat(INC.CE.map(function (_, j) { return c(j === r.i ? 1 : ''); })); }), 6), [[c(''), c('Жами (ўқувчилар)', 'sum'), c('')].concat(y.cefr.map(function (v) { return c(v, 'sum'); }))]), D)); }); }
    if (T[3]) { out.push(frame('3-ж', '3-жадвал', S + ' ўқувчиларининг SAT имтиҳони\n' + res, 8, [22, 12, 13, 11, 11, 11, 11, 12], [[th('Ўқув йиллар', 1, 2), th('Жами битирувчи', 1, 2), th('SAT кўрсаткичлари', 5), th('Ўртача балл', 1, 2)], SATH.map(function (v) { return th(v); })]
        .concat(Y.map(function (y) { return [c(yl(y), 'name'), c(y.total)].concat(y.sat.map(function (v) { return c(v); }), [c(y.satAvg == null ? '' : y.satAvg, 'sum')]); })), D));
      if (p.lists) Y.forEach(function (y, i) { out.push(frame('3.' + (i + 1) + '-ж ' + y.label.replace('/', '-'), '3.' + (i + 1) + '-жадвал', dash(y) + S + ' ўқувчиларининг SAT имтиҳони\n' + res, 7, [5, 42, 13, 11, 11, 11, 11],
        [[th('№', 1, 2), th('Ўқувчининг Ф.И.Ш.', 1, 2), th('SAT кўрсаткичлари', 5)], SATH.map(function (v) { return th(v); })].concat(list(y.lists.sat.map(function (r, n) { return [c(n + 1), c(r.name, 'name')].concat(SATH.map(function (_, j) { return c(j === r.i ? r.v : ''); })); }), 7),
          [[c(''), c('Жами (ўқувчилар)', 'sum')].concat(y.sat.map(function (v) { return c(v, 'sum'); }))]), D)); }); }
    if (T[6]) { var six = frame('6-ж', '6-жадвал', S + ' ўқувчиларининг халқаро, минтақавий ва республика олимпиадаларида эришган\n' + res, 6, [6, 22, 27, 27, 27, 27],
        [[th('Т/р'), th('Ўқув йили'), th('Халқаро олимпиадалар (олтин, кумуш, бронза)'), th('Минтақавий олимпиадалар (олтин, кумуш, бронза)'), th('Республика миқёсидаги олимпиадалар (1-, 2-, 3-ўрин)'), th('Бошқалар')]]
          .concat(Y.map(function (y, i) { var v = o.olymp[y.y] || []; return [c(i + 1), c(yl(y), 'name')].concat([0, 1, 2, 3].map(function (j) { var q = c(v[j] || NONE); q.edit = ['o', y.y, j]; q.raw = v[j] || ''; return q; })); })), D); six.id = 'six'; out.push(six); }
    if (T[9]) { var n = 0, nine = frame('9-ж', '9-жадвал', S + ' битирувчиларининг бандлик ҳолати тўғрисида\nМАЪЛУМОТ', 8, [5, 42, 13, 24, 26, 20, 18, 13],
        [['№', 'Битирувчининг Ф.И.Ш.', 'Мактабни битирган йили', 'Иш билан таъминланганлик ҳолати', 'Иш жойи (ташкилот номи)', 'Лавозими', 'Фаолият соҳаси', 'Ишга жойлашган йили'].map(function (v) { return th(v); })]
          .concat(Y.reduce(function (a, y) { return a.concat(y.jobs.map(function (j) { var st = c(j.st, j.st ? 'td' : 'bad'); st.job = j; return [c(++n), c(j.name, 'name'), c(y.label), st].concat(['org', 'pos', 'area', 'year'].map(function (f) { var q = c(j[f] || '—'); q.edit = ['j', j.id, f]; q.raw = j[f]; q.job = j; return q; })); })); }, [])), D); nine.id = 'nine'; out.push(nine); }
    return out;
  }
  return { make: make, DIR: DIR, S: S };
})();
if (typeof module !== 'undefined') module.exports = INS;
