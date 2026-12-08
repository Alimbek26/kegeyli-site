# Biology game (games/bio/): tap the right part of a cell or the human body on a drawn diagram.
# Timed game runs on the shared quiz engine (quizkit.py, "html" questions); below it an Explore mode
# (tap any part → name and job). Leaderboard ids bio-animal / bio-plant / bio-body: portal/sql/41-game-bio.sql.
import json as _j
import math as _m
import quizkit as QK

L = lambda a, b, c, d: (a, b, c, d)

BIO = dict(sub="games/bio/",
  name=L("Biologiya: kletka hám dene", "Biology: cells & body", "Biologiya: hujayra va tana", "Биология: клетка и тело"),
  desc=L("Haywan hám ósimlik kletkasınıń bólimlerin hám adam organların súwrette tap. 60 sekundlıq oyın, úyreniw rejimi, reyting.",
         "Find the parts of animal and plant cells and the organs of the human body on a diagram. 60-second game, explore mode and leaderboard.",
         "Hayvon va o‘simlik hujayrasi qismlarini hamda inson a’zolarini rasmda top. 60 soniyalik o‘yin, o‘rganish rejimi, reyting.",
         "Найди части животной и растительной клетки и органы человека на рисунке. 60-секундная игра, режим изучения и рейтинг."))

