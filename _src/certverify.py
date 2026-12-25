# "Verify a certificate" (verify/), 4 languages.
# Anyone can check a certificate issued by the school: scan its QR code or type the number and check code.
# The answer comes from the portal database (Supabase function cert_verify, portal/sql/29-cert-desk.sql).
# Only public fields are ever sent: number, name, award type, reason, dates, status, stamp photo, and (since
# portal/sql/75-cert-verify-preview.sql) what is printed on the paper anyway: class, design, signer, the desk's fixed texts.
# With those the page draws the certificate as it was issued (certs/cert.js, the same code as the desk), so whoever scans
# the QR code can compare it with the paper in their hands.
import json, os
from certdesk import supabase, teachers, leaders
import verifyhub as VH

_C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs")
_r = lambda n: open(os.path.join(_C, n), encoding="utf-8").read()
TCH_ROLE = {"kaa": "{s} muǵallimi", "en": "{s} teacher", "uz": "{s} o‘qituvchisi", "ru": "Учитель: {s}"}   # same as tch_role in certs/i18n.js

SUB = "verify/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Sertifikattı tekseriw", "Verify a certificate", "Sertifikatni tekshirish", "Проверка сертификата")
DESC = L("Mektebimiz bergen sertifikattıń haqıyqıy ekenin tekseriń: QR kodtı skanerleń yamasa sertifikat nomeri menen tekseriw kodın jazıń.",
         "Check that a certificate issued by our school is genuine: scan its QR code or enter the certificate number and check code.",
         "Maktabimiz bergan sertifikat haqiqiyligini tekshiring: QR kodni skanerlang yoki sertifikat raqami va tekshiruv kodini kiriting.",
         "Проверьте подлинность сертификата нашей школы: отсканируйте QR-код или введите номер сертификата и код проверки.")

