# curricula/ — International curricula guide (IB DP, A-Level, AP), 4 languages.
# Two parts on one page: for students & parents, and for teachers & counsellors.
# Graphics are drawn here as inline SVG/HTML; two small tools run in the browser:
# a "which system fits me" finder and an IB diploma checker.
# Content written by the school counsellor from his training notes (Module 1, Dec 2026).
import html as _html

SUB = "curricula/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Xalıqaralıq oqıw baǵdarlamaları", "International curricula", "Xalqaro o‘quv dasturlari", "Международные учебные программы")
DESC = L("IB, A-Level hám AP: olardıń parqı, qaysı oqıwshıǵa sáykes keledi, universitetler ne kóredi — oqıwshılar, ata-analar hám muǵallimler ushın qollanba.",
         "IB, A-Level and AP explained: how they differ, which student each one suits and what universities look at — a guide for students, parents and teachers.",
         "IB, A-Level va AP: farqlari, qaysi o‘quvchiga mos keladi va universitetlar nimaga qaraydi — o‘quvchilar, ota-onalar va o‘qituvchilar uchun qo‘llanma.",
         "IB, A-Level и AP: чем отличаются, кому подходят и на что смотрят университеты — руководство для учеников, родителей и учителей.")
ICON = ('<path d="M4 19V5a2 2 0 0 1 2-2h12v14H6a2 2 0 0 0-2 2zm0 0a2 2 0 0 0 2 2h12v-4"/><path d="M9 7h5M9 10.5h3"/>', "#4f46e5")

C_IB, C_AL, C_AP = "#0f766e", "#4f46e5", "#c2410c"

T = dict(
 eb=L("Universitetke tayarlıq", "College counselling", "Universitetga tayyorlov", "Подготовка к поступлению"),
 h=L("IB, A-Level hám AP: qaysısı sizge sáykes?", "IB, A-Level or AP: which one fits you?", "IB, A-Level yoki AP: qaysi biri sizga mos?", "IB, A-Level или AP: что подходит именно вам?"),
 lead=L("Shet el universitetleri úsh xalıqaralıq baǵdarlamanı jaqsı biledi. Olardıń hesh biri «eń qıyını» emes — hár biri basqasha oqıwshıǵa arnalǵan. Bul bette olardıń logikası, bahalaw qaǵıydaları hám tańlaw tártibi túsindiriledi.",
         "Universities abroad know three international programmes well. None of them is “the hardest” — each one is built for a different kind of student. This page explains how they work, how they are graded and how to choose.",
         "Xorijiy universitetlar uchta xalqaro dasturni yaxshi biladi. Ularning hech biri «eng qiyini» emas — har biri boshqacha o‘quvchiga mo‘ljallangan. Bu sahifada ularning mantig‘i, baholash qoidalari va tanlash tartibi tushuntiriladi.",
         "Зарубежные университеты хорошо знают три международные программы. Ни одна из них не «самая сложная» — каждая рассчитана на своего ученика. Здесь объясняем, как они устроены, как оцениваются и как выбрать."),
 for_=L("Kim ushın oqıysız?", "Who are you?", "Kim uchun o‘qiysiz?", "Для кого читаете?"),
 aud_s=L("Oqıwshılar hám ata-analar", "Students & parents", "O‘quvchilar va ota-onalar", "Ученики и родители"),
 aud_t=L("Muǵallimler hám másláhátshiler", "Teachers & counsellors", "O‘qituvchilar va maslahatchilar", "Учителя и консультанты"),
 note_us=L("Bizdiń mektep milliy baǵdarlama boyınsha oqıtadı hám IB mektebi emes. IB tek IB mekteplerinde oqıladı; A-Level hám AP emtixanların bolsa qosımsha tapsırıwǵa boladı. Tómende — Kegeyliden qaysı jol haqıyqatında múmkin.",
           "Our school teaches the national curriculum and is not an IB school. IB can only be studied at an IB school; A-Level and AP exams can be added on top. Below: what is actually possible from Kegeyli.",
           "Maktabimiz milliy dastur bo‘yicha o‘qitadi va IB maktabi emas. IB faqat IB maktablarida o‘qitiladi; A-Level va AP imtihonlarini esa qo‘shimcha topshirish mumkin. Quyida — Kegeylidan qaysi yo‘l haqiqatan mumkin.",
           "Наша школа учит по национальной программе и не является IB-школой. IB можно пройти только в IB-школе, а экзамены A-Level и AP — сдать дополнительно. Ниже — что реально возможно из Кегейли."),
 # "what is realistic here" section
 r0=L("Bul Kegeyli oqıwshısı ushın neni ańlatadı?", "What this means for a student in Kegeyli", "Bu Kegeyli o‘quvchisi uchun nimani anglatadi?", "Что это значит для ученика из Кегейли"),
 r0p=L("Úsh jol bar. Kópshilik oqıwshılarımız ushın eń real jol — milliy attestat + IELTS (+ SAT). A-Level hám AP — kúshli qosımsha, biraq aldın ala joybar hám qárejet talap etedi.",
       "There are three routes. For most of our students the realistic one is the national certificate + IELTS (+ SAT). A-Level and AP are a strong extra, but they need early planning and money.",
       "Uchta yo‘l bor. Ko‘pchilik o‘quvchilarimiz uchun eng real yo‘l — milliy attestat + IELTS (+ SAT). A-Level va AP — kuchli qo‘shimcha, lekin oldindan reja va xarajat talab qiladi.",
       "Есть три пути. Для большинства наших учеников реальный путь — национальный аттестат + IELTS (+ SAT). A-Level и AP — сильное дополнение, но нужны ранний план и деньги."),
 r0n=L("2026-jıl dekabr jaǵdayı boyınsha tekserildi. Oraylar hám tólemler ózgeredi — tapsırıwdan aldın másláhátshiden hám rásmiy saytlardan anıqlań.",
       "Checked in December 2026. Centres and fees change — confirm with the counsellor and the official sites before you register.",
       "2026-yil dekabr holatiga ko‘ra tekshirildi. Markazlar va to‘lovlar o‘zgaradi — ro‘yxatdan o‘tishdan oldin maslahatchi va rasmiy saytlardan aniqlang.",
       "Проверено в декабре 2026. Центры и сборы меняются — перед регистрацией уточните у консультанта и на официальных сайтах."),
 # students section
 sum1=L("IB — keńlik hám oylanıw · A-Level — tereńlik hám erte tańlaw · AP — hár pán boyınsha universitet dárejesindegi sınaq.", "IB = breadth with reflection · A-Level = depth with early choice · AP = college-level challenge by subject.", "IB — kenglik va fikrlash · A-Level — chuqurlik va erta tanlov · AP — har fan bo‘yicha universitet darajasidagi sinov.", "IB — широта и рефлексия · A-Level — глубина и ранний выбор · AP — вызов университетского уровня по предметам."),
 sum2=L("Dúzilisti oqıwshıǵa sáykeslestiriń — keyin onıń jolın qorǵań.", "Match the structure to the student — then protect the path.", "Tuzilmani o‘quvchiga moslang — keyin uning yo‘lini himoya qiling.", "Подберите систему под ученика — а затем защитите его путь."),
 s1=L("Úsh sistema — úsh filosofiya", "Three systems, three philosophies", "Uchta tizim — uchta falsafa", "Три системы — три философии"),
 s1p=L("Hár bir baǵdarlama óz oqıwshısın izleydi. Aldın logikasın túsinip alıń, keyin tańlań.", "Each programme looks for its own kind of student. Understand the logic first, then choose.", "Har bir dastur o‘z o‘quvchisini izlaydi. Avval mantig‘ini tushunib oling, keyin tanlang.", "Каждая программа ищет своего ученика. Сначала поймите логику, потом выбирайте."),
 philo=L("Filosofiyası", "Philosophy", "Falsafasi", "Философия"),
 suits=L("Kimge sáykes", "Suits", "Kimga mos", "Кому подходит"),
 score=L("Bahalaw", "Grading", "Baholash", "Оценки"),
 known=L("Kóbirek tán alınadı", "Best known in", "Ko‘proq tan olinadi", "Лучше всего знают в"),
 s2=L("Bir qarawda salıstırıw", "Side by side", "Bir qarashda solishtirish", "Сравнение в одной таблице"),
 s3=L("Sizge qaysısı sáykes? 4 soraw", "Which one fits you? 4 questions", "Sizga qaysi biri mos? 4 savol", "Что подходит вам? 4 вопроса"),
 s3p=L("Juwap beriń — sistema ózi usınıs beredi. Bul tek baslanǵısh baǵdar, aqırǵı sheshimdi másláhátshi menen qabıl etiń.", "Answer and the page will suggest a system. It is only a starting point — make the final decision with the counsellor.", "Javob bering — sahifa tavsiya beradi. Bu faqat boshlang‘ich yo‘nalish, yakuniy qarorni maslahatchi bilan qabul qiling.", "Ответьте — страница подскажет систему. Это лишь ориентир, окончательное решение принимайте с консультантом."),
 res=L("Sizge eń sáykes keletuǵını:", "Your best match:", "Sizga eng mosi:", "Вам больше всего подходит:"),
 res_none=L("Barlıq 4 sorawǵa juwap beriń.", "Answer all 4 questions.", "Barcha 4 savolga javob bering.", "Ответьте на все 4 вопроса."),
 again=L("Qaytadan", "Start again", "Qaytadan", "Заново"),
 talk=L("Másláhátshi menen sóylesiw", "Talk to the counsellor", "Maslahatchi bilan gaplashish", "Поговорить с консультантом"),
 s4=L("Pánler = qánige", "Your subjects decide your major", "Fanlar = mutaxassislik", "Предметы определяют специальность"),
 s4p=L("Universitet qánigelik ushın belgili pánlerdi talap etedi. Nadurıs pán tańlansa, jaqsı baha da járdem bermeydi.", "Universities ask for specific subjects for each major. With the wrong subjects, even top grades will not help.", "Universitet mutaxassislik uchun aniq fanlarni talab qiladi. Noto‘g‘ri fan tanlansa, yaxshi baho ham yordam bermaydi.", "Для каждой специальности вузы требуют определённые предметы. С неправильными предметами не помогут даже отличные оценки."),
 major=L("Qánigelik", "Major", "Mutaxassislik", "Специальность"),
 s5=L("Jol kartası: 8-klasstan universitetke shekem", "Road map: from Grade 8 to university", "Yo‘l xaritasi: 8-sinfdan universitetgacha", "Дорожная карта: с 8 класса до университета"),
 s5p=L("Xalıqaralıq kalendar 12 jıllıq mekteplerge arnalǵan. Bizde 11 klass bolǵanı ushın hár bir qádem bir jıl erterek baslanadı.", "The international calendar is built for 12-year schools. We have 11 grades, so every step starts one year earlier.", "Xalqaro kalendar 12 yillik maktablarga mo‘ljallangan. Bizda 11 sinf bo‘lgani uchun har bir qadam bir yil oldinroq boshlanadi.", "Международный календарь рассчитан на 12-летнюю школу. У нас 11 классов, поэтому каждый шаг начинается на год раньше."),
 s6=L("Úsh qáte pikir", "Three myths", "Uchta noto‘g‘ri fikr", "Три мифа"),
 false_=L("Nadurıs", "False", "Noto‘g‘ri", "Неверно"),
 s7=L("Ata-analar jiyi beretuǵın sorawlar", "Questions parents ask most", "Ota-onalar ko‘p beradigan savollar", "Частые вопросы родителей"),
 # teachers section
 t0=L("Másláhátshiniń wazıypası: baha qoyıwdan — háreketke", "The counsellor's job: from grading to action", "Maslahatchining vazifasi: baho qo‘yishdan — harakatga", "Задача консультанта: от оценки — к действию"),
 t0p=L("Bizdiń mektep bul baǵdarlamalardı oqıtpaydı hám IB mektebi emes. Biz sistemanı oqıwshıǵa sáykeslestiremiz, bahalaw qaǵıydaların oqıymız, nátiyjelerdi universitetke túsindiremiz hám ata-analardıń kútiwlerin teńlestiremiz.",
       "Our school does not teach these programmes and is not an IB school. We match the system to the student, read the assessment rules, explain results to universities and align parents' expectations.",
       "Maktabimiz bu dasturlarni o‘qitmaydi va IB maktabi emas. Biz tizimni o‘quvchiga moslaymiz, baholash qoidalarini o‘qiymiz, natijalarni universitetga tushuntiramiz va ota-onalarning kutganlarini muvofiqlashtiramiz.",
       "Наша школа не преподаёт эти программы и не является IB-школой. Мы подбираем систему под ученика, читаем правила оценивания, объясняем результаты университетам и выравниваем ожидания родителей."),
 from_=L("Muǵallim: «Qanday baha?»", "Teacher: “What grade?”", "O‘qituvchi: «Qanday baho?»", "Учитель: «Какая оценка?»"),
 to_=L("Másláhátshi: «Bul baha menen endi ne isleymiz?»", "Counsellor: “What do we do next with this grade?”", "Maslahatchi: «Bu baho bilan endi nima qilamiz?»", "Консультант: «Что делаем дальше с этой оценкой?»"),
 t1=L("IB DP: diplom qaǵıydaları", "IB DP: the diploma rules", "IB DP: diplom qoidalari", "IB DP: правила диплома"),
 t1p=L("Maksimum 45 ball: 6 pán × 7 ball = 42, oǵan TOK hám Extended Essay ushın 3 ballǵa shekem qosıladı. CAS ball bermeydi, biraq májbúriy. Bul bólim IB oqıwshıları menen bir qatarda arza beretuǵın oqıwshılarımızdı túsiniw ushın.", "Maximum 45 points: 6 subjects × 7 = 42, plus up to 3 points for TOK and the Extended Essay. CAS gives no points but is required. This section helps us understand the IB applicants our students compete with.", "Maksimum 45 ball: 6 fan × 7 = 42, unga TOK va Extended Essay uchun 3 ballgacha qo‘shiladi. CAS ball bermaydi, lekin majburiy. Bu bo‘lim o‘quvchilarimiz raqobatlashadigan IB abituriyentlarini tushunish uchun.", "Максимум 45 баллов: 6 предметов × 7 = 42 плюс до 3 баллов за TOK и Extended Essay. CAS баллов не даёт, но обязателен. Раздел нужен, чтобы понимать IB-абитуриентов, с которыми конкурируют наши ученики."),
 thr=L("Diplom alıw ushın HÁMMESI orınlanıwı kerek", "ALL of these must hold for the diploma", "Diplom olish uchun HAMMASI bajarilishi kerak", "Для диплома должно выполняться ВСЁ"),
 chk=L("IB diplom tekseriwshisi", "IB diploma checker", "IB diplom tekshiruvchisi", "Проверка IB-диплома"),
 chkp=L("Boljawlı (predicted) bahalardı kirgiziń — diplom qáwipte me, kóriń. Másláhátshiler bunı «diplom qáwip tekseriwi» ushın paydalanadı.", "Enter predicted grades to see whether the diploma is at risk. Counsellors use this for the “diploma risk review”.", "Bashoratli (predicted) baholarni kiriting — diplom xavf ostidami, ko‘ring. Maslahatchilar buni «diplom xavf tekshiruvi» uchun ishlatadi.", "Введите прогнозные оценки и проверьте, есть ли риск для диплома. Консультанты используют это для «проверки рисков диплома»."),
 subj=L("Pán", "Subject", "Fan", "Предмет"),
 lvl=L("Dárejesi", "Level", "Darajasi", "Уровень"),
 grade=L("Baha", "Grade", "Baho", "Оценка"),
 cas=L("CAS orınlandı", "CAS complete", "CAS bajarildi", "CAS выполнен"),
 total=L("Jámi", "Total", "Jami", "Итого"),
 ok=L("Diplom beriledi", "Diploma awarded", "Diplom beriladi", "Диплом присуждается"),
 bad=L("Diplom berilmeydi:", "No diploma:", "Diplom berilmaydi:", "Диплом не присуждается:"),
 t2=L("A-Level: úsh pán = qánigelik jolı", "A-Level: three subjects = a degree route", "A-Level: uchta fan = mutaxassislik yo‘li", "A-Level: три предмета = путь к специальности"),
 boards=L("Úsh emtixan kengesi", "The three exam boards", "Uchta imtihon kengashi", "Три экзаменационных совета"),
 b_str=L("Dúzilisi", "Structure", "Tuzilishi", "Структура"),
 b_ses=L("Emtixan sessiyaları", "Exam sessions", "Imtihon sessiyalari", "Сессии"),
 b_re=L("Qayta tapsırıw", "Resits", "Qayta topshirish", "Пересдача"),
 cal=L("Emtixan kalendarı", "Exam calendar", "Imtihon kalendari", "Календарь экзаменов"),
 calp=L("Emtixanlar hám arza múddetleri jıl ishinde qashan bolatuǵını.", "When exams and application deadlines fall in the year.", "Imtihonlar va ariza muddatlari yil ichida qachon bo‘lishi.", "Когда в году проходят экзамены и сроки подачи заявок."),
 t3=L("AP: emtixan sanı emes — baǵdarlamanıń quramalılıǵı", "AP: not how many exams, but curriculum rigour", "AP: imtihonlar soni emas — dastur murakkabligi", "AP: важно не количество экзаменов, а сложность программы"),
 t3p=L("Emtixanlar hár jılı may ayında, 1–5 ball. AQSh universitetleriniń kópshiligi 3 ten kredit beredi, kúshli universitetler 4–5 ti kútedi.", "Exams every May, scored 1–5. Most US universities give credit from a 3; competitive ones expect 4–5.", "Imtihonlar har yili may oyida, 1–5 ball. AQSh universitetlarining ko‘pchiligi 3 dan kredit beradi, kuchli universitetlar 4–5 ni kutadi.", "Экзамены каждый май, оценка 1–5. Большинство вузов США засчитывают от 3, сильные ждут 4–5."),
 ladder=L("«AP satısı»: birden emes, basqısh penen", "The “AP ladder”: step by step, not all at once", "«AP narvoni»: birdaniga emas, bosqichma-bosqich", "«Лестница AP»: постепенно, а не всё сразу"),
 t4=L("Universitetler ne kóredi: 3 hújjet", "What universities see: 3 documents", "Universitetlar nimani ko‘radi: 3 hujjat", "Что видят университеты: 3 документа"),
 sp=L("Bizdiń mektep profili", "Our School Profile", "Maktabimiz profili", "Профиль нашей школы"),
 t5=L("Salıstırmalı keste: másláhátshiniń jumısı", "Comparison: the counsellor's work", "Solishtirma jadval: maslahatchining ishi", "Сравнение: работа консультанта"),
 act=L("Jumıs", "Task", "Vazifa", "Задача"),
 t6=L("Úsh maqset", "Three objectives", "Uchta maqsad", "Три цели"),
 ask=L("Sorawıńız bar ma?", "Questions?", "Savolingiz bormi?", "Есть вопросы?"),
 askp=L("Qaysı baǵdarlama hám qaysı emtixanlar sizge kerek ekenin birge sheshemiz. Telegram arqalı jazıń yamasa ushırasıwǵa jazılıń.", "We will decide together which programme and which exams you need. Write on Telegram or book a meeting.", "Qaysi dastur va qaysi imtihonlar sizga kerakligini birga hal qilamiz. Telegram orqali yozing yoki uchrashuvga yoziling.", "Вместе решим, какая программа и какие экзамены вам нужны. Напишите в Telegram или запишитесь на встречу."),
 csl=L("Universitetke kiriw boyınsha másláhát", "College counselling", "Universitetga kirish bo‘yicha maslahat", "Консультации по поступлению"),
 src=L("Derek: mektep másláhátshisiniń «Xalıqaralıq bilim ekosisteması hám kolledj másláhátshiligi» kursınıń 1-modulı boyınsha jazbaları (2026-jıl dekabr). Qaǵıydalar ózgeriwi múmkin — rásmiy saytlardan tekseriń: ibo.org, cambridgeinternational.org, qualifications.pearson.com, oxfordaqa.com, apstudents.collegeboard.org, internationalschools.britishcouncil.org.",
       "Source: the school counsellor's notes from Module 1 of the training course “International Education Ecosystem & College Counseling System Building” (December 2026). Rules can change — check the official sites: ibo.org, cambridgeinternational.org, qualifications.pearson.com, oxfordaqa.com, apstudents.collegeboard.org, internationalschools.britishcouncil.org.",
       "Manba: maktab maslahatchisining «Xalqaro ta’lim ekotizimi va kollej maslahatchiligi» kursining 1-moduli bo‘yicha yozuvlari (2026-yil dekabr). Qoidalar o‘zgarishi mumkin — rasmiy saytlardan tekshiring: ibo.org, cambridgeinternational.org, qualifications.pearson.com, oxfordaqa.com, apstudents.collegeboard.org, internationalschools.britishcouncil.org.",
       "Источник: записи школьного консультанта по модулю 1 курса «International Education Ecosystem & College Counseling System Building» (декабрь 2026). Правила могут меняться — проверяйте на официальных сайтах: ibo.org, cambridgeinternational.org, qualifications.pearson.com, oxfordaqa.com, apstudents.collegeboard.org, internationalschools.britishcouncil.org."),
)

