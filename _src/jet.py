# Jet engine simulator (games/jet-engine/), 4 languages. Our own simplified model of a small single-spool turbojet
# (about the size of the engines in light jet trainers), written for lessons: start sequence, idle, throttle,
# afterburner, digital (FADEC) versus mechanical fuel control, surge, hung start, overheating, fuel use. No server,
# no data: everything runs in the browser. The physics (MODEL below) is plain JS so it can be tested in Node
# (portal/tests/unit/jet_test.js). Numbers are rounded teaching values, not a manufacturer's data.
import json

SUB = "games/jet-engine/"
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
 "e3h": L("3. Pompaj", "3. Surge", "3. Помпаж", "3. Помпаж"),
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
function draw(dt){
  var W=cv.clientWidth,H=cv.clientHeight,dk=dark(),cy=H*0.5,x0=W*0.04,L=W*0.70,rad=H*0.34;
  cx.clearRect(0,0,W,H);
  angle+=S.n*dt*3.2;
  // exhaust plume
  var xn=x0+L,len=(S.lit?40+S.thrust*14:0)*(W/900);
  if(len>2){var g=cx.createLinearGradient(xn,0,xn+len,0);
    g.addColorStop(0,S.ab?'rgba(255,170,60,.95)':'rgba(255,140,60,'+Math.min(.85,.2+S.t4/1600)+')');g.addColorStop(.5,S.ab?'rgba(255,90,40,.6)':'rgba(120,160,255,.25)');g.addColorStop(1,'rgba(120,160,255,0)');
    cx.fillStyle=g;cx.beginPath();var hh=rad*(S.ab?0.62:0.5);cx.moveTo(xn,cy-hh);cx.quadraticCurveTo(xn+len*0.6,cy-hh*(0.8+Math.random()*0.1),xn+len,cy);cx.quadraticCurveTo(xn+len*0.6,cy+hh*(0.8+Math.random()*0.1),xn,cy+hh);cx.fill();
    if(S.ab){cx.fillStyle='rgba(255,255,220,.55)';for(var d=1;d<5;d++){var dx=xn+len*d*0.17;cx.beginPath();cx.ellipse(dx,cy,8*(W/900),hh*0.35*(1-d*0.15),0,0,7);cx.fill()}}}
  // casing
  cx.lineWidth=2;cx.strokeStyle=dk?'#7fa6b3':'#3c5560';cx.fillStyle=dk?'#16303a':'#e9f0f2';
  cx.beginPath();cx.moveTo(x0,cy-rad*1.05);cx.lineTo(x0+L*0.18,cy-rad);cx.lineTo(x0+L*0.55,cy-rad*0.92);cx.lineTo(x0+L*0.8,cy-rad*0.88);cx.lineTo(x0+L,cy-rad*(S.ab?0.62:0.5));
  cx.lineTo(x0+L,cy+rad*(S.ab?0.62:0.5));cx.lineTo(x0+L*0.8,cy+rad*0.88);cx.lineTo(x0+L*0.55,cy+rad*0.92);cx.lineTo(x0+L*0.18,cy+rad);cx.lineTo(x0,cy+rad*1.05);cx.closePath();cx.fill();cx.stroke();
  // flowing air
  var spd=(0.05+S.n*1.4)*dt;cx.fillStyle=dk?'rgba(160,210,230,.55)':'rgba(40,110,140,.45)';
  parts.forEach(function(p){p.x+=spd*(0.6+p.y*0.6);if(p.x>1){p.x-=1;p.y=Math.random()}var px=x0+p.x*L,yy=(p.y-0.5)*2,sq=px<x0+L*0.55?1-0.25*(px-x0)/(L*0.55):0.75;cx.fillRect(px,cy+yy*rad*0.8*sq,3,1.5)});
  // shaft
  cx.fillStyle=dk?'#5d7c87':'#8aa0a8';cx.fillRect(x0+L*0.08,cy-4,L*0.62,8);
  // compressor: 7 rows of blades, shorter as the air is squeezed
  for(var k=0;k<7;k++){var bx=x0+L*(0.09+k*0.06),bh=rad*(0.92-k*0.06);blades(bx,bh,k,dk?'#9fd3e3':'#0b5f78')}
  // combustor
  var cxs=x0+L*0.53,cw=L*0.16;cx.fillStyle=S.lit?heat(S.t4):(dk?'#22373f':'#cfd9dc');
  [-1,1].forEach(function(sg){cx.beginPath();cx.ellipse(cxs+cw/2,cy+sg*rad*0.5,cw/2,rad*0.28,0,0,7);cx.fill()});
  if(S.lit){cx.globalAlpha=0.35+0.3*Math.random();cx.fillStyle='#ffd27a';[-1,1].forEach(function(sg){cx.beginPath();cx.ellipse(cxs+cw*0.55,cy+sg*rad*0.5,cw*0.35,rad*0.15,0,0,7);cx.fill()});cx.globalAlpha=1}
  // turbine: 2 rows, glowing with heat
  for(var k2=0;k2<2;k2++)blades(x0+L*(0.74+k2*0.05),rad*0.78,k2+3,S.lit?heat(S.t4*0.92):(dk?'#9fd3e3':'#7a5a3a'));
  // surge flash at the inlet
  if(flash>0){cx.fillStyle='rgba(255,200,80,'+flash+')';cx.beginPath();cx.ellipse(x0,cy,rad*0.5*(1+flash),rad*1.1,0,0,7);cx.fill();flash=Math.max(0,flash-dt*2.5)}
  // labels
  cx.font='600 '+Math.max(10,Math.min(13,W/70))+'px Inter,system-ui,sans-serif';cx.textAlign='center';cx.fillStyle=dk?'#cfe3ea':'#13232b';
  [[0.04,T.inlet],[0.27,T.comp],[0.61,T.comb],[0.77,T.turb],[0.95,T.noz]].forEach(function(a){cx.fillText(a[1],x0+L*a[0],cy+rad*1.05+18)});
}
// one row of blades seen from the side: blades going round look like lines moving up and down
function blades(x,h,k,col){var c=cv.clientHeight*0.5,n=9,ph=angle/6+k*0.37;cx.strokeStyle=col;cx.lineWidth=2.2;
  for(var j=0;j<n;j++){var a=2*Math.PI*(j/n+ph),y=Math.cos(a),z=Math.sin(a);if(z<0)continue;
    cx.globalAlpha=0.3+0.7*z;cx.beginPath();cx.moveTo(x-3,c-h*y);cx.lineTo(x+3,c-h*y*0.82);cx.stroke()}
  cx.globalAlpha=0.3;cx.beginPath();cx.moveTo(x,c-h);cx.lineTo(x,c+h);cx.stroke();cx.globalAlpha=1}
