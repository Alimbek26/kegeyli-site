# counseling/roadmap/ — official road map of school-counsellor work with grades 7-11 (own page).
import html as _html
import counsel_plan as CP

SUB = "counseling/roadmap/"
L = CP.L
NAME = L("Másláhátshiniń jol kartası (7–11-klasslar)", "Counsellor road map (grades 7–11)", "Maslahatchi yo‘l xaritasi (7–11-sinflar)", "Дорожная карта консультанта (7–11 классы)")
DESC = L("Mektep másláhátshisiniń 7–11-klass oqıwshıları menen isleytuǵın 9 wazıypası: ne isleymiz, qashan hám kim menen birge.",
         "The 9 tasks of the school counsellor with students in grades 7–11: what we do, when, and with whom.",
         "Maktab maslahatchisining 7–11-sinf o‘quvchilari bilan 9 vazifasi: nima qilamiz, qachon va kim bilan.",
         "9 задач школьного консультанта с учениками 7–11 классов: что делаем, когда и с кем.")

T = dict(
 eb=L("Universitetke kiriw boyınsha másláhát", "College counselling", "Universitetga kirish bo‘yicha maslahat", "Консультации по поступлению"),
 lead=L("Rásmiy jol kartası: mektep másláhátshisi 7-klasstan pitkeriwge shekem oqıwshılar menen ne isleydi. Klassıńızdı tańlań — sizge tiyisli wazıypalar kórsetiledi.",
        "The official road map: what the school counsellor does with students from Grade 7 to graduation. Pick your grade to see the tasks that apply to you.",
        "Rasmiy yo‘l xaritasi: maktab maslahatchisi 7-sinfdan bitiruvgacha o‘quvchilar bilan nima qiladi. Sinfingizni tanlang — sizga tegishli vazifalar ko‘rsatiladi.",
        "Официальная дорожная карта: что делает школьный консультант с учениками с 7 класса до выпуска. Выберите класс — покажем задачи для вас."),
 s_tasks=L("wazıypa", "tasks", "vazifa", "задач"),
 s_grades=L("klasslar", "grades", "sinflar", "классы"),
 s_ong=L("turaqlı jumıs", "ongoing", "doimiy ish", "постоянных"),
 s_q=L("hár sherekte", "every quarter", "har chorakda", "ежечетвертных"),
 pick=L("Siz neshinshi klasstasız?", "Which grade are you in?", "Siz nechanchi sinfdasiz?", "В каком вы классе?"),
 all=L("Barlıǵı", "All", "Hammasi", "Все"),
 cnt=L("{n} wazıypa", "{n} tasks", "{n} ta vazifa", "задач: {n}"),
 v_cards=L("Wazıypalar", "Tasks", "Vazifalar", "Задачи"),
 v_year=L("Oqıw jılı", "School year", "O‘quv yili", "Учебный год"),
 with_=L("Kim menen birge", "Together with", "Kim bilan birga", "Вместе с"),
 site=L("Saytımızda", "On our site", "Saytimizda", "На нашем сайте"),
 start=L("Jıl basında", "Start", "Yil boshi", "Начало"),
 q=L("{n}-sherek", "Q{n}", "{n}-chorak", "{n} четв."),
 yr_p=L("Hár wazıypa oqıw jılınıń qaysı waqtında orınlanadı.", "When in the school year each task happens.", "Har bir vazifa o‘quv yilining qaysi vaqtida bajariladi.", "Когда в учебном году выполняется каждая задача."),
 lg_on=L("Turaqlı", "Ongoing", "Doimiy", "Постоянно"), lg_pt=L("Belgilengen waqıtta (mısalı, jıl basında yamasa hár sherekte)", "At set times (e.g. start of year or each quarter)", "Belgilangan vaqtda (masalan, yil boshida yoki har chorakda)", "В установленное время (начало года или каждую четверть)"),
 print=L("Basıp shıǵarıw", "Print", "Chop etish", "Печать"),
 ask=L("Sorawıńız bar ma?", "Questions?", "Savolingiz bormi?", "Есть вопросы?"),
 ask_p=L("Másláhátshige Telegram arqalı jazıń yamasa jeke ushırasıwǵa waqıt belgileń.", "Message the counsellor on Telegram or book a personal meeting.", "Maslahatchiga Telegram orqali yozing yoki shaxsiy uchrashuvga vaqt belgilang.", "Напишите консультанту в Telegram или договоритесь о встрече."),
 back=L("Universitetke kiriw boyınsha másláhát", "Back to College counselling", "Universitetga kirish bo‘yicha maslahatga qaytish", "Назад к консультациям"),
 prof=L("Másláhátshi profili", "Counsellor's profile", "Maslahatchi profili", "Профиль консультанта"),
 empty=L("Bul klass ushın wazıypa joq.", "No tasks for this grade.", "Bu sinf uchun vazifa yo‘q.", "Для этого класса задач нет."),
)