# ---- three systems ---------------------------------------------------------
SYS = [
 ("ib", "IB DP", C_IB,
  L("«Tolıq set-menyu» — hámmesin jeysiz", "“A fixed set menu” — you eat the whole set", "«To‘liq set-menyu» — hammasini yeysiz", "«Комплексный обед» — едите весь набор"),
  L("Pútin adamdı tárbiyalaw: keńlik, oylanıw, jámiyetke qatnasıw", "Whole-person education: breadth, reflection, engagement", "Butun insonni tarbiyalash: kenglik, fikrlash, jamiyatga qo‘shilish", "Воспитание всей личности: широта, рефлексия, вовлечённость"),
  L("Qızıǵıwshılıǵı keń, jazıwı kúshli, qánigeligin ele tańlamaǵan, bir neshe elge arza beretuǵın oqıwshı", "Broad interests, strong writing, major not decided yet, applying to several countries", "Qiziqishlari keng, yozishi kuchli, mutaxassisligini hali tanlamagan, bir necha davlatga ariza beradigan o‘quvchi", "Широкие интересы, сильное письмо, специальность ещё не выбрана, подаёт в несколько стран"),
  L("Hár pán 1–7, jámi 45 ke shekem", "Each subject 1–7, total up to 45", "Har fan 1–7, jami 45 gacha", "Каждый предмет 1–7, всего до 45"),
  L("Pútkil dúnyada", "Worldwide", "Butun dunyoda", "По всему миру")),
 ("al", "A-Level", C_AL,
  L("«Úsh qılısh — ótkir qayralǵan»", "“Three swords, sharpened to the edge”", "«Uchta qilich — o‘tkir charxlangan»", "«Три меча, заточенных до остроты»"),
  L("Erte qánigelesiw: aldın tereńlik", "Early specialisation: depth first", "Erta ixtisoslashuv: avval chuqurlik", "Ранняя специализация: сначала глубина"),
  L("Baǵdarı anıq, matematika hám tábiyiy pánlerde kúshli, Ullı Britaniya yamasa Hámdostlıq elleri maqsetli oqıwshı", "Clear direction, strong in maths and sciences, aiming for the UK or Commonwealth countries", "Yo‘nalishi aniq, matematika va tabiiy fanlarda kuchli, Buyuk Britaniya yoki Hamdo‘stlik davlatlari maqsadli o‘quvchi", "Ясное направление, силён в математике и естественных науках, цель — Великобритания или Содружество"),
  L("Hár pán A*–E", "Each subject A*–E", "Har fan A*–E", "Каждый предмет A*–E"),
  L("Ullı Britaniya hám Hámdostlıq, basqa da kóp elde", "UK and Commonwealth, plus many others", "Buyuk Britaniya va Hamdo‘stlik, boshqa ko‘p davlatlarda ham", "Великобритания и Содружество, а также многие другие")),
 ("ap", "AP", C_AP,
  L("«Tabaqtı ózińiz toltırasız» — belgilengen kombinaciya joq", "“Build your own plate” — no fixed combination", "«Likopchani o‘zingiz to‘ldirasiz» — belgilangan kombinatsiya yo‘q", "«Собери тарелку сам» — без фиксированного набора"),
  L("Hár pán boyınsha universitet dárejesindegi sınaq", "College-level challenge, subject by subject", "Har fan bo‘yicha universitet darajasidagi sinov", "Вызов университетского уровня по отдельным предметам"),
  L("Kúshli hám ázzi tárepleri anıq, Arqa Amerika maqsetli, iykemli kesteni qáleytuǵın oqıwshı", "Clear strengths and weaknesses, aiming for North America, wants a flexible schedule", "Kuchli va zaif tomonlari aniq, Shimoliy Amerika maqsadli, moslashuvchan jadvalni xohlaydigan o‘quvchi", "Явные сильные и слабые стороны, цель — Северная Америка, нужен гибкий график"),
  L("Hár emtixan 1–5", "Each exam 1–5", "Har imtihon 1–5", "Каждый экзамен 1–5"),
  L("AQSh hám Kanada", "USA and Canada", "AQSh va Kanada", "США и Канада")),
]