# ------------------------------------------------------------------ names and jobs (4 languages)
P = {
 "mem": (L("Kletka membranası", "Cell membrane", "Hujayra membranasi", "Клеточная мембрана"),
         L("Kletkanı qorshap turadı hám oǵan ne kiretuǵının, ne shıǵatuǵının basqaradı.", "Surrounds the cell and controls what goes in and out.",
           "Hujayrani o‘rab turadi va unga nima kirib-chiqishini boshqaradi.", "Окружает клетку и контролирует, что входит и выходит.")),
 "cyt": (L("Sitoplazma", "Cytoplasm", "Sitoplazma", "Цитоплазма"),
         L("Kletka ishin toltırıp turatuǵın suyıqlıq: kóp ximiyalıq reakciyalar usı jerde júredi.", "Jelly-like fluid that fills the cell; many chemical reactions happen here.",
           "Hujayra ichini to‘ldiruvchi suyuqlik: ko‘p kimyoviy reaksiyalar shu yerda boradi.", "Вязкая среда внутри клетки; здесь идут многие химические реакции.")),
 "nuc": (L("Yadro", "Nucleus", "Yadro", "Ядро"),
         L("DNK saqlanadı hám kletkanıń barlıq jumısın basqaradı.", "Stores DNA and controls everything the cell does.",
           "DNK saqlanadi va hujayraning barcha faoliyatini boshqaradi.", "Хранит ДНК и управляет всей работой клетки.")),
 "nlo": (L("Yadrosha", "Nucleolus", "Yadrocha", "Ядрышко"),
         L("Yadro ishindegi bólim: ribosomalar usı jerde jasaladı.", "Part inside the nucleus where ribosomes are made.",
           "Yadro ichidagi qism: ribosomalar shu yerda hosil bo‘ladi.", "Часть ядра, где образуются рибосомы.")),
 "mit": (L("Mitoxondriya", "Mitochondrion", "Mitoxondriya", "Митохондрия"),
         L("Kletkanıń «elektr stanciyası»: azıqtan energiya (ATF) aladı.", "The cell’s “power station”: releases energy (ATP) from food.",
           "Hujayraning «elektr stansiyasi»: oziqdan energiya (ATF) hosil qiladi.", "«Электростанция» клетки: получает энергию (АТФ) из питательных веществ.")),
 "rer": (L("Dánli endoplazmalıq tor", "Rough endoplasmic reticulum", "Donador endoplazmatik to‘r", "Шероховатая ЭПС"),
         L("Ústinde ribosomalar bar: beloklardı jasaydı hám tasıydı.", "Covered in ribosomes: makes and transports proteins.",
           "Ustida ribosomalar bor: oqsillarni hosil qiladi va tashiydi.", "Покрыта рибосомами: синтезирует и переносит белки.")),
 "ser": (L("Tegis endoplazmalıq tor", "Smooth endoplasmic reticulum", "Silliq endoplazmatik to‘r", "Гладкая ЭПС"),
         L("Maylardı (lipidlerdi) jasaydı hám zıyanlı zatlardı zıyansızlandıradı.", "Makes fats (lipids) and breaks down harmful substances.",
           "Yog‘larni (lipidlarni) hosil qiladi va zararli moddalarni zararsizlantiradi.", "Синтезирует жиры (липиды) и обезвреживает вредные вещества.")),
 "gol": (L("Golji apparatı", "Golgi apparatus", "Golji apparati", "Аппарат Гольджи"),
         L("Kletkanıń «pochtası»: beloklardı qaplap, kerekli jerge jiberedi.", "The cell’s “post office”: packs proteins and sends them where they are needed.",
           "Hujayraning «pochtasi»: oqsillarni qadoqlab, kerakli joyga jo‘natadi.", "«Почта» клетки: упаковывает белки и отправляет их по назначению.")),
 "lys": (L("Lizosoma", "Lysosome", "Lizosoma", "Лизосома"),
         L("Fermentler menen eskirgen bólimlerdi hám mikroblardı bóleklep jiberedi.", "Uses enzymes to break down worn-out parts and germs.",
           "Fermentlar yordamida eskirgan qismlar va mikroblarni parchalaydi.", "Ферментами расщепляет старые части клетки и микробы.")),
 "rib": (L("Ribosomalar", "Ribosomes", "Ribosomalar", "Рибосомы"),
         L("Eń kishkene organoidlar: aminokislotalardan belok jıynaydı.", "Tiny organelles that build proteins from amino acids.",
           "Eng kichik organoidlar: aminokislotalardan oqsil yig‘adi.", "Крошечные органоиды, собирающие белки из аминокислот.")),
 "cen": (L("Kletka orayı (sentriolalar)", "Centrosome (centrioles)", "Hujayra markazi (sentriolalar)", "Клеточный центр (центриоли)"),
         L("Kletka bólingende xromosomalardı ekige ajıratıwǵa járdem beredi.", "Helps pull the chromosomes apart when the cell divides.",
           "Hujayra bo‘linayotganda xromosomalarni ajratishga yordam beradi.", "Помогает разводить хромосомы при делении клетки.")),
 "wal": (L("Kletka diywalı", "Cell wall", "Hujayra devori", "Клеточная стенка"),
         L("Sellyulozadan turatuǵın bekkem qabat: kletkaǵa forma beredi hám qorǵaydı.", "Strong layer made of cellulose: gives the cell its shape and support.",
           "Sellyulozadan iborat mustahkam qavat: hujayraga shakl beradi va himoya qiladi.", "Прочный слой из целлюлозы: придаёт клетке форму и защищает её.")),
 "vac": (L("Oraylıq vakuola", "Central vacuole", "Markaziy vakuola", "Центральная вакуоль"),
         L("Kletka shirası menen tolı úlken qaltasha: suwdı saqlaydı hám kletkanı tıǵız etip turadı.", "Large sac of cell sap: stores water and keeps the cell firm.",
           "Hujayra shirasi bilan to‘la katta pufak: suvni saqlaydi va hujayrani tarang tutadi.", "Большой пузырь с клеточным соком: запасает воду и держит клетку упругой.")),
 "chl": (L("Xloroplast", "Chloroplast", "Xloroplast", "Хлоропласт"),
         L("Xlorofill bar: quyash nurı menen fotosintez arqalı azıq jasaydı.", "Contains chlorophyll: makes food by photosynthesis using sunlight.",
           "Xlorofill bor: quyosh nuri yordamida fotosintez orqali oziq hosil qiladi.", "Содержит хлорофилл: создаёт питательные вещества фотосинтезом.")),
 "er": (L("Endoplazmalıq tor", "Endoplasmic reticulum", "Endoplazmatik to‘r", "Эндоплазматическая сеть"),
        L("Kletka ishindegi naylar torı: beloklar hám maylar usı jerde jasaladı hám tasıladı.", "Network of tubes where proteins and fats are made and moved.",
          "Hujayra ichidagi naychalar to‘ri: oqsil va yog‘lar shu yerda hosil bo‘ladi va tashiladi.", "Сеть канальцев, где образуются и переносятся белки и жиры.")),
 "brn": (L("Miy", "Brain", "Miya", "Головной мозг"),
         L("Nerv sistemasınıń orayı: oylaw, este saqlaw hám pútkil deneni basqarıw.", "Control centre of the nervous system: thinking, memory and running the body.",
           "Nerv sistemasining markazi: fikrlash, xotira va butun tanani boshqarish.", "Центр нервной системы: мышление, память и управление телом.")),
 "tra": (L("Kekirdek (traxeya)", "Trachea (windpipe)", "Kekirdak (traxeya)", "Трахея"),
         L("Hawanı murın hám awızdan ókpege alıp baradı.", "Carries air from the nose and mouth to the lungs.",
           "Havoni burun va og‘izdan o‘pkaga olib boradi.", "Проводит воздух из носа и рта в лёгкие.")),
 "lng": (L("Ókpe", "Lungs", "O‘pka", "Лёгкие"),
         L("Qanǵa kislorod beredi hám karbonat angidridti shıǵaradı.", "Put oxygen into the blood and take carbon dioxide out.",
           "Qonga kislorod beradi va karbonat angidridni chiqaradi.", "Насыщают кровь кислородом и выводят углекислый газ.")),
 "hrt": (L("Júrek", "Heart", "Yurak", "Сердце"),
         L("Bulshıq etli nasos: qandı pútkil dene boylap aydaydı.", "Muscular pump that pushes blood around the whole body.",
           "Muskulli nasos: qonni butun tana bo‘ylab haydaydi.", "Мышечный насос, который гонит кровь по всему телу.")),
 "liv": (L("Bawır", "Liver", "Jigar", "Печень"),
         L("Qandı zıyanlı zatlardan tazalaydı, ót islep shıǵaradı hám glikogen saqlaydı.", "Cleans harmful substances from the blood, makes bile and stores glycogen.",
           "Qonni zararli moddalardan tozalaydi, o‘t ishlab chiqaradi va glikogen saqlaydi.", "Очищает кровь от вредных веществ, вырабатывает желчь, запасает гликоген.")),
 "gal": (L("Ót qaltası", "Gallbladder", "O‘t pufagi", "Желчный пузырь"),
         L("Bawır islegen ótti saqlaydı hám maylardı sińiriw ushın ishekke jiberedi.", "Stores bile from the liver and releases it to help digest fats.",
           "Jigar ishlagan o‘tni saqlaydi va yog‘larni hazm qilish uchun ichakka chiqaradi.", "Хранит желчь из печени и выделяет её для переваривания жиров.")),
 "sto": (L("Asqazan", "Stomach", "Oshqozon", "Желудок"),
         L("Azıqtı kislota hám fermentler menen aralastırıp, sińiriwdi baslaydı.", "Mixes food with acid and enzymes and starts digesting it.",
           "Ovqatni kislota va fermentlar bilan aralashtirib, hazm qilishni boshlaydi.", "Перемешивает пищу с кислотой и ферментами и начинает её переваривать.")),
 "spl": (L("Kókbawır", "Spleen", "Taloq", "Селезёнка"),
         L("Eski qızıl qan deneshelerin joq etedi hám infekciyaǵa qarsı gúreske járdem beredi.", "Removes old red blood cells and helps fight infection.",
           "Eski qizil qon tanachalarini yo‘q qiladi va infeksiyaga qarshi kurashga yordam beradi.", "Удаляет старые эритроциты и помогает бороться с инфекциями.")),
 "pan": (L("Asqazan astı bezi", "Pancreas", "Oshqozon osti bezi", "Поджелудочная железа"),
         L("Sińiriw fermentlerin hám qandaǵı qant muǵdarın basqaratuǵın insulindi islep shıǵaradı.", "Makes digestive enzymes and insulin, which controls blood sugar.",
           "Hazm fermentlari va qondagi qandni boshqaruvchi insulin ishlab chiqaradi.", "Вырабатывает пищеварительные ферменты и инсулин, регулирующий сахар в крови.")),
 "kid": (L("Búyrekler", "Kidneys", "Buyraklar", "Почки"),
         L("Qandı súzip, artıqsha suw hám qaldıqlardan sidik payda etedi.", "Filter the blood and turn waste and extra water into urine.",
           "Qonni filtrlab, ortiqcha suv va chiqindilardan siydik hosil qiladi.", "Фильтруют кровь и превращают отходы и лишнюю воду в мочу.")),
 "sin": (L("Ińishke ishek", "Small intestine", "Ingichka ichak", "Тонкий кишечник"),
         L("Azıq tolıq sińiriledi hám paydalı zatlar qanǵa ótedi.", "Where digestion finishes and nutrients pass into the blood.",
           "Ovqat to‘liq hazm bo‘ladi va foydali moddalar qonga so‘riladi.", "Здесь завершается переваривание и питательные вещества всасываются в кровь.")),
 "lin": (L("Juwan ishek", "Large intestine", "Yo‘g‘on ichak", "Толстый кишечник"),
         L("Qaldıqlardan suwdı sorıp aladı hám olardı deneden shıǵarıwǵa tayarlaydı.", "Takes water back from waste and gets it ready to leave the body.",
           "Chiqindilardan suvni so‘rib oladi va ularni tanadan chiqarishga tayyorlaydi.", "Всасывает воду из остатков пищи и готовит их к выведению.")),
 "bla": (L("Sidik qaltası", "Bladder", "Siydik pufagi", "Мочевой пузырь"),
         L("Búyreklerden kelgen sidikti deneden shıqqanǵa shekem saqlaydı.", "Stores urine from the kidneys until it leaves the body.",
           "Buyraklardan kelgan siydikni tanadan chiqquncha saqlaydi.", "Хранит мочу из почек до её выведения.")),
}