W = {  # who we work with
 "par": ("#b45309", '<circle cx="9" cy="7" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20c.5-3.5 3-6 6-6s5.5 2.5 6 6M14.5 20c.3-2.5 1.6-4.3 3.5-4.6"/>',
         L("Ata-analar", "Parents", "Ota-onalar", "Родители")),
 "psy": ("#0f8f7a", '<path d="M12 21s-7-4.5-7-11a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 6.5-7 11-7 11z"/>', L("Mektep psixologı", "School psychologist", "Maktab psixologi", "Школьный психолог")),
 "org": ("#1f5fbf", '<path d="M3 21h18M5 21V8l7-4 7 4v13M9 21v-6h6v6"/>', L("JOO, kárxanalar, mámleketlik shólkemler", "Universities, companies, government bodies", "OTM, korxonalar, davlat tashkilotlari", "Вузы, предприятия, госорганы")),
 "pro": ("#7c3aed", '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>', L("JOO professorları", "University professors", "OTM professorlari", "Преподаватели вузов")),
 "fgn": ("#d6452f", '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>', L("Prezident mekteplerindegi shet el muǵallimleri", "Foreign teachers of Presidential Schools", "Prezident maktablaridagi xorijiy o‘qituvchilar", "Иностранные учителя Президентских школ")),
 "eng": ("#2a7fd1", '<path d="M4 5h9M8.5 3v2M6 5c0 4 3 7 6 8M11 5c-1 4-4 7-7 8"/><path d="M13 21l4-9 4 9M14.5 18h5"/>', L("Inglis tili muǵallimleri", "English teachers", "Ingliz tili o‘qituvchilari", "Учителя английского")),
}

LINKS = {  # site pages related to each task (sub, label)
 "parents/": L("Ata-analarǵa", "For parents", "Ota-onalarga", "Родителям"),
 "abroad/countries/": L("Mámleketler", "Countries", "Davlatlar", "Страны"),
 "abroad/top10/": L("TOP universitetler", "Top universities", "TOP universitetlar", "Топ-вузы"),
 "abroad/plan/": L("Jeke reje", "Personal plan", "Shaxsiy reja", "Личный план"),
 "abroad/checklist/": L("Tekseriw dizimi", "Checklist", "Tekshiruv ro‘yxati", "Чек-лист"),
 "partners/": L("Sheriklerimiz", "Our partners", "Hamkorlarimiz", "Партнёры"),
 "ielts/": L("IELTS", "IELTS", "IELTS", "IELTS"),
 "abroad/sat/": L("SAT", "SAT", "SAT", "SAT"),
 "achievements/national/": L("Milliy sertifikatlar", "National certificates", "Milliy sertifikatlar", "Национальные сертификаты"),
 "abroad/commonapp/": L("Common App", "Common App", "Common App", "Common App"),
 "abroad/ucas/": L("UCAS", "UCAS", "UCAS", "UCAS"),
 "abroad/calculator/": L("Múmkinshilik kalkulyatorı", "Chances calculator", "Imkoniyat kalkulyatori", "Калькулятор шансов"),
 "achievements/offers/": L("Qabıllaw xatları", "University offers", "Qabul xatlari", "Приглашения вузов"),
 "abroad/essay/": L("Esse", "Essay guide", "Esse", "Эссе"),
 "clubs/": L("Kurslar hám klublar", "Clubs", "To‘garaklar", "Кружки"),
}

