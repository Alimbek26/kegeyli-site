# Achievements: hub page + Olympiads + Certificates (4 languages: kaa, en, uz, ru).
# Certificate numbers are counted automatically from graduates.py (CERT_SUBJ, CERTS, BEST_SAT).
# OLYMPIAD RESULTS ARE KEPT IN THE PORTAL (portal/olympiads.html): olymplive.py reads them at every build. The list OLYMP below is only the
# spare for a build that reaches neither the portal nor the copy on the live site; its entries look like this:
#   year:  "2025/2026" (or None if unknown)
#   stage: "school" | "district" | "region" | "republic" | "intl"
#   award: "gold" | "silver" | "bronze" | "p1" | "p2" | "p3" | "final" | "prize"
#   subj:  subject key from SUBJ below (or None)
#   name:  olympiad name in 4 languages; who: optional student/class text in 4 languages (only with permission)
import collections, datetime, html
import certcount as CC
import certdl as CDL
import certlive as CL
import graduates as G
from resultlive import years
import honours as HB
import natcert as NC
import offers as OF
import olymplive as OLV

T4 = lambda a, b, c, d: (a, b, c, d)
SUBS = ["achievements/", "achievements/olympiads/", "achievements/certificates/", NC.SUB, OF.SUB, OF.PSUB, "achievements/sat/", "achievements/ielts/"]
NAME = {
 "achievements/": ("Jetiskenlikler", "Achievements", "Yutuqlar", "Достижения"),
 "achievements/olympiads/": ("Olimpiadalar", "Olympiads", "Olimpiadalar", "Олимпиады"),
 "achievements/certificates/": ("Sertifikatlar", "Certificates", "Sertifikatlar", "Сертификаты"),
 NC.SUB: NC.NAME,
 OF.SUB: OF.NAME,
 OF.PSUB: OF.PNAME,
 "achievements/sat/": ("SAT nátiyjeleri", "SAT results", "SAT natijalari", "Результаты SAT"),
 "achievements/ielts/": ("IELTS nátiyjeleri", "IELTS results", "IELTS natijalari", "Результаты IELTS"),
}
DESC = {
 "achievements/": ("Kegeyli rayonı qánigelestirilgen mektebi oqıwshılarınıń olimpiada hám sertifikat jetiskenlikleri.",
                   "Olympiad results and certificates earned by students of Kegeyli District Specialized School.",
                   "Kegeli tumani ixtisoslashtirilgan maktabi o‘quvchilarining olimpiada va sertifikat yutuqlari.",
                   "Олимпиадные результаты и сертификаты учеников Кегейлийской районной специализированной школы."),
 "achievements/olympiads/": ("Mektep oqıwshılarınıń pán olimpiadaları hám STEM jarıslarındaǵı nátiyjeleri.",
                             "Our students’ results at subject olympiads and STEM competitions.",
                             "O‘quvchilarimizning fan olimpiadalari va STEM musobaqalaridagi natijalari.",
                             "Результаты наших учеников на предметных олимпиадах и STEM-конкурсах."),
 "achievements/certificates/": ("Pitkeriwshilerdiń milliy, CEFR, IELTS hám SAT sertifikatları: pánler, dárejeler hám ósiw.",
                                "National, CEFR, IELTS and SAT certificates of our graduates: subjects, levels and growth.",
                                "Bitiruvchilarning milliy, CEFR, IELTS va SAT sertifikatlari: fanlar, darajalar va o‘sish.",
                                "Национальные, CEFR, IELTS и SAT сертификаты выпускников: предметы, уровни и рост."),
 NC.SUB: NC.DESC,
 OF.SUB: OF.DESC,
 OF.PSUB: OF.PDESC,
 "achievements/sat/": ("Oqıwshılarımızdıń rásmiy SAT nátiyjeleri: jalpı ball, bólimler, procentiller hám 8 bilim tarawı.",
                       "Our students’ official SAT results: total scores, sections, percentiles and the 8 skill areas.",
                       "O‘quvchilarimizning rasmiy SAT natijalari: umumiy ball, bo‘limlar, persentillar va 8 ta bilim sohasi.",
                       "Официальные результаты SAT наших учеников: общий балл, разделы, процентили и 8 областей знаний."),
 "achievements/ielts/": ("Oqıwshılarımızdıń rásmiy IELTS Academic nátiyjeleri: ulıwma ball, 4 bólim hám CEFR dárejesi.",
                         "Our students’ official IELTS Academic results: overall band, the 4 sections and CEFR level.",
                         "O‘quvchilarimizning rasmiy IELTS Academic natijalari: umumiy ball, 4 ta bo‘lim va CEFR darajasi.",
                         "Официальные результаты IELTS Academic наших учеников: общий балл, 4 раздела и уровень CEFR."),
}
ICON = {
 "achievements/": ('<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>', "#b45309"),
 "achievements/olympiads/": ('<circle cx="12" cy="15" r="6"/><path d="M8.500 10.200L5 3h4l3 6 3-6h4l-3.500 7.200"/><path d="M12 12.500v5M10.500 13.500l1.500-1"/>', "#d97706"),
 OF.SUB: OF.ICON,
 OF.PSUB: OF.PICON,
 NC.SUB: ('<circle cx="12" cy="9" r="6"/><path d="M9 14.5L7.5 22l4.500-2.500L16.500 22 15 14.500"/><path d="M10 9l1.500 1.500L14.500 7.500"/>', "#a3202c"),
 "achievements/sat/": ('<path d="M4 19V5M4 19h16M8 15l3-4 3 2 5-6"/>', "#7c3aed"),
 "achievements/ielts/": ('<path d="M4 5h16v11H9l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>', "#d6452f"),
 "achievements/certificates/": ('<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M7 9h10M7 12h6"/><circle cx="16" cy="17" r="3"/><path d="M14.500 19.500L14 22l2-1 2 1-.5-2.500"/>', "#0b7a8f"),
}
SUBJ = {
 "math": ("Matematika", "Mathematics", "Matematika", "Математика"),
 "phys": ("Fizika", "Physics", "Fizika", "Физика"),
 "chem": ("Ximiya", "Chemistry", "Kimyo", "Химия"),
 "bio": ("Biologiya", "Biology", "Biologiya", "Биология"),
 "inf": ("Informatika", "Computer science", "Informatika", "Информатика"),
 "eng": ("Inglis tili", "English", "Ingliz tili", "Английский язык"),
 "stem": ("STEM", "STEM", "STEM", "STEM"),
 "astro": ("Astronomiya", "Astronomy", "Astronomiya", "Астрономия"),
 "hist": ("Tariyx", "History", "Tarix", "История"),
 "geo": ("Geografiya", "Geography", "Geografiya", "География"),
 "kaa": ("Qaraqalpaq tili", "Karakalpak language", "Qoraqalpoq tili", "Каракалпакский язык"),
 "uzb": ("Ózbek tili", "Uzbek language", "O‘zbek tili", "Узбекский язык"),
 "rus": ("Rus tili", "Russian language", "Rus tili", "Русский язык"),
}
STAGE = {  # order = ladder from bottom to top
 "school": ("Mektep basqıshı", "School stage", "Maktab bosqichi", "Школьный этап"),
 "district": ("Rayon basqıshı", "District stage", "Tuman bosqichi", "Районный этап"),
 "region": ("Respublika (Qaraqalpaqstan) basqıshı", "Karakalpakstan stage", "Qoraqalpog‘iston bosqichi", "Этап Каракалпакстана"),
 "republic": ("Respublikalıq", "National (Uzbekistan)", "Respublika", "Республиканский"),
 "intl": ("Xalıqaralıq", "International", "Xalqaro", "Международный"),
}
AWARD = {  # text, colour
 "gold": (("Altın medal", "Gold medal", "Oltin medal", "Золотая медаль"), "#d4a017"),
 "silver": (("Gúmis medal", "Silver medal", "Kumush medal", "Серебряная медаль"), "#8a97a3"),
 "bronze": (("Bronza medal", "Bronze medal", "Bronza medal", "Бронзовая медаль"), "#b4693a"),
 "p1": (("1-orın", "1st place", "1-o‘rin", "1-е место"), "#d4a017"),
 "p2": (("2-orın", "2nd place", "2-o‘rin", "2-е место"), "#8a97a3"),
 "p3": (("3-orın", "3rd place", "3-o‘rin", "3-е место"), "#b4693a"),
 "final": (("Finalist", "Finalist", "Finalchi", "Финалист"), "#0b7a8f"),
 "prize": (("Sıylıq iyesi", "Prize-winner", "Sovrindor", "Призёр"), "#7c3aed"),
 "semi": (("Yarım finalist", "Semifinalist", "Yarim finalchi", "Полуфиналист"), "#2563eb"),
}
# who: surname first, like every list of results. photo: a picture already published on the News page; it links to that post.
OLYMP = [
 dict(year="2026/2027", stage="region", award="p3", subj="hist",
      name=("«Tiykarǵı pán olimpiadası», tariyx — Qaraqalpaqstan Respublikalıq basqıshı", "Core Subject Olympiad in History — Karakalpakstan stage", "«Asosiy fan olimpiadasi», tarix — Qoraqalpog‘iston Respublikasi bosqichi", "«Олимпиада по основным предметам», история — этап Республики Каракалпакстан"),
      who=("Razatdinov Sultanbek (10-«B» klass), muǵallimi Jarılqasınov Aynazar", "Razatdinov Sultanbek (Grade 10-B), teacher Jarilqasinov Aynazar", "Razatdinov Sultanbek (10-«B» sinf), ustozi Jarilqasinov Aynazar", "Разатдинов Султанбек (10 «Б» класс), учитель Жарылкасынов Айназар"),
      extra=("96,6 ball", "96.6 points", "96,6 ball", "96,6 балла"), photo="news/razatdinov-history-olympiad-2026.jpg"),
 dict(year="2022/2023", stage="republic", award="prize", subj="math",
      name=("Matematikadan Respublika pán olimpiadası, saralaw basqıshı", "Republican Mathematics Olympiad, qualifying round", "Matematika bo‘yicha Respublika fan olimpiadasi, saralash bosqichi", "Республиканская олимпиада по математике, отборочный этап"),
      who=("Saparniyazov Artıqbay (10-klass) hám Jumabaev Ádilbek (11-klass)", "Saparniyazov Artıqbay (Grade 10) and Jumabaev Adilbek (Grade 11)", "Saparniyazov Artiqbay (10-sinf) va Jumabaev Adilbek (11-sinf)", "Сапарниязов Артыкбай (10 класс) и Жумабаев Адилбек (11 класс)"),
      extra=("Ekewine de PDP University-diń 12 000 000 swmlıq grantı", "A 12,000,000 so‘m PDP University grant for each of them", "Ikkalasiga ham PDP Universityning 12 000 000 so‘mlik granti", "Каждому — грант PDP University на 12 000 000 сумов"), photo="news/pdp-grant.jpg"),
 dict(year="2025/2026", stage="intl", award="semi", subj="astro",
      name=("Xalıqaralıq astronomiya hám astrofizika jarısı (IAAC 2026)", "International Astronomy and Astrophysics Competition (IAAC 2026)", "Xalqaro astronomiya va astrofizika musobaqasi (IAAC 2026)", "Международное соревнование по астрономии и астрофизике (IAAC 2026)"),
      who=("Abdullaeva Gulnur (10-klass)", "Abdullaeva Gulnur (Grade 10)", "Abdullaeva Gulnur (10-sinf)", "Абдуллаева Гульнур (10 класс)"),
      extra=("Saralaw basqıshınan ótip, yarım final (Pre-Final) basqıshına qatnastı", "Passed the Qualification Round and took part in the Pre-Final (semi-final) Round", "Saralash bosqichidan o‘tib, yarim final (Pre-Final) bosqichida qatnashdi", "Прошла отборочный тур и участвовала в полуфинале (Pre-Final Round)"), photo="news/iaac-2026.jpg"),
 dict(year="2025/2026", stage="republic", award="bronze", subj="math",   # named with the student's permission (26 Dec 2026); the diploma photo was not asked about
      name=("AKHU STEM olimpiadası", "AKHU STEM Olympiad", "AKHU STEM olimpiadasi", "Олимпиада AKHU STEM"),
      who=("Tolıbaeva Hurlixa (11-klass)", "Tolibaeva Hurlixa (Grade 11)", "Tolibaeva Hurlixa (11-sinf)", "Толыбаева Хурлиха (11 класс)"),
      extra=("2026-jıl 6-may", "6 May 2026", "2026-yil 6-may", "6 мая 2026 года")),
 dict(year=None, stage="republic", award="final", subj="stem",
      name=("AKHU STEM olimpiadası", "AKHU STEM Olympiad", "AKHU STEM olimpiadasi", "Олимпиада AKHU STEM"),
      extra=("MAAB akademiyasınıń 25 mln sumlıq vaucheri", "25 million so‘m voucher from MAAB academy", "MAAB akademiyasining 25 mln so‘mlik vaucheri", "Ваучер академии MAAB на 25 млн сумов")),
 dict(year=None, stage="district", award="p3", subj=None,
      name=("Pán olimpiadası", "Subject olympiad", "Fan olimpiadasi", "Предметная олимпиада")),
]

