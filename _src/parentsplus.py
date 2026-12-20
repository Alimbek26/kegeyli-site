# Parents page additions (parents/, Dec 2026): parent account + absence cards, "Coming up", parents' questions.
# Prefix pgx-. Called from build.py; texts in kaa, en, uz, ru order. Nothing of the old page is removed.
import json
import upcoming as UPC

T = {
 "acc_h": ("Balańızdıń bahaları hám úy tapsırmaları", "Your child's grades and homework", "Farzandingizning baholari va uy vazifalari", "Оценки и задания вашего ребёнка"),
 "acc_p": ("Portalda tek óz balańızdıń jurnaldaǵı bahaların, NB belgilerin hám úy tapsırmaların kóresiz.",
           "In the portal you see only your own child's grades, NB marks and homework from the journal.",
           "Portalda faqat o‘z farzandingizning jurnaldagi baholari, NB belgilari va uy vazifalarini ko‘rasiz.",
           "В портале вы видите только оценки, пропуски (NB) и домашние задания своего ребёнка."),
 "acc_s": (("Klass basshısınan kod alıń (qaǵazda).", "Akkaunt ashıń.", "Kodtı jazıń."),
           ("Get a code from the class teacher (on paper).", "Create an account.", "Type the code."),
           ("Sinf rahbaridan kod oling (qog‘ozda).", "Akkaunt oching.", "Kodni yozing."),
           ("Получите код у классного руководителя (на бумаге).", "Создайте аккаунт.", "Введите код.")),
 "acc_b": ("Ata-analar bólimine kiriw", "Open the parents' section", "Ota-onalar bo‘limiga kirish", "Открыть раздел для родителей"),
 "abs_h": ("Balańız sabaqqa kele almay ma?", "Is your child staying at home?", "Farzandingiz darsga kela olmaydimi?", "Ребёнок не придёт в школу?"),
 "abs_p": ("Qısqa formanı toltırıń: klass basshısı kóredi hám juwap beredi. Shıpaker maǵlıwmatnamasın da qosıwǵa boladı.",
           "Fill in a short form: the class teacher sees it and answers. You can add a doctor's note too.",
           "Qisqa shaklni to‘ldiring: sinf rahbari ko‘radi va javob beradi. Shifokor ma’lumotnomasini ham qo‘shish mumkin.",
           "Заполните короткую форму: классный руководитель увидит её и ответит. Можно приложить справку врача."),
 "up_h": ("Jaqın kúnler", "Coming up", "Yaqin kunlar", "Ближайшие даты"),
 "faq_h": ("Ata-analardıń sorawları", "Questions from parents", "Ota-onalarning savollari", "Вопросы родителей"),
 "faq_more": ("Basqa sorawlar", "Other questions", "Boshqa savollar", "Другие вопросы"),
}


def _L(k, i):
    return T[k][i]


def faq(i, h):
    """Parents' own questions. h: dict of hrefs (acc, abs, cal, heads) and names."""
    Q = [
     (("Balamnıń bahaların hám úy tapsırmaların qalay kóremen?", "How can I see my child's grades and homework?", "Farzandimning baholari va uy vazifalarini qanday ko‘raman?", "Как посмотреть оценки и домашние задания ребёнка?"),
      (f'Klass basshısınan bir mártelik kod alıń, <a href="{h["acc"]}">ata-analar bólimin</a> ashıp akkaunt jaratıń hám kodtı jazıń. Tek óz balańızdıń maǵlıwmatların kóresiz.',
       f'Get a one-time code from the class teacher, open the <a href="{h["acc"]}">parents\' section</a>, create an account and type the code. You see only your own child\'s information.',
       f'Sinf rahbaridan bir martalik kod oling, <a href="{h["acc"]}">ota-onalar bo‘limini</a> ochib akkaunt yarating va kodni yozing. Faqat o‘z farzandingiz ma’lumotlarini ko‘rasiz.',
       f'Получите одноразовый код у классного руководителя, откройте <a href="{h["acc"]}">раздел для родителей</a>, создайте аккаунт и введите код. Вы видите только данные своего ребёнка.')),
     (("Balam awırıp qaldı. Ne isleyin?", "My child is ill. What should I do?", "Farzandim kasal bo‘lib qoldi. Nima qilay?", "Ребёнок заболел. Что делать?"),
      (f'<a href="{h["abs"]}">{h["abs_n"][0]}</a> formasın toltırıń. Klass basshısı onı kóredi hám juwap beredi; shıpaker maǵlıwmatnamasın da qosıwǵa boladı.',
       f'Fill in the <a href="{h["abs"]}">{h["abs_n"][1]}</a> form. The class teacher sees it and answers; you can add a doctor\'s note too.',
       f'<a href="{h["abs"]}">{h["abs_n"][2]}</a> shaklini to‘ldiring. Sinf rahbari uni ko‘radi va javob beradi; shifokor ma’lumotnomasini ham qo‘shish mumkin.',
       f'Заполните форму «<a href="{h["abs"]}">{h["abs_n"][3]}</a>». Классный руководитель увидит её и ответит; можно приложить справку врача.')),
     (("Kanikullar qashan?", "When are the holidays?", "Ta’til qachon?", "Когда каникулы?"),
      (f'Barlıq sáneler <a href="{h["cal"]}">oqıw jılı kalendarında</a>. Eń jaqın kúnler usı bettegi «Jaqın kúnler» bóliminde de bar.',
       f'All dates are in the <a href="{h["cal"]}">school year calendar</a>. The nearest ones are also under "Coming up" on this page.',
       f'Barcha sanalar <a href="{h["cal"]}">o‘quv yili kalendarida</a>. Eng yaqinlari shu sahifadagi «Yaqin kunlar» bo‘limida ham bor.',
       f'Все даты в <a href="{h["cal"]}">календаре учебного года</a>. Ближайшие также в разделе «Ближайшие даты» на этой странице.')),
     (("Balamnıń muǵallimi menen qalay baylanısaman?", "How do I reach my child's teacher?", "Farzandimning o‘qituvchisi bilan qanday bog‘lanaman?", "Как связаться с учителем ребёнка?"),
      (f'Birinshi klass basshısına murájáát etiń: atın <a href="{h["heads"]}">klass basshıları dizimi</a>nen tabasız. Yamasa mektepke qońıraw etiń (dúyshembi–shembi, 08:30–17:00).',
       f'Start with the class teacher: find their name in the <a href="{h["heads"]}">list of class teachers</a>. Or call the school office (Monday–Saturday, 08:30–17:00).',
       f'Avval sinf rahbariga murojaat qiling: ismini <a href="{h["heads"]}">sinf rahbarlari ro‘yxatidan</a> topasiz. Yoki maktabga qo‘ng‘iroq qiling (dushanba–shanba, 08:30–17:00).',
       f'Начните с классного руководителя: имя есть в <a href="{h["heads"]}">списке классных руководителей</a>. Или позвоните в школу (понедельник–суббота, 08:30–17:00).')),
    ]
    return Q


