# "Our path to CIS": explains the Council of International Schools (CIS) to teachers, students and parents (4 languages).
# Honest status: the school is APPLYING for CIS membership — it is NOT a member and NOT accredited.
# Update STAGE when a step is completed, and ELIG when a requirement is met.
# Facts checked against cois.org (About CIS, School Membership, International Accreditation, Cycle, Register) on 2026-11-29.
SUB = "cis/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("CIS: Xalıqaralıq mektepler keńesi", "CIS: Council of International Schools", "CIS: Xalqaro maktablar kengashi", "CIS: Совет международных школ")
DESC = L("Mektebimiz Xalıqaralıq mektepler keńesine (CIS) aǵza bolıwǵa arza beriwge tayarlanbaqta: CIS degen ne, aǵzalıq hám akkreditaciya jolı qanday hám bul oqıwshılarǵa ne beredi.",
         "Our school is applying to join the Council of International Schools (CIS): what CIS is, how membership and accreditation work, and what it means for students.",
         "Maktabimiz Xalqaro maktablar kengashi (CIS) a’zoligiga ariza bermoqda: CIS nima, a’zolik va akkreditatsiya qanday o‘tadi va bu o‘quvchilarga nima beradi.",
         "Наша школа подаёт заявку на вступление в Совет международных школ (CIS): что такое CIS, как проходят членство и аккредитация и что это даёт ученикам.")
STAGE = 0  # index in STEPS of the current step (0-based)

