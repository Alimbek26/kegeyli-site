# "Check an order" (verify/order/), 4 languages. Reached from the QR code on a director's order (portal/orders.html).
# The answer comes from ord_verify() (portal/sql/105-orders-kinds.sql): number, date, kind (a staff order only says "staff"), how many pupils, signed or not.
# Never shown: a pupil's, parent's or teacher's name, or a class. An order without a signed copy in the portal is NOT called valid.
import json
from certdesk import supabase
import letterverify as LV

SUB = "verify/order/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Buyrıqtı tekseriw", "Check a school order", "Buyruqni tekshirish", "Проверка приказа")
DESC = L("Mektep direktorınıń buyrıǵı haqıyqıy ekenin QR kod yamasa 12 belgili kod arqalı tekseriń.", "Check that an order of the school director is genuine with its QR code or 12-character code.",
         "Maktab direktorining buyrug‘i haqiqiyligini QR kod yoki 12 belgili kod orqali tekshiring.", "Проверьте подлинность приказа директора школы по QR-коду или 12-значному коду.")
T = {
 "h": L("Bul buyrıq haqıyqıy ma?", "Is this order genuine?", "Bu buyruq haqiqiymi?", "Этот приказ подлинный?"),
 "p": L("Portalda tayarlanǵan hár bir buyrıqtıń óz kodı bar. Kod boyınsha mektep dizimindegi nomer hám sáne ashıladı. Olardı qaǵazdaǵı menen salıstırıń.",
        "Every order made in the portal has its own code. The code opens the number and date in the school’s register. Compare them with the paper.",
        "Portalda tayyorlangan har bir buyruqning o‘z kodi bor. Kod bo‘yicha maktab ro‘yxatidagi raqam va sana ochiladi. Ularni qog‘ozdagi bilan solishtiring.",
        "У каждого приказа из портала свой код. По нему открываются номер и дата из реестра школы. Сравните их с бумагой."),
 "priv": L("Oqıwshılardıń atı hám klası bul jerde kórsetilmeydi.", "Students’ names and classes are not shown here.", "O‘quvchilarning ismi va sinfi bu yerda ko‘rsatilmaydi.", "Имена и классы учеников здесь не показываются."),
 "code": LV.T["code"], "code_h": L("12 belgi, buyrıqtıń tómeninde", "12 characters, at the bottom of the order", "12 ta belgi, buyruqning pastida", "12 символов, внизу приказа"),
 "check": LV.T["check"], "wait": LV.T["wait"],
 "valid_h": L("Buyrıq mektep diziminde bar", "The order is in the school’s register", "Buyruq maktab ro‘yxatida bor", "Приказ есть в реестре школы"),
 "valid_p": L("Qol qoyılǵan nusqası mektepte saqlanbaqta. Nomer hám sáne qaǵazdaǵı menen birdey bolıwı kerek.", "The school keeps its signed copy. The number and date must match the paper.",
              "Imzolangan nusxasi maktabda saqlanmoqda. Raqam va sana qog‘ozdagi bilan bir xil bo‘lishi kerak.", "Подписанная копия хранится в школе. Номер и дата должны совпадать с бумагой."),
 "pending_h": L("Ele tastıyıqlanbaǵan", "Not confirmed yet", "Hali tasdiqlanmagan", "Ещё не подтверждён"),
 "pending_p": L("Buyrıq tayarlanǵan, biraq qol qoyılǵan nusqası portalǵa júklenbegen. Mektepten sorań.", "The order was prepared, but its signed copy is not in the portal yet. Please ask the school.",
                "Buyruq tayyorlangan, lekin imzolangan nusxasi portalga yuklanmagan. Maktabdan so‘rang.", "Приказ подготовлен, но подписанной копии в портале ещё нет. Уточните в школе."),
 "cancelled_h": L("Buyrıq biykarlanǵan", "The order was cancelled", "Buyruq bekor qilingan", "Приказ отменён"),
 "cancelled_p": L("Bul buyrıq endi kúshinde emes.", "This order is no longer in force.", "Bu buyruq endi kuchda emas.", "Этот приказ больше не действует."),
 "notfound_h": LV.T["notfound_h"], "notfound_p": L("Bunday kodlı buyrıq joq. Kodtı qaytadan tekseriń yamasa mektep penen baylanısıń.", "There is no order with this code. Check the code again or contact the school.",
                "Bunday kodli buyruq yo‘q. Kodni qayta tekshiring yoki maktab bilan bog‘laning.", "Приказа с таким кодом нет. Проверьте код ещё раз или свяжитесь со школой."),
 "invalid_h": LV.T["invalid_h"], "invalid_p": LV.T["invalid_p"], "error_h": LV.T["error_h"], "error_p": LV.T["error_p"],
 "no": L("Buyrıq nomeri", "Order number", "Buyruq raqami", "Номер приказа"), "date": L("Sánesi", "Date", "Sanasi", "Дата"), "kind": L("Mazmunı", "Subject", "Mazmuni", "Содержание"),
 "k_class_transfer": L("Parallel klasqa ótkeriw", "Transfer to a parallel class", "Parallel sinfga o‘tkazish", "Перевод в параллельный класс"),
 "k_pupil_admit": L("Mektepke qabıl etiw", "Admission to the school", "Maktabga qabul qilish", "Приём в школу"),
 "k_pupil_leave": L("Mektepten shıǵarıw (ketiw)", "Leaving the school", "Maktabdan chiqarish (ketish)", "Выбытие из школы"),
 "k_pupil_promote": L("Keyingi klasqa ótkeriw", "Moving up to the next class", "Keyingi sinfga o‘tkazish", "Перевод в следующий класс"),
 "k_pupil_graduate": L("Mektepti pitkeriw", "Graduation", "Maktabni bitirish", "Выпуск"),
 "k_staffing": L("Shtat kestesi", "Staffing table", "Shtat jadvali", "Штатное расписание"),
 "k_special_classes": L("Qánigelestirilgen klasslar", "Specialized classes", "Ixtisoslashtirilgan sinflar", "Специализированные классы"),
 "k_lesson_time": L("Sabaq waqtın ózgertiw", "Change of lesson times", "Dars vaqtini o‘zgartirish", "Изменение времени уроков"),
 "k_class_heads": L("Klass basshıları", "Class teachers", "Sinf rahbarlari", "Классные руководители"),
 "k_method_groups": L("Metodbirlespeler", "Subject groups", "Metodbirlashmalar", "Методобъединения"),
 "k_duty": L("Náwbetshilik", "Duty list", "Navbatchilik", "Дежурство"),
 "k_workload": L("Oqıw júklemesi (tarifikaciya)", "Teaching load", "O‘quv yuklamasi (tarifikatsiya)", "Учебная нагрузка (тарификация)"),
 "k_commission": L("Komissiya dúziw", "Commission", "Komissiya tuzish", "Создание комиссии"),
 "k_clubs": L("Dógerekler", "Clubs", "To‘garaklar", "Кружки"),
 "k_olympiad": L("Pán olimpiadası", "Subject olympiad", "Fan olimpiadasi", "Предметная олимпиада"),
 "k_exam": L("Imtixanlar", "Exams", "Imtihonlar", "Экзамены"),
 "k_event": L("Sayaxat yamasa ilaj", "Trip or event", "Sayohat yoki tadbir", "Поездка или мероприятие"),
 "k_labour_safety": L("Miynetti qorǵaw", "Labour protection", "Mehnat muhofazasi", "Охрана труда"),
 "k_fire_safety": L("Órt qáwipsizligi", "Fire safety", "Yong‘in xavfsizligi", "Пожарная безопасность"),
 "k_pupil_absence": L("Uzaq múddetli ruqsat", "Long leave", "Uzoq muddatli ruxsat", "Длительное отсутствие"),
 "k_pupil_award": L("Oqıwshılardı xoshametlew", "Awards and certificates", "O‘quvchilarni rag‘batlantirish", "Награждение учеников"),
 "k_work_plan": L("Jıllıq jumıs jobası", "Yearly work plan", "Yillik ish rejasi", "Годовой план работы"),
 "k_timetable": L("Sabaq kestesi", "Timetable", "Dars jadvali", "Расписание уроков"),
 "k_lesson_replace": L("Sabaqlardı almastırıw", "Replacing lessons", "Darslarni almashtirish", "Замена уроков"),
 "k_admission": L("Qabıl etiw komissiyası", "Admission commission", "Qabul komissiyasi", "Приёмная комиссия"),
 "k_attestation": L("Pedagoglar attestaciyası", "Teachers’ attestation", "Pedagoglar attestatsiyasi", "Аттестация педагогов"),
 "k_canteen": L("Awqatlanıw hám asxana", "School meals and canteen", "Ovqatlanish va oshxona", "Питание и столовая"),
 "k_inventory": L("Inventarizaciya", "Inventory of property", "Inventarizatsiya", "Инвентаризация"),
 "k_seal_archive": L("Mór, blanka hám arxiv", "Seal, letterheads and archive", "Muhr, blanka va arxiv", "Печать, бланки и архив"),
 "k_civil_protection": L("Puqara qorǵanısı", "Civil protection", "Fuqaro muhofazasi", "Гражданская защита"),
 "k_pupil": L("Oqıwshılar boyınsha buyrıq", "Order on students", "O‘quvchilar bo‘yicha buyruq", "Приказ по ученикам"),
 "k_prof_day": L("Kásiplik rawajlanıw kúni", "Professional Development Day", "Kasbiy rivojlanish kuni", "День профессионального развития"),
 "k_general": L("Mektep jumısı boyınsha buyrıq", "Order on school work", "Maktab ishi bo‘yicha buyruq", "Приказ по деятельности школы"),
 "k_staff": L("Xızmetkerler boyınsha buyrıq", "Staff order", "Xodimlar bo‘yicha buyruq", "Приказ по личному составу"),
 "n": L("Oqıwshılar sanı", "Number of students", "O‘quvchilar soni", "Число учеников"), "c_on": L("Biykarlanǵan sánesi", "Cancelled on", "Bekor qilingan sana", "Дата отмены"),
 "ask": L("Sorawıńız bar ma?", "Questions?", "Savolingiz bormi?", "Есть вопросы?"),
}


