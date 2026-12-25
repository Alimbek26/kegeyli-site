# Course-style parts of the counsellor course (course/): a short check at the end of each lesson, progress on the course
# page, and the Module 1 final test (course/test/) with a certificate request. Prefix for styles: cq- (style.css).
# Questions live in coursequiz_data.py. Progress is kept only in the reader's browser (localStorage "kqm_course_v1");
# a passed module test is saved with anon course_result_save() (portal/sql/67-course-certs.sql). The certificate is only for the
# WHOLE course: when the admin marks the course complete (course_set), the page offers course_cert_request() (needs a saved
# pass of every module) → notice to the admins → issued in the certificate desk (template "course") → shows on verify/.
# Adding Module 2: its questions + a test page with its own module id ("m2") and progress key, and course_set(['m1','m2'], …).
# The answers are in the page, so the test can be cheated: that is why every certificate is approved by a person.
import json
import html as _html
import coursequiz_data as QD

SUB_TEST = "course/test/"
PASS = 12          # of len(QD.FINAL) == 15 → 80 %
LESSON_KEYS = ("1.1", "1.2", "1.4")
L = lambda a, b, c, d: (a, b, c, d)
LANGS = ("kaa", "en", "uz", "ru")

TNAME = L("1-modul: juwmaqlawshı test", "Module 1: final test", "1-modul: yakuniy test", "Модуль 1: итоговый тест")
TDESC = L("Másláhátshiler kursınıń 1-modulı boyınsha 15 sorawlı test. 12 hám onnan joqarı durıs juwap — sertifikat alıw ushın arza beriwge boladı.",
          "A 15-question test on Module 1 of the counsellor course. Score 12 or more and you can request a certificate.",
          "Maslahatchilar kursining 1-moduli bo‘yicha 15 savollik test. 12 va undan ko‘p to‘g‘ri javob — sertifikat olish uchun ariza berish mumkin.",
          "Тест из 15 вопросов по модулю 1 курса для консультантов. 12 и более правильных ответов — можно запросить сертификат.")

