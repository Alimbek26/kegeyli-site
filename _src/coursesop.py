# course/sop-case/ — Lesson 1.4 of the counsellor course (4 languages): an SOP case study,
# "Student C → UK G5 Computer Science", from the seminar by Ye Wenbing (Dec 2026), plus notes for pupils
# from Uzbekistan written by the counsellor. Built like lesson 1.2 (course.py) and reuses its ks-/cu- styles;
# its own styles use the prefix k4- (style.css). Requirements were checked on the official pages in Dec 2026
# (Cambridge, Oxford, Imperial, UCL, UAT-UK); check them again each spring.
import html as _html

SUB = "course/sop-case/"
NUM = "1.4"
L = lambda a, b, c, d: (a, b, c, d)
COL = "#0f766e"   # lesson colour (teal)
UK = "#c2364a"

NAME = L("SOP keysi: Ullı Britaniya G5 · Kompyuter ilimleri", "SOP case study: UK G5 Computer Science", "SOP keysi: Buyuk Britaniya G5 · Kompyuter fanlari", "Кейс SOP: G5 Великобритании · Computer Science")
DESC = L("Bir oqıwshı, bir maqset, eki jıl: másláhátshi oqıwshı profilin qol qoyılǵan, qádem-qádem rejege qalay aylandıradı — pánler, TMUA/ESAT, UCAS tańlawları, joybar hám kalendar.",
         "One student, one target, two years: how a counsellor turns a student profile into a signed, step-by-step plan — subjects, TMUA/ESAT, UCAS choices, a project and a calendar.",
         "Bir o‘quvchi, bir maqsad, ikki yil: maslahatchi o‘quvchi profilini imzolangan, bosqichma-bosqich rejaga qanday aylantiradi — fanlar, TMUA/ESAT, UCAS tanlovlari, loyiha va kalendar.",
         "Один ученик, одна цель, два года: как консультант превращает профиль ученика в подписанный пошаговый план — предметы, TMUA/ESAT, выбор в UCAS, проект и календарь.")
SUMMARY = L("Haqıyqıy keys: profil kartasınan bes qol qoyılǵan kartaǵa shekem — hám usı SOP bizdiń oqıwshılar ushın qalay ózgeredi.",
            "A real case: from the profile card to five signed cards — and how the same SOP changes for our pupils.",
            "Haqiqiy keys: profil kartasidan beshta imzolangan kartagacha — va shu SOP bizning o‘quvchilar uchun qanday o‘zgaradi.",
            "Реальный кейс: от карточки профиля до пяти подписанных карточек — и как тот же SOP меняется для наших учеников.")
LEARN = [L("Oqıwshı profil kartası", "The student profile card", "O‘quvchi profil kartasi", "Карточка профиля ученика"),
         L("Pánler hám TMUA / ESAT rejesi", "Subjects and the TMUA / ESAT plan", "Fanlar va TMUA / ESAT rejasi", "Предметы и план TMUA / ESAT"),
         L("Eki jıllıq kalendar + joybar", "Two-year calendar + project", "Ikki yillik kalendar + loyiha", "Двухлетний календарь + проект"),
         L("Ózbekstan oqıwshısı ushın beyimlew", "Adapting it for a pupil from Uzbekistan", "O‘zbekiston o‘quvchisi uchun moslash", "Адаптация для ученика из Узбекистана")]

