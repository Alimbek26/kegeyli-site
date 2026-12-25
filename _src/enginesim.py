# Piston engine simulator (lab/engine/, in the STEM lab), 4 languages, prefix es-.
# The physics and the sound are AngeTheGreat's engine-sim (MIT licence), compiled to WebAssembly: files/enginesim/
# (how it is built: _src/enginesim/README.md). The page only adds the controls, gauges and Web Audio playback.
# The engine runs in a Web Worker (files/enginesim/worker.js); it lowers the physics rate itself on slow devices.
import json

SUB = "lab/engine/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Porshenli dvigatel simulyatorı", "Piston engine simulator", "Porshenli dvigatel simulyatori", "Симулятор поршневого двигателя")
DESC = L("Haqıyqıy fizika hám dawıs: Subaru, V8, Ferrari V12 hám basqa dvigatellerdi iske túsir, gaz ber, berilisti almastır, dinamometrde quwatın ólshe.",
         "Real physics and real sound: start a Subaru, a V8, a Ferrari V12 and more, rev them, change gears and measure the power on a dyno.",
         "Haqiqiy fizika va ovoz: Subaru, V8, Ferrari V12 va boshqa dvigatellarni ishga tushir, gaz ber, uzatmani almashtir, dinamometrda quvvatini o‘lcha.",
         "Настоящая физика и звук: заведи Subaru, V8, Ferrari V12 и другие моторы, газуй, переключай передачи и измеряй мощность на стенде.")

