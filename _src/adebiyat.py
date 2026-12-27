# Karakalpak literature (adebiyat/): whole books to read on the site. Build alias LIT, prefix `lt2-`, own <style> below, not in the menu (opened from Resources, tab Books, and from the home page block home()).
# A book = a row in BOOKS + _src/data/adebiyat/<file>.json: chapters {id, t title, p page in the printed book, n source note, b blocks}; a block is a paragraph, a list (one stanza, line by line), {img, w, h} (a drawing of the book) or "*" (a break).
# A book printed in Latin letters has la=True: no Cyrillic switch. Optional: short = name in the breadcrumbs, note = own source note, and "img" in a chapter (1280 x 853 webp in photos/adebiyat/ + a small copy t<name>.webp of 240 x 160; drawn with AI: say so in the note).
# The other texts are kept in Cyrillic, as printed, proofread against the scan; Latin is made here by latin() = the rules of files/kitap/latin.js (2016): change both, the unit test compares them.
# ONLY books whose owner gave permission in writing or that are out of copyright; the owner of the site does not want a permission line on the page (27 Dec 2026). The text itself is Karakalpak in all four languages of the site,
# so only the Karakalpak copy goes to search engines (SAME in build.py).
# TRANSLATIONS: _src/data/adebiyat/<file>.tr.json = {chapter id: {en|uz|ru: {t, b, n?}}}, b block for block like the original (a drawing = the same object). A chapter that is there in all three
# languages gets real pages in four languages for search engines (it leaves SAME by itself); a book page leaves SAME when every chapter is translated. tt = the book's title in four languages.
import html as _html, json, os, re
import heroplay as HPV

L = lambda a, b, c, d: (a, b, c, d)
e = _html.escape
SUB = "adebiyat/"
NAME = L("Qaraqalpaq ádebiyatı", "Karakalpak literature", "Qoraqalpoq adabiyoti", "Каракалпакская литература")
DESC = L("Qaraqalpaqsha kitaplardıń tolıq teksti latın hám kirill jazıwında: oqıń, izleń, sabaqta paydalanıń. Biypul.",
         "Whole Karakalpak books to read online, in Latin and Cyrillic letters. Free.",
         "Qoraqalpoqcha kitoblarning to‘liq matni lotin va kirill yozuvida. Bepul.",
         "Полные тексты каракалпакских книг онлайн, на латинице и кириллице. Бесплатно.")

_M = dict(zip("аәбвгғдеёжзийкқлмнңоөпрстуүўфхҳцчшщъыьэюяі", "a á b v g ǵ d e yo j z i y k q l m n ń o ó p r s t u ú w f x h c ch sh sh _ ı _ e yu ya i".replace("_", "").split(" ")))


def _up(s):
    return {"ı": "Í", "i": "I"}.get(s, s.upper())


def _word(m):
    w, o = m.group(0), ""
    if not re.search("[\u0400-\u04ff]", w):
        return w
    for i, c in enumerate(w):
        l, was = c.lower(), w[i - 1].lower() if i else ""
        t = _M.get(l)
        if t is None:
            o += c
            continue
        if was and was in "ьъ" and l in "ео":
            t = "y" + t
        if c != l:
            big = lambda x: x != x.lower()
            t = _up(t) if len(t) < 2 else _up(t) if (i + 1 < len(w) and big(w[i + 1])) or (i + 1 == len(w) and i and big(w[i - 1])) else _up(t[0]) + t[1:]
        o += t
    return o


def latin(s):
    return re.sub(r"[^\W\d_]+", _word, s)


