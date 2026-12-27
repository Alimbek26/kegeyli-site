# School Profile for universities (English): the web page school-profile/. It shows the SAME saved version as the PDF people download:
# numbers and texts in _src/data/school-profile.json = one row of spr_versions (portal, schoolprofile.html), totals only, never a student's name.
# A new version: replace that file AND files/kegeyli-school-profile-…pdf together (the page and the PDF must never differ). Look = portal/schoolprofile-core.js.
import html, json, os, re
import infolive as INFO
import heroplay as HPV

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data", "school-profile.json"), encoding="utf-8"))
F, M, CODE = D["F"], D["M"], D["code"]
YEAR = F["year"]
PDF = "files/kegeyli-school-profile-2026-2027.pdf"
LANG = "Karakalpak"   # only on the page, not in the PDF (like "Fields of study")
# The video for admissions offices (YouTube, English): play button on the school photo, on screen only
VIDEO = "PLDJfs2VA3A"
VIDEO_B = ("Watch: Meet our school (1:25)",) * 4
SCHOOL = "Kegeyli District Specialized School"
SUBJ = [("math", "Mathematics"), ("phys", "Physics"), ("chem", "Chemistry"), ("bio", "Biology"), ("cs", "Computer science"), ("en", "English"),
        ("kaa", "Karakalpak language and literature"), ("uz", "Uzbek language"), ("ru", "Russian language"), ("hist", "History"), ("geo", "Geography"),
        ("tech", "Technology"), ("art", "Art"), ("pe", "Physical education"), ("mil", "Pre-conscription training"), ("char", "Character education"), ("car", "Career guidance")]
LV = ["A+", "A", "B+", "B", "C+", "C"]
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
e = html.escape


def _day(d):
    y, m, x = d.split("-")
    return f"{int(x)} {MON[int(m) - 1]} {y}"


def _md(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s))


def _tbl(cols, rows, cls="", total=False, cap="", over=""):
    """cols: (name, align l|c|r); the first cell of a row is its heading; a total row is bold"""
    def cell(v, i, tag):
        v = "–" if v in ("", 0, None) else v
        return f'<{tag} class="{cols[i][1]}{" no" if v == "–" else ""}"{" scope=row" if tag == "th" else ""}>{e(str(v))}</{tag}>'
    body = "".join(f'<tr{" class=tot" if total and n == len(rows) - 1 else ""}>' + "".join(cell(v, i, "td" if i else "th") for i, v in enumerate(r)) + "</tr>" for n, r in enumerate(rows))
    head = "".join(f'<th scope="col" class="{a}">{e(t)}</th>' for t, a in cols)
    return f'<div class="tw"><table class="{cls}"><caption>{e(cap)}</caption><thead>{over}<tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _bars(bins, what):
    mx = max(v for _, v in bins)
    return ('<div class="bars" role="img" aria-label="' + e(what + ": " + ", ".join(f"{k} – {v}" for k, v in bins)) + '">' +
            "".join(f'<div><b>{v}</b><i style="height:{v / mx * 100:.0f}px"></i><span>{e(k)}</span></div>' for k, v in bins) + "</div>")