# ------------------------------------------------------------------ drawings
# Each diagram: (id, viewBox, background markup, [(part key, markup, pin x, pin y), ...]).
# Parts are wrapped in <g> by _svg(); transparent shapes widen the tap area of small parts.
HIT = 'fill="transparent"'


def _mito(x, y, r, s=1.0):
    return (f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><ellipse rx="27" ry="13" fill="#fed7aa" stroke="#ea580c" stroke-width="3"/>'
            '<path d="M-20 0L-15-8-9 8-3-8 3 8 9-8 15 8 20 0" fill="none" stroke="#ea580c" stroke-width="2" stroke-linejoin="round"/>'
            f'<ellipse rx="33" ry="19" {HIT}/></g>')


def _chl(x, y, r):
    gr = "".join(f'<g transform="translate({dx} 0)"><rect x="-4" y="-6" width="8" height="12" rx="2" fill="#15803d"/>'
                 '<path d="M-4-2h8M-4 2h8" stroke="#86efac" stroke-width="1"/></g>' for dx in (-11, 0, 11))
    return (f'<g transform="translate({x} {y}) rotate({r})"><ellipse rx="23" ry="12" fill="#4ade80" stroke="#166534" stroke-width="2.5"/>{gr}'
            f'<ellipse rx="28" ry="17" {HIT}/></g>')


def _golgi(x, y, s=1.0):
    sacs = "".join(f'<path d="M{-30 + k * 3} {k * 11}Q0 {k * 11 + 14} {30 - k * 3} {k * 11}" fill="none" stroke="#f59e0b" stroke-width="7" stroke-linecap="round"/>'
                   for k in range(4))
    ves = "".join(f'<circle cx="{cx}" cy="{cy}" r="4" fill="#fbbf24" stroke="#d97706" stroke-width="1.5"/>' for cx, cy in ((-38, 4), (37, 14), (-32, 40), (34, 44)))
    return f'<g transform="translate({x} {y}) scale({s})">{sacs}{ves}<rect x="-46" y="-10" width="92" height="66" {HIT}/></g>'


