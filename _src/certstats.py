# "Certificate statistics" (certificates/statistics/), 4 languages: certificates per school year, by type and by subject.
# Worked out at every build (nightly 00:05 and on every push) from certlive.ROWS, so every certificate counts, also repeat
# tests; achievements/certificates/ counts one per subject for each graduate. Totals only: no names, classes or numbers.
# The school year goes by the issue date (valid_from; doc_date is only the day of entry in EduERP), 1 September – 31 August.
# Months and "this year against last year" by subject are on certificates/#progress: linked, not repeated here.
# If the portal can't be reached, the last saved totals are used (data/cert_stats.json).
import collections, datetime, html as _html, json, os
import certcount as CC, certlive as CL, certmatrix as CMX

SUB = CMX.SUB + "statistics/"
L = lambda a, b, c, d: (a, b, c, d)
_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cert_stats.json")
TYPES = ("nat", "ielts", "sat")
NAME = L("Sertifikatlar statistikası", "Certificate statistics", "Sertifikatlar statistikasi", "Статистика сертификатов")
DESC = L("Mektep oqıwshıları hár oqıw jılında neshe sertifikat alǵanı: túri (milliy, IELTS, SAT) hám pánler boyınsha. Tek ulıwma sanlar.",
         "How many certificates our students earned each school year, by type (national, IELTS, SAT) and by subject. Totals only.",
         "Maktab o‘quvchilari har o‘quv yilida nechta sertifikat olgani: turi (milliy, IELTS, SAT) va fanlar bo‘yicha. Faqat umumiy sonlar.",
         "Сколько сертификатов наши ученики получали каждый учебный год: по видам (национальные, IELTS, SAT) и по предметам. Только общие числа.")