ALL = [7, 8, 9, 10, 11]
# per task: grades, timeline cells (start,q1..q4: 2=ongoing,1=scheduled,0=none), with, links
META = [
 ([7], (1, 2, 2, 2, 2), ["par"], ["parents/"]),
 ([8, 9], (2, 2, 2, 2, 2), ["psy"], ["abroad/countries/", "abroad/top10/"]),
 (ALL, (0, 1, 1, 1, 1), [], ["abroad/plan/", "abroad/checklist/"]),
 (ALL, (2, 2, 2, 2, 2), ["org"], ["partners/"]),
 (ALL, (2, 2, 2, 2, 2), ["fgn"], ["ielts/", "abroad/sat/", "achievements/national/"]),
 ([11], (2, 2, 2, 2, 2), ["pro"], ["abroad/top10/", "abroad/commonapp/", "abroad/ucas/"]),
 ([11], (0, 1, 1, 1, 1), ["par"], ["abroad/calculator/", "achievements/offers/"]),
 ([11], (0, 0, 0, 2, 2), ["eng"], ["abroad/essay/", "abroad/checklist/"]),
 (ALL, (0, 0, 0, 0, 0), [], ["clubs/", "ielts/"]),
]

def _svg(p, s=18, w=2):
    return (f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>')
I_CLK = CP.I_CLK; I_DL = CP.I_DL
I_PR = '<path d="M6 9V3h12v6M6 18H4a1 1 0 0 1-1-1v-6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v6a1 1 0 0 1-1 1h-2"/><rect x="6" y="14" width="12" height="7" rx="1"/>'
I_TG = '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l12-9"/>'
I_LK = '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>'
I_MAP = '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>'

def body(i, up, href, tg):
    esc = _html.escape
    n_on = sum(1 for (c, g, t, how, when) in CP.ITEMS if any(w[1].startswith(("Ongoing", "Throughout")) for w in when))
    n_q = sum(1 for (c, g, t, how, when) in CP.ITEMS if CP.EACHQ in when)
    stats = [(str(len(CP.ITEMS)), T["s_tasks"][i], "#0b7a8f"), ("7–11", T["s_grades"][i], "#7c3aed"), (str(n_on), T["s_ong"][i], "#0f8f7a"), (str(n_q), T["s_q"][i], "#d4a017")]
    st = "".join(f'<div style="--ac:{c}"><b>{v}</b><span>{l}</span></div>' for v, l, c in stats)
    hero = (f'<p class="rsback"><a href="{href("counseling/")}">← {T["back"][i]}</a></p>'
            f'<div class="crhero"><div class="crht"><span class="creb">{_svg(I_MAP, 16)} {T["eb"][i]}</span><h2>{CP.T["h"][i]}</h2><p>{T["lead"][i]}</p>'
            f'<p class="btns"><a class="btn p" href="{up}{CP.FILE}" download>{_svg(I_DL)} {CP.T["dl"][i]}</a>'
            f'<button type="button" class="btn s crpr" onclick="print()">{_svg(I_PR)} {T["print"][i]}</button></p></div>'
            f'<div class="crstats">{st}</div></div>')
    chips = (f'<button type="button" class="crg" data-g="all" aria-pressed="true">{T["all"][i]}</button>'
             + "".join(f'<button type="button" class="crg" data-g="{g}" aria-pressed="false">{CP.glabel(str(g), i)}</button>' for g in ALL))
    bar = (f'<div class="crbar"><div><b class="crpk">{T["pick"][i]}</b><div class="crgs" role="group">{chips}</div></div>'
           f'<div class="crvw" role="group"><button type="button" class="crv" data-v="c" aria-pressed="true">{T["v_cards"][i]}</button>'
           f'<button type="button" class="crv" data-v="y" aria-pressed="false">{T["v_year"][i]}</button></div></div>'
           f'<p class="crcnt" aria-live="polite" data-t="{esc(T["cnt"][i])}">{T["cnt"][i].format(n=len(CP.ITEMS))}</p>')
    cards = ""; rows = ""
    for k, ((c, g, t, how, when), (gr, cells, wh, lk)) in enumerate(zip(CP.ITEMS, META)):
        dg = " ".join(map(str, gr))
        hw = ("<ul class='crhow'>" + "".join(f"<li>{x[i]}</li>" for x in how) + "</ul>") if how else ""
        wn = "".join(f'<span class="cpw">{_svg(I_CLK, 14)}{x[i]}</span>' for x in when)
        whb = ""
        if wh:
            whb = (f'<div class="crsub"><small>{T["with_"][i]}</small><div class="crws">'
                   + "".join(f'<span class="crw" style="--ac:{W[w][0]}">{_svg(W[w][1], 15)}{W[w][2][i]}</span>' for w in wh) + '</div></div>')
        lkb = (f'<div class="crsub"><small>{T["site"][i]}</small><div class="crls">'
               + "".join(f'<a href="{href(s)}">{_svg(I_LK, 14)}{LINKS[s][i]}</a>' for s in lk) + '</div></div>') if lk else ""
        cards += (f'<li class="cpi crc" data-g="{dg}" style="--c:{c}" id="t{k + 1}"><div class="cph"><span class="cpn">{k + 1}</span><span class="cpg">{CP.glabel(g, i)}</span></div>'
                  f'<h3>{t[i]}</h3>{hw}' + (f'<div class="cpws">{wn}</div>' if wn else "") + f'{whb}{lkb}</li>')
        cl = "".join(f'<span class="crcell v{v}"></span>' for v in cells)
        rows += (f'<div class="crrow" data-g="{dg}" style="--c:{c}"><a class="crrl" href="#t{k + 1}"><span class="cpn s">{k + 1}</span>{t[i]}</a>{cl}</div>')
    head = '<div class="crrow crhd"><span></span>' + f'<span>{T["start"][i]}</span>' + "".join(f'<span>{T["q"][i].format(n=n)}</span>' for n in range(1, 5)) + '</div>'
    year = (f'<div class="cryear" hidden><p class="note">{T["yr_p"][i]}</p><div class="crgrid">{head}{rows}</div>'
            f'<p class="crleg"><span><i class="crcell v2"></i>{T["lg_on"][i]}</span><span><i class="crcell v1"></i>{T["lg_pt"][i]}</span></p></div>')
    cta = (f'<div class="cscta"><div><h2>{T["ask"][i]}</h2><p>{T["ask_p"][i]}</p></div><p class="btns">'
           f'<a class="btn p" href="https://t.me/{tg}" rel="noopener" target="_blank">{_svg(I_TG)} Telegram</a>'
           f'<a class="btn s" href="{href((__import__("lprofile").who("adviser") or {"sub": "counseling/"})["sub"])}">{T["prof"][i]} →</a></p></div>')
    js = ("<script>(function(){var gs=document.querySelectorAll('.crg'),vs=document.querySelectorAll('.crv'),cs=document.querySelectorAll('.crc'),rs=document.querySelectorAll('.crrow[data-g]'),"
          "cn=document.querySelector('.crcnt'),cv=document.querySelector('.cplan.crl'),yv=document.querySelector('.cryear'),em=document.querySelector('.crempty');"
          "function g(x){var n=0;gs.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.g===x)});"
          "cs.forEach(function(c){var ok=x==='all'||c.dataset.g.split(' ').indexOf(x)>-1;c.hidden=!ok;if(ok)n++});"
          "rs.forEach(function(r){r.hidden=!(x==='all'||r.dataset.g.split(' ').indexOf(x)>-1)});cn.textContent=cn.dataset.t.replace('{n}',n);em.hidden=n>0;"
          "try{localStorage.setItem('crg',x)}catch(e){}}"
          "function v(x){vs.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.v===x)});cv.hidden=x!=='c';yv.hidden=x!=='y'}"
          "gs.forEach(function(b){b.addEventListener('click',function(){g(b.dataset.g)})});vs.forEach(function(b){b.addEventListener('click',function(){v(b.dataset.v)})});"
          "document.querySelectorAll('.crrl').forEach(function(a){a.addEventListener('click',function(){v('c')})});"
          "var s=null;try{s=localStorage.getItem('crg')}catch(e){}if(s&&[].some.call(gs,function(b){return b.dataset.g===s}))g(s)})();</script>")
    return (hero + bar + f'<ol class="cplan crl">{cards}</ol><p class="note crempty" hidden>{T["empty"][i]}</p>{year}{cta}{js}')

def link_card(i, href):
    """Small card on the counselling page pointing to this page."""
    return (f'<a class="card crlink" href="{href(SUB)}"><span class="crli">{_svg(I_MAP, 26)}</span><div><small>{CP.T["h"][i]}</small>'
            f'<b>{NAME[i]}</b><p>{DESC[i]}</p></div><i aria-hidden="true">→</i></a>')