def _arc(cx, cy, R, a0, a1, wob=3.0, n=28):
    pts = []
    for k in range(n + 1):
        a = _m.radians(a0 + (a1 - a0) * k / n)
        rr = R + wob * _m.sin(k * 1.15)
        pts.append((cx + rr * _m.cos(a), cy - rr * _m.sin(a)))
    return "M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in pts), pts


def _rer(cx, cy, rad, a0, a1):
    out, dots = "", ""
    for k, R in enumerate(rad):
        d, pts = _arc(cx, cy, R, a0, a1, 2.6)
        out += f'<path d="{d}" fill="none" stroke="#0891b2" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        out += f'<path d="{d}" fill="none" stroke="transparent" stroke-width="15"/>'
        for x, y in pts[2::4]:
            dots += f'<circle cx="{x + 3.5:.1f}" cy="{y:.1f}" r="2.3" fill="#1e3a8a"/>'
    return out + dots


def _ribs(pts):
    return "".join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#1e3a8a"/><circle cx="{x}" cy="{y}" r="11" {HIT}/>' for x, y in pts)


def _lys(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#bbf7d0" stroke="#16a34a" stroke-width="2.5"/>'
            f'<circle cx="{x - 3}" cy="{y - 2}" r="1.8" fill="#16a34a"/><circle cx="{x + 3}" cy="{y + 3}" r="1.8" fill="#16a34a"/><circle cx="{x + 2}" cy="{y - 4}" r="1.4" fill="#16a34a"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 6}" {HIT}/>')


_CELL = "M62 152C58 82 128 34 212 32C300 30 366 84 364 156C362 228 296 272 206 268C120 264 66 222 62 152Z"
ANIMAL = ("bio-animal", "0 0 420 300", "", [
  ("cyt", f'<path d="{_CELL}" fill="#f9a8d4" fill-opacity=".32"/>', 330, 112),
  ("mem", f'<path d="{_CELL}" fill="none" stroke="#db2777" stroke-width="5"/><path d="{_CELL}" fill="none" stroke="transparent" stroke-width="18"/>', 364, 156),
  ("rer", _rer(200, 152, (64, 75, 86), 138, 222), 116, 152),
  ("ser", "".join(f'<path d="M{x} {y}q11-9 22 0t22 0t22 0" fill="none" stroke="#14b8a6" stroke-width="7" stroke-linecap="round"/>'
                  f'<path d="M{x} {y}q11-9 22 0t22 0t22 0" fill="none" stroke="transparent" stroke-width="18"/>' for x, y in ((150, 230), (160, 246))), 216, 240),
  ("nuc", '<circle cx="200" cy="152" r="50" fill="#ddd6fe" stroke="#7c3aed" stroke-width="4"/><circle cx="200" cy="152" r="44" fill="none" stroke="#a78bfa" stroke-width="1.5" stroke-dasharray="3 5"/>'
          '<path d="M172 136c8-6 14 4 22-2M176 170c10 6 16-6 26 2M220 172c6-8 14-2 16-10M168 154c6 4 10-2 14 2" fill="none" stroke="#8b5cf6" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>', 178, 186),
  ("nlo", f'<circle cx="214" cy="146" r="15" fill="#6d28d9"/><circle cx="210" cy="141" r="4" fill="#a78bfa" opacity=".7"/><circle cx="214" cy="146" r="19" {HIT}/>', 214, 146),
  ("mit", _mito(300, 212, -22) + _mito(250, 66, -6, .85) + _mito(130, 70, 28, .72), 300, 212),
  ("gol", _golgi(305, 116, .8), 305, 134),
  ("lys", _lys(342, 184, 11) + _lys(268, 248, 9), 342, 184),
  ("rib", _ribs([(100, 200), (126, 240), (248, 222), (290, 160), (176, 64), (230, 100), (322, 244), (344, 118), (92, 128)]), 248, 222),
  ("cen", '<g transform="translate(244 96)"><rect x="-11" y="-4" width="22" height="8" rx="3" fill="#fda4af" stroke="#e11d48" stroke-width="2"/>'
          '<rect x="-4" y="-2" width="8" height="22" rx="3" fill="#fda4af" stroke="#e11d48" stroke-width="2" transform="translate(14 -4)"/>'
          f'<circle cx="6" cy="4" r="20" {HIT}/></g>', 248, 100),
])

