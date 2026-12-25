# Jet engine simulator (lab/jet-engine/, in the STEM lab), 4 languages. Missions with a leaderboard: portal/sql/41-lab.sql. Our own simplified model of a small single-spool turbojet
# (about the size of the engines in light jet trainers), written for lessons: start sequence, idle, throttle,
# afterburner, digital (FADEC) versus mechanical fuel control, surge, hung start, overheating, fuel use. No server,
# no data: everything runs in the browser. The physics (MODEL below) is plain JS so it can be tested in Node
# (portal/tests/unit/jet_test.js). Numbers are rounded teaching values, not a manufacturer's data.
import json

SUB = "lab/jet-engine/"
OLD_SUB = "games/jet-engine/"   # first address (redirects here)
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Reaktiv dvigatel simulyatorı", "Jet engine simulator", "Reaktiv dvigatel simulyatori", "Симулятор реактивного двигателя")
DESC = L("Turboreaktiv dvigateldi óziń iske túsir: starter, ot alıw, throttle, forsaj, kompyuter (FADEC) hám mexanikalıq basqarıw, pompaj hám qızıp ketiw tájiriybeleri.",
         "Start a turbojet yourself: starter, light-off, throttle, afterburner, computer (FADEC) versus mechanical fuel control, surge and overheating experiments.",
         "Turboreaktiv dvigatelni o‘zing ishga tushir: starter, yonish, throttle, forsaj, kompyuter (FADEC) va mexanik boshqaruv, pompaj va qizib ketish tajribalari.",
         "Запусти турбореактивный двигатель сам: стартер, розжиг, РУД, форсаж, цифровое (FADEC) и механическое управление, опыты с помпажом и перегревом.")