T = {
 "hero_h": L("Bul sertifikat haqıyqıy ma?", "Is this certificate genuine?", "Bu sertifikat haqiqiymi?", "Этот сертификат подлинный?"),
 "hero_p": L("Mektebimiz bergen hár bir sertifikattıń ózine tán nomeri hám tekseriw kodı bar. Olar rásmiy reestrimizde saqlanadı.",
             "Every certificate our school issues has its own number and check code, recorded in our official register.",
             "Maktabimiz bergan har bir sertifikatning o‘z raqami va tekshiruv kodi bor. Ular rasmiy reyestrimizda saqlanadi.",
             "У каждого сертификата нашей школы есть свой номер и код проверки, записанные в нашем официальном реестре."),
 "no": L("Sertifikat nomeri", "Certificate number", "Sertifikat raqami", "Номер сертификата"),
 "code": L("Tekseriw kodı", "Check code", "Tekshiruv kodi", "Код проверки"),
 "code_h": L("4 belgi, QR kodtıń qasında", "4 characters, next to the QR code", "4 ta belgi, QR kod yonida", "4 символа, рядом с QR-кодом"),
 "check": L("Tekseriw", "Check", "Tekshirish", "Проверить"),
 "wait": L("Reestrden izlenbekte…", "Searching the register…", "Reyestrdan qidirilmoqda…", "Ищем в реестре…"),
 "scan": L("Telefonda: kameranı sertifikattaǵı QR kodqa qaratıń — bul bet ózi ashıladı hám tekseredi.",
           "On a phone: point the camera at the QR code on the certificate — this page opens and checks it automatically.",
           "Telefonda: kamerani sertifikatdagi QR kodga qarating — bu sahifa o‘zi ochiladi va tekshiradi.",
           "На телефоне: наведите камеру на QR-код сертификата — эта страница откроется и проверит его автоматически."),
 # results
 "valid_h": L("Haqıyqıy sertifikat", "Valid certificate", "Haqiqiy sertifikat", "Действительный сертификат"),
 "valid_p": L("Bul sertifikat mektebimiz tárepinen berilgen, direktor qol qoyıp, mór basqan. Tómendegi maǵlıwmatlar qaǵazdaǵı menen birdey bolıwı kerek.",
              "This certificate was issued by our school, signed and stamped by the director. The details below must match the paper certificate.",
              "Bu sertifikat maktabimiz tomonidan berilgan, direktor imzolagan va muhr bosgan. Quyidagi ma’lumotlar qog‘ozdagi bilan bir xil bo‘lishi kerak.",
              "Сертификат выдан нашей школой, подписан директором и заверен печатью. Данные ниже должны совпадать с бумажным сертификатом."),
 "revoked_h": L("Sertifikat biykarlanǵan", "Certificate revoked", "Sertifikat bekor qilingan", "Сертификат отозван"),
 "revoked_p": L("Bul sertifikat bir waqıtları berilgen, biraq keyin mektep tárepinen biykarlanǵan. Ol endi haqıyqıy emes.",
                "This certificate was issued but later revoked by the school. It is no longer valid.",
                "Bu sertifikat berilgan, lekin keyinroq maktab tomonidan bekor qilingan. U endi haqiqiy emas.",
                "Этот сертификат был выдан, но позже отозван школой. Он больше не действителен."),
 "draft_h": L("Ele berilmegen", "Not issued yet", "Hali berilmagan", "Ещё не выдан"),
 "draft_p": L("Bul nomer tayarlanıp atır, biraq sertifikatqa ele mór basılıp, tastıyıqlanbaǵan. Ol házirshe haqıyqıy emes.",
              "This number has been prepared, but the certificate has not been stamped and confirmed yet. It is not valid yet.",
              "Bu raqam tayyorlangan, lekin sertifikatga hali muhr bosilib, tasdiqlanmagan. U hozircha haqiqiy emas.",
              "Этот номер подготовлен, но сертификат ещё не заверен печатью и не подтверждён. Пока он недействителен."),
 "cancelled_h": L("Biykar etilgen nomer", "Cancelled number", "Bekor qilingan raqam", "Аннулированный номер"),
 "cancelled_p": L("Bul nomer qáte basılǵanı ushın biykar etilgen hám heshqashan berilmegen. Bunday sertifikat haqıyqıy emes.",
                  "This number was cancelled (for example, because of a misprint) and was never issued. A certificate with this number is not valid.",
                  "Bu raqam xato bosilgani uchun bekor qilingan va hech qachon berilmagan. Bunday sertifikat haqiqiy emas.",
                  "Этот номер аннулирован (например, из-за ошибки печати) и никогда не выдавался. Сертификат с этим номером недействителен."),
 "notfound_h": L("Tabılmadı", "Not found", "Topilmadi", "Не найден"),
 "notfound_p": L("Reestrimizde bunday nomerli sertifikat joq. Nomerdi qaytadan tekseriń. Eger durıs bolsa, sertifikat jasalma bolıwı múmkin — mektep penen baylanısıń.",
                 "There is no certificate with this number in our register. Check the number again. If it is correct, the certificate may be fake — please contact the school.",
                 "Reyestrimizda bunday raqamli sertifikat yo‘q. Raqamni qayta tekshiring. Agar to‘g‘ri bo‘lsa, sertifikat soxta bo‘lishi mumkin — maktab bilan bog‘laning.",
                 "В нашем реестре нет сертификата с таким номером. Проверьте номер ещё раз. Если он верный, сертификат может быть поддельным — свяжитесь со школой."),
 "badcode_h": L("Kod sáykes emes", "Check code does not match", "Kod mos emas", "Код не совпадает"),
 "badcode_p": L("Bunday nomer bar, biraq tekseriw kodı sáykes kelmedi. Kodtı qaytadan jazıń (O háribi menen 0 sanın, I menen 1-di aralastırmań — kodta olar joq).",
                "This number exists, but the check code does not match. Type the code again (codes never contain the letters O and I or the digits 0 and 1).",
                "Bunday raqam bor, lekin tekshiruv kodi mos kelmadi. Kodni qayta yozing (kodda O va I harflari, 0 va 1 raqamlari bo‘lmaydi).",
                "Такой номер есть, но код проверки не совпал. Введите код ещё раз (в кодах нет букв O и I и цифр 0 и 1)."),
 "locked_h": L("Kóp qáte urınıw", "Too many wrong tries", "Juda ko‘p xato urinish", "Слишком много неверных попыток"),
 "locked_p": L("Bul nomer ushın tekseriw kodı kóp ret qáte jazıldı, sonıń ushın tekseriw bir saatqa toqtatıldı. Keyinirek qaytadan urınıp kóriń yamasa mektep penen baylanısıń.",
               "The check code for this number was typed wrong too many times, so checking it is paused for one hour. Please try again later or contact the school.",
               "Bu raqam uchun tekshiruv kodi ko‘p marta xato yozildi, shuning uchun tekshiruv bir soatga to‘xtatildi. Keyinroq qayta urinib ko‘ring yoki maktab bilan bog‘laning.",
               "Код проверки для этого номера слишком много раз введён неверно, поэтому проверка приостановлена на один час. Попробуйте позже или свяжитесь со школой."),
 "needcode_h": L("Tekseriw kodın jazıń", "Enter the check code", "Tekshiruv kodini kiriting", "Введите код проверки"),
 "needcode_p": L("Bul sertifikattı tekseriw ushın onıń 4 belgili tekseriw kodı kerek. Ol sertifikattıń tómengi oń múyeshinde, QR kodtıń qasında jazılǵan.",
                 "To check this certificate you also need its 4-character check code. It is printed in the bottom-right corner, next to the QR code.",
                 "Bu sertifikatni tekshirish uchun uning 4 belgili tekshiruv kodi kerak. U sertifikatning pastki o‘ng burchagida, QR kod yonida yozilgan.",
                 "Для проверки нужен 4-значный код проверки. Он напечатан в правом нижнем углу, рядом с QR-кодом."),
 "private_h": L("Reestrde bar", "In our register", "Reyestrda bor", "Есть в реестре"),
 "private_p": L("Bul sertifikat reestrimizde bar, biraq onıń maǵlıwmatları ashıq kórsetilmeydi. Tolıq tastıyıqlaw ushın mektep penen baylanısıń.",
                "This certificate is in our register, but its details are not shown publicly. Please contact the school for full confirmation.",
                "Bu sertifikat reyestrimizda bor, lekin uning ma’lumotlari ochiq ko‘rsatilmaydi. To‘liq tasdiqlash uchun maktab bilan bog‘laning.",
                "Этот сертификат есть в нашем реестре, но его данные не публикуются. Для полного подтверждения свяжитесь со школой."),
 "invalid_h": L("Nomer formatı qáte", "Wrong number format", "Raqam formati noto‘g‘ri", "Неверный формат номера"),
 "invalid_p": L("Nomer usınday bolıwı kerek: KQM-2026-0004.", "The number should look like this: KQM-2026-0004.", "Raqam shunday bo‘lishi kerak: KQM-2026-0004.", "Номер должен выглядеть так: KQM-2026-0004."),
 "error_h": L("Házir tekseriw múmkin emes", "Cannot check right now", "Hozir tekshirib bo‘lmaydi", "Сейчас проверить нельзя"),
 "error_p": L("Internet baylanısın tekserip, birazdan qaytadan urınıp kóriń yamasa mektep penen baylanısıń.",
              "Check your internet connection and try again in a moment, or contact the school.",
              "Internet aloqasini tekshirib, birozdan so‘ng qayta urinib ko‘ring yoki maktab bilan bog‘laning.",
              "Проверьте подключение к интернету и попробуйте ещё раз чуть позже или свяжитесь со школой."),
 "soon_h": L("Onlayn tekseriw tez arada", "Online checking is coming soon", "Onlayn tekshirish tez orada", "Онлайн-проверка скоро заработает"),
 "soon_p": L("Házirshe sertifikattı tastıyıqlaw ushın mektep penen baylanısıń.", "Until then, please contact the school to confirm a certificate.",
             "Hozircha sertifikatni tasdiqlash uchun maktab bilan bog‘laning.", "Пока что для подтверждения сертификата свяжитесь со школой."),
 # details
 "holder": L("Iyesi", "Awarded to", "Egasi", "Владелец"),
 "type": L("Túri", "Award type", "Turi", "Вид"),
 "reason": L("Neni ushın", "Awarded for", "Nima uchun", "За что"),
 "date": L("Berilgen sánesi", "Date of issue", "Berilgan sana", "Дата выдачи"),
 "stamped": L("Mór menen tastıyıqlanǵan", "Signed and stamped", "Muhr bilan tasdiqlangan", "Заверен печатью"),
 "revoked_on": L("Biykarlanǵan sánesi", "Revoked on", "Bekor qilingan sana", "Дата отзыва"),
 "issuer": L("Bergen mekeme", "Issued by", "Bergan muassasa", "Выдан"),
 "preview": L("Sertifikattıń reestrdegi kórinisi. Qolıńızdaǵı qaǵaz usınday bolıwı kerek (qol hám mór qaǵazda boladı).",
               "The certificate as recorded in the register. The paper in your hands should look like this (the signature and stamp are on the paper).",
               "Sertifikatning reyestrdagi ko‘rinishi. Qo‘lingizdagi qog‘oz shunday bo‘lishi kerak (imzo va muhr qog‘ozda bo‘ladi).",
               "Сертификат, как он записан в реестре. Бумажный экземпляр должен выглядеть так же (подпись и печать — на бумаге)."),
 "photo": L("Mór basılǵan nusqanıń súwreti", "Photo of the stamped original", "Muhr bosilgan nusxa surati", "Фото заверенного оригинала"),
 "copy": L("Siltemeni kóshiriw", "Copy link", "Havolani nusxalash", "Скопировать ссылку"),
 "copied": L("Kóshirildi", "Copied", "Nusxalandi", "Скопировано"),
 "staff": L("Xızmetker ushın: mór basıldı dep tastıyıqlaw →", "Staff: confirm it is stamped →", "Xodim uchun: muhr bosildi deb tasdiqlash →", "Для сотрудника: подтвердить печать →"),
 "again": L("Basqa sertifikattı tekseriw", "Check another certificate", "Boshqa sertifikatni tekshirish", "Проверить другой сертификат"),
 # how-to
 "how_h": L("Qalay tekseriledi", "How to check", "Qanday tekshiriladi", "Как проверить"),
 "s1": L("QR kodtı telefon kamerası menen skanerleń yamasa nomer menen kodtı joqarıǵa jazıń.", "Scan the QR code with a phone camera, or type the number and code above.", "QR kodni telefon kamerasi bilan skanerlang yoki raqam va kodni yuqoriga yozing.", "Отсканируйте QR-код камерой телефона или введите номер и код выше."),
 "s2": L("Nátiyje «Haqıyqıy sertifikat» bolıwı kerek.", "The result must say “Valid certificate”.", "Natija «Haqiqiy sertifikat» bo‘lishi kerak.", "Результат должен быть «Действительный сертификат»."),
 "s3": L("Atı, sebebi hám sánesi qaǵazdaǵı menen birdey ekenin salıstırıń.", "Compare the name, reason and date with the paper certificate.", "Ism, sabab va sana qog‘ozdagi bilan bir xilligini solishtiring.", "Сравните имя, причину и дату с бумажным сертификатом."),
 "uni_h": L("Universitetler hám jumıs beriwshiler ushın", "For universities and employers", "Universitetlar va ish beruvchilar uchun", "Для университетов и работодателей"),
 "uni_p": L("Bul bet mektebimizdiń rásmiy sertifikat reestrinen maǵlıwmat aladı. Qosımsha tastıyıqlaw kerek bolsa, mektep másláhátshisine jazıń:",
            "This page reads directly from our school’s official certificate register. For additional confirmation, please contact our school counselor:",
            "Bu sahifa maktabimizning rasmiy sertifikat reyestridan ma’lumot oladi. Qo‘shimcha tasdiqlash kerak bo‘lsa, maktab maslahatchisiga yozing:",
             "Эта страница получает данные напрямую из официального реестра сертификатов школы. Для дополнительного подтверждения свяжитесь со школьным консультантом:"),
 "privacy": L("Bul betke tek sertifikattıń ashıq maǵlıwmatları shıǵadı: nomeri, iyesiniń atı, túri, sebebi hám sánesi.",
              "Only a certificate’s public details are shown here: number, holder’s name, award type, reason and dates.",
              "Bu sahifada faqat sertifikatning ochiq ma’lumotlari ko‘rsatiladi: raqami, egasining ismi, turi, sababi va sanalari.",
              "Здесь показываются только открытые данные сертификата: номер, имя владельца, вид, причина и даты."),
}
TYPES = {
 "Achievement": L("Jetiskenlik", "Achievement", "Yutuq", "Достижение"),
 "Participation": L("Qatnasıw", "Participation", "Ishtirok", "Участие"),
 "Test result": L("Imtihan nátiyjesi", "Test result", "Imtihon natijasi", "Результат экзамена"),
 "Olympiad": L("Olimpiada", "Olympiad", "Olimpiada", "Олимпиада"),
 "University admission": L("Universitetke kiriw", "University admission", "Universitetga kirish", "Поступление в университет"),
 "Leadership": L("Liderlik", "Leadership", "Yetakchilik", "Лидерство"),
 "Other": L("Basqa", "Other", "Boshqa", "Другое"),
}
BRAND = L("Kegeyli rayonı qánigelestirilgen mektebi", "Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi", "Кегейлийская районная специализированная школа")