T = {
 "lead": L("Bul — haqıyqıy porshenli dvigateldiń fizikalıq modeli: hár bir cilindrde hawa hám janılǵı qalay janatuǵını esaplanadı, dawıs ta sol esaplawdan payda boladı. Dvigateldi tańla, «Iske túsiriw»di bas hám gaz ber.",
           "This is a physical model of a real piston engine: it calculates how air and fuel burn in every cylinder, and the sound comes out of that calculation too. Pick an engine, press “Start” and give it throttle.",
           "Bu — haqiqiy porshenli dvigatelning fizik modeli: har bir silindrda havo va yoqilg‘i qanday yonishi hisoblanadi, ovoz ham shu hisobdan chiqadi. Dvigatelni tanla, «Ishga tushirish»ni bos va gaz ber.",
           "Это физическая модель настоящего поршневого двигателя: считается, как сгорают воздух и топливо в каждом цилиндре, и звук рождается из этого же расчёта. Выбери мотор, нажми «Запуск» и дай газу."),
 "engine": L("Dvigatel", "Engine", "Dvigatel", "Двигатель"),
 "start": L("Iske túsiriw", "Start", "Ishga tushirish", "Запуск"),
 "off": L("Óshiriw", "Turn off", "O‘chirish", "Заглушить"),
 "loading": L("Dvigatel programması júklenip atır (1,5 MB)…", "Loading the engine program (1.5 MB)…", "Dvigatel dasturi yuklanmoqda (1,5 MB)…", "Загружается программа двигателя (1,5 МБ)…"),
 "ready": L("Tayar. Dvigateldi tańla hám «Iske túsiriw»di bas.", "Ready. Pick an engine and press “Start”.", "Tayyor. Dvigatelni tanla va «Ishga tushirish»ni bos.", "Готово. Выбери двигатель и нажми «Запуск»."),
 "failed": L("Bul dvigateldi júklew múmkin bolmadı.", "This engine could not be loaded.", "Bu dvigatelni yuklab bo‘lmadi.", "Не удалось загрузить этот двигатель."),
 "nowasm": L("Bul brauzer WebAssembly-dı qollamaydı. Chrome, Edge, Firefox yamasa Safari-dıń jańa versiyasın paydalanıń.", "This browser does not support WebAssembly. Please use a recent Chrome, Edge, Firefox or Safari.", "Bu brauzer WebAssembly-ni qo‘llamaydi. Chrome, Edge, Firefox yoki Safari-ning yangi versiyasidan foydalaning.", "Этот браузер не поддерживает WebAssembly. Откройте страницу в свежем Chrome, Edge, Firefox или Safari."),
 "cyl": L("cilindr", "cylinders", "silindr", "цил."),
 "redline": L("qızıl sızıq", "redline", "qizil chiziq", "красная зона"),
 "view": L("Dvigateldiń kesimi: porshenler, shatunlar, tirsekli val hám klapanlar", "Engine cross-section: pistons, connecting rods, crankshaft and valves", "Dvigatel kesimi: porshenlar, shatunlar, tirsakli val va klapanlar", "Разрез двигателя: поршни, шатуны, коленвал и клапаны"),
 "view_h": L("Kesim: aldıńǵı cilindrler anıq, artqıları xira. Qızǵılt-sarı — janıw, kók — kiriwshi hawa.", "Cross-section: the front cylinders are bright, the ones behind are faded. Orange is burning gas, blue is fresh air.", "Kesim: oldingi silindrlar aniq, orqadagilari xira. To‘q sariq — yonish, ko‘k — kiruvchi havo.", "Разрез: передние цилиндры яркие, задние — бледные. Оранжевый — горение, синий — свежий воздух."),
 "throttle": L("Gaz (drossel)", "Throttle", "Gaz (drossel)", "Газ (дроссель)"),
 "rpm": L("ayn/min", "rpm", "ayl/min", "об/мин"),
 "speed": L("Tezlik", "Speed", "Tezlik", "Скорость"),
 "kmh": L("km/saat", "km/h", "km/soat", "км/ч"),
 "gear": L("Berilis", "Gear", "Uzatma", "Передача"),
 "neutral": L("N", "N", "N", "N"),
 "map": L("Kollektor basımı", "Manifold pressure", "Kollektor bosimi", "Давление во впуске"),
 "torque": L("Aylandırıw momenti", "Torque", "Aylantiruvchi moment", "Крутящий момент"),
 "power": L("Quwat", "Power", "Quvvat", "Мощность"),
 "hp": L("a.k.", "hp", "o.k.", "л.с."),
 "clutch": L("Ilinisiw", "Clutch", "Ilashish (mufta)", "Сцепление"),
 "quality": L("Esaplaw sapası", "Physics quality", "Hisoblash sifati", "Точность расчёта"),
 "gup": L("Berilis +", "Gear up", "Uzatma +", "Передача +"),
 "gdown": L("Berilis −", "Gear down", "Uzatma −", "Передача −"),
 "gn": L("Neytral", "Neutral", "Neytral", "Нейтраль"),
 "clhold": L("Ilinisiw pedalı", "Clutch pedal", "Ilashish pedali", "Педаль сцепления"),
 "dyno": L("Dinamometr: quwattı ólshew", "Dyno: measure power", "Dinamometr: quvvatni o‘lchash", "Стенд: замерить мощность"),
 "hold": L("Usı aynalıwda uslap turıw", "Hold this rpm", "Shu aylanishda ushlab turish", "Держать эти обороты"),
 "volume": L("Dawıs", "Volume", "Ovoz", "Громкость"),
 "keys": L("Klaviatura: Q W E R — gaz (1% · 10% · 20% · 100%), S — starter, A — ot alıw, ↑ ↓ — berilis, Shift — ilinisiw, D — dinamometr, H — uslap turıw, F — haydaw rejimi",
           "Keyboard: Q W E R — throttle (1% · 10% · 20% · 100%), S — starter, A — ignition, ↑ ↓ — gears, Shift — clutch, D — dyno, H — hold, F — driving mode",
           "Klaviatura: Q W E R — gaz (1% · 10% · 20% · 100%), S — starter, A — o‘t oldirish, ↑ ↓ — uzatma, Shift — ilashish, D — dinamometr, H — ushlab turish, F — haydash rejimi",
           "Клавиши: Q W E R — газ (1% · 10% · 20% · 100%), S — стартер, A — зажигание, ↑ ↓ — передачи, Shift — сцепление, D — стенд, H — удержание, F — режим вождения"),
 "slow": L("Bul qurılma áste: dawıs anıq bolıwı ushın esaplaw sapası avtomat túrde azaytıldı.", "This device is slow, so the physics quality was lowered automatically to keep the sound smooth.", "Bu qurilma sekin: ovoz uzilmasligi uchun hisoblash sifati avtomatik kamaytirildi.", "Устройство медленное: точность расчёта снижена автоматически, чтобы звук не прерывался."),
 "stalled": L("Dvigatel óship qaldı! Qaytadan «Iske túsiriw»di basıń. Berilisti ilinisiwdi basıp turıp qosıń.", "The engine stalled! Press “Start” again. Hold the clutch when you put it in gear.", "Dvigatel o‘chib qoldi! Qaytadan «Ishga tushirish»ni bosing. Uzatmani ilashishni bosib turib qo‘shing.", "Двигатель заглох! Нажмите «Запуск» ещё раз. Включайте передачу с выжатым сцеплением."),
 "restart": L("Dvigatel programması juwap bermedi — qaytadan iske túsirilip atır…", "The engine program stopped answering — restarting it…", "Dvigatel dasturi javob bermadi — qayta ishga tushirilmoqda…", "Программа двигателя перестала отвечать — перезапускаем…"),
 "crash": L("Dvigatel programmasında qátelik boldı. Betti qayta júkleń.", "The engine program hit an error. Please reload the page.", "Dvigatel dasturida xatolik yuz berdi. Sahifani qayta yuklang.", "В программе двигателя произошла ошибка. Перезагрузите страницу."),
 "tap": L("Dawıstı esitiw ushın betti bir ret basıń.", "Tap the page once to hear the sound.", "Ovozni eshitish uchun sahifani bir marta bosing.", "Нажмите на страницу, чтобы включить звук."),
 "m_h": L("Dvigatel ólshewleri", "Engine measurements", "Dvigatel o‘lchovlari", "Измерения двигателя"),
 "m_p": L("Bul grafikler 1-cilindrden hár bir fizikalıq qádemde alınadı — haqıyqıy laboratoriyadaǵı oscillograf sıyaqlı.", "These charts are taken from cylinder 1 at every physics step — like an oscilloscope in a real engine lab.", "Bu grafiklar 1-silindrdan har bir fizik qadamda olinadi — haqiqiy laboratoriyadagi ossillograf kabi.", "Эти графики снимаются с 1-го цилиндра на каждом шаге расчёта — как осциллограф в настоящей лаборатории."),
 "pv_h": L("Basım — kólem (P–V) diagramması", "Pressure–volume (P–V) diagram", "Bosim — hajm (P–V) diagrammasi", "Диаграмма давление — объём (P–V)"),
 "pv_p": L("Hár ciklde bir tuyıq sızıq. Onıń ishki maydanı — bir ciklde islengen jumıs: maydan qanshama úlken bolsa, dvigatel sonshama kúshli.", "One closed loop per cycle. The area inside is the work done in one cycle: the bigger the loop, the stronger the engine.", "Har siklda bitta yopiq chiziq. Ichki maydoni — bir siklda bajarilgan ish: maydon qancha katta bo‘lsa, dvigatel shuncha kuchli.", "Одна замкнутая петля за цикл. Её площадь — работа за цикл: чем больше петля, тем сильнее двигатель."),
 "pa_h": L("Cilindrdegi basım hám klapanlar (720°)", "Cylinder pressure and valves (720°)", "Silindrdagi bosim va klapanlar (720°)", "Давление в цилиндре и клапаны (720°)"),
 "pa_p": L("Bir tolıq cikl = tirsekli valdıń 2 aylanıwı. Basım janıwdan keyin eń joqarı boladı; kók — kirgiziw, qızǵılt-sarı — shıǵarıw klapanı.", "One full cycle = 2 turns of the crankshaft. Pressure peaks just after the spark; blue is the intake valve, orange the exhaust valve.", "Bitta to‘liq sikl = tirsakli valning 2 aylanishi. Bosim uchqundan keyin eng yuqori bo‘ladi; ko‘k — kiritish, to‘q sariq — chiqarish klapani.", "Полный цикл = 2 оборота коленвала. Давление максимально сразу после искры; синий — впускной клапан, оранжевый — выпускной."),
 "fl_h": L("Hawa aǵımı", "Gas flow", "Havo oqimi", "Поток газа"),
 "fl_p": L("Kók — cilindrge kiretuǵın hawa, qızǵılt-sarı — shıǵatuǵın gaz. Qadamlar dawıstıń payda bolıwına sebep boladı.", "Blue is air going into the cylinder, orange is gas going out. These pulses are what you hear.", "Ko‘k — silindrga kiradigan havo, to‘q sariq — chiqadigan gaz. Shu zarbalar ovozni hosil qiladi.", "Синий — воздух в цилиндр, оранжевый — газ из него. Эти импульсы вы и слышите."),
 "dy_h": L("Quwat hám moment iymekligi (dinamometr)", "Power and torque curves (dyno)", "Quvvat va moment egri chizig‘i (dinamometr)", "Кривые мощности и момента (стенд)"),
 "dy_p": L("Gazdı tolıq beriń (R-dı basıp turıń) hám «Dinamometr»di basıń: dvigatel qızıl sızıqqa shekem aynaladı hám iymeklik sızıladı.", "Give full throttle (hold R) and press “Dyno”: the engine is swept up to the redline and the curves are drawn.", "Gazni to‘liq bering (R ni bosib turing) va «Dinamometr»ni bosing: dvigatel qizil chiziqqacha aylantiriladi va egri chiziqlar chiziladi.", "Дайте полный газ (держите R) и нажмите «Стенд»: двигатель раскрутится до красной зоны, и кривые построятся."),
 "dy_clear": L("Tazalaw", "Clear", "Tozalash", "Очистить"),
 "peak": L("eń joqarı", "peak", "eng yuqori", "пик"),
 "fo_h": L("Ot alıw tártibi", "Firing order", "O‘t olish tartibi", "Порядок работы"),
 "fo_p": L("Cilindrler qaysı izbe-izlikte janadı. Bul tártip dvigateldiń dawısın anıqlaydı.", "The order in which the cylinders fire. It shapes the sound of the engine.", "Silindrlar qaysi ketma-ketlikda yonadi. Bu tartib dvigatel ovozini belgilaydi.", "В каком порядке вспыхивают цилиндры. Он определяет звук двигателя."),
 "ct_h": L("Cilindrlerdegi gaz temperaturası", "Gas temperature in each cylinder", "Silindrlardagi gaz harorati", "Температура газа в цилиндрах"),
 "mx_h": L("Janılǵı hám ot alıw", "Fuel and ignition", "Yoqilg‘i va o‘t oldirish", "Топливо и зажигание"),
 "afr": L("Hawa : janılǵı", "Air : fuel", "Havo : yoqilg‘i", "Воздух : топливо"),
 "afr_p": L("ideal 14,7 : 1", "ideal 14.7 : 1", "ideal 14,7 : 1", "идеал 14,7 : 1"),
 "o2": L("Shıǵarıwdaǵı O₂", "Exhaust O₂", "Chiqindidagi O₂", "O₂ в выхлопе"),
 "adv": L("Ot alıw aldınlıwı", "Ignition advance", "O‘t oldirish oldinlashi", "Опережение зажигания"),
 "fuel": L("Janılǵı sarpı", "Fuel used", "Yoqilg‘i sarfi", "Расход топлива"),
 "fuelrate": L("Házirgi sarp", "Fuel flow now", "Hozirgi sarf", "Расход сейчас"),
 "lh": L("l/saat", "L/h", "l/soat", "л/ч"),
 "reset": L("Nolge", "Reset", "Nolga", "Сброс"),
 "cyl1": L("1-cilindr", "cylinder 1", "1-silindr", "1-й цилиндр"),
 "strokes4": L("Sorıw|Qısıw|Jumıs|Shıǵarıw", "Intake|Compression|Power|Exhaust", "So‘rish|Siqish|Ish|Chiqarish", "Впуск|Сжатие|Рабочий|Выпуск"),
 "wait": L("Dvigateldi iske túsiriń…", "Start the engine…", "Dvigatelni ishga tushiring…", "Запустите двигатель…"),
 "how_h": L("Tórt taktlı dvigatel qalay isleydi?", "How does a four-stroke engine work?", "To‘rt taktli dvigatel qanday ishlaydi?", "Как работает четырёхтактный двигатель?"),
 "s1": L("Sorıw", "Intake", "So‘rish", "Впуск"),
 "s1p": L("Porshen tómenge túsedi, kirgiziw klapanı ashıq: cilindrge hawa menen janılǵı aralaspası kiredi.", "The piston moves down with the intake valve open: air and fuel are drawn into the cylinder.", "Porshen pastga tushadi, kiritish klapani ochiq: silindrga havo va yoqilg‘i aralashmasi kiradi.", "Поршень идёт вниз, впускной клапан открыт: в цилиндр входит смесь воздуха и топлива."),
 "s2": L("Qısıw", "Compression", "Siqish", "Сжатие"),
 "s2p": L("Eki klapan da jabıq, porshen joqarıǵa kóterilip aralaspanı 9–12 ese qısadı.", "Both valves close and the piston moves up, squeezing the mixture 9–12 times.", "Ikkala klapan yopiq, porshen yuqoriga ko‘tarilib aralashmani 9–12 marta siqadi.", "Оба клапана закрыты, поршень идёт вверх и сжимает смесь в 9–12 раз."),
 "s3": L("Jumıs júrisi", "Power", "Ish yo‘li", "Рабочий ход"),
 "s3p": L("Sham ushqın beredi, aralaspa janadı, ıssı gaz porshendi kúsh penen tómenge iyteredi — dvigatel tek usı taktta jumıs isleydi.", "The spark plug fires, the mixture burns and hot gas pushes the piston down hard — the only stroke that makes power.", "Sham uchqun beradi, aralashma yonadi, issiq gaz porshenni kuch bilan pastga itaradi — dvigatel faqat shu taktda ish bajaradi.", "Свеча даёт искру, смесь сгорает, горячий газ с силой толкает поршень вниз — только этот такт даёт работу."),
 "s4": L("Shıǵarıw", "Exhaust", "Chiqarish", "Выпуск"),
 "s4p": L("Shıǵarıw klapanı ashıladı, porshen joqarıǵa kóterilip janǵan gazdı shıǵaradı. Keyin hámmesi qaytalanadı.", "The exhaust valve opens and the piston pushes the burnt gas out. Then it all starts again.", "Chiqarish klapani ochiladi, porshen yuqoriga ko‘tarilib yongan gazni chiqaradi. Keyin hammasi takrorlanadi.", "Открывается выпускной клапан, поршень выталкивает отработавший газ. И всё повторяется."),
 "try_h": L("Sınap kóriń", "Try this", "Sinab ko‘ring", "Попробуйте"),
 "try": [
   L("Bos júriste (gazsız) aynalıwdı jazıp alıń, keyin gazdı bir zamatta 100% ǵa jetkizip qoyıp jiberiń. Dawıs qalay ózgeredi?", "Note the idle rpm, then press the throttle to 100% for a moment and let go. How does the sound change?", "Salt yurishdagi aylanishni yozib oling, keyin gazni bir zumga 100% ga yetkazib qo‘yib yuboring. Ovoz qanday o‘zgaradi?", "Запишите обороты холостого хода, затем на миг дайте 100% газа и отпустите. Как меняется звук?"),
   L("Gaz basılǵanda kollektor basımına qarań: nege ol 100 kPa (atmosfera) ǵa jaqınlasadı, al gaz jabılǵanda túsedi?", "Watch the manifold pressure: why does it rise towards 100 kPa (the air outside) with full throttle and fall when you let go?", "Gaz bosilganda kollektor bosimiga qarang: nega u 100 kPa (atmosfera) ga yaqinlashadi, gaz yopilganda esa tushadi?", "Следите за давлением во впуске: почему при полном газе оно растёт к 100 кПа (атмосфера), а при сбросе падает?"),
   L("«Dinamometr»di basıń: ol dvigateldi qızıl sızıqqa shekem aynaldırıp, eń joqarı quwattı tabadı. Qaysı dvigatel eń quwatlı?", "Press “Dyno”: it sweeps the engine up to the redline and finds the peak power. Which engine is the strongest?", "«Dinamometr»ni bosing: u dvigatelni qizil chiziqqacha aylantirib, eng yuqori quvvatni topadi. Qaysi dvigatel eng kuchli?", "Нажмите «Стенд»: он раскрутит мотор до красной зоны и найдёт пиковую мощность. Какой двигатель самый мощный?"),
   L("V8 penen 4 cilindrli Subaru dawısın salıstırıń. Cilindr sanı hám ot alıw tártibi dawısqa qalay tásir etedi?", "Compare the V8 with the 4-cylinder Subaru. How do the number of cylinders and the firing order change the sound?", "V8 bilan 4 silindrli Subaru ovozini solishtiring. Silindrlar soni va o‘t olish tartibi ovozga qanday ta’sir qiladi?", "Сравните V8 и четырёхцилиндровый Subaru. Как число цилиндров и порядок работы меняют звук?"),
 ],
 "credit": L("Dvigatel fizikası hám dawısı: AngeTheGreat (Ange Yaghi) avtorlıǵındaǵı ashıq kodlı <a href=\"https://github.com/ange-yaghi/engine-sim\" rel=\"noopener\">engine-sim</a>, MIT licenziyası. Mektep saytı ushın brauzerge (WebAssembly) kóshirildi.",
             "Engine physics and sound: the open-source <a href=\"https://github.com/ange-yaghi/engine-sim\" rel=\"noopener\">engine-sim</a> by AngeTheGreat (Ange Yaghi), MIT licence. Brought to the browser (WebAssembly) for our school website.",
             "Dvigatel fizikasi va ovozi: AngeTheGreat (Ange Yaghi) muallifligidagi ochiq kodli <a href=\"https://github.com/ange-yaghi/engine-sim\" rel=\"noopener\">engine-sim</a>, MIT litsenziyasi. Maktab sayti uchun brauzerga (WebAssembly) ko‘chirildi.",
             "Физика и звук двигателя: открытый проект <a href=\"https://github.com/ange-yaghi/engine-sim\" rel=\"noopener\">engine-sim</a> автора AngeTheGreat (Ange Yaghi), лицензия MIT. Перенесён в браузер (WebAssembly) для сайта школы."),
 "drive": L("Haydaw rejimi", "Driving mode", "Haydash rejimi", "Режим вождения"),
 "exit": L("Shıǵıw", "Exit", "Chiqish", "Выход"),
 "dl": L("Dvigatel programması júklenip atır: {p}%", "Downloading the engine program: {p}%", "Dvigatel dasturi yuklanmoqda: {p}%", "Загрузка программы двигателя: {p}%"),
 "ms_h": L("Missiyalar", "Missions", "Missiyalar", "Миссии"),
 "ms_p": L("Tapsırmalardı orınlap, dvigateldi basqarıwdı úyreniń. Nátiyjeler tek usı qurılmada saqlanadı.", "Complete the missions to learn how to drive an engine. Your progress is saved on this device only.", "Topshiriqlarni bajarib, dvigatelni boshqarishni o‘rganing. Natijalar faqat shu qurilmada saqlanadi.", "Выполняйте миссии и учитесь управлять двигателем. Прогресс хранится только на этом устройстве."),
 "ms_done": L("Orınlandı", "Done", "Bajarildi", "Выполнено"),
 "ms_best": L("Eń jaqsı", "Best", "Eng yaxshi", "Лучшее"),
 "ms_reset": L("Nolden baslaw", "Start over", "Qaytadan boshlash", "Начать заново"),
 "ms_ok": L("Missiya orınlandı!", "Mission complete!", "Missiya bajarildi!", "Миссия выполнена!"),
 "ms_sure": L("Barlıq missiyalardı nolden baslaysız ba?", "Start all missions over?", "Barcha missiyalarni qaytadan boshlaysizmi?", "Начать все миссии заново?"),
 "ms_rec": L("Jańa rekord!", "New record!", "Yangi rekord!", "Новый рекорд!"),
 "ms": [
   L("Bos júris|Dvigateldi iske túsiriń hám gazsız 10 sekund óshirmey islettiriń.", "Idle|Start the engine and let it idle for 10 seconds without stalling.", "Salt yurish|Dvigatelni ishga tushiring va gazsiz 10 soniya o‘chirmasdan ishlating.", "Холостой ход|Заведите двигатель и дайте ему 10 секунд поработать без газа, не заглушив."),
   L("Gaz ber|Neytral berilisde dvigateldi 5 000 ayn/min ǵa shekem aylandırıń.", "Rev it|In neutral, rev the engine to 5 000 rpm.", "Gaz ber|Neytralda dvigatelni 5 000 ayl/min gacha aylantiring.", "Газу!|На нейтрали раскрутите двигатель до 5 000 об/мин."),
   L("Jılıp ketiw|20 km/saat tezlikke óshirmey jetiń: ilinisiw pedalı → 1-berilis → gaz → pedaldı qoyıp jiberiw.", "Pull away|Reach 20 km/h without stalling: clutch pedal → 1st gear → throttle → let the pedal go.", "Joyidan qo‘zg‘alish|20 km/soat ga o‘chirmasdan yeting: ilashish pedali → 1-uzatma → gaz → pedalni qo‘yib yuborish.", "Трогаемся|Разгонитесь до 20 км/ч, не заглушив: сцепление → 1-я передача → газ → отпустить педаль."),
   L("0–100 km/saat|100 km/saat qa múmkinshilik bolǵansha tez jetiń. Saat mashina qozǵalǵanda baslanadı.", "0–100 km/h|Reach 100 km/h as fast as you can. The clock starts when the car begins to move.", "0–100 km/soat|100 km/soat ga iloji boricha tez yeting. Soat mashina qo‘zg‘alganda boshlanadi.", "0–100 км/ч|Разгонитесь до 100 км/ч как можно быстрее. Время идёт с момента, когда машина тронулась."),
   L("Joqarı berilis|4-berilisde (yamasa joqarıraq) 60 km/saat tan tez júriń.", "Top gear|Drive in 4th gear (or higher) faster than 60 km/h.", "Yuqori uzatma|4-uzatmada (yoki yuqoriroq) 60 km/soat dan tez yuring.", "Высшая передача|Едьте на 4-й передаче (или выше) быстрее 60 км/ч."),
   L("Turaqlı qol|Tek gaz benen 5 sekund dawamında 3 000 ayn/min (±150) uslap turıń, «Uslap turıw» túymesisiz.", "Steady hand|Hold 3 000 rpm (±150) for 5 seconds using only the throttle — no “Hold” button.", "Barqaror qo‘l|Faqat gaz bilan 5 soniya davomida 3 000 ayl/min (±150) ushlab turing, «Ushlab turish» tugmasisiz.", "Твёрдая рука|Держите 3 000 об/мин (±150) 5 секунд только газом, без кнопки «Держать»."),
   L("Dinamometr|Dinamometrde quwat iymekligin keminde 2 000 ayn/min keńlikte ólsheń.", "Dyno run|Measure a power curve on the dyno at least 2 000 rpm wide.", "Dinamometr|Dinamometrda quvvat egri chizig‘ini kamida 2 000 ayl/min kenglikda o‘lchang.", "Замер на стенде|Снимите на стенде кривую мощности шириной не меньше 2 000 об/мин."),
   L("Salıstırıw|Eki túrli dvigateldiń quwatın dinamometrde ólsheń hám «Salıstırıw» grafiginde kóriń.", "Compare|Measure two different engines on the dyno and see them on the “Compare” chart.", "Solishtirish|Ikki xil dvigatel quvvatini dinamometrda o‘lchang va «Solishtirish» grafigida ko‘ring.", "Сравнение|Замерьте на стенде два разных двигателя и посмотрите их на графике «Сравнить»."),
   L("Aviaciya|Samolyot dvigatelin (radial yamasa Merlin) iske túsiriń.", "Take off|Start an aircraft engine (a radial or the Merlin).", "Aviatsiya|Samolyot dvigatelini (radial yoki Merlin) ishga tushiring.", "Авиация|Заведите авиационный двигатель (звезду или Merlin)."),
 ],
 "cmp": L("Salıstırıw", "Compare", "Solishtirish", "Сравнить"),
 "cmp_none": L("Salıstırıw ushın keminde eki dvigateldi dinamometrde ólsheń.", "Measure at least two engines on the dyno to compare them.", "Solishtirish uchun kamida ikki dvigatelni dinamometrda o‘lchang.", "Замерьте на стенде хотя бы два двигателя, чтобы сравнить их."),
 "cmp_p": L("Quwat iymeklikleri (kW). Dinamometr ólshewleri usı qurılmada saqlanadı.", "Power curves (kW). Dyno runs are kept on this device.", "Quvvat egri chiziqlari (kW). Dinamometr o‘lchovlari shu qurilmada saqlanadi.", "Кривые мощности (кВт). Замеры стенда хранятся на этом устройстве."),
 "ws": L("Muǵallim ushın jumıs qaǵazı (baspaǵa)", "Worksheet for the lesson (printable)", "Dars uchun ish varag‘i (chop etish)", "Рабочий лист для урока (печать)"),
 "licence": L("Licenziyalar (barlıq bólekler)", "Licences (all parts)", "Litsenziyalar (barcha qismlar)", "Лицензии (все части)"),
}