_WALL = '<rect x="22" y="18" width="376" height="264" rx="24"'
_IN = 'x="35" y="31" width="350" height="238" rx="15"'
_VAC = "M150 122C150 82 200 66 262 70C322 74 352 100 350 150C348 206 320 242 252 242C184 242 146 210 150 170Z"
PLANT = ("bio-plant", "0 0 420 300", "", [
  ("wal", f'{_WALL} fill="#86efac" fill-opacity=".55" stroke="#15803d" stroke-width="4"/>'
          '<path d="M30 40v220M390 40v220M44 25h332M44 275h332" stroke="#15803d" stroke-width="1" stroke-dasharray="2 6" opacity=".6"/>', 392, 290),
  ("cyt", f'<rect {_IN} fill="#ecfccb" fill-opacity=".55"/>', 46, 262),
  ("mem", f'<rect {_IN} fill="none" stroke="#65a30d" stroke-width="3"/><rect {_IN} fill="none" stroke="transparent" stroke-width="12"/>', 35, 150),
  ("vac", f'<path d="{_VAC}" fill="#bae6fd" fill-opacity=".85" stroke="#0284c7" stroke-width="3"/>'
          '<path d="M190 96c30-12 70-14 100-4" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".55"/>', 252, 160),
  ("nuc", '<circle cx="90" cy="88" r="33" fill="#ddd6fe" stroke="#7c3aed" stroke-width="3.5"/><circle cx="98" cy="84" r="10" fill="#6d28d9"/>'
          '<path d="M72 80c6-4 10 2 16-1M74 102c8 4 12-4 20 1" fill="none" stroke="#8b5cf6" stroke-width="2" stroke-linecap="round" opacity=".8"/>', 80, 100),
  ("er", _rer(90, 88, (44, 53), 200, 300).replace("#0891b2", "#0e7490"), 104, 138),
  ("chl", _chl(58, 196, 90) + _chl(105, 252, -8) + _chl(220, 46, 4) + _chl(368, 120, 88) + _chl(368, 214, 92) + _chl(186, 256, 2), 220, 46),
  ("mit", _mito(152, 44, 6, .62) + _mito(122, 196, 70, .62) + _mito(300, 256, 0, .6), 152, 44),
  ("gol", _golgi(318, 40, .55), 318, 48),
  ("rib", _ribs([(60, 140), (128, 230), (270, 46), (366, 168), (240, 258), (140, 160), (362, 258)]), 140, 160),
])

_SKIN = ('<circle cx="150" cy="50" r="37" fill="#fbbf91" fill-opacity=".28" stroke="#d6a17a" stroke-width="2"/>'
         '<path d="M136 82h28v26h-28z" fill="#fbbf91" fill-opacity=".28"/>'
         '<path d="M150 104C120 104 92 108 70 118C50 126 44 146 46 170L52 262C54 302 62 340 66 380C70 420 100 444 150 444C200 444 230 420 234 380C238 340 246 302 248 262L254 170C256 146 250 126 230 118C208 108 180 104 150 104Z" '
         'fill="#fbbf91" fill-opacity=".28" stroke="#d6a17a" stroke-width="2"/>'
         '<path d="M84 258C110 248 190 248 216 258" fill="none" stroke="#d6a17a" stroke-width="1.5" stroke-dasharray="4 4" opacity=".8"/>')
