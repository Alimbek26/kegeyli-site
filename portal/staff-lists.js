// Made by: python3 _src/stafflive.py lists > portal/staff-lists.js. Do not edit by hand. Order: Karakalpak, English, Uzbek, Russian.
const STFL = {
  subj: {
    math: ["Matematika", "Mathematics", "Matematika", "Математика"],
    eng: ["Ingliz tili", "English", "Ingliz tili", "Английский язык"],
    phys: ["Fizika", "Physics", "Fizika", "Физика"],
    chem: ["Ximiya", "Chemistry", "Kimyo", "Химия"],
    bio: ["Biologiya", "Biology", "Biologiya", "Биология"],
    inf: ["Informatika", "Computer science", "Informatika", "Информатика"],
    rob: ["Robototexnika", "Robotics", "Robototexnika", "Робототехника"],
    kaa: ["Qaraqalpaq tili hám ádebiyatı", "Karakalpak language and literature", "Qoraqalpoq tili va adabiyoti", "Каракалпакский язык и литература"],
    uzb: ["Ózbek tili (mámleketlik til)", "Uzbek (state language)", "O‘zbek tili (davlat tili)", "Узбекский язык (государственный)"],
    rus: ["Rus tili", "Russian", "Rus tili", "Русский язык"],
    hist: ["Tariyx", "History", "Tarix", "История"],
    geo: ["Geografiya", "Geography", "Geografiya", "География"],
    art: ["Súwretlew óneri (ART)", "Art", "Tasviriy san’at (ART)", "Изобразительное искусство (ART)"],
    pe: ["Dene tárbiyası", "Physical education", "Jismoniy tarbiya", "Физическая культура"],
    cqt: ["Shaqırıwǵa shekemgi baslanǵısh tayarlıq", "Pre-conscription training", "Chaqiruvga qadar boshlang‘ich tayyorgarlik", "Допризывная подготовка"],
    tarb: ["Tárbiya", "Character education", "Tarbiya", "Воспитание"]
  },
  role: {
    director: ["Mektep direktorı", "School Director", "Maktab direktori", "Директор школы"],
    dep_edu: ["Direktordıń oqıw isleri boyınsha orınbasarı", "Deputy Director for Academic Affairs", "Direktorning o‘quv ishlari bo‘yicha o‘rinbosari", "Заместитель директора по учебной работе"],
    dep_econ: ["Direktordıń xojalıq isleri boyınsha orınbasarı", "Deputy Director for Facilities", "Direktorning xo‘jalik ishlari bo‘yicha o‘rinbosari", "Заместитель директора по хозяйственной части"],
    adviser: ["Mektep másláhátshisi", "School Counselor", "Maktab maslahatchisi", "Школьный консультант"],
    psych: ["Psixolog", "Psychologist", "Psixolog", "Психолог"],
    cqt_head: ["Shaqırıwǵa shekemgi baslanǵısh tayarlıq basshısı", "Head of Pre-conscription Training", "Chaqiruvga qadar boshlang‘ich tayyorgarlik rahbari", "Руководитель допризывной подготовки"],
    librarian: ["Kitapxanashı", "Librarian", "Kutubxonachi", "Библиотекарь"],
    accountant: ["Buxgalter", "Accountant", "Buxgalter", "Бухгалтер"],
    hr: ["Kadrlar boyınsha qánige", "HR Specialist", "Kadrlar bo‘yicha mutaxassis", "Специалист по кадрам"],
    dep_spirit: ["Direktordıń ruwxıylıq hám aǵartıwshılıq isleri boyınsha orınbasarı", "Deputy Director for Spiritual and Educational Affairs", "Direktorning ma’naviy-ma’rifiy ishlar bo‘yicha o‘rinbosari", "Заместитель директора по духовно-просветительской работе"]
  },
  cat: {
    high: ["Joqarı kategoriya", "Highest category", "Oliy toifa", "Высшая категория"],
    first: ["Birinshi kategoriya", "First category", "1-toifa", "Первая категория"],
    second: ["Ekinshi kategoriya", "Second category", "2-toifa", "Вторая категория"],
    spec: ["Qánige", "Specialist", "Mutaxassis", "Специалист"]
  },
  uni: {
    ksu: ["Qaraqalpaq mámleketlik universiteti", "Karakalpak State University", "Qoraqalpoq davlat universiteti", "Каракалпакский государственный университет"],
    nspi: ["Nókis mámleketlik pedagogikalıq institutı", "Nukus State Pedagogical Institute", "Nukus davlat pedagogika instituti", "Нукусский государственный педагогический институт"],
    nuu: ["Ózbekstan milliy universiteti", "National University of Uzbekistan", "O‘zbekiston milliy universiteti", "Национальный университет Узбекистана"],
    uzswlu: ["Ózbekstan mámleketlik jáhán tilleri universiteti", "Uzbekistan State World Languages University", "O‘zbekiston davlat jahon tillari universiteti", "Узбекский государственный университет мировых языков"]
  },
  spec: {
    math: ["Matematika", "Mathematics", "Matematika", "Математика"],
    eng_lit: ["Inglis tili hám ádebiyatı", "English language and literature", "Ingliz tili va adabiyoti", "Английский язык и литература"],
    foreign_eng: ["Shet tili hám ádebiyatı (inglis tili)", "Foreign language and literature (English)", "Xorijiy til va adabiyoti (ingliz tili)", "Иностранный язык и литература (английский)"],
    art_eng: ["Súwretlew óneri hám injenerlik grafikası", "Fine arts and engineering graphics", "Tasviriy san’at va muhandislik grafikasi", "Изобразительное искусство и инженерная графика"],
    phys: ["Fizika", "Physics", "Fizika", "Физика"],
    bioorg: ["Bioorganikalıq ximiya, tábiyiy hám fiziologiyalıq aktiv birikpeler ximiyası", "Bioorganic chemistry and chemistry of natural and physiologically active compounds", "Bioorganik kimyo, tabiiy va fiziologik faol birikmalar kimyosi", "Биоорганическая химия, химия природных и физиологически активных соединений"],
    phil_kaa: ["Filologiya hám tillerdi oqıtıw: qaraqalpaq tili", "Philology and language teaching: Karakalpak", "Filologiya va tillarni o‘qitish: qoraqalpoq tili", "Филология и преподавание языков: каракалпакский язык"],
    math_inf: ["Matematika hám informatika", "Mathematics and computer science", "Matematika va informatika", "Математика и информатика"],
    method_sci: ["Anıq hám tábiyiy pánlerdi oqıtıw metodikası", "Methods of teaching exact and natural sciences", "Aniq va tabiiy fanlarni o‘qitish metodikasi", "Методика преподавания точных и естественных наук"],
    bio: ["Biologiya", "Biology", "Biologiya", "Биология"],
    pe: ["Dene tárbiyası", "Physical education", "Jismoniy madaniyat", "Физическая культура"],
    edu_theory: ["Tálim hám tárbiya teoriyası hám metodikası", "Theory and methods of education", "Ta’lim va tarbiya nazariyasi va metodikasi", "Теория и методика обучения и воспитания"],
    hist: ["Tariyx", "History", "Tarix", "История"],
    inf_method: ["Informatika oqıtıw metodikası", "Methods of teaching computer science", "Informatika o‘qitish metodikasi", "Методика преподавания информатики"],
    uzb_lit: ["Ózbek tili hám ádebiyatı", "Uzbek language and literature", "O‘zbek tili va adabiyoti", "Узбекский язык и литература"],
    phil_eng: ["Filologiya: inglis tili", "Philology: English", "Filologiya: ingliz tili", "Филология: английский язык"],
    appl_math: ["Ámeliy matematika hám informatika", "Applied mathematics and computer science", "Amaliy matematika va informatika", "Прикладная математика и информатика"],
    kaa_lit: ["Qaraqalpaq tili hám ádebiyatı", "Karakalpak language and literature", "Qoraqalpoq tili va adabiyoti", "Каракалпакский язык и литература"],
    chem: ["Ximiya", "Chemistry", "Kimyo", "Химия"],
    guide_eng: ["Gid-awdarmashılıq iskerligi (inglis tili)", "Tour guiding and translation (English)", "Gid hamrohligi va tarjimonlik faoliyati (ingliz tili)", "Сопровождение гида и переводческая деятельность (английский)"],
    phil_rus: ["Filologiya hám tillerdi oqıtıw: rus tili", "Philology and language teaching: Russian", "Filologiya va tillarni o‘qitish: rus tili", "Филология и преподавание языков: русский язык"],
    bio_method: ["Biologiya oqıtıw metodikası", "Methods of teaching biology", "Biologiya o‘qitish metodikasi", "Методика преподавания биологии"],
    nat_idea: ["Milliy ideya, ruwxıylıq tiykarları hám huqıq tálimi", "National idea, spirituality and law education", "Milliy g‘oya, ma’naviyat asoslari va huquq ta’limi", "Национальная идея, основы духовности и правовое образование"],
    math_method: ["Matematika oqıtıw metodikası", "Methods of teaching mathematics", "Matematika o‘qitish metodikasi", "Методика преподавания математики"],
    it_edu: ["Tálimde informaciyalıq texnologiyalar", "Information technology in education", "Ta’limda axborot texnologiyalari", "Информационные технологии в образовании"],
    geo: ["Geografiya", "Geography", "Geografiya", "География"],
    ling_uzb: ["Lingvistika (ózbek tili)", "Linguistics (Uzbek)", "Lingvistika (o‘zbek tili)", "Лингвистика (узбекский язык)"]
  },
  deg: {
    ba: ["bakalavriat", "Bachelor's", "bakalavriat", "бакалавриат"],
    ma: ["magistratura", "Master's", "magistratura", "магистратура"]
  }
};
