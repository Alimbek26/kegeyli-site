import os
# Class pages (classes/5-a/) and one profile page per student (classes/5-a/<name>/), 4 languages.
# Students and results come from results_data.py (CHSB termly tests); class teachers from heads.py;
# subject teachers from the timetable. Nothing to update by hand: a new CHSB file updates every page.
import html as _html, json, re
import results_data as RD
import roster_data as RO
import certs_data as CE
import certlive as CL
import results as RS
import heads as HD
import tprofile as TP
from teachers import TEACHERS, SUBJECTS

L = lambda a, b, c, d: (a, b, c, d)
esc = _html.escape
SUB = "classes/"
NAME = L("Klasslar", "Classes", "Sinflar", "Классы")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebiniń {k} klassı: klass basshıları, muǵallimler, oqıwshılar hám CHSB test nátiyjeleri.",
         "All {k} classes of Kegeyli District Specialized School: class teachers, subject teachers, students and CHSB test results.",
         "Kegeyli tumani ixtisoslashtirilgan maktabining {k} ta sinfi: sinf rahbarlari, o‘qituvchilar, o‘quvchilar va CHSB test natijalari.",
         "Все {k} классов Кегейлийской специализированной школы: классные руководители, учителя, ученики и результаты CHSB.")
T = {
 "cls": L("{c} klass", "Class {c}", "{c} sinf", "{c} класс"),
 "grade": L("{g}-klasslar", "Grade {g}", "{g}-sinflar", "{g} классы"),
 "hub_p": L("Klassıńızdı tańlań: klass basshısı, sabaq beretuǵın muǵallimler, oqıwshılar hám olardıń profilleri.",
            "Pick a class to see its class teacher, subject teachers, students and their profiles.",
            "Sinfingizni tanlang: sinf rahbari, dars beradigan o‘qituvchilar, o‘quvchilar va ularning profillari.",
            "Выберите класс: классный руководитель, учителя-предметники, ученики и их профили."),
 "students": L("oqıwshı", "students", "o‘quvchi", "учеников"),
 "avg": L("ortasha CHSB", "CHSB average", "o‘rtacha CHSB", "средний CHSB"),
 "head": L("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "teachers_h": L("Bul klassta sabaq beretuǵın muǵallimler", "Teachers of this class", "Bu sinfda dars beradigan o‘qituvchilar", "Учителя этого класса"),
 "students_h": L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"),
 "search": L("Atı boyınsha izlew", "Search by name", "Ism bo‘yicha qidirish", "Поиск по имени"),
 "sort_az": L("A–Z", "A–Z", "A–Z", "А–Я"), "sort_sc": L("Nátiyje boyınsha", "By score", "Natija bo‘yicha", "По результату"),
 "subj_h": L("Pánler boyınsha ortasha nátiyje", "Average by subject", "Fanlar bo‘yicha o‘rtacha natija", "Средний результат по предметам"),
 "subj_p": L("{t} CHSB testi, {d}. Klass hám parallel klasslar ortashası.", "CHSB test, {t}, {d}. This class against the whole grade.",
             "{t} CHSB testi, {d}. Sinf va parallel sinflar o‘rtachasi.", "Тест CHSB, {t}, {d}. Класс в сравнении со всей параллелью."),
 "this": L("Bul klass", "This class", "Bu sinf", "Этот класс"), "gavg": L("{g}-klasslar ortashası", "Grade {g} average", "{g}-sinflar o‘rtachasi", "Среднее по {g} классам"),
 "tt": L("Sabaq kestesi", "Timetable", "Dars jadvali", "Расписание"), "res": L("CHSB nátiyjeleri", "CHSB results", "CHSB natijalari", "Результаты CHSB"),
 "all": L("Barlıq klasslar", "All classes", "Barcha sinflar", "Все классы"),
 "best": L("eń joqarı nátiyje", "best result", "eng yuqori natija", "лучший результат"),
 # student page
 "pupil": L("{c} klass oqıwshısı", "Student, class {c}", "{c} sinf o‘quvchisi", "Ученик(ца) {c} класса"),
 "res_h": L("CHSB test nátiyjesi", "CHSB test result", "CHSB test natijasi", "Результат теста CHSB"),
 "ok": L("{a} / {q} durıs juwap", "{a} of {q} answers correct", "{a} / {q} to‘g‘ri javob", "{a} из {q} верных ответов"),
 "vs": L("Klass ortashası {c}% · {g}-klasslar ortashası {r}%", "Class average {c}% · grade {g} average {r}%", "Sinf o‘rtachasi {c}% · {g}-sinflar o‘rtachasi {r}%", "Среднее по классу {c}% · по {g} классам {r}%"),
 "top": L("Klasstaǵı {k}-orın ({n} oqıwshıdan)", "#{k} of {n} in the class", "Sinfda {k}-o‘rin ({n} o‘quvchidan)", "{k}-е место в классе из {n}"),
 "strong": L("Eń kúshli pán", "Strongest subject", "Eng kuchli fan", "Сильнейший предмет"),
 "grow": L("Rawajlandırıw kerek", "Room to grow", "Rivojlantirish kerak", "Есть куда расти"),
 "me": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"), "cavg": L("Klass", "Class", "Sinf", "Класс"), "gavg2": L("Parallel", "Grade", "Parallel", "Параллель"),
 "t_res": L("CHSB nátiyjesi", "CHSB result", "CHSB natijasi", "результат CHSB"),
 "t_ok": L("durıs juwap", "correct answers", "to‘g‘ri javob", "верных ответов"),
 "t_cls": L("klasstaǵı orın", "place in class", "sinfdagi o‘rin", "место в классе"),
 "t_grd": L("{g}-klasslar arasında", "place in grade {g}", "{g}-sinflar orasida", "место среди {g} классов"),
 "prof_h": L("Profil", "Profile", "Profil", "Профиль"),
 "f_cls": L("Klassı", "Class", "Sinfi", "Класс"), "f_grade": L("Parallel", "Grade", "Parallel", "Параллель"),
 "f_test": L("Sońǵı test", "Latest test", "So‘nggi test", "Последний тест"), "f_avg": L("Salıstırıw", "Comparison", "Taqqoslash", "Сравнение"),
 "subj_h2": L("Pánler boyınsha nátiyjeler", "Results by subject", "Fanlar bo‘yicha natijalar", "Результаты по предметам"),
 "teachers_h2": L("Muǵallimleri", "Teachers", "O‘qituvchilari", "Учителя"), "teachers_n": L("Muǵallimler", "Teachers", "O‘qituvchilar", "Учителя"),
 "mates": L("Klasslasları", "Classmates", "Sinfdoshlari", "Одноклассники"),
 "prev": L("Aldınǵı", "Previous", "Oldingi", "Предыдущий"), "next": L("Keyingi", "Next", "Keyingi", "Следующий"),
 "above": L("ortashadan joqarı", "above average", "o‘rtachadan yuqori", "выше среднего"),
 "privacy": L("Profil mektep CHSB test nátiyjelerinen avtomat túrde jasaldı. Ata-analar maǵlıwmattı dúzetiwdi yamasa profildi alıp taslawdı sorasa boladı: {m}.",
              "This profile is built automatically from the school’s CHSB test results. Parents can ask for a correction or for the profile to be removed: {m}.",
              "Profil maktab CHSB test natijalaridan avtomatik tuzilgan. Ota-onalar ma’lumotni tuzatish yoki profilni olib tashlashni so‘rashi mumkin: {m}.",
              "Профиль создан автоматически по результатам тестов CHSB. Родители могут попросить исправить данные или удалить профиль: {m}."),
 "desc_c": L("{c} klass — Kegeyli rayonı qánigelestirilgen mektebi: klass basshısı {h}, {n} oqıwshı, muǵallimler hám CHSB nátiyjeleri.",
             "Class {c} at Kegeyli District Specialized School: class teacher {h}, {n} students, subject teachers and CHSB results.",
             "{c} sinf — Kegeyli tumani ixtisoslashtirilgan maktabi: sinf rahbari {h}, {n} nafar o‘quvchi, o‘qituvchilar va CHSB natijalari.",
             "{c} класс Кегейлийской специализированной школы: классный руководитель {h}, {n} учеников, учителя и результаты CHSB."),
 "desc_s": L("{n} — Kegeyli rayonı qánigelestirilgen mektebiniń {c} klass oqıwshısı: CHSB test nátiyjeleri pánler boyınsha.",
             "{n}, a class {c} student at Kegeyli District Specialized School: CHSB test results by subject.",
             "{n} — Kegeyli tumani ixtisoslashtirilgan maktabining {c} sinf o‘quvchisi: fanlar bo‘yicha CHSB test natijalari.",
             "{n} — ученик(ца) {c} класса Кегейлийской специализированной школы: результаты CHSB по предметам."),
}
MON = [["yanvar","fevral","mart","aprel","may","iyun","iyul","avgust","sentyabr","oktyabr","noyabr","dekabr"],["January","February","March","April","May","June","July","August","September","October","November","December"],
       ["yanvar","fevral","mart","aprel","may","iyun","iyul","avgust","sentabr","oktabr","noyabr","dekabr"],["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]]


def _slug(s):
    s = s.lower().replace("‘", "").replace("’", "").replace("'", "").replace("ʻ", "")
    for a, b in (("ǵ", "g"), ("ı", "i"), ("á", "a"), ("ó", "o"), ("ú", "u"), ("ń", "n"), ("ş", "sh"), ("ç", "ch")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ---------- data ----------
TEST = {t["g"]: dict(t, term=T_) for T_ in RS.TERMS for t in T_["tests"]}   # the newest test of each grade in the current school year; a grade without a test is missing
ROWS = [dict(r, g=t["g"], date=t["date"]) for t in TEST.values() for r in t["rows"]]   # every test row (grade statistics, rankings)
# Current students (roster_data, from the portal / Eduerp). A student without a CHSB result yet gets an empty row (t=None).
_TROW = {(r["c"], r["n"]): r for r in ROWS}
_ONE = {}
for _r in ROWS:
    _ONE.setdefault((_r["g"], _r["n"]), []).append(_r)
def _row(c, n):
    """The result of a student; also after a move to the parallel class."""
    r = _TROW.get((c, n)); x = _ONE.get((int(c.split("-")[0]), n), [])
    if not r and len(x) == 1 and (x[0]["c"], n) not in RO.ROSTER:
        r = x[0]; r["c"] = c
    return r
CUR = [_row(c, n) or dict(n=n, c=c, g=int(c.split("-")[0]), date=None, t=None, ok=None, qn=None, s={}) for c, n in RO.ROSTER]
CLASSES = sorted({r["c"] for r in CUR}, key=lambda c: (int(c.split("-")[0]), c))
STU_CERTS = {}
for _c in (CL.students() or CE.CERTS):
    STU_CERTS.setdefault(_c[0], []).append((tuple(_c[1:]) + (None,))[:6])
csub = lambda c: f"classes/{c.lower()}/"
# Achievements shown on student profiles: exact name as in results_data -> list of
# (award emoji, title (kaa, en, uz, ru), detail (kaa, en, uz, ru), date "YYYY-MM-DD", teacher index or None, link or None)
STU_ACH = {
 "Sarsenbaev Islambek": [
  ("📘", L("«Komfort zonanı joq etiw» kitabınıń avtorı", "Author of the book “Komfort zonanı joq etiw”", "«Komfort zonanı joq etiw» kitobi muallifi", "Автор книги «Komfort zonanı joq etiw»"),
   L("Jaslarǵa arnalǵan motivaciyalıq kitap, 9 bólim · saytta oqıń", "A motivational book for young people, 9 chapters · read it on the site", "Yoshlar uchun motivatsion kitob, 9 bo‘lim · saytda o‘qing", "Мотивационная книга для молодёжи, 9 глав · читайте на сайте"),
   "2026-12-04", None, "projects/komfort-zonani-joq-etiw/"),
 ],
 "Nietbaeva Gulnura": [
  ("🎓", L("Qaraqalpaq tilinen milliy sertifikat — B+", "National certificate in Karakalpak — B+", "Qoraqalpoq tilidan milliy sertifikat — B+", "Национальный сертификат по каракалпакскому — B+"),
   L("60,45 ball (93%) · test 51,89 · jazba jumıs 69", "60.45 points (93%) · test 51.89 · written 69", "60,45 ball (93%) · test 51,89 · yozma ish 69", "60,45 балла (93%) · тест 51,89 · письменная 69"),
   "2026-11-20", None, "news/2026-12-04-gulnura-nietbaeva-earns-a-b-national/"),
 ],
 "Razatdinov Sultanbek": [
  ("🥉", L("Tariyx páninen olimpiada, Qaraqalpaqstan basqıshı — 3-orın", "History Olympiad, Karakalpakstan stage — 3rd place", "Tarix fanidan olimpiada, Qoraqalpog‘iston bosqichi — 3-o‘rin", "Олимпиада по истории, этап Каракалпакстана — 3-е место"),
   L("«Tiykarǵı pán olimpiadası» (9–11-klasslar) · 96,6 ball", "Core Subject Olympiad (grades 9–11) · 96.6 points", "«Asosiy fan olimpiadasi» (9–11-sinflar) · 96,6 ball", "«Олимпиада по основным предметам» (9–11 классы) · 96,6 балла"),
   "2026-12-03", 16, "news/2026-12-03-sultanbek-razatdinov-wins-3rd-place-at/"),
 ],
}
CERT_LOCK_G = L("Sertifikat faylları jabıq. Júklep alıw ushın <a class=\"scert-in\" href=\"/portal/index.html\">kiriń</a>: pitkeriwshiniń ózi hám muǵallimler ǵana júklep aladı.",
                "Certificate files are private. <a class=\"scert-in\" href=\"/portal/index.html\">Sign in</a> to download them: only the graduate and teachers can.",
                "Sertifikat fayllari yopiq. Yuklab olish uchun <a class=\"scert-in\" href=\"/portal/index.html\">tizimga kiring</a>: faqat bitiruvchining o‘zi va o‘qituvchilar yuklab oladi.",
                "Файлы сертификатов закрыты. <a class=\"scert-in\" href=\"/portal/index.html\">Войдите</a>, чтобы скачать: это могут только сам выпускник и учителя.")
CERT_DENY_G = L("Bul sertifikatlardı tek pitkeriwshiniń ózi hám muǵallimler júklep aladı.", "Only the graduate and teachers can download these certificates.",
                "Bu sertifikatlarni faqat bitiruvchining o‘zi va o‘qituvchilar yuklab oladi.", "Эти сертификаты могут скачать только сам выпускник и учителя.")
def _cert_teacher(slug, i):
    n = CL.teacher(slug, i)
    return f'<small class="scert-t">{CL.TEACHER_L[i]}: <b>{esc(n)}</b></small>' if n else ''
def _cert_items(lst, i):
    return "".join(f'<li class="card" data-sj="{esc(sj)}" data-dt="{esc(dt)}" data-lv="{esc(lv)}"><span class="scert-lv">{esc(lv)}</span><div><b>{esc(CE.SUBJ.get(sj, (sj,) * 4)[i])}</b>'
                   f'<small>{CERT_KIND.get(kd, (kd,) * 4)[i]}{" · " + _date(dt, i) if dt else ""}</small>'
                   + (f'<span class="scert-sc">{CERT_RES[i]}: {esc(sc)}</span>' if sc else '') + _cert_teacher(tc, i) + '</div></li>' for sj, kd, lv, dt, sc, tc in lst)
def cert_section(name, rows, i):
    """Certificates on a graduate's page (alumni.py): the same cards and the same download after sign-in as a student's page."""
    ui = json.dumps(dict({k: v[i] for k, v in CERT_UI.items()}, deny=CERT_DENY_G[i]), ensure_ascii=False).replace("</", "<\\/")
    return (f'<section class="tpsec" id="tp-cert" data-stu="{esc(name)}" data-ui=\'{esc(ui)}\'><h2>{CERT_H[i]} <em class="kgn">{len(rows)}</em></h2>'
            f'<ul class="scert">{_cert_items([CL.item(r)[1:] for r in rows], i)}</ul><p class="scert-lock">🔒 <span>{CERT_LOCK_G[i]}</span></p></section>'
            + CERT_JS.replace("setTimeout(go,9000)", "go()"))
NO_TEST = L("Házirshe CHSB nátiyjesi joq", "No CHSB result yet", "Hozircha CHSB natijasi yo‘q", "Результата CHSB пока нет")
CERT_H = L("Sertifikatları", "Certificates", "Sertifikatlari", "Сертификаты")
CERT_SRC = L("Dáreje, nátiyje hám berilgen sánesi (Eduerp maǵlıwmatları).", "Level, score and date issued (from Eduerp).", "Daraja, natija va berilgan sana (Eduerp ma’lumotlari).", "Уровень, результат и дата выдачи (данные Eduerp).")
CERT_RES = L("Nátiyje", "Score", "Natija", "Результат")
CERT_LOCK = L("Sertifikat faylları jabıq. Júklep alıw ushın <a class=\"scert-in\" href=\"/portal/index.html\">kiriń</a>: oqıwshınıń ózi hám muǵallimler ǵana júklep aladı.",
              "Certificate files are private. <a class=\"scert-in\" href=\"/portal/index.html\">Sign in</a> to download them: only the student and teachers can.",
              "Sertifikat fayllari yopiq. Yuklab olish uchun <a class=\"scert-in\" href=\"/portal/index.html\">tizimga kiring</a>: faqat o‘quvchining o‘zi va o‘qituvchilar yuklab oladi.",
              "Файлы сертификатов закрыты. <a class=\"scert-in\" href=\"/portal/index.html\">Войдите</a>, чтобы скачать: это могут только сам ученик и учителя.")
# Shown after sign-in (filled in by CERT_JS): download buttons appear on each certificate for the student and for staff
CERT_UI = {"dl": L("PDF júklep alıw", "Download PDF", "PDF yuklab olish", "Скачать PDF"),
           "wait": L("Ashılmaqta…", "Opening…", "Ochilmoqda…", "Открываем…"),
           "err": L("Júklep bolmadı. Qaytadan urınıp kóriń.", "Could not download. Please try again.", "Yuklab bo‘lmadi. Qayta urinib ko‘ring.", "Не удалось скачать. Попробуйте ещё раз."),
           "deny": L("Bul sertifikatlardı tek oqıwshınıń ózi hám muǵallimler júklep aladı.", "Only the student and teachers can download these certificates.", "Bu sertifikatlarni faqat o‘quvchining o‘zi va o‘qituvchilar yuklab oladi.", "Эти сертификаты могут скачать только сам ученик и учителя."),
           "ok": L("Siz kirgensiz: sertifikattıń janındaǵı túyme arqalı PDF faylın júklep alıń.", "You are signed in: use the button on a certificate to download its PDF.", "Siz tizimdasiz: sertifikat yonidagi tugma orqali PDF faylini yuklab oling.", "Вы вошли: скачайте PDF кнопкой у сертификата."),
           "none": L("PDF ele júklenbegen", "PDF not uploaded yet", "PDF hali yuklanmagan", "PDF ещё не загружен")}
# Certificate PDFs on the student page: after sign-in, the student (for their own page) and staff get a download button
# on each certificate. Row access is decided by the portal database (RLS) and every download is checked again by the
# "files" function (cert-download), so other visitors never get a file even if they edit the page.
CERT_JS = r"""<script>(function(){var S=document.getElementById('tp-cert');if(!S||S.dataset.on)return;S.dataset.on='1';
var U={};try{U=JSON.parse(S.dataset.ui)}catch(_){}
var SB='https://giktgjvhfsijthmogjna.supabase.co',K='sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp',AK='sb-giktgjvhfsijthmogjna-auth-token';
var L=S.querySelector('.scert-lock'),N=L.querySelector('span'),A=document.getElementById('acct'),P=(A&&A.dataset.p)||'/portal/',G=['kaa','en','uz','ru'][A?+A.dataset.i||0:0];
var IN=S.querySelector('.scert-in');if(IN)IN.href=P+'index.html?lang='+G+'&next='+encodeURIComponent(location.pathname+'#tp-cert');
var DL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>';
function get(){try{return JSON.parse(localStorage.getItem(AK)||'null')}catch(_){return null}}
function token(){var s=get();if(!s||!s.access_token||!s.refresh_token)return Promise.resolve(null);
  if(!s.expires_at||s.expires_at*1e3>Date.now()+6e4)return Promise.resolve(s.access_token);
  return fetch(SB+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{apikey:K,'Content-Type':'application/json'},body:JSON.stringify({refresh_token:s.refresh_token})})
   .then(function(r){return r.ok?r.json():null}).then(function(n){if(!n||!n.access_token)return null;if(!n.expires_at)n.expires_at=Math.floor(Date.now()/1e3)+(n.expires_in||3600);
     try{localStorage.setItem(AK,JSON.stringify(n))}catch(_){}return n.access_token}).catch(function(){return null})}
function norm(x){return String(x||'').toLowerCase().replace(/[^a-z0-9]+/g,'')}
function toast(m){var t=document.createElement('div');t.className='actoast';t.setAttribute('role','status');t.textContent=m;document.body.appendChild(t);setTimeout(function(){t.remove()},3500)}
function go(){if(S.dataset.dl)return;S.dataset.dl='1';token().then(function(tk){if(!tk)return;
  return fetch(SB+'/rest/v1/students?select=id,student_exam_certificates(id,subject,valid_from,level,file_key,file_id)&full_name=eq.'+encodeURIComponent(S.dataset.stu),{headers:{apikey:K,Authorization:'Bearer '+tk}})
   .then(function(r){return r.ok?r.json():[]}).then(function(a){var C=[];(a||[]).forEach(function(s){(s.student_exam_certificates||[]).forEach(function(c){C.push(c)})});
    if(!C.length){N.textContent=U.deny;return}
    var n=0;S.querySelectorAll('.scert li,.lc-l li').forEach(function(li){var d=li.dataset,m=C.filter(function(c){return c.valid_from===d.dt&&norm(c.subject)===norm(d.sj)});
      if(m.length!==1)m=C.filter(function(c){return c.valid_from===d.dt&&String(c.level||'')===d.lv});if(m.length!==1)return;var c=m[0],b;
      if(c.file_key||c.file_id){b=document.createElement('button');b.type='button';b.className='scert-dl';b.dataset.id=c.id;b.innerHTML=DL+'<span>'+U.dl+'</span>';n++}
      else{b=document.createElement('span');b.className='scert-nofile';b.textContent=U.none}
      li.appendChild(b);li.classList.add('has-dl')});
    if(n){L.classList.add('ok');L.innerHTML='✅ <span></span>';L.querySelector('span').textContent=U.ok}})}).catch(function(){})}
document.addEventListener('lc-ready',go);setTimeout(go,9000);
S.addEventListener('click',function(e){var b=e.target.closest('.scert-dl');if(!b||b.disabled)return;var sp=b.querySelector('span'),t0=sp.textContent;b.disabled=true;sp.textContent=U.wait;
  token().then(function(tk){if(!tk)throw 0;return fetch(SB+'/functions/v1/files',{method:'POST',headers:{apikey:K,Authorization:'Bearer '+tk,'Content-Type':'application/json'},body:JSON.stringify({action:'cert-download',cert_id:+b.dataset.id,download:true})})})
   .then(function(r){return r.json().then(function(j){if(!r.ok||!j.url)throw 0;location.href=j.url})})
   .catch(function(){toast(U.err)}).then(function(){setTimeout(function(){b.disabled=false;sp.textContent=t0},1200)})})})();</script>"""
CERT_KIND = {"nat": L("Milliy sertifikat", "National certificate", "Milliy sertifikat", "Национальный сертификат"),
             "lang": L("Milliy sertifikat (shet tili)", "National certificate (foreign language)", "Milliy sertifikat (chet tili)", "Национальный сертификат (иностранный язык)")}
STU_ACH_H = L("Jetiskenlikleri", "Achievements", "Yutuqlari", "Достижения")
STU_ACH_T = L("Muǵallimi", "Teacher", "Ustozi", "Учитель")
STU = {}   # sub -> row
for c in CLASSES:
    used = set()
    for r in sorted((r for r in CUR if r["c"] == c), key=lambda r: r["n"]):
        s = _slug(RO.SLUG.get(r["n"], r["n"])) or "student"   # keep the address the page had before the name update
        k = s; n = 2
        while k in used:
            k = f"{s}-{n}"; n += 1
        used.add(k)
        r["sub"] = csub(c) + k + "/"
        STU[r["sub"]] = r
CSUBS = {csub(c): c for c in CLASSES}
SUBS = [SUB] + list(CSUBS) + list(STU)


def roster(c):
    return sorted((r for r in CUR if r["c"] == c), key=lambda r: r["n"])


def _avg(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def cstats(c):
    rs = roster(c); g = int(c.split("-")[0]); grs = [r for r in ROWS if r["g"] == g]
    subj = RS.subjects(grs)
    return dict(n=len(rs), avg=_avg([r["t"] for r in rs]), best=max((r["t"] for r in rs if r["t"] is not None), default=None), g=g,
                subj={k: (_avg([r["s"].get(k) for r in rs]), _avg([r["s"].get(k) for r in grs])) for k in subj},
                gavg=_avg([r["t"] for r in grs]))


def _date(d, i):
    return f"{int(d[8:])} {MON[i][int(d[5:7]) - 1]} {d[:4]}"


_PHS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "photos", "students")
def _sslug(r):
    return r["sub"].rstrip("/").split("/")[-1]
# Photos kept in Cloudflare R2 (slug -> {"s": 320px square, "p": 720x960 portrait, "f": 1 = square already cropped to the
# face, so no zoom}); local photos/ files still work. New photos: _src/photo-inbox/README.md.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "student_photos.json"), encoding="utf-8") as _f:
    PHOTOS = json.load(_f)
for _r in CUR:   # a photo chosen in the portal takes its place
    if (_r["c"], _r["n"]) in RO.PHOTO:
        PHOTOS[_sslug(_r)] = {"f": 1, **RO.PHOTO[(_r["c"], _r["n"])]}
def _sav(r, up):
    """Square photo for student cards, or initials."""
    cf = PHOTOS.get(_sslug(r))
    if cf:
        return f'<img class="{"cfx" if cf.get("f") else "cf"}" src="{cf["s"]}" alt="" width="320" height="320" loading="lazy" decoding="async">'
    if os.path.exists(os.path.join(_PHS, _sslug(r) + ".jpg")):
        return f'<img src="{up}photos/students/{_sslug(r)}.jpg" alt="" width="320" height="320" loading="lazy" decoding="async">'
    return esc(_ini(r["n"]))
def _ini(n):
    w = n.split()
    return (w[1][:1] if len(w) > 1 else "") + w[0][:1]


def head_of(c):
    h = HD.HEAD.get(c)
    if not h:
        return None
    j = next((k for k, t in enumerate(TEACHERS) if t[0] == h[0]), None)
    return j


def teachers_of(c, ctx):
    per = {}
    for j in range(len(TEACHERS)):
        for (d, p), xs in TP.schedule(j, ctx["tt"], ctx["M"]).items():
            for cc, s in xs:
                if cc == c:
                    per[(j, s)] = per.get((j, s), 0) + 1
    return sorted(per.items(), key=lambda kv: -kv[1])


def _tchip(j, lang, h, up, sub_label, col, extra=""):
    nm = TP.name(j, lang)
    return (f'<a class="kgt" href="{h(TP.sub_of(j))}" style="--ac:{col}"><span class="kgav">{TP.small(TEACHERS[j][0], up, "", _ini(nm))}</span>'
            f'<span><b>{esc(nm)}</b><small>{sub_label}{extra}</small></span></a>')


def _pct(v):
    return "—" if v is None else (f"{v:.0f}" if float(v).is_integer() else f"{v:.1f}")


# ---------- hub ----------
def hub(lang, h, up):
    i = ("kaa", "en", "uz", "ru").index(lang); out = ""
    for g in sorted({int(c.split("-")[0]) for c in CLASSES}):
        col = RS.gcol(g); cards = ""
        for c in [c for c in CLASSES if int(c.split("-")[0]) == g]:
            st = cstats(c); j = head_of(c)
            hd = (f'<span class="kgh"><span class="kgav">{TP.small(TEACHERS[j][0], up, "", _ini(TP.name(j, lang)))}</span><span><small>{T["head"][i]}</small><b>{esc(TP.name(j, lang))}</b></span></span>' if j is not None else "")
            faces = "".join(f'<i>{esc(_ini(r["n"]))}</i>' for r in roster(c)[:6])
            cards += (f'<a class="kgc" href="{h(csub(c))}" style="--ac:{col}"><span class="kgcl">{c}</span>{hd}'
                      f'<span class="kgf">{faces}<em>+{max(st["n"] - 6, 0)}</em></span>'
                      f'<span class="kgs"><b>{st["n"]}</b> {T["students"][i]}{"" if st["avg"] is None else f' · <b>{_pct(st["avg"])}%</b> {T["avg"][i]}'}</span></a>')
        out += f'<section class="kgg"><h2 style="--ac:{col}"><span>{g}</span>{T["grade"][i].format(g=g)}</h2><div class="kgcs">{cards}</div></section>'
    return f'<p class="kglead">{T["hub_p"][i]}</p>{out}'


# ---------- class page ----------
def class_body(sub, lang, h, up, ctx):
    i = ("kaa", "en", "uz", "ru").index(lang); c = CSUBS[sub]; st = cstats(c); g = st["g"]; col = RS.gcol(g); t = TEST.get(g)
    j = head_of(c); rs = roster(c)
    hd = (f'<a class="kghd" href="{h(TP.sub_of(j))}"><span class="kgav big">{TP.small(TEACHERS[j][0], up, "", _ini(TP.name(j, lang)))}</span>'
          f'<span><small>{T["head"][i]}</small><b>{esc(TP.name(j, lang))}</b><em>{SUBJECTS[TEACHERS[j][1]][lang]}</em></span><i>→</i></a>') if j is not None else ""
    rank = sorted([x for x in CLASSES if int(x.split("-")[0]) == g], key=lambda x: -(cstats(x)["avg"] or 0)).index(c) + 1
    tiles = [(st["n"], T["students"][i], "#0b7a8f")] + ([] if st["avg"] is None else [(f'{_pct(st["avg"])}%', T["avg"][i], col), (f'{_pct(st["best"])}%', T["best"][i], "#d4a017")])
    th = '<div class="kgtiles">' + "".join(f'<div style="--ac:{c_}"><b>{v}</b><span>{l}</span></div>' for v, l, c_ in tiles) + '</div>'
    hero = (f'<div class="kghero" style="--ac:{col}"><div class="kgbig"><b>{c}</b><span>{T["grade"][i].format(g=g)}</span></div><div class="kghr">{hd}{th}'
            f'<p class="btns"><a class="btn s" href="{h("timetable/")}#{c}">{T["tt"][i]} →</a><a class="btn s" href="{h(t["sub"] if t else "results/")}">{T["res"][i]} →</a></p></div></div>')
    # subjects chart
    bars = ""
    for k, (a, b) in st["subj"].items():
        if a is None:
            continue
        nm, sc, _ = RS.SUBJ[k]
        bars += (f'<li style="--ac:{sc}"><span>{nm[i]}</span><div><i style="--w:{a or 0}%"><em>{_pct(a)}%</em></i><u style="--w:{b or 0}%"></u></div></li>')
    subj = "" if not bars else (f'<section class="kgsec"><h2>{T["subj_h"][i]}</h2><p class="kgsub">{T["subj_p"][i].format(t=RS.tname(t["term"], i), d=_date(t["date"], i))}</p>'
            f'<div class="kgleg"><span class="kla">{T["this"][i]}</span><span class="klm">{T["gavg"][i].format(g=g)}</span></div><ul class="kgbars">{bars}</ul></section>')
    # teachers
    tl = teachers_of(c, ctx)
    seen = set(); tch = ""
    for (tj, s), n in tl:
        if tj in seen:
            continue
        seen.add(tj)
        subs = sorted({ctx["TT_SUBJ"].get(s2, (s2,) * 4)[i] for (tj2, s2), _ in tl if tj2 == tj})
        sj = ctx["TT_SUBJ"].get(s, (s,) * 4 + ("#0b7a8f",))
        tch += _tchip(tj, lang, h, up, ", ".join(subs), sj[4] if len(sj) > 4 else "#0b7a8f")
    tsec = f'<section class="kgsec"><h2>{T["teachers_h"][i]} <em class="kgn">{len(seen)}</em></h2><div class="kgts">{tch}</div></section>' if tch else ""
    # students
    cards = ""
    for r in rs:
        tv = r["t"]
        cards += (f'<a class="kgst" href="{h(r["sub"])}" data-n="{esc(r["n"].lower())}" data-s="{tv if tv is not None else -1}" style="--ac:{col}"><span class="kgsa">{_sav(r, up)}</span>'
                  f'<span><b>{esc(r["n"])}</b><small>{f"{_pct(tv)}%" if tv is not None else "—"}</small></span><i style="--w:{tv or 0}%"></i></a>')
    ssec = (f'<section class="kgsec" id="students"><div class="kgsh"><h2>{T["students_h"][i]} <em class="kgn">{len(rs)}</em></h2>'
            f'<div class="kgtools"><input type="search" id="kgq" placeholder="{T["search"][i]}" aria-label="{T["search"][i]}">'
            f'<div class="kgsort" role="group"><button type="button" class="on" data-k="n">{T["sort_az"][i]}</button><button type="button" data-k="s">{T["sort_sc"][i]}</button></div></div></div>'
            f'<div class="kgsts" id="kgsts">{cards}</div></section>')
    js = ("<script>(function(){var w=document.getElementById('kgsts'),q=document.getElementById('kgq');if(!w)return;"
          "q.addEventListener('input',function(){var t=q.value.toLowerCase().trim();w.querySelectorAll('.kgst').forEach(function(a){a.hidden=t&&a.dataset.n.indexOf(t)<0})});"
          "document.querySelectorAll('.kgsort button').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('.kgsort button').forEach(function(x){x.classList.toggle('on',x===b)});"
          "var a=[].slice.call(w.children);a.sort(function(x,y){return b.dataset.k==='s'?(+y.dataset.s)-(+x.dataset.s):x.dataset.n.localeCompare(y.dataset.n)});a.forEach(function(x){w.appendChild(x)})})})})();</script>")
    others = "".join(f'<a class="{"on" if x == c else ""}" href="{h(csub(x))}" style="--ac:{RS.gcol(int(x.split("-")[0]))}">{x}</a>' for x in CLASSES)
    return f'{hero}{ssec}{subj}{tsec}<nav class="kgother">{others}</nav><p class="btns"><a class="btn s" href="{h(SUB)}">← {T["all"][i]}</a></p>{js}'


# ---------- student page (same layout as a teacher profile) ----------
def student_body(sub, lang, h, up, ctx, email):
    i = ("kaa", "en", "uz", "ru").index(lang); r = STU[sub]; c = r["c"]; g = r["g"]; col = RS.gcol(g); st = cstats(c); t = TEST.get(g)
    sv = TP._svg; X = TP.X
    rs = roster(c); k = rs.index(r); grs = sorted((x for x in ROWS if x["g"] == g), key=lambda x: -x["t"])
    has = r["t"] is not None; tested = [x for x in rs if x["t"] is not None]   # new students may not have a CHSB result yet
    place = sorted(tested, key=lambda x: -x["t"]).index(r) + 1 if has else None; gplace = grs.index(r) + 1 if has else None
    j = head_of(c)
    import studentbday as _SBD   # birthday chip / row / today's strip, filled from the database (day + month only)
    bdban, bdchip, bdfact, bdjs = _SBD.profile(lang, i, c, r["n"], ctx.get("SB", ("", "")))
    # hero
    medal = "" if not has else (f'<span class="tpchip gold">{"🥇🥈🥉"[place - 1]} {T["top"][i].format(k=place, n=len(tested))}</span>' if place <= 3
             else f'<span class="tpchip">{sv(TP.I_STAR, 16)} {T["top"][i].format(k=place, n=len(tested))}</span>')
    chips = (f'<a class="tpchip lead" href="{h(csub(c))}">{sv(TP.I_USR, 16)} {T["pupil"][i].format(c=c)}</a>' + medal
             + (f'<a class="tpchip" href="{h(TP.sub_of(j))}">{sv(TP.I_TEAM, 16)} {T["head"][i]}: {esc(TP.name(j, lang))}</a>' if j is not None else "")) + bdchip
    port = TP.portrait("students", _sslug(r), up, esc(r["n"]), esc(r["n"] + " · " + c), (PHOTOS.get(_sslug(r)) or {}).get("p"))
    share = f'<div class="tpqs"><button type="button" class="tpq" id="tpsh">{sv(TP.I_SHARE, 18)}<span>{X["share"][i]}</span></button><span id="tpok" role="status"></span></div>'
    hero = (f'<p class="rsback"><a href="{h(csub(c))}">← {T["cls"][i].format(c=c)}</a></p>{bdban}'
            f'<div class="tphero{" hasp" if port else ""}" style="--ac:{col}">{port or f'<div class="tpav"><span>{esc(_ini(r["n"]))}</span></div>'}<div class="tpht"><h2>{esc(r["n"])}</h2><div class="tpchips">{chips}</div>{share}</div></div>')
    # tiles
    tiles = [(f'{_pct(r["t"])}%', T["t_res"][i], TP.I_STAR, col), (f'{r["ok"]}/{r["qn"]}', T["t_ok"][i], TP.I_BOOK, "#2a7fd1"),
             (f'{place}/{len(tested)}', T["t_cls"][i], TP.I_USR, "#d4a017"), (f'{gplace}/{len(grs)}', T["t_grd"][i].format(g=g), TP.I_TEAM, "#7c3aed")] if has else []
    tiles = ('<div class="actiles">' + "".join(f'<div class="actile" style="--ac:{c_}"><span class="aci">{sv(p_)}</span><b>{v}</b><span>{l}</span></div>' for v, l, p_, c_ in tiles) + '</div>') if has else ""
    # facts card + result card
    facts = bdfact + (f'<div><dt>{T["f_cls"][i]}</dt><dd><a href="{h(csub(c))}">{c}</a></dd></div><div><dt>{T["f_grade"][i]}</dt><dd>{T["grade"][i].format(g=g)}</dd></div>'
             + (f'<div><dt>{T["head"][i]}</dt><dd><a href="{h(TP.sub_of(j))}">{esc(TP.name(j, lang))}</a></dd></div>' if j is not None else "")
             + (f'<div><dt>{T["f_test"][i]}</dt><dd>CHSB · {RS.tname(t["term"], i)} · {_date(t["date"], i)}</dd></div>'
                + f'<div><dt>{T["f_avg"][i]}</dt><dd>{T["vs"][i].format(c=_pct(st["avg"]), g=g, r=_pct(st["gavg"]))}</dd></div>' if has
                else f'<div><dt>{T["f_test"][i]}</dt><dd>{NO_TEST[i]}</dd></div>'))
    rows = ""; best = None; worst = None
    for kk in RS.subjects([x for x in ROWS if x["g"] == g]):
        v = r["s"].get(kk)
        if v is None:
            continue
        a, b_ = st["subj"].get(kk, (None, None)); nm, sc, _ = RS.SUBJ[kk]
        rows += (f'<li style="--ac:{sc}"><span>{nm[i]}' + (f' <em class="kgup">▲ {T["above"][i]}</em>' if a is not None and v > a else "") + f'</span><div class="kg3">'
                 f'<i class="m" style="--w:{v}%"><em>{_pct(v)}%</em></i><i class="c" style="--w:{a or 0}%"></i><i class="g" style="--w:{b_ or 0}%"></i></div></li>')
        if best is None or v > best[1]:
            best = (nm[i], v, sc)
        if worst is None or v < worst[1]:
            worst = (nm[i], v, sc)
    sw = ""
    if best and worst and best[0] != worst[0]:
        sw = (f'<div class="kgsw"><div style="--ac:{best[2]}"><small>{T["strong"][i]}</small><b>{best[0]}</b><span>{_pct(best[1])}%</span></div>'
              f'<div style="--ac:{worst[2]}"><small>{T["grow"][i]}</small><b>{worst[0]}</b><span>{_pct(worst[1])}%</span></div></div>')
    donut = f'<div class="kgdn" style="--p:{r["t"] * 3.6}deg;--ac:{col}"><div><b>{_pct(r["t"])}%</b><small>{T["ok"][i].format(a=r["ok"], q=r["qn"])}</small></div></div>' if has else ""
    two = (f'<div class="actwo tprow"><div class="card tpfacts" id="tp-prof"><h3>{sv(TP.I_BOOK, 20)} {T["prof_h"][i]}</h3><dl>{facts}</dl></div>'
           f'<div class="card kgrc" id="tp-res"><h3>{sv(TP.I_STAR, 20)} {T["res_h"][i]}</h3><div class="kgrg">{donut}{sw}</div></div></div>') if has else \
          f'<div class="card tpfacts" id="tp-prof"><h3>{sv(TP.I_BOOK, 20)} {T["prof_h"][i]}</h3><dl>{facts}</dl></div>'
    subj = "" if not has else (f'<section class="tpsec" id="tp-subj"><h2>{sv(TP.I_CAP, 26)} {T["subj_h2"][i]}</h2><div class="card">'
            f'<div class="kgleg"><span class="kla">{T["me"][i]}</span><span class="klc">{T["cavg"][i]}</span><span class="klb">{T["gavg2"][i]}</span></div><ul class="kgbars kg3l">{rows}</ul></div></section>')
    # weekly schedule of the class
    tt, M, TS, BELLS = ctx["tt"], ctx["M"], ctx["TT_SUBJ"], ctx.get("BELLS", [])
    cl = tt["classes"].get(c) or {}; K = ["mon", "tue", "wed", "thu", "fri"]
    P = sorted({int(p) for d in K for p in (cl.get(d) or {})})
    sched = ""
    if False:  # weekly timetable left out of student profiles (see the class timetable instead)
        head = "".join(f"<th>{d}</th>" for d in X["days"][i]); trs = ""
        for p in range(1, max(P) + 1):
            cells = ""
            for d in K:
                xs = (cl.get(d) or {}).get(str(p)) or (cl.get(d) or {}).get(p)
                if xs:
                    s_ = xs[0][0]; sj = TS.get(s_, (s_,) * 4 + ("#0b7a8f",))
                    who = " / ".join(dict.fromkeys(esc(TP.name(M[tn], lang).split()[0]) for s2, tn in xs if M.get(tn) is not None))
                    cells += f'<td><span class="tpcell" style="--ac:{sj[4] if len(sj) > 4 else "#0b7a8f"}"><b>{sj[i]}</b><small>{who}</small></span></td>'
                else:
                    cells += "<td></td>"
            a_, e_ = BELLS[p - 1] if p - 1 < len(BELLS) else ("", "")
            trs += f'<tr><th><b>{p}</b><small>{a_}</small></th>{cells}</tr>'
        sched = (f'<section class="tpsec" id="tp-sched"><h2>{sv(TP.I_GRID, 26)} {X["sched_h"][i]}</h2><div class="card tpsched"><table><thead><tr><th></th>{head}</tr></thead><tbody>{trs}</tbody></table></div>'
                 f'<p><a class="btn s" href="{h("timetable/")}#{c}">{X["tt"][i]} →</a></p></section>')
    # teachers of the class
    tl = teachers_of(c, ctx); seen = []; 
    for (tj, s_), n in tl:
        if tj not in seen:
            seen.append(tj)
    tch = ""
    if seen:
        tch = (f'<section class="tpsec" id="tp-tch"><h2>{sv(TP.I_TEAM, 26)} {T["teachers_h2"][i]}</h2><div class="tpcoll">' + "".join(
            f'<a href="{h(TP.sub_of(tj))}" style="--ac:{TP.CATCOL.get(TEACHERS[tj][2], "#5b6472")}"><span>{TP.small(TEACHERS[tj][0], up, "", _ini(TP.name(tj, lang)))}</span>{esc(TP.name(tj, lang))}</a>'
            for tj in seen) + '</div></section>')
    # classmates
    pv, nx = rs[k - 1], rs[(k + 1) % len(rs)]
    mates = "".join(f'<a href="{h(x["sub"])}" style="--ac:{col}"><span>{esc(_ini(x["n"]))}</span>{esc(x["n"])}</a>' for x in rs if x is not r)
    cm = (f'<section class="tpsec" id="tp-coll"><h2>{sv(TP.I_USR, 26)} {T["mates"][i]} <em class="kgn">{len(rs) - 1}</em></h2>'
          f'<div class="kgpn"><a href="{h(pv["sub"])}">‹ {esc(pv["n"])}</a><a href="{h(nx["sub"])}">{esc(nx["n"])} ›</a></div><div class="tpcoll kgcm">{mates}</div></section>')
    nav = [("tp-prof", T["prof_h"][i], TP.I_BOOK)] + ([("tp-subj", T["subj_h2"][i], TP.I_CAP)] if has else []) + ([("tp-sched", X["nav_sched"][i], TP.I_GRID)] if sched else []) + \
          ([("tp-tch", T["teachers_n"][i], TP.I_TEAM)] if tch else []) + [("tp-coll", T["mates"][i], TP.I_USR)]
    nav = '<nav class="tpnav">' + "".join(f'<a href="#{a_}">{sv(ic, 16)} {t_}</a>' for a_, t_, ic in nav) + '</nav>'
    ach = ""
    if STU_ACH.get(r["n"]):
        its = ""
        for em, ti, de, dt, tj, ln in STU_ACH[r["n"]]:
            tl_ = f' · {STU_ACH_T[i]}: <a href="{h(TP.sub_of(tj))}">{esc(TP.name(tj, lang))}</a>' if tj is not None else ""
            its += (f'<li class="card"><span class="sach-em">{em}</span><div><b>{ti[i]}</b><small>{de[i]} · {_date(dt, i)}{tl_}</small>'
                    + (f'<a class="sach-ln" href="{h(ln)}">→</a>' if ln else "") + '</div></li>')
        ach = f'<section class="tpsec" id="tp-ach"><h2>{sv(TP.I_STAR, 26)} {STU_ACH_H[i]}</h2><ul class="sach">{its}</ul></section>'
        first = STU_ACH[r["n"]][0]
        hero = hero.replace('<div class="tpchips">', f'<div class="tpchips"><a class="tpchip gold" href="#tp-ach">{first[0]} {first[1][i]}</a>', 1)
        nav = nav.replace('<nav class="tpnav">', f'<nav class="tpnav"><a href="#tp-ach">{sv(TP.I_STAR, 16)} {STU_ACH_H[i]}</a>', 1)
    # certificates: built from certs_data.py, then refreshed live from the portal (stucerts.py)
    import stucerts as _SC
    import clubs as _CLBX
    lst = sorted(STU_CERTS.get(r["n"], []), key=lambda x: x[3], reverse=True)
    its = _cert_items(lst, i)
    _ui = json.dumps({k: v[i] for k, v in CERT_UI.items()}, ensure_ascii=False).replace("</", "<\\/")
    cert = (f'<section class="tpsec" id="tp-cert" data-stu="{esc(r["n"])}" data-ui=\'{esc(_ui)}\' data-cfg=\'{esc(_SC.cfg(r, h, lang, (PHOTOS.get(_sslug(r)) or {}).get("p", "")))}\'{"" if lst else " hidden"}>'
            f'<h2>{sv(TP.I_CAP, 26)} {CERT_H[i]} <em class="kgn">{len(lst)}</em></h2><div class="lc-live">' + (f'<ul class="scert">{its}</ul>' if lst else '') + '</div>'
            f'<p class="scert-lock">🔒 <span>{CERT_LOCK[i]}</span></p><p class="kgsub lc-src">{CERT_SRC[i]}</p></section>{_SC.script(i, _CLBX.SB)}{CERT_JS}')
    nav = nav.replace('</nav>', f'<a href="#tp-cert" id="tpncert"{"" if lst else " hidden"}>{sv(TP.I_CAP, 16)} {CERT_H[i]}</a></nav>', 1)
    if lst:
        hero = hero.replace('<div class="tpchips">', f'<div class="tpchips"><a class="tpchip gold" href="#tp-cert">🎓 {CERT_H[i]}: <span id="tpcc">{len(lst)}</span></a>', 1)
    return f'{hero}{tiles}{nav}{ach}{cert}{two}{subj}{sched}{tch}{cm}{TP.share_js(i)}{bdjs}' + (TP.LB_JS if port else '')


def name(sub, i, lang):
    if sub == SUB:
        return NAME[i]
    if sub in CSUBS:
        return T["cls"][i].format(c=CSUBS[sub])
    return STU[sub]["n"]


def desc(sub, i):
    if sub == SUB:
        return DESC[i].format(k=len(CLASSES))
    if sub in CSUBS:
        c = CSUBS[sub]; j = head_of(c)
        return T["desc_c"][i].format(c=c, h=TP.name(j, ("kaa", "en", "uz", "ru")[i]) if j is not None else "—", n=len(roster(c)))
    r = STU[sub]
    return T["desc_s"][i].format(n=r["n"], c=r["c"])


def crumbs(sub, i, h):
    if sub == SUB:
        return ""
    c = f'<a href="{h(SUB)}">{NAME[i]}</a> <span aria-hidden="true">›</span> '
    if sub in STU:
        cc = STU[sub]["c"]
        c += f'<a href="{h(csub(cc))}">{T["cls"][i].format(c=cc)}</a> <span aria-hidden="true">›</span> '
    return c


CSS = """
.kglead{color:var(--soft);font-size:16px}
.kgg{margin:22px 0}.kgg h2{display:flex;align-items:center;gap:10px;font-size:20px;margin:0 0 12px}
.kgg h2 span{width:34px;height:34px;border-radius:10px;background:var(--ac);color:#fff;display:grid;place-items:center;font-size:16px}
.kgcs{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.kgc{display:flex;flex-direction:column;gap:12px;padding:16px;border-radius:18px;border:1px solid var(--line);border-top:5px solid var(--ac);background:var(--card);text-decoration:none;color:var(--ink);transition:transform .2s,box-shadow .2s}
.kgc:hover{transform:translateY(-3px);box-shadow:0 12px 26px rgba(10,40,60,.12)}
.kgcl{font:800 30px/1 Inter,sans-serif;color:var(--ac)}
.kgh{display:flex;gap:10px;align-items:center}.kgh span:last-child{display:flex;flex-direction:column}.kgh small{font-size:11.5px;color:var(--soft);font-weight:700;text-transform:uppercase;letter-spacing:.3px}.kgh b{font-size:14px}
.kgav{width:40px;height:40px;flex:none;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:var(--ac,#0b7a8f);color:#fff;font-weight:700;font-size:14px}
.kgav img{width:100%;height:100%;object-fit:cover}.kgav.big{width:64px;height:64px;font-size:20px}
.kgf{display:flex;align-items:center}.kgf i{width:28px;height:28px;border-radius:50%;margin-right:-7px;border:2px solid var(--card);display:grid;place-items:center;font:700 10.5px Inter,sans-serif;font-style:normal;color:#fff;background:color-mix(in srgb,var(--ac) 70%,#000 0%)}
.kgf i:nth-child(2n){background:color-mix(in srgb,var(--ac) 55%,#fff)}.kgf em{margin-left:14px;font-style:normal;font-size:12px;color:var(--soft);font-weight:700}
.kgs{font-size:13px;color:var(--soft)}.kgs b{color:var(--ink)}
.kghero{display:grid;grid-template-columns:210px 1fr;gap:22px;align-items:stretch;margin-bottom:26px}
.kgbig{border-radius:24px;background:linear-gradient(150deg,var(--ac),color-mix(in srgb,var(--ac) 60%,#0b1f33));color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:20px;box-shadow:0 14px 30px color-mix(in srgb,var(--ac) 35%,transparent)}
.kgbig b{font:900 64px/1 Inter,sans-serif;letter-spacing:-1px}.kgbig span{opacity:.85;font-weight:600;margin-top:6px}
.kghr{display:flex;flex-direction:column;gap:12px}
.kghd{display:flex;align-items:center;gap:14px;padding:12px 16px;border-radius:18px;border:1px solid var(--line);background:var(--card);text-decoration:none;color:var(--ink)}
.kghd:hover{border-color:var(--ac,#0b7a8f)}.kghd span:nth-child(2){display:flex;flex-direction:column;flex:1}.kghd small{font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:.3px;color:var(--soft)}.kghd b{font-size:18px}.kghd em{font-style:normal;color:var(--soft);font-size:14px}.kghd i{font-style:normal;color:var(--soft)}
.kghd.sm b{font-size:15px}
.kgtiles{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.kgtiles div{padding:12px 14px;border-radius:14px;background:var(--card);border:1px solid var(--line);border-top:4px solid var(--ac)}.kgtiles b{display:block;font-size:26px;color:var(--ac)}.kgtiles span{font-size:13px;color:var(--soft)}
.kgsec{margin:28px 0}.kgsec h2{display:flex;align-items:center;gap:10px}.kgn{font-style:normal;font-size:14px;background:color-mix(in srgb,var(--ink) 8%,transparent);border-radius:999px;padding:2px 10px}
.kgsub{color:var(--soft);margin-top:-4px}
.kgsh{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}.kgsh h2{margin:0}
.kgtools{display:flex;gap:8px;flex-wrap:wrap}.kgtools input{min-width:220px;padding:9px 12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:inherit}
.kgsort{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden}.kgsort button{border:0;background:var(--card);color:var(--ink);padding:8px 12px;font:600 13.5px Inter,sans-serif;cursor:pointer}.kgsort button.on{background:#0b7a8f;color:#fff}
.kgsts{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin-top:14px}
.kgst{position:relative;display:flex;align-items:center;gap:10px;padding:10px 12px 14px;border-radius:14px;border:1px solid var(--line);background:var(--card);text-decoration:none;color:var(--ink);overflow:hidden}
.kgst:hover{border-color:var(--ac)}.kgst[hidden]{display:none}
.kgsa{width:44px;height:44px;overflow:hidden;flex:none;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:14px;color:var(--ac);background:color-mix(in srgb,var(--ac) 14%,transparent)}.kgsa img{width:100%;height:100%;object-fit:cover;display:block}.kgsa img.cf{transform:scale(1.5);transform-origin:50% 38%}.kgsa:has(img){box-shadow:0 0 0 2px var(--card,#fff),0 0 0 4px color-mix(in srgb,var(--ac) 55%,transparent)}
.kgst span:nth-child(2){display:flex;flex-direction:column;min-width:0}.kgst b{font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kgst small{color:var(--soft);font-size:12.5px;font-weight:600}
.kgst i{position:absolute;left:0;bottom:0;height:4px;width:var(--w);background:var(--ac);opacity:.75}
.kgleg{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;margin:6px 0 10px}.kgleg span::before{content:"";display:inline-block;width:14px;height:10px;border-radius:3px;margin-right:6px;vertical-align:0}
.kgleg span{font:inherit;text-transform:none;letter-spacing:0}.kgleg .kla::before{background:#0b7a8f}.kgleg .klb::before{background:color-mix(in srgb,var(--ink) 25%,transparent)}.kgleg .klc::before{background:color-mix(in srgb,#0b7a8f 40%,transparent)}.kgleg .klm::before{width:3px;height:14px;background:var(--ink);opacity:.55}
.kgbars{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.kgbars li{display:grid;grid-template-columns:minmax(120px,26%) 1fr;gap:12px;align-items:center;font-size:14px}
.kgbars li>div{position:relative;height:26px;border-radius:8px;background:color-mix(in srgb,var(--ink) 5%,transparent)}
.kgbars li>div i{position:absolute;left:0;top:0;bottom:0;width:var(--w);border-radius:8px;background:var(--ac);display:flex;align-items:center;justify-content:flex-end;animation:sbIn .9s cubic-bezier(.2,.8,.2,1)}
.kgbars li>div i em{font-style:normal;font:700 12px Inter,sans-serif;color:#fff;padding-right:8px}
.kgbars li>div u{position:absolute;top:-3px;bottom:-3px;left:var(--w);width:3px;border-radius:2px;background:var(--ink);opacity:.55}
.kg3l li>div{height:auto;background:none;display:grid;gap:3px}
.kg3l li>div i{position:relative;height:22px;border-radius:6px}
.kg3l li>div i.c,.kg3l li>div i.g{height:7px;border-radius:4px}.kg3l li>div i.c{background:color-mix(in srgb,var(--ac) 40%,transparent)}.kg3l li>div i.g{background:color-mix(in srgb,var(--ink) 22%,transparent)}
.kgup{font-style:normal;font-size:11px;font-weight:700;color:#15803d;margin-left:4px;white-space:nowrap}
.kgts{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.kgt{display:flex;align-items:center;gap:10px;padding:8px 12px 8px 8px;border-radius:14px;border:1px solid var(--line);background:var(--card);text-decoration:none;color:var(--ink)}
.kgt:hover{border-color:var(--ac)}.kgt span:last-child{display:flex;flex-direction:column;min-width:0}.kgt b{font-size:14px}.kgt small{font-size:12.5px;color:var(--soft)}
.kgother{display:flex;flex-wrap:wrap;gap:6px;margin:24px 0 10px}.kgother a{padding:6px 12px;border-radius:10px;border:1px solid var(--line);text-decoration:none;color:var(--ink);font-weight:700;font-size:14px}
.kgother a:hover,.kgother a.on{background:var(--ac);border-color:var(--ac);color:#fff}
.kgsp{display:grid;grid-template-columns:auto 1fr auto;gap:20px;align-items:center;padding:20px;border-radius:24px;background:linear-gradient(135deg,color-mix(in srgb,var(--ac) 12%,var(--card)),var(--card));border:1px solid var(--line)}
.kgspa{width:96px;height:96px;border-radius:50%;display:grid;place-items:center;font:800 34px Inter,sans-serif;color:#fff;background:linear-gradient(150deg,var(--ac),color-mix(in srgb,var(--ac) 60%,#0b1f33));box-shadow:0 10px 24px color-mix(in srgb,var(--ac) 35%,transparent)}
.kgsp h2{margin:0 0 4px;font-size:28px}.kgsp p{margin:0 0 8px}.kgsp p a{font-weight:700;color:var(--ac)}
.kgmed{display:inline-block;padding:4px 12px;border-radius:999px;font-weight:700;font-size:13px;background:#fdf3d7;color:#8a6100}.kgmed.m4{background:color-mix(in srgb,var(--ac) 12%,transparent);color:var(--ac)}
.kgres .kgrg{display:grid;grid-template-columns:190px 1fr;gap:24px;align-items:center;margin:6px 0 18px}
.kgdn{width:180px;height:180px;border-radius:50%;background:conic-gradient(var(--ac) var(--p),color-mix(in srgb,var(--ink) 8%,transparent) 0);display:grid;place-items:center}
.kgdn div{width:136px;height:136px;border-radius:50%;background:var(--card);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10px}
.kgdn b{font-size:34px;color:var(--ac)}.kgdn small{font-size:11.5px;color:var(--soft);line-height:1.3}
.kgvs{color:var(--soft);margin:0 0 12px}
.kgsw{display:grid;grid-template-columns:1fr 1fr;gap:10px}.kgsw div{padding:12px 14px;border-radius:14px;border:1px solid var(--line);border-left:5px solid var(--ac);background:var(--card);display:flex;flex-direction:column}
.kgsw small{font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:.3px;color:var(--soft)}.kgsw b{font-size:16px}.kgsw span{font-size:22px;font-weight:800;color:var(--ac)}
.kgpn{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:14px}.kgpn a{padding:8px 14px;border-radius:12px;border:1px solid var(--line);text-decoration:none;color:var(--ink);font-weight:600;font-size:14px}.kgpn a:hover{border-color:#0b7a8f}
.kgmates{display:flex;flex-wrap:wrap;gap:6px}.kgmates a{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;text-decoration:none;font:700 12.5px Inter,sans-serif;color:var(--ac);background:color-mix(in srgb,var(--ac) 12%,transparent)}
.kgmates a:hover,.kgmates a.on{background:var(--ac);color:#fff}
.kgpriv{margin-top:20px}
.kgrc .kgrg{display:grid;grid-template-columns:auto 1fr;gap:18px;align-items:center}.kgrc .kgsw{grid-template-columns:1fr}
.kgcm a>span{background:color-mix(in srgb,var(--ac) 14%,transparent);color:var(--ac);font-weight:800;font-size:13px;display:grid;place-items:center}
@media (max-width:760px){.kgrc .kgrg{grid-template-columns:1fr;justify-items:center}.kgrc .kgsw{width:100%}.kghero{grid-template-columns:1fr}.kgbig{flex-direction:row;gap:12px;justify-content:flex-start;padding:16px 20px}.kgbig b{font-size:44px}
.kgsp{grid-template-columns:auto 1fr}.kgsp .kghd{grid-column:1/-1}.kgspa{width:72px;height:72px;font-size:26px}.kgsp h2{font-size:22px}
.kgres .kgrg{grid-template-columns:1fr;justify-items:center}.kgsw{width:100%}.kgbars li{grid-template-columns:1fr;gap:4px}.kgtools input{min-width:0;flex:1}}
"""