# (script, label) — the engine scripts that work in the browser build, see _src/enginesim/README.md
ENGINES = [
 ("engines/atg-video-2/01_subaru_ej25_eh.mr", "Subaru EJ25 · flat-4 · 2.5 L"),
 ("engines/atg-video-1/05_honda_vtec.mr", "Honda B18C VTEC · I4 · 1.8 L"),
 ("engines/atg-video-1/04_hayabusa.mr", "Suzuki Hayabusa · I4 · 1.3 L"),
 ("engines/atg-video-1/07_audi_i5.mr", "Audi 2.3 · inline-5"),
 ("engines/atg-video-2/03_2jz.mr", "Toyota 2JZ · I6 · 3.0 L"),
 ("engines/bmw/M52B28.mr|M52B28", "BMW M52B28 · I6 · 2.8 L"),
 ("engines/atg-video-2/04_60_degree_v6.mr", "V6 · 60°"),
 ("engines/atg-video-2/06_even_fire_v6.mr", "V6 · even-fire"),
 ("engines/atg-video-2/05_odd_fire_v6.mr", "V6 · odd-fire"),
 ("engines/atg-video-2/07_gm_ls.mr", "GM LS · V8 · 5.3 L"),
 ("engines/chevrolet/chev_truck_454.mr|chev_truck_454", "Chevrolet 454 big-block · V8 · 7.4 L"),
 ("engines/atg-video-2/08_ferrari_f136_v8.mr", "Ferrari F136 · V8 · 4.5 L"),
 ("engines/atg-video-2/10_lfa_v10.mr", "Lexus LFA 1LR-GUE · V10 · 4.8 L"),
 ("engines/atg-video-2/12_ferrari_412_t2.mr", "Ferrari 412 T2 (F1) · V12 · 3.0 L"),
 ("engines/atg-video-1/03_harley_davidson_shovelhead.mr", "Harley-Davidson Shovelhead · V-twin"),
 ("engines/atg-video-1/02_kohler_ch750.mr", "Kohler CH750 · V-twin (mower)"),
 ("engines/atg-video-1/01_honda_trx520.mr", "Honda TRX520 · 1 cylinder (ATV)"),
 ("engines/atg-video-1/08_radial_5.mr", "Radial-5 (aircraft)"),
 ("engines/atg-video-2/09_radial_9.mr", "Radial-9 (aircraft)"),
 ("engines/atg-video-2/11_merlin_v12.mr", "Rolls-Royce Merlin · V12 · 27 L (aircraft)"),
]

import hashlib, os
_FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "files", "enginesim")
# version of the simulator files: the worker keeps them in the browser's Cache Storage under this name
VER = hashlib.sha1(b"".join(open(os.path.join(_FD, f), "rb").read() for f in ("enginesim.js", "enginesim.wasm", "enginesim.data", "worker.js", "worklet.js"))).hexdigest()[:10]
SIZES = f'{os.path.getsize(os.path.join(_FD, "enginesim.wasm"))},{os.path.getsize(os.path.join(_FD, "enginesim.data"))}'
LICENCE = open(__file__.replace("enginesim.py", "enginesim/THIRD-PARTY-NOTICES.txt"), encoding="utf-8").read().strip()   # all parts: engine-sim, piranha, solver, csv-io, flex