T = {
 "kick": L("STEM laboratoriya", "STEM lab", "STEM laboratoriya", "STEM-лаборатория"),
 "lead": L("Bul — haqıyqıy turboreaktiv dvigateldiń ápiwayılastırılǵan modeli. Starterdi basıń, ot alǵanın kúziń, throttle menen tartıwdı basqarıń hám dvigateldiń ishinde ne bolıp atırǵanın kóriń.",
           "This is a simplified model of a real turbojet. Press the starter, watch it light up, control the thrust with the throttle and see what happens inside the engine.",
           "Bu — haqiqiy turboreaktiv dvigatelning soddalashtirilgan modeli. Starterni bosing, yonishini kuzating, throttle bilan tortishni boshqaring va dvigatel ichida nima bo‘layotganini ko‘ring.",
           "Это упрощённая модель настоящего турбореактивного двигателя. Нажмите стартер, посмотрите на розжиг, управляйте тягой РУДом и смотрите, что происходит внутри."),
 "inlet": L("Hawa kiriwi", "Inlet", "Havo kirishi", "Воздухозаборник"),
 "comp": L("Kompressor", "Compressor", "Kompressor", "Компрессор"),
 "comb": L("Janıw kamerası", "Combustor", "Yonish kamerasi", "Камера сгорания"),
 "turb": L("Turbina", "Turbine", "Turbina", "Турбина"),
 "noz": L("Soplo", "Nozzle", "Soplo", "Сопло"),
 "g_n": L("Aylanıw (N)", "Spool speed (N)", "Aylanish (N)", "Обороты (N)"),
 "g_egt": L("Gaz temperaturası", "Gas temperature", "Gaz harorati", "Температура газа"),
 "g_thr": L("Tartıw kúshi", "Thrust", "Tortish kuchi", "Тяга"),
 "g_ff": L("Janılǵı sarpı", "Fuel flow", "Yoqilg‘i sarfi", "Расход топлива"),
 "g_fuel": L("Bakta", "In the tank", "Bakda", "В баке"),
 "g_sfc": L("Salıstırmalı sarp", "Specific fuel use", "Solishtirma sarf", "Удельный расход"),
 "rpm": L("ayn/min", "rpm", "ayl/min", "об/мин"),
 "start": L("Starter", "Start", "Starter", "Запуск"),
 "stop": L("Óshiriw", "Shut down", "O‘chirish", "Выключить"),
 "reset": L("Qaytadan (bak tolı)", "Reset (full tank)", "Qaytadan (bak to‘la)", "Сброс (полный бак)"),
 "throttle": L("Throttle (dvigatel basqarıw rıchagı)", "Throttle (power lever)", "Throttle (dvigatel boshqaruv richagi)", "РУД (рычаг управления двигателем)"),
 "idle": L("Bos júris", "Idle", "Salt yurish", "Малый газ"),
 "max": L("Maksimum", "Max", "Maksimum", "Максимал"),
 "ab": L("Forsaj", "Afterburner", "Forsaj", "Форсаж"),
 "ab_p": L("Tek maksimal aylanıwda janadı, janılǵını 3 ese kóp jeydi", "Lights only at full speed and burns 3× more fuel", "Faqat maksimal aylanishda yonadi, yoqilg‘ini 3 barobar ko‘p sarflaydi", "Работает только на максимале, топлива расходует втрое больше"),
 "ctrl": L("Janılǵı basqarıwı", "Fuel control", "Yoqilg‘i boshqaruvi", "Управление топливом"),
 "fadec": L("Kompyuter (FADEC)", "Computer (FADEC)", "Kompyuter (FADEC)", "Цифровое (FADEC)"),
 "fadec_p": L("Pompajdan, qızıp ketiwden hám «asılıp qalǵan» starttan qorǵaydı", "Protects against surge, overheating and hung starts", "Pompaj, qizib ketish va «osilib qolgan» startdan himoya qiladi", "Защищает от помпажа, перегрева и зависания запуска"),
 "mech": L("Mexanikalıq (eski)", "Mechanical (old)", "Mexanik (eski)", "Гидромеханическое (старое)"),
 "mech_p": L("Qorǵaw kem — ushıwshı abaylı bolıwı kerek", "Little protection — the pilot must be careful", "Himoya kam — uchuvchi ehtiyot bo‘lishi kerak", "Защиты мало — пилот должен быть осторожен"),
 "cutout": L("Starter ajıralıwı", "Starter cut-out", "Starter ajralishi", "Отключение стартера"),
 "cutout_p": L("Starter usı aylanıwda óshedi. Júdá erte óshse — dvigatel ózi aylana almaydı.", "The starter lets go at this speed. Too early and the engine cannot keep turning on its own.",
               "Starter shu aylanishda o‘chadi. Juda erta o‘chsa — dvigatel o‘zi aylana olmaydi.", "Стартер отключается на этих оборотах. Слишком рано — двигатель не сможет крутиться сам."),
 "sound": L("Dawıs", "Sound", "Ovoz", "Звук"),
 "keys": L("Klaviatura: ↑ ↓ — throttle, S — starter, X — óshiriw", "Keyboard: ↑ ↓ throttle, S start, X shut down", "Klaviatura: ↑ ↓ — throttle, S — starter, X — o‘chirish", "Клавиатура: ↑ ↓ — РУД, S — запуск, X — выключить"),
 "l_start": L("STARTER", "STARTER", "STARTER", "СТАРТЕР"),
 "l_ign": L("OT", "IGNITION", "YONISH", "РОЗЖИГ"),
 "l_run": L("ISLEP TUR", "RUNNING", "ISHLAYAPTI", "РАБОТАЕТ"),
 "l_ab": L("FORSAJ", "AFTERBURNER", "FORSAJ", "ФОРСАЖ"),
 "l_hot": L("QIZIW", "OVERTEMP", "QIZISH", "ПЕРЕГРЕВ"),
 "l_surge": L("POMPAJ", "SURGE", "POMPAJ", "ПОМПАЖ"),
 "l_fuel": L("JANILǴI AZ", "LOW FUEL", "YOQILG‘I KAM", "МАЛО ТОПЛИВА"),
 "chart": L("Sońǵı 30 sekund", "Last 30 seconds", "So‘nggi 30 soniya", "Последние 30 секунд"),
 # status messages
 "m_off": L("Dvigatel toqtap tur. «Starter» basıń.", "The engine is stopped. Press “Start”.", "Dvigatel to‘xtagan. «Starter»ni bosing.", "Двигатель остановлен. Нажмите «Запуск»."),
 "m_crank": L("Starter rotordı aylandırıp atır…", "The starter is spinning the rotor…", "Starter rotorni aylantiryapti…", "Стартер раскручивает ротор…"),
 "m_light": L("Ot aldı! Janılǵı janıp atır, turbina jardem bere basladı.", "Light-off! Fuel is burning and the turbine starts to help.", "Yondi! Yoqilg‘i yonmoqda, turbina yordam bera boshladi.", "Розжиг! Топливо горит, турбина начинает помогать."),
 "m_idle": L("Bos júris. Endi throttle-di jılıstırıń.", "Idle. Now move the throttle.", "Salt yurish. Endi throttle-ni suring.", "Малый газ. Теперь двигайте РУД."),
 "m_run": L("Dvigatel isleydi.", "The engine is running.", "Dvigatel ishlayapti.", "Двигатель работает."),
 "m_ab": L("Forsaj janıp tur: tartıw kúshi kóp, biraq janılǵı tez tawsıladı!", "Afterburner lit: lots of thrust, but the fuel goes fast!", "Forsaj yonmoqda: tortish kuchi ko‘p, lekin yoqilg‘i tez tugaydi!", "Форсаж включён: тяги много, но топливо уходит быстро!"),
 "m_surge": L("POMPAJ! Kompressor hawanı ushlay almadı — hawa keri urıldı. Throttle-di aste jılıstırıń.", "SURGE! The compressor lost its grip on the air and it banged backwards. Move the throttle more slowly.",
              "POMPAJ! Kompressor havoni ushlab tura olmadi — havo orqaga urildi. Throttle-ni sekin suring.", "ПОМПАЖ! Компрессор «сорвал» поток — воздух хлопнул назад. Двигайте РУД плавнее."),
 "m_hung": L("«Asılıp qalǵan» start: aylanıw kóterilmeydi, al temperatura ósip atır!", "Hung start: the speed stops rising while the temperature climbs!", "«Osilib qolgan» start: aylanish ko‘tarilmayapti, harorat esa oshyapti!", "Зависание запуска: обороты не растут, а температура лезет вверх!"),
 "m_abort": L("FADEC starttı toqtattı: dvigatel asılıp qaldı. Starter ajıralıwın joqarıraq qoyıp, qaytadan baslań.", "FADEC aborted the start: the engine hung. Set a higher starter cut-out and try again.",
              "FADEC startni to‘xtatdi: dvigatel osilib qoldi. Starter ajralishini yuqoriroq qo‘yib, qaytadan boshlang.", "FADEC прервал запуск: двигатель завис. Поставьте отключение стартера выше и попробуйте снова."),
 "m_hot": L("Temperatura shekten asıp ketti!", "The temperature is over the limit!", "Harorat chegaradan oshib ketdi!", "Температура выше предела!"),
 "m_burnt": L("Turbina qızıp buzıldı. Haqıyqıy dvigatelde bul júdá qımbat remont! «Qaytadan» basıń.", "The turbine overheated and was damaged. On a real engine this is a very expensive repair! Press “Reset”.",
              "Turbina qizib buzildi. Haqiqiy dvigatelda bu juda qimmat ta’mir! «Qaytadan»ni bosing.", "Турбина перегрелась и повреждена. На настоящем двигателе это очень дорогой ремонт! Нажмите «Сброс»."),
 "m_empty": L("Janılǵı tawsıldı — dvigatel óshti.", "Out of fuel — the engine flamed out.", "Yoqilg‘i tugadi — dvigatel o‘chdi.", "Топливо кончилось — двигатель заглох."),
 "m_shut": L("Janılǵı jabıldı, rotor aste toqtap atır.", "Fuel cut off, the rotor is slowing down.", "Yoqilg‘i yopildi, rotor sekin to‘xtamoqda.", "Топливо перекрыто, ротор замедляется."),
 "m_limit": L("FADEC janılǵını azayttı: temperatura shegine jaqın.", "FADEC trimmed the fuel: close to the temperature limit.", "FADEC yoqilg‘ini kamaytirdi: harorat chegarasiga yaqin.", "FADEC убрал топливо: близко к пределу температуры."),
 # experiments
 "exp_h": L("Tájiriybeler", "Experiments", "Tajribalar", "Опыты"),
 "exp_p": L("«Tayarlaw» túymesi dvigateldi kerekli jaǵdayǵa qoyadı. Keyin kórsetpeni orınlań hám ne bolǵanın túsindiriń.", "“Set up” puts the engine in the right state. Then follow the steps and explain what happened.",
            "«Tayyorlash» tugmasi dvigatelni kerakli holatga qo‘yadi. Keyin ko‘rsatmani bajaring va nima bo‘lganini tushuntiring.", "«Подготовить» ставит двигатель в нужное состояние. Затем выполните шаги и объясните, что произошло."),
 "setup": L("Tayarlaw", "Set up", "Tayyorlash", "Подготовить"),
 "e1h": L("1. Normal start", "1. A normal start", "1. Normal start", "1. Обычный запуск"),
 "e1p": L("«Starter» basıń. Aylanıw 12% ten asqanda ot aladı, 45% te starter ajıraladı, keyin dvigatel ózi bos júriske (52%) shıǵadı. Temperatura qalay ózgerdi?",
          "Press “Start”. It lights up above 12%, the starter lets go at 45%, then the engine reaches idle (52%) by itself. How did the temperature change?",
          "«Starter»ni bosing. Aylanish 12% dan oshganda yonadi, 45% da starter ajraladi, keyin dvigatel o‘zi salt yurishga (52%) chiqadi. Harorat qanday o‘zgardi?",
          "Нажмите «Запуск». Выше 12% происходит розжиг, на 45% стартер отключается, дальше двигатель сам выходит на малый газ (52%). Как менялась температура?"),
 "e2h": L("2. «Asılıp qalǵan» start", "2. A hung start", "2. «Osilib qolgan» start", "2. Зависание запуска"),
 "e2p": L("Starter 30% te ajıraladı, basqarıw — mexanikalıq. Starterdi basıń. Nege dvigatel bos júriske jete almaydı hám temperatura ósedi? Keyin FADEC penen qaytalań.",
          "The starter lets go at 30%, control is mechanical. Press “Start”. Why can’t the engine reach idle, and why does the temperature rise? Then repeat with FADEC.",
          "Starter 30% da ajraladi, boshqaruv — mexanik. Starterni bosing. Nega dvigatel salt yurishga yeta olmaydi va harorat oshadi? Keyin FADEC bilan takrorlang.",
          "Стартер отключается на 30%, управление механическое. Нажмите «Запуск». Почему двигатель не выходит на малый газ и растёт температура? Повторите с FADEC."),
 "e3h": L("3. Pompaj", "3. Surge", "3. Pompaj", "3. Помпаж"),
 "e3p": L("Dvigatel bos júriste, basqarıw — mexanikalıq. Throttle-di birden maksimumǵa ıtırıń (↑ túymesin uslap turıń yamasa rıchagtı tez tartıń). Ne estildi? Keyin FADEC penen qaytalań.",
          "The engine is at idle with mechanical control. Slam the throttle to max. What did you hear? Then repeat with FADEC.",
          "Dvigatel salt yurishda, boshqaruv — mexanik. Throttle-ni birdan maksimumga suring. Nima eshitildi? Keyin FADEC bilan takrorlang.",
          "Двигатель на малом газе, управление механическое. Резко двиньте РУД на максимум. Что вы услышали? Повторите с FADEC."),
 "e4h": L("4. Forsaj hám janılǵı", "4. Afterburner and fuel", "4. Forsaj va yoqilg‘i", "4. Форсаж и топливо"),
 "e4p": L("Dvigatel maksimumda. Tartıw kúshin hám janılǵı sarpın jazıp alıń, keyin «Forsaj»dı qosıń. Tartıw neshe ese ósti? Janılǵı sarpı-she? Bak qansha waqıtqa jetedi?",
          "The engine is at max. Write down thrust and fuel flow, then switch on the afterburner. How many times did thrust grow? And fuel flow? How long will the tank last?",
          "Dvigatel maksimumda. Tortish kuchi va yoqilg‘i sarfini yozib oling, keyin «Forsaj»ni yoqing. Tortish necha barobar oshdi? Yoqilg‘i sarfi-chi? Bak qancha vaqtga yetadi?",
          "Двигатель на максимале. Запишите тягу и расход, затем включите форсаж. Во сколько раз выросла тяга? А расход? На сколько хватит бака?"),
 "e5h": L("5. Effektivlik", "5. Efficiency", "5. Samaradorlik", "5. Эффективность"),
 "e5p": L("Throttle-di 20%, 50%, 80% hám 100% ke qoyıp, hár birinde «salıstırmalı sarp» (kg janılǵı / kN / saat) ti jazıń. Qaysı rejimde dvigatel eń únemli?",
          "Set the throttle to 20%, 50%, 80% and 100% and write down the specific fuel use (kg of fuel per kN per hour) each time. At which setting is the engine most economical?",
          "Throttle-ni 20%, 50%, 80% va 100% ga qo‘yib, har birida «solishtirma sarf» (kg yoqilg‘i / kN / soat)ni yozing. Qaysi rejimda dvigatel eng tejamli?",
          "Поставьте РУД на 20%, 50%, 80% и 100% и каждый раз запишите удельный расход (кг топлива на кН в час). На каком режиме двигатель экономичнее всего?"),
 # lesson
 "how_h": L("Reaktiv dvigatel qalay isleydi?", "How does a jet engine work?", "Reaktiv dvigatel qanday ishlaydi?", "Как работает реактивный двигатель?"),
 "how1": L("Sorıw", "Suck", "So‘rish", "Всасывание"),
 "how1p": L("Aldıńǵı tárepten úlken muǵdardaǵı hawa kiredi.", "A lot of air comes in at the front.", "Oldidan katta miqdordagi havo kiradi.", "Спереди входит много воздуха."),
 "how2": L("Qısıw", "Squeeze", "Siqish", "Сжатие"),
 "how2p": L("Kompressordıń kóp qatar qanatları hawanı 7 esege shekem qısadı.", "Many rows of compressor blades squeeze the air up to 7 times.", "Kompressorning ko‘p qator parraklari havoni 7 baravargacha siqadi.", "Многие ряды лопаток компрессора сжимают воздух до 7 раз."),
 "how3": L("Janıw", "Bang", "Yonish", "Горение"),
 "how3p": L("Qısılǵan hawaǵa janılǵı búrkiledi hám janadı: gaz 1000 °C tan da ıssı boladı.", "Fuel is sprayed into the squeezed air and burns: the gas gets hotter than 1000 °C.", "Siqilgan havoga yoqilg‘i purkaladi va yonadi: gaz 1000 °C dan ham issiq bo‘ladi.", "В сжатый воздух впрыскивают топливо, оно горит: газ горячее 1000 °C."),
 "how4": L("Iyteriw", "Blow", "Itarish", "Выброс"),
 "how4p": L("Issı gaz turbinanı aylandıradı (al ol kompressordı aylandıradı), keyin soplodan úlken tezlikte shıǵıp, samolyottı aldıǵa iyteredi — Nyutonnıń 3-nızamı.",
            "The hot gas spins the turbine (which drives the compressor), then rushes out of the nozzle and pushes the plane forward — Newton’s third law.",
            "Issiq gaz turbinani aylantiradi (u esa kompressorni aylantiradi), keyin soplodan katta tezlikda chiqib, samolyotni oldinga itaradi — Nyutonning 3-qonuni.",
            "Горячий газ крутит турбину (а она — компрессор), затем вылетает из сопла и толкает самолёт вперёд — третий закон Ньютона."),
 "words_h": L("Sózlik", "Words to know", "Lug‘at", "Словарик"),
 "w1": L("N — rotordıń aylanıw tezligi, maksimumnan procent penen (100% = 16 500 ayn/min).", "N — rotor speed as a percent of maximum (100% = 16,500 rpm).", "N — rotorning aylanish tezligi, maksimumdan foizda (100% = 16 500 ayl/min).", "N — обороты ротора в процентах от максимума (100% = 16 500 об/мин)."),
 "w2": L("EGT / gaz temperaturası — turbina aldındaǵı gaz ıssılıǵı. Shegi 1250 K (shama menen 980 °C).", "Gas temperature — how hot the gas is in front of the turbine. Limit: 1250 K (about 980 °C).", "Gaz harorati — turbina oldidagi gaz issiqligi. Chegarasi 1250 K (taxminan 980 °C).", "Температура газа перед турбиной. Предел 1250 K (около 980 °C)."),
 "w3": L("Pompaj — kompressor hawanı ushlap tura almay, aǵım keri urıladı. Qattı «gúrs» etedi, dvigatelge qáwipli.", "Surge — the compressor can’t hold the airflow and it slams backwards. A loud bang, dangerous for the engine.", "Pompaj — kompressor havo oqimini ushlab tura olmay, oqim orqaga uriladi. Qattiq «gurs» etadi, dvigatelga xavfli.", "Помпаж — компрессор не держит поток, и он бьёт назад. Громкий хлопок, опасно для двигателя."),
 "w4": L("FADEC — dvigateldi basqaratuǵın kompyuter: janılǵını sekundına júzlegen ret esaplaydı.", "FADEC — the computer that runs the engine: it recalculates the fuel hundreds of times a second.", "FADEC — dvigatelni boshqaradigan kompyuter: yoqilg‘ini soniyasiga yuzlab marta hisoblaydi.", "FADEC — компьютер, управляющий двигателем: пересчитывает подачу топлива сотни раз в секунду."),
 "w5": L("Forsaj — turbinadan keyin qosımsha janılǵı jaǵıw: tartıw ósedi, biraq janılǵı júdá kóp ketedi.", "Afterburner — burning extra fuel behind the turbine: more thrust, but a lot more fuel.", "Forsaj — turbinadan keyin qo‘shimcha yoqilg‘i yoqish: tortish oshadi, lekin yoqilg‘i juda ko‘p ketadi.", "Форсаж — дожигание топлива за турбиной: тяга растёт, но топлива уходит очень много."),
 "note": L("Bul oqıw ushın ápiwayılastırılǵan model: sanlar shama menen alınǵan, haqıyqıy dvigateldiń rásmiy maǵlıwmatları emes.", "A simplified model for learning: the numbers are rounded, not a real engine’s official data.",
           "Bu o‘qish uchun soddalashtirilgan model: raqamlar taxminiy, haqiqiy dvigatelning rasmiy ma’lumotlari emas.", "Упрощённая учебная модель: числа округлены, это не официальные данные реального двигателя."),
 "mis_h": L("Missiyalar", "Missions", "Missiyalar", "Миссии"),
 "mis_p": L("Óz sheberligińdi kórset: missiyanı tez hám qátesiz orınla, atıńdı reytingke jaz. Reyting hár dúysembide jańalanadı.",
            "Show your skill: finish a mission fast and without mistakes, and put your name on the leaderboard. The board restarts every Monday.",
            "Mahoratingni ko‘rsat: missiyani tez va xatosiz bajar, ismingni reytingga yoz. Reyting har dushanba yangilanadi.",
            "Покажи мастерство: выполни миссию быстро и без ошибок и впиши имя в рейтинг. Рейтинг обновляется каждый понедельник."),
 "ms1": L("Tegis tolı quwat", "Smooth full power", "Silliq to‘liq quvvat", "Плавно на максимал"),
 "ms1p": L("Mexanikalıq basqarıw. Bos júristen 98% aylanıwǵa eń tez jet — biraq bir de pompaj bolmasın!", "Mechanical control. Get from idle to 98% speed as fast as you can — without a single surge!",
           "Mexanik boshqaruv. Salt yurishdan 98% aylanishga eng tez yet — lekin bitta ham pompaj bo‘lmasin!", "Гидромеханика. Как можно быстрее с малого газа до 98% оборотов — без единого помпажа!"),
 "ms2": L("Tartıw nıshanaları", "Thrust targets", "Tortish nishonlari", "Цели по тяге"),
 "ms2p": L("Kompyuter basqarıwı. 5 nıshanadaǵı tartıw kúshin (±0,4 kN) hár birin 2 sekund uslap tur: 4 → 10 → 6 → 12 → 3 kN.",
           "Computer control. Hold each of 5 thrust targets (±0.4 kN) for 2 seconds: 4 → 10 → 6 → 12 → 3 kN.",
           "Kompyuter boshqaruvi. 5 ta nishondagi tortish kuchini (±0,4 kN) har birini 2 soniya ushlab tur: 4 → 10 → 6 → 12 → 3 kN.",
           "Цифровое управление. Удержи 5 целей по тяге (±0,4 кН) по 2 секунды: 4 → 10 → 6 → 12 → 3 кН."),
 "ms3": L("Nıshanalar: qıyın", "Targets: hard", "Nishonlar: qiyin", "Цели: сложно"),
 "ms3p": L("Sol nıshanalar, biraq mexanikalıq basqarıw menen. Pompaj — missiya pitti!", "The same targets with mechanical control. A surge ends the mission!",
           "Xuddi shu nishonlar, lekin mexanik boshqaruv bilan. Pompaj — missiya tugadi!", "Те же цели, но на гидромеханике. Помпаж — миссия провалена!"),
 "mbest": L("Rekord: ~{s} s", "Record: ~{s} s", "Rekord: ~{s} s", "Рекорд: ~{s} с"),
 "go": L("Baslaw", "Begin", "Boshlash", "Начать"),
 "quit": L("Toqtatıw", "Stop", "To‘xtatish", "Стоп"),
 "again": L("Qaytadan", "Try again", "Qaytadan", "Ещё раз"),
 "m_time": L("Waqıt", "Time", "Vaqt", "Время"),
 "m_target": L("Nıshana {k}/5: {f} kN", "Target {k}/5: {f} kN", "Nishon {k}/5: {f} kN", "Цель {k}/5: {f} кН"),
 "m_goal": L("Maqset: 98% aylanıw, pompajsız", "Goal: 98% speed, no surge", "Maqsad: 98% aylanish, pompajsiz", "Цель: 98% оборотов без помпажа"),
 "m_ready": L("Dvigatel bos júriste. Throttle-di jılıstırsań — waqıt basladı!", "The engine is at idle. The clock is running!", "Dvigatel salt yurishda. Vaqt ketdi!", "Двигатель на малом газе. Время пошло!"),
 "m_win": L("Missiya orınlandı! Waqıtıń: {s} s", "Mission complete! Your time: {s} s", "Missiya bajarildi! Vaqting: {s} s", "Миссия выполнена! Твоё время: {s} с"),
 "m_lose": L("Pompaj — missiya orınlanbadı. Throttle-di astaraq jılıstır!", "Surge — mission failed. Move the throttle more gently!", "Pompaj — missiya bajarilmadi. Throttle-ni sekinroq sur!", "Помпаж — миссия провалена. Двигай РУД плавнее!"),
 "your_name": L("Atıń hám familiyań", "Your first and last name", "Isming va familiyang", "Имя и фамилия"),
 "your_cls": L("Klassıń", "Your class", "Sinfing", "Класс"),
 "guest": L("Mehman / basqa", "Guest / other", "Mehmon / boshqa", "Гость / другое"),
 "save": L("Reytingke jazıw", "Save to the leaderboard", "Reytingga yozish", "В рейтинг"),
 "saved": L("Saqlandı! Usı háptede sen {n}-orındasań.", "Saved! You are #{n} this week.", "Saqlandi! Shu haftada sen {n}-o‘rindasan.", "Сохранено! Ты на {n}-м месте на этой неделе."),
 "s_err": L("Saqlaw múmkin bolmadı.", "Could not save.", "Saqlab bo‘lmadi.", "Не удалось сохранить."),
 "s_name": L("Atıńdı jaz (keminde 2 hárip).", "Write your name (at least 2 letters).", "Ismingni yoz (kamida 2 harf).", "Напиши имя (не меньше 2 букв)."),
 "board": L("Reyting", "Leaderboard", "Reyting", "Рейтинг"),
 "week": L("Usı hápte", "This week", "Shu hafta", "Эта неделя"),
 "all": L("Barlıq waqıt", "All time", "Barcha vaqt", "За всё время"),
 "nobody": L("Ele heshkim joq — birinshi bol!", "Nobody yet — be the first!", "Hali hech kim yo‘q — birinchi bo‘l!", "Пока никого — будь первым!"),
 "offline_b": L("Reyting júklenbedi.", "Could not load the leaderboard.", "Reyting yuklanmadi.", "Не удалось загрузить рейтинг."),
 "nojs": L("Simulyator ushın JavaScript kerek.", "The simulator needs JavaScript.", "Simulyator uchun JavaScript kerak.", "Для симулятора нужен JavaScript."),
}

