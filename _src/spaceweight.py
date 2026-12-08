# Your weight and age on other worlds (space/weight/), part of the Space corner, prefix pw-, styles in style.css.
# Everything is worked out in the browser; the weight and birthday stay on the device (localStorage "pw_me_v1").
# Gravity: NASA planetary fact sheets (surface, or cloud tops for the giant planets), as a share of Earth's 9.81 m/s².
# Years: orbital period in Earth days. Jump: an Earth jump of JUMP cm scales with 1/gravity (same take-off speed).
import json
from gamespace import _planet

SUB = "space/weight/"
L = lambda a, b, c, d: (a, b, c, d)
JUMP = 40          # cm, a typical standing jump on Earth
EARTH_YEAR = 365.256
# key, name, gravity (× Earth), orbital period (days) or 0, solid surface?, one fun line
WORLDS = [
 ("sun", L("Quyash", "The Sun", "Quyosh", "Солнце"), 27.9, 0, False,
  L("Bul jerde «turıw» múmkin emes — biraq tartılıs kúshi usınday bolar edi!", "You could never stand here — but this is how hard it would pull!", "Bu yerda «turib» bo‘lmaydi — lekin tortishish kuchi shunday bo‘lardi!", "Здесь не устоять — но притяжение было бы именно таким!")),
 ("mercury", L("Merkuriy", "Mercury", "Merkuriy", "Меркурий"), 0.377, 87.97, True,
  L("Bir jılı 88 kún — tuwılǵan kúniń jılına 4 ret!", "A year lasts 88 days — four birthdays every Earth year!", "Bir yili 88 kun — tug‘ilgan kuning yiliga 4 marta!", "Год длится 88 дней — четыре дня рождения за земной год!")),
 ("venus", L("Venera", "Venus", "Venera", "Венера"), 0.904, 224.70, True,
  L("Salmaǵıń derlik Jerdegidey, biraq ıssılıq +465 °C.", "You’d weigh almost the same — but it’s +465 °C.", "Vazning deyarli Yerdagidek, lekin issiqlik +465 °C.", "Вес почти как на Земле — но жара +465 °C.")),
 ("earth", L("Jer", "Earth", "Yer", "Земля"), 1.0, EARTH_YEAR, True,
  L("Biziń úyimiz — salıstırıw ushın.", "Home — for comparison.", "Bizning uyimiz — solishtirish uchun.", "Наш дом — для сравнения.")),
 ("moon", L("Ay", "The Moon", "Oy", "Луна"), 0.165, 0, True,
  L("Astronavtlar Ayda sekirip júrdi — sen de 6 ese biyik sekireseń!", "Astronauts bounced around the Moon — you’d jump 6 times higher!", "Astronavtlar Oyda sakrab yurdi — sen ham 6 marta baland sakraysan!", "Астронавты прыгали по Луне — ты прыгнешь в 6 раз выше!")),
 ("mars", L("Mars", "Mars", "Mars", "Марс"), 0.378, 686.98, True,
  L("Bir jılı derlik 2 Jer jılı — sen házirgiden jas bolasań.", "A year is almost 2 Earth years — you’d be about half your age.", "Bir yili deyarli 2 Yer yili — sen hozirgidan ancha yosh bo‘lasan.", "Год почти 2 земных — ты был бы почти вдвое моложе.")),
 ("jupiter", L("Yupiter", "Jupiter", "Yupiter", "Юпитер"), 2.527, 4332.59, False,
  L("Bult ústinde: 2,5 ese awırlaw — orınnan turıw qıyın!", "At the cloud tops: 2.5× heavier — hard even to stand up!", "Bulut ustida: 2,5 marta og‘irroq — o‘rningdan turish ham qiyin!", "У облаков: в 2,5 раза тяжелее — трудно даже встать!")),
 ("saturn", L("Saturn", "Saturn", "Saturn", "Сатурн"), 1.064, 10759.22, False,
  L("Úlken planeta, biraq salmaǵıń derlik Jerdegidey.", "A giant planet, yet you’d weigh about the same as on Earth.", "Ulkan sayyora, lekin vazning deyarli Yerdagidek.", "Огромная планета, а вес почти как на Земле.")),
 ("uranus", L("Uran", "Uranus", "Uran", "Уран"), 0.904, 30688.5, False,
  L("Bir jılı 84 Jer jılı — kópshilik adam onda 1 jasqa da tolmaydı.", "One year is 84 Earth years — most people never reach age 1 here.", "Bir yili 84 Yer yili — ko‘pchilik odam unda 1 yoshga ham to‘lmaydi.", "Год длится 84 земных — большинство людей тут не доживёт и до 1 года.")),
 ("neptune", L("Neptun", "Neptune", "Neptun", "Нептун"), 1.137, 60182, False,
  L("1846-jılı tabılǵannan berli Quyashtı tek bir ret aylanıp shıqtı.", "Since its discovery in 1846 it has gone round the Sun only once.", "1846-yilda topilgandan beri Quyoshni faqat bir marta aylanib chiqdi.", "С открытия в 1846 году облетела Солнце лишь один раз.")),
 ("pluto", L("Pluton (pakana planeta)", "Pluto (dwarf planet)", "Pluton (mitti sayyora)", "Плутон (карликовая планета)"), 0.063, 90560, True,
  L("Salmaǵıń sumkadaǵı kitaplardan da jeńil boladı.", "You’d weigh less than a schoolbag of books.", "Vazning sumkadagi kitoblardan ham yengil bo‘ladi.", "Ты весил бы меньше портфеля с книгами.")),
]
T = {
 "kick": L("Kosmos kalkulyatorı", "Space calculator", "Kosmos kalkulyatori", "Космический калькулятор"),
 "h": L("Basqa planetalarda salmaǵıń hám jasıń", "Your weight and age on other worlds", "Boshqa sayyoralarda vazning va yoshing", "Твой вес и возраст на других планетах"),
 "p": L("Salmaǵıńdı hám tuwılǵan kúnińdi jaz — Ayda, Marsta yamasa Yupiterde qansha bolatuǵınıńdı kór. Maǵlıwmatlar tek seniń telefonıńda qaladı.",
        "Enter your weight and birthday and see what you’d weigh and how old you’d be on the Moon, Mars or Jupiter. Your details stay on your phone.",
        "Vazningni va tug‘ilgan kuningni yoz — Oyda, Marsda yoki Yupiterda qancha bo‘lishingni ko‘r. Ma’lumotlar faqat telefoningda qoladi.",
        "Введи вес и день рождения — узнай, сколько бы ты весил и сколько тебе было бы лет на Луне, Марсе или Юпитере. Данные остаются на твоём телефоне."),
 "w": L("Salmaǵıń", "Your weight", "Vazning", "Твой вес"), "kg": L("kg", "kg", "kg", "кг"),
 "bd": L("Tuwılǵan kúniń", "Your birthday", "Tug‘ilgan kuning", "Твой день рождения"),
 "bd_n": L("Kerek bolmasa, bos qaldır", "Leave empty if you like", "Xohlamasang, bo‘sh qoldir", "Можно не заполнять"),
 "sort": L("Tártip:", "Order:", "Tartib:", "Порядок:"), "s_sun": L("Quyashtan", "From the Sun", "Quyoshdan", "От Солнца"), "s_w": L("Salmaq boyınsha", "By weight", "Vazn bo‘yicha", "По весу"),
 "feel": L("Seniń salmaǵıń bolar edi", "You would weigh", "Vazning bo‘lardi", "Ты бы весил"),
 "age": L("Jasıń", "Your age", "Yoshing", "Твой возраст"), "yrs": L("jıl", "years", "yil", "лет"),
 "next": L("Keyingi tuwılǵan kún", "Next birthday", "Keyingi tug‘ilgan kun", "Следующий день рождения"),
 "in_d": L("{n} kúnnen keyin", "in {n} days", "{n} kundan keyin", "через {n} дн."), "today": L("búgin! 🎉", "today! 🎉", "bugun! 🎉", "сегодня! 🎉"),
 "no_year": L("Jıl joq — ol Jerdi aylanadı", "No year of its own — it goes round Earth", "O‘z yili yo‘q — u Yerni aylanadi", "Своего года нет — она вращается вокруг Земли"),
 "no_year_sun": L("Quyashtıń jılı joq — planetalar onı aylanadı", "The Sun has no year — the planets go round it", "Quyoshning yili yo‘q — sayyoralar uni aylanadi", "У Солнца нет года — планеты вращаются вокруг него"),
 "cm": L("sm", "cm", "sm", "см"), "m": L("m", "m", "m", "м"),
 "jump": L("Sekiriw biyikligi", "Jump height", "Sakrash balandligi", "Высота прыжка"),
 "cloud": L("Qattı beti joq: bul — bult ústindegi tartılıs.", "No solid ground: this is the pull at the cloud tops.", "Qattiq yuzasi yo‘q: bu — bulut ustidagi tortishish.", "Твёрдой поверхности нет: это притяжение у верхушек облаков."),
 "pick": L("Dúnyanı tańla", "Pick a world", "Dunyoni tanla", "Выбери мир"),
 "on": L("{w} betinde", "On {w}", "{w} yuzasida", "На: {w}"),
 "grav": L("Tartılıs kúshi", "Gravity", "Tortishish kuchi", "Сила тяжести"), "xE": L("× Jer", "× Earth", "× Yer", "× Земли"),
 "force": L("Saǵan tásir etetuǵın kúsh", "The force pulling on you", "Senga ta’sir qiladigan kuch", "Сила, которая тебя тянет"),
 "share": L("Telegramda bólis", "Share on Telegram", "Telegramda ulash", "Поделиться в Telegram"),
 "share_t": L("Men Ayda {m} kg, Yupiterde {j} kg bolar edim, Marsta bolsa {a} jastaman! Óziń de esapla:", "I’d weigh {m} kg on the Moon and {j} kg on Jupiter, and on Mars I’m {a} years old! Try it:",
              "Men Oyda {m} kg, Yupiterda {j} kg bo‘lardim, Marsda esa {a} yoshdaman! O‘zing ham hisobla:", "На Луне я бы весил {m} кг, на Юпитере {j} кг, а на Марсе мне {a} лет! Посчитай сам:"),
 "learn_h": L("Nege bulay?", "Why is it like this?", "Nega bunday?", "Почему так?"),
 "l1h": L("Massa hám salmaq — hár túrli nárse", "Mass and weight are different things", "Massa va vazn — har xil narsa", "Масса и вес — разные вещи"),
 "l1": L("Seniń massań (deneńdegi zattıń muǵdarı) hámme jerde birdey. Ózgeretuǵını — salmaq, yaǵnıy planeta seni qanshelli kúsh penen tartıwı. Fizikada salmaq Nyutonda ólshenedi: F = m × g.",
         "Your mass (how much matter you are made of) is the same everywhere. What changes is your weight — how hard a world pulls on you. In physics weight is a force, measured in newtons: F = m × g.",
         "Sening massang (tanangdagi modda miqdori) hamma joyda bir xil. O‘zgaradigani — vazn, ya’ni sayyora seni qanchalik kuch bilan tortishi. Fizikada vazn Nyutonda o‘lchanadi: F = m × g.",
         "Твоя масса (количество вещества в тебе) везде одинакова. Меняется вес — с какой силой планета тебя притягивает. В физике вес — это сила в ньютонах: F = m × g."),
 "l2h": L("Tartılıs neden ǵárezli?", "What makes gravity stronger?", "Tortishish nimaga bog‘liq?", "От чего зависит притяжение?"),
 "l2": L("Planetanıń massasınan hám radiusınan. Ay kishkene, sonlıqtan ázzi tartadı. Saturn júdá úlken, biraq «jeńil» hám keń — sonlıqtan onıń tartılısı Jerdikinen az ǵana kúshli.",
         "On the world’s mass and its size. The Moon is small, so it pulls weakly. Saturn is huge but light for its size and very wide — so its pull is only a little stronger than Earth’s.",
         "Sayyoraning massasi va radiusiga. Oy kichkina, shuning uchun kuchsiz tortadi. Saturn juda katta, lekin «yengil» va keng — shuning uchun tortishishi Yernikidan sal kuchliroq.",
         "От массы и радиуса планеты. Луна маленькая — притягивает слабо. Сатурн огромный, но «лёгкий» и широкий — поэтому притягивает лишь чуть сильнее Земли."),
 "l3h": L("Jas nege hár túrli?", "Why is your age different?", "Yosh nega har xil?", "Почему разный возраст?"),
 "l3": L("Bir «jıl» — planetanıń Quyashtı bir ret aylanıp shıǵıw waqtı. Merkuriy jaqın hám tez — jılı 88 kún. Neptun alıs hám ásten — jılı 165 Jer jılı.",
         "A “year” is the time a planet takes to go once round the Sun. Mercury is close and fast — its year is 88 days. Neptune is far and slow — its year is 165 Earth years.",
         "Bir «yil» — sayyoraning Quyoshni bir marta aylanib chiqish vaqti. Merkuriy yaqin va tez — yili 88 kun. Neptun uzoq va sekin — yili 165 Yer yili.",
         "«Год» — время одного оборота планеты вокруг Солнца. Меркурий близко и быстро — его год 88 дней. Нептун далеко и медленно — его год 165 земных лет."),
 "src": L("Maǵlıwmatlar: NASA planetalar faktler kestesi. Sekiriw: Jerde {j} sm dep alındı.", "Data: NASA planetary fact sheets. Jump: {j} cm on Earth assumed.",
          "Ma’lumotlar: NASA sayyoralar faktlar jadvali. Sakrash: Yerda {j} sm deb olindi.", "Данные: справочные таблицы NASA по планетам. Прыжок: {j} см на Земле."),
 "quiz": L("Kosmos viktorinasın oyna", "Play the Space quiz", "Kosmos viktorinasini o‘yna", "Сыграть в космическую викторину"),
 "nojs": L("Bul bet JavaScript penen isleydi.", "This page needs JavaScript.", "Bu sahifa JavaScript bilan ishlaydi.", "Для этой страницы нужен JavaScript."),
}


