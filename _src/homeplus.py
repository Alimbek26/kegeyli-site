# Home page parts added in the Dec 2026 redesign (owner asked for all of them on 20 Dec 2026). Prefix `hp-`, own styles in CSS below.
# Nothing here replaces content: the old sections are grouped (tabs, "School life") or placed together.
#   adm_steps : admission in 3 steps under the hero. Dates come from the portal (siteinfo.html) through upcoming.py; each date is marked
#               "expected" (*) until it is called official there. No test or results date typed yet: the usual time of the year.
#   who       : "Who are you?" buttons.
#   happen    : one "What's happening" block with tabs over the announcements / news / coming-up sections (no JS = all shown).
#   life      : "School life" = photo gallery teaser + the video, side by side.
#   contact   : short "Still have a question?" line with a small map (keeps id="contact").
#   FIG_ASOF  : month the numbers in "Achievements" were last checked: change it when you update them.
import html as _html
import upcoming as UPC
import schoolcal as CAL

L = lambda a, b, c, d: (a, b, c, d)
FIG_ASOF = L("2026-jıl dekabr", "December 2026", "2026-yil dekabr", "декабрь 2026")   # starting value; changed in the portal (resultlive.py)
__import__("resultlive").asof(__import__("sys").modules[__name__])

T = {
 "adm_h": L("Qabıllaw {y}: 3 qádem", "Admission {y} in 3 steps", "Qabul {y}: 3 qadam", "Приём {y}: 3 шага"),
 "s1": L("Onlayn arza beriń", "Apply online", "Onlayn ariza bering", "Подайте заявку онлайн"),
 "s2": L("Kiriw testin tapsırıń", "Take the entrance test", "Kirish testini topshiring", "Сдайте вступительный тест"),
 "s2d": L("iyun aqırı", "late June", "iyun oxiri", "конец июня"),
 "s2p": L("5-klass: anıq pánler · 7-klass: tábiyiy pánler", "Grade 5: exact sciences · Grade 7: natural sciences",
          "5-sinf: aniq fanlar · 7-sinf: tabiiy fanlar", "5 класс: точные науки · 7 класс: естественные науки"),
 "s3": L("Nátiyjeni biliń", "Get your result", "Natijani biling", "Узнайте результат"),
 "s3d": L("testten keyin 20 kún ishinde", "within 20 days of the test", "testdan keyin 20 kun ichida", "в течение 20 дней после теста"),
 "s1p": L("ariza.piima.uz yamasa my.gov.uz arqalı", "on ariza.piima.uz or my.gov.uz", "ariza.piima.uz yoki my.gov.uz orqali", "на ariza.piima.uz или my.gov.uz"),
 "s3p": L("Nátiyjeler onlayn járiyalanadı", "Results are published online", "Natijalar onlayn e’lon qilinadi", "Результаты публикуются онлайн"),
 "who_h": L("Siz kimsiz?", "Who are you?", "Siz kimsiz?", "Кто вы?"),
 "w_par": L("Ata-ana", "Parent", "Ota-ona", "Родитель"),
 "w_par_p": L("Kelmew arzası, hújjetler, qaǵıydalar", "Absences, documents, rules", "Davomat, hujjatlar, qoidalar", "Пропуски, документы, правила"),
 "w_stu": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"),
 "w_stu_p": L("Sabaq keste, kitapxana, oqıw", "Timetable, library, study", "Dars jadvali, kutubxona, o‘qish", "Расписание, библиотека, учёба"),
 "w_new": L("Bolajaq oqıwshı", "Future student", "Bo‘lajak o‘quvchi", "Будущий ученик"),
 "w_new_p": L("Qabıllaw hám kiriw testi", "Admission and entrance test", "Qabul va kirish testi", "Приём и вступительный тест"),
 "w_tea": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "w_tea_p": L("Portalǵa kiriw", "Sign in to the portal", "Portalga kirish", "Вход в портал"),
 "hap_h": L("Mektepte ne bolıp atır", "What's happening", "Maktabda nima bo‘lyapti", "Что происходит в школе"),
 "life_h": L("Mektep turmısı", "School life", "Maktab hayoti", "Школьная жизнь"),
 "mag_k": L("Mektep jurnalı", "School magazine", "Maktab jurnali", "Школьный журнал"),
 "mag_p": L("Oqıwshılar menen ustazlardıń maqalaları, qosıqları hám gúrrińleri. Barlıq sanlardı onlayn oqıń.",
            "Articles, poems and stories by our students and teachers. Read every issue online.",
            "O‘quvchilar va ustozlarning maqolalari, she’rlari va hikoyalari. Barcha sonlarni onlayn o‘qing.",
            "Статьи, стихи и рассказы наших учеников и учителей. Читайте все выпуски онлайн."),
 "mag_b": L("Jurnaldı ashıw", "Open the magazine", "Jurnalni ochish", "Открыть журнал"),
 "q_h": L("Sorawıńız qaldı ma?", "Still have a question?", "Savolingiz qoldimi?", "Остались вопросы?"),
 "q_p": L("Qońıraw etiń yamasa Telegramda jazıń.", "Call us or write on Telegram.", "Qo‘ng‘iroq qiling yoki Telegramda yozing.", "Позвоните или напишите в Telegram."),
 "asof": L("Sanlar tekserilgen waqıt: {m}", "Figures checked: {m}", "Raqamlar tekshirilgan sana: {m}", "Цифры проверены: {m}"),
}
e = _html.escape


