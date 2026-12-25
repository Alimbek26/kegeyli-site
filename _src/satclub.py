# Extra sections for the SAT club page (clubs/sat-club/): test at a glance, our scoreboard,
# where our students lose points, a score planner and free official practice.
# Everything is computed from achieve.SAT (our students' official score reports) and sat.py.
import html as _html, json
import achieve as A
import sat as S

L = lambda a, b, c, d: (a, b, c, d)
esc = _html.escape
RWC, MC = "#7c3aed", "#0b7a8f"

X = {
 "glance_h": L("Test bir qarasta", "The test at a glance", "Test bir qarashda", "Тест с первого взгляда"),
 "glance_p": L("Sanlı SAT kompyuterde, Bluebook programmasında tapsırıladı: eki bólim, hár birinde eki adaptiv modul.",
               "The digital SAT is taken on a computer in the Bluebook app: two sections, each with two adaptive modules.",
               "Raqamli SAT kompyuterda, Bluebook ilovasida topshiriladi: ikki bo‘lim, har birida ikkita adaptiv modul.",
               "Цифровой SAT сдаётся на компьютере в приложении Bluebook: два раздела, в каждом по два адаптивных модуля."),
 "rw": L("Oqıw hám jazıw", "Reading & Writing", "O‘qish va yozish", "Чтение и письмо"), "m": L("Matematika", "Math", "Matematika", "Математика"),
 "mods": L("2 modul · {q} soraw · {t} min", "2 modules · {q} questions · {t} min", "2 modul · {q} savol · {t} daq.", "2 модуля · {q} вопр. · {t} мин"),
 "brk": L("10 min tanaffus", "10-min break", "10 daq. tanaffus", "перерыв 10 мин"),
 "guide": L("Tolıq SAT qollanbası", "Full SAT guide", "To‘liq SAT qo‘llanmasi", "Полный гид по SAT"),
 "board_h": L("Oqıwshılarımızdıń SAT nátiyjeleri", "Our students’ SAT scores", "O‘quvchilarimizning SAT natijalari", "Результаты SAT наших учеников"),
 "board_p": L("Rásmiy College Board esabatlarınan. Qatardı basıń — bólimler boyınsha nátiyjeni kóresiz.",
              "From official College Board score reports. Tap a row to see the result by skill area.",
              "Rasmiy College Board hisobotlaridan. Qatorni bosing — bo‘limlar bo‘yicha natijani ko‘rasiz.",
              "Из официальных отчётов College Board. Нажмите на строку — увидите результат по областям."),
 "avg_m": L("ortasha Matematika", "average Math", "o‘rtacha Matematika", "средний балл Math"),
 "avg_rw": L("ortasha Oqıw hám jazıw", "average Reading & Writing", "o‘rtacha O‘qish va yozish", "средний балл R&W"),
 "best": L("eń joqarı nátiyje", "highest score", "eng yuqori natija", "лучший результат"),
 "n1300": L("oqıwshı 1300+", "students at 1300+", "o‘quvchi 1300+", "учеников с 1300+"),
 "focus_h": L("Klub neden baslaydı", "Where the club focuses", "To‘garak nimadan boshlaydi", "На чём сосредоточен клуб"),
 "focus_p": L("Oqıwshılarımızdıń 8 bilim tarawı boyınsha ortasha dárejesi (College Board esabatı 1–7 shkalası). Eń tómen tarawlar — klubtıń birinshi wazıypası.",
              "Our students’ average level in the 8 skill areas (College Board’s 1–7 scale). The lowest areas are the club’s first priority.",
              "O‘quvchilarimizning 8 ta ko‘nikma sohasi bo‘yicha o‘rtacha darajasi (College Board 1–7 shkalasi). Eng past sohalar — to‘garakning birinchi vazifasi.",
              "Средний уровень наших учеников в 8 областях (шкала College Board 1–7). Самые слабые области — первая задача клуба."),
 "prio": L("Ústinlik", "Priority", "Ustuvor", "Приоритет"),
 "insight": L("Matematika — kúshli tárepimiz: ortasha {m}. Oqıw hám jazıw ortasha {rw} — sol sebepli klub sabaqlarınıń úlken bólegi usı bólimge arnalǵan.",
              "Math is our strength, averaging {m}. Reading & Writing averages {rw}, so most club time goes to that section.",
              "Matematika — kuchli tomonimiz: o‘rtacha {m}. O‘qish va yozish o‘rtacha {rw} — shuning uchun mashg‘ulotlarning katta qismi shu bo‘limga bag‘ishlangan.",
              "Математика — наша сильная сторона: в среднем {m}. Чтение и письмо в среднем {rw}, поэтому бо́льшая часть занятий посвящена этому разделу."),
 "plan_h": L("Ball rejelestiriwshi", "Score planner", "Ball rejalashtiruvchi", "Планировщик баллов"),
 "plan_p": L("Házirgi (sınaq test) ballıńızdı hám maqsetińizdi tańlań.", "Set your current practice-test score and your goal.", "Hozirgi (sinov test) ballingiz va maqsadingizni tanlang.", "Укажите текущий балл пробного теста и цель."),
 "cur": L("Házirgi ballım", "My current score", "Hozirgi ballim", "Мой текущий балл"),
 "goal": L("Maqsetim", "My goal", "Maqsadim", "Моя цель"),
 "gap": L("Maqsetke shekem: +{n} ball", "To reach your goal: +{n} points", "Maqsadgacha: +{n} ball", "До цели: +{n} баллов"),
 "done": L("Maqsetke jettińiz! Jańa maqset qoyıń.", "You have reached your goal. Time for a new one!", "Maqsadga yetdingiz! Yangi maqsad qo‘ying.", "Цель достигнута — поставьте новую!"),
 "rank": L("Bul ball menen mektep reytingimizde {k}-orındı iyeleysiz ({n} oqıwshıdan).", "With this score you would be #{k} on our school board (of {n}).",
           "Bu ball bilan maktab reytingimizda {k}-o‘rinni egallaysiz ({n} o‘quvchidan).", "С таким баллом вы были бы №{k} в рейтинге школы (из {n})."),
 "rank1": L("Bul ball menen mektep rekordın jańalaysız!", "This score would set a new school record!", "Bu ball bilan maktab rekordini yangilaysiz!", "Это был бы новый рекорд школы!"),
 "sess": L("{d} SAT-qa shekem {n} klub sabaǵı ({h} saat) qaldı.", "{n} club sessions ({h} hours) are left before the {d} SAT.", "{d} SATgacha {n} ta mashg‘ulot ({h} soat) qoldi.", "До SAT {d} осталось {n} занятий клуба ({h} ч)."),
 "ranges": L("Ullı universitetlerdegi ortasha 50% studentlerdiń ballı", "Middle 50% of admitted students’ scores", "Nufuzli universitetlarda qabul qilinganlarning o‘rta 50% bali", "Средние 50% баллов принятых студентов"),
 "you": L("Siz", "You", "Siz", "Вы"), "target": L("Maqset", "Goal", "Maqsad", "Цель"),
 "prac_h": L("Biypul rásmiy tayarlıq", "Free official practice", "Bepul rasmiy tayyorgarlik", "Бесплатная официальная подготовка"),
 "prac_p": L("Úyde de shuǵıllanıń — bulardıń hámmesi biypul hám College Board tárepinen.", "Keep practising at home: all of these are free and from College Board or its partners.",
             "Uyda ham shug‘ullaning — bularning hammasi bepul va College Board tomonidan.", "Занимайтесь и дома: всё это бесплатно, от College Board и партнёров."),
}
RES = [
 ("https://satsuite.collegeboard.org/practice/practice-tests/bluebook", "Bluebook",
  L("Tolıq sınaq testler", "Full practice tests", "To‘liq sinov testlari", "Полные пробные тесты"),
  L("Haqıyqıy imtixan programmasında adaptiv sınaq testler, ball menen.", "Adaptive, scored practice tests in the real exam app.", "Haqiqiy imtihon ilovasida adaptiv, ballangan sinov testlari.", "Адаптивные пробные тесты с баллом в настоящем приложении экзамена."),
  '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>'),
 ("https://www.khanacademy.org/test-prep/digital-sat", "Khan Academy",
  L("Rásmiy SAT tayarlıǵı", "Official SAT Prep", "Rasmiy SAT tayyorgarligi", "Официальная подготовка к SAT"),
  L("Sabaqlar, videolar hám túsindirmeli mıńlaǵan sorawlar.", "Lessons, videos and thousands of questions with explanations.", "Darslar, videolar va izohli minglab savollar.", "Уроки, видео и тысячи вопросов с объяснениями."),
  '<path d="M12 3l8 4.500v9L12 21l-8-4.500v-9z"/><path d="M12 12l8-4.500M12 12v9M12 12L4 7.500"/>'),
 ("https://satsuite.collegeboard.org/practice", "My Practice",
  L("Student Question Bank", "Student Question Bank", "Student Question Bank", "Student Question Bank"),
  L("Sınaq test nátiyjeńizge qarap tańlanǵan rásmiy sorawlar.", "Official questions picked from your practice-test results.", "Sinov test natijangizga qarab tanlangan rasmiy savollar.", "Официальные вопросы, подобранные по результатам пробного теста."),
  '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4M8 11h6M11 8v6"/>'),
 ("https://qotd.collegeboard.org", "Question of the Day",
  L("Kúnniń sorawı", "One question a day", "Kunning savoli", "Вопрос дня"),
  L("Kúnine 1 minut — ádet payda etiw ushın.", "One minute a day to build the habit.", "Kuniga 1 daqiqa — odat hosil qilish uchun.", "Минута в день, чтобы выработать привычку."),
  '<circle cx="12" cy="12" r="9"/><path d="M9.500 9.500a2.500 2.500 0 1 1 3.500 2.300c-.6.300-1 .9-1 1.600V14M12 17.500v.01"/>'),
 ("https://schoolhouse.world/sat-bootcamp", "Schoolhouse.world",
  L("Biypul onlayn toparlar", "Free online tutoring", "Bepul onlayn guruhlar", "Бесплатные онлайн-группы"),
  L("Rásmiy SAT tutorlıǵı — Zoom arqalı kishi toparlarda.", "Official SAT tutoring in small Zoom groups.", "Rasmiy SAT tutorligi — Zoom orqali kichik guruhlarda.", "Официальные занятия SAT в небольших группах в Zoom."),
  '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.500"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500M15 15c2.500 0 5 1.500 6 5"/>'),
]