T = {
 "badge": L("Basqısh: aǵzalıqqa arza", "Stage: applying for membership", "Bosqich: a’zolikka ariza", "Этап: заявка на членство"),
 "hero_h": L("Xalıqaralıq mektepler keńesine jolımız", "Our path to the Council of International Schools", "Xalqaro maktablar kengashiga yo‘limiz", "Наш путь в Совет международных школ"),
 "hero_p": L("CIS — dúnya júzindegi mektepler hám universitetlerdiń xalıqaralıq birlespesi. Mektebimiz CIS aǵzalıǵına arza bermekte, keyin bolsa CIS xalıqaralıq akkreditaciyasına umtıladı.",
             "CIS is a worldwide community of schools and universities. Our school is applying for CIS membership, with the long-term goal of CIS International Accreditation.",
             "CIS — dunyo bo‘ylab maktablar va universitetlarning xalqaro hamjamiyati. Maktabimiz CIS a’zoligiga ariza bermoqda, keyinchalik esa CIS xalqaro akkreditatsiyasiga intiladi.",
             "CIS — всемирное сообщество школ и университетов. Наша школа подаёт заявку на членство в CIS, а в перспективе стремится к международной аккредитации CIS."),
 "honest": L("Itibar beriń: mektebimiz házirshe CIS aǵzası emes hám CIS akkreditaciyasınan ótken joq — biz arza berip atırmız. Hár bir jańa basqısh usı bette járiyalanadı.",
             "Please note: our school is not yet a CIS member and is not CIS accredited — we are applying. Each new step will be announced on this page.",
             "E’tibor bering: maktabimiz hozircha CIS a’zosi emas va CIS akkreditatsiyasidan o‘tmagan — biz ariza bermoqdamiz. Har bir yangi bosqich shu sahifada e’lon qilinadi.",
             "Обратите внимание: наша школа пока не является членом CIS и не аккредитована CIS — мы подаём заявку. О каждом новом этапе мы сообщим на этой странице."),
 "s1": L("mektep hám universitet", "schools and universities", "maktab va universitet", "школ и университетов"),
 "s2": L("mámleket", "countries", "davlat", "стран"),
 "s3": L("jıldan beri", "founded", "yildan beri", "год основания"),
 "src": L("Sanlar CIS maǵlıwmatları boyınsha (2026).", "Figures as published by CIS (2026).", "Raqamlar CIS ma’lumotlariga ko‘ra (2026).", "Данные CIS (2026)."),
 "what_h": L("CIS degen ne?", "What is CIS?", "CIS nima?", "Что такое CIS?"),
 "what_p": L("Xalıqaralıq mektepler keńesi (Council of International Schools, CIS) — 1949-jılı dúzilgen xalıqaralıq aǵzalıq shólkemi. Ol xalıqaralıq bilimlendiriw sapasın rawajlandıradı, mekteplerge xalıqaralıq akkreditaciya beredi hám mektep oqıwshıların dúnya universitetleri menen baylanıstıradı.",
             "The Council of International Schools (CIS) is an international membership organisation founded in 1949. It works to improve the quality of international education, awards international accreditation to schools, and connects school students with universities around the world.",
             "Xalqaro maktablar kengashi (Council of International Schools, CIS) — 1949-yilda tashkil etilgan xalqaro a’zolik tashkiloti. U xalqaro ta’lim sifatini rivojlantiradi, maktablarga xalqaro akkreditatsiya beradi va maktab o‘quvchilarini dunyo universitetlari bilan bog‘laydi.",
             "Совет международных школ (Council of International Schools, CIS) — международная организация, основанная в 1949 году. Она развивает качество международного образования, проводит международную аккредитацию школ и помогает ученикам связаться с университетами по всему миру."),
 "more": L("CIS rásmiy saytı", "CIS official website", "CIS rasmiy sayti", "Официальный сайт CIS"),
 "two_h": L("Aǵzalıq hám akkreditaciya — eki túrli basqısh", "Membership and accreditation — two different steps", "A’zolik va akkreditatsiya — ikki xil bosqich", "Членство и аккредитация — два разных шага"),
 "mem_h": L("CIS aǵzalıǵı", "CIS membership", "CIS a’zoligi", "Членство в CIS"),
 "mem_p": L("Birinshi qádem. CIS komandası mekteptiń aǵzalıq talaplarına sáykesligin tekseredi (orında yamasa onlayn). Aǵza mektep CIS tarmaǵına, kásiplik rawajlanıw imkaniyatlarına hám universitetler menen baylanısqa iye boladı.",
             "The first step. A CIS team checks (in person or online) that the school meets the membership criteria. Member schools join the CIS network and gain professional development and links with universities.",
             "Birinchi qadam. CIS jamoasi maktab a’zolik talablariga mosligini tekshiradi (joyida yoki onlayn). A’zo maktab CIS tarmog‘iga, kasbiy rivojlanish imkoniyatlariga va universitetlar bilan aloqaga ega bo‘ladi.",
             "Первый шаг. Команда CIS проверяет (на месте или онлайн), соответствует ли школа критериям членства. Школа-член входит в сеть CIS, получает возможности профессионального развития и связь с университетами."),
 "acc_h": L("CIS xalıqaralıq akkreditaciyası", "CIS International Accreditation", "CIS xalqaro akkreditatsiyasi", "Международная аккредитация CIS"),
 "acc_p": L("Keyingi, uzaq múddetli maqset. Tek CIS aǵzası bolǵan mektepler qatnasa aladı. Mektep xalıqaralıq standartlar boyınsha óz-ózin úyrenedi, sońınan xalıqaralıq ekspertler toparı bahalaydı.",
             "The next, long-term goal. Only CIS member schools can take part. The school studies itself against international standards, and then a team of international peer evaluators reviews it.",
             "Keyingi, uzoq muddatli maqsad. Faqat CIS a’zosi bo‘lgan maktablar qatnasha oladi. Maktab xalqaro standartlar bo‘yicha o‘zini o‘rganadi, so‘ngra xalqaro ekspertlar guruhi baholaydi.",
             "Следующая, долгосрочная цель. Участвовать могут только школы — члены CIS. Школа изучает себя по международным стандартам, затем её оценивает команда международных экспертов-коллег."),
 "fw_h": L("CIS akkreditaciyası neni bahalaydı?", "What does CIS accreditation look at?", "CIS akkreditatsiyasi nimani baholaydi?", "Что оценивает аккредитация CIS?"),
 "fw_p": L("CIS standartları úsh ólshemge bólingen 18 standarttan turadı. Olar «tiykar» — mekteptiń maqseti, ámeliyatı hám rejelestiriwi ústine qurıladı.",
           "The CIS framework has 18 standards organised in three dimensions. They are built on a foundation of “Cornerstone” expectations: the school’s purpose, practices and planning.",
           "CIS standartlari uch o‘lchovga bo‘lingan 18 ta standartdan iborat. Ular «poydevor» — maktabning maqsadi, amaliyoti va rejalashtirishi ustiga quriladi.",
           "Рамка CIS включает 18 стандартов в трёх измерениях. Они опираются на «краеугольные» ожидания: цель школы, её практику и планирование."),
 "fw_top": L("Xalıqaralıq akkreditaciya", "International accreditation", "Xalqaro akkreditatsiya", "Международная аккредитация"),
 "fw_n": L("18 standart · 3 ólshem", "18 standards · 3 dimensions", "18 standart · 3 o‘lchov", "18 стандартов · 3 измерения"),
 "fw_base": L("Tiykar: Maqset · Ámeliyat · Rejelestiriw", "Foundation: Purpose · Practices · Planning", "Poydevor: Maqsad · Amaliyot · Rejalashtirish", "Основа: Цель · Практика · Планирование"),
 "steps_h": L("Aǵzalıqtan akkreditaciyaǵa shekemgi jol", "The journey from membership to accreditation", "A’zolikdan akkreditatsiyagacha yo‘l", "Путь от членства к аккредитации"),
 "now": L("Házir usı jerdemiz", "We are here", "Hozir shu yerdamiz", "Мы здесь"),
 "done": L("Orınlandı", "Done", "Bajarildi", "Выполнено"),
 "m": L("Aǵzalıq", "Membership", "A’zolik", "Членство"),
 "a": L("Akkreditaciya", "Accreditation", "Akkreditatsiya", "Аккредитация"),
 "elig_h": L("Akkreditaciyaǵa jazılıw talapları", "Requirements to register for accreditation", "Akkreditatsiyaga ro‘yxatdan o‘tish talablari", "Требования для регистрации на аккредитацию"),
 "elig_p": L("CIS akkreditaciyasına jazılıw ushın mektep tómendegi talaplarǵa juwap beriwi kerek. Biziń jaǵdayımız:",
             "To register for CIS International Accreditation, a school must meet these requirements. Where we stand:",
             "CIS akkreditatsiyasiga ro‘yxatdan o‘tish uchun maktab quyidagi talablarga javob berishi kerak. Bizning holatimiz:",
             "Чтобы зарегистрироваться на аккредитацию CIS, школа должна соответствовать этим требованиям. Наше положение:"),
 "yes": L("Bar", "Met", "Bor", "Выполнено"),
 "wip": L("Islenbekte", "In progress", "Jarayonda", "В процессе"),
 "fee_h": L("CIS tólemleri (2026)", "CIS fees (2026)", "CIS to‘lovlari (2026)", "Взносы CIS (2026)"),
 "fee_p": L("Bul tólemlerdi mekteptiń ózi CIS-ke tóleydi. Tómendegi muǵdarlar CIS rásmiy saytında 2026-jıl 1-yanvardan dekabrge shekem ámeldegi dep kórsetilgen; olar jılda ózgeriwi múmkin.",
            "These fees are paid by the school to CIS. The amounts below are published on the CIS website as valid from 1 January to December 2026 and may change each year.",
            "Bu to‘lovlarni maktabning o‘zi CISga to‘laydi. Quyidagi miqdorlar CIS rasmiy saytida 2026-yil 1-yanvardan dekabrgacha amalda deb ko‘rsatilgan; ular har yili o‘zgarishi mumkin.",
            "Эти взносы школа платит CIS. Суммы ниже опубликованы на сайте CIS как действующие с 1 января по декабрь 2026 года и могут меняться ежегодно."),
 "fee_m": L("Aǵzalıq", "Membership", "A’zolik", "Членство"),
 "fee_a": L("Akkreditaciya (tek aǵzalar ushın)", "Accreditation (members only)", "Akkreditatsiya (faqat a’zolar uchun)", "Аккредитация (только для членов)"),
 "fee_vat": L("Akkreditaciya tólemleri (€2 140 hám €4 350) QQS-tı (VAT) qospaǵanda kórsetilgen.", "The accreditation fees (€2,140 and €4,350) exclude VAT.", "Akkreditatsiya to‘lovlari (€2 140 va €4 350) QQS (VAT)siz ko‘rsatilgan.", "Взносы за аккредитацию (€2 140 и €4 350) указаны без НДС."),
 "fee_src": L("Derek: CIS rásmiy saytı, «Membership Fees» beti.", "Source: CIS official website, “Membership Fees” page.", "Manba: CIS rasmiy sayti, «Membership Fees» sahifasi.", "Источник: официальный сайт CIS, страница «Membership Fees»."),
 "why_h": L("Bul ne ushın kerek?", "Why does it matter?", "Bu nima uchun kerak?", "Зачем это нужно?"),
 "cg_h": L("CIS hám Cognia", "CIS and Cognia", "CIS va Cognia", "CIS и Cognia"),
 "cg_p": L("Mektebimiz Cognia (AQSh) akkreditaciyasına da tayarlanbaqta. Bular eki bólek shólkem hám eki bólek process: biri ekinshisin almastırmaydı, mektep ekewine de iye bola aladı.",
           "Our school is also preparing for Cognia (USA) accreditation. These are two separate organisations and two separate processes: one does not replace the other, and a school can hold both.",
           "Maktabimiz Cognia (AQSh) akkreditatsiyasiga ham tayyorlanmoqda. Bular ikki alohida tashkilot va ikki alohida jarayon: biri ikkinchisini almashtirmaydi, maktab ikkalasiga ham ega bo‘lishi mumkin.",
           "Наша школа также готовится к аккредитации Cognia (США). Это две разные организации и два отдельных процесса: одна не заменяет другую, и у школы могут быть обе."),
 "cg_go": L("Cognia jolımız", "Our Cognia journey", "Cognia yo‘limiz", "Наш путь к Cognia"),
 "faq_h": L("Kóp beriletuǵın sorawlar", "Frequently asked questions", "Ko‘p beriladigan savollar", "Частые вопросы"),
 "contact_h": L("Sorawlarıńız bar ma?", "Have a question?", "Savollaringiz bormi?", "Есть вопросы?"),
 "contact_p": L("CIS boyınsha mektep másláhátshisine jazıń.", "Write to the school counselor about CIS.", "CIS bo‘yicha maktab maslahatchisiga yozing.", "Пишите школьному консультанту по вопросам CIS."),
 "goals": L("Xalıqaralıq maqsetlerimiz", "Our international goals", "Xalqaro maqsadlarimiz", "Наши международные цели"),
}

