# Games hub (games/): school learning games. Each live game has its own page under games/<slug>/.
import json as _j

SUB = "games/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Oyınlar", "Games", "O‘yinlar", "Игры")
DESC = L("Mektep oqıwshıları ushın bilim oyınları: matematika sprinti hám basqalar. Oyna, úyren, klasıń ushın ball jıyna!",
         "Learning games for our students: the Maths sprint and more. Play, learn and score points for your class!",
         "O‘quvchilar uchun bilim o‘yinlari: matematika sprinti va boshqalar. O‘yna, o‘rgan, sinfing uchun ball to‘pla!",
         "Обучающие игры для учеников: математический спринт и другие. Играй, учись и набирай очки для своего класса!")

T = {
 "kick": L("Oyna hám úyren", "Play & learn", "O‘yna va o‘rgan", "Играй и учись"),
 "h": L("Mektep oyınları", "School games", "Maktab o‘yinlari", "Школьные игры"),
 "p": L("Qısqa, qızıqlı hám paydalı oyınlar — telefonda da, kompyuterde de. Kópshilik oyınlarda reyting bar.",
        "Short, fun and useful games — on a phone or a computer. Most games have a leaderboard.",
        "Qisqa, qiziqarli va foydali o‘yinlar — telefonda ham, kompyuterda ham. Ko‘pchilik o‘yinlarda reyting bor.",
        "Короткие, интересные и полезные игры — на телефоне и компьютере. В большинстве игр есть рейтинг."),
 "play": L("Oynaw", "Play", "O‘ynash", "Играть"),
 "soon": L("Tez arada", "Coming soon", "Tez orada", "Скоро"),
 "live": L("Jańa", "New", "Yangi", "Новое"),
 "lead": L("Usı hápte aldıńǵılar", "This week’s leaders", "Shu hafta yetakchilar", "Лидеры недели"),
 "nobody": L("Ele heshkim joq — birinshi bol!", "Nobody yet — be the first!", "Hali hech kim yo‘q — birinchi bo‘l!", "Пока никого — будь первым!"),
 "lv": L("{l}-dáreje", "Level {l}", "{l}-daraja", "Уровень {l}"),
 "idea_h": L("Oyın ideyań bar ma?", "Have an idea for a game?", "O‘yin g‘oyang bormi?", "Есть идея для игры?"),
 "idea_p": L("Qanday oyın kerek ekenin muǵalliminńe yamasa mektep maslahatshısına ayt — eń jaqsı ideyalar usı betke qosıladı.",
             "Tell your teacher or the school counselor what game you would like — the best ideas will be added to this page.",
             "Qanday o‘yin kerakligini o‘qituvchingga yoki maktab maslahatchisiga ayt — eng yaxshi g‘oyalar shu sahifaga qo‘shiladi.",
             "Расскажи учителю или школьному консультанту, какую игру ты хочешь, — лучшие идеи появятся на этой странице."),
}