T = dict(
 eb=L("Kurs · 1.4-sabaq · SOP keysi", "Course · Lesson 1.4 · SOP case study", "Kurs · 1.4-dars · SOP keysi", "Курс · урок 1.4 · кейс SOP"),
 h=L("C oqıwshı: Ullı Britaniyanıń G5 universitetlerinde Kompyuter ilimleri — eki jıllıq SOP", "Student C: Computer Science at the UK's G5 — a two-year SOP", "C o‘quvchi: Buyuk Britaniyaning G5 universitetlarida Kompyuter fanlari — ikki yillik SOP", "Ученик C: Computer Science в британской G5 — SOP на два года"),
 lead=L("1.2-sabaqta SOP — bólimniń jumıs tártibi edi. Bul sabaqta biz onı bir oqıwshıǵa qollanamız. Seminardaǵı haqıyqıy keys: maqset anıq, waqıt az, hár qádem jazılǵan hám qol qoyılǵan. Aqırında — usı logika Qaraqalpaqstandaǵı 9-klass oqıwshısı ushın qalay isleydi.",
        "In Lesson 1.2 the SOP was the office's way of working. Here we apply it to one student. A real case from the seminar: a clear target, little time, every step written down and signed. At the end: how the same logic works for a Grade 9 pupil in Karakalpakstan.",
        "1.2-darsda SOP — bo‘limning ish tartibi edi. Bu darsda biz uni bitta o‘quvchiga qo‘llaymiz. Seminardagi haqiqiy keys: maqsad aniq, vaqt kam, har bir qadam yozilgan va imzolangan. Oxirida — shu mantiq Qoraqalpog‘istondagi 9-sinf o‘quvchisi uchun qanday ishlaydi.",
        "В уроке 1.2 SOP был порядком работы отдела. Здесь мы применяем его к одному ученику. Реальный кейс с семинара: ясная цель, мало времени, каждый шаг записан и подписан. В конце — как та же логика работает для девятиклассника из Каракалпакстана."),
 p1=L("1-bólim · Keys", "Part 1 · The case", "1-qism · Keys", "Часть 1 · Кейс"),
 p2=L("2-bólim · Akademiyalıq jol", "Part 2 · Academic path", "2-qism · Akademik yo‘l", "Часть 2 · Академический путь"),
 p3=L("3-bólim · Kalendar, joybar hám nátiyje", "Part 3 · Calendar, project and delivery", "3-qism · Kalendar, loyiha va natija", "Часть 3 · Календарь, проект и результат"),
 s1=L("Keyske ulıwma kóz-qaras", "Case overview", "Keysga umumiy nazar", "Обзор кейса"),
 prof=L("Oqıwshı profili", "Student profile", "O‘quvchi profili", "Профиль ученика"),
 anch=L("Joybarlawdıń úsh tayanısh noqatı", "Three planning anchors", "Rejalashtirishning uchta tayanch nuqtasi", "Три опорные точки плана"),
 s2=L("G5 degen ne hám ol qanshelli qıyın", "What the G5 is — and how hard it is", "G5 nima va u qanchalik qiyin", "Что такое G5 — и насколько это сложно"),
 s2p=L("«G5» — Ullı Britaniyanıń bes kúshli universiteti: Oksford, Kembridj, Imperial, UCL hám LSE. Tómende — 2024-jılǵı usınıslar úlesi (seminar maǵlıwmatı).",
       "“G5” is a name for five leading UK universities: Oxford, Cambridge, Imperial, UCL and LSE. Below: the 2024 offer rates (seminar data).",
       "«G5» — Buyuk Britaniyaning beshta kuchli universiteti: Oksford, Kembrij, Imperial, UCL va LSE. Quyida — 2024-yilgi takliflar ulushi (seminar ma’lumoti).",
       "«G5» — пять ведущих университетов Великобритании: Оксфорд, Кембридж, Imperial, UCL и LSE. Ниже — доля предложений в 2024 году (данные семинара)."),
 rate=L("Usınıs alǵanlar úlesi (pútkil universitet, barlıq qánigelikler)", "Share of applicants who got an offer (whole university, all courses)", "Taklif olganlar ulushi (butun universitet, barcha mutaxassisliklar)", "Доля получивших предложение (весь университет, все программы)"),
 rate_n=L("Bul — ortasha san. Kompyuter ilimleri sıyaqlı báseki kúshli qánigeliklerde múmkinshilik bunnan ádewir tómen. LSE G5 quramına kiredi, biraq onda Kompyuter ilimleri bakalavrlıǵı joq — sonlıqtan bul keyste ol joq.",
         "These are averages. For competitive courses like Computer Science the chances are much lower. LSE is in the G5 but has no Computer Science bachelor's, so it is not part of this case.",
         "Bu — o‘rtacha son. Kompyuter fanlari kabi raqobati kuchli mutaxassisliklarda imkoniyat bundan ancha past. LSE G5 tarkibiga kiradi, lekin unda Kompyuter fanlari bakalavriati yo‘q — shuning uchun bu keysda u yo‘q.",
         "Это средние цифры. На конкурсных программах вроде Computer Science шансы гораздо ниже. LSE входит в G5, но бакалавриата по Computer Science там нет, поэтому в этом кейсе его нет."),
 s3=L("1-qádem · Oqıwshı profil kartasın dúziw", "Step 1 · Build the student profile card", "1-qadam · O‘quvchi profil kartasini tuzish", "Шаг 1 · Составить карточку профиля"),
 s3p=L("Hámme nárse qızıǵıwshılıq boyınsha sáwbetten baslanadı. Másláhátshi onıń nátiyjesin bir betke jazadı: bes maydan, hár biriniń anıq qaǵıydası bar.",
       "Everything starts with an interest interview. The counsellor writes the result on one page: five fields, each with a clear rule.",
       "Hammasi qiziqishlar bo‘yicha suhbatdan boshlanadi. Maslahatchi uning natijasini bir sahifaga yozadi: beshta maydon, har birining aniq qoidasi bor.",
       "Всё начинается с интервью об интересах. Консультант записывает итог на одну страницу: пять полей, у каждого — чёткое правило."),
 field=L("Maydan", "Field", "Maydon", "Поле"),
 rule=L("Qaǵıyda", "Rule", "Qoida", "Правило"),
 ex=L("C oqıwshı ushın úlgi", "Example for Student C", "C o‘quvchi uchun namuna", "Пример для ученика C"),
 ex_n=L("Úlgi slaydlardaǵı maǵlıwmatlar tiykarında másláhátshi tárepinen toltırıldı.", "Example filled in by the counsellor from the facts on the slides.", "Namuna slaydlardagi ma’lumotlar asosida maslahatchi tomonidan to‘ldirildi.", "Пример заполнен консультантом по данным слайдов."),
 s4=L("2-qádem · Profil arza formasına qalay túsedi", "Step 2 · Where the profile meets the form", "2-qadam · Profil ariza shakliga qanday tushadi", "Шаг 2 · Как профиль попадает в анкету"),
 s4p=L("UCL qabıllaw saytındaǵı formada úsh maydan bar. Profil kartasındaǵı qızıǵıwshılıq noqatları olarǵa tuwrıdan-tuwrı ótedi:",
       "The form on UCL's admissions website has three fields. The interest anchors from the profile card go straight into them:",
       "UCL qabul saytidagi shaklda uchta maydon bor. Profil kartasidagi qiziqish nuqtalari ularga to‘g‘ridan-to‘g‘ri o‘tadi:",
       "В анкете на сайте приёма UCL три поля. Точки интереса из карточки профиля попадают в них напрямую:"),
 s4n=L("Sabaq: profil — tek ishki hújjet emes. Ol oqıwshınıń universitetke ne dep aytatuǵının aldınnan belgileydi. Bul keyste — «Kompyuter ilimleri tiykarǵı, Elektronika injenerligi qosımsha» degen eki jol (twin track).",
       "Lesson: the profile is not just an internal note. It decides in advance what the student will tell the university. In this case: “Computer Science first, Electronic Engineering as the additional area” — the twin track.",
       "Saboq: profil — faqat ichki hujjat emas. U o‘quvchining universitetga nima deyishini oldindan belgilaydi. Bu keysda — «Kompyuter fanlari asosiy, Elektronika muhandisligi qo‘shimcha» degan ikki yo‘l (twin track).",
       "Вывод: профиль — не просто внутренняя заметка. Он заранее определяет, что ученик скажет вузу. В этом кейсе — «Computer Science основное, электроника дополнительное»: двойной трек."),
 s5=L("3-qádem · Profil tiykarında arza rejesi (UCAS 5 tańlaw)", "Step 3 · Application plan from the profile card (5 UCAS choices)", "3-qadam · Profil asosida ariza rejasi (UCAS 5 tanlov)", "Шаг 3 · План заявок по карточке профиля (5 вариантов UCAS)"),
 tier=L("Dáreje", "Tier", "Daraja", "Уровень"),
 uni=L("Universitet / qánigelik", "University / course", "Universitet / mutaxassislik", "Вуз / программа"),
 cond=L("A-Level shártı", "A-Level condition", "A-Level sharti", "Условие A-Level"),
 test=L("Test / sáwbet", "Test / interview", "Test / suhbat", "Тест / интервью"),
 warn=L("Dıqqat — slayddaǵı rejede qáte bar: onda Oksford hám Kembridj ekewi de bar. UCAS qaǵıydası boyınsha bir jılda tek birewine arza beriwge boladı. Sonlıqtan tómende olar bir qatarda «yamasa» menen berildi — bos qalǵan orınǵa basqa universitet qosıladı.",
       "Careful — the plan on the slide has a mistake: it lists both Oxford and Cambridge. Under UCAS rules a student can apply to only one of them in the same year. So below they share one row (“or”), and the freed choice goes to another university.",
       "Diqqat — slayddagi rejada xato bor: unda Oksford ham, Kembrij ham bor. UCAS qoidasiga ko‘ra bir yilda faqat bittasiga ariza berish mumkin. Shuning uchun quyida ular bir qatorda «yoki» bilan berildi — bo‘shagan o‘ringa boshqa universitet qo‘shiladi.",
       "Внимание — в плане на слайде ошибка: там есть и Оксфорд, и Кембридж. По правилам UCAS в одном году можно подать только в один из них. Поэтому ниже они в одной строке через «или», а освободившийся вариант отдаётся другому вузу."),
 checked=L("Talaplar 2026-jıl dekabrde universitetlerdiń rásmiy betlerinde tekserildi (2027-jılǵı qabıllaw). Hár jılı qayta tekseriń.",
           "Requirements checked on the universities' official pages in December 2026 (2027 entry). Check again every year.",
           "Talablar 2026-yil dekabrda universitetlarning rasmiy sahifalarida tekshirildi (2027-yilgi qabul). Har yili qayta tekshiring.",
           "Требования проверены на официальных страницах вузов в декабре 2026 года (приём 2027). Проверяйте каждый год."),
 s6=L("Pánlerdi tańlaw — maqsetten keri qaray", "Subject choice — worked backwards from the target", "Fanlarni tanlash — maqsaddan teskari", "Выбор предметов — от цели назад"),
 s6p=L("Úsh tiykarǵı pán hám ıqtıyarlı tórtinshisi G5 Kompyuter ilimleri / Injenerlik talaplarına keri qaray sáykeslestiriledi.",
       "Three core subjects and an optional fourth, matched backwards to the G5 Computer Science / Engineering requirements.",
       "Uchta asosiy fan va ixtiyoriy to‘rtinchisi G5 Kompyuter fanlari / Muhandislik talablariga teskari moslashtiriladi.",
       "Три основных предмета и необязательный четвёртый подбираются от требований G5 по Computer Science / инженерии."),
 s7=L("Qabıllaw testleri: TMUA tiykarǵı, ESAT qosımsha", "Admissions tests: TMUA first, ESAT second", "Qabul testlari: TMUA asosiy, ESAT qo‘shimcha", "Вступительные тесты: TMUA основной, ESAT дополнительный"),
 s7p=L("Bul — «Kompyuter ilimleri yamasa Injenerlik» ayırılısı. Eki test te UAT-UK tárepinen ótkeriledi hám kompyuterde, Pearson VUE oraylarında tapsırıladı.",
       "This is the Computer Science vs Engineering fork. Both tests are run by UAT-UK and taken on computer at Pearson VUE test centres.",
       "Bu — «Kompyuter fanlari yoki Muhandislik» ayrilishi. Ikkala test ham UAT-UK tomonidan o‘tkaziladi va kompyuterda, Pearson VUE markazlarida topshiriladi.",
       "Это развилка «Computer Science или инженерия». Оба теста проводит UAT-UK, сдаются на компьютере в центрах Pearson VUE."),
 who=L("Kimge kerek", "Who needs it", "Kimga kerak", "Кому нужен"),
 fmt=L("Formatı", "Format", "Formati", "Формат"),
 strat=L("Strategiya", "Strategy", "Strategiya", "Стратегия"),
 strat_p=L("Eki testti de bir oktyabr sessiyasında tapsırıw. ESAT «Matematika 2» modulı TMUA menen bir rásmiy matematika baǵdarlamasına tiykarlanǵan, sonlıqtan tayarlıq bir-birin qaytalaydı hám waqıt únemlenedi.",
           "Sit both TMUA and ESAT in the same October window. ESAT Maths 2 shares the official maths specification with TMUA, so the preparation overlaps and saves time.",
           "Ikkala testni ham bitta oktyabr sessiyasida topshirish. ESAT «Matematika 2» moduli TMUA bilan bitta rasmiy matematika dasturiga asoslangan, shuning uchun tayyorgarlik bir-birini takrorlaydi va vaqt tejaladi.",
           "Сдавать TMUA и ESAT в одно октябрьское окно. Модуль ESAT Maths 2 опирается на ту же официальную программу по математике, что и TMUA, поэтому подготовка пересекается и экономит время."),
 sit=L("Testler hár jılı oktyabr hám yanvar aynalarında ótkeriledi. Oksford ushın tek oktyabr sessiyası esapqa alınadı (dekabr sáwbetinen aldın). Sáneler hám dizimnen ótiw múddeti hár jılı ózgeredi — esat-tmua.ac.uk saytınan tekseriń.",
       "Tests run in October and January windows each year. For Oxford only the October sitting counts (it comes before the December interviews). Dates and registration deadlines change every year — check esat-tmua.ac.uk.",
       "Testlar har yili oktyabr va yanvar oynalarida o‘tkaziladi. Oksford uchun faqat oktyabr sessiyasi hisobga olinadi (dekabr suhbatidan oldin). Sanalar va ro‘yxatdan o‘tish muddati har yili o‘zgaradi — esat-tmua.ac.uk saytidan tekshiring.",
       "Тесты проходят в октябрьском и январском окнах. Для Оксфорда засчитывается только октябрь (он идёт до декабрьских интервью). Даты и сроки регистрации меняются каждый год — проверяйте на esat-tmua.ac.uk."),
 s8=L("Tayarlıq ritmi (SOP ishinde)", "Prep cadence (built into the SOP)", "Tayyorgarlik ritmi (SOP ichida)", "Ритм подготовки (внутри SOP)"),
 s9=L("Eki jıllıq kalendar: jol jabıladı — arza jiberiledi", "Two-year timeline: lock the path to submission", "Ikki yillik kalendar: yo‘l qulflanadi — ariza yuboriladi", "Двухлетний календарь: зафиксировать путь до подачи"),
 s9p=L("AS báhárinen (házir) A2 jazına shekem — hár shárekte ne bolıwı kerek.", "From AS spring (now) to A2 summer — what must happen in each season.", "AS bahoridan (hozir) A2 yozigacha — har faslda nima bo‘lishi kerak.", "От весны AS (сейчас) до лета A2 — что должно произойти в каждом сезоне."),
 loop=L("Shınjırdı tuyıqlaw (pitkergennen keyin): A2 jazǵı emtixanları → nátiyjeler shártli usınıstı tolıq orınǵa aylandıradı → avgustta tastıyıqlaw.",
        "Close the loop (after graduation): A2 summer exams → results turn the conditional offer into a place → confirmation in August.",
        "Zanjirni yopish (bitirgandan keyin): A2 yozgi imtihonlari → natijalar shartli taklifni to‘liq o‘ringa aylantiradi → avgustda tasdiqlash.",
        "Замкнуть цикл (после выпуска): летние экзамены A2 → результаты превращают условное предложение в место → подтверждение в августе."),
 s10=L("Super-kurrikulyar tariyx: «apparat hám baǵdarlama shegarası»", "Super-curricular story: the hardware–software interface", "Super-kurrikulyar hikoya: «apparat va dastur chegarasi»", "Суперкуррикулярная история: «стык железа и софта»"),
 s10p=L("Tariyx bir temaǵa baylanǵan — apparat penen baǵdarlamanıń ushırasıw noqatı. Dál usı nárse Kompyuter injenerligin «taza» Kompyuter ilimlerinen ajıratadı.",
        "The story is anchored on one theme — where hardware meets software. That is exactly what separates Computer Engineering from pure Computer Science.",
        "Hikoya bitta mavzuga bog‘langan — apparat va dastur uchrashadigan nuqta. Aynan shu narsa Kompyuter muhandisligini «sof» Kompyuter fanlaridan ajratadi.",
        "История привязана к одной теме — стыку железа и софта. Именно это отличает Computer Engineering от «чистого» Computer Science."),
 ps=L("Motivaciya xatınıń (personal statement) «omırtqası»", "The spine of the personal statement", "Motivatsion xatning (personal statement) «umurtqasi»", "«Хребет» мотивационного письма (personal statement)"),
 ps_n=L("Joybardı birinshi kurs pánleri menen baylanıstırıń: Kompyuter arxitekturası, Diskret matematika. 2026-jılǵı qabıllawdan baslap UCAS motivaciya xatı úsh sorawǵa juwap retinde jazıladı.",
        "Link the project to first-year modules: Computer Architecture, Discrete Mathematics. Since the 2026-entry cycle the UCAS personal statement is written as answers to three questions.",
        "Loyihani birinchi kurs fanlari bilan bog‘lang: Kompyuter arxitekturasi, Diskret matematika. 2026-yilgi qabuldan boshlab UCAS motivatsion xati uchta savolga javob sifatida yoziladi.",
        "Свяжите проект с курсами первого года: Computer Architecture, Discrete Mathematics. С цикла приёма 2026 года personal statement в UCAS пишется как ответы на три вопроса."),
 s11=L("Bes karta: tuyıq shınjırdıń nátiyjesi", "Five cards: the closed-loop deliverables", "Beshta karta: yopiq zanjirning natijasi", "Пять карточек: результат замкнутого цикла"),
 s11p=L("Hár karta bólek qol qoyıladı hám izine túsiwge boladı — kim, qashan, ne sheshti.", "Each card is signed and can be traced on its own — who decided what, and when.", "Har bir karta alohida imzolanadi va kuzatib borish mumkin — kim, qachon, nima hal qildi.", "Каждая карточка подписывается отдельно и отслеживается: кто, когда, что решил."),
 signed=L("Qol qoyıldı", "Signed", "Imzolandi", "Подписано"),
 s12=L("Bizdiń oqıwshılar ushın: SOP ti Ózbekstanǵa beyimlew", "For our pupils: adapting the SOP to Uzbekistan", "Bizning o‘quvchilar uchun: SOP’ni O‘zbekistonga moslash", "Для наших учеников: адаптация SOP к Узбекистану"),
 s12p=L("C oqıwshı Beyjingdegi xalıqaralıq mektepte oqıydı hám semyasınıń múmkinshiligi úlken. Bizdiń oqıwshınıń jaǵdayı basqa, biraq SOP logikası ózgermeydi: profil → maqset → pánler → testler → joybar → kalendar → qol qoyılǵan kartalar. Ózgeretuǵını — tómendegiler (másláhátshiniń qosımshası):",
        "Student C is at an international school in Beijing and has large family resources. Our pupil's situation is different, but the SOP logic stays the same: profile → targets → subjects → tests → project → calendar → signed cards. What changes is below (the counsellor's additions):",
        "C o‘quvchi Pekindagi xalqaro maktabda o‘qiydi va oilasining imkoniyati katta. Bizning o‘quvchining holati boshqa, lekin SOP mantig‘i o‘zgarmaydi: profil → maqsad → fanlar → testlar → loyiha → kalendar → imzolangan kartalar. O‘zgaradigani — quyidagilar (maslahatchining qo‘shimchasi):",
        "Ученик C учится в международной школе в Пекине, и у его семьи большие возможности. У нашего ученика ситуация другая, но логика SOP та же: профиль → цели → предметы → тесты → проект → календарь → подписанные карточки. Меняется вот что (дополнения консультанта):"),
 s13=L("Talqılaw", "Discussion", "Muhokama", "Обсуждение"),
 s13p=L("Aldın ózińiz oylań, keyin juwaptı ashıń.", "Think about your answer first, then open it.", "Avval o‘zingiz o‘ylang, keyin javobni oching.", "Сначала подумайте сами, затем откройте ответ."),
 ans=L("Juwap", "Answer", "Javob", "Ответ"),
 task=L("Ámeliy tapsırma (kurs úy jumısı 1.4)", "Practice task (course homework 1.4)", "Amaliy topshiriq (kurs uy vazifasi 1.4)", "Практическое задание (домашнее задание курса 1.4)"),
 task_p=L("Usı úlgi boyınsha Qıtaydıń jetekshi universitetlerine arza beriwdi joybarlap atırǵan Ózbekstandaǵı 9-klass oqıwshısı ushın SOP dúziń: profil kartası, maqset universitetler (sprint / qáwipsiz / kepillengen), pánler hám testler (CSCA, HSK), kalendar hám bes qol qoyılǵan karta.",
          "Following this model, write an SOP for a Grade 9 pupil from Uzbekistan who plans to apply to top universities in China: profile card, target universities (reach / insurance / safety), subjects and tests (CSCA, HSK), calendar and five signed cards.",
          "Shu namuna bo‘yicha Xitoyning yetakchi universitetlariga ariza berishni rejalashtirayotgan O‘zbekistondagi 9-sinf o‘quvchisi uchun SOP tuzing: profil kartasi, maqsad universitetlar (sprint / zaxira / kafolatli), fanlar va testlar (CSCA, HSK), kalendar va beshta imzolangan karta.",
          "По этому образцу составьте SOP для девятиклассника из Узбекистана, который планирует поступать в ведущие вузы Китая: карточка профиля, целевые вузы (мечта / страховка / надёжный), предметы и тесты (CSCA, HSK), календарь и пять подписанных карточек."),
 quote=L("«Joldı bekitiń, shınjırdı tuyıqlań.»", "“Lock in the path, close the loop.”", "«Yo‘lni qulflang, zanjirni yoping.»", "«Зафиксируйте путь, замкните цикл.»"),
 quote_p=L("Úyreniw quralların oqıwshıǵa haqıyqıy xızmet etetuǵın qurallarǵa aylandırıń.", "Turn learning tools into instruments that give real service.", "O‘quv vositalarini o‘quvchiga haqiqiy xizmat qiladigan vositalarga aylantiring.", "Превратите учебные инструменты в инструменты настоящей помощи."),
 s14=L("Atamalar sózligi", "Glossary", "Atamalar lug‘ati", "Словарь терминов"),
 s15=L("Rásmiy betler", "Official pages", "Rasmiy sahifalar", "Официальные страницы"),
 src=L("Derek: mektep másláhátshisiniń Ye Wenbing seminarı («1.4 SOP for Student C — G5 Computer Science», 2026-jıl dekabr) boyınsha jazbaları. Universitetler talapları 2026-jıl dekabrde rásmiy betlerde tekserildi; Ózbekstan boyınsha eskertpeler másláhátshi tárepinen qosıldı. Keys anonim.",
       "Source: the school counsellor's notes from the seminar by Ye Wenbing (“1.4 SOP for Student C — G5 Computer Science”, December 2026). University requirements were checked on the official pages in December 2026; the Uzbekistan notes were added by the counsellor. The case is anonymous.",
       "Manba: maktab maslahatchisining Ye Wenbing seminari («1.4 SOP for Student C — G5 Computer Science», 2026-yil dekabr) bo‘yicha yozuvlari. Universitetlar talablari 2026-yil dekabrda rasmiy sahifalarda tekshirildi; O‘zbekiston bo‘yicha eslatmalar maslahatchi tomonidan qo‘shildi. Keys anonim.",
       "Источник: записи школьного консультанта по семинару Ye Wenbing («1.4 SOP for Student C — G5 Computer Science», декабрь 2026). Требования вузов проверены на официальных страницах в декабре 2026 года; заметки по Узбекистану добавлены консультантом. Кейс анонимный."),
)

