# Official road map: work of school counsellors with grades 7-11 (source: "Maktab maslahatchisi yo'l xaritasi" .docx).
L = lambda a, b, c, d: (a, b, c, d)
FILE = "files/maktab-maslahatchisi-yol-xaritasi.docx"

T = dict(
 h=L("Rásmiy jol kartası: 7–11-klasslar", "Official road map: grades 7–11", "Rasmiy yo‘l xaritasi: 7–11-sinflar", "Официальная дорожная карта: 7–11 классы"),
 p=L("Mektep másláhátshileriniń 7–11-klass oqıwshıları menen isleytuǵın jumısları boyınsha jol kartası. Biz usı reje boyınsha isleymiz.",
     "The road map of work school counsellors carry out with students in grades 7–11. This is the plan we follow.",
     "Maktab maslahatchilari tomonidan 7–11-sinflar o‘quvchilari bilan amalga oshirilishi lozim bo‘lgan ishlar bo‘yicha yo‘l xaritasi. Biz shu reja asosida ishlaymiz.",
     "Дорожная карта работы школьных консультантов с учениками 7–11 классов. Мы работаем по этому плану."),
 how=L("Qalay ámelge asırıladı", "How", "Amalga oshirish mexanizmi", "Как реализуется"),
 when=L("Múddeti", "When", "Muddati", "Срок"),
 dl=L("Hújjetti júklep alıw (.docx)", "Download the document (.docx)", "Hujjatni yuklab olish (.docx)", "Скачать документ (.docx)"),
)

ALWAYS = L("Turaqlı", "Ongoing", "Doimiy", "Постоянно")
EACHQ = L("Hár sherekte", "Every quarter", "Har chorakda", "Каждую четверть")