ART = {  # small illustrations for the three systems (viewBox 0 0 120 90)
 "ib": ('<circle cx="60" cy="45" r="38" fill="color-mix(in srgb,{c} 10%,transparent)" stroke="{c}" stroke-width="2.5"/>'
        + "".join(f'<path d="M60 45 L{60 + 38 * __import__("math").cos(__import__("math").radians(a)):.1f} {45 + 38 * __import__("math").sin(__import__("math").radians(a)):.1f}" stroke="{{c}}" stroke-width="2"/>' for a in range(-90, 270, 60))
        + '<circle cx="60" cy="45" r="15" fill="{c}"/><text x="60" y="49" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">CORE</text>'
        + "".join(f'<text x="{60 + 27 * __import__("math").cos(__import__("math").radians(a + 30)):.1f}" y="{48 + 27 * __import__("math").sin(__import__("math").radians(a + 30)):.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="{{c}}">{n}</text>' for n, a in zip(range(1, 7), range(-90, 270, 60)))),
 "al": "".join(f'<path d="M{x} 82 V{y} l9 -12 l9 12 V82 z" fill="color-mix(in srgb,{{c}} {p}%,transparent)" stroke="{{c}}" stroke-width="2.5" stroke-linejoin="round"/>'
               f'<path d="M{x - 4} 70 h26" stroke="{{c}}" stroke-width="3" stroke-linecap="round"/>' for x, y, p in ((24, 22, 25), (51, 16, 45), (78, 22, 25))),
 "ap": "".join(f'<rect x="{12 + 25 * (k % 4)}" y="{10 + 25 * (k // 4)}" width="20" height="20" rx="5" fill="{{c}}" fill-opacity="{0.9 if k in (1, 4, 6, 11) else 0.12}" stroke="{{c}}" stroke-width="1.5"/>' for k in range(12))
}

def _art(k, c, w=120, h=90):
    return f'<svg class="cuart" viewBox="0 0 120 90" width="{w}" height="{h}" aria-hidden="true">{ART[k].replace("{c}", c)}</svg>'

ROWS = [  # comparison table rows (label, IB, A-Level, AP)
 (L("Kimniki", "From", "Kimniki", "Чья"), L("IB (Jeneva)", "IB (Geneva)", "IB (Jeneva)", "IB (Женева)"), L("Ullı Britaniya: Cambridge, Pearson Edexcel, OxfordAQA", "UK: Cambridge, Pearson Edexcel, OxfordAQA", "Buyuk Britaniya: Cambridge, Pearson Edexcel, OxfordAQA", "Великобритания: Cambridge, Pearson Edexcel, OxfordAQA"), L("AQSh: College Board", "USA: College Board", "AQSh: College Board", "США: College Board")),
 (L("Dúzilisi", "Structure", "Tuzilishi", "Структура"), L("2 jıllıq tolıq baǵdarlama: 6 pán (3 HL + 3 SL) + TOK, EE, CAS", "Full 2-year programme: 6 subjects (3 HL + 3 SL) + TOK, EE, CAS", "2 yillik to‘liq dastur: 6 fan (3 HL + 3 SL) + TOK, EE, CAS", "Полная 2-летняя программа: 6 предметов (3 HL + 3 SL) + TOK, EE, CAS"),
  L("3–4 pán tereń, 2 jıl (AS + A2)", "3–4 subjects in depth, 2 years (AS + A2)", "3–4 fan chuqur, 2 yil (AS + A2)", "3–4 предмета углублённо, 2 года (AS + A2)"), L("Bólek kurslar hám emtixanlar, qálegen sanda", "Separate courses and exams, any number", "Alohida kurslar va imtihonlar, istalgan sonda", "Отдельные курсы и экзамены, любое количество")),
 (L("Bahalaw", "Grading", "Baholash", "Оценки"), L("1–7, jámi 45", "1–7, total 45", "1–7, jami 45", "1–7, всего 45"), L("A*–E", "A*–E", "A*–E", "A*–E"), L("1–5", "1–5", "1–5", "1–5")),
 (L("Emtixanlar", "Exams", "Imtihonlar", "Экзамены"), L("Aqırǵı emtixanlar 2-jıldıń mayında", "Final exams in May of year 2", "Yakuniy imtihonlar 2-yilning mayida", "Итоговые в мае 2-го года"), L("Yanvar, may–iyun, oktyabr–noyabr (kengeske baylanıslı)", "January, May–June, Oct–Nov (depends on board)", "Yanvar, may–iyun, oktyabr–noyabr (kengashga bog‘liq)", "Январь, май–июнь, окт–нояб (зависит от совета)"), L("Hár jılı may", "Every May", "Har yili may", "Каждый май")),
 (L("Eń úlken qáwip", "Biggest risk", "Eng katta xavf", "Главный риск"), L("Diplom shegarasına jetpew; nadurıs HL", "Missing a diploma threshold; wrong HL subjects", "Diplom chegarasiga yetmaslik; noto‘g‘ri HL", "Не пройти порог диплома; неверные HL"),
  L("Pánler qánigelik talabına say kelmeydi", "Subjects don't meet the major's requirements", "Fanlar mutaxassislik talabiga mos kelmaydi", "Предметы не подходят под требования специальности"), L("Erte waqıtta júdá kóp emtixan", "Too many exams stacked too early", "Erta vaqtda juda ko‘p imtihon", "Слишком много экзаменов слишком рано")),
]

# ---- what is realistic from Kegeyli (checked Dec 2026; recheck centres and fees each year) -----------
ROUTES = [  # colour, title, one-liner, [(label, text)]
 ("#15803d", L("Milliy attestat + IELTS / SAT", "National certificate + IELTS / SAT", "Milliy attestat + IELTS / SAT", "Национальный аттестат + IELTS / SAT"),
  L("Kópshilik oqıwshılarımız ushın eń real jol", "The realistic route for most of our students", "Ko‘pchilik o‘quvchilarimiz uchun eng real yo‘l", "Реальный путь для большинства наших учеников"),
  [(L("Ne kerek", "What you need", "Nima kerak", "Что нужно"),
    L("Jaqsı bahalı attestat + IELTS (AQSh hám basqa kóp el ushın + SAT). IELTS'ke mektebimiz arqalı jazılıwǵa boladı — biz British Council'diń rásmiy dizimge alıw punktimiz.",
      "A certificate with good grades + IELTS (+ SAT for the USA and many other countries). You can register for IELTS through our school — we are an official British Council registration point.",
      "Yaxshi baholi attestat + IELTS (AQSh va boshqa ko‘p davlatlar uchun + SAT). IELTS'ga maktabimiz orqali yozilish mumkin — biz British Council'ning rasmiy ro‘yxatga olish punktimiz.",
      "Аттестат с хорошими оценками + IELTS (+ SAT для США и многих других стран). На IELTS можно записаться через нашу школу — мы официальный пункт регистрации British Council.")),
   (L("AQSh, Aziya, Evropa", "USA, Asia, Europe", "AQSh, Osiyo, Yevropa", "США, Азия, Европа"),
    L("Kóp universitet attestattı SAT hám IELTS penen birge tikkeley qabıl etedi.", "Many universities accept the certificate with SAT and IELTS for direct entry.", "Ko‘p universitetlar attestatni SAT va IELTS bilan birga to‘g‘ridan-to‘g‘ri qabul qiladi.", "Многие вузы принимают аттестат с SAT и IELTS на первый курс.")),
   (L("Ullı Britaniya", "UK", "Buyuk Britaniya", "Великобритания"),
    L("Kópshilik universitetler aldın bir jıllıq foundation baǵdarlamasın soraydı; ayırımları kúshli SAT yamasa A-Level penen tikkeley qabıl etedi.", "Most universities ask for a one-year foundation programme first; some take a strong SAT or A-Levels for direct entry.", "Ko‘pchilik universitetlar avval bir yillik foundation dasturini so‘raydi; ba’zilari kuchli SAT yoki A-Level bilan to‘g‘ridan-to‘g‘ri qabul qiladi.", "Большинство вузов сначала просят годичную программу foundation; некоторые берут сразу с сильным SAT или A-Level."))]),
 (C_AL, L("+ A-Level yamasa AP emtixanları", "+ A-Level or AP exams", "+ A-Level yoki AP imtihonlari", "+ экзамены A-Level или AP"),
  L("Kúshli qosımsha — erte joybar hám qárejet kerek", "A strong extra — needs early planning and money", "Kuchli qo‘shimcha — erta reja va xarajat kerak", "Сильное дополнение — нужны ранний план и деньги"),
  [(L("A-Level", "A-Level", "A-Level", "A-Level"),
    L("Sırttan keletuǵın (private) oqıwshılardı qabıl etetuǵın Cambridge yamasa Pearson emtixan orayı kerek. British Council Ózbekstanda private oqıwshılardı dizimge almaydı, sonlıqtan orayın (kóbinese Tashkentte yamasa shet elde) másláhátshi menen birge tabamız.",
      "You need a Cambridge or Pearson exam centre that accepts outside (private) candidates. The British Council does not register private candidates in Uzbekistan, so we find a centre together (usually in Tashkent or abroad).",
      "Tashqaridan keladigan (private) o‘quvchilarni qabul qiladigan Cambridge yoki Pearson imtihon markazi kerak. British Council O‘zbekistonda private o‘quvchilarni ro‘yxatga olmaydi, shuning uchun markazni (ko‘pincha Toshkentda yoki xorijda) maslahatchi bilan birga topamiz.",
      "Нужен экзаменационный центр Cambridge или Pearson, который принимает внешних (private) кандидатов. British Council в Узбекистане частных кандидатов не регистрирует, поэтому центр (обычно в Ташкенте или за рубежом) ищем вместе с консультантом.")),
   (L("AP", "AP", "AP", "AP"),
    L("Emtixanlar hár jılı mayda. College Board dizimine Ózbekstanda rásmiy test orayı kirmegen: AP ótkizetuǵın hám sırttaǵı oqıwshılardı qabıl etetuǵın mektep yamasa oray tabıladı. Dizimge alıw — aldınǵı gúzde.",
      "Exams every May. College Board's official list has no test centre in Uzbekistan: you test at a school or centre that runs AP and accepts outside students. Register the autumn before.",
      "Imtihonlar har yili mayda. College Board ro‘yxatida O‘zbekistonda rasmiy test markazi yo‘q: AP o‘tkazadigan va tashqi o‘quvchilarni qabul qiladigan maktab yoki markaz topiladi. Ro‘yxatdan o‘tish — oldingi kuzda.",
      "Экзамены каждый май. В официальном списке College Board центров в Узбекистане нет: сдают в школе или центре, который проводит AP и принимает внешних учеников. Регистрация — осенью накануне.")),
   (L("Qárejet", "Cost", "Xarajat", "Расходы"),
    L("AP: AQSh'tan tıs jerde bir emtixan shama menen 129 $ dan (oraylar kóbirek alıwı múmkin). A-Level tólemlerin oray belgileydi. Oǵan kitaplar hám Tashkentke barıw qosıladı.",
      "AP: about $129 per exam outside the USA (centres may charge more). A-Level fees are set by the centre. Add books and travel to Tashkent.",
      "AP: AQShdan tashqarida bir imtihon taxminan 129 $ dan (markazlar ko‘proq olishi mumkin). A-Level to‘lovlarini markaz belgilaydi. Bunga kitoblar va Toshkentga borish qo‘shiladi.",
      "AP: около 129 $ за экзамен вне США (центры могут брать больше). Сборы за A-Level устанавливает центр. Плюс книги и поездки в Ташкент."))]),
 (C_IB, L("IB diplomı", "IB Diploma", "IB diplomi", "Диплом IB"),
  L("Bizdiń mektepte joq", "Not available at our school", "Maktabimizda yo‘q", "В нашей школе нет"),
  [(L("Nege", "Why", "Nega", "Почему"),
    L("IB'ni tek rásmiy IB mektebi oqıtadı hám diplom beredi; oqıwshı onı óz betinshe tapsıra almaydı.", "Only an authorised IB school can teach it and award the diploma; a student cannot sit it alone.", "IB'ni faqat rasmiy IB maktabi o‘qitadi va diplom beradi; o‘quvchi uni mustaqil topshira olmaydi.", "IB преподаёт и выдаёт диплом только авторизованная IB-школа; сдать его самостоятельно нельзя.")),
   (L("Nege bul bette", "Why it is on this page", "Nega bu sahifada", "Зачем он здесь"),
    L("Shet elde kóp abiturient IB menen keledi — universitetler sizdi kim menen salıstıratuǵının biliw paydalı.", "Many applicants abroad come with IB — it helps to know who universities compare you with.", "Xorijda ko‘p abituriyentlar IB bilan keladi — universitetlar sizni kim bilan solishtirishini bilish foydali.", "Многие абитуриенты за рубежом приходят с IB — полезно знать, с кем вас сравнивают вузы."))]),
]