STATS = [("1600+", "s1"), ("~120", "s2"), ("1949", "s3")]

PILLARS = [  # colour, icon, title, text
 ("#2563eb", '<path d="M12 3l8 4v5c0 5-3.500 8-8 9-4.500-1-8-4-8-9V7z"/><path d="M9 12l2 2 4-4"/>',
  L("Basshılıq principleri", "Guiding Principles", "Yo‘naltiruvchi tamoyillar", "Руководящие принципы"),
  L("Mektep missiyası, qádiriyatları hám basqarıwı", "Mission, values and how the school is led", "Maktab missiyasi, qadriyatlari va boshqaruvi", "Миссия, ценности и управление школой")),
 ("#047857", '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
  L("Oqıtıw hám úyreniw", "Learning", "Ta’lim va o‘rganish", "Обучение"),
  L("Oqıtıw sapası, bahalaw hám oqıwshılardıń rawajlanıwı", "Teaching quality, assessment and student progress", "O‘qitish sifati, baholash va o‘quvchilar rivoji", "Качество преподавания, оценивание и прогресс учеников")),
 ("#d97706", '<path d="M12 21s-7-4.500-7-10a4 4 0 0 1 7-2.600A4 4 0 0 1 19 11c0 5.500-7 10-7 10z"/>',
  L("Saw-salamatlıq hám qáwipsizlik", "Well-being", "Farovonlik va xavfsizlik", "Благополучие"),
  L("Oqıwshılardıń qáwipsizligi, densawlıǵı hám qollap-quwatlanıwı", "Students’ safety, health and support", "O‘quvchilar xavfsizligi, sog‘lig‘i va qo‘llab-quvvatlanishi", "Безопасность, здоровье и поддержка учеников")),
]