CSS = """<style>
.vf-hero{display:grid;grid-template-columns:1.1fr .9fr;gap:28px;align-items:center;margin:8px 0 26px}
@media(max-width:820px){.vf-hero{grid-template-columns:1fr}}
.vf-hero h2{margin:0 0 8px}
.vf-form{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:0 10px 30px rgba(11,95,120,.08)}
.vf-form label{display:block;font-weight:600;font-size:.92rem;margin:0 0 6px}
.vf-form label small{font-weight:400;color:var(--soft)}
.vf-form input{width:100%;font:600 1.15rem/1.2 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.06em;text-transform:uppercase;padding:12px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);margin-bottom:14px}
.vf-form input:focus{outline:none;border-color:var(--teal);box-shadow:0 0 0 3px var(--tealbg)}
.vf-form .btn{width:100%;justify-content:center;border:0;cursor:pointer;font-size:1rem}
.vf-tip{font-size:.88rem;color:var(--soft);margin:12px 0 0;display:flex;gap:8px;align-items:flex-start}
.vf-res{margin:0 0 30px;scroll-margin-top:90px}
.vf-res:empty{display:none}
.vf-card{border-radius:18px;border:2px solid var(--line);background:var(--card);overflow:hidden}
.vf-top{display:flex;gap:16px;align-items:center;padding:18px 20px}
.vf-ic{flex:none;width:54px;height:54px;border-radius:50%;display:grid;place-items:center;color:#fff;font-size:28px;font-weight:700}
.vf-top h3{margin:0;font-size:1.35rem}
.vf-top p{margin:4px 0 0;color:var(--soft)}
.vf-ok{border-color:#15803d}.vf-ok .vf-top{background:light-dark(#ecfdf3,#0f2a1c)}.vf-ok .vf-ic{background:#15803d}.vf-ok h3{color:light-dark(#166534,#4ade80)}
.vf-bad{border-color:#b91c1c}.vf-bad .vf-top{background:light-dark(#fef2f2,#2c1314)}.vf-bad .vf-ic{background:#b91c1c}.vf-bad h3{color:light-dark(#991b1b,#f87171)}
.vf-warn{border-color:#d97706}.vf-warn .vf-top{background:light-dark(#fffbeb,#2b2210)}.vf-warn .vf-ic{background:#d97706}
.vf-info .vf-ic{background:var(--teal)}
.vf-body{padding:6px 20px 20px}
.vf-dl{display:grid;grid-template-columns:minmax(120px,190px) 1fr;gap:10px 18px;margin:12px 0 0}
.vf-dl dt{color:var(--soft);font-size:.92rem}
.vf-dl dd{margin:0;font-weight:600}
.vf-dl .vf-name{font-size:1.25rem}
.vf-dl .vf-no{font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:.04em}
@media(max-width:520px){.vf-dl{grid-template-columns:1fr;gap:2px}.vf-dl dd{margin-bottom:8px}}
.vf-ph{margin-top:16px}
.vf-ph img{max-width:100%;max-height:420px;border-radius:12px;border:1px solid var(--line);display:block}
.vf-ph figcaption{font-size:.85rem;color:var(--soft);margin-top:6px}
.vf-acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.vf-acts button{cursor:pointer}
.vf-steps{counter-reset:s;list-style:none;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
@media(max-width:820px){.vf-steps{grid-template-columns:1fr}}
.vf-steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 16px 16px 58px;position:relative}
.vf-steps li::before{content:counter(s);position:absolute;left:16px;top:14px;width:30px;height:30px;border-radius:50%;background:var(--teal);color:#fff;display:grid;place-items:center;font-weight:700}
.vf-cert{margin-top:16px}
.vf-cert .vf-sc{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
.vf-cert figcaption{font-size:.85rem;color:var(--soft);margin-top:6px}
.vf-spin{display:inline-block;width:18px;height:18px;border:2.5px solid var(--teal);border-right-color:transparent;border-radius:50%;animation:vfs .7s linear infinite;vertical-align:-3px;margin-right:8px}
@keyframes vfs{to{transform:rotate(360deg)}}
</style>"""


