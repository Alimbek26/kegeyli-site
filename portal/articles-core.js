/* ===== Articles: shared by the portal (articles.html) and the website (articles/) =====
   CATS: the 10 categories — emoji, colour, name and one-line description in kaa / en / uz / ru.
   AUD: who an article is for. The text itself is Markdown, shown with BLOG.md() from blog-core.js. */
var ART = (function () {
  var CATS = {
    study: ['📚', '#2563eb', ['Oqıw usılları', 'Study skills', 'O‘qish usullari', 'Навыки учёбы'],
      ['Qalay nátiyjeli oqıw, este saqlaw hám waqıttı durıs bólistiriw.', 'How to study well, remember more and plan your time.', 'Qanday samarali o‘qish, eslab qolish va vaqtni to‘g‘ri taqsimlash.', 'Как учиться эффективно, лучше запоминать и планировать время.']],
    exams: ['📝', '#7c3aed', ['Imtixanlarǵa tayarlıq', 'Exam preparation', 'Imtihonlarga tayyorgarlik', 'Подготовка к экзаменам'],
      ['DTM, IELTS, SAT, milliy sertifikat hám olimpiadalarǵa tayarlıq qollanbaları.', 'Guides for DTM, IELTS, SAT, national certificates and olympiads.', 'DTM, IELTS, SAT, milliy sertifikat va olimpiadalarga tayyorgarlik qo‘llanmalari.', 'Пособия по DTM, IELTS, SAT, национальным сертификатам и олимпиадам.']],
    university: ['🎓', '#0b5f78', ['Universitetke kiriw', 'University admission', 'Universitetga kirish', 'Поступление в вуз'],
      ['Baǵdar tańlaw, hújjetler, grant hám universitetke kiriw basqıshları.', 'Choosing a field, documents, grants and the steps of admission.', 'Yo‘nalish tanlash, hujjatlar, grant va universitetga kirish bosqichlari.', 'Выбор направления, документы, гранты и этапы поступления.']],
    abroad: ['🌍', '#0e7490', ['Shet elde oqıw', 'Study abroad', 'Chet elda o‘qish', 'Учёба за рубежом'],
      ['Shet el universitetleri, stipendiyalar, esse hám arza beriw.', 'Universities abroad, scholarships, essays and applications.', 'Chet el universitetlari, stipendiyalar, esse va ariza topshirish.', 'Зарубежные вузы, стипендии, эссе и подача заявок.']],
    career: ['🧭', '#c2410c', ['Kásip tańlaw', 'Careers', 'Kasb tanlash', 'Выбор профессии'],
      ['Kásipler dúnyası, qızıǵıwshılıqtı tabıw hám bolajaqqa jol.', 'The world of jobs, finding your interests and planning your path.', 'Kasblar olami, qiziqishingizni topish va kelajak yo‘li.', 'Мир профессий, поиск своих интересов и путь в будущее.']],
    science: ['🔬', '#15803d', ['Ilim hám texnologiya', 'Science & technology', 'Fan va texnologiya', 'Наука и технологии'],
      ['Tábiyiy pánler, tájiriybeler hám jańa texnologiyalar ápiwayı tilde.', 'Science, experiments and new technology in plain words.', 'Tabiiy fanlar, tajribalar va yangi texnologiyalar oddiy tilda.', 'Наука, опыты и новые технологии простым языком.']],
    languages: ['🗣️', '#be185d', ['Til úyreniw', 'Language learning', 'Til o‘rganish', 'Изучение языков'],
      ['Inglis, orıs hám basqa tillerdi úyreniw usılları hám resursları.', 'Ways and resources to learn English, Russian and other languages.', 'Ingliz, rus va boshqa tillarni o‘rganish usullari va resurslari.', 'Способы и ресурсы для изучения английского, русского и других языков.']],
    wellbeing: ['🌱', '#0d9488', ['Densawlıq hám psixologiya', 'Wellbeing', 'Salomatlik va psixologiya', 'Здоровье и психология'],
      ['Stresske qarsı turıw, uyqı, dıqqat hám sergek turmıs.', 'Handling stress, sleep, focus and a healthy life.', 'Stressga qarshi turish, uyqu, diqqat va sog‘lom turmush.', 'Как справляться со стрессом, сон, внимание и здоровый образ жизни.']],
    digital: ['💻', '#4338ca', ['Cifrlı kónlikpeler', 'Digital skills', 'Raqamli ko‘nikmalar', 'Цифровые навыки'],
      ['Kompyuter, programmalastırıw, internette qáwipsizlik hám AI.', 'Computers, coding, online safety and AI.', 'Kompyuter, dasturlash, internetda xavfsizlik va sun’iy intellekt.', 'Компьютер, программирование, безопасность в интернете и ИИ.']],
    parents: ['👨‍👩‍👧', '#a16207', ['Ata-analar ushın', 'For parents', 'Ota-onalar uchun', 'Для родителей'],
      ['Balanıń oqıwına qalay járdem beriw hám mektep penen birge islew.', 'How to support your child’s learning and work with the school.', 'Farzandingiz o‘qishiga qanday yordam berish va maktab bilan hamkorlik.', 'Как помочь ребёнку в учёбе и сотрудничать со школой.']]
  };
  var AUD = {
    all: ['Hámme ushın', 'For everyone', 'Hamma uchun', 'Для всех'],
    g5_8: ['5–8-klasslar', 'Grades 5–8', '5–8-sinflar', '5–8 классы'],
    g9_11: ['9–11-klasslar', 'Grades 9–11', '9–11-sinflar', '9–11 классы'],
    parents: ['Ata-analar', 'Parents', 'Ota-onalar', 'Родители'],
    teachers: ['Muǵallimler', 'Teachers', 'O‘qituvchilar', 'Учителя']
  };
  var LI = { kaa: 0, en: 1, uz: 2, ru: 3 };
  function c(k) { return CATS[k] || CATS.study; }
  return {
    CATS: CATS, AUD: AUD,
    catName: function (k, lang) { return c(k)[2][LI[lang] || 0]; },
    catDesc: function (k, lang) { return c(k)[3][LI[lang] || 0]; },
    catIcon: function (k) { return c(k)[0]; },
    catColor: function (k) { return c(k)[1]; },
    audName: function (k, lang) { return (AUD[k] || AUD.all)[LI[lang] || 0]; }
  };
})();
if (typeof module !== 'undefined') module.exports = ART;