QUIZ = [  # question, options [(label, (ib, al, ap))]
 (L("Qaysı qánigelikti oqıytuǵınıńızdı bilesiz be?", "Do you know what you want to study?", "Qaysi mutaxassislikni o‘qishingizni bilasizmi?", "Вы знаете, что хотите изучать?"),
  [(L("Awa, anıq", "Yes, clearly", "Ha, aniq", "Да, точно"), (0, 2, 1)), (L("Shama menen", "Roughly", "Taxminan", "Примерно"), (1, 1, 1)), (L("Ele joq", "Not yet", "Hali yo‘q", "Пока нет"), (2, 0, 1))]),
 (L("Qay jerde oqıwdı qáleysiz?", "Where do you want to study?", "Qayerda o‘qishni xohlaysiz?", "Где хотите учиться?"),
  [(L("Ullı Britaniya / Evropa", "UK / Europe", "Buyuk Britaniya / Yevropa", "Великобритания / Европа"), (1, 2, 0)), (L("AQSh / Kanada", "USA / Canada", "AQSh / Kanada", "США / Канада"), (1, 0, 2)), (L("Bir neshe elge", "Several countries", "Bir necha davlatga", "В несколько стран"), (2, 1, 1))]),
 (L("Kúshli tárepińiz?", "Your strengths?", "Kuchli tomoningiz?", "Ваши сильные стороны?"),
  [(L("Matematika hám tábiyiy pánler", "Maths and sciences", "Matematika va tabiiy fanlar", "Математика и естественные науки"), (0, 2, 1)), (L("Hámme pán teń, jazıw kúshli", "All-round, strong writing", "Hamma fan teng, yozish kuchli", "Все предметы ровно, сильное письмо"), (2, 0, 1)),
   (L("Bir neshe pán júdá kúshli, basqaları ázzirek", "A few very strong subjects, others weaker", "Bir necha fan juda kuchli, boshqalari zaifroq", "Несколько очень сильных предметов, остальные слабее"), (0, 1, 2))]),
 (L("Qanday oqıw usılın qáleysiz?", "How do you like to work?", "Qanday o‘qish usulini xohlaysiz?", "Как вам удобнее учиться?"),
  [(L("Tolıq, dúzilgen baǵdarlama", "A full, structured programme", "To‘liq, tuzilgan dastur", "Полная, чёткая программа"), (2, 1, 0)), (L("Az pán, biraq tereń", "Few subjects, in depth", "Kam fan, lekin chuqur", "Мало предметов, но глубоко"), (0, 2, 0)), (L("Iykemli: kurslardı birim-birim qosıw", "Flexible: add courses one by one", "Moslashuvchan: kurslarni birma-bir qo‘shish", "Гибко: добавлять курсы по одному"), (0, 0, 2))]),
]
WHY = {
 "ib": L("Siz keń qızıǵıwshılıqlı hám bir neshe elge ashıq oqıwshısız. IB barlıq tárepińizdi kórsetedi — biraq TOK, EE hám CAS ushın 2 jıl turaqlı miynet kerek. Bizdiń mektepte IB joq: oǵan eń jaqın jol — kúshli attestat, IELTS/SAT hám bir neshe AP yamasa A-Level. Másláhátshi menen sóylesiń.",
         "You are broad-minded and open to several countries. IB shows every side of you — but TOK, the EE and CAS need two years of steady work. IB isn't offered at our school: the closest route is a strong certificate, IELTS/SAT and a few AP or A-Level exams. Talk to the counsellor.",
         "Siz keng qiziqishli va bir necha davlatga ochiq o‘quvchisiz. IB barcha tomoningizni ko‘rsatadi — lekin TOK, EE va CAS uchun 2 yil muntazam mehnat kerak. Maktabimizda IB yo‘q: unga eng yaqin yo‘l — kuchli attestat, IELTS/SAT va bir nechta AP yoki A-Level. Maslahatchi bilan gaplashing.",
         "У вас широкие интересы и вы открыты нескольким странам. IB покажет вас со всех сторон — но TOK, EE и CAS требуют двух лет постоянной работы. В нашей школе IB нет: ближайший путь — сильный аттестат, IELTS/SAT и несколько экзаменов AP или A-Level. Поговорите с консультантом."),
 "al": L("Baǵdarıńız anıq hám STEM pánlerde kúshlisiz. 3 pándi qánigelik talabına qaray tańlań (mısalı, Matematika + Fizika + Ximiya) hám olardı 9-klassta bekitiń.",
         "Your direction is clear and you are strong in STEM. Choose 3 subjects that match your major (e.g. Maths + Physics + Chemistry) and fix them by Grade 9.",
         "Yo‘nalishingiz aniq va STEM fanlarda kuchlisiz. 3 fanni mutaxassislik talabiga qarab tanlang (masalan, Matematika + Fizika + Kimyo) va ularni 9-sinfda belgilang.",
         "Направление ясное, вы сильны в STEM. Выберите 3 предмета под специальность (например, Математика + Физика + Химия) и закрепите их к 9 классу."),
 "ap": L("Sizge iykemlilik kerek hám Arqa Amerikanı názerde tutasız. Kúshli pánlerińizden AP alıń, basqısh penen qosıń — 4–5 ball maqset.",
         "You need flexibility and are looking at North America. Take AP in your strongest subjects and add them step by step — aim for 4–5.",
         "Sizga moslashuvchanlik kerak va Shimoliy Amerikani ko‘zlaysiz. Kuchli fanlaringizdan AP oling, bosqichma-bosqich qo‘shing — 4–5 ball maqsad.",
         "Вам нужна гибкость, и вы смотрите на Северную Америку. Берите AP по самым сильным предметам, добавляйте постепенно — цель 4–5."),
}

MAJORS = [  # major, IB HL, A-Level, AP
 (L("Injenerlik", "Engineering", "Muhandislik", "Инженерия"), "HL Maths AA + HL Physics", "Maths + Further Maths + Physics", "Calculus BC, Physics C"),
 (L("Medicina", "Medicine", "Tibbiyot", "Медицина"), "HL Chemistry + HL Biology", "Chemistry + Biology + Maths", "Chemistry, Biology"),
 (L("Ekonomika / Biznes", "Economics / Business", "Iqtisodiyot / Biznes", "Экономика / Бизнес"), "HL Maths AA (+ HL Economics)", "Maths + Economics + Business", "Calculus, Micro- & Macroeconomics"),
 (L("Gumanitar / Huqıq", "Humanities / Law", "Gumanitar / Huquq", "Гуманитарные / Право"), L("Esse pánleri HL + kúshli EE", "Essay-based HL + a strong EE", "Esse fanlari HL + kuchli EE", "HL с эссе + сильное EE"), "History + English Lit + Politics", "English Language, History"),
 (L("Kompyuter ilimleri", "Computer science", "Kompyuter fanlari", "Информатика"), "HL Maths AA + HL Computer Science", "Maths + Further Maths + Computer Science", "Calculus BC, Computer Science A"),
]

ROAD = [  # colour, when, what
 ("#0891b2", L("8-klass, báhár", "Grade 8, spring", "8-sinf, bahor", "8 класс, весна"),
  L("Baǵdardı tańlaw: Ullı Britaniya, AQSh, bir neshe el yamasa Ózbekstan — hám jol: milliy attestat + IELTS/SAT yamasa oǵan A-Level/AP qosıw. Pánlerdiń birinshi joybarı.",
    "Choose a direction (UK, USA, several countries or Uzbekistan) and a route: national certificate + IELTS/SAT, or add A-Level/AP exams. First draft of the subject plan.",
    "Yo‘nalishni tanlash (Buyuk Britaniya, AQSh, bir necha davlat yoki O‘zbekiston) va yo‘l: milliy attestat + IELTS/SAT yoki unga A-Level/AP qo‘shish. Fanlarning birinchi loyihasi.",
    "Выбор направления (Великобритания, США, несколько стран или Узбекистан) и пути: национальный аттестат + IELTS/SAT или плюс экзамены A-Level/AP. Первый план предметов.")),
 ("#4f46e5", L("9-klass, gúz", "Grade 9, autumn", "9-sinf, kuz", "9 класс, осень"),
  L("Pánler bekitiledi: A-Level tapsıratuǵınlar ushın 3 pán, AP ushın birinshi kurs. IELTS tayarlıǵı baslanadı. Ata-analar menen kútiwler hám qárejet haqqında ushırasıw.",
    "Subjects locked: 3 subjects for those taking A-Level, first course for AP. IELTS preparation starts. Meeting with parents about expectations and costs.",
    "Fanlar belgilanadi: A-Level topshiradiganlar uchun 3 fan, AP uchun birinchi kurs. IELTS tayyorgarligi boshlanadi. Ota-onalar bilan kutishlar va xarajatlar haqida uchrashuv.",
    "Предметы закреплены: 3 предмета для сдающих A-Level, первый курс для AP. Начинается подготовка к IELTS. Встреча с родителями об ожиданиях и расходах.")),
 ("#7c3aed", L("9-klass, báhár", "Grade 9, spring", "9-sinf, bahor", "9 класс, весна"),
  L("Óz ilimiy jumısı yamasa olimpiada baǵdarı tańlanadı (universitetler bunı joqarı bahalaydı). A-Level/AP ushın emtixan orayı tabıladı hám onıń múddetleri tekseriledi.",
    "Choose your own research project or olympiad track (universities value it). Find an exam centre for A-Level/AP and check its deadlines.",
    "O‘z ilmiy ishi yoki olimpiada yo‘nalishi tanlanadi (universitetlar buni yuqori baholaydi). A-Level/AP uchun imtihon markazi topiladi va uning muddatlari tekshiriladi.",
    "Выбор собственного исследования или олимпиадного направления (вузы это ценят). Найти экзаменационный центр для A-Level/AP и проверить его сроки.")),
 ("#0e7490", L("10-klass, gúz", "Grade 10, autumn", "10-sinf, kuz", "10 класс, осень"),
  L("Maydaǵı AP emtixanlarına dizimge alıw — ádette noyabrge shekem. AS emtixanlarına jazılıw (orayınıń múddeti boyınsha).",
    "Register for May AP exams — usually by November. Enter for AS exams (by your centre's deadline).",
    "May oyidagi AP imtihonlariga ro‘yxatdan o‘tish — odatda noyabrgacha. AS imtihonlariga yozilish (markaz muddati bo‘yicha).",
    "Регистрация на майские экзамены AP — обычно до ноября. Запись на AS (по срокам вашего центра).")),
 ("#be185d", L("10-klass, may–iyun", "Grade 10, May–June", "10-sinf, may–iyun", "10 класс, май–июнь"),
  L("AS emtixanları hám birinshi AP emtixanları, birinshi IELTS. Nátiyjelerge qaray: qayta tapsırıw, pán qosıw yamasa jol ózgertiw.",
    "AS exams, first AP exams and a first IELTS. Based on results: resit, add a subject or change route.",
    "AS imtihonlari, birinchi AP imtihonlari va birinchi IELTS. Natijalarga qarab: qayta topshirish, fan qo‘shish yoki yo‘lni o‘zgartirish.",
    "Экзамены AS, первые AP и первый IELTS. По результатам: пересдать, добавить предмет или сменить путь.")),
 ("#d97706", L("11-klass, gúz", "Grade 11, autumn", "11-sinf, kuz", "11 класс, осень"),
  L("SAT, boljawlı bahalar, mektep profili, usınıs xatları. UCAS: Oxford, Cambridge, medicina — 15-oktyabr; kópshilik basqaları — yanvar ortası. Common App 1-avgustta ashıladı.",
    "SAT, predicted grades, School Profile, recommendations. UCAS: Oxford, Cambridge, medicine — 15 October; most others — mid-January. Common App opens 1 August.",
    "SAT, bashoratli baholar, maktab profili, tavsiya xatlari. UCAS: Oxford, Cambridge, tibbiyot — 15-oktyabr; ko‘pchilik boshqalar — yanvar o‘rtasi. Common App 1-avgustda ochiladi.",
    "SAT, прогнозные оценки, профиль школы, рекомендации. UCAS: Оксфорд, Кембридж, медицина — 15 октября; большинство остальных — середина января. Common App открывается 1 августа.")),
 ("#15803d", L("11-klass, báhár–jaz", "Grade 11, spring–summer", "11-sinf, bahor–yoz", "11 класс, весна–лето"),
  L("Aqırǵı emtixanlar (A2 hám AP — may) hám attestat. Shártli usınıslar tastıyıqlanadı; Ullı Britaniya ushın kóbinese foundation jılı orını bekitiledi. Universitet aqırǵı tańlanadı.",
    "Final exams (A2 and AP — May) and the school certificate. Conditional offers are confirmed; for the UK this is often a foundation-year place. The final university is chosen.",
    "Yakuniy imtihonlar (A2 va AP — may) va attestat. Shartli takliflar tasdiqlanadi; Buyuk Britaniya uchun ko‘pincha foundation yili o‘rni. Universitet yakuniy tanlanadi.",
    "Итоговые экзамены (A2 и AP — май) и аттестат. Условные предложения подтверждаются; для Великобритании это часто место на foundation-году. Окончательный выбор вуза.")),
]