# ---- the physics: pure functions, no DOM (tested in portal/tests/unit/jet_test.js) ----
MODEL = r"""
var JETM=(function(){
var NMAX_RPM=16500,N_IDLE=0.52,N_IGN=0.12,T_LIMIT=1250,F_MAX=13.0,TANK=320;
function wss(n){return 0.012+0.30*n*n*n}                       // fuel (kg/s) that holds speed n steady
function tss(n){return 760+700*Math.max(0,0.5-n)+837*Math.pow(Math.max(0,n-0.5),1.3)} // steady gas temperature (K)
function thrust(n,ab){var x=Math.max(0,(n-0.40)/0.60);return F_MAX*Math.pow(x,2.2)*(ab?1.5:1)}
function fresh(){return{n:0,wf:0,t4:288,lit:false,starter:false,fuelOn:false,ign:0,ab:false,abT:0,surge:0,surges:0,hot:0,
  burnt:false,fuel:TANK,msg:'m_off',hung:0,hungN:0,startT:0,limit:0,time:0,thrust:0,rcmd:1}}
// one time step. s: state, c: {pla:0..1, mode:'fadec'|'mech', cutout:0.25..0.6, abReq:bool}, dt in seconds. Returns events.
function step(s,c,dt){
  var ev=[],fadec=c.mode==='fadec',n=s.n,w0=wss(Math.max(n,0.05));
  s.time+=dt;
  // starter: turns the rotor until the cut-out speed, then lets go for good
  if(s.starter&&n>=c.cutout)s.starter=false;
  // ignition: fuel + spark once the rotor is fast enough
  if(s.fuelOn&&!s.lit&&!s.burnt&&n>=N_IGN&&s.fuel>0){s.ign+=dt;if(s.ign>0.5){s.lit=true;s.ign=0;s.msg='m_light';ev.push('light')}}
  // the controller: wanted speed from the lever, fuel as a multiple (r) of the steady-state fuel
  var tgt=N_IDLE+(1-N_IDLE)*Math.min(c.pla/0.9,1);
  var r=1+6*(tgt-n);
  var rmax=fadec?1.35:1.9,rmin=fadec?0.7:0.5;
  if(n<0.45)rmax=fadec?1.3:1.9;                                  // start schedule
  if(fadec&&s.t4>1150)rmax=Math.min(rmax,Math.max(0.85,1-(s.t4-1150)/150));   // temperature limiter
  if(fadec&&n>1.0)r=Math.min(r,0.9);
  r=Math.max(rmin,Math.min(rmax,r));
  if(s.surge>0)r=0.6;
  s.limit=(fadec&&s.t4>1150)?1:0;
  s.rcmd=r;
  var wcmd=(s.lit&&s.fuelOn&&s.fuel>0)?w0*r:0;
  var lag=fadec?0.08:0.35;
  s.wf+=(wcmd-s.wf)*Math.min(1,dt/lag);
  if(!s.lit)s.wf=Math.min(s.wf,wcmd);
  // afterburner
  var abOk=s.lit&&c.abReq&&n>0.97&&c.pla>0.9&&s.surge<=0;
  if(abOk){s.abT+=dt;if(s.abT>0.5&&!s.ab){s.ab=true;ev.push('ab')}}else{s.abT=0;s.ab=false}
  var wab=s.ab?2*wss(1):0;
  // spool dynamics
  var rr=s.lit?s.wf/w0:0,dn=0;
  // below 40 % the turbine cannot give much power yet: extra fuel only makes heat, and without the starter the rotor hangs
  if(s.lit){dn=0.35*(n<0.40?Math.min(rr-1,0.25):rr-1);if(n<0.40&&!s.starter)dn-=1.0*(0.40-n)}
  else dn=-(0.06*n+0.02);
  if(s.starter)dn+=0.05*Math.max(0,1-n/0.5)+(s.lit?0:0.02+0.06*n);
  if(s.surge>0){dn-=0.08;s.surge-=dt}
  s.n=Math.max(0,n+dn*dt);
  // gas temperature follows the fuel/air mix with a small lag
  var t4t=s.lit?tss(s.n)*(1+0.55*(rr-1))+(s.surge>0?220:0):288+(s.t4>288?0:0);
  s.t4+=(t4t-s.t4)*Math.min(1,dt/(s.lit?0.5:3));
  // surge: too much fuel too fast in the middle of the speed range
  var h=Math.exp(-Math.pow((s.n-0.72)/0.18,2))+0.35,sm=0.25-0.55*Math.max(0,rr-1)*h;
  if(s.lit&&sm<0&&s.surge<=0){s.surge=0.6;s.surges++;s.t4+=150;s.msg='m_surge';ev.push('surge')}
  // hung start: lit, below idle, not speeding up
  if(s.lit&&s.n<N_IDLE-0.03&&!s.starter){s.hung+=dt;if(s.hung>2.5){if(s.n-s.hungN<0.01){
      if(fadec){s.fuelOn=false;s.lit=false;s.msg='m_abort';ev.push('abort')}else if(s.msg!=='m_hot'){s.msg='m_hung';ev.push('hung')}}
    s.hung=0;s.hungN=s.n}}else{s.hung=0;s.hungN=s.n}
  // overheating: more than 4 s above the limit damages the turbine
  if(s.t4>T_LIMIT&&s.lit){s.hot+=dt;if(s.msg!=='m_surge'&&s.msg!=='m_hung')s.msg='m_hot';if(s.hot>4&&!s.burnt){s.burnt=true;s.lit=false;s.fuelOn=false;s.msg='m_burnt';ev.push('burnt')}}
  else s.hot=Math.max(0,s.hot-dt*0.5);
  // fuel
  var use=s.wf+wab;s.fuel=Math.max(0,s.fuel-use*dt);
  if(s.fuel<=0&&s.lit){s.lit=false;s.fuelOn=false;s.msg='m_empty';ev.push('empty')}
  s.thrust=s.lit?thrust(s.n,s.ab):0;
  s.ff=use;
  // calm messages
  if(s.lit&&s.surge<=0&&s.t4<=T_LIMIT&&s.msg!=='m_hung'){
    if(s.ab)s.msg='m_ab';else if(s.limit)s.msg='m_limit';else if(s.n<N_IDLE-0.02)s.msg=s.msg==='m_surge'?'m_run':'m_light';else if(Math.abs(s.n-N_IDLE)<0.02&&c.pla<0.02)s.msg='m_idle';else s.msg='m_run'}
  if(!s.lit&&!s.fuelOn&&s.n<0.005&&!s.burnt&&s.msg!=='m_abort'&&s.msg!=='m_empty')s.msg='m_off';
  if(s.starter&&!s.lit)s.msg='m_crank';
  return ev;
}
function start(s){if(s.burnt||s.fuel<=0||s.lit)return false;s.starter=true;s.fuelOn=true;s.msg='m_crank';s.hung=0;return true}
function stop(s){s.fuelOn=false;s.lit=false;s.starter=false;s.ab=false;if(!s.burnt)s.msg='m_shut'}
return{fresh:fresh,step:step,start:start,stop:stop,wss:wss,tss:tss,thrust:thrust,NMAX_RPM:NMAX_RPM,N_IDLE:N_IDLE,T_LIMIT:T_LIMIT,TANK:TANK};
})();
if(typeof module!=='undefined')module.exports=JETM;
"""