BOOKS = [dict(slug="berdaq-apsanalar", file="berdaq-apsanalar.json", year="1997",
              tt=L("", "Legends, folk stories and true tales about the poet Berdaq", "Shoir Berdaq haqida afsonalar, rivoyatlar va haqiqatlar", "Легенды, предания и правдивые истории о поэте Бердахе"),
              ts=L("", "Stories about Berdaq", "Berdaq haqida rivoyatlar", "Предания о Бердахе"),
              t="Бердақ шайыр ҳаққында легендалар, әпсаналар ҳәм ҳақыйқатлықлар", by="Ә. Пахратдинов, К. Пахратдинов", pub="Нөкис, “Билим” баспасы",
              ded="Бердақ шайырдың 170 жыллық мерекесине арналған.",
              about=L("Berdaq shayır haqqında el awzınan jazıp alınǵan ápsanalar: onıń jer menen sóylesiwi, toylardaǵı qosıqları, Qulen bolıstı sózde jeńgeni hám qazaq elinde ataǵı shıqqanı.",
                      "Folk stories about the poet Berdaq, written down as people told them: how he spoke with the land, sang at weddings, outwitted the governor Qulen and became famous among the Kazakhs.",
                      "Shoir Berdaq haqida el og‘zidan yozib olingan rivoyatlar: yer bilan suhbati, to‘ylardagi qo‘shiqlari, Qulen bo‘lisni yenggani va qozoqlar orasida shuhrat qozongani.",
                      "Народные предания о поэте Бердахе, записанные со слов людей: как он говорил с землёй, пел на свадьбах, перехитрил волостного Кулена и прославился среди казахов.")),
         dict(slug="xaliq-ertekleri", file="xaliq-ertekleri.json", year="2018", la=True, short="Xalıq ertekleri",
              tt=L("Qaraqalpaq xalıq ertekleri", "Karakalpak folk tales", "Qoraqalpoq xalq ertaklari", "Каракалпакские народные сказки"),
              t="Qaraqalpaq xalıq ertekleri", by="Qaraqalpaq folklorı", byt=L("", "Karakalpak folklore", "Qoraqalpoq folklori", "Каракалпакский фольклор"), pub="Nókis, «Bilim» baspası",
              about=L("Qıyalıy, turmıslıq hám haywanatlar haqqındaǵı 32 ertek, hárbiri súwreti menen: Aldar kóse, Jartıbas, túlki menen bódene, altın aydarlı qız hám basqalar.",
                      "32 Karakalpak folk tales of magic, everyday life and animals, each with a picture: Aldar Kóse, Jartıbas, the fox and the quail, the girl with golden hair and others.",
                      "Sehrli, maishiy va hayvonlar haqidagi 32 ta ertak, har biri rasmi bilan: Aldar ko‘sa, Jartibas, tulki bilan bedana, oltin kokilli qiz va boshqalar.",
                      "32 каракалпакские сказки: волшебные, бытовые и о животных, каждая с картинкой. Алдар косе, Жартыбас, лиса и перепёлка, златокосая девушка и другие."),
              note=L("Tekst 2018-jılǵı kitaptan alındı hám skan menen betpe-bet salıstırıldı. Anıq baspa qáteleri dúzetildi. Aq-qara súwretler kitaptan alındı, reńli súwretler jasalma intellekt járdeminde salındı. Qáte kórseńiz, bizge jazıń.",
                     "The text was taken from the 2018 book and compared with its scan page by page. Clear misprints were corrected. The black-and-white drawings are from the book; the colour pictures were made with AI. If you see a mistake, please write to us.",
                     "Matn 2018-yilgi kitobdan olindi va skan bilan betma-bet solishtirildi. Aniq bosma xatolar tuzatildi. Oq-qora rasmlar kitobdan olindi, rangli rasmlar sun’iy intellekt yordamida chizildi. Xato ko‘rsangiz, bizga yozing.",
                     "Текст взят из книги 2018 года и сверен со сканом страница за страницей. Явные опечатки исправлены. Чёрно-белые рисунки взяты из книги, цветные картинки сделаны с помощью ИИ. Если заметите ошибку, напишите нам.")),
         dict(slug="berdaq-shejire", file="berdaq-shejire.json", year="2021", short="Бердақтың «Шежире»си",
              tt=L("", "Berdaq’s poem “Shejire” and the history of the Karakalpaks", "Berdaqning «Shejire» dostoni va qoraqalpoqlar tarixi", "Поэма Бердаха «Шежире» и история каракалпаков"),
              ts=L("", "Berdaq’s “Shejire”", "Berdaqning «Shejire»si", "«Шежире» Бердаха"),
              t="Бердақтың «Шежире» дәстаны ҳәм қарақалпақлар тарийхы", by="Сағынбай Ибрагимов", pub="Нөкис, «Билим» баспасы",
              about=L("Shayır Saǵınbay Ibragimovtıń etnotariyxıy essesi: Berdaqtıń «Shejire» dástanı tiykarında qaraqalpaq xalqınıń qáliplesiwi, urıwlardıń shıǵısı hám atamaları haqqında.",
                      "An essay on ethnic history by the poet Saǵınbay Ibragimov: how the Karakalpak people formed and where its tribes and their names come from, read through Berdaq’s poem “Shejire” (The Genealogy).",
                      "Shoir Sag‘inbay Ibragimovning etnotarixiy essesi: Berdaqning «Shejire» dostoni asosida qoraqalpoq xalqining shakllanishi, urug‘larning kelib chiqishi va nomlari haqida.",
                      "Этноисторическое эссе поэта Сагынбая Ибрагимова: как сложился каракалпакский народ, откуда произошли его роды и их названия, на основе поэмы Бердаха «Шежире» («Родословная»)."),
              note=L("Tekst 2021-jılǵı kitaptıń elektron nusqasınan alındı. Anıq baspa qáteleri dúzetildi. Uzın epizodlar oqıwǵa qolaylı bolıwı ushın sayt tárepinen bólimlerge bólindi. Qáte kórseńiz, bizge jazıń.",
                     "The text was taken from the electronic copy of the 2021 book. Clear misprints were corrected. The long episodes were divided into parts by this site, to make reading easier. If you see a mistake, please write to us.",
                     "Matn 2021-yilgi kitobning elektron nusxasidan olindi. Aniq bosma xatolar tuzatildi. Uzun epizodlar o‘qishga qulay bo‘lishi uchun sayt tomonidan qismlarga bo‘lindi. Xato ko‘rsangiz, bizga yozing.",
                     "Текст взят из электронной копии книги 2021 года. Явные опечатки исправлены. Длинные эпизоды разделены на части сайтом, чтобы было удобнее читать. Если заметите ошибку, напишите нам."))]