# (slug, icon, colour, name, short description, sub-page or None if coming soon)
GAMES = [
 ("sprint", "⚡", "#4338ca", L("Matematika sprinti", "Maths sprint", "Matematika sprinti", "Математический спринт"),
  L("60 sekundta neshe mısal sheshe alasań? 3 dáreje, qátelerdi tallaw, klasslar jarısı.",
    "How many problems can you solve in 60 seconds? 3 levels, mistake review and a class battle.",
    "60 soniyada nechta misol yecha olasan? 3 daraja, xatolar tahlili, sinflar bellashuvi.",
    "Сколько примеров решишь за 60 секунд? 3 уровня, разбор ошибок и битва классов."), "games/sprint/"),
 ("chess", "♟️", "#0b5f78", L("Shaxmat", "Chess", "Shaxmat", "Шахматы"),
  L("Kompyuter hám klaslaslarıń menen oyna, kún máselesin shesh, turnirlerge qatnas hám sabaqlar arqalı úyren.",
    "Play the computer and schoolmates, solve the daily puzzle, join tournaments and learn with lessons.",
    "Kompyuter va sinfdoshlaring bilan o‘yna, kun masalasini yech, turnirlarda qatnash va darslar orqali o‘rgan.",
    "Играй с компьютером и одноклассниками, решай задачу дня, участвуй в турнирах и учись по урокам."), "games/chess/"),
 ("words", "🔤", "#0b5f78", L("Inglis sózleri sprinti", "English word sprint", "Ingliz so‘zlari sprinti", "Спринт английских слов"),
  L("IELTS hám SAT sózleri: sózdiń mánisin tez tap. Sózlik baylıǵıńdı oyın arqalı ósir.",
    "IELTS and SAT words: pick the right meaning fast. Grow your vocabulary while you play.",
    "IELTS va SAT so‘zlari: so‘z ma’nosini tez top. Lug‘at boyligingni o‘yin orqali oshir.",
    "Слова IELTS и SAT: быстро выбери правильное значение. Расширяй словарный запас играя."), "games/words/"),
 ("soz", "🟩", "#15803d", L("Kúnlik sóz", "Word of the day", "Kunlik so‘z", "Слово дня"),
  L("Qaraqalpaqsha 5 háripli sózdi 6 urınıwda tap. Hár kúni jańa sóz — nátiyjeńdi doslarıńa jiber.",
    "Guess the 5-letter Karakalpak word in 6 tries. A new word every day — share your result with friends.",
    "Qoraqalpoqcha 5 harfli so‘zni 6 urinishda top. Har kuni yangi so‘z — natijangni do‘stlaringga yubor.",
    "Угадай каракалпакское слово из 5 букв за 6 попыток. Каждый день новое слово — делись результатом."), "games/soz/"),
 ("flags", "🌍", "#b45309", L("Bayraqlar hám paytaxtlar", "Flags & capitals", "Bayroqlar va poytaxtlar", "Флаги и столицы"),
  L("Dúnya mámleketleriniń bayraǵı hám paytaxtın tap — shet elde oqıwdı arzıw etkenler ushın.",
    "Name the flags and capitals of the world — perfect for anyone dreaming of studying abroad.",
    "Dunyo davlatlarining bayrog‘i va poytaxtini top — chet elda o‘qishni orzu qilganlar uchun.",
    "Угадай флаги и столицы стран мира — для тех, кто мечтает учиться за рубежом."), "games/flags/"),
 ("elements", "⚗️", "#be123c", L("Ximiyalıq elementler", "Periodic table quiz", "Kimyoviy elementlar", "Таблица Менделеева"),
  L("Element belgisi, atı hám nomeri — Mendeleev kestesin oyın arqalı yadla.",
    "Symbols, names and numbers — learn the periodic table by playing.",
    "Element belgisi, nomi va raqami — Mendeleyev jadvalini o‘yin orqali yodla.",
    "Символы, названия и номера — выучи таблицу Менделеева играя."), "games/elements/"),
 ("bio", "🧬", "#0f766e", L("Biologiya: kletka hám dene", "Biology: cells & body", "Biologiya: hujayra va tana", "Биология: клетка и тело"),
  L("Kletka bólimlerin hám adam organların súwrette tawıp bas. Úyreniw rejimi de bar.",
    "Tap the parts of a cell and the organs of the body on a diagram. With an explore mode to learn first.",
    "Hujayra qismlari va inson a’zolarini rasmda topib bos. O‘rganish rejimi ham bor.",
    "Находи части клетки и органы человека на рисунке. Есть режим изучения."), "games/bio/"),
 ("space", "🪐", "#4338ca", L("Kosmos viktorinası", "Space quiz", "Kosmos viktorinasi", "Космическая викторина"),
  L("Planetalar, juldızlar, Ay hám kosmos tariyxı: 3 rejim, súwretli sorawlar hám planetalar atlası.",
    "Planets, stars, the Moon and space history: 3 modes, picture questions and a planet explorer.",
    "Sayyoralar, yulduzlar, Oy va kosmos tarixi: 3 rejim, rasmli savollar va sayyoralar atlasi.",
    "Планеты, звёзды, Луна и история космоса: 3 режима, вопросы с картинками и атлас планет."), "games/space/"),
]