X = {
 "tag": ("Mektep maqtanıshı", "Our pride", "Maktab faxri", "Гордость школы"),
 "lead": ("Oqıwshılarımızdıń olimpiadalardaǵı hám sertifikat imtihanlarındaǵı nátiyjeleri — bir orında.",
          "Our students’ olympiad results and certificate exam results — all in one place.",
          "O‘quvchilarimizning olimpiadalar va sertifikat imtihonlaridagi natijalari — bir joyda.",
          "Результаты наших учеников на олимпиадах и сертификационных экзаменах — в одном месте."),
 "h_cert": ("sertifikat (milliy hám CEFR)", "national and CEFR certificates", "ta sertifikat (milliy va CEFR)", "национальных и CEFR сертификатов"),
 "h_grad": ("pitkeriwshide sertifikat bar", "graduates with a certificate", "nafar bitiruvchida sertifikat bor", "выпускников с сертификатом"),
 "h_top": ("A hám A+ nátiyje", "A and A+ results", "ta A va A+ natija", "результатов A и A+"),
 "h_sat": ("eń joqarı SAT ballı", "best SAT score", "eng yuqori SAT bali", "лучший балл SAT"),
 "h_ol": ("olimpiada nátiyjesi", "olympiad results", "ta olimpiada natijasi", "олимпиадных результатов"),
 "h_med": ("medal", "medals", "ta medal", "медалей"),
 "open": ("Ashıw", "Open", "Ochish", "Открыть"),
 "hl_h": ("Eń jaqsı nátiyjeler", "Highlights", "Eng yaxshi natijalar", "Лучшие результаты"),
 "hl_sat": ("SAT ballı — mektebimizdiń eń joqarı nátiyjesi", "SAT — the best score in our school", "SAT bali — maktabimizning eng yuqori natijasi", "SAT — лучший результат школы"),
 "hl_ap": ("A+ milliy sertifikat", "A+ national certificates", "ta A+ milliy sertifikat", "национальных сертификатов A+"),
 "hl_ex": CC.LABEL,   # number comes from the portal (certcount.py)
 "grad_link": ("Pitkeriwshiler qayerde oqıp atır", "Where our graduates study", "Bitiruvchilar qayerda o‘qimoqda", "Где учатся выпускники"),
 "n_best": ("Milliy sertifikatta eń joqarı ball", "Best national certificate score", "Milliy sertifikatda eng yuqori ball", "Лучший балл национального сертификата"),
 "all_h": ("Jámi", "In total", "Jami", "Всего"),
 "c_yr": ("Pitkeriwshiler jılı boyınsha", "By graduating class", "Bitiruvchilar yili bo‘yicha", "По выпускам"),
 # olympiads
 "o_ladder": ("Olimpiada basqıshları", "Olympiad stages", "Olimpiada bosqichlari", "Этапы олимпиад"),
 "o_ladder_p": ("Hár basqıshta qansha nátiyje alǵanımız.", "How many results we have at each stage.", "Har bosqichda nechta natijamiz bor.", "Сколько у нас результатов на каждом этапе."),
 "o_list": ("Nátiyjeler", "Results", "Natijalar", "Результаты"),
 "o_all": ("Barlıǵı", "All", "Barchasi", "Все"),
 "o_noyear": ("Jılı kórsetilmegen", "Year not specified", "Yili ko‘rsatilmagan", "Год не указан"),
 "o_news": ("Jańalıqtı oqıw", "Read the news", "Yangilikni o‘qish", "Читать новость"),
 "o_join_h": ("Olimpiadaǵa qatnasıwdı qálesez", "Want to take part?", "Olimpiadada qatnashmoqchimisiz?", "Хотите участвовать?"),
 "o_join": (("Pán muǵallimińizge aytıń — mektep basqıshı hár jılı ótkeriledi.", "Kúnine 25–45 minut tayarlanıń: ótken jıllardıń máseleleri eń jaqsı trenajer.", "Mektep basqıshında jeńgenler rayon, keyin Qaraqalpaqstan hám respublika basqıshına shıǵadı."),
            ("Tell your subject teacher — the school stage is held every year.", "Practise 25–45 minutes a day: past years’ problems are the best training.", "School-stage winners go on to the district, then Karakalpakstan and national stages."),
            ("Fan o‘qituvchingizga ayting — maktab bosqichi har yili o‘tkaziladi.", "Kuniga 25–45 daqiqa tayyorlaning: o‘tgan yillar masalalari eng yaxshi mashq.", "Maktab bosqichi g‘oliblari tuman, so‘ng Qoraqalpog‘iston va respublika bosqichiga chiqadi."),
            ("Скажите учителю по предмету — школьный этап проводится каждый год.", "Готовьтесь 25–45 минут в день: задачи прошлых лет — лучшая тренировка.", "Победители школьного этапа выходят на районный, затем на этап Каракалпакстана и республиканский.")),
 "o_timer": ("Oqıw taymerin ashıw", "Open the study timer", "O‘qish taymerini ochish", "Открыть таймер учёбы"),
 "o_dip": ("Diplom", "Diploma", "Diplom", "Диплом"),
 "o_note": ("Jańa nátiyjeler qosılıp baradı. Oqıwshılardıń atları tek olardıń ruqsatı menen járiyalanadı.",
            "New results are added as they come. Students’ names are published only with their permission.",
            "Yangi natijalar qo‘shib boriladi. O‘quvchilarning ismlari faqat ularning roziligi bilan e’lon qilinadi.",
            "Новые результаты добавляются по мере поступления. Имена учеников публикуются только с их согласия."),
 # certificates
 "c_nsub": ("{n} pán boyınsha", "in {n} subjects", "{n} ta fan bo‘yicha", "по {n} предметам"),
 "c_grow": ("Jıldan jılǵa ósiw", "Growing every year", "Yildan yilga o‘sish", "Рост из года в год"),
 "c_grow_p": ("Hár bir pitkeriwshiler klasında alınǵan milliy hám CEFR sertifikatları sanı.", "Number of national and CEFR certificates held by each graduating class.", "Har bir bitiruvchilar sinfidagi milliy va CEFR sertifikatlari soni.", "Число национальных и CEFR сертификатов у каждого выпуска."),
 "c_grads": ("{a} / {n} pitkeriwshi", "{a} of {n} graduates", "{a} / {n} bitiruvchi", "{a} из {n} выпускников"),
 "c_subj": ("Pánler boyınsha", "By subject", "Fanlar bo‘yicha", "По предметам"),
 "c_subj_p": ("Hár pánnen alınǵan sertifikatlar hám olardıń dárejeleri.", "Certificates in each subject and their levels.", "Har bir fandan olingan sertifikatlar va ularning darajalari.", "Сертификаты по каждому предмету и их уровни."),
 "c_lvl": ("Milliy sertifikat dárejeleri", "National certificate levels", "Milliy sertifikat darajalari", "Уровни национальных сертификатов"),
 "c_cefr": ("Til sertifikatları (CEFR)", "Language certificates (CEFR)", "Til sertifikatlari (CEFR)", "Языковые сертификаты (CEFR)"),
 "c_intl": ("Xalıqaralıq imtihanlar", "International exams", "Xalqaro imtihonlar", "Международные экзамены"),
 "c_ielts": ("pitkeriwshi IELTS tapsırdı", "graduates took IELTS", "nafar bitiruvchi IELTS topshirdi", "выпускников сдали IELTS"),
 "c_satn": ("pitkeriwshi SAT tapsırdı", "graduates took the SAT", "nafar bitiruvchi SAT topshirdi", "выпускника сдали SAT"),
 "c_best": ("eń joqarı SAT ballı", "best SAT score", "eng yuqori SAT bali", "лучший балл SAT"),
 "c_prep": ("IELTS hám SAT tayarlıǵı", "Prepare for IELTS and SAT", "IELTS va SAT tayyorlovi", "Подготовка к IELTS и SAT"),
 "c_note": ("Derek: 2022/2023–2025/2026 jılları pitkeriwshileriniń maǵlıwmatları. Tek ulıwma sanlar kórsetiledi; bir pitkeriwshide bir neshe pán boyınsha sertifikat bolıwı múmkin.",
            "Source: records of the 2022/2023–2025/2026 graduates. Only totals are shown; one graduate can hold certificates in several subjects.",
            "Manba: 2022/2023–2025/2026 yillar bitiruvchilari ma’lumotlari. Faqat umumiy sonlar ko‘rsatiladi; bitta bitiruvchida bir nechta fandan sertifikat bo‘lishi mumkin.",
            "Источник: данные выпусков 2022/2023–2025/2026. Показаны только общие числа; у одного выпускника может быть несколько сертификатов."),
}