_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "adebiyat")
for _b in BOOKS:
    _b["ch"] = json.load(open(os.path.join(_D, _b["file"]), encoding="utf-8"))
    _b["sub"] = SUB + _b["slug"] + "/"
    _f = os.path.join(_D, _b["file"].replace(".json", ".tr.json"))
    _tr = json.load(open(_f, encoding="utf-8")) if os.path.exists(_f) else {}
    assert not set(_tr) - {c["id"] for c in _b["ch"]}, "a translation of an unknown chapter"
    for _c in _b["ch"]:
        _x = _tr.get(_c["id"]) or {}
        _c["tr"] = [None] + [_x[l] for l in ("en", "uz", "ru")] if _x else None   # the order of the site: kaa, en, uz, ru
        for _y in (_c["tr"] or [])[1:]:   # nothing may be missing
            assert _y["t"] and [type(z) for z in _y["b"]] == [type(z) for z in _c["b"]] and all(_y["b"]), _c["id"]
# A video of a story: (book, chapter) -> (YouTube id, picture 1280 x 720 = a frame of it). Shown above the text of that chapter and on the book's page; it opens in the window of heroplay.py, YouTube is loaded only after a press.
VIDEOS = {("berdaq-apsanalar", "qulen"): ("pGk78RL5Ea0", "photos/adebiyat/berdaq-video.webp")}
_BY = {b["sub"]: (b, None) for b in BOOKS} | {b["sub"] + c["id"] + "/": (b, k) for b in BOOKS for k, c in enumerate(b["ch"])}
PSUBS = list(_BY)            # one book, one chapter
SUBS = [SUB] + PSUBS
# the same text in every language: a chapter without a translation, a book that is not translated whole
SAME = {s for s, (b, k) in _BY.items() if not (all(c["tr"] for c in b["ch"]) if k is None else b["ch"][k]["tr"])}


def _tr(c, i):
    """the translated chapter {t, b} for this language of the site, or None"""
    return c["tr"][i] if i and c["tr"] else None


LG = ("kaa", "en", "uz", "ru")


def btitle(b, i):   # a book's title in the language of the page
    return b["tt"][i] if i else latin(b["t"])


def _orig(b, i):   # the Karakalpak title under the translated one
    return f'<i lang="kaa">{e(latin(b["t"]))}</i>' if i else ""


def _by(b, i):
    x = i and b.get("byt")
    return f'<span lang="{LG[i] if x else "kaa"}">{e(x[i] if x else latin(b["by"]))}, {b["year"]}</span>'


def _in(b, i):   # which language the text of the book is in
    return "" if not i else T["full"][i] if all(c["tr"] for c in b["ch"]) else T["lang"][i]


def name(sub, i):
    if sub == SUB:
        return NAME[i]
    b, k = _BY[sub]
    if k is None:
        return btitle(b, i)
    x = _tr(b["ch"][k], i)
    return x["t"] if x else latin(b["ch"][k]["t"])


def desc(sub, i):
    if sub == SUB:
        return DESC[i]
    b, k = _BY[sub]
    if k is None:
        return b["about"][i]
    y = _tr(b["ch"][k], i)
    bl = (y or b["ch"][k])["b"]
    x = next((x for x in bl if isinstance(x, str) and len(x) > 60), None) or " ".join(sum((x for x in bl if isinstance(x, list)), []))
    x = x if y else latin(x)
    return e(x if len(x) < 155 else x[:155].rsplit(" ", 1)[0] + "…").replace("“", "«").replace("”", "»")