MYTHS = [
 (L("«Sistema qanshelli qıyın bolsa, universitetler sonshelli tán aladı.»", "“The harder the system, the more universities recognise it.”", "«Tizim qanchalik qiyin bo‘lsa, universitetlar shunchalik tan oladi.»", "«Чем сложнее система, тем больше её ценят вузы.»"),
  L("Universitetler qánigelikke say pánlerdi hám oqıwshınıń óz ortalıǵındaǵı nátiyjesin bahalaydı. Mısalı, injenerlik ushın Matematika hám Fizikadaǵı kúshli nátiyje nadurıs pánlerdegi joqarı jámi balldan áhmiyetlirek.", "Universities value subjects aligned to the major and results in context. For engineering, for example, strong results in Maths and Physics matter more than a high total in the wrong subjects.", "Universitetlar mutaxassislikka mos fanlarni va o‘quvchining o‘z muhitidagi natijasini baholaydi. Masalan, muhandislik uchun Matematika va Fizikadagi kuchli natija noto‘g‘ri fanlardagi yuqori jami balldan muhimroq.", "Вузы ценят предметы под специальность и результат в контексте. Например, для инженерии сильные результаты по математике и физике важнее высокого общего балла по ненужным предметам.")),
 (L("«Házir sistemaǵa kirgizip qoyayıq, qánigelikti keyin tańlaymız.»", "“Put the student into a system now, decide the major later.”", "«Hozir tizimga kiritib qo‘yaylik, mutaxassislikni keyin tanlaymiz.»", "«Запишем в систему сейчас, специальность выберем потом.»"),
  L("A-Level pánleri 9-klassqa shekem bekitiledi. Keshigip sheshiw esiklerdi sezdirmey jabadı.", "A-Level subjects are effectively fixed by Grade 9 (Grade 10 in 12-year systems). Deciding late silently closes doors.", "A-Level fanlari 9-sinfgacha belgilanadi. Kech qaror qilish eshiklarni sezdirmay yopadi.", "Предметы A-Level фактически закрепляются к 9 классу. Позднее решение незаметно закрывает двери.")),
 (L("«Másláhátshi tek arza beriw máwsiminde isleydi.»", "“Counsellors only work in application season.”", "«Maslahatchi faqat ariza berish mavsumida ishlaydi.»", "«Консультант работает только в сезон подачи.»"),
  L("8–9-klasslardaǵı pán hám jol joybarı 10–11-klasslarda arzaǵa ne jazıla alatuǵının sheshedi. Másláhátshiniń paydası eki jıl aldında.", "Subject and pathway planning in Grades 8–9 decides what can be written in Grades 10–11. A counsellor's value sits two years ahead.", "8–9-sinflardagi fan va yo‘l rejasi 10–11-sinflarda arizaga nima yozilishini hal qiladi. Maslahatchining foydasi ikki yil oldinda.", "План предметов и пути в 8–9 классах определяет, что можно будет написать в 10–11. Ценность консультанта — на два года вперёд.")),
]

FAQ = [
 (L("«Qaysı baǵdarlama eń qıyın?»", "“Which curriculum is the hardest?”", "«Qaysi dastur eng qiyin?»", "«Какая программа самая сложная?»"),
  L("Qıyınlıqtı emes, sáykeslikti salıstırıń: bári balańızdıń kúshli tárepine hám maqset etken eline baylanıslı.", "Compare fit, not difficulty: it depends on your child's strengths and target country.", "Qiyinlikni emas, moslikni solishtiring: hammasi farzandingizning kuchli tomoni va maqsad qilgan davlatiga bog‘liq.", "Сравнивайте соответствие, а не сложность: всё зависит от сильных сторон ребёнка и страны.")),
 (L("«Mektebimizde IB bar ma?»", "“Does our school offer IB?”", "«Maktabimizda IB bormi?»", "«Есть ли в нашей школе IB?»"),
  L("Joq. IB diplomın tek rásmiy IB mektebi bere aladı, oqıwshı onı óz betinshe tapsıra almaydı. Bul bette IB universitetler sizdi kim menen salıstıratuǵının túsiniw ushın berilgen.",
    "No. Only an authorised IB school can award the IB Diploma; a student cannot sit it alone. IB is on this page so you understand who universities compare you with.",
    "Yo‘q. IB diplomini faqat rasmiy IB maktabi bera oladi, o‘quvchi uni mustaqil topshira olmaydi. Bu sahifada IB universitetlar sizni kim bilan solishtirishini tushunish uchun berilgan.",
    "Нет. Диплом IB может выдать только авторизованная IB-школа, сдать его самостоятельно нельзя. IB здесь, чтобы вы понимали, с кем вас сравнивают вузы.")),
 (L("«Tek mektep attestatı menen shet elge kiriwge bola ma?»", "“Can my child apply abroad with only our school certificate?”", "«Faqat maktab attestati bilan chet elga kirsa bo‘ladimi?»", "«Можно ли поступить за рубеж только с нашим аттестатом?»"),
  L("Awa, kóp elde: AQSh hám kóp Aziya hám Evropa universitetleri attestattı IELTS hám SAT penen birge qabıl etedi. Ullı Britaniyanıń kópshilik universitetleri bolsa aldın bir jıllıq foundation baǵdarlamasın soraydı (ayırımları kúshli SAT yamasa A-Level'di qabıl etedi).",
    "Yes, in many countries: the USA and many universities in Asia and Europe accept the certificate together with IELTS and SAT. Most UK universities, though, ask for a one-year foundation programme first (some accept a strong SAT or A-Levels instead).",
    "Ha, ko‘p davlatlarda: AQSh va Osiyo hamda Yevropaning ko‘p universitetlari attestatni IELTS va SAT bilan birga qabul qiladi. Buyuk Britaniyaning ko‘pchilik universitetlari esa avval bir yillik foundation dasturini so‘raydi (ba’zilari kuchli SAT yoki A-Level'ni qabul qiladi).",
    "Да, во многих странах: США и многие вузы Азии и Европы принимают аттестат вместе с IELTS и SAT. Большинство британских вузов сначала просят годичную программу foundation (некоторые принимают вместо неё сильный SAT или A-Level).")),
]

THRESH = [
 ("24+", L("jámi ball", "total points", "jami ball", "баллов всего")),
 ("12+", L("HL pánleri jıyındısı", "HL subjects sum", "HL fanlari yig‘indisi", "сумма HL")),
 ("9+", L("SL pánleri jıyındısı", "SL subjects sum", "SL fanlari yig‘indisi", "сумма SL")),
 ("0", L("«1» baha", "grade 1s", "«1» baho", "оценок «1»")),
 ("≤2", L("«2» baha", "grade 2s", "«2» baho", "оценок «2»")),
 ("≤3", L("«3» yamasa tómen baha", "grades of 3 or below", "«3» yoki past baho", "оценок «3» и ниже")),
 ("✓", L("CAS orınlanǵan", "CAS completed", "CAS bajarilgan", "CAS выполнен")),
 ("≠E", L("TOK hám EE-de E bolmawı kerek", "no E in TOK or the EE", "TOK va EE da E bo‘lmasligi kerak", "нет «E» в TOK и EE")),
]
FAILS = dict(  # messages for the checker (kept short)
 tot=L("jámi 24 ten kem", "total below 24", "jami 24 dan kam", "итого меньше 24"),
 g1=L("«1» baha bar", "a grade 1", "«1» baho bor", "есть «1»"),
 g2=L("«2» baha 2 den kóp", "more than two 2s", "«2» baho 2 tadan ko‘p", "больше двух «2»"),
 g3=L("«3» hám tómen 3 ten kóp", "more than three grades of 3 or below", "«3» va past 3 tadan ko‘p", "больше трёх оценок ≤3"),
 hl=L("HL jıyındısı 12 den kem", "HL sum below 12", "HL yig‘indisi 12 dan kam", "сумма HL меньше 12"),
 sl=L("SL jıyındısı jetkiliksiz", "SL sum too low", "SL yig‘indisi yetarli emas", "сумма SL недостаточна"),
 e=L("TOK yamasa EE-de E", "an E in TOK or the EE", "TOK yoki EE da E", "«E» в TOK или EE"),
 cas=L("CAS orınlanbaǵan", "CAS not complete", "CAS bajarilmagan", "CAS не выполнен"),
 nhl=L("HL pánleri 3 yamasa 4 bolıwı kerek", "you need 3 or 4 HL subjects", "HL fanlar 3 yoki 4 ta bo‘lishi kerak", "нужно 3 или 4 предмета HL"),
)
SUBJ_DEF = [("Maths AA", "HL", 6), ("Physics", "HL", 6), ("Chemistry", "HL", 5), ("English B", "SL", 6), ("Uzbek / Karakalpak A", "SL", 5), ("Economics", "SL", 5)]

BOARDS = [  # name, structure, sessions, resits, colour
 ("CAIE (Cambridge)", L("Sızıqlı: AS 40% + A2 60%", "Linear: AS 40% + A2 60%", "Chiziqli: AS 40% + A2 60%", "Линейная: AS 40% + A2 60%"), L("May–iyun, oktyabr–noyabr", "May–June, Oct–Nov", "May–iyun, oktyabr–noyabr", "Май–июнь, окт–нояб"), L("Pútin AS yamasa A2", "Whole AS or A2", "Butun AS yoki A2", "Весь AS или A2"), "#1d4ed8"),
 ("Pearson Edexcel IAL", L("Modulli (unit)", "Modular (units)", "Modulli (unit)", "Модульная (юниты)"), L("Yanvar, may–iyun, oktyabr–noyabr", "January, May–June, Oct–Nov", "Yanvar, may–iyun, oktyabr–noyabr", "Январь, май–июнь, окт–нояб"), L("Bólek unit, eń jaqsı nátiyje esapqa alınadı", "Single units, best result counts", "Alohida unit, eng yaxshi natija hisoblanadi", "Отдельные юниты, засчитывается лучший"), "#0e7490"),
 ("OxfordAQA", L("Modulli: AS 40% + A2 60%", "Modular: AS 40% + A2 60%", "Modulli: AS 40% + A2 60%", "Модульная: AS 40% + A2 60%"), L("Yanvar, may–iyun (gúzde A-Level joq)", "January, May–June (no autumn A-Level)", "Yanvar, may–iyun (kuzda A-Level yo‘q)", "Январь, май–июнь (осенью A-Level нет)"), L("Bólek unit", "Single units", "Alohida unit", "Отдельные юниты"), "#7c3aed"),
]
CAL = [  # label, colour, months with exams (1..12)
 ("IB DP", C_IB, (5,)), ("CAIE", "#1d4ed8", (5, 6, 10, 11)), ("Edexcel IAL", "#0e7490", (1, 5, 6, 10, 11)), ("OxfordAQA", "#7c3aed", (1, 5, 6)), ("AP", C_AP, (5,)),
]
MON = L(("Yan", "Fev", "Mar", "Apr", "May", "İyn", "İyl", "Avg", "Sen", "Okt", "Noy", "Dek"), ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
        ("Yan", "Fev", "Mar", "Apr", "May", "Iyn", "Iyl", "Avg", "Sen", "Okt", "Noy", "Dek"), ("Янв", "Фев", "Мар", "Апр", "Май", "Июн", "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"))
DLN = [  # deadline markers: month, label
 (8, L("Common App ashıladı", "Common App opens", "Common App ochiladi", "Открытие Common App")),
 (10, L("UCAS: Oxbridge, medicina", "UCAS: Oxbridge, medicine", "UCAS: Oxbridge, tibbiyot", "UCAS: Oxbridge, медицина")),
 (1, L("UCAS: basqa kurslar", "UCAS: most other courses", "UCAS: boshqa kurslar", "UCAS: остальные курсы")),
]

