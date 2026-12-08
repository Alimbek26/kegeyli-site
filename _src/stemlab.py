# STEM lab equipment inventory (lab/equipment/, linked from the lab hub _src/lab.py), 4 languages. A plain list, no database: what the lab has, a photo,
# what is inside, what students learn with it, and short "how to use" and safety steps.
#
# To add a device: copy one block in ITEMS below and change it.
#   slug   short latin id (used as the card's #anchor)
#   cat    one of the keys in CATS
#   photo  file inside photos/stemlab/ (about 1000 px wide, JPG) or None
#   qty    how many the lab has (number) or None if not counted yet
#   parts / learn / steps / safety: lists of L(kaa, en, uz, ru); leave a list empty to hide that block

SUB = "lab/equipment/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Laboratoriya úskeneleri", "Lab equipment", "Laboratoriya jihozlari", "Оборудование лаборатории")
DESC = L("Mektebimizdiń STEM laboratoriyasındaǵı úskeneler: súwretler, ishinde ne bar, olar menen ne úyreniw múmkin hám qalay paydalanıw kerek.",
         "The equipment in our school's STEM lab: photos, what's inside, what you can learn with it and how to use it.",
         "Maktabimiz STEM laboratoriyasidagi jihozlar: rasmlar, ichida nima bor, ular bilan nimani o‘rganish mumkin va qanday foydalanish kerak.",
         "Оборудование STEM-лаборатории нашей школы: фото, что входит в комплект, чему можно научиться и как пользоваться.")

T = {
 "kick": L("STEM laboratoriya", "STEM lab", "STEM laboratoriya", "STEM-лаборатория"),
 "h": L("Laboratoriya úskeneleri", "Lab equipment", "Laboratoriya jihozlari", "Оборудование лаборатории"),
 "p": L("Laboratoriyada ne bar ekenin, hár bir úskene menen ne úyreniw múmkin ekenin hám onı qáwipsiz qalay paydalanıwdı usı jerden kóresiz.",
        "See what the lab has, what you can learn with each device and how to use it safely.",
        "Laboratoriyada nima borligini, har bir jihoz bilan nimani o‘rganish mumkinligini va undan xavfsiz qanday foydalanishni shu yerda ko‘rasiz.",
        "Здесь видно, что есть в лаборатории, чему можно научиться на каждом приборе и как безопасно им пользоваться."),
 "all": L("Hámmesi", "All", "Hammasi", "Все"),
 "find": L("Izlew…", "Search…", "Qidirish…", "Поиск…"),
 "none": L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 "qty": L("Sanı", "In the lab", "Soni", "Количество"),
 "pcs": L("dana", "pcs", "dona", "шт."),
 "parts": L("Ishinde ne bar", "What's inside", "Ichida nima bor", "Что внутри"),
 "learn": L("Neni úyrenesiz", "What you learn", "Nimani o‘rganasiz", "Чему научитесь"),
 "steps": L("Qalay paydalanıw kerek", "How to use it", "Qanday foydalanish kerak", "Как пользоваться"),
 "safety": L("Qáwipsizlik", "Safety", "Xavfsizlik", "Безопасность"),
 "more": L("Tolıǵıraq", "Details", "Batafsil", "Подробнее"),
 "n_items": L("Kataloqta", "In the catalogue", "Katalogda", "В каталоге"),
 "rules_h": L("Laboratoriyanıń ulıwma qaǵıydaları", "General lab rules", "Laboratoriyaning umumiy qoidalari", "Общие правила лаборатории"),
 "rules": [
   L("Úskeneni tek muǵallimniń ruqsatı menen alıń.", "Take equipment only with a teacher's permission.", "Jihozni faqat o‘qituvchining ruxsati bilan oling.", "Берите оборудование только с разрешения учителя."),
   L("Sımlardı almastırıwdan aldın toqtı óshiriń.", "Switch off the power before you change any wiring.", "Simlarni almashtirishdan oldin tokni o‘chiring.", "Перед тем как менять провода, отключите питание."),
   L("Buzılǵan yamasa qızıp ketken nárseni kórseńiz, dárhal muǵallimge aytıń.", "If something is broken or gets hot, tell the teacher straight away.", "Buzilgan yoki qizib ketgan narsani ko‘rsangiz, darhol o‘qituvchiga ayting.", "Если что-то сломалось или нагревается, сразу скажите учителю."),
   L("Jumıstan keyin hámme bólekti óz qutısına qaytarıń.", "After work, put every part back in its own box.", "Ishdan keyin har bir qismni o‘z qutisiga qaytaring.", "После работы верните каждую деталь в свою коробку."),
 ],
 "ask_h": L("Úskene kerek pe?", "Need a device?", "Jihoz kerakmi?", "Нужен прибор?"),
 "ask_p": L("Joybarıńız ushın úskene kerek bolsa, informatika yamasa fizika muǵallimine aytıń. Laboratoriyaǵa jańa úskene kelse, ol usı betke qosıladı.",
            "If you need a device for your project, ask your computer science or physics teacher. New equipment is added to this page when it arrives.",
            "Loyihangiz uchun jihoz kerak bo‘lsa, informatika yoki fizika o‘qituvchisiga ayting. Laboratoriyaga yangi jihoz kelsa, u shu sahifaga qo‘shiladi.",
            "Если для проекта нужен прибор, обратитесь к учителю информатики или физики. Новое оборудование добавляется на эту страницу, как только оно появляется."),
 "sim_h": L("Úyde de sınap kóriń", "Try it at home too", "Uyda ham sinab ko‘ring", "Попробуйте и дома"),
 "sim_p": L("Brauzerde islewshi simulyatorlar: reaktiv dvigatel hám basqalar.",
            "Simulators that run in your browser: the jet engine and more.",
            "Brauzerda ishlaydigan simulyatorlar: reaktiv dvigatel va boshqalar.",
            "Симуляторы прямо в браузере: реактивный двигатель и другие."),
 "sims": L("Simulyatorlar", "Simulators", "Simulyatorlar", "Симуляторы"),
}