def crumbs(sub, i, h):
    """links between Home and this page"""
    if sub == SUB:
        return ""
    b, k = _BY[sub]
    a = [(h(SUB), NAME[i])] + ([(h(b["sub"]), (b.get("ts") or b["tt"])[i] if i else latin(b.get("short") or "Бердақ ҳаққында әпсаналар"))] if k is not None else [])
    return "".join(f'<a href="{u}">{e(n)}</a> <span aria-hidden="true">›</span> ' for u, n in a)


T = {
 "vid": L("Multfilmdi kóriw (inglis tilinde)", "Watch the cartoon (in English)", "Multfilmni ko‘rish (ingliz tilida)", "Смотреть мультфильм (на английском)"),
 "vidt": L("Usı ápsananı oqıń:", "Read this story in Karakalpak:", "Shu rivoyatni qoraqalpoqcha o‘qing:", "Читать это предание на каракалпакском:"),
 "vidr": L("", "Read this story:", "Shu rivoyatni o‘qing:", "Читать это предание:"),
 "lead": L("Bul bólimde qaraqalpaqsha kitaplardıń tolıq teksti jıynaladı. Kitap skannan oqıladı, betpe-bet tekseriledi hám latın jazıwına ótkeriledi. Qálesesiz kirillshe oqıń.",
           "Whole Karakalpak books, collected here to read. Each one is read from a scan, checked page by page and turned into Latin letters. You can switch to Cyrillic.",
           "Bu bo‘limda qoraqalpoqcha kitoblarning to‘liq matni yig‘iladi. Kitob skandan o‘qiladi, betma-bet tekshiriladi va lotin yozuviga o‘tkaziladi. Xohlasangiz, kirillcha o‘qing.",
           "Здесь собираются полные тексты каракалпакских книг. Книга распознаётся со скана, проверяется страница за страницей и переводится на латиницу. Можно читать и на кириллице."),
 "more": L("Sizde siyrek ushırasatuǵın qaraqalpaqsha kitap bar ma? Avtordıń yamasa baspanıń ruqsatı bolsa, bizge jazıń.", "Do you have a rare Karakalpak book? If its author or publisher agrees, write to us.",
           "Sizda noyob qoraqalpoqcha kitob bormi? Muallif yoki nashriyot ruxsati bo‘lsa, bizga yozing.", "У вас есть редкая каракалпакская книга? Если автор или издательство согласны, напишите нам."),
 "write": L("Baylanıs", "Contact", "Bog‘lanish", "Контакты"),
 "start": L("Oqıwdı baslaw", "Start reading", "O‘qishni boshlash", "Начать читать"), "cont": L("Dawam etiw", "Continue reading", "Davom etish", "Продолжить чтение"),
 "toc": L("Mazmunı", "Contents", "Mundarija", "Содержание"), "n": L("{n} bólim", "{n} chapters", "{n} bo‘lim", "глав: {n}"),
 "prev": L("Aldınǵı", "Previous", "Oldingi", "Назад"), "next": L("Keyingi", "Next", "Keyingi", "Дальше"),
 "abc": L("Jazıw", "Letters", "Yozuv", "Письменность"), "la": L("Latın", "Latin", "Lotin", "Латиница"), "cy": L("Kirill", "Cyrillic", "Kirill", "Кириллица"),
 "src": L("Derek", "Source", "Manba", "Источник"), "pg": L("{n}-bet", "p. {n}", "{n}-bet", "с. {n}"),
 "lang": L("", "The text is in Karakalpak.", "Matn qoraqalpoq tilida.", "Текст на каракалпакском языке."),
 "full": L("", "You can read it in English.", "Uni o‘zbekcha o‘qish mumkin.", "Можно читать на русском."),
 "part": L("", "Translated into English so far: {n} of {m}. The other texts are in Karakalpak.", "Hozircha o‘zbekchaga tarjima qilingani: {m} tadan {n} tasi. Qolgan matnlar qoraqalpoq tilida.", "Пока переведено на русский: {n} из {m}. Остальные тексты на каракалпакском языке."),
 "orig": L("", "Read the Karakalpak original", "Qoraqalpoqcha asl matnni o‘qish", "Читать оригинал на каракалпакском"),
 "note": L("Tekst 1997-jılǵı kitaptan alındı hám skan menen salıstırıldı. Anıq baspa qáteleri dúzetildi, sózlerdiń jazılıwı kitaptaǵıday qaldırıldı. Qáte kórseńiz, bizge jazıń.",
           "The text was taken from the 1997 book and compared with its scan. Clear misprints were corrected; the spelling of words is as in the book. If you see a mistake, please write to us.",
           "Matn 1997-yilgi kitobdan olindi va skan bilan solishtirildi. Aniq bosma xatolar tuzatildi, so‘zlarning yozilishi kitobdagidek qoldirildi. Xato ko‘rsangiz, bizga yozing.",
           "Текст взят из книги 1997 года и сверен со сканом. Явные опечатки исправлены, написание слов оставлено как в книге. Если заметите ошибку, напишите нам."),
}