def _svg(p, s=22):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'


def badge(size=88):
    """Our own SAT badge (not the College Board logo): school teal, plain lettering."""
    return (f'<span class="satb" style="width:{size}px;height:{size}px" aria-hidden="true"><b>SAT</b><small>400–1600</small></span>')


def stats():
    xs = A.SAT
    n = len(xs); ds = [x for x in xs if "m" in x]   # a result newer than our own list has only the total
    return dict(n=n, m=round(sum(x["m"] for x in ds) / len(ds)), rw=round(sum(x["rw"] for x in ds) / len(ds)), best=max(x["total"] for x in xs),
                n1300=sum(1 for x in xs if x["total"] >= 1300))


def sections(i, href, months, days, mtime, mend):
    st = stats(); xs = sorted(A.SAT, key=lambda x: -x["total"])
    # 1. at a glance
    tiles = "".join(f'<div class="sgt"><b>{t[i][0]}</b><span>{t[i][1]}</span></div>' for t in S.UI["tiles"])
    glance = (f'<section class="clsec sgsec" id="glance" style="--c:{MC}"><div class="sghero">{badge(96)}<div><h2>{X["glance_h"][i]}</h2><p>{X["glance_p"][i]}</p></div></div>'
              f'<div class="sgts">{tiles}</div>'
              f'<div class="sgflow"><div class="sgsec2" style="--s:{RWC}"><b>{X["rw"][i]}</b><span>{X["mods"][i].format(q=54, t=64)}</span><em>200–800</em></div>'
              f'<span class="sgbrk">{X["brk"][i]}</span>'
              f'<div class="sgsec2" style="--s:{MC}"><b>{X["m"][i]}</b><span>{X["mods"][i].format(q=44, t=70)}</span><em>200–800</em></div></div>'
              f'<p class="btns"><a class="btn s" href="{href(S_SUB)}">{X["guide"][i]} →</a></p></section>')
    # 2. scoreboard
    kp = [(st["best"], X["best"][i], "#d4a017"), (st["m"], X["avg_m"][i], MC), (st["rw"], X["avg_rw"][i], RWC), (st["n1300"], X["n1300"][i], "#2f8f5b")]
    kph = '<div class="sbk">' + "".join(f'<div style="--a:{c}"><b>{v}</b><span>{l}</span></div>' for v, l, c in kp) + '</div>'
    rows = ""
    for r, x in enumerate(xs):
        if "m" not in x:
            rows += (f'<li class="sbr"><div class="sbone"><span class="sbn"><em>{r + 1}</em><b>{esc(x["name"])}</b><small>{months[int(x["date"][5:7]) - 1]} {x["date"][:4]}</small></span>'
                     f'<span class="sbbar"><i style="--w:{x["total"] / 16:.2f}%;background:#5b6472">{x["total"]}</i></span><b class="sbt">{x["total"]}</b></div></li>')
            continue
        dl = [f'<li><span>{A.DOMS[k][i]}</span><i>' + "".join(f'<u class="{"on" if s < x["dom"][k] else ""}"></u>' for s in range(7)) + '</i></li>' for k in range(8)]
        y, mo = x["date"][:4], int(x["date"][5:7])
        rows += (f'<li class="sbr"><button type="button" aria-expanded="false"><span class="sbn"><em>{r + 1}</em><b>{esc(x["name"])}</b><small>{months[mo - 1]} {y}</small></span>'
                 f'<span class="sbbar"><i style="--w:{x["rw"] / 16:.2f}%;background:{RWC}" title="{X["rw"][i]}: {x["rw"]}">{x["rw"]}</i><i style="--w:{x["m"] / 16:.2f}%;background:{MC}" title="{X["m"][i]}: {x["m"]}">{x["m"]}</i></span>'
                 f'<b class="sbt">{x["total"]}</b></button>'
                 f'<div class="sbd" hidden><div><h4 style="color:{RWC}">{X["rw"][i]} <em>{x["rw"]}</em></h4><ul>{"".join(dl[:4])}</ul></div>'
                 f'<div><h4 style="color:{MC}">{X["m"][i]} <em>{x["m"]}</em></h4><ul>{"".join(dl[4:])}</ul></div></div></li>')
    leg = f'<div class="sbleg"><span style="--a:{RWC}">{X["rw"][i]}</span><span style="--a:{MC}">{X["m"][i]}</span><span class="sbsc">0 · 400 · 800 · 1200 · 1600</span></div>'
    board = (f'<section class="clsec" id="board" style="--c:{MC}"><h2>{X["board_h"][i]}</h2><p>{X["board_p"][i]}</p>{kph}{leg}<ol class="sbl">{rows}</ol>'
             f'<p class="btns"><a class="btn s" href="{href("achievements/sat/")}">{("Barlıq SAT nátiyjeleri", "All SAT results", "Barcha SAT natijalari", "Все результаты SAT")[i]} →</a></p></section>')
    # 3. focus areas
    ds = [x for x in xs if "dom" in x]; avg = [sum(x["dom"][k] for x in ds) / len(ds) for k in range(8)]
    low = sorted(range(8), key=lambda k: avg[k])[:2]
    bl = [f'<li class="{"lo" if k in low else ""}" style="--a:{RWC if k < 4 else MC};--w:{avg[k] / 7 * 100:.1f}%"><span>{A.DOMS[k][i]}</span><i><u></u></i><b>{avg[k]:.1f}</b>'
          + (f'<em>{X["prio"][i]}</em>' if k in low else '') + '</li>' for k in range(8)]
    focus = (f'<section class="clsec" id="focus" style="--c:{MC}"><h2>{X["focus_h"][i]}</h2><p>{X["focus_p"][i]}</p>'
             f'<div class="sfg"><div><h4 style="color:{RWC}">{X["rw"][i]}</h4><ul class="sfl">{"".join(bl[:4])}</ul></div>'
             f'<div><h4 style="color:{MC}">{X["m"][i]}</h4><ul class="sfl">{"".join(bl[4:])}</ul></div></div>'
             f'<p class="sfin">{X["insight"][i].format(m=st["m"], rw=st["rw"])}</p></section>')
    # 4. planner
    data = json.dumps({"s": sorted((x["total"] for x in xs), reverse=True), "r": S.RANGE, "t": [[d[0], d[2]] for d in S.DATES], "m": months, "d": days, "h": _h(mtime, mend),
                       "lab": {k: X[k][i] for k in ("gap", "done", "rank", "rank1", "sess")}}, ensure_ascii=False)
    uni = "".join(f'<li style="--l:{(a - 400) / 12:.2f}%;--w:{(b - a) / 12:.2f}%"><span>{n}</span></li>' for n, a, b in S.RANGE)
    plan = (f'<section class="clsec" id="planner" style="--c:{MC}"><h2>{X["plan_h"][i]}</h2><p>{X["plan_p"][i]}</p><div class="spl">'
            f'<div class="splin"><label>{X["cur"][i]} <output id="spc">1000</output><input type="range" id="spcur" min="400" max="1600" step="10" value="1000"></label>'
            f'<label>{X["goal"][i]} <output id="spg">1300</output><input type="range" id="spgoal" min="400" max="1600" step="10" value="1300"></label></div>'
            f'<div class="spscale"><div class="spaxis"><span>400</span><span>800</span><span>1200</span><span>1600</span></div><div class="sptrack"><i id="spfill"></i>'
            f'<b class="spm you" id="spmy"><em>{X["you"][i]}</em></b><b class="spm tg" id="spmt"><em>{X["target"][i]}</em></b></div>'
            f'<small>{X["ranges"][i]}</small><ul class="spuni">{uni}</ul></div>'
            f'<div class="spout"><p class="spgap" id="spgap"></p><p id="sprank"></p><p id="spsess"></p></div></div></section>'
            f'<script>var SP={data};' + PLAN_JS + '</script>')
    # 5. practice
    cards = "".join(f'<a class="srs" href="{u}" target="_blank" rel="noopener"><span class="srsi">{_svg(ic, 24)}</span><span><small>{n}</small><b>{t[i]}</b><em>{d[i]}</em></span><i>↗</i></a>'
                    for u, n, t, d, ic in RES)
    prac = f'<section class="clsec" id="practice" style="--c:{MC}"><h2>{X["prac_h"][i]}</h2><p>{X["prac_p"][i]}</p><div class="srsg">{cards}</div></section>'
    return glance, board, focus, plan, prac