# SAT score reports (College Board). Domains: R&W = Information & Ideas, Craft & Structure, Expression of Ideas,
# Standard English Conventions; Math = Algebra, Advanced Math, Problem-Solving & Data Analysis, Geometry & Trigonometry.
# Domain value = performance band 1..7 (1: 200-360, 2: 370-410, 3: 420-480, 4: 490-540, 5: 550-600, 6: 610-670, 7: 680-800).
# Record locators from the reports are NOT published.
SHOW_NAMES = True
SAT = [
 dict(name="Arıslanbaev Dawıtbek", date="2026-11-07", total=1440, pct="95", rw=670, rwp="88", m=770, mp="97", dom=(5, 7, 7, 7, 7, 7, 7, 7)),
 dict(name="Paraxatova Xurliman", date="2026-12-05", total=1320, pct="87", rw=550, rwp="59", m=770, mp="97", dom=(6, 3, 4, 5, 7, 7, 7, 6)),
 dict(name="Ubaydullaeva Gulbanu", date="2025-09-13", total=1310, pct="87", rw=550, rwp="61", m=760, mp="96", dom=(4, 3, 5, 5, 7, 7, 7, 7)),
 dict(name="Turebaev Saginbay", date="2025-03-22", total=1270, pct="84", rw=470, rwp="35", m=800, mp=">99", dom=(3, 2, 4, 2, 7, 7, 7, 7)),
 dict(name="Abdullaeva Ayjamal", date="2024-12-07", total=1100, pct="63", rw=410, rwp="17", m=690, mp="90", dom=(3, 2, 4, 1, 7, 7, 4, 5)),
 dict(name="Jalgasbaeva Gulnura", date="2025-10-04", total=1040, pct="54", rw=370, rwp="9", m=670, mp="88", dom=(3, 1, 3, 1, 5, 7, 7, 7)),
 dict(name="Xabibullaev Ulasbek", date="2026-03-14", total=990, pct="47", rw=380, rwp="11", m=610, mp="79", dom=(3, 1, 2, 1, 7, 5, 5, 4)),
]
SAT_AVG = 1043   # 3-year average of all testers (College Board), from the score reports of November–December 2026
if CL.ROWS:   # results come from the portal; the lines above add the sections of each result
    SAT = CL.sat(SAT)