def body(i, href, sb):
    t = {k: v[i] for k, v in T.items()}
    cards = []
    for slug, ic, col, nm, ds, sub in GAMES:
        tag = f'<span class="gmtag live">{t["live"]}</span>' if sub else f'<span class="gmtag">{t["soon"]}</span>'
        inner = (f'<div class="gmic" style="--c:{col}">{ic}</div><div class="gmtx">{tag}<h3>{nm[i]}</h3><p>{ds[i]}</p>'
                 + (f'<span class="btn p gmbtn">▶ {t["play"]}</span>' if sub else "")
                 + (f'<div class="gmlead" id="gmLead"><b>🏆 {t["lead"]}</b><div class="gmll">…</div></div>' if slug == "sprint" else "") + "</div>")
        cards.append(f'<a class="gmcard on{" big" if slug == "sprint" else ""}" href="{href(sub)}" style="--c:{col}">{inner}</a>' if sub
                     else f'<div class="gmcard off" style="--c:{col}" aria-disabled="true">{inner}</div>')
    head = f'<div class="gmhero"><span class="gmkick">🎮 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    idea = f'<section class="gmidea"><span>💡</span><div><h2>{t["idea_h"]}</h2><p>{t["idea_p"]}</p></div></section>'
    js = ("<script>(function(){"
          f"var U={_j.dumps(sb[0])}+'/rest/v1/rpc/sprint_top',K={_j.dumps(sb[1])},T={_j.dumps({'n': t['nobody'], 'lv': t['lv']}, ensure_ascii=False)};"
          "var box=document.querySelector('#gmLead .gmll');if(!box)return;"
          "function E(x){return String(x).replace(/[&<>\"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]})}"
          "Promise.all([1,2,3].map(function(l){return fetch(U,{method:'POST',headers:{'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},body:JSON.stringify({p_level:l,p_period:'week'})}).then(function(r){if(!r.ok)throw r;return r.json()})}))"
          ".then(function(a){var any=a.some(function(x){return x.length});if(!any){box.textContent=T.n;return}"
          "box.innerHTML=a.map(function(x,k){var r=x[0];return '<span><small>'+T.lv.replace('{l}',k+1)+'</small>'+(r?'<b>'+E(r.name)+'</b>'+(r.cls!='guest'?' · '+E(r.cls):'')+' · <em>'+r.score+'</em>':'—')+'</span>'}).join('')})"
          ".catch(function(){document.getElementById('gmLead').hidden=true})})();</script>")
    return head + f'<div class="gmgrid">{"".join(cards)}</div>' + idea + js


CSS = """
.gmhero{padding:26px 28px;border-radius:24px;color:#fff;background:radial-gradient(circle at 88% 15%,rgba(52,211,153,.35),transparent 40%),radial-gradient(circle at 10% 110%,rgba(250,204,21,.25),transparent 45%),linear-gradient(135deg,#1e1b4b,#4338ca 55%,#0b5f78)}
.gmhero h2{color:#fff;margin:8px 0 6px;font-size:30px}.gmhero p{margin:0;color:rgba(255,255,255,.88);max-width:720px}
.gmkick{font:700 12px/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#fde047}
.gmgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:20px 0}
.gmcard{display:flex;gap:16px;align-items:flex-start;padding:20px;border-radius:22px;background:var(--card);border:1px solid var(--line);color:var(--ink);text-decoration:none;position:relative;overflow:hidden}
.gmcard.big{grid-column:1/-1}.gmcard.on{border:2px solid color-mix(in srgb,var(--c) 45%,var(--line));background:linear-gradient(135deg,color-mix(in srgb,var(--c) 9%,var(--card)),var(--card) 60%);transition:transform .15s,box-shadow .15s}
.gmcard.on:hover{transform:translateY(-2px);box-shadow:0 12px 30px -14px color-mix(in srgb,var(--c) 60%,transparent)}
.gmcard.off{opacity:.78}.gmcard.off .gmic{filter:grayscale(.35)}
.gmic{flex:none;width:64px;height:64px;border-radius:18px;display:grid;place-items:center;font-size:32px;background:color-mix(in srgb,var(--c) 14%,transparent)}
.gmcard.big .gmic{width:84px;height:84px;font-size:44px;border-radius:22px}
.gmtx{flex:1;min-width:0}.gmtx h3{margin:6px 0 4px;font-size:19px}.gmcard.big .gmtx h3{font-size:24px}.gmtx p{margin:0;color:var(--soft);font-size:14.5px}
.gmtag{display:inline-block;font:700 11px/1 Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:5px 9px;border-radius:99px;background:var(--line);color:var(--soft)}
.gmtag.live{background:#16a34a;color:#fff}
.gmbtn{margin-top:14px;display:inline-flex}
.gmlead{margin-top:14px;padding-top:12px;border-top:1px dashed var(--line);font-size:14px}.gmll{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;color:var(--soft)}
.gmll span{background:color-mix(in srgb,var(--c) 8%,transparent);padding:7px 11px;border-radius:12px;color:var(--ink)}.gmll small{display:block;color:var(--soft);font-size:11.5px;font-weight:600}.gmll em{font-style:normal;font-weight:800;color:var(--c)}
.gmidea{display:flex;gap:14px;align-items:flex-start;padding:18px 20px;border-radius:20px;background:color-mix(in srgb,#facc15 12%,var(--card));border:1px solid var(--line)}
.gmidea>span{font-size:30px}.gmidea h2{margin:0 0 4px;font-size:19px}.gmidea p{margin:0;color:var(--soft)}
@media(max-width:700px){.gmgrid{grid-template-columns:1fr}.gmcard.big{flex-direction:column}.gmhero{padding:20px}.gmhero h2{font-size:24px}}
"""