def body(i, lang, up, ws_href=""):
    t = {k: (v[i] if not isinstance(v, list) else [x[i] for x in v]) for k, v in T.items()}
    opts = "".join(f'<option value="{p}">{n}</option>' for p, n in ENGINES)
    tile = lambda tid, lab, unit="": f'<div class="es-tile"><small>{lab}</small><b id="{tid}">—</b>{f"<i>{unit}</i>" if unit else ""}</div>'
    strokes = "".join(f'<li><span class="es-sn">{n}</span><b>{t[f"s{n}"]}</b><p>{t[f"s{n}p"]}</p></li>' for n in range(1, 5))
    tries = "".join(f"<li>{x}</li>" for x in t["try"])
    js_t = {k: t[k] for k in ("loading", "ready", "failed", "nowasm", "cyl", "redline", "rpm", "neutral", "hp", "slow", "tap", "stalled", "peak", "strokes4", "wait", "cyl1", "lh", "crash", "restart", "dl", "ms_done", "ms_best", "ms_ok", "ms_sure", "ms_rec", "cmp_none", "cmp_p", "kmh", "dyno")}
    data = json.dumps({"t": js_t, "wk": up + f"files/enginesim/worker.js?v={VER}&s={SIZES}", "wl": up + f"files/enginesim/worklet.js?v={VER}", "ms": [m.split("|")[0] for m in t["ms"]], "lang": lang}, ensure_ascii=False, separators=(",", ":"))
    mcards = "".join(f'<li class="es-mc" data-m="{k}"><span class="es-mi" aria-hidden="true">{ic}</span><div><b>{m.split("|")[0]}</b><p>{m.split("|")[1]}</p><small class="es-mres" id="esMs{k}"></small></div></li>' for k, (m, ic) in enumerate(zip(t["ms"], ("🔑", "🏁", "🚗", "⏱", "🛣", "🎯", "📈", "⚖️", "✈️"))))
    lic = LICENCE.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<p class="lead2">{t["lead"]}</p>'
            f'<div class="es" id="esTop"><noscript><p>{t["nowasm"]}</p></noscript>'
            f'<div class="es-bar"><label class="es-pick"><span>{t["engine"]}</span><select id="esEng">{opts}</select></label>'
            f'<button class="btn p" type="button" id="esStart" disabled>🔑 {t["start"]}</button><button class="btn s" type="button" id="esOff" disabled>⏹ {t["off"]}</button></div>'
            f'<p class="es-st" id="esSt" role="status" aria-live="polite">{t["loading"]}</p><div class="es-pb" id="esPb" aria-hidden="true"><i></i></div>'
            f'<div class="es-main">'
            f'<div class="es-view"><canvas id="esView" role="img" aria-label="{t["view"]}"></canvas><span class="es-vh" id="esVh">{t["view_h"]}</span>'
            f'<button class="es-dx" type="button" id="esDx" aria-label="{t["exit"]}">✕ <span>{t["exit"]}</span></button></div>'
            # the "cockpit": throttle and gears right under the engine picture (on phones pinned to the bottom of the screen)
            f'<div class="es-cock" id="esCock"><div class="es-cg" role="group" aria-label="{t["gear"]}">'
            f'<button class="btn s es-gb" type="button" id="esGd" aria-label="{t["gdown"]}">−</button>'
            f'<span class="es-gv"><small>{t["gear"]}</small><b id="esGear2">N</b></span>'
            f'<button class="btn s es-gb" type="button" id="esGu" aria-label="{t["gup"]}">+</button>'
            f'<button class="btn s es-gb" type="button" id="esGn" aria-label="{t["gn"]}">N</button>'
            f'<button class="btn s" type="button" id="esCl2" aria-pressed="false">🦶 {t["clhold"]}</button>'
            f'<button class="btn s es-dvb" type="button" id="esDrv" aria-label="{t["drive"]}" title="{t["drive"]}">⛶ <span>{t["drive"]}</span></button>'
            f'</div>'
            f'<div class="es-thr"><div class="es-tl"><label for="esThr">{t["throttle"]}: <b id="esThrV">0%</b></label>'
            # small rpm + speed readout, shown only on phones where the big gauges are off screen
            f'<span class="es-cro" aria-hidden="true"><b id="esMr">0</b> {t["rpm"]} · <b id="esMk">0</b> {t["kmh"]}</span></div>'
            f'<input type="range" id="esThr" min="0" max="100" value="0">'
            f'<div class="es-qk">{"".join(f"<button type=button class=es-k data-thr={v}>{k} · {v}%</button>" for k, v in (("Q", 1), ("W", 10), ("E", 20), ("R", 100)))}</div></div></div>'
            f'<div class="es-dash"><div class="es-tach"><canvas id="esTach" aria-hidden="true"></canvas><div class="es-rpm"><b id="esRpm">0</b><small>{t["rpm"]}</small></div>'
            f'<div class="es-gear"><small>{t["gear"]}</small><b id="esGear">N</b></div></div>'
            f'<div class="es-tiles">{tile("esKmh", t["speed"], t["kmh"])}{tile("esMap", t["map"], "kPa")}{tile("esTq", t["torque"], "N·m")}'
            f'<div class="es-tile"><small>{t["power"]}</small><b id="esKw">—</b><i id="esHp">kW</i></div>{tile("esCl", t["clutch"], "%")}{tile("esQ", t["quality"], "%")}</div></div>'
            f'</div>'
            f'<div class="es-ctl"><button class="btn s" type="button" id="esDy" aria-pressed="false">📈 {t["dyno"]}</button><button class="btn s" type="button" id="esHo" aria-pressed="false">⏸ {t["hold"]}</button>'
            f'<label class="es-vol">🔊 {t["volume"]} <input type="range" id="esVol" min="0" max="100" value="70"></label></div>'
            f'<p class="es-keys">⌨️ {t["keys"]}</p></div>'
            f'<section class="es-msn" id="esMsn"><div class="es-msh"><h2>🏆 {t["ms_h"]}</h2><span class="es-msc"><b id="esMsN">0</b> / {len(t["ms"])}</span>'
            f'<button type="button" class="es-mini" id="esMsR">{t["ms_reset"]}</button></div><div class="es-msbar"><i id="esMsB"></i></div><p class="es-mp">{t["ms_p"]}</p><ol class="es-mcs">{mcards}</ol></section>'
            f'<div class="es-toast" id="esToast" role="status" aria-live="polite"></div>'
            f'<section class="es-ms"><h2>📊 {t["m_h"]}</h2><p class="es-mp">{t["m_p"]}</p><div class="es-pan">'
            f'<figure class="es-pf"><figcaption>{t["pv_h"]}</figcaption><canvas id="esPv" role="img" aria-label="{t["pv_h"]}"></canvas><p>{t["pv_p"]}</p></figure>'
            f'<figure class="es-pf"><figcaption>{t["pa_h"]}</figcaption><canvas id="esPa" role="img" aria-label="{t["pa_h"]}"></canvas><p>{t["pa_p"]}</p></figure>'
            f'<figure class="es-pf"><figcaption>{t["dy_h"]} <span class="es-fcb"><button type="button" class="es-mini" id="esDyCmp" aria-pressed="false">⚖️ {t["cmp"]}</button><button type="button" class="es-mini" id="esDyClr">{t["dy_clear"]}</button></span></figcaption><canvas id="esDc" role="img" aria-label="{t["dy_h"]}"></canvas><ul class="es-lg" id="esDyL"></ul><p id="esDyP">{t["dy_p"]}</p></figure>'
            f'<figure class="es-pf"><figcaption>{t["fl_h"]}</figcaption><canvas id="esFl" role="img" aria-label="{t["fl_h"]}"></canvas><p>{t["fl_p"]}</p></figure>'
            f'<figure class="es-pf"><figcaption>{t["fo_h"]}</figcaption><canvas id="esFo" role="img" aria-label="{t["fo_h"]}"></canvas><p><b id="esFoT">—</b> · {t["fo_p"]}</p></figure>'
            f'<figure class="es-pf"><figcaption>{t["ct_h"]}</figcaption><canvas id="esCt" role="img" aria-label="{t["ct_h"]}"></canvas></figure>'
            f'<figure class="es-pf es-mx"><figcaption>{t["mx_h"]}</figcaption><div class="es-mxg">'
            f'<div><small>{t["afr"]}</small><b id="esAfr">—</b><i>{t["afr_p"]}</i></div><div><small>{t["o2"]}</small><b id="esO2">—</b><i>%</i></div>'
            f'<div><small>{t["adv"]}</small><b id="esAdv">—</b><i>°</i></div><div><small>{t["fuelrate"]}</small><b id="esFr">—</b><i>{t["lh"]}</i></div>'
            f'<div><small>{t["fuel"]}</small><b id="esFu">—</b><i>L</i> <button type="button" class="es-mini" id="esFuR">{t["reset"]}</button></div></div></figure>'
            f'</div></section>'
            f'<section class="es-sec"><h2>⚙️ {t["how_h"]}</h2><ol class="es-strokes">{strokes}</ol>'
            f'<h3>🧪 {t["try_h"]}</h3><ol class="es-try">{tries}</ol>'
            + (f'<p class="es-wsl"><a class="btn s" href="{ws_href}">🖨 {t["ws"]}</a></p>' if ws_href else '') + '</section>'
            f'<section class="es-credit"><p>ℹ️ {t["credit"]}</p><details><summary>{t["licence"]}</summary><pre>{lic}</pre></details></section>'
            f'<script>var ESD={data};</script><script>{APP}</script>')