BEST = max([G.BEST_SAT] + [x["total"] for x in SAT])
BANDS = ["200–360", "370–410", "420–480", "490–540", "550–600", "610–670", "680–800"]
DOMS = [("Maǵlıwmat hám ideyalar", "Information and Ideas", "Ma’lumot va g‘oyalar", "Информация и идеи"),
        ("Dúzilis hám stil", "Craft and Structure", "Tuzilish va uslub", "Структура и стиль"),
        ("Pikirdi bildiriw", "Expression of Ideas", "Fikrni ifodalash", "Выражение идей"),
        ("Grammatika normaları", "Standard English Conventions", "Grammatika qoidalari", "Нормы английского языка"),
        ("Algebra", "Algebra", "Algebra", "Алгебра"),
        ("Joqarı matematika", "Advanced Math", "Murakkab matematika", "Продвинутая математика"),
        ("Másele sheshiw hám maǵlıwmat", "Problem-Solving and Data Analysis", "Masala yechish va ma’lumotlar tahlili", "Решение задач и анализ данных"),
        ("Geometriya hám trigonometriya", "Geometry and Trigonometry", "Geometriya va trigonometriya", "Геометрия и тригонометрия")]
SX = {
 "h": ("SAT nátiyjelerimiz", "Our SAT results", "SAT natijalarimiz", "Наши результаты SAT"),
 "p": ("Oqıwshılarımızdıń rásmiy College Board esabatlarınan alınǵan ballar. Tolıq maǵlıwmat ushın kartanı basıń.",
       "Scores from our students’ official College Board score reports. Tap a card to see the details.",
       "O‘quvchilarimizning rasmiy College Board hisobotlaridan olingan ballar. Batafsil ko‘rish uchun kartani bosing.",
       "Баллы из официальных отчётов College Board наших учеников. Нажмите на карточку, чтобы увидеть подробности."),
 "n": ("SAT nátiyjesi", "SAT results", "ta SAT natijasi", "результатов SAT"),
 "best": ("eń joqarı jalpı ball", "best total score", "eng yuqori umumiy ball", "лучший общий балл"),
 "bm": ("eń joqarı Matematika", "best Math score", "eng yuqori matematika", "лучший балл Math"),
 "o1k": ("1000+ ball alǵanlar", "scored 1000+", "nafari 1000+ ball olgan", "набрали 1000+"),
 "dist": ("400–1600 shkalasında", "On the 400–1600 scale", "400–1600 shkalasida", "На шкале 400–1600"),
 "avg": ("Dúnya boyınsha ortasha {a}", "World average {a}", "Dunyo bo‘yicha o‘rtacha {a}", "Среднее в мире {a}"),
 "total": ("Jalpı ball", "Total score", "Umumiy ball", "Общий балл"),
 "pct": ("{p}-procentil", "{p} percentile", "{p}-persentil", "{p}-й процентиль"),
 "top": ("Top {t}%", "Top {t}%", "Top {t}%", "Топ {t}%"),
 "rw": ("Oqıw hám jazıw", "Reading and Writing", "O‘qish va yozish", "Чтение и письмо"),
 "math": ("Matematika", "Math", "Matematika", "Математика"),
 "perfect": ("Matematikadan 800/800", "Perfect Math 800/800", "Matematikadan 800/800", "Математика 800/800"),
 "more": ("Tolıǵıraq", "Details", "Batafsil", "Подробнее"),
 "skills": ("8 bilim tarawı boyınsha nátiyje", "Performance in the 8 skill areas", "8 ta bilim sohasi bo‘yicha natija", "Результаты по 8 областям знаний"),
 "date": ("Tapsırǵan sánesi", "Test date", "Topshirilgan sana", "Дата экзамена"),
 "prev_h": ("SAT nátiyjeleri", "SAT results", "SAT natijalari", "Результаты SAT"),
 "prev_p": ("{n} rásmiy nátiyje · eń joqarı {b}", "{n} official results · best {b}", "{n} ta rasmiy natija · eng yuqori {b}", "{n} официальных результатов · лучший {b}"),
 "all": ("Barlıq SAT nátiyjeleri", "See all SAT results", "Barcha SAT natijalari", "Все результаты SAT"),
 "prep": ("Siz de tayarlanıń: SAT tayarlıq betine ótiw", "Prepare too: open the SAT prep page", "Siz ham tayyorlaning: SAT tayyorlov sahifasi", "Готовьтесь и вы: страница подготовки к SAT"),
 "school_h": ("Mektep oqıwshılarınıń SAT nátiyjeleri", "SAT results of our students", "Maktab o‘quvchilarining SAT natijalari", "Результаты SAT наших учеников"),
 "school_p": ("Eń joqarı ball {b}. Mektep oqıwshıları SAT-tı tabıslı tapsırmaqta — siz de qosılıń.", "Best score {b}. Our students are already doing well on the SAT — you can too.", "Eng yuqori ball {b}. Maktab o‘quvchilari SATni muvaffaqiyatli topshirmoqda — siz ham qo‘shiling.", "Лучший балл {b}. Наши ученики уже успешно сдают SAT — присоединяйтесь."),
 "note": ("Derek: College Board rásmiy esabatları. Procentil — sońǵı 3 jılda tapsırǵan 12-klass oqıwshıları arasında. Ballar oqıwshılardıń ruqsatı menen járiyalandı.",
          "Source: official College Board score reports. Percentiles compare with 12th-grade test takers of the past 3 years. Scores are published with the students’ permission.",
          "Manba: rasmiy College Board hisobotlari. Persentil — so‘nggi 3 yilda topshirgan 12-sinf o‘quvchilari orasida. Ballar o‘quvchilarning roziligi bilan e’lon qilindi.",
          "Источник: официальные отчёты College Board. Процентиль — среди сдававших 12-классников за последние 3 года. Баллы опубликованы с согласия учеников."),
}
# IELTS Academic Test Report Forms. (name, test date, Listening, Reading, Writing, Speaking, Overall, CEFR)
# Candidate IDs, dates of birth and photos from the forms are NOT published.
IELTS = [
 ("Janabaeva Aynura", "2026-11-24", 9.0, 7.5, 6.5, 6.0, 7.5, "C1"),
 ("Arıslanbaev Dawıtbek", "2024-12-07", 9.0, 9.0, 7.0, 5.5, 7.5, "C1"),
 ("Kurbanbaeva Dilnaz", "2026-03-01", 7.5, 8.0, 6.5, 6.0, 7.0, "C1"),
 ("Turǵanbaeva Aynura", "2024-03-16", 7.0, 6.5, 6.0, 6.0, 6.5, "B2"),
 ("Ubaydullaeva Gulbanu", "2025-02-01", 6.5, 7.0, 6.0, 5.0, 6.0, "B2"),
 ("Ismailova Khurshida", "2024-09-07", 6.5, 6.0, 6.0, 5.5, 6.0, "B2"),
 ("Bazarbaeva Gulzar", "2024-08-08", 6.5, 6.0, 6.0, 5.5, 6.0, "B2"),
 ("Saparniyazov Artıqbay", "2024-03-07", 6.5, 5.5, 5.5, 5.5, 6.0, "B2"),
 ("Seytekova Nargiza", "2025-09-14", 5.5, 5.5, 5.5, 6.5, 6.0, "B2"),
 ("Abdullaeva Ayjamal", "2025-04-12", 5.5, 6.0, 6.0, 5.5, 6.0, "B2"),
 ("Allambergenov Muxammeddin", "2024-04-13", 7.0, 5.5, 5.0, 4.5, 5.5, "B2"),
 ("Kaldıbaeva Dilafruz", "2024-12-07", 6.5, 5.5, 5.5, 5.0, 5.5, "B2"),
 ("Muratbaev Zuxratdin", "2024-10-26", 6.0, 5.0, 5.5, 6.0, 5.5, "B2"),
 ("Dauletbaeva Alfiya", "2024-10-26", 5.5, 5.5, 6.0, 5.5, 5.5, "B2"),
 ("Tlepbaeva Tursınay", "2024-10-26", 5.0, 5.0, 5.5, 5.5, 5.5, "B2"),
 ("Abdullaeva Gulnur", "2026-01-31", 4.5, 5.5, 6.0, 5.5, 5.5, "B2"),
]
if CL.ROWS:
    IELTS = CL.ielts(IELTS)