/* ----- gauges ----- */
function gauge(id,frac,red,txt,sub){var el=$(id);if(!el)return;var a=Math.max(0,Math.min(1,frac));
  el.querySelector('.je-arc').setAttribute('stroke-dashoffset',(1-a)*188.5);el.classList.toggle('red',!!red);el.querySelector('b').textContent=txt;el.querySelector('small').textContent=sub}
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
  $('jeStart').disabled=S.lit||S.starter||S.burnt||S.fuel<=0;$('jeStop').disabled=!S.fuelOn&&!S.lit;
  $('jePlaV').textContent=Math.round(C.pla*100)+'%';
}
document.querySelectorAll('.je-dial').forEach(function(d){d.outerHTML='<svg viewBox="0 0 80 50" aria-hidden="true"><path d="M10 45 A30 30 0 1 1 70 45" class="je-bg"/><path d="M10 45 A30 30 0 1 1 70 45" class="je-arc" stroke-dasharray="188.5" stroke-dashoffset="188.5"/></svg>'});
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
function advance(sec){var ev=[];while(sec>0){var h=Math.min(0.002,sec);ev=ev.concat(M.step(S,C,h));sec-=h;
  if(!HIST.length||S.time-HIST[HIST.length-1].tt>0.1)HIST.push({tt:S.time,n:S.n,t:S.t4,f:S.thrust})}
  while(HIST.length&&S.time-HIST[0].tt>30)HIST.shift();
  ev.forEach(function(e){if(e==='surge'){flash=1;bang()}});return ev}
