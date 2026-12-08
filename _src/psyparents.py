# "Talk to the school psychologist" for parents (parents/psychologist/), 4 languages.
# A parent (no account needed) asks for a talk about their child. The request goes to the database function
# psy_parent_request (portal/sql/55-psych-more.sql) and lands in the psychologist's referral inbox in the portal.
# Nothing is shown back on this page: no names, no list. Limits in the database: 3 a day per device and per phone.
# A random device token (localStorage kqm_pp_token) is sent; the database keeps only its hash.
# Styles: prefix pp- in style.css.
import json

SUB = "parents/psychologist/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Mektep psixologı menen sóylesiw", "Talk to the school psychologist", "Maktab psixologi bilan gaplashish", "Поговорить со школьным психологом")
DESC = L("Ata-analar ushın: balańız haqqında mektep psixologı menen sóylesiwdi sorań. Dizimnen ótiw kerek emes, maǵlıwmatlar tek psixologqa baradı.",
         "For parents: ask the school psychologist for a talk about your child. No account needed; your message goes only to the psychologist.",
         "Ota-onalar uchun: farzandingiz haqida maktab psixologi bilan suhbat so‘rang. Ro‘yxatdan o‘tish shart emas, xabar faqat psixologga boradi.",
         "Для родителей: попросите о беседе со школьным психологом о вашем ребёнке. Регистрация не нужна, сообщение получит только психолог.")