T = dict(
 chk=L("Ózińizdi tekseriń", "Check your understanding", "O‘zingizni tekshiring", "Проверьте себя"),
 chk_p=L("Sabaq boyınsha 5 soraw. Juwaptı tańlań — túsindirme birden shıǵadı. Nátiyje kurs betinde saqlanadı (tek usı brauzerde).",
         "5 questions on this lesson. Pick an answer and the explanation appears at once. Your result is saved on the course page (in this browser only).",
         "Dars bo‘yicha 5 savol. Javobni tanlang — izoh darhol chiqadi. Natija kurs sahifasida saqlanadi (faqat shu brauzerda).",
         "5 вопросов по уроку. Выберите ответ — объяснение появится сразу. Результат сохранится на странице курса (только в этом браузере)."),
 les=L("Sabaq", "Lesson", "Dars", "Урок"),
 ok=L("Durıs.", "Correct.", "To‘g‘ri.", "Верно."),
 no=L("Nadurıs.", "Not quite.", "Noto‘g‘ri.", "Не совсем."),
 score=L("Nátiyje: {s} / {t}", "Your score: {s} / {t}", "Natija: {s} / {t}", "Результат: {s} / {t}"),
 again=L("Qaytadan", "Try again", "Qaytadan", "Ещё раз"),
 next_=L("Keyingi sabaq →", "Next lesson →", "Keyingi dars →", "Следующий урок →"),
 to_test=L("Juwmaqlawshı testke →", "Go to the final test →", "Yakuniy testga →", "К итоговому тесту →"),
 good=L("Jaqsı! Sabaq ózlestirildi.", "Well done — lesson complete.", "Yaxshi! Dars o‘zlashtirildi.", "Отлично — урок пройден."),
 weak=L("Túsindirmelerdi oqıp, sabaqtıń tiyisli bólimine qaytıń.", "Read the explanations and revisit those parts of the lesson.", "Izohlarni o‘qing va darsning tegishli qismiga qayting.", "Прочитайте объяснения и вернитесь к этим частям урока."),
 # practice tests on the course page
 p_h=L("Ámeliy testler", "Practice tests", "Amaliy testlar", "Тренировочные тесты"),
 p_p=L("Sabaqlardı bekkemlew ushın. Hár saparı sorawlar bankinen tosınnan jańa toplam shıǵadı — juwap bergennen keyin túsindirme birden kórinedi. Nátiyjeler progresske hám sertifikatqa tásir etpeydi.",
       "To lock in what you learned. Each time a new random set comes from the question bank, and the explanation appears right after you answer. Practice scores don't count for progress or the certificate.",
       "Darslarni mustahkamlash uchun. Har safar savollar bankidan tasodifiy yangi to‘plam chiqadi — javob bergandan keyin izoh darhol ko‘rinadi. Natijalar progress va sertifikatga ta’sir qilmaydi.",
       "Чтобы закрепить уроки. Каждый раз из банка вопросов выпадает новый случайный набор, объяснение появляется сразу после ответа. Тренировочные результаты не влияют на прогресс и сертификат."),
 p_mix=L("Aralas: barlıq sabaqlar", "Mixed: all lessons", "Aralash: barcha darslar", "Микс: все уроки"),
 p_n=L("{n} soraw · bankte {t}", "{n} questions · {t} in the bank", "{n} savol · bankda {t}", "{n} вопросов · в банке {t}"),
 p_best=L("Eń jaqsı: {s}/{t}", "Best: {s}/{t}", "Eng yaxshi: {s}/{t}", "Лучший: {s}/{t}"),
 p_new=L("Jańa sorawlar", "New questions", "Yangi savollar", "Новые вопросы"),
 # hub
 prog=L("Sizdiń progresińiz", "Your progress", "Sizning progressingiz", "Ваш прогресс"),
 prog_n=L("{d} / {t} qádem", "{d} of {t} steps", "{d} / {t} qadam", "{d} из {t} шагов"),
 st_no=L("Baslanbaǵan", "Not started", "Boshlanmagan", "Не начат"),
 st_done=L("✓ Tekseriw: {s}/{t}", "✓ Check: {s}/{t}", "✓ Tekshiruv: {s}/{t}", "✓ Проверка: {s}/{t}"),
 st_pass=L("✓ Tapsırıldı: {s}/{t}", "✓ Passed: {s}/{t}", "✓ Topshirildi: {s}/{t}", "✓ Сдан: {s}/{t}"),
 st_fail=L("Eń jaqsı: {s}/{t} — qaytadan urınıń", "Best: {s}/{t} — try again", "Eng yaxshi: {s}/{t} — qayta urining", "Лучший: {s}/{t} — попробуйте ещё"),
 prog_note=L("Progress tek usı brauzerde saqlanadı — kirisiw kerek emes.", "Progress is kept in this browser only — no sign-in needed.", "Progress faqat shu brauzerda saqlanadi — kirish shart emas.", "Прогресс хранится только в этом браузере — входить не нужно."),
 final_h=L("1-modul testi", "Module 1 test", "1-modul testi", "Тест модуля 1"),
 final_p=L("15 soraw, 12 durıs juwap (80%) — tapsırıldı. Nátiyjeni saqlań: kurs sertifikatı pútkil kurs tamamlanǵannan keyin beriledi.",
           "15 questions; 12 correct (80%) passes. Save your result: the course certificate is given after the whole course.",
           "15 savol, 12 to‘g‘ri javob (80%) — topshirildi. Natijani saqlang: kurs sertifikati butun kurs tugagandan keyin beriladi.",
           "15 вопросов, 12 верных (80%) — сдан. Сохраните результат: сертификат выдаётся после всего курса."),
 final_b=L("Testti baslaw", "Start the test", "Testni boshlash", "Начать тест"),
 # test page
 t_eb=L("Kurs · 1-modul", "Course · Module 1", "Kurs · 1-modul", "Курс · модуль 1"),
 t_lead=L("1.1 hám 1.2-sabaqlardıń tiykarǵı ideyaları boyınsha 15 soraw. Barlıq sorawlarǵa juwap beriń, keyin «Tekseriw» túymesin basıń. Sorawlar hám juwaplar tártibi hár saparı ózgeredi.",
          "15 questions on the key ideas of Lessons 1.1 and 1.2. Answer them all, then press “Check my answers”. The order of questions and answers changes every time.",
          "1.1 va 1.2-darslarning asosiy g‘oyalari bo‘yicha 15 savol. Barcha savollarga javob bering, keyin «Tekshirish» tugmasini bosing. Savollar va javoblar tartibi har safar o‘zgaradi.",
          "15 вопросов по главным идеям уроков 1.1 и 1.2. Ответьте на все и нажмите «Проверить». Порядок вопросов и ответов каждый раз меняется."),
 r1=L("15 soraw", "15 questions", "15 savol", "15 вопросов"),
 r2=L("12 durıs = tapsırıldı", "12 correct = pass", "12 to‘g‘ri = topshirildi", "12 верных = сдан"),
 r3=L("Qayta tapsırıw sheklenbegen", "Unlimited retries", "Qayta topshirish cheklanmagan", "Пересдача без ограничений"),
 r4=L("Shama menen 15 minut", "About 15 minutes", "Taxminan 15 daqiqa", "Около 15 минут"),
 before=L("Testten aldın", "Before the test", "Testdan oldin", "Перед тестом"),
 before_p=L("Sabaqlardı oqıp, olardıń aqırındaǵı tekseriwlerdi orınlań. Bul májbúriy emes, biraq járdem beredi.",
            "Read the lessons and do the check at the end of each one. It is not required, but it helps.",
            "Darslarni o‘qing va ularning oxiridagi tekshiruvlarni bajaring. Bu majburiy emas, lekin yordam beradi.",
            "Прочитайте уроки и пройдите проверку в конце каждого. Это не обязательно, но помогает."),
 answered=L("Juwap berildi: {n} / {t}", "Answered: {n} / {t}", "Javob berildi: {n} / {t}", "Отвечено: {n} / {t}"),
 submit=L("Juwaplardı tekseriw", "Check my answers", "Javoblarni tekshirish", "Проверить ответы"),
 passed=L("Qutlıqlaymız — test tapsırıldı!", "Congratulations — you passed!", "Tabriklaymiz — test topshirildi!", "Поздравляем — тест сдан!"),
 failed=L("Bul saparı jetpedi: {p} durıs juwap kerek. Túsindirmelerdi oqıp, qaytadan urınıń.", "Not this time: you need {p} correct. Read the explanations and try again.", "Bu safar yetmadi: {p} ta to‘g‘ri javob kerak. Izohlarni o‘qib, qayta urining.", "Пока не хватило: нужно {p} верных. Прочитайте объяснения и попробуйте снова."),
 # saving a module result, then (when the whole course is finished) the certificate request
 c_h=L("1-modul nátiyjeńizdi saqlań", "Save your Module 1 result", "1-modul natijangizni saqlang", "Сохраните результат модуля 1"),
 c_p=L("Sertifikat pútkil kurs tamamlanǵannan keyin beriledi. Hár modul testin tapsırǵanda nátiyjeńizdi usı forma arqalı saqlań — ol aqırında esapqa alınadı. Kurs juwmaqlanǵanda usı jerde sertifikat ushın arza túymesi payda boladı.",
       "The certificate is given after the whole course. Each time you pass a module test, save your result with this form — it counts at the end. When the course is finished, a button to request the certificate appears here.",
       "Sertifikat butun kurs tugagandan keyin beriladi. Har bir modul testini topshirganda natijangizni shu forma orqali saqlang — u oxirida hisobga olinadi. Kurs yakunlanganda shu yerda sertifikat so‘rash tugmasi paydo bo‘ladi.",
       "Сертификат выдаётся после всего курса. Сдав тест модуля, сохраните результат через эту форму — он будет учтён в конце. Когда курс завершится, здесь появится кнопка запроса сертификата."),
 f_name=L("Tolıq atıńız (sertifikatta qalay jazılsa)", "Full name (exactly as on the certificate)", "To‘liq ismingiz (sertifikatda qanday yozilsa)", "Полное имя (как в сертификате)"),
 f_org=L("Mektep yamasa mákeme", "School or organisation", "Maktab yoki tashkilot", "Школа или организация"),
 f_role=L("Lawazımıńız", "Your role", "Lavozimingiz", "Ваша роль"),
 f_city=L("Qala / rayon", "City / district", "Shahar / tuman", "Город / район"),
 f_contact=L("Baylanıs: Telegram, telefon yamasa e-mail", "Contact: Telegram, phone or email", "Aloqa: Telegram, telefon yoki e-mail", "Контакт: Telegram, телефон или e-mail"),
 f_lang=L("Sertifikat tili", "Certificate language", "Sertifikat tili", "Язык сертификата"),
 f_ok=L("Mektep bul maǵlıwmatlardı kurs nátiyjesi hám sertifikat ushın saqlawına razıman.", "I agree that the school keeps these details for my course result and certificate.", "Maktab bu ma’lumotlarni kurs natijasi va sertifikat uchun saqlashiga roziman.", "Я согласен(на), что школа хранит эти данные для результата курса и сертификата."),
 f_send=L("Nátiyjeni saqlaw", "Save my result", "Natijani saqlash", "Сохранить результат"),
 f_wait=L("Saqlanbaqta…", "Saving…", "Saqlanmoqda…", "Сохраняем…"),
 f_done=L("Saqlandı! 1-modul nátiyjeńiz kurs sertifikatı ushın esapqa alınadı.", "Saved! Your Module 1 result will count towards the course certificate.", "Saqlandi! 1-modul natijangiz kurs sertifikati uchun hisobga olinadi.", "Сохранено! Результат модуля 1 будет учтён для сертификата курса."),
 f_sent=L("Siz nátiyjeni {d} kúni saqladıńız.", "You saved your result on {d}.", "Siz natijani {d} kuni saqladingiz.", "Вы сохранили результат {d}."),
 f_again=L("Maǵlıwmatlardı ózgertiw", "Change my details", "Ma’lumotlarni o‘zgartirish", "Изменить данные"),
 f_err=L("Saqlanbadı: {e}. Keyinirek qaytadan urınıń yamasa másláhátshige Telegram'da jazıń.", "Not saved: {e}. Try again later or write to the counsellor on Telegram.", "Saqlanmadi: {e}. Keyinroq qayta urining yoki maslahatchiga Telegram'da yozing.", "Не сохранено: {e}. Попробуйте позже или напишите консультанту в Telegram."),
 f_need=L("Atıńızdı (kemi 2 sóz), baylanısıńızdı jazıp, razılıq belgisin qoyıń.", "Write your full name (at least 2 words) and a contact, and tick the agreement.", "Ismingizni (kamida 2 so‘z), aloqangizni yozing va rozilik belgisini qo‘ying.", "Укажите полное имя (минимум 2 слова), контакт и отметьте согласие."),
 k_h=L("Kurs sertifikatı", "Course certificate", "Kurs sertifikati", "Сертификат курса"),
 k_wait=L("Kurs ele dawam etpekte — jańa modullar qosıladı. Hár modul testin tapsırıp, nátiyjeni saqlań. Kurs juwmaqlanǵanda bul jerde sertifikat ushın arza beresiz.",
          "The course is still going — more modules are coming. Pass and save each module's test. When the course is finished, you will request the certificate here.",
          "Kurs hali davom etmoqda — yangi modullar qo‘shiladi. Har bir modul testini topshirib, natijani saqlang. Kurs yakunlanganda shu yerda sertifikat so‘raysiz.",
          "Курс продолжается — будут новые модули. Сдавайте и сохраняйте тест каждого модуля. Когда курс завершится, здесь можно будет запросить сертификат."),
 k_open=L("Kurs juwmaqlandı! Barlıq modul testlerin tapsırıp saqlaǵan bolsańız, sertifikat ushın arza beriń. Mektep másláhátshisi tekserip, sertifikattı jiberedi.",
          "The course is finished! If you have passed and saved every module test, request your certificate. The school counsellor checks it and sends the certificate.",
          "Kurs yakunlandi! Barcha modul testlarini topshirib saqlagan bo‘lsangiz, sertifikat so‘rang. Maktab maslahatchisi tekshirib, sertifikatni yuboradi.",
          "Курс завершён! Если вы сдали и сохранили тесты всех модулей, запросите сертификат. Школьный консультант проверит и отправит его."),
 k_btn=L("Sertifikat ushın arza beriw", "Request the course certificate", "Sertifikat so‘rash", "Запросить сертификат"),
 k_done=L("Arza jiberildi! Másláhátshi siz benen baylanısadı. Hár sertifikattıń nomeri hám QR kodı boladı.", "Request sent! The counsellor will contact you. Each certificate has a number and a QR code.", "Ariza yuborildi! Maslahatchi siz bilan bog‘lanadi. Har bir sertifikatning raqami va QR kodi bo‘ladi.", "Запрос отправлен! Консультант свяжется с вами. У каждого сертификата есть номер и QR-код."),
 verify=L("Sertifikattı tekseriw beti", "Verify a certificate page", "Sertifikatni tekshirish sahifasi", "Страница проверки сертификата"),
)
ROLES = [
 ("counsellor", L("Másláhátshi", "Counsellor", "Maslahatchi", "Консультант")),
 ("teacher", L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель")),
 ("leader", L("Mektep basshısı", "School leader", "Maktab rahbari", "Руководитель школы")),
 ("student", L("Oqıwshı / student", "Student", "O‘quvchi / talaba", "Ученик / студент")),
 ("parent", L("Ata-ana", "Parent", "Ota-ona", "Родитель")),
 ("other", L("Basqa", "Other", "Boshqa", "Другое")),
]
LANG_NAMES = (("kaa", "Qaraqalpaqsha"), ("en", "English"), ("uz", "O‘zbekcha"), ("ru", "Русский"))


def _qs(qs, i):
    return [{"q": q[i], "o": [o[i] for o in opts], "a": a, "w": w[i]} for q, opts, a, w in qs]


def _lab(i, keys):
    return {k: T[k][i] for k in keys}


def _data(obj):
    # JSON inside <script type="application/json">: keep "</" out so the text can never close the tag
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


# One script for every quiz on the site (lesson checks, the final test, progress on the course page).
JS = r"""<script>(function(){
var KEY='kqm_course_v1';
function load(){try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(e){return {}}}
function store(o){try{localStorage.setItem(KEY,JSON.stringify(o))}catch(e){}}
function shuf(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function fmt(s,v){Object.keys(v).forEach(function(k){s=s.split('{'+k+'}').join(v[k])});return s}
function day(){var d=new Date();d.setMinutes(d.getMinutes()-d.getTimezoneOffset());return d.toISOString().slice(0,10)}
function keep(k,s,t,pass){var o=load(),old=o[k];if(!old||s>=old.s)o[k]={s:s,t:t,at:day(),pass:!!pass};else if(pass&&!old.pass){old.pass=true}store(o);return o[k]}
function quiz(box){
 var D=JSON.parse(box.querySelector('script[type="application/json"]').textContent),L=D.L,fin=D.mode==='final',list=box.querySelector('.cq-list'),res=box.querySelector('.cq-res'),bar=box.querySelector('.cq-bar');
 function draw(){
  var all=D.qs.map(function(_,n){return n}),order=D.n?shuf(all).slice(0,D.n):(fin?shuf(all):all),picked={};
  res.hidden=true;res.innerHTML='';
  list.innerHTML=order.map(function(qi,n){var q=D.qs[qi],oo=shuf(q.o.map(function(_,j){return j}));
   return '<fieldset class="cq-q" data-q="'+qi+'"><legend><span>'+(n+1)+'</span>'+esc(q.q)+'</legend><div class="cq-os">'+
    oo.map(function(j){return '<button type="button" class="cq-o" data-o="'+j+'" aria-pressed="false">'+esc(q.o[j])+'</button>'}).join('')+'</div><p class="cq-why" hidden></p></fieldset>'}).join('');
  function reveal(fs){var qi=+fs.dataset.q,q=D.qs[qi],p=picked[qi],ok=p===q.a;
   fs.classList.add(ok?'is-ok':'is-no');
   fs.querySelectorAll('.cq-o').forEach(function(b){var j=+b.dataset.o;b.disabled=true;if(j===q.a)b.classList.add('ok');else if(j===p)b.classList.add('no')});
   var w=fs.querySelector('.cq-why');w.innerHTML='<b>'+esc(ok?L.ok:L.no)+'</b> '+esc(q.w);w.hidden=false;return ok}
  function count(){var n=Object.keys(picked).length;if(bar){bar.querySelector('span').textContent=fmt(L.answered,{n:n,t:order.length});bar.querySelector('button').disabled=n<order.length}return n}
  function finish(){
   var s=0;D.qs.forEach(function(q,qi){if(picked[qi]===q.a)s++});
   var t=order.length,pass=fin?s>=D.pass:(D.n?s>=Math.ceil(t*.8):s>=t-1),r=keep(D.k,s,t,pass);
   var msg=fin?(pass?L.passed:fmt(L.failed,{p:D.pass})):(pass?L.good:L.weak);
   res.innerHTML='<p class="cq-score '+(pass?'ok':'no')+'"><b>'+fmt(L.score,{s:s,t:t})+'</b> '+esc(msg)+'</p><p class="cq-acts"><button type="button" class="btn s cq-again">'+esc(L.again)+'</button>'+(D.next&&(!fin)?' <a class="btn p" href="'+D.next[0]+'">'+esc(D.next[1])+'</a>':'')+'</p>';
   res.hidden=false;res.querySelector('.cq-again').onclick=function(){draw();box.scrollIntoView({behavior:'smooth'})};
   if(bar)bar.hidden=true;
   document.dispatchEvent(new CustomEvent('cq-done',{detail:{k:D.k,s:s,t:t,pass:pass,best:r}}));
  }
  list.querySelectorAll('.cq-q').forEach(function(fs){var qi=+fs.dataset.q;
   fs.querySelectorAll('.cq-o').forEach(function(b){b.onclick=function(){
    picked[qi]=+b.dataset.o;
    if(fin){fs.querySelectorAll('.cq-o').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});count()}
    else{b.setAttribute('aria-pressed','true');reveal(fs);if(count()===order.length)finish()}
   }})});
  if(bar){bar.hidden=false;count();bar.querySelector('button').onclick=function(){list.querySelectorAll('.cq-q').forEach(reveal);finish();res.scrollIntoView({behavior:'smooth',block:'center'})}}
 }
 draw();
}
document.querySelectorAll('.cq-quiz').forEach(quiz);
// course page: progress per lesson and for the final test (the test page shows only the lesson states)
var hub=document.querySelector('.cq-hub,.cq-les');
if(hub){var D=JSON.parse(hub.querySelector('script[type="application/json"]').textContent),o=load(),done=0;
 D.keys.forEach(function(k){var r=o[k],ok=!!(r&&r.pass);if(ok)done++;
  document.querySelectorAll('[data-cq-k="'+k+'"]').forEach(function(el){
   el.textContent=!r?D.L.st_no:fmt(ok?(k==='final'?D.L.st_pass:D.L.st_done):D.L.st_fail,{s:r.s,t:r.t});el.classList.toggle('done',ok)})});
 if(hub.classList.contains('cq-hub')){hub.querySelector('.cq-pn').textContent=fmt(D.L.prog_n,{d:done,t:D.keys.length});hub.querySelector('.cq-pb i').style.width=Math.round(done/D.keys.length*100)+'%'}}
// course page: practice tests (tabs, best score per test; never part of the progress)
var pr=document.querySelector('.cq-prac');
if(pr){var PB=JSON.parse(pr.querySelector('script[type="application/json"]').textContent),tabs=pr.querySelectorAll('.cq-ptab'),pans=pr.querySelectorAll('.cq-ppan');
 function best(){var o=load();tabs.forEach(function(b){var r=o[b.dataset.k],e=b.querySelector('small');e.textContent=r?fmt(PB.best,{s:r.s,t:r.t}):'';e.classList.toggle('done',!!(r&&r.pass))})}
 tabs.forEach(function(b){b.onclick=function(){tabs.forEach(function(x){x.setAttribute('aria-selected',String(x===b))});pans.forEach(function(p){p.hidden=p.dataset.k!==b.dataset.k})}});
 document.addEventListener('cq-done',best);best()}
// module test: save the result; when the whole course is finished, ask for the certificate
var cf=document.querySelector('.cq-cert');
if(cf){var C=JSON.parse(cf.querySelector('script[type="application/json"]').textContent),form=cf.querySelector('form'),msg=cf.querySelector('.cq-msg'),sentP=cf.querySelector('.cq-sent'),kc=cf.querySelector('.cq-kc');
 var rpc=function(fn,body){return fetch(C.sb[0]+'/rest/v1/rpc/'+fn,{method:'POST',headers:{'Content-Type':'application/json',apikey:C.sb[1],Authorization:'Bearer '+C.sb[1]},body:JSON.stringify(body||{})})
  .then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j&&j.message||('HTTP '+r.status));return j})})};
 function tok(){try{var k='kqm_course_token',v=localStorage.getItem(k);if(!v||v.length<16){v=Array.from(crypto.getRandomValues(new Uint8Array(16)),function(b){return('0'+b.toString(16)).slice(-2)}).join('');localStorage.setItem(k,v)}return v}catch(e){return 'nostorage-'+Date.now()+'-'+Math.random().toString(36).slice(2)}}
 function course(){var o=load(),me=o.me;if(!(o.saved&&o.saved[C.module]&&me))return kc.hidden=true;kc.hidden=false;
  var p=kc.querySelector('p'),b=kc.querySelector('button'),m=kc.querySelector('.cq-kmsg');
  if(o.certAsked){p.textContent=C.L.k_done;b.hidden=true;return}
  rpc('course_status').then(function(st){if(!st||!st.complete){p.textContent=C.L.k_wait;b.hidden=true;return}
   p.textContent=C.L.k_open;b.hidden=false;b.onclick=function(){b.disabled=true;m.textContent='';
    rpc('course_cert_request',{p_name:me.name,p_org:me.org,p_role:me.role,p_city:me.city,p_contact:me.contact,p_lang:me.lang,p_token:tok(),p_consent:true})
    .then(function(){var o2=load();o2.certAsked=day();store(o2);course()})
    .catch(function(e){m.className='cq-kmsg cq-msg no';m.textContent=fmt(C.L.f_err,{e:e.message})}).then(function(){b.disabled=false})}})
  .catch(function(){p.textContent=C.L.k_wait;b.hidden=true})}
 function show(){var o=load(),f=o[C.k];cf.hidden=!(f&&f.pass);var sv=o.saved&&o.saved[C.module];
  if(sv){sentP.hidden=false;sentP.querySelector('span').textContent=fmt(C.L.f_sent,{d:sv});form.hidden=true}else{sentP.hidden=true;form.hidden=false}
  if(o.me){['name','org','role','city','contact','lang'].forEach(function(n){if(o.me[n]!=null&&!form.elements[n].value)form.elements[n].value=o.me[n]})}
  course()}
 sentP.querySelector('button').onclick=function(){form.hidden=false;sentP.hidden=true;msg.textContent=''};
 document.addEventListener('cq-done',function(e){if(e.detail.k===C.k)show()});
 form.onsubmit=function(ev){ev.preventDefault();var v=function(n){return(form.elements[n].value||'').trim()},b=form.querySelector('button[type=submit]'),o=load(),r=o[C.k];
  if(v('name').split(/\s+/).length<2||v('contact').length<5||!form.elements.ok.checked){msg.className='cq-msg no';msg.textContent=C.L.f_need;return}
  if(!(r&&r.pass))return;
  var me={name:v('name'),org:v('org'),role:v('role'),city:v('city'),contact:v('contact'),lang:v('lang')};
  b.disabled=true;b.textContent=C.L.f_wait;msg.textContent='';
  rpc('course_result_save',{p_module:C.module,p_name:me.name,p_org:me.org,p_role:me.role,p_city:me.city,p_contact:me.contact,p_lang:me.lang,p_score:r.s,p_total:r.t,p_token:tok(),p_consent:true})
  .then(function(){var o2=load();o2.saved=o2.saved||{};o2.saved[C.module]=day();o2.me=me;store(o2);msg.className='cq-msg ok';msg.textContent=C.L.f_done;show()})
  .catch(function(e){msg.className='cq-msg no';msg.textContent=fmt(C.L.f_err,{e:e.message})})
  .then(function(){b.disabled=false;b.textContent=C.L.f_send})};
 show()}
})();</script>"""


def block(i, key, href, next_=None):
    """The check at the end of a lesson. next_ = (page, label key) for the button after a good score."""
    d = {"k": key, "mode": "lesson", "qs": _qs(QD.LESSON[key], i), "L": _lab(i, ("ok", "no", "score", "again", "good", "weak", "answered"))}
    if next_:
        d["next"] = [href(next_[0]), T[next_[1]][i]]
    return (f'<section class="cusec cq-sec" id="check"><h2><span class="cutag" style="--c:#353E81">{T["les"][i]} {key}</span> {T["chk"][i]}</h2>'
            f'<p class="culead">{T["chk_p"][i]}</p><div class="cq-quiz"><script type="application/json">{_data(d)}</script>'
            f'<div class="cq-list"></div><div class="cq-res" hidden aria-live="polite"></div></div></section>' + JS)


def hub_progress(i, href):
    """Progress box for the course page + the final-test card."""
    d = {"keys": list(LESSON_KEYS) + ["final"], "L": _lab(i, ("st_no", "st_done", "st_pass", "st_fail", "prog_n"))}
    prog = (f'<div class="cq-hub"><script type="application/json">{_data(d)}</script><div class="cq-ph"><b>{T["prog"][i]}</b><span class="cq-pn"></span></div>'
            f'<div class="cq-pb" role="presentation"><i></i></div><small>{T["prog_note"][i]}</small></div>')
    card = (f'<article class="ks-les cq-fcard" style="--c:#b45309"><div class="ks-lnum"><small>✓</small><b>{T["r1"][i].split()[0]}</b></div>'
            f'<div class="ks-lbody"><h3><a href="{href(SUB_TEST)}">{T["final_h"][i]}</a></h3><p>{T["final_p"][i]}</p>'
            f'<p class="cq-st" data-cq-k="final"></p><a class="btn p" href="{href(SUB_TEST)}">{T["final_b"][i]} →</a></div></article>')
    return prog, card


PRAC_N = 8      # questions per lesson practice
MIX_N = 12      # questions in the mixed practice


def practice(i, lessons):
    """Course page: practice tests — one tab per lesson + a mixed one, random sets from LESSON + PRACTICE."""
    pools = [(n, t[i], QD.LESSON.get(n, []) + QD.PRACTICE.get(n, [])) for n, p, t, *_ in lessons if n in QD.LESSON]
    sets = [("p" + n, f'{T["les"][i]} {n}', title, pool, PRAC_N) for n, title, pool in pools]
    sets.append(("pmix", "✦", T["p_mix"][i], [q for _, _, pool in pools for q in pool], MIX_N))
    lab = _lab(i, ("ok", "no", "score", "good", "weak", "answered"))
    lab["again"] = T["p_new"][i]
    tabs, pans = "", ""
    for n, (k, tag, title, pool, cnt) in enumerate(sets):
        d = {"k": k, "mode": "practice", "n": min(cnt, len(pool)), "qs": _qs(pool, i), "L": lab}
        tabs += (f'<button type="button" role="tab" class="cq-ptab" data-k="{k}" aria-selected="{"true" if n == 0 else "false"}">'
                 f'<b>{tag}</b><span>{title}</span><small></small></button>')
        pans += (f'<div class="cq-ppan" role="tabpanel" data-k="{k}"{"" if n == 0 else " hidden"}><p class="cq-pinfo">{T["p_n"][i].format(n=d["n"], t=len(pool))}</p>'
                 f'<div class="cq-quiz"><script type="application/json">{_data(d)}</script><div class="cq-list"></div>'
                 f'<div class="cq-res" hidden aria-live="polite"></div></div></div>')
    return (f'<section class="cusec cq-prac" id="practice"><script type="application/json">{_data({"best": T["p_best"][i]})}</script>'
            f'<h2><span class="cutag" style="--c:#0f766e">✎</span> {T["p_h"][i]}</h2><p class="culead">{T["p_p"][i]}</p>'
            f'<div class="cq-ptabs" role="tablist">{tabs}</div>{pans}</section>')


def status(key):
    return f'<p class="cq-st" data-cq-k="{key}"></p>'


def test_page(i, up, href, lessons, sb, badge, verify_sub):
    """course/test/: the final test, then the certificate request form (hidden until the test is passed)."""
    rules = "".join(f'<li>{T[k][i]}</li>' for k in ("r1", "r2", "r3", "r4"))
    les = "".join(f'<li><a href="{href(p)}"><b>{n}</b> {t[i]}</a>{status(n)}</li>' for n, p, t, *_ in lessons)
    sl = {"keys": [n for n, *_ in lessons], "L": _lab(i, ("st_no", "st_done", "st_fail"))}
    hero = (badge + f'<div class="ks-hero"><span class="cueb" style="color:#353E81;background:color-mix(in srgb,#353E81 10%,transparent)">{T["t_eb"][i]}</span>'
            f'<h2>{TNAME[i]}</h2><p>{T["t_lead"][i]}</p><ul class="cq-rules">{rules}</ul></div>'
            f'<section class="cusec"><h2>{T["before"][i]}</h2><p class="culead">{T["before_p"][i]}</p><ul class="cq-les"><script type="application/json">{_data(sl)}</script>{les}</ul></section>')
    d = {"k": "final", "mode": "final", "pass": PASS, "qs": _qs(QD.FINAL, i), "L": _lab(i, ("ok", "no", "score", "again", "passed", "failed", "answered"))}
    quiz = (f'<section class="cusec cq-sec"><h2>{TNAME[i]}</h2><div class="cq-quiz"><script type="application/json">{_data(d)}</script>'
            f'<div class="cq-list"></div><div class="cq-bar"><span></span><button type="button" class="btn p" disabled>{T["submit"][i]}</button></div>'
            f'<div class="cq-res" hidden aria-live="polite"></div></div></section>')
    c = {"sb": list(sb), "module": "m1", "k": "final", "L": _lab(i, ("f_send", "f_wait", "f_done", "f_sent", "f_err", "f_need", "k_wait", "k_open", "k_done"))}
    roles = "".join(f'<option value="{k}">{v[i]}</option>' for k, v in ROLES)
    langs = "".join(f'<option value="{k}"{" selected" if k == LANGS[i] else ""}>{n}</option>' for k, n in LANG_NAMES)
    form = (f'<section class="cusec cq-cert" id="certificate" hidden><script type="application/json">{_data(c)}</script>'
            f'<h2>{T["c_h"][i]}</h2><p class="culead">{T["c_p"][i]} <a href="{href(verify_sub)}">{T["verify"][i]} →</a></p>'
            f'<p class="cq-sent" hidden><span></span> <button type="button" class="btn s">{T["f_again"][i]}</button></p>'
            f'<form class="cq-form" autocomplete="on">'
            f'<label>{T["f_name"][i]}<input name="name" required maxlength="80" autocomplete="name"></label>'
            f'<label>{T["f_org"][i]}<input name="org" maxlength="120" autocomplete="organization"></label>'
            f'<div class="cq-2"><label>{T["f_role"][i]}<select name="role">{roles}</select></label>'
            f'<label>{T["f_city"][i]}<input name="city" maxlength="60" autocomplete="address-level2"></label></div>'
            f'<div class="cq-2"><label>{T["f_contact"][i]}<input name="contact" required maxlength="100"></label>'
            f'<label>{T["f_lang"][i]}<select name="lang">{langs}</select></label></div>'
            f'<label class="cq-chk"><input type="checkbox" name="ok"> {T["f_ok"][i]}</label>'
            f'<button type="submit" class="btn p">{T["f_send"][i]}</button></form><p class="cq-msg" aria-live="polite"></p>'
            f'<div class="cq-kc" hidden><h3>🎓 {T["k_h"][i]}</h3><p></p><button type="button" class="btn p" hidden>{T["k_btn"][i]}</button><p class="cq-kmsg" aria-live="polite"></p></div></section>')
    return hero + quiz + form + JS