_KID = "M86 318C72 318 66 334 70 346C74 358 92 358 96 348C92 340 92 332 98 326C96 320 92 318 86 318Z"
_LI = "M110 414L104 354C104 344 110 340 118 340L182 340C190 340 196 344 196 354L196 402C196 414 186 420 174 418"
BODY = ("bio-body", "0 0 300 450", _SKIN, [
  ("brn", '<path d="M118 50C116 26 134 16 150 16C168 16 186 26 184 50C184 62 174 68 162 68L138 68C126 68 118 62 118 50Z" fill="#f9a8d4" stroke="#db2777" stroke-width="2.5"/>'
          '<path d="M128 40c6-8 12 2 18-6s14 4 20-2 10 6 12 2M126 54c8-4 12 4 20 0s12 4 18 0 10 4 14 0" fill="none" stroke="#db2777" stroke-width="1.8" stroke-linecap="round" opacity=".75"/>', 150, 40),
  ("tra", '<rect x="144" y="84" width="12" height="66" rx="5" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>'
          + "".join(f'<path d="M145 {y}h10" stroke="#0284c7" stroke-width="1.6"/>' for y in range(92, 148, 7))
          + '<path d="M147 148l-14 12M153 148l14 12" stroke="#0284c7" stroke-width="5" stroke-linecap="round"/>'
          f'<rect x="136" y="80" width="28" height="84" {HIT}/>', 150, 112),
  ("lng", '<path d="M138 152C120 142 96 148 86 172C76 198 78 232 84 252C100 258 124 256 140 248C142 214 142 182 138 152Z" fill="#fda4af" stroke="#e11d48" stroke-width="2.5"/>'
          '<path d="M162 152C180 142 204 148 214 172C224 198 222 232 216 252C200 258 186 256 176 250C182 236 172 224 162 220C164 196 164 174 162 152Z" fill="#fda4af" stroke="#e11d48" stroke-width="2.5"/>'
          '<path d="M128 170c-10 10-14 26-12 44M106 196c6 8 14 10 22 10M174 172c10 10 16 24 14 40M196 196c-6 8-12 10-18 10" fill="none" stroke="#e11d48" stroke-width="1.5" opacity=".6"/>', 106, 210),
  ("hrt", '<path d="M150 198V172" stroke="#2563eb" stroke-width="7" stroke-linecap="round"/>'
          '<path d="M163 196C161 178 168 170 178 170C187 170 191 177 189 190" fill="none" stroke="#b91c1c" stroke-width="7" stroke-linecap="round"/>'
          '<path d="M171 198C172 188 178 184 186 186" fill="none" stroke="#3b82f6" stroke-width="5" stroke-linecap="round"/>'
          '<path d="M146 198C136 206 134 224 144 238C152 248 168 252 180 246C190 236 194 220 188 206C182 194 166 188 154 192Z" fill="#dc2626" stroke="#7f1d1d" stroke-width="2"/>'
          '<path d="M158 204C162 220 170 232 178 242" fill="none" stroke="#fca5a5" stroke-width="1.8" opacity=".85"/>'
          f'<rect x="136" y="166" width="60" height="86" {HIT}/>', 166, 222),
  ("liv", '<path d="M74 270C90 258 140 256 178 262C190 266 186 278 172 282C150 292 120 302 92 306C76 302 68 286 74 270Z" fill="#b45309" stroke="#78350f" stroke-width="2.2"/>', 108, 280),
  ("gal", f'<ellipse cx="152" cy="294" rx="7" ry="11" fill="#65a30d" stroke="#365314" stroke-width="2"/><ellipse cx="152" cy="294" rx="12" ry="15" {HIT}/>', 152, 294),
  ("sto", '<path d="M188 258C200 250 222 252 230 268C238 286 230 306 210 314C194 320 176 314 168 302C164 296 168 290 176 292C186 296 196 292 198 282C200 272 194 266 188 262Z" fill="#f9a8d4" stroke="#be185d" stroke-width="2.2"/>'
          '<path d="M204 262c10 2 18 10 20 22M206 300c-8 6-20 8-30 4" fill="none" stroke="#be185d" stroke-width="1.4" opacity=".6"/>', 214, 288),
  ("spl", f'<ellipse cx="238" cy="282" rx="8" ry="18" transform="rotate(12 238 282)" fill="#7c3aed" stroke="#4c1d95" stroke-width="2"/><ellipse cx="238" cy="282" rx="13" ry="22" {HIT}/>', 238, 282),
  ("pan", '<path d="M136 322C156 312 184 316 206 310C214 310 214 320 206 322C184 326 160 328 140 330C132 328 132 324 136 322Z" fill="#fcd34d" stroke="#b45309" stroke-width="2"/>'
          f'<rect x="130" y="306" width="88" height="28" {HIT}/>', 172, 320),
  ("kid", f'<path d="{_KID}" fill="#9f1239" stroke="#4c0519" stroke-width="2"/><path d="{_KID}" fill="#9f1239" stroke="#4c0519" stroke-width="2" transform="matrix(-1 0 0 1 300 0)"/>'
          f'<rect x="62" y="312" width="40" height="50" {HIT}/><rect x="198" y="312" width="40" height="50" {HIT}/>', 82, 338),
  ("lin", f'<path d="{_LI}" fill="none" stroke="#b45309" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<path d="{_LI}" fill="none" stroke="#fbbf24" stroke-width="11" stroke-dasharray="7 3" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<path d="{_LI}" fill="none" stroke="transparent" stroke-width="24"/>', 104, 380),
  ("sin", '<rect x="118" y="352" width="64" height="58" rx="10" fill="#fed7aa" fill-opacity=".7"/>'
          '<path d="M124 358C150 352 176 358 176 366C176 374 124 370 124 378C124 386 176 382 176 390C176 398 124 394 124 402C130 408 160 408 170 404" fill="none" stroke="#f97316" stroke-width="6" stroke-linecap="round"/>', 150, 380),
  ("bla", f'<ellipse cx="150" cy="430" rx="16" ry="11" fill="#fde047" stroke="#a16207" stroke-width="2"/><ellipse cx="150" cy="430" rx="20" ry="14" {HIT}/>', 150, 430),
])

DIAGRAMS = (ANIMAL, PLANT, BODY)


def _svg(dg, cls, attr):
    mid, vb, bg, parts = dg
    g = "".join(f'<g class="{cls}" {attr}="{k}" aria-label="{{N{k}}}">{mk}</g>' for k, (key, mk, px, py) in enumerate(parts))
    return f'<svg class="bio-dg" viewBox="{vb}" role="img"><g pointer-events="none">{bg}</g>{g}__PINS__</svg>'


def _named(svg, dg, i):
    for k, (key, *_r) in enumerate(dg[3]):
        svg = svg.replace("{N%d}" % k, P[key][0][i])
    return svg


def _pins(dg):
    return '<g class="bio-pins" pointer-events="none">' + "".join(
        f'<g transform="translate({px} {py})"><circle r="9" fill="#0f172a" stroke="#fff" stroke-width="2"/>'
        f'<text y="3.6" text-anchor="middle" font-size="10" font-weight="700" fill="#fff" font-family="Inter,sans-serif">{k + 1}</text></g>'
        for k, (key, mk, px, py) in enumerate(dg[3])) + "</g>"


