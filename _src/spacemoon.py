# Moon calendar (space/moon/), part of the Space corner, prefix mc-, styles in style.css.
# A month grid with the Moon drawn as it looks each evening over Kegeyli (21:00 Tashkent), the exact times of new,
# first-quarter, full and last-quarter Moon, dark nights for stargazing, meteor showers, a day panel (phase, % lit,
# age, moonrise/moonset, distance) and an .ics file of the next 12 months' full and new Moons.
# Sky maths: the Space corner MODEL (space.py, tested in portal/tests/unit/space_test.js). The calendar is drawn in the
# browser, so it is always current; nothing is stored.
import json

SUB = "space/moon/"
L = lambda a, b, c, d: (a, b, c, d)
WDS = L(["Dú", "Si", "Sá", "Pi", "Ju", "Sh", "Ek"], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"], ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"])
T = {
 "kick": L("Ay kalendarı", "Moon calendar", "Oy kalendari", "Лунный календарь"),
 "h": L("Hár keshe Ay qanday bolatuǵının kór", "See what the Moon looks like every night", "Har kecha Oy qanday bo‘lishini ko‘r", "Какой будет Луна каждую ночь"),
 "p": L("Ay Kegeyli aspanında saat 21:00-de qanday kórinetuǵını, tolıq hám jańa ay waqıtları hám juldızlardı baqlawǵa eń jaqsı qarańǵı túnler.",
        "How the Moon looks in the Kegeyli sky at 9 pm each evening, the exact times of full and new Moon, and the darkest nights for stargazing.",
        "Oy Kegeyli osmonida soat 21:00 da qanday ko‘rinishi, to‘lin va yangi oy vaqtlari hamda yulduzlarni kuzatish uchun eng yaxshi qorong‘i tunlar.",
        "Как выглядит Луна над Кегейли в 21:00 каждый вечер, точное время полнолуний и новолуний и самые тёмные ночи для наблюдения звёзд."),
 "prev": L("Aldınǵı ay", "Previous month", "Oldingi oy", "Предыдущий месяц"), "next": L("Keyingi ay", "Next month", "Keyingi oy", "Следующий месяц"),
 "now": L("Búgin", "Today", "Bugun", "Сегодня"),
 "dark": L("Qarańǵı tún — juldızlarǵa jaqsı", "Dark night — good for stars", "Qorong‘i tun — yulduzlar uchun yaxshi", "Тёмная ночь — хорошо для звёзд"),
 "met": L("Juldız jawını", "Meteor shower", "Yulduz yomg‘iri", "Звездопад"),
 "key": L("Belgiler", "Key", "Belgilar", "Обозначения"),
 "lit": L("Jaqtılanǵan", "Lit", "Yoritilgan", "Освещено"), "age": L("Aydıń jası", "Moon’s age", "Oyning yoshi", "Возраст Луны"),
 "days": L("kún", "days", "kun", "дн."), "rise": L("Ay shıǵadı", "Moonrise", "Oy chiqadi", "Восход Луны"), "set": L("Ay batadı", "Moonset", "Oy botadi", "Заход Луны"),
 "none": L("bul kúni joq", "not this day", "bu kuni yo‘q", "не в этот день"),
 "dist": L("Jerden aralıǵı", "Distance from Earth", "Yerdan masofasi", "Расстояние от Земли"),
 "near": L("jaqın — Ay biraz úlkenirek kórinedi", "close — the Moon looks a little bigger", "yaqin — Oy biroz kattaroq ko‘rinadi", "близко — Луна кажется чуть больше"),
 "far": L("alıs — Ay biraz kishirek kórinedi", "far — the Moon looks a little smaller", "uzoq — Oy biroz kichikroq ko‘rinadi", "далеко — Луна кажется чуть меньше"),
 "at": L("saat {t}-de", "at {t}", "soat {t} da", "в {t}"),
 "tip_h": L("Bul keshe ne baqlaw kerek", "What to look for tonight", "Bu kecha nimani kuzatish kerak", "Что смотреть этой ночью"),
 "tips": {
   "new": L("Ay kórinbeydi — juldızlar, Qus jolı hám juldız jawınları ushın eń jaqsı waqıt.", "No Moon in the sky — the best time for stars, the Milky Way and meteors.", "Oy ko‘rinmaydi — yulduzlar, Somon yo‘li va yulduz yomg‘irlari uchun eng yaxshi vaqt.", "Луны не видно — лучшее время для звёзд, Млечного Пути и метеоров."),
   "wxc": L("Keshte batısta jińishke oraq ay. Onıń qarańǵı bóleginiń de az ǵana kórinetuǵınına dıqqat et — bul «Jer jaqtısı».", "A thin crescent low in the west after sunset. Look for the faint glow on its dark part — that’s “earthshine”.", "Kechqurun g‘arbda ingichka o‘roq oy. Uning qorong‘i qismi ham xira ko‘rinishiga e’tibor ber — bu «Yer nuri».", "Тонкий серп на западе после заката. Присмотрись к слабому свечению тёмной части — это «пепельный свет»."),
   "fq": L("Yarım ay — kraterlerdi kóriw ushın eń jaqsı waqıt: sayalar jaqtılıq penen sayanıń shegarasında uzın boladı.", "Half Moon — the best time to see craters: shadows are long along the line between light and dark.", "Yarim oy — kraterlarni ko‘rish uchun eng yaxshi vaqt: soyalar yorug‘lik va soya chegarasida uzun bo‘ladi.", "Половина Луны — лучшее время для кратеров: длинные тени вдоль границы света и тени."),
   "wxg": L("Ay keshte erte shıǵadı hám túnniń kóp bóleginde aspanda boladı. Durbin menen «teńizlerdi» kór.", "The Moon is up most of the evening. Use binoculars to see its dark “seas”.", "Oy kechqurun erta chiqadi va tunning ko‘p qismida osmonda bo‘ladi. Durbin bilan «dengizlar»ni ko‘r.", "Луна видна почти весь вечер. В бинокль видны тёмные «моря»."),
   "full": L("Tolıq ay Quyash batqanda shıǵadı hám tún boyı aspanda. Juldızlar kem kórinedi, biraq Aydıń ózi ájayıp!", "The full Moon rises at sunset and stays up all night. Fewer stars, but the Moon itself is stunning!", "To‘lin oy Quyosh botganda chiqadi va tun bo‘yi osmonda. Yulduzlar kam ko‘rinadi, lekin Oyning o‘zi ajoyib!", "Полная Луна восходит на закате и светит всю ночь. Звёзд меньше, но сама Луна прекрасна!"),
   "wng": L("Ay keshte keshirek shıǵadı — erte keshte juldızlardı baqla.", "The Moon rises later each night — watch stars early in the evening.", "Oy kechqurun kechroq chiqadi — erta kechqurun yulduzlarni kuzat.", "Луна восходит всё позже — смотри звёзды в начале вечера."),
   "lq": L("Yarım ay túnniń ekinshi yarımında shıǵadı. Keshte aspan qarańǵı — juldızlar ushın jaqsı.", "The half Moon rises after midnight. Evenings are dark — good for stars.", "Yarim oy tunning ikkinchi yarmida chiqadi. Kechqurun osmon qorong‘i — yulduzlar uchun yaxshi.", "Половина Луны восходит после полуночи. Вечера тёмные — хорошо для звёзд."),
   "wnc": L("Tańǵa jaqın shıǵıs tárepte jińishke oraq ay. Keshte aspan qarańǵı.", "A thin crescent in the east just before dawn. Evenings are dark.", "Tongga yaqin sharqda ingichka o‘roq oy. Kechqurun osmon qorong‘i.", "Тонкий серп на востоке перед рассветом. Вечера тёмные."),
 },
 "list_h": L("Usı aydıń tiykarǵı kúnleri", "This month’s main dates", "Shu oyning asosiy kunlari", "Главные даты месяца"),
 "ics": L("Kalendarǵa qosıw: 12 ay ishindegi tolıq hám jańa aylar", "Add to calendar: full & new Moons for 12 months", "Kalendarga qo‘shish: 12 oy ichidagi to‘lin va yangi oylar", "В календарь: полнолуния и новолуния на 12 месяцев"),
 "print": L("Basıp shıǵarıw", "Print", "Chop etish", "Печать"),
 "why_h": L("Ay nege ózgeredi?", "Why does the Moon change?", "Oy nega o‘zgaradi?", "Почему Луна меняется?"),
 "why": L("Ay ózi jaqtılıq shıǵarmaydı — Quyash nurın shaǵılıstıradı. Ay Jerdi 29,5 kúnde aylanıp shıǵadı, hám biz onıń Quyash jaqtılandırǵan bóleginiń hár túrli muǵdarın kóremiz. Jerdiń sayası buǵan qatnaspaydı — ol tek Ay tutılıwında rol oynaydı.",
          "The Moon gives no light of its own — it reflects sunlight. It goes round Earth in about 29.5 days, and we see a different amount of its sunlit half each night. Earth’s shadow has nothing to do with it — that only matters in a lunar eclipse.",
          "Oy o‘zi yorug‘lik chiqarmaydi — Quyosh nurini qaytaradi. Oy Yerni 29,5 kunda aylanib chiqadi va biz uning Quyosh yoritgan qismining har xil miqdorini ko‘ramiz. Yer soyasi bunga aloqador emas — u faqat Oy tutilishida rol o‘ynaydi.",
          "Луна не светится сама — она отражает свет Солнца. Она облетает Землю примерно за 29,5 суток, и мы каждый вечер видим разную часть её освещённой половины. Тень Земли тут ни при чём — она важна только при лунном затмении."),
 "note": L("Waqıtlar Tashkent waqtı boyınsha (UTC+5), Kegeyli ushın esaplanǵan. Súwretler arqa yarım shardan kórinisi.", "Times are Tashkent time (UTC+5), worked out for Kegeyli. Pictures show the view from the northern hemisphere.",
           "Vaqtlar Toshkent vaqti bo‘yicha (UTC+5), Kegeyli uchun hisoblangan. Rasmlar shimoliy yarimshardan ko‘rinishi.", "Время ташкентское (UTC+5), расчёт для Кегейли. Рисунки — вид из северного полушария."),
 "ics_full": L("Tolıq ay", "Full Moon", "To‘lin oy", "Полнолуние"), "ics_new": L("Jańa ay", "New Moon", "Yangi oy", "Новолуние"),
 "nojs": L("Bul bet JavaScript penen isleydi.", "This page needs JavaScript.", "Bu sahifa JavaScript bilan ishlaydi.", "Для этой страницы нужен JavaScript."),
}


