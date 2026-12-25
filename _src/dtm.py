# DTM (BMBA) university admission score calculator for Uzbek state universities.
#
# Scoring rules (2026/2027 admission, same as 2025):
#   mandatory block : native language, mathematics, history of Uzbekistan - 10 questions each x 1.1 = 33
#   subject 1       : 30 questions x 3.1 = 93        subject 2 : 30 questions x 2.1 = 63        total 189
#   national certificate (75-point scale): A+/A (65+) -> maximum for that subject; B+..C (46-64.9) -> score/65 x maximum
#   mandatory subjects: a national certificate gives the full 11 points
#   foreign language : B2 or higher (IELTS 5.5+, TOEFL iBT 72+, national B2/C1) -> maximum; B1 -> 75 % of maximum
# Pass marks: Knowledge and Skills Assessment Agency (my.uzbmb.uz) for the 2025/2026 intake, full-time, Uzbek-language
# groups, as republished by infoedu.uz and oliygoh.uz. Update PROG every August after the new marks are published.
import json

SUB = "dtm/"
L = lambda a, b, c, d: (a, b, c, d)
YEAR = "2025"
NAME = L("DTM ball kalkulyatorı", "DTM score calculator", "DTM ball kalkulyatori", "Калькулятор баллов DTM")
DESC = L("Test balların hám sertifikatlarıńızdı kirgiziń: ulıwma ball (189 dan), sertifikat bonusı hám ótken jılǵı ótiw balları boyınsha qaysı OTM hám baǵdarlarǵa grant yamasa kontrakt penen kiriw múmkinligin kóriń.",
         "Enter your test answers and certificates: see your total out of 189, the certificate bonus, and which Uzbek universities and programmes fit last year's grant and contract pass marks.",
         "Test javoblari va sertifikatlaringizni kiriting: umumiy ball (189 dan), sertifikat bonusi va o‘tgan yilgi o‘tish ballari bo‘yicha qaysi OTM va yo‘nalishlarga grant yoki kontrakt bilan kirish mumkinligini ko‘ring.",
         "Введите ответы теста и сертификаты: узнайте общий балл из 189, бонус за сертификат и в какие вузы и направления Узбекистана вы проходите по прошлогодним баллам гранта и контракта.")

SUBJ = {
 "ma": L("Matematika", "Mathematics", "Matematika", "Математика"),
 "fiz": L("Fizika", "Physics", "Fizika", "Физика"),
 "kim": L("Ximiya", "Chemistry", "Kimyo", "Химия"),
 "bio": L("Biologiya", "Biology", "Biologiya", "Биология"),
 "en": L("Shet tili", "Foreign language", "Chet tili", "Иностранный язык"),
 "tar": L("Tariyx", "History", "Tarix", "История"),
 "geo": L("Geografiya", "Geography", "Geografiya", "География"),
 "ona": L("Ana tili hám ádebiyat", "Native language & literature", "Ona tili va adabiyoti", "Родной язык и литература"),
 "uzb": L("Ózbek tili hám ádebiyatı", "Uzbek language & literature", "O‘zbek tili va adabiyoti", "Узбекский язык и литература"),
 "huq": L("Huqıqtanıw", "Law", "Huquqshunoslik", "Правоведение"),
}
LANGSUBJ = {"en"}

UNIS = {  # key: (short names, full names, city)
 "ksu": (L("QMU", "KSU", "QDU", "ККГУ"), L("Berdaq atındaǵı Qaraqalpaq mámleketlik universiteti", "Karakalpak State University", "Berdaq nomidagi Qoraqalpoq davlat universiteti", "Каракалпакский государственный университет"), L("Nókis", "Nukus", "Nukus", "Нукус"), "#0b5f78"),
 "nspi": (L("NMPI", "NSPI", "NDPI", "НГПИ"), L("Ájiniyaz atındaǵı Nókis mámleketlik pedagogikalıq institutı", "Nukus State Pedagogical Institute", "Ajiniyoz nomidagi Nukus davlat pedagogika instituti", "Нукусский государственный педагогический институт"), L("Nókis", "Nukus", "Nukus", "Нукус"), "#7c3aed"),
 "nstu": (L("NMTU", "NSTU", "NDTU", "НГТУ"), L("Nókis mámleketlik texnikalıq universiteti", "Nukus State Technical University", "Nukus davlat texnika universiteti", "Нукусский государственный технический университет"), L("Nókis", "Nukus", "Nukus", "Нукус"), "#d97706"),
 "kmi": (L("QMI", "KMI", "QTI", "КМИ"), L("Qaraqalpaqstan medicina institutı", "Karakalpakstan Medical Institute", "Qoraqalpog‘iston tibbiyot instituti", "Каракалпакский медицинский институт"), L("Nókis", "Nukus", "Nukus", "Нукус"), "#a3202c"),
 "tsue": (L("TMEU", "TSUE", "TDIU", "ТГЭУ"), L("Tashkent mámleketlik ekonomika universiteti", "Tashkent State University of Economics", "Toshkent davlat iqtisodiyot universiteti", "Ташкентский государственный экономический университет"), L("Tashkent", "Tashkent", "Toshkent", "Ташкент"), "#15803d"),
 "tuit": (L("TITU", "TUIT", "TATU", "ТУИТ"), L("Muhammad al-Xorezmiy atındaǵı Tashkent informaciyalıq texnologiyalar universiteti", "Tashkent University of Information Technologies", "Muhammad al-Xorazmiy nomidagi Toshkent axborot texnologiyalari universiteti", "Ташкентский университет информационных технологий"), L("Tashkent", "Tashkent", "Toshkent", "Ташкент"), "#2a7fd1"),
 "uzswlu": (L("ÓzMDTU", "UzSWLU", "O‘zDJTU", "УзГУМЯ"), L("Ózbekstan mámleketlik dúnya tilleri universiteti", "Uzbekistan State World Languages University", "O‘zbekiston davlat jahon tillari universiteti", "Узбекский государственный университет мировых языков"), L("Tashkent", "Tashkent", "Toshkent", "Ташкент"), "#c2410c"),
}

