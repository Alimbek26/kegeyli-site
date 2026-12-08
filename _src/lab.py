# STEM lab hub (lab/): interactive science simulators made for the school. Each live one has its own page under
# lab/<slug>/ (the jet engine is _src/jet.py). Ideas still to build are shown as "coming soon".
SUB = "lab/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("STEM laboratoriya", "STEM lab", "STEM laboratoriya", "STEM-лаборатория")
DESC = L("Fizika, ximiya hám texnika boyınsha interaktiv simulyatorlar: reaktiv dvigateldi iske túsir, tájiriybe ótkiz, missiyalarda jarıs.",
         "Interactive physics, chemistry and engineering simulators: start a jet engine, run experiments and compete in missions.",
         "Fizika, kimyo va texnika bo‘yicha interaktiv simulyatorlar: reaktiv dvigatelni ishga tushir, tajriba o‘tkaz, missiyalarda bellash.",
         "Интерактивные симуляторы по физике, химии и технике: запусти реактивный двигатель, проводи опыты и соревнуйся в миссиях.")
T = {
 "kick": L("Tájiriybe ótkiz hám úyren", "Experiment & learn", "Tajriba o‘tkaz va o‘rgan", "Экспериментируй и учись"),
 "h": L("Mektep STEM laboratoriyası", "The school STEM lab", "Maktab STEM laboratoriyasi", "Школьная STEM-лаборатория"),
 "p": L("Haqıyqıy fizikaǵa tiykarlanǵan simulyatorlar: sabaqta proektorda, úyde telefonda. Hár birinde tájiriybeler, qısqa sabaq hám missiyalar bar.",
        "Simulators built on real physics: on the classroom projector or on your phone at home. Each one has experiments, a short lesson and missions.",
        "Haqiqiy fizikaga asoslangan simulyatorlar: darsda proyektorda, uyda telefonda. Har birida tajribalar, qisqa dars va missiyalar bor.",
        "Симуляторы на настоящей физике: на проекторе в классе или на телефоне дома. В каждом — опыты, короткий урок и миссии."),
 "open": L("Ashıw", "Open", "Ochish", "Открыть"),
 "soon": L("Tez arada", "Coming soon", "Tez orada", "Скоро"),
 "new": L("Jańa", "New", "Yangi", "Новое"),
 "eq_h": L("Laboratoriya úskeneleri", "Lab equipment", "Laboratoriya jihozlari", "Оборудование лаборатории"),
 "eq_p": L("Laboratoriyamızda ne bar: Arduino toplamları, datchikler hám basqa úskeneler — súwretleri, ishinde ne barı hám qalay paydalanıw.",
           "What our lab has: Arduino kits, sensors and other equipment — with photos, what's inside and how to use it.",
           "Laboratoriyamizda nima bor: Arduino to‘plamlari, datchiklar va boshqa jihozlar — rasmlari, ichida nima borligi va qanday foydalanish.",
           "Что есть в нашей лаборатории: наборы Arduino, датчики и другое оборудование — с фото, составом и инструкциями."),
 "eq_b": L("Úskenelerdi kóriw", "See the equipment", "Jihozlarni ko‘rish", "Смотреть оборудование"),
 "teach_h": L("Muǵallimlerge", "For teachers", "O‘qituvchilarga", "Учителям"),
 "teach_p": L("Simulyatordı sabaqta proektorda kórsetiń: «Tayarlaw» túymeleri tájiriybeni bir basıwda dúzedi. Qanday simulyator kerek ekenin mektep maslahatshısına aytıń — qosamız.",
              "Show a simulator on the projector in class: the “Set up” buttons prepare an experiment in one click. Tell the school counsellor which simulator you need and we’ll add it.",
              "Simulyatorni darsda proyektorda ko‘rsating: «Tayyorlash» tugmalari tajribani bir bosishda tayyorlaydi. Qanday simulyator kerakligini maktab maslahatchisiga ayting — qo‘shamiz.",
              "Показывайте симулятор на проекторе: кнопки «Подготовить» настраивают опыт в один клик. Скажите школьному консультанту, какой симулятор нужен, — добавим."),
}
# (slug, icon, colour, name, text, page or None when coming soon)
SIMS = [
 ("jet", "✈️", "#c2410c", L("Reaktiv dvigatel", "Jet engine", "Reaktiv dvigatel", "Реактивный двигатель"),
  L("Turboreaktiv dvigateldi iske túsir: starter, throttle, forsaj, pompaj. 5 tájiriybe hám reytingli 3 missiya.",
    "Start a turbojet: starter, throttle, afterburner, surge. 5 experiments and 3 missions with a leaderboard.",
    "Turboreaktiv dvigatelni ishga tushir: starter, throttle, forsaj, pompaj. 5 tajriba va reytingli 3 missiya.",
    "Запусти турбореактивный двигатель: стартер, РУД, форсаж, помпаж. 5 опытов и 3 миссии с рейтингом."), "lab/jet-engine/"),
 ("engine", "🏎️", "#b91c1c", L("Porshenli dvigatel", "Piston engine", "Porshenli dvigatel", "Поршневой двигатель"),
  L("Haqıyqıy fizika hám dawıs: Subaru, V8, Ferrari V12 hám basqaların iske túsir, gaz ber, dinamometrde quwatın ólshe.",
    "Real physics and real sound: start a Subaru, a V8, a Ferrari V12 and more, rev them and measure the power on a dyno.",
    "Haqiqiy fizika va ovoz: Subaru, V8, Ferrari V12 va boshqalarni ishga tushir, gaz ber, dinamometrda quvvatini o‘lcha.",
    "Настоящая физика и звук: заведи Subaru, V8, Ferrari V12 и другие, газуй и измеряй мощность на стенде."), "lab/engine/"),
 ("rocket", "🚀", "#7c3aed", L("Raketa ushırıw", "Rocket launch", "Raketa uchirish", "Запуск ракеты"),
  L("Janılǵı hám múyeshti tańla — ushıw biyikligin hám traektoriyasın kór (Nyuton nızamları).",
    "Choose fuel and angle — see the height and path of the flight (Newton’s laws).",
    "Yoqilg‘i va burchakni tanla — parvoz balandligi va traektoriyasini ko‘r (Nyuton qonunlari).",
    "Выбери топливо и угол — смотри высоту и траекторию полёта (законы Ньютона)."), None),
 ("circuit", "💡", "#ca8a04", L("Elektr shınjırı", "Electric circuits", "Elektr zanjiri", "Электрические цепи"),
  L("Batareya, lampa hám ajıratqıshlardan shınjır qur — Om nızamın óz kóziń menen kór.",
    "Build circuits from batteries, bulbs and switches — see Ohm’s law with your own eyes.",
    "Batareya, lampa va o‘chirgichlardan zanjir yig‘ — Om qonunini o‘z ko‘zing bilan ko‘r.",
    "Собирай цепи из батареек, лампочек и выключателей — увидь закон Ома своими глазами."), "lab/circuit/"),
 ("pendulum", "🕰️", "#0b5f78", L("Mayatnik hám tolqınlar", "Pendulum & waves", "Mayatnik va to‘lqinlar", "Маятник и волны"),
  L("Uzınlıqtı hám tartılıs kúshin ózgert — terbelis dáwirin ólshe.", "Change the length and gravity — measure the period.",
    "Uzunlik va tortishish kuchini o‘zgartir — tebranish davrini o‘lcha.", "Меняй длину и силу тяжести — измеряй период колебаний."), None),
 ("ph", "🧪", "#be123c", L("Kislota hám siltiler", "Acids & bases", "Kislota va ishqorlar", "Кислоты и щёлочи"),
  L("Eritpelerdi aralastır hám pH qalay ózgeretuǵının kór.", "Mix solutions and watch how the pH changes.",
    "Eritmalarni aralashtir va pH qanday o‘zgarishini ko‘r.", "Смешивай растворы и смотри, как меняется pH."), None),
]


