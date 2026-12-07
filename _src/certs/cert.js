/* Certificate renderer: builds one A4 landscape certificate as HTML.
   CERT.render(data, opts) -> HTMLElement (.cert, 297 x 210 mm)
   data: {lang, tpl, type, title, sub, name, cls, reason, date, id, code, signers, mark, sample} */
var CERT = (function () {
  var NAVY = "#353E81", GOLD = "#B8913A";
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
    {id: "portrait", name: "Portrait", hint: "Vertical A4, classic frame"}
  ];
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
  function micro(d) {
    var s = ("KEGEYLI QM · " + (d.id || "KQM") + " · KEGEYLIQM.UZ/VERIFY · ").repeat(14);
    return '<div class="mt mt-t">' + s + '</div><div class="mt mt-b">' + s + "</div>";
  }

  function render(d, o) {
    o = o || {};
    d.lang = TX.title[d.lang] ? d.lang : "kaa";
    var L = d.lang, tpl = ["classic", "modern", "gold", "uni", "portrait"].indexOf(d.tpl) >= 0 ? d.tpl : "classic", el = document.createElement("div");
    el.className = "cert cert-" + tpl + " lang-" + L;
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
    var lead1 = TX.leadTop[L] ? '<div class="ld">' + TX.leadTop[L] + "</div>" : "";
    var lead2 = TX.leadBot[L] ? '<div class="ld ld2">' + TX.leadBot[L] + "</div>" : "";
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
    if (tpl == "modern") {
      inner = '<aside class="sd">' + logo + '<div class="sdn">' + SCHOOL[L] + '</div><div class="sdy">EST. 2022</div></aside>' +
        '<div class="mn">' + '<div class="rg">' + REGION[L] + "</div>" + core + foot + "</div>";
    } else if (tpl == "uni") {
      inner = '<div class="ub"><div class="hd">' + logo + "<div>" + head + '</div></div><div class="ucap">' + cap() + "</div></div>" +
        '<div class="fr3"></div><div class="mn">' + core + foot + "</div>";
    } else {
      inner = '<div class="fr"></div><div class="fr2"></div>' +
        ["tl", "tr", "bl", "br"].map(function (c) { return '<div class="cn cn-' + c + '">' + corner(tpl == "gold" ? GOLD : NAVY) + "</div>"; }).join("") +
        (tpl == "gold" ? '<div class="md">' + medal() + "</div>" : "") +
        '<div class="mn"><div class="hd">' + logo + "<div>" + head + "</div></div>" + core + foot + "</div>";
    }
    el.innerHTML = guilloche(tpl == "gold" ? GOLD : NAVY) + micro(d) + inner +
      (d.sample ? '<div class="wm">' + TX.sample[L] + "</div>" : "");
    return el;
  }
  // shrink the name and reason until they fit (call after the element is in the page)
  function fit(el) {
    var nm = el.querySelector(".nm span"), box = el.querySelector(".nm");
    if (nm) { var s = 100; nm.style.fontSize = ""; while (nm.scrollWidth > box.clientWidth && s > 45) { s -= 4; nm.style.fontSize = s + "%"; } }
    var rs = el.querySelector(".rs");
    if (rs) { var r = 100; rs.style.fontSize = ""; while (rs.scrollHeight > rs.clientHeight + 1 && r > 50) { r -= 5; rs.style.fontSize = r + "%"; } }
  }
  return {render: render, fit: fit, TX: TX, SUB: SUB, IDEAS: IDEAS, DESIGNS: DESIGNS, verifyUrl: verifyUrl, fmtDate: fmtDate,
          setTexts: setTexts, defaults: defaults, school: function (l) { return SCHOOL[l]; }, region: function (l) { return REGION[l]; },
          portrait: function (d) { return d && d.tpl == "portrait"; }, setLogo: function (u) { LOGO = u; }};
})();
