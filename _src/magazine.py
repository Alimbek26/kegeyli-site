# «Jıldırım» — the school's social and literary magazine: archive of all issues at jildirim/ (build alias MAG, prefix jl-,
# styles in style.css). Covers are small WebP files in photos/jildirim/jildirim-N.webp (Canva cover previews).
# PDFs: put the file at files/jildirim/jildirim-N.pdf (found by the build) OR fill PDF_URL[N] with a full address
# (for example a Cloudflare R2 link). An issue without a PDF shows "PDF soon" and its buttons are switched off.
# A new issue = one row at the TOP of ISSUES + its cover file. Nothing is stored about visitors.
import html
import json
import os

SUB = "jildirim/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("«Jıldırım» jurnalı", "Jıldırım magazine", "«Jıldırım» jurnali", "Журнал «Жылдырым»")
DESC = L("«Jıldırım» — Kegeyli rayonı qánigelestirilgen mektebiniń jámiyetlik hám kórkem-ádebiy jurnalı. Barlıq sanların onlayn oqıń hám PDF túrinde júklep alıń.",
         "Jıldırım is the social and literary magazine of Kegeyli district specialized school. Read every issue online or download it as a PDF.",
         "«Jıldırım» — Kegeyli tumani ixtisoslashtirilgan maktabining ijtimoiy va badiiy-adabiy jurnali. Barcha sonlarini onlayn o‘qing va PDF ko‘rinishida yuklab oling.",
         "«Жылдырым» — общественно-литературный журнал Кегейлийской районной специализированной школы. Читайте все выпуски онлайн или скачайте в PDF.")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_URL = {}   # e.g. {1: "https://files.kegeyliqm.uz/jildirim/jildirim-1.pdf"}
TELEGRAM = "https://t.me/Kegeyliqanigelestirilgenmektebi"

# newest first: (number, year, when in 4 languages, pages, cover colour, Canva-side title of the date on the cover)
ISSUES = [
 (4, 2026, L("2026-jıl, sáwir", "April 2026", "2026-yil, aprel", "Апрель 2026"), 50, "#2f9e3a"),
 (3, 2025, L("2025-jıl, hút", "March 2025", "2025-yil, mart", "Март 2025"), 64, "#e8890c"),
 (2, 2024, L("2024-jıl, jawza", "June 2024", "2024-yil, iyun", "Июнь 2024"), 50, "#2563c9"),
 (1, 2024, L("2024-jıl, dáliw", "February 2024", "2024-yil, fevral", "Февраль 2024"), 42, "#0f4a3c"),
]
TEAM = [
 ("Bazarbay Joldasbaev", "chief"), ("Gúlshexra Qarlıbaeva", "editor"), ("Alimbek Jumamuratov", "designer"),
 ("Feruza Nızamatdinova", "board"), ("Gúlbáhár Begmuratova", "board"), ("Islam Pirniyazov", "board"), ("Nurnazar Óteniyazov", "board"),
]