# category key: (icon, colour, name)
CATS = {
 "robotics": ("🤖", "#4338ca", L("Robototexnika hám Arduino", "Robotics & Arduino", "Robototexnika va Arduino", "Робототехника и Arduino")),
 "physics": ("🧲", "#0b5f78", L("Fizika", "Physics", "Fizika", "Физика")),
 "chemistry": ("⚗️", "#be123c", L("Ximiya", "Chemistry", "Kimyo", "Химия")),
 "biology": ("🔬", "#15803d", L("Biologiya", "Biology", "Biologiya", "Биология")),
 "tools": ("🛠️", "#b45309", L("Ásbaplar", "Tools", "Asboblar", "Инструменты")),
}

ITEMS = [
 dict(slug="keyestudio-wooden-kit", cat="robotics", photo="keyestudio-wooden-kit.jpg", qty=None,
      name=L("Keyestudio aǵash Arduino toplamı", "Keyestudio wooden Arduino kit", "Keyestudio yog‘och Arduino to‘plami", "Деревянный Arduino-набор Keyestudio"),
      short=L("Aǵash korpustaǵı Arduino modeli: túymeler, ekran, servo-motorlar hám datchikler. Óziń jıynaysań hám programmalastırasań.",
              "An Arduino model in a wooden body: buttons, a display, servo motors and sensors. You build it and program it yourself.",
              "Yog‘och korpusdagi Arduino modeli: tugmalar, ekran, servo-motorlar va datchiklar. O‘zing yig‘asan va dasturlaysan.",
              "Модель на Arduino в деревянном корпусе: кнопки, экран, сервоприводы и датчики. Собираешь и программируешь сам."),
      parts=[
        L("Aǵash (fanera) korpus bólekleri", "Laser-cut plywood body parts", "Yog‘och (fanera) korpus qismlari", "Детали корпуса из фанеры"),
        L("Arduino-ǵa uyqas basqarıw platası", "Arduino-compatible control board", "Arduino-ga mos boshqaruv platasi", "Плата управления, совместимая с Arduino"),
        L("16×2 LCD ekran (I2C)", "16×2 LCD screen (I2C)", "16×2 LCD ekran (I2C)", "ЖК-экран 16×2 (I2C)"),
        L("2 túyme moduli", "2 push-button modules", "2 ta tugma moduli", "2 кнопочных модуля"),
        L("Servo-motorlar hám datchik modulleri", "Servo motors and sensor modules", "Servo-motorlar va datchik modullari", "Сервоприводы и модули датчиков"),
        L("Jalǵaw sımları", "Connecting wires", "Ulash simlari", "Соединительные провода"),
      ],
      learn=[
        L("Elektr shınjırın jıynaw hám modullerdi jalǵaw", "Building circuits and connecting modules", "Elektr zanjirini yig‘ish va modullarni ulash", "Сборка цепей и подключение модулей"),
        L("Arduino-dı programmalastırıw (Arduino IDE yamasa blokli programmalar)", "Programming Arduino (Arduino IDE or block coding)", "Arduino-ni dasturlash (Arduino IDE yoki blokli dasturlar)", "Программирование Arduino (Arduino IDE или блоки)"),
        L("Túyme basılǵanda ekranǵa jazıw shıǵarıw hám motordı qozǵaltıw", "Showing text on the screen and moving a motor when a button is pressed", "Tugma bosilganda ekranga yozuv chiqarish va motorni harakatlantirish", "Вывод текста на экран и движение мотора по нажатию кнопки"),
        L("Datchiklerden maǵlıwmat oqıw", "Reading data from sensors", "Datchiklardan ma’lumot o‘qish", "Чтение данных с датчиков"),
      ],
      steps=[
        L("Toplamdı tegis stolǵa qoyıń hám sımlardıń berk turǵanın tekseriń.", "Put the kit on a flat table and check that all wires are firmly in place.", "To‘plamni tekis stolga qo‘ying va simlar mahkam turganini tekshiring.", "Поставьте набор на ровный стол и проверьте, что провода держатся крепко."),
        L("Platanı USB sım menen kompyuterge jalǵań.", "Connect the board to a computer with the USB cable.", "Platani USB sim bilan kompyuterga ulang.", "Подключите плату к компьютеру USB-кабелем."),
        L("Arduino IDE-de platanı hám portı saylań, mısal programmanı júkleń.", "In Arduino IDE choose the board and port, then upload an example program.", "Arduino IDE-da plata va portni tanlang, so‘ng misol dasturni yuklang.", "В Arduino IDE выберите плату и порт, затем загрузите пример программы."),
        L("Túymelerdi basıp, ekran menen motorlardıń islewin tekseriń.", "Press the buttons and check that the screen and motors respond.", "Tugmalarni bosib, ekran va motorlar ishlashini tekshiring.", "Нажмите кнопки и проверьте, что экран и моторы работают."),
        L("Programmanı ózgertip, óz ideyańızdı sınap kóriń.", "Change the program and try out your own idea.", "Dasturni o‘zgartirib, o‘z g‘oyangizni sinab ko‘ring.", "Измените программу и проверьте свою идею."),
      ],
      safety=[
        L("Sımlardı almastırıwdan aldın USB-dı ajıratıń.", "Unplug the USB before changing any wires.", "Simlarni almashtirishdan oldin USB-ni uzing.", "Перед сменой проводов отключите USB."),
        L("Servo-motor islep turǵanda barmaqlarıńızdı jaqın aparmań.", "Keep your fingers away from servo motors while they move.", "Servo-motor ishlayotganda barmoqlaringizni yaqinlashtirmang.", "Не подносите пальцы к сервоприводам, когда они двигаются."),
        L("Aǵash bóleklerdi kúsh penen búkpeń — olar sınadı.", "Don't force the wooden parts — they can snap.", "Yog‘och qismlarni kuch bilan bukmang — ular sinadi.", "Не гните деревянные детали силой — они ломаются."),
      ]),
]