def _blocks(c, f):
    o = []
    for x in c["b"]:
        if isinstance(x, dict):   # a drawing of the printed book, at its place in the text
            o.append(f'<figure class="lt2-fig bk"><img src="/{x["img"]}" alt="" width="{x["w"]}" height="{x["h"]}" loading="lazy"></figure>')
            continue
        o.append('<p class="lt2-br" aria-hidden="true">* * *</p>' if x == "*" else f'<p class="lt2-v">{"<br>".join(e(f(y)) for y in x)}</p>' if isinstance(x, list) else f"<p>{e(f(x))}</p>")
    if c.get("n"):
        o.append(f'<p class="lt2-src">{e(f(c["n"]))}</p>')
    return "".join(o)


def _abc(i, b):
    return "" if b.get("la") else f'<div class="lt2-abc" role="group" aria-label="{e(T["abc"][i])}"><button type="button" data-abc="la" aria-pressed="true">{e(T["la"][i])}</button><button type="button" data-abc="cy" aria-pressed="false">{e(T["cy"][i])}</button></div>'


def _two(b, s):
    return f"<span>{e(s)}</span>" if b.get("la") else f'<span data-la>{e(latin(s))}</span><span data-cy hidden>{e(s)}</span>'


def _ttl(b, c, i):   # a chapter's title in a list or a link
    x = _tr(c, i)
    return f'<span lang="{("kaa", "en", "uz", "ru")[i]}">{e(x["t"])}</span>' if x else _two(b, c["t"])


def _img(c, load):   # in the contents list the small copy, t<name>.webp
    if load == "lazy":
        d, n = c["img"].rsplit("/", 1)
        return f'<img src="/{d}/t{n}" alt="" width="240" height="160" loading="lazy">'
    return f'<img src="/{c["img"]}" alt="" width="1280" height="853" loading="eager">'


def _fig(c):
    return f'<figure class="lt2-fig">{_img(c, "eager")}</figure>' if c.get("img") else ""


def _video(b, c, i, link=""):
    v = VIDEOS.get((b["slug"], c["id"]))
    if not v:
        return ""
    cap = f'<figcaption>{e(T["vidr" if _tr(c, i) else "vidt"][i])} <a href="{link}">{_ttl(b, c, i)}</a></figcaption>' if link else ""
    return f'<figure class="lt2-fig lt2-vid"><div><img src="/{v[1]}" alt="" width="1280" height="720" loading="eager">{HPV.button(i, v[0], T["vid"])}</div>{cap}</figure>{HPV.dialog(i, T["vid"])}'