T = {
 "kick": L("Mektep jurnalı · 2024-jıldan beri", "School magazine · since 2024", "Maktab jurnali · 2024-yildan beri", "Школьный журнал · с 2024 года"),
 "lead": L("Oqıwshılar menen ustazlardıń maqalaları, qosıqları, gúrrińleri hám mektep turmısınıń eń qızıqlı waqıyaları — bir jurnalda.",
           "Articles, poems and stories by our students and teachers, and the best moments of school life — all in one magazine.",
           "O‘quvchilar va ustozlarning maqolalari, she’rlari, hikoyalari hamda maktab hayotining eng qiziqarli voqealari — bitta jurnalda.",
           "Статьи, стихи и рассказы наших учеников и учителей и самые яркие события школьной жизни — в одном журнале."),
 "motto": L("Gúrkiregen erkin jaslıq kóginde, / Tawlar asa shaqmaq bolıp shaǵıp ót.", "Gúrkiregen erkin jaslıq kóginde, / Tawlar asa shaqmaq bolıp shaǵıp ót.",
            "Gúrkiregen erkin jaslıq kóginde, / Tawlar asa shaqmaq bolıp shaǵıp ót.", "Gúrkiregen erkin jaslıq kóginde, / Tawlar asa shaqmaq bolıp shaǵıp ót."),
 "motto_by": L("Ibrayım Yusupov", "Ibrayim Yusupov", "Ibroyim Yusupov", "Ибраим Юсупов"),
 "latest": L("Jańa san", "Latest issue", "Yangi son", "Новый выпуск"),
 "read": L("Oqıw", "Read", "O‘qish", "Читать"),
 "read_n": L("№{n} sandı oqıw", "Read issue №{n}", "№{n} sonni o‘qish", "Читать №{n}"),
 "pdf": L("PDF júklew", "Download PDF", "PDF yuklab olish", "Скачать PDF"),
 "soon": L("PDF tez arada", "PDF coming soon", "PDF tez orada", "PDF скоро"),
 "send": L("Shıǵarmańızdı jiberiń", "Send your work", "Ijodingizni yuboring", "Пришлите свою работу"),
 "pages": L("{p} bet", "{p} pages", "{p} bet", "{p} стр."),
 "s_issues": L("san", "issues", "son", "выпусков"),
 "s_pages": L("bet", "pages", "bet", "страниц"),
 "s_years": L("jıl", "years", "yil", "года"),
 "arch_h": L("Barlıq sanlar", "All issues", "Barcha sonlar", "Все выпуски"),
 "arch_p": L("Hár bir san — mektebimizdiń bir dáwiriniń tariyxı. Muqabanı basıp, jurnaldı usı jerde oqıń.",
             "Every issue is a piece of our school's history. Tap a cover to read it right here.",
             "Har bir son — maktabimiz hayotining bir davri tarixi. Muqovani bosib, jurnalni shu yerda o‘qing.",
             "Каждый выпуск — страница истории нашей школы. Нажмите на обложку, чтобы читать прямо здесь."),
 "all": L("Barlıǵı", "All", "Barchasi", "Все"),
 "new": L("Jańa", "New", "Yangi", "Новый"),
 "team_h": L("Redakciya", "Editorial team", "Tahririyat", "Редакция"),
 "chief": L("Bas redaktor", "Editor-in-chief", "Bosh muharrir", "Главный редактор"),
 "editor": L("Juwaplı redaktor", "Managing editor", "Mas’ul muharrir", "Ответственный редактор"),
 "designer": L("Dizayner", "Designer", "Dizayner", "Дизайнер"),
 "board": L("Redkollegiya aǵzası", "Editorial board", "Tahrir hay’ati a’zosi", "Член редколлегии"),
 "join_kick": L("Kelesi san — №5", "Next issue — №5", "Keyingi son — №5", "Следующий выпуск — №5"),
 "join_h": L("Shıǵarmańız jurnalda basılsın!", "See your work in print!", "Ijodingiz jurnalda chop etilsin!", "Опубликуйте свою работу в журнале!"),
 "join_p": L("Maqala, qosıq, gúrriń, esse, súwret yamasa foto — eń jaqsı jumıslar «Jıldırım» jurnalınıń kelesi sanında basıp shıǵarıladı.",
             "Articles, poems, stories, essays, drawings or photos — the best work goes into the next issue of Jıldırım.",
             "Maqola, she’r, hikoya, esse, rasm yoki foto — eng yaxshi ishlar «Jıldırım» jurnalining keyingi sonida chop etiladi.",
             "Статьи, стихи, рассказы, эссе, рисунки или фото — лучшие работы попадут в следующий выпуск «Жылдырыма»."),
 "st1": L("Jazıń yamasa sızıń", "Write or draw", "Yozing yoki chizing", "Напишите или нарисуйте"),
 "st1p": L("Óz tilińizde, óz temańızda.", "In your language, on your topic.", "O‘z tilingizda, o‘z mavzuingizda.", "На своём языке, на свою тему."),
 "st2": L("Jiberiń", "Send it", "Yuboring", "Отправьте"),
 "st2p": L("Telegram kanal arqalı yamasa Filologiya metod birlespesine.", "Through our Telegram channel or to the Philology department.",
           "Telegram kanal orqali yoki Filologiya metod birlashmasiga.", "Через Telegram-канал или кафедре филологии."),
 "st3": L("Jurnalda kóriń", "See it published", "Jurnalda ko‘ring", "Увидьте в журнале"),
 "st3p": L("Redakciya tańlaǵan jumıslar kelesi sanǵa kiredi.", "Work chosen by the editors goes into the next issue.",
           "Tahririyat tanlagan ishlar keyingi songa kiradi.", "Работы, отобранные редакцией, войдут в следующий выпуск."),
 "tg": L("Telegram arqalı jiberiw", "Send via Telegram", "Telegram orqali yuborish", "Отправить через Telegram"),
 "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "newtab": L("Jańa bette ashıw", "Open in a new tab", "Yangi oynada ochish", "Открыть в новой вкладке"),
 "prev": L("Aldıńǵı san", "Previous issue", "Oldingi son", "Предыдущий выпуск"),
 "next": L("Keyingi san", "Next issue", "Keyingi son", "Следующий выпуск"),
 "issue": L("san", "issue", "son", "выпуск"),
 "share": L("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copied": L("Silteme kóshirildi", "Link copied", "Havola nusxalandi", "Ссылка скопирована"),
 "cover": L("№{n} sanınıń muqabası", "Cover of issue №{n}", "№{n} sonining muqovasi", "Обложка выпуска №{n}"),
}

BOLT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>'


def pdf_of(n, up):
    if PDF_URL.get(n):
        return PDF_URL[n]
    if os.path.exists(os.path.join(ROOT, "files", "jildirim", f"jildirim-{n}.pdf")):
        return f"{up}files/jildirim/jildirim-{n}.pdf"
    return ""


def body(i, lang, up):
    t = {k: v[i] for k, v in T.items()}
    e = html.escape
    issues = [dict(n=n, y=y, when=w[i], pages=p, col=c, cover=f"{up}photos/jildirim/jildirim-{n}.webp", pdf=pdf_of(n, up))
              for n, y, w, p, c in ISSUES]
    top = issues[0]
    total = sum(x["pages"] for x in issues)
    years = sorted({x["y"] for x in issues}, reverse=True)

    def buttons(x, big=False):
        cls = "btn p" + (" jl-big" if big else "")
        if x["pdf"]:
            return (f'<button type="button" class="{cls}" data-jl-read="{x["n"]}">{t["read_n"].format(n=x["n"]) if big else t["read"]}</button>'
                    f'<a class="btn jl-ghost" href="{e(x["pdf"])}" download="jildirim-{x["n"]}.pdf">{t["pdf"]}</a>')
        return f'<span class="jl-soon">{t["soon"]}</span>'

    hero = (f'<section class="jl-hero" style="--jc:#0b2a6b">'
            f'<div class="jl-hero-tx"><span class="jl-kick">{BOLT}{t["kick"]}</span>'
            f'<p class="jl-word">JÍLDÍRÍM</p><p class="jl-lead">{t["lead"]}</p>'
            f'<blockquote class="jl-motto">{t["motto"].replace(" / ", "<br>")}<cite>— {t["motto_by"]}</cite></blockquote>'
            f'<div class="jl-acts">{buttons(top, True)}<a class="btn jl-ghost" href="#jl-join">✍️ {t["send"]}</a></div></div>'
            f'<button type="button" class="jl-hero-cv" data-jl-read="{top["n"]}"{"" if top["pdf"] else " disabled"} aria-label="{t["read_n"].format(n=top["n"])}">'
            f'<span class="jl-ribbon">{t["latest"]} · №{top["n"]}</span>'
            f'<img src="{top["cover"]}" alt="{t["cover"].format(n=top["n"])}" width="376" height="532" fetchpriority="high"></button></section>')

    stats = (f'<div class="jl-stats"><div><b data-jl-count="{len(issues)}">{len(issues)}</b><span>{t["s_issues"]}</span></div>'
             f'<div><b data-jl-count="{total}">{total}</b><span>{t["s_pages"]}</span></div>'
             f'<div><b data-jl-count="{years[0] - years[-1] + 1}">{years[0] - years[-1] + 1}</b><span>{t["s_years"]}</span></div></div>')

    chips = "".join(f'<button type="button" class="jl-chip{" on" if y == "all" else ""}" data-jl-year="{y}" aria-pressed="{"true" if y == "all" else "false"}">{t["all"] if y == "all" else y}</button>'
                    for y in ["all", *years])
    cards = []
    for x in issues:
        new = f'<span class="jl-new">{t["new"]}</span>' if x is top else ""
        cards.append(
            f'<article class="jl-card" data-y="{x["y"]}" style="--jc:{x["col"]}">'
            f'<button type="button" class="jl-cv" data-jl-read="{x["n"]}"{"" if x["pdf"] else " disabled"} aria-label="{t["read_n"].format(n=x["n"])}">'
            f'<img src="{x["cover"]}" alt="{t["cover"].format(n=x["n"])}" width="376" height="532" loading="lazy">{new}</button>'
            f'<div class="jl-meta"><h3>№{x["n"]} <small>{t["issue"]}</small></h3>'
            f'<p>{e(x["when"])} · {t["pages"].format(p=x["pages"])}</p><div class="jl-btns">{buttons(x)}</div></div></article>')
    archive = (f'<section class="jl-sec" aria-labelledby="jl-arch-h"><div class="jl-head"><div><h2 id="jl-arch-h">{t["arch_h"]}</h2><p>{t["arch_p"]}</p></div>'
               f'<div class="jl-chips" role="group" aria-label="{t["arch_h"]}">{chips}</div></div>'
               f'<div class="jl-grid">{"".join(cards)}</div></section>')

    def ini(nm):
        return "".join(w[0] for w in nm.split()[:2])
    team = (f'<section class="jl-sec" aria-labelledby="jl-team-h"><h2 id="jl-team-h">{t["team_h"]}</h2><ul class="jl-team">'
            + "".join(f'<li class="jl-r-{r}"><span class="jl-av" aria-hidden="true">{e(ini(nm))}</span><b>{e(nm)}</b><small>{t[r]}</small></li>' for nm, r in TEAM)
            + '</ul></section>')

    join = (f'<section class="jl-join" id="jl-join" aria-labelledby="jl-join-h"><div class="jl-join-tx"><span class="jl-kick">{BOLT}{t["join_kick"]}</span>'
            f'<h2 id="jl-join-h">{t["join_h"]}</h2><p>{t["join_p"]}</p>'
            f'<a class="btn p jl-big" href="{TELEGRAM}" target="_blank" rel="noopener">{t["tg"]} ↗</a></div><ol class="jl-steps">'
            + "".join(f'<li><span>{k}</span><b>{t[f"st{k}"]}</b><small>{t[f"st{k}p"]}</small></li>' for k in (1, 2, 3))
            + '</ol></section>')

    data = {"issues": [{k: x[k] for k in ("n", "when", "pdf")} for x in issues],
            "t": {k: t[k] for k in ("close", "newtab", "prev", "next", "pdf", "copied", "issue")}}
    reader = (f'<dialog class="jl-dlg" aria-labelledby="jl-dlg-h"><div class="jl-dlg-bar"><b id="jl-dlg-h"></b>'
              f'<button type="button" class="jl-ib" data-jl-step="1" aria-label="{t["prev"]}">‹</button>'
              f'<button type="button" class="jl-ib" data-jl-step="-1" aria-label="{t["next"]}">›</button>'
              f'<a class="jl-ib jl-dl" download aria-label="{t["pdf"]}">⤓</a><a class="jl-ib jl-nt" target="_blank" rel="noopener" aria-label="{t["newtab"]}">↗</a>'
              f'<button type="button" class="jl-ib jl-x" aria-label="{t["close"]}">✕</button></div><iframe title="PDF" loading="lazy"></iframe></dialog>')

    ld = {"@context": "https://schema.org", "@type": "Periodical", "name": "Jıldırım", "inLanguage": "kaa",
          "publisher": {"@type": "EducationalOrganization", "name": "Kegeyli rayonı qánigelestirilgen mektebi", "url": "https://kegeyliqm.uz/"},
          "hasPart": [{"@type": "PublicationIssue", "issueNumber": str(x["n"]), "datePublished": str(x["y"]), "numberOfPages": x["pages"]} for x in issues]}
    script = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>'
              '<script>window.JLD=' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + ';' + APP + '</script>')
    return f'<div class="jl">{hero}{stats}{archive}{team}{join}{reader}</div>{script}'