_G = dict(id="bio", modes=[
  ("bio-animal", L("Haywan kletkası", "Animal cell", "Hayvon hujayrasi", "Животная клетка"), L("Haywan kletkası", "Animal cell", "Hayvon hujayrasi", "Животная клетка"),
   L("11 bólim: yadro, mitoxondriya, Golji…", "11 parts: nucleus, mitochondria, Golgi…", "11 qism: yadro, mitoxondriya, Golji…", "11 частей: ядро, митохондрии, Гольджи…")),
  ("bio-plant", L("Ósimlik kletkası", "Plant cell", "O‘simlik hujayrasi", "Растительная клетка"), L("Ósimlik kletkası", "Plant cell", "O‘simlik hujayrasi", "Растительная клетка"),
   L("10 bólim: kletka diywalı, xloroplast, vakuola…", "10 parts: cell wall, chloroplasts, vacuole…", "10 qism: hujayra devori, xloroplast, vakuola…", "10 частей: клеточная стенка, хлоропласты, вакуоль…")),
  ("bio-body", L("Adam denesi", "Human body", "Inson tanasi", "Тело человека"), L("Adam denesi", "Human body", "Inson tanasi", "Тело человека"),
   L("13 ishki organ: júrek, ókpe, bawır…", "13 organs: heart, lungs, liver…", "13 ichki a’zo: yurak, o‘pka, jigar…", "13 органов: сердце, лёгкие, печень…"))],
  share=L("Men «Biologiya: kletka hám dene» oyınında 60 sekundta {n} durıs juwap berdim ({m}). Sen she?",
          "I got {n} right in 60 seconds in Biology: cells & body ({m}). Can you beat me?",
          "Men «Biologiya: hujayra va tana» o‘yinida 60 soniyada {n} ta to‘g‘ri javob berdim ({m}). Sen-chi?",
          "Я дал {n} верных ответов за 60 секунд в игре «Биология: клетка и тело» ({m}). А ты?"))

# Questions: first 3 ask for the name; later 40 % ask for the job instead. A wrong tap shows the right part and its name.
_JS = r"""
function gen(m,q){var D=DATA.d[m],k=Math.floor(Math.random()*D.n.length),fq=q>3&&Math.random()<.4;
 return{k:(fq?'f':'n')+k,
  p:fq?'<div class="qzh">'+DATA.l.fn+'</div><div class="qzw bio-fn">'+E(D.f[k])+'</div>':'<div class="qzh">'+DATA.l.tap+'</div><div class="qzw bio-nm">'+E(D.n[k])+'</div>',
  o:D.n.map(E),a:k,html:'<div class="bio-stage">'+D.svg+'</div>',cls:'bio',rq:fq?E(D.f[k]):'👆 '+E(D.n[k]),reveal:fq?'✓ '+E(D.n[k]):'',wait:1500,nokeys:1}}
"""

T = {
 "kick": L("Oyın · Biologiya", "Game · Biology", "O‘yin · Biologiya", "Игра · Биология"),
 "h": L("Kletka hám dene bólimlerin tap", "Find the parts of cells and the body", "Hujayra va tana qismlarini top", "Найди части клетки и тела"),
 "p": L("60 sekund: súwrettegi kerekli bólimdi bas. Geyde atı emes, wazıypası beriledi — oylap tap!",
        "60 seconds: tap the right part on the diagram. Sometimes you get its job instead of its name — think!",
        "60 soniya: rasmdagi kerakli qismni bos. Ba’zan nomi emas, vazifasi beriladi — o‘ylab top!",
        "60 секунд: нажми нужную часть на рисунке. Иногда дано не название, а функция — подумай!"),
 "tap": L("Súwrette tawıp bas:", "Find it and tap:", "Rasmda topib bos:", "Найди и нажми:"),
 "fn": L("Qaysı bólim bunı isleydi?", "Which part does this job?", "Qaysi qism buni bajaradi?", "Какая часть это делает?"),
 "ex_h": L("Úyreniw rejimi", "Explore & learn", "O‘rganish rejimi", "Режим изучения"),
 "ex_p": L("Oynawdan aldın úyren: qálegen bólimdi bas — atı hám wazıypası shıǵadı. Waqıt joq, ball joq.",
           "Learn before you play: tap any part to see its name and job. No timer, no score.",
           "O‘ynashdan oldin o‘rgan: istalgan qismni bos — nomi va vazifasi chiqadi. Vaqt yo‘q, ball yo‘q.",
           "Изучи перед игрой: нажми на любую часть — увидишь название и функцию. Без таймера и очков."),
 "pick": L("Súwrettegi yamasa tómendegi bólimdi bas", "Tap a part on the picture or in the list below", "Rasmdagi yoki pastdagi qismni bos", "Нажми на часть на рисунке или в списке"),
 "pins": L("Nomerlerdi kórset", "Show numbers", "Raqamlarni ko‘rsat", "Показать номера"),
 "quiz": L("Usı súwret boyınsha oyna", "Play this diagram", "Shu rasm bo‘yicha o‘yna", "Играть с этим рисунком"),
}