S_SUB = "abroad/sat/"


def _h(a, b):
    f = lambda t: int(t[:2]) * 60 + int(t[3:])
    return (f(b) - f(a)) / 60


PLAN_JS = r"""(function(){var D=SP,c=document.getElementById('spcur'),g=document.getElementById('spgoal'),P=function(v){return ((v-400)/12)+'%'},$=function(i){return document.getElementById(i)};
var n=new Date();n.setHours(0,0,0,0);var nx=null,Q=function(t){var p=t.split('-');return new Date(+p[0],p[1]-1,+p[2])};D.t.forEach(function(t){if(!nx&&Q(t[1])>=n)nx=Q(t[0])});
var ses=0;if(nx){for(var x=new Date(n);x<nx;x.setDate(x.getDate()+1)){if(D.d.indexOf(x.getDay()||7)>-1)ses++}}
function u(){var a=+c.value,b=+g.value;$('spc').textContent=a;$('spg').textContent=b;$('spmy').style.left=P(a);$('spmt').style.left=P(b);
var f=$('spfill');f.style.left=P(Math.min(a,b));f.style.width=(Math.abs(b-a)/12)+'%';f.className=b>a?'':'ok';
$('spgap').textContent=b>a?D.lab.gap.replace('{n}',b-a):D.lab.done;$('spgap').className='spgap'+(b>a?'':' ok');
var k=1;D.s.forEach(function(s){if(s>b)k++});$('sprank').textContent=b>D.s[0]?D.lab.rank1:D.lab.rank.replace('{k}',k).replace('{n}',D.s.length+1);
$('spsess').textContent=nx?D.lab.sess.replace('{d}',nx.getDate()+' '+D.m[nx.getMonth()]).replace('{n}',ses).replace('{h}',ses*D.h):'';
document.querySelectorAll('.spuni li').forEach(function(l,i){var r=D.r[i];l.classList.toggle('in',b>=r[1])})}
c.addEventListener('input',u);g.addEventListener('input',u);u();
document.querySelectorAll('.sbr>button').forEach(function(bt){bt.addEventListener('click',function(){var o=bt.getAttribute('aria-expanded')==='true';bt.setAttribute('aria-expanded',!o);bt.nextElementSibling.hidden=o})})})();"""