T = {
 "lead": L("Balańızdıń kewil-kúyi, oqıwı yamasa doslarınıń arasındaǵı jaǵdayı sizdi qáweterlendire me? Mektep psixologı járdem beriwge tayar. Formanı toltırıń — ol sizge habarlasadı.",
           "Worried about your child’s mood, studies or friendships? The school psychologist is ready to help. Fill in the form and they will contact you.",
           "Farzandingizning kayfiyati, o‘qishi yoki do‘stlari orasidagi holati sizni xavotirga solyaptimi? Maktab psixologi yordam berishga tayyor. Formani to‘ldiring — u siz bilan bog‘lanadi.",
           "Вас беспокоит настроение ребёнка, учёба или отношения с друзьями? Школьный психолог готов помочь. Заполните форму — он с вами свяжется."),
 "urgent_t": L("Shuǵıl jaǵday bolsa,", "If it is an emergency,", "Shoshilinch holat bo‘lsa,", "Если ситуация срочная,"),
 "urgent": L("formanı kútpeń: tez járdem — 103, policiya — 102, mektep — {p}.", "do not wait for the form: ambulance 103, police 102, school {p}.",
             "formani kutmang: tez yordam — 103, politsiya — 102, maktab — {p}.", "не ждите ответа на форму: скорая — 103, полиция — 102, школа — {p}."),
 "s1": L("Balańız", "Your child", "Farzandingiz", "Ваш ребёнок"),
 "child": L("Atı-familiyası", "Full name", "Ism-familiyasi", "Имя и фамилия"),
 "child_ph": L("Mısalı: Aliyev Sardor", "e.g. Aliyev Sardor", "Masalan: Aliyev Sardor", "Например: Алиев Сардор"),
 "cls": L("Klası", "Class", "Sinfi", "Класс"),
 "cls_pick": L("Tańlań", "Choose", "Tanlang", "Выберите"),
 "s2": L("Ne sizdi qáweterlendiredi?", "What worries you?", "Sizni nima xavotirga solmoqda?", "Что вас беспокоит?"),
 "s2_p": L("Bir yamasa bir neshesin tańlań.", "Pick one or more.", "Bittasini yoki bir nechtasini tanlang.", "Выберите один или несколько пунктов."),
 "c_mood": L("Kewilsiz, qayǵılı", "Low mood, sad", "Kayfiyatsiz, g‘amgin", "Подавлен, грустит"),
 "c_behaviour": L("Minez-qulqı ózgerdi", "Behaviour changed", "Xulqi o‘zgardi", "Изменилось поведение"),
 "c_conflict": L("Doslar menen janjal", "Conflicts with friends", "Do‘stlar bilan janjal", "Конфликты с друзьями"),
 "c_bullying": L("Qorlaw, kemsitiw", "Bullying", "Tazyiq, kamsitish", "Травля"),
 "c_grades": L("Oqıwı tómenledi", "Studies got worse", "O‘qishi pasaydi", "Ухудшилась учёба"),
 "c_absence": L("Mektepke barǵısı kelmeydi", "Does not want to go to school", "Maktabga borgisi kelmaydi", "Не хочет ходить в школу"),
 "c_family": L("Shańaraqtaǵı ózgerisler", "Changes in the family", "Oiladagi o‘zgarishlar", "Перемены в семье"),
 "c_health": L("Sharshaw, uyqı", "Tiredness, sleep", "Charchoq, uyqu", "Усталость, сон"),
 "c_other": L("Basqa", "Other", "Boshqa", "Другое"),
 "s3": L("Qanshelli tez?", "How soon?", "Qanchalik tez?", "Как скоро?"),
 "u_normal": L("Kúte aladı", "Can wait", "Kuta oladi", "Может подождать"),
 "u_soon": L("Usı háptede", "This week", "Shu haftada", "На этой неделе"),
 "u_urgent": L("Tezirek", "As soon as possible", "Imkon qadar tez", "Как можно скорее"),
 "msg": L("Qısqasha jazıń (shárt emes)", "A few words (optional)", "Qisqacha yozing (shart emas)", "Коротко опишите (необязательно)"),
 "msg_ph": L("Ne bayqadıńız, qashannan beri?", "What have you noticed, and since when?", "Nimani sezdingiz, qachondan beri?", "Что вы заметили и с какого времени?"),
 "s4": L("Siz", "You", "Siz", "Вы"),
 "parent": L("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "rel": L("Siz balaǵa kim bolasız?", "You are the child’s…", "Siz bolaga kim bo‘lasiz?", "Кем вы приходитесь ребёнку?"),
 "rel_mother": L("Anası", "Mother", "Onasi", "Мама"),
 "rel_father": L("Ákesi", "Father", "Otasi", "Папа"),
 "rel_guardian": L("Qáwenderi", "Guardian", "Vasiysi", "Опекун"),
 "rel_other": L("Basqa", "Other", "Boshqa", "Другое"),
 "phone": L("Telefon nomeri", "Phone number", "Telefon raqami", "Номер телефона"),
 "contact": L("Siz benen qalay baylanısayıq?", "How should we contact you?", "Siz bilan qanday bog‘lanaylik?", "Как с вами связаться?"),
 "k_call": L("Telefon", "Call me", "Qo‘ng‘iroq", "Позвонить"),
 "k_telegram": L("Telegram", "Telegram", "Telegram", "Telegram"),
 "k_meet": L("Mektepte ushırasıw", "Meet at school", "Maktabda uchrashish", "Встреча в школе"),
 "consent": L("Mektep psixologı usı maǵlıwmatlar boyınsha men menen baylanısıwına ruqsat beremen.",
              "I agree that the school psychologist may contact me about this.",
              "Maktab psixologi shu ma’lumotlar bo‘yicha men bilan bog‘lanishiga roziman.",
              "Я согласен(на), чтобы школьный психолог связался со мной по этому вопросу."),
 "privacy": L("Xabarıńızdı tek mektep psixologı hám mektep basshılıǵı kóredi. Muǵallimler hám oqıwshılar kórmeydi.",
              "Only the school psychologist and the school administration see your message. Teachers and students do not.",
              "Xabaringizni faqat maktab psixologi va maktab rahbariyati ko‘radi. O‘qituvchilar va o‘quvchilar ko‘rmaydi.",
              "Ваше сообщение видят только школьный психолог и администрация. Учителя и ученики — нет."),
 "send": L("Jiberiw", "Send", "Yuborish", "Отправить"),
 "sending": L("Jiberilmekte…", "Sending…", "Yuborilmoqda…", "Отправляем…"),
 "ok_h": L("Raxmet! Sorawıńız jiberildi", "Thank you! Your request has been sent", "Rahmat! So‘rovingiz yuborildi", "Спасибо! Запрос отправлен"),
 "ok_p": L("Mektep psixologı sizge jaqın arada habarlasadı. Shuǵıl bolsa, mektepke telefon etiń: {p}.",
           "The school psychologist will contact you soon. If it is urgent, call the school: {p}.",
           "Maktab psixologi siz bilan yaqin orada bog‘lanadi. Shoshilinch bo‘lsa, maktabga qo‘ng‘iroq qiling: {p}.",
           "Школьный психолог скоро с вами свяжется. Если срочно, позвоните в школу: {p}."),
 "again": L("Jáne bir soraw", "Send another", "Yana bir so‘rov", "Отправить ещё"),
 "e_child": L("Balanıń atı-familiyasın jazıń.", "Write your child’s full name.", "Farzandingizning ism-familiyasini yozing.", "Напишите имя и фамилию ребёнка."),
 "e_parent": L("Atıńızdı jazıń.", "Write your name.", "Ismingizni yozing.", "Напишите ваше имя."),
 "e_phone": L("Telefon nomerin tolıq jazıń, mısalı +998 90 123 45 67.", "Write your full phone number, e.g. +998 90 123 45 67.", "Telefon raqamini to‘liq yozing, masalan +998 90 123 45 67.", "Укажите полный номер, например +998 90 123 45 67."),
 "e_consent": L("Baylanısıwǵa ruqsat beriń (tómendegi belgi).", "Please tick the consent box below.", "Bog‘lanishga rozilik bering (pastdagi belgi).", "Отметьте согласие ниже."),
 "e_many": L("Búgin kóp soraw jiberildi. Iltimas, mektepke telefon etiń: {p}.", "Too many requests today. Please call the school: {p}.", "Bugun ko‘p so‘rov yuborildi. Iltimos, maktabga qo‘ng‘iroq qiling: {p}.", "Сегодня слишком много запросов. Пожалуйста, позвоните в школу: {p}."),
 "e_net": L("Jiberiw ámelge aspadı. Internetti tekserip, qaytadan urınıp kóriń yamasa telefon etiń: {p}.", "Could not send. Check your internet and try again, or call: {p}.",
            "Yuborib bo‘lmadi. Internetni tekshirib, qayta urinib ko‘ring yoki qo‘ng‘iroq qiling: {p}.", "Не удалось отправить. Проверьте интернет и попробуйте снова или позвоните: {p}."),
 "how_h": L("Bul qalay isleydi?", "How does it work?", "Bu qanday ishlaydi?", "Как это работает?"),
 "how": L("Sorawıńız mektep portalındaǵı psixolog bólimine túsedi. Psixolog balańızdı mektep dizimi boyınsha tabadı, sizge telefon etedi yamasa ushırasıwǵa shaqıradı. Siz benen kelispey turıp, balaǵa bul haqqında aytılmaydı.",
          "Your request arrives in the psychologist’s section of the school portal. The psychologist finds your child in the school records and calls you or invites you to meet. Your child is not told about it without talking to you first.",
          "So‘rovingiz maktab portalidagi psixolog bo‘limiga tushadi. Psixolog farzandingizni maktab ro‘yxatidan topadi, sizga qo‘ng‘iroq qiladi yoki uchrashuvga chaqiradi. Siz bilan kelishmasdan turib, bolaga bu haqda aytilmaydi.",
          "Запрос попадает в раздел психолога школьного портала. Психолог находит ребёнка в школьных списках и звонит вам или приглашает на встречу. Ребёнку об этом не сообщат, не поговорив сначала с вами."),
 "banner_h": L("Mektep psixologı menen sóylesiw", "Talk to the school psychologist", "Maktab psixologi bilan gaplashish", "Поговорить со школьным психологом"),
 "banner_p": L("Balańız haqqında qáweterlenesiz be? Qısqa formanı toltırıń — psixolog sizge habarlasadı.", "Worried about your child? Fill in a short form and the psychologist will contact you.",
               "Farzandingiz haqida xavotirdamisiz? Qisqa formani to‘ldiring — psixolog siz bilan bog‘lanadi.", "Беспокоитесь о ребёнке? Заполните короткую форму — психолог с вами свяжется."),
}
CONCERNS = [("mood", "😔"), ("behaviour", "😤"), ("conflict", "⚡"), ("bullying", "🛑"), ("grades", "📉"), ("absence", "🚪"), ("family", "🏠"), ("health", "😴"), ("other", "✏️")]


def banner(i, link):
    return (f'<a class="pp-banner card" href="{link}"><span class="pp-banner-ic" aria-hidden="true">💚</span>'
            f'<span><b>{T["banner_h"][i]}</b><small>{T["banner_p"][i]}</small></span><span class="pp-arrow" aria-hidden="true">→</span></a>')


def body(i, lang, sb_url, sb_key, classes, phone, phone_txt):
    tx = {k: v[i] for k, v in T.items()}
    tel = f'<a href="tel:{phone}">{phone_txt}</a>'
    opts = "".join(f'<option>{c}</option>' for c in classes)
    chips = "".join(f'<label class="pp-chip"><input type="checkbox" name="c" value="{k}"><span><i aria-hidden="true">{e}</i>{tx["c_" + k]}</span></label>' for k, e in CONCERNS)
    urg = "".join(f'<label class="pp-seg pp-u-{k}"><input type="radio" name="u" value="{k}"{" checked" if k == "normal" else ""}><span>{tx["u_" + k]}</span></label>' for k in ("normal", "soon", "urgent"))
    rel = "".join(f'<option value="{k}">{tx["rel_" + k]}</option>' for k in ("mother", "father", "guardian", "other"))
    con = "".join(f'<label class="pp-seg"><input type="radio" name="k" value="{k}"{" checked" if k == "call" else ""}><span>{tx["k_" + k]}</span></label>' for k in ("call", "telegram", "meet"))
    data = {"sb": [sb_url, sb_key], "t": {k: tx[k] for k in ("send", "sending", "e_child", "e_parent", "e_phone", "e_consent")},
            "many": tx["e_many"].replace("{p}", phone_txt), "net": tx["e_net"].replace("{p}", phone_txt)}
    return (f'<p class="lead2">{tx["lead"]}</p>'
            f'<div class="pp-alert" role="note"><span aria-hidden="true">⚠️</span><span><b>{tx["urgent_t"]}</b> {tx["urgent"].replace("{p}", tel)}</span></div>'
            f'<div class="pp-wrap"><form class="card pp-form" id="ppF" novalidate>'
            f'<fieldset><legend><b>1</b> {tx["s1"]}</legend><div class="pp-two">'
            f'<label>{tx["child"]} *<input name="child" maxlength="80" autocomplete="off" placeholder="{tx["child_ph"]}" required></label>'
            f'<label>{tx["cls"]}<select name="cls"><option value="">{tx["cls_pick"]}</option>{opts}</select></label></div></fieldset>'
            f'<fieldset><legend><b>2</b> {tx["s2"]}</legend><p class="pp-hint">{tx["s2_p"]}</p><div class="pp-chips">{chips}</div>'
            f'<p class="pp-sub">{tx["s3"]}</p><div class="pp-segs">{urg}</div>'
            f'<label>{tx["msg"]}<textarea name="note" rows="4" maxlength="2000" placeholder="{tx["msg_ph"]}"></textarea></label></fieldset>'
            f'<fieldset><legend><b>3</b> {tx["s4"]}</legend><div class="pp-two">'
            f'<label>{tx["parent"]} *<input name="parent" maxlength="80" autocomplete="name" required></label>'
            f'<label>{tx["rel"]}<select name="rel">{rel}</select></label>'
            f'<label>{tx["phone"]} *<input name="phone" type="tel" inputmode="tel" maxlength="20" autocomplete="tel" placeholder="+998 __ ___ __ __" required></label></div>'
            f'<p class="pp-sub">{tx["contact"]}</p><div class="pp-segs">{con}</div>'
            f'<label class="pp-hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>'
            f'<label class="pp-consent"><input type="checkbox" name="ok"><span>{tx["consent"]}</span></label></fieldset>'
            f'<p class="pp-privacy">🔒 {tx["privacy"]}</p><p class="pp-err" id="ppErr" role="alert" hidden></p>'
            f'<button class="btn p pp-send" id="ppGo">{tx["send"]}</button></form>'
            f'<div class="card pp-done" id="ppDone" hidden role="status"><div class="pp-tick" aria-hidden="true">✓</div><h2>{tx["ok_h"]}</h2>'
            f'<p>{tx["ok_p"].replace("{p}", tel)}</p><button type="button" class="btn s" id="ppAgain">{tx["again"]}</button></div></div>'
            f'<details class="pp-how card"><summary>{tx["how_h"]}</summary><p>{tx["how"]}</p></details>'
            f'<script>var PPD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


JS = r"""(function(){
var D=PPD,T=D.t,F=document.getElementById('ppF'),E=document.getElementById('ppErr'),B=document.getElementById('ppGo');
function token(){try{var k='kqm_pp_token',v=localStorage.getItem(k);if(!v||v.length<16){v=Array.from(crypto.getRandomValues(new Uint8Array(16)),function(b){return('0'+b.toString(16)).slice(-2)}).join('');localStorage.setItem(k,v)}return v}catch(e){return 'nostorage-'+Date.now()+'-'+Math.random().toString(36).slice(2)}}
function err(m,el){E.textContent=m;E.hidden=false;if(el)el.focus()}
F.querySelectorAll('.pp-chip input').forEach(function(c){c.onchange=function(){c.parentNode.classList.toggle('on',c.checked)}});
F.onsubmit=function(ev){ev.preventDefault();E.hidden=true;
 var f=F.elements,ph=f.phone.value.replace(/[^0-9+]/g,'');
 if(f.website.value)return;
 if(f.child.value.trim().length<3)return err(T.e_child,f.child);
 if(f.parent.value.trim().length<2)return err(T.e_parent,f.parent);
 if(ph.replace(/\D/g,'').length<9)return err(T.e_phone,f.phone);
 if(!f.ok.checked)return err(T.e_consent,f.ok);
 var c=[].map.call(F.querySelectorAll('input[name=c]:checked'),function(x){return x.value});
 var body={p_child:f.child.value.trim(),p_class:f.cls.value,p_parent:f.parent.value.trim(),p_relation:f.rel.value,p_phone:ph,
  p_concerns:c.length?c:['other'],p_urgency:(F.querySelector('input[name=u]:checked')||{}).value||'normal',p_note:f.note.value.trim(),
  p_contact:(F.querySelector('input[name=k]:checked')||{}).value||'call',p_token:token(),p_consent:true};
 B.disabled=true;B.textContent=T.sending;
 fetch(D.sb[0]+'/rest/v1/rpc/psy_parent_request',{method:'POST',headers:{'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]},body:JSON.stringify(body)})
 .then(function(r){return r.json().then(function(j){return{ok:r.ok,j:j}})})
 .then(function(x){B.disabled=false;B.textContent=T.send;
  if(!x.ok){var m=String((x.j&&x.j.message)||'');return err(/too many/.test(m)?D.many:/phone/.test(m)?T.e_phone:/child/.test(m)?T.e_child:/your name/.test(m)?T.e_parent:D.net)}
  F.hidden=true;F.reset();F.querySelectorAll('.pp-chip').forEach(function(l){l.classList.remove('on')});
  var d=document.getElementById('ppDone');d.hidden=false;d.scrollIntoView({behavior:'smooth',block:'center'});d.querySelector('h2').setAttribute('tabindex','-1');d.querySelector('h2').focus()})
 .catch(function(){B.disabled=false;B.textContent=T.send;err(D.net)});
};
document.getElementById('ppAgain').onclick=function(){document.getElementById('ppDone').hidden=true;F.hidden=false;F.elements.child.focus()};
})();"""