# (university, programme name as in the DTM list, subject 1, subject 2, grant pass mark or None, contract pass mark or None[, flag])
PROG = [
 ("ksu", "Xorijiy til va adabiyoti: ingliz tili", "en", "ona", 184.2, 163.2), ("ksu", "Filologiya va tillarni o‘qitish: ingliz tili", "en", "ona", 186.0, 171.0),
 ("ksu", "Tarjima nazariyasi va amaliyoti: ingliz tili", "en", "ona", None, 155.0), ("ksu", "Milliy g‘oya, ma’naviyat asoslari va huquq ta’limi", "tar", "ona", 153.0, 72.5),
 ("ksu", "Madaniyatshunoslik", "tar", "ona", None, 64.4), ("ksu", "Falsafa", "tar", "ona", None, 62.3), ("ksu", "Tarix", "tar", "geo", 163.0, 87.1),
 ("ksu", "Arxeologiya", "tar", "geo", 140.4, 67.4), ("ksu", "Filologiya va tillarni o‘qitish: o‘zbek tili", "uzb", "en", 168.9, 131.8),
 ("ksu", "Noshirlik ishi", "ona", "en", 142.0, 125.3), ("ksu", "Kompyuter lingvistikasi", "ona", "ma", None, 102.9), ("ksu", "Siyosatshunoslik", "tar", "en", None, 125.1),
 ("ksu", "Turizm va mehmondo‘stlik", "tar", "en", 133.6, 92.1), ("ksu", "Psixologiya", "bio", "ona", None, 72.1), ("ksu", "Sotsiologiya", "ma", "ona", None, 61.2),
 ("ksu", "Iqtisodiyot", "ma", "en", 180.2, 128.0), ("ksu", "Buxgalteriya hisobi", "ma", "en", 178.0, 115.2), ("ksu", "Soliqlar va soliqqa tortish", "ma", "en", 178.0, 93.5),
 ("ksu", "Moliya va moliyaviy texnologiyalar", "ma", "en", None, 130.4), ("ksu", "Statistika", "ma", "en", None, 93.4), ("ksu", "Menejment", "ma", "en", 175.9, 88.8),
 ("ksu", "Marketing", "ma", "en", 174.7, 89.5), ("ksu", "Logistika", "ma", "en", 156.1, 87.1), ("ksu", "Yurisprudensiya", "huq", "en", 176.0, 159.6),
 ("ksu", "Biologiya", "bio", "kim", 135.1, 113.6), ("ksu", "Agrokimyo va tuproqshunoslik", "bio", "kim", 84.6, 75.4), ("ksu", "Dorivor o‘simliklarni yetishtirish va qayta ishlash texnologiyasi", "bio", "kim", 108.0, 83.9),
 ("ksu", "Ekologiya va atrof-muhit muhofazasi", "kim", "bio", 79.0, 58.9), ("ksu", "Oziq-ovqat texnologiyasi", "kim", "bio", 68.7, 57.6),
 ("ksu", "Kimyo", "kim", "ma", 69.8, 57.0), ("ksu", "Kimyo muhandisligi", "kim", "ma", 69.4, 56.8), ("ksu", "Gazni chuqur qayta ishlash texnologiyasi", "kim", "ma", 92.8, 58.0),
 ("ksu", "Geografiya", "geo", "ma", 102.5, 58.6), ("ksu", "Meteorologiya va iqlimshunoslik", "ma", "geo", 69.2, None),
 ("ksu", "Fizika", "fiz", "ma", 74.8, 57.7), ("ksu", "Elektr muhandisligi", "fiz", "ma", 76.8, 57.9), ("ksu", "Neft va gaz ishi", "fiz", "ma", 70.8, 56.7),
 ("ksu", "Matematika", "ma", "fiz", 152.9, 95.7), ("ksu", "Amaliy matematika", "ma", "fiz", 170.9, 105.8), ("ksu", "Sun’iy intellekt", "ma", "fiz", 145.3, 62.8),
 ("ksu", "Axborot xavfsizligi", "ma", "fiz", None, 71.5), ("ksu", "Geologiya", "ma", "fiz", 72.5, 57.1), ("ksu", "Energetika muhandisligi", "ma", "fiz", 112.5, 67.2),
 ("ksu", "Qayta tiklanuvchi energiya manbalari", "ma", "fiz", 110.5, 59.0), ("ksu", "Texnologik mashinalar va jihozlar", "ma", "fiz", 69.1, 56.9),
 ("ksu", "Yengil sanoat muhandisligi", "ma", "fiz", 68.6, 56.7), ("ksu", "Geodeziya va geoinformatika", "ma", "fiz", 89.4, 57.9),
 ("ksu", "Qurilish muhandisligi", "ma", "fiz", 68.2, 57.0), ("ksu", "Yo‘l muhandisligi", "ma", "fiz", 73.3, 57.8), ("ksu", "Yo‘l harakatini tashkil etish", "ma", "fiz", 127.8, 66.4),
 ("ksu", "Arxitektura", "ma", "ona", 76.5, 65.2),
 ("nspi", "Xorijiy til va adabiyoti: ingliz tili", "en", "ona", 183.5, 163.5), ("nspi", "O‘zbek tili va adabiyoti", "uzb", "en", 156.7, 134.8),
 ("nspi", "Boshlang‘ich ta’lim", "ona", "ma", 143.7, 123.6), ("nspi", "Pedagogika", "tar", "ona", 113.6, 72.9), ("nspi", "Milliy g‘oya, ma’naviyat asoslari va huquq ta’limi", "tar", "ona", 150.1, 84.8),
 ("nspi", "Tarix", "tar", "geo", 146.5, 77.9), ("nspi", "Maktabgacha ta’lim", "bio", "ona", 118.7, 75.5), ("nspi", "Maxsus pedagogika: logopediya", "bio", "ona", 121.0, 90.0),
 ("nspi", "Psixologiya", "bio", "ona", None, 76.9), ("nspi", "Biologiya", "bio", "kim", 134.6, 117.6), ("nspi", "Kimyo", "kim", "ma", 69.4, 56.7),
 ("nspi", "Geografiya", "geo", "ma", 74.6, 59.0), ("nspi", "Fizika", "fiz", "ma", 75.2, 56.8), ("nspi", "Texnologik ta’lim", "fiz", "ma", 68.5, 56.7),
 ("nspi", "Matematika", "ma", "fiz", 137.5, 85.2), ("nspi", "Amaliy matematika", "ma", "fiz", 147.2, 87.2),
 ("nstu", "Iqtisodiyot", "ma", "en", 176.9, 84.4), ("nstu", "Buxgalteriya hisobi", "ma", "en", 164.1, 61.4), ("nstu", "Moliya va moliyaviy texnologiyalar", "ma", "en", 179.1, 63.0),
 ("nstu", "Menejment", "ma", "en", 167.4, 67.4), ("nstu", "Axborot tizimlari va texnologiyalari", "ma", "fiz", 122.7, 64.2), ("nstu", "Axborot xavfsizligi", "ma", "fiz", 152.1, 60.4),
 ("nstu", "Kompyuter injiniringi", "ma", "fiz", 113.4, 60.8), ("nstu", "Dasturiy injiniring", "ma", "fiz", 134.2, 56.9), ("nstu", "Sun’iy intellekt", "ma", "fiz", 126.2, 57.1),
 ("nstu", "Kiberxavfsizlik injiniringi", "ma", "fiz", 144.7, 67.4), ("nstu", "Telekommunikatsiya texnologiyalari", "ma", "fiz", 69.3, 56.8),
 ("nstu", "Energetika muhandisligi", "ma", "fiz", 88.4, 61.8), ("nstu", "Transport vositalari muhandisligi", "ma", "fiz", 68.3, 56.7),
 ("nstu", "Mehnat muhofazasi va texnika xavfsizligi", "ma", "fiz", 76.8, 56.7), ("nstu", "Yo‘l harakatini tashkil etish", "ma", "fiz", 110.2, 57.5),
 ("nstu", "Elektr muhandisligi", "fiz", "ma", 68.4, 56.7), ("nstu", "Mexatronika va robototexnika", "fiz", "ma", 94.6, 56.8), ("nstu", "Konchilik ishi", "fiz", "ma", 68.0, 56.8),
 ("nstu", "Biotexnologiya", "bio", "kim", 119.1, 86.5), ("nstu", "Ekologiya va atrof-muhit muhofazasi", "kim", "bio", 78.2, 57.6),
 ("kmi", "Davolash ishi", "bio", "kim", 179.5, 158.7), ("kmi", "Davolash ishi (Kegeyli tumani)", "bio", "kim", 127.2, None, "keg"),
 ("kmi", "Pediatriya ishi", "bio", "kim", None, 157.3), ("kmi", "Pediatriya ishi (Kegeyli tumani)", "bio", "kim", 115.1, None, "keg"),
 ("kmi", "Stomatologiya", "bio", "kim", None, 156.2), ("kmi", "Oliy hamshiralik ishi", "bio", "kim", 152.1, 135.3),
 ("kmi", "Fundamental tibbiyot", "kim", "bio", 130.5, 105.7), ("kmi", "Tibbiy profilaktika ishi", "kim", "bio", None, 110.1),
 ("tsue", "Iqtisodiyot", "ma", "en", 185.5, 169.3), ("tsue", "Jahon iqtisodiyoti va xalqaro iqtisodiy munosabatlar", "ma", "en", 186.8, 173.2),
 ("tsue", "Moliya va moliyaviy texnologiyalar", "ma", "en", 184.1, 157.2), ("tsue", "Bank ishi", "ma", "en", 182.4, 157.5), ("tsue", "Buxgalteriya hisobi", "ma", "en", 181.6, 148.2),
 ("tsue", "Biznesni boshqarish", "ma", "en", 180.2, 135.7), ("tsue", "Menejment", "ma", "en", 179.1, 140.8), ("tsue", "Soliqlar va soliqqa tortish", "ma", "en", 178.0, 126.4),
 ("tsue", "Marketing", "ma", "en", 175.1, 130.8), ("tsue", "Statistika", "ma", "en", 170.5, 120.9),
 ("tsue", "Axborot tizimlari va texnologiyalari", "ma", "fiz", 151.0, 106.9), ("tsue", "Sun’iy intellekt", "ma", "fiz", 149.9, 91.5),
 ("tuit", "Iqtisodiyot", "ma", "en", 181.3, 156.6), ("tuit", "Axborot xavfsizligi", "ma", "fiz", 175.8, 153.5), ("tuit", "Dasturiy injiniring", "ma", "fiz", 169.0, 132.7),
 ("tuit", "Sun’iy intellekt", "ma", "fiz", 165.7, 118.0), ("tuit", "Amaliy matematika", "ma", "fiz", 164.4, 118.9), ("tuit", "Kompyuter injiniringi", "ma", "fiz", 158.3, 126.1),
 ("tuit", "Axborot tizimlari va texnologiyalari", "ma", "fiz", 155.2, 125.4), ("tuit", "Telekommunikatsiya texnologiyalari", "ma", "fiz", 123.9, 105.5),
 ("uzswlu", "Filologiya va tillarni o‘qitish: ingliz tili", "en", "ona", 187.9, 178.3), ("uzswlu", "Xorijiy til va adabiyoti: ingliz tili", "en", "ona", 185.8, 179.6),
 ("uzswlu", "Filologiya va tillarni o‘qitish: koreys tili", "en", "ona", 185.6, 178.1), ("uzswlu", "Filologiya va tillarni o‘qitish: xitoy tili", "en", "ona", 185.1, 177.5),
 ("uzswlu", "Filologiya va tillarni o‘qitish: turk tili", "en", "ona", 183.5, 175.1), ("uzswlu", "Filologiya va tillarni o‘qitish: yapon tili", "en", "ona", 182.4, 174.5),
]