# ---- the page: drawing, gauges, sound, controls (ES5) ----
APP = r"""
(function(){
var D=JETD,T=D.t,M=JETM,S=M.fresh(),C={pla:0,mode:'fadec',cutout:0.45,abReq:false},$=function(i){return document.getElementById(i)};
var cv=$('jeCv'),cx=cv.getContext('2d'),ch=$('jeChart'),chx=ch.getContext('2d'),HIST=[],angle=0,parts=[],last=0,AUDIO=null,flash=0,keyUp=false,keyDown=false;
function fmt(x,d){return x.toFixed(d).replace('.',D.lang==='en'?'.':',')}
for(var i=0;i<70;i++)parts.push({x:Math.random(),y:Math.random()});
/* ----- canvas sizes follow the box ----- */
function fit(){var r=window.devicePixelRatio||1;[cv,ch].forEach(function(c){var w=c.clientWidth,h=c.clientHeight;c.width=Math.round(w*r);c.height=Math.round(h*r);c.getContext('2d').setTransform(r,0,0,r,0,0)})}
window.addEventListener('resize',fit);fit();
function dark(){return matchMedia('(prefers-color-scheme: dark)').matches&&document.documentElement.dataset.theme!=='light'||document.documentElement.dataset.theme==='dark'}
/* ----- the engine picture ----- */
function heat(t){var k=Math.max(0,Math.min(1,(t-500)/800));return'rgb('+Math.round(120+135*k)+','+Math.round(60+150*k*k)+','+Math.round(40+30*k*k*k)+')'}
/* The engine is drawn like a museum cutaway: the bottom half shows the metal skin, the top half is cut open
   along the shaft so the inside is visible. Shapes follow a small single-spool turbojet with an afterburner:
   inlet and spinner, 8 axial compressor stages (rotor + stator), annular combustor, 2 turbine stages,
   exhaust cone, afterburner (spray ring + flame holders) and a nozzle that opens when the afterburner lights.
   ro(f) / rh(f): outer wall and hub radius of the gas path at f = 0 (front) … 1 (nozzle exit), 1 = max radius. */
var NZ=0.56;
function tab(t,f){if(f<=t[0][0])return t[0][1];for(var i=1;i<t.length;i++)if(f<=t[i][0]){var a=t[i-1],b=t[i];return a[1]+(b[1]-a[1])*(f-a[0])/(b[0]-a[0])}return t[t.length-1][1]}
var RO=[[0,.95],[.05,.94],[.10,.92],[.46,.76],[.50,.82],[.53,.90],[.63,.90],[.66,.79],[.77,.85],[.83,.80],[.95,.80]];
var RH=[[.10,.34],[.46,.58],[.50,.52],[.655,.52],[.665,.56],[.75,.52],[.79,.44],[.86,.07],[.875,0]];
function ro(f){return f>.95?.80+(NZ-.80)*(f-.95)/.05:tab(RO,f)}
function rh(f){return f<.10?.34*Math.pow(Math.max(0,f)/.10,0.55):tab(RH,f)}
var SK=0.075;function sk(f){return ro(f)+SK*(f>.95?1-0.6*(f-.95)/.05:1)}
function draw(dt){
  var W=cv.clientWidth,H=cv.clientHeight,dk=dark(),fs2=Math.max(10,Math.min(13,W/70)),narrow=W<640,LT=narrow?66:54,top=LT+(narrow?2:1)*(fs2+6)+6,bot=narrow?8:40,x0=W*0.035,L=W*0.70,R=Math.min(H*0.34,L/5.2,(H-top-bot)/2.17),cy=top+0.98*R+Math.max(0,(H-top-bot-2.17*R)/2);
  function X(f){return x0+f*L}function Yt(r){return cy-r*R}function Yb(r){return cy+r*R}
  function band(top,bot,f0,f1,fill,stroke){cx.beginPath();var f;for(f=f0;f<=f1+1e-9;f+=0.005)cx.lineTo(X(f),Yt(top(f)));for(f=f1;f>=f0-1e-9;f-=0.005)cx.lineTo(X(f),Yt(bot(f)));cx.closePath();if(fill){cx.fillStyle=fill;cx.fill()}if(stroke){cx.strokeStyle=stroke;cx.lineWidth=1.2;cx.stroke()}}
  function quad(f0,f1,r0a,r0b,r1a,r1b,fill){cx.beginPath();cx.moveTo(X(f0),Yt(r0a));cx.lineTo(X(f0),Yt(r0b));cx.lineTo(X(f1),Yt(r1b));cx.lineTo(X(f1),Yt(r1a));cx.closePath();cx.fillStyle=fill;cx.fill()}
  var K=dk?{a:'#2d4852',b:'#6d8d99',c:'#16262c',cut:'#3d5c67',cutL:'#4f707b',gas:'#10232a',ink:'#d6e8ee',line:'#8fb2be',blade:'#a9cdd9',stat:'#5f8996',disk:'#56747f',shaft:'#7d9aa4',pill:'rgba(16,35,42,.82)'}
          :{a:'#8a9ba3',b:'#f1f5f7',c:'#667982',cut:'#b4c3c9',cutL:'#d3dde1',gas:'#f6f9fa',ink:'#13232b',line:'#3c5560',blade:'#527f8f',stat:'#8ea8b2',disk:'#97aab2',shaft:'#6e858e',pill:'rgba(255,255,255,.85)'};
  cx.clearRect(0,0,W,H);
  angle+=S.n*dt*3.2;
  NZ+=((S.ab?0.70:0.56)-NZ)*Math.min(1,dt*3);
  var lit=S.lit,hk=lit?Math.max(0,Math.min(1,(S.t4-600)/700)):0,fl=0.75+0.25*Math.random(),f,i;
  /* ---- exhaust plume (behind everything) ---- */
  var xn=X(1),len=(lit?40+S.thrust*14:0)*(W/900),hh=R*NZ*0.92;
  if(len>2){var g=cx.createLinearGradient(xn,0,xn+len,0);
    g.addColorStop(0,S.ab?'rgba(255,170,60,.95)':'rgba(255,140,60,'+Math.min(.85,.2+S.t4/1600)+')');g.addColorStop(.5,S.ab?'rgba(255,90,40,.6)':'rgba(120,160,255,.25)');g.addColorStop(1,'rgba(120,160,255,0)');
    cx.fillStyle=g;cx.beginPath();cx.moveTo(xn,cy-hh);cx.quadraticCurveTo(xn+len*0.6,cy-hh*(0.8+Math.random()*0.1),xn+len,cy);cx.quadraticCurveTo(xn+len*0.6,cy+hh*(0.8+Math.random()*0.1),xn,cy+hh);cx.fill();
    if(S.ab){for(var d=1;d<6;d++){var dx=xn+len*d*0.15,dh=hh*0.42*(1-d*0.13);var gd=cx.createRadialGradient(dx,cy,0,dx,cy,dh);gd.addColorStop(0,'rgba(255,255,235,.85)');gd.addColorStop(1,'rgba(255,200,120,0)');
      cx.fillStyle=gd;cx.beginPath();cx.moveTo(dx-dh*0.9,cy);cx.lineTo(dx,cy-dh);cx.lineTo(dx+dh*0.9,cy);cx.lineTo(dx,cy+dh);cx.closePath();cx.fill()}}}
  /* ---- bottom half: the outside skin ---- */
  var gs=cx.createLinearGradient(0,cy,0,cy+R*1.0);gs.addColorStop(0,K.a);gs.addColorStop(.38,K.b);gs.addColorStop(.8,K.a);gs.addColorStop(1,K.c);
  cx.beginPath();cx.moveTo(X(0),cy);for(f=0;f<=1.0001;f+=0.005)cx.lineTo(X(f),Yb(sk(f)));cx.lineTo(X(1),Yb(ro(1)));cx.lineTo(X(1),cy);cx.closePath();
  cx.fillStyle=gs;cx.fill();
  if(hk>0||S.ab){var gh=cx.createLinearGradient(X(.6),0,X(1),0);gh.addColorStop(0,'rgba(255,120,40,0)');gh.addColorStop(.35,'rgba(255,110,40,'+(.22*hk)+')');gh.addColorStop(1,'rgba(255,90,30,'+(.3*hk+(S.ab?.25:0))+')');cx.fillStyle=gh;cx.fill()}
  cx.strokeStyle=K.line;cx.lineWidth=1.3;cx.stroke();
  // flanges where the engine sections are bolted together
  [.10,.46,.50,.665,.77,.83,.95].forEach(function(q){var y2=Yb(sk(q));cx.strokeStyle=K.c;cx.lineWidth=2.4;cx.globalAlpha=.55;cx.beginPath();cx.moveTo(X(q),cy+2);cx.lineTo(X(q),y2);cx.stroke();
    cx.strokeStyle=K.b;cx.lineWidth=1;cx.globalAlpha=.8;cx.beginPath();cx.moveTo(X(q)+2,cy+2);cx.lineTo(X(q)+2,y2);cx.stroke();cx.globalAlpha=1;
    cx.fillStyle=K.c;for(var b2=0.25;b2<1;b2+=0.25){cx.beginPath();cx.arc(X(q)-1.5,cy+(y2-cy)*b2,1.3,0,7);cx.fill()}});
  // nozzle petals
  cx.strokeStyle=K.c;cx.lineWidth=1;for(i=1;i<5;i++){var py=cy+(Yb(sk(.95))-cy)*i/5;cx.beginPath();cx.moveTo(X(.95),py);cx.lineTo(X(1),cy+(Yb(ro(1))-cy)*i/5);cx.stroke()}
  // gearbox and fuel pipe under the compressor
  var gy=Yb(sk(.27))-3,gb=cx.createLinearGradient(0,gy,0,gy+R*0.15);gb.addColorStop(0,K.a);gb.addColorStop(.5,K.b);gb.addColorStop(1,K.c);
  cx.fillStyle=gb;cx.beginPath();if(cx.roundRect)cx.roundRect(X(.19),gy,X(.35)-X(.19),R*0.15,5);else cx.rect(X(.19),gy,X(.35)-X(.19),R*0.15);cx.fill();cx.strokeStyle=K.line;cx.lineWidth=1;cx.stroke();
  cx.strokeStyle=S.fuelOn?'#c2410c':K.c;cx.lineWidth=2.2;cx.beginPath();cx.moveTo(X(.35),gy+R*0.08);cx.bezierCurveTo(X(.42),gy+R*0.08,X(.45),Yb(sk(.5))+R*0.05,X(.515),Yb(sk(.515))+1);cx.stroke();
  /* ---- top half: cut open ---- */
  band(sk,ro,0,1,K.cut,K.line);                                  // casing wall (cut face)
  var gg=cx.createLinearGradient(X(0),0,X(1),0);gg.addColorStop(0,K.gas);gg.addColorStop(.5,K.gas);
  gg.addColorStop(.56,lit?'rgba(255,190,120,'+(.25+.3*hk)+')':K.gas);gg.addColorStop(.75,lit?'rgba(255,150,80,'+(.2+.35*hk)+')':K.gas);gg.addColorStop(1,S.ab?'rgba(255,140,60,.55)':lit?'rgba(255,170,110,'+(.1+.2*hk)+')':K.gas);
  band(ro,rh,0,1,gg,null);                                       // gas path
  band(rh,function(){return 0},0,.875,K.cutL,K.line);            // drum, spinner and exhaust cone
  // spinner shine
  var gsp=cx.createLinearGradient(X(0),Yt(.3),X(.1),cy);gsp.addColorStop(0,'rgba(255,255,255,.55)');gsp.addColorStop(1,'rgba(255,255,255,0)');band(rh,function(){return 0},0,.1,gsp,null);
  // shaft and bearings
  cx.fillStyle=K.shaft;cx.fillRect(X(.06),Yt(.065),X(.80)-X(.06),.065*R);
  [.07,.48,.79].forEach(function(q){cx.fillStyle=K.disk;cx.strokeStyle=K.line;cx.lineWidth=1;cx.beginPath();cx.arc(X(q),Yt(.11),.05*R,0,7);cx.fill();cx.stroke()});
  // compressor: 8 stages, each a rotor (turns) and a stator (fixed to the casing)
  for(i=0;i<8;i++){var fr=.115+i*.043,w=.016,fs=fr+.022;
    quad(fr-.002,fr+w+.002,.07,rh(fr),.07,rh(fr+w),K.disk);                      // disk
    var bt=ro(fr)-.012,bh=rh(fr)+.004,bt2=ro(fr+w)-.012,bh2=rh(fr+w)+.004;
    cx.beginPath();cx.moveTo(X(fr),Yt(bh));cx.lineTo(X(fr+.004),Yt(bt));cx.lineTo(X(fr+w),Yt(bt2));cx.lineTo(X(fr+w),Yt(bh2));cx.closePath();cx.fillStyle=K.blade;cx.fill();
    cx.save();cx.clip();for(var j=0;j<3;j++){var u=((angle*0.9+j/3+i*0.13)%1+1)%1;cx.fillStyle='rgba(255,255,255,'+(0.18+0.25*Math.min(1,S.n*1.4))+')';cx.fillRect(X(fr),Yt(bh+(bt-bh)*u)-1.5,X(fr+w)-X(fr),3)}cx.restore();
    cx.beginPath();cx.moveTo(X(fs),Yt(ro(fs)));cx.lineTo(X(fs+.011),Yt(ro(fs+.011)));cx.lineTo(X(fs+.009),Yt(rh(fs+.009)+.03));cx.lineTo(X(fs+.002),Yt(rh(fs)+.03));cx.closePath();cx.fillStyle=K.stat;cx.fill()}
  // combustor: liner (with air holes), fuel nozzle, igniter and the flame
  var lo=.60,hi=.84;
  cx.beginPath();cx.moveTo(X(.525),Yt(hi));cx.lineTo(X(.645),Yt(hi-.03));cx.quadraticCurveTo(X(.662),Yt((hi+lo)/2),X(.645),Yt(lo+.03));cx.lineTo(X(.525),Yt(lo));cx.quadraticCurveTo(X(.497),Yt((hi+lo)/2),X(.525),Yt(hi));cx.closePath();
  if(lit){var gf=cx.createLinearGradient(X(.52),0,X(.66),0);gf.addColorStop(0,'rgba(255,245,200,'+(.9*fl)+')');gf.addColorStop(.45,heat(S.t4*1.05));gf.addColorStop(1,heat(S.t4*0.9));cx.fillStyle=gf}else cx.fillStyle=K.cutL;
  cx.fill();cx.strokeStyle=K.line;cx.lineWidth=1.6;cx.stroke();
  if(lit){var fx=X(.535),fw=(X(.62)-X(.535))*(0.5+0.5*S.n)*fl,gfl=cx.createRadialGradient(fx,Yt((hi+lo)/2),1,fx,Yt((hi+lo)/2),fw);gfl.addColorStop(0,'rgba(255,255,240,.95)');gfl.addColorStop(.5,'rgba(255,210,90,.6)');gfl.addColorStop(1,'rgba(255,140,40,0)');
    cx.fillStyle=gfl;cx.beginPath();cx.ellipse(fx+fw*0.45,Yt((hi+lo)/2),fw*0.8,(hi-lo)*R*0.36,0,0,7);cx.fill()}
  cx.fillStyle=K.gas;[.56,.59,.62].forEach(function(q){[hi-.006-(q-.525)*.25,lo+.004].forEach(function(r){cx.beginPath();cx.arc(X(q),Yt(r),1.6,0,7);cx.fill()})});
  cx.strokeStyle=K.line;cx.lineWidth=2.2;cx.beginPath();cx.moveTo(X(.512),Yt(ro(.512)));cx.lineTo(X(.518),Yt((hi+lo)/2+.03));cx.stroke();
  cx.fillStyle=S.fuelOn?'#c2410c':K.line;cx.beginPath();cx.arc(X(.519),Yt((hi+lo)/2+.02),2.6,0,7);cx.fill();
  cx.lineWidth=1.6;cx.beginPath();cx.moveTo(X(.57),Yt(ro(.57)));cx.lineTo(X(.57),Yt(hi-.01));cx.stroke();
  if(S.starter&&S.fuelOn&&!lit&&Math.random()<0.5){cx.fillStyle='#fde047';cx.beginPath();cx.arc(X(.57),Yt(hi-.02),3.5,0,7);cx.fill()}
  // turbine: 2 stages (guide vanes + rotor), glowing with heat
  var hotB=lit?heat(S.t4*0.95):K.blade,hotV=lit?heat(S.t4):K.stat;
  [[.668,.684],[.708,.724]].forEach(function(st,k){var fv=st[0],fb=st[1];
    cx.beginPath();cx.moveTo(X(fv),Yt(ro(fv)));cx.lineTo(X(fv+.01),Yt(ro(fv+.01)));cx.lineTo(X(fv+.012),Yt(rh(fv+.012)));cx.lineTo(X(fv+.002),Yt(rh(fv)));cx.closePath();cx.fillStyle=hotV;cx.fill();
    var gd2=cx.createLinearGradient(X(fb),0,X(fb+.02),0);gd2.addColorStop(0,K.disk);gd2.addColorStop(.5,K.cutL);gd2.addColorStop(1,K.disk);quad(fb-.003,fb+.021,.07,rh(fb),.07,rh(fb+.018),gd2);
    cx.beginPath();cx.moveTo(X(fb),Yt(rh(fb)));cx.lineTo(X(fb),Yt(ro(fb)-.012));cx.lineTo(X(fb+.018),Yt(ro(fb+.018)-.012));cx.lineTo(X(fb+.018),Yt(rh(fb+.018)));cx.closePath();cx.fillStyle=hotB;cx.fill();
    cx.save();cx.clip();for(var j2=0;j2<3;j2++){var u2=((angle*0.9+j2/3+k*0.3)%1+1)%1;cx.fillStyle='rgba(255,255,255,'+(0.15+0.2*Math.min(1,S.n*1.4))+')';cx.fillRect(X(fb),Yt(rh(fb)+(ro(fb)-rh(fb))*u2)-1.5,X(fb+.018)-X(fb),3)}cx.restore()});
  // exhaust struts, afterburner spray ring and flame holders
  cx.fillStyle=K.stat;quad(.80,.812,ro(.80),rh(.80),ro(.812),rh(.812),K.stat);
  if(S.ab){var ga=cx.createLinearGradient(X(.88),0,X(1),0);ga.addColorStop(0,'rgba(255,250,210,'+(.85*fl)+')');ga.addColorStop(.6,'rgba(255,160,60,.8)');ga.addColorStop(1,'rgba(255,110,40,.75)');
    band(function(q){return ro(q)-.01},function(){return 0},.885,1,ga,null)}
  cx.strokeStyle=K.line;cx.lineWidth=1;cx.setLineDash([3,3]);cx.beginPath();cx.moveTo(X(.83),Yt(ro(.83)-.02));cx.lineTo(X(.95),Yt(ro(.95)-.02));cx.stroke();cx.setLineDash([]);
  cx.fillStyle=S.ab?'#fde68a':K.line;[.2,.42,.64].forEach(function(r){cx.beginPath();cx.arc(X(.872),Yt(r),1.8,0,7);cx.fill()});
  cx.strokeStyle=S.ab?'#fff7d6':K.line;cx.lineWidth=2.4;[.3,.56].forEach(function(r){cx.beginPath();cx.moveTo(X(.898),Yt(r+.07));cx.lineTo(X(.885),Yt(r));cx.lineTo(X(.898),Yt(r-.07));cx.stroke()});
  // inlet lip (rounded), drawn over both halves
  [-1,1].forEach(function(sg){var r=ro(0)+SK/2,y=cy-sg*r*R,gl=cx.createRadialGradient(X(.012)-2,y-2*sg,1,X(.012),y,SK*R);gl.addColorStop(0,K.b);gl.addColorStop(1,K.a);
    cx.fillStyle=gl;cx.beginPath();cx.ellipse(X(.012),y,L*0.016,SK*R*0.72,0,0,7);cx.fill();cx.strokeStyle=K.line;cx.lineWidth=1.2;cx.stroke()});
  // air (blue) and hot gas (orange) moving through the cut half
  var spd=(0.05+S.n*1.4)*dt;
  parts.forEach(function(p){p.x+=spd*(0.6+p.y*0.6)*(p.x>.5?1.6:1);if(p.x>1){p.x-=1;p.y=Math.random()}
    var q=p.x,inL=q>.515&&q<.655,r=rh(q)+(ro(q)-rh(q))*(0.12+0.76*p.y);if(inL&&r>lo&&r<hi)return;
    cx.fillStyle=q<.52||!lit?(dk?'rgba(170,220,240,.7)':'rgba(30,110,150,.6)'):'rgba(255,'+Math.round(200-90*hk)+',90,.8)';cx.fillRect(X(q),Yt(r),3.2,1.6)});
  // centre line, like on an engineering drawing
  cx.strokeStyle=K.line;cx.globalAlpha=.6;cx.lineWidth=1;cx.setLineDash([12,4,2,4]);cx.beginPath();cx.moveTo(X(0)-6,cy);cx.lineTo(X(1)+6,cy);cx.stroke();cx.setLineDash([]);cx.globalAlpha=1;
  // surge flash at the inlet
  if(flash>0){cx.fillStyle='rgba(255,200,80,'+flash+')';cx.beginPath();cx.ellipse(X(0),cy,R*0.5*(1+flash),R*1.1,0,0,7);cx.fill();flash=Math.max(0,flash-dt*2.5)}
  // labels with pointer lines into the cut half
  cx.font='600 '+fs2+'px Inter,system-ui,sans-serif';cx.textAlign='center';cx.textBaseline='middle';
  [[.035,T.inlet],[.29,T.comp],[.585,T.comb],[.71,T.turb],[.975,T.noz]].forEach(function(a,k){var x=X(a[0]),ly=LT+fs2*0.65+(narrow&&k%2?fs2+6:0),ty=Yt((rh(a[0])+ro(a[0]))/2);
    cx.strokeStyle=K.ink;cx.globalAlpha=.55;cx.lineWidth=1;cx.beginPath();cx.moveTo(x,ly+fs2*0.6);cx.lineTo(x,ty);cx.stroke();cx.globalAlpha=1;cx.fillStyle=K.ink;cx.beginPath();cx.arc(x,ty,2.2,0,7);cx.fill();
    var tw=cx.measureText(a[1]).width+10;cx.fillStyle=K.pill;cx.fillRect(x-tw/2,ly-fs2*0.65,tw,fs2*1.3);cx.fillStyle=K.ink;cx.fillText(a[1],Math.max(tw/2+2,x),ly)});
  cx.textBaseline='alphabetic';
}
/* ----- gauges ----- */
function gauge(id,frac,red,txt,sub){var el=$(id);if(!el)return;var a=Math.max(0,Math.min(1,frac));
  el.querySelector('.je-arc').setAttribute('stroke-dashoffset',(1-a)*94.25);el.classList.toggle('red',!!red);el.querySelector('b').textContent=txt;el.querySelector('small').textContent=sub}
function ui(){
  var rpm=Math.round(S.n*M.NMAX_RPM/10)*10;
  gauge('jgN',S.n/1.08,S.n>1.04,fmt(S.n*100,1)+' %',rpm.toLocaleString('ru-RU')+' '+T.rpm);
  gauge('jgT',(S.t4-288)/(1400-288),S.t4>M.T_LIMIT,Math.round(S.t4)+' K',Math.round(S.t4-273)+' °C');
  gauge('jgF',S.thrust/(13*1.5),false,fmt(S.thrust,1)+' kN',Math.round(S.thrust*102)+' kgf');
  gauge('jgW',(S.ff||0)/0.95,false,Math.round((S.ff||0)*3600)+' kg/h',fmt((S.ff||0)*3600/0.8,0)+' L/h');
  gauge('jgK',S.fuel/M.TANK,S.fuel<40,Math.round(S.fuel)+' kg',Math.round(S.fuel/0.8)+' L');
  var sfc=S.thrust>0.3?(S.ff*3600)/S.thrust:0;gauge('jgS',sfc/400,false,sfc?Math.round(sfc)+'':'—','kg / kN·h');
  $('jeMsg').textContent=T[S.msg]||'';$('jeMsg').className='je-msg'+(/surge|hot|burnt|hung|abort|empty/.test(S.msg)?' bad':S.msg==='m_ab'?' ab':'');
  lamp('jlS',S.starter);lamp('jlI',S.fuelOn&&!S.lit&&S.n>=0.12);lamp('jlR',S.lit);lamp('jlA',S.ab);lamp('jlH',S.t4>M.T_LIMIT);lamp('jlU',S.surge>0);lamp('jlF',S.fuel<40);
  $('jeStart').disabled=$('jeStart2').disabled=S.lit||S.starter||S.burnt||S.fuel<=0;$('jeStop').disabled=$('jeStop2').disabled=!S.fuelOn&&!S.lit;
  $('jeMN').textContent=(S.n*100).toFixed(0);$('jeMF').textContent=fmt(S.thrust,1);
  $('jePlaV').textContent=Math.round(C.pla*100)+'%';
}
document.querySelectorAll('.je-dial').forEach(function(d){d.outerHTML='<svg viewBox="0 0 80 50" aria-hidden="true"><path d="M10 45 A30 30 0 1 1 70 45" class="je-bg"/><path d="M10 45 A30 30 0 1 1 70 45" class="je-arc" stroke-dasharray="94.25" stroke-dashoffset="94.25"/></svg>'});
function lamp(id,on){var el=$(id);if(el)el.classList.toggle('on',!!on)}
/* ----- 30-second chart ----- */
function chart(){
  var W=ch.clientWidth,H=ch.clientHeight,dk=dark();chx.clearRect(0,0,W,H);
  chx.strokeStyle=dk?'#22373f':'#d7e3e7';chx.lineWidth=1;for(var g=1;g<4;g++){chx.beginPath();chx.moveTo(0,H*g/4);chx.lineTo(W,H*g/4);chx.stroke()}
  var lines=[['n',1.08,dk?'#2a9bbb':'#0b5f78'],['t',1400,dk?'#e0606a':'#a3202c'],['f',19.5,'#d97706']];
  lines.forEach(function(l){chx.strokeStyle=l[2];chx.lineWidth=2;chx.beginPath();HIST.forEach(function(p,i){var x=W*(1-(S.time-p.tt)/30),y=H-H*Math.min(1,p[l[0]]/l[1]);i?chx.lineTo(x,y):chx.moveTo(x,y)});chx.stroke()});
}
/* ----- sound (Web Audio), only after the visitor switches it on ----- */
function sound(on){
  if(!on){if(AUDIO){AUDIO.ctx.close();AUDIO=null}return}
  var A=window.AudioContext||window.webkitAudioContext;if(!A)return;var ctx=new A();
  var buf=ctx.createBuffer(1,ctx.sampleRate*2,ctx.sampleRate),d=buf.getChannelData(0);for(var i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  function noise(){var s=ctx.createBufferSource();s.buffer=buf;s.loop=true;s.start();return s}
  var roarF=ctx.createBiquadFilter();roarF.type='bandpass';roarF.Q.value=0.7;var roar=ctx.createGain();roar.gain.value=0;noise().connect(roarF);roarF.connect(roar);
  var abF=ctx.createBiquadFilter();abF.type='lowpass';abF.frequency.value=160;var abG=ctx.createGain();abG.gain.value=0;noise().connect(abF);abF.connect(abG);
  var osc=ctx.createOscillator();osc.type='sawtooth';var wF=ctx.createBiquadFilter();wF.type='lowpass';wF.frequency.value=2500;var whine=ctx.createGain();whine.gain.value=0;osc.connect(wF);wF.connect(whine);osc.start();
  var master=ctx.createGain();master.gain.value=0.5;[roar,abG,whine].forEach(function(g){g.connect(master)});master.connect(ctx.destination);
  AUDIO={ctx:ctx,roar:roar,roarF:roarF,ab:abG,osc:osc,whine:whine,master:master,noise:noise};
}
function soundTick(){if(!AUDIO)return;var t=AUDIO.ctx.currentTime,k=0.08;
  AUDIO.roar.gain.setTargetAtTime((S.lit?0.04+S.thrust/30:0)+S.n*0.03,t,k);AUDIO.roarF.frequency.setTargetAtTime(200+1400*S.n,t,k);
  AUDIO.whine.gain.setTargetAtTime(S.n>0.01?0.012+0.03*S.n:0,t,k);AUDIO.osc.frequency.setTargetAtTime(120+3800*S.n,t,k);AUDIO.ab.gain.setTargetAtTime(S.ab?0.6:0,t,0.15)}
function bang(){if(!AUDIO)return;var c=AUDIO.ctx,s=AUDIO.noise(),f=c.createBiquadFilter(),g=c.createGain();f.type='lowpass';f.frequency.value=900;g.gain.setValueAtTime(1.2,c.currentTime);g.gain.exponentialRampToValueAtTime(0.001,c.currentTime+0.5);s.connect(f);f.connect(g);g.connect(AUDIO.master);s.stop(c.currentTime+0.6)}
/* ----- main loop: physics in 2 ms steps ----- */
function advance(sec){var ev=[];while(sec>0){var h=Math.min(0.002,sec);ev=ev.concat(M.step(S,C,h));sec-=h;if(typeof misHold==='function')misHold(h);
  if(!HIST.length||S.time-HIST[HIST.length-1].tt>0.1)HIST.push({tt:S.time,n:S.n,t:S.t4,f:S.thrust})}
  while(HIST.length&&S.time-HIST[0].tt>30)HIST.shift();
  ev.forEach(function(e){if(e==='surge'){flash=1;bang()}});return ev}
function frame(ts){var dt=last?Math.min(0.05,(ts-last)/1000):0.016;last=ts;
  if(keyUp)setPla(C.pla+dt*0.6);if(keyDown)setPla(C.pla-dt*0.6);
  var ev=advance(dt);misTick(ev);draw(dt);ui();chart();soundTick();requestAnimationFrame(frame)}
/* ----- controls ----- */
function setPla(v){C.pla=Math.max(0,Math.min(1,v));$('jePla').value=Math.round(C.pla*100)}
$('jePla').addEventListener('input',function(){C.pla=this.value/100});
$('jeStart').onclick=function(){M.start(S)};$('jeStop').onclick=function(){M.stop(S)};$('jeStart2').onclick=function(){$('jeStart').click()};$('jeStop2').onclick=function(){$('jeStop').click()};
$('jeReset').onclick=function(){misEnd();S=M.fresh();HIST=[];setPla(0);C.abReq=false;$('jeAb').checked=false};
$('jeAb').onchange=function(){C.abReq=this.checked};
document.querySelectorAll('input[name=jeMode]').forEach(function(r){r.onchange=function(){C.mode=this.value}});
$('jeCut').addEventListener('input',function(){C.cutout=this.value/100;$('jeCutV').textContent=this.value+'%'});
$('jeSnd').onchange=function(){sound(this.checked)};
document.addEventListener('keydown',function(e){if(/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName)&&e.target.type!=='range')return;if(e.ctrlKey||e.metaKey||e.altKey)return;
  if(e.key==='ArrowUp'){keyUp=true;e.preventDefault()}else if(e.key==='ArrowDown'){keyDown=true;e.preventDefault()}else if(e.key==='s'||e.key==='S')M.start(S);else if(e.key==='x'||e.key==='X')M.stop(S)});
window.addEventListener('blur',function(){keyUp=keyDown=false});
document.addEventListener('keyup',function(e){if(e.key==='ArrowUp')keyUp=false;if(e.key==='ArrowDown')keyDown=false});
// experiments: put the engine in the right state
function setMode(m){C.mode=m;document.querySelector('input[name=jeMode][value='+m+']').checked=true}
function setCut(v){C.cutout=v/100;$('jeCut').value=v;$('jeCutV').textContent=v+'%'}
function toIdle(){S=M.fresh();HIST=[];M.start(S);var k=0;while(k++<400&&!(S.lit&&Math.abs(S.n-M.N_IDLE)<0.01&&!S.starter))advance(0.05)}
var SETUP={1:function(){S=M.fresh();HIST=[];setMode('fadec');setCut(45);setPla(0)},2:function(){S=M.fresh();HIST=[];setMode('mech');setCut(30);setPla(0)},
  3:function(){setMode('mech');setCut(45);setPla(0);toIdle()},4:function(){setMode('fadec');setCut(45);setPla(0);toIdle();setPla(1);advance(8)},5:function(){setMode('fadec');setCut(45);setPla(0);toIdle()}};
document.querySelectorAll('[data-exp]').forEach(function(b){b.onclick=function(){misEnd();C.abReq=false;$('jeAb').checked=false;SETUP[b.dataset.exp]();document.getElementById('jeTop').scrollIntoView({behavior:'smooth',block:'start'})}});
/* ----- missions: timed challenges with a leaderboard (portal/sql/41-lab.sql) ----- */
var MIS={id:null,run:false,t0:0,k:0,hold:0,token:null,ms:0},TGT=[4,10,6,12,3],PER='week';
function rpc(n,b){return fetch(D.sb[0]+'/rest/v1/rpc/'+n,{method:'POST',headers:{'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]},body:JSON.stringify(b||{})})
  .then(function(r){return r.text().then(function(x){var j=null;try{j=x?JSON.parse(x):null}catch(_){}if(!r.ok)throw new Error((j&&j.message)||'err');return j})})}
function E(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function lockCtl(on){document.querySelectorAll('input[name=jeMode],#jeCut,#jeAb').forEach(function(x){x.disabled=on});document.querySelectorAll('[data-exp]').forEach(function(x){x.disabled=on})}
function misPick(id){misEnd();MIS.id=id;MIS.nr=(MIS.nr||0)+1;document.querySelectorAll('[data-mis]').forEach(function(b){var on=b.dataset.mis===id;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
  $('jeMrun').hidden=false;$('jeMres').textContent='';$('jeMres').className='je-mres';$('jeMsave').hidden=true;$('jeMgo').textContent='▶ '+T.go;$('jeMt').textContent='0.0 s';$('jeMbar').style.width='0';
  $('jeMg').textContent=id==='jet-ramp'?T.m_goal:T.m_target.replace('{k}',1).replace('{f}',TGT[0]);board()}
function misBegin(){
  if(!MIS.id)return;var mech=MIS.id!=='jet-targets';C.abReq=false;$('jeAb').checked=false;setMode(mech?'mech':'fadec');setCut(45);setPla(0);toIdle();
  MIS.run=true;MIS.k=0;MIS.hold=0;MIS.t0=S.time;MIS.sg=S.surges;MIS.token=null;MIS.ms=0;lockCtl(true);
  $('jeMgo').hidden=true;$('jeMquit').hidden=false;$('jeMsave').hidden=true;$('jeMres').textContent=T.m_ready;$('jeMres').className='je-mres';
  // a slow connection: the ticket may come after the finish (then the save form opens late) or after another mission began (then it is ignored)
  var nr=MIS.nr=(MIS.nr||0)+1;rpc('lab_start',{p_mission:MIS.id}).then(function(t){if(MIS.nr!==nr)return;MIS.token=t;if(MIS.ms)$('jeMsave').hidden=!t}).catch(function(){});
  document.getElementById('jeTop').scrollIntoView({behavior:'smooth',block:'start'})}
function misEnd(){if(!MIS.id)return;MIS.run=false;lockCtl(false);$('jeMgo').hidden=false;$('jeMquit').hidden=true}
function misTick(ev){
  if(!MIS.run)return;var t=S.time-MIS.t0;$('jeMt').textContent=fmt(t,1)+' s';
  if(MIS.id!=='jet-targets'&&S.surges>MIS.sg){misEnd();$('jeMres').textContent=T.m_lose;$('jeMres').className='je-mres bad';$('jeMgo').textContent='↺ '+T.again;return}
  if(MIS.id==='jet-ramp'){$('jeMbar').style.width=Math.max(0,Math.min(100,(S.n-0.52)/(0.98-0.52)*100))+'%';if(S.n>=0.98)return misWin(t)}
  else if(MIS.run)$('jeMbar').style.width=((MIS.k+Math.min(1,MIS.hold/2))/TGT.length*100)+'%'}
function misHold(dt){if(!MIS.run||MIS.id==='jet-ramp')return;var F=TGT[MIS.k];
  if(Math.abs(S.thrust-F)<=0.4)MIS.hold+=dt;else MIS.hold=0;
  if(MIS.hold>=2){MIS.k++;MIS.hold=0;if(MIS.k>=TGT.length)return misWin(S.time-MIS.t0);$('jeMg').textContent=T.m_target.replace('{k}',MIS.k+1).replace('{f}',TGT[MIS.k])}}
function misWin(t){misEnd();MIS.ms=Math.round(t*1000);$('jeMbar').style.width='100%';$('jeMres').textContent=T.m_win.replace('{s}',fmt(t,2));$('jeMres').className='je-mres ok';
  $('jeMgo').textContent='↺ '+T.again;var me={};try{me=JSON.parse(localStorage.getItem('lab-me')||'{}')}catch(_){}$('jeMn').value=me.n||'';$('jeMc').value=me.c||'guest';$('jeMsave').hidden=!MIS.token}
$('jeMsave').onsubmit=function(e){e.preventDefault();var n=$('jeMn').value.trim(),c=$('jeMc').value,b=this.querySelector('button');
  if(n.length<2){$('jeMres').textContent=T.s_name;$('jeMres').className='je-mres bad';return}
  b.disabled=true;try{localStorage.setItem('lab-me',JSON.stringify({n:n,c:c}))}catch(_){}
  rpc('lab_add_score',{p_token:MIS.token,p_name:n,p_cls:c,p_ms:MIS.ms,p_lang:D.lang}).then(function(place){$('jeMres').textContent=T.saved.replace('{n}',place);$('jeMres').className='je-mres ok';$('jeMsave').hidden=true;MIS.token=null;PER='week';board()})
  .catch(function(){$('jeMres').textContent=T.s_err;$('jeMres').className='je-mres bad'}).then(function(){b.disabled=false})};
function board(){var box=$('jeBl');if(!MIS.id)return;box.innerHTML='<li class="je-bm">…</li>';
  document.querySelectorAll('[data-per]').forEach(function(b){b.classList.toggle('on',b.dataset.per===PER)});
  rpc('lab_top',{p_mission:MIS.id,p_period:PER}).then(function(L){L=(L||[]).slice(0,10);
    box.innerHTML=L.length?L.map(function(r,k){return'<li><span class="je-br">'+(k<3?['🥇','🥈','🥉'][k]:(k+1))+'</span><b>'+E(r.name)+'</b><small>'+(r.cls==='guest'?'':E(r.cls))+'</small><em>'+fmt(r.ms/1000,2)+' s</em></li>'}).join(''):'<li class="je-bm">'+E(T.nobody)+'</li>'})
  .catch(function(){box.innerHTML='<li class="je-bm">'+E(T.offline_b)+'</li>'})}
document.querySelectorAll('[data-mis]').forEach(function(b){b.onclick=function(){misPick(b.dataset.mis)}});
document.querySelectorAll('[data-per]').forEach(function(b){b.onclick=function(){PER=b.dataset.per;board()}});
$('jeMgo').onclick=misBegin;$('jeMquit').onclick=function(){misEnd();$('jeMres').textContent='';$('jeMgo').textContent='▶ '+T.go};
window.JETSIM={state:function(){return S},ctrl:C,advance:advance,start:function(){return M.start(S)},setPla:setPla,mission:function(){return MIS}};
ui();requestAnimationFrame(frame);
})();
"""