def body(i, lang, up, href, more, sp):
    t = {k: (v[i] if isinstance(v, tuple) else {kk: vv[i] for kk, vv in v.items()}) for k, v in T.items()}
    data = json.dumps({"t": t, "lang": lang, "ph": {k: v[i] for k, v in sp.PH.items()}, "monf": sp.MONF[i], "mon": sp.MON[i], "wd": WDS[i], "wdl": sp.WD[i],
                       "met": [[m[0][i], m[1], m[2], m[3]] for m in sp.MET]}, ensure_ascii=False, separators=(",", ":"))
    head = f'<div class="gmhero mc-hero"><span class="gmkick">🌙 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    cal = (f'<section class="mc-wrap" id="mcWrap"><noscript><p>{t["nojs"]}</p></noscript>'
           f'<div class="mc-top"><button type="button" class="mc-nav" id="mcPrev" aria-label="{t["prev"]}">‹</button>'
           f'<h2 id="mcTitle" aria-live="polite">…</h2><button type="button" class="mc-nav" id="mcNext" aria-label="{t["next"]}">›</button>'
           f'<button type="button" class="spc-b mc-today" id="mcToday">{t["now"]}</button></div>'
           f'<div class="mc-wd">{"".join(f"<span>{d}</span>" for d in WDS[i])}</div>'
           f'<div class="mc-grid" id="mcGrid" role="grid"></div>'
           f'<div class="mc-key"><span>{t["key"]}:</span><span><i class="mc-dot dk"></i>{t["dark"]}</span><span>☄️ {t["met"]}</span>'
           f'<span><b class="mc-kp">🌕</b> / <b class="mc-kp">🌑</b> {t["ics_full"]} / {t["ics_new"]}</span></div></section>')
    panel = (f'<section class="mc-day" id="mcDay" aria-live="polite"><div class="mc-dv" id="mcBig"></div><div class="mc-dx">'
             f'<span class="spc-lab" id="mcDate"></span><h2 id="mcName"></h2><div class="mc-nums">'
             f'<div><small>{t["lit"]}</small><b id="mcLit"></b></div><div><small>{t["age"]}</small><b id="mcAge"></b></div>'
             f'<div><small>{t["rise"]}</small><b id="mcRise"></b></div><div><small>{t["set"]}</small><b id="mcSet"></b></div></div>'
             f'<p class="mc-dist"><small>{t["dist"]}</small> <b id="mcKm"></b> <span id="mcKmN"></span></p>'
             f'<h3>🔭 {t["tip_h"]}</h3><p id="mcTip"></p><p class="mc-ev" id="mcEv"></p></div></section>')
    lst = (f'<section class="spc-sec"><h2>📌 {t["list_h"]}</h2><ul class="mc-list" id="mcList"></ul>'
           f'<p class="mc-acts"><button type="button" class="btn p" id="mcIcs">📅 {t["ics"]}</button>'
           f'<button type="button" class="btn" id="mcPrint">🖨️ {t["print"]}</button></p><p class="spc-soft">🕒 {t["note"]}</p></section>')
    why = f'<section class="spc-box mc-why"><h3>💡 {t["why_h"]}</h3><p>{t["why"]}</p></section>'
    return head + cal + panel + lst + why + more + f'<script>var MCD={data};</script><script>{sp.MODEL}</script><script>{APP}</script>'