def body(i, classes, sb, href):
    t = {k: v[i] for k, v in T.items()}
    d = {}
    ex_tabs, ex_dg = [], []
    for n, dg in enumerate(DIAGRAMS):
        mid, parts = dg[0], dg[3]
        d[mid] = dict(n=[P[p[0]][0][i] for p in parts], f=[P[p[0]][1][i] for p in parts],
                      svg=_named(_svg(dg, "qzo bio-p", "data-i"), dg, i).replace("__PINS__", ""))
        mname = next(m[1][i] for m in _G["modes"] if m[0] == mid)
        ex_tabs.append(f'<button type="button" data-d="{n}" class="{"on" if n == 0 else ""}" role="tab" aria-selected="{"true" if n == 0 else "false"}">{mname}</button>')
        chips = "".join(f'<button type="button" class="bio-chip" data-p="{k}"><b>{k + 1}</b>{P[p[0]][0][i]}</button>' for k, p in enumerate(parts))
        ex_dg.append(f'<div class="bio-exd" data-d="{n}" data-m="{mid}"{"" if n == 0 else " hidden"}><div class="bio-stage">'
                     + _named(_svg(dg, "bio-x", "data-p"), dg, i).replace("__PINS__", _pins(dg)) + f'</div><div class="bio-chips">{chips}</div></div>')
    data = dict(d=d, l=dict(tap=t["tap"], fn=t["fn"]))
    hero = (f'<div class="mshero" style="background:radial-gradient(circle at 85% 20%,rgba(52,211,153,.38),transparent 42%),'
            f'radial-gradient(circle at 8% 110%,rgba(244,114,182,.3),transparent 45%),linear-gradient(135deg,#064e3b,#0f766e 50%,#1e1b4b)">'
            f'<span class="mskick">🧬 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>')
    how = (L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть")[i], [
        L("Súwretti tańla: haywan kletkası, ósimlik kletkası yamasa adam denesi.", "Choose a diagram: animal cell, plant cell or human body.",
          "Rasmni tanla: hayvon hujayrasi, o‘simlik hujayrasi yoki inson tanasi.", "Выбери рисунок: животная клетка, растительная клетка или тело человека.")[i],
        L("Bólimniń atı yamasa wazıypası shıǵadı — súwrette sol bólimdi bas.", "A part’s name or its job appears — tap that part on the diagram.",
          "Qismning nomi yoki vazifasi chiqadi — rasmda o‘sha qismni bos.", "Появляется название или функция — нажми эту часть на рисунке.")[i],
        L("Qáte bolsa, durıs bólim jasıl jarqıraydı hám atı kórsetiledi.", "If you’re wrong, the right part glows green and its name is shown.",
          "Xato bo‘lsa, to‘g‘ri qism yashil yonadi va nomi ko‘rsatiladi.", "При ошибке верная часть подсвечивается зелёным и показывается её название.")[i],
        L("Aldın tómendegi «Úyreniw rejimi»nde barlıq bólimlerdi kórip shıq.", "First look through all the parts in “Explore & learn” below.",
          "Avval pastdagi «O‘rganish rejimi»da barcha qismlarni ko‘rib chiq.", "Сначала изучи все части в «Режиме изучения» ниже.")[i]])
    game = QK.body(i, _G, classes, sb, _JS, data, hero, how, href("games/"))
    exd = {dg[0]: dict(n=d[dg[0]]["n"], f=d[dg[0]]["f"]) for dg in DIAGRAMS}
    explore = (f'<section class="bio-ex" id="bioEx"><div class="bio-exh"><div><h2>🔬 {t["ex_h"]}</h2><p>{t["ex_p"]}</p></div>'
               f'<div class="bio-tabs" role="tablist">{"".join(ex_tabs)}</div></div>'
               f'<div class="bio-exb"><div class="bio-exl">{"".join(ex_dg)}</div>'
               f'<aside class="bio-card" id="bioCard" aria-live="polite"><div class="bio-ch"><span class="bio-num" id="bioNum">?</span><h3 id="bioNm">{t["pick"]}</h3></div><p id="bioFn"></p>'
               f'<div class="bio-acts"><button type="button" class="bio-chip bio-pt" id="bioPins" aria-pressed="false"><b>#</b>{t["pins"]}</button>'
               f'<button type="button" class="btn p bio-play" id="bioPlay">⚡ {t["quiz"]}</button></div></aside></div></section>')
    js = ("<script>(function(){var D=" + _j.dumps(exd, ensure_ascii=False, separators=(",", ":")) + r""",cur=0,sel=-1;
function $(x){return document.getElementById(x)}var ex=$('bioEx');if(!ex)return;
function box(){return ex.querySelector('.bio-exd[data-d="'+cur+'"]')}
function show(k){var b=box(),m=D[b.dataset.m];sel=k;b.querySelectorAll('.bio-x').forEach(function(g){g.classList.toggle('on',+g.dataset.p===k)});
 b.querySelectorAll('.bio-chip').forEach(function(c){c.classList.toggle('on',+c.dataset.p===k)});b.querySelector('.bio-stage').classList.toggle('sel',k>=0);
 $('bioNum').textContent=k>=0?k+1:'?';$('bioNm').textContent=k>=0?m.n[k]:'"""
           + t["pick"].replace("'", "\\'") + r"""';$('bioFn').textContent=k>=0?m.f[k]:'';$('bioCard').classList.toggle('on',k>=0)}
ex.addEventListener('click',function(e){var g=e.target.closest('.bio-x,.bio-chip');if(g){var k=+g.dataset.p;show(k===sel?-1:k)}
 var tb=e.target.closest('.bio-tabs button');if(tb){cur=+tb.dataset.d;ex.querySelectorAll('.bio-tabs button').forEach(function(x){x.classList.toggle('on',x===tb);x.setAttribute('aria-selected',x===tb)});
  ex.querySelectorAll('.bio-exd').forEach(function(x){x.hidden=+x.dataset.d!==cur});show(-1)}});
$('bioPins').onclick=function(){var on=ex.classList.toggle('pins');this.classList.toggle('on',on);this.setAttribute('aria-pressed',on)};
$('bioPlay').onclick=function(){var m=box().dataset.m,r=document.querySelector('input[name=qm][value="'+m+'"]');if(r){r.checked=true;r.dispatchEvent(new Event('change'))}
 var g=$('msGame');if(g)g.scrollIntoView({behavior:'smooth',block:'start'})};
})();</script>""")
    return game.replace('<section class="mshow">', explore + '<section class="mshow">', 1) + js