CSS = """
@font-face{font-family:FiraP;src:url(../files/fonts/fira-web/FiraSans-Regular.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:FiraP;src:url(../files/fonts/fira-web/FiraSans-Bold.woff2) format("woff2");font-weight:700;font-display:swap}
@font-face{font-family:FiraPC;src:url(../files/fonts/fira-web/FiraSansCondensed-ExtraBold.woff2) format("woff2");font-weight:800;font-display:swap}
:root{--teal:#0b5f78;--deep:#083e4f;--red:#a3202c;--gold:#e2a01f;--ink:#16252c;--soft:#51636b;--line:#cfdce0;--pale:#eef4f6;--b4:#5fa3b5}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;color-scheme:light}
body{margin:0;background:#fff;color:var(--ink);font:400 17px/1.5 FiraP,"Segoe UI",Arial,sans-serif}
a{color:var(--teal)}a:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.in{max-width:1080px;margin:0 auto;padding:0 24px}
.hero{background:var(--deep);color:#fff;border-bottom:0}
.hero .in{display:grid;grid-template-columns:minmax(0,1fr) clamp(400px,38vw,560px);max-width:none;padding:0 0 0 max(24px,calc((100vw - 1080px)/2 + 24px))}
.ht{padding:26px 24px 28px 0}.ht nav{font-size:15px;margin-bottom:26px}.ht nav a{color:#c9dfe5;display:inline-block;padding:4px 0}
.hn{display:flex;gap:20px;align-items:center}.hn img{width:92px;height:92px;flex:none}
.kick{color:var(--gold);font-weight:700;font-size:16px;letter-spacing:.02em}
h1{font:800 44px/1.04 FiraPC,"Arial Narrow",Arial,sans-serif;margin:3px 0 0;text-wrap:balance}
.ad{color:#c9dfe5;font-size:15.5px;margin:18px 0 0}
.hero .hp{border-left:5px solid var(--gold);border-radius:0;margin:0;min-height:250px}.hero .hp img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center}.hero .hpv-b{font-family:FiraP,"Segoe UI",Arial,sans-serif}
.strip{background:var(--pale)}.strip .in{display:flex;flex-wrap:wrap;gap:8px 26px;align-items:center;padding-top:13px;padding-bottom:13px;font-size:16px}
.strip .cb{color:var(--soft);margin-right:auto}.strip .cb b{color:var(--red);margin-left:5px}.strip a{color:var(--ink);text-decoration-color:var(--line);text-underline-offset:3px}
.facts{display:grid;grid-template-columns:repeat(6,1fr);margin:30px 0 8px;padding:0}.facts div{padding:0 12px 0 16px;border-left:1px solid var(--line)}.facts div:first-child{border:0;padding-left:0}
.facts dd{margin:0;font:800 42px/1.05 FiraPC,"Arial Narrow",Arial,sans-serif;color:var(--teal)}.facts dt{font-size:14.5px;line-height:1.3;color:var(--soft)}.facts div{display:flex;flex-direction:column-reverse;justify-content:flex-end}
.act{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;margin:24px 0 6px}
.dl{background:var(--teal);color:#fff;font-weight:700;text-decoration:none;padding:12px 20px;border-radius:4px}.dl:hover{background:var(--deep)}
.act span{color:var(--soft);font-size:15.5px}
h2{font:800 25px/1.15 FiraPC,"Arial Narrow",Arial,sans-serif;color:var(--teal);margin:34px 0 12px;padding-bottom:7px;border-bottom:1.5px solid var(--teal)}
p{margin:0 0 10px}.s{font-size:14.5px;color:var(--soft);line-height:1.45}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 48px}.two.a{grid-template-columns:minmax(0,.8fr) minmax(0,1fr)}
.tw{overflow-x:auto;margin-bottom:9px}table{width:100%;border-collapse:collapse;font-size:16px;font-variant-numeric:tabular-nums}
caption{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top;font-weight:400;text-align:left}th:first-child{padding-left:0}tr>:last-child{padding-right:0}
thead th{color:var(--soft);font-weight:700;font-size:14.5px;border-bottom:1.5px solid var(--soft);vertical-align:bottom}thead .ov th{color:var(--teal);border-bottom:0;padding-bottom:0;text-align:center}thead .ov td{border:0}thead th,.nw{white-space:nowrap}.cu thead th:first-child{white-space:normal}.cu thead .ov th{white-space:nowrap}
.c{text-align:center}.r{text-align:right}td.no{color:#93a5ac}tbody tr:last-child>*{border-bottom:0}.tot>*{font-weight:700;border-top:1.5px solid var(--soft)}.b1 tbody th{font-weight:700}
.jr{display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:column;gap:8px 48px;margin-bottom:12px}.jr>div{display:grid;grid-template-columns:172px 1fr;gap:10px;align-items:center;font-size:16px}
.st{display:flex;height:25px;gap:2px}.st i{font-style:normal;font-weight:700;font-size:14.5px;line-height:25px;text-align:center;color:#fff;min-width:16px}
.g5{background:var(--teal)}.st .g4{background:var(--b4);color:var(--ink)}.st .g3{background:var(--gold);color:var(--ink)}.g2{background:var(--red)}
.lg{display:flex;flex-wrap:wrap;gap:4px 18px}.lg i{display:inline-block;width:12px;height:12px;margin-right:6px}.lg .g4{background:var(--b4)}.lg .g3{background:var(--gold)}
.bars{display:flex;align-items:flex-end;border-bottom:1.5px solid var(--soft);margin:14px 0 34px;padding-top:4px}.bars div{flex:1;text-align:center;position:relative}.bars i{display:block;background:var(--teal);width:70%;margin:2px auto 0}.bars span{position:absolute;left:0;right:0;top:100%;margin-top:6px;font-size:14.5px;color:var(--soft)}
.fl div{display:grid;grid-template-columns:minmax(0,290px) 1fr;gap:12px;align-items:center;padding:4px 0}.fl span{display:flex;gap:9px;align-items:center;font-weight:700}.fl i{display:block;height:17px;background:var(--teal);flex:none}
.ol{list-style:none;margin:0;padding:0}.ol li{padding:6px 0;border-bottom:1px solid var(--line)}.ol li:last-child{border:0}
.ct{border-left:5px solid var(--gold);padding:2px 0 2px 20px;margin:42px 0 30px}.ct h2{border:0;margin:0 0 4px;padding:0}.ct p{margin:0 0 3px}
footer{border-top:1px solid var(--line);color:var(--soft);font-size:14.5px;padding:16px 0 34px}
@media(max-width:900px){.hero .in{grid-template-columns:minmax(0,1fr);padding:0}.ht{padding:14px 24px 24px}.ht nav{margin-bottom:14px}.hero .hp{border-left:0;border-top:4px solid var(--gold);min-height:0;aspect-ratio:16/9}.two,.two.a{grid-template-columns:minmax(0,1fr)}.facts{grid-template-columns:repeat(3,1fr);gap:20px 0}.facts div:nth-child(4){border:0;padding-left:0}.jr{grid-template-columns:minmax(0,1fr);grid-template-rows:none!important;grid-auto-flow:row}.strip .cb{width:100%}}
@media(max-width:560px){body{font-size:16.5px}.in{padding:0 18px}.ht{padding:12px 18px 22px}.hn{gap:14px;align-items:flex-start}.hn img{width:66px;height:66px}h1{font-size:33px}.facts dd{font-size:35px}.facts dt{font-size:13.5px}h2{font-size:23px}table{font-size:15.5px}th,td{padding:6px 5px}.jr>div{grid-template-columns:118px 1fr;font-size:15.5px;line-height:1.25}.fl div{grid-template-columns:minmax(0,150px) 1fr;line-height:1.25}.dl{width:100%;text-align:center}
.of thead{position:absolute;clip-path:inset(50%)}.of tr{display:block;padding:9px 0;border-bottom:1px solid var(--line)}.of tr:last-child{border:0}.of td,.of th{display:block;border:0!important;padding:0!important}.of tbody th{font-weight:700}.of td.no{display:none}.of td:nth-child(2),.of td:nth-child(3){color:var(--soft)}
.nt thead th:first-child,.nt tbody th{width:38%}.cu td,.cu thead th{padding-left:3px;padding-right:3px}.cu thead tr:last-child th:first-child{padding-left:0}thead th{font-size:13.5px}.two .b1 th,.two .b1 td{padding-left:3px;padding-right:3px}.two .b1 th:first-child{padding-left:0}.two .b1 tr>:last-child{padding-right:0}}
@media print{body{font-size:10.5pt}.act,.ht nav{display:none}.hero,.strip,.g5,.st i,.lg i,.bars i,.fl i{-webkit-print-color-adjust:exact;print-color-adjust:exact}h2{break-after:avoid}tr,.jr>div{break-inside:avoid}}
"""


