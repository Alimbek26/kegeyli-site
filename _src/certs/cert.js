/* Certificate renderer: builds one A4 landscape certificate as HTML.
   CERT.render(data, opts) -> HTMLElement (.cert, 297 x 210 mm)
   data: {lang, tpl, type, title, sub, name, cls, reason, date, id, code, signers, mark, sample, void, bg}
   bg = the school emblem as a light watermark behind the text (default: on for the emblem designs)
   nl = no lead lines ("usı sertifikat penen sıylanadı" etc.), for letters of thanks */
var CERT = (function () {
  var NAVY = "#353E81", GOLD = "#B8913A", OLIVE = "#3f4d24";
  var SCHOOL = {kaa: "KEGEYLI RAYONÍ QÁNIGELESTIRILGEN MEKTEBI", en: "KEGEYLI DISTRICT SPECIALIZED SCHOOL",
                uz: "KEGEYLI TUMAN IXTISOSLASHTIRILGAN MAKTABI", ru: "КЕГЕЙЛИЙСКАЯ РАЙОННАЯ СПЕЦИАЛИЗИРОВАННАЯ ШКОЛА"};
  var REGION = {kaa: "Qaraqalpaqstan Respublikası", en: "Republic of Karakalpakstan, Uzbekistan",
                uz: "Qoraqalpog‘iston Respublikasi", ru: "Республика Каракалпакстан"};
  var TX = {
    title:   {kaa: "SERTIFIKAT", en: "CERTIFICATE", uz: "SERTIFIKAT", ru: "СЕРТИФИКАТ"},
    leadTop: {kaa: "", en: "This certificate is proudly presented to", uz: "", ru: "Настоящим сертификатом награждается"},
    leadBot: {kaa: "usı sertifikat penen sıylanadı", en: "", uz: "ushbu sertifikat bilan taqdirlanadi", ru: ""},
    cls:     {kaa: "{c}-klass oqıwshısı", en: "Grade {c} student", uz: "{c}-sinf o‘quvchisi", ru: "ученик(ца) {c} класса"},
    date:    {kaa: "Berilgen sánesi", en: "Date of issue", uz: "Berilgan sana", ru: "Дата выдачи"},
    place:   {kaa: "Kegeyli", en: "Kegeyli", uz: "Kegeyli", ru: "Кегейли"},
    no:      {kaa: "Sertifikat №", en: "Certificate No.", uz: "Sertifikat №", ru: "Сертификат №"},
    code:    {kaa: "Tekseriw kodı", en: "Check code", uz: "Tekshiruv kodi", ru: "Код проверки"},
    verify:  {kaa: "Haqıyqıylıǵın tekseriw", en: "Verify this certificate", uz: "Haqiqiyligini tekshirish", ru: "Проверка подлинности"},
    seal:    {kaa: "M.O.", en: "SEAL", uz: "M.O‘.", ru: "М.П."},
    sample:  {kaa: "NAMUNA", en: "SAMPLE", uz: "NAMUNA", ru: "ОБРАЗЕЦ"},
    // printed across an archive copy of a certificate that is no longer valid (desk.js certData sets d.void)
    voidC:   {kaa: "BIYKAR ETILGEN", en: "CANCELLED", uz: "BEKOR QILINGAN", ru: "АННУЛИРОВАН"},
    voidR:   {kaa: "BIYKARLANǴAN", en: "REVOKED", uz: "BEKOR QILINGAN", ru: "ОТОЗВАН"},
    dirRole: {kaa: "Mektep direktorı", en: "School Director", uz: "Maktab direktori", ru: "Директор школы"},
    dirName: {kaa: "F. Nizamatdinova", en: "F. Nizamatdinova", uz: "F. Nizamatdinova", ru: "Ф. Низаматдинова"},
    cslRole: {kaa: "Mektep másláhátshisi", en: "School Counselor", uz: "Maktab maslahatchisi", ru: "Школьный консультант"},
    cslName: {kaa: "A. Jumamuratov", en: "A. Jumamuratov", uz: "A. Jumamuratov", ru: "А. Жумамуратов"}
  };
  // Subtitle under the title, by award type (sheet values)
  var SUB = {
    "Achievement":          {kaa: "Jetiskenlikleri ushın", en: "of Achievement", uz: "Yutuqlari uchun", ru: "за достижения"},
    "Participation":        {kaa: "Qatnasıwshı", en: "of Participation", uz: "Ishtirokchi", ru: "участника"},
    "Test result":          {kaa: "Joqarı nátiyjesi ushın", en: "of Excellence", uz: "Yuqori natijasi uchun", ru: "за высокий результат"},
    "Olympiad":             {kaa: "Olimpiadadaǵı tabısı ushın", en: "of Merit", uz: "Olimpiadadagi muvaffaqiyati uchun", ru: "за успех в олимпиаде"},
    "University admission": {kaa: "Universitetke kiriwi múnásibeti menen", en: "of Recognition", uz: "Universitetga kirgani munosabati bilan", ru: "в честь поступления в университет"},
    "Leadership":           {kaa: "Liderligi ushın", en: "of Leadership", uz: "Yetakchiligi uchun", ru: "за лидерство"},
    "Other":                {kaa: "Tabısları ushın", en: "of Recognition", uz: "Muvaffaqiyatlari uchun", ru: "за успехи"}
  };
  // Suggested reasons ("___" = fill in)
  var IDEAS = {
    "Achievement":          {kaa: "___ boyınsha joqarı jetiskenlikleri ushın", en: "for outstanding achievement in ___", uz: "___ bo‘yicha yuqori yutuqlari uchun", ru: "за выдающиеся достижения в ___"},
    "Participation":        {kaa: "___ is-ilajına belsene qatnasqanı ushın", en: "for active participation in ___", uz: "___ tadbirida faol ishtirok etgani uchun", ru: "за активное участие в ___"},
    "Test result":          {kaa: "IELTS Academic imtihanında ulıwma ___ ball alǵanı ushın", en: "for achieving an overall band score of ___ in IELTS Academic", uz: "IELTS Academic imtihonida umumiy ___ ball olgani uchun", ru: "за общий балл ___ на экзамене IELTS Academic"},
    "Olympiad":             {kaa: "___ pánınen rayon olimpiadasında ___ orındı iyelegeni ushın", en: "for winning ___ place in the district ___ Olympiad", uz: "___ fanidan tuman olimpiadasida ___ o‘rinni egallagani uchun", ru: "за ___ место в районной олимпиаде по ___"},
    "University admission": {kaa: "___ universitetine kiriwi múnásibeti menen", en: "on admission to ___", uz: "___ universitetiga kirgani munosabati bilan", ru: "в честь поступления в ___"},
    "Leadership":           {kaa: "Oqıwshılar keńesindegi ónimli jumısı hám liderligi ushın", en: "for leadership and dedicated service on the Student Council", uz: "O‘quvchilar kengashidagi samarali faoliyati va yetakchiligi uchun", ru: "за лидерство и активную работу в ученическом совете"},
    "Other":                {kaa: "___ ushın", en: "for ___", uz: "___ uchun", ru: "за ___"}
  };
  var DESIGNS = [
    {id: "classic", name: "Classic", hint: "Navy frame, gold corners, centred"},
    {id: "modern", name: "Modern", hint: "Navy side panel, clean layout"},
    {id: "gold", name: "Gold award", hint: "Gold frame and medal, for winners"},
    {id: "uni", name: "University", hint: "For admission to a university"},
    {id: "portrait", name: "Portrait", hint: "Vertical A4, classic frame"},
    {id: "emblem", name: "Emblem", hint: "Large school emblem behind the text"},
    {id: "minimal", name: "Minimal", hint: "White, clean, emblem at the side"},
    {id: "ribbon", name: "Ribbon", hint: "Corner ribbon and gold rosette"},
    {id: "laurel", name: "Laurel", hint: "Gold laurel wreath, for winners"},
    {id: "ornament", name: "Ornament", hint: "Geometric ornament border, for honour certificates"},
    {id: "stars", name: "Stars", hint: "Bright stars, for younger students"},
    {id: "military", name: "Military", hint: "Olive frame, eight-pointed stars and the Watan súyenishi badge, for military-patriotic competitions"}
  ];
  var TPLS = DESIGNS.map(function (x) { return x.id; });
  var BG_ON = {emblem: 1, minimal: 1, ribbon: 1, laurel: 1, ornament: 1};   // designs that show the emblem watermark unless switched off
  // editable texts (from the desk's settings): keep the defaults, apply overrides on top
  var DEF = JSON.parse(JSON.stringify({TX: TX, SUB: SUB, SCHOOL: SCHOOL, REGION: REGION}));
  function setTexts(o) {
    o = o || {};
    Object.keys(DEF.TX).forEach(function (k) { TX[k] = Object.assign({}, DEF.TX[k], o[k] || {}); });
    Object.keys(DEF.SUB).forEach(function (k) { SUB[k] = Object.assign({}, DEF.SUB[k], o["sub_" + k] || {}); });
    Object.keys(DEF.SCHOOL).forEach(function (l) { SCHOOL[l] = (o.school && o.school[l]) || DEF.SCHOOL[l]; REGION[l] = (o.region && o.region[l]) || DEF.REGION[l]; });
  }
  function defaults() { return {TX: DEF.TX, SUB: DEF.SUB, SCHOOL: DEF.SCHOOL, REGION: DEF.REGION}; }
  function cap() {
    return '<svg viewBox="0 0 64 48" aria-hidden="true"><path d="M32 4L2 17l30 13 30-13z" fill="' + GOLD + '"/><path d="M14 23v11c0 5 8 9 18 9s18-4 18-9V23L32 31z" fill="#fff" opacity=".92"/>' +
      '<path d="M56 19v15" stroke="' + GOLD + '" stroke-width="2.2"/><circle cx="56" cy="36" r="2.8" fill="' + GOLD + '"/></svg>';
  }
  var LOGO = "";   // set by the page: CERT.setLogo(url)
  var EMB = {navy: "/photos/brand/emblem-navy.png", gold: "/photos/brand/emblem-gold.png"};   // line-art emblem, see-through PNG

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function fmtDate(iso) {
    var m = String(iso || "").match(/^(\d{4})-(\d{2})-(\d{2})/);
    return m ? m[3] + "." + m[2] + "." + m[1] : esc(iso);
  }
  function title(d) { return d.title || TX.title[d.lang]; }
  function sub(d) { return d.sub != null && d.sub !== "" ? d.sub : ((SUB[d.type] || SUB.Other)[d.lang]); }
  function verifyUrl(d) { return "https://kegeyliqm.uz/verify/?id=" + encodeURIComponent(d.id || "") + (d.code ? "&c=" + d.code : ""); }

  // decorative pieces -------------------------------------------------------
  function guilloche(color, id) {
    var p = "";
    for (var k = 0; k < 18; k++) {
      var a = 60 + k * 9, d = "M0 " + (105 + Math.sin(k) * 4);
      for (var x = 0; x <= 297; x += 6) d += " L" + x + " " + (105 + Math.sin(x / 13 + k * 0.7) * a * 0.55 * Math.cos(x / 61 + k)).toFixed(1);
      p += '<path d="' + d + '"/>';
    }
    return '<svg class="gl" viewBox="0 0 297 210" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="' + color + '" stroke-width=".12" opacity=".16">' + p + "</g></svg>";
  }
  function corner(color) {
    return '<svg viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="' + color + '" stroke-width="1.1" stroke-linecap="round">' +
      '<path d="M2 38V8a6 6 0 0 1 6-6h30"/><path d="M7 38V13a6 6 0 0 1 6-6h25"/>' +
      '<path d="M13 22c0-5 4-9 9-9M13 27c0-8 6-14 14-14"/><circle cx="8" cy="8" r="2.2" fill="' + color + '"/></g></svg>';
  }
  function medal() {
    return '<svg viewBox="0 0 60 84" aria-hidden="true"><path d="M14 0h12l8 26H22z" fill="' + NAVY + '"/><path d="M46 0H34l-8 26h12z" fill="#4b55a0"/>' +
      '<circle cx="30" cy="52" r="24" fill="' + GOLD + '"/><circle cx="30" cy="52" r="19" fill="none" stroke="#fff" stroke-width="1.4" opacity=".8"/>' +
      '<path d="M30 39l3.9 8 8.8 1.3-6.4 6.2 1.5 8.7L30 59l-7.8 4.2 1.5-8.7-6.4-6.2 8.8-1.3z" fill="#fff"/></svg>';
  }
  // laurel wreath: two branches of leaves around a circle, open at the top, joined at the bottom
  function laurel(color) {
    var g = "", R = 41, n = 9;
    [1, -1].forEach(function (m) {            // m = 1 right branch, -1 left branch (mirror)
      var X = function (x) { return m > 0 ? x : 100 - x; };
      var a0 = 100, a1 = -40, st = "";
      for (var k = 0; k <= 20; k++) { var t = (a0 + (a1 - a0) * k / 20) * Math.PI / 180; st += (k ? " L" : "M") + X(50 + R * Math.cos(t)).toFixed(1) + " " + (50 + R * Math.sin(t)).toFixed(1); }
      g += '<path d="' + st + '" fill="none" stroke="' + color + '" stroke-width="1.3" stroke-linecap="round"/>';
      for (var i = 0; i < n; i++) {
        var deg = a0 - 8 + (a1 - a0 + 6) * i / (n - 1), t = deg * Math.PI / 180;
        [[1, 35], [-1, -35]].forEach(function (side) {   // one leaf outside, one inside the stem
          var r = R + side[0] * 4.2, x = X(50 + r * Math.cos(t)), y = 50 + r * Math.sin(t);
          var rot = m > 0 ? deg - 90 + side[1] : 180 - (deg - 90 + side[1]);
          g += '<ellipse cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" rx="5.6" ry="2.1" fill="' + color + '" transform="rotate(' + rot.toFixed(0) + " " + x.toFixed(1) + " " + y.toFixed(1) + ')"/>';
        });
      }
    });
    return '<svg viewBox="-4 -4 108 108" aria-hidden="true">' + g + "</svg>";
  }
  // ornament border: a band of navy rhombs with gold centres all round the page (mm units)
  function ornament(w, h) {
    var b = 9, o = 5, cell = 7, g = "";
    function band(x0, y0, len, horiz) {
      var n = Math.floor(len / cell), pad = (len - n * cell) / 2;
      for (var i = 0; i < n; i++) {
        var cx = horiz ? x0 + pad + cell * (i + .5) : x0 + b / 2, cy = horiz ? y0 + b / 2 : y0 + pad + cell * (i + .5);
        g += '<path d="M' + cx + " " + (cy - 3.3) + "L" + (cx + 3.3) + " " + cy + "L" + cx + " " + (cy + 3.3) + "L" + (cx - 3.3) + " " + cy + 'z" fill="' + NAVY + '"/>' +
             '<path d="M' + cx + " " + (cy - 1.3) + "L" + (cx + 1.3) + " " + cy + "L" + cx + " " + (cy + 1.3) + "L" + (cx - 1.3) + " " + cy + 'z" fill="' + GOLD + '"/>';
      }
    }
    band(o + b, o, w - 2 * (o + b), true); band(o + b, h - o - b, w - 2 * (o + b), true);
    band(o, o + b, h - 2 * (o + b), false); band(w - o - b, o + b, h - 2 * (o + b), false);
    [[o, o], [w - o - b, o], [o, h - o - b], [w - o - b, h - o - b]].forEach(function (c) {   // corner squares
      g += '<rect x="' + c[0] + '" y="' + c[1] + '" width="' + b + '" height="' + b + '" fill="' + NAVY + '"/><rect x="' + (c[0] + 2) + '" y="' + (c[1] + 2) + '" width="' + (b - 4) + '" height="' + (b - 4) + '" fill="none" stroke="' + GOLD + '" stroke-width=".6"/>';
    });
    g += '<rect x="' + o + '" y="' + o + '" width="' + (w - 2 * o) + '" height="' + (h - 2 * o) + '" fill="none" stroke="' + NAVY + '" stroke-width=".5"/>' +
         '<rect x="' + (o + b) + '" y="' + (o + b) + '" width="' + (w - 2 * (o + b)) + '" height="' + (h - 2 * (o + b)) + '" fill="none" stroke="' + NAVY + '" stroke-width=".5"/>' +
         '<rect x="' + (o + b + 2.2) + '" y="' + (o + b + 2.2) + '" width="' + (w - 2 * (o + b + 2.2)) + '" height="' + (h - 2 * (o + b + 2.2)) + '" fill="none" stroke="' + GOLD + '" stroke-width=".35"/>';
    return '<svg class="orn" viewBox="0 0 ' + w + " " + h + '" aria-hidden="true">' + g + "</svg>";
  }
  // stars for the bright design (positions in mm on the A4 page)
  function stars() {
    var S = [[22, 24, 9, GOLD], [40, 15, 5, NAVY], [58, 30, 4, "#e2683c"], [262, 22, 10, GOLD], [244, 36, 5, "#2a9bbb"], [278, 44, 4, NAVY],
             [17, 166, 5, "#2a9bbb"], [20, 188, 8, GOLD], [281, 186, 8, "#e2683c"], [284, 162, 4, GOLD], [12, 120, 4, GOLD], [288, 100, 4, "#2a9bbb"]];   // kept clear of the text area
    var g = S.map(function (x) {
      var p = "";
      for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? x[2] * .42 : x[2]; p += (x[0] + Math.cos(a) * r).toFixed(2) + "," + (x[1] + Math.sin(a) * r).toFixed(2) + " "; }
      return '<polygon points="' + p + '" fill="' + x[3] + '" stroke-linejoin="round"/>';
    }).join("");
    return '<svg class="str" viewBox="0 0 297 210" aria-hidden="true">' + g + "</svg>";
  }
  // gold rosette with two ribbon tails (the emblem sits in the middle)
  function rosette() {
    var pts = "";
    for (var i = 0; i < 48; i++) { var a = i / 48 * Math.PI * 2, r = i % 2 ? 40 : 44; pts += (50 + Math.cos(a) * r).toFixed(1) + "," + (46 + Math.sin(a) * r).toFixed(1) + " "; }
    return '<svg viewBox="0 0 100 130" aria-hidden="true"><path d="M30 70 18 126l14-9 9 13 10-52z" fill="' + NAVY + '"/><path d="M70 70l12 56-14-9-9 13-10-52z" fill="#4b55a0"/>' +
      '<polygon points="' + pts + '" fill="' + GOLD + '"/><circle cx="50" cy="46" r="33" fill="#fffaf0"/><circle cx="50" cy="46" r="30" fill="none" stroke="' + GOLD + '" stroke-width="1.2"/></svg>';
  }
  // military design: eight-pointed star (the star of Uzbekistan's emblem and of local ornament) in corner brackets
  function star8(cx, cy, r, fill) {
    var p = "";
    for (var i = 0; i < 16; i++) { var a = -Math.PI / 2 + i * Math.PI / 8, q = i % 2 ? r * .765 : r; p += (cx + Math.cos(a) * q).toFixed(2) + "," + (cy + Math.sin(a) * q).toFixed(2) + " "; }
    return '<polygon points="' + p + '" fill="' + fill + '"/>';
  }
  function milCorner() {
    return '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M2 38V2h36" fill="none" stroke="' + OLIVE + '" stroke-width="2.4"/>' +
      '<path d="M8.5 38V8.5H38" fill="none" stroke="' + GOLD + '" stroke-width="1"/>' + star8(19.5, 19.5, 6, GOLD) + "</svg>";
  }
  // badge of the "Watan súyenishi" movement: the school's picture with its white background cut away (photos/brand/watan-suyenishi.png)
  var MIL_EMB = "/photos/brand/watan-suyenishi.png";
  function milBadge() { return '<div class="mle"><img src="' + MIL_EMB + '" alt="Watan súyenishi"></div>'; }
  function micro(d) {
    var s = ("KEGEYLI QM · " + (d.id || "KQM") + " · KEGEYLIQM.UZ/VERIFY · ").repeat(14);
    return '<div class="mt mt-t">' + s + '</div><div class="mt mt-b">' + s + "</div>";
  }

  function render(d, o) {
    o = o || {};
    d.lang = TX.title[d.lang] ? d.lang : "kaa";
    var L = d.lang, tpl = TPLS.indexOf(d.tpl) >= 0 ? d.tpl : "classic", el = document.createElement("div");
    var bg = d.bg == null ? !!BG_ON[tpl] : !!d.bg, gold = tpl == "gold" || tpl == "laurel", mil = tpl == "military", plain = tpl == "minimal" || tpl == "stars";
    el.className = "cert cert-" + tpl + " lang-" + L + (bg ? " has-emb" : "");
    var signers = d.signers == 1 ? [["dir"]] : (d.signers == 3 || d.signers == 2) && d.tName ? [["tch"], ["dir"]] : [["csl"], ["dir"]];   // 2 = director + a leader (or the counselor by default)   // the director signs on the right
    var sig = signers.map(function (s, i) {
      var k = s[0], nm = k == "tch" ? esc(d.tName) : TX[k + "Name"][L], rl = k == "tch" ? esc(d.tRole || "") : TX[k + "Role"][L];
      return '<div class="sg"><div class="sgl">' + (k == "dir" && d.mark !== false ? '<span class="seal">' + TX.seal[L] + "</span>" : "") + '</div>' +
        '<div class="sgn">' + nm + '</div><div class="sgr">' + rl + "</div></div>";
    }).join("");
    var hasId = d.id && !d.sample;
    var qr = hasId ? QR.svg(verifyUrl(d), {ecl: "Q", dark: NAVY, border: 0}) :
      '<svg viewBox="0 0 10 10"><rect width="10" height="10" fill="none" stroke="#bbb" stroke-dasharray=".6 .6" stroke-width=".25"/><text x="5" y="5.9" font-size="2.2" text-anchor="middle" fill="#999">QR</text></svg>';
    var clsLine = d.cls ? '<div class="cl">' + esc(TX.cls[L].replace("{c}", d.cls)) + "</div>" : "";
    var lead1 = TX.leadTop[L] && !d.nl ? '<div class="ld">' + TX.leadTop[L] + "</div>" : "";
    var lead2 = TX.leadBot[L] && !d.nl ? '<div class="ld ld2">' + TX.leadBot[L] + "</div>" : "";
    var logo = LOGO ? '<img class="lg" src="' + LOGO + '" alt="">' : "";
    var head = '<div class="sc">' + SCHOOL[L] + '</div><div class="rg">' + REGION[L] + "</div>";
    var core = '<div class="cr">' +
      '<h1 class="tt">' + esc(title(d)) + "</h1>" +
      (sub(d) ? '<div class="st">' + esc(sub(d)) + "</div>" : "") +
      lead1 + '<div class="nm"><span>' + esc(d.name || "—") + "</span></div>" + clsLine + lead2 +
      '<p class="rs">' + esc(d.reason || "") + "</p></div>";
    var foot =
      '<div class="ft">' +
        '<div class="dt"><b>' + TX.date[L] + '</b><span>' + fmtDate(d.date) + "</span><em>" + TX.place[L] + "</em></div>" +
        '<div class="sgs">' + sig + "</div>" +
        '<div class="vf"><div class="qr">' + qr + '</div><div class="vt"><b>' + TX.no[L] + "</b><span class=\"no\">" + esc(hasId ? d.id : "KQM-····-····") + "</span>" +
          "<b>" + TX.code[L] + '</b><span class="cd">' + esc(hasId ? (d.code || "—") : "····") + "</span>" +
          '<i>' + TX.verify[L] + ":<br>kegeyliqm.uz/verify</i></div></div>" +
      "</div>";
    var inner;
    var emb = bg ? '<img class="emb" src="' + (gold || mil ? EMB.gold : EMB.navy) + '" alt="">' : "";
    if (tpl == "minimal") {
      inner = '<div class="mbar"></div><div class="mn"><div class="hd">' + logo + "<div>" + head + "</div></div>" + core + foot + "</div>";
    } else if (tpl == "ornament") {
      inner = ornament(297, 210) + '<div class="mn"><div class="hd">' + logo + "<div>" + head + "</div></div>" + core + foot + "</div>";
    } else if (tpl == "stars") {
      inner = stars() + '<div class="sfr"></div><div class="mn"><div class="hd">' + logo + "<div>" + head + "</div></div>" + core + foot + "</div>";
    } else if (tpl == "modern") {
      inner = '<aside class="sd">' + logo + '<div class="sdn">' + SCHOOL[L] + '</div><div class="sdy">EST. 2022</div></aside>' +
        '<div class="mn">' + '<div class="rg">' + REGION[L] + "</div>" + core + foot + "</div>";
    } else if (tpl == "uni") {
      inner = '<div class="ub"><div class="hd">' + logo + "<div>" + head + '</div></div><div class="ucap">' + cap() + "</div></div>" +
        '<div class="fr3"></div><div class="mn">' + core + foot + "</div>";
    } else {
      var hd = tpl == "laurel" ? '<div class="hd"><div class="wr">' + laurel(GOLD) + logo + "</div><div>" + head + "</div></div>"
                                 : '<div class="hd">' + logo + "<div>" + head + "</div></div>";
      inner = '<div class="fr"></div><div class="fr2"></div>' +
        (tpl == "ribbon" ? "" : (mil ? ["tl", "bl", "br"] : ["tl", "tr", "bl", "br"]).map(function (c) { return '<div class="cn cn-' + c + '">' + (mil ? milCorner() : corner(gold ? GOLD : NAVY)) + "</div>"; }).join("")) +
        (mil ? milBadge() : "") +
        (tpl == "gold" ? '<div class="md">' + medal() + "</div>" : "") +
        (tpl == "ribbon" ? '<div class="rb"><span>KEGEYLI QM</span></div><div class="rs2">' + rosette() + '<img src="' + EMB.navy + '" alt=""></div>' : "") +
        '<div class="mn">' + hd + core + foot + "</div>";
    }
    el.innerHTML = (plain ? "" : guilloche(gold ? GOLD : mil ? OLIVE : NAVY)) + emb + micro(d) + inner +
      (d.void ? '<div class="wm wm-void">' + (d.void == "Revoked" ? TX.voidR : TX.voidC)[L] + "</div>" : d.sample ? '<div class="wm">' + TX.sample[L] + "</div>" : "");
    return el;
  }
  // Certificate data from a register row, for pages that have no desk (the public check page verify/).
  // c: {id, code, name, cls, type, reason, date, lang, tpl, by}; staff: {teachers: [{n, ru, s}], leaders: [{n, ru, r}], role: {kaa: "{s} muǵallimi", ...}}
  // Same rules as the desk: desk.js unpackTpl (design|signers|seal mark|title|subtitle|emblem|no lead lines) and withTeacher.
  function fromRegister(c, staff) {
    var p = String(c.tpl || "").split("|"), tpl = TPLS.indexOf(p[0]) >= 0 ? p[0] : "classic", L = TX.title[c.lang] ? c.lang : "kaa";
    var d = {tpl: tpl, signers: p[1] == "1" ? 1 : p[1] == "3" ? 3 : 2, mark: p[2] !== "0", title: p[3] || "", sub: p[4] || "",
             bg: p[5] == "1" ? true : p[5] == "0" ? false : !!BG_ON[tpl], nl: p[6] == "1",
             lang: L, type: c.type, name: c.name, cls: c.cls, reason: c.reason, date: c.date, id: c.id, code: c.code, by: c.by};
    staff = staff || {};
    var l = (staff.leaders || []).filter(function (x) { return x.n == c.by; })[0], t = (staff.teachers || []).filter(function (x) { return x.n == c.by; })[0], q, subj;
    if (d.signers == 2 && l) {   // leaders are written "Name Surname"
      q = (L == "ru" ? l.ru : l.n).split(/\s+/);
      d.tName = q.length > 1 ? q[0].charAt(0) + ". " + q.slice(1).join(" ") : q[0]; d.tRole = l.r[L] || l.r.en || "";
    }
    if (d.signers == 3 && t) {   // teachers are written "Surname Name"
      q = (L == "ru" ? t.ru : t.n).split(/\s+/);
      d.tName = q.length > 1 ? q[1].charAt(0) + ". " + q[0] : q[0];
      subj = t.s[L] || t.s.en || "";
      d.tRole = subj && staff.role && staff.role[L] ? staff.role[L].replace("{s}", L == "ru" ? subj.toLowerCase() : subj) : "";
    }
    return d;
  }
  // shrink the name and reason until they fit (call after the element is in the page)
  function fit(el) {
    var nm = el.querySelector(".nm span"), box = el.querySelector(".nm");
    if (nm) {
      // sizes in px from the design's own size (a % would be relative to the parent and make the name tiny)
      nm.style.fontSize = ""; nm.style.lineHeight = ""; box.style.whiteSpace = "";
      var base = parseFloat(getComputedStyle(nm).fontSize), s = 1;
      while (nm.scrollWidth > box.clientWidth && s > 0.6) { s -= 0.04; nm.style.fontSize = (base * s) + "px"; }
      // still too long: two lines at a readable size instead of one tiny line
      if (nm.scrollWidth > box.clientWidth) { box.style.whiteSpace = "normal"; nm.style.fontSize = (base * 0.72) + "px"; nm.style.lineHeight = "1.12"; }
    }
    var tt = el.querySelector(".tt"), cr = el.querySelector(".cr");
    if (tt && cr) { tt.style.fontSize = ""; var tb = parseFloat(getComputedStyle(tt).fontSize), q = 1; while (tt.scrollWidth > cr.clientWidth && q > 0.4) { q -= 0.05; tt.style.fontSize = (tb * q) + "px"; } }
    var rs = el.querySelector(".rs");
    if (rs) { rs.style.fontSize = ""; var rb = parseFloat(getComputedStyle(rs).fontSize), r = 1; while (rs.scrollHeight > rs.clientHeight + 1 && r > 0.5) { r -= 0.05; rs.style.fontSize = (rb * r) + "px"; } }
  }
  return {render: render, fit: fit, fromRegister: fromRegister, TX: TX, SUB: SUB, IDEAS: IDEAS, DESIGNS: DESIGNS, verifyUrl: verifyUrl, fmtDate: fmtDate,
          setTexts: setTexts, defaults: defaults, school: function (l) { return SCHOOL[l]; }, region: function (l) { return REGION[l]; },
          portrait: function (d) { return d && d.tpl == "portrait"; }, setLogo: function (u) { LOGO = u; },
          bgDefault: function (tpl) { return !!BG_ON[tpl]; }, setEmblem: function (navy, gold) { EMB = {navy: navy, gold: gold || navy}; }, setMilBadge: function (u) { MIL_EMB = u; }};
})();