def _extra(k, size):
    if k == "sun":
        return (f'<svg class="sq-pl" viewBox="0 0 200 200" width="{size}" height="{size}" aria-hidden="true"><defs><radialGradient id="pwsun" cx="45%" cy="40%" r="65%">'
                '<stop offset="0" stop-color="#fef9c3"/><stop offset=".55" stop-color="#fbbf24"/><stop offset="1" stop-color="#ea580c"/></radialGradient></defs>'
                '<circle cx="100" cy="100" r="92" fill="#f59e0b" opacity=".25"/><circle cx="100" cy="100" r="78" fill="url(#pwsun)"/></svg>')
    if k == "moon":
        return (f'<svg class="sq-pl" viewBox="0 0 200 200" width="{size}" height="{size}" aria-hidden="true"><defs><radialGradient id="pwmoon" cx="38%" cy="35%" r="70%">'
                '<stop offset="0" stop-color="#f1f5f9"/><stop offset="1" stop-color="#64748b"/></radialGradient></defs><circle cx="100" cy="100" r="58" fill="url(#pwmoon)"/>'
                '<circle cx="82" cy="84" r="10" fill="#94a3b8" opacity=".6"/><circle cx="118" cy="110" r="14" fill="#94a3b8" opacity=".5"/><circle cx="92" cy="124" r="6" fill="#94a3b8" opacity=".6"/></svg>')
    if k == "pluto":
        return (f'<svg class="sq-pl" viewBox="0 0 200 200" width="{size}" height="{size}" aria-hidden="true"><defs><radialGradient id="pwpl" cx="38%" cy="35%" r="70%">'
                '<stop offset="0" stop-color="#e7d5c0"/><stop offset="1" stop-color="#7c5a43"/></radialGradient></defs><circle cx="100" cy="100" r="44" fill="url(#pwpl)"/>'
                '<path d="M86 104c6-10 20-12 26-4s-4 18-14 18-16-6-12-14z" fill="#f5efe6" opacity=".85"/></svg>')
    return _planet(k, size)


