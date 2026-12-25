# "Verify a recommendation letter" (verify/letter/), 4 languages.
# Every letter uploaded in the portal's letter desk (portal/letters.html, portal/sql/45-letters.sql) gets a number,
# a 12-sign check code and a QR code that opens this page. The answer comes from the database function letter_verify:
# only the number, the student's and teacher's names, the teacher's job, the date, the page count and the file's
# SHA-256 fingerprint — never the letter's text, the universities or any note.
# A reader can also drop the PDF here: the browser computes its fingerprint locally (the file is not sent anywhere)
# and compares it with the original.
import json
from certdesk import supabase

SUB = "verify/letter/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Usınıs xatın tekseriw", "Verify a recommendation letter", "Tavsiyanomani tekshirish", "Проверка рекомендательного письма")
DESC = L("Mektebimiz muǵallimi jazǵan usınıs xatınıń haqıyqıy ekenin tekseriń: QR kodtı skanerleń yamasa 12 belgili tekseriw kodın jazıń.",
         "Check that a recommendation letter from one of our teachers is genuine: scan its QR code or enter its 12-character check code.",
         "Maktabimiz o‘qituvchisi yozgan tavsiyanoma haqiqiyligini tekshiring: QR kodni skanerlang yoki 12 belgili tekshiruv kodini kiriting.",
         "Проверьте подлинность рекомендательного письма от учителя нашей школы: отсканируйте QR-код или введите 12-значный код проверки.")