# (colour, grades, title, [mechanisms], [timings])
ITEMS = [
 ("#0891b2", "7", L("7-klasstan oqıwshılardıń kásiplik qızıǵıwshılıqların anıqlaw", "Identify students' career interests from Grade 7", "7-sinfdan o‘quvchilarning kasbiy qiziqishlarini aniqlash", "Выявлять профессиональные интересы учеников с 7 класса"),
  [L("Sorawnama ótkeriw", "Run surveys", "So‘rovnoma o‘tkazish", "Проводить анкетирование"),
   L("Ata-analar menen birge islesiwdi jolǵa qoyıw", "Work together with parents", "Ota-onalar bilan hamkorlikni yo‘lga qo‘yish", "Наладить сотрудничество с родителями")],
  [L("Oqıw jılı basında", "Start of the school year", "O‘quv yili boshida", "В начале учебного года"), ALWAYS]),
 ("#2a7fd1", "8–9", L("8–9-klasslardı joqarı bilimge hám kásip-ónerge baǵdarlaw", "Guide Grades 8–9 towards higher education and careers", "8–9-sinflarni oliy ta’lim va kasb-hunarga yo‘naltirish", "Профориентация 8–9 классов: вузы и профессии"),
  [L("Mektep psixologı menen birge jeke sáwbetler (kásip tańlawda qıyınshılıǵı bar oqıwshılar ushın) hám treningler", "One-to-one talks with the school psychologist (for students struggling to choose a career) and awareness trainings", "Maktab psixologi bilan hamkorlikda individual suhbatlar (kasb tanlashda muammosi bor o‘quvchilar uchun) va targ‘ibot treninglari", "Индивидуальные беседы вместе с психологом (для тех, кому трудно выбрать профессию) и тренинги"),
   L("Jergilikli hám xalıqaralıq JOO haqqında maǵlıwmat beriw", "Share information about local and international universities", "Mahalliy va xalqaro OTM to‘g‘risida ma’lumot berish", "Информировать о местных и зарубежных вузах"),
   L("Jergilikli talapqa qaray tarawlar boyınsha analitikalıq maǵlıwmat beriw", "Share sector-by-sector analysis based on local needs", "Mahalliy ehtiyojdan kelib chiqib sohalar bo‘yicha tahliliy ma’lumotlar berish", "Давать аналитику по отраслям с учётом местных потребностей")],
  [ALWAYS]),
 ("#7c3aed", "7–11", L("Oqıwshılarǵa jeke portfolio dúziwge ámeliy járdem", "Hands-on help building personal portfolios", "O‘quvchilarga shaxsiy portfoliolarni shakllantirishga amaliy yordam", "Практическая помощь в составлении портфолио"),
  [L("Oqıwshılardıń TOP-1000 JOO-larǵa qızıǵıwshılıǵın analizlew", "Track students' interest in TOP-1000 universities", "O‘quvchilarning TOP-1000 talikdagi OTMlarga qiziqishini tahlil qilish", "Анализировать интерес учеников к вузам ТОП-1000"),
   L("Sorawnama nátiyjelerin oqıwshılar menen jeke talqılaw", "Review survey results with each student", "So‘rovnoma natijalarini o‘quvchilar bilan individual tahlil qilish", "Разбирать результаты анкет индивидуально"),
   L("Portfolio dúziw boyınsha kórsetpe beriw", "Give guidance on building a portfolio", "Portfolioni shakllantirish yuzasidan ko‘rsatma berish", "Давать рекомендации по портфолио")],
  [EACHQ]),
 ("#0f8f7a", "7–11", L("Oqıwshılardı kásipke baǵdarlaw", "Career guidance", "O‘quvchilarni kasbga yo‘naltirish", "Профориентация учеников"),
  [L("JOO-larǵa, kárxanalarǵa hám mámleketlik shólkemlerge kásiplik sayaxatlar", "Career visits to universities, companies and government bodies", "OTMlar, ishlab chiqarish korxonalari va davlat tashkilotlariga kasbiy sayohatlar", "Профэкскурсии в вузы, на предприятия и в госорганы"),
   L("JOO, kárxanalar hám mámleketlik shólkemler menen memorandum dúziw", "Sign memoranda with universities, companies and government bodies", "OTMlar, korxonalar va davlat tashkilotlari bilan memorandum tuzish", "Заключать меморандумы с вузами, предприятиями и госорганами"),
   L("Akademikler, alımlar hám tájiriybeli qánigeler menen dóńgelek stol", "Round tables with academics, scientists and experienced professionals", "Akademiklar, olimlar, yetuk kasb egalari bilan davra suhbatlari", "Круглые столы с академиками, учёными и профессионалами")],
  [L("Turaqlı (reje boyınsha)", "Ongoing (as planned)", "Doimiy (reja asosida)", "Постоянно (по плану)")]),
 ("#d6452f", "7–11", L("Xalıqaralıq hám milliy sertifikatlar alıw ushın sharayat jaratıw", "Create the conditions to earn international and national certificates", "Xalqaro va milliy sertifikatlarni olish uchun shart-sharoit yaratish", "Условия для получения международных и национальных сертификатов"),
  [L("Tańlaǵan baǵdarı boyınsha sertifikatlarǵa (IELTS, CEFR, SAT) fakultativ kurslar", "Elective courses for certificates in each student's chosen field (IELTS, CEFR, SAT)", "Tanlagan yo‘nalishlari bo‘yicha sertifikatlarga (IELTS, CEFR, SAT) fakultativ kurslar", "Факультативы к сертификатам по выбранному направлению (IELTS, CEFR, SAT)"),
   L("Sertifikatlar haqqında úzliksiz maǵlıwmat beriw", "Keep students informed about certificates", "Xalqaro va milliy sertifikatlar yuzasidan uzluksiz ma’lumot berish", "Постоянно информировать о сертификатах"),
   L("Prezident mektepleriniń shet el muǵallimlerin tartıp treningler", "Trainings with foreign teachers from Presidential Schools", "Prezident maktablaridagi xorijiy o‘qituvchilarni jalb etgan holda treninglar", "Тренинги с участием иностранных учителей Президентских школ")],
  [ALWAYS]),
 ("#1f5fbf", "11", L("Pitkeriwshilerge TOP-1000 hám jergilikli JOO-lar hám qánigelikler haqqında maǵlıwmat", "Inform graduates about TOP-1000 and local universities and their programmes", "Bitiruvchilarga TOP-1000 va mahalliy OTMlar va mutaxassisliklar bo‘yicha ma’lumot", "Информировать выпускников о вузах ТОП-1000 и местных вузах"),
  [L("Shet el hám jergilikli JOO platformalarınan nátiyjeli paydalanıw", "Use foreign and local university platforms effectively", "Xorijiy va mahalliy OTM platformalaridan samarali foydalanish", "Эффективно использовать платформы вузов"),
   L("Usınıs xatların (recommendation letter) tayarlawǵa járdem", "Help prepare recommendation letters", "Tavsiya xatlari (recommendation letter)ni tayyorlashga ko‘maklashish", "Помогать с рекомендательными письмами"),
   L("JOO professor-oqıtıwshıları menen ushırasıwlar hám dóńgelek stollar", "Meetings and round tables with university professors", "OTM professor-o‘qituvchilari bilan uchrashuv va davra suhbatlari", "Встречи и круглые столы с преподавателями вузов")],
  [L("Oqıw jılı dawamında", "Throughout the school year", "O‘quv yili davomida", "В течение учебного года")]),
 ("#b45309", "11", L("Pitkeriwshiler arasında JOO hám baǵdarlardı anıqlaw boyınsha sorawnamalar", "Surveys to help graduates choose universities and programmes", "Bitiruvchilarga OTM va yo‘nalishlarni aniqlash bo‘yicha so‘rovnomalar", "Анкеты для выбора вузов и направлений выпускниками"),
  [L("Nátiyjelerdi analizlep, oqıwshılar hám ata-analar menen túsindiriw jumısları", "Analyse results and explain them to students and parents", "Natijalarni tahlil qilib o‘quvchilar va ota-onalar o‘rtasida tushuntirish ishlari", "Анализ результатов и разъяснительная работа с учениками и родителями"),
   L("Bilimi hám sertifikatlarına qaray usınıslar beriw", "Recommend options based on each student's knowledge and certificates", "Bilimi va sertifikatlaridan kelib chiqib tavsiyalar berish", "Рекомендации с учётом знаний и сертификатов")],
  [EACHQ]),
 ("#a3202c", "11", L("TOP-1000 JOO-larǵa túsiwshilerge personal statement, motivation letter hám basqa hújjetler", "Personal statements, motivation letters and other documents for TOP-1000 applicants", "TOP-1000 OTMlarga intiluvchilarga personal statement, motivatsion xat va boshqa hujjatlar bo‘yicha ko‘mak", "Personal statement, мотивационные письма и документы для поступающих в ТОП-1000"),
  [L("Pitkeriwshilerdi mekteptiń inglis tili muǵallimlerine biriktiriw", "Assign each graduating student to an English teacher", "Bitiruvchilarni maktabdagi ingliz tili o‘qituvchilariga biriktirish", "Закрепить выпускников за учителями английского"),
   L("Hújjetler papkasın tayarlaw boyınsha usınıslar", "Advise on preparing the application folder", "Hujjatlar jildini tayyorlashga tavsiyalar berish", "Советы по подготовке пакета документов")],
  [L("Oqıw jılınıń 3–4-sherekleri", "School year, quarters 3–4", "O‘quv yili 3–4-choraklari", "3–4 четверти учебного года")]),
 ("#4b5d65", "7–11", L("Túrli baslamalar hám joybarlar", "Other initiatives and projects", "Turli tashabbus va loyihalar", "Различные инициативы и проекты"), [], []),
]