def body(sub, i, h):
    if sub == SUB:
        rows = "".join(f'<li><a href="{h(b["sub"])}"><b lang="{LG[i]}">{e(btitle(b, i))}</b>{_orig(b, i)}{_by(b, i)}</a><p>{e(b["about"][i])}{" " + _in(b, i) if i else ""}</p></li>' for b in BOOKS)
        return f'{CSS}<div class="lt2"><p class="lt2-lead">{e(T["lead"][i])}</p><ul class="lt2-books">{rows}</ul><p class="lt2-more">{e(T["more"][i])} <a href="{h("contact/")}">{e(T["write"][i])}</a></p></div>'
    b, k = _BY[sub]
    if k is None:
        both = lambda s: f"<span>{e(s)}</span>" if b.get("la") else f'<span data-la>{e(latin(s))}</span><span data-cy hidden>{e(s)}</span>'
        toc = "".join(f'<li><a href="{h(b["sub"] + c["id"] + "/")}" data-id="{c["id"]}"{" class=pic" if c.get("img") else ""}>{_img(c, "lazy") if c.get("img") else ""}<span>{_ttl(b, c, i)}</span><small>{T["pg"][i].format(n=c["p"])}</small></a></li>' for c in b["ch"])
        done = sum(bool(c["tr"]) for c in b["ch"])
        note = "" if not i or done == len(b["ch"]) else f'<p class="lt2-perm">{e(T["part"][i].format(n=done, m=len(b["ch"])) if done else T["lang"][i])}</p>'
        first = h(b["sub"] + b["ch"][0]["id"] + "/")
        vid = next((_video(b, c, i, h(b["sub"] + c["id"] + "/")) for c in b["ch"] if (b["slug"], c["id"]) in VIDEOS), "")   # one per page
        return (f'{CSS}<div class="lt2" data-book="{b["slug"]}"><p class="lt2-by" lang="kaa">{both(b["t"]) + "<br>" if i else ""}{both(b["by"])}<br>{both(b["pub"])}, {b["year"]}</p><p class="lt2-lead">{e(b["about"][i])}</p>'
                f'{note}<p><a class="lt2-go" href="{first}" data-cont="{e(T["cont"][i])}">{e(T["start"][i])}</a></p>{vid}'
                f'<div class="lt2-hd"><h2>{e(T["toc"][i])}</h2>{_abc(i, b) if not i or done < len(b["ch"]) else ""}</div><ol class="lt2-toc" lang="kaa">{toc}</ol><p class="lt2-src">{e((b.get("note") or T["note"])[i])} <a href="{h("contact/")}">{e(T["write"][i])}</a></p></div><script>{JS}</script>')
    c, n = b["ch"][k], len(b["ch"])
    go = lambda j, r, w: f'<a class="{r}" rel="{r}" href="{h(b["sub"] + b["ch"][j]["id"] + "/")}"><small>{e(T[w][i])}</small>{_ttl(b, b["ch"][j], i)}</a>' if 0 <= j < n else "<span></span>"
    y = _tr(c, i)
    if y:
        lg = ("kaa", "en", "uz", "ru")[i]
        return (f'{CSS}<div class="lt2" data-book="{b["slug"]}" data-ch="{c["id"]}"><div class="lt2-bar"><p>{e(b["tt"][i])}, {b["year"]}. {k + 1} / {n}</p><p><a href="/{sub}" hreflang="kaa">{e(T["orig"][i])}</a></p></div>'
                f'{_fig(c)}{_video(b, c, i)}<article class="lt2-text" lang="{lg}">{_blocks(y, str)}</article>'
                f'<nav class="lt2-nav" lang="kaa">{go(k - 1, "prev", "prev")}<a class="all" lang="{lg}" href="{h(b["sub"])}">{e(T["toc"][i])}</a>{go(k + 1, "next", "next")}</nav></div><script>{JS}</script>')
    return (f'{CSS}<div class="lt2" data-book="{b["slug"]}" data-ch="{c["id"]}" data-tla="{e(latin(c["t"]))}" data-tcy="{e(c["t"])}"><div class="lt2-bar"><p lang="kaa">{e(latin(b["by"]))}, {b["year"]}. {k + 1} / {n}</p>{_abc(i, b)}</div>'
            f'{_fig(c)}{_video(b, c, i)}<article class="lt2-text" lang="kaa-Latn" data-la>{_blocks(c, latin)}</article>{"" if b.get("la") else "<template>" + _blocks(c, str) + "</template>"}'
            f'<nav class="lt2-nav" lang="kaa">{go(k - 1, "prev", "prev")}<a class="all" href="{h(b["sub"])}">{e(T["toc"][i])}</a>{go(k + 1, "next", "next")}</nav></div><script>{JS}</script>')


# The block on the home page (after "School life", HOME_ID): the newest three books by themselves + one tale with its picture (HOME_TALE = slug, chapter, small copy of its picture 880 x 586).
HOME_ID, HOME_MAX = "adebiyat-home", 3
HOME_TALE = ("xaliq-ertekleri", "qara-atli-bala", "photos/adebiyat/ertekler/h02.webp")
HT = {"p": L("Qaraqalpaqsha kitaplardıń tolıq teksti: ápsanalar, ertekler, xalqımızdıń tariyxı. Saytta biypul oqıń.",
             "Whole books in Karakalpak: legends, folk tales and the history of our people. Free to read here.",
             "Qoraqalpoqcha kitoblarning to‘liq matni: rivoyatlar, ertaklar, xalqimiz tarixi. Saytda bepul o‘qing.",
             "Полные тексты каракалпакских книг: предания, сказки, история нашего народа. Читайте на сайте бесплатно."),
      "all": L("Barlıq kitaplar", "All books", "Barcha kitoblar", "Все книги"),
      "tale": L("«{t}» ertegin oqıń", "Read the tale “{t}”", "«{t}» ertagini o‘qing", "Читать сказку «{t}»")}