def _gauge(gid, label):
    # the dial itself is added by the script (the site build would turn a repeated inline SVG into a shared icon)
    return f'<div class="je-g" id="{gid}"><span class="je-dial"></span><span class="je-gl">{label}</span><b>—</b><small></small></div>'


MISSIONS = [("jet-ramp", "ms1", "🏁", 5), ("jet-targets", "ms2", "🎯", 20), ("jet-targets2", "ms3", "🔥", 21)]
CLASSES = [f"{g}-{l}" for g in range(5, 12) for l in "ABCD"]


def missions_html(t):
    cards = "".join(f'<button type="button" class="je-mc" data-mis="{mid}" aria-pressed="false"><span class="je-mi">{ic}</span><b>{t[k]}</b><small>{t[k + "p"]}</small>'
                    f'<em>{t["mbest"].format(s=best)}</em></button>' for mid, k, ic, best in MISSIONS)
    opts = f'<option value="guest">{t["guest"]}</option>' + "".join(f'<option>{c}</option>' for c in CLASSES)
    return (f'<section class="je-sec je-missions" id="jeMis"><h2>🏆 {t["mis_h"]}</h2><p>{t["mis_p"]}</p><div class="je-mcs">{cards}</div>'
            f'<div class="je-mrun" id="jeMrun" hidden><div class="je-mhud"><span class="je-mtime"><small>{t["m_time"]}</small><b id="jeMt">0.0 s</b></span>'
            f'<span class="je-mgoal" id="jeMg"></span><div class="je-mbar"><i id="jeMbar"></i></div>'
            f'<button class="btn p" type="button" id="jeMgo">▶ {t["go"]}</button><button class="btn s" type="button" id="jeMquit" hidden>✕ {t["quit"]}</button></div>'
            f'<p class="je-mres" id="jeMres" role="status" aria-live="polite"></p>'
            f'<form class="je-msave" id="jeMsave" hidden><label><span>{t["your_name"]}</span><input id="jeMn" maxlength="40" autocomplete="name"></label>'
            f'<label><span>{t["your_cls"]}</span><select id="jeMc">{opts}</select></label><button class="btn p" type="submit">💾 {t["save"]}</button></form>'
            f'<div class="je-board"><div class="je-bh"><b>🏆 {t["board"]}</b><span class="je-bt" role="tablist"><button type="button" class="on" data-per="week">{t["week"]}</button><button type="button" data-per="all">{t["all"]}</button></span></div>'
            f'<ol class="je-bl" id="jeBl"></ol></div></div></section>')