STEPS = [  # phase ("m"/"a"), title, text, duration
 ("m", L("Aǵzalıqqa arza", "Membership application", "A’zolikka ariza", "Заявка на членство"),
  L("Mektep CIS penen baylanısıp, aǵzalıqqa arza beredi.", "The school contacts CIS and applies for membership.", "Maktab CIS bilan bog‘lanib, a’zolikka ariza beradi.", "Школа связывается с CIS и подаёт заявку на членство."), None),
 ("m", L("Aǵzalıq tekseriwi", "Membership review visit", "A’zolik tekshiruvi", "Проверка для членства"),
  L("CIS komandası mekteptiń aǵzalıq talaplarına sáykesligin orında yamasa onlayn tekseredi.", "A CIS team checks, in person or online, that the school meets the membership criteria.", "CIS jamoasi maktab a’zolik talablariga mosligini joyida yoki onlayn tekshiradi.", "Команда CIS проверяет на месте или онлайн, соответствует ли школа критериям членства."), None),
 ("m", L("CIS aǵzası", "CIS member school", "CIS a’zosi", "Школа — член CIS"),
  L("Mektep CIS tarmaǵına qosıladı: kásiplik rawajlanıw, universitetler menen baylanıs hám aǵzalar katalogı.", "The school joins the CIS network: professional development, links with universities and the member directory.", "Maktab CIS tarmog‘iga qo‘shiladi: kasbiy rivojlanish, universitetlar bilan aloqa va a’zolar katalogi.", "Школа входит в сеть CIS: профессиональное развитие, связь с университетами и каталог членов."), None),
 ("a", L("Akkreditaciyaǵa jazılıw", "Registering for accreditation", "Akkreditatsiyaga ro‘yxatdan o‘tish", "Регистрация на аккредитацию"),
  L("Aǵza mektep talaplarǵa juwap berse, akkreditaciyaǵa jazıladı hám CIS penen «Tiykar sáwbetlerin» baslaydı.", "A member school that meets the requirements registers and begins “Cornerstone Conversations” with CIS.", "A’zo maktab talablarga javob bersa, akkreditatsiyaga ro‘yxatdan o‘tadi va CIS bilan «Poydevor suhbatlari»ni boshlaydi.", "Школа-член, отвечающая требованиям, регистрируется и начинает с CIS «краеугольные беседы»."), None),
 ("a", L("Tayarlıq bahalawı", "Preparatory Evaluation", "Tayyorgarlik baholashi", "Подготовительная оценка"),
  L("CIS ekspertleri mektepke kelip, akkreditaciyaǵa tayarlıǵın tastıyıqlaydı hám óz-ózin úyreniw rejesin kelisedi.", "CIS evaluators visit, confirm the school is ready and agree a plan for the self-study.", "CIS ekspertlari maktabga kelib, akkreditatsiyaga tayyorligini tasdiqlaydi va o‘zini o‘rganish rejasini kelishadi.", "Эксперты CIS посещают школу, подтверждают готовность и согласуют план самоизучения."),
  L("≈ 3 kún", "≈ 3 days", "≈ 3 kun", "≈ 3 дня")),
 ("a", L("Óz-ózin úyreniw", "Self-study", "O‘zini o‘rganish", "Самоизучение"),
  L("Mektep CIS standartlarına baylanıslı 2–4 rawajlanıw baǵdarın ámelge asıradı hám dálillerin tapsıradı.", "The school carries out 2–4 development initiatives linked to the CIS standards and submits the evidence.", "Maktab CIS standartlariga bog‘liq 2–4 ta rivojlanish yo‘nalishini amalga oshiradi va dalillarini topshiradi.", "Школа реализует 2–4 проекта развития по стандартам CIS и представляет доказательства."), None),
 ("a", L("Ekspertler toparınıń bahalawı", "Team Evaluation", "Ekspertlar guruhi baholashi", "Оценка командой экспертов"),
  L("Xalıqaralıq ekspertler sabaqlardı kóredi, jámiyetshilik penen sóylesedi hám mekteptiń rawajlanıwın tastıyıqlaydı.", "International peer evaluators visit lessons, talk with the school community and validate the school’s progress.", "Xalqaro ekspertlar darslarni kuzatadi, jamoa bilan suhbatlashadi va maktab rivojini tasdiqlaydi.", "Международные эксперты посещают уроки, беседуют с сообществом школы и подтверждают её прогресс."),
  L("≈ 4 kún", "≈ 4 days", "≈ 4 kun", "≈ 4 дня")),
 ("a", L("Akkreditaciya sheshimi", "Accreditation decision", "Akkreditatsiya qarori", "Решение об аккредитации"),
  L("CIS sheshim qabıl etedi; sońınan mektep úzliksiz rawajlanıwdı dawam ettiredi.", "CIS makes its decision; the school then continues its cycle of improvement.", "CIS qaror qabul qiladi; so‘ngra maktab uzluksiz rivojlanishni davom ettiradi.", "CIS принимает решение; затем школа продолжает цикл развития."), None),
]