def home(i, h):
    slug, ch, pic = HOME_TALE
    b = next(b for b in BOOKS if b["slug"] == slug)
    c = next(c for c in b["ch"] if c["id"] == ch)
    rows = "".join(f'<li><a href="{h(x["sub"])}" lang="{LG[i]}">{e(btitle(x, i))}</a><p>{_orig(x, i)}{_by(x, i)}</p></li>' for x in BOOKS[::-1][:HOME_MAX])
    return (f'{HOME_CSS}<section id="{HOME_ID}" class="band"><div class="wrap"><div class="lt2h-top"><a class="lt2h-pic" href="{h(b["sub"] + ch + "/")}"><img src="/{pic}" alt="" width="880" height="586" loading="lazy">'
            f'<span>{e(HT["tale"][i].format(t=(_tr(c, i) or {}).get("t") or latin(c["t"])))}</span></a><div><h2>{e(NAME[i])}</h2><p class="lt2h-p">{e(HT["p"][i])}</p><p class="lt2h-all"><a href="{h(SUB)}">{e(HT["all"][i])}</a></p></div></div>'
            f'<ul class="lt2h-b">{rows}</ul></div></section>')


HOME_CSS = """<style>
.lt2h-top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,5vw,64px);align-items:center}.lt2h-top h2{margin:0 0 12px}
.lt2h-pic{display:block;color:var(--teal);font-weight:600;text-decoration:none}.lt2h-pic img{display:block;width:100%;height:auto;border-radius:6px;margin-bottom:10px}.lt2h-pic:hover span,.lt2h-b a:hover{text-decoration:underline;text-underline-offset:3px}
.lt2h-p{font-size:18px;line-height:1.55;margin:0 0 14px;max-width:46ch}.lt2h-all{margin:0}.lt2h-all a{display:inline-block;padding:10px 0;font-weight:600;color:var(--teal);text-underline-offset:3px}
.lt2h-b{list-style:none;margin:32px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 32px}.lt2h-b li{border-top:1px solid var(--line);padding:16px 0 0}.lt2h-b a{display:block;font-weight:700;font-size:18px;line-height:1.35;color:var(--ink);text-decoration:none}.lt2h-b p{margin:6px 0 0;color:var(--soft);font-size:15.5px;line-height:1.45}.lt2h-b i,.lt2h-b p span{display:block;font-style:normal}
@media(max-width:760px){.lt2h-top{grid-template-columns:minmax(0,1fr);gap:18px}.lt2h-top>div{order:-1}.lt2h-b{grid-template-columns:minmax(0,1fr);margin-top:22px}.lt2h-b li{padding:14px 0}}
</style>"""


JS = """(function(){var R=document.querySelector('.lt2'),K='kq-lit-abc',B='kq-lit-'+R.dataset.book,S={g:function(k){try{return localStorage.getItem(k)}catch(e){return null}},s:function(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
var A=R.querySelector('article'),T=R.querySelector('template'),H=document.querySelector('.pagehead h1'),la=A&&A.innerHTML;
function set(c){var cy=c==='cy';R.querySelectorAll('[data-abc]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.abc===c))});R.querySelectorAll('span[data-la]').forEach(function(x){x.hidden=cy});R.querySelectorAll('span[data-cy]').forEach(function(x){x.hidden=!cy});
if(A){A.innerHTML=cy?T.innerHTML:la;A.lang=cy?'kaa-Cyrl':'kaa-Latn';if(H)H.textContent=cy?R.dataset.tcy:R.dataset.tla}}
R.querySelectorAll('[data-abc]').forEach(function(b){b.onclick=function(){S.s(K,b.dataset.abc);set(b.dataset.abc)}});if(S.g(K)==='cy'&&R.querySelector('[data-abc]'))set('cy');
if(R.dataset.ch)S.s(B,R.dataset.ch);else{var at=S.g(B),l=at&&R.querySelector('.lt2-toc [data-id="'+at.replace(/[^a-z0-9-]/g,'')+'"]'),g=R.querySelector('.lt2-go');if(l&&l!==R.querySelector('.lt2-toc a')){g.href=l.href;g.textContent=g.dataset.cont;l.setAttribute('aria-current','true')}}})();"""