def body(i, lang, sb_url="", sb_key=""):
    t = {k: v[i] for k, v in T.items()}
    js_t = {k: t[k] for k in t if k.startswith("m_") or k in ("inlet", "comp", "comb", "turb", "noz", "rpm", "saved", "s_err", "s_name", "nobody", "offline_b", "go", "again", "quit")}
    lamps = "".join(f'<span class="je-lamp{c}" id="{lid}">{t[k]}</span>' for lid, k, c in
                    (("jlS", "l_start", ""), ("jlI", "l_ign", ""), ("jlR", "l_run", " ok"), ("jlA", "l_ab", " ab"), ("jlH", "l_hot", " bad"), ("jlU", "l_surge", " bad"), ("jlF", "l_fuel", " bad")))
    gauges = "".join(_gauge(g, t[k]) for g, k in (("jgN", "g_n"), ("jgT", "g_egt"), ("jgF", "g_thr"), ("jgW", "g_ff"), ("jgK", "g_fuel"), ("jgS", "g_sfc")))
    exps = "".join(f'<li class="je-exp"><div><h3>{t[f"e{n}h"]}</h3><p>{t[f"e{n}p"]}</p></div><button class="btn s" type="button" data-exp="{n}">🧪 {t["setup"]}</button></li>' for n in range(1, 6))
    how = "".join(f'<li><span class="je-hn">{n}</span><b>{t[f"how{n}"]}</b><p>{t[f"how{n}p"]}</p></li>' for n in range(1, 5))
    words = "".join(f'<li>{t[f"w{n}"]}</li>' for n in range(1, 6))
    data = json.dumps({"t": js_t, "lang": lang, "sb": [sb_url, sb_key]}, ensure_ascii=False, separators=(",", ":"))
    return (f'<p class="lead2">{t["lead"]}</p>'
            f'<div class="je" id="jeTop"><noscript><p>{t["nojs"]}</p></noscript>'
            f'<div class="je-stage"><canvas id="jeCv" class="je-cv" role="img" aria-label="{NAME[i]}"></canvas>'
            f'<p class="je-msg" id="jeMsg" role="status" aria-live="polite"></p><div class="je-lamps">{lamps}</div></div>'
            f'<div class="je-panel je-thrbox">'
            f'<label class="je-thr"><span>{t["throttle"]}: <b id="jePlaV">0%</b></span><input type="range" id="jePla" min="0" max="100" value="0" step="1" aria-label="{t["throttle"]}">'
            f'<span class="je-scale"><span>{t["idle"]}</span><span>{t["max"]}</span><span class="je-abz">{t["ab"]}</span></span></label>'
            # phones only: start / shut down and the main numbers next to the throttle (this bar is pinned to the bottom)
            f'<div class="je-cb"><button class="btn p" type="button" id="jeStart2">🔑 {t["start"]}</button><button class="btn s" type="button" id="jeStop2">⏹ {t["stop"]}</button>'
            f'<span class="je-cro" aria-hidden="true"><b id="jeMN">0</b>% N · <b id="jeMF">0.0</b> kN</span></div>'
            f'</div>'
            f'<div class="je-gauges">{gauges}</div>'
            f'<div class="je-panel">'
            f'<div class="je-btns"><button class="btn p" type="button" id="jeStart">🔑 {t["start"]}</button><button class="btn s" type="button" id="jeStop">⏹ {t["stop"]}</button>'
            f'<button class="btn s" type="button" id="jeReset">↺ {t["reset"]}</button><label class="je-snd"><input type="checkbox" id="jeSnd"> 🔊 {t["sound"]}</label></div>'
            f'<div class="je-opts"><fieldset><legend>{t["ctrl"]}</legend>'
            f'<label class="je-rad"><input type="radio" name="jeMode" value="fadec" checked><span><b>{t["fadec"]}</b><small>{t["fadec_p"]}</small></span></label>'
            f'<label class="je-rad"><input type="radio" name="jeMode" value="mech"><span><b>{t["mech"]}</b><small>{t["mech_p"]}</small></span></label></fieldset>'
            f'<div class="je-o2"><label class="je-chk"><input type="checkbox" id="jeAb"><span><b>🔥 {t["ab"]}</b><small>{t["ab_p"]}</small></span></label>'
            f'<label class="je-cut"><span><b>{t["cutout"]}: <span id="jeCutV">45%</span></b><small>{t["cutout_p"]}</small></span><input type="range" id="jeCut" min="25" max="60" value="45" aria-label="{t["cutout"]}"></label></div></div>'
            f'<p class="je-keys">⌨️ {t["keys"]}</p></div>'
            f'<div class="je-chartbox"><div class="je-ch-h"><b>📈 {t["chart"]}</b><span class="je-key n">{t["g_n"]}</span><span class="je-key t">{t["g_egt"]}</span><span class="je-key f">{t["g_thr"]}</span></div><canvas id="jeChart" class="je-chart" aria-hidden="true"></canvas></div>'
            f'</div>'
            f'{missions_html(t)}'
            f'<section class="je-sec"><h2>🧪 {t["exp_h"]}</h2><p>{t["exp_p"]}</p><ol class="je-exps">{exps}</ol></section>'
            f'<section class="je-sec"><h2>✈️ {t["how_h"]}</h2><ol class="je-how">{how}</ol><h3>📖 {t["words_h"]}</h3><ul class="je-words">{words}</ul><p class="je-note">ℹ️ {t["note"]}</p></section>'
            f'<script>var JETD={data};</script><script>{MODEL}</script><script>{APP}</script>')