def body(i, lang, up, href, more):
    t = {k: v[i] for k, v in T.items()}
    pics = {w[0]: _extra(w[0], 120) for w in WORLDS}
    cards = "".join(
        f'<button type="button" class="pw-c{" home" if k == "earth" else ""}" data-k="{k}" aria-pressed="{"true" if k == "moon" else "false"}">'
        f'<span class="pw-pic">{pics[k]}</span><span class="pw-n">{nm[i]}</span><b class="pw-kg" data-v="w">—</b>'
        f'<span class="pw-bar"><i data-v="bar"></i></span><small data-v="age"></small></button>' for k, nm, g, per, solid, fun in WORLDS)
    data = json.dumps({"w": [{"k": k, "n": nm[i], "g": g, "p": per, "s": solid, "f": fun[i]} for k, nm, g, per, solid, fun in WORLDS],
                       "jump": JUMP, "ey": EARTH_YEAR, "lang": lang,
                       "t": {k: t[k] for k in ("kg", "cm", "m", "feel", "age", "yrs", "next", "in_d", "today", "no_year", "no_year_sun", "jump", "cloud", "on", "grav", "xE", "force", "share_t")}},
                      ensure_ascii=False, separators=(",", ":"))
    head = f'<div class="gmhero pw-hero"><span class="gmkick">⚖️ {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    form = (f'<section class="pw-form"><noscript><p>{t["nojs"]}</p></noscript>'
            f'<div class="pw-in"><label for="pwW">{t["w"]}</label><div class="pw-wrow"><button type="button" class="pw-st" data-d="-1" aria-label="−1">−</button>'
            f'<input type="number" id="pwW" min="10" max="200" step="1" value="50" inputmode="numeric"><span>{t["kg"]}</span>'
            f'<button type="button" class="pw-st" data-d="1" aria-label="+1">+</button></div>'
            f'<input type="range" id="pwR" min="10" max="150" step="1" value="50" aria-label="{t["w"]}"></div>'
            f'<div class="pw-in"><label for="pwB">{t["bd"]}</label><input type="date" id="pwB"><small>{t["bd_n"]}</small></div></section>')
    stage = (f'<section class="pw-stage" id="pwStage" aria-live="polite"><div class="pw-sv"><div class="pw-big" id="pwPic"></div><div class="pw-jumpbox"><span class="pw-kid" id="pwKid">🧍</span><i class="pw-ground"></i></div></div>'
             f'<div class="pw-sx"><span class="spc-lab" id="pwOn"></span><h2 id="pwName"></h2><small class="pw-fl" id="pwFeel"></small><div class="pw-scale"><span>⚖️</span><b id="pwKg">—</b></div>'
             f'<div class="pw-grid"><div><small>{t["grav"]}</small><b id="pwG"></b></div><div><small>{t["force"]}</small><b id="pwN"></b></div>'
             f'<div><small>{t["jump"]}</small><b id="pwJ"></b></div><div><small>{t["age"]}</small><b id="pwA"></b><em id="pwNext"></em></div></div>'
             f'<p class="pw-fun" id="pwFun"></p><p class="pw-note" id="pwCloud"></p>'
             f'<a class="btn p" id="pwShare" target="_blank" rel="noopener" href="#">📤 {t["share"]}</a></div></section>')
    grid = (f'<section class="spc-sec"><div class="pw-gh"><h2>🪐 {t["pick"]}</h2><div class="pw-sort" role="group" aria-label="{t["sort"]}"><span>{t["sort"]}</span>'
            f'<button type="button" class="spc-b on" data-s="sun">{t["s_sun"]}</button><button type="button" class="spc-b" data-s="w">{t["s_w"]}</button></div></div>'
            f'<div class="pw-cards" id="pwCards">{cards}</div></section>')
    learn = "".join(f'<div class="spc-box"><h3>{t[k + "h"]}</h3><p>{t[k]}</p></div>' for k in ("l1", "l2", "l3"))
    learn = (f'<section class="spc-sec"><h2>💡 {t["learn_h"]}</h2><div class="pw-learn">{learn}</div>'
             f'<p class="spc-soft">{t["src"].replace("{j}", str(JUMP))}</p>'
             f'<p><a class="btn" href="{href("games/space/")}">🪐 {t["quiz"]} →</a></p></section>')
    return head + form + stage + grid + learn + more + f'<script>var PWD={data};</script><script>{APP}</script>'