T = dict(
 lead=L("Házirgi oqıwshılar hám pitkeriwshiler alǵan sertifikatlar. Hár bir sertifikat esaplanadı, qayta tapsırılǵan testler de. Sanlar mektep portalınan hár kúni jańalanadı.",
        "Certificates earned by current students and graduates. Every certificate counts, including repeat tests. The numbers come from the school portal and are updated daily.",
        "Hozirgi o‘quvchilar va bitiruvchilar olgan sertifikatlar. Har bir sertifikat hisoblanadi, qayta topshirilgan testlar ham. Sonlar maktab portalidan har kuni yangilanadi.",
        "Сертификаты нынешних учеников и выпускников. Считается каждый сертификат, в том числе при повторной сдаче. Числа берутся с портала школы и обновляются каждый день."),
 all=L("sertifikat jámi", "certificates in total", "sertifikat jami", "сертификатов всего"),
 asof=L("{d} jaǵdayı boyınsha", "as of {d}", "{d} holatiga ko‘ra", "по состоянию на {d}"),
 cur=L("sertifikat bul oqıw jılında ({y})", "certificates this school year ({y})", "sertifikat shu o‘quv yilida ({y})", "сертификатов в этом учебном году ({y})"),
 vs=CMX.T["p_vs"],
 h_year=L("Hár oqıw jılında alınǵan sertifikatlar", "Certificates earned each school year", "Har o‘quv yilida olingan sertifikatlar", "Сертификаты по учебным годам"),
 sofar=L("házirshe", "so far", "hozircha", "пока"),
 early=L("Portalda {y}-jıldan baslap pitkergenler ǵana bar, sonlıqtan dáslepki jıllardıń sanları tolıq bolmawı múmkin, ásirese {f}.",
         "The portal has graduates only from {y} onwards, so the first years may be incomplete, especially {f}.",
         "Portalda faqat {y}-yildan boshlab bitirganlar bor, shuning uchun dastlabki yillarning sonlari to‘liq bo‘lmasligi mumkin, ayniqsa {f}.",
         "На портале есть только выпускники начиная с {y} года, поэтому данные за первые годы могут быть неполными, особенно за {f}."),
 h_type=L("Hár jıl túrleri boyınsha", "Each year by type", "Har yil turlari bo‘yicha", "Каждый год по видам"),
 scale=L("Hár bir túrdiń óz masshtabı bar: sızıqlardı bir túrdiń ishinde salıstırıń.", "Each type has its own scale: compare bars within one type.",
         "Har bir turning o‘z masshtabi bor: ustunlarni bir tur ichida solishtiring.", "У каждого вида свой масштаб: сравнивайте полосы внутри одного вида."),
 nat=L("Milliy", "National", "Milliy", "Национальные"),
 h_subj=L("Pánler boyınsha, barlıq jıllar", "By subject, all years", "Fanlar bo‘yicha, barcha yillar", "По предметам, все годы"),
 subj_p=L("Inglis tiline IELTS te kiredi.", "English includes IELTS.", "Ingliz tiliga IELTS ham kiradi.", "Английский включает IELTS."),
 more=L("Aylar hám pánler boyınsha: bul jıl hám ótken jıl", "By month, and by subject: this year and last year", "Oylar va fanlar bo‘yicha: shu yil va o‘tgan yil", "По месяцам и по предметам: этот и прошлый год"),
 table=CMX.T["p_table"], subj=CMX.T["subj"], tot=CMX.T["p_tot"],
 kind=L("Túri", "Type", "Turi", "Вид"),
 nd=L("Sánesiz", "No date", "Sanasiz", "Без даты"),
 h_note=L("Ne esaplanadı", "What is counted", "Nima hisoblanadi", "Что считается"),
 n_year=L("Oqıw jılı sertifikat berilgen sáne boyınsha alınadı: 1-sentyabrden 31-avgustqa shekem.", "The school year goes by the date a certificate was issued: 1 September to 31 August.",
          "O‘quv yili sertifikat berilgan sana bo‘yicha olinadi: 1-sentabrdan 31-avgustgacha.", "Учебный год определяется по дате выдачи сертификата: с 1 сентября по 31 августа."),
 n_nd=L("Sánesi belgisiz sertifikatlar: {n}. Olar ulıwma sanda hám pánler boyınsha bar, biraq jıllar boyınsha joq.", "Certificates with no date: {n}. They are in the total and the subject chart, but not in the charts by year.",
        "Sanasi noma’lum sertifikatlar: {n}. Ular umumiy sonda va fanlar bo‘yicha bor, lekin yillar bo‘yicha yo‘q.", "Сертификаты без даты: {n}. Они входят в общее число и в предметы, но не в графики по годам."),
 n_nat=L("Milliy sertifikatlarǵa pánler hám shet tilleri (inglis, túrk) boyınsha mámleketlik sertifikatlar kiredi.", "National certificates are the state certificates in school subjects and in foreign languages (English, Turkish).",
         "Milliy sertifikatlarga fanlar va chet tillari (ingliz, turk) bo‘yicha davlat sertifikatlari kiradi.", "Национальные — это государственные сертификаты по школьным предметам и иностранным языкам (английский, турецкий)."),
 n_site=L("Sayttıń basqa betlerindegi {t} sanına jáne {n} jazıw kiredi: basqa mektepke ótken oqıwshılardıń sertifikatları hám ele tekserilip atırǵan jazıwlar.",
          "The number {t} on other pages of the site also includes {n} more records: certificates of students who moved to another school, and records still being checked.",
          "Saytning boshqa sahifalaridagi {t} soniga yana {n} ta yozuv kiradi: boshqa maktabga o‘tgan o‘quvchilarning sertifikatlari va hali tekshirilayotgan yozuvlar.",
          "В число {t} на других страницах сайта входят ещё записи ({n}): сертификаты учеников, перешедших в другую школу, и записи, которые ещё проверяются."),
 n_grad=L("<a href=\"{u}\">Pitkeriwshiler sertifikatları betinde</a> hár pitkeriwshiniń hár pán boyınsha tek eń jaqsı sertifikatı esaplanadı, sonlıqtan ol jerdegi sanlar kishirek.",
          "The <a href=\"{u}\">graduates’ certificates page</a> counts only each graduate’s best certificate in each subject, so its numbers are smaller.",
          "<a href=\"{u}\">Bitiruvchilar sertifikatlari sahifasida</a> har bir bitiruvchining har bir fandan faqat eng yaxshi sertifikati hisoblanadi, shuning uchun u yerdagi sonlar kichikroq.",
          "На <a href=\"{u}\">странице сертификатов выпускников</a> считается только лучший сертификат каждого выпускника по каждому предмету, поэтому числа там меньше."),
)
# portal subject → column of certmatrix.py; the others have their name here
COL = {"Matematika": "ma", "Fizika": "fiz", "Kimyo": "kim", "Biologiya": "bio", "Tarix": "tar", "Geografiya": "geo", "Ingliz tili": "en",
       "Qoraqalpoq tili va adabiyoti": "kaa", "Ona tili va adabiyot (O‘zb)": "uz", "Rus tili va adabiyoti (rus)": "ru"}