SKILLS = [("Tıńlaw", "Listening", "Tinglash", "Аудирование", "#2a7fd1"), ("Oqıw", "Reading", "O‘qish", "Чтение", "#0b7a8f"),
          ("Jazıw", "Writing", "Yozish", "Письмо", "#7c3aed"), ("Sóylew", "Speaking", "Gapirish", "Говорение", "#d6452f")]
IX = {
 "h": ("IELTS nátiyjeleri", "IELTS results", "IELTS natijalari", "Результаты IELTS"),
 "p": ("Oqıwshılarımızdıń rásmiy IELTS Academic nátiyjeleri (Test Report Form).", "Our students’ official IELTS Academic results (Test Report Forms).",
       "O‘quvchilarimizning rasmiy IELTS Academic natijalari (Test Report Form).", "Официальные результаты IELTS Academic наших учеников (Test Report Form)."),
 "n": ("IELTS nátiyjesi", "IELTS results", "ta IELTS natijasi", "результатов IELTS"),
 "best": ("eń joqarı ulıwma ball", "best overall band", "eng yuqori umumiy ball", "лучший общий балл"),
 "c1": ("C1 dárejesi", "reached C1 level", "nafari C1 darajasi", "уровень C1"),
 "now": ("házir ámelde", "valid today", "tasi hozir amalda", "действуют сейчас"),
 "until": ("{d} shekem ámelde", "Valid until {d}", "{d} gacha amalda", "Действует до {d}"),
 "over": ("Múddeti ótken: {d}", "Expired on {d}", "Muddati o‘tgan: {d}", "Срок истёк {d}"),
 "nine": ("bólimde 9.0 — maksimal ball", "sections scored a perfect 9.0", "ta bo‘limda 9.0 — maksimal ball", "разделов на максимальные 9.0"),
 "dist": ("Ulıwma ball boyınsha bólistiriliw", "How the overall bands are spread", "Umumiy ball bo‘yicha taqsimot", "Распределение общих баллов"),
 "avg_h": ("Ortasha ball — bólimler boyınsha", "Average score by section", "Bo‘limlar bo‘yicha o‘rtacha ball", "Средний балл по разделам"),
 "avg_p": ("Eń kúshli tárepimiz — {s}.", "Our strongest section is {s}.", "Eng kuchli tomonimiz — {s}.", "Наша сильная сторона — {s}."),
 "mean": ("Ortasha", "Average", "O‘rtacha", "В среднем"),
 "overall": ("Ulıwma", "Overall", "Umumiy", "Общий"),
 "perfect": ("{s}: 9.0", "Perfect {s} 9.0", "{s}: 9.0", "{s}: 9.0"),
 "stud": ("oqıwshı", "students", "nafar", "чел."),
 "note": ("IELTS nátiyjesi 2 jıl ámel etedi. Derek: rásmiy IELTS Test Report Form hújjetleri. Ballar oqıwshılardıń ruqsatı menen járiyalandı; jeke maǵlıwmatlar (ID, tuwılǵan sáne, súwret) kórsetilmeydi.",
          "An IELTS result is valid for 2 years. Source: official IELTS Test Report Forms. Scores are published with the students’ permission; personal details (ID, date of birth, photo) are not shown.",
          "IELTS natijasi 2 yil amal qiladi. Manba: rasmiy IELTS Test Report Form hujjatlari. Ballar o‘quvchilarning roziligi bilan e’lon qilindi; shaxsiy ma’lumotlar (ID, tug‘ilgan sana, rasm) ko‘rsatilmaydi.",
          "Результат IELTS действует 2 года. Источник: официальные IELTS Test Report Form. Баллы опубликованы с согласия учеников; личные данные (ID, дата рождения, фото) не показываются."),
 "prev_p": ("{n} rásmiy nátiyje · eń joqarı {b}", "{n} official results · best {b}", "{n} ta rasmiy natija · eng yuqori {b}", "{n} официальных результатов · лучший {b}"),
 "all": ("Barlıq IELTS nátiyjeleri", "See all IELTS results", "Barcha IELTS natijalari", "Все результаты IELTS"),
 "prep": ("Siz de tayarlanıń: IELTS tayarlıq betine ótiw", "Prepare too: open the IELTS prep page", "Siz ham tayyorlaning: IELTS tayyorlov sahifasi", "Готовьтесь и вы: страница подготовки к IELTS"),
 "school_h": ("Mektep oqıwshılarınıń IELTS nátiyjeleri", "IELTS results of our students", "Maktab o‘quvchilarining IELTS natijalari", "Результаты IELTS наших учеников"),
 "school_p": ("Eń joqarı ball {b}, {c} oqıwshı C1 dárejesine jetti — siz de qosılıń.", "Best band {b}; {c} students reached C1 — you can too.", "Eng yuqori ball {b}, {c} nafar o‘quvchi C1 darajasiga erishdi — siz ham qo‘shiling.", "Лучший балл {b}, {c} ученика достигли C1 — присоединяйтесь."),
}