def body(i, lang, phone, phone_txt, email, tg):
    tx = {k: v[i] for k, v in T.items()}
    tx["types"] = {k: v[i] for k, v in TYPES.items()}
    tx["brand"] = BRAND[i]
    tx["lang"] = ("kaa", "en", "uz", "ru")[i]
    form = (f'<form class="vf-form" id="vf-f" autocomplete="off" novalidate>'
            f'<label for="vf-id">{tx["no"]}</label><input id="vf-id" name="id" placeholder="KQM-2026-0004" maxlength="16" inputmode="text" spellcheck="false">'
            f'<label for="vf-c">{tx["code"]} <small>· {tx["code_h"]}</small></label><input id="vf-c" name="c" placeholder="7KQ2" maxlength="4" spellcheck="false">'
            f'<button class="btn p" type="submit">{tx["check"]}</button>'
            f'<p class="vf-tip"><span aria-hidden="true">📱</span><span>{tx["scan"]}</span></p></form>')
    staff = {"teachers": teachers(), "leaders": leaders(), "role": TCH_ROLE}
    return (CSS +
            f'<div class="vf-hero"><div><h2>{tx["hero_h"]}</h2><p class="lead2">{tx["hero_p"]}</p><p class="note">{tx["privacy"]}</p></div>{form}</div>'
            f'<div class="vf-res" id="vf-res" aria-live="polite"></div>'
            + VH.block(i) +
            
            f'<h2>{tx["how_h"]}</h2><ol class="vf-steps"><li>{tx["s1"]}</li><li>{tx["s2"]}</li><li>{tx["s3"]}</li></ol>'
            f'<div class="card" style="margin-top:22px"><h3>{tx["uni_h"]}</h3><p>{tx["uni_p"]}</p>'
            f'<p class="btns"><a class="btn s" href="mailto:{email}">✉ {email}</a> <a class="btn s" href="tel:{phone}">☎ {phone_txt}</a> <a class="btn s" href="{tg}" rel="noopener">Telegram</a></p></div>'
            f'<script>window.VF={json.dumps({"api": supabase()[0] + "/rest/v1/rpc/cert_verify", "key": supabase()[1], "t": tx}, ensure_ascii=False)};</script>'
            f'<script>{_r("qr.js")}</script><script>{_r("cert.js")}</script>'
            # cert.css goes in as text: the certificate is drawn inside a shadow root, because the website's own styles
            # (style.css has its own .tt, .nm, .hd ...) would otherwise move parts of it
            f'<script>window.VF.staff={json.dumps(staff, ensure_ascii=False)};window.VF.css={json.dumps(_r("cert.css"), ensure_ascii=False)};</script>'
            f'<script>{JS}</script>')