T = {
 "hero_h": L("Bul usınıs xatı haqıyqıy ma?", "Is this recommendation letter genuine?", "Bu tavsiyanoma haqiqiymi?", "Это рекомендательное письмо подлинное?"),
 "hero_p": L("Muǵallimlerimiz jazǵan hár bir xattıń nomeri, tekseriw kodı hám QR kodı bar. Olar mekteptiń rásmiy reestrinde saqlanadı.",
             "Every letter our teachers write has its own number, check code and QR code, recorded in the school’s official register.",
             "O‘qituvchilarimiz yozgan har bir xatning raqami, tekshiruv kodi va QR kodi bor. Ular maktabning rasmiy reyestrida saqlanadi.",
             "У каждого письма наших учителей есть номер, код проверки и QR-код, записанные в официальном реестре школы."),
 "code": L("Tekseriw kodı", "Check code", "Tekshiruv kodi", "Код проверки"),
 "code_h": L("12 belgi, xattıń tómeninde", "12 characters, at the bottom of the letter", "12 ta belgi, xatning pastida", "12 символов, внизу письма"),
 "check": L("Tekseriw", "Check", "Tekshirish", "Проверить"),
 "wait": L("Reestrden izlenbekte…", "Searching the register…", "Reyestrdan qidirilmoqda…", "Ищем в реестре…"),
 "scan": L("Telefonda: kameranı xattaǵı QR kodqa qaratıń — bul bet ózi ashıladı hám tekseredi.",
           "On a phone: point the camera at the QR code on the letter — this page opens and checks it automatically.",
           "Telefonda: kamerani xatdagi QR kodga qarating — bu sahifa o‘zi ochiladi va tekshiradi.",
           "На телефоне: наведите камеру на QR-код письма — страница откроется и проверит его автоматически."),
 "valid_h": L("Haqıyqıy usınıs xatı", "Genuine recommendation letter", "Haqiqiy tavsiyanoma", "Подлинное рекомендательное письмо"),
 "valid_p": L("Bul xattı mektebimiz muǵallimi jazǵan hám portalımızda dizimge alınǵan. Tómendegi maǵlıwmatlar xattaǵı menen birdey bolıwı kerek.",
              "This letter was written by a teacher of our school and recorded in our portal. The details below must match the letter.",
              "Bu xatni maktabimiz o‘qituvchisi yozgan va portalimizda ro‘yxatga olingan. Quyidagi ma’lumotlar xatdagi bilan bir xil bo‘lishi kerak.",
              "Это письмо написал учитель нашей школы, и оно зарегистрировано в нашем портале. Данные ниже должны совпадать с письмом."),
 "revoked_h": L("Xat biykarlanǵan", "Letter withdrawn", "Xat bekor qilingan", "Письмо отозвано"),
 "revoked_p": L("Bul xat bir waqıtları berilgen, biraq keyin mektep tárepinen biykarlanǵan. Oǵan isenbeń hám mektep penen baylanısıń.",
                "This letter was issued but later withdrawn by the school. Please do not rely on it and contact the school.",
                "Bu xat berilgan, lekin keyinroq maktab tomonidan bekor qilingan. Unga ishonmang va maktab bilan bog‘laning.",
                "Это письмо было выдано, но позже отозвано школой. Не опирайтесь на него и свяжитесь со школой."),
 "pending_h": L("Ele berilmegen", "Not issued yet", "Hali berilmagan", "Ещё не выдано"),
 "pending_p": L("Bul kod tayarlanǵan, biraq xat ele júklenbegen. Házirshe ol haqıyqıy emes.",
                "This code has been prepared, but the letter has not been uploaded yet. It is not valid yet.",
                "Bu kod tayyorlangan, lekin xat hali yuklanmagan. Hozircha u haqiqiy emas.",
                "Этот код подготовлен, но письмо ещё не загружено. Пока оно недействительно."),
 "notfound_h": L("Tabılmadı", "Not found", "Topilmadi", "Не найдено"),
 "notfound_p": L("Reestrimizde bunday kodlı xat joq. Kodtı qaytadan tekseriń. Eger durıs bolsa, xat jasalma bolıwı múmkin — mektep penen baylanısıń.",
                 "There is no letter with this code in our register. Check the code again. If it is correct, the letter may be fake — please contact the school.",
                 "Reyestrimizda bunday kodli xat yo‘q. Kodni qayta tekshiring. Agar to‘g‘ri bo‘lsa, xat soxta bo‘lishi mumkin — maktab bilan bog‘laning.",
                 "В нашем реестре нет письма с таким кодом. Проверьте код ещё раз. Если он верный, письмо может быть поддельным — свяжитесь со школой."),
 "invalid_h": L("Kod formatı qáte", "Wrong code format", "Kod formati noto‘g‘ri", "Неверный формат кода"),
 "invalid_p": L("Kod 12 belgiden turadı, mısalı: K7QM-2XPA-94HT (onda O, I, 0 hám 1 bolmaydı).",
                "The code has 12 characters, for example K7QM-2XPA-94HT (it never contains O, I, 0 or 1).",
                "Kod 12 ta belgidan iborat, masalan: K7QM-2XPA-94HT (unda O, I, 0 va 1 bo‘lmaydi).",
                "Код состоит из 12 символов, например K7QM-2XPA-94HT (в нём нет O, I, 0 и 1)."),
 "error_h": L("Házir tekseriw múmkin emes", "Cannot check right now", "Hozir tekshirib bo‘lmaydi", "Сейчас проверить нельзя"),
 "error_p": L("Internet baylanısın tekserip, birazdan qaytadan urınıp kóriń yamasa mektep penen baylanısıń.",
              "Check your internet connection and try again in a moment, or contact the school.",
              "Internet aloqasini tekshirib, birozdan so‘ng qayta urinib ko‘ring yoki maktab bilan bog‘laning.",
              "Проверьте подключение к интернету и попробуйте ещё раз чуть позже или свяжитесь со школой."),
 "soon_h": L("Onlayn tekseriw tez arada", "Online checking is coming soon", "Onlayn tekshirish tez orada", "Онлайн-проверка скоро заработает"),
 "soon_p": L("Házirshe xattı tastıyıqlaw ushın mektep penen baylanısıń.", "Until then, please contact the school to confirm a letter.",
             "Hozircha xatni tasdiqlash uchun maktab bilan bog‘laning.", "Пока что для подтверждения письма свяжитесь со школой."),
 # details
 "kind": L("Hújjet", "Document", "Hujjat", "Документ"),
 "k_teacher": L("Muǵallimniń usınıs xatı", "Teacher recommendation letter", "O‘qituvchi tavsiyanomasi", "Рекомендательное письмо учителя"),
 "k_counselor": L("Másláhátshiniń usınıs xatı", "Counsellor recommendation letter", "Maslahatchi tavsiyanomasi", "Рекомендательное письмо консультанта"),
 "k_transcript": L("Rásmiy transkript (bahalar)", "Official transcript (grades)", "Rasmiy transkript (baholar)", "Официальный транскрипт (оценки)"),
 "k_school_report": L("Mektep esabatı (School Report)", "School report", "Maktab hisoboti (School Report)", "Отчёт школы (School Report)"),
 "valid_doc_h": L("Haqıyqıy hújjet", "Genuine document", "Haqiqiy hujjat", "Подлинный документ"),
 "valid_doc_p": L("Bul hújjetti mektebimiz bergen hám portalımızda dizimge alınǵan. Tómendegi maǵlıwmatlar hújjettegi menen birdey bolıwı kerek.",
                  "This document was issued by our school and recorded in our portal. The details below must match the document.",
                  "Bu hujjatni maktabimiz bergan va portalimizda ro‘yxatga olingan. Quyidagi ma’lumotlar hujjatdagi bilan bir xil bo‘lishi kerak.",
                  "Этот документ выдан нашей школой и зарегистрирован в нашем портале. Данные ниже должны совпадать с документом."),
 "student": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"),
 "teacher": L("Xattı jazǵan", "Written by", "Xatni yozgan", "Автор письма"),
 "issuer_by": L("Bergen", "Issued by", "Bergan", "Выдал"),
 "date": L("Berilgen sánesi", "Date issued", "Berilgan sana", "Дата выдачи"),
 "revoked_on": L("Biykarlanǵan sánesi", "Withdrawn on", "Bekor qilingan sana", "Дата отзыва"),
 "no": L("Xat nomeri", "Letter number", "Xat raqami", "Номер письма"),
 "pages": L("Betler", "Pages", "Sahifalar", "Страниц"),
 "issuer": L("Mekeme", "School", "Muassasa", "Учреждение"),
 "fp": L("Fayl izi (SHA-256)", "File fingerprint (SHA-256)", "Fayl izi (SHA-256)", "Отпечаток файла (SHA-256)"),
 "copy": L("Siltemeni kóshiriw", "Copy link", "Havolani nusxalash", "Скопировать ссылку"),
 "copied": L("Kóshirildi", "Copied", "Nusxalandi", "Скопировано"),
 "again": L("Basqa xattı tekseriw", "Check another letter", "Boshqa xatni tekshirish", "Проверить другое письмо"),
 # file check
 "file_h": L("PDF faylın da tekseriń", "Also check the PDF file", "PDF faylni ham tekshiring", "Проверьте и PDF-файл"),
 "file_p": L("Alǵan PDF faylıńızdı bul jerge taslań: ol túpnusqa menen birdey me, sonı kóresiz. Fayl kompyuterińizden shıqpaydı.",
             "Drop the PDF you received here to see whether it is exactly the original. The file never leaves your computer.",
             "Olgan PDF faylingizni shu yerga tashlang: u asl nusxa bilan bir xilmi, ko‘rasiz. Fayl kompyuteringizdan chiqmaydi.",
             "Перетащите сюда полученный PDF: вы увидите, совпадает ли он с оригиналом. Файл не покидает ваш компьютер."),
 "file_btn": L("PDF faylın tańlaw", "Choose the PDF", "PDF faylni tanlash", "Выбрать PDF"),
 "same_h": L("Fayl túpnusqa menen birdey", "The file is exactly the original", "Fayl asl nusxa bilan bir xil", "Файл полностью совпадает с оригиналом"),
 "same_p": L("Bul PDF faylında hesh qanday ózgeris joq.", "Nothing in this PDF has been changed.", "Bu PDF faylda hech qanday o‘zgarish yo‘q.", "В этом PDF ничего не изменено."),
 "diff_h": L("Fayl túpnusqadan basqasha", "The file is different from the original", "Fayl asl nusxadan farq qiladi", "Файл отличается от оригинала"),
 "diff_p": L("Bul ózgertilgen yamasa qaytadan saqlanǵan/skanerlengen nusqa bolıwı múmkin. Ondaǵı atlardı hám sánelerdi joqarıdaǵı menen salıstırıń yamasa mektep penen baylanısıń.",
             "It may have been changed, or it may be a re-saved or scanned copy. Compare its names and dates with the details above, or contact the school.",
             "Bu o‘zgartirilgan yoki qayta saqlangan/skanerlangan nusxa bo‘lishi mumkin. Undagi ism va sanalarni yuqoridagi bilan solishtiring yoki maktab bilan bog‘laning.",
             "Возможно, его изменили, пересохранили или отсканировали. Сравните имена и даты с данными выше или свяжитесь со школой."),
 # how-to
 "how_h": L("Qalay tekseriledi", "How to check", "Qanday tekshiriladi", "Как проверить"),
 "s1": L("Xattıń sońǵı betindegi QR kodtı skanerleń yamasa kodtı joqarıǵa jazıń.", "Scan the QR code on the last page of the letter, or type its code above.",
         "Xatning oxirgi sahifasidagi QR kodni skanerlang yoki kodni yuqoriga yozing.", "Отсканируйте QR-код на последней странице письма или введите код выше."),
 "s2": L("Nátiyje «Haqıyqıy usınıs xatı» bolıwı kerek.", "The result must say “Genuine recommendation letter”.", "Natija «Haqiqiy tavsiyanoma» bo‘lishi kerak.", "Результат должен быть «Подлинное рекомендательное письмо»."),
 "s3": L("Oqıwshı hám muǵallim atların, sánesin xat penen salıstırıń; PDF bolsa, onı da taslań.", "Compare the names and date with the letter; if you have the PDF, drop it in too.",
         "O‘quvchi va o‘qituvchi ismlarini, sanani xat bilan solishtiring; PDF bo‘lsa, uni ham tashlang.", "Сравните имена и дату с письмом; если есть PDF, перетащите и его."),
 "uni_h": L("Universitetler ushın", "For admissions offices", "Universitetlar uchun", "Для приёмных комиссий"),
 "uni_p": L("Bul bet mektebimizdiń rásmiy reestrinen maǵlıwmat aladı. Xattıń mazmunı bul jerde hesh qashan kórsetilmeydi. Qosımsha tastıyıqlaw ushın mektep másláhátshisine jazıń:",
            "This page reads directly from our school’s official register. The letter’s text is never shown here. For additional confirmation, please contact our school counselor:",
            "Bu sahifa maktabimizning rasmiy reyestridan ma’lumot oladi. Xat mazmuni bu yerda hech qachon ko‘rsatilmaydi. Qo‘shimcha tasdiqlash uchun maktab maslahatchisiga yozing:",
            "Эта страница получает данные из официального реестра школы. Текст письма здесь никогда не показывается. Для дополнительного подтверждения свяжитесь со школьным консультантом:"),
 "cert_link": L("Sertifikattı tekseriw kerek pe? →", "Need to check a certificate instead? →", "Sertifikatni tekshirish kerakmi? →", "Нужно проверить сертификат? →"),
}
BRAND = L("Kegeyli rayonı qánigelestirilgen mektebi", "Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi", "Кегейлийская районная специализированная школа")