function frame(ts){var dt=last?Math.min(0.05,(ts-last)/1000):0.016;last=ts;
  if(keyUp)setPla(C.pla+dt*0.6);if(keyDown)setPla(C.pla-dt*0.6);
  advance(dt);draw(dt);ui();chart();soundTick();requestAnimationFrame(frame)}
/* ----- controls ----- */
function setPla(v){C.pla=Math.max(0,Math.min(1,v));$('jePla').value=Math.round(C.pla*100)}
$('jePla').addEventListener('input',function(){C.pla=this.value/100});
$('jeStart').onclick=function(){M.start(S)};$('jeStop').onclick=function(){M.stop(S)};
$('jeReset').onclick=function(){S=M.fresh();HIST=[];setPla(0);C.abReq=false;$('jeAb').checked=false};
$('jeAb').onchange=function(){C.abReq=this.checked};
document.querySelectorAll('input[name=jeMode]').forEach(function(r){r.onchange=function(){C.mode=this.value}});
$('jeCut').addEventListener('input',function(){C.cutout=this.value/100;$('jeCutV').textContent=this.value+'%'});
$('jeSnd').onchange=function(){sound(this.checked)};
document.addEventListener('keydown',function(e){if(/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName)&&e.target.type!=='range')return;
  if(e.key==='ArrowUp'){keyUp=true;e.preventDefault()}else if(e.key==='ArrowDown'){keyDown=true;e.preventDefault()}else if(e.key==='s'||e.key==='S')M.start(S);else if(e.key==='x'||e.key==='X')M.stop(S)});
document.addEventListener('keyup',function(e){if(e.key==='ArrowUp')keyUp=false;if(e.key==='ArrowDown')keyDown=false});
// experiments: put the engine in the right state
function setMode(m){C.mode=m;document.querySelector('input[name=jeMode][value='+m+']').checked=true}
function setCut(v){C.cutout=v/100;$('jeCut').value=v;$('jeCutV').textContent=v+'%'}
function toIdle(){S=M.fresh();HIST=[];M.start(S);var k=0;while(k++<400&&!(S.lit&&Math.abs(S.n-M.N_IDLE)<0.01&&!S.starter))advance(0.05)}
var SETUP={1:function(){S=M.fresh();HIST=[];setMode('fadec');setCut(45);setPla(0)},2:function(){S=M.fresh();HIST=[];setMode('mech');setCut(30);setPla(0)},
  3:function(){setMode('mech');setCut(45);setPla(0);toIdle()},4:function(){setMode('fadec');setCut(45);setPla(0);toIdle();setPla(1);advance(8)},5:function(){setMode('fadec');setCut(45);setPla(0);toIdle()}};