LADDER = [  # grade, AP courses
 (L("9-klass", "Grade 9", "9-sinf", "9 класс"), ["AP World History"]),
 (L("10-klass", "Grade 10", "10-sinf", "10 класс"), ["AP English Language", "AP Calculus AB"]),
 (L("11-klass", "Grade 11", "11-sinf", "11 класс"), ["AP Microeconomics", "AP Physics 1"]),
]
AP_TIPS = [
 L("Erte waqıtta kóp emtixan jıynamań — basqısh penen qosıń.", "Don't stack many exams early — build up step by step.", "Erta vaqtda ko‘p imtihon yig‘mang — bosqichma-bosqich qo‘shing.", "Не набирайте много экзаменов рано — добавляйте постепенно."),
 L("Calculus AB hám BC bir jılda birge tapsırılmaydı.", "Calculus AB and BC cannot both be taken in the same year.", "Calculus AB va BC bir yilda birga topshirilmaydi.", "Calculus AB и BC нельзя сдавать в один год."),
 L("Aymaqlıq emtixan orayınıń sheklewlerin aldın ala tekseriń.", "Check regional test-centre limits in advance.", "Hududiy imtihon markazi cheklovlarini oldindan tekshiring.", "Заранее проверьте ограничения местных центров."),
 L("Transkriptte «AP / Honors» belgileri hám mektep profilinde túsindirme bolsın.", "Mark “AP / Honors” on the transcript and explain it in the School Profile.", "Transkriptda «AP / Honors» belgilari va maktab profilida izoh bo‘lsin.", "Отмечайте «AP / Honors» в транскрипте и поясняйте в профиле школы."),
]
AL_ACT = [
 L("8–9-klassta «pánler bekitildi» ushırasıwı: oqıwshı + ata-ana + másláhátshi qol qoyadı.", "A “subjects locked” meeting in Grades 8–9, signed by student, parent and counsellor.", "8–9-sinfda «fanlar belgilandi» uchrashuvi: o‘quvchi + ota-ona + maslahatchi imzo qo‘yadi.", "Встреча «предметы закреплены» в 8–9 классах с подписями ученика, родителя и консультанта."),
 L("AS nátiyjeleri boyınsha: kengesti ózgertiw, qayta tapsırıw yamasa 4-pán qosıw.", "Use AS results to decide: switch board, resit or add a 4th subject.", "AS natijalari bo‘yicha: kengashni o‘zgartirish, qayta topshirish yoki 4-fan qo‘shish.", "По итогам AS: сменить совет, пересдать или добавить 4-й предмет."),
 L("Boljawlı bahalardı pán muǵallimleri AS, sınaq emtixanları hám klass jumısı tiykarında usınadı; másláhátshi olardı UCAS usınıs xatına jıynaydı. Basım astında hesh qashan asırılmaydı.", "Predicted grades are proposed by subject teachers from AS, mocks and classwork; the counsellor puts them into the UCAS reference. Never inflated under pressure.", "Bashoratli baholarni fan o‘qituvchilari AS, sinov imtihonlari va sinf ishi asosida taklif qiladi; maslahatchi ularni UCAS tavsiyanomasiga jamlaydi. Bosim ostida hech qachon oshirilmaydi.", "Прогнозные оценки предлагают учителя по AS, пробным экзаменам и работе в классе; консультант сводит их в рекомендацию UCAS. Никогда не завышаются под давлением."),
]
IB_ACT = [
 L("Diplom qáwip tekseriwi — boljawlı bahalar menen bir jıl aldın: qáwipte bolsa, erte eskertiw.", "Diploma risk review one year ahead using predicted grades — warn early.", "Diplom xavf tekshiruvi — bashoratli baholar bilan bir yil oldin: xavf bo‘lsa, erta ogohlantirish.", "Проверка рисков диплома за год по прогнозным оценкам — предупреждать заранее."),
 L("EE / TOK / CAS ushın ishki múddetler: tema → joybar → aqırǵı nusqa → tapsırıw.", "Internal milestones for EE / TOK / CAS: topic → draft → final → submission.", "EE / TOK / CAS uchun ichki muddatlar: mavzu → qoralama → yakuniy nusxa → topshirish.", "Внутренние сроки для EE / TOK / CAS: тема → черновик → финал → сдача."),
 L("HL pánleri qánigelik talabına say bolsın (Injenerlik → HL Maths + Physics; Medicina → HL Chemistry).", "Align HL subjects with the major (Engineering → HL Maths + Physics; Medicine → HL Chemistry).", "HL fanlar mutaxassislik talabiga mos bo‘lsin (Muhandislik → HL Maths + Physics; Tibbiyot → HL Chemistry).", "HL под специальность (Инженерия → HL Maths + Physics; Медицина → HL Chemistry)."),
]

DOCS = [  # key, colour, title, text, points
 ("sp", "#0b5f78", L("Mektep profili (School Profile)", "School Profile", "Maktab profili (School Profile)", "Профиль школы (School Profile)"),
  L("Inglis tilinde bir betlik «mektep haqqında maǵlıwmat», hár jılı jańalanadı. Ózbekstan mektepleri ushın ásirese áhmiyetli: bul oqıwshınıń bahaların túsindiriwdiń jalǵız múmkinshiligi.", "A one-page school fact sheet in English, updated every year. Especially important for schools in Uzbekistan: it is the only chance to give the student context.", "Ingliz tilida bir betlik «maktab haqida ma’lumot», har yili yangilanadi. O‘zbekiston maktablari uchun ayniqsa muhim: bu o‘quvchining baholarini tushuntirishning yagona imkoniyati.", "Одностраничная справка о школе на английском, обновляется ежегодно. Особенно важна для школ Узбекистана: это единственный шанс дать контекст оценкам ученика."),
  [L("mektep túri hám akkreditaciya", "school type and accreditation", "maktab turi va akkreditatsiya", "тип школы и аккредитация"), L("bahalaw shkalası hám GPA", "grading scale and GPA", "baholash shkalasi va GPA", "шкала оценок и GPA"), L("nátiyjeler bólistiriliwi", "results distribution", "natijalar taqsimoti", "распределение результатов"), L("pitkeriwshiler qayda oqıydı", "where graduates go", "bitiruvchilar qayerda o‘qiydi", "куда поступают выпускники"), L("kurslar dizimi", "course list", "kurslar ro‘yxati", "перечень курсов")]),
 ("tr", "#4f46e5", L("Transkript", "Transcript", "Transkript", "Транскрипт"),
  L("Oqıwshınıń rásmiy bahalar dizimi. Hár sistema ushın kerekli bólimler basqasha.", "The student's official grade record. Each system needs different parts.", "O‘quvchining rasmiy baholar ro‘yxati. Har tizim uchun kerakli qismlar boshqacha.", "Официальная выписка оценок. Для каждой системы нужны свои разделы."),
  [L("IB: 6 pán + HL/SL + TOK/EE/CAS + boljawlı hám aqırǵı bahalar", "IB: 6 subjects + HL/SL + TOK/EE/CAS + predicted & final grades", "IB: 6 fan + HL/SL + TOK/EE/CAS + bashoratli va yakuniy baholar", "IB: 6 предметов + HL/SL + TOK/EE/CAS + прогноз и итог"), L("A-Level: AS/A2 nátiyjeleri, boljawlı bahalar, kengestiń atı", "A-Level: AS/A2 results, predicted grades, board named", "A-Level: AS/A2 natijalari, bashoratli baholar, kengash nomi", "A-Level: AS/A2, прогнозные оценки, название совета"), L("AP: AP kursları hám balları, GPA salmaq qaǵıydaları", "AP: AP courses & scores, GPA weighting rules", "AP: AP kurslari va ballari, GPA vazn qoidalari", "AP: курсы и баллы AP, правила веса в GPA")]),
 ("rc", "#be185d", L("Másláhátshiniń usınıs xatı", "Counsellor recommendation", "Maslahatchining tavsiyanomasi", "Рекомендация консультанта"),
  L("Úsh gáplik dúzilis:", "A three-sentence structure:", "Uch gaplik tuzilma:", "Структура из трёх предложений:"),
  [L("1 · Kontekst — mektepte hám sistemadaǵı ornı («IB toparında eń joqarı X%»)", "1 · Context — position in the school and system (“top X% of the IB cohort”)", "1 · Kontekst — maktabda va tizimdagi o‘rni («IB guruhida eng yuqori X%»)", "1 · Контекст — место в школе и системе («топ X% потока IB»)"),
   L("2 · Dálil — anıq akademiyalıq hám minez dálilleri (EE teması, IA sapası, sınaq emtixanında ósiw, AP 4–5)", "2 · Evidence — concrete academic and character evidence (EE topic, IA quality, mock improvement, AP 4–5)", "2 · Dalil — aniq akademik va xarakter dalillari (EE mavzusi, IA sifati, sinov imtihonida o‘sish, AP 4–5)", "2 · Доказательства — конкретные учебные и личные (тема EE, качество IA, рост на пробных, AP 4–5)"),
   L("3 · Keleshek — tańlanǵan qánigelik boyınsha múmkinshilik", "3 · Forward look — potential in the intended major", "3 · Kelajak — tanlangan mutaxassislik bo‘yicha imkoniyat", "3 · Перспектива — потенциал в выбранной специальности")]),
]

CMP = [  # comparison: label, IB, A-Level, AP
 (L("Tiykarǵı tekseriw noqatları", "Key checkpoints", "Asosiy tekshiruv nuqtalari", "Ключевые точки"), L("EE/TOK/CAS múddetleri + HL tańlawı", "EE/TOK/CAS milestones + HL choice", "EE/TOK/CAS muddatlari + HL tanlovi", "Сроки EE/TOK/CAS + выбор HL"), L("3 pán bekitiw + AS + boljawlı bahalar", "3 subjects locked + AS + predicted grades", "3 fan belgilash + AS + bashoratli baholar", "3 предмета + AS + прогнозные оценки"), L("AP satısı + may emtixanları + oray sheklewleri", "AP ladder + May exams + test-centre limits", "AP narvoni + may imtihonlari + markaz cheklovlari", "Лестница AP + май + ограничения центров")),
 (L("Oqıwshı ushın qáwipli qáteler", "Fatal mistakes", "O‘quvchi uchun xavfli xatolar", "Роковые ошибки"), L("Diplom shegarasına jetpew; nadurıs HL", "Diploma thresholds not met; wrong HL", "Diplom chegarasiga yetmaslik; noto‘g‘ri HL", "Пороги диплома не пройдены; неверные HL"), L("Pánler qánigelikke say emes; asırılǵan boljawlı bahalar", "Subjects don't meet the major; inflated predictions", "Fanlar mutaxassislikka mos emas; oshirilgan bashoratlar", "Предметы не под специальность; завышенные прогнозы"), L("Júdá kóp emtixan; transkriptte túsindirme joq", "Too many exams stacked; no rigour explanation", "Juda ko‘p imtihon; transkriptda izoh yo‘q", "Слишком много экзаменов; нет пояснения сложности")),
 (L("Universitet kóretuǵın hújjetler", "Documents universities see", "Universitet ko‘radigan hujjatlar", "Документы для вузов"), L("Boljawlı/aqırǵı ball + mektep profili", "Predicted/final scores + School Profile", "Bashoratli/yakuniy ball + maktab profili", "Прогноз/итог + профиль школы"), L("UCAS boljawlı bahaları + kenges nátiyjeleri", "UCAS predicted grades + board results", "UCAS bashoratli baholari + kengash natijalari", "Прогнозы UCAS + результаты совета"), L("Transkript (AP belgileri) + mektep profili", "Transcript (AP markers) + School Profile", "Transkript (AP belgilari) + maktab profili", "Транскрипт (AP) + профиль школы")),
 (L("Kim menen islesemiz", "Who we work with", "Kim bilan ishlaymiz", "С кем работаем"), L("IB koordinatorı, EE basshısı, CAS koordinatorı", "IB Coordinator, EE supervisor, CAS Coordinator", "IB koordinatori, EE rahbari, CAS koordinatori", "IB-координатор, руководитель EE, CAS-координатор"), L("Pán muǵallimleri, kenges penen baylanıs, UCAS administratorı", "Subject teachers, board liaison, UCAS administrator", "Fan o‘qituvchilari, kengash bilan aloqa, UCAS administratori", "Учителя, связь с советом, администратор UCAS"), L("AP koordinatorı, oqıw bólimi, College Board akkauntı", "AP Coordinator, academic office, College Board account", "AP koordinatori, o‘quv bo‘limi, College Board akkaunti", "AP-координатор, учебная часть, аккаунт College Board")),
 (L("Ata-analarǵa ne aytamız", "What we stress with parents", "Ota-onalarga nima deymiz", "Что подчёркиваем родителям"), L("Keńliktiń bahası + ózekti juwmaqlaw", "Cost of breadth + completing the core", "Kenglikning narxi + o‘zakni yakunlash", "Цена широты + выполнение ядра"), L("Erte baǵdar + pán talapları", "Early direction + subject requirements", "Erta yo‘nalish + fan talablari", "Раннее направление + требования к предметам"), L("Iykemlilik + quramalılıqtı kórsetiw", "Flexibility + showing rigour", "Moslashuvchanlik + murakkablikni ko‘rsatish", "Гибкость + демонстрация сложности")),
]

GOALS = [
 ("#0b5f78", L("Biliw", "Know", "Bilish", "Знать"), L("IB / A-Level / AP filosofiyasın, bahalaw dúzilisin hám diplomnıń oqıwshı, ata-ana hám qabıllaw xızmetkerleri ushın mánisin túsindire alıw.", "Explain each system's philosophy, assessment structure and what the diploma means to students, parents and admissions officers.", "IB / A-Level / AP falsafasi, baholash tuzilishi va diplomning o‘quvchi, ota-ona va qabul xodimlari uchun ma’nosini tushuntira olish.", "Объяснять философию, систему оценивания и значение диплома для учеников, родителей и приёмных комиссий.")),
 ("#4f46e5", L("Islew", "Do", "Bajarish", "Делать"), L("Sáykeslestiriw, boljawlı bahalar hám IA baqlawı, pán jolın dúziw, transkript hám mektep profili, usınıs xatları hám shártli usınıslar.", "Matching, predicted grades & IA tracking, course-path design, transcripts & School Profile, recommendations & conditional offers.", "Moslashtirish, bashoratli baholar va IA nazorati, fan yo‘lini tuzish, transkript va maktab profili, tavsiyanomalar va shartli takliflar.", "Подбор, прогнозные оценки и контроль IA, план предметов, транскрипт и профиль школы, рекомендации и условные предложения.")),
 ("#c2410c", L("Qollanıw", "Apply", "Qo‘llash", "Применять"), L("Úsh sistemanı Ózbekstan oqıwshılarınıń haqıyqıy jollarına baylanıstırıw (Ullı Britaniya/Evropa, Arqa Amerika, Gonkong/Singapur/Malayziya, Qıtay) — hár oqıwshıǵa bir reje.", "Map the three systems onto real pathways for Uzbek students (UK/Europe, North America, Hong Kong/Singapore/Malaysia, China) — one plan per student.", "Uchta tizimni O‘zbekiston o‘quvchilarining haqiqiy yo‘llariga bog‘lash (Buyuk Britaniya/Yevropa, Shimoliy Amerika, Gonkong/Singapur/Malayziya, Xitoy) — har o‘quvchiga bitta reja.", "Связать три системы с реальными путями узбекских учеников (Великобритания/Европа, Северная Америка, Гонконг/Сингапур/Малайзия, Китай) — один план на ученика.")),
]