CSS = """<style>
.lv-hero{display:grid;grid-template-columns:1.1fr .9fr;gap:28px;align-items:center;margin:8px 0 26px}
@media(max-width:820px){.lv-hero{grid-template-columns:1fr}}
.lv-hero h2{margin:0 0 8px}
.lv-form{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:0 10px 30px rgba(11,95,120,.08)}
.lv-form label{display:block;font-weight:600;font-size:.92rem;margin:0 0 6px}
.lv-form label small{font-weight:400;color:var(--soft)}
.lv-form input{width:100%;font:600 1.2rem/1.2 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.08em;text-transform:uppercase;padding:12px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);margin-bottom:14px}
.lv-form input:focus{outline:none;border-color:var(--teal);box-shadow:0 0 0 3px var(--tealbg)}
.lv-form .btn{width:100%;justify-content:center;border:0;cursor:pointer;font-size:1rem}
.lv-tip{font-size:.88rem;color:var(--soft);margin:12px 0 0;display:flex;gap:8px;align-items:flex-start}
.lv-res{margin:0 0 30px;scroll-margin-top:90px}
.lv-res:empty{display:none}
.lv-card{border-radius:18px;border:2px solid var(--line);background:var(--card);overflow:hidden}
.lv-top{display:flex;gap:16px;align-items:center;padding:18px 20px}
.lv-ic{flex:none;width:54px;height:54px;border-radius:50%;display:grid;place-items:center;color:#fff;font-size:28px;font-weight:700}
.lv-top h3{margin:0;font-size:1.35rem}
.lv-top p{margin:4px 0 0;color:var(--soft)}
.lv-ok{border-color:#15803d}.lv-ok .lv-top{background:light-dark(#ecfdf3,#0f2a1c)}.lv-ok .lv-ic{background:#15803d}.lv-ok h3{color:light-dark(#166534,#4ade80)}
.lv-bad{border-color:#b91c1c}.lv-bad .lv-top{background:light-dark(#fef2f2,#2c1314)}.lv-bad .lv-ic{background:#b91c1c}.lv-bad h3{color:light-dark(#991b1b,#f87171)}
.lv-warn{border-color:#d97706}.lv-warn .lv-top{background:light-dark(#fffbeb,#2b2210)}.lv-warn .lv-ic{background:#d97706}
.lv-info .lv-ic{background:var(--teal)}
.lv-body{padding:6px 20px 20px}
.lv-dl{display:grid;grid-template-columns:minmax(120px,200px) 1fr;gap:10px 18px;margin:12px 0 0}
.lv-dl dt{color:var(--soft);font-size:.92rem}
.lv-dl dd{margin:0;font-weight:600}
.lv-dl .lv-name{font-size:1.25rem}
.lv-mono{font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:.04em}
.lv-fp{font:500 .82rem/1.5 ui-monospace,Menlo,Consolas,monospace;word-break:break-all;color:var(--soft)}
@media(max-width:520px){.lv-dl{grid-template-columns:1fr;gap:2px}.lv-dl dd{margin-bottom:8px}}
.lv-file{margin-top:18px;border:2px dashed var(--line);border-radius:14px;padding:16px;text-align:center;transition:border-color .15s,background .15s}
.lv-file.over{border-color:var(--teal);background:var(--tealbg)}
.lv-file h4{margin:0 0 4px}
.lv-file p{margin:0 0 10px;color:var(--soft);font-size:.92rem}
.lv-file label{cursor:pointer}
.lv-fres{margin-top:12px;text-align:left;border-radius:12px;padding:12px 14px;display:flex;gap:10px;align-items:flex-start}
.lv-fres:empty{display:none}
.lv-fres b{display:block}
.lv-fres.same{background:light-dark(#ecfdf3,#0f2a1c);color:light-dark(#166534,#4ade80)}
.lv-fres.diff{background:light-dark(#fffbeb,#2b2210);color:light-dark(#92400e,#fbbf24)}
.lv-fres span{color:var(--ink);font-size:.92rem}
.lv-acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.lv-acts button{cursor:pointer}
.lv-steps{counter-reset:s;list-style:none;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
@media(max-width:820px){.lv-steps{grid-template-columns:1fr}}
.lv-steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 16px 16px 58px;position:relative}
.lv-steps li::before{content:counter(s);position:absolute;left:16px;top:14px;width:30px;height:30px;border-radius:50%;background:var(--teal);color:#fff;display:grid;place-items:center;font-weight:700}
.lv-spin{display:inline-block;width:18px;height:18px;border:2.5px solid var(--teal);border-right-color:transparent;border-radius:50%;animation:lvs .7s linear infinite;vertical-align:-3px;margin-right:8px}
@keyframes lvs{to{transform:rotate(360deg)}}
</style>"""