STATS = [("189", L("maksimal ball", "maximum score", "maksimal ball", "максимальный балл")),
         ("56.7", L("2025-jılı eń tómen ótiw balı", "lowest pass mark in 2025", "2025-yilda eng past o‘tish bali", "самый низкий проходной в 2025")),
         ("134.6", L("ortasha grant balı (2025)", "average grant mark (2025)", "o‘rtacha grant bali (2025)", "средний балл гранта (2025)")),
         ("93.7", L("ortasha kontrakt balı (2025)", "average contract mark (2025)", "o‘rtacha kontrakt bali (2025)", "средний балл контракта (2025)"))]

U = {
 "lead": L("Test nátiyjeńizdi yamasa joba balıńızdı kirgiziń. Kalkulyator ulıwma ballıńızdı rásmiy formula boyınsha esaplaydı, sertifikatlardıń qansha ball qosatuǵının kórsetedi hám {n} baǵdardıń ótken jılǵı ótiw balları menen salıstıradı.",
           "Enter your test result or the score you are aiming for. The calculator counts your total with the official formula, shows how many points your certificates add, and compares you with last year's pass marks for {n} programmes.",
           "Test natijangiz yoki maqsad qilgan ballingizni kiriting. Kalkulyator umumiy ballni rasmiy formula bo‘yicha hisoblaydi, sertifikatlar qancha ball qo‘shishini ko‘rsatadi va {n} ta yo‘nalishning o‘tgan yilgi o‘tish ballari bilan solishtiradi.",
           "Введите результат теста или балл, к которому стремитесь. Калькулятор считает общий балл по официальной формуле, показывает, сколько добавляют сертификаты, и сравнивает вас с прошлогодними проходными баллами {n} направлений."),
 "s_pair": L("Fanlar jubın tańlań", "Choose your subject pair", "Fanlar juftligini tanlang", "Выберите пару предметов"),
 "pair_n": L("{n} baǵdar", "{n} programmes", "{n} ta yo‘nalish", "направлений: {n}"),
 "s_mand": L("Májbúriy blok", "Mandatory block", "Majburiy blok", "Обязательный блок"),
 "s_mand_d": L("3 pán × 10 soraw · hár biri 1,1 ball · maks. 33", "3 subjects × 10 questions · 1.1 each · max 33", "3 fan × 10 savol · har biri 1,1 ball · maks. 33", "3 предмета × 10 вопросов · по 1,1 · макс. 33"),
 "m_ona": L("Ana tili", "Native language", "Ona tili", "Родной язык"),
 "m_ma": L("Matematika", "Mathematics", "Matematika", "Математика"),
 "m_tar": L("Ózbekstan tariyxı", "History of Uzbekistan", "O‘zbekiston tarixi", "История Узбекистана"),
 "m_cert": L("Milliy sertifikat → 11", "National certificate → 11", "Milliy sertifikat → 11", "Нац. сертификат → 11"),
 "s_s1": L("1-pán", "Subject 1", "1-fan", "Предмет 1"),
 "s_s1_d": L("30 soraw × 3,1 ball · maks. 93", "30 questions × 3.1 · max 93", "30 savol × 3,1 ball · maks. 93", "30 вопросов × 3,1 · макс. 93"),
 "s_s2": L("2-pán", "Subject 2", "2-fan", "Предмет 2"),
 "s_s2_d": L("30 soraw × 2,1 ball · maks. 63", "30 questions × 2.1 · max 63", "30 savol × 2,1 ball · maks. 63", "30 вопросов × 2,1 · макс. 63"),
 "correct": L("Durıs juwaplar", "Correct answers", "To‘g‘ri javoblar", "Правильных ответов"),
 "cert_nat": L("Milliy sertifikat balı (0–75)", "National certificate score (0–75)", "Milliy sertifikat bali (0–75)", "Балл нац. сертификата (0–75)"),
 "cert_ph": L("joq", "none", "yo‘q", "нет"),
 "cert_lang": L("Til sertifikatı", "Language certificate", "Til sertifikati", "Языковой сертификат"),
 "l0": L("Joq", "None", "Yo‘q", "Нет"),
 "l1": L("B1 · IELTS 4.0–5.0 · TOEFL iBT 42–71 → 75%", "B1 · IELTS 4.0–5.0 · TOEFL iBT 42–71 → 75%", "B1 · IELTS 4.0–5.0 · TOEFL iBT 42–71 → 75%", "B1 · IELTS 4.0–5.0 · TOEFL iBT 42–71 → 75%"),
 "l2": L("B2 hám joqarı · IELTS 5.5+ · TOEFL iBT 72+ → maksimal", "B2 or higher · IELTS 5.5+ · TOEFL iBT 72+ → maximum", "B2 va yuqori · IELTS 5.5+ · TOEFL iBT 72+ → maksimal", "B2 и выше · IELTS 5.5+ · TOEFL iBT 72+ → максимум"),
 "lv_low": L("C dárejesinen tómen — ball berilmeydi", "Below level C — no points", "C darajadan past — ball berilmaydi", "Ниже уровня C — баллов нет"),
 "lv_max": L("maksimal ball", "full marks", "maksimal ball", "максимум"),
 "lv_prop": L("proporcional ball", "proportional points", "proporsional ball", "пропорциональный балл"),
 "use_cert": L("Sertifikat esapqa alındı", "Certificate counted", "Sertifikat hisobga olindi", "Засчитан сертификат"),
 "use_test": L("Test joqarıraq", "Test is higher", "Test yuqoriroq", "Тест выше"),
 "r_total": L("Ulıwma ball", "Your total", "Umumiy ball", "Общий балл"),
 "r_of": L("189 dan", "out of 189", "189 dan", "из 189"),
 "r_bonus": L("Sertifikatlar qostı", "Certificates added", "Sertifikatlar qo‘shdi", "Сертификаты добавили"),
 "r_mand": L("Májbúriy", "Mandatory", "Majburiy", "Обязательные"),
 "r_grant": L("grant", "grant", "grant", "грант"), "r_con": L("kontrakt", "contract", "kontrakt", "контракт"), "r_near": L("jaqın", "close", "yaqin", "близко"),
 "r_none": L("Bul fanlar jubı boyınsha dizimde baǵdar joq — basqa jubın tańlań.", "No programmes for this pair in our list — try another pair.", "Bu juftlik bo‘yicha ro‘yxatda yo‘nalish yo‘q — boshqa juftlikni tanlang.", "Для этой пары в списке нет направлений — выберите другую."),
 "gmin": L("eń tómen grant", "lowest grant mark", "eng past grant", "мин. грант"),
 "cmin": L("eń tómen kontrakt", "lowest contract mark", "eng past kontrakt", "мин. контракт"),
 "reset": L("Tazalaw", "Reset", "Tozalash", "Сбросить"),
 "list_h": L("Ótken jılǵı ótiw balları menen salıstırıw", "Compared with last year's pass marks", "O‘tgan yilgi o‘tish ballari bilan solishtirish", "Сравнение с прошлогодними проходными баллами"),
 "list_sub": L("2025/2026 qabıl · kúndizgi · ózbek toparları", "2025/2026 intake · full-time · Uzbek-language groups", "2025/2026 qabul · kunduzgi · o‘zbek guruhlari", "Набор 2025/2026 · очно · узбекские группы"),
 "f_all": L("Barlıq OTMlar", "All universities", "Barcha OTMlar", "Все вузы"),
 "f_nukus": L("Tek Nókis", "Nukus only", "Faqat Nukus", "Только Нукус"),
 "f_reach": L("Tek jetetuǵınlar", "Reachable only", "Faqat yetadiganlar", "Только доступные"),
 "so_l": L("Tártip", "Sort by", "Tartib", "Порядок"),
 "so_gap": L("Jaqınlıq boyınsha", "Closest first", "Yaqinlik bo‘yicha", "Сначала ближайшие"),
 "so_hi": L("Joqarı ball boyınsha", "Highest mark first", "Yuqori ball bo‘yicha", "Сначала высокие"),
 "so_lo": L("Tómen ball boyınsha", "Lowest mark first", "Past ball bo‘yicha", "Сначала низкие"),
 "th_grant": L("Grant", "Grant", "Grant", "Грант"), "th_con": L("Kontrakt", "Contract", "Kontrakt", "Контракт"),
 "st_grant": L("Grant ✓", "Grant ✓", "Grant ✓", "Грант ✓"), "st_con": L("Kontrakt ✓", "Contract ✓", "Kontrakt ✓", "Контракт ✓"),
 "st_near": L("Jaqın", "Close", "Yaqin", "Близко"), "st_low": L("Házirshe jetpeydi", "Not yet", "Hozircha yetmaydi", "Пока нет"),
 "no_q": L("orın joq", "no places", "o‘rin yo‘q", "мест нет"),
 "need_g": L("Grantqa ≈{n} durıs juwap jetpeydi (1-pán)", "≈{n} more correct in subject 1 for a grant", "Grantga 1-fandan yana ≈{n} to‘g‘ri javob kerak", "Для гранта ещё ≈{n} верных по предмету 1"),
 "need_c": L("Kontraktqa ≈{n} durıs juwap jetpeydi (1-pán)", "≈{n} more correct in subject 1 for a contract", "Kontraktga 1-fandan yana ≈{n} to‘g‘ri javob kerak", "Для контракта ещё ≈{n} верных по предмету 1"),
 "above": L("+{x} ball artıq", "+{x} above", "+{x} ball ortiq", "+{x} сверх"),
 "keg": L("Kegeyli rayonı kvotası", "Kegeyli district quota", "Kegeyli tumani kvotasi", "Квота Кегейлийского района"),
 "keg_p": L("QMI da Kegeyli rayonı jasawshıları ushın bólek (maqsetli) grant orınları bar — olardıń ótiw balı ulıwma konkursta tómenirek bolǵan.", "The Medical Institute has separate (targeted) grant places for Kegeyli district residents — their pass mark was much lower than in the open competition.", "Tibbiyot institutida Kegeyli tumani aholisi uchun alohida (maqsadli) grant o‘rinlari bor — ularning o‘tish bali umumiy tanlovdan ancha past bo‘lgan.", "В мединституте есть отдельные (целевые) гранты для жителей Кегейлийского района — их проходной балл был намного ниже общего конкурса."),
 "rules_h": L("Ball qalay esaplanadı", "How the score is counted", "Ball qanday hisoblanadi", "Как считается балл"),
 "t_block": L("Blok", "Block", "Blok", "Блок"), "t_q": L("Soraw", "Questions", "Savol", "Вопросов"), "t_pt": L("1 soraw", "Per question", "1 savol", "За вопрос"), "t_max": L("Maks.", "Max", "Maks.", "Макс."),
 "t_sum": L("Jámi", "Total", "Jami", "Итого"),
 "cert_h": L("Sertifikatlar qansha ball beredi", "What certificates are worth", "Sertifikatlar qancha ball beradi", "Сколько дают сертификаты"),
 "c1": L("<b>A+ (70–75) hám A (65–69,9)</b> — sol pán ushın maksimal ball: 1-pán 93, 2-pán 63.", "<b>A+ (70–75) and A (65–69.9)</b> — full marks for that subject: 93 for subject 1, 63 for subject 2.", "<b>A+ (70–75) va A (65–69,9)</b> — shu fan uchun maksimal ball: 1-fan 93, 2-fan 63.", "<b>A+ (70–75) и A (65–69,9)</b> — максимум по предмету: 93 за предмет 1, 63 за предмет 2."),
 "c2": L("<b>B+, B, C+, C (46–64,9)</b> — proporcional: sertifikat balı ÷ 65 × maksimal. Mısalı, 60 ball 1-pánde 85,8 beredi.", "<b>B+, B, C+, C (46–64.9)</b> — proportional: certificate score ÷ 65 × maximum. For example, 60 gives 85.8 as subject 1.", "<b>B+, B, C+, C (46–64,9)</b> — proporsional: sertifikat bali ÷ 65 × maksimal. Masalan, 60 ball 1-fanda 85,8 beradi.", "<b>B+, B, C+, C (46–64,9)</b> — пропорционально: балл ÷ 65 × максимум. Например, 60 баллов дают 85,8 по предмету 1."),
 "c3": L("<b>Shet tili:</b> B2 hám joqarı (IELTS 5.5+, TOEFL iBT 72+, milliy B2/C1) — maksimal; B1 — maksimaldıń 75%.", "<b>Foreign language:</b> B2 or higher (IELTS 5.5+, TOEFL iBT 72+, national B2/C1) — full marks; B1 — 75% of the maximum.", "<b>Chet tili:</b> B2 va yuqori (IELTS 5.5+, TOEFL iBT 72+, milliy B2/C1) — maksimal; B1 — maksimalning 75%.", "<b>Иностранный язык:</b> B2 и выше (IELTS 5.5+, TOEFL iBT 72+, нац. B2/C1) — максимум; B1 — 75% максимума."),
 "c4": L("<b>Májbúriy pánler:</b> ana tili, matematika yamasa Ózbekstan tariyxınan milliy sertifikat sol pánge tolıq 11 ball beredi.", "<b>Mandatory subjects:</b> a national certificate in native language, mathematics or History of Uzbekistan gives the full 11 points for that subject.", "<b>Majburiy fanlar:</b> ona tili, matematika yoki O‘zbekiston tarixidan milliy sertifikat shu fan uchun to‘liq 11 ball beradi.", "<b>Обязательные предметы:</b> нац. сертификат по родному языку, математике или истории Узбекистана даёт полные 11 баллов за этот предмет."),
 "c5": L("Kalkulyator sertifikat penen test nátiyjesiniń joqarısın aladı.", "The calculator uses whichever is higher: the certificate or the test.", "Kalkulyator sertifikat va test natijasining yuqorisini oladi.", "Калькулятор берёт большее из сертификата и теста."),
 "tips_h": L("Keńeslerimiz", "Our advice", "Maslahatlarimiz", "Наши советы"),
 "tip1": L("Ótiw balları hár jılı ózgeredi: 3–5 ball «qor» menen jobalań.", "Pass marks move every year: plan with a 3–5 point safety margin.", "O‘tish ballari har yili o‘zgaradi: 3–5 ball «zaxira» bilan rejalang.", "Проходные баллы меняются каждый год: закладывайте запас 3–5 баллов."),
 "tip2": L("IELTS 5.5 yamasa milliy B2 — shet tili bar baǵdarlarda eń úlken «tezlik»: 63 yamasa 93 ball testsiz.", "IELTS 5.5 or a national B2 is the biggest shortcut for programmes with a foreign language: 63 or 93 points with no test.", "IELTS 5.5 yoki milliy B2 — chet tili bor yo‘nalishlarda eng katta «yorliq»: 63 yoki 93 ball testsiz.", "IELTS 5.5 или национальный B2 — главный козырь для направлений с иностранным языком: 63 или 93 балла без теста."),
 "tip3": L("Qaraqalpaq tilindegi toparlardıń ótiw balları basqasha (kóbinese tómenirek) bolıwı múmkin — my.uzbmb.uz ta tekseriń.", "Karakalpak-language groups have their own pass marks (often lower) — check them on my.uzbmb.uz.", "Qoraqalpoq tilidagi guruhlarning o‘tish ballari boshqacha (ko‘pincha pastroq) — my.uzbmb.uz da tekshiring.", "У каракалпакских групп свои проходные баллы (часто ниже) — проверьте на my.uzbmb.uz."),
 "tip4": L("Mektep keńesshisi menen baǵdarlar dizimin birge dúziń — 5 OTM ǵa arza beriw múmkin.", "Build your list of choices with our school counselor — you can apply to up to 5 universities.", "Yo‘nalishlar ro‘yxatini maktab maslahatchisi bilan birga tuzing — 5 tagacha OTMga ariza berish mumkin.", "Составьте список с нашим школьным консультантом — можно подать заявление максимум в 5 вузов."),
 "disc": L("Bul shamalaw ǵana. Ótiw balları konkursqa baylanıslı hám hár jılı ózgeredi; dizim tek ayırım OTMlardı qamtıydı. Rásmiy maǵlıwmat hám arza: my.uzbmb.uz.", "This is an estimate only. Pass marks depend on the competition and change every year, and the list covers selected universities. Official data and applications: my.uzbmb.uz.", "Bu faqat taxmin. O‘tish ballari tanlovga bog‘liq va har yili o‘zgaradi; ro‘yxat faqat ayrim OTMlarni o‘z ichiga oladi. Rasmiy ma’lumot va ariza: my.uzbmb.uz.", "Это только оценка. Проходные баллы зависят от конкурса и меняются ежегодно; список охватывает отдельные вузы. Официальные данные и подача: my.uzbmb.uz."),
 "src": L("Derekler", "Sources", "Manbalar", "Источники"),
 "pill": L("Nátiyjelerge", "See results", "Natijalarga", "К результатам"),
 "res_h": L("Nátiyje", "Result", "Natija", "Результат"),
}