document.querySelectorAll('[data-exp]').forEach(function(b){b.onclick=function(){C.abReq=false;$('jeAb').checked=false;SETUP[b.dataset.exp]();document.getElementById('jeTop').scrollIntoView({behavior:'smooth',block:'start'})}});
window.JETSIM={state:function(){return S},ctrl:C,advance:advance,start:function(){return M.start(S)},setPla:setPla};
ui();requestAnimationFrame(frame);
})();
"""


def _gauge(gid, label):
    # the dial itself is added by the script (the site build would turn a repeated inline SVG into a shared icon)
    return f'<div class="je-g" id="{gid}"><span class="je-dial"></span><span class="je-gl">{label}</span><b>—</b><small></small></div>'


def body(i, lang):
    t = {k: v[i] for k, v in T.items()}
    js_t = {k: t[k] for k in t if k.startswith("m_") or k in ("inlet", "comp", "comb", "turb", "noz", "rpm")}
    lamps = "".join(f'<span class="je-lamp{c}" id="{lid}">{t[k]}</span>' for lid, k, c in
                    (("jlS", "l_start", ""), ("jlI", "l_ign", ""), ("jlR", "l_run", " ok"), ("jlA", "l_ab", " ab"), ("jlH", "l_hot", " bad"), ("jlU", "l_surge", " bad"), ("jlF", "l_fuel", " bad")))
    gauges = "".join(_gauge(g, t[k]) for g, k in (("jgN", "g_n"), ("jgT", "g_egt"), ("jgF", "g_thr"), ("jgW", "g_ff"), ("jgK", "g_fuel"), ("jgS", "g_sfc")))
    exps = "".join(f'<li class="je-exp"><div><h3>{t[f"e{n}h"]}</h3><p>{t[f"e{n}p"]}</p></div><button class="btn s" type="button" data-exp="{n}">🧪 {t["setup"]}</button></li>' for n in range(1, 6))
    how = "".join(f'<li><span class="je-hn">{n}</span><b>{t[f"how{n}"]}</b><p>{t[f"how{n}p"]}</p></li>' for n in range(1, 5))
    words = "".join(f'<li>{t[f"w{n}"]}</li>' for n in range(1, 6))
    data = json.dumps({"t": js_t, "lang": lang}, ensure_ascii=False, separators=(",", ":"))
    return (f'<p class="lead2">{t["lead"]}</p>'
            f'<div class="je" id="jeTop"><noscript><p>{t["nojs"]}</p></noscript>'
            f'<div class="je-stage"><canvas id="jeCv" class="je-cv" role="img" aria-label="{NAME[i]}"></canvas>'
            f'<p class="je-msg" id="jeMsg" role="status" aria-live="polite"></p><div class="je-lamps">{lamps}</div></div>'
            f'<div class="je-gauges">{gauges}</div>'
            f'<div class="je-panel">'
            f'<div class="je-btns"><button class="btn p" type="button" id="jeStart">🔑 {t["start"]}</button><button class="btn s" type="button" id="jeStop">⏹ {t["stop"]}</button>'
            f'<button class="btn s" type="button" id="jeReset">↺ {t["reset"]}</button><label class="je-snd"><input type="checkbox" id="jeSnd"> 🔊 {t["sound"]}</label></div>'
            f'<label class="je-thr"><span>{t["throttle"]}: <b id="jePlaV">0%</b></span><input type="range" id="jePla" min="0" max="100" value="0" step="1" aria-label="{t["throttle"]}">'
            f'<span class="je-scale"><span>{t["idle"]}</span><span>{t["max"]}</span><span class="je-abz">{t["ab"]}</span></span></label>'
            f'<div class="je-opts"><fieldset><legend>{t["ctrl"]}</legend>'
            f'<label class="je-rad"><input type="radio" name="jeMode" value="fadec" checked><span><b>{t["fadec"]}</b><small>{t["fadec_p"]}</small></span></label>'
            f'<label class="je-rad"><input type="radio" name="jeMode" value="mech"><span><b>{t["mech"]}</b><small>{t["mech_p"]}</small></span></label></fieldset>'
            f'<div class="je-o2"><label class="je-chk"><input type="checkbox" id="jeAb"><span><b>🔥 {t["ab"]}</b><small>{t["ab_p"]}</small></span></label>'
            f'<label class="je-cut"><span><b>{t["cutout"]}: <span id="jeCutV">45%</span></b><small>{t["cutout_p"]}</small></span><input type="range" id="jeCut" min="25" max="60" value="45" aria-label="{t["cutout"]}"></label></div></div>'
            f'<p class="je-keys">⌨️ {t["keys"]}</p></div>'
            f'<div class="je-chartbox"><div class="je-ch-h"><b>📈 {t["chart"]}</b><span class="je-key n">{t["g_n"]}</span><span class="je-key t">{t["g_egt"]}</span><span class="je-key f">{t["g_thr"]}</span></div><canvas id="jeChart" class="je-chart" aria-hidden="true"></canvas></div>'
            f'</div>'
            f'<section class="je-sec"><h2>🧪 {t["exp_h"]}</h2><p>{t["exp_p"]}</p><ol class="je-exps">{exps}</ol></section>'
            f'<section class="je-sec"><h2>✈️ {t["how_h"]}</h2><ol class="je-how">{how}</ol><h3>📖 {t["words_h"]}</h3><ul class="je-words">{words}</ul><p class="je-note">ℹ️ {t["note"]}</p></section>'
            f'<script>var JETD={data};</script><script>{MODEL}</script><script>{APP}</script>')