PROFILE = [
 (L("Oqıwshı", "Student", "O‘quvchi", "Ученик"), L("C oqıwshı, 16 jas", "Student C, 16", "C o‘quvchi, 16 yosh", "Ученик C, 16 лет")),
 (L("Mektep", "School", "Maktab", "Школа"), L("Beyjingdegi xalıqaralıq mektep", "An international high school in Beijing", "Pekindagi xalqaro maktab", "Международная школа в Пекине")),
 (L("Basqısh", "Stage", "Bosqich", "Этап"), L("A-Level, AS jılı", "A-Level, AS year", "A-Level, AS yili", "A-Level, год AS")),
 (L("Maqset", "Target", "Maqsad", "Цель"), L("Ullı Britaniya G5: Kompyuter ilimleri / Kompyuter injenerligi", "UK G5: Computer Science / Computer Engineering", "Buyuk Britaniya G5: Kompyuter fanlari / Kompyuter muhandisligi", "G5 Великобритании: Computer Science / Computer Engineering")),
 (L("Reje", "Plan", "Reja", "План"), L("Úsh jıllıq reje; házir 2-jıl — joldıń tiykarǵı noqatların bekitiw", "Three-year plan; now in year 2 — fix the key points of the path", "Uch yillik reja; hozir 2-yil — yo‘lning asosiy nuqtalarini belgilash", "Трёхлетний план; сейчас 2-й год — зафиксировать ключевые точки пути")),
 (L("Semya", "Family", "Oila", "Семья"), L("Qarjılıq múmkinshilikleri úlken", "Strong financial resources", "Moliyaviy imkoniyatlari katta", "Большие финансовые возможности")),
]
ANCHORS = [
 (L("Matematika tıǵızlıǵı", "Maths density", "Matematika zichligi", "Плотность математики"),
  L("Mektepte bar bolsa, Further Mathematics (joqarı matematika) — májbúriy.", "Further Mathematics is a must if the school offers it.", "Maktabda bo‘lsa, Further Mathematics (oliy matematika) — majburiy.", "Further Mathematics обязательна, если она есть в школе.")),
 (L("Ayırıwshı sızıq — TMUA yamasa ESAT", "The dividing line is TMUA or ESAT", "Ajratuvchi chiziq — TMUA yoki ESAT", "Разделительная линия — TMUA или ESAT"),
  L("Jazba qabıllaw testi — pútkil joldıń burılıs noqatı.", "The written admissions test is the turning point of the whole journey.", "Yozma qabul testi — butun yo‘lning burilish nuqtasi.", "Письменный вступительный тест — поворотная точка всего пути.")),
 (L("Semya resursları qayda ketiwi kerek", "Where family resources should go", "Oila resurslari qayerga ketishi kerak", "Куда направить ресурсы семьи"),
  L("Tek úsh nársege: pánlerdi sáykeslestiriw, test tayarlıǵı hám «kompyuterge haqıyqıy qızıǵıwshılıqtı» anıq kórsetetuǵın bir haqıyqıy joybar.", "Only three things: subject alignment, admissions-test training, and one real project that clearly shows genuine interest in computing.", "Faqat uchta narsaga: fanlarni moslashtirish, test tayyorgarligi va «kompyuterga haqiqiy qiziqish»ni aniq ko‘rsatadigan bitta haqiqiy loyiha.", "Только на три вещи: подбор предметов, подготовку к тестам и один настоящий проект, ясно показывающий интерес к computing.")),
]
RATES = [("Oxford", 14.2, "14.2%"), ("Cambridge", 16.3, "16.3%"), ("Imperial", 11.6, "~11.6%"), ("UCL", 10.0, "~10%*"), ("LSE", 7.6, "~7.6%")]
RATES_N = L("* UCL — shama menen esaplanǵan.", "* UCL is an estimate.", "* UCL — taxminiy hisob.", "* UCL — оценка.")