def _svg(p, s=18):
    return (f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>')
I_TG = '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l12-9"/>'
I_X = '<path d="M18 6L6 18M6 6l12 12"/>'
I_OK = '<path d="M5 12.5l4.5 4.5L19 7"/>'
I_PAR = '<circle cx="9" cy="8" r="3"/><path d="M3 20v-1a5 5 0 0 1 5-5h2a5 5 0 0 1 5 5v1"/><circle cx="17.5" cy="9.5" r="2.2"/>'
I_CAP = '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>'
I_DOC = '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13h7M9 17h5"/>'


def _ibbar(i):
    """6 subjects x 7 points + 3 bonus = 45, drawn as blocks."""
    w = 12; g = 2; x = 0; out = ""
    for s in range(6):
        for k in range(7):
            out += f'<rect x="{x}" y="0" width="{w}" height="22" rx="3" fill="{C_IB}" fill-opacity="{0.55 + 0.06 * k:.2f}"/>'
            x += w + g
        out += f'<text x="{x - 7 * (w + g) + 3.5 * (w + g) - 1}" y="38" text-anchor="middle" font-size="11" fill="currentColor">{["1", "2", "3", "4", "5", "6"][s]}</text>'
        x += 6
    for k in range(3):
        out += f'<rect x="{x}" y="0" width="{w}" height="22" rx="3" fill="#d97706"/>'
        x += w + g
    out += f'<text x="{x - 1.5 * (w + g)}" y="38" text-anchor="middle" font-size="11" fill="currentColor">TOK+EE</text>'
    return (f'<figure class="cuibbar"><svg viewBox="-2 -2 {x + 6} 44" role="img" aria-label="6 × 7 + 3 = 45">{out}</svg>'
            f'<figcaption><b style="color:{C_IB}">6 × 7 = 42</b> + <b style="color:#d97706">3</b> = <b>45</b></figcaption></figure>')


I_LI = '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>'
I_SH = '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/>'
SH_P = L("Paydalı bolsa, dostlarıńız hám ata-analar menen bólisiń", "Found it useful? Share it with friends and parents", "Foydali bo‘lsa, do‘stlaringiz va ota-onalar bilan ulashing", "Полезно? Поделитесь с друзьями и родителями")
MORE = L("Basqa", "More", "Boshqa", "Ещё")


def share_bar(i, cls=""):
    """Share buttons: Telegram, WhatsApp, Facebook, X, LinkedIn, copy link, and the phone's own share menu (Instagram etc.)."""
    import news as NW
    from urllib.parse import quote
    url = NW.SITE + NW.LP[i] + SUB
    qu, qt = quote(url), quote(T["h"][i] + " — " + NAME[i])
    links = [("tg", "Telegram", f"https://t.me/share/url?url={qu}&text={qt}", NW._i("tg")),
             ("wa", "WhatsApp", f"https://wa.me/?text={qt}%20{qu}", NW._i("wa")),
             ("fb", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={qu}", NW._i("fb")),
             ("x", "X", f"https://twitter.com/intent/tweet?url={qu}&text={qt}", NW._i("x")),
             ("li", "LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={qu}", _svg(I_LI))]
    return (f'<div class="nshare cushare {cls}"><span>{NW.SHARE[i]}</span>'
            + "".join(f'<a class="ns-{k}" href="{h}" target="_blank" rel="noopener" aria-label="{lab}" title="{lab}">{ic}</a>' for k, lab, h, ic in links)
            + f'<button type="button" class="ns-ln" data-u="{url}" data-ok="{NW.COPIED[i]}" title="{NW.COPY[i]}" aria-label="{NW.COPY[i]}">{NW._i("ln")}</button>'
            + f'<button type="button" class="ns-more" data-u="{url}" data-t="{_html.escape(T["h"][i])}" title="{MORE[i]}" aria-label="{NW.SHARE[i]}: {MORE[i]}" hidden>{_svg(I_SH)}</button></div>')


# Explainer video (YouTube, StudyIB); order: kaa, en, uz, ru
VIDEO_ID = "rAl6Sr2PKVU"
H_VIDEO = ("Videoda: IB, A-Level hám AP — qaysısın tańlaw kerek?", "Video: IB vs A-Levels vs AP — which should you choose?",
           "Videoda: IB, A-Level va AP — qaysi birini tanlash kerak?", "Видео: IB, A-Level и AP — что выбрать?")
P_VIDEO = ("Úsh sistemanı qısqasha salıstırıwshı video (inglis tilinde, StudyIB kanalı).",
           "A short video comparing the three systems (StudyIB channel).",
           "Uchala tizimni qisqacha solishtiruvchi video (ingliz tilida, StudyIB kanali).",
           "Короткое видео со сравнением трёх систем (на английском, канал StudyIB).")


def video(i):
    return (f'<section class="cusec" id="video"><h2>{H_VIDEO[i]}</h2><p class="culead">{P_VIDEO[i]}</p>'
            f'<div class="tvideo"><iframe src="https://www.youtube-nocookie.com/embed/{VIDEO_ID}" title="{H_VIDEO[i]}" loading="lazy" '
            f'referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div></section>')


def body(i, up, href, tg="mr_successor"):
    esc = _html.escape
    # ---- hero
    sysmini = "".join(f'<div class="cuhs" style="--c:{c}">{_art(k, c, 72, 54)}<b>{n}</b></div>' for k, n, c, *_ in SYS)
    hero = (f'<div class="cuhero"><div class="cuht"><span class="cueb">{_svg(ICON[0], 16)} {T["eb"][i]}</span><h2>{T["h"][i]}</h2><p>{T["lead"][i]}</p>'
            f'<div class="cuhsys">{sysmini}</div></div>'
            f'<figure class="cuhph"><img src="{up}photos/school.webp" alt="" width="1200" height="800" loading="eager"></figure></div>'
            f'<div class="cuaud" role="tablist" aria-label="{esc(T["for_"][i])}"><span>{T["for_"][i]}</span>'
            f'<button type="button" role="tab" class="cuab" data-a="s" aria-selected="true">{_svg(I_PAR)}{T["aud_s"][i]}</button>'
            f'<button type="button" role="tab" class="cuab" data-a="t" aria-selected="false">{_svg(I_CAP)}{T["aud_t"][i]}</button></div>')

    # ================= STUDENTS & PARENTS =================
    cards = ""
    for k, n, c, one, ph, su, sc, kn in SYS:
        cards += (f'<article class="cusys" style="--c:{c}"><div class="cusyh">{_art(k, c)}<div><h3>{n}</h3><p class="cuone">{one[i]}</p></div></div>'
                  f'<dl><dt>{T["philo"][i]}</dt><dd>{ph[i]}</dd><dt>{T["suits"][i]}</dt><dd>{su[i]}</dd>'
                  f'<dt>{T["score"][i]}</dt><dd>{sc[i]}</dd><dt>{T["known"][i]}</dt><dd>{kn[i]}</dd></dl></article>')
    rc = ""
    for c, n, one, rows in ROUTES:
        dl = "".join(f'<dt>{k[i]}</dt><dd>{v[i]}</dd>' for k, v in rows)
        rc += f'<article class="cusys" style="--c:{c}"><div class="cusyh"><div><h3>{n[i]}</h3><p class="cuone">{one[i]}</p></div></div><dl>{dl}</dl></article>'
    s_r = f'<section class="cusec" id="routes"><h2>{T["r0"][i]}</h2><p class="culead">{T["r0p"][i]}</p><div class="cusyss">{rc}</div><p class="cunote">{T["r0n"][i]}</p></section>'
    s1 = f'<blockquote class="cusum"><p>{T["sum1"][i]}</p><b>{T["sum2"][i]}</b></blockquote><section class="cusec" id="systems"><h2>{T["s1"][i]}</h2><p class="culead">{T["s1p"][i]}</p><div class="cusyss">{cards}</div><p class="cunote">{T["note_us"][i]}</p></section>'

    th = "".join(f'<th scope="col" style="--c:{c}">{n}</th>' for k, n, c, *_ in SYS)
    tb = "".join(f'<tr><th scope="row">{r[0][i]}</th>' + "".join(f'<td>{x[i]}</td>' for x in r[1:]) + '</tr>' for r in ROWS)
    s2 = f'<section class="cusec"><h2>{T["s2"][i]}</h2><div class="cutw"><table class="cutab"><thead><tr><th></th>{th}</tr></thead><tbody>{tb}</tbody></table></div></section>'

    qs = ""
    for qn, (q, opts) in enumerate(QUIZ):
        ob = "".join(f'<button type="button" class="cuopt" data-q="{qn}" data-s="{",".join(map(str, s))}" aria-pressed="false">{o[i]}</button>' for o, s in opts)
        qs += f'<fieldset class="cuq"><legend><span>{qn + 1}</span>{q[i]}</legend><div class="cuopts">{ob}</div></fieldset>'
    names = {"ib": "IB DP", "al": "A-Level", "ap": "AP"}
    res = "".join(f'<div class="curs" data-k="{k}" hidden style="--c:{c}">{_art(k, c, 96, 72)}<div><small>{T["res"][i]}</small><b>{names[k]}</b><p>{WHY[k][i]}</p>'
                  f'<div class="cubars"></div></div></div>' for k, n, c, *_ in SYS)
    s3 = (f'<section class="cusec cufind" id="finder"><h2>{T["s3"][i]}</h2><p class="culead">{T["s3p"][i]}</p><div class="cuqs">{qs}</div>'
          f'<div class="cures" aria-live="polite"><p class="cuwait">{T["res_none"][i]}</p>{res}'
          f'<p class="btns cuagain" hidden><button type="button" class="btn s cureset">{T["again"][i]}</button><a class="btn p" href="https://t.me/{tg}" rel="noopener" target="_blank">{_svg(I_TG)} {T["talk"][i]}</a></p></div></section>')

    mh = "".join(f'<th scope="col" style="--c:{c}">{n}</th>' for k, n, c, *_ in SYS)
    mb = "".join(f'<tr><th scope="row">{m[0][i]}</th>' + "".join(f'<td><span class="cupill" style="--c:{c}">{(x[i] if isinstance(x, tuple) else x)}</span></td>' for x, c in zip(m[1:], (C_IB, C_AL, C_AP))) + '</tr>' for m in MAJORS)
    s4 = f'<section class="cusec"><h2>{T["s4"][i]}</h2><p class="culead">{T["s4p"][i]}</p><div class="cutw"><table class="cutab cumaj"><thead><tr><th>{T["major"][i]}</th>{mh}</tr></thead><tbody>{mb}</tbody></table></div></section>'

    rd = "".join(f'<li style="--c:{c}"><span class="cudot"></span><div><b>{w[i]}</b><p>{t[i]}</p></div></li>' for c, w, t in ROAD)
    s5 = f'<section class="cusec"><h2>{T["s5"][i]}</h2><p class="culead">{T["s5p"][i]}</p><ol class="curoad">{rd}</ol></section>'

    my = "".join(f'<li class="cumyth"><span class="cumn">0{k + 1}</span><p class="cumq">{q[i]}</p><p class="cuma"><b>{_svg(I_X, 15)} {T["false_"][i]}.</b> {a[i]}</p></li>' for k, (q, a) in enumerate(MYTHS))
    s6 = f'<section class="cusec"><h2>{T["s6"][i]}</h2><ol class="cumyths">{my}</ol></section>'

    fq = "".join(f'<details class="cufaq"><summary>{q[i]}</summary><p>{a[i]}</p></details>' for q, a in FAQ)
    s7 = f'<section class="cusec"><h2>{T["s7"][i]}</h2>{fq}</section>'

    part_s = f'<div class="cupart" data-a="s">{s1}{video(i)}{s_r}{s2}{s3}{s4}{s5}{s6}{s7}</div>'

    # ================= TEACHERS & COUNSELLORS =================
    shift = (f'<div class="cushift"><div class="cusf">{T["from_"][i]}</div><svg viewBox="0 0 60 24" width="60" height="24" aria-hidden="true"><path d="M2 12h50M42 4l10 8-10 8" fill="none" stroke="#d97706" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
             f'<div class="cust">{T["to_"][i]}</div></div>')
    gl = "".join(f'<li style="--c:{c}"><b>{h[i]}</b><p>{t[i]}</p></li>' for c, h, t in GOALS)
    t0 = (f'<section class="cusec"><h2>{T["t0"][i]}</h2><p class="culead">{T["t0p"][i]}</p>{shift}'
          f'<h3>{T["t6"][i]}</h3><ol class="cugoals">{gl}</ol></section>')

    tl = "".join(f'<li><b>{v}</b><span>{l[i]}</span></li>' for v, l in THRESH)
    opt = lambda vals, sel: "".join(f'<option{" selected" if str(v) == str(sel) else ""}>{v}</option>' for v in vals)
    rows = "".join(f'<tr><td><input type="text" value="{esc(n)}" aria-label="{T["subj"][i]} {k + 1}"></td>'
                   f'<td><select class="cul" aria-label="{T["lvl"][i]}">{opt(("HL", "SL"), lv)}</select></td>'
                   f'<td><select class="cug" aria-label="{T["grade"][i]}">{opt(range(7, 0, -1), g)}</select></td></tr>' for k, (n, lv, g) in enumerate(SUBJ_DEF))
    letters = ("A", "B", "C", "D", "E")
    checker = (f'<div class="cuchk"><h3>{T["chk"][i]}</h3><p class="culead">{T["chkp"][i]}</p><div class="cuchkg"><div class="cutw"><table class="cutab cuin">'
               f'<thead><tr><th>{T["subj"][i]}</th><th>{T["lvl"][i]}</th><th>{T["grade"][i]}</th></tr></thead><tbody>{rows}'
               f'<tr><td>TOK</td><td></td><td><select class="cutok" aria-label="TOK">{opt(letters, "B")}</select></td></tr>'
               f'<tr><td>Extended Essay</td><td></td><td><select class="cuee" aria-label="EE">{opt(letters, "B")}</select></td></tr></tbody></table></div>'
               f'<div class="cuout"><label class="cucas"><input type="checkbox" checked> {T["cas"][i]}</label><div class="cutot"><small>{T["total"][i]}</small><b>–</b><span>/ 45</span></div>'
               f'<p class="cuverd" aria-live="polite"></p><ul class="cuwhy"></ul></div></div></div>')
    ibact = "".join(f'<li>{x[i]}</li>' for x in IB_ACT)
    t1 = (f'<section class="cusec" id="ib"><h2><span class="cutag" style="--c:{C_IB}">IB DP</span> {T["t1"][i]}</h2><p class="culead">{T["t1p"][i]}</p>{_ibbar(i)}'
          f'<h3>{T["thr"][i]}</h3><ul class="cuthr">{tl}</ul><ul class="cuact" style="--c:{C_IB}">{ibact}</ul>{checker}</section>')

    bt = "".join(f'<tr><th scope="row" style="--c:{c}"><span class="cudotc"></span>{n}</th><td>{s[i]}</td><td>{se[i]}</td><td>{r[i]}</td></tr>' for n, s, se, r, c in BOARDS)
    mon = MON[i]
    calh = '<div class="cucal"><span></span>' + "".join(f'<span class="cumh">{m}</span>' for m in mon) + '</div>'
    calr = "".join(f'<div class="cucal"><b style="--c:{c}">{n}</b>' + "".join(f'<span class="cucell{" on" if m in ms else ""}" style="--c:{c}"></span>' for m in range(1, 13)) + '</div>' for n, c, ms in CAL)
    dl = '<div class="cucal cudl"><b>UCAS / Common App</b>' + "".join(
        f'<span class="cucell">' + "".join(f'<i title="{esc(l[i])}"></i>' for mm, l in DLN if mm == m) + '</span>' for m in range(1, 13)) + '</div>'
    dleg = "".join(f'<li><i></i>{mon[m - 1]}: {l[i]}</li>' for m, l in sorted(DLN))
    alact = "".join(f'<li>{x[i]}</li>' for x in AL_ACT)
    t2 = (f'<section class="cusec" id="alevel"><h2><span class="cutag" style="--c:{C_AL}">A-Level</span> {T["t2"][i]}</h2>'
          f'<h3>{T["boards"][i]}</h3><div class="cutw"><table class="cutab"><thead><tr><th></th><th>{T["b_str"][i]}</th><th>{T["b_ses"][i]}</th><th>{T["b_re"][i]}</th></tr></thead><tbody>{bt}</tbody></table></div>'
          f'<ul class="cuact" style="--c:{C_AL}">{alact}</ul>'
          f'<h3>{T["cal"][i]}</h3><p class="culead">{T["calp"][i]}</p><div class="cutw"><div class="cucalw">{calh}{calr}{dl}</div></div><ul class="cudleg">{dleg}</ul></section>')

    steps = "".join(f'<li style="--h:{60 + 40 * k}px"><div class="custep"><b>{g[i]}</b>' + "".join(f'<span>{x}</span>' for x in cs) + '</div></li>' for k, (g, cs) in enumerate(LADDER))
    tips = "".join(f'<li>{x[i]}</li>' for x in AP_TIPS)
    t3 = (f'<section class="cusec" id="ap"><h2><span class="cutag" style="--c:{C_AP}">AP</span> {T["t3"][i]}</h2><p class="culead">{T["t3p"][i]}</p>'
          f'<div class="cuscale">' + "".join(f'<span class="{c}"><b>{n}</b></span>' for n, c in ((1, ""), (2, ""), (3, "m"), (4, "h"), (5, "h"))) + '</div>'
          f'<h3>{T["ladder"][i]}</h3><ol class="culadder">{steps}</ol><ul class="cuact" style="--c:{C_AP}">{tips}</ul></section>')

    dc = ""
    for k, c, h, t, pts in DOCS:
        extra = f'<a class="btn s cusp" href="{up}school-profile/">{T["sp"][i]} →</a>' if k == "sp" else ""
        dc += (f'<article class="cudoc" style="--c:{c}"><div class="cudi">{_svg(I_DOC, 24)}</div><h3>{h[i]}</h3><p>{t[i]}</p>'
               f'<ul>' + "".join(f'<li>{x[i]}</li>' for x in pts) + f'</ul>{extra}</article>')
    t4 = f'<section class="cusec"><h2>{T["t4"][i]}</h2><div class="cudocs">{dc}</div></section>'

    ch = "".join(f'<th scope="col" style="--c:{c}">{n}</th>' for k, n, c, *_ in SYS)
    cb = "".join(f'<tr{" class=cufatal" if r is CMP[1] else ""}><th scope="row">{r[0][i]}</th>' + "".join(f'<td>{x[i]}</td>' for x in r[1:]) + '</tr>' for r in CMP)
    t5 = f'<section class="cusec"><h2>{T["t5"][i]}</h2><div class="cutw"><table class="cutab"><thead><tr><th>{T["act"][i]}</th>{ch}</tr></thead><tbody>{cb}</tbody></table></div></section>'

    part_t = f'<div class="cupart" data-a="t" hidden>{t0}{t1}{t2}{t3}{t4}{t5}</div>'

    cta = (f'<div class="cscta"><div><h2>{T["ask"][i]}</h2><p>{T["askp"][i]}</p></div><p class="btns">'
           f'<a class="btn p" href="https://t.me/{tg}" rel="noopener" target="_blank">{_svg(I_TG)} Telegram</a>'
           f'<a class="btn s" href="{href("counseling/")}">{T["csl"][i]} →</a></p></div>'
           f'<p class="cushp">{SH_P[i]}</p>' + share_bar(i, "cushb") + f'<p class="note cusrc">{T["src"][i]}</p>'
           + f'<div class="cucm">{__import__("news").comments(None, i, "2026-12-10-curricula")}</div>')

    fails = {k: v[i] for k, v in FAILS.items()}
    js = ("<script>(function(){"
          # audience tabs (remembered in the address: #teachers)
          "var ab=document.querySelectorAll('.cuab'),pt=document.querySelectorAll('.cupart');"
          "function aud(a,push){ab.forEach(function(b){b.setAttribute('aria-selected',b.dataset.a===a)});pt.forEach(function(p){p.hidden=p.dataset.a!==a});"
          "if(push)try{history.replaceState(null,'',a==='t'?'#teachers':location.pathname+location.search)}catch(e){}}"
          "ab.forEach(function(b){b.addEventListener('click',function(){aud(b.dataset.a,1)})});"
          "if(/^#(teachers|ib|alevel|ap)$/.test(location.hash)){aud('t');var h=document.querySelector(location.hash);if(h)setTimeout(function(){h.scrollIntoView()},50)}"
          # fit finder
          "var op=document.querySelectorAll('.cuopt'),ans={},rs=document.querySelectorAll('.curs'),wt=document.querySelector('.cuwait'),ag=document.querySelector('.cuagain'),K=['ib','al','ap'],N={ib:'IB',al:'A-Level',ap:'AP'};"
          "function fit(){var n=Object.keys(ans).length;if(n<4){rs.forEach(function(r){r.hidden=true});wt.hidden=false;ag.hidden=true;return}"
          "var s=[0,0,0];for(var q in ans){ans[q].split(',').forEach(function(v,j){s[j]+= +v})}var b=0;s.forEach(function(v,j){if(v>s[b])b=j});var mx=8;"
          "rs.forEach(function(r){var on=r.dataset.k===K[b];r.hidden=!on;if(on){r.querySelector('.cubars').innerHTML=K.map(function(k,j){return '<div><span>'+N[k]+'</span><i style=\"width:'+Math.round(s[j]/mx*100)+'%\"></i></div>'}).join('')}});"
          "wt.hidden=true;ag.hidden=false}"
          "op.forEach(function(o){o.addEventListener('click',function(){var q=o.dataset.q;document.querySelectorAll('.cuopt[data-q=\"'+q+'\"]').forEach(function(x){x.setAttribute('aria-pressed',x===o)});ans[q]=o.dataset.s;fit()})});"
          "document.querySelector('.cureset').addEventListener('click',function(){ans={};op.forEach(function(x){x.setAttribute('aria-pressed',false)});fit();document.getElementById('finder').scrollIntoView({behavior:'smooth'})});"
          # IB diploma checker
          f"var F={json_fails(fails)},ck=document.querySelector('.cuchk');"
          "function ib(){var g=[].map.call(ck.querySelectorAll('.cug'),function(s){return +s.value}),l=[].map.call(ck.querySelectorAll('.cul'),function(s){return s.value}),"
          "R={A:0,B:1,C:2,D:3,E:9},t=R[ck.querySelector('.cutok').value],e=R[ck.querySelector('.cuee').value],cas=ck.querySelector('.cucas input').checked,w=[];"
          "var bon=(t>3||e>3)?0:[3,3,2,2,1,0,0][t+e],tot=g.reduce(function(a,b){return a+b},0)+bon;"
          "var hl=[],sl=[];g.forEach(function(v,j){(l[j]==='HL'?hl:sl).push(v)});hl.sort(function(a,b){return b-a});"
          "if(hl.length<3||hl.length>4)w.push(F.nhl);"
          "var hs=hl.slice(0,3).reduce(function(a,b){return a+b},0),ss=sl.reduce(function(a,b){return a+b},0);"
          "if(tot<24)w.push(F.tot);if(g.indexOf(1)>-1)w.push(F.g1);if(g.filter(function(v){return v===2}).length>2)w.push(F.g2);"
          "if(g.filter(function(v){return v<=3}).length>3)w.push(F.g3);if(hl.length>=3&&hs<12)w.push(F.hl);"
          "if((sl.length===3&&ss<9)||(sl.length===2&&ss<5))w.push(F.sl);if(t>3||e>3)w.push(F.e);if(!cas)w.push(F.cas);"
          "ck.querySelector('.cutot b').textContent=tot;var v=ck.querySelector('.cuverd');v.className='cuverd '+(w.length?'no':'yes');"
          f"v.textContent=w.length?{json_str(T['bad'][i])}:{json_str(T['ok'][i])};"
          "ck.querySelector('.cuwhy').innerHTML=w.map(function(x){return '<li>'+x+'</li>'}).join('')}"
          "ck.addEventListener('change',ib);ib()"
          "})();</script>")
    sjs = ("<script>document.querySelectorAll('.cushare').forEach(function(w){var b=w.querySelector('.ns-ln'),m=w.querySelector('.ns-more');"
           "b.onclick=function(){var u=b.dataset.u;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){b.classList.add('ok');b.title=b.dataset.ok;setTimeout(function(){b.classList.remove('ok')},1800)}).catch(function(){prompt('',u)})};"
           "if(navigator.share){m.hidden=false;m.onclick=function(){navigator.share({title:m.dataset.t,url:m.dataset.u}).catch(function(){})}}})</script>")
    import course as _CRS  # lesson 1.1 of the counsellor course (course/)
    return _CRS.course_badge(i, href, "1.1") + hero + share_bar(i, "cusht") + part_s + part_t + _CRS.CQ.block(i, "1.1", href, (_CRS.LSUB, "next_")) + cta + js + sjs


def json_fails(d):
    import json
    return json.dumps(d, ensure_ascii=False)


def json_str(s):
    import json
    return json.dumps(s, ensure_ascii=False)