APP = r"""
(function(){
var D=ESD,T=D.t,$=function(i){return document.getElementById(i)},st=$('esSt');
if(typeof WebAssembly!=='object'||typeof Worker!=='function'){st.textContent=T.nowasm;return}
// weak devices (phones, ≤4 cores) start at a lower physics rate; afterwards the quality this device reached is remembered
var weakDev=(navigator.hardwareConcurrency||4)<=4||(navigator.deviceMemory||8)<=3||/Android|iPhone|iPad|Mobile/.test(navigator.userAgent),q0=weakDev?0.75:1,qSaved=0;
try{var savedQ=parseFloat(localStorage.getItem('es_quality'));if(savedQ>0.2&&savedQ<=1)q0=savedQ}catch(e){}
var W=new Worker(D.wk),ac=null,node=null,gain=null,Q=[],qn=0,qi=0,info=null,S={rpm:0,gear:-1},thrSlider=0,thrKey=null,started=false,starterT=0,dynoOn=false,holdOn=false,dynoAt=0,stalled=false,lastName='',HPK=D.lang==='en'?1.341:1.3596;   // hp per kW: mechanical hp in English, metric (a.k., o.k., л.с.) in the others
function fmt(x,d){return x.toFixed(d).replace('.',D.lang==='en'?'.':',')}
/* ---- sound: on the browser's audio thread (worklet.js), fed straight from the engine worker ---- */
var wlPort=null,wlSent=false;
function audio(){if(ac)return;var A=window.AudioContext||window.webkitAudioContext;if(!A)return;ac=new A({sampleRate:44100});
  gain=ac.createGain();gain.gain.value=$('esVol').value/100;gain.connect(ac.destination);
  if(ac.audioWorklet&&window.AudioWorkletNode){ac.audioWorklet.addModule(D.wl).then(function(){node=new AudioWorkletNode(ac,'es-out',{numberOfInputs:0,outputChannelCount:[1]});node.connect(gain);
      var ch=new MessageChannel();node.port.postMessage({port:ch.port1},[ch.port1]);wlPort=ch.port2;link()}).catch(old)}
  else old()}
function link(){if(wlPort&&!wlSent&&ac.state==='running'){wlSent=true;W.postMessage({t:'port',port:wlPort},[wlPort])}}
function old(){node=ac.createScriptProcessor(2048,0,1);   // older browsers: play from the page itself
  node.onaudioprocess=function(e){var o=e.outputBuffer.getChannelData(0),k=0;while(k<o.length&&Q.length){var a=Q[0],n=Math.min(o.length-k,a.length-qi);o.set(a.subarray(qi,qi+n),k);k+=n;qi+=n;qn-=n;if(qi>=a.length){Q.shift();qi=0}}for(;k<o.length;k++)o[k]=0};
  node.connect(gain)}
document.addEventListener('pointerdown',function(){if(ac&&ac.state==='suspended')ac.resume().then(link)});setInterval(function(){if(ac)link()},500);
/* ---- tachometer ---- */
var cv=$('esTach'),cx=cv.getContext('2d');
function dark(){var t=document.documentElement.dataset.theme;return t==='dark'||(t!=='light'&&matchMedia('(prefers-color-scheme: dark)').matches)}
function tach(){var r=window.devicePixelRatio||1,w=cv.clientWidth,h=cv.clientHeight;if(w<40||h<40)return;   // not laid out yet
  if(cv.width!==Math.round(w*r)||cv.height!==Math.round(h*r)){cv.width=Math.round(w*r);cv.height=Math.round(h*r)}cx.setTransform(r,0,0,r,0,0);cx.clearRect(0,0,w,h);
  var dk=dark(),R=Math.min(w,h)/2-8,cxp=w/2,cyp=h/2+R*0.08,red=info?info.red:7000,max=Math.ceil(red*1.15/1000)*1000,a0=Math.PI*0.75,a1=Math.PI*2.25;
  function ang(v){return a0+(a1-a0)*Math.max(0,Math.min(1,v/max))}
  cx.lineWidth=R*0.1;cx.lineCap='butt';cx.strokeStyle=dk?'#20343c':'#e3ecef';cx.beginPath();cx.arc(cxp,cyp,R*0.9,a0,a1);cx.stroke();
  cx.strokeStyle='#dc2626';cx.beginPath();cx.arc(cxp,cyp,R*0.9,ang(red),a1);cx.stroke();
  cx.strokeStyle='#c2410c';cx.beginPath();cx.arc(cxp,cyp,R*0.9,a0,ang(S.rpm));cx.stroke();
  cx.fillStyle=dk?'#cfe3ea':'#13232b';cx.strokeStyle=cx.fillStyle;cx.font='600 '+Math.round(R*0.12)+'px Inter,system-ui,sans-serif';cx.textAlign='center';cx.textBaseline='middle';
  for(var v=0;v<=max;v+=500){var a=ang(v),big=v%1000===0,r1=R*0.76,r2=R*(big?0.66:0.71);cx.lineWidth=big?2.2:1;cx.beginPath();cx.moveTo(cxp+Math.cos(a)*r1,cyp+Math.sin(a)*r1);cx.lineTo(cxp+Math.cos(a)*r2,cyp+Math.sin(a)*r2);cx.stroke();
    if(big)cx.fillText(v/1000,cxp+Math.cos(a)*R*0.54,cyp+Math.sin(a)*R*0.54)}
  var an=ang(S.rpm);cx.strokeStyle='#ea580c';cx.lineWidth=3.5;cx.lineCap='round';cx.beginPath();cx.moveTo(cxp-Math.cos(an)*R*0.1,cyp-Math.sin(an)*R*0.1);cx.lineTo(cxp+Math.cos(an)*R*0.8,cyp+Math.sin(an)*R*0.8);cx.stroke();
  cx.fillStyle='#ea580c';cx.beginPath();cx.arc(cxp,cyp,R*0.06,0,7);cx.fill();
  cx.font='500 '+Math.round(R*0.09)+'px Inter,system-ui,sans-serif';cx.fillStyle=dk?'#8fb2be':'#557';cx.fillText('×1000',cxp,cyp-R*0.3)}
/* ---- engine picture: drawn from the simulation's own parts (bridge.cpp es_geom), like the desktop app ---- */
var ev=$('esView'),vx=ev.getContext('2d'),G=null,VB=null;
function parseGeom(g){var nb=g[0],np=g[1],nc=g[2],o=4,B=[],P=[],C=[],b,i,k;
  for(b=0;b<nb;b++,o+=10)B.push({x:g[o],y:g[o+1],dx:g[o+2],dy:g[o+3],bore:g[o+4],deck:g[o+5],ch:g[o+6],dd:g[o+7],flip:g[o+9]});
  for(i=0;i<np;i++,o+=22)P.push({b:g[o],layer:g[o+2],x:g[o+3],y:g[o+4],chH:g[o+6],bx:g[o+8],by:g[o+9],lx:g[o+10],ly:g[o+11],rw:g[o+12],crank:g[o+13],lit:g[o+14],il:g[o+15],el:g[o+16],pr:g[o+17],T:g[o+18],slave:g[o+19]});
  for(k=0;k<nc;k++,o+=5)C.push({x:g[o],y:g[o+1],th:g[o+2],thr:g[o+3]});
  return{B:B,P:P,C:C}}
function bounds(E){var x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;function add(x,y){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
  E.B.forEach(function(b){var top=b.deck+b.ch+b.bore*0.55,w=b.bore*0.8,px=-b.dy,py=b.dx;[-w,w].forEach(function(a){add(b.x+b.dx*top+px*a,b.y+b.dy*top+py*a);add(b.x+b.dx*b.deck*b.dd+px*a,b.y+b.dy*b.deck*b.dd+py*a)})});
  E.C.forEach(function(c){var r=c.thr*2.3;add(c.x-r,c.y-r);add(c.x+r,c.y+r)});
  return{cx:(x0+x1)/2,cy:(y0+y1)/2,w:x1-x0,h:y1-y0}}
function heatCol(T,a){var k=Math.max(0,Math.min(1,(T-350)/2000));return'rgba('+Math.round(70+185*k)+','+Math.round(110+60*k*k+40*Math.max(0,k-0.6))+','+Math.round(160-130*k)+','+a+')'}
function view(){var r=window.devicePixelRatio||1,W=ev.clientWidth,H=ev.clientHeight;if(W<40||H<40)return;if(ev.width!==Math.round(W*r)||ev.height!==Math.round(H*r)){ev.width=Math.round(W*r);ev.height=Math.round(H*r)}
  vx.setTransform(r,0,0,r,0,0);var bg=vx.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#16232a');bg.addColorStop(1,'#0b1215');vx.fillStyle=bg;vx.fillRect(0,0,W,H);
  if(!G)return;var E=G;if(!VB)VB=bounds(E);var s=Math.min(W/VB.w,H/VB.h)*0.92;
  function X(x){return W/2+(x-VB.cx)*s}function Y(y){return H/2-(y-VB.cy)*s}
  function bp(b,al,ac){var px=-b.dy,py=b.dx;return[X(b.x+b.dx*al+px*ac),Y(b.y+b.dy*al+py*ac)]}
  function poly(pts,fill,stroke,lw){vx.beginPath();pts.forEach(function(p,i){i?vx.lineTo(p[0],p[1]):vx.moveTo(p[0],p[1])});vx.closePath();if(fill){vx.fillStyle=fill;vx.fill()}if(stroke){vx.strokeStyle=stroke;vx.lineWidth=lw||1;vx.stroke()}}
  function line(x0,y0,x1,y1,w,col){vx.strokeStyle=col;vx.lineWidth=w;vx.lineCap='round';vx.beginPath();vx.moveTo(x0,y0);vx.lineTo(x1,y1);vx.stroke()}
  function circ(x,y,rr,fill,stroke,lw){vx.beginPath();vx.arc(x,y,Math.max(0.5,rr),0,7);if(fill){vx.fillStyle=fill;vx.fill()}if(stroke){vx.strokeStyle=stroke;vx.lineWidth=lw||1;vx.stroke()}}
  var front={};E.P.forEach(function(p){if(front[p.b]===undefined||p.layer<E.P[front[p.b]].layer)front[p.b]=E.P.indexOf(p)});
  var minL=Math.min.apply(null,E.P.map(function(p){return p.layer}));
  /* pistons and connecting rods; the cylinders behind are drawn first and faded */
  function pistons(wantFront){var order=E.P.map(function(p,i){return i}).filter(function(i){return(front[E.P[i].b]===i)===wantFront}).sort(function(a,b){return E.P[b].layer-E.P[a].layer});
  order.forEach(function(i){var p=E.P[i],b=E.B[p.b],fr=front[p.b]===i,a=fr?1:0.28,al=(p.x-b.x)*b.dx+(p.y-b.y)*b.dy,h=b.bore/2*0.96;
    vx.globalAlpha=a;
    line(X(p.bx),Y(p.by),X(p.lx),Y(p.ly),Math.max(3,p.rw*2*s),fr?'#b9c8ce':'#8fa3ab');
    circ(X(p.bx),Y(p.by),Math.max(3,p.rw*1.9*s),fr?'#d3dde1':'#a1b2b9','#6b8089',1);
    var crown=al+p.chH,skirt=al-b.bore*0.42,pg=vx.createLinearGradient(bp(b,0,-h)[0],bp(b,0,-h)[1],bp(b,0,h)[0],bp(b,0,h)[1]);pg.addColorStop(0,'#9fb0b7');pg.addColorStop(0.45,'#e8eef0');pg.addColorStop(1,'#8a9ca3');
    poly([bp(b,skirt,-h*0.94),bp(b,crown,-h),bp(b,crown,h),bp(b,skirt,h*0.94)],pg,'#5d727b',1);
    for(var rg=1;rg<=3;rg++){var q0=bp(b,crown-b.bore*0.045*rg,-h),q1=bp(b,crown-b.bore*0.045*rg,h);line(q0[0],q0[1],q1[0],q1[1],1,'rgba(60,80,88,.7)')}
    circ(X(p.x),Y(p.y),b.bore*0.09*s,'#56707a','#2c3a40',1);vx.globalAlpha=1});}
  pistons(false);
  /* gas in the front cylinder of every bank: blue fresh charge, glowing when hot, orange flash when burning */
  E.B.forEach(function(b,bi){var p=E.P[front[bi]];if(!p)return;var al=(p.x-b.x)*b.dx+(p.y-b.y)*b.dy+p.chH,top=b.deck+b.ch,h=b.bore/2*0.98;
    poly([bp(b,al,-h),bp(b,top,-h),bp(b,top,h),bp(b,al,h)],heatCol(p.T,0.55+0.35*Math.min(1,p.pr/2e6)));
    if(p.lit){poly([bp(b,al,-h),bp(b,top,-h),bp(b,top,h),bp(b,al,h)],'rgba(255,150,40,'+(0.55+0.3*Math.random())+')')}});
  /* crankshaft: main journal, webs to the pins of the front rods, counterweights */
  E.C.forEach(function(c,ci){var cx=X(c.x),cy=Y(c.y),R=c.thr*s;
    var pins=E.P.filter(function(p){return p.crank===ci&&!p.slave});pins.sort(function(a,b){return b.layer-a.layer});
    pins.forEach(function(p){var a=p.layer===minL?1:0.3,ang=Math.atan2(-(p.by-c.y),p.bx-c.x);
      vx.globalAlpha=a;vx.fillStyle='#3d4f57';vx.beginPath();vx.arc(cx,cy,R*1.9,ang+Math.PI-1.1,ang+Math.PI+1.1);vx.lineTo(cx,cy);vx.closePath();vx.fill();
      line(cx,cy,X(p.bx),Y(p.by),R*0.95,'#5b7079');vx.globalAlpha=1});
    circ(cx,cy,R*0.55,'#7d939b','#a9bcc3',1.5);circ(cx,cy,R*0.18,'#1d2a30')});
  /* cylinder walls and heads */
  E.B.forEach(function(b,bi){var top=b.deck+b.ch,bot=b.deck*b.dd,w=b.bore*0.09,h=b.bore/2+w/2,head=b.bore*0.5;
    [-1,1].forEach(function(sg){poly([bp(b,bot,sg*(h-w/2)),bp(b,top,sg*(h-w/2)),bp(b,top,sg*(h+w/2)),bp(b,bot,sg*(h+w/2))],'#4a5d65')});
    poly([bp(b,top,-h-w/2),bp(b,top+head,-h-w/2),bp(b,top+head,h+w/2),bp(b,top,h+w/2),bp(b,top,b.bore*0.46),bp(b,top+b.ch*0.6,b.bore*0.3),bp(b,top+b.ch*0.6,-b.bore*0.3),bp(b,top,-b.bore*0.46)],'#3a4b52','#56707a',1);
    var p=E.P[front[bi]];if(!p)return;var fl=b.flip?-1:1;
    /* valves: intake (blue side) and exhaust (orange side), opening by the real cam lift */
    [[-1,p.il,'#60a5fa'],[1,p.el,'#fb923c']].forEach(function(v){var ac=v[0]*fl*b.bore*0.24,seat=top,low=seat-v[1]*1.4,vw=b.bore*0.17;
      line(bp(b,low,ac)[0],bp(b,low,ac)[1],bp(b,top+head*0.85,ac)[0],bp(b,top+head*0.85,ac)[1],Math.max(1.5,b.bore*0.035*s),'#c9d6db');
      poly([bp(b,low,ac-vw),bp(b,low,ac+vw),bp(b,low+b.bore*0.05,ac+vw*0.4),bp(b,low+b.bore*0.05,ac-vw*0.4)],v[2]);
      var port=bp(b,top+head*0.55,ac+v[0]*fl*b.bore*0.32);circ(port[0],port[1],b.bore*0.09*s,v[1]>0.0005?v[2]:'#26343a')});
    var sp=bp(b,top+b.ch*0.6,0);line(sp[0],sp[1],bp(b,top+head,0)[0],bp(b,top+head,0)[1],Math.max(2,b.bore*0.06*s),'#d6dee1');
    if(p.lit)circ(sp[0],sp[1],b.bore*0.07*s,'#fde047')});
  pistons(true);
}
/* ---- measurement panels (like the desktop app's oscilloscopes and gauges) ---- */
var SC={cur:[],prev:[],lastA:-1,vmin:1,vmax:0,pmax:2e5},DY={},FIRE={ev:[],last:{},order:''},fuelPrev=null,fuelT=0,fuelRate=0,frameN=0;
function scopeIn(a){for(var i=0;i<a.length;i+=8){var ang=a[i];if(ang<SC.lastA-Math.PI){if(SC.cur.length>40)SC.prev=SC.cur;SC.cur=[]}SC.lastA=ang;
  SC.cur.push([ang,a[i+1],a[i+2],a[i+3],a[i+4],a[i+5],a[i+6]]);if(SC.cur.length>30000)SC.cur.shift();
  SC.vmin=Math.min(SC.vmin,a[i+2]);SC.vmax=Math.max(SC.vmax,a[i+2]);SC.pmax=Math.max(SC.pmax,a[i+1])}}
function cvs(id){var c=$(id),x=c.getContext('2d'),r=window.devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;if(c.width!==Math.round(w*r)||c.height!==Math.round(h*r)){c.width=Math.round(w*r);c.height=Math.round(h*r)}
  x.setTransform(r,0,0,r,0,0);x.fillStyle='#0b1215';x.fillRect(0,0,w,h);x.font='11px Inter,system-ui,sans-serif';x.textBaseline='middle';return{x:x,w:w,h:h}}
function msg(o,txt){o.x.fillStyle='#6f8a94';o.x.textAlign='center';o.x.fillText(txt,o.w/2,o.h/2)}
function gl(o,x0,y0,x1,y1,col){o.x.strokeStyle=col||'#1f3038';o.x.lineWidth=1;o.x.beginPath();o.x.moveTo(x0,y0);o.x.lineTo(x1,y1);o.x.stroke()}
var PT=[0,100e3,500e3,1e6,2e6,4e6,8e6];function sq(p){return Math.sqrt(Math.max(0,p))}
function pAxis(o,L,T,B,top){o.x.textAlign='right';o.x.fillStyle='#6f8a94';PT.forEach(function(p){if(p>top*1.02)return;var y=B-(B-T)*sq(p)/sq(top);gl(o,L,y,o.w-8,y);o.x.fillText(p>=1e6?(p/1e6)+' MPa':(p/1e3)+' kPa',L-4,y)})}
function cyc(){return SC.prev.length?SC.prev:SC.cur}
// top dead centre of the power stroke: the smallest volume near the pressure peak (within 1/8 of a cycle, so the
// other top dead centre, between exhaust and intake, is never picked)
function tdc(c){var im=0,i,w=Math.max(3,Math.floor(c.length/8));for(i=1;i<c.length;i++)if(c[i][1]>c[im][1])im=i;var best=im;
  for(var j=im-w;j<=im+w;j++){var k=(j+c.length)%c.length;if(c[k][2]<c[best][2])best=k}return c.length?c[best][0]:0}
function pv(){var o=cvs('esPv'),c=cyc();if(c.length<20){msg(o,T.wait);return}var L=56,Tt=10,R=o.w-10,B=o.h-24,top=SC.pmax*1.05,v0=SC.vmin*1e6,v1=SC.vmax*1e6;
  pAxis(o,L,Tt,B,top);o.x.textAlign='center';for(var v=0;v<=v1;v+=v1>1500?500:v1>600?200:100){if(v<v0*0.9)continue;var xx=L+(R-L)*(v-v0)/(v1-v0);gl(o,xx,Tt,xx,B);o.x.fillText(v+' cm³',xx,B+12)}
  o.x.beginPath();c.forEach(function(q,i){var X=L+(R-L)*(q[2]*1e6-v0)/(v1-v0),Y=B-(B-Tt)*sq(q[1])/sq(top);i?o.x.lineTo(X,Y):o.x.moveTo(X,Y)});o.x.closePath();
  o.x.fillStyle='rgba(234,88,12,.18)';o.x.fill();o.x.strokeStyle='#fb923c';o.x.lineWidth=1.8;o.x.stroke()}
function angX(a,t0,L,R){var d=((a-t0)%(4*Math.PI)+4*Math.PI)%(4*Math.PI);return L+(R-L)*d/(4*Math.PI)}
function bands(o,L,R,Tt,B){var nm=T.strokes4.split('|'),cl=['rgba(96,165,250,.08)','rgba(148,163,184,.06)','rgba(251,146,60,.10)','rgba(148,163,184,.03)'];
  for(var k=0;k<4;k++){var x0=L+(R-L)*k/4,x1=L+(R-L)*(k+1)/4;o.x.fillStyle=cl[k];o.x.fillRect(x0,Tt,x1-x0,B-Tt);gl(o,x0,Tt,x0,B,'#2a3d45');o.x.fillStyle='#8fa6af';o.x.textAlign='center';o.x.fillText(nm[k],(x0+x1)/2,B+12)}}
function pa(){var o=cvs('esPa'),c=cyc();if(c.length<20){msg(o,T.wait);return}var L=56,Tt=10,R=o.w-10,B=o.h-24,top=SC.pmax*1.05,t0=tdc(c)+2*Math.PI;   // start of the intake stroke
  bands(o,L,R,Tt,B);pAxis(o,L,Tt,B,top);var lm=0;c.forEach(function(q){lm=Math.max(lm,q[5],q[6])});
  [[6,'#60a5fa'],[5,'#fb923c']].forEach(function(k){o.x.strokeStyle=k[1];o.x.lineWidth=1.5;o.x.globalAlpha=.8;o.x.beginPath();var pr=null;
    c.forEach(function(q){var X=angX(q[0],t0,L,R),Y=B-(B-Tt)*0.3*(lm?q[k[0]]/lm:0);if(pr!==null&&X<pr)o.x.moveTo(X,Y);else if(pr===null)o.x.moveTo(X,Y);else o.x.lineTo(X,Y);pr=X});o.x.stroke();o.x.globalAlpha=1});
  o.x.strokeStyle='#fde68a';o.x.lineWidth=1.8;o.x.beginPath();var pr=null;c.forEach(function(q){var X=angX(q[0],t0,L,R),Y=B-(B-Tt)*sq(q[1])/sq(top);if(pr===null||X<pr)o.x.moveTo(X,Y);else o.x.lineTo(X,Y);pr=X});o.x.stroke()}
function fl(){var o=cvs('esFl'),c=cyc();if(c.length<20){msg(o,T.wait);return}var L=12,Tt=8,R=o.w-10,B=o.h-24,t0=tdc(c)+2*Math.PI,m=1e-9;c.forEach(function(q){m=Math.max(m,Math.abs(q[3]),Math.abs(q[4]))});
  bands(o,L,R,Tt,B);var mid=(Tt+B)/2;gl(o,L,mid,R,mid,'#35505a');
  [[4,'#60a5fa'],[3,'#fb923c']].forEach(function(k){o.x.strokeStyle=k[1];o.x.lineWidth=1.6;o.x.beginPath();var pr=null;c.forEach(function(q){var X=angX(q[0],t0,L,R),Y=mid-(mid-Tt)*q[k[0]]/m;if(pr===null||X<pr)o.x.moveTo(X,Y);else o.x.lineTo(X,Y);pr=X});o.x.stroke()})}
var cmpOn=false,CMPC=['#2dd4bf','#fb923c','#a78bfa','#f472b6','#facc15','#60a5fa','#4ade80','#f87171'];
function engName(p){var o=document.querySelector('#esEng option[value="'+p+'"]');return o?o.textContent:p}
function dySpan(d){var k=Object.keys(d||{}).map(Number);return k.length<3?0:Math.max.apply(null,k)-Math.min.apply(null,k)}
function cmpChart(){var o=cvs('esDc'),L=58,Tt=12,R=o.w-16,B=o.h-24,lg=$('esDyL'),es=Object.keys(DY).filter(function(p){return dySpan(DY[p])>=1000});
  if(es.length<2){lg.innerHTML='';msg(o,T.cmp_none);$('esDyP').textContent=T.cmp_p;return}
  var xm=1000,pm=1;es.forEach(function(p){Object.keys(DY[p]).forEach(function(k){xm=Math.max(xm,+k);pm=Math.max(pm,DY[p][k][1])})});xm=Math.ceil(xm*1.05/1000)*1000;pm*=1.12;
  o.x.textAlign='center';o.x.fillStyle='#6f8a94';var stp=xm>10000?2000:1000;for(var r=0;r<=xm;r+=stp){var X=L+(R-L)*r/xm;gl(o,X,Tt,X,B);o.x.fillText(r/1000+'k',X,B+12)}
  o.x.textAlign='right';for(var v=0;v<=4;v++){var y=B-(B-Tt)*v/4;gl(o,L,y,R,y);o.x.fillText(Math.round(pm*v/4)+(v===4?' kW':''),L-4,y)}
  lg.innerHTML='';es.forEach(function(p,j){var d=DY[p],ks=Object.keys(d).map(Number).sort(function(a,b){return a-b}),col=CMPC[j%CMPC.length],me=p===cur,best=0,at=0;
    o.x.strokeStyle=col;o.x.lineWidth=me?3:1.8;o.x.setLineDash(me?[]:[6,4]);o.x.beginPath();ks.forEach(function(k,i){var X=L+(R-L)*k/xm,Y=B-(B-Tt)*d[k][1]/pm;i?o.x.lineTo(X,Y):o.x.moveTo(X,Y);if(d[k][1]>best){best=d[k][1];at=k}});o.x.stroke();o.x.setLineDash([]);
    var li=document.createElement('li');li.innerHTML='<i style="background:'+col+'"></i>';var b=document.createElement(me?'b':'span');b.textContent=engName(p)+' — '+Math.round(best)+' kW ('+Math.round(best*HPK)+' '+T.hp+') @ '+at+' '+T.rpm;li.appendChild(b);lg.appendChild(li)});
  $('esDyP').textContent=T.cmp_p}
function dynoChart(){if(cmpOn){cmpChart();return}$('esDyL').innerHTML='';var o=cvs('esDc'),d=DY[cur]||{},keys=Object.keys(d).map(Number).sort(function(a,b){return a-b}),red=info?info.red:7000,L=58,Tt=12,R=o.w-56,B=o.h-24;
  var xm=Math.ceil(red*1.05/1000)*1000;o.x.textAlign='center';o.x.fillStyle='#6f8a94';for(var r=0;r<=xm;r+=1000){var X=L+(R-L)*r/xm;gl(o,X,Tt,X,B);o.x.fillText(r/1000+'k',X,B+12)}
  if(keys.length<3){msg(o,T.wait.replace('…','')+' → '+T.dyno.split(':')[0]);return}var tm=1,pm=1,ti=0,pi=0;keys.forEach(function(k){if(d[k][0]>tm){tm=d[k][0];ti=k}if(d[k][1]>pm){pm=d[k][1];pi=k}});tm*=1.15;pm*=1.15;
  [[0,'#fb923c',tm,'N·m',L-4,'right'],[1,'#2dd4bf',pm,'kW',R+4,'left']].forEach(function(z){o.x.strokeStyle=z[1];o.x.lineWidth=2;o.x.beginPath();keys.forEach(function(k,i){var X=L+(R-L)*k/xm,Y=B-(B-Tt)*d[k][z[0]]/z[2];i?o.x.lineTo(X,Y):o.x.moveTo(X,Y)});o.x.stroke();
    o.x.fillStyle=z[1];o.x.textAlign=z[5];for(var v=0;v<=4;v++){o.x.fillText(Math.round(z[2]*v/4)+(v===4?' '+z[3]:''),z[4],B-(B-Tt)*v/4)}});
  $('esDyP').textContent=T.peak+': '+Math.round(tm/1.15)+' N·m @ '+ti+' '+T.rpm+' · '+Math.round(pm/1.15)+' kW ('+Math.round(pm/1.15*HPK)+' '+T.hp+') @ '+pi+' '+T.rpm}
function fire(){var o=cvs('esFo');if(!G){msg(o,T.wait);return}var n=G.P.length,cx=o.w/2,cy=o.h/2,R=Math.max(8,Math.min(o.w,o.h)/2-22),ord=FIRE.order?FIRE.order.split('-').map(Number):G.P.map(function(p,i){return i+1});
  o.x.strokeStyle='#2a3d45';o.x.lineWidth=2;o.x.beginPath();o.x.arc(cx,cy,R,0,7);o.x.stroke();o.x.textAlign='center';o.x.font='600 13px Inter,system-ui,sans-serif';
  ord.forEach(function(c,k){var a=-Math.PI/2+2*Math.PI*k/ord.length,x=cx+Math.cos(a)*R,y=cy+Math.sin(a)*R,p=G.P[c-1],on=p&&p.lit;
    o.x.fillStyle=on?'#fb923c':'#1d2c33';o.x.beginPath();o.x.arc(x,y,on?15:12,0,7);o.x.fill();o.x.strokeStyle=on?'#fde68a':'#3c5560';o.x.stroke();o.x.fillStyle=on?'#111':'#cfe3ea';o.x.fillText(c,x,y+1)});}
function temps(){var o=cvs('esCt');if(!G){msg(o,T.wait);return}var n=G.P.length,L=40,Tt=8,R=o.w-8,B=o.h-22,w=(R-L)/n,top=2500;o.x.textAlign='right';o.x.fillStyle='#6f8a94';
  [0,500,1000,1500,2000,2500].forEach(function(t){var y=B-(B-Tt)*t/top;gl(o,L,y,R,y);o.x.fillText(t+'°',L-4,y)});o.x.textAlign='center';
  G.P.forEach(function(p,i){var tc=Math.max(0,p.T-273),h=(B-Tt)*Math.min(1,tc/top);o.x.fillStyle=heatCol(p.T,1);o.x.fillRect(L+i*w+w*0.18,B-h,w*0.64,h);o.x.fillStyle='#8fa6af';o.x.fillText(i+1,L+i*w+w/2,B+11)})}
var FLASH={};   // cylinder -> time of its last spark, so short burns still show
function firingIn(fi){if(!G)return;var now=performance.now();if(fi)for(var q=0;q<fi.length;q++){FIRE.ev.push(fi[q]);FLASH[fi[q]]=now}while(FIRE.ev.length>64)FIRE.ev.shift();
  var n=G.P.length,e=FIRE.ev;if(n<2)FIRE.order='1';else{for(var j=e.length-n;j>=0;j--)if(e[j]===1){var seq=e.slice(j,j+n),ok=seq.length===n&&new Set(seq).size===n;if(ok){FIRE.order=seq.join('-');break}}}
  var t=$('esFoT');if(t&&FIRE.order)t.textContent=FIRE.order}
function panels(){if($('esPv').clientWidth<40)return;pv();pa();fl();dynoChart();fire();temps()}
function loop(){tach();view();if(++frameN%3===0)panels();requestAnimationFrame(loop)}
/* ---- messages from the engine ---- */
var ESLOG=[];function elog(){var a=[].slice.call(arguments);a.unshift(Math.round(performance.now()));ESLOG.push(a);if(ESLOG.length>80)ESLOG.shift()}
function onMsg(e){var d=e.data;if(d.t==='pong'){pongAt=performance.now();return}if(d.t!=='stat'&&d.t!=='geom'&&d.t!=='audio'&&d.t!=='prog')elog(d.t);
  if(d.t==='prog'){if(!info&&!restartPath){st.textContent=T.dl.replace('{p}',Math.round(d.p*100));$('esPb').style.setProperty('--p',(d.p*100).toFixed(1)+'%');$('esPb').classList.add('on')}return}
  if(d.t==='ready'){$('esPb').classList.remove('on');if(restartPath){var rp=restartPath;restartPath=null;cur=rp;W.postMessage({t:'pick',path:rp});return}st.textContent=T.ready;$('esStart').disabled=false}
  else if(d.t==='loaded'){if(d.rc){st.textContent=T.failed;return}info=d;G=null;VB=null;MT={idle:-1,steady:-1,go:-1};SC={cur:[],prev:[],lastA:-1,vmin:1,vmax:0,pmax:2e5};FIRE={ev:[],last:{},order:''};fuelPrev=null;started=true;$('esOff').disabled=false;
    holdOn=dynoOn=false;['esHo','esDy','esCl2'].forEach(function(x){$(x).setAttribute('aria-pressed','false')});   // a new engine starts with these off (bridge.cpp es_load)

    st.textContent=d.name+' · '+d.cyl+' '+T.cyl+' · '+fmt(d.disp,1)+' L · '+T.redline+' '+Math.round(d.red)+' '+T.rpm;
    W.postMessage({t:'ignition',v:1});W.postMessage({t:'throttle',v:thrSlider});crank()}
  else if(d.t==='audio'){Q.push(d.f);qn+=d.f.length;while(qn>44100*0.25&&Q.length>1){qn-=Q[0].length-qi;Q.shift();qi=0}if(ac&&ac.state==='suspended'&&!st.dataset.tap){st.dataset.tap=1;st.textContent+=' — '+T.tap}}
  else if(d.t==='warn'){if(window.console)console.warn('engine worker: '+d.e)}
  else if(d.t==='crash'){st.textContent='⚠️ '+T.crash;st.classList.add('warn')}
  else if(d.t==='geom'){G=parseGeom(d.g);if(d.sc)scopeIn(d.sc);firingIn(d.fi)}
  else if(d.t==='stat'){if(!S.simT||Math.floor(d.simT)!==Math.floor(S.simT||0))elog('stat',Math.round(d.simT*100)/100,Math.round(d.rpm));S=d;lastStat=performance.now();if(d.rpm>300)restarts=0;crankTick(d);if(Date.now()-qSaved>5000&&info){qSaved=Date.now();try{localStorage.setItem('es_quality',String(Math.min(1,d.q+0.05)))}catch(e){}}$('esRpm').textContent=Math.round(d.rpm);$('esGear').textContent=$('esGear2').textContent=d.gear<0?T.neutral:d.gear+1;
    $('esKmh').textContent=$('esMk').textContent=Math.round(d.kmh);$('esMr').textContent=Math.round(d.rpm);$('esMap').textContent=Math.round(d.map);$('esTq').textContent=Math.round(Math.max(0,d.tq));$('esKw').textContent=Math.round(Math.max(0,d.kw));$('esHp').textContent='kW · '+Math.round(Math.max(0,d.kw)*HPK)+' '+T.hp;
    // dyno curve: only once the dyno has caught the engine (speeds agree), averaged per 100 rpm
    if(d.dyno&&d.rpm>300&&Date.now()-dynoAt>1500&&Math.abs(d.rpm-d.dynoRpm)<Math.max(120,d.rpm*0.04)){var bk=Math.round(d.rpm/100)*100,dd=DY[cur]=DY[cur]||{},o=dd[bk];
      dd[bk]=o?[o[0]*0.8+Math.max(0,d.tq)*0.2,o[1]*0.8+Math.max(0,d.kw)*0.2]:[Math.max(0,d.tq),Math.max(0,d.kw)];dySave()}
    var now=performance.now();if(fuelPrev!==null&&now-fuelT>500){var r=(d.fuel-fuelPrev)/((now-fuelT)/3.6e6);if(r>=0)fuelRate=fuelRate*0.7+r*0.3;fuelPrev=d.fuel;fuelT=now}else if(fuelPrev===null){fuelPrev=d.fuel;fuelT=now}
    $('esAfr').textContent=d.afr>0&&d.afr<60?fmt(d.afr,1):'—';$('esO2').textContent=fmt(Math.max(0,d.o2*100),1);$('esAdv').textContent=fmt(d.adv,0);$('esFu').textContent=fmt(d.fuel,3);$('esFr').textContent=fmt(fuelRate,1);
    $('esCl').textContent=Math.round(d.clutch*100);$('esQ').textContent=Math.round(d.q*100);$('esQ').parentNode.classList.toggle('low',d.q<0.95);
    if(dynoOn&&!d.dyno&&Date.now()-dynoAt>800){dynoOn=false;$('esDy').setAttribute('aria-pressed','false')}
    if(info&&d.ign&&d.rpm<60&&!starting&&!stalled){stalled=true;lastName=st.textContent;st.textContent='⚠️ '+T.stalled;st.classList.add('warn')}
    else if(stalled&&d.rpm>300){stalled=false;st.textContent=lastName;st.classList.remove('warn')}
    msCheck(d)}}
W.onmessage=onMsg;W.onerror=function(){st.textContent=T.nowasm};
W.postMessage({t:'hint',q:q0});
// watchdog: if the engine sends nothing for 4 s (page visible, engine running), ask it "are you alive?" (ping). Only if it
// does not answer within 3 s is it really stuck: then a fresh engine worker starts with the same engine. A busy PAGE can
// also delay the engine's messages, so a late check of the page's own timer never counts. Never more than 3 restarts
// in a row: then the page says so.
var lastStat=0,restartPath=null,restarts=0,pingAt=0,pongAt=0,wdT=performance.now();
setInterval(function(){var now=performance.now(),late=now-wdT>1800;wdT=now;
  if(!info||!cur||document.hidden||!lastStat||restartPath||now-lastStat<4000){pingAt=0;return}
  if(late)return;                                                     // the page itself was busy: messages may just be waiting
  if(!pingAt){pingAt=now;W.postMessage({t:'ping'});return}
  if(pongAt>pingAt){pingAt=0;lastStat=now;W.postMessage({t:'pause',v:false});return}   // alive (maybe a stray pause): carry on
  if(now-pingAt<3000)return;
  pingAt=0;elog('restart',restarts);
  if(++restarts>3){st.textContent='⚠️ '+T.crash;st.classList.add('warn');lastStat=0;return}
  try{W.terminate()}catch(x){}W=new Worker(D.wk);W.onmessage=onMsg;W.onerror=function(){st.textContent=T.nowasm};W.postMessage({t:'hint',q:q0});
  restartPath=cur;info=null;G=null;VB=null;lastStat=0;st.textContent=T.restart;if(window.ESIM)ESIM.worker=W;
  if(node&&node.port){wlSent=false;var ch=new MessageChannel();node.port.postMessage({port:ch.port1},[ch.port1]);wlPort=ch.port2;link()}},1000);
// page hidden (other tab, phone locked): pause the engine and the sound, so no battery is used
document.addEventListener('visibilitychange',function(){var h=document.hidden;W.postMessage({t:'pause',v:h});if(ac){if(h)ac.suspend();else ac.resume().then(link)}});
/* ---- controls ---- */
// Start: the starter keeps turning until the engine catches (big aircraft engines need several seconds), max 12 s.
// Times are SIMULATED seconds (d.simT from the worker): on a slow device the simulation runs slower than the clock.
var starting=false,cranking=false,crankT0=-1,caughtT=-1;
function crank(){starting=true;cranking=true;crankT0=-1;caughtT=-1;W.postMessage({t:'starter',v:1})}
function crankTick(d){if(!cranking)return;var t=d.simT||0;if(crankT0<0)crankT0=t;if(d.rpm>450){if(caughtT<0)caughtT=t}else caughtT=-1;
  if((caughtT>=0&&t-caughtT>0.4)||t-crankT0>12){W.postMessage({t:'starter',v:0});cranking=false;setTimeout(function(){starting=false},1500)}}
function thr(){var v=thrKey!==null?thrKey:thrSlider;W.postMessage({t:'throttle',v:v});$('esThrV').textContent=Math.round(v*100)+'%'}
var cur=null;
$('esStart').onclick=function(){audio();if(ac)ac.resume();var p=$('esEng').value;if(p!==cur){cur=p;started=false;st.textContent=T.loading;W.postMessage({t:'pick',path:p})}else{W.postMessage({t:'ignition',v:1});crank()}};
$('esEng').onchange=function(){if(cur)$('esStart').click()};
$('esOff').onclick=function(){W.postMessage({t:'ignition',v:0})};
$('esThr').oninput=function(){thrSlider=this.value/100;thr()};
$('esVol').oninput=function(){if(gain)gain.gain.value=this.value/100};
document.querySelectorAll('.es-k').forEach(function(b){var v=+b.dataset.thr/100;
  b.addEventListener('pointerdown',function(){thrKey=v;thr()});['pointerup','pointerleave','pointercancel'].forEach(function(ev){b.addEventListener(ev,function(){if(thrKey===v){thrKey=null;thr()}})})});
function gear(g){var n=info?info.gears:6;g=Math.max(-1,Math.min(n-1,g));W.postMessage({t:'gear',v:g})}
$('esGu').onclick=function(){gear(S.gear+1)};$('esGd').onclick=function(){gear(S.gear-1)};$('esGn').onclick=function(){gear(-1)};
var cl=$('esCl2');cl.onclick=function(){var on=cl.getAttribute('aria-pressed')!=='true';cl.setAttribute('aria-pressed',on);W.postMessage({t:'clutch',v:on?0:1})};
function dyno(){dynoOn=!dynoOn;dynoAt=Date.now();$('esDy').setAttribute('aria-pressed',dynoOn);W.postMessage({t:'dyno',v:dynoOn})}
function hold(){holdOn=!holdOn;$('esHo').setAttribute('aria-pressed',holdOn);W.postMessage({t:'hold',v:holdOn,rpm:S.rpm})}
$('esDy').onclick=dyno;$('esHo').onclick=hold;
$('esDyClr').onclick=function(){DY[cur]={};$('esDyP').textContent=''};$('esFuR').onclick=function(){W.postMessage({t:'fuelreset'});fuelPrev=null;fuelRate=0};
var KT={KeyQ:0.01,KeyW:0.1,KeyE:0.2,KeyR:1};
document.addEventListener('keydown',function(e){var tg=e.target;if(tg&&/INPUT|SELECT|TEXTAREA/.test(tg.tagName)&&tg.type!=='range')return;if(e.ctrlKey||e.metaKey||e.altKey)return;
  if(KT[e.code]!==undefined){thrKey=KT[e.code];thr();e.preventDefault()}
  else if(e.repeat)return;
  else if(e.code==='KeyS'&&started){starting=true;W.postMessage({t:'starter',v:1});e.preventDefault()}
  else if(e.code==='KeyA'&&started){W.postMessage({t:'ignition',v:!S.ign});e.preventDefault()}
  else if(e.code==='ArrowUp'&&started){gear(S.gear+1);e.preventDefault()}
  else if(e.code==='ArrowDown'&&started){gear(S.gear-1);e.preventDefault()}
  else if((e.code==='ShiftLeft'||e.code==='ShiftRight')&&started){W.postMessage({t:'clutch',v:0});cl.setAttribute('aria-pressed','true')}
  else if(e.code==='KeyD'&&started){dyno();e.preventDefault()}
  else if(e.code==='KeyH'&&started){hold();e.preventDefault()}});
document.addEventListener('keyup',function(e){if(KT[e.code]!==undefined&&thrKey===KT[e.code]){thrKey=null;thr()}
  else if(e.code==='KeyS'){W.postMessage({t:'starter',v:0});setTimeout(function(){starting=false},1500)}else if(e.code==='ShiftLeft'||e.code==='ShiftRight'){W.postMessage({t:'clutch',v:1});cl.setAttribute('aria-pressed','false')}});
window.addEventListener('blur',function(){if(thrKey!==null){thrKey=null;thr()}});   // the key-up never comes when the window loses focus
/* ---- dyno runs kept on this device, so engines can be compared later ---- */
var dyT=0;function dySave(){var n=Date.now();if(n-dyT<2000)return;dyT=n;try{localStorage.setItem('es_dyno_v1',JSON.stringify(DY))}catch(e){}}
try{var dyS=JSON.parse(localStorage.getItem('es_dyno_v1')||'{}');Object.keys(dyS).forEach(function(k){if(dyS[k]&&typeof dyS[k]==='object')DY[k]=dyS[k]})}catch(e){}
$('esDyClr').onclick=function(){DY[cur]={};dyT=0;dySave();$('esDyP').textContent=''};
window.addEventListener('pagehide',function(){if(cur&&DY[cur]){dyT=0;dySave()}});   // the last points of a run
$('esDyCmp').onclick=function(){cmpOn=!cmpOn;this.setAttribute('aria-pressed',cmpOn);if(!cmpOn)$('esDyP').textContent='';dynoChart()};
/* ---- driving mode: picture, gauges and controls on one screen (full screen, sideways on phones) ---- */
var box=$('esTop'),drv=false,fsAsked=false;
function drive(on){drv=on;box.classList.toggle('es-drive',on);document.documentElement.classList.toggle('es-lock',on);$('esDrv').setAttribute('aria-pressed',on);
  if(on){var rq=box.requestFullscreen||box.webkitRequestFullscreen;if(rq){try{var pr=rq.call(box);fsAsked=true;if(pr&&pr.then)pr.then(function(){if(screen.orientation&&screen.orientation.lock&&innerWidth<900)screen.orientation.lock('landscape').catch(function(){})}).catch(function(){fsAsked=false})}catch(e){fsAsked=false}}}
  else{fsAsked=false;var fe=document.fullscreenElement||document.webkitFullscreenElement;if(fe){try{(document.exitFullscreen||document.webkitExitFullscreen).call(document)}catch(e){}}try{screen.orientation.unlock()}catch(e){}}
  VB=null;setTimeout(function(){VB=null},300)}
$('esDrv').onclick=function(){audio();if(ac)ac.resume();drive(!drv)};$('esDx').onclick=function(){drive(false)};
['fullscreenchange','webkitfullscreenchange'].forEach(function(ev){document.addEventListener(ev,function(){if(drv&&fsAsked&&!(document.fullscreenElement||document.webkitFullscreenElement))drive(false)})});
document.addEventListener('keydown',function(e){if(e.code==='Escape'&&drv)drive(false);else if(e.code==='KeyF'&&!e.ctrlKey&&!e.metaKey&&!/INPUT|SELECT|TEXTAREA/.test((e.target||{}).tagName||'')){drive(!drv);e.preventDefault()}});
/* ---- missions: checked on every engine report, progress kept on this device ---- */
var MS={},MT={idle:-1,steady:-1,go:-1},toastT=0;
try{MS=JSON.parse(localStorage.getItem('es_missions_v1')||'{}')||{}}catch(e){MS={}}
function msSave(){try{localStorage.setItem('es_missions_v1',JSON.stringify(MS))}catch(e){}}
function toast(txt){var t=$('esToast');t.textContent=txt;t.classList.add('on');clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove('on')},3200)}
function msShow(){var n=0;D.ms.forEach(function(nm,k){var m=MS[k],li=document.querySelector('.es-mc[data-m="'+k+'"]'),r=$('esMs'+k);li.classList.toggle('done',!!m);if(m)n++;
    r.textContent=m?('✓ '+T.ms_done+(m.best?' · '+T.ms_best+': '+fmt(m.best,1)+' s'+(m.eng?' ('+m.eng+')':''):'')):''});
  $('esMsN').textContent=n;$('esMsB').style.width=(n/D.ms.length*100)+'%'}
function done(k,val){var m=MS[k],eng=info?info.name:'';
  if(val!==undefined){if(m&&m.best&&m.best<=val)return;var rec=!!m;MS[k]={t:Date.now(),best:Math.round(val*10)/10,eng:eng};msSave();msShow();toast((rec?'🏆 '+T.ms_rec:'✅ '+T.ms_ok)+' '+D.ms[k]+' — '+fmt(val,1)+' s');return}
  if(m)return;MS[k]={t:Date.now()};msSave();msShow();toast('✅ '+T.ms_ok+' '+D.ms[k])}
function msCheck(d){if(!info||stalled)return;var t=d.simT||0,th=thrKey!==null?thrKey:thrSlider,run=d.rpm>300&&d.ign;
  if(run&&th<0.02&&!cranking){if(MT.idle<0)MT.idle=t;else if(t-MT.idle>=10)done(0)}else MT.idle=-1;
  if(run&&d.gear<0&&d.rpm>=5000)done(1);
  if(run&&d.kmh>=20&&d.gear>=0)done(2);
  if(d.kmh<0.5)MT.go=-1;else if(MT.go===-1)MT.go=t;   // the clock starts only from standing still
  if(MT.go>=0&&d.kmh>=100){done(3,t-MT.go);MT.go=-2}
  if(run&&d.gear>=3&&d.kmh>60)done(4);
  if(run&&!holdOn&&!d.dyno&&Math.abs(d.rpm-3000)<=150){if(MT.steady<0)MT.steady=t;else if(t-MT.steady>=5)done(5)}else MT.steady=-1;
  if(dySpan(DY[cur])>=2000)done(6);
  if(Object.keys(DY).filter(function(p){return dySpan(DY[p])>=1500}).length>=2&&cmpOn)done(7);
  if(run&&cur&&/radial|merlin/i.test(cur))done(8)}
$('esMsR').onclick=function(){if(confirm(T.ms_sure)){MS={};msSave();msShow()}};
msShow();
window.ESIM={log:function(){return ESLOG},drive:drive,missions:function(){return MS},geom:function(){return G},worker:W,state:function(){return S},info:function(){return info},queued:function(){return qn},linked:function(){return wlSent}};
loop();
})();
"""