def adm_steps(lang, i, adm_href):
    star = '<sup class="hp-star">*</sup>'
    ok = (UPC.ADM_CONFIRMED, bool(UPC.ADM_TEST) and UPC.ADM_CONFIRMED2, bool(UPC.ADM_RESULT) and UPC.ADM_CONFIRMED2)
    s2d = UPC.period(UPC.ADM_TEST, UPC.ADM_TEST_TO, lang) if UPC.ADM_TEST else T["s2d"][i]
    s3d = CAL.fdate(UPC.D(UPC.ADM_RESULT), lang, year=True) if UPC.ADM_RESULT else T["s3d"][i]
    d1 = f'{CAL.fdate(UPC.D(UPC.ADM_OPEN), lang)} – {CAL.fdate(UPC.D(UPC.ADM_CLOSE), lang)}'
    steps = [(T["s1"][i], d1, T["s1p"][i]), (T["s2"][i], s2d, T["s2p"][i]), (T["s3"][i], s3d, T["s3p"][i])]
    lis = "".join(f'<li><span class="hp-n">{n}</span><div><h3>{e(h)}</h3><p class="hp-d">{e(d)}{"" if ok[n - 1] else star}</p><p>{e(p)}</p></div></li>'
                  for n, (h, d, p) in enumerate(steps, 1))
    note = f'<p class="hp-note">* {e(UPC.T["adm_exp"][i])}</p>' if not all(ok) else ""
    return (f'<section id="admsteps" class="band hp-adm"><div class="wrap"><div class="hp-adm-h"><h2>{e(T["adm_h"][i].format(y=UPC.ADM_YEAR))}</h2>'
            f'<p class="hp-btns"><a class="btn p" href="{UPC.APPLY}" rel="noopener">{e(UPC.T["apply"][i])} →</a>'
            f'<a class="btn s" href="{adm_href}">{e(UPC.T["how"][i])} →</a></p></div>'
            f'<ol class="hp-steps">{lis}</ol>{note}</div></section>')