def body(i, lang, phone, phone_txt, email, tg):
    tx = {k: v[i] for k, v in T.items()}
    url, key = supabase()
    form = (f'<form class="lv-form" id="ov-f" autocomplete="off" novalidate><label for="ov-c">{tx["code"]} <small>· {tx["code_h"]}</small></label>'
            f'<input id="ov-c" name="c" placeholder="K7QM-2XPA-94HT" maxlength="16" spellcheck="false"><button class="btn p" type="submit">{tx["check"]}</button></form>')
    return (LV.CSS + f'<div class="lv-hero"><div><h2>{tx["h"]}</h2><p class="lead2">{tx["p"]}</p><p class="note">{tx["priv"]}</p></div>{form}</div><div class="lv-res" id="ov-res" aria-live="polite"></div>'
            f'<div class="card"><h3>{tx["ask"]}</h3><p class="btns"><a class="btn s" href="mailto:{email}">✉ {email}</a> <a class="btn s" href="tel:{phone}">☎ {phone_txt}</a> <a class="btn s" href="{tg}" rel="noopener">Telegram</a></p></div>'
            f'<script>window.OV={json.dumps({"api": url + "/rest/v1/rpc/ord_verify", "key": key, "t": tx}, ensure_ascii=False)};</script><script>{JS}</script>')