NAT_LV = ["A+", "A", "B+", "B", "C+", "C"]
CEFR_LV = ["C1", "B2", "B1"]
EXAMS = (CC.TOTAL, None)   # all certificates the website shows (certcount.py)

def _svg(p, s=22):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'

def _data():
    lv = collections.Counter(); bys = collections.defaultdict(collections.Counter); per = []
    for y, _ in G.YEARS:
        L = G.cert_lists(y); n = 0
        for g in L:
            for x in g:
                if x:
                    s, l = x.split(":"); lv[l] += 1; bys[s][l] += 1; n += 1
        per.append((y, n, G.CERTS[y]["with_"], len(G.PLACED[y]) if y in G.PLACED else 0))
    tot = sum(lv.values()); top = lv["A"] + lv["A+"]
    grads = sum(c["with_"] for c in G.CERTS.values())
    ielts = sum(c["ielts"] for c in G.CERTS.values()); sat = sum(c["sat"] for c in G.CERTS.values())
    return dict(lv=lv, bys=bys, per=per, tot=tot, top=top, grads=grads, ielts=ielts, sat=sat)


def tabs(sub, i, href):
    return HB.nav([(href(k), NAME[k][i], k == sub) for k in SUBS], NAME["achievements/"][i])

P_STAR = '<path d="M12 3l2.700 5.600 6.100.9-4.400 4.300 1 6.100L12 17l-5.400 2.900 1-6.100L3.200 9.500l6.100-.9z"/>'

if OLV.ROWS is not None:
    OLYMP = OLV.entries(STAGE, AWARD, SUBJ)

def _years():
    out = sorted({o["year"] for o in OLYMP if o["year"]}, reverse=True)
    return out + ([None] if any(not o["year"] for o in OLYMP) else [])

def hub(i, href):
    import certsearch as CSR
    import news as NW
    d = _data(); st = NC.stats()
    def line(big, k, h, p, sub, wide=False):
        return (f'<li><span class="hb-big{" w" if wide else ""}">{big}</span><div><span class="hb-k">{k}</span><h3>{h}</h3><p class="hb-sm">{p}</p></div>'
                f'<a class="hb-go" href="{href(sub)}">{NAME[sub][i]} →</a></li>')
    s1 = max(SAT, key=lambda x: (x["total"], x.get("m", 0))); top = _isorted()[0][6]; I1 = [x for x in _isorted() if x[6] == top]
    b = st["best"]; nm = lambda row, n: HB.name(row, n, href)
    rows = [line(s1["total"], SX["best"][i][:1].upper() + SX["best"][i][1:] + " · SAT", nm(s1.get("row"), _nm(s1["name"])), NW.fmt(s1["date"], i), "achievements/sat/"),
            line(_f(top, i), IX["best"][i][:1].upper() + IX["best"][i][1:] + " · IELTS", ", ".join(nm(x[8] if len(x) > 8 else None, _nm(x[0])) for x in I1),
                 ", ".join(NW.fmt(x[1], i) for x in I1 if x[1]), "achievements/ielts/"),
            line(NC._num(b["total"], i), f'{X["n_best"][i]} · {b["level"]}', nm(b.get("row"), b["name"]), NC.SUBJ[b["subj"]][i], NC.SUB)]
    o = next((o for y in _years() for o in OLYMP if o["year"] == y and o.get("who")), None)
    if o:
        rows.append(line(AWARD[o["award"]][0][i], f'{o["year"] or ""}', o["name"][i], o["who"][i], "achievements/olympiads/", True))
    of = OF.stats(); un = list(dict.fromkeys(x["uni"] for x in OF.ranked()))[:3]
    rows.append(line(of["n"], OF.PX["offers"][i], ", ".join(un), OF.X["hub"][i].split(" — ")[0].rstrip(" ,.") + ".", OF.SUB))
    tot = "".join(f"<div><dt>{l}</dt><dd>{v}</dd></div>" for v, l in [
        (EXAMS[0], X["hl_ex"][i].format(p=EXAMS[1])), (d["grads"], X["h_grad"][i]), (st["top"], X["h_top"][i]), (len(OLYMP), X["h_ol"][i])])
    find = CSR.block(i, href)
    return (f'{tabs("achievements/", i, href)}<h2>{X["hl_h"][i]}</h2><ol class="hb-l hb-board">{"".join(rows)}</ol>'
            f'<div class="{"hb-two" if find else ""}">{find}<div><h2>{X["all_h"][i]}</h2><dl class="hb-tot">{tot}</dl>'
            f'<p style="margin-top:16px"><a class="hb-go" href="{href("graduates/")}">{X["grad_link"][i]} →</a></p></div></div>')