CARD = [  # field, rule, example
 (L("Bir qatarlı profil", "One-line profile", "Bir qatorli profil", "Профиль в одну строку"),
  L("≤ 40 sóz, másláhátshi jazadı", "≤ 40 words, written by the counsellor", "≤ 40 so‘z, maslahatchi yozadi", "≤ 40 слов, пишет консультант"),
  L("Apparat penen baǵdarlamanıń shegarasın jaqsı kóretuǵın, ózi jıynap, sınap, qátesinen úyrenetuǵın oqıwshı.", "A builder who loves the point where hardware meets software, and learns by making, testing and fixing.", "Apparat va dastur chegarasini yaxshi ko‘radigan, o‘zi yig‘ib, sinab, xatosidan o‘rganadigan o‘quvchi.", "Создатель, которого увлекает стык железа и софта; учится, собирая, проверяя и исправляя.")),
 (L("Tip belgisi", "Type tag", "Tip belgisi", "Тип"),
  L("Builder / Researcher / Competitor / Communicator / Artist", "Builder / Researcher / Competitor / Communicator / Artist", "Builder / Researcher / Competitor / Communicator / Artist", "Builder / Researcher / Competitor / Communicator / Artist"),
  L("Builder (jasawshı)", "Builder", "Builder (yaratuvchi)", "Builder (создатель)")),
 (L("Qızıǵıwshılıq noqatları", "Interest anchors", "Qiziqish nuqtalari", "Точки интереса"),
  L("Eń kúshli 3, kúshi boyınsha tártiplengen", "Top 3, ranked by intensity", "Eng kuchli 3 ta, kuchi bo‘yicha tartiblangan", "Топ-3 по силе интереса"),
  L("1) Embedded sistemalar 2) Kompyuter arxitekturası 3) Robot basqarıwı", "1) Embedded systems 2) Computer architecture 3) Robotics control", "1) Embedded tizimlar 2) Kompyuter arxitekturasi 3) Robot boshqaruvi", "1) Встроенные системы 2) Архитектура компьютера 3) Управление роботами")),
 (L("Tiykarǵı joybar", "Flagship project", "Asosiy loyiha", "Флагманский проект"),
  L("Bir joybar; qáteler jazbası saqlanadı", "One project; keep the failure record", "Bitta loyiha; xatolar yozuvi saqlanadi", "Один проект; журнал неудач сохраняется"),
  L("FPGA/STM32 daǵı kishi sistema: buyrıqlar jıyındısınan drayver hám qosımshaǵa shekem", "A small FPGA/STM32 system: from instruction set to driver to application", "FPGA/STM32 dagi kichik tizim: buyruqlar to‘plamidan drayver va ilovagacha", "Небольшая система на FPGA/STM32: от набора команд до драйвера и приложения")),
 (L("Oylaw ádeti", "Thinking habit", "Fikrlash odati", "Стиль мышления"),
  L("Intuitiv / Izlewge tiykarlanǵan / Modellestiriw", "Intuitive / Search-driven / Modelling", "Intuitiv / Izlanishga asoslangan / Modellashtirish", "Интуитивный / Поисковый / Моделирующий"),
  L("Modellestiriw", "Modelling", "Modellashtirish", "Моделирующий")),
]
FORM = [
 ("Subject area of interest", L("Tiykarǵı qızıǵıwshılıq tarawı", "Main subject area", "Asosiy qiziqish sohasi", "Основная область интереса"), L("Kompyuter ilimleri", "Computer Science", "Kompyuter fanlari", "Computer Science")),
 ("Programme of interest", L("Anıq baǵdarlama", "The exact programme", "Aniq dastur", "Конкретная программа"), L("Profildegi 1-noqatqa sáykes baǵdarlama", "The programme that matches anchor no. 1", "Profildagi 1-nuqtaga mos dastur", "Программа, совпадающая с точкой интереса №1")),
 ("Additional subject area of Interest", L("Qosımsha taraw", "Additional area", "Qo‘shimcha soha", "Дополнительная область"), L("Elektronika hám elektr injenerligi (EEE)", "Electronic & Electrical Engineering (EEE)", "Elektronika va elektr muhandisligi (EEE)", "Электроника и электротехника (EEE)")),
]
SPRINT, INS, SAFE = (L("Sprint (maqset)", "Sprint / goal", "Sprint (maqsad)", "Спринт / цель"), L("Qáwipsizlik", "Insurance", "Zaxira", "Страховка"), L("Kepillengen", "Safety", "Kafolatli", "Надёжный"))
PLAN = [  # tier, colour, uni, condition, test
 (SPRINT, UK, L("Kembridj, Kompyuter ilimleri — <b>yamasa</b> — Oksford, Kompyuter ilimleri", "Cambridge Computer Science — <b>or</b> — Oxford Computer Science", "Kembrij, Kompyuter fanlari — <b>yoki</b> — Oksford, Kompyuter fanlari", "Кембридж, Computer Science — <b>или</b> — Оксфорд, Computer Science"),
  L("Kembridj: A*A*A (Matematika/FM da A*; FM — bar bolsa májbúriy). Oksford: A*AA (Matematika + FM, bar bolsa)", "Cambridge: A*A*A (A* in Maths/FM; FM required if offered). Oxford: A*AA (Maths + FM where available)", "Kembrij: A*A*A (Matematika/FM da A*; FM — bo‘lsa majburiy). Oksford: A*AA (Matematika + FM, bo‘lsa)", "Кембридж: A*A*A (A* по Maths/FM; FM обязательна, если есть). Оксфорд: A*AA (Maths + FM, если есть)"),
  L("TMUA + texnikalıq sáwbetler (Oksford: TMUA tek oktyabrde, sáwbet dekabrde)", "TMUA + technical interviews (Oxford: TMUA in October only, interview in December)", "TMUA + texnik suhbatlar (Oksford: TMUA faqat oktyabrda, suhbat dekabrda)", "TMUA + технические интервью (Оксфорд: TMUA только в октябре, интервью в декабре)")),
 (SPRINT, UK, L("Imperial College, Computing", "Imperial College, Computing", "Imperial College, Computing", "Imperial College, Computing"),
  L("A*A*A yamasa A*AAA, Matematikadan A*; FM artıqmashlıqqa iye", "A*A*A or A*AAA, A* in Maths; FM preferred", "A*A*A yoki A*AAA, Matematikadan A*; FM afzal", "A*A*A или A*AAA, A* по математике; FM предпочтительна"),
  L("TMUA", "TMUA", "TMUA", "TMUA")),
 (INS, "#d9822b", L("UCL, Elektronika hám elektr injenerligi (EEE)", "UCL, Electronic & Electrical Engineering (EEE)", "UCL, Elektronika va elektr muhandisligi (EEE)", "UCL, электроника и электротехника (EEE)"),
  L("A*AA, Matematikadan A* (Matematika + Fizika yamasa FM)", "A*AA, A* in Maths (Maths + Physics or FM)", "A*AA, Matematikadan A* (Matematika + Fizika yoki FM)", "A*AA, A* по математике (Maths + Physics или FM)"),
  L("ESAT: Matematika 1 + qálegen ekewi", "ESAT: Maths 1 + any two modules", "ESAT: Matematika 1 + istalgan ikkitasi", "ESAT: Maths 1 + любые два модуля")),
 (SAFE, "#1f9a7a", L("Edinburg / Manchester (+ Oksbridjden bosaǵan orın ushın taǵı bir universitet)", "Edinburgh / Manchester (+ one more university for the place freed by Oxbridge)", "Edinburg / Manchester (+ Oksbrijdan bo‘shagan o‘rin uchun yana bir universitet)", "Эдинбург / Манчестер (+ ещё один вуз на место, освободившееся от Оксбриджа)"),
  L("Usınıslar tómenirek (slaydta AAA–AAB) — kurs betinen tekseriń", "Lower offers (AAA–AAB on the slide) — check the course page", "Takliflar pastroq (slaydda AAA–AAB) — kurs sahifasidan tekshiring", "Предложения ниже (на слайде AAA–AAB) — проверьте страницу программы"),
  L("Ádette test joq", "Usually no admissions test", "Odatda test yo‘q", "Обычно без теста")),
]
SUBJ = [
 (L("Matematika", "Mathematics", "Matematika", "Математика"), L("Májbúriy · maqset A*", "Required · target A*", "Majburiy · maqsad A*", "Обязательно · цель A*"), "#2f6fd6",
  L("Kembridj CS — Matematika (bar bolsa FM). Oksford CS — Matematika + FM. Imperial Computing — Matematikadan A*. UCL EEE — Matematikadan A*.", "Cambridge CS — Maths (and FM if offered). Oxford CS — Maths + FM. Imperial Computing — A* in Maths. UCL EEE — A* in Maths.", "Kembrij CS — Matematika (bo‘lsa FM). Oksford CS — Matematika + FM. Imperial Computing — Matematikadan A*. UCL EEE — Matematikadan A*.", "Кембридж CS — Maths (и FM, если есть). Оксфорд CS — Maths + FM. Imperial Computing — A* по Maths. UCL EEE — A* по Maths.")),
 (L("Further Mathematics (FM)", "Further Mathematics (FM)", "Further Mathematics (FM)", "Further Mathematics (FM)"), L("Mektepte bar bolsa májbúriy · maqset A*", "Required if offered · target A*", "Maktabda bo‘lsa majburiy · maqsad A*", "Обязательно, если есть · цель A*"), "#4f46e5",
  L("Kembridj: «bar bolsa, AS yamasa A-Level dárejesinde alınıwı shárt». Oksford: bar bolsa kútiledi. Imperial Computing: artıqmashlıqqa iye.", "Cambridge: “if offered, must be taken to AS or A-Level”. Oxford: expected where available. Imperial Computing: preferred.", "Kembrij: «bo‘lsa, AS yoki A-Level darajasida olinishi shart». Oksford: bo‘lsa kutiladi. Imperial Computing: afzal.", "Кембридж: «если есть, обязательно на уровне AS или A-Level». Оксфорд: ожидается, если есть. Imperial Computing: предпочтительна.")),
 (L("Fizika", "Physics", "Fizika", "Физика"), L("Kúshli usınıladı · A*/A", "Strongly advised · A*/A", "Kuchli tavsiya · A*/A", "Настоятельно рекомендуется · A*/A"), "#d9822b",
  L("Imperial EEE — Matematika + Fizika talap etedi; UCL EEE — Matematika + Fizika yamasa FM. Taza CS ushın májbúriy emes, biraq Injenerlik jolın ashıq saqlaydı.", "Imperial EEE requires Maths + Physics; UCL EEE Maths + Physics or FM. Not compulsory for pure CS, but keeps the Engineering route open.", "Imperial EEE — Matematika + Fizika talab qiladi; UCL EEE — Matematika + Fizika yoki FM. Sof CS uchun majburiy emas, lekin Muhandislik yo‘lini ochiq saqlaydi.", "Imperial EEE требует Maths + Physics; UCL EEE — Maths + Physics или FM. Для чистого CS не обязательна, но держит открытым инженерный путь.")),
 (L("4-pán (ıqtıyarlı)", "4th subject (optional)", "4-fan (ixtiyoriy)", "4-й предмет (по желанию)"), L("Kompyuter ilimleri yamasa Ximiya", "Computer Science or Chemistry", "Kompyuter fanlari yoki Kimyo", "Computer Science или химия"), "#1f9a7a",
  L("Kembridj kúshli arzalar ushın Kompyuter ilimlerin paydalı dep esaplaydı; Imperial Computing onı usınılatuǵın pán sıpatında qabıl etedi.", "Cambridge lists Computer Science as helpful for strong applications; Imperial Computing accepts it as a recommended subject.", "Kembrij kuchli arizalar uchun Kompyuter fanlarini foydali deb hisoblaydi; Imperial Computing uni tavsiya etilgan fan sifatida qabul qiladi.", "Кембридж считает Computer Science полезным для сильных заявок; Imperial Computing принимает его как рекомендованный предмет.")),
]
TESTS = [
 ("TMUA", "#4f46e5", L("Kembridj CS, Oksford CS, Imperial Computing", "Cambridge CS, Oxford CS, Imperial Computing", "Kembrij CS, Oksford CS, Imperial Computing", "Кембридж CS, Оксфорд CS, Imperial Computing"),
  L("Eki qaǵaz, hár biri 75 minut, 20 soraw: 1-qaǵaz — matematikanı qollanıw, 2-qaǵaz — matematikalıq oylaw.", "Two papers, 75 minutes and 20 questions each: Paper 1 — applying maths, Paper 2 — mathematical reasoning.", "Ikki qog‘oz, har biri 75 daqiqa, 20 savol: 1-qog‘oz — matematikani qo‘llash, 2-qog‘oz — matematik fikrlash.", "Две части по 75 минут и 20 вопросов: Paper 1 — применение математики, Paper 2 — математическое рассуждение.")),
 ("ESAT", "#d9822b", L("UCL EEE, Imperial EEE (+ basqa injenerlik kursları)", "UCL EEE, Imperial EEE (+ other engineering courses)", "UCL EEE, Imperial EEE (+ boshqa muhandislik kurslari)", "UCL EEE, Imperial EEE (+ другие инженерные программы)"),
  L("Hár modul 40 minut, Matematika 1 — hámmege májbúriy. UCL EEE: Matematika 1 + qálegen ekewi; Imperial EEE: Matematika 1 + Fizika + Matematika 2. «Matematika 2 + Fizika» tańlansa, eki universitetke de bir jıyındı jaraydı.", "40-minute modules; Maths 1 is compulsory for everyone. UCL EEE: Maths 1 + any two; Imperial EEE: Maths 1 + Physics + Maths 2. Choosing “Maths 2 + Physics” gives one set that works for both.", "Har bir modul 40 daqiqa, Matematika 1 — hammaga majburiy. UCL EEE: Matematika 1 + istalgan ikkitasi; Imperial EEE: Matematika 1 + Fizika + Matematika 2. «Matematika 2 + Fizika» tanlansa, ikkala universitetga ham bitta to‘plam yaraydi.", "Модули по 40 минут, Maths 1 обязателен для всех. UCL EEE: Maths 1 + любые два; Imperial EEE: Maths 1 + Physics + Maths 2. Выбор «Maths 2 + Physics» даёт один набор для обоих вузов.")),
]
PREP = [
 (L("AS báhári", "AS spring", "AS bahori", "Весна AS"), L("Matematikalıq oylaw tiykarları (logika, dálillew, qarsı mısallar); mektepte FM parallel dawam etedi.", "Mathematical-thinking foundations (logic, proof, counterexamples); in-school FM continues in parallel.", "Matematik fikrlash asoslari (mantiq, isbotlash, qarshi misollar); maktabda FM parallel davom etadi.", "Основы математического мышления (логика, доказательство, контрпримеры); FM в школе идёт параллельно.")),
 (L("AS jazı", "AS summer", "AS yozi", "Лето AS"), L("Rásmiy TMUA hám ESAT úlgileri boyınsha bir diagnostikalıq tur.", "One diagnostic round each of official TMUA and ESAT sample papers.", "Rasmiy TMUA va ESAT namunalari bo‘yicha bitta diagnostik tur.", "Один диагностический раунд по официальным образцам TMUA и ESAT.")),
 (L("A2 iyun–sentyabr", "A2 Jun–Sep", "A2 iyun–sentyabr", "A2 июнь–сентябрь"), L("Sistemalı jumıs: TMUA 1/2-qaǵazları boyınsha 10+ toplam; ESAT ótken jıllardaǵı variantlar.", "Systematic practice: 10+ sets each of TMUA Paper 1/2; ESAT past papers.", "Tizimli ish: TMUA 1/2-qog‘ozlari bo‘yicha 10+ to‘plam; ESAT o‘tgan yillardagi variantlar.", "Системная практика: 10+ наборов TMUA Paper 1/2; прошлые варианты ESAT.")),
 (L("A2 oktyabr", "A2 October", "A2 oktyabr", "A2 октябрь"), L("TMUA oktyabr sessiyası (Oksford/Kembridj ushın shárt) + ESAT oktyabr sessiyası (Injenerlik jolı saqlansa).", "TMUA October sitting (needed for Oxford/Cambridge) + ESAT October sitting (if the Engineering options are kept).", "TMUA oktyabr sessiyasi (Oksford/Kembrij uchun shart) + ESAT oktyabr sessiyasi (Muhandislik yo‘li saqlansa).", "TMUA в октябре (нужно для Оксфорда/Кембриджа) + ESAT в октябре (если инженерные варианты сохраняются).")),
 (L("A2 noyabr–dekabr", "A2 Nov–Dec", "A2 noyabr–dekabr", "A2 ноябрь–декабрь"), L("Oksford/Kembridj sáwbetine tayarlıq: A-Level matematika/fizika/diskret matematika menen tiykarǵı principlerden másele sheshiw; A-Level den tıs material soralmaydı.", "Oxford/Cambridge interview prep: first-principles problem solving with A-Level maths/physics/discrete maths; nothing beyond the A-Level syllabus.", "Oksford/Kembrij suhbatiga tayyorgarlik: A-Level matematika/fizika/diskret matematika bilan asosiy prinsiplardan masala yechish; A-Level’dan tashqari material so‘ralmaydi.", "Подготовка к интервью Оксфорда/Кембриджа: решение задач «с нуля» на A-Level математике/физике/дискретной математике; ничего сверх программы A-Level.")),
]
TIMELINE = [  # season, label, text
 (L("AS báhári", "AS spring", "AS bahori", "Весна AS"), L("HÁZIR", "NOW", "HOZIR", "СЕЙЧАС"),
  L("Pán tańlawı bekitiledi hám qol qoyıladı (Matematika + FM + Fizika [+ CS]); birinshi IELTS; joybar baslanadı; ata-analar menen 2-ushırasıw: «A-Level matematikadan A jetkiliksiz — Oksford CS Matematika menen FM nen A* hám A kútedi».", "Subject choice locked and signed (Maths + FM + Physics [+ CS]); first IELTS; the project starts; Parent meeting #2: “an A in A-Level Maths is not enough — Oxford CS wants A* and A across Maths and FM”.", "Fan tanlovi qulflanadi va imzolanadi (Matematika + FM + Fizika [+ CS]); birinchi IELTS; loyiha boshlanadi; ota-onalar bilan 2-uchrashuv: «A-Level matematikadan A yetarli emas — Oksford CS Matematika va FM’dan A* va A kutadi».", "Выбор предметов зафиксирован и подписан (Maths + FM + Physics [+ CS]); первый IELTS; старт проекта; встреча с родителями №2: «A по A-Level Maths недостаточно — Оксфорду CS нужны A* и A по Maths и FM».")),
 (L("AS jazı", "AS summer", "AS yozi", "Лето AS"), L("AS EMTIXANLARI", "AS EXAMS", "AS IMTIHONLARI", "ЭКЗАМЕНЫ AS"),
  L("AS emtixanları (Matematika/Fizika, FM mektep kalendarı boyınsha); TMUA/ESAT diagnostikası; jazǵı apparat joybarı.", "AS exams (Maths/Physics, FM per school calendar); TMUA/ESAT diagnostics; summer hardware project.", "AS imtihonlari (Matematika/Fizika, FM maktab kalendari bo‘yicha); TMUA/ESAT diagnostikasi; yozgi apparat loyihasi.", "Экзамены AS (Maths/Physics, FM по школьному календарю); диагностика TMUA/ESAT; летний проект с железом.")),
 (L("AS gúzi", "AS autumn", "AS kuzi", "Осень AS"), L("AS NÁTIYJELERINEN KEYIN", "AFTER AS RESULTS", "AS NATIJALARIDAN KEYIN", "ПОСЛЕ РЕЗУЛЬТАТОВ AS"),
  L("AS nátiyjeleri → sheshimler; boljawlı baha processiniń 1-mashqı; School Profile tayın; UCAS akkauntı ashıladı; USACO/FRC baslanadı.", "AS results → decisions; predicted-grade process drill v1; School Profile finalised; UCAS account created; USACO/FRC start.", "AS natijalari → qarorlar; bashoratli baho jarayonining 1-mashqi; School Profile tayyor; UCAS akkaunti ochiladi; USACO/FRC boshlanadi.", "Результаты AS → решения; первая отработка процесса прогнозных оценок; School Profile готов; создан аккаунт UCAS; старт USACO/FRC.")),
 (L("AS qısı", "AS winter", "AS qishi", "Зима AS"), L("QÁWIP TALQÍLAWÍ №1", "RISK REVIEW #1", "XAVF TAHLILI №1", "РАЗБОР РИСКОВ №1"),
  L("«Bir oqıwshı — bir bet» 3-versiyası; qáwip talqılawı: AS balları A* maqsetin qollay ma? FM haqıyqatında oqıtıla ma?", "One-student one-pager v3; Risk Review #1: do the AS scores support the A* target? Is FM actually offered?", "«Bir o‘quvchi — bir sahifa» 3-versiyasi; xavf tahlili: AS ballari A* maqsadini qo‘llaydimi? FM haqiqatan o‘qitiladimi?", "«Один ученик — одна страница» v3; разбор рисков: поддерживают ли баллы AS цель A*? Есть ли FM на самом деле?")),
 (L("A2 báhári", "A2 spring", "A2 bahori", "Весна A2"), L("BOLJAWLÍ BAHALAR", "PREDICTED GRADES", "BASHORATLI BAHOLAR", "ПРОГНОЗНЫЕ ОЦЕНКИ"),
  L("Boljawlı bahalar beriledi (Matematika A*, FM A*, Fizika A*, eki qol menen); IELTS qayta; usınıs xatlarınıń birinshi jobası (Kontekst → Dálil → Keleshek).", "Predicted grades issued (Maths A*, FM A*, Physics A*, double-signed); IELTS retake; first draft of referees' letters (Context → Evidence → Forward look).", "Bashoratli baholar beriladi (Matematika A*, FM A*, Fizika A*, ikki imzo bilan); IELTS qayta; tavsiya xatlarining birinchi loyihasi (Kontekst → Dalil → Kelajak).", "Выданы прогнозные оценки (Maths A*, FM A*, Physics A*, двойная подпись); пересдача IELTS; первый черновик рекомендаций (Контекст → Факты → Перспектива).")),
 (L("A2 jazı", "A2 summer", "A2 yozi", "Лето A2"), L("MOTIVACIYA XATÍ HÁM TESTLER", "PERSONAL STATEMENT & TESTS", "MOTIVATSION XAT VA TESTLAR", "PERSONAL STATEMENT И ТЕСТЫ"),
  L("UCAS motivaciya xatı tayın (apparat–baǵdarlama tariyxı); TMUA/ESAT sistemalı tayarlıǵı; Oksford yamasa Kembridj kolledji tańlanadı.", "UCAS personal statement finalised (hardware–software story); TMUA/ESAT prep; Oxford or Cambridge college chosen.", "UCAS motivatsion xati tayyor (apparat–dastur hikoyasi); TMUA/ESAT tizimli tayyorgarligi; Oksford yoki Kembrij kolleji tanlanadi.", "UCAS personal statement готов (история «железо–софт»); системная подготовка к TMUA/ESAT; выбран колледж Оксфорда или Кембриджа.")),
 (L("A2 gúzi", "A2 autumn", "A2 kuzi", "Осень A2"), L("JIBERIW HÁM SÁWBET", "SUBMIT & INTERVIEW", "YUBORISH VA SUHBAT", "ПОДАЧА И ИНТЕРВЬЮ"),
  L("UCAS sentyabrde ashıladı; Oksford/Kembridj múddeti — 15-oktyabr, 18:00 (Ullı Britaniya waqtı); TMUA + ESAT oktyabrde; noyabr–dekabr texnikalıq sáwbetler; Firm + Insurance sheshimi.", "UCAS opens in September; Oxford/Cambridge deadline 15 October, 18:00 UK time; TMUA + ESAT in October; Nov–Dec technical interviews; Firm + Insurance decision.", "UCAS sentyabrda ochiladi; Oksford/Kembrij muddati — 15-oktyabr, 18:00 (Buyuk Britaniya vaqti); TMUA + ESAT oktyabrda; noyabr–dekabr texnik suhbatlar; Firm + Insurance qarori.", "UCAS открывается в сентябре; срок для Оксфорда/Кембриджа — 15 октября, 18:00 по Великобритании; TMUA + ESAT в октябре; ноябрь–декабрь — технические интервью; решение Firm + Insurance.")),
 (L("A2 qısı", "A2 winter", "A2 qishi", "Зима A2"), L("QÁWIP TALQÍLAWÍ №2", "RISK REVIEW #2", "XAVF TAHLILI №2", "РАЗБОР РИСКОВ №2"),
  L("Qáwip talqılawı №2; usınıslar kestesi jańalanadı.", "Risk Review #2; offer tracker updated.", "Xavf tahlili №2; takliflar jadvali yangilanadi.", "Разбор рисков №2; обновлён трекер предложений.")),
]
NARR = [
 (L("AS báhári", "AS spring", "AS bahori", "Весна AS"), L("Bir baǵdar tańlaw", "Pick a sub-direction", "Bitta yo‘nalish tanlash", "Выбрать поднаправление"),
  L("Embedded sistemalar / kompyuter arxitekturası / robot basqarıwı; UCL báhárgi lagerine qatnasıw.", "Embedded systems / computer architecture / robotics control; attended a UCL spring camp.", "Embedded tizimlar / kompyuter arxitekturasi / robot boshqaruvi; UCL bahorgi lageriga qatnashish.", "Встроенные системы / архитектура компьютера / управление роботами; весенний лагерь UCL.")),
 (L("AS jazı", "AS summer", "AS yozi", "Лето AS"), L("Kishi sistema jasaw", "Build a small system", "Kichik tizim yaratish", "Собрать небольшую систему"),
  L("4–6 hápte: FPGA yamasa STM32 de buyrıqlar jıyındısınan drayverge hám qosımshaǵa shekem (mısalı, soft-core CPU + datchik + kompyuterde vizualizaciya); qáteler hám iteraciyalar jazıladı.", "4–6 weeks: from instruction set to driver to application on FPGA or STM32 (e.g. soft-core CPU + sensor + PC visualisation); log failures and iterations.", "4–6 hafta: FPGA yoki STM32 da buyruqlar to‘plamidan drayver va ilovagacha (masalan, soft-core CPU + datchik + kompyuterda vizualizatsiya); xatolar va iteratsiyalar yoziladi.", "4–6 недель: от набора команд до драйвера и приложения на FPGA или STM32 (например, soft-core CPU + датчик + визуализация на ПК); неудачи и итерации записываются.")),
 (L("AS gúzi – A2 báhári", "AS autumn – A2 spring", "AS kuzi – A2 bahori", "Осень AS – весна A2"), L("Tájiriybeni bayıtıw", "Add depth", "Tajribani boyitish", "Добавить глубину"),
  L("USACO / BPhO / robototexnika klubı / FRC — eń kóbi ekewi, anıq texnikalıq roli menen.", "At most two of USACO / BPhO / robotics club / FRC, each with a defined technical role.", "USACO / BPhO / robototexnika klubi / FRC — ko‘pi bilan ikkitasi, aniq texnik roli bilan.", "Не больше двух из USACO / BPhO / робототехника / FRC, у каждого — чёткая техническая роль.")),
 (L("A2 jazı", "A2 summer", "A2 yozi", "Лето A2"), L("Hújjetke aylandırıw", "Turn it into the application", "Hujjatga aylantirish", "Превратить в заявку"),
  L("Joybar motivaciya xatınıń «omırtqasına» aylanadı (tómendegi sızba).", "The project becomes the spine of the personal statement (diagram below).", "Loyiha motivatsion xatning «umurtqasi»ga aylanadi (quyidagi sxema).", "Проект становится «хребтом» personal statement (схема ниже).")),
]
SPINE = [L("Másele", "Problem", "Muammo", "Задача"), L("Apparat sheklewleri", "Hardware constraints", "Apparat cheklovlari", "Ограничения железа"), L("Baǵdarlamadaǵı kelisim", "Software compromise", "Dasturdagi murosa", "Компромисс в софте"),
         L("Qayta joybarlaw", "Redesign", "Qayta loyihalash", "Переделка"), L("Nátiyje", "Result", "Natija", "Результат")]