def who(lang, i, h):
    ic = {"par": '<path d="M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM17 11a2.500 2.500 0 1 0 0-5M3 20c0-3.300 2.700-6 6-6s6 2.700 6 6M15.500 14.200c2.700.4 4.500 2.700 4.500 5.800"/>',
          "stu": '<path d="M4 19V6a2 2 0 0 1 2-2h12v15H6a2 2 0 0 0-2 2zM8 8h6"/>',
          "new": '<path d="M12 4l9 4-9 4-9-4z"/><path d="M7 10.500v4.500c0 1.400 2.200 3 5 3s5-1.600 5-3v-4.500"/>',
          "tea": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>'}
    items = [("par", "parents/"), ("stu", "timetable/"), ("new", "admission/"), ("tea", "portal/")]
    cards = "".join(f'<a class="hp-who-c" href="{h(k)}"><span class="hp-who-i"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ic[n]}</svg></span>'
                    f'<b>{e(T["w_" + n][i])}</b><span>{e(T["w_" + n + "_p"][i])}</span></a>' for n, k in items)
    return f'<section id="who" class="hp-who" aria-label="{e(T["who_h"][i])}"><div class="wrap"><h2 class="hp-who-h">{e(T["who_h"][i])}</h2><div class="hp-who-g">{cards}</div></div></section>'


def happen(i, parts):
    """parts = HTML of the announcements, news and coming-up sections (any may be empty)."""
    body = "".join(p for p in parts if p and p.strip())
    # KQHAP: the tabs are made again when an announcement from the portal arrives after the page was opened (ann.live)
    js = ('<script>(function(){var w=document.getElementById("happen");if(!w)return;var bar=w.querySelector(".hp-tabs"),S=[],was="";function make(){'
          'S=["anhome","news","upcoming"].map(function(id){return document.getElementById(id)}).filter(function(s){return s&&!s.hidden});'
          'var key=S.map(function(s){return s.id}).join();if(key===was)return;was=key;bar.textContent="";S.forEach(function(s){s.classList.remove("hp-off")});'
          'w.classList.toggle("hp-on",S.length>1);if(S.length<2)return;'
          'S.forEach(function(s,k){var h=s.querySelector("h2"),b=document.createElement("button");'
          'b.type="button";b.setAttribute("role","tab");b.textContent=h?h.textContent.trim():s.id;b.addEventListener("click",function(){show(k)});bar.appendChild(b)});'
          'var k0=0;S.forEach(function(s,j){if(location.hash==="#"+s.id)k0=j});show(k0)}'
          'function show(k){S.forEach(function(s,j){s.classList.toggle("hp-off",j!==k);bar.children[j].setAttribute("aria-selected",j===k)})}'
          'make();window.KQHAP=make})();</script>')
    return (f'<div id="happen" class="hp-hap"><section class="band hp-hap-h"><div class="wrap"><h2>{e(T["hap_h"][i])}</h2>'
            f'<div class="hp-tabs" role="tablist"></div></div></section>{body}</div>{js}')


def mag(i, href, covers):
    """Card for the «Jıldırım» magazine page (magazine.py): covers = up to 3 cover addresses, newest first."""
    imgs = "".join(f'<img src="{e(c)}" alt="" width="376" height="532" loading="lazy">' for c in covers[:3])
    return (f'<a class="hp-mag" href="{e(href)}"><span class="hp-mag-cv" aria-hidden="true">{imgs}</span>'
            f'<span class="hp-mag-tx"><small>⚡ {e(T["mag_k"][i])}</small><b>«Jıldırım»</b><span>{e(T["mag_p"][i])}</span>'
            f'<em>{e(T["mag_b"][i])} →</em></span></a>')


def life(i, gallery_html, video_html, mag_html=""):
    """gallery_html = GAL.teaser() output, video_html = the testimonial section's inner columns."""
    g = gallery_html or ""
    pre, post = '<section id="gallery" class="band"><div class="wrap">', '</div></section>'
    if g.startswith(pre) and g.endswith(post):
        g = f'<div id="gallery" class="hp-gal">{g[len(pre):-len(post)]}</div>'
    else:
        return f'{video_html}{g}'
    return (f'<section id="life" class="band hp-life"><div class="wrap"><h2>{e(T["life_h"][i])}</h2>'
            f'<div class="hp-life-g">{g}<div id="testimonial" class="hp-vid">{video_html}</div></div>{mag_html}</div></section>')


def contact(i, t, phone, phone_txt, tg, lat, lng, more_href, more_txt, lang_q, after=""):
    return (f'<section id="contact" class="band hp-ct"><div class="wrap hp-ct-g"><div><h2>{e(T["q_h"][i])}</h2><p>{e(T["q_p"][i])}</p>'
            f'<p class="hp-btns"><a class="btn p" href="tel:{phone}">{phone_txt}</a><a class="btn s" href="{tg}" rel="noopener">Telegram</a>'
            f'<a class="btn s" href="{more_href}">{more_txt} →</a></p><p class="hp-addr">{t["addr_full"]}</p></div>'
            f'<div class="hp-map"><iframe title="{t["map_title"]}" src="https://maps.google.com/maps?q={lat},{lng}&amp;z=15&amp;hl={lang_q}&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div></div>{after}</section>')


def asof(i):
    return f'<p class="hp-asof">{e(T["asof"][i].format(m=FIG_ASOF[i]))}</p>'


CSS = """<style>
.hp-adm{padding:34px max(5vw,16px) 26px}.hp-adm-h{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 20px;margin-bottom:18px}.hp-adm-h h2{margin:0}
.hp-btns{display:flex;flex-wrap:wrap;gap:10px;margin:0}
.hp-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px;counter-reset:none}
.hp-steps li{display:flex;gap:14px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px}
.hp-n{flex:none;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:#f2b230;color:#0e1b24;font-weight:800;font-size:18px}
.hp-steps h3{margin:2px 0 4px;font-size:17px}.hp-steps p{margin:0;font-size:14.5px;color:var(--soft)}.hp-steps .hp-d{color:var(--ink);font-weight:700;margin-bottom:4px}
.hp-star{color:#b7791f;font-weight:800}.hp-note{margin:12px 0 0;font-size:13px;color:var(--soft)}
@media(max-width:820px){.hp-steps{grid-template-columns:1fr}}
.hp-who{padding:6px max(5vw,16px) 26px}.hp-who-h{font-size:20px;margin:0 0 12px}
.hp-who-g{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.hp-who-c{display:grid;grid-template-columns:44px 1fr;grid-template-rows:auto auto;column-gap:12px;align-items:center;padding:14px 16px;border:1px solid var(--line);border-radius:16px;background:var(--card);color:var(--ink);text-decoration:none;transition:border-color .2s,transform .2s}
.hp-who-c:hover{border-color:#f2b230;transform:translateY(-2px)}
.hp-who-i{grid-row:1/3;width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:light-dark(#fbf1d9,#2a2a1c);color:light-dark(#8a5a00,#f2b230)}
.hp-who-c b{font-size:16px}.hp-who-c span:last-child{font-size:13px;color:var(--soft)}
@media(max-width:900px){.hp-who-g{grid-template-columns:1fr 1fr}}
@media(max-width:420px){.hp-who-c{grid-template-columns:36px 1fr;padding:12px}.hp-who-i{width:36px;height:36px}}
.hp-hap-h{padding-bottom:0!important}.hp-hap-h h2{margin-bottom:12px}
.hp-tabs{display:flex;flex-wrap:wrap;gap:8px}.hp-tabs button{font:inherit;font-weight:700;font-size:15px;padding:8px 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.hp-tabs button[aria-selected=true]{background:#0e1b24;color:#fff;border-color:#0e1b24}
.hp-on .hp-off{display:none!important}.hp-on #anhome .anhd h2,.hp-on #news>.wrap>h2,.hp-on #upcoming .uphead h2{display:none}
.hp-on #anhome,.hp-on #news,.hp-on #upcoming{padding-top:18px}
.hp-life-g{display:grid;grid-template-columns:1.4fr 1fr;gap:24px;align-items:start}.hp-gal h2{display:none}
.hp-vid .tvideo{border-radius:18px;overflow:hidden}.hp-vid h3{margin:0 0 6px}
@media(max-width:860px){.hp-life-g{grid-template-columns:1fr}}
.hp-mag{display:grid;grid-template-columns:auto 1fr;gap:28px;align-items:center;margin-top:28px;padding:22px 28px;border-radius:22px;text-decoration:none;color:#fff;background:linear-gradient(135deg,#0b2a6b,#06163a);transition:transform .2s}
.hp-mag:hover{transform:translateY(-2px)}
.hp-mag-cv{display:flex;padding-left:24px}.hp-mag-cv img{width:86px;height:auto;border-radius:3px 8px 8px 3px;box-shadow:0 8px 20px rgba(0,0,0,.45);margin-left:-24px;transform:rotate(-6deg)}
.hp-mag-cv img:nth-child(2){transform:rotate(0);z-index:1}.hp-mag-cv img:nth-child(3){transform:rotate(6deg)}
.hp-mag-tx{display:grid;gap:4px}.hp-mag-tx small{color:#f2b134;font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:12.5px}
.hp-mag-tx b{font:800 28px/1.1 Inter Tight,Inter,sans-serif}.hp-mag-tx span{color:#dbe5ff;font-size:15px}.hp-mag-tx em{font-style:normal;font-weight:700;color:#f2b134;margin-top:4px}
@media(max-width:600px){.hp-mag{grid-template-columns:1fr;padding:20px}.hp-mag-cv img{width:70px}}
.hp-ct-g{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:center}.hp-ct h2{margin-bottom:6px}.hp-addr{font-size:14px;color:var(--soft);margin:12px 0 0}
.hp-map{border-radius:18px;overflow:hidden;border:1px solid var(--line);height:220px}.hp-map iframe{width:100%;height:100%;border:0}
@media(max-width:760px){.hp-ct-g{grid-template-columns:1fr}.hp-map{height:180px}}
.hp-asof{margin:10px 0 0;font-size:13px;opacity:.8}
.hp-ab-sub{margin-top:28px}
/* One accent on the home page (owner, 23 Dec 2026): amber only, the rest navy, white and grey. --hpa = amber as text
   (dark amber on the light theme, where bright amber is hard to read), --hpt = pale amber behind icons.
   The New Year block, photos, magazine covers and partner logos keep their own colours. */
#main{--hpa:light-dark(#8a5a00,#f2b230);--hpt:light-dark(#fbf1d9,#2a2a1c);--teal:var(--hpa)}
:root #main .hkick{color:var(--soft)}
:root[data-theme=light] #main .hpf b{color:var(--ink)}
#main .hbtns a{--tc:#0e1b24}
#main .rsc{--rc:#f2b230!important}
#main .sjc,#main .ncard{border-top:1px solid var(--line)!important}
#main .sjc,#main .ncard,#main .mi,#main [style*="--mc"]{--mc:#f2b230!important}
#main .sji{background:var(--hpt);color:var(--hpa)}#main .sjgo{background:var(--hpt);color:var(--hpa)}
#main .mi,#main .ntag,#main .fchev{background:var(--hpt);color:var(--hpa)}
#main .faqi[open] .fchev{background:#f2b230;color:#0e1b24}
#main .nlink{color:var(--hpa)}#main .ncard time{color:var(--soft)}#main .nnew{background:#f2b230;color:#0e1b24}
#main .tstats>div{background:#0e1b24;border:1px solid light-dark(#0e1b24,#22373f)}#main .tstats b{color:#f2b230}
#main .cw-b{background:var(--hpt);color:var(--hpa)}#main .cw-t em{color:var(--soft)}
#main .upev{--c:var(--hpa)!important}:root #main .upd{background:var(--hpt);color:var(--hpa)}:root #main .upk{color:var(--hpa)}#main .upgo{background:#f2b230;color:#0e1b24!important}
#main .admcd{background:#0e1b24;border:1px solid light-dark(#0e1b24,#22373f)}#main .admcd .admbadge,#main .admcd .btn.p{background:#f2b230;color:#0e1b24;border-color:#f2b230}
:root #main .hn-src a,:root #main .uphead a,:root #main .anhd a,:root #main .anmore,:root #main .hab .kick,:root #main .cw-all{color:var(--hpa)}:root #partners .pall{color:light-dark(#8a5a00,#f2b230)}
#main .rsi{color:#f2b230}
/* an urgent announcement stays red: there the colour is the message */
#main .anitem:not([style*="#c62828"]){--ac:var(--hpa)!important}#main .anitem:not([style*="#c62828"]) .anic{background:var(--hpt);color:var(--hpa)}#main .anhd h2{color:var(--ink)}
#main .bl-cat{background:var(--hpt);color:var(--hpa)}#main .bl-av{background:#0e1b24}
</style>"""