def olympiads(i, href):
    import news as NW
    def pic(o):
        # diplomas chosen in the portal (codes covered), else the photo of the news article; a press opens the whole picture or the article
        n = next((n for n in NW.NEWS if (o.get("photo") and n.get("photo") == o["photo"]) or (o.get("news") and NW.slug(n) == o["news"])), None)
        dip = "".join(f'<a href="{u}" target="_blank" rel="noopener"><img src="{u}" alt="{X["o_dip"][i]}: {o["name"][i]}" loading="lazy" height="190"></a>' for u in o.get("pics", ()))
        go = f'<span class="hb-go">{X["o_news"][i]} →</span>'
        if dip:
            return f'<div class="hb-dip">{dip}</div>' + (f'<p><a href="{href(NW.psub(n))}">{go}</a></p>' if n else "")
        if not n:
            return ""
        ph = n.get("photo") or ""; src = ph if ph.startswith("http") else "{UP}photos/" + ph
        img = f'<img src="{src}" alt="{html.escape(n["title"][i])}" loading="lazy" width="340" height="170">' if ph else ""
        return f'<a class="hb-pic" href="{href(NW.psub(n))}">{img}{go}</a>'
    out = ""
    for y in _years():
        li = ""
        for o in [o for o in OLYMP if o["year"] == y]:
            top = ' hb-top' if o["award"] in ("gold", "silver", "bronze", "p1", "p2", "p3") else ""
            li += (f'<li><span class="hb-aw{top}">{AWARD[o["award"]][0][i]}</span><div><h3>{o["name"][i]}</h3>'
                   + (f'<p>{o["who"][i]}</p>' if o.get("who") else "") + (f'<p class="hb-sm">{o["extra"][i]}</p>' if o.get("extra") else "")
                   + f'{pic(o)}</div><span class="hb-st">{STAGE[o["stage"]][i]}' + (f'<br>{SUBJ[o["subj"]][i]}' if o.get("subj") else "") + '</span></li>')
        out += f'<section class="hb-yr"><h3>{y or X["o_noyear"][i]}</h3><ol class="hb-l hb-ol">{li}</ol></section>'
    tips = "".join(f"<li>{x}</li>" for x in X["o_join"][i])
    return (f'{tabs("achievements/olympiads/", i, href)}<p class="hb-say">{DESC["achievements/olympiads/"][i]}</p>{out}'
            f'<p class="hb-sm">{X["o_note"][i]}</p>'
            f'<section class="hb-end"><h2>{X["o_join_h"][i]}</h2><ol>{tips}</ol><a class="hb-go" href="{href("study/")}">{X["o_timer"][i]} →</a></section>')

def _nm(n):
    return n if SHOW_NAMES else " ".join(w[0] + "." for w in n.split())

def _ord(p):
    """"61" → "61st", ">99" → ">99th"."""
    n = int(p.strip("<>"))
    return p + ("th" if n % 100 in (11, 12, 13) else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))

def _ssorted():
    return sorted(SAT, key=lambda x: (-x["total"], -x.get("m", 0)))

def sat_block(i, href):
    import news as NW
    L = _ssorted()
    if not L:
        return ""
    at = lambda v: f"left:{(v - 400) / 12:.2f}%"
    head = (f'<div class="hb-hd"><span>{SX["total"][i]}</span><span>{OF.X["student"][i]}</span><span class="hb-axh"><span style="left:0">400</span>'
            f'<span style="{at(SAT_AVG)}">{SX["avg"][i].format(a=SAT_AVG)}</span><span style="left:100%">1600</span></span><span>{SX["rw"][i]}</span><span>{SX["math"][i]}</span></div>')
    li = ""
    for x in L:
        t = x["total"] >= 1400
        sec = lambda c, lab, v, p: (f'<span class="{c}"><span class="hb-ph">{lab}</span><span class="hb-v{" hb-top" if v == 800 else ""}">{v}</span><span class="hb-pc">{SX["pct"][i].format(p=_ord(p) if i == 1 else p)}</span></span>')
        two = sec("hb-s1", SX["rw"][i], x["rw"], x["rwp"]) + sec("", SX["math"][i], x["m"], x["mp"]) if "m" in x else ""
        row = (f'<div class="hb-r"><span class="hb-num{" hb-top" if t else ""}">{x["total"]}</span><div class="hb-w"><h3>{HB.name(x.get("row"), _nm(x["name"]), href)}</h3>'
               f'<p class="hb-sm">{NW.fmt(x["date"], i)}</p></div><div class="hb-ax" aria-hidden="true"><i style="{at(SAT_AVG)}"></i><b class="{"t" if t else ""}" style="{at(x["total"])}"></b></div>{two}</div>')
        det = ""
        if x.get("dom"):
            dom = lambda ks: "".join(f'<li><span>{DOMS[k][i]}</span><b>{BANDS[x["dom"][k] - 1]}</b></li>' for k in ks)
            det = (f'<details><summary>{SX["skills"][i]}</summary><div class="hb-dom"><div><h4>{SX["rw"][i]}</h4><ul>{dom(range(4))}</ul></div>'
                   f'<div><h4>{SX["math"][i]}</h4><ul>{dom(range(4, 8))}</ul></div></div></details>')
        li += f'<li>{row}{det}{CDL.slot(x.get("row"))}</li>'
    bm = max(x.get("m", 0) for x in L); o1k = sum(1 for x in L if x["total"] >= 1000)
    return (HB.say([(len(L), SX["n"][i]), (o1k, SX["o1k"][i]), (bm, SX["bm"][i])]) +
            f'<div class="hb-sat">{head}<ol class="hb-l">{li}</ol></div>{CDL.note(i)}<p class="hb-sm">{SX["note"][i]}</p>')

def _top3(h, sub, rows, i, href):
    li = "".join(f'<li><span class="hb-num">{v}</span><span class="hb-nm">{n}</span></li>' for v, n in rows)
    return f'<div><h2>{h}</h2><ol class="hb-l hb-t3">{li}</ol><p style="margin-top:14px"><a class="hb-go" href="{href(sub)}">{(SX if "sat" in sub else IX)["all"][i]} →</a></p></div>'

def sat_page(i, href):
    return f'{tabs("achievements/sat/", i, href)}{sat_block(i, href)}<section class="hb-end"><a class="hb-go" href="{href("abroad/sat/")}">{SX["prep"][i]} →</a></section>'

def sat_banner(i, href):
    return (f'<a class="card satprev satban" href="{href}"><div class="sph"><span class="acbi" style="--ac:#d4a017">{_svg(P_STAR, 26)}</span>'
            f'<div><h3>{SX["school_h"][i]}</h3><p>{SX["school_p"][i].format(b=BEST)}</p></div><span class="acgo2">→</span></div></a>')

def _f(v, i):
    return f"{v:.1f}" if i == 1 else f"{v:.1f}".replace(".", ",") if i == 3 else f"{v:.1f}"

def _valid(x):
    """(last day of an IELTS result, is it still valid today): two years from the test."""
    v = x[8].valid if len(x) > 8 and x[8].valid else None
    if not v and x[1]:
        d = datetime.date.fromisoformat(x[1])
        v = (datetime.date(d.year + 2, d.month, 28 if (d.month, d.day) == (2, 29) else d.day) - datetime.timedelta(1)).isoformat()
    today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)).date().isoformat()   # Tashkent
    return v, not v or v >= today

def _when(x, i):
    import news as NW
    v, ok = _valid(x)
    if not v:
        return ""
    return f'{NW.fmt(x[1], i)}<br>' + (IX["until"][i] if ok else f'<span class="hb-x">{IX["over"][i]}</span>').format(d=NW.fmt(v, i))