ELIG = [  # met?, title
 (False, L("Mektep CIS aǵzası bolıwı kerek", "The school must be a CIS member", "Maktab CIS a’zosi bo‘lishi kerak", "Школа должна быть членом CIS")),
 (True, L("Keminde eki tolıq oqıw jılı islegen bolıwı kerek (biz 2022-jıldan beri isleymiz)", "At least two full academic years in operation (we opened in 2022)", "Kamida ikki to‘liq o‘quv yili ishlagan bo‘lishi kerak (biz 2022-yildan beri ishlaymiz)", "Не менее двух полных учебных лет работы (мы работаем с 2022 года)")),
 (True, L("Úzliksiz rawajlanıwǵa umtılıw", "Commitment to continuous school improvement", "Uzluksiz rivojlanishga intilish", "Стремление к постоянному развитию")),
 (True, L("Pútkil mektep processke qatnasadı — bir bólimi ǵana emes", "The whole school takes part — not just one section", "Butun maktab jarayonda qatnashadi — faqat bir qismi emas", "Участвует вся школа, а не её часть")),
 (False, L("CIS aǵzalıq standartları hám etika kodeksine ámel etiw", "Following the CIS Membership Standards and Code of Ethics", "CIS a’zolik standartlari va etika kodeksiga amal qilish", "Соблюдение стандартов членства и Кодекса этики CIS")),
]