def _head(domain):
    import ogcards as _O
    c = _O.card(SCHOOL, "School Profile", f"School Profile {YEAR}", "Curriculum, grading, graduates, test results and university offers — for universities and counsellors.", "photos/school.jpg")
    t = f"School Profile {YEAR} — {SCHOOL}"
    d = f"School Profile {YEAR} of {SCHOOL}, Uzbekistan: curriculum, grading, graduates, test results and university offers."
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{d}">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{t}"><meta property="og:url" content="{domain}school-profile/"><meta property="og:description" content="{d}">'
            f'<meta property="og:image" content="{domain}{c}"><meta property="og:image:width" content="800"><meta property="og:image:height" content="420"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{domain}{c}">'
            f'<link rel="canonical" href="{domain}school-profile/"><link rel="icon" href="../favicon-48.png"><style>{CSS}</style></head><body>')


def body():
    senior = int(YEAR[:4]) + 1
    ceeb = F["ceeb"] if re.fullmatch(r"\d{6}", F["ceeb"]) else F["ceeb_note"]
    facts = [(M["students"], "students, grades 5–11"), (M["grades"]["11"], f"in the Class of {senior}"), (M["classes"], "classes"), (round(M["students"] / M["classes"]), "students per class"),
             (M["teachers"], "teachers"), (f'{round(M["students"] / M["teachers"])} : 1', "students per teacher")]
    K = M["courses"]
    over = '<tr class="ov"><td></td>' + "".join(f'<th scope="colgroup" colspan="{sum(1 for c in K if c["g"] == g)}">Grade {g}</th>' for g in sorted({c["g"] for c in K})) + "</tr>"
    rows = [[n] + [c["h"].get(k, 0) for c in K] for k, n in SUBJ if any(c["h"].get(k) for c in K)] + [["Total"] + [c["total"] for c in K]]
    cur = _tbl([("Lessons per week, by class", "l")] + [(", ".join(c["cls"]), "c") for c in K], rows, "cu", True, "Lessons per week by class", over)
    sci = [f'{c["g"]}-{", ".join(c["cls"])}' for c in K if c["sci"]]
    sci = f'<p class="s">{"Classes" if len(sci) > 1 else "Class"} {" and ".join(sci)} follow{"" if len(sci) > 1 else "s"} a chemistry and biology program; the other classes follow a mathematics and physics program.</p>' if sci else ""
    c = M["cal"]
    cal = f'School year {_day(c["from"])} – {_day(c["to"])}, {"four" if c["terms"] == 4 else c["terms"]} terms; classes {"Monday–Friday" if M["days"] == 5 else "Monday–Saturday"}, 45-minute lessons. '
    grading = _tbl([("Grade", "l"), ("Meaning", "l"), ("US (approx.)", "c"), ("GPA", "r")], [["5", "Excellent", "A", "4.0"], ["4", "Good", "B", "3.0"], ["3", "Satisfactory", "C", "2.0"], ["2", "Unsatisfactory (fail)", "F", "0.0"]], "b1", cap="Grading scale")
    jr = "".join(f'<div><span>{e(r[0].replace(" and literature", ""))}</span><div class="st" role="img" aria-label="' + ", ".join(f"grade {5 - i}: {v}" for i, v in enumerate(r[1:]) if v) + '">' +
                 "".join(f'<i class="g{5 - i}" style="flex:{v} 1 0">{v}</i>' for i, v in enumerate(r[1:]) if v) + "</div></div>" for r in M["journal"])
    s, il, cf = M["sat"], M["ielts"], M["cefr"]
    cefr = ", ".join(f"{k} {cf[k]}" for k in ("C1", "B2", "B1") if cf[k])
    nat = [[r[0], *r[1:], sum(r[1:])] for r in M["nat"]]
    nat.append(["Total"] + [sum(r[i] for r in nat) for i in range(1, 8)])
    G = M["grads"]; last = G[-1]
    pc = lambda n, u, k: f"{round((u + k) / n * 100)}%"
    gr = [[g["y"], g["n"], g["uni"], g["col"], pc(g["n"], g["uni"], g["col"])] for g in G]
    t = [sum(g[k] for g in G) for k in ("n", "uni", "col")]; gr.append(["Total", *t, pc(*t)])
    fm = max(v for _, v in last["fields"])
    fields = "".join(f'<div>{e(k)}<span><i style="width:{v / fm * 80:.0f}%"></i>{v}</span></div>' for k, v in last["fields"])
    ol = "".join(f"<li>{e(a)}: <b>{e(b)}</b>{', <span class=nw>' + y + '</span>' if y else ''}</li>" for a, b, y in M["olymp"])
    code = "-".join(CODE[i:i + 4] for i in range(0, 12, 4))
    return f"""<header class="hero"><div class="in"><div class="ht"><nav><a href="../en/">← School website</a></nav><div class="hn"><img src="../portal/app/sp-logo.png" alt="School logo" width="92" height="92"><div><div class="kick">School Profile {YEAR}</div><h1>{SCHOOL}</h1></div></div>
<p class="ad"><span lang="kaa">Kegeyli rayonı qánigelestirilgen mektebi</span><br>{e(F["address"])}</p></div><div class="hp hpv-w"><img src="../portal/app/sp-school.jpg" alt="The school building">{HPV.button(1, VIDEO, VIDEO_B)}</div></div>{HPV.dialog(1, VIDEO_B)}</header>
<div class="strip"><div class="in"><span class="cb">CEEB / College Board code <b>{e(ceeb)}</b></span><a href="mailto:{F["email"]}">{F["email"]}</a><a href="tel:{F["phone"].replace(" ", "")}">{F["phone"]}</a></div></div>
<main class="in"><dl class="facts">{"".join(f"<div><dt>{b}</dt><dd>{a}</dd></div>" for a, b in facts)}</dl>
<div class="act"><a class="dl" href="../{PDF}" download>Download PDF</a><a href="../en/verify/profile/?c={CODE}">Check that this profile is genuine</a><span>Code {code}</span></div>
<div class="two a"><div><h2>The school</h2><p>{_md(F["about"])}</p><h2>Admission</h2><p>{_md(F["admission"])}</p><h2>Calendar and graduation</h2><p>{cal}{_md(F["graduation"])}</p><h2>Grading scale</h2>{grading}<p class="s">{e(F["rank"])} US equivalents are for guidance.</p></div>
<div><h2>Curriculum, grades 9–11</h2><p>Language of instruction: <b>{LANG}</b>. {_md(F["curriculum"])}</p>{cur}{sci}</div></div>
<h2>Grade distribution, Class of {senior}</h2><div class="jr" style="grid-template-rows:repeat({(len(M["journal"]) + 1) // 2},auto)">{jr}</div>
<p class="s lg"><span><i class="g5"></i>5</span><span><i class="g4"></i>4</span><span><i class="g3"></i>3</span><span><i class="g2"></i>2</span><span>Number of students by grade, {YEAR} to date; journal averages (10-point) converted to the 5-point scale.</span></p>
<div class="two"><div><h2>SAT</h2><p><b>{s["n"]} students</b> tested. Total {s["lo"]}–{s["hi"]}, median <b>{s["med"]}</b>.</p>{_bars(s["bins"], "Students by SAT total")}</div>
<div><h2>IELTS Academic</h2><p><b>{il["n"]} students</b> tested. Overall band {il["lo"]:.1f}–{il["hi"]:.1f}, median <b>{il["med"]:.1f}</b>.</p>{_bars(il["bins"], "Students by IELTS band")}</div></div>
<p class="s">Best score of each current student and graduate who took the test, to date. In addition, {cf["n"]} students hold a national CEFR certificate in English: {cefr}.</p>
<h2>National subject certificates</h2><p>State examinations set and marked outside the school and used in university admission. A+ is 70 points or more, A&nbsp;65, B+&nbsp;60, B&nbsp;55, C+&nbsp;50, C&nbsp;46; below 46 no certificate is given. <b>{M["natPeople"]} students</b> hold at least one; the best result in each subject is counted.</p>
{_tbl([("Subject", "l")] + [(x, "c") for x in LV] + [("Total", "r")], nat, "nt", True, "National subject certificates by level")}
<div class="two"><div><h2>Graduates</h2>{_tbl([("Class of", "l"), ("Graduates", "r"), ("University", "r"), ("College", "r"), ("Continuing", "r")], gr, "b1", True, "Graduates by year")}<p class="s">Enrolled in the autumn after graduation.</p></div>
<div><h2>Where the Class of {last["y"]} went</h2>{_tbl([("University", "l"), ("Students", "r")], last["to"], cap="Universities")}</div></div>
<h2>Fields of study, Class of {last["y"]}</h2><div class="fl">{fields}</div>
<h2>Offers from universities abroad</h2><p class="s">{M["offersN"]} offers to {M["offersPeople"]} students of the Class of {", ".join(map(str, M["offersYears"]))}.</p>
{_tbl([("University", "l"), ("Country", "l"), ("Program", "l"), ("Offer", "l")], M["offers"], "of", cap="Offers from universities abroad")}
<div class="two"><div><h2>External assessment, grade 11</h2>{_tbl([(M["chsb"]["y"], "l"), ("Students", "r"), ("5", "r"), ("4", "r"), ("3", "r"), ("2", "r")], M["chsb"]["rows"], cap="External assessment")}<p class="s">State assessment (ChSB), set and marked outside the school.</p></div>
<div><h2>Olympiads</h2><ul class="ol">{ol}</ul></div></div>
<section class="ct"><h2>Contact for universities</h2><p><b>{e(F["counselor"])}, {e(F["counselor_role"])}</b></p><p><a href="mailto:{F["email"]}">{F["email"]}</a> · {F["phone"]}</p><p>Director: {e(F["director"])}</p></section></main>
<footer><div class="in">{SCHOOL} · School Profile {YEAR} · figures as of {_day(M["asof"])}</div></footer>"""


def build(root, domain="https://kegeyliqm.uz/"):
    out = _head(domain) + body() + "</body></html>"
    os.makedirs(os.path.join(root, "school-profile"), exist_ok=True)
    open(os.path.join(root, "school-profile", "index.html"), "w", encoding="utf-8").write(INFO.fit(out))
    return out