CARDS5 = [
 L("Pán tańlawı bekitildi hám qol qoyıldı (Matematika + FM + Fizika [+ CS]).", "Subject choice locked and signed (Maths + FM + Physics [+ CS]).", "Fan tanlovi qulflandi va imzolandi (Matematika + FM + Fizika [+ CS]).", "Выбор предметов зафиксирован и подписан (Maths + FM + Physics [+ CS])."),
 L("Boljawlı bahalar A*A*A jazbası (eki qol; FM sırtta oqılsa, ol da jazıladı).", "Predicted grades A*A*A record (double-signed; incl. whether FM is taken externally).", "Bashoratli baholar A*A*A yozuvi (ikki imzo; FM tashqarida o‘qilsa, u ham yoziladi).", "Запись прогнозных оценок A*A*A (двойная подпись; в т. ч. сдаётся ли FM экстерном)."),
 L("School Profile — bir bet (emtixan bordı, salmaqlar, FM bar-joqlıǵı).", "School Profile one-pager (exam board, weighting, FM availability).", "School Profile — bir sahifa (imtihon kengashi, vaznlar, FM bor-yo‘qligi).", "School Profile на одну страницу (экзаменационная комиссия, веса, наличие FM)."),
 L("UCAS 5 tańlaw + Firm/Insurance kestesi (CS hám EEE eki jolı).", "UCAS five choices + Firm/Insurance tracker (CS and EEE twin track).", "UCAS 5 tanlov + Firm/Insurance jadvali (CS va EEE ikki yo‘li).", "Пять вариантов UCAS + трекер Firm/Insurance (двойной трек CS и EEE)."),
 L("Ata-analar menen úsh sáwbet jazbası.", "Three parent-communication records.", "Ota-onalar bilan uchta suhbat yozuvi.", "Три записи общения с родителями."),
]
UZ = [  # title, text
 (L("11 jıl hám A-Level", "11 years and A-Levels", "11 yil va A-Level", "11 лет и A-Level"),
  L("Bul universitetler bizdiń 11 jıllıq attestattı tikkeley qabıllaw ushın jetkiliksiz dep esaplaydı: A-Level, IB yamasa basqa tán alınǵan kvalifikaciya kerek. Kóp G5 kursları Foundation jılın A-Level ornına qabıl etpeydi — hár kurstıń «international qualifications» betin tekseriń.",
    "These universities usually do not accept our 11-year certificate for direct entry: they ask for A-Levels, the IB or another recognised qualification. Most G5 courses do not accept a foundation year instead of A-Levels — check each course's “international qualifications” page.",
    "Bu universitetlar odatda 11 yillik attestatimizni to‘g‘ridan-to‘g‘ri qabul uchun yetarli deb hisoblamaydi: A-Level, IB yoki boshqa tan olingan malaka kerak. Ko‘p G5 kurslari Foundation yilini A-Level o‘rniga qabul qilmaydi — har bir kursning «international qualifications» sahifasini tekshiring.",
    "Эти вузы обычно не принимают наш 11-летний аттестат для прямого поступления: нужны A-Level, IB или другая признанная квалификация. Большинство программ G5 не принимает foundation вместо A-Level — проверяйте страницу «international qualifications» каждой программы.")),
 (L("Kalendardı keyin jıljıtıw", "Shift the calendar", "Kalendarni siljitish", "Сдвиг календаря"),
  L("A-Level ádette eki jıl (AS + A2). Bizde bul 10–11-klasslarǵa yamasa 11-klasstan keyingi jılǵa sáykes keledi. Sonlıqtan SOP 9-klassta baslanadı: pánler hám A-Level ótetuǵın orın 9-klasstıń aqırına shekem anıqlanıwı kerek.",
    "A-Levels usually take two years (AS + A2). For us that means Grades 10–11 or a year after Grade 11. So the SOP starts in Grade 9: the subjects and where the A-Levels will be taken must be settled by the end of Grade 9.",
    "A-Level odatda ikki yil (AS + A2). Bizda bu 10–11-sinflarga yoki 11-sinfdan keyingi yilga to‘g‘ri keladi. Shuning uchun SOP 9-sinfda boshlanadi: fanlar va A-Level qayerda topshirilishi 9-sinf oxirigacha aniqlanishi kerak.",
    "A-Level обычно длится два года (AS + A2). У нас это 10–11 классы или год после 11 класса. Поэтому SOP начинается в 9 классе: предметы и место сдачи A-Level должны быть определены к концу 9 класса.")),
 (L("Further Maths ózinshe", "Further Maths on your own", "Further Maths mustaqil", "Further Maths самостоятельно"),
  L("FM bizde derlik oqıtılmaydı. Kembridj: FM ni A-Level de alıw múmkin bolmasa, AS dárejesinde alıń. Oqıwshı onı sırttan (private candidate) tapsırıwı múmkin — onda bul School Profile da hám 2-kartada jazıladı.",
    "FM is hardly taught here. Cambridge: if you cannot take FM to A-Level, take it to AS. A pupil can sit it as a private candidate — then it is written in the School Profile and on card 2.",
    "FM bizda deyarli o‘qitilmaydi. Kembrij: FM’ni A-Level’da olish imkoni bo‘lmasa, AS darajasida oling. O‘quvchi uni tashqaridan (private candidate) topshirishi mumkin — unda bu School Profile’da va 2-kartada yoziladi.",
    "FM у нас почти не преподают. Кембридж: если нельзя взять FM на уровне A-Level, возьмите AS. Ученик может сдать её экстерном (private candidate) — тогда это записывается в School Profile и на карточке 2.")),
 (L("Testler hám oraylar", "Tests and centres", "Testlar va markazlar", "Тесты и центры"),
  L("TMUA hám ESAT Pearson VUE oraylarında tapsırıladı. Eń jaqın oraydı hám jol shıǵınların 10-klassta-aq anıqlań; rásmiy úlgi variantlar esat-tmua.ac.uk saytında biypul.",
    "TMUA and ESAT are taken at Pearson VUE centres. Find the nearest centre and the travel cost already in Grade 10; official practice papers are free at esat-tmua.ac.uk.",
    "TMUA va ESAT Pearson VUE markazlarida topshiriladi. Eng yaqin markazni va yo‘l xarajatlarini 10-sinfdayoq aniqlang; rasmiy namuna variantlar esat-tmua.ac.uk saytida bepul.",
    "TMUA и ESAT сдаются в центрах Pearson VUE. Найдите ближайший центр и стоимость поездки уже в 10 классе; официальные тренировочные варианты бесплатны на esat-tmua.ac.uk.")),
 (L("Qarjı — SOP bólegi", "Money is part of the SOP", "Moliya — SOP qismi", "Деньги — часть SOP"),
  L("Shet el studentleri ushın oqıw tólewi joqarı, G5 te bakalavrlarǵa grantlar siyrek. Semya menen qarjı haqqındaǵı sáwbet — «ata-analar menen úsh jazba» kartasınıń birinshisi bolıwı kerek.",
    "International fees are high and G5 scholarships for undergraduates are rare. The money conversation with the family should be the first of the three parent records.",
    "Xorijiy talabalar uchun o‘qish to‘lovi yuqori, G5 da bakalavrlarga grantlar kam. Oila bilan moliya haqidagi suhbat — «ota-onalar bilan uchta yozuv» kartasining birinchisi bo‘lishi kerak.",
    "Обучение для иностранцев дорогое, гранты G5 для бакалавров редки. Разговор о деньгах с семьёй должен стать первой из трёх записей общения с родителями.")),
 (L("Biypul resurslar menen joybar", "A project with free resources", "Bepul resurslar bilan loyiha", "Проект на бесплатных ресурсах"),
  L("FPGA bolmasa da boladı: mektebimizdiń STEM laboratoriyası, Arduino/STM32 plataları, olimpiadalar hám qáteler jazbası — sol logika: másele → sheklew → kelisim → qayta joybarlaw → nátiyje.",
    "No FPGA needed: our school STEM lab, Arduino/STM32 boards, olympiads and a failure log follow the same logic: problem → constraint → compromise → redesign → result.",
    "FPGA bo‘lmasa ham bo‘ladi: maktabimizning STEM laboratoriyasi, Arduino/STM32 platalari, olimpiadalar va xatolar yozuvi — o‘sha mantiq: muammo → cheklov → murosa → qayta loyihalash → natija.",
    "FPGA не обязательна: школьная STEM-лаборатория, платы Arduino/STM32, олимпиады и журнал неудач работают по той же логике: задача → ограничение → компромисс → переделка → результат.")),
]
DISC = [
 (L("Bul SOP tegi sistemalı elementler qaysılar?", "What are the systematic elements in this SOP?", "Bu SOP’dagi tizimli elementlar qaysilar?", "Какие элементы этого SOP системные?"),
  L("Kalendar hám qabıllaw talapları: olar hár bir oqıwshı ushın birdey dúzilgen (pánler, testler, múddetler, eki qol, qáwip talqılawları).", "The timeline and the admission requirements: they have the same structure for every student (subjects, tests, deadlines, double sign-off, risk reviews).", "Kalendar va qabul talablari: ular har bir o‘quvchi uchun bir xil tuzilgan (fanlar, testlar, muddatlar, ikki imzo, xavf tahlillari).", "Календарь и требования к поступлению: они устроены одинаково для каждого ученика (предметы, тесты, сроки, двойная подпись, разборы рисков).")),
 (L("Bul keystegi «jeke» bólim ne?", "What is personal in this case?", "Bu keysdagi «shaxsiy» qism nima?", "Что в этом кейсе индивидуально?"),
  L("Maqset universitetler, tańlanǵan qánigelikler hám oqıwshı kórsetken akademiyalıq qızıǵıwshılıqlar (apparat–baǵdarlama joybarı).", "The target universities, the chosen fields of study and the academic interests the student has shown (the hardware–software project).", "Maqsad universitetlar, tanlangan mutaxassisliklar va o‘quvchi ko‘rsatgan akademik qiziqishlar (apparat–dastur loyihasi).", "Целевые вузы, выбранные направления и показанные учеником академические интересы (проект «железо–софт»).")),
 (L("Slayddaǵı arza rejesinde qanday qáte bar?", "What is wrong with the application plan on the slide?", "Slayddagi ariza rejasida qanday xato bor?", "Что не так с планом заявок на слайде?"),
  L("Onda Oksford ta, Kembridj de bar. UCAS bir jılda tek birewine arza beriwge ruxsat beredi. Birin saylap, bosaǵan orındı basqa universitetke beriw kerek.", "It lists both Oxford and Cambridge. UCAS allows only one of them in the same year. Pick one and give the freed choice to another university.", "Unda Oksford ham, Kembrij ham bor. UCAS bir yilda faqat bittasiga ariza berishga ruxsat beradi. Bittasini tanlab, bo‘shagan o‘rinni boshqa universitetga berish kerak.", "В нём есть и Оксфорд, и Кембридж. UCAS разрешает только один из них в одном году. Нужно выбрать один, а освободившийся вариант отдать другому вузу.")),
 (L("Nege ESAT ta saqlanadı, eger maqset Kompyuter ilimleri bolsa?", "Why keep the ESAT if the target is Computer Science?", "Nega ESAT ham saqlanadi, agar maqsad Kompyuter fanlari bo‘lsa?", "Зачем сохранять ESAT, если цель — Computer Science?"),
  L("Ol EEE qáwipsizlik jolın (UCL, Imperial EEE) ashıq saqlaydı. «Matematika 2» modulı TMUA menen bir baǵdarlamaǵa tiykarlanǵanı ushın qosımsha tayarlıq kóp emes.", "It keeps the EEE insurance route open (UCL, Imperial EEE). Its Maths 2 module shares the specification with TMUA, so the extra preparation is small.", "U EEE zaxira yo‘lini (UCL, Imperial EEE) ochiq saqlaydi. «Matematika 2» moduli TMUA bilan bitta dasturga asoslangani uchun qo‘shimcha tayyorgarlik ko‘p emas.", "Он держит открытым страховочный путь EEE (UCL, Imperial EEE). Модуль Maths 2 опирается на ту же программу, что и TMUA, поэтому дополнительной подготовки немного.")),
]
GLOSS = [
 ("G5", L("Ullı Britaniyanıń bes jetekshi universitetiniń ulıwma atı: Oksford, Kembridj, Imperial, UCL, LSE.", "An informal name for five leading UK universities: Oxford, Cambridge, Imperial, UCL, LSE.", "Buyuk Britaniyaning beshta yetakchi universitetining umumiy nomi: Oksford, Kembrij, Imperial, UCL, LSE.", "Неофициальное название пяти ведущих вузов Великобритании: Оксфорд, Кембридж, Imperial, UCL, LSE.")),
 ("TMUA", L("Test of Mathematics for University Admission — matematikalıq oylaw testi (2 qaǵaz × 75 minut).", "Test of Mathematics for University Admission — a test of mathematical thinking (2 papers × 75 minutes).", "Test of Mathematics for University Admission — matematik fikrlash testi (2 qog‘oz × 75 daqiqa).", "Test of Mathematics for University Admission — тест математического мышления (2 части × 75 минут).")),
 ("ESAT", L("Engineering and Science Admissions Test — injenerlik hám tábiyiy pánler ushın modullı test (hár modul 40 minut).", "Engineering and Science Admissions Test — a modular test for engineering and science (40 minutes per module).", "Engineering and Science Admissions Test — muhandislik va tabiiy fanlar uchun modulli test (har modul 40 daqiqa).", "Engineering and Science Admissions Test — модульный тест для инженерии и естественных наук (40 минут на модуль).")),
 ("UAT-UK", L("TMUA, ESAT hám TARA testlerin ótkeretuǵın shólkem (Kembridj hám Imperial birlespesi).", "The body that runs the TMUA, ESAT and TARA (a collaboration of Cambridge and Imperial).", "TMUA, ESAT va TARA testlarini o‘tkazadigan tashkilot (Kembrij va Imperial hamkorligi).", "Организация, проводящая TMUA, ESAT и TARA (совместно Кембридж и Imperial).")),
 ("Further Mathematics (FM)", L("A-Level degi qosımsha, tereńirek matematika pánı.", "An extra, deeper A-Level maths subject.", "A-Level’dagi qo‘shimcha, chuqurroq matematika fani.", "Дополнительный, более глубокий предмет по математике в A-Level.")),
 ("AS / A2", L("A-Level diń birinshi hám ekinshi jılı.", "The first and second year of A-Levels.", "A-Level’ning birinchi va ikkinchi yili.", "Первый и второй год A-Level.")),
 ("Personal statement", L("UCAS arzasındaǵı motivaciya teksti; 2026-jılǵı qabıllawdan baslap úsh sorawǵa juwap.", "The motivation text in a UCAS application; since 2026 entry, answers to three questions.", "UCAS arizasidagi motivatsiya matni; 2026-yilgi qabuldan boshlab uchta savolga javob.", "Мотивационный текст в заявке UCAS; с приёма 2026 года — ответы на три вопроса.")),
 ("Super-curricular", L("Mektep baǵdarlamasınan tısqarı, biraq tańlanǵan pánge tikkeley baylanıslı jumıslar (joybarlar, olimpiadalar, kitaplar).", "Activities beyond the syllabus but directly tied to the chosen subject (projects, olympiads, reading).", "Maktab dasturidan tashqari, lekin tanlangan fanga to‘g‘ridan-to‘g‘ri bog‘liq ishlar (loyihalar, olimpiadalar, kitoblar).", "Деятельность за пределами программы, но прямо связанная с выбранным предметом (проекты, олимпиады, чтение).")),
 ("Sprint / Insurance / Safety", L("Arza dárejeleri: arzıw-maqset / qáwipsizlik / kepillengen tańlaw.", "Application tiers: reach / back-up / safe choice.", "Ariza darajalari: orzu-maqsad / zaxira / kafolatli tanlov.", "Уровни заявок: мечта / запасной / надёжный вариант.")),
 ("Twin track", L("Eki parallel jol: bul keyste CS hám EEE.", "Two parallel routes: here CS and EEE.", "Ikki parallel yo‘l: bu keysda CS va EEE.", "Два параллельных пути: здесь CS и EEE.")),
]
LINKS = [("UAT-UK (TMUA / ESAT)", "https://esat-tmua.ac.uk", L("Test sáneleri hám úlgileri", "Test dates and practice papers", "Test sanalari va namunalari", "Даты тестов и образцы")),
         ("Cambridge · Computer Science", "https://www.cst.cam.ac.uk/admissions/undergraduate", L("Kembridj CS qabıllawı", "Cambridge CS admissions", "Kembrij CS qabuli", "Приём Кембриджа CS")),
         ("Oxford · Computer Science", "https://www.cs.ox.ac.uk/admissions/undergraduate/", L("Oksford CS qabıllawı", "Oxford CS admissions", "Oksford CS qabuli", "Приём Оксфорда CS")),
         ("Imperial · Computing", "https://www.imperial.ac.uk/study/courses/undergraduate/computing-beng/", L("Talaplar hám TMUA", "Requirements and TMUA", "Talablar va TMUA", "Требования и TMUA")),
         ("UCL · EEE", "https://www.ucl.ac.uk/engineering/electronic-electrical-engineering/study/undergraduate", L("UCL EEE hám ESAT", "UCL EEE and ESAT", "UCL EEE va ESAT", "UCL EEE и ESAT")),
         ("UCAS", "https://www.ucas.com", L("Arzalar hám múddetler", "Applications and deadlines", "Arizalar va muddatlar", "Заявки и сроки"))]