CSS = """
.satb{flex:none;display:inline-flex;flex-direction:column;align-items:center;justify-content:center;border-radius:24px;background:linear-gradient(145deg,#0b7a8f,#0a4f63);color:#fff;box-shadow:0 12px 26px rgba(11,122,143,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.satb b{font:900 30px/1 Inter,sans-serif;letter-spacing:1.5px}.satb small{font:700 10.5px Inter,sans-serif;opacity:.8;margin-top:5px;letter-spacing:.5px}
.clhead .satb{border-radius:18px}.clhead .satb b{font-size:20px}.clhead .satb small{font-size:8px;margin-top:3px}
.sghero{display:flex;gap:20px;align-items:center;margin-bottom:16px}.sghero h2{margin:0 0 4px}.sghero p{margin:0;color:var(--soft)}
.sgts{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.sgt{padding:14px;border-radius:14px;background:color-mix(in srgb,var(--c) 8%,var(--card));border:1px solid color-mix(in srgb,var(--c) 20%,var(--line))}
.sgt b{display:block;font-size:22px;color:var(--c)}.sgt span{font-size:13px;color:var(--soft)}
.sgflow{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:center;margin:14px 0 4px}
.sgsec2{padding:14px 16px;border-radius:14px;border:2px solid var(--s);background:color-mix(in srgb,var(--s) 6%,var(--card));display:flex;flex-direction:column;gap:2px}
.sgsec2 b{color:var(--s);font-size:17px}.sgsec2 span{font-size:13.5px}.sgsec2 em{font-style:normal;font-size:12px;color:var(--soft)}
.sgbrk{font-size:12px;font-weight:700;color:var(--soft);padding:6px 10px;border-radius:999px;border:1px dashed var(--line);white-space:nowrap}
.sbk{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0}
.sbk div{border-radius:14px;padding:12px 14px;background:var(--card);border:1px solid var(--line);border-top:4px solid var(--a)}.sbk b{display:block;font-size:26px;color:var(--a)}.sbk span{font-size:13px;color:var(--soft)}
.sbleg{display:flex;gap:14px;align-items:center;flex-wrap:wrap;font-size:13px;margin:6px 0}.sbleg span[style]::before{content:"";display:inline-block;width:12px;height:12px;border-radius:3px;background:var(--a);margin-right:6px;vertical-align:-1px}
.sbsc{margin-left:auto;color:var(--soft);font-size:12px}
.sbl{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.sbr>button,.sbone{width:100%;display:grid;grid-template-columns:minmax(150px,28%) 1fr 56px;gap:12px;align-items:center;padding:10px 12px;border-radius:14px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:inherit;text-align:left;cursor:pointer}
.sbr>button:hover,.sbr>button[aria-expanded=true]{border-color:var(--c)}
.sbn{display:grid;grid-template-columns:26px 1fr;column-gap:8px;align-items:center}.sbn em{grid-row:1/3;font-style:normal;font-weight:800;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--c) 12%,transparent);color:var(--c);font-size:13px}
.sbl li:first-child .sbn em{background:#d4a017;color:#fff}.sbn b{font-size:14.5px}.sbn small{color:var(--soft);font-size:12px}
.sbbar{display:flex;height:26px;border-radius:8px;overflow:hidden;background:color-mix(in srgb,var(--ink) 5%,transparent)}
.sbbar i{width:var(--w);color:#fff;font:700 11.5px Inter,sans-serif;font-style:normal;display:flex;align-items:center;justify-content:center;animation:sbIn .9s cubic-bezier(.2,.8,.2,1)}
@keyframes sbIn{from{width:0}}
.sbt{font-size:20px;text-align:right}
.sbd[hidden]{display:none}.sbd{display:grid;grid-template-columns:1fr 1fr;gap:18px;padding:12px 14px 4px}.sbd h4{margin:0 0 8px;font-size:14px}.sbd h4 em{font-style:normal;color:var(--ink)}
.sbd ul{list-style:none;padding:0;margin:0;display:grid;gap:6px}.sbd li{display:grid;grid-template-columns:1fr 112px;gap:8px;align-items:center;font-size:13px}
.sbd li i{display:grid;grid-template-columns:repeat(7,1fr);gap:2px}.sbd li u{height:10px;border-radius:2px;background:color-mix(in srgb,var(--ink) 10%,transparent);text-decoration:none}.sbd li u.on{background:var(--c)}
.sbd>div:first-child u.on{background:#7c3aed}
.sfg{display:grid;grid-template-columns:1fr 1fr;gap:20px}.sfg h4{margin:0 0 8px}
.sfl{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.sfl li{display:grid;grid-template-columns:1fr 110px 30px;gap:10px;align-items:center;font-size:13.5px;position:relative;padding:6px 8px;border-radius:10px}
.sfl li i{height:10px;border-radius:5px;background:color-mix(in srgb,var(--ink) 8%,transparent);overflow:hidden}.sfl li u{display:block;height:100%;width:var(--w);background:var(--a);border-radius:5px}
.sfl li.lo{background:color-mix(in srgb,#dc2626 7%,transparent)}.sfl li em{position:absolute;right:8px;top:-9px;font-style:normal;font-size:10.5px;font-weight:800;background:#dc2626;color:#fff;border-radius:999px;padding:1px 7px}
.sfin{margin-top:14px;padding:12px 14px;border-radius:12px;background:color-mix(in srgb,var(--c) 8%,transparent);font-weight:600}
.spl{display:grid;gap:16px;padding:18px;border-radius:18px;background:var(--card);border:1px solid var(--line)}
.splin{display:grid;grid-template-columns:1fr 1fr;gap:18px}.splin label{display:flex;flex-direction:column;gap:6px;font-weight:600;font-size:14px}
.splin output{font-size:28px;font-weight:800;color:var(--c)}.splin label:last-child output{color:#d4a017}.splin input{width:100%;accent-color:var(--c)}.splin label:last-child input{accent-color:#d4a017}
.spaxis{display:flex;justify-content:space-between;font-size:11.5px;color:var(--soft)}
.sptrack{position:relative;height:14px;border-radius:7px;background:color-mix(in srgb,var(--ink) 7%,transparent);margin:6px 0 26px}
.sptrack i{position:absolute;top:0;bottom:0;border-radius:7px;background:repeating-linear-gradient(45deg,#d4a017,#d4a017 6px,#e9c35a 6px,#e9c35a 12px)}.sptrack i.ok{background:#16a34a}
.spm{position:absolute;top:-5px;width:24px;height:24px;margin-left:-12px;border-radius:50%;border:3px solid var(--card);box-shadow:0 2px 6px rgba(0,0,0,.25);transition:left .15s}
.spm.you{background:var(--c)}.spm.tg{background:#d4a017}.spm em{position:absolute;top:24px;left:50%;transform:translateX(-50%);font:700 11px Inter,sans-serif;font-style:normal;white-space:nowrap}
.spl small{font-size:12px;color:var(--soft)}
.spuni{list-style:none;margin:6px 0 0;padding:0;position:relative;display:grid;gap:4px}
.spuni li{position:relative;height:20px}.spuni li::before{content:"";position:absolute;left:var(--l);width:var(--w);top:4px;height:12px;border-radius:6px;background:color-mix(in srgb,#7c3aed 30%,transparent)}
.spuni li.in::before{background:#16a34a}.spuni span{position:absolute;right:calc(100% - var(--l) + 8px);font-size:12px;top:1px;white-space:nowrap}
.spout p{margin:4px 0}.spgap{font-size:18px;font-weight:800;color:#b45309}.spgap.ok{color:#15803d}
.srsg{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.srs{display:flex;gap:12px;align-items:flex-start;padding:14px;border-radius:16px;border:1px solid var(--line);background:var(--card);text-decoration:none;color:var(--ink);transition:border-color .2s,transform .2s}
.srs:hover{border-color:var(--c);transform:translateY(-2px)}.srsi{flex:none;width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:color-mix(in srgb,var(--c) 12%,transparent);color:var(--c)}
.srs span:nth-child(2){display:flex;flex-direction:column;gap:2px;flex:1}.srs small{font-size:12px;font-weight:700;color:var(--c);text-transform:uppercase;letter-spacing:.4px}.srs b{font-size:15.5px}.srs em{font-style:normal;font-size:13px;color:var(--soft)}.srs i{font-style:normal;color:var(--soft)}
@media (max-width:760px){.sgts,.sbk{grid-template-columns:repeat(2,1fr)}.sgflow{grid-template-columns:1fr}.sgbrk{justify-self:center}
.sbr>button,.sbone{grid-template-columns:1fr 48px;row-gap:8px}.sbbar{grid-column:1/-1;grid-row:2}.sbd,.sfg,.splin{grid-template-columns:1fr}.sghero{align-items:flex-start}
.sfl li{grid-template-columns:1fr 80px 28px}}
"""