CSS = """<style>
@font-face{font-family:"KT Serif";src:url(/files/kitap/PTF55F.woff2) format("woff2");font-display:swap}
@font-face{font-family:"KT Serif";src:url(/files/kitap/PTF75F.woff2) format("woff2");font-weight:700;font-display:swap}
.lt2{--lt2:"KT Serif",Georgia,serif;max-width:720px}.lt2 [hidden]{display:none!important}
.lt2-lead{font:400 20px/1.6 var(--lt2);color:var(--ink);margin:0 0 20px}.lt2-by{font-size:17px;line-height:1.55;color:var(--soft);margin:0 0 18px}.lt2-perm{color:var(--soft);margin:0 0 22px}
.lt2-books{list-style:none;margin:30px 0;padding:0;border-bottom:1px solid var(--line)}.lt2-books li{border-top:1px solid var(--line);padding:22px 0}.lt2-books b{display:block;font:700 25px/1.25 var(--lt2);color:var(--teal);text-wrap:balance}.lt2-books a{text-decoration:none}.lt2-books a:hover b{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1.5px}.lt2-books a span,.lt2-books i{display:block;color:var(--soft);margin-top:6px}.lt2-books i{font-style:normal;font-size:16px;line-height:1.4}.lt2-books p{margin:10px 0 0;line-height:1.55}
.lt2-go{display:inline-block;background:var(--teal);color:#fff;font-weight:600;padding:12px 22px;border-radius:4px;text-decoration:none}.lt2-go:hover{background:#084a5e;color:#fff}
.lt2-hd,.lt2-bar{display:flex;align-items:end;justify-content:space-between;gap:12px;flex-wrap:wrap;border-bottom:1px solid var(--line)}.lt2-hd{margin-top:40px}.lt2-hd h2{font:700 25px/1.2 var(--lt2);margin:0 0 10px}.lt2-bar{margin-bottom:26px}.lt2-bar p{margin:0 0 10px;color:var(--soft);font-size:15.5px}
.lt2-abc{display:flex;gap:4px}.lt2-abc button{font:inherit;font-size:15.5px;background:none;border:0;border-radius:0;border-bottom:3px solid transparent;margin-bottom:-1px;padding:10px 12px 8px;min-height:44px;color:var(--soft);cursor:pointer}.lt2-abc button:hover{color:var(--teal)}.lt2-abc [aria-pressed=true]{color:var(--ink);font-weight:600;border-color:var(--red)}
.lt2-toc{list-style:none;counter-reset:c;margin:0;padding:0}.lt2-toc li{counter-increment:c;border-bottom:1px solid var(--line)}.lt2-toc a{display:grid;grid-template-columns:2em 1fr auto;gap:8px;padding:13px 0;text-decoration:none;color:var(--ink);line-height:1.4}.lt2-toc a:before{content:counter(c);color:var(--soft)}.lt2-toc a:hover>span{color:var(--teal);text-decoration:underline;text-underline-offset:3px}.lt2-toc small{color:var(--soft);font-size:14.5px;white-space:nowrap}.lt2-toc [aria-current]{font-weight:600}
.lt2-text{font:400 20px/1.68 var(--lt2);color:var(--ink);overflow-wrap:break-word}.lt2-text p{margin:0 0 .85em}.lt2-text .lt2-v{margin:1.2em 0 1.2em clamp(16px,8vw,72px);line-height:1.55}.lt2-text .lt2-br{text-align:center;color:var(--soft);letter-spacing:.3em;margin:1.6em 0}
.lt2-fig{margin:0 0 26px}.lt2-fig img{display:block;width:100%;max-width:720px;height:auto;border-radius:6px}.lt2-fig.bk{margin:26px 0}.lt2-fig.bk img{width:auto;max-width:min(100%,420px);max-height:560px;margin:0 auto;border-radius:4px}.lt2-toc a.pic{grid-template-columns:2em 108px 1fr auto;align-items:center;gap:12px;padding:10px 0}.lt2-toc img{display:block;width:108px;height:72px;object-fit:cover;border-radius:4px}
.lt2-vid>div{position:relative;--hx:14px}p+.lt2-vid{margin-top:32px}.lt2-vid figcaption{margin-top:10px;color:var(--soft);line-height:1.5}.lt2-vid figcaption a{color:var(--teal)}
.lt2-src{font-size:15.5px;line-height:1.55;color:var(--soft);margin:26px 0 0}.lt2-text .lt2-src{border-top:1px solid var(--line);padding-top:12px}.lt2-more{color:var(--soft)}
.lt2-nav{display:grid;grid-template-columns:1fr auto 1fr;gap:18px;border-top:1px solid var(--line);margin-top:40px;padding-top:18px;align-items:start}.lt2-nav a{color:var(--teal);line-height:1.4}.lt2-nav small{display:block;color:var(--soft);margin-bottom:3px}.lt2-nav a.prev,.lt2-nav a.next{text-decoration:none}.lt2-nav a.prev:hover span,.lt2-nav a.next:hover span{text-decoration:underline;text-underline-offset:3px}.lt2-nav .next{text-align:right}
@media(max-width:620px){.lt2-text{font-size:18.5px}.lt2-toc a.pic{grid-template-columns:1.6em 84px 1fr auto}.lt2-toc img{width:84px;height:56px}.lt2-nav{grid-template-columns:1fr 1fr}.lt2-nav .all{grid-column:1/-1;grid-row:2;text-align:center;padding:8px}}
</style>"""