def page(i, up, href, tg="mr_successor"):
    import course as CRS
    import coursequiz as CQ
    import curricula as CUA
    import news as NW
    esc = _html.escape
    hero = (CRS.course_badge(i, href, NUM)
            + f'<div class="ks-hero k4-hero"><span class="cueb" style="color:{COL};background:color-mix(in srgb,{COL} 12%,transparent)">{CRS._svg(CRS.ICON[0], 16)} {T["eb"][i]}</span>'
            f'<div class="ks-pgrid"><div><h2>{T["h"][i]}</h2><p>{T["lead"][i]}</p>'
            f'<p class="ks-lfl">{CRS._flag("gb", 34)} {CRS._flag("cn", 34)} {CRS._flag("uz", 34)}</p></div>{CRS._photo("uk", i)}</div></div>')
    toc_items = [("case", T["s1"]), ("g5", T["s2"]), ("profile", T["s3"]), ("form", T["s4"]), ("plan", T["s5"]), ("subjects", T["s6"]), ("tests", T["s7"]),
                 ("prep", T["s8"]), ("timeline", T["s9"]), ("story", T["s10"]), ("cards", T["s11"]), ("uzbekistan", T["s12"]), ("discussion", T["s13"]), ("glossary", T["s14"])]
    toc = f'<nav class="ks-toc" aria-label="{("Mazmunı", "Contents", "Mundarija", "Содержание")[i]}">' + "".join(f'<a href="#{a}">{n + 1}. {t[i]}</a>' for n, (a, t) in enumerate(toc_items)) + '</nav>'

    # Part 1 — the case
    pf = "".join(f'<div><dt>{a[i]}</dt><dd>{b[i]}</dd></div>' for a, b in PROFILE)
    an = "".join(f'<li><b>{h[i]}</b><p>{t[i]}</p></li>' for h, t in ANCHORS)
    s1 = (f'<p class="ks-part">{T["p1"][i]}</p><section class="cusec" id="case"><h2>{T["s1"][i]}</h2><div class="k4-case">'
          f'<article class="k4-prof"><h3>{T["prof"][i]}</h3><dl>{pf}</dl></article>'
          f'<div><h3>{T["anch"][i]}</h3><ol class="ks-take k4-anch">{an}</ol></div></div></section>')
    mx = max(r for _, r, _ in RATES)
    bars = "".join(f'<div class="k4-bar"><span>{n}</span><div><i style="width:{r / mx * 100:.0f}%"></i></div><b>{lab}</b></div>' for n, r, lab in RATES)
    s2 = (f'<section class="cusec" id="g5"><h2>{T["s2"][i]}</h2><p class="culead">{T["s2p"][i]}</p>'
          f'<figure class="k4-bars"><figcaption>{T["rate"][i]}</figcaption>{bars}<small>{RATES_N[i]}</small></figure><p class="cunote">{T["rate_n"][i]}</p></section>')
    cr = "".join(f'<tr><th scope="row">{f[i]}</th><td>{r[i]}</td><td class="k4-ex">{e[i]}</td></tr>' for f, r, e in CARD)
    s3 = (f'<section class="cusec" id="profile"><h2>{T["s3"][i]}</h2><p class="culead">{T["s3p"][i]}</p>'
          f'<div class="ks-flow">' + '<i>→</i>'.join(f'<span style="--c:{COL}">{x}</span>' for x in (L("Qızıǵıwshılıq boyınsha sáwbet", "Interest interview", "Qiziqishlar bo‘yicha suhbat", "Интервью об интересах")[i], L("Profil kartası", "Profile card", "Profil kartasi", "Карточка профиля")[i], L("Arza rejesi", "Application plan", "Ariza rejasi", "План заявок")[i])) + '</div>'
          f'<div class="cutw"><table class="cutab" style="--c:{COL}"><thead><tr><th>{T["field"][i]}</th><th>{T["rule"][i]}</th><th>{T["ex"][i]}</th></tr></thead><tbody>{cr}</tbody></table></div>'
          f'<p class="ks-small">{T["ex_n"][i]}</p></section>')
    fm = "".join(f'<li><span>{n + 1}</span><b>{en}</b><small>{d[i]}</small><em>→ {v[i]}</em></li>' for n, (en, d, v) in enumerate(FORM))
    s4 = (f'<section class="cusec" id="form"><h2>{T["s4"][i]}</h2><p class="culead">{T["s4p"][i]}</p><ol class="k4-form">{fm}</ol>'
          f'<div class="ks-task"><p>{T["s4n"][i]}</p></div></section>')
    pr = "".join(f'<tr><td><span class="ks-chip" style="--c:{c}">{t[i]}</span></td><th scope="row">{u[i]}</th><td>{k[i]}</td><td>{x[i]}</td></tr>' for t, c, u, k, x in PLAN)
    s5 = (f'<section class="cusec" id="plan"><h2>{T["s5"][i]}</h2><p class="k4-warn">⚠ {T["warn"][i]}</p>'
          f'<div class="cutw"><table class="cutab" style="--c:{UK}"><thead><tr><th>{T["tier"][i]}</th><th>{T["uni"][i]}</th><th>{T["cond"][i]}</th><th>{T["test"][i]}</th></tr></thead><tbody>{pr}</tbody></table></div>'
          f'<p class="ks-small">{T["checked"][i]}</p></section>')

    # Part 2 — academic path
    sb = "".join(f'<article class="ks-box" style="--c:{c}"><h3>{n[i]}</h3><p class="k4-need">{need[i]}</p><p>{t[i]}</p></article>' for n, need, c, t in SUBJ)
    s6 = (f'<p class="ks-part">{T["p2"][i]}</p><section class="cusec" id="subjects"><h2>{T["s6"][i]}</h2><p class="culead">{T["s6p"][i]}</p><div class="ks-two k4-four">{sb}</div></section>')
    ts = "".join(f'<article class="ks-box" style="--c:{c}"><h3>{n}</h3><p><b>{T["who"][i]}:</b> {w[i]}</p><p><b>{T["fmt"][i]}:</b> {f[i]}</p></article>' for n, c, w, f in TESTS)
    s7 = (f'<section class="cusec" id="tests"><h2>{T["s7"][i]}</h2><p class="culead">{T["s7p"][i]}</p><div class="ks-two">{ts}</div>'
          f'<blockquote class="ks-quote k4-strat"><p>{T["strat"][i]}</p><small>{T["strat_p"][i]}</small></blockquote><p class="cunote">{T["sit"][i]}</p></section>')
    pp = "".join(f'<li><span class="ks-dot k4-dot">{n + 1}</span><div class="ks-tlc"><b>{h[i]}</b><p>{t[i]}</p></div></li>' for n, (h, t) in enumerate(PREP))
    s8 = f'<section class="cusec" id="prep"><h2>{T["s8"][i]}</h2><ol class="ks-tl k4-tl">{pp}</ol></section>'

    # Part 3 — calendar, project, delivery
    tl = "".join(f'<li><span class="ks-dot k4-dot">{n + 1}</span><div class="ks-tlc"><small class="k4-lab">{lab[i]}</small><b>{s[i]}</b><p>{t[i]}</p></div></li>' for n, (s, lab, t) in enumerate(TIMELINE))
    s9 = (f'<p class="ks-part">{T["p3"][i]}</p><section class="cusec" id="timeline"><h2>{T["s9"][i]}</h2><p class="culead">{T["s9p"][i]}</p><ol class="ks-tl k4-tl">{tl}</ol>'
          f'<p class="ks-task">↻ {T["loop"][i]}</p></section>')
    nr = "".join(f'<article class="ks-pc"><span>{n + 1}</span><small class="k4-lab">{w[i]}</small><h4>{h[i]}</h4><p>{t[i]}</p></article>' for n, (w, h, t) in enumerate(NARR))
    spine = '<div class="ks-flow">' + '<i>→</i>'.join(f'<span style="--c:{COL}">{x[i]}</span>' for x in SPINE) + '</div>'
    s10 = (f'<section class="cusec" id="story"><h2>{T["s10"][i]}</h2><p class="culead">{T["s10p"][i]}</p><div class="ks-pcs">{nr}</div>'
           f'<h3>{T["ps"][i]}</h3>{spine}<p class="ks-small">{T["ps_n"][i]}</p></section>')
    c5 = "".join(f'<li><span>{n + 1:02d}</span><p>{c[i]}</p><b>✓ {T["signed"][i]}</b></li>' for n, c in enumerate(CARDS5))
    s11 = (f'<section class="cusec" id="cards"><h2>{T["s11"][i]}</h2><p class="culead">{T["s11p"][i]}</p><ol class="k4-cards">{c5}</ol>'
           f'<blockquote class="ks-quote"><p>{T["quote"][i]}</p><small>{T["quote_p"][i]}</small></blockquote></section>')
    uz = "".join(f'<article class="ks-uz" style="--c:#1eb53a"><h3>{h[i]}</h3><p>{t[i]}</p></article>' for h, t in UZ)
    s12 = f'<section class="cusec" id="uzbekistan"><h2>{CRS._flag("uz", 36)} {T["s12"][i]}</h2><p class="culead">{T["s12p"][i]}</p><div class="ks-uzs">{uz}</div></section>'
    ds = "".join(f'<details class="ks-case"><summary><span>Q{n + 1}</span>{q[i]}</summary><div><p><b>{T["ans"][i]}:</b> {a[i]}</p></div></details>' for n, (q, a) in enumerate(DISC))
    s13 = (f'<section class="cusec" id="discussion"><h2>{T["s13"][i]}</h2><p class="culead">{T["s13p"][i]}</p>{ds}'
           f'<div class="ks-task"><b>{T["task"][i]}</b><p>{T["task_p"][i]}</p></div></section>')
    gs = "".join(f'<div><dt>{w}</dt><dd>{d[i]}</dd></div>' for w, d in GLOSS)
    lk = "".join(f'<a class="ks-link" href="{u}" target="_blank" rel="noopener"><b>{n}</b><span>{d[i]}</span></a>' for n, u, d in LINKS)
    s14 = (f'<section class="cusec" id="glossary"><h2>{T["s14"][i]}</h2><dl class="ks-gloss">{gs}</dl></section>'
           f'<section class="cusec"><h2>{T["s15"][i]}</h2><div class="ks-links">{lk}</div></section>')

    cta = (f'<div class="cscta"><div><h2>{CUA.T["ask"][i]}</h2><p>{CUA.T["askp"][i]}</p></div><p class="btns">'
           f'<a class="btn p" href="https://t.me/{tg}" rel="noopener" target="_blank">{CRS._svg(CUA.I_TG)} Telegram</a>'
           f'<a class="btn s" href="{href(CRS.SUB)}">{CRS.NAME[i]} →</a></p></div>'
           + CRS._share(i, SUB, T["h"][i]) + f'<p class="note cusrc">{T["src"][i]} {CRS.PH_SRC[i]}</p>'
           + f'<div class="cucm">{NW.comments(None, i, "2026-12-18-course-sop-case")}</div>')
    return (hero + toc + s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9 + s10 + s11 + s12 + s13 + s14
            + CQ.block(i, NUM, href, (CQ.SUB_TEST, "to_test")) + cta)