def body(i, lang, phone, phone_txt, email, tg, cert_href):
    tx = {k: v[i] for k, v in T.items()}
    tx["brand"] = BRAND[i]
    form = (f'<form class="lv-form" id="lv-f" autocomplete="off" novalidate>'
            f'<label for="lv-c">{tx["code"]} <small>· {tx["code_h"]}</small></label><input id="lv-c" name="c" placeholder="K7QM-2XPA-94HT" maxlength="16" spellcheck="false">'
            f'<button class="btn p" type="submit">{tx["check"]}</button>'
            f'<p class="lv-tip"><span aria-hidden="true">📱</span><span>{tx["scan"]}</span></p></form>')
    url, key = supabase()
    return (CSS +
            f'<div class="lv-hero"><div><h2>{tx["hero_h"]}</h2><p class="lead2">{tx["hero_p"]}</p><p class="note"><a href="{cert_href}">{tx["cert_link"]}</a></p></div>{form}</div>'
            f'<div class="lv-res" id="lv-res" aria-live="polite"></div>'
            f'<h2>{tx["how_h"]}</h2><ol class="lv-steps"><li>{tx["s1"]}</li><li>{tx["s2"]}</li><li>{tx["s3"]}</li></ol>'
            f'<div class="card" style="margin-top:22px"><h3>{tx["uni_h"]}</h3><p>{tx["uni_p"]}</p>'
            f'<p class="btns"><a class="btn s" href="mailto:{email}">✉ {email}</a> <a class="btn s" href="tel:{phone}">☎ {phone_txt}</a> <a class="btn s" href="{tg}" rel="noopener">Telegram</a></p></div>'
            f'<script>window.LV={json.dumps({"api": url + "/rest/v1/rpc/letter_verify", "key": key, "t": tx}, ensure_ascii=False)};</script>'
            f'<script>{JS}</script>')