APP = r"""
(function () {
  var D = MCD, t = D.t, S = SKY, HOUR = 36e5, DAY = 864e5, TZ = 5;
  function $(id) { return document.getElementById(id); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function loc(x) { return new Date(x + TZ * HOUR); }
  function hm(x) { if (x == null) return "—"; var d = loc(x); return pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()); }
  function at(y, m, d, h) { return Date.UTC(y, m, d, h || 0) - TZ * HOUR; }      // Tashkent wall time → ms
  function nf(x, k) { var s = x.toFixed(k); return D.lang === "en" ? s : s.replace(".", ","); }
  function moon(e, size, cls) {
    var r = 46, c = 50, k = Math.cos(e * Math.PI / 180), rx = Math.abs(k) * r, lit = e < 180 ? 1 : 0, term = (1 - k) / 2 < .5 ? 1 - lit : lit, body;
    if (e < 3 || e > 357) body = "";
    else if (Math.abs(e - 180) < 3) body = '<circle cx="50" cy="50" r="46" fill="#f6efcf"/>';
    else body = '<path d="M' + c + ' ' + (c - r) + 'A' + r + ' ' + r + ' 0 0 ' + lit + ' ' + c + ' ' + (c + r) + 'A' + rx.toFixed(2) + ' ' + r + ' 0 0 ' + term + ' ' + c + ' ' + (c - r) + 'Z" fill="#f6efcf"/>';
    return '<svg class="' + (cls || "") + '" viewBox="0 0 100 100" width="' + size + '" height="' + size + '" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="#1e293b"/>' + body +
      '<circle cx="50" cy="50" r="46" fill="none" stroke="rgba(148,163,184,.45)"/></svg>';
  }
  var nowL = loc(Date.now()), Y = nowL.getUTCFullYear(), M = nowL.getUTCMonth(), sel = null;
  var todayKey = Y + "-" + M + "-" + nowL.getUTCDate();
  function keyPhases(y, m) {           // exact moments of the four main phases in this month (Tashkent)
    var a = at(y, m, 1) - 2 * DAY, n = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
    return S.phases(a, n + 4).filter(function (p) { var d = loc(p.t); return d.getUTCFullYear() === y && d.getUTCMonth() === m; });
  }
  function showers(y, m) { return D.met.filter(function (x) { return x[1] - 1 === m; }); }
  function render() {
    $("mcTitle").textContent = D.monf[M] + " " + Y;
    var first = new Date(Date.UTC(Y, M, 1)).getUTCDay(), lead = (first + 6) % 7, n = new Date(Date.UTC(Y, M + 1, 0)).getUTCDate();
    var kp = keyPhases(Y, M), byDay = {}; kp.forEach(function (p) { byDay[loc(p.t).getUTCDate()] = p; });
    var mets = {}; showers(Y, M).forEach(function (x) { mets[x[2]] = x; });
    var h = "";
    for (var k = 0; k < lead; k++) h += '<span class="mc-c pad"></span>';
    for (var d = 1; d <= n; d++) {
      var ev = at(Y, M, d, 21), ph = S.phase(ev), dark = ph.illum < 0.25, p = byDay[d], key = Y + "-" + M + "-" + d;
      h += '<button type="button" class="mc-c' + (key === todayKey ? " today" : "") + (dark ? " dk" : "") + (p ? " key " + p.key : "") + (sel === d ? " on" : "") + '" data-d="' + d + '" role="gridcell" aria-label="' + d + " " + D.mon[M] + ", " + D.ph[ph.key] + ", " + Math.round(ph.illum * 100) + '%">' +
        '<span class="mc-n">' + d + '</span>' + moon(ph.elong, 40, "mc-m") +
        '<span class="mc-p">' + (p ? D.ph[p.key] + "<small>" + hm(p.t) + "</small>" : Math.round(ph.illum * 100) + "%") + '</span>' +
        (mets[d] ? '<span class="mc-me" title="' + mets[d][0] + '">☄️</span>' : '') + '</button>';
    }
    $("mcGrid").innerHTML = h;
    Array.prototype.forEach.call($("mcGrid").querySelectorAll("button.mc-c"), function (b) {
      b.onclick = function () { sel = +b.dataset.d; Array.prototype.forEach.call($("mcGrid").querySelectorAll(".on"), function (x) { x.classList.remove("on"); }); b.classList.add("on"); day(sel); if (innerWidth < 800) $("mcDay").scrollIntoView({ behavior: "smooth", block: "start" }); };
    });
    // main dates list
    var items = kp.map(function (p) { return { t: p.t, h: (p.key === "full" ? "🌕 " : p.key === "new" ? "🌑 " : p.key === "fq" ? "🌓 " : "🌗 ") + D.ph[p.key], s: hm(p.t) }; });
    showers(Y, M).forEach(function (x) {
      var tt = at(Y, M, x[2], 22), il = S.phase(tt + 4 * HOUR).illum;
      items.push({ t: tt, h: "☄️ " + x[0], s: (il < .4 ? "🌑 " : il < .75 ? "🌓 " : "🌕 ") + Math.round(il * 100) + "% " + t.lit.toLowerCase() });
    });
    items.sort(function (a, b) { return a.t - b.t; });
    $("mcList").innerHTML = items.map(function (x) { var d = loc(x.t); return '<li><b>' + d.getUTCDate() + " " + D.mon[d.getUTCMonth()] + '</b><span>' + x.h + '</span><small>' + x.s + '</small></li>'; }).join("");
    if (!sel || sel > n) sel = (Y === nowL.getUTCFullYear() && M === nowL.getUTCMonth()) ? nowL.getUTCDate() : (kp.filter(function (p) { return p.key === "full"; })[0] ? loc(kp.filter(function (p) { return p.key === "full"; })[0].t).getUTCDate() : 1);
    var b0 = $("mcGrid").querySelector('[data-d="' + sel + '"]'); if (b0) b0.classList.add("on");
    day(sel);
  }
  function day(d) {
    var ev = at(Y, M, d, 21), ph = S.phase(ev), rs = S.riseSet(S.moonPos, -0.833, at(Y, M, d, 12)), km = S.moon(ev).km, dd = loc(ev);
    $("mcBig").innerHTML = moon(ph.elong, 200, "mc-bigm");
    $("mcDate").textContent = D.wdl[dd.getUTCDay()] + ", " + d + " " + D.mon[M] + " " + Y + " · 21:00";
    $("mcName").textContent = D.ph[ph.key];
    $("mcLit").textContent = Math.round(ph.illum * 100) + "%";
    $("mcAge").textContent = nf(ph.age, 1) + " " + t.days;
    $("mcRise").innerHTML = rs.rise != null ? hm(rs.rise) : '<small>' + t.none + '</small>';
    $("mcSet").innerHTML = rs.set != null ? hm(rs.set) : '<small>' + t.none + '</small>';
    $("mcKm").textContent = Math.round(km).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " km";
    $("mcKmN").textContent = km < 370000 ? "· " + t.near : km > 400000 ? "· " + t.far : "";
    $("mcTip").textContent = t.tips[ph.key];
    var m = D.met.filter(function (x) { return x[1] - 1 === M && x[2] === d; })[0];
    $("mcEv").innerHTML = m ? "☄️ <b>" + m[0] + "</b>" : (ph.illum < .25 ? "✨ " + t.dark : "");
  }
  $("mcPrev").onclick = function () { M--; if (M < 0) { M = 11; Y--; } sel = null; render(); };
  $("mcNext").onclick = function () { M++; if (M > 11) { M = 0; Y++; } sel = null; render(); };
  $("mcToday").onclick = function () { Y = nowL.getUTCFullYear(); M = nowL.getUTCMonth(); sel = nowL.getUTCDate(); render(); };
  document.addEventListener("keydown", function (e) { if (e.target.tagName === "INPUT") return; if (e.key === "ArrowLeft" && e.altKey) $("mcPrev").click(); if (e.key === "ArrowRight" && e.altKey) $("mcNext").click(); });
  var sx = null; $("mcGrid").addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; }, { passive: true });
  $("mcGrid").addEventListener("touchend", function (e) { if (sx == null) return; var dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) > 70) (dx < 0 ? $("mcNext") : $("mcPrev")).click(); });
  $("mcPrint").onclick = function () { print(); };
  $("mcIcs").onclick = function () {
    var f = function (x) { return new Date(x).toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z"; }, L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//kegeyliqm.uz//moon//EN"];
    S.phases(Date.now(), 366).filter(function (p) { return p.key === "full" || p.key === "new"; }).forEach(function (p) {
      L.push("BEGIN:VEVENT", "UID:moon-" + p.key + "-" + Math.round(p.t / 6e4) + "@kegeyliqm.uz", "DTSTAMP:" + f(Date.now()), "DTSTART:" + f(p.t), "DTEND:" + f(p.t + 30 * 6e4),
        "SUMMARY:" + (p.key === "full" ? "🌕 " + t.ics_full : "🌑 " + t.ics_new), "LOCATION:Kegeyli", "URL:" + location.href.split("#")[0], "END:VEVENT");
    });
    L.push("END:VCALENDAR");
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([L.join("\r\n")], { type: "text/calendar" })); a.download = "moon-kegeyli.ics";
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  };
  render();
})();
"""