def body(i, href):
    t = {k: v[i] for k, v in T.items()}
    cards = []
    for slug, ic, col, nm, ds, sub in SIMS:
        tag = f'<span class="gmtag live">{t["new"]}</span>' if sub else f'<span class="gmtag">{t["soon"]}</span>'
        inner = (f'<div class="gmic" style="--c:{col}">{ic}</div><div class="gmtx">{tag}<h3>{nm[i]}</h3><p>{ds[i]}</p>'
                 + (f'<span class="btn p gmbtn">▶ {t["open"]}</span>' if sub else "") + "</div>")
        cards.append(f'<a class="gmcard on{" big" if slug == "jet" else ""}" href="{href(sub)}" style="--c:{col}">{inner}</a>' if sub
                     else f'<div class="gmcard off" style="--c:{col}" aria-disabled="true">{inner}</div>')
    head = f'<div class="gmhero"><span class="gmkick">🔬 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    note = f'<section class="gmidea"><span>📚</span><div><h2>{t["teach_h"]}</h2><p>{t["teach_p"]}</p></div></section>'
    eq = (f'<a class="gmcard on big" href="{href("lab/equipment/")}" style="--c:#0b5f78"><div class="gmic" style="--c:#0b5f78">🧰</div>'
          f'<div class="gmtx"><h3>{t["eq_h"]}</h3><p>{t["eq_p"]}</p><span class="btn p gmbtn">→ {t["eq_b"]}</span></div></a>')
    return head + f'<div class="gmgrid">{"".join(cards)}{eq}</div>' + note