JS = r"""(function(){
var V=window.LV,t=V.t,f=document.getElementById('lv-f'),C=document.getElementById('lv-c'),R=document.getElementById('lv-res'),SHA='';
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function d(iso){var m=String(iso||'').match(/^(\d{4})-(\d{2})-(\d{2})/);return m?m[3]+'.'+m[2]+'.'+m[1]:esc(iso)}
function norm(v){return String(v||'').toUpperCase().replace(/[^A-Z0-9]/g,'')}
function fmt(c){return c.replace(/(.{4})(?=.)/g,'$1-')}
// names from the school records come in CAPITALS: show them as "Testova Aygúl"
function nc(s){s=String(s||'');var l=s.replace(/[^\p{L}]/gu,'');if(!l||l!==l.toLocaleUpperCase())return s;return s.toLocaleLowerCase().replace(/(^|[\s\-‘’'ʻʼ(])(\p{L})/gu,function(m,a,b){return a+b.toLocaleUpperCase()})}
function card(k,ic,h,p,inner){return '<div class="lv-card lv-'+k+'"><div class="lv-top"><span class="lv-ic" aria-hidden="true">'+ic+'</span><div><h3>'+h+'</h3><p>'+p+'</p></div></div>'+(inner?'<div class="lv-body">'+inner+'</div>':'')+'</div>'}
function show(r){
  var s=r.status,c=r.letter||{},h='';SHA='';
  if(s==='valid'||s==='revoked'){
    SHA=c.sha||'';
    var kd=c.kind||'teacher',letter=kd==='teacher'||kd==='counselor';
    var dl='<dl class="lv-dl"><dt>'+t.kind+'</dt><dd>'+esc(t['k_'+kd]||t.k_teacher)+'</dd><dt>'+t.student+'</dt><dd class="lv-name">'+esc(nc(c.student))+'</dd>'+
      '<dt>'+(letter?t.teacher:t.issuer_by)+'</dt><dd>'+esc(c.teacher)+(c.job?' <small style="font-weight:400;color:var(--soft)">· '+esc(c.job)+'</small>':'')+'</dd>'+
      '<dt>'+t.date+'</dt><dd>'+d(c.issued)+'</dd>'+(s==='revoked'&&c.revoked?'<dt>'+t.revoked_on+'</dt><dd>'+d(c.revoked)+'</dd>':'')+
      '<dt>'+t.no+'</dt><dd class="lv-mono">'+esc(c.no)+'</dd>'+(c.pages?'<dt>'+t.pages+'</dt><dd>'+esc(c.pages)+'</dd>':'')+
      '<dt>'+t.issuer+'</dt><dd>'+esc(t.brand)+'</dd>'+(c.sha?'<dt>'+t.fp+'</dt><dd class="lv-fp">'+esc(c.sha)+'</dd>':'')+'</dl>'+
      (c.sha?'<div class="lv-file" id="lv-drop"><h4>📄 '+t.file_h+'</h4><p>'+t.file_p+'</p><label class="btn s">'+t.file_btn+'<input type="file" accept="application/pdf,.pdf" id="lv-in" hidden></label><div class="lv-fres" id="lv-fres"></div></div>':'')+
      '<div class="lv-acts"><button type="button" class="btn s" id="lv-copy">🔗 '+t.copy+'</button><button type="button" class="btn s" id="lv-again">'+t.again+'</button></div>';
    h=s==='valid'?card('ok','✓',letter?t.valid_h:t.valid_doc_h,letter?t.valid_p:t.valid_doc_p,dl):card('bad','✕',t.revoked_h,t.revoked_p,dl);
  }else{
    var map={pending:['warn','!'],notfound:['bad','?'],invalid:['warn','!'],error:['warn','!'],soon:['info','i']};
    var m=map[s]||map.error;
    h=card(m[0],m[1],t[s+'_h']||t.error_h,t[s+'_p']||t.error_p,'');
  }
  R.innerHTML=h;
  var cp=document.getElementById('lv-copy');if(cp)cp.onclick=function(){var u=location.href;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){cp.textContent='✓ '+t.copied}).catch(function(){prompt('',u)})};
  var ag=document.getElementById('lv-again');if(ag)ag.onclick=function(){C.value='';R.innerHTML='';history.replaceState(null,'',location.pathname);C.focus()};
  var dz=document.getElementById('lv-drop'),inp=document.getElementById('lv-in');
  if(dz){inp.onchange=function(){if(inp.files[0])fileCheck(inp.files[0]);inp.value=''};
    dz.addEventListener('dragover',function(e){e.preventDefault();dz.classList.add('over')});
    dz.addEventListener('dragleave',function(){dz.classList.remove('over')});
    dz.addEventListener('drop',function(e){e.preventDefault();dz.classList.remove('over');if(e.dataTransfer.files[0])fileCheck(e.dataTransfer.files[0])});}
  R.scrollIntoView({behavior:'smooth',block:'nearest'});
}
// the fingerprint is computed here in the browser: the file is never sent anywhere
function fileCheck(file){
  var out=document.getElementById('lv-fres');if(!out||!window.crypto||!crypto.subtle)return;
  file.arrayBuffer().then(function(b){return crypto.subtle.digest('SHA-256',b)}).then(function(h){
    var hex=Array.prototype.map.call(new Uint8Array(h),function(x){return('0'+x.toString(16)).slice(-2)}).join('');
    var same=hex===SHA;out.className='lv-fres '+(same?'same':'diff');
    out.innerHTML=(same?'✓':'!')+' <div><b>'+(same?t.same_h:t.diff_h)+'</b><span>'+(same?t.same_p:t.diff_p)+'</span></div>';
  });
}
function check(c){
  c=norm(c);C.value=c?fmt(c):'';
  if(!V.api)return show({status:'soon'});
  if(!/^[A-HJ-NP-Z2-9]{12}$/.test(c))return show({status:'invalid'});
  history.replaceState(null,'',location.pathname+'?c='+c);
  R.innerHTML='<div class="lv-card lv-info"><div class="lv-top"><span class="lv-spin"></span>'+t.wait+'</div></div>';
  var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},25000);
  fetch(V.api,{method:'POST',headers:{'Content-Type':'application/json',apikey:V.key},body:JSON.stringify({p_code:c}),signal:ctl&&ctl.signal}).then(function(r){return r.json()}).then(function(r){clearTimeout(tm);show(r&&r.ok?r:{status:'error'})}).catch(function(){clearTimeout(tm);show({status:'error'})});
}
f.addEventListener('submit',function(e){e.preventDefault();check(C.value)});
C.addEventListener('blur',function(){var v=norm(C.value);if(v)C.value=fmt(v)});
var q=new URLSearchParams(location.search);if(q.get('c'))check(q.get('c'));
})();"""