FEES = [  # group, amount, title, note
 ("m", "€4 500", L("Arza hám tanısıw tólemi", "Application & engagement fee", "Ariza va tanishuv to‘lovi", "Взнос за заявку и знакомство"),
  L("Bir mártelik. Arzanı kórip shıǵıw hám mektep jámiyetshiligi menen onlayn tanısıw ushrasıwın óz ishine aladı.", "One-time. Covers processing the application and a virtual engagement visit with the school community.", "Bir martalik. Arizani ko‘rib chiqish va maktab jamoasi bilan onlayn tanishuv uchrashuvini o‘z ichiga oladi.", "Разовый. Включает рассмотрение заявки и онлайн-встречу с сообществом школы.")),
 ("m", "€500 / €3 430", L("Jıllıq aǵzalıq tólemi", "Annual membership fee", "Yillik a’zolik to‘lovi", "Ежегодный членский взнос"),
  L("Oqıwshılar sanına baylanıslı: 0–250 oqıwshı — €500; 251 hám onnan kóp — €3 430.", "Depends on enrolment: 0–250 students — €500; 251 or more — €3,430.", "O‘quvchilar soniga bog‘liq: 0–250 o‘quvchi — €500; 251 va undan ko‘p — €3 430.", "Зависит от числа учеников: 0–250 — €500; 251 и более — €3 430.")),
 ("a", "€2 140", L("Akkreditaciyaǵa jazılıw tólemi", "Accreditation registration fee", "Akkreditatsiyaga ro‘yxatdan o‘tish to‘lovi", "Регистрационный взнос за аккредитацию"),
  L("Bir mártelik; akkreditaciya processin rásmiy baslaydı.", "One-time; formally starts the accreditation process.", "Bir martalik; akkreditatsiya jarayonini rasman boshlaydi.", "Разовый; официально начинает процесс аккредитации.")),
 ("a", "€4 350", L("Jıllıq akkreditaciya tólemi", "Annual accreditation fee", "Yillik akkreditatsiya to‘lovi", "Ежегодный взнос за аккредитацию"),
  L("Jazılıw tólemi menen birge esapqa jazıladı.", "Invoiced together with the registration fee.", "Ro‘yxatdan o‘tish to‘lovi bilan birga hisobga yoziladi.", "Выставляется вместе с регистрационным взносом.")),
 ("a", "+", L("Ekspertlerdiń kelip-ketiw shıǵınları", "Evaluator visit costs", "Ekspertlar tashrifi xarajatlari", "Расходы на визиты экспертов"),
  L("Tayarlıq hám topar bahalawı mektepte ótse: jol, saqtandırıw, qonaq úy, viza hám awqatlanıw.", "If the Preparatory or Team Evaluation is on campus: travel, insurance, accommodation, visas and meals.", "Tayyorgarlik va guruh baholashi maktabda o‘tsa: yo‘l, sug‘urta, mehmonxona, viza va ovqatlanish.", "Если подготовительная или командная оценка проходит в школе: дорога, страховка, проживание, визы и питание.")),
]

WHY = [  # colour, icon, title, text
 ("#2563eb", '<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>', L("Oqıwshılar ushın", "For students", "O‘quvchilar uchun", "Для учеников"),
  L("CIS aǵzalıǵı oqıwshılardı dúnya júzindegi CIS aǵzası universitetlerdiń qabıllaw xızmetkerleri menen baylanıstıradı.", "CIS membership connects students with admission officers at CIS member universities worldwide.", "CIS a’zoligi o‘quvchilarni dunyo bo‘ylab CIS a’zosi bo‘lgan universitetlarning qabul xodimlari bilan bog‘laydi.", "Членство в CIS связывает учеников с приёмными комиссиями университетов — членов CIS по всему миру.")),
 ("#047857", '<path d="M4 19V5a2 2 0 0 1 2-2h12v18H6a2 2 0 0 1-2-2z"/><path d="M8 7h6M8 11h6"/>', L("Muǵallimler ushın", "For teachers", "O‘qituvchilar uchun", "Для учителей"),
  L("Barlıq xızmetkerler ushın kásiplik rawajlanıw hám dúnyadaǵı mektepler menen tájiriybe almasıw.", "Professional development for all staff and exchange of practice with schools around the world.", "Barcha xodimlar uchun kasbiy rivojlanish va dunyo maktablari bilan tajriba almashish.", "Профессиональное развитие для всех сотрудников и обмен опытом со школами мира.")),
 ("#d97706", '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.500"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500M15 15c2.500 0 4.500 1.500 5 4"/>', L("Ata-analar ushın", "For parents", "Ota-onalar uchun", "Для родителей"),
  L("Mektep xalıqaralıq talaplar boyınsha sırttan tekserilip, ashıq túrde rawajlanatuǵınına isenim.", "Confidence that the school is reviewed externally against international criteria and improves openly.", "Maktab xalqaro talablar bo‘yicha tashqaridan tekshirilib, ochiq rivojlanayotganiga ishonch.", "Уверенность, что школа проходит внешнюю проверку по международным критериям и открыто развивается.")),
 ("#7c3aed", '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.500 2.700 3.800 5.700 3.800 9s-1.300 6.300-3.800 9c-2.500-2.700-3.800-5.700-3.800-9S9.500 5.700 12 3z"/>', L("Mektep ushın", "For the school", "Maktab uchun", "Для школы"),
  L("Dúnya mektepleri hám universitetleri tarmaǵına qosılıw hám xalıqaralıq standartlar boyınsha rawajlanıw.", "Joining a global network of schools and universities and growing against international standards.", "Dunyo maktablari va universitetlari tarmog‘iga qo‘shilish va xalqaro standartlar bo‘yicha rivojlanish.", "Вступление в мировую сеть школ и университетов и развитие по международным стандартам.")),
]