SOURCES = [("Bilim va malakalarni baholash agentligi — my.uzbmb.uz", "https://my.uzbmb.uz/"),
           ("infoedu.uz — OTM kirish ballari 2025–2026", "https://infoedu.uz/oliygoh/viloyat/qoraqalpogiston"),
           ("oliygoh.uz — kirish ballari 2025", "https://oliygoh.uz/oliygohlar/qoraqalpogiston-tibbiyot-instituti/2025"),
           ("infoedu.uz — B1 sertifikatiga 75 foiz ball", "https://infoedu.uz/b1-sertifikatiga-75-foiz-ball"),
           ("anhor.uz — 2025 o‘rtacha o‘tish ballari", "https://anhor.uz/uzl/yangiliklar/abituriyentlar-otm-yonalishlar-tanlash")]


def body(i, href):
    pairs = []
    for p in PROG:
        k = (p[2], p[3])
        if k not in pairs:
            pairs.append(k)
    cnt = {k: sum(1 for p in PROG if (p[2], p[3]) == k) for k in pairs}
    pairs.sort(key=lambda k: -cnt[k])
    data = {"p": [[p[0], p[1], p[2], p[3], p[4], p[5], p[6] if len(p) > 6 else ""] for p in PROG],
            "u": {k: [v[0][i], v[1][i], v[2][i], v[3]] for k, v in UNIS.items()},
            "s": {k: v[i] for k, v in SUBJ.items()}, "lang": sorted(LANGSUBJ),
            "pairs": [[a, b, cnt[(a, b)]] for a, b in pairs],
            "t": {k: v[i] for k, v in U.items()}}
    stats = "".join(f'<div><b>{n}</b><span>{t[i]}</span></div>' for n, t in STATS)
    T = lambda k: U[k][i]
    mand = "".join(f'<div class="dt-row" data-m="{k}"><div class="dt-rl"><b>{T("m_" + k)}</b>'
                   f'<label class="dt-chk"><input type="checkbox" data-mc="{k}"> <span>{T("m_cert")}</span></label></div>'
                   f'<div class="dt-step"><button type="button" data-d="-1" aria-label="−">−</button><output>0</output><button type="button" data-d="1" aria-label="+">+</button></div>'
                   f'<input type="range" min="0" max="10" value="0" aria-label="{T("m_" + k)} — {T("correct")}"><em class="dt-pts">0</em></div>'
                   for k in ("ona", "ma", "tar"))
    def sblock(n):
        return (f'<fieldset class="card dt-blk dt-s{n}" id="dt-s{n}"><legend><span class="dt-no">{n + 1}</span><span><b>{T("s_s%d" % n)}: <i class="dt-sn"></i></b><small>{T("s_s%d_d" % n)}</small></span><em class="dt-bt">0</em></legend>'
                f'<div class="dt-row"><div class="dt-rl"><b>{T("correct")}</b></div>'
                f'<div class="dt-step"><button type="button" data-d="-1" aria-label="−">−</button><output>0</output><button type="button" data-d="1" aria-label="+">+</button></div>'
                f'<input type="range" min="0" max="30" value="0" aria-label="{T("correct")}"><em class="dt-pts">0</em></div>'
                f'<div class="dt-cert"><label class="dt-cn">{T("cert_nat")} <input type="number" inputmode="decimal" min="0" max="75" step="0.1" placeholder="{T("cert_ph")}"></label>'
                f'<label class="dt-cl">{T("cert_lang")} <select><option value="0">{T("l0")}</option><option value="1">{T("l1")}</option><option value="2">{T("l2")}</option></select></label>'
                f'<span class="dt-lv" aria-live="polite"></span></div></fieldset>')
    src = "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a></li>' for n, u in SOURCES)
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return (f'<div class="dt-hero"><div><span class="dt-badge">DTM · BMBA · {YEAR}</span><p class="lead2">{T("lead").format(n=len(PROG))}</p></div>'
            f'<div class="dt-stats">{stats}</div></div>'
            f'<div class="dt-grid" id="dt"><div class="dt-in">'
            f'<div class="card dt-blk dt-pair"><label for="dt-pair"><span class="dt-no">●</span><b>{T("s_pair")}</b></label><select id="dt-pair"></select><div class="dt-pchips" id="dt-pchips"></div></div>'
            f'<fieldset class="card dt-blk dt-mand" id="dt-mand"><legend><span class="dt-no">1</span><span><b>{T("s_mand")}</b><small>{T("s_mand_d")}</small></span><em class="dt-bt">0</em></legend>{mand}</fieldset>'
            f'{sblock(1)}{sblock(2)}'
            f'<button type="button" class="btn s dt-reset" id="dt-reset">↺ {T("reset")}</button></div>'
            f'<aside class="dt-out" id="dt-out" aria-live="polite"><div class="card dt-res"><h2 class="dt-rh">{T("res_h")}</h2>'
            f'<div class="dt-gauge"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="dt-gt"/><circle cx="60" cy="60" r="52" class="dt-gv" id="dt-gv"/><line id="dt-gm1" class="dt-gmk g" x1="60" y1="2" x2="60" y2="14"/><line id="dt-gm2" class="dt-gmk c" x1="60" y1="2" x2="60" y2="14"/></svg>'
            f'<div class="dt-gn"><b id="dt-tot">0</b><small>{T("r_of")}</small></div></div>'
            f'<p class="dt-gcap" id="dt-gcap"></p><div class="dt-bar" id="dt-bar"></div><ul class="dt-leg" id="dt-leg"></ul><p class="dt-bonus" id="dt-bonus" hidden></p>'
            f'<div class="dt-sum" id="dt-sum"></div></div></aside></div>'
            f'<section class="dt-listw" id="dt-list"><div class="dt-lh"><div><h2>{T("list_h")}</h2><p class="note">{T("list_sub")}</p></div>'
            f'<div class="dt-flt"><select id="dt-uni" aria-label="{T("f_all")}"></select><select id="dt-sort" aria-label="{T("so_l")}"><option value="gap">{T("so_gap")}</option><option value="hi">{T("so_hi")}</option><option value="lo">{T("so_lo")}</option></select>'
            f'<label class="dt-chk"><input type="checkbox" id="dt-reach"> <span>{T("f_reach")}</span></label></div></div>'
            f'<div id="dt-rows" class="dt-rows"></div><p class="card dt-keg"><span class="dt-kb">★ {T("keg")}</span> {T("keg_p")}</p></section>'
            f'<div class="dt-info"><div class="card"><h2>{T("rules_h")}</h2><table class="dt-tab"><thead><tr><th>{T("t_block")}</th><th>{T("t_q")}</th><th>{T("t_pt")}</th><th>{T("t_max")}</th></tr></thead><tbody>'
            f'<tr><td>{T("s_mand")}</td><td>3 × 10</td><td>1,1</td><td>33</td></tr><tr><td>{T("s_s1")}</td><td>30</td><td>3,1</td><td>93</td></tr><tr><td>{T("s_s2")}</td><td>30</td><td>2,1</td><td>63</td></tr>'
            f'<tr class="dt-tt"><td>{T("t_sum")}</td><td>90</td><td></td><td>189</td></tr></tbody></table></div>'
            f'<div class="card"><h2>{T("cert_h")}</h2><ul class="dt-cul"><li>{T("c1")}</li><li>{T("c2")}</li><li>{T("c3")}</li><li>{T("c4")}</li></ul><p class="note">{T("c5")}</p></div>'
            f'<div class="card dt-tips"><h2>{T("tips_h")}</h2><ol><li>{T("tip1")}</li><li>{T("tip2")}</li><li>{T("tip3")}</li><li>{T("tip4")}</li></ol></div></div>'
            f'<p class="note dt-disc">⚠ {T("disc")}</p><details class="card dt-src"><summary>{T("src")}</summary><ul>{src}</ul></details>'
            f'<a class="dt-pill" id="dt-pill" href="#dt-out"><b id="dt-ptot">0</b><span>/189 · {T("pill")} ↓</span></a>'
            f'<script>{js}</script>')