OTHER = {"Turk tili": L("Túrk tili", "Turkish", "Turk tili", "Турецкий"), "SAT": L("Digital SAT", "Digital SAT", "Digital SAT", "Digital SAT")}


def start(d):
    """'2026-02-10' → 2025: the year in which that school year began."""
    return int(d[:4]) - (int(d[5:7]) < 9)


def label(y):
    return f"{y}/{(y + 1) % 100:02d}"


def count(rows, today):
    """Totals of certlive rows: {asof, portal, first, last, rows: [[school year or None, type, subject, number], …]}."""
    day = today.isoformat(); sy = start(day); before = f"{today.year - 1}{day[4:]}"
    c = collections.Counter((start(r.issued) if r.issued else None, r.kind if r.kind in ("ielts", "sat") else "nat", r.subject) for r in rows)
    return dict(asof=day, portal=CC.TOTAL, first=min((int(r.cls) for r in rows if r.grp == "g"), default=0),
                last=sum(1 for r in rows if r.issued and f"{sy - 1}-09-01" <= r.issued <= before),
                rows=[[*k, n] for k, n in sorted(c.items(), key=lambda x: (x[0][0] or 0, x[0][1:]))])


def _load():
    if CL.ROWS:
        d = count(CL.ROWS, (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)).date())   # Tashkent
        try:
            with open(_CACHE, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
        except OSError:
            pass
        return d
    with open(_CACHE, encoding="utf-8") as f:
        return json.load(f)


DATA = _load()


def body(i, href):
    e = _html.escape; t = {k: v[i] for k, v in T.items()}; R = DATA["rows"]
    total = lambda f: sum(r[3] for r in R if f(r))
    now = start(DATA["asof"]); nd = total(lambda r: r[0] is None); al = total(lambda r: True)
    ys = list(range(min(r[0] for r in R if r[0]), now + 1))
    by = {y: total(lambda r: r[0] == y) for y in ys}; top = max(by.values())
    asof = ".".join(reversed(DATA["asof"].split("-")))
    kpi = lambda n, a, b: f'<div class="cm-pkk"><b>{n}</b><span>{a}</span><small>{b}</small></div>'
    yl = lambda y: label(y) + (f'<small>{t["sofar"]}</small>' if y == now else "")
    cols = "".join(f'<li{" class=now" if y == now else ""}><span class="cst-c"><b>{by[y]}</b><i style="height:{by[y] / top * 100:.1f}%"></i></span><span class="cst-y">{yl(y)}</span></li>' for y in ys)
    bar = lambda n, mx, name, cls="": f'<li{cls}><span class="cst-n">{name}</span><span class="cst-b"><i style="width:{n / mx * 100:.1f}%"></i><b>{n}</b></span></li>'

    def panel(k):
        n = {y: total(lambda r: r[0] == y and r[1] == k) for y in ys}
        rows = "".join(bar(n[y], max(n.values()) or 1, yl(y), " class=now" if y == now else "") for y in ys)
        return f'<div><h3>{t["nat"] if k == "nat" else k.upper()}</h3><ul class="cst-h cst-t">{rows}</ul></div>'

    sname = lambda s: (CMX.COLS[COL[s]][0] if s in COL else OTHER.get(s, (s,) * 4))[i]
    subj = collections.Counter()
    for _y, _k, s, n in R:
        subj[s] += n
    subj = subj.most_common()
    bars = "".join(bar(n, subj[0][1], e(sname(s))) for s, n in subj)
    cell = lambda f: total(f) or "–"
    head = "".join(f"<th>{label(y)}</th>" for y in ys) + (f'<th>{t["nd"]}</th>' if nd else "") + f'<th>{t["tot"]}</th>'
    ks = ys + ([None] if nd else [])
    row = lambda name, f: f'<tr><th scope="row">{name}</th>' + "".join(f"<td>{cell(lambda r: r[0] == y and f(r))}</td>" for y in ks) + f"<td><b>{total(f)}</b></td></tr>"
    table = lambda h, rows: f'<details class="cm-tv"><summary>{t["table"]}</summary><div class="cst-s"><table class="cm-st"><thead><tr><th>{h}</th>{head}</tr></thead><tbody>{rows}</tbody></table></div></details>'
    tt = "".join(row(t["nat"] if k == "nat" else k.upper(), lambda r, k=k: r[1] == k) for k in TYPES) + row(t["tot"], lambda r: True)
    st = "".join(row(e(sname(s)), lambda r, s=s: r[2] == s) for s, _ in subj)
    early = f'<p class="cm-note">{t["early"].format(y=DATA["first"], f=label(ys[0]))}</p>' if DATA["first"] and ys[0] + 1 < DATA["first"] else ""
    notes = [t["n_year"], t["n_nat"]] + ([t["n_nd"].format(n=nd)] if nd else [])
    if DATA["portal"] > al:
        notes.append(t["n_site"].format(t=DATA["portal"], n=DATA["portal"] - al))
    notes.append(t["n_grad"].format(u=href("achievements/certificates/")))
    return (f'<p class="lead2">{t["lead"]}</p><div class="cst"><div class="cm-pk">{kpi(al, t["all"], t["asof"].format(d=asof))}'
            f'{kpi(by[now], t["cur"].format(y=label(now)), t["vs"].format(n=DATA["last"]))}</div>'
            f'<figure class="cm-fig"><figcaption>{t["h_year"]}</figcaption><ul class="cst-v">{cols}</ul>{early}</figure>'
            f'<figure class="cm-fig"><figcaption>{t["h_type"]}</figcaption><p class="cm-note">{t["scale"]}</p><div class="cst-p">{"".join(map(panel, TYPES))}</div>{table(t["kind"], tt)}</figure>'
            f'<figure class="cm-fig"><figcaption>{t["h_subj"]}</figcaption><p class="cm-note">{t["subj_p"]}</p><ul class="cst-h">{bars}</ul>{table(t["subj"], st)}'
            f'<p class="cst-m"><a href="{href(CMX.SUB)}#progress">{t["more"]} →</a></p></figure>'
            f'<h2>{t["h_note"]}</h2><ul class="cst-l">{"".join(f"<li>{x}</li>" for x in notes)}</ul></div>{CSS}')


CSS = """<style>
.cst{--pn:light-dark(#0a7ea4,#22a3c4)}
.cst .cm-pk{grid-template-columns:repeat(2,minmax(0,1fr))}
.cst ul{list-style:none;margin:0;padding:0}
.cst-v{display:flex;margin:12px 0 10px!important}
.cst-v li{flex:1;min-width:0;text-align:center}
.cst-c{height:200px;padding-top:24px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;border-bottom:1px solid var(--soft)}
.cst-c b{font-size:15px;line-height:1;margin-bottom:5px}
.cst-c i{display:block;width:24px;min-height:2px;border-radius:4px 4px 0 0;background:var(--pn)}
.cst-y{display:block;margin-top:6px;font-size:13px;font-variant-numeric:tabular-nums}.cst-y small,.cst-n small{display:block;color:var(--soft);font-size:12px}
.cst .now i{opacity:.55}
.cst-h li{display:grid;grid-template-columns:minmax(0,130px) 1fr;gap:10px;align-items:center;padding:5px 0;font-size:14px}
.cst-n{overflow-wrap:anywhere;line-height:1.25}
.cst-b{display:flex;align-items:center;gap:8px;padding-right:38px;min-width:0}.cst-b i{display:block;flex:none;height:14px;min-width:0;border-radius:0 4px 4px 0;background:var(--pn)}.cst-b b{font-variant-numeric:tabular-nums}
.cst-p{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 28px;margin-top:10px}.cst-p h3{margin:0 0 4px;font-size:15px}
.cst-t li{grid-template-columns:62px 1fr}
.cst-s{overflow-x:auto}.cst-s th,.cst-s td{white-space:nowrap}
.cst-m{margin:14px 0 2px}.cst-m a,.cst-l a{color:var(--teal);font-weight:600}
.cst h2{font-size:22px;margin:8px 0 10px}.cst-l li{position:relative;padding:0 0 8px 18px;max-width:80ch;color:var(--soft)}.cst-l li:before{content:"•";position:absolute;left:2px}
@media(max-width:760px){.cst-p{grid-template-columns:1fr}.cst .cm-fig{padding:14px}}
</style>"""