FAQ = [
 (L("Mektep házir CIS aǵzası ma?", "Is the school a CIS member now?", "Maktab hozir CIS a’zosimi?", "Школа уже член CIS?"),
  L("Yaq. Biz aǵzalıqqa arza berip atırmız. Aǵza bolǵanımızda bul bette hám jańalıqlarda xabar beremiz.", "No. We are applying for membership. When we become a member, we will announce it here and in the news.", "Yo‘q. Biz a’zolikka ariza bermoqdamiz. A’zo bo‘lganimizda shu sahifada va yangiliklarda xabar beramiz.", "Нет. Мы подаём заявку на членство. Когда станем членом, сообщим здесь и в новостях.")),
 (L("Aǵzalıq penen akkreditaciyanıń parqı nede?", "What is the difference between membership and accreditation?", "A’zolik va akkreditatsiyaning farqi nimada?", "Чем членство отличается от аккредитации?"),
  L("Aǵzalıq — CIS tarmaǵına kiriw. Akkreditaciya — aǵza mekteplerge arnalǵan, xalıqaralıq standartlar boyınsha tereń bahalaw. Aldın aǵza bolıw kerek.", "Membership means joining the CIS network. Accreditation is a deeper evaluation against international standards, open only to member schools. Membership comes first.", "A’zolik — CIS tarmog‘iga kirish. Akkreditatsiya — a’zo maktablar uchun xalqaro standartlar bo‘yicha chuqur baholash. Avval a’zo bo‘lish kerak.", "Членство — это вступление в сеть CIS. Аккредитация — более глубокая оценка по международным стандартам, доступная только членам. Сначала нужно стать членом.")),
 (L("Sabaqlar yamasa imtixanlar ózgere me?", "Will lessons or exams change?", "Darslar yoki imtihonlar o‘zgaradimi?", "Изменятся ли уроки или экзамены?"),
  L("Yaq. Mámleketlik oqıw baǵdarlaması saqlanadı. CIS mekteptiń qalay isleytuǵının hám rawajlanıwın bahalaydı.", "No. The national curriculum stays. CIS looks at how the school works and improves.", "Yo‘q. Davlat o‘quv dasturi saqlanadi. CIS maktab qanday ishlashi va rivojlanishini baholaydi.", "Нет. Государственная программа сохраняется. CIS оценивает, как школа работает и развивается.")),
 (L("Bul qansha waqıt aladı?", "How long does it take?", "Bu qancha vaqt oladi?", "Сколько времени это займёт?"),
  L("Aǵzalıqtan akkreditaciya sheshimine shekem ádette bir neshe jıl kerek boladı. Hár bir basqısh juwmaqlanǵanda bul betti jańalaymız.", "From membership to an accreditation decision usually takes several years. We will update this page as each step is completed.", "A’zolikdan akkreditatsiya qarorigacha odatda bir necha yil kerak bo‘ladi. Har bir bosqich yakunlanganda bu sahifani yangilaymiz.", "От членства до решения об аккредитации обычно проходит несколько лет. Мы будем обновлять страницу после каждого этапа.")),
]