APP = r"""(function(){
var D=window.JLD,root=document.querySelector('.jl');if(!root)return;
var dlg=root.querySelector('.jl-dlg'),fr=dlg.querySelector('iframe'),cur=-1;
function idx(n){for(var k=0;k<D.issues.length;k++)if(D.issues[k].n==n)return k;return -1}
function show(k){var x=D.issues[k];if(!x||!x.pdf)return;cur=k;
 dlg.querySelector('#jl-dlg-h').textContent='Jıldırım · №'+x.n+' · '+x.when;
 fr.src=x.pdf+'#view=FitH';dlg.querySelector('.jl-dl').href=x.pdf;dlg.querySelector('.jl-nt').href=x.pdf;
 dlg.querySelectorAll('[data-jl-step]').forEach(function(b){var j=k+(+b.dataset.jlStep);b.disabled=!(D.issues[j]&&D.issues[j].pdf)});
 if(!dlg.open){try{dlg.showModal()}catch(e){location.href=x.pdf;return}}
 if(history.replaceState)history.replaceState(null,'','#n'+x.n)}
function close(){if(dlg.open)dlg.close()}
dlg.addEventListener('close',function(){fr.src='about:blank';cur=-1;if(history.replaceState)history.replaceState(null,'',location.pathname+location.search)});
root.addEventListener('click',function(ev){var b=ev.target.closest('[data-jl-read]');if(b){ev.preventDefault();show(idx(b.dataset.jlRead));return}
 var s=ev.target.closest('[data-jl-step]');if(s){show(cur+(+s.dataset.jlStep));return}
 if(ev.target.closest('.jl-x')||ev.target===dlg)close();
 var c=ev.target.closest('[data-jl-year]');if(c){var y=c.dataset.jlYear;
  root.querySelectorAll('[data-jl-year]').forEach(function(o){var on=o===c;o.classList.toggle('on',on);o.setAttribute('aria-pressed',on)});
  root.querySelectorAll('.jl-card').forEach(function(a){a.hidden=!(y==='all'||a.dataset.y===y)})}});
document.addEventListener('keydown',function(ev){if(!dlg.open)return;if(ev.key==='ArrowLeft')show(cur+1);if(ev.key==='ArrowRight')show(cur-1)});
var m=/^#n(\d+)$/.exec(location.hash);if(m)show(idx(+m[1]));
if('IntersectionObserver'in window&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
 var io=new IntersectionObserver(function(es){es.forEach(function(en){if(!en.isIntersecting)return;io.unobserve(en.target);
  var el=en.target,to=+el.dataset.jlCount,t0=performance.now();(function f(now){var p=Math.min(1,(now-t0)/900);el.textContent=Math.round(to*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(f)})(t0)})},{threshold:.6});
 root.querySelectorAll('[data-jl-count]').forEach(function(el){io.observe(el)});
 var cards=root.querySelectorAll('.jl-card');cards.forEach(function(c,k){c.style.setProperty('--d',(k*70)+'ms');c.classList.add('jl-in')});
 var io2=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('jl-on');io2.unobserve(en.target)}})},{threshold:.15});
 cards.forEach(function(c){io2.observe(c)})}
})();"""