JS = r"""(function(){
var V=window.OV,t=V.t,f=document.getElementById('ov-f'),C=document.getElementById('ov-c'),R=document.getElementById('ov-res');
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function d(s){return String(s||'').slice(0,10).split('-').reverse().join('.')}
function norm(v){return String(v||'').toUpperCase().replace(/[^A-Z0-9]/g,'')}
function fmt(c){return c.replace(/(.{4})(?=.)/g,'$1-')}
var M={valid:['ok','✓'],pending:['warn','!'],cancelled:['bad','✕'],notfound:['bad','?'],invalid:['warn','!'],error:['warn','!']};
function show(r){
  var s=M[r.status]?r.status:'error',m=M[s],o=r.order,h='';
  if(o){h='<div class="lv-body"><dl class="lv-dl">';[[t.no,'№ '+o.no],[t.date,d(o.date)],[t.kind,t['k_'+o.kind]||''],[t.n,o.n],[t.c_on,o.cancelled&&d(o.cancelled)]].forEach(function(x){if(x[1])h+='<dt>'+x[0]+'</dt><dd>'+esc(x[1])+'</dd>'});h+='</dl></div>'}
  R.innerHTML='<div class="lv-card lv-'+m[0]+'"><div class="lv-top"><span class="lv-ic" aria-hidden="true">'+m[1]+'</span><div><h3>'+t[s+'_h']+'</h3><p>'+t[s+'_p']+'</p></div></div>'+h+'</div>';
  R.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function check(c){
  c=norm(c);C.value=c?fmt(c):'';
  if(!/^[A-HJ-NP-Z2-9]{12}$/.test(c))return show({status:'invalid'});
  history.replaceState(null,'',location.pathname+'?c='+c);
  R.innerHTML='<div class="lv-card lv-info"><div class="lv-top"><span class="lv-spin"></span>'+t.wait+'</div></div>';
  var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},25000);
  fetch(V.api,{method:'POST',headers:{'Content-Type':'application/json',apikey:V.key},body:JSON.stringify({p_code:c}),signal:ctl&&ctl.signal}).then(function(r){return r.json()}).then(function(r){clearTimeout(tm);show(r&&r.ok?r:{status:'error'})}).catch(function(){clearTimeout(tm);show({status:'error'})});
}
f.addEventListener('submit',function(e){e.preventDefault();check(C.value)});
var q=new URLSearchParams(location.search);if(q.get('c'))check(q.get('c'));
})();"""