def top(lang, i, acc_href, abs_href, abs_name, cal_href, ev_href):
    steps = "".join(f"<li>{s}</li>" for s in T["acc_s"][i])
    ev = UPC.events(lang)
    import datetime as _dt
    today = _dt.date.today()
    nxt = [e for e in ev if UPC.D(e["b"]) >= today][:3]
    items = "".join(UPC._ev_html(e, UPC._rel(e, today, i)) for e in nxt) or f'<li class="upnone">{UPC.T["none"][i]}</li>'
    cfg = {"ev": ev, "t": {k: UPC.T[k][i] for k in ("today", "tomorrow", "in", "now", "none", "k_ev", "signup")},
           "lang": lang, "evh": ev_href, "sb": UPC.SB, "fd": [UPC.CAL.fdate(_dt.date(2000, m, 10), lang) for m in range(1, 13)],
           "mm": [UPC.CAL.MON[lang][m][:3] for m in range(12)]}
    data = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    return (CSS +
            f'<div class="pgx-top">'
            f'<div class="card pgx-acc"><h2>{T["acc_h"][i]}</h2><p>{T["acc_p"][i]}</p><ol class="pgx-steps">{steps}</ol>'
            f'<div class="btns"><a class="btn p" href="{acc_href}">{T["acc_b"][i]} →</a></div></div>'
            f'<div class="card pgx-abs"><h2>{T["abs_h"][i]}</h2><p>{T["abs_p"][i]}</p>'
            f'<div class="btns"><a class="btn p" href="{abs_href}">{abs_name} →</a></div></div></div>'
            f'<div class="card upcard pgx-up"><div class="uphead"><h2>{T["up_h"][i]}</h2><a href="{cal_href}">{UPC.T["up_all"][i]} →</a></div>'
            f'<ul class="uplist" id="uplist">{items}</ul></div>'
            f'<script id="updata" type="application/json">{data}</script>' + UPC.UP_JS)


CSS = """<style>
.pgx-top{display:grid;grid-template-columns:1.2fr 1fr;gap:18px;margin:0 0 18px}
.pgx-top .card{display:flex;flex-direction:column}.pgx-top h2{font-size:1.25rem;margin:0 0 8px}.pgx-top p{margin:0 0 12px}
.pgx-top .btns{margin-top:auto;padding-top:6px}
.pgx-acc{border-top:4px solid var(--amber,#F2B230)}.pgx-abs{border-top:4px solid #c0392b}
.pgx-steps{margin:0 0 14px;padding-left:1.3em;display:grid;gap:4px}.pgx-steps li{padding-left:2px}
.pgx-up{margin:0 0 28px}
.pgx-more{margin-top:18px}.pgx-more>summary{cursor:pointer;font-weight:700;padding:8px 0}
@media(max-width:760px){.pgx-top{grid-template-columns:1fr}}
</style>"""