APP = r"""
(function () {
  var D = PWD, t = D.t, KEY = "pw_me_v1", sel = "moon", sort = "sun";
  function $(id) { return document.getElementById(id); }
  function nf(x, d) { var s = (+x).toFixed(d == null ? 1 : d), p = s.split("."); p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0"); return p.join(D.lang === "en" ? "." : ","); }
  function store(v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(KEY) || "null"); localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) { return null; } }
  var W = {}; D.w.forEach(function (w) { W[w.k] = w; });
  var me = store() || {}; if (me.w) $("pwW").value = me.w; if (me.b) $("pwB").value = me.b; $("pwR").value = Math.min(150, $("pwW").value);
  function kg() { var v = parseFloat($("pwW").value); return isFinite(v) && v > 0 ? Math.min(v, 500) : 0; }
  function days() {
    var v = $("pwB").value; if (!v) return null;
    var p = v.split("-"), b = Date.UTC(+p[0], +p[1] - 1, +p[2]), n = new Date(), now = Date.UTC(n.getFullYear(), n.getMonth(), n.getDate());
    return now >= b ? (now - b) / 864e5 : null;
  }
  function age(w, d) { return w.p ? d / w.p : null; }
  function nextB(w, d) {
    if (!w.p) return null;
    if (w.k === "earth") {          // real calendar birthday
      var p = $("pwB").value.split("-"), n = new Date(), y = n.getFullYear(), now = Date.UTC(y, n.getMonth(), n.getDate()),
        b = Date.UTC(y, +p[1] - 1, +p[2]); if (b < now) b = Date.UTC(y + 1, +p[1] - 1, +p[2]); return Math.round((b - now) / 864e5);
    }
    var r = w.p - (d % w.p); return r >= w.p - 0.5 || r < 0.5 ? 0 : Math.ceil(r);
  }
  function draw() {
    var m = kg(), d = days(), maxw = m * 27.9;
    D.w.forEach(function (w) {
      var c = document.querySelector('.pw-c[data-k="' + w.k + '"]'), v = m * w.g;
      c.querySelector('[data-v="w"]').textContent = m ? nf(v, v < 10 ? 1 : 0) + " " + t.kg : "—";
      c.querySelector('[data-v="bar"]').style.width = m ? Math.max(2, Math.min(100, Math.log(1 + w.g * 4) / Math.log(1 + 27.9 * 4) * 100)) + "%" : "0";
      var a = d != null ? age(w, d) : null;
      c.querySelector('[data-v="age"]').textContent = a != null ? "🎂 " + nf(a, a < 100 ? 1 : 0) + " " + t.yrs : "";
    });
    show();
    store({ w: $("pwW").value, b: $("pwB").value });
  }
  function show() {
    var w = W[sel], m = kg(), d = days(), v = m * w.g, a = d != null ? age(w, d) : null, nb = d != null ? nextB(w, d) : null;
    $("pwPic").innerHTML = document.querySelector('.pw-c[data-k="' + sel + '"] .pw-pic').innerHTML.replace(/width="120" height="120"/, 'width="180" height="180"');
    $("pwOn").textContent = t.on.replace("{w}", w.n); $("pwName").textContent = w.n;
    $("pwKg").textContent = m ? nf(v, v < 10 ? 1 : 0) + " " + t.kg : "—";
    $("pwFeel").textContent = t.feel;
    $("pwG").textContent = nf(w.g, w.g < 1 ? 2 : 1) + " " + t.xE;
    $("pwN").textContent = m ? nf(m * w.g * 9.81, 0) + " N" : "—";
    var j = D.jump / w.g;
    $("pwJ").textContent = j >= 100 ? nf(j / 100, 1) + " " + t.m : Math.max(1, Math.round(j)) + " " + t.cm;
    if (a != null) { $("pwA").textContent = nf(a, a < 100 ? 1 : 0) + " " + t.yrs; $("pwNext").textContent = t.next + ": " + (nb === 0 ? t.today : t.in_d.replace("{n}", nf(nb, 0))); }
    else { $("pwA").textContent = "—"; $("pwNext").textContent = w.k === "moon" ? t.no_year : w.k === "sun" ? t.no_year_sun : ""; }
    $("pwFun").textContent = w.f; $("pwCloud").textContent = w.s ? "" : t.cloud; $("pwCloud").hidden = w.s;
    // jump animation: higher and slower on weak worlds, a tiny hop on strong ones
    var kid = $("pwKid"), h = Math.min(120, 8 + 40 * Math.log(1 + 1 / w.g) / Math.log(2)), dur = Math.min(2.6, 0.5 / Math.sqrt(w.g));
    kid.style.setProperty("--h", -h + "px"); kid.style.setProperty("--d", dur.toFixed(2) + "s");
    kid.classList.remove("go"); void kid.offsetWidth; kid.classList.add("go");
    $("pwStage").style.setProperty("--g", Math.min(1, w.g / 3));
    var dd = d != null, mars = dd ? nf(age(W.mars, d), 1) : "?";
    var tx = t.share_t.replace("{m}", m ? nf(m * W.moon.g, 1) : "?").replace("{j}", m ? nf(m * W.jupiter.g, 0) : "?").replace("{a}", mars);
    $("pwShare").href = "https://t.me/share/url?url=" + encodeURIComponent(location.href.split("#")[0]) + "&text=" + encodeURIComponent("🪐 " + tx);
    Array.prototype.forEach.call(document.querySelectorAll(".pw-c"), function (c) { c.setAttribute("aria-pressed", c.dataset.k === sel); });
  }
  function order() {
    var box = $("pwCards"), cs = Array.prototype.slice.call(box.children);
    cs.sort(function (a, b) { return sort === "w" ? W[b.dataset.k].g - W[a.dataset.k].g : D.w.indexOf(W[a.dataset.k]) - D.w.indexOf(W[b.dataset.k]); });
    cs.forEach(function (c) { box.appendChild(c); });
  }
  Array.prototype.forEach.call(document.querySelectorAll(".pw-c"), function (c) {
    c.onclick = function () { sel = c.dataset.k; show(); if (innerWidth < 800) $("pwStage").scrollIntoView({ behavior: "smooth", block: "start" }); };
  });
  Array.prototype.forEach.call(document.querySelectorAll(".pw-sort button"), function (b) {
    b.onclick = function () { sort = b.dataset.s; Array.prototype.forEach.call(document.querySelectorAll(".pw-sort button"), function (x) { x.classList.toggle("on", x === b); }); order(); };
  });
  Array.prototype.forEach.call(document.querySelectorAll(".pw-st"), function (b) {
    b.onclick = function () { $("pwW").value = Math.max(10, Math.min(200, (+$("pwW").value || 0) + +b.dataset.d)); $("pwR").value = Math.min(150, $("pwW").value); draw(); };
  });
  $("pwW").oninput = function () { $("pwR").value = Math.min(150, this.value || 10); draw(); };
  $("pwR").oninput = function () { $("pwW").value = this.value; draw(); };
  $("pwB").onchange = draw;
  $("pwB").max = new Date().toISOString().slice(0, 10);
  draw();
})();
"""