def _ul(items, i):
    return "<ul>" + "".join(f"<li>{x[i]}</li>" for x in items) + "</ul>"


def body(i, up, href):
    t = {k: (v[i] if not isinstance(v, list) else v) for k, v in T.items()}
    used = [k for k in CATS if any(it["cat"] == k for it in ITEMS)]
    chips = (f'<button type="button" class="slchip on" data-c="">{t["all"]} <small>{len(ITEMS)}</small></button>'
             + "".join(f'<button type="button" class="slchip" data-c="{k}">{CATS[k][0]} {CATS[k][2][i]} <small>{sum(1 for it in ITEMS if it["cat"] == k)}</small></button>' for k in used))
    cards = []
    for it in ITEMS:
        ic, col, cn = CATS[it["cat"]]
        img = (f'<img src="{up}photos/stemlab/{it["photo"]}" alt="{it["name"][i]}" loading="lazy" decoding="async">' if it.get("photo")
               else f'<span class="slnoimg">{ic}</span>')
        qty = f'<span class="slqty">{t["qty"]}: <b>{it["qty"]}</b> {t["pcs"]}</span>' if it.get("qty") else ""
        blocks = "".join(f'<div class="slb"><h4>{em} {t[k]}</h4>{_ul(it[k], i) if k != "steps" else "<ol>" + "".join(f"<li>{x[i]}</li>" for x in it[k]) + "</ol>"}</div>'
                         for k, em in (("parts", "📦"), ("learn", "🎯"), ("steps", "🧭"), ("safety", "⚠️")) if it.get(k))
        hay = " ".join([it["name"][i], it["short"][i], cn[i]] + [x[i] for k in ("parts", "learn") for x in it.get(k, [])]).lower()
        cards.append(f'<article class="slcard" id="{it["slug"]}" data-c="{it["cat"]}" data-q="{hay.replace(chr(34), "")}" style="--c:{col}">'
                     f'<div class="slimg">{img}</div><div class="sltx"><span class="slcat">{ic} {cn[i]}</span><h3>{it["name"][i]}</h3>{qty}<p>{it["short"][i]}</p>'
                     f'<details><summary>{t["more"]}</summary><div class="slbs">{blocks}</div></details></div></article>')
    rules = "".join(f"<li>{r[i]}</li>" for r in t["rules"])
    head = (f'<div class="slhero"><span class="slkick">🧪 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p>'
            f'<span class="slstat">📦 {t["n_items"]}: <b>{len(ITEMS)}</b></span></div>')
    tools = (f'<div class="sltools"><div class="slchips" role="group">{chips}</div>'
             f'<input type="search" class="slfind" id="slFind" placeholder="{t["find"]}" aria-label="{t["find"]}"></div>')
    side = (f'<div class="slside"><section class="slbox"><h2>📋 {t["rules_h"]}</h2><ol>{rules}</ol></section>'
            f'<section class="slbox"><h2>🙋 {t["ask_h"]}</h2><p>{t["ask_p"]}</p></section>'
            f'<section class="slbox"><h2>💻 {t["sim_h"]}</h2><p>{t["sim_p"]}</p><p class="sllinks"><a class="btn s" href="{href("lab/")}">🔬 {t["sims"]}</a> <a class="btn s" href="{href("lab/jet-engine/")}">✈️ Jet</a></p></section></div>')
    js = ("<script>(function(){var cs=document.querySelectorAll('.slcard'),ch=document.querySelectorAll('.slchip'),f=document.getElementById('slFind'),"
          f"no=document.getElementById('slNone'),c='';"
          "function go(){var q=(f.value||'').trim().toLowerCase(),n=0;cs.forEach(function(e){var ok=(!c||e.dataset.c==c)&&(!q||e.dataset.q.indexOf(q)>-1);e.hidden=!ok;if(ok)n++});no.hidden=n>0}"
          "ch.forEach(function(b){b.addEventListener('click',function(){c=b.dataset.c;ch.forEach(function(x){x.classList.toggle('on',x==b)});go()})});f.addEventListener('input',go);"
          "if(location.hash){var e=document.getElementById(location.hash.slice(1));if(e&&e.classList.contains('slcard')){var d=e.querySelector('details');if(d)d.open=true}}})();</script>")
    return (head + tools + f'<div class="sllay"><div class="slgrid">{"".join(cards)}<p class="slnone" id="slNone" hidden>{t["none"]}</p></div>{side}</div>' + js)