def body(i, up, href, email, svg):
    stats = "".join(f'<div><b>{n}</b><span>{T[k][i]}</span></div>' for n, k in STATS)
    pillars = "".join(f'<div class="cxpil" style="--c:{c}"><span class="cgi">{svg(ic, 24)}</span><b>{t[i]}</b><small>{p[i]}</small></div>' for c, ic, t, p in PILLARS)
    steps, phase = "", None
    for k, (ph, t, p, d) in enumerate(STEPS):
        if ph != phase:
            phase = ph
            steps += f'<li class="cxph cxp-{ph}"><span>{T[ph][i]}</span></li>'
        st = "done" if k < STAGE else "now" if k == STAGE else ""
        tag = f'<em class="cgtag now">{T["now"][i]}</em>' if st == "now" else f'<em class="cgtag">{T["done"][i]}</em>' if st == "done" else ""
        dur = f'<em class="cxdur">{d[i]}</em>' if d else ""
        steps += f'<li class="cgstep cxs-{ph} {st}"><span class="cgn">{"✓" if st == "done" else k + 1}</span><div><h3>{t[i]} {dur} {tag}</h3><p>{p[i]}</p></div></li>'
    elig = "".join(f'<li class="{"ok" if ok else "wip"}"><span class="cgem" aria-hidden="true">{"✓" if ok else "…"}</span><b>{t[i]}</b><em>{T["yes"][i] if ok else T["wip"][i]}</em></li>' for ok, t in ELIG)
    fees = ""
    for g in ("m", "a"):
        fees += f'<div class="cxfg cxs-{g}"><h3>{T["fee_" + g][i]}</h3><div class="cxfees">' + "".join(
            f'<div class="card cxfee"><b>{amt}</b><h4>{t[i]}</h4><p>{n[i]}</p></div>' for gg, amt, t, n in FEES if gg == g) + '</div></div>'
    why = "".join(f'<div class="card cgwhy" style="--c:{c}"><span class="cgi">{svg(ic, 26)}</span><h3>{t[i]}</h3><p>{p[i]}</p></div>' for c, ic, t, p in WHY)
    faq = "".join(f'<details class="card cgfaq"><summary>{q[i]}</summary><p>{a[i]}</p></details>' for q, a in FAQ)
    return (f'<div class="cghero cxhero"><div><span class="cgbadge">{T["badge"][i]}</span><h2>{T["hero_h"][i]}</h2><p>{T["hero_p"][i]}</p></div>'
            f'<div class="cxstats">{stats}</div></div>'
            f'<p class="cgnote">{T["honest"][i]}</p>'
            f'<div class="card cgwhat"><h2>{T["what_h"][i]}</h2><p>{T["what_p"][i]}</p>'
            f'<p><a href="https://www.cois.org/" rel="noopener" target="_blank">{T["more"][i]} ↗</a> <small class="note">· {T["src"][i]}</small></p></div>'
            f'<h2>{T["two_h"][i]}</h2><div class="cxtwo">'
            f'<div class="card cxm"><span class="cxno">1</span><h3>{T["mem_h"][i]}</h3><p>{T["mem_p"][i]}</p></div>'
            f'<span class="cxarr" aria-hidden="true">→</span>'
            f'<div class="card cxa"><span class="cxno">2</span><h3>{T["acc_h"][i]}</h3><p>{T["acc_p"][i]}</p></div></div>'
            f'<h2>{T["fw_h"][i]}</h2><p>{T["fw_p"][i]}</p>'
            f'<div class="cxfw"><div class="cxroof"><b>{T["fw_top"][i]}</b><small>{T["fw_n"][i]}</small></div>'
            f'<div class="cxpils">{pillars}</div><div class="cxbase">{T["fw_base"][i]}</div></div>'
            f'<h2>{T["steps_h"][i]}</h2><ol class="cgsteps cxsteps">{steps}</ol>'
            f'<h2>{T["elig_h"][i]}</h2><p class="note">{T["elig_p"][i]}</p><ul class="cgreqs">{elig}</ul>'
            f'<h2>{T["fee_h"][i]}</h2><p>{T["fee_p"][i]}</p>{fees}<p class="note">{T["fee_vat"][i]} {T["fee_src"][i]} '
            f'<a href="https://www.cois.org/about-cis/membership-fees" rel="noopener" target="_blank">cois.org ↗</a></p>'
            f'<h2>{T["why_h"][i]}</h2><div class="cgwhys">{why}</div>'
            f'<div class="card cglink cxcg"><span class="cgi">★</span><div><b>{T["cg_h"][i]}</b><p>{T["cg_p"][i]}</p></div>'
            f'<a class="btn s" href="{href("cognia/")}">{T["cg_go"][i]} →</a></div>'
            f'<h2>{T["faq_h"][i]}</h2><div class="cgfaqs">{faq}</div>'
            f'<div class="card ofcta cgcta"><div><h3>{T["contact_h"][i]}</h3><p>{T["contact_p"][i]}</p><p><a href="mailto:{email}">{email}</a></p></div>'
            f'<div class="btns"><a class="btn p" href="{href("international/")}">{T["goals"][i]} →</a></div></div>')