JS = r"""(function(){
var D=__DATA__,T=D.t,$=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var KEY='dtm-calc-v1',st;
function dflt(){return {pair:D.pairs[0][0]+'|'+D.pairs[0][1],m:{ona:[6,0],ma:[6,0],tar:[6,0]},s:[[18,'',0],[18,'',0]],uni:'',sort:'gap',reach:false}}
try{st=JSON.parse(localStorage.getItem(KEY))}catch(e){}
if(!st||!st.m||!st.s)st=dflt();
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
function f1(x){return (Math.round(x*10)/10).toFixed(1)}
var MAXS=[93,63],W=[3.1,2.1];
var sel=$('#dt-pair');
D.pairs.forEach(function(p){var o=document.createElement('option');o.value=p[0]+'|'+p[1];o.textContent=D.s[p[0]]+' + '+D.s[p[1]]+' · '+T.pair_n.replace('{n}',p[2]);sel.appendChild(o)});
var chips=$('#dt-pchips');
D.pairs.slice(0,6).forEach(function(p){var b=document.createElement('button');b.type='button';b.dataset.v=p[0]+'|'+p[1];b.textContent=D.s[p[0]]+' + '+D.s[p[1]];chips.appendChild(b)});
var us=$('#dt-uni');
[['',T.f_all],['nukus',T.f_nukus]].concat(Object.keys(D.u).map(function(k){return [k,D.u[k][0]+' — '+D.u[k][1]]})).forEach(function(x){var o=document.createElement('option');o.value=x[0];o.textContent=x[1];us.appendChild(o)});
function lvl(c){if(c>=70)return 'A+';if(c>=65)return 'A';if(c>=60)return 'B+';if(c>=55)return 'B';if(c>=50)return 'C+';if(c>=46)return 'C';return ''}
function certPts(n,subj,cn,cl){var mx=MAXS[n];
 if(D.lang.indexOf(subj)>=0){return cl==2?mx:cl==1?mx*0.75:0}
 if(cn===''||isNaN(cn))return 0;cn=+cn;if(cn>=65)return mx;if(cn>=46)return cn/65*mx;return 0}
function calc(){var pr=st.pair.split('|'),r={m:0,mb:0,s:[0,0],sb:[0,0],st:[0,0],uc:[false,false]};
 ['ona','ma','tar'].forEach(function(k){var v=st.m[k];var t=v[0]*1.1;if(v[1]){r.mb+=11-t;t=11}r.m+=t});
 for(var n=0;n<2;n++){var s=st.s[n],t=s[0]*W[n],c=certPts(n,pr[n],s[1],s[2]);r.st[n]=t;if(c>t){r.uc[n]=true;r.sb[n]=c-t;t=c}r.s[n]=t}
 r.tot=r.m+r.s[0]+r.s[1];r.bonus=r.mb+r.sb[0]+r.sb[1];return r}
function bindRow(row,get,set,max){var rg=$('input[type=range]',row),out=$('output',row);
 function show(){var v=get();rg.value=v;out.textContent=v}
 rg.addEventListener('input',function(){set(+rg.value);upd()});
 $$('.dt-step button',row).forEach(function(b){b.addEventListener('click',function(){set(Math.max(0,Math.min(max,get()+(+b.dataset.d))));upd()})});
 return show}
var shows=[];
$$('#dt-mand .dt-row').forEach(function(row){var k=row.dataset.m,cb=$('input[type=checkbox]',row);
 shows.push(bindRow(row,function(){return st.m[k][0]},function(v){st.m[k][0]=v},10));
 shows.push(function(){cb.checked=!!st.m[k][1];row.classList.toggle('dt-on',!!st.m[k][1])});
 cb.addEventListener('change',function(){st.m[k][1]=cb.checked?1:0;upd()})});
[1,2].forEach(function(n){var fs=$('#dt-s'+n),j=n-1,row=$('.dt-row',fs),cn=$('.dt-cn input',fs),cl=$('.dt-cl select',fs);
 shows.push(bindRow(row,function(){return st.s[j][0]},function(v){st.s[j][0]=v},30));
 shows.push(function(){cn.value=st.s[j][1];cl.value=st.s[j][2]});
 cn.addEventListener('input',function(){var v=cn.value.trim();if(v!==''&&+v>75)v='75';st.s[j][1]=v;upd()});
 cl.addEventListener('change',function(){st.s[j][2]=+cl.value;upd()})});
sel.addEventListener('change',function(){st.pair=sel.value;upd()});
chips.addEventListener('click',function(e){var b=e.target.closest('button');if(b){st.pair=b.dataset.v;upd()}});
us.addEventListener('change',function(){st.uni=us.value;upd()});
$('#dt-sort').addEventListener('change',function(e){st.sort=e.target.value;upd()});
$('#dt-reach').addEventListener('change',function(e){st.reach=e.target.checked;upd()});
$('#dt-reset').addEventListener('click',function(){st=dflt();upd()});
function status(S,p){var g=p[4],c=p[5];
 if(g!=null&&S>=g)return 'g';if(c!=null&&S>=c)return (g!=null&&S>=g-5)?'cn':'c';
 if((g!=null&&S>=g-5)||(c!=null&&S>=c-5))return 'n';return 'l'}
function stLbl(s){return s=='g'?T.st_grant:s=='c'||s=='cn'?T.st_con:s=='n'?T.st_near:T.st_low}
function upd(){var pr=st.pair.split('|'),r=calc(),S=Math.round(r.tot*10)/10;
 sel.value=st.pair;us.value=st.uni;$('#dt-sort').value=st.sort;$('#dt-reach').checked=!!st.reach;
 $$('button',chips).forEach(function(b){b.classList.toggle('on',b.dataset.v==st.pair)});
 shows.forEach(function(f){f()});
 $$('#dt-mand .dt-row').forEach(function(row){var k=row.dataset.m,v=st.m[k];$('.dt-pts',row).textContent=f1(v[1]?11:v[0]*1.1)});
 $('#dt-mand .dt-bt').textContent=f1(r.m);
 [1,2].forEach(function(n){var j=n-1,fs=$('#dt-s'+n),sub=pr[j],isL=D.lang.indexOf(sub)>=0,s=st.s[j];
  $('.dt-sn',fs).textContent=D.s[sub];$('.dt-pts',fs).textContent=f1(r.st[j]);$('.dt-bt',fs).textContent=f1(r.s[j]);
  $('.dt-cn',fs).hidden=isL;$('.dt-cl',fs).hidden=!isL;
  var lv=$('.dt-lv',fs),h='';
  if(isL){if(s[2]>0)h='<i class="dt-lb">'+(s[2]==2?'B2+':'B1')+'</i> '+f1(certPts(j,sub,'',s[2]))+' · '+(r.uc[j]?T.use_cert:T.use_test)}
  else if(s[1]!==''&&!isNaN(s[1])){var L=lvl(+s[1]);h=L?'<i class="dt-lb">'+L+'</i> '+f1(certPts(j,sub,s[1],0))+' · '+(+s[1]>=65?T.lv_max:T.lv_prop)+' · '+(r.uc[j]?T.use_cert:T.use_test):T.lv_low}
  lv.innerHTML=h;fs.classList.toggle('dt-on',r.uc[j])});
 $('#dt-tot').textContent=f1(S);$('#dt-ptot').textContent=f1(S);
 var C=2*Math.PI*52,gv=$('#dt-gv');gv.style.strokeDasharray=C;gv.style.strokeDashoffset=C*(1-S/189);
 var segs=[[r.m-r.mb,'m',T.r_mand],[r.s[0]-r.sb[0],'s1',D.s[pr[0]]],[r.s[1]-r.sb[1],'s2',D.s[pr[1]]],[r.bonus,'b',T.r_bonus]];
 $('#dt-bar').innerHTML=segs.map(function(x){return x[0]>0.05?'<i class="dt-'+x[1]+'" style="width:'+(x[0]/189*100)+'%"></i>':''}).join('');
 $('#dt-leg').innerHTML=segs.map(function(x){return '<li class="dt-'+x[1]+'"><span></span>'+x[2]+'<b>'+f1(x[0])+'</b></li>'}).join('');
 var bo=$('#dt-bonus');bo.hidden=r.bonus<0.05;bo.innerHTML='★ '+T.r_bonus+': <b>+'+f1(r.bonus)+'</b>';
 var P=D.p.filter(function(p){return p[2]==pr[0]&&p[3]==pr[1]});
 var cg=0,cc=0,cn=0;P.forEach(function(p){var s=status(S,p);if(s=='g')cg++;else if(s=='c'||s=='cn')cc++;else if(s=='n')cn++});
 $('#dt-sum').innerHTML=P.length?'<div class="dt-cnt g"><b>'+cg+'</b>'+T.r_grant+'</div><div class="dt-cnt c"><b>'+cc+'</b>'+T.r_con+'</div><div class="dt-cnt n"><b>'+cn+'</b>'+T.r_near+'</div><a class="btn p dt-go" href="#dt-list">'+T.list_h+' ↓</a>':'<p>'+T.r_none+'</p>';
 var gm=P.filter(function(p){return p[4]!=null}).map(function(p){return p[4]}),cm=P.filter(function(p){return p[5]!=null}).map(function(p){return p[5]});
 function mk(id,arr){var el=$(id);if(!arr.length){el.style.display='none';return}el.style.display='';var v=Math.min.apply(null,arr),a=v/189*360;el.setAttribute('transform','rotate('+a+' 60 60)')}
 mk('#dt-gm1',gm);mk('#dt-gm2',cm);
 $('#dt-gcap').innerHTML=(gm.length?'<span class="g">▍'+T.gmin+': <b>'+f1(Math.min.apply(null,gm))+'</b></span>':'')+(cm.length?'<span class="c">▍'+T.cmin+': <b>'+f1(Math.min.apply(null,cm))+'</b></span>':'');
 var L=P.filter(function(p){if(st.uni=='nukus'&&D.u[p[0]][2]!=D.u.ksu[2])return false;if(st.uni&&st.uni!='nukus'&&p[0]!=st.uni)return false;if(st.reach){var s=status(S,p);return s!='l'&&s!='n'}return true});
 function key(p){var m=p[4]!=null?p[4]:p[5];return m}
 var RK={g:0,cn:1,c:1,n:2,l:3};function gap(p){var g=p[4],c=p[5];if(g!=null&&S<g)return g-S;if(c!=null&&S<c)return c-S;return -(g!=null?g:c)}
 L.sort(function(a,b){if(st.sort=='hi')return key(b)-key(a);if(st.sort=='lo')return key(a)-key(b);var ra=RK[status(S,a)],rb=RK[status(S,b)];return ra-rb||gap(a)-gap(b)});
 var rows=L.map(function(p){var u=D.u[p[0]],s=status(S,p),g=p[4],c=p[5],w=function(v){return v==null?0:v/189*100};
  var need='',uc=r.uc[0];if(s!='g'){var tg=(g!=null&&g<=189)?g:null,tc=c;var tgt=tg!=null?tg:null;if(tgt!=null){var q=Math.ceil((tgt-S)/3.1);var left=30-st.s[0][0];need=q<=left&&!uc?T.need_g.replace('{n}',q):''}
   if(!need&&!uc&&tc!=null&&S<tc){var q2=Math.ceil((tc-S)/3.1);if(q2<=30-st.s[0][0])need=T.need_c.replace('{n}',q2)}}
  var ab=s=='g'?T.above.replace('{x}',f1(S-g)):(s=='c'||s=='cn')?T.above.replace('{x}',f1(S-c)):'';
  return '<article class="dt-pr dt-'+s+'"><div class="dt-ph"><span class="dt-ub" style="--u:'+u[3]+'" title="'+u[1]+'">'+u[0]+'</span><div><b>'+p[1]+'</b><small>'+u[1]+' · '+u[2]+(p[6]=='keg'?' · <i class="dt-kb">★ '+T.keg+'</i>':'')+'</small></div><em class="dt-st">'+stLbl(s)+'</em></div>'
  +'<div class="dt-track"><i class="dt-mc" style="left:'+w(c)+'%;'+(c==null?'display:none':'')+'"></i><i class="dt-mg" style="left:'+w(g)+'%;'+(g==null?'display:none':'')+'"></i><i class="dt-me" style="left:'+(S/189*100)+'%"></i></div>'
  +'<div class="dt-nums"><span class="g">'+T.th_grant+': <b>'+(g!=null?f1(g):'—')+'</b>'+(g==null?' <small>'+T.no_q+'</small>':'')+'</span><span class="c">'+T.th_con+': <b>'+(c!=null?f1(c):'—')+'</b>'+(c==null?' <small>'+T.no_q+'</small>':'')+'</span>'+(ab?'<span class="ok">'+ab+'</span>':'')+(need?'<span class="nd">'+need+'</span>':'')+'</div></article>'});
 $('#dt-rows').innerHTML=rows.length?rows.join(''):'<p class="card">'+T.r_none+'</p>';
 $('.dt-keg').hidden=!P.some(function(p){return p[6]=='keg'});
 save()}
var pill=$('#dt-pill'),out=$('#dt-out');
if('IntersectionObserver' in window){new IntersectionObserver(function(e){pill.classList.toggle('dt-hide',e[0].isIntersecting)}).observe(out)}
upd()})();"""