def _svg(p, s=16):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
I_CLK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
I_DL = '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>'

def glabel(g, i):
    many = "–" in g
    return (f"{g}-klass", (f"Grades {g}" if many else f"Grade {g}"), f"{g}-sinf", f"{g} кл.")[i]

def block(i, up):
    cards = ""
    for k, (c, g, t, how, when) in enumerate(ITEMS):
        hw = ("<ul>" + "".join(f"<li>{x[i]}</li>" for x in how) + "</ul>") if how else ""
        wn = "".join(f'<span class="cpw">{_svg(I_CLK, 14)}{x[i]}</span>' for x in when)
        cards += (f'<li class="cpi" style="--c:{c}"><div class="cph"><span class="cpn">{k + 1}</span><span class="cpg">{glabel(g, i)}</span></div>'
                  f'<h3>{t[i]}</h3>{hw}' + (f'<div class="cpws">{wn}</div>' if wn else "") + '</li>')
    return (f'<h2 id="roadmap">{T["h"][i]}</h2><p class="lead2">{T["p"][i]}</p><ol class="cplan">{cards}</ol>'
            f'<p class="btns" style="margin-top:-12px"><a class="btn s" href="{up}{FILE}" download>{_svg(I_DL, 18)} {T["dl"][i]}</a></p>')