def _isorted():
    return sorted(IELTS, key=lambda x: (-x[6], -sum(v or 0 for v in x[2:6]), x[1]))

def ielts_block(i, href):
    import news as NW
    L = _isorted(); c1 = sum(1 for x in L if x[7] == "C1"); nines = sum(1 for x in L for v in x[2:6] if v == 9.0)
    S4 = [x for x in L if x[2]]; av = [sum(x[2 + k] for x in S4) / len(S4) for k in range(4)]; best = max(range(4), key=lambda k: av[k])
    cells = lambda V: "".join(f'<span class="hb-s{" hb-s1" if k == 0 else ""}"><span class="hb-ph">{SKILLS[k][i]}</span><span class="hb-v{" hb-top" if v == 9 else ""}">{_f(v, i)}</span></span>' for k, v in enumerate(V))
    head = f'<div class="hb-hd"><span>{IX["overall"][i]}</span><span>{OF.X["student"][i]}</span>' + "".join(f"<span>{SKILLS[k][i]}</span>" for k in range(4)) + "<span>CEFR</span></div>"
    li = (f'<li class="hb-avg"><div class="hb-r"><span class="hb-num">{_f(round(sum(x[6] for x in L) / len(L), 1), i)}</span><div class="hb-w"><h3>{IX["mean"][i]}</h3></div>{cells([round(v, 1) for v in av])}<span class="hb-cf"></span></div></li>')
    for x in L:
        li += (f'<li><div class="hb-r"><span class="hb-num{" hb-top" if x[7] == "C1" else ""}">{_f(x[6], i)}</span><div class="hb-w"><h3>{HB.name(x[8] if len(x) > 8 else None, _nm(x[0]), href)}</h3>'
               f'<p class="hb-sm">{_when(x, i)}</p></div>{cells(x[2:6]) if x[2] else ""}<span class="hb-cf">{x[7]}</span></div>{CDL.slot(x[8] if len(x) > 8 else None)}</li>')
    return (HB.say([(len(L), IX["n"][i]), (c1, IX["c1"][i]), (nines, IX["nine"][i].split(" — ")[0]), (sum(_valid(x)[1] for x in L), IX["now"][i])])[:-4] + f' {IX["avg_p"][i].format(s=SKILLS[best][i]).replace(" —", ":") if i != 1 else IX["avg_p"][i].format(s=SKILLS[best][i])}</p>'
            f'<div class="hb-iel">{head}<ol class="hb-l">{li}</ol></div>{CDL.note(i)}<p class="hb-sm">{IX["note"][i]}</p>')

def ielts_page(i, href):
    return f'{tabs("achievements/ielts/", i, href)}{ielts_block(i, href)}<section class="hb-end"><a class="hb-go" href="{href("ielts/")}">{IX["prep"][i]} →</a></section>'

def ielts_banner(i, href):
    L = _isorted()
    return (f'<a class="card satprev satban" href="{href}"><div class="sph"><span class="acbi" style="--ac:#d4a017">{_svg(P_STAR, 26)}</span>'
            f'<div><h3>{IX["school_h"][i]}</h3><p>{IX["school_p"][i].format(b=_f(L[0][6], i), c=sum(1 for x in L if x[7] == "C1"))}</p></div><span class="acgo2">→</span></div></a>')

def certificates(i, href):
    import certsearch as CSR
    import certstats as CST
    d = _data(); nst = NC.stats(); per = [p for p in d["per"] if p[1]]; mx = max(n for _, n, _, _ in per)
    bar = lambda w, segs: f'<span class="hb-bar" style="width:{max(w, 1):.1f}%" aria-hidden="true">{segs}</span>'
    grow = "".join(f'<li><span>{y}</span><b>{n}</b>{bar(n / mx * 100, "<i style=flex:1></i>")}<small>{X["c_grads"][i].format(a=w, n=dict(G.YEARS)[y])}</small></li>' for y, n, w, _ in reversed(per))
    subs = sorted(d["bys"].items(), key=lambda kv: -sum(kv[1].values())); m1 = sum(subs[0][1].values())
    def row(s, c):
        n = sum(c.values()); order = [l for l in (CEFR_LV if s in ("E", "T") else NAT_LV) if c[l]]
        segs = "".join(f'<i style="flex:{c[l]};{HB.col(l)}"></i>' for l in order)
        return f'<li><span>{SUBJN[s][i]}</span><b>{n}</b>{bar(n / m1 * 100, segs)}<small>{", ".join(f"{l}: {c[l]}" for l in order)}</small></li>'
    key = "".join(f'<span><i style="{HB.col(l)}"></i>{l}{c}</span>' for l, c in (("A+", ", C1"), ("A", ""), ("B+", ", B2"), ("B", ""), ("C+", ", B1"), ("C", "")))
    s3 = [(x["total"], HB.name(x.get("row"), _nm(x["name"]), href)) for x in _ssorted()[:3]]
    i3 = [(_f(x[6], i), HB.name(x[8] if len(x) > 8 else None, _nm(x[0]), href)) for x in _isorted()[:3]]
    return (f'{tabs("achievements/certificates/", i, href)}'
            + HB.say([(EXAMS[0], X["hl_ex"][i].format(p=EXAMS[1])), (d["grads"], X["h_grad"][i]), (nst["top"], X["h_top"][i])]) +
            f'<p><a class="hb-go" href="{href(NC.SUB)}">{NC.X["open"][i]}: {NC.NAME[i].lower()} →</a><br><a class="hb-go" href="{href(CST.SUB)}">{CST.NAME[i]} →</a></p>'
            f'{CSR.block(i, href)}<div class="hb-two eq">{_top3(SX["prev_h"][i], "achievements/sat/", s3, i, href)}{_top3(IX["h"][i], "achievements/ielts/", i3, i, href)}</div>'
            f'<h2>{X["c_yr"][i]}</h2><p>{X["c_grow_p"][i]}</p><ul class="hb-bars">{grow}</ul>'
            f'<h2>{X["c_subj"][i]}</h2><p>{X["c_subj_p"][i]}</p><p class="hb-key">{key}</p><ul class="hb-bars">{"".join(row(s, c) for s, c in subs)}</ul>'
            f'<p class="hb-sm" style="margin-top:16px">{years(X["c_note"], G)[i]}</p>'
            f'<section class="hb-end"><h2>{X["c_prep"][i]}</h2><p><a class="hb-go" href="{href("ielts/")}">IELTS →</a> &nbsp; <a class="hb-go" href="{href("abroad/sat/")}">SAT →</a></p></section>')

SUBJN = {}
def body(sub, i, href, subjn=None):
    if subjn:
        SUBJN.update(subjn)
    return HB.wrap({"achievements/": hub, "achievements/olympiads/": olympiads, "achievements/certificates/": certificates, "achievements/sat/": sat_page, "achievements/ielts/": ielts_page,
            NC.SUB: lambda i, href: NC.page(i, href, tabs), OF.SUB: lambda i, href: OF.page(i, href, tabs), OF.PSUB: lambda i, href: OF.ppage(i, href, tabs)}[sub](i, href))