JS = r"""(function(){
var V=window.VF,t=V.t,f=document.getElementById('vf-f'),I=document.getElementById('vf-id'),C=document.getElementById('vf-c'),R=document.getElementById('vf-res');
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function d(iso){var m=String(iso||'').match(/^(\d{4})-(\d{2})-(\d{2})/);return m?m[3]+'.'+m[2]+'.'+m[1]:esc(iso)}
function normId(v){v=String(v||'').toUpperCase().replace(/[\s–—]/g,'').replace(/[^A-Z0-9-]/g,'');var m=v.match(/^(KQM)-?(\d{4})-?(\d{1,4})$/);return m?m[1]+'-'+m[2]+'-'+('000'+m[3]).slice(-4):v}
function card(k,ic,h,p,inner){return '<div class="vf-card vf-'+k+'"><div class="vf-top"><span class="vf-ic" aria-hidden="true">'+ic+'</span><div><h3>'+h+'</h3><p>'+p+'</p></div></div>'+(inner?'<div class="vf-body">'+inner+'</div>':'')+'</div>'}
// the certificate itself, drawn by the desk's own code and shrunk to the card's width
function draw(c){
  var box=document.getElementById('vf-sc');
  try{
    if(!document.getElementById('vf-fonts')){var l=document.createElement('link');l.id='vf-fonts';l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Serif:ital,wght@0,400;0,700;1,400&family=Noto+Sans+Mono:wght@700&display=swap&subset=cyrillic,latin-ext';document.head.appendChild(l)}
    if(c.texts)CERT.setTexts(c.texts);
    CERT.setLogo('/logo-512.png');
    var el=CERT.render(CERT.fromRegister({id:c.id,code:C.value,name:c.name,cls:c.cls,type:c.type,reason:c.reason,date:c.date,lang:c.lang,tpl:c.tpl,by:c.by},V.staff));
    var sh=box.attachShadow({mode:'open'});sh.innerHTML='<style>:host{all:initial;display:block;overflow:hidden}'+V.css+'.cert{transform-origin:0 0}</style>';sh.appendChild(el);
    var fit=function(){if(!el.isConnected)return;el.style.transform='';var k=box.clientWidth/el.offsetWidth;el.style.transform='scale('+k+')';box.style.height=(el.offsetHeight*k)+'px';CERT.fit(el)};
    fit();window.addEventListener('resize',fit);
    if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){setTimeout(fit,50);setTimeout(fit,900)});
  }catch(e){var f=box.closest('figure');if(f)f.remove()}
}
function show(r){
  var s=r.status,c=r.cert||{},h='';
  if(s==='valid'||s==='revoked'){
    var dl='<dl class="vf-dl"><dt>'+t.holder+'</dt><dd class="vf-name">'+esc(c.name)+'</dd><dt>'+t.type+'</dt><dd>'+esc(t.types[c.type]||c.type)+'</dd>'+
      '<dt>'+t.reason+'</dt><dd>'+esc(c.reason)+'</dd><dt>'+t.date+'</dt><dd>'+d(c.date)+'</dd>'+
      (c.stamped?'<dt>'+t.stamped+'</dt><dd>'+d(c.stamped)+'</dd>':'')+(s==='revoked'&&c.revoked?'<dt>'+t.revoked_on+'</dt><dd>'+d(c.revoked)+'</dd>':'')+
      '<dt>'+t.no+'</dt><dd class="vf-no">'+esc(c.id)+'</dd><dt>'+t.issuer+'</dt><dd>'+esc(t.brand)+'</dd></dl>'+
      (s==='valid'&&window.CERT&&c.tpl!=null?'<figure class="vf-cert"><div class="vf-sc" id="vf-sc"></div><figcaption>'+t.preview+'</figcaption></figure>':'')+
      (c.photo?'<figure class="vf-ph"><a href="'+esc(c.photo)+'" target="_blank" rel="noopener"><img src="'+esc(c.photo)+'" alt="'+esc(t.photo)+'" loading="lazy" referrerpolicy="no-referrer" onerror="this.closest(\'figure\').remove()"></a><figcaption>'+t.photo+'</figcaption></figure>':'')+
      '<div class="vf-acts"><button type="button" class="btn s" id="vf-copy">🔗 '+t.copy+'</button><button type="button" class="btn s" id="vf-again">'+t.again+'</button></div>';
    h=s==='valid'?card('ok','✓',t.valid_h,t.valid_p,dl):card('bad','✕',t.revoked_h,t.revoked_p,dl);
  }else{
    var map={draft:['warn','!'],cancelled:['bad','✕'],notfound:['bad','?'],badcode:['warn','!'],locked:['warn','!'],needcode:['info','#'],private:['info','i'],invalid:['warn','!'],error:['warn','!'],soon:['info','i']};
    var m=map[s]||map.error,staff='';
    if(s==='draft'){try{if(Object.keys(localStorage).some(function(k){return /^sb-.*-auth-token$/.test(k)}))staff='<div class="vf-acts"><a class="btn p" href="/portal/cert-desk.html#confirm='+encodeURIComponent(r.id)+'">'+t.staff+'</a></div>'}catch(e){}}
    h=card(m[0],m[1],t[s+'_h']||t.error_h,t[s+'_p']||t.error_p,staff);
  }
  R.innerHTML=h;
  if(document.getElementById('vf-sc'))draw(c);
  var cp=document.getElementById('vf-copy');if(cp)cp.onclick=function(){var u=location.href;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){cp.textContent='✓ '+t.copied}).catch(function(){prompt('',u)})};
  var ag=document.getElementById('vf-again');if(ag)ag.onclick=function(){I.value='';C.value='';R.innerHTML='';history.replaceState(null,'',location.pathname);I.focus()};
  if(s==='needcode')C.focus();
  R.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function check(id,c){
  id=normId(id);c=String(c||'').toUpperCase().replace(/[^A-Z0-9]/g,'');I.value=id;C.value=c;
  if(!V.api)return show({status:'soon'});
  if(!/^KQM-\d{4}-\d{4}$/.test(id))return show({status:'invalid'});
  history.replaceState(null,'',location.pathname+'?id='+encodeURIComponent(id)+(c?'&c='+c:''));
  R.innerHTML='<div class="vf-card vf-info"><div class="vf-top"><span class="vf-spin"></span>'+t.wait+'</div></div>';
  var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},25000);
  fetch(V.api,{method:'POST',headers:{'Content-Type':'application/json',apikey:V.key},body:JSON.stringify({p_id:id,p_code:c}),signal:ctl&&ctl.signal}).then(function(r){return r.json()}).then(function(r){clearTimeout(tm);show(r&&r.ok?r:{status:'error'})}).catch(function(){clearTimeout(tm);show({status:'error'})});
}
f.addEventListener('submit',function(e){e.preventDefault();check(I.value,C.value)});
I.addEventListener('blur',function(){if(I.value)I.value=normId(I.value)});
var q=new URLSearchParams(location.search);if(q.get('id'))check(q.get('id'),q.get('c'));
})();"""
