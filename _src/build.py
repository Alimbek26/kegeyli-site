#!/usr/bin/env python3
import datetime as _dt
"""Builds the 4-language school website.
Run from the repository root:  python3 _src/build.py
Main language (site root) = Karakalpak. Others live in /en/, /uz/, /ru/.
Edit texts in _src/texts.py, then run this script again.
"""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from texts import T, ORDER, MAIN
import certcount as CCT
# the certificate figure (3rd result tile) follows the portal's student certificates, not a typed number
for _k, _l in enumerate(ORDER):
    T[_l]["results"][2] = (str(CCT.TOTAL), CCT.LABEL[_k])
import partners as PT
import about as AU
import news as NW
import ytpost as YTP
import study as STD
import achieve as ACH
# the IELTS / SAT line of the same list: graduates with IELTS and students with 1200+ in the SAT, counted from the certificates
for _l in ORDER:
    _n = dict(g=sum(c["ielts"] for c in ACH.G.CERTS.values()), s=sum(x["total"] >= 1200 for x in ACH.SAT))
    T[_l]["results"][3] = tuple(x.format(**_n) for x in T[_l]["results"][3])
import canteen as CN
import bell as BL
import ann as ANN
import results as RS
import heads as HD
import stafflive as STF
STF.photos()   # before anything looks for a photo
import tprofile as TP
import attendance as ATT
import seminars as SEM
import schoolcal as CAL
import timelive as TCL
import gallery as GAL
import international as INTL
import support as SUP
import counseling as CSL
import policies as POL
import clubs as CLB
import history as HIS
import cognia as CG
import cis as CIS
import upcoming as UPC
import search as SRCH
import assistant as KAI
import jobs as JOBS
import donate as DON
import logo as LG
import team as TEAM
import monitor as MON
import hours as HRS
import classpg as KG
import whatsnew as WN
import reviews as RVW
import curriculum as CUR
import projects as PRJ
import ogcards as OGC
import homebday as HBD
import homewx as HWX
import heroplay as HPV
import weather as WTH
import websites as WBS
import kitap as KTP
import adebiyat as LIT
import resources as RSRC
import newyear as NYR
import studentbday as SBD
import privacy_note as PRIV
import alumni as ALU
import changes as CHG
import cognia_cert as CC
import counsel_road as CRD
import curricula as CUA
import lprofile as LP
def _foot_dir(lang, t):
    """The director in the footer: whoever has the position in the portal."""
    d = LP.who("director", ("kaa", "en", "uz", "ru").index(lang))
    return f'<span class="sfwho">{t["footer_dir"].split(":")[0]}: {" ".join(d["name"].split()[:2])}</span>' if d else ""
def _foot_admin(lang, sub):
    """The website administrator in the footer, while they work at the school."""
    a = "Alimbek Jumamuratov"
    return f'<span class="sfwho">{FOOT[lang][6]}: <a href="{href(lang, sub, lang, "leadership/" + LP.slug(a) + "/")}">{a}</a></span>' if any(l[0] == a for l in LEADERS) else ""
import lfeat as LF
import tbadges as TB
import tgfeed as TGF
import laws as LW
import dtm as DTM
import sprint as SPR
import games as GM
import gamepages as GP
import gamebio as GB
import gamespace as GSP
import events as EVT
import blog as BLG
import articles as ART
import forum as FRM
import library as LBS
import jet as JET
import circuit as CKT
import chess as CZ
import enginesim as ESIM
import enginesheet as ESW
import lab as LAB
import aihub as AIH
import space as SPC
import magazine as MAG
import stemlab as SL
import certmatrix as CMX
import clubprep as CPG
import certstats as CST
import certwall as CWL
import hall as HOF
import homeplus as HPL
import parentsplus as PGX
import speakers as SPK
import tgnews as TGA
import certverify as CV
import letterverify as LTV
import orderverify as ODV
import spravkaverify as SVF
import profileverify as PFV   # verify/profile/: QR code of the School Profile PDF
import portverify as PTV
import psyparents as PPS
import certdesk as CD
import absence as ABS
import absdesk as ABD
import acct as ACCT
import opportunities as OPP
import course as CRS
from teachers import TEACHERS, LEADERS, ROLES, SUBJECTS, CATS, latin, LEADER_INFO, latin_raw as _latin_raw, shown as _shown, lead_shown as _lead_shown
from profiles import PROFILES, UNI, DEG, SPEC
import re as _re, html as _html
LI = {"kaa": 0, "en": 1, "uz": 2, "ru": 3}
def path(lang):            # folder of a language ("" for the main one)
    return "" if lang == MAIN else lang + "/"
TL = {
 "edu": ("Bilimi", "Education", "Ma’lumoti", "Образование"),
 "spec": ("Qánigeligi", "Specialization", "Mutaxassisligi", "Специальность"),
 "train": ("Sońǵı malaka asırıw", "Latest professional development", "So‘nggi malaka oshirish", "Последнее повышение квалификации"),
 "ach": ("Jetiskenlikleri", "Achievements", "Yutuqlari", "Достижения"),
 "all": ("Barlıǵı", "All", "Barchasi", "Все"),
 "search": ("Atı boyınsha izlew", "Search by name", "Ism bo‘yicha qidirish", "Поиск по имени"),
 "more": ("Jáne {n}", "{n} more", "Yana {n} ta", "Ещё {n}"),
 "none": ("Hesh kim tabılmadı", "No teachers found", "Hech kim topilmadi", "Никто не найден"),
 "pos": ("Lawazımı", "Position", "Lavozimi", "Должность"),
 "since": ("Mektepte", "At the school since", "Maktabda", "В школе с"),
 "since_v": ("{y}-jıldan beri", "{y}", "{y}-yildan beri", "{y} года"),
 "staff_h": ("Administraciya hám xızmetkerler", "Administration and staff", "Ma’muriyat va xodimlar", "Администрация и сотрудники"),
 "lead_page": ("Basshılıq hám xızmetkerler", "Leadership and staff", "Rahbariyat va xodimlar", "Руководство и сотрудники"),
 "all_teachers": ("Barlıq muǵallimler", "All teachers", "Barcha o‘qituvchilar", "Все учителя"),
 "all_staff": ("Basshılıq hám barlıq xızmetkerler", "Leadership and all staff", "Rahbariyat va barcha xodimlar", "Руководство и все сотрудники"),
 "prof": ("Profildi ashıw", "Open profile", "Profilni ochish", "Открыть профиль"),
 "bdtoday": ("🎂 Búgin tuwılǵan kúni!", "🎂 Birthday today!", "🎂 Bugun tug‘ilgan kuni!", "🎂 Сегодня день рождения!"),
 "prof2": ("Profil", "Profile", "Profil", "Профиль"),
 "call": ("Qońıraw", "Call", "Qo‘ng‘iroq", "Позвонить"),
 "allcat": ("Barlıq kategoriyalar", "All categories", "Barcha toifalar", "Все категории"),
 "sort": ("Tártip:", "Sort:", "Tartib:", "Порядок:"),
 "so_s": ("Pán boyınsha", "By subject", "Fan bo‘yicha", "По предмету"),
 "so_a": ("A–Z", "A–Z", "A–Z", "А–Я"),
 "so_c": ("Kategoriya boyınsha", "By category", "Toifa bo‘yicha", "По категории"),
 "shown": ("{n} muǵallim", "{n} teachers", "{n} nafar o‘qituvchi", "Учителей: {n}"),
 "home": ("Bas bet", "Home", "Bosh sahifa", "Главная"),
 "teach_desc": ("{b}: {n} muǵallimniń bilimi, qánigeligi hám jetiskenlikleri.", "{b}: education, specialization and achievements of our {n} teachers.", "{b}: {n} nafar o‘qituvchining ma’lumoti, mutaxassisligi va yutuqlari.", "{b}: образование, специальность и достижения {n} учителей."),
 "lead_desc": ("{b}: mektep basshılıǵı hám xızmetkerleri.", "{b}: school leadership and staff.", "{b}: maktab rahbariyati va xodimlari.", "{b}: руководство и сотрудники школы."),
}
TOP = ("director", "dep_edu", "dep_spirit", "dep_econ")
import extra as EX
import admwhy as AWY
import ielts as IE
import abroad as AB
import hungary as HU
PAGES = ["", "about/", "contact/", WTH.SUB, WBS.SUB, KTP.SUB, *LIT.SUBS, RVW.SUB, "announcements/", "news/", "admission/", "teachers/", "leadership/", "timetable/", "study/", "graduates/", "achievements/", "achievements/olympiads/", "achievements/certificates/", "achievements/national/", "achievements/offers/", "achievements/programmes/", "achievements/sat/", "achievements/ielts/", "abroad/", "abroad/plan/", "abroad/applications/", "abroad/scholarships/", "abroad/countries/", "abroad/calendar/", "abroad/checklist/", "abroad/calculator/", "abroad/gpa/", "partners/", "abroad/sat/", "abroad/essay/", "abroad/top10/", "abroad/commonapp/", "abroad/ucas/", HU.SUB, "ielts/", "parents/", PPS.SUB, "canteen/", "canteen/not-allowed/", "documents/"] + RS.SUBS + ["teachers/class-teachers/", "teachers/by-class/", SEM.SUB, TEAM.SUB, MON.SUB, HRS.SUB, CAL.SUB, GAL.SUB, INTL.SUB, SUP.SUB, CSL.SUB, CUA.SUB, CRS.SUB, CRS.LSUB, CRS.SOP.SUB, CRS.CQ.SUB_TEST, POL.SUB, CLB.SUB, CLB.JSUB, HIS.SUB, CG.SUB, CIS.SUB, CC.SUB, CV.SUB, LTV.SUB, PTV.SUB, ODV.SUB, SVF.SUB, PFV.SUB, ABS.SUB, JOBS.SUB, ALU.SUB, DON.SUB, LG.SUB, WN.SUB, CRD.SUB, CUR.SUB, DTM.SUB, EVT.SUB, BLG.SUB, BLG.ABOUT_SUB, ART.SUB, FRM.SUB, LBS.SUB, CMX.SUB, CST.SUB, CPG.SUB, GM.SUB, SPR.SUB, GP.WORDS["sub"], GP.SOZ["sub"], GP.FLAGS["sub"], GP.CHEM["sub"], LAB.SUB, AIH.SUB, *AIH.SUBS, SPC.SUB, *SPC.SUBS, MAG.SUB, JET.SUB, CKT.SUB, ESIM.SUB, ESW.SUB, SL.SUB, GB.BIO["sub"], GSP.SPACE["sub"], CZ.SUB, OPP.SUB] + list(ALU.CSUBS) + list(ALU.SSUBS) + list(ALU.PSUBS) + list(CLB.CSUBS) + list(SEM.PSUBS) + list(NW.PSUBS) + list(TP.SUB) + list(LP.SUB) + SPK.SUBS + TGA.SUBS + [l["sub"] for l in LW.LAWS] + KG.SUBS
import posixpath
def href(fl, fs, tl, ts):
    a = path(fl) + fs; b = path(tl) + ts
    r = posixpath.relpath(b or ".", a.rstrip("/") or ".")
    return "./" if r == "." else r + "/"
def slug_l(n):
    return _re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
def slug(n):
    return _re.sub(r"[^a-z0-9]+", "-", _latin_raw(n).lower().replace("ǵ", "g")).strip("-")
try:
    from texts import PHOTOS   # list of (file in /photos/, caption per language dict)
except ImportError:
    PHOTOS = []

DOMAIN = "https://kegeyliqm.uz/"
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
STYLE = open(os.path.join(SRC, "style.css"), encoding="utf-8").read()
from contrast import guard as _cguard
STYLE = _cguard(STYLE)
def gal_who(c, lang):
    """Gallery: link a person in a photo to their profile."""
    import tprofile as _TP, lprofile as _LP
    for j, tch in enumerate(TEACHERS):
        if tch[0] == c: return (_TP.sub_of(j), _TP.name(j, lang))
    for n, l in enumerate(LEADERS):
        if l[0] == c: return (_LP.sub_of(n), _LP.name(n, lang))
    return None
import html as _hh
def _html_unesc(x):
    return _hh.unescape(_re.sub(r"<[^>]+>", "", x)) if isinstance(x, str) else x
def og_meta(card, sub, title):
    if card:
        return (f'<meta property="og:image" content="{DOMAIN}{card}">\n<meta property="og:image:width" content="800">\n<meta property="og:image:height" content="420">\n'
                f'<meta property="og:image:alt" content="{title}">\n<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="{DOMAIN}{card}">')
    _oi = og_img(sub)
    return f'<meta property="og:image" content="{_oi if _oi.startswith("http") else DOMAIN + _oi}">\n<meta name="twitter:card" content="summary">'
def og_img(sub):
    """Sharing image: the person's photo on teacher / leader profiles, otherwise the logo."""
    import tprofile as _TP, lprofile as _LP
    for folder, subs, key in (("teachers", _TP.SUB, lambda j: _TP.slug(TEACHERS[j][0])), ("leaders", _LP.SUB, lambda n: _LP.slug(LEADERS[n][0]))):
        if sub in subs and os.path.exists(os.path.join(ROOT, "photos", folder, key(subs[sub]) + ".jpg")):
            return f"photos/{folder}/{key(subs[sub])}.jpg"
    if sub in NW.PSUBS and NW.PSUBS[sub].get("photo"):
        return NW.PSUBS[sub]["photo"] if NW.PSUBS[sub]["photo"].startswith("http") else "photos/" + NW.PSUBS[sub]["photo"]
    if sub in TGA.PSUBS and TGA.photo(sub):
        return TGA.photo(sub)
    if sub == "counseling/":
        _c = _LP.who("adviser"); return _c["photo"].replace("-s.jpg", ".jpg") if _c and _c["photo"] else "logo-512.png"
    if sub == "gallery/":
        return "photos/gallery/events/karakalpak-language-day-dance.jpg"
    return "logo-512.png"
# One shared, cacheable stylesheet instead of a copy inside every page.
# The file name carries a hash of its content, so browsers always get the new version after a change.
import hashlib as _hl, re as _re
STYLE_MIN = "\n".join(l.strip() for l in _re.sub(r"/\*.*?\*/", "", STYLE, flags=_re.S).splitlines() if l.strip())
CSS_FILE = f"style.{_hl.sha1(STYLE_MIN.encode()).hexdigest()[:10]}.css"
HERO = open(os.path.join(SRC, "hero.svg"), encoding="utf-8").read()
# Contact details and admission dates: changed in the portal (portal/siteinfo.html, sql/208), read by infolive.py
import infolive as INFO
PHONE, PHONE_TXT, EMAIL, TG, MAP, LAT, LNG = INFO.PHONE, INFO.PHONE_TXT, INFO.EMAIL, INFO.TG, INFO.MAP, INFO.LAT, INFO.LNG
# Contact form: the web3forms.com key comes from the portal too; its messages go to the mailbox the key belongs to.
# While empty, the form opens the visitor's e-mail app with the message prefilled instead.
SUBJ_VIS = {  # icon path, colour
 "math": ('<path d="M5 12h14M12 5v14"/><path d="M5 19l14-14" opacity=".35"/>', "#2a7fd1"),
 "eng": ('<path d="M4 5h16v11H9l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>', "#7c3aed"),
 "phys": ('<circle cx="12" cy="12" r="1.800"/><ellipse cx="12" cy="12" rx="9" ry="3.800"/><ellipse cx="12" cy="12" rx="9" ry="3.800" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="3.800" transform="rotate(120 12 12)"/>', "#0b7a8f"),
 "chem": ('<path d="M9 3h6M10 3v6L4.500 19a1.500 1.500 0 0 0 1.300 2.200h12.400a1.500 1.500 0 0 0 1.300-2.200L14 9V3M7.500 15h9"/>', "#047857"),
 "bio": ('<path d="M12 21c-5-2-8-6-8-11 5 0 8 2 8 6 0-4 3-6 8-6 0 5-3 9-8 11zM12 21v-6"/>', "#2f8f5b"),
 "inf": ('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M9 9l-2 2 2 2M15 9l2 2-2 2"/>', "#5b5fc7"),
 "rob": ('<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V4M9 13h.01M15 13h.01M9 16h6M3 12v3M21 12v3"/>', "#d6452f"),
 "kaa": ('<path d="M4 5h6a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h6z"/>', "#d97706"),
 "uzb": ('<path d="M4 5h6a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h6z"/>', "#0b7a8f"),
 "rus": ('<path d="M4 5h16v11H9l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>', "#b23a48"),
 "hist": ('<path d="M3 21h18M5 21V10M9 21V10M15 21V10M19 21V10M3 10l9-6 9 6z"/>', "#b45309"),
 "geo": ('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>', "#2a7fd1"),
 "art": ('<path d="M12 3a9 9 0 1 0 0 18c1.500 0 2-1 1.500-2.200-.5-1.300.300-2.300 1.700-2.300H17a4 4 0 0 0 4-4c0-5-4-9.500-9-9.500z"/><circle cx="8" cy="11" r="1"/><circle cx="12" cy="7.500" r="1"/><circle cx="16" cy="11" r="1"/>', "#be185d"),
 "pe": ('<circle cx="12" cy="12" r="9"/><path d="M12 3c-3 3-3 15 0 18M12 3c3 3 3 15 0 18M3 12h18" opacity=".6"/>', "#e07a1f"),
 "cqt": ('<path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>', "#4b5563"),
 "tarb": ('<path d="M12 20s-7-4.500-7-10a4 4 0 0 1 7-2.500A4 4 0 0 1 19 10c0 5.500-7 10-7 10z"/>', "#e11d48"),
}
HKICK = {"kaa": "Anıq hám tábiyiy pánlerge qánigelestirilgen mektep", "en": "School for exact and natural sciences", "uz": "Aniq va tabiiy fanlar maktabi", "ru": "Школа точных и естественных наук"}
TSTAT = {"kaa": ("muǵallim", "pán"), "en": ("teachers", "subjects"), "uz": ("o‘qituvchi", "fan"), "ru": ("учителей", "предметов")}
FOOT2 = {"kaa": "Oqıwshılar hám ata-analar", "en": "Students & parents", "uz": "O‘quvchilar va ota-onalar", "ru": "Ученикам и родителям"}
FOOT = {  # tagline, school, abroad, contact, top, since
 "kaa": ("2022-jıldan beri aniq hám tábiyiy pánlerge qánigelestirilgen mektep. Matematika, inglis tili hám STEM.", "Mektep", "Shet elde oqıw", "Baylanıs", "Joqarıǵa", "2022-jıldan beri", "Sayt administratorı"),
 "en": ("A specialized school for exact and natural sciences since 2022: Maths, English and STEM.", "School", "Study abroad", "Contact", "Back to top", "Since 2022", "Website administrator"),
 "uz": ("2022-yildan beri aniq va tabiiy fanlarga ixtisoslashtirilgan maktab: matematika, ingliz tili va STEM.", "Maktab", "Xorijda o‘qish", "Aloqa", "Yuqoriga", "2022-yildan beri", "Sayt administratori"),
 "ru": ("Школа с углублённым изучением точных и естественных наук с 2022 года: математика, английский язык и STEM.", "Школа", "Учёба за рубежом", "Контакты", "Наверх", "С 2022 года", "Администратор сайта"),
}
# GoatCounter page views (goatcounter.com, code "alimbek26"). The 4 language versions of a page are counted together.
# Two extra counts ("events", nobody is identified): which language people read (names lang-kaa, lang-en, lang-uz, lang-ru: one visit
# in ten, once per visit, because GoatCounter adds events to the site total) and the chat (chat-open, chat-question; assistant.py).
GOATCOUNTER = "alimbek26"
VIEWS_TXT = {"kaa": ("Bul bet", "Sayt boyınsha jámi", "kóriw"), "en": ("This page", "Whole site", "views"),
             "uz": ("Bu sahifa", "Sayt bo‘yicha jami", "ko‘rish"), "ru": ("Эта страница", "Весь сайт", "просмотров")}
# "Online now" counter in the footer: Supabase Realtime Presence (same project as the portal, publishable key only).
# Each browser counts once (several open tabs = 1 person). Nothing is stored in the database.
SB_URL = "https://giktgjvhfsijthmogjna.supabase.co"
SB_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"
CLB.SB = (SB_URL, SB_KEY)
ONLINE_TXT = {"kaa": "Házir saytta", "en": "Online now", "uz": "Hozir saytda", "ru": "Сейчас на сайте"}
# Name of the LiveInternet counter picture in the footer (read by screen readers, shown when the mouse rests on it).
LVI_TXT = {"kaa": "LiveInternet: búgin saytqa kirgenler sanı", "en": "LiveInternet: number of visitors today",
           "uz": "LiveInternet: bugun saytga kirganlar soni", "ru": "LiveInternet: число посетителей за сегодня"}
# TopSayt.uz rating counter (site number 166, account "kegeyliqm"): the script draws its own 88x33 badge right after itself, so it stays in
# the footer. Their rules: the badge must stay visible (never hide it) and never goes into <head>. It sends the full page address, so it is left
# out of pages whose address or form is private: document checks (verify/…?c=CODE) and absence requests. Never add it to the portal.
TOPSAYT = "166"
def topsayt(sub):
    if not TOPSAYT or sub.startswith(("verify/", "absence")):
        return ""
    return f'<span class="tsv"><script src="https://topsayt.uz/counter/{TOPSAYT}.js" async></script></span>'
WEB3FORMS_KEY = INFO.FORM_KEY
FORM_X = {  # sending, sent, failed, mail-fallback hint
 "kaa": ("Jiberilmekte…", "Raxmet! Xabarıńız jiberildi. Tez arada baylanısamız.", "Jiberiw ámelge aspadı. Telefon yamasa Telegram arqalı jazıń.", "E-pochta programması ashıldı. Xabardı usı jerden jiberiń yamasa telefon / Telegram arqalı baylanısıń."),
 "en": ("Sending…", "Thank you! Your message was sent. We will contact you soon.", "Sending failed. Please call or write on Telegram.", "Your e-mail app has opened. Send the message from there, or contact us by phone / Telegram."),
 "uz": ("Yuborilmoqda…", "Rahmat! Xabaringiz yuborildi. Tez orada bog‘lanamiz.", "Yuborib bo‘lmadi. Telefon yoki Telegram orqali yozing.", "Elektron pochta ilovasi ochildi. Xabarni o‘sha yerdan yuboring yoki telefon / Telegram orqali bog‘laning."),
 "ru": ("Отправка…", "Спасибо! Сообщение отправлено. Мы скоро свяжемся с вами.", "Не удалось отправить. Позвоните или напишите в Telegram.", "Открылось приложение почты. Отправьте сообщение оттуда или свяжитесь по телефону / в Telegram."),
}

FLAGS = {
 "en": '<svg viewBox="0 0 60 30" aria-hidden="true"><clipPath id="ukc"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath><path d="M0 0v30h60V0z" fill="#012169"/><path d="M0 0l60 30M60 0L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30M60 0L0 30" clip-path="url(#ukc)" stroke="#C8102E" stroke-width="4"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></svg>',
 "uz": '<svg viewBox="0 0 250 125" aria-hidden="true"><rect width="250" height="125" fill="#1eb53a"/><rect width="250" height="85" fill="#ce1126"/><rect width="250" height="83" y="0" fill="#fff"/><rect width="250" height="42" fill="#ce1126"/><rect width="250" height="40" fill="#0099b5"/><circle cx="32" cy="20" r="14" fill="#fff"/><circle cx="37" cy="20" r="12" fill="#0099b5"/><g fill="#fff"><circle cx="78" cy="9" r="2.4"/><circle cx="88" cy="9" r="2.4"/><circle cx="98" cy="9" r="2.4"/><circle cx="68" cy="20" r="2.4"/><circle cx="78" cy="20" r="2.4"/><circle cx="88" cy="20" r="2.4"/><circle cx="98" cy="20" r="2.4"/><circle cx="58" cy="31" r="2.4"/><circle cx="68" cy="31" r="2.4"/><circle cx="78" cy="31" r="2.4"/><circle cx="88" cy="31" r="2.4"/><circle cx="98" cy="31" r="2.4"/></g></svg>',
 "kaa": '<svg viewBox="0 0 250 125" aria-hidden="true"><rect width="250" height="125" fill="#1eb53a"/><rect width="250" height="85" fill="#fff"/><rect width="250" height="83" fill="#ce1126"/><rect width="250" height="81" fill="#f2c200"/><rect width="250" height="44" fill="#ce1126"/><rect width="250" height="42" fill="#fff"/><rect width="250" height="40" fill="#0099b5"/><circle cx="32" cy="20" r="14" fill="#fff"/><circle cx="37" cy="20" r="12" fill="#0099b5"/><g fill="#fff"><circle cx="66" cy="13" r="3.2"/><circle cx="80" cy="13" r="3.2"/><circle cx="59" cy="27" r="3.2"/><circle cx="73" cy="27" r="3.2"/><circle cx="87" cy="27" r="3.2"/></g></svg>',
 "ru": '<svg viewBox="0 0 9 6" aria-hidden="true"><rect width="9" height="6" fill="#d52b1e"/><rect width="9" height="4" fill="#0039a6"/><rect width="9" height="2" fill="#fff"/></svg>',
}



_I = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
PAGES.extend(PRJ.SUBS)
# Pages kept out of search engines (noindex + left out of the sitemap). Google reported them as
# "Soft 404" / "Duplicate without user-selected canonical" because they have no public content of their own:
# - seminar pages whose topic is not decided yet (near-identical "topic to be announced" placeholders);
#   each one is indexed automatically as soon as its topic is filled in seminars.py
# - personal tools whose data stays on the visitor's phone (empty for Google)
# - individual student profiles (minors: grades and class rank). Google declined to index them anyway
#   ("Crawled - currently not indexed"), and crawling them took time away from teacher, results and document pages.
#   They stay on the site and in the site search; delete this line to put them back in Google.
NOINDEX = (set(ALU.NOINDEX) | {"abroad/plan/", "abroad/applications/"}
           | {sub for sub, s in SEM.PSUBS.items() if not SEM.topic(s, 0).strip()}
           | set(KG.STU))
NAV_ICON = {
 "blog": (_I('<path d="M12 20h9"/><path d="M16.500 3.500a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4Z"/>'), "#be185d"),
 "articles": (_I('<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>'), "#0e7490"),
 "prepgroups": (_I('<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.300 2.700-6 6-6s6 2.700 6 6"/><circle cx="17" cy="9" r="2.500"/><path d="M15.500 14.200A5 5 0 0 1 21 19"/>'), "#0f766e"),
 "certmatrix": (_I('<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/>'), "#15803d"),
 "ai": (_I('<circle cx="5" cy="6" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="12" cy="12" r="2.2"/><circle cx="19" cy="6" r="2"/><circle cx="19" cy="18" r="2"/><path d="M6.6 7.4 10.3 10.6M6.6 16.6l3.7-3.2M13.7 10.6l3.7-3.2M13.7 13.4l3.7 3.2"/>'), "#7c3aed"),
 "lab": (_I('<path d="M9 3h6M10 3v6L4.5 18.5A1.6 1.6 0 0 0 6 21h12a1.6 1.6 0 0 0 1.5-2.5L14 9V3"/><path d="M7 15h10"/>'), "#c2410c"),
 "magazine": (_I('<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>'), "#d97706"),
 "space": (_I('<circle cx="12" cy="12" r="5"/><ellipse cx="12" cy="12" rx="10.5" ry="3.6" transform="rotate(-22 12 12)"/>'), "#1d4ed8"),
 "games": (_I('<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 11v3M5.5 12.5h3"/><circle cx="15.5" cy="11.5" r=".9"/><circle cx="18" cy="13.5" r=".9"/>'), "#4338ca"),
 "projects": (_I('<path d="M12 2 3 7l9 5 9-5-9-5z"/><path d="m3 12 9 5 9-5M3 17l9 5 9-5"/>'), "#c2410c"),
 "events": (_I('<path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M13 6v2M13 11v2M13 16v2"/>'), "#c2410c"),
 "absence": (_I('<rect x="4" y="4" width="16" height="17" rx="2"/><path d="M8 2v4M16 2v4M4 10h16"/><path d="M9.500 14.500l5 4M14.500 14.500l-5 4"/>'), "#dc2626"),
 "lverify": (_I('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/><path d="m15 17 2 2 4-4"/>'), "#0b5f78"),
 "verify": (_I('<path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.500-7-5.500-7-10V6z"/><path d="M8.500 12l2.500 2.500 4.500-5"/>'), "#15803d"),
 "certdesk": (_I('<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M7 9h10M7 12h5"/><circle cx="16" cy="17" r="3"/><path d="M14.500 19.500L14 22l2-1 2 1-.5-2.500"/>'), "#353E81"),
 "classes": (_I('<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c.5-3.500 3-5.500 6-5.500 1.500 0 2.800.5 3.800 1.300M22 20c-.5-3.500-3-5.500-6-5.500-3 0-5.500 2-6 5.500"/>'), "#2a7fd1"),
 "study": (_I('<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.500 2M9 2h6"/>'), "#d97706"),
 "chat": (_I('<path d="M4 5h16v11H8l-4 4z"/><path d="M8 9h8M8 12h5"/>'), "#0e7490"),
 "opportunities": (_I('<path d="M12 2l2.9 6.3 6.9.7-5.2 4.6 1.5 6.8L12 17l-6.1 3.4 1.5-6.8L2.2 9l6.9-.7z"/>'), "#ca8a04"),
 "library": (_I('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5v15z"/><path d="M6.5 17H20v5H6.5a2.5 2.5 0 0 1 0-5z"/>'), "#0f766e"),
 "forum": (_I('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.500l1.400-4.900A8 8 0 1 1 21 12z"/><path d="M8.500 10.500h7M8.500 14h4.500"/>'), "#7c3aed"),
 "about": (_I('<path d="M3 21h18"/><path d="M5 21V10l7-5 7 5v11"/><path d="M9 21v-6h6v6"/><path d="M12 5V2"/>'), "#0b5f78"),
 "subjects": (_I('<path d="M9 3h6"/><path d="M10 3v6L4.5 19a1.5 1.5 0 0 0 1.3 2.2h12.4a1.5 1.5 0 0 0 1.3-2.2L14 9V3"/><path d="M7.5 15h9"/>'), "#047857"),
 "results": (_I('<path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3"/><path d="M7 5H4v2a3 3 0 0 0 3 3"/>'), "#b45309"),
 "leadership": (_I('<path d="M3 7l4 4 5-7 5 7 4-4-2 12H5z"/>'), "#7c3aed"),
 "teachers": (_I('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8"/><path d="M12 16v4"/><path d="M7 9h6"/><path d="M7 12h4"/>'), "#1d4ed8"),
 "gallery": (_I('<rect x="3" y="5" width="18" height="15" rx="2"/><circle cx="9" cy="10" r="1.8"/><path d="M21 16l-5-5-9 9"/>'), "#db2777"),
 "calendar": (_I('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><circle cx="12" cy="15.5" r="2"/>'), "#4f63d6"),
 "timetable": (_I('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18"/><path d="M8 3v4"/><path d="M16 3v4"/><path d="M8 14h3"/><path d="M13 14h3"/><path d="M8 17.5h3"/>'), "#0e7490"),
 "graduates": (_I('<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11.2V16c0 1.2 2.7 3 6 3s6-1.8 6-3v-4.8"/><path d="M22 9v6"/>'), "#be185d"),
 "counseling": (_I(CSL.ICON[0]), CSL.ICON[1]),
 "curricula": (_I(CUA.ICON[0]), CUA.ICON[1]),
 "course": (_I(CRS.ICON[0]), CRS.ICON[1]),
 "unimatch": (_I('<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>'), "#0e7490"),
 "dastur": (_I('<circle cx="12" cy="9" r="6"/><path d="m9 14.500-1.500 7 4.500-2.500 4.500 2.500-1.500-7"/><path d="m12 6 .9 1.900 2.100.300-1.500 1.500.400 2.100-1.900-1-1.900 1 .400-2.100L9 8.200l2.100-.300z"/>'), "#1e40af"),
 "policies": (_I(POL.ICON[0]), POL.ICON[1]),
 "clubs": (_I(CLB.ICON[0]), CLB.ICON[1]),
 "history": (_I(HIS.ICON[0]), HIS.ICON[1]),
 "dtm": (_I('<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M8 11h2M14 11h2M8 15h2M14 15h2M8 19h2M14 19h2"/>'), "#15803d"),
 "abroad": (_I('<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/>'), "#0891b2"),
 "ielts": (_I('<path d="M21 12a8 8 0 0 1-8 8H5l-2 2V12a8 8 0 0 1 8-8h2a8 8 0 0 1 8 8z"/><path d="M8.5 14.5l2-5 2 5"/><path d="M9.2 13h2.6"/><path d="M15 9.5v5"/>'), "#0891b2"),
 "parents": (_I('<circle cx="9" cy="8" r="3"/><path d="M3 20v-1a5 5 0 0 1 5-5h2a5 5 0 0 1 5 5v1"/><circle cx="17.5" cy="9.5" r="2.2"/><path d="M17 14.2a4 4 0 0 1 4 3.8v1.5"/>'), "#d97706"),
 "tests": (_I('<path d="M9 3h6v3H9zM7 5H5v16h14V5h-2"/><path d="M8 13l2.500 2.500L16 10"/>'), "#2a7fd1"),
 "canteen": (_I('<path d="M3 11h18a9 9 0 0 1-18 0z"/><path d="M8 7c0-2 2-2 2-4M13 7c0-2 2-2 2-4"/>'), "#2f8f5b"),
 "documents": (_I('<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M12 11v5"/><path d="M9.5 13.8L12 16.3l2.5-2.5"/>'), "#0369a1"),
 "admission": (_I('<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13h7"/><path d="M9 17h5"/>'), "#a3202c"),
 "news": (_I('<path d="M4 5h13v14H6a2 2 0 0 1-2-2z"/><path d="M17 9h3v8a2 2 0 0 1-2 2"/><path d="M8 9h5"/><path d="M8 13h5"/>'), "#92400e"),
 "donate": (_I('<path d="M12 21s-7-4.500-7-10a4 4 0 0 1 7-2.600A4 4 0 0 1 19 11c0 5.500-7 10-7 10z"/>'), "#be185d"),
 "jobs": (_I('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 12h18"/>'), "#0f766e"),
 "alumni": (_I('<path d="M4 5h16v11H9l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>'), "#d97706"),
 "partners": (_I('<path d="M8 12l3 3 5-6"/><path d="M3 12a4 4 0 0 1 4-4h2M21 12a4 4 0 0 1-4 4h-2M7 16h2M15 8h2"/>'), "#2a7fd1"),
 "announcements": (_I('<path d="M4 10v4h3l7 4V6l-7 4z"/><path d="M17 9a4 4 0 0 1 0 6"/><path d="M19.5 6.5a7.5 7.5 0 0 1 0 11"/>'), "#c62828"),
 "contact": (_I('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'), "#475569"),
}
FACT_ICON = {
 "pin": (_I('<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>'), "#d6452f"),
 "focus": (_I('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>'), "#047857"),
 "meal": (_I('<path d="M7 3v8M4 3v5a3 3 0 0 0 6 0V3M7 11v10"/><path d="M17 21V3c-2.5 1.5-3.5 4-3.5 7v3H17"/>'), "#b45309"),
 "clock": (_I('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'), "#7c3aed"),
 "cal": (_I('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'), "#0e7490"),
 "phone": (_I('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'), "#1d4ed8"),
 "mail": (_I('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'), "#be185d"),
 "tg": (_I('<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/>'), "#0891b2"),
 "map": (_I('<path d="M9 4l-6 2v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>'), "#047857"),
}
def fi(k): return f'<span class="mi" style="--mc:{FACT_ICON[k][1]}">{FACT_ICON[k][0]}</span>'
ROLE_ICON = {   # (icon svg, colour class)
 "director":   (_I('<path d="M12 2.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 15.9l-5.2 2.7 1-5.8L3.5 8.7l5.9-.9z"/>'), "ic-gold"),
 "dep_edu":    (_I('<path d="M2.5 5.5c3-1.3 6.2-1.3 9.5.8v13c-3.3-2.1-6.5-2.1-9.5-.8z"/><path d="M21.5 5.5c-3-1.3-6.2-1.3-9.5.8v13c3.3-2.1 6.5-2.1 9.5-.8z"/>'), "ic-teal"),
 "adviser":    (_I('<path d="M4 5h11a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9l-4 3v-3H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/><path d="M17 9h3a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-1v3l-3.5-3H13"/>'), "ic-red"),
 "dep_spirit": (_I('<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1.1 1.3 1.1 2.2h5c0-.9.5-1.7 1.1-2.2A6 6 0 0 0 12 3z"/>'), "ic-teal"),
 "psych":      (_I('<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7a4.3 4.3 0 0 1 7.5 2.8C19.5 15.4 12 20 12 20z"/><path d="M7.5 11.5h2.5l1.5-2.5 2 5 1.5-2.5h1.5"/>'), "ic-red"),
 "dep_econ":   (_I('<path d="M14.7 6.3a4 4 0 0 0-5.3 5.3L3 18l3 3 6.4-6.4a4 4 0 0 0 5.3-5.3l-2.5 2.5-2.5-.5-.5-2.5z"/>'), "ic-teal"),
 "librarian":  (_I('<rect x="3" y="4" width="4" height="16" rx="1"/><rect x="8.5" y="4" width="4" height="16" rx="1"/><path d="M14.5 5.2l3.8-1 3.2 15.3-3.8 1z"/>'), "ic-gold"),
 "accountant": (_I('<rect x="5" y="2.5" width="14" height="19" rx="2"/><rect x="8" y="5.5" width="8" height="4" rx="1"/><path d="M8.5 13h.01M12 13h.01M15.5 13h.01M8.5 16.5h.01M12 16.5h.01M15.5 16.5h.01"/>'), "ic-gold"),
 "hr":         (_I('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.6 3.2-5.5 6.5-5.5s5.9 1.9 6.5 5.5"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18.5 14.8c1.7.8 2.7 2.6 3 5.2"/>'), "ic-red"),
 "cqt_head":   (_I('<path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>'), "ic-teal"),
}

# Timetable, bell times and one-day changes: changed in the portal (portal/sitetime.html, sql/212), read by timelive.py. The values here are the starting values.
TT = TCL.table()
if not TCL.ON:
    CHG.check(TT)
TCL.changes(CHG)
TP_M = TCL.teachers(TT, TP.tt_index)
# "Kelajak soati": every Monday, lesson 1, in every class, taught by the class teacher (added here so it survives re-imports of the timetable)
KELAJAK = "Kelajak soati"
def _add_kelajak(tt):
    short = {}
    for t, j in TP_M.items():
        short.setdefault(TP.TEACHERS[j][0], t)
    for c, days in tt["classes"].items():
        mon = days.setdefault("mon", {})
        if "1" not in mon and c in HD.HEAD:
            mon["1"] = [[KELAJAK, short.get(HD.HEAD[c][0], "")]]
            days["mon"] = dict(sorted(mon.items(), key=lambda x: int(x[0])))
_add_kelajak(TT)
def _dir_ach():
    allr = [x for t in RS.TESTS for x in t["rows"]]
    return {"sat": ACH.BEST, "ielts": f'{max(x[6] for x in ACH.IELTS):.1f}', "cert": ACH.EXAMS[0], "chsb": f'{sum(x["t"] for x in allr) / len(allr):.1f}%'}
DIR_ACH = _dir_ach()
TT_SUBJ = {   # sheet name -> (kaa, en, uz, ru, colour)
 "Ana til": ("Ana tili", "Native language", "Ona tili", "Родной язык", "#a3202c"),
 "Ozbek til": ("Ózbek tili", "Uzbek", "O‘zbek tili", "Узбекский язык", "#c2410c"),
 "Russ til": ("Rus tili", "Russian", "Rus tili", "Русский язык", "#b45309"),
 "Inglis til": ("Ingliz tili", "English", "Ingliz tili", "Английский язык", "#7c3aed"),
 "Matematika": ("Matematika", "Mathematics", "Matematika", "Математика", "#0b5f78"),
 "Informatika": ("Informatika", "Computer science", "Informatika", "Информатика", "#0e7490"),
 "Fizika": ("Fizika", "Physics", "Fizika", "Физика", "#1d4ed8"),
 "Ximiya": ("Ximiya", "Chemistry", "Kimyo", "Химия", "#047857"),
 "Biologiya": ("Biologiya", "Biology", "Biologiya", "Биология", "#15803d"),
 "Geografiya": ("Geografiya", "Geography", "Geografiya", "География", "#4d7c0f"),
 "Tariyx": ("Tariyx", "History", "Tarix", "История", "#92400e"),
 "Kelajak soati": ("Keleshek saatı", "Future Hour", "Kelajak soati", "Час будущего", "#0f766e"),
 "Tarbiya": ("Tárbiya", "Character education", "Tarbiya", "Воспитание", "#be185d"),
 "Dene tarbiya": ("Dene tárbiyası", "Physical education", "Jismoniy tarbiya", "Физкультура", "#dc2626"),
 "JSHSHT": ("Shaqırıwǵa shekemgi tayarlıq", "Pre-conscription training", "Chaqiruvga qadar tayyorgarlik", "Допризывная подготовка", "#475569"),
 "ART": ("ART", "Art", "ART", "ИЗО (ART)", "#db2777"),
 "Texnologiya": ("Texnologiya", "Technology", "Texnologiya", "Технология", "#6d28d9"),
}
TT_ICON = {  # subject sheet name -> svg inner paths (24x24, stroke)
 "Ana til": '<path d="M12 6c-2-1.500-5-2-8-1.500V18c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V4.500C17 4 14 4.500 12 6z"/><path d="M12 6v13.500"/>',
 "Ozbek til": '<path d="M12 6c-2-1.500-5-2-8-1.500V18c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V4.500C17 4 14 4.500 12 6z"/><path d="M12 6v13.500"/>',
 "Russ til": '<path d="M12 6c-2-1.500-5-2-8-1.500V18c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V4.500C17 4 14 4.500 12 6z"/><path d="M12 6v13.500"/>',
 "Inglis til": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "Matematika": '<path d="M5 8h6M8 5v6M14 5.500l5 5M19 5.500l-5 5M5 18h6M14 18h5"/>',
 "Informatika": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
 "Fizika": '<circle cx="12" cy="12" r="1.800"/><ellipse cx="12" cy="12" rx="9" ry="3.800"/><ellipse cx="12" cy="12" rx="9" ry="3.800" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="3.800" transform="rotate(120 12 12)"/>',
 "Ximiya": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3"/><path d="M8 15h8"/>',
 "Biologiya": '<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14z"/><path d="M5 19c3-5 6-8 10-10"/>',
 "Geografiya": '<path d="M12 21s-6-5.600-6-10.500a6 6 0 0 1 12 0C18 15.400 12 21 12 21z"/><circle cx="12" cy="10.500" r="2.200"/>',
 "Tariyx": '<path d="M3 21h18M5 21V10M9 21V10M15 21V10M19 21V10M3 10l9-6 9 6"/>',
 "Kelajak soati": '<path d="M12 3l1.900 5.100L19 10l-5.100 1.900L12 17l-1.900-5.100L5 10l5.100-1.900z"/><path d="M19 15l.800 2.200L22 18l-2.200.800L19 21l-.800-2.200L16 18l2.200-.800z"/>',
 "Tarbiya": '<path d="M12 20s-7-4.500-7-10a4 4 0 0 1 7-2.500A4 4 0 0 1 19 10c0 5.500-7 10-7 10z"/>',
 "Dene tarbiya": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3v18"/>',
 "JSHSHT": '<path d="M12 3l8 3v6c0 4.500-3.500 8-8 9-4.500-1-8-4.500-8-9V6z"/>',
 "ART": '<path d="M12 3a9 9 0 1 0 0 18c1.500 0 2-1 1.500-2s0-2 1.500-2h2a3 3 0 0 0 3-3c0-5-4-11-8-11z"/><circle cx="7.500" cy="11" r="1"/><circle cx="11" cy="7" r="1"/><circle cx="16" cy="8.500" r="1"/>',
 "Texnologiya": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.200 4.200l2.100 2.100M17.700 17.700l2.100 2.100M2 12h3M19 12h3M4.200 19.800l2.100-2.100M17.700 6.300l2.100-2.100"/>',
}
BELLS = [("9:00", "9:45"), ("9:50", "10:35"), ("10:40", "11:25"), ("11:35", "12:20"),
         ("12:25", "13:10"), ("13:40", "14:25"), ("14:30", "15:15"), ("15:20", "16:05")]   # lesson 1..8
_was = (dict(TT_SUBJ), list(BELLS)); TCL.subjects(TT_SUBJ); TCL.bells(BELLS); TCL.ready(TT_SUBJ, BELLS, *_was)
ORN_SVG = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='22'%3E%3Crect width='44' height='22' fill='%23a3202c'/%3E%3Cpath d='M0 11 11 2l11 9-11 9zM22 11l11-9 11 9-11 9z' fill='%23f2b134'/%3E%3Cpath d='M11 7l4 4-4 4-4-4zM33 7l4 4-4 4-4-4z' fill='%230b5f78'/%3E%3C/svg%3E"
TT_TXT = {
 "now": ("Házir", "Now", "Hozir", "Сейчас"),
 "ht": ("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "tom": ("Erteń", "Tomorrow", "Ertaga", "Завтра"),
 "m_free": ("Bos muǵallimler", "Free teachers", "Bo‘sh o‘qituvchilar", "Свободные учителя"),
 "fp_h": ("Sabaqlardı tańlań", "Choose periods", "Darslarni tanlang", "Выберите уроки"),
 "fp_hint": ("Kún hám sabaqlardı tańlań — sol waqıtta sabaǵı joq muǵallimler kórsetiledi.", "Pick a day and one or more periods to see which teachers have no lesson then.", "Kun va darslarni tanlang — o‘sha vaqtda darsi yo‘q o‘qituvchilar ko‘rsatiladi.", "Выберите день и уроки — покажем учителей, у которых в это время нет урока."),
 "fsubj": ("Barlıq pánler", "All subjects", "Barcha fanlar", "Все предметы"),
 "free_n": ("{n} muǵallim bos", "{n} teachers free", "{n} nafar o‘qituvchi bo‘sh", "Свободно учителей: {n}"),
 "teach_day": ("Bul kúni sabaǵı bar", "Teaching this day", "Bu kuni darsi bor", "Ведут уроки в этот день"),
 "no_day": ("Bul kúni sabaǵı joq", "No lessons this day", "Bu kuni darsi yo‘q", "В этот день без уроков"),
 "l_day": ("bul kúni {n} sabaq", "{n} lessons this day", "bu kuni {n} ta dars", "уроков в этот день: {n}"),
 "nextl": ("keyingi: {p}-sabaq, {c}", "next: lesson {p}, {c}", "keyingi: {p}-dars, {c}", "следующий: {p}-й урок, {c}"),
 "nonef": ("Tańlanǵan waqıtta bos muǵallim joq", "No teachers are free at the selected time", "Tanlangan vaqtda bo‘sh o‘qituvchi yo‘q", "В выбранное время свободных учителей нет"),
 "pickp": ("Keminde bir sabaqtı tańlań", "Select at least one period", "Kamida bitta darsni tanlang", "Выберите хотя бы один урок"),
 "allday": ("Pútkil kún", "Whole day", "Butun kun", "Весь день"),
 "install": ("Telefonǵa ornatıw", "Install app", "Ilovani o‘rnatish", "Установить приложение"),
 "ios": ("iPhone: «Bólisiw» → «Bas ekranǵa qosıw»", "iPhone: tap Share → “Add to Home Screen”", "iPhone: «Ulashish» → «Bosh ekranga qo‘shish»", "iPhone: «Поделиться» → «На экран „Домой“»"),
 "print": ("PDF júklep alıw", "Download PDF", "PDF yuklab olish", "Скачать PDF"),
 "printhelp": ("Basıp shıǵarıw aynası ashılmasa: brauzer menyusı (⋮ yamasa «Bólisiw») → «Basıp shıǵarıw» → «PDF retinde saqlaw».", "If no print window opened: browser menu (⋮ or Share) → Print → Save as PDF.", "Chop etish oynasi ochilmasa: brauzer menyusi (⋮ yoki «Ulashish») → «Chop etish» → «PDF sifatida saqlash».", "Если окно печати не открылось: меню браузера (⋮ или «Поделиться») → «Печать» → «Сохранить как PDF»."),
 "open": ("Kesteni ashıw", "Open timetable", "Jadvalni ochish", "Открыть расписание"),
 "choose": ("Házirgi sabaqtı kóriw ushın klassıńızdı tańlań", "Choose your class to see the current lesson", "Hozirgi darsni ko‘rish uchun sinfingizni tanlang", "Выберите класс, чтобы видеть текущий урок"),
 "pickt": ("Muǵallimdi tańlań", "Choose a teacher", "O‘qituvchini tanlang", "Выберите учителя"),
 "m_cls": ("Klass", "Class", "Sinf", "Класс"),
 "m_tch": ("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "nol": ("Bul kúni sabaq joq", "No lessons on this day", "Bu kuni dars yo‘q", "В этот день уроков нет"),
 "lno": ("{p}-sabaq", "Lesson {p}", "{p}-dars", "{p}-й урок"),
 "ends": ("{m} minuttan keyin tamamlanadı", "ends in {m} min", "{m} daqiqadan so‘ng tugaydi", "закончится через {m} мин"),
 "brk": ("Tánepis", "Break", "Tanaffus", "Перемена"),
 "next": ("Keyingi sabaq {t} de", "Next lesson at {t}", "Keyingi dars {t} da", "Следующий урок в {t}"),
 "done": ("Búgingi sabaqlar tamamlandı", "Today’s lessons are over", "Bugungi darslar tugadi", "Уроки на сегодня закончились"),
 "before": ("Sabaqlar {t} de baslanadı", "Lessons start at {t}", "Darslar {t} da boshlanadi", "Уроки начинаются в {t}"),
 "off": ("Búgin sabaq joq", "No lessons today", "Bugun dars yo‘q", "Сегодня уроков нет"),
 "clock": ("Mektep waqtı", "School time", "Maktab vaqti", "Время в школе"),
 "bells": ("Qońıraw kestesi", "Bell schedule", "Qo‘ng‘iroq jadvali", "Расписание звонков"),
 "brk_m": ("{m} min tánepis", "{m} min break", "{m} daq tanaffus", "перемена {m} мин"),
 "title": ("Sabaq keste", "Timetable", "Dars jadvali", "Расписание уроков"),
 "desc": ("{b}: 5–11-klasslar ushın sabaq keste.", "{b}: lesson timetable for grades 5–11.", "{b}: 5–11-sinflar uchun dars jadvali.", "{b}: расписание уроков для 5–11 классов."),
 "a_abs": ("Muǵallim búgin joq", "Teacher absent today", "O‘qituvchi bugun yo‘q", "Учителя сегодня нет"),
 "a_exc": ("Muǵallim sebepli joq", "Teacher away (excused)", "O‘qituvchi sababli yo‘q", "Учитель отсутствует по уважительной причине"),
 "a_wait": ("Muǵallim ele kelmedi", "Teacher not here yet", "O‘qituvchi hali kelmadi", "Учитель ещё не пришёл"),
 "a_late": ("Muǵallim keshigip keledi", "Teacher running late", "O‘qituvchi kechikib keladi", "Учитель задерживается"),
 "a_left": ("Muǵallim mektepten ketti", "Teacher has left school", "O‘qituvchi maktabdan ketdi", "Учитель ушёл из школы"),
 "a_in": ("Mektepte", "At school", "Maktabda", "В школе"),
 "a_note": ("Muǵallimlerdiń búgingi qatnasıwı — Telegram bot boyınsha, {t} de jańalandı", "Teachers’ attendance today from the Telegram bot, updated {t}", "O‘qituvchilarning bugungi davomati — Telegram bot bo‘yicha, {t} da yangilandi", "Посещаемость учителей сегодня — по данным Telegram-бота, обновлено в {t}"),
 "sh": ("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "sh_h": ("{c} klass kestesine silteme", "Link to the {c} timetable", "{c} sinf jadvaliga havola", "Ссылка на расписание {c}"),
 "sh_p": ("Klass Telegram toparına bekitiń yamasa telefonnıń bas ekranına qosıń — silteme birden usı klasstı ashadı.", "Pin it in the class Telegram group or add it to your phone’s home screen — the link opens this class straight away.", "Sinf Telegram guruhiga qadab qo‘ying yoki telefonning bosh ekraniga qo‘shing — havola darhol shu sinfni ochadi.", "Закрепите в Telegram-группе класса или добавьте на главный экран телефона — ссылка сразу откроет этот класс."),
 "sh_copy": ("Kóshiriw", "Copy", "Nusxalash", "Копировать"),
 "sh_ok": ("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "sh_qr": ("Klass esigine QR kod — skanerlep, kesteni ashıń", "QR code for the classroom door — scan to open the timetable", "Sinf eshigi uchun QR kod — skanerlab, jadvalni oching", "QR-код для двери класса — отсканируйте, чтобы открыть расписание"),
 "pt_scan": ("Sabaq kestesin kóriw ushın skanerleń", "Scan to see the timetable", "Dars jadvalini ko‘rish uchun skanerlang", "Отсканируйте, чтобы увидеть расписание"),
 "pt_cam": ("Telefon kamerasın QR kodqa qaratıń", "Point your phone camera at the code", "Telefon kamerasini QR kodga qarating", "Наведите камеру телефона на код"),
 "pt_head": ("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "pt_week": ("Háptelik sabaq kestesi", "Weekly timetable", "Haftalik dars jadvali", "Расписание на неделю"),
 "pt_tch": ("Klasstıń muǵallimleri", "Teachers of this class", "Sinf o‘qituvchilari", "Учителя класса"),
 "pt_live2": ("QR kod hámme waqıt eń sońǵı kesteni kórsetedi", "The QR code always shows the latest timetable", "QR kod har doim eng so‘nggi jadvalni ko‘rsatadi", "QR-код всегда показывает актуальное расписание"),
 "pt_bells": ("Qońıraw kestesi", "Bell times", "Qo‘ng‘iroq jadvali", "Расписание звонков"),
 "pt_school": ("Kegeyli rayonı qánigelestirilgen mektebi", "Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi", "Кегейлийская районная специализированная школа"),
 "pt_all": ("Barlıq klasslar ushın basıp shıǵarıw", "Print posters for all classes", "Barcha sinflar uchun chop etish", "Печать для всех классов"),
 "pt_live": ("Búgingi sabaqlar, muǵallimler hám qońıraw taymeri — saytta", "Today’s lessons, teachers and the bell timer — online", "Bugungi darslar, o‘qituvchilar va qo‘ng‘iroq taymeri — saytda", "Уроки на сегодня, учителя и таймер звонков — на сайте"),
 "sh_print": ("QR-dı basıp shıǵarıw", "Print the QR", "QR-ni chop etish", "Печать QR"),
 "pick": ("Klassıńızdı tańlań", "Choose your class", "Sinfingizni tanlang", "Выберите свой класс"),
 "days": (("Dúyshembi", "Siyshembi", "Sárshembi", "Piyshembi", "Juma"), ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"),
          ("Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma"), ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница")),
 "short": (("Dú", "Si", "Sá", "Pi", "Ju"), ("Mon", "Tue", "Wed", "Thu", "Fri"), ("Du", "Se", "Ch", "Pa", "Ju"), ("Пн", "Вт", "Ср", "Чт", "Пт")),
 "today": ("Búgin", "Today", "Bugun", "Сегодня"),
 "lesson": ("sabaq", "lesson", "dars", "урок"),
 "groups": ("2 toparǵa bólinedi", "split into 2 groups", "2 guruhga bo‘linadi", "делится на 2 группы"),
 "free": ("Sabaq joq", "No lesson", "Dars yo‘q", "Нет урока"),
 "day_v": ("Kún", "Day", "Kun", "День"),
 "week_v": ("Hápte", "Week", "Hafta", "Неделя"),
 "count": ("{n} sabaq", "{n} lessons", "{n} ta dars", "уроков: {n}"),
 "upd": ("Keste {d} jaǵdayına", "Timetable as of {d}", "Jadval {d} holatiga", "Расписание на {d}"),
 "cls": ("klass", "class", "sinf", "класс"),
 "ch_h": ("Kestedegi ózgerisler", "Timetable changes", "Jadvaldagi o‘zgarishlar", "Изменения в расписании"),
 "ch_sub": ("Almastırıw", "Substitute", "Almashtirish", "Замена"),
 "ch_cancel": ("Sabaq bolmaydı", "Cancelled", "Dars bo‘lmaydi", "Урока не будет"),
 "ch_add": ("Qosımsha sabaq", "Extra lesson", "Qo‘shimcha dars", "Дополнительный урок"),
 "ch_to": ("{p}-sabaqqa kóshirildi", "Moved to lesson {p}", "{p}-darsga ko‘chirildi", "Перенесён на {p}-й урок"),
 "ch_from": ("{p}-sabaqtan kóshirildi", "Moved from lesson {p}", "{p}-darsdan ko‘chirildi", "Перенесён с {p}-го урока"),
 "ch_inst": ("{t} ornına", "instead of {t}", "{t} o‘rniga", "вместо: {t}"),
 "ch_by": ("{t} almastıradı", "Covered by {t}", "{t} almashtiradi", "Заменяет: {t}"),
 "ch_away": ("Mektepte bolmaydı", "Away all day", "Maktabda bo‘lmaydi", "Отсутствует весь день"),
 "ch_n": ("{n} ózgeris", "{n} changes", "{n} ta o‘zgarish", "изменений: {n}"),
 "ch_open": ("Klass kestesin ashıw", "Open class timetable", "Sinf jadvalini ochish", "Открыть расписание класса"),
 "f_find": ("Almastırıwshı tabıw", "Find a substitute", "Almashtiruvchi topish", "Найти замену"),
 "f_for": ("Almastırıw: {c} · {p}-sabaq · {s}", "Cover for {c} · lesson {p} · {s}", "Almashtirish: {c} · {p}-dars · {s}", "Замена: {c} · {p}-й урок · {s}"),
 "f_forh": ("Joq muǵallim: {t}. Bos muǵallimler tómende — sol pán muǵallimleri birinshi.", "Missing teacher: {t}. Free teachers below — same-subject teachers first.", "Yo‘q o‘qituvchi: {t}. Bo‘sh o‘qituvchilar quyida — shu fan o‘qituvchilari birinchi.", "Отсутствует: {t}. Ниже свободные учителя — сначала того же предмета."),
 "f_same": ("Sol pán", "Same subject", "Shu fan", "Тот же предмет"),
 "f_out": ("Búgin mektepte joq", "Not at school today", "Bugun maktabda yo‘q", "Сегодня нет в школе"),
 "f_call": ("Qońıraw etiw", "Call", "Qo‘ng‘iroq qilish", "Позвонить"),
 "f_atn": ("Mektepte", "At school", "Maktabda", "В школе"),
}
def tt_body(lang, i):
    sub = {k: [v[i], v[4]] for k, v in TT_SUBJ.items()}
    T_ = {k: (v[i] if isinstance(v, tuple) and not isinstance(v[0], tuple) else v[i]) for k, v in TT_TXT.items()}
    _M = TP_M
    tpl = {}
    for _n, _j in _M.items():
        _sl = TP.slug(TEACHERS[_j][0])
        _ph = os.path.exists(os.path.join(ROOT, "photos", "teachers", _sl + "-s.jpg"))
        tpl[_n] = ["../teachers/" + _sl + "/", ("{UP}photos/teachers/" + _sl + "-s.jpg") if _ph else "", (lambda w: w[0] + (" " + w[1][0] + "." if len(w) > 1 else ""))(TP.name(_j, lang).split()), TP.name(_j, lang), ATT.BOT.get(_sl, ""), ""]   # phone removed: members only
    data = json.dumps({"au": ATT.URL, "sb": TCL.SB, "tp": tpl, "c": TT["classes"], "s": sub, "t": T_, "b": BELLS, "hd": {c: HD.name(c, lang) for c in HD.HEAD}, "hdp": {c: ("{UP}photos/teachers/" + TP.slug(HD.HEAD[c][0]) + ".jpg") if os.path.exists(os.path.join(ROOT, "photos", "teachers", TP.slug(HD.HEAD[c][0]) + ".jpg")) else "" for c in HD.HEAD}, "logo": "{UP}logo.png", "dt": TT["date"], "ch": CHG.upcoming(), "orn": ORN_SVG, "ic": {v[4]: TT_ICON.get(k, "") for k, v in TT_SUBJ.items()}}, ensure_ascii=False, separators=(",", ":"))
    def mins(s): h, m = s.split(":"); return int(h) * 60 + int(m)
    brows = ""
    for n, (a, e) in enumerate(BELLS, 1):
        gap = mins(BELLS[n][0]) - mins(e) if n < len(BELLS) else 0
        brows += f'<tr data-p="{n}"><th>{n}</th><td>{a} – {e}</td><td>{TT_TXT["brk_m"][i].format(m=gap) if gap else ""}</td></tr>'
    bells = f'<div class="ttbells card"><h2><span class="bic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 17V11a6 6 0 0 1 12 0v6l2 2H4zM10 21a2 2 0 0 0 4 0"/></svg></span>{TT_TXT["bells"][i]}</h2><table class="btab"><tbody>{brows}</tbody></table></div>'
    grades = collections.OrderedDict()
    for c in TT["classes"]:
        grades.setdefault(c.split("-")[0], []).append(c)
    picker = "".join(f'<div class="grade"><span>{g}</span>' + "".join(
        f'<button type="button" class="cl" data-c="{c}">{c}</button>' for c in cs) + "</div>" for g, cs in grades.items())
    return f"""<div class="printhead"><img src="{{UP}}logo.png" alt=""><div><b>{T[lang]['brand']}</b><span>{TT_TXT['title'][i]} · {TT_TXT['upd'][i].format(d=TT['date'])}</span></div></div>
{BL.html(i, BELLS, {k: [v[i], v[4]] for k, v in TT_SUBJ.items()}, "#pickh", CAL.closed(i))}
<section class="ttchg card" id="ttchg" hidden aria-live="polite"></section>
<div class="ttwrap" data-pdf="{f"{{UP}}pdf/{lang}/" if TCL.PDF_OK else ""}">
  <div class="ttside"><div class="ttclock card" hidden><span class="ckic"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg></span><div><small>{TT_TXT['clock'][i]}</small><b id="clk">--:--</b></div><p id="status"></p><div class="pbar"><i id="barfill"></i></div></div>
  <div class="ttpick card"><div class="seg mode" role="group"><button type="button" class="on" data-m="class"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500M16 6a3 3 0 0 1 0 5.500M18 14.500c1.700.8 2.700 2.500 3 5"/></svg>{TT_TXT['m_cls'][i]}</button><button type="button" data-m="teacher"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="11" rx="2"/><path d="M8 20l4-5 4 5M8 9h8"/></svg>{TT_TXT['m_tch'][i]}</button><button type="button" data-m="free"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>{TT_TXT['m_free'][i]}</button></div>
    <h2 id="pickh">{TT_TXT['pick'][i]}</h2><div class="grades" id="grades">{picker}</div>
    <div id="tpick" hidden><select id="tsel" aria-label="{TT_TXT['pickt'][i]}"></select></div><p class="note" id="fhint" hidden>{TT_TXT['fp_hint'][i]}</p></div>{bells}</div>
  <div class="ttmain card">
    <div class="tthead"><div><p class="ttcls" id="ttcls"></p><p class="note" id="ttcount"></p></div><button type="button" class="ttsh" id="ttsh" hidden><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg><span>{TT_TXT['sh'][i]}</span></button>
      <div class="seg" role="group"><button type="button" class="on" data-v="day">{TT_TXT['day_v'][i]}</button><button type="button" data-v="week">{TT_TXT['week_v'][i]}</button></div></div>
    <div class="quick" id="quick"><button type="button" data-q="today" data-d="TODAY">{TT_TXT['today'][i]}</button><button type="button" data-q="tom" data-d="TOM">{TT_TXT['tom'][i]}</button></div>
    <div class="dtabs" id="dtabs" role="tablist"></div>
    <div id="freebox" hidden><div class="ffor" id="ffor" hidden></div><h3 class="fh">{TT_TXT['fp_h'][i]}</h3><div class="fper" id="fper"></div>
      <select id="fsub" aria-label="{TT_TXT['fsubj'][i]}"></select><div id="fres"></div></div>
    <ol class="lessons" id="lessons"></ol>
    <div class="scroll" id="week" hidden></div>
    <p class="ttatt" id="ttatt" hidden></p>
  </div>
<dialog class="ttshd" id="ttshd"><button type="button" class="ttshx" aria-label="×">×</button><h3 id="shh"></h3><p class="note">{TT_TXT['sh_p'][i]}</p>
  <div class="ttshl"><input id="shu" readonly aria-labelledby="shh"><button type="button" class="btn p" id="shc">{TT_TXT['sh_copy'][i]}</button></div>
  <div class="ttshb"><a class="ttshtg" id="shtg" target="_blank" rel="noopener">Telegram</a><a class="ttshwa" id="shwa" target="_blank" rel="noopener">WhatsApp</a></div>
  <figure class="ttqr"><div id="shqr"></div><figcaption>{TT_TXT['sh_qr'][i]}</figcaption></figure><p class="btns ttshp"><button type="button" class="btn p" id="shp">🖨 {TT_TXT['sh_print'][i]}</button><button type="button" class="btn s" id="shpa">{TT_TXT['pt_all'][i]}</button></p></dialog>
<script>{open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs", "qr.js"), encoding="utf-8").read()}</script>
</div>
<div class="tttools"><a class="btn s" id="ttprint" href="#" download hidden>{TT_TXT['print'][i]}</a><button type="button" class="btn p" id="ttinst" hidden>{TT_TXT['install'][i]}</button><span class="note" id="ttios" hidden>{TT_TXT['ios'][i]}</span></div>
<p class="note">{TT_TXT['upd'][i].format(d=TT['date'])}</p>
<script id="ttdata" type="application/json">{data}</script>"""

TT_JS = r"""
  const td=document.getElementById('ttdata');
  if(td){
    const D=JSON.parse(td.textContent),C=D.c,S=D.s,X=D.t,B=D.b,IC=D.ic||{},K=['mon','tue','wed','thu','fri'];
    const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    const mm=s=>{const[h,m]=s.split(':');return +h*60+ +m};
    const now=()=>{const p={};new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Samarkand',weekday:'long',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).forEach(x=>p[x.type]=x.value);return {wd:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].indexOf(String(p.weekday).slice(0,3)),h:+p.hour,m:+p.minute,s:+p.second}};
    const subj=k=>S[k]||[k,'#0b5f78'];
    // teacher index
    const TI={},TS={},TSS={},TSN={};
    for(const c in C)for(const k of K)for(const p in (C[c][k]||{}))for(const [s,t] of C[c][k][p]){if(!t)continue;((TI[t]=TI[t]||{})[k]=TI[t][k]||{})[p]=[c,s];(TSS[t]=TSS[t]||new Set()).add(s);const q=(TSN[t]=TSN[t]||{});q[s]=(q[s]||0)+1}
    for(const t in TSN)TS[t]=Object.keys(TSN[t]).sort((a,b)=>TSN[t][b]-TSN[t][a])[0];
    // ---- one-day changes: substitutes, cancelled / extra / moved lessons, teachers away ----
    let CH=D.ch||[],EC={},FIND=null;
    const TODAY=(()=>{const p={};new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Samarkand',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()).forEach(x=>p[x.type]=x.value);return p.year+'-'+p.month+'-'+p.day})();
    const dOf=d=>{const t=new Date(TODAY+'T00:00:00Z'),wd=(t.getUTCDay()+6)%7;let off=d-wd;if(wd>4||d<wd)off+=7;t.setUTCDate(t.getUTCDate()+off);return t.toISOString().slice(0,10)};
    const chOn=d=>{const dt=dOf(d);return CH.filter(x=>x.d===dt)};
    const away=(t,d)=>chOn(d).some(x=>x.k==='away'&&x.t===t);
    const OFF=l=>!!l&&(l.chg==='cancel'||l.chg==='moveout'||l.chg==='subout');
    function clsLes(c,d){const L=(C[c]||{})[K[d]]||{},o={};
      for(const p in L){const l=L[p],s=subj(l[0][0]);o[p]={name:s[0],col:s[1],sk:l[0][0],t:l.map(x=>x[1]).filter(Boolean),g:l.length>1}}
      for(const x of chOn(d)){if(x.c!==c)continue;const b=o[x.p];
        if(x.k==='cancel'&&b)o[x.p]=Object.assign({},b,{chg:'cancel',n:x.n});
        else if(x.k==='sub'&&b){const s=x.s?subj(x.s):[b.name,b.col];o[x.p]=Object.assign({},b,{name:s[0],col:s[1],sk:x.s||b.sk,t:b.t.map(n=>(!x.o||n===x.o)?x.t:n),chg:'sub',was:x.o||b.t[0],n:x.n})}
        else if(x.k==='add'){const s=subj(x.s);o[x.p]={name:s[0],col:s[1],sk:x.s,t:x.t?[x.t]:[],chg:'add',n:x.n}}
        else if(x.k==='move'&&b){o[x.q]=Object.assign({},b,{chg:'movein',from:x.p,n:x.n});o[x.p]=Object.assign({},b,{chg:'moveout',to:x.q,n:x.n})}}
      return o}
    function eff(d){if(EC[d])return EC[d];const R={};
      for(const c in C){const cl=clsLes(c,d),base=C[c][K[d]]||{};
        for(const p in cl){const l=cl[p],bt=(base[p]||[]).map(x=>x[1]);
          const put=(t,v)=>{const r=(R[t]=R[t]||{}),e=r[p];if(e&&!OFF(e)&&OFF(v))return;r[p]=v};
          for(const t of l.t){const mine=l.chg==='sub'?(bt.includes(t)?'':'sub'):l.chg;put(t,{c,sk:l.sk,chg:mine,from:l.from,to:l.to,n:l.n,was:mine==='sub'?l.was:''})}
          if(l.chg==='sub')for(const t of bt)if(!l.t.includes(t))put(t,{c,sk:base[p][0][0],chg:'subout',by:l.t.filter(n=>!bt.includes(n)).join(', '),n:l.n})}}
      return EC[d]=R}
    const tnames=Object.keys(TI).sort((a,b)=>a.localeCompare(b));
    const slug=t=>'t-'+t.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/-+$/,'');
    // select options grouped by subject
    const groups={};tnames.forEach(t=>(groups[TS[t]]=groups[TS[t]]||[]).push(t));
    $('tsel').innerHTML=`<option value="">${X.pickt}</option>`+Object.keys(groups).sort((a,b)=>subj(a)[0].localeCompare(subj(b)[0])).map(g=>`<optgroup label="${esc(subj(g)[0])}">`+groups[g].map(t=>`<option value="${esc(t)}">${esc(t)}</option>`).join('')+'</optgroup>').join('');
    const N0=now(),today=N0.wd<=4?N0.wd:-1,tomorrow=N0.wd>=4?0:N0.wd+1;
    let day=today<0?0:today,view='day',mode='class',cls=null,tch=null;
    {const qt=document.querySelector('#quick [data-q=today]'),qm=document.querySelector('#quick [data-q=tom]');qt.dataset.d=today;qt.hidden=today<0;qm.dataset.d=tomorrow;}
    try{cls=localStorage.getItem('ttcls');tch=localStorage.getItem('tttch');mode=localStorage.getItem('ttmode')||'class'}catch(e){}
    const h=(location.hash||'').slice(1);
    if(h==='free')mode='free';
    else if(C[h.toUpperCase()]){cls=h.toUpperCase();mode='class'}
    else if(h.startsWith('t-')){const f=tnames.find(t=>slug(t)===h);if(f){tch=f;mode='teacher'}}
    if(!C[cls])cls=null;if(!TI[tch])tch=null;
    const sel=()=>mode==='class'?cls:tch;
    // free-teacher state: default = current (or next) period today
    const fsel=new Set();let fsub='';
    {const n=now(),cur=n.h*60+n.m;let p0=B.findIndex(b=>cur<mm(b[1]));if(p0<0||today<0)p0=0;fsel.add(p0+1)}
    $('fper').innerHTML=B.map((b,k)=>`<button type="button" data-p="${k+1}"><b>${k+1}</b><small>${b[0]}</small></button>`).join('')+`<button type="button" data-p="all" class="fall">${X.allday}</button>`;
    $('fsub').innerHTML=`<option value="">${X.fsubj}</option>`+[...new Set(Object.values(TS))].sort((a,b)=>subj(a)[0].localeCompare(subj(b)[0])).map(s=>`<option value="${esc(s)}">${esc(subj(s)[0])}</option>`).join('');
    function renderFree(){
      const ps=[...fsel].sort((a,b)=>a-b),E=eff(day),isT=day===today;
      document.querySelectorAll('#fper button').forEach(b=>b.classList.toggle('on',b.dataset.p==='all'?fsel.size===B.length:fsel.has(+b.dataset.p)));
      $('ttcls').textContent=X.m_free;
      $('ttcount').textContent=X.days[day]+(ps.length?' · '+ps.join(', ')+' ('+B[ps[0]-1][0]+' – '+B[ps[ps.length-1]-1][1]+')':'');
      {const f=$('ffor'),on=FIND&&FIND.d===day;f.hidden=!on;if(on)f.innerHTML=`<span class="ffic"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></span><div><b>${esc(X.f_for.replace('{c}',FIND.c).replace('{p}',FIND.p).replace('{s}',subj(FIND.sk)[0]))}</b><small>${esc(X.f_forh.replace('{t}',FIND.t.map(n=>TPL[n]?TPL[n][3]:n).join(', ')))}</small></div><a class="ffback" href="#${esc(FIND.c)}">← ${esc(FIND.c)}</a></div><button type="button" class="ffx" aria-label="×">×</button>`}
      if(!ps.length){$('fres').innerHTML=`<p class="note">${X.pickp}</p>`;return}
      const busy=[],off=[],gone=[];
      for(const t of tnames){if(fsub&&!(TSS[t]||new Set()).has(fsub))continue;const L=E[t]||{},act=Object.keys(L).filter(p=>!OFF(L[p])).map(Number);
        if(ps.some(p=>act.includes(p)))continue;
        const x=TPL[t],r=isT&&ST&&x&&x[4]?ST[x[4]]:null,aw=away(t,day),st=aw?'excused':(r?(r.st==='noout'?'in':r.st):null);
        const after=act.filter(p=>p>ps[ps.length-1]).sort((a,b)=>a-b)[0];
        const o={t,x,st,n:act.length,same:!!(FIND&&FIND.d===day&&(TSS[t]||new Set()).has(FIND.sk)),nx:after?X.nextl.replace('{p}',after).replace('{c}',L[after].c):''};
        if(aw||st==='absent'||st==='excused'||st==='left')gone.push(o);else (o.n||st==='in'?busy:off).push(o)}
      const srt=(a,b)=>(b.same-a.same)||((b.st==='in')-(a.st==='in'))||a.t.localeCompare(b.t);busy.sort(srt);off.sort(srt);gone.sort(srt);
      const I_CALL='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h3l2 5-2 1.5a11 11 0 0 0 6 6l1.5-2 5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z"/></svg>';
      const card=o=>{const x=o.x,sj=subj(TS[o.t]),ini=esc((x?x[2]:o.t).split(' ').map(w=>w[0]).join('').slice(0,2)),sub=[...(TSS[o.t]||[])].sort((a,b)=>TSN[o.t][b]-TSN[o.t][a]).map(s=>subj(s)[0]).join(', ');
        const badge=(o.same?`<em class="fsame">★ ${esc(X.f_same)}</em>`:'')+(o.st==='in'?`<em class="fin">${esc(X.f_atn)}</em>`:o.st&&AM[o.st]?`<em class="fst s-${o.st}">${esc(AM[o.st])}</em>`:'');
        return `<li style="--sc:${sj[1]}"${o.same?' class="same"':''}>${x&&x[1]?`<img class="fav" src="${x[1]}" alt="" width="40" height="40" loading="lazy">`:`<span class="fav">${ini}</span>`}<div class="fi">${x?`<a class="fn" href="${x[0]}">${esc(x[3]||o.t)}</a>`:`<b class="fn">${esc(o.t)}</b>`}<small>${esc(sub)}${o.n?' · '+X.l_day.replace('{n}',o.n):''}${o.nx?' · '+esc(o.nx):''}</small>${badge?`<span class="fbad">${badge}</span>`:''}</div>${x&&x[5]?`<a class="fcall" href="tel:${x[5]}" title="${esc(X.f_call)}" aria-label="${esc(X.f_call)} ${esc(x[3]||o.t)}">${I_CALL}</a>`:''}</li>`};
      let out=`<p class="fcount">${X.free_n.replace('{n}',busy.length+off.length)}</p>`;
      if(!busy.length&&!off.length)out=`<p class="note">${X.nonef}</p>`;
      if(busy.length)out+=`<h4>${X.teach_day}</h4><ul class="flist">${busy.map(card).join('')}</ul>`;
      if(off.length)out+=`<details${busy.length?'':' open'}><summary>${X.no_day} (${off.length})</summary><ul class="flist dim">${off.map(card).join('')}</ul></details>`;
      if(gone.length)out+=`<details><summary>${X.f_out} (${gone.length})</summary><ul class="flist gone">${gone.map(card).join('')}</ul></details>`;
      $('fres').innerHTML=out}
    function renderChg(){const box=$('ttchg');if(!box)return;const ds=[...new Set(CH.map(x=>x.d))].filter(d=>d>=TODAY).sort().slice(0,2);
      if(!ds.length){box.hidden=true;return}
      const wOf=dt=>(new Date(dt+'T00:00:00Z').getUTCDay()+6)%7;
      const dl=dt=>{const t=new Date(dt+'T00:00:00Z');return (dt===TODAY?X.today+' · ':'')+(X.days[wOf(dt)]||'')+', '+t.getUTCDate()+'.'+String(t.getUTCMonth()+1).padStart(2,'0')};
      let h=`<h2><span class="bic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4L3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7"/></svg></span>${esc(X.ch_h)}</h2><div class="chcols">`;
      for(const dt of ds){const w=wOf(dt),L=CH.filter(x=>x.d===dt).sort((a,b)=>(a.k==='away')-(b.k==='away')||(a.c||'').localeCompare(b.c||'',undefined,{numeric:true})||(a.p||0)-(b.p||0));
        h+=`<div class="chday"><h3>${esc(dl(dt))}<em>${L.length}</em></h3><ul class="chl">`+L.map(x=>{
          if(x.k==='away')return `<li class="c-away"><span class="chc">${TPL[x.t]&&TPL[x.t][1]?`<img src="${TPL[x.t][1]}" alt="">`:'👤'}</span><div><b>${esc(TPL[x.t]?TPL[x.t][3]:x.t)}</b><small>${esc(X.ch_away)}${x.n?' · '+esc(x.n):''}</small></div></li>`;
          const base=((C[x.c]||{})[K[w]]||{})[x.p],sn=x.s&&x.k!=='sub'?subj(x.s)[0]:base?subj(base[0][0])[0]:'';
          const d={sub:X.ch_sub+': '+tn(x.t)+' · '+X.ch_inst.replace('{t}',tn(x.o||(base?base[0][1]:''))),cancel:X.ch_cancel,add:X.ch_add+(x.t?' · '+tn(x.t):''),move:X.ch_to.replace('{p}',x.q)}[x.k]||'';
          const col=x.k==='add'?subj(x.s)[1]:base?subj(base[0][0])[1]:'#0b5f78';
          return `<li class="c-${x.k}${mode==='class'&&x.c===cls?' mine':''}" style="--sc:${col}"><button type="button" data-c="${esc(x.c)}" data-d="${w}" title="${esc(X.ch_open)}"><span class="chc">${esc(x.c)}</span><div><b>${esc(X.lno.replace('{p}',x.p))} · ${esc(sn)}${x.k==='sub'&&x.s?' → '+esc(subj(x.s)[0]):''}</b><small>${esc(d)}${x.n?' · '+esc(x.n):''}</small></div></button></li>`}).join('')+'</ul></div>'}
      box.innerHTML=h+'</div>';box.hidden=false}
    // lessons of the selected class/teacher on day index d: {p:{name,col,sub}}
    const TPL=D.tp||{};let ST=null,STU='';
    const AM={absent:X.a_abs,excused:X.a_exc,waiting:X.a_wait,late_notice:X.a_late,left:X.a_left};
    const nowMin=()=>{const n=now();return n.h*60+n.m};
    const stOf=(x,p,nm)=>{if(nm&&away(nm,day))return 'excused';if(!ST||!x||!x[4]||day!==today)return null;const r=ST[x[4]];if(!r)return null;let st=r.st;
      const e=B[p-1]?mm(B[p-1][1]):0,a=B[p-1]?mm(B[p-1][0]):0,n=nowMin();
      if(st==='noout')st='in';
      if(n>=e&&st!=='absent'&&st!=='excused')return null;          /* lesson already over: no warning */
      if(st==='waiting'&&n<a-40)return null;                          /* too early to worry */
      if(st==='left'&&n<e&&!(r.out))return null;
      return st};
    const tchips=(c,p)=>{let warn=[];const ch=c.t.map(n=>{const x=TPL[n];const st=x?stOf(x,p,n):(away(n,day)?'excused':null);
        if(st&&AM[st])warn.push([st,x[2]]);
        const cls='tttc'+(st?' st-'+st:'');const dot=st?`<em class="ttdot" title="${esc(st==='in'?X.a_in:(AM[st]||''))}"></em>`:'';
        if(!x)return `<span class="tttc"><i>${esc(n.split(' ').map(w=>w[0]).join(''))}</i>${esc(n)}</span>`;
        return `<a class="${cls}" href="${x[0]}" title="${esc(x[3]||x[2])}">${x[1]?`<img src="${x[1]}" alt="" width="24" height="24" loading="lazy">`:`<i>${esc(x[2].split(' ').map(w=>w[0]).slice(0,2).join(''))}</i>`}${esc(x[2])}${dot}</a>`}).join('');
      const w=warn.map(([st,nm])=>`<span class="ttwarn w-${st}">${st==='late_notice'||st==='waiting'?'⏳':'⚠'} ${esc(AM[st])}${c.t.length>1?' · '+esc(nm):''}</span>`).join('');
      const fb=mode==='class'&&warn.length?`<button type="button" class="ttfind" data-p="${p}"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>${esc(X.f_find)}</button>`:'';
      return '<span class="ttt">'+ch+(c.g?`<small class="tttg">${esc(X.groups)}</small>`:'')+'</span>'+w+fb};
    const tn=n=>TPL[n]?TPL[n][2]:n;
    const chgB=c=>{if(!c.chg)return '';const m={cancel:X.ch_cancel,sub:X.ch_sub+' · '+X.ch_inst.replace('{t}',tn(c.was||'')),add:X.ch_add,movein:X.ch_from.replace('{p}',c.from),moveout:X.ch_to.replace('{p}',c.to),subout:X.ch_by.replace('{t}',(c.by||'').split(', ').map(tn).join(', '))}[c.chg]||'';
      return `<span class="chgb c-${c.chg}"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4L3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7"/></svg>${esc(m)}</span>`+(c.n?`<small class="chgn">${esc(c.n)}</small>`:'')};
    const loadAtt=()=>{if(!D.au||!window.fetch)return;fetch(D.au+'?view=today',{cache:'no-store'}).then(r=>r.json()).then(d=>{if(!d||!d.t)return;ST=d.t;STU=d.updated||'';render()}).catch(()=>{})};
    function les(d){const o={};
      if(mode==='class'&&cls){const L=clsLes(cls,d);for(const p in L){const l=L[p];o[p]=Object.assign({},l,{sub:l.t.join(' · ')+(l.g?' — '+X.groups:'')})}}
      if(mode==='teacher'&&tch){const L=eff(d)[tch]||{};for(const p in L){const l=L[p],s=subj(l.sk);o[p]=Object.assign({},l,{name:l.c+' '+X.cls,col:s[1],sub:s[0]})}}
      return o}
    function render(){
      document.querySelectorAll('.mode button').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));
      $('grades').hidden=mode!=='class';$('tpick').hidden=mode!=='teacher';$('fhint').hidden=mode!=='free';$('pickh').textContent=mode==='class'?X.pick:mode==='teacher'?X.pickt:X.fp_h;
      const isF=mode==='free';$('freebox').hidden=!isF;$('ttprint').hidden=true;document.querySelector('.ttmain .seg').hidden=isF;
      if(isF){const main=document.querySelector('.ttmain');main.classList.remove('empty');view='day';$('quick').hidden=false;$('lessons').hidden=true;$('week').hidden=true;
        document.querySelectorAll('#quick button').forEach(b=>b.classList.toggle('on',+b.dataset.d===day&&((b.dataset.q==='today'&&day===today)||(b.dataset.q==='tom'&&day===tomorrow))));
        $('dtabs').hidden=false;$('dtabs').innerHTML=K.map((k,n)=>`<button type="button" role="tab" aria-selected="${n===day}" data-d="${n}"><b>${X.short[n]}</b><small>${n===today?X.today:n===tomorrow?X.tom:''}</small></button>`).join('');
        renderFree();renderChg();{const a=$('ttatt'),show=ST&&day===today;a.hidden=!show;if(show)a.textContent=X.a_note.replace('{t}',STU)}tick();return}
      document.querySelectorAll('.cl').forEach(b=>b.classList.toggle('on',mode==='class'&&b.dataset.c===cls));
      $('tsel').value=tch||'';
      const main=document.querySelector('.ttmain'),cur=sel();main.classList.toggle('empty',!cur);
      if(!cur){$('ttcls').textContent=mode==='class'?X.pick:X.pickt;$('ttcount').textContent='';$('dtabs').innerHTML='';$('lessons').innerHTML='';$('week').hidden=true;$('quick').hidden=true;tick();return}
      if(mode==='class'){const h=(D.hd||{})[cls];$('ttcls').innerHTML=esc(cls+' '+X.cls)+(h?`<span class="tthd">${esc(X.ht)}: <b>${esc(h)}</b></span>`:'')}else $('ttcls').textContent=tch;
      $('quick').hidden=view!=='day';
      document.querySelectorAll('#quick button').forEach(b=>b.classList.toggle('on',+b.dataset.d===day&&((b.dataset.q==='today'&&day===today)||(b.dataset.q==='tom'&&day===tomorrow))));
      $('dtabs').innerHTML=K.map((k,n)=>{const LL=les(n),c=Object.values(LL).filter(l=>!OFF(l)).length,hc=Object.values(LL).some(l=>l.chg);return `<button type="button" role="tab" aria-selected="${n===day}" data-d="${n}"${hc?' class="hch"':''}><b>${X.short[n]}${hc?'<i class="chdot"></i>':''}</b><small>${n===today?X.today:n===tomorrow?X.tom:X.count.replace('{n}',c)}</small></button>`}).join('');
      $('dtabs').hidden=view!=='day';
      const ls=les(day),ps=Object.keys(ls).map(Number),max=ps.length?Math.max(...ps):0,min=ps.length?Math.min(...ps):1;
      {const nc=Object.values(ls).filter(l=>l.chg).length,aw=mode==='teacher'&&away(tch,day);
      $('ttcount').innerHTML=view==='day'?esc(X.days[day]+' · '+X.count.replace('{n}',ps.filter(p=>!OFF(ls[p])).length))+(nc?` <span class="chcnt">${esc(X.ch_n.replace('{n}',nc))}</span>`:'')+(aw?` <span class="chcnt aw">${esc(X.ch_away)}</span>`:''):esc(mode==='teacher'?subj(TS[tch])[0]:'')}
      let out='';
      if(!ps.length)out=`<li class="free"><span class="pn">–</span><div><b>${X.nol}</b></div></li>`;
      for(let p=min;p<=max&&ps.length;p++){const c=ls[p],tm=B[p-1]?B[p-1][0]+' – '+B[p-1][1]:'';
        if(!c){out+=`<li class="free" data-p="${p}"><span class="pn">${p}</span><div><b>${X.free}</b><small>${tm}</small></div></li>`;continue}
        const off=OFF(c);
        out+=`<li style="--sc:${c.col}" data-p="${p}"${c.chg?` class="chg${off?' off':''}"`:''}><span class="pn">${p}</span><div><span class="tm">${tm}</span><b>${esc(c.name)}</b>${chgB(c)}${c.t&&c.t.length&&!off?tchips(c,p):`<small>${esc(c.sub)}</small>`}</div><span class="si"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${IC[c.col]||''}</svg></span></li>`}
      $('lessons').innerHTML=out;$('lessons').hidden=view!=='day';
      if(view==='week'){const W=K.map((k,n)=>les(n));let mp=0;W.forEach(o=>Object.keys(o).forEach(p=>mp=Math.max(mp,+p)));
        let tb='<table class="wk"><thead><tr><th>#</th>'+K.map((k,n)=>`<th${n===today?' class="td"':''}>${X.short[n]}</th>`).join('')+'</tr></thead><tbody>';
        for(let p=1;p<=mp;p++){tb+=`<tr><th>${p}<small>${B[p-1]?B[p-1][0]:''}</small></th>`+W.map((o,n)=>{const c=o[p],cl=n===today?' class="td"':'';if(!c)return `<td${cl}></td>`;return `<td${cl} data-p="${p}" data-d="${n}"><span style="--sc:${c.col}"${c.chg?` class="chg${OFF(c)?' off':''}"`:''}>${esc(mode==='teacher'?c.name.split(' ')[0]:c.name)}</span></td>`}).join('')+'</tr>'}
        $('week').innerHTML=tb+'</tbody></table>'}
      $('week').hidden=view!=='week';
      if(view==='week'&&today>=0){const w=$('week'),th=w.querySelector('th.td');if(th&&w.scrollWidth>w.clientWidth)w.scrollLeft=Math.max(0,th.offsetLeft-60)}
      {const hh=mode==='class'&&cls?'#'+cls:mode==='teacher'&&tch?'#'+slug(tch):mode==='free'?'#free':'';if(hh&&location.hash!==hh)history.replaceState(null,'',hh)}
      $('ttsh').hidden=!(mode==='class'&&cls);
      {const a=$('ttatt'),show=ST&&((mode==='class'&&cls)||mode==='free')&&view==='day'&&day===today;a.hidden=!show;if(show)a.textContent=X.a_note.replace('{t}',STU)}
      pdfLink();renderChg();tick();
    }
    function tick(){
      const n=now(),cur=n.h*60+n.m+n.s/60;$('clk').textContent=String(n.h).padStart(2,'0')+':'+String(n.m).padStart(2,'0');
      let msg='',pct=0,live=0;const d=n.wd<=4?n.wd:-1;
      const L=mode!=='free'&&sel()&&d>=0?les(d):null,ps0=L?Object.keys(L).filter(p=>!OFF(L[p])).map(Number):null;
      if(d<0)msg=X.off;else{const ps=B.map((b,k)=>k+1).filter(p=>!ps0||ps0.includes(p));
        if(!ps.length)msg=X.off;
        else if(cur<mm(B[ps[0]-1][0]))msg=X.before.replace('{t}',B[ps[0]-1][0]);
        else if(cur>=mm(B[ps[ps.length-1]-1][1]))msg=X.done;
        else for(const p of ps){const a=mm(B[p-1][0]),e=mm(B[p-1][1]);
          if(cur>=a&&cur<e){live=p;pct=(cur-a)/(e-a)*100;const nm=L&&L[p]?L[p].name+' · ':'';msg=`<b>${X.now}: ${X.lno.replace('{p}',p)}</b> · ${esc(nm)}${X.ends.replace('{m}',Math.ceil(e-cur))}`;break}
          if(cur<a){const nx=L&&L[p]?' · '+esc(L[p].name):'';msg=`<b>${X.brk}</b> · ${X.next.replace('{t}',B[p-1][0])}${nx}`;break}}}
      $('status').innerHTML=msg;$('barfill').style.width=pct+'%';document.querySelector('.ttclock').classList.toggle('live',!!live);
      document.querySelectorAll('#lessons li').forEach(li=>li.classList.toggle('cur',!!live&&day===d&&+li.dataset.p===live));
      document.querySelectorAll('.btab tr').forEach(r=>r.classList.toggle('cur',!!live&&+r.dataset.p===live));
      document.querySelectorAll('#week td[data-p]').forEach(c=>c.classList.toggle('now',!!live&&+c.dataset.d===d&&+c.dataset.p===live));
    }
    setInterval(tick,15000);
    {const dlg=$('ttshd');
      $('ttsh').addEventListener('click',()=>{if(!cls)return;const u=location.origin+location.pathname+'#'+encodeURIComponent(cls),t=X.sh_h.replace('{c}',cls);
        $('shh').textContent=t;$('shu').value=u;$('shtg').href='https://t.me/share/url?url='+encodeURIComponent(u)+'&text='+encodeURIComponent(t);
        $('shwa').href='https://wa.me/?text='+encodeURIComponent(t+' '+u);
        $('shqr').innerHTML=window.QR?QR.svg(u,{ecl:'M',dark:'#0b5f78',border:2}):'';$('shc').textContent=X.sh_copy;
        if(dlg.showModal)dlg.showModal();else dlg.setAttribute('open','')});
      dlg.addEventListener('click',e=>{if(e.target===dlg||e.target.closest('.ttshx'))dlg.close()});
      $('shc').addEventListener('click',()=>{const u=$('shu').value;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(()=>{$('shc').textContent=X.sh_ok}).catch(()=>{$('shu').select()})});
      const abs=u=>new URL(u,location.href).href;
      const poster=c=>{const u=location.origin+location.pathname+'#'+encodeURIComponent(c),hd=(D.hd||{})[c],hp=(D.hdp||{})[c],g=parseInt(c),
          q=window.QR?QR.svg(u,{ecl:'Q',dark:'#0b3b4c',border:0}):'',W=C[c]||{};
        let mp=0;K.forEach(k=>Object.keys(W[k]||{}).forEach(p=>mp=Math.max(mp,+p)));
        let grid='<table class="wk"><thead><tr><th></th>'+K.map((k,n)=>`<th>${esc(X.days[n])}</th>`).join('')+'</tr></thead><tbody>';
        for(let p=1;p<=mp;p++){grid+=`<tr><th><b>${p}</b><small>${B[p-1]?B[p-1][0]+'–'+B[p-1][1]:''}</small></th>`+K.map(k=>{const l=(W[k]||{})[p];if(!l)return '<td></td>';const sj=subj(l[0][0]);
          return `<td><span style="--sc:${sj[1]}">${esc(sj[0])}${l.length>1?'<i>½</i>':''}</span></td>`}).join('')+'</tr>'}
        grid+='</tbody></table>';
        const tm={};K.forEach(k=>Object.values(W[k]||{}).forEach(l=>l.forEach(x=>{if(x[1]){const sj=subj(x[0]);(tm[x[1]]=tm[x[1]]||{s:new Set(),c:sj[1]}).s.add(sj[0])}})));
        const tch=Object.keys(tm).map(n=>{const x=TPL[n],nm=x?(x[3]||x[2]).split(' ').slice(0,2).join(' '):n;return [nm,x&&x[1]?abs(x[1]):'',[...tm[n].s].join(', '),tm[n].c]}).sort((a,b)=>a[2].localeCompare(b[2])||a[0].localeCompare(b[0]));
        const tl=tch.map(t=>`<li style="--sc:${t[3]}">${t[1]?`<img src="${t[1]}" alt="">`:`<i>${esc(t[0].split(' ').map(w=>w[0]).slice(0,2).join(''))}</i>`}<span><b>${esc(t[0])}</b><small>${esc(t[2])}</small></span></li>`).join('');
        return `<section class="pg"><div class="top"><img class="lg" src="${abs(D.logo)}" alt=""><div><b>${esc(X.pt_school)}</b><span>kegeyliqm.uz</span></div></div>
<div class="orn"></div><div class="hero"><div class="cls"><span class="g g${g}">${esc(c)}</span><small>${esc(X.cls)}</small></div>
${hd?`<div class="hd">${hp?`<img src="${abs(hp)}" alt="">`:''}<div><small>${esc(X.pt_head)}</small><b>${esc(hd)}</b></div></div>`:''}
<div class="qrw"><div class="qr">${q}<span class="ql"><img src="${abs(D.logo)}" alt=""></span></div><div class="qt"><b>${esc(X.pt_scan)}</b><span>📱 ${esc(X.pt_cam)}</span></div></div></div>
<h3>📅 ${esc(X.pt_week)}</h3>${grid}<p class="upd">${esc(X.upd.replace('{d}',D.dt||''))} · ½ — ${esc(X.groups)} · ${esc(X.pt_live2)}</p>
<h3>👩‍🏫 ${esc(X.pt_tch)}</h3><ul class="tl">${tl}</ul>
<div class="ft"><span>🌐 kegeyliqm.uz</span><span>✈ t.me/Kegeyliqanigelestirilgenmektebi</span><span>☎ +998 90 654 33 98</span></div><div class="orn"></div></section>`};
      const printP=cs=>{const w=window.open('','_blank');if(!w)return;
        w.document.write(`<!doctype html><html lang="${document.documentElement.lang}"><meta charset="utf-8"><title>${esc(cs.length>1?X.pt_all:cs[0])}</title>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Inter,Arial,sans-serif;color:#0f2530;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:210mm;height:297mm;padding:0 14mm;display:flex;flex-direction:column;page-break-after:always;overflow:hidden;position:relative}
.top{display:flex;align-items:center;gap:4mm;padding:6mm 0 3mm}.top .lg{width:17mm;height:17mm}.top b{display:block;font:700 14pt/1.2 Inter Tight,Inter,sans-serif;color:#0b5f78}.top span{font-size:10pt;color:#55707c}
.orn{height:5mm;margin:0 -14mm;background:url("${D.orn}") repeat-x;background-size:auto 100%}
.hero{display:grid;grid-template-columns:1fr auto;grid-template-areas:"c q" "h q";gap:2mm 8mm;align-items:center;margin:4mm 0 2mm}
.cls{grid-area:c}.cls .g{display:block;font:700 66pt/1 Inter Tight,Inter,sans-serif;color:#0b5f78;letter-spacing:-1pt}
.g5{color:#0e7490!important}.g6{color:#2563eb!important}.g7{color:#7c3aed!important}.g8{color:#be185d!important}.g9{color:#d97706!important}.g10{color:#15803d!important}.g11{color:#a3202c!important}
.cls small{display:block;font:600 14pt Inter,sans-serif;color:#55707c;text-transform:uppercase;letter-spacing:3pt;margin-top:1mm}
.hd{grid-area:h;display:flex;align-items:center;gap:3mm;justify-self:start;padding:2mm 6mm 2mm 2mm;border-radius:20mm;background:#eef6f8;border:1px solid #cfe3e9}
.hd img{width:14mm;height:14mm;border-radius:50%;object-fit:cover;border:.8mm solid #fff}.hd small{display:block;font-size:9pt;color:#55707c}.hd b{font-size:12pt}
.qrw{grid-area:q;display:flex;flex-direction:column;align-items:center;gap:2.5mm;padding:4mm;border-radius:6mm;background:linear-gradient(135deg,#0b5f78,#127591);color:#fff;width:58mm}
.qr{position:relative;width:48mm;height:48mm;background:#fff;border-radius:4mm;padding:3.5mm}.qr svg{width:100%;height:100%;display:block}
.ql{position:absolute;left:50%;top:50%;width:12mm;height:12mm;transform:translate(-50%,-50%);background:#fff;border-radius:50%;padding:1mm}.ql img{width:100%;height:100%}
.qt{text-align:center}.qt b{display:block;font:700 11pt/1.25 Inter,sans-serif}.qt span{display:block;font-size:9pt;opacity:.9;margin-top:1mm}
h3{margin:3mm 0 1.5mm;font-size:11.5pt;color:#0b5f78}
.wk{width:100%;border-collapse:separate;border-spacing:1mm;table-layout:fixed}
.wk thead th{font-size:9.5pt;color:#55707c;font-weight:700;padding-bottom:.5mm}.wk thead th:first-child{width:23mm}
.wk tbody th{text-align:left;font-weight:400;white-space:nowrap}.wk tbody th b{display:inline-grid;place-items:center;width:5.5mm;height:5.5mm;border-radius:50%;background:#0b5f78;color:#fff;font-size:8.5pt;margin-right:1mm}.wk tbody th small{font-size:7.5pt;color:#55707c}
.wk td{height:7.6mm;padding:0;border-radius:2mm;background:#f2f7f9}
.wk td span{display:flex;align-items:center;justify-content:space-between;gap:1mm;height:100%;padding:0 1.8mm;border-radius:2mm;font-size:8pt;line-height:1.1;font-weight:600;background:color-mix(in srgb,var(--sc) 14%,#fff);border-left:1.2mm solid var(--sc)}
.wk td i{font-style:normal;font-size:7.5pt;color:#55707c;font-weight:400}
.upd{margin:1.5mm 0 0;font-size:8.5pt;color:#55707c}
.tl{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:1.5mm}
.tl li{display:flex;align-items:center;gap:1.5mm;padding:1.2mm 1.5mm 1.2mm 1.2mm;border-radius:3mm;background:#f6f9fa;border:1px solid #dfeaee;border-left:1mm solid var(--sc);min-width:0}
.tl img,.tl i{width:7.5mm;height:7.5mm;border-radius:50%;object-fit:cover;flex:none}.tl i{display:grid;place-items:center;background:var(--sc);color:#fff;font:700 7.5pt Inter,sans-serif;font-style:normal}
.tl span{min-width:0}.tl b{display:block;font-size:7.6pt;line-height:1.15}.tl small{display:block;font-size:6.8pt;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#55707c;line-height:1.15}
.ft{margin-top:auto;display:flex;justify-content:space-between;gap:4mm;padding:4mm 0 3mm;font-size:9.5pt;color:#35505b;flex-wrap:wrap}
@media screen{body{background:#ddd}.pg{background:#fff;margin:10mm auto;box-shadow:0 4px 20px #0003}}</style>
<body>${cs.map(poster).join('')}<script>window.onload=function(){setTimeout(function(){print()},700)}<\/script></body></html>`);w.document.close()};
      $('shp').addEventListener('click',()=>{if(cls)printP([cls])});
      $('shpa').addEventListener('click',()=>printP(Object.keys(C).sort((a,b)=>parseInt(a)-parseInt(b)||a.localeCompare(b))));
      window.addEventListener('hashchange',()=>{const h=decodeURIComponent(location.hash.slice(1)).toUpperCase();if(C[h]&&h!==cls){cls=h;mode='class';save();render()}});
      loadAtt();setInterval(loadAtt,120000)}
    const save=()=>{try{localStorage.setItem('ttmode',mode);cls&&localStorage.setItem('ttcls',cls);tch&&localStorage.setItem('tttch',tch)}catch(e){}
      history.replaceState(null,'','#'+(mode==='free'?'free':mode==='class'?(cls||'').toLowerCase():(tch?slug(tch):'')))};
    const jump=()=>{if(innerWidth<900)document.querySelector('.ttmain').scrollIntoView({block:'start'})};
    $('grades').addEventListener('click',e=>{const b=e.target.closest('.cl');if(!b)return;cls=b.dataset.c;save();render();jump()});
    $('tsel').addEventListener('change',()=>{tch=$('tsel').value||null;save();render();if(tch)jump()});
    document.querySelectorAll('.mode button').forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.m;save();render()}));
    $('dtabs').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;day=+b.dataset.d;render()});
    $('quick').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;day=+b.dataset.d;view='day';document.querySelectorAll('.ttmain .seg button').forEach(x=>x.classList.toggle('on',x.dataset.v==='day'));render()});
    document.querySelectorAll('.ttmain .seg button').forEach(b=>b.addEventListener('click',()=>{view=b.dataset.v;document.querySelectorAll('.ttmain .seg button').forEach(x=>x.classList.toggle('on',x===b));render()}));
    const pdfBase=document.querySelector('.ttwrap').dataset.pdf;
    function pdfLink(){const a=$('ttprint'),cur=sel();a.hidden=mode==='free'||!cur;if(a.hidden)return;
      if(!pdfBase){a.href='#';a.removeAttribute('download');a.onclick=e=>{e.preventDefault();document.querySelector('.ttmain .seg [data-v=week]').click();print()};return}
      const f=mode==='class'?'c-'+cls.toLowerCase():slug(tch);a.href=pdfBase+f+'.pdf';a.setAttribute('download',(mode==='class'?cls:tch).replace(/\s+/g,'_')+'.pdf')}
    let dp=null;addEventListener('beforeinstallprompt',e=>{e.preventDefault();dp=e;$('ttinst').hidden=false});
    $('ttinst').addEventListener('click',async()=>{if(!dp)return;dp.prompt();try{await dp.userChoice}catch(e){};dp=null;$('ttinst').hidden=true});
    if(/iphone|ipad|ipod/i.test(navigator.userAgent)&&!navigator.standalone)$('ttios').hidden=false;
    $('fper').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
      if(b.dataset.p==='all'){if(fsel.size===B.length)fsel.clear();else B.forEach((x,k)=>fsel.add(k+1))}else{const p=+b.dataset.p;fsel.has(p)?fsel.delete(p):fsel.add(p)}render()});
    $('fsub').addEventListener('change',()=>{fsub=$('fsub').value;render()});
    $('lessons').addEventListener('click',e=>{const b=e.target.closest('.ttfind');if(!b||mode!=='class')return;const p=+b.dataset.p,l=les(day)[p];if(!l)return;
      const miss=l.t.filter(n=>{const x=TPL[n],st=x?stOf(x,p,n):(away(n,day)?'excused':null);return st&&st!=='in'});FIND={c:cls,p,d:day,sk:l.sk,t:miss.length?miss:l.t};
      fsel.clear();fsel.add(p);fsub='';$('fsub').value='';mode='free';save();render();jump()});
    $('ffor').addEventListener('click',e=>{if(e.target.closest('.ffx')){FIND=null;render()}else if(e.target.closest('.ffback')){e.preventDefault();cls=FIND.c;mode='class';FIND=null;save();render()}});
    $('ttchg').addEventListener('click',e=>{const b=e.target.closest('button[data-c]');if(!b)return;cls=b.dataset.c;mode='class';day=+b.dataset.d;view='day';
      document.querySelectorAll('.ttmain .seg button').forEach(x=>x.classList.toggle('on',x.dataset.v==='day'));save();render();jump()});
    {const ub=(D.logo||'').replace(/logo\.png$/,'');const got=j=>{if(!Array.isArray(j))throw 0;CH=j;EC={};render()};   /* fresh from the portal; not reached: the list of the last build */
      if(window.fetch&&ub)fetch(D.sb[0]+'/rest/v1/rpc/tc_changes',{method:'POST',headers:{apikey:D.sb[1],'Content-Type':'application/json'},body:'{}'}).then(r=>r.ok?r.json():Promise.reject()).then(got).catch(()=>fetch(ub+'changes.json',{cache:'no-store'}).then(r=>r.json()).then(got).catch(()=>{}))}
    render();
  }"""

HOME_JS = r"""
  const lb=document.getElementById('lbdata');
  if(lb){
    const L=JSON.parse(lb.textContent),X=L.t,B=L.b,K=['mon','tue','wed','thu','fri'],bar=document.getElementById('livebar'),tx=document.getElementById('lbtxt');
    const mm=s=>{const[h,m]=s.split(':');return +h*60+ +m};
    const esc=s=>String(s).replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    let mode='class',cls=null,tch=null;try{mode=localStorage.getItem('ttmode')||'class';cls=localStorage.getItem('ttcls');tch=localStorage.getItem('tttch')}catch(e){}
    const who=mode==='teacher'?tch:cls;
    if(!who){tx.textContent=X.choose;bar.hidden=false}
    else fetch(document.querySelector('link[rel=icon][href$="logo.png"]').href.replace(/logo\.png$/,'timetable.json')).then(r=>r.json()).then(D=>{
      const C=D.classes;
      function les(k){const o={};if(mode==='class'&&C[cls]){const T=C[cls][k]||{};for(const p in T)o[p]=(L.s[T[p][0][0]]||[T[p][0][0]])[0]}
        else{for(const c in C){const T=C[c][k]||{};for(const p in T)if(T[p].some(x=>x[1]===tch))o[p]=c+' '+X.cls}}return o}
      function tick(){const p={};new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Samarkand',weekday:'long',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).forEach(x=>p[x.type]=x.value);
        const wd=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].indexOf(String(p.weekday).slice(0,3)),cur=+p.hour*60+ +p.minute;let msg='';
        if(wd>4)msg=X.off;else{const O=les(K[wd]),ps=Object.keys(O).map(Number).sort((a,b)=>a-b);
          if(!ps.length)msg=X.off;else if(cur<mm(B[ps[0]-1][0]))msg=X.before.replace('{t}',B[ps[0]-1][0]);else if(cur>=mm(B[ps[ps.length-1]-1][1]))msg=X.done;
          else for(const q of ps){const a=mm(B[q-1][0]),e=mm(B[q-1][1]);if(cur>=a&&cur<e){msg=`<b>${X.now}: ${X.lno.replace('{p}',q)}</b> · ${esc(O[q])} · ${X.ends.replace('{m}',e-cur)}`;break}
            if(cur<a){msg=`<b>${X.brk}</b> · ${X.next.replace('{t}',B[q-1][0])} · ${esc(O[q])}`;break}}}
        tx.innerHTML=`<strong>${esc(who)}</strong> · ${msg}`;bar.hidden=false}
      tick();setInterval(tick,30000)}).catch(()=>{});
  }
  const yc=document.querySelectorAll('.ychips .chip');
  yc.forEach(b=>b.addEventListener('click',()=>{yc.forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.gview').forEach(v=>v.hidden=v.dataset.y!==b.dataset.y)}));
  const pcs=document.querySelectorAll('.pchips .pc');
  pcs.forEach(b=>b.addEventListener('click',()=>{pcs.forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.ppanel').forEach(p=>p.hidden=p.dataset.f!==b.dataset.f)}));
  const gq=document.getElementById('gq');
  if(gq){let gy=document.querySelector('.gyears .chip.on').dataset.y,gk='all';const rows=[...document.querySelectorAll('#glist tbody tr')],kc=document.querySelectorAll('.gkinds .chip');
    const run=()=>{const v=gq.value.trim().toLowerCase();let n=0;const cnt={all:0,uni:0,col:0,none:0};
      rows.forEach(r=>{const iy=v||gy==='all'||r.dataset.y===gy,iq=!v||r.dataset.q.includes(v);if(iy&&iq){cnt.all++;cnt[r.dataset.k]++}const ok=iy&&iq&&(gk==='all'||r.dataset.k===gk);r.hidden=!ok;if(ok)n++});
      kc.forEach(b=>{b.querySelector('em').textContent=cnt[b.dataset.k];b.hidden=b.dataset.k!=='all'&&!cnt[b.dataset.k]&&gk!==b.dataset.k});document.getElementById('gnone').hidden=n>0};
    document.querySelectorAll('.gyears .chip').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.gyears .chip').forEach(x=>x.classList.toggle('on',x===b));gy=b.dataset.y;gq.value='';run()}));
    kc.forEach(b=>b.addEventListener('click',()=>{kc.forEach(x=>x.classList.toggle('on',x===b));gk=b.dataset.k;run()}));
    gq.addEventListener('input',run);run()}
  if('serviceWorker' in navigator){const ic=document.querySelector('link[rel=icon][href$="logo.png"]');navigator.serviceWorker.register(ic.href.replace(/logo\.png$/,'sw.js')).catch(()=>{})}"""

import graduates as G
UZB = json.load(open(os.path.join(SRC, 'uzb_outline.json')))
UZB = [UZB] if isinstance(UZB[0][0][0], (int, float)) else UZB
from collections import Counter as _Ctr
GT = {
 "title": ("Pitkeriwshiler nátiyjeleri", "Graduate outcomes", "Bitiruvchilar natijalari", "Итоги выпускников"),
 "desc": ("{b}: pitkeriwshilerimiz qay jerde oqıp atır — joqarı oqıw orınları, baǵdarlar hám qalalar.", "{b}: where our graduates study — universities, fields and cities.", "{b}: bitiruvchilarimiz qayerda o‘qimoqda — oliygohlar, yo‘nalishlar va shaharlar.", "{b}: где учатся наши выпускники — вузы, направления и города."),
 "lead": ("Sońǵı tórt jılda mektebimizdi {n} oqıwshı pitkerdi. Olardıń {u} joqarı oqıw orınlarında, {c} texnikumda oqıp atır.", "{n} students graduated from our school in the last four years. {u} of them study at universities and {c} at colleges (technikums).", "So‘nggi to‘rt yilda maktabimizni {n} nafar o‘quvchi bitirdi. Ulardan {u} nafari oliygohlarda, {c} nafari texnikumlarda o‘qimoqda.", "За последние четыре года школу окончили {n} учеников. {u} из них учатся в вузах, {c} — в техникумах."),
 "s_ninst": ("túrli joqarı oqıw orınında pitkeriwshilerimiz oqıp atır (+ {c} texnikum)", "different universities where our graduates study (plus {c} technikums)", "xil oliygohda bitiruvchilarimiz o‘qimoqda (yana {c} ta texnikum)", "разных вузов, где учатся наши выпускники (и ещё {c} техникума)"),
 "s_uni": ("joqarı oqıw orınlarında oqıp atır ({p} oqıwshı)", "study at universities ({p} students)", "oliygohlarda o‘qimoqda ({p} nafar)", "учатся в вузах ({p} чел.)"),
 "s_col": ("texnikumda oqıp atır ({p} oqıwshı)", "study at colleges / technikums ({p} students)", "texnikumlarda o‘qimoqda ({p} nafar)", "учатся в техникумах ({p} чел.)"),
 "k_all": ("Barlıǵı", "All", "Barchasi", "Все"),
 "k_uni": ("Joqarı oqıw orını", "University", "Oliygoh", "Вуз"),
 "k_col": ("Texnikum", "College (technikum)", "Texnikum", "Техникум"),
 "y_uni": ("{a} joqarı oqıw orınında", "{a} at university", "{a} nafari oliygohda", "{a} в вузе"),
 "y_col": ("{a} texnikumda", "{a} at college", "{a} nafari texnikumda", "{a} в техникуме"),
 "y_of": ("{b} pitkeriwshiden", "of {b} graduates", "{b} nafar bitiruvchidan", "из {b} выпускников"),
 "s_grad": ("pitkeriwshi (2023–2026)", "graduates (2023–2026)", "bitiruvchi (2023–2026)", "выпускник (2023–2026)"),
 "s_cont": ("bilimin dawam ettirip atır ({p} oqıwshı)", "continue their education ({p} students)", "ta’limni davom ettirmoqda ({p} nafar)", "продолжают обучение ({p} чел.)"),
 "s_inst": ("joqarı oqıw orını hám texnikum", "universities and colleges", "oliygoh va texnikum", "вузов и колледжей"),
 "s_city": ("qalada oqıp atır", "cities across Uzbekistan", "shaharda o‘qimoqda", "городов Узбекистана"),
 "years_h": ("Jıllar boyınsha", "Year by year", "Yillar bo‘yicha", "По годам"),
 "of": ("{a} / {b} bilimin dawam ettiredi", "{a} of {b} continue studying", "{a} / {b} ta’limni davom ettirmoqda", "{a} из {b} продолжают обучение"),
 "where_h": ("Qay jerde oqıp atır", "Where they study", "Qayerda o‘qimoqda", "Где они учатся"),
 "all": ("Barlıq {n} oqıw orını", "All {n} institutions", "Barcha {n} ta muassasa", "Все учебные заведения ({n})"),
 "field_h": ("Tańlanǵan baǵdarlar", "Fields they chose", "Tanlangan yo‘nalishlar", "Выбранные направления"),
 "city_h": ("Ózbekstan boylap", "Across Uzbekistan", "O‘zbekiston bo‘ylab", "По всему Узбекистану"),
 "city_p": ("{n} pitkeriwshi Qaraqalpaqstannan tısqarıdaǵı joqarı oqıw orınlarında oqıp atır.", "{n} graduates study at universities outside Karakalpakstan.", "{n} nafar bitiruvchi Qoraqalpog‘istondan tashqaridagi oliygohlarda o‘qimoqda.", "{n} выпускников учатся в вузах за пределами Каракалпакстана."),
 "beyond_h": ("Qaraqalpaqstannan tısqarıdaǵı oqıw orınları", "Universities beyond Karakalpakstan", "Qoraqalpog‘istondan tashqaridagi oliygohlar", "Вузы за пределами Каракалпакстана"),
 "students": ("{n} oqıwshı", "{n} students", "{n} nafar", "{n} чел."),
 "student1": ("1 oqıwshı", "1 student", "1 nafar", "1 чел."),
 "college": ("texnikum", "college", "texnikum", "техникум"),
 "note": ("Derek: mekteptiń 2022/2023–2025/2026 oqıw jılları boyınsha kórsetkishleri. Pitkeriwshilerdiń atları olardıń ruqsatı menen járiyalandı; sertifikat nátiyjeleri tek ulıwma sanda kórsetiledi.", "Source: school records for the 2022/2023–2025/2026 school years. Graduates’ names are published with their permission; certificate results are shown as totals only.", "Manba: maktabning 2022/2023–2025/2026 o‘quv yillari bo‘yicha ko‘rsatkichlari. Bitiruvchilarning ismlari ularning roziligi bilan e’lon qilindi; sertifikat natijalari faqat umumiy sonda ko‘rsatiladi.", "Источник: данные школы за 2022/2023–2025/2026 учебные годы. Имена выпускников опубликованы с их согласия; результаты сертификатов приводятся только в общем количестве."),
 "more": ("Pitkeriwshiler haqqında", "About our graduates", "Bitiruvchilar haqida", "О наших выпускниках"),
}
GT2 = {
 "cert_h": ("Pitkeriwshilerdiń sertifikatları", "Graduates’ certificates", "Bitiruvchilarning sertifikatlari", "Сертификаты выпускников"),
 "cert_p": ("Kúshli nátiyjeler — jaqsı joqarı oqıw orınlarına jol.", "Strong results open the door to good universities.", "Kuchli natijalar — yaxshi oliygohlarga yo‘l.", "Сильные результаты открывают дорогу в хорошие вузы."),
 "c_with": ("pitkeriwshide milliy yamasa xalıqaralıq sertifikat bar ({t} den)", "graduates hold a national or international certificate (of {t})", "nafar bitiruvchida milliy yoki xalqaro sertifikat bor ({t} tadan)", "выпускников имеют национальный или международный сертификат (из {t})"),
 "c_top": ("pitkeriwshi milliy sertifikatta A yamasa A+ dárejesin aldı", "graduates earned an A or A+ national certificate", "nafar bitiruvchi milliy sertifikatda A yoki A+ darajasini oldi", "выпускников получили национальный сертификат уровня A или A+"),
 "c_ielts": ("pitkeriwshi IELTS tapsırdı", "graduates took IELTS", "nafar bitiruvchi IELTS topshirdi", "выпускников сдали IELTS"),
 "c_sat": ("pitkeriwshi SAT tapsırdı (eń joqarı: {b})", "graduates took the SAT (best score: {b})", "nafar bitiruvchi SAT topshirdi (eng yuqori: {b})", "выпускника сдали SAT (лучший результат: {b})"),
 "trend_h": ("Ósiw", "Growing every year", "O‘sish", "Рост с каждым годом"),
 "t_cert": ("Sertifikatı bar pitkeriwshiler", "Graduates with a certificate", "Sertifikatli bitiruvchilar", "Выпускники с сертификатом"),
 "t_out": ("Qaraqalpaqstannan tısqarıda oqıytuǵınlar", "Studying outside Karakalpakstan", "Qoraqalpog‘istondan tashqarida o‘qiydiganlar", "Учатся за пределами Каракалпакстана"),
 "t_me": ("Medicina hám injenerlik/IT", "Medicine and engineering/IT", "Tibbiyot va muhandislik/IT", "Медицина и инженерия/IT"),
 "spot": ("{n} oqıw orınında", "at {n} institutions", "{n} ta muassasada", "в {n} учебных заведениях"),
 "explore_h": ("Jıl boyınsha kóriw", "Explore by year", "Yil bo‘yicha ko‘rish", "Смотреть по годам"),
 "allyears": ("Barlıq jıllar", "All years", "Barcha yillar", "Все годы"),
 "list_h": ("Pitkeriwshiler dizimi", "List of graduates", "Bitiruvchilar ro‘yxati", "Список выпускников"),
 "list_p": ("Barlıq pitkeriwshilerimiz hám olar bilim alıp atırǵan orınlar.", "All our graduates and where they are studying.", "Barcha bitiruvchilarimiz va ular tahsil olayotgan joylar.", "Все наши выпускники и где они учатся."),
 "search": ("Atı yamasa oqıw orını boyınsha izlew", "Search by name or university", "Ism yoki oliygoh bo‘yicha qidirish", "Поиск по имени или вузу"),
 "th": (("Atı", "Oqıw orını", "Baǵdar"), ("Name", "University / college", "Field"), ("F.I.Sh.", "Oliygoh / texnikum", "Yo‘nalish"), ("Ф.И.О.", "Вуз / колледж", "Направление")),
 "p_h": ("Óz jolıńdı tańla", "Choose your path", "Yo‘lingni tanla", "Выбери свой путь"),
 "p_p": ("Qaysı baǵdar qızıqtıradı? Pitkeriwshilerimiz qayerde oqıp atırǵanın kóriń.", "Which field interests you? See where our graduates went.", "Qaysi yo‘nalish qiziqtiradi? Bitiruvchilarimiz qayerda o‘qiyotganini ko‘ring.", "Какое направление вам интересно? Узнайте, где учатся наши выпускники."),
 "p_big": ("{n} pitkeriwshi usı baǵdardı tańladı", "{n} graduates chose this field", "{n} nafar bitiruvchi shu yo‘nalishni tanlagan", "{n} выпускников выбрали это направление"),
 "p_share": ("Oqıwın dawam etkenler ishinde {p}%", "{p}% of all graduates who continue studying", "O‘qishni davom ettirganlar orasida {p}%", "{p}% от всех, кто продолжает обучение"),
 "p_where": ("Qayerde oqıydı", "Where they study", "Qayerda o‘qiydi", "Где учатся"),
 "p_year": ("Jıllar boyınsha", "By year", "Yillar bo‘yicha", "По годам"),
 "p_city": ("Qalalar", "Cities", "Shaharlar", "Города"),
 "p_more": ("hám basqa {n} oqıw orını", "and {n} more institutions", "va yana {n} ta oliygoh/texnikum", "и ещё {n} учебных заведений"),
 "p_note": ("Sanlar mektebimiz pitkeriwshileriniń 2022–2026 jıllardaǵı haqıyqıy nátiyjelerinen alınǵan.", "Numbers come from the real results of our graduates, 2022–2026.", "Raqamlar bitiruvchilarimizning 2022–2026 yillardagi haqiqiy natijalaridan olingan.", "Цифры взяты из реальных результатов наших выпускников за 2022–2026 годы."),
 "c_h": ("Qanday sertifikatlar bar edi", "What certificates they had", "Qanday sertifikatlari bor edi", "Какие сертификаты у них были"),
 "c_sum": ("{a} / {n} pitkeriwshide keminde bir sertifikat bar edi", "{a} of {n} graduates had at least one certificate", "{n} nafar bitiruvchidan {a} tasida kamida bitta sertifikat bor edi", "У {a} из {n} выпускников был хотя бы один сертификат"),
 "c_typ": ("kóbirek: {l}", "typically {l}", "ko‘pincha: {l}", "обычно {l}"),
 "c_best": ("eń joqarı: {l}", "best: {l}", "eng yuqori: {l}", "лучший: {l}"),
 "c_none": ("Bul baǵdar boyınsha sertifikat maǵlıwmatı joq.", "No certificate data for this field.", "Bu yo‘nalish bo‘yicha sertifikat ma’lumoti yo‘q.", "Нет данных о сертификатах по этому направлению."),
 "c_note": ("Sertifikat maǵlıwmatı 2023–2026 jılı pitkeriwshileri ushın. Hár pitkeriwshi bir neshe pán boyınsha sertifikatqa iye bolıwı múmkin.", "Certificate data covers the 2023–2026 graduates. A graduate can hold certificates in several subjects.", "Sertifikat ma’lumotlari 2023–2026 yillar bitiruvchilari uchun. Bitiruvchida bir nechta fandan sertifikat bo‘lishi mumkin.", "Данные о сертификатах — за выпуски 2023–2026 годов. У одного выпускника может быть несколько предметов."),
 "subj": {"M": ("Matematika", "Mathematics", "Matematika", "Математика"), "P": ("Fizika", "Physics", "Fizika", "Физика"),
          "C": ("Ximiya", "Chemistry", "Kimyo", "Химия"), "B": ("Biologiya", "Biology", "Biologiya", "Биология"),
          "H": ("Tariyx", "History", "Tarix", "История"), "G": ("Geografiya", "Geography", "Geografiya", "География"),
          "L": ("Ana tili hám ádebiyat", "Native language and literature", "Ona tili va adabiyot", "Родной язык и литература"),
          "E": ("Inglis tili (CEFR)", "English (CEFR)", "Ingliz tili (CEFR)", "Английский язык (CEFR)"),
          "U": ("Ózbek tili", "Uzbek language", "O‘zbek tili", "Узбекский язык"), "Q": ("Qaraqalpaq tili", "Karakalpak language", "Qoraqalpoq tili", "Каракалпакский язык"),
          "T": ("Túrk tili (CEFR)", "Turkish (CEFR)", "Turk tili (CEFR)", "Турецкий язык (CEFR)"),
          "R": ("Rus tili hám ádebiyatı", "Russian language and literature", "Rus tili va adabiyoti", "Русский язык и литература")},
 "na": ("Maǵlıwmat kiritilmegen", "Not specified", "Ko‘rsatilmagan", "Не указано"),
 "nores": ("Hesh nárse tabılmadı", "Nothing found", "Hech narsa topilmadi", "Ничего не найдено"),
 "school": ("Mektebimiz (Kegeyli)", "Our school (Kegeyli)", "Maktabimiz (Kegeyli)", "Наша школа (Кегейли)"),
 "stories": ("Pitkeriwshilerimiz sóyleydi", "Our graduates say", "Bitiruvchilarimiz so‘zlaydi", "Слово выпускникам"),
}

SEAL_COL = {"nukus": "#0b5f78", "tashkent": "#a3202c", "samarkand": "#7c3aed", "khorezm": "#047857", "andijan": "#b45309",
            "navoi": "#1d4ed8", "kashkadarya": "#be185d", "namangan": "#0e7490", "surkhandarya": "#92400e"}
def seal(k):
    logo = os.path.join(ROOT, "photos", "unis", k + ".png")
    if os.path.exists(logo):
        return f'<span class="seal img"><img src="{{UP}}photos/unis/{k}.png" alt=""></span>'
    ab = G.ABBR.get(k, k.upper()); col = SEAL_COL.get(G.INST[k][4], "#0b5f78")
    fs = 15 if len(ab) <= 3 else 12 if len(ab) <= 4 else 9.5 if len(ab) <= 5 else 8.5
    return (f'<span class="seal" style="--sc:{col}"><svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" class="s1"/>'
            f'<circle cx="24" cy="24" r="17.5" class="s2"/><text x="24" y="{24 + fs * .36:.1f}" text-anchor="middle" font-size="{fs}">{ab}</text></svg></span>')
GCLS = ("Hár bir klasstıń pitkeriwshileri, olardıń profilleri hám sertifikatları.", "See each class’s graduates, their profiles and certificates.", "Har bir sinf bitiruvchilari, ularning profillari va sertifikatlari.", "Выпускники каждого года, их профили и сертификаты.")

def _grad_n():
    """Graduates, those at universities and the number of universities: the same counting as on the graduates page."""
    allp = [k for v in G.PLACED.values() for k, _ in v]; uni = [k for k in allp if G.INST[k][5] != "college"]
    return {"n": sum(n for _, n in G.YEARS), "u": len(uni), "ins": len(set(uni))}


def grad_body(lang, i):
    tot = sum(n for _, n in G.YEARS); allp = [x for v in G.PLACED.values() for x in v]; pl = len(allp)
    dec = lambda v: f"{v:.1f}".replace(".", "," if lang != "en" else ".")
    pct = dec(pl / tot * 100) + "%"
    stu = lambda n: GT["student1"][i] if n == 1 else GT["students"][i].format(n=n)
    inst_all = _Ctr(k for k, _ in allp); city_all = _Ctr(G.INST[k][4] for k, _ in allp)
    iscol = lambda k: G.INST[k][5] == "college"
    ncol = sum(1 for k, _ in allp if iscol(k)); nuni = pl - ncol
    stats = "".join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in [
        (tot, GT["s_grad"][i]), (dec(nuni / tot * 100) + "%", GT["s_uni"][i].format(p=nuni)), (dec(ncol / tot * 100) + "%", GT["s_col"][i].format(p=ncol)),
        (sum(1 for k in inst_all if not iscol(k)), GT["s_ninst"][i].format(c=sum(1 for k in inst_all if iscol(k)))), (len(city_all), GT["s_city"][i])])
    mx = max(n for _, n in G.YEARS)
    def yrow(y, n):
        c = sum(1 for k, _ in G.PLACED[y] if iscol(k)); u = len(G.PLACED[y]) - c
        lab = GT["y_uni"][i].format(a=u) + (f' · <span class="ycol">{GT["y_col"][i].format(a=c)}</span>' if c else "") + " " + GT["y_of"][i].format(b=n)
        return (f'<div class="yr"><span class="yl">{y}</span><div class="ybar"><i class="tot" style="width:{n / mx * 100:.1f}%"></i>'
                f'<i class="ok" style="width:{u / mx * 100:.1f}%"></i>' + (f'<i class="col" style="left:{u / mx * 100:.1f}%;width:{c / mx * 100:.1f}%"></i>' if c else "")
                + f'</div><span class="yv"><b>{round(u / n * 100)}%</b> {lab}</span></div>')
    years = "".join(yrow(y, n) for y, n in G.YEARS)
    years += (f'<ul class="ylegend"><li><i class="ok"></i>{GT["k_uni"][i]}</li><li><i class="col"></i>{GT["k_col"][i]}</li>'
              f'<li><i class="tot"></i>{GT2["na"][i]}</li></ul>')
    # ---- certificates
    C = G.CERTS; cw = sum(c["with_"] for c in C.values()); ct = sum(c["top"] for c in C.values())
    ci = sum(c["ielts"] for c in C.values()); cs = sum(c["sat"] for c in C.values())
    cstats = "".join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in [
        (cw, GT2["c_with"][i].format(t=tot)), (ct, GT2["c_top"][i]), (ci, GT2["c_ielts"][i]), (cs, GT2["c_sat"][i].format(b=G.BEST_SAT))])
    def mini(title, vals, fmt, col):
        m = max(max(vals), 1)
        bars = "".join(f'<div class="mb"><span class="mv">{fmt(v)}</span><i style="height:{max(v / m * 100, 2):.0f}%;background:{col}"></i><small>{y[2:4]}/{y[7:]}</small></div>' for v, (y, _) in zip(vals, G.YEARS))
        return f'<div class="mini card"><h3>{title}</h3><div class="mbars">{bars}</div></div>'
    cpct = [round(C[y]["with_"] / n * 100) for y, n in G.YEARS]
    outside = [sum(1 for k, _ in G.PLACED[y] if G.INST[k][4] not in G.HOME) for y, _ in G.YEARS]
    medeng = [sum(1 for _, f in G.PLACED[y] if f in ("med", "eng")) for y, _ in G.YEARS]
    trends = (mini(GT2["t_cert"][i], cpct, lambda v: f"{v}%", "#f2b134") + mini(GT2["t_out"][i], outside, str, "#0b5f78")
              + mini(GT2["t_me"][i], medeng, str, "#a3202c"))
    # ---- spotlight medicine & engineering
    def spot(f, col):
        L = [k for k, ff in allp if ff == f]; ins = _Ctr(L)
        rows = "".join(f'<li>{seal(k)}<span class="sn">{G.INST[k][i]}</span><b>{n}</b></li>' for k, n in ins.most_common(3))
        return (f'<div class="spot" style="--sc:{col}"><div class="stop"><b>{len(L)}</b><div><h3>{G.FIELD[f][i]}</h3>'
                f'<p>{GT2["spot"][i].format(n=len(ins))}</p></div></div><ul class="slist">{rows}</ul></div>')
    spots = spot("med", "#a3202c") + spot("eng", "#1d4ed8")
    # ---- filterable block (all years + each year)
    def block(P, key):
        inst = _Ctr(k for k, _ in P); fld = _Ctr(f for _, f in P); city = _Ctr(G.INST[k][4] for k, _ in P); n_ = len(P)
        if not n_:
            return ""
        top = inst.most_common(); m1 = top[0][1]
        def irow(k, n):
            I = G.INST[k]; tag = f' <em>{GT["college"][i]}</em>' if I[5] == "college" else ""
            return f'<li>{seal(k)}<div class="il"><b>{I[i]}</b>{tag}<small>{G.CITY[I[4]][i]}</small></div><div class="ib"><i style="width:{max(n / m1 * 100, 3):.1f}%"></i></div><span>{n}</span></li>'
        ih = f'<ol class="ilist">{"".join(irow(k, n) for k, n in top[:8])}</ol>'
        if len(top) > 8:
            ih += f'<details><summary>{GT["all"][i].format(n=len(top))}</summary><ol class="ilist" start="9">{"".join(irow(k, n) for k, n in top[8:])}</ol></details>'
        fs = fld.most_common()
        stack = "".join(f'<i style="width:{n / n_ * 100:.2f}%;background:{G.FIELD[k][4]}" title="{G.FIELD[k][i]}"></i>' for k, n in fs)
        legend = "".join(f'<li><span class="sw" style="background:{G.FIELD[k][4]}"></span><b>{G.FIELD[k][i]}</b><em>{n} · {round(n / n_ * 100)}%</em></li>' for k, n in fs)
        out = sum(n for c, n in city.items() if c not in G.HOME)
        # map: real outline of Uzbekistan (equirectangular, cos-lat scaled)
        import math
        LO0, LO1, LA0, LA1 = 55.6, 75.2, 36.9, 45.9; k_ = math.cos(math.radians(41.3))
        W = 640; H = round(W * (LA1 - LA0) / ((LO1 - LO0) * k_))
        def xy(c):
            la, lo = G.GEO[c] if isinstance(c, str) else c
            return (lo - LO0) / (LO1 - LO0) * W, (LA1 - la) / (LA1 - LA0) * H
        outline = " ".join("M" + " L".join(f"{xy((p[1], p[0]))[0]:.1f} {xy((p[1], p[0]))[1]:.1f}" for p in ring) + " Z" for poly in UZB for ring in poly)
        kx, ky = xy("kegeyli"); svg = f'<path d="{outline}" class="land"/>'
        for c, n in sorted(city.items(), key=lambda kv: kv[1]):
            if c == "kegeyli":
                continue  # same spot as the school marker
            x_, y_ = xy(c); r = min(5 + (n ** 0.5) * 2.2, 18)
            if c != "nukus":
                svg += f'<path d="M{kx:.0f} {ky:.0f} Q{(kx + x_) / 2:.0f} {min(ky, y_) - 30:.0f} {x_:.0f} {y_:.0f}" class="arc"/>'
            svg += f'<circle cx="{x_:.0f}" cy="{y_:.0f}" r="{r:.1f}" class="cdot{" home" if c == "nukus" else ""}"/>'
        for c, n in city.items():
            if c == "kegeyli":
                continue
            x_, y_ = xy(c); r = min(5 + (n ** 0.5) * 2.2, 18)
            pos = {"namangan": ("middle", 0, -r - 8), "andijan": ("start", r + 5, r + 10), "tashkent": ("end", -r - 6, -r - 2), "nukus": ("start", r + 6, 16),
                   "khorezm": ("start", r + 6, 10), "navoi": ("end", -r - 6, 4)}.get(c, ("start", r + 6, 4))
            svg += f'<text x="{x_ + pos[1]:.0f}" y="{y_ + pos[2]:.0f}" text-anchor="{pos[0]}" class="clab">{G.CITY[c][i]} <tspan>{n}</tspan></text>'
        svg += f'<circle cx="{kx:.0f}" cy="{ky:.0f}" r="5" class="school"/><text x="{kx - 6:.0f}" y="{ky - 14:.0f}" class="clab sch">{GT2["school"][i]}</text>'
        mapsvg = f'<div class="gmap"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{GT["city_h"][i]}">{svg}</svg></div>'
        beyond = sorted(((k, n) for k, n in inst.items() if G.INST[k][4] not in G.HOME), key=lambda kv: (-kv[1], G.INST[kv[0]][i]))
        bcards = "".join(f'<div class="bcard">{seal(k)}<div><small>{G.CITY[G.INST[k][4]][i]}</small><b>{G.INST[k][i]}</b></div><span class="bn">{n}</span></div>' for k, n in beyond)
        return (f'<div class="gview" data-y="{key}"{"" if key == "all" else " hidden"}>'
                f'<div class="gsec two"><div><h2>{GT["where_h"][i]}</h2>{ih}</div>'
                f'<div><h2>{GT["field_h"][i]}</h2><div class="stack">{stack}</div><ul class="legend">{legend}</ul></div></div>'
                f'<div class="gsec"><h2>{GT["city_h"][i]}</h2><p>{GT["city_p"][i].format(n=out)}</p>{mapsvg}'
                + (f'<h3 class="bh">{GT["beyond_h"][i]}</h3><div class="bgrid">{bcards}</div>' if bcards else "") + '</div></div>')
    views = block(allp, "all") + "".join(block(G.PLACED[y], y) for y, _ in G.YEARS)
    ychips = f'<button type="button" class="chip on" data-y="all">{GT2["allyears"][i]}</button>' + "".join(f'<button type="button" class="chip" data-y="{y}">{y}</button>' for y, _ in G.YEARS)
    gchips = (f'<button type="button" class="chip" data-y="all">{GT2["allyears"][i]} <em>{tot}</em></button>'
              + "".join(f'<button type="button" class="chip{" on" if n_ == 0 else ""}" data-y="{y}">{y} <em>{len(G.roster(y))}</em></button>' for n_, (y, _) in enumerate(reversed(G.YEARS))))
    kchips = "".join(f'<button type="button" class="chip{" on" if k_ == "all" else ""}" data-k="{k_}">{l_} <em></em></button>'
                     for k_, l_ in [("all", GT["k_all"][i]), ("uni", GT["k_uni"][i]), ("col", GT["k_col"][i]), ("none", GT2["na"][i])])
    grows = ""
    for y, _ in G.YEARS:
        for nm_, plc in G.roster(y):
            nm = nm_ if lang == "ru" else G.latin_name(nm_)
            if plc is None:
                grows += (f'<tr data-y="{y}" data-k="none" data-q="{nm.lower()}"><td class="gn">{nm}</td>'
                          f'<td><span class="gna">{GT2["na"][i]}</span></td><td><span class="gna">—</span></td></tr>')
                continue
            k, f = plc
            ctag = f' <em class="ctag">{GT["college"][i]}</em>' if iscol(k) else ""
            grows += (f'<tr data-y="{y}" data-k="{"col" if iscol(k) else "uni"}" data-q="{(nm + " " + G.INST[k][i]).lower()}"><td class="gn">{nm}</td>'
                      f'<td><div class="gi">{seal(k)}<span>{G.INST[k][i]}{ctag}<small>{G.CITY[G.INST[k][4]][i]}</small></span></div></td>'
                      f'<td><span class="fchip" style="--sc:{G.FIELD[f][4]}">{G.FIELD[f][i]}</span></td></tr>')
    th = GT2["th"][i]
    glist = (f'<div class="gsec" id="glist"><h2>{GT2["list_h"][i]}</h2><p>{GT2["list_p"][i]}</p>'
             f'<div class="gtools"><input type="search" id="gq" placeholder="{GT2["search"][i]}" aria-label="{GT2["search"][i]}"><div class="chips gyears" role="group">{gchips}</div><div class="chips gkinds" role="group">{kchips}</div></div>'
             f'<div class="gtable card"><table><thead><tr><th>{th[0]}</th><th>{th[1]}</th><th>{th[2]}</th></tr></thead><tbody>{grows}</tbody></table>'
             f'<p class="note" id="gnone" hidden>{GT2["nores"][i]}</p></div></div>')
    fcnt = _Ctr(f for _, f in allp); order = [f for f, _ in fcnt.most_common()]
    pchips = "".join(f'<button type="button" class="chip pc{" on" if n_ == 0 else ""}" data-f="{f}" style="--sc:{G.FIELD[f][4]}">{G.FIELD[f][i]} <em>{fcnt[f]}</em></button>' for n_, f in enumerate(order))
    ppan = ""
    for n_, f in enumerate(order):
        rows = [(k, y) for y in G.PLACED for k, ff in G.PLACED[y] if ff == f]
        ic = _Ctr(k for k, _ in rows); top = ic.most_common(5); mxi = top[0][1]
        irows = "".join(f'<div class="prow">{seal(k)}<div class="pname"><b>{G.INST[k][i]}</b><small>{G.CITY[G.INST[k][4]][i]}</small>'
                        f'<div class="pbar"><i style="width:{c / mxi * 100:.0f}%"></i></div></div><span class="pn">{c}</span></div>' for k, c in top)
        rest = len(ic) - len(top)
        if rest > 0: irows += f'<p class="pmore">{GT2["p_more"][i].format(n=rest)}</p>'
        yc = _Ctr(y for _, y in rows); myc = max(yc.values())
        yrows = "".join(f'<div class="py"><span>{y}</span><div class="pbar"><i style="width:{yc[y] / myc * 100:.0f}%"></i></div><b>{yc[y]}</b></div>' for y, _ in G.YEARS)
        cc = _Ctr(G.INST[k][4] for k, _ in rows)
        cch = "".join(f'<span class="cchip">{G.CITY[c][i]} <b>{n}</b></span>' for c, n in cc.most_common())
        LV = ["B1", "B2", "C", "C+", "B", "B+", "A", "A+"]  # CEFR B1<B2 first, then national levels low->high
        rk = lambda s, l: (LV.index(l) if s not in "ET" else LV.index(l))
        certs = [(s.split(":")[0], s.split(":")[1]) for y in G.PLACED if y != "2022/2023"
                 for (k_, ff), cs_ in zip(G.PLACED[y], G.CERT_SUBJ[y]) if ff == f for s in cs_]
        nn = sum(1 for y in G.PLACED if y != "2022/2023" for (k_, ff) in G.PLACED[y] if ff == f)
        aa = sum(1 for y in G.PLACED if y != "2022/2023" for (k_, ff), cs_ in zip(G.PLACED[y], G.CERT_SUBJ[y]) if ff == f and cs_)
        if nn and aa:
            sc = {}
            for s, l in certs: sc.setdefault(s, []).append(l)
            lvl = lambda s, l: l if s in "ET" else l
            srows = ""
            for s, ls in sorted(sc.items(), key=lambda t: -len(t[1]))[:5]:
                ls2 = sorted(ls, key=lambda l: LV.index(l)); med = ls2[len(ls2) // 2]; best = ls2[-1]
                srows += (f'<div class="prow csub"><div class="pname"><b>{GT2["subj"][s][i]}</b>'
                          f'<small>{GT2["c_typ"][i].format(l=med)} · {GT2["c_best"][i].format(l=best)}</small>'
                          f'<div class="pbar"><i style="width:{len(ls) / nn * 100:.0f}%"></i></div></div><span class="pn">{len(ls)}</span></div>')
            cblock = f'<h3>{GT2["c_h"][i]}</h3><p class="csum">{GT2["c_sum"][i].format(a=aa, n=nn)}</p>{srows}<p class="pmore">{GT2["c_note"][i]}</p>'
        else:
            cblock = f'<h3>{GT2["c_h"][i]}</h3><p class="pmore">{GT2["c_none"][i]}</p>'
        ppan += (f'<div class="ppanel card" data-f="{f}" style="--sc:{G.FIELD[f][4]}"{"" if n_ == 0 else " hidden"}>'
                 f'<div class="pbig"><b>{len(rows)}</b><span>{GT2["p_big"][i].format(n=len(rows)).replace(str(len(rows)), "", 1).strip()}</span>'
                 f'<em>{GT2["p_share"][i].format(p=dec(len(rows) / pl * 100))}</em></div>'
                 f'<h3>{GT2["p_where"][i]}</h3>{irows}<h3>{GT2["p_year"][i]}</h3>{yrows}<h3>{GT2["p_city"][i]}</h3><div class="cchips">{cch}</div>{cblock}</div>')
    path = (f'<div class="gsec" id="path"><h2>{GT2["p_h"][i]}</h2><p>{GT2["p_p"][i]}</p>'
            f'<div class="chips pchips" role="group">{pchips}</div>{ppan}<p class="note">{GT2["p_note"][i]}</p></div>')
    stories = ""
    if ALU.published():
        cards = "".join(ALU.card(st, i, "{UP}", lambda k: href(lang, "graduates/", lang, k)) for st in ALU.published())
        stories = f'<div class="gsec"><h2>{GT2["stories"][i]}</h2><div class="alsts">{cards}</div></div>'
    return f"""<p class="glead">{GT['lead'][i].format(n=tot, u=nuni, c=ncol)}</p>
<div class="stats gstats">{stats}</div>
<div class="gsec"><h2>{GT['years_h'][i]}</h2><div class="years">{years}</div></div>
<div class="gsec gcls"><h2>{ALU.T["classes_h"][i]}</h2><p>{GCLS[i]}</p><div class="chips alcls">{"".join(f'<a class="chip" href="{href(lang, "graduates/", lang, ALU.chref(yy))}" aria-label="{ALU.T["cls"][i].format(y=yy.split("/")[1])}">{yy.split("/")[1]} <em>{n_}</em></a>' for yy, n_ in G.YEARS)}<a class="chip" href="{href(lang, "graduates/", lang, ALU.SUB)}">{ALU.NAME[i]} →</a></div></div>
<div class="gsec"><h2>{GT2['cert_h'][i]}</h2><p>{GT2['cert_p'][i]}</p><div class="stats gstats cstats">{cstats}</div></div>
<div class="gsec"><h2>{GT2['trend_h'][i]}</h2><div class="minis">{trends}</div></div>
<div class="gsec spots">{spots}</div>
{stories}
<div class="gsec gfilter"><h2>{GT2['explore_h'][i]}</h2><div class="chips ychips" role="group">{ychips}</div></div>
{views}
{path}
{glist}
<p class="note">{GT['note'][i]}</p>"""

def person_card(la, cy, r, lang):
    n = LP.full(la, cy, lang)
    _k = [k for k, l in enumerate(LEADERS) if l[0] == la][0]
    _lnk = LP.slug(la) + "/" if _k not in LP.MERGED else "../" + LP.sub_of(_k)
    ini = "".join(w[0] for w in n.split()[:2])
    top = " lead-top" if r == "director" else ""
    lines = LEADER_INFO.get(la, [])
    info = ('<ul class="linfo">' + "".join(f"<li>{l[LI[lang]]}</li>" for l in lines) + "</ul>") if lines else ""
    if LF.has(la):
        info = LF.chips(la, LI[lang])
    ph = slug_l(la)
    ic, col = ROLE_ICON.get(r, (ini, "ic-teal"))
    _s = "-s" if os.path.exists(os.path.join(ROOT, "photos", "leaders", ph + "-s.jpg")) else ""
    av = (f'<img src="{{UP}}photos/leaders/{ph}{_s}.jpg" alt="{n}" loading="lazy" decoding="async">' if os.path.exists(os.path.join(ROOT, "photos", "leaders", ph + ".jpg")) else ini)
    return (f'<div class="person card{top}"><div class="avatar" aria-hidden="true">{av}</div>'
            f'<div><h3 style="margin:0"><a class="plink" href="{_lnk}">{n}</a></h3><p class="role"><span class="ric {col}">{ic}</span><span>{ROLES[r][lang]}</span></p>{info}'
            f'<a class="tprof" href="{_lnk}">{TL["prof"][LI[lang]]} →</a></div></div>')

BYC = {
 "h": ("Klass boyınsha muǵallimler", "Teachers by class", "Sinf bo‘yicha o‘qituvchilar", "Учителя по классам"),
 "tab": ("Klass boyınsha", "By class", "Sinf bo‘yicha", "По классам"),
 "desc": ("Hár bir klassta qaysı muǵallimler qaysı pánnen sabaq beredi — sabaq kestesi boyınsha.", "Which teachers teach each class and which subjects — from the timetable.",
          "Har bir sinfda qaysi o‘qituvchilar qaysi fandan dars beradi — dars jadvali bo‘yicha.", "Какие учителя ведут какие предметы в каждом классе — по расписанию."),
 "p": ("Klasstı tańlań — onda sabaq beretuǵın barlıq muǵallimler hám pánler kórsetiledi.", "Pick a class to see every teacher who teaches it and their subjects.",
       "Sinfni tanlang — unda dars beradigan barcha o‘qituvchilar va fanlar ko‘rsatiladi.", "Выберите класс — покажем всех учителей и их предметы."),
 "lpw": ("{n} sabaq/hápte", "{n} lessons/week", "{n} dars/hafta", "{n} ур./нед."),
 "head": ("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "tot": ("{t} muǵallim", "{t} teachers", "{t} nafar o‘qituvchi", "{t} учителей"),
}

def staff_strip(lang):
    i = LI[lang]; st = TB.stats(); cols = {"total": "#0b7a8f", "high": "#d4a017", "ma": "#7c3aed", "cert": "#2a7fd1", "heads": "#a3202c", "subj": "#2f8f5b"}
    return '<div class="tbstats">' + "".join(f'<div style="--ac:{cols[k]}"><b>{st[k]}</b><span>{TB.ST[k][i]}</span></div>' for k in ("total", "high", "ma", "cert", "heads", "subj")) + '</div>'

def by_class(lang, up=""):
    i = LI[lang]; esc = _html.escape
    per = {c: {} for c in TT["classes"]}
    for j in range(len(TEACHERS)):
        for (d, p), xs in TP.schedule(j, TT, TP_M).items():
            for c, sname in xs:
                per[c].setdefault((j, sname), 0); per[c][(j, sname)] += 1
    order = sorted(per, key=lambda c: (int(c.split("-")[0]), c))
    chips = "".join(f'<button type="button" class="cnchip" data-c="{c}" style="--ac:{RS.gcol(int(c.split("-")[0]))}">{c}</button>' for c in order)
    panels = ""
    for c in order:
        head = HD.HEAD.get(c, (None,))[0]
        rows = sorted(per[c].items(), key=lambda kv: (TEACHERS[kv[0][0]][0] != head, -kv[1]))
        lis = ""
        for (j, sname), n in rows:
            nm = TP.name(j, lang); ini = "".join(w[0] for w in nm.split()[:2]); sj = TT_SUBJ.get(sname, (sname,) * 4 + ("#0b7a8f",))
            ish = TEACHERS[j][0] == head
            lis += (f'<li class="{"hd" if ish else ""}" style="--ac:{sj[4]}"><a href="../{TP.slug(TEACHERS[j][0])}/"><span class="bcav">{TP.small(TEACHERS[j][0], up, "", ini)}</span><div><b>{esc(nm)}</b>'
                    f'<small>{sj[i]}' + (f' · <em>{BYC["head"][i]}</em>' if ish else '') + f'</small></div>' + ("" if TP.hide_lpw(j) else f'<span class="bcn">{BYC["lpw"][i].format(n=n)}</span>') + '</a></li>')
        nt = len({j for (j, s) in per[c]}); nl = sum(per[c].values())
        panels += f'<div class="bcp" data-c="{c}" hidden><h3>{c} <small>{BYC["tot"][i].format(t=nt)}</small></h3><ul class="bclist">{lis}</ul></div>'
    js = ("<script>(function(){var ch=document.querySelectorAll('.bcchips .cnchip'),ps=document.querySelectorAll('.bcp');"
          "function show(c){ch.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.c===c)});ps.forEach(function(p){p.hidden=p.dataset.c!==c})}"
          "ch.forEach(function(b){b.addEventListener('click',function(){show(b.dataset.c);try{localStorage.setItem('ttcls',b.dataset.c)}catch(e){};history.replaceState(null,'','#'+b.dataset.c)})});"
          "var c=decodeURIComponent(location.hash.slice(1));if(!c){try{c=localStorage.getItem('ttcls')}catch(e){}}show(c&&[].some.call(ps,function(p){return p.dataset.c===c})?c:ch[0].dataset.c)})();</script>")
    return f'<p>{BYC["p"][i]}</p><div class="cnchips bcchips">{chips}</div>{panels}{js}'

NAVG = {
 "about": ("Mektep haqqında", "About", "Maktab haqida", "О школе"),
 "admission": ("Qabıllaw", "Admissions", "Qabul", "Поступление"),
 "learning": ("Oqıw", "Learning", "Ta’lim", "Обучение"),
 "life": ("Mektep turmısı", "Student life", "Maktab hayoti", "Школьная жизнь"),
 "news": ("Jańalıqlar", "News", "Yangiliklar", "Новости"),
 "contact": ("Baylanıs", "Contact", "Aloqa", "Контакты"),
}
# the six menus (Dec 2026 redesign): menu id -> (icon key, page keys). Every page of the old five menus is in one of them.
NAVKEYS = {
 "about": ("about", ["about", "history", "leadership", "teachers", "gallery", "partners", "jobs", "donate",
                     "results", "graduates", "alumni", "tests", "certmatrix", "prepgroups", "verify", "lverify", "certdesk"]),
 "admission": ("admission", ["admission", "dtm", "abroad", "dastur", "counseling", "course", "unimatch", "curricula"]),
 "learning": ("timetable", ["subjects", "timetable", "classes", "calendar", "library", "study", "articles", "opportunities", "projects", "lab", "ai", "space", "games"]),
 "life": ("clubs", ["clubs", "events", "magazine", "forum", "chat", "canteen"]),
 "news": ("news", ["news", "announcements", "blog"]),
 "contact": ("contact", ["contact", "parents", "absence", "documents", "policies"]),
}
# small headings inside a long menu: menu id -> [(heading in 4 languages, page keys)]
NAVSEC = {
 "about": [
  (("Mektep", "School", "Maktab", "Школа"), ["about", "history", "leadership", "teachers", "gallery", "partners", "jobs", "donate"]),
  (("Nátiyjeler", "Results", "Natijalar", "Результаты"), ["results", "graduates", "alumni", "tests", "certmatrix", "prepgroups", "verify", "lverify", "certdesk"]),
 ],
 "learning": [
  (("Oqıw", "Study", "O‘qish", "Учёба"), ["subjects", "timetable", "classes", "calendar", "library", "study", "articles", "opportunities", "projects"]),
  (("Qızıqlı", "Fun", "Qiziqarli", "Интересное"), ["lab", "ai", "space", "games"]),
 ],
}
CHAT_NAME = ("Oqıwshılar chatı", "Student chat", "O‘quvchilar chati", "Чат учеников")
DASTUR_NAME = ("Milliy dástúr", "Milliy Dastur", "Milliy dastur", "Миллий дастур")   # students' own page portal/dastur.html
FORUM_NAME = ("Oqıwshılar forumı", "Student forum", "O‘quvchilar forumi", "Форум учеников")

def teach_tabs(sub, lang, h):
    i = LI[lang]
    tabs = [("teachers/", TL["all_teachers"][i], '<circle cx="9" cy="8" r="3"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500"/><path d="M16 6a3 3 0 0 1 0 5.500M18 14.500c1.700.8 2.700 2.500 3 5"/>', "#0b7a8f", len(TEACHERS)),
            (MON.SUB, MON.TAB[i], '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', "#15803d", len(MON.ATT.BOT)),
            (HRS.SUB, HRS.TAB[i], '<path d="M4 20h16M7 16V9M12 16V5M17 16v-4"/>', "#be185d", len(MON.ATT.BOT)),
            ("teachers/class-teachers/", HD.T["h"][i], '<path d="M3 7l4 4 5-7 5 7 4-4-2 12H5z"/>', "#d4a017", len(HD.HEADS)),
            ("teachers/by-class/", BYC["tab"][i], '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>', "#2a7fd1", len(TT["classes"])),
            (SEM.SUB, SEM.TAB[i], '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18M8 2v4M16 2v4"/><path d="M8 14h3"/>', "#7c3aed", len(SEM.SEMINARS)),
            (TEAM.SUB, TEAM.TAB[i], '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>', "#d4a017", TEAM.stats()["ach"])]
    return '<nav class="abtabs">' + "".join(f'<a href="{h(k)}"' + (' aria-current="page"' if k == sub else '') + f'><span class="mi" style="--mc:{c}"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg></span>{n} <em class="tbn">{cnt}</em></a>' for k, n, p, c, cnt in tabs) + '</nav>'

def heads_html(lang, pre=""):
    i = LI[lang]; esc = _html.escape; grades = {}
    for c, _ in HD.HEADS:
        grades.setdefault(int(c.split("-")[0]), []).append(c)
    out = ""
    for g, cs in grades.items():
        col = RS.gcol(g)
        cards = "".join(f'<a class="hdc" href="{pre}{slug(HD.HEAD[c][0])}/" style="--ac:{col}"><span class="hdcl">{c}</span><span class="hdnm"><b>{esc(HD.name(c, lang))}</b><small>{SUBJECTS[HD.HEAD[c][1]][lang]}</small></span></a>' for c in cs)
        out += f'<div class="hdg"><h3 style="--ac:{col}"><span>{g}</span>{HD.T["grade"][i].format(g=g)}</h3><div class="hdcs">{cards}</div></div>'
    return (f'<section class="hdsec" id="class-teachers"><div class="hdhead"><div><h2>{HD.T["h"][i]}</h2><p>{HD.T["p"][i].format(n=len(HD.HEADS))}</p></div>'
            f'<span class="hdtot"><b>{len(HD.HEADS)}</b>{HD.T["total"][i]}</span></div><div class="hdgs">{out}</div></section>')

def teacher_cards(lang, up):
    i = LI[lang]; esc = _html.escape
    nm = (lambda c: _shown(c, "ru")) if lang == "ru" else latin
    chips = f'<button type="button" class="chip on" data-s="all">{TL["all"][i]} <em>{len(TEACHERS)}</em></button>' + "".join(
        f'<button type="button" class="chip" data-s="{k}">{v[lang]} <em>{sum(1 for x in TEACHERS if x[1] == k)}</em></button>'
        for k, v in SUBJECTS.items() if any(x[1] == k for x in TEACHERS))
    cards = []
    order = sorted(range(len(TEACHERS)), key=lambda j: (list(SUBJECTS).index(TEACHERS[j][1]), {"high": 0, "first": 1, "second": 2, "spec": 3, None: 4}[TEACHERS[j][2]], latin(TEACHERS[j][0])))
    import tprofile as _TP
    _sv = lambda d, z=18: f'<svg viewBox="0 0 24 24" width="{z}" height="{z}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
    catn = {}
    for j in order:
        cy, sk, ck = TEACHERS[j]; pr = PROFILES[j]; name = nm(cy); sl = slug(cy)
        catn[ck] = catn.get(ck, 0) + 1
        photo = os.path.join(ROOT, "photos", "teachers", sl + ".jpg")
        ini = "".join(w[0] for w in name.split()[:2])
        av = f'<img src="{up}photos/teachers/{sl}.jpg" alt="" width="480" height="480" loading="lazy" decoding="async">' if os.path.exists(photo) else f'<span>{ini}</span>'
        bk = TB.keys(j)
        bdg = "".join(f'<span style="--bc:{TB.BADGE[k][1]}">{TB.BADGE[k][0][i].format(c=c or "")}</span>' for k, c in bk[:3]) + (f'<span class="tcmore">+{len(bk) - 3}</span>' if len(bk) > 3 else "")
        # call / Telegram buttons are added in the browser only for logged-in portal members (tprofile.MEM_FETCH)
        acts = f'<a class="tca go" href="{sl}/">{TL["prof2"][i]} →</a>'
        import birthdays as _BDm
        _bd = _BDm.BDAY.get(cy)
        cards.append(f'<article class="tcard tc2"{f' data-bd="{_bd[0]}-{_bd[1]}"' if _bd else ""} data-s="{sk}" data-c="{ck or "none"}" data-o="{len(cards)}" data-l="{esc(latin(cy).lower())}" data-n="{esc((latin(cy) + " " + cy + " " + SUBJECTS[sk][lang]).lower())}" id="t-{sl}" style="--cc:{_TP.CATCOL.get(ck, "#5b6472")}">'
            f'<a class="tcph" href="{sl}/" tabindex="-1" aria-hidden="true">{av}</a>'
            f'<div class="tcb"><h2 class="tname"><a href="{sl}/">{esc(name)}</a></h2><p class="tsub">{SUBJECTS[sk][lang]}</p>'
            + (f'<span class="badge c-{ck}">{CATS[ck][lang]}</span>' if ck else '') + (f'<div class="tbadges">{bdg}</div>' if bdg else "")
            + f'</div><div class="tcacts">{acts}</div></article>')
    cchips = f'<button type="button" class="chip cc on" data-c="all">{TL["allcat"][i]}</button>' + "".join(
        f'<button type="button" class="chip cc" data-c="{k}">{CATS[k][lang]} <em>{catn[k]}</em></button>' for k in ("high", "first", "second", "spec") if catn.get(k))
    sort = (f'<label class="tsort">{TL["sort"][i]} <select id="tsort"><option value="s">{TL["so_s"][i]}</option><option value="a">{TL["so_a"][i]}</option>'
            f'<option value="c">{TL["so_c"][i]}</option></select></label>')
    return (f'<div class="tbar"><input type="search" id="tq" placeholder="{TL["search"][i]}" aria-label="{TL["search"][i]}">'
            f'<div class="chips" role="group">{chips}</div><div class="chips cchips" role="group">{cchips}</div>'
            f'<div class="tbar2"><span id="tcount"></span>{sort}</div></div><div class="tcards tcards2">{"".join(cards)}</div>'
            f'<p id="tnone" class="note" hidden>{TL["none"][i]}</p>'
            "<script>(function(){var p={};new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Samarkand',month:'numeric',day:'numeric'}).formatToParts(new Date()).forEach(function(x){p[x.type]=x.value});"
            "var k=p.month+'-'+p.day;document.querySelectorAll('.tc2[data-bd]').forEach(function(c){var b=c.dataset.bd.split('-');if(+b[0]+'-'+ +b[1]===k){c.classList.add('tcbd');"
            f"var r=document.createElement('span');r.className='tcbdr';r.textContent={json.dumps(TL['bdtoday'][i], ensure_ascii=False)};c.querySelector('.tcph').appendChild(r)}}}})}})();</script>"
            + _TP.MEM_FETCH + "<script>KQM_CONTACTS(function(st,rows){if(st!=='ok')return;var e=function(t){var d=document.createElement('div');d.textContent=t;return d.innerHTML};"
            f"rows.forEach(function(c){{var a=document.getElementById('t-'+c.slug);if(!a)return;var ph=c.phone||(c.tg&&c.tg[0]==='+'?c.tg:''),h='';"
            f"if(ph)h+='<a class=\"tca call\" href=\"tel:'+e(ph)+'\" aria-label=\"{TL["call"][i]}\">{_sv(_TP.I_PHONE).replace(chr(34), chr(92) + chr(34))}</a>';"
            f"if(c.tg)h+='<a class=\"tca tg\" href=\"https://t.me/'+e(c.tg)+'\" rel=\"noopener\" target=\"_blank\" aria-label=\"Telegram\">{_sv(_TP.I_TG).replace(chr(34), chr(92) + chr(34))}</a>';"
            "a.querySelector('.tcacts').insertAdjacentHTML('afterbegin',h)})});</script>")

def _app_head(up, lang, sub):
    """Which installable app a page belongs to: the parents' absence form is its own app, every other page the site app."""
    if sub == ABS.SUB:
        return (f'<link rel="apple-touch-icon" href="{ABS.APP_ICONS}apple-touch-icon.png">\n<link rel="manifest" href="app.webmanifest">\n'
                f'<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n'
                f'<meta name="apple-mobile-web-app-title" content="{ABS.T["app_name"][ORDER.index(lang)]}">')
    return (f'<link rel="apple-touch-icon" href="{up}logo-512.png">\n<link rel="manifest" href="{up}{path(lang)}manifest.webmanifest">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Kegeyli QM">')


def page(lang, sub=""):
    t = T[lang]; i = LI[lang]; url = DOMAIN + path(lang) + sub
    here = path(lang) + sub
    up = posixpath.relpath(".", here.rstrip("/") or ".") + "/" if here else ""
    up = "" if up == "./" else up
    home = href(lang, sub, lang, "")
    alts = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{DOMAIN + path(l) + sub}">' for l in ORDER)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{DOMAIN + sub}">'
    if sub in TGA.SUBS or sub in TGA.PSUBS or sub in LIT.SAME:  # archive text is the same in every language: only the Karakalpak copy goes to search engines
        alts = ""
    langs = "".join(
        f'<a href="{href(lang, sub, l, TGA.lang_target(sub))}" hreflang="{l}" lang="{l}" title="{T[l]["lang_name"]}"'
        + (' aria-current="page"' if l == lang else "")
        + f'>{FLAGS[l]}<span>{T[l]["lang_code"]}</span></a>' for l in ORDER)
    pre = "" if sub == "" else home
    navitems = [
        (href(lang, sub, lang, "about/"), t["nav"][0], "about/", "about"),
        (href(lang, sub, lang, "admission/"), t["nav"][2], "admission/", "admission"),
        (href(lang, sub, lang, "abroad/"), AB.NAME[i], "abroad/", "abroad"),
        (href(lang, sub, lang, DTM.SUB), DTM.NAME[i], DTM.SUB, "dtm"),
        (href(lang, sub, lang, EVT.SUB), EVT.NAME[i], EVT.SUB, "events"),
        (href(lang, sub, lang, ART.SUB), ART.NAME[i], ART.SUB, "articles"),
        (href(lang, sub, lang, BLG.SUB), BLG.NAME[i], BLG.SUB, "blog"),
        (href(lang, sub, lang, CSL.SUB), CSL.NAME[i], CSL.SUB, "counseling"),
        (href(lang, sub, lang, CUA.SUB), CUA.NAME[i], CUA.SUB, "curricula"),
        (href(lang, sub, lang, CRS.SUB), CRS.NAME[i], CRS.SUB, "course"),
        (f"{up}portal/match.html?lang={lang}", CSL.MATCH_NAME[i], "", "unimatch"),   # counsellors of other schools (sql/182)
        (f"{up}portal/dastur.html?lang={lang}", DASTUR_NAME[i], "", "dastur"),
        (href(lang, sub, lang, POL.SUB), POL.NAME[i], POL.SUB, "policies"),
        (href(lang, sub, lang, CLB.SUB), CLB.NAME[i], CLB.SUB, "clubs"),
        (href(lang, sub, lang, HIS.SUB), HIS.NAME[i], HIS.SUB, "history"),
        (href(lang, sub, lang, CUR.SUB), CUR.NAME[i], CUR.SUB, "subjects"),
        (href(lang, sub, lang, PRJ.SUB), PRJ.NAME[i], PRJ.SUB, "projects"),
        (href(lang, sub, lang, GM.SUB), GM.NAME[i], GM.SUB, "games"),
        (href(lang, sub, lang, LAB.SUB), LAB.NAME[i], LAB.SUB, "lab"),
        (href(lang, sub, lang, AIH.SUB), AIH.NAME[i], AIH.SUB, "ai"),
        (href(lang, sub, lang, SPC.SUB), SPC.NAME[i], SPC.SUB, "space"),
        (href(lang, sub, lang, MAG.SUB), MAG.NAME[i], MAG.SUB, "magazine"),
        (href(lang, sub, lang, "teachers/"), t["teach_h"], "teachers/", "teachers"),
        (href(lang, sub, lang, "leadership/"), t["lead_h"], "leadership/", "leadership"),
        (href(lang, sub, lang, KG.SUB), KG.NAME[i], KG.SUB, "classes"), (href(lang, sub, lang, "timetable/"), TT_TXT["title"][i], "timetable/", "timetable"), (href(lang, sub, lang, CAL.SUB), CAL.NAME[i], CAL.SUB, "calendar"), (href(lang, sub, lang, GAL.SUB), GAL.NAME[i], GAL.SUB, "gallery"), (href(lang, sub, lang, "study/"), STD.NAME[i], "study/", "study"),
        (href(lang, sub, lang, FRM.SUB), FRM.NAME[i], FRM.SUB, "forum"),
        (href(lang, sub, lang, LBS.SUB), LBS.NAME[i], LBS.SUB, "library"),
        (href(lang, sub, lang, OPP.SUB), OPP.NAME[i], OPP.SUB, "opportunities"),
        (f"{up}portal/chat.html?lang={lang}", CHAT_NAME[i], "", "chat"),
        (href(lang, sub, lang, "achievements/"), ACH.NAME["achievements/"][i], "achievements/", "results"),
        (href(lang, sub, lang, CMX.SUB), CMX.NAME[i], CMX.SUB, "certmatrix"),
        (href(lang, sub, lang, CPG.SUB), CPG.NAME[i], CPG.SUB, "prepgroups"),
        (href(lang, sub, lang, "results/"), RS.NAME[i], "results/", "tests"),
        (href(lang, sub, lang, "graduates/"), GT["title"][i], "graduates/", "graduates"),
        (href(lang, sub, lang, ALU.SUB), ALU.NAME[i], ALU.SUB, "alumni"),
        (href(lang, sub, lang, CV.SUB), CV.NAME[i], CV.SUB, "verify"), (f"{up}portal/cert-desk.html", CD.NAME[i], "", "certdesk"),
        (href(lang, sub, lang, LTV.SUB), LTV.NAME[i], LTV.SUB, "lverify"),
        (href(lang, sub, lang, JOBS.SUB), JOBS.NAME[i], JOBS.SUB, "jobs"),
        (href(lang, sub, lang, DON.SUB), DON.NAME[i], DON.SUB, "donate"),
        (href(lang, sub, lang, "parents/"), EX.NAME["parents/"][i], "parents/", "parents"),
        (href(lang, sub, lang, ANN.SUB), ANN.NAME[i], ANN.SUB, "announcements"),
        (href(lang, sub, lang, ABS.SUB), ABS.NAME[i], ABS.SUB, "absence"),
        (href(lang, sub, lang, "canteen/"), CN.NAME[i], "canteen/", "canteen"),
        (href(lang, sub, lang, "documents/"), EX.NAME["documents/"][i], "documents/", "documents"),
        (href(lang, sub, lang, "news/"), t["nav"][3], "news/", "news")] + ([(href(lang, sub, lang, "partners/"), PT.H[i], "partners/", "partners")] if PT.PARTNERS else []) + [(href(lang, sub, lang, "contact/"), t["nav"][5], "contact/", "contact")]
    def _cur(s_):
        return bool(s_ and (s_ == sub or (s_ == SPC.SUB and sub in SPC.SUBS) or (s_ == AIH.SUB and sub in AIH.SUBS) or (s_ == ALU.SUB and (sub in ALU.PSUBS or sub in ALU.CSUBS or sub in ALU.SSUBS)) or (s_ == CLB.SUB and (sub == CLB.JSUB or sub in CLB.CSUBS)) or (s_ == CSL.SUB and sub == CRD.SUB) or (s_ == CRS.SUB and sub in CRS.SUBS) or (s_ == SEM.SUB and sub in SEM.PSUBS) or (s_ == "news/" and (sub in NW.PSUBS or sub in TGA.SUBS or sub in TGA.PSUBS)) or (s_ == "abroad/" and sub in AB.GROUP) or (s_ == "achievements/" and sub in ACH.SUBS) or (s_ == "canteen/" and sub in CN.SUBS) or (s_ == "results/" and sub in RS.SUBS) or (s_ == "teachers/" and (sub in TP.SUB or sub in ("teachers/class-teachers/", "teachers/by-class/", SEM.SUB, TEAM.SUB, MON.SUB, HRS.SUB))) or (s_ == KG.SUB and sub in KG.SUBS) or (s_ == "leadership/" and sub in LP.SUB) or (s_ == "documents/" and sub.startswith("documents/"))))
    NI = {x[3]: x for x in navitems}
    groups = [(gk, NAVG[gk][i], NAVKEYS[gk][0], NAVKEYS[gk][1]) for gk in NAVG]
    nav = ""
    for gk, gl, gi, keys in groups:
        its = [NI[k] for k in keys if k in NI]
        on = any(_cur(s_) for h, n, s_, k in its)
        link = lambda h, n, s_, k: (f'<a href="{h}"' + (' aria-current="page"' if _cur(s_) else "") + f'><span class="mi" style="--mc:{NAV_ICON[k][1]}">{NAV_ICON[k][0]}</span><span>{n}</span></a>')
        if gk in NAVSEC:
            links = "".join(f'<div class="ngs" role="group" aria-labelledby="ng-{gk}-{j}"><p class="ngh" id="ng-{gk}-{j}">{nm[i]}</p>' + "".join(link(*NI[k]) for k in ks if k in NI) + '</div>'
                            for j, (nm, ks) in enumerate(NAVSEC[gk]))
        else:
            links = "".join(link(*x) for x in its)
        nav += (f'<li class="ng{" on" if on else ""}"><button type="button" class="ngb" aria-expanded="false" aria-controls="ng-{gk}"><span class="mi" style="--mc:{NAV_ICON[gi][1]}">{NAV_ICON[gi][0]}</span><span>{gl}</span>'
                f'<svg class="ngc" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>'
                f'<div class="ngp{" ngp3 ngp2" if gk in NAVSEC else ""}" id="ng-{gk}" hidden>{links}</div></li>')
    def _pi(p):
        nm = PT.shown(p, i)
        inner = (f'<img{" class=pl-l" if p.get("logo_dark") else ""} src="{up}photos/partners/{p["logo"]}" alt="{nm}" height="52" loading="lazy" decoding="async">'
                 + (f'<img class="pl-d" src="{up}photos/partners/{p["logo_dark"]}" alt="" height="52" loading="lazy" decoding="async">' if p.get("logo_dark") else "") if p["logo"] else f'<span class="pbadge">{nm[:2].upper()}</span><span class="pname">{nm}</span>')
        return f'<a class="pitem{" pinv" if p.get("dark") else ""}" href="{p["url"]}" target="_blank" rel="noopener" aria-label="{nm}" title="{nm}">{inner}</a>'
    _pl = [_pi(p) for p in PT.PARTNERS]
    _rep = max(2, -(-8 // max(1, len(_pl))))
    partners_html = (f'<section id="partners" class="band pstrip"><div class="wrap"><h2>{PT.H[i]}</h2><p>{PT.P[i]} <a href="{href(lang, sub, lang, "partners/")}" class="pall">{PT.X["all"][i]} →</a></p></div>'
                     f'<div class="pmar"><div class="ptrack">{"".join(_pl)}{"".join(x.replace("<a ", "<a tabindex=-1 aria-hidden=true ") for x in _pl * (_rep - 1))}</div><div class="ptrack" aria-hidden="true">{"".join(x.replace("<a ", "<a tabindex=-1 ") for x in _pl * _rep)}</div></div></section>') if (_pl and sub != "partners/") else ""
    SOC = {"yt": _I('<rect x="2.500" y="5" width="19" height="14" rx="4"/><path d="M10 9l5 3-5 3z" fill="currentColor"/>'), "tg": _I('<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/>'), "ph": _I('<path d="M6 3h3l2 5-2 1.500a11 11 0 0 0 6 6L16.500 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z"/>'), "ml": _I('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'), "pin": _I('<path d="M12 21s-6-5.600-6-10.500a6 6 0 0 1 12 0C18 15.400 12 21 12 21z"/><circle cx="12" cy="10.500" r="2.200"/>'), "clk": _I('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>')}
    _fl = lambda L: "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in L)
    SPN = {"kaa": "Mektep profili (EN, PDF)", "en": "School Profile (PDF)", "uz": "Maktab profili (EN, PDF)", "ru": "Профиль школы (EN, PDF)"}[lang]
    _fh = lambda k: href(lang, sub, lang, k)
    # Footer: short on purpose (Dec 2026, about 15 links instead of 50): the top menu already has every page.
    # Only here: "What's new" and the staff's absence desk, so keep those two.
    foot_school = _fl([(_fh("about/"), t["nav"][0]), (_fh("teachers/"), t["teach_h"]), (f"{up}school-profile/", SPN), (_fh(INTL.SUB), INTL.NAME[i]), (_fh(GAL.SUB), GAL.NAME[i])])
    _lock = _I('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>')
    foot_more = ("".join(f'<li><a href="{h}">{n}</a></li>' for h, n in [(_fh(POL.SUB), POL.NAME[i]), (_fh(WN.SUB), WN.NAME[i]), (_fh(SUP.SUB), SUP.NAME[i]), (_fh(DON.SUB), DON.NAME[i])])
                 + f'<li class="sfstaff">{_lock}<a href="{up}portal/cert-desk.html" rel="nofollow">{CD.NAME[i]}</a> · <a href="{up}portal/absence-desk.html" rel="nofollow">{ABS.DESK_NAME[i]}</a></li>')
    foot_students = _fl([(_fh("admission/"), t["nav"][2]), (_fh("parents/"), EX.NAME["parents/"][i]), (_fh("timetable/"), TT_TXT["title"][i]), (_fh("documents/"), EX.NAME["documents/"][i]), (_fh("abroad/"), FOOT[lang][2])])
    school = {
      "@context": "https://schema.org", "@type": "School", "name": t["brand"],
      "alternateName": [T[l]["brand"] for l in ORDER if l != lang] + ["Kegeyli QM", "Kegeyli IM"],
      "url": DOMAIN + path(lang), "telephone": PHONE, "email": EMAIL, "sameAs": [TG, YTP.URL, MAP], "logo": DOMAIN + "logo-512.png",
      "openingHours": "Mo-Sa 08:30-17:00", "hasMap": MAP,
      "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG}, "knowsLanguage": ["kaa", "uz", "ru", "en"],
      "@id": DOMAIN + path(lang) + "#school", "image": DOMAIN + "photos/school.jpg",
      "address": {"@type": "PostalAddress", "streetAddress": t["street"], "addressLocality": t["town"],
                  "addressRegion": t["region"], "addressCountry": "UZ"},
      "employee": [{"@type": "Person", "name": _lead_shown(la, cy, lang), "jobTitle": ROLES[r][lang]} for la, cy, r in LEADERS]}
    ld = [school]
    if sub == "":
        title, desc = t["title"], t["desc"]
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]})
        # WebSite: tells Google the site's name (shown above the link in results) and its other names
        ld.append({"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAIN + path(lang) + "#website", "url": DOMAIN + path(lang),
                   "name": t["brand"], "alternateName": [T[l]["brand"] for l in ORDER if l != lang] + ["Kegeyli QM", "kegeyliqm.uz"],
                   "inLanguage": t["html_lang"], "publisher": {"@id": DOMAIN + path(lang) + "#school"}})
        body = home_body(lang, t, i, up)
    else:
        NAMES = {"contact/": t["nav"][5], WTH.SUB: WTH.NAME[i], WBS.SUB: WBS.NAME[i], KTP.SUB: KTP.NAME[i], **{x: LIT.name(x, i) for x in LIT.SUBS}, RVW.SUB: RVW.NAME[i], HU.SUB: HU.NAME[i], ANN.SUB: ANN.NAME[i], "abroad/": AB.NAME[i], "abroad/applications/": AB.SUBNAME["abroad/applications/"][i], "abroad/scholarships/": AB.SUBNAME["abroad/scholarships/"][i], "abroad/top10/": AB.TP.NAME[i], "abroad/countries/": AB.CO.NAME[i], "abroad/calendar/": AB.DLN.NAME[i], "abroad/checklist/": AB.CKL.NAME[i], "abroad/calculator/": AB.CAL.NAME[i], "abroad/gpa/": AB.GPA.NAME[i], "abroad/sat/": AB.SAT.NAME[i], "abroad/plan/": AB.PL.TITLE[i], "abroad/essay/": AB.ESS.NAME[i], "abroad/commonapp/": AB.AP.NAME["abroad/commonapp/"][i], "abroad/ucas/": AB.AP.NAME["abroad/ucas/"][i], "ielts/": IE.NAME[i], "partners/": PT.H[i], CAL.SUB: CAL.NAME[i], GAL.SUB: GAL.NAME[i], INTL.SUB: INTL.NAME[i], SUP.SUB: SUP.NAME[i], CSL.SUB: CSL.NAME[i], CUA.SUB: CUA.NAME[i], CRS.SUB: CRS.NAME[i], CRS.LSUB: CRS.LNAME[i], CRS.SOP.SUB: CRS.SOP.NAME[i], CRS.CQ.SUB_TEST: CRS.CQ.TNAME[i], POL.SUB: POL.NAME[i], CLB.SUB: CLB.NAME[i], HIS.SUB: HIS.NAME[i], CG.SUB: CG.NAME[i], CIS.SUB: CIS.NAME[i], JOBS.SUB: JOBS.NAME[i], DON.SUB: DON.NAME[i], LG.SUB: LG.NAME[i], CUR.SUB: CUR.NAME[i], SPR.SUB: SPR.NAME[i], GM.SUB: GM.NAME[i], **{g["sub"]: g["name"][i] for g in (GP.WORDS, GP.SOZ, GP.FLAGS, GP.CHEM, GB.BIO, GSP.SPACE)}, **{s_: PRJ.name(s_, i) for s_ in PRJ.SUBS}, DTM.SUB: DTM.NAME[i], EVT.SUB: EVT.NAME[i], BLG.SUB: BLG.NAME[i], BLG.ABOUT_SUB: BLG.ABOUT_NAME[i], ART.SUB: ART.NAME[i], FRM.SUB: FRM.NAME[i], LBS.SUB: LBS.NAME[i], OPP.SUB: OPP.NAME[i], JET.SUB: JET.NAME[i], CKT.SUB: CKT.NAME[i], CZ.SUB: CZ.NAME[i], ESIM.SUB: ESIM.NAME[i], ESW.SUB: ESW.NAME[i], SL.SUB: SL.NAME[i], LAB.SUB: LAB.NAME[i], AIH.SUB: AIH.NAME[i], AIH.BP: AIH.BPNAME[i], SPC.SUB: SPC.NAME[i], **{k: v[i] for k, v in SPC.PNAME.items()}, MAG.SUB: MAG.NAME[i], CMX.SUB: CMX.NAME[i], CPG.SUB: CPG.NAME[i], CST.SUB: CST.NAME[i], **{k: SPK.name(k, i) for k in SPK.SUBS}, **{k: TGA.name(k, i) for k in TGA.SUBS}, TEAM.SUB: TEAM.NAME[i], MON.SUB: MON.NAME[i], HRS.SUB: HRS.NAME[i], **{k: KG.name(k, i, lang) for k in KG.SUBS}, WN.SUB: WN.NAME[i], ALU.SUB: ALU.NAME[i], **{k: ALU.pname(k, i) for k in list(ALU.PSUBS) + list(ALU.CSUBS) + list(ALU.SSUBS)}, CC.SUB: CC.NAME[i], CV.SUB: CV.NAME[i], LTV.SUB: LTV.NAME[i], PTV.SUB: PTV.NAME[i], ODV.SUB: ODV.NAME[i], SVF.SUB: SVF.NAME[i], PFV.SUB: PFV.NAME[i], PPS.SUB: PPS.NAME[i], ABS.SUB: ABS.NAME[i], CRD.SUB: CRD.NAME[i], **{k: SEM.pname(k, i) for k in SEM.PSUBS}, **{k: NW.pname(k, i) for k in NW.PSUBS}, CLB.JSUB: CLB.JNAME[i], **{k: CLB.cname(k, i) for k in CLB.CSUBS}, "about/": AU.NAME[i], "news/": NW.NAME[i], "study/": STD.NAME[i], "admission/": t["nav"][2], "parents/": EX.NAME["parents/"][i], "documents/": EX.NAME["documents/"][i], "teachers/": t["teach_h"], "leadership/": t["lead_h"], "timetable/": TT_TXT["title"][i], "graduates/": GT["title"][i], **{k: CN.NAMES[k][i] for k in CN.SUBS}, **RS.names(i), **LW.names(i), "teachers/class-teachers/": HD.T["h"][i], "teachers/by-class/": BYC["h"][i], SEM.SUB: SEM.NAME[i], **{k: TP.name(j, lang) for k, j in TP.SUB.items()}, **{k: LP.name(n, lang) for k, n in LP.SUB.items()}, **{k: ACH.NAME[k][i] for k in ACH.SUBS}}; name = TGA.name(sub, i) if sub in TGA.PSUBS else NAMES[sub]
        title = f"{name} — {t['brand']}" if len(name) + len(t['brand']) <= 66 else (f"{name} — kegeyliqm.uz" if len(name) <= 52 else name)
        if sub == HU.SUB: title = HU.TITLE[i]
        if sub == CAL.SUB and lang == "ru": title = CAL.TITLE_RU
        desc = ({"contact/": CT_DESC, WTH.SUB: WTH.DESC, WBS.SUB: WBS.DESC, KTP.SUB: KTP.DESC, **({sub: [LIT.desc(sub, x) for x in range(4)]} if sub in LIT.SUBS else {}), RVW.SUB: RVW.DESC, HU.SUB: HU.DESC, ANN.SUB: ANN.DESC, "abroad/": AB.DESC["abroad/"], "abroad/applications/": AB.DESC["abroad/applications/"], "abroad/scholarships/": AB.DESC["abroad/scholarships/"], "abroad/top10/": AB.DESC["abroad/top10/"], "abroad/countries/": AB.DESC["abroad/countries/"], "abroad/calendar/": AB.DESC["abroad/calendar/"], "abroad/checklist/": AB.DESC["abroad/checklist/"], "abroad/calculator/": AB.DESC["abroad/calculator/"], "abroad/gpa/": AB.DESC["abroad/gpa/"], "abroad/sat/": AB.DESC["abroad/sat/"], "abroad/plan/": AB.DESC["abroad/plan/"], "abroad/essay/": AB.DESC["abroad/essay/"], "abroad/commonapp/": AB.DESC["abroad/commonapp/"], "abroad/ucas/": AB.DESC["abroad/ucas/"], "ielts/": IE.DESC, "partners/": PT.PAGE_DESC, CAL.SUB: CAL.DESC, GAL.SUB: GAL.DESC, INTL.SUB: INTL.DESC, SUP.SUB: SUP.DESC, CSL.SUB: CSL.DESC, CUA.SUB: CUA.DESC, CRS.SUB: CRS.DESC, CRS.LSUB: CRS.LDESC, CRS.SOP.SUB: CRS.SOP.DESC, CRS.CQ.SUB_TEST: CRS.CQ.TDESC, POL.SUB: POL.DESC, CLB.SUB: CLB.DESC, HIS.SUB: HIS.DESC, CG.SUB: CG.DESC, CIS.SUB: CIS.DESC, JOBS.SUB: JOBS.DESC, DON.SUB: DON.DESC, LG.SUB: LG.DESC, CUR.SUB: CUR.DESC, SPR.SUB: SPR.DESC, GM.SUB: GM.DESC, **{g["sub"]: g["desc"] for g in (GP.WORDS, GP.SOZ, GP.FLAGS, GP.CHEM, GB.BIO, GSP.SPACE)}, **{s_: tuple(PRJ.desc(s_, j) for j in range(4)) for s_ in PRJ.SUBS}, DTM.SUB: DTM.DESC, EVT.SUB: EVT.DESC, BLG.SUB: BLG.DESC, BLG.ABOUT_SUB: BLG.ABOUT_DESC, ART.SUB: ART.DESC, FRM.SUB: FRM.DESC, LBS.SUB: LBS.DESC, OPP.SUB: OPP.DESC, JET.SUB: JET.DESC, CKT.SUB: CKT.DESC, CZ.SUB: CZ.DESC, ESIM.SUB: ESIM.DESC, ESW.SUB: ESW.DESC, SL.SUB: SL.DESC, LAB.SUB: LAB.DESC, AIH.SUB: AIH.DESC, AIH.BP: AIH.BPDESC, SPC.SUB: SPC.DESC, **SPC.PDESC, MAG.SUB: MAG.DESC, CMX.SUB: CMX.DESC, CPG.SUB: CPG.DESC, CST.SUB: CST.DESC, **{k: SPK.desc(k) for k in SPK.SUBS}, **{k: TGA.desc(k) for k in TGA.SUBS}, **{k: tuple(KG.desc(k, n) for n in range(4)) for k in KG.SUBS}, TEAM.SUB: tuple(x.replace("{a}", str(TEAM.stats()["ach"])) for x in TEAM.DESC), MON.SUB: MON.DESC, HRS.SUB: HRS.DESC, WN.SUB: WN.DESC, ALU.SUB: ALU.DESC, **{k: ALU.pdesc(k) for k in list(ALU.PSUBS) + list(ALU.CSUBS) + list(ALU.SSUBS)}, CC.SUB: CC.DESC, CV.SUB: CV.DESC, LTV.SUB: LTV.DESC, PTV.SUB: PTV.DESC, ODV.SUB: ODV.DESC, SVF.SUB: SVF.DESC, PFV.SUB: PFV.DESC, PPS.SUB: PPS.DESC, ABS.SUB: ABS.DESC, CRD.SUB: CRD.DESC, **{k: SEM.pdesc(k) for k in SEM.PSUBS}, **{k: NW.pdesc(k) for k in NW.PSUBS}, CLB.JSUB: CLB.JDESC, **{k: CLB.cdesc(k) for k in CLB.CSUBS}, "about/": AU.DESC, "news/": NW.DESC, "study/": STD.DESC, "admission/": EX.DESC["admission/"], "parents/": EX.DESC["parents/"], "documents/": EX.DESC["documents/"], "teachers/": TL["teach_desc"], "leadership/": TL["lead_desc"], "timetable/": TT_TXT["desc"], "graduates/": GT["desc"], **CN.DESCS, **RS.descs(), **LW.descs(), "teachers/class-teachers/": HD.DESC, "teachers/by-class/": BYC["desc"], SEM.SUB: SEM.DESC, **{k: TP.desc(j) for k, j in TP.SUB.items()}, **{k: LP.desc(n) for k, n in LP.SUB.items()}, **ACH.DESC}.get(sub) or TGA.desc(sub))[i].format(b=t["brand"], n=len(TEACHERS))
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": TL["home"][i], "item": DOMAIN + path(lang)},
            {"@type": "ListItem", "position": 2, "name": name, "item": url}]})
        if sub in TP.SUB or sub in LP.SUB:
            _j = TP.SUB.get(sub); _role = SUBJECTS[TEACHERS[_j][1]][lang] if _j is not None else LP.ROLES[LP.LEADERS[LP.SUB[sub]][2]][lang]
            ld.append({"@context": "https://schema.org", "@type": "ProfilePage", "url": url, "mainEntity": {"@type": "Person", "name": name, "jobTitle": _role,
                       "worksFor": {"@type": "School", "name": t["brand"], "url": DOMAIN + path(lang)}}})
        if sub == "timetable/":
            inner = tt_body(lang, i)
        elif sub == "graduates/":
            inner = HPV.graduates(i, up) + grad_body(lang, i)
        elif sub in [l["sub"] for l in LW.LAWS]:
            inner = LW.body(sub, i, "{UP}", lambda k: href(lang, sub, lang, k), NW.fmt)
        elif sub in LP.SUB:
            inner = LP.body(sub, lang, "{UP}", lambda k: href(lang, sub, lang, k), {"ROOT": ROOT, "PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "TG": TG, "KEY": WEB3FORMS_KEY, "ach": DIR_ACH})
        elif sub in TP.SUB:
            inner = TP.body(sub, lang, "{UP}", lambda k: href(lang, sub, lang, k), {"tt": TT, "M": TP_M, "TT_SUBJ": TT_SUBJ, "BELLS": BELLS, "ROOT": ROOT, "PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "TG": TG})
        elif sub in RS.SUBS:
            inner = RS.body(sub, i, lambda k: href(lang, sub, lang, k))
        elif sub == WBS.SUB:
            inner = WBS.body(i, [(href(lang, sub, lang, "abroad/scholarships/"), AB.SUBNAME["abroad/scholarships/"][i]), (href(lang, sub, lang, OPP.SUB), OPP.NAME[i]), (href(lang, sub, lang, "abroad/calendar/"), RSRC.TABS[1][2][3][2][i])])
        elif sub == KTP.SUB:
            inner = KTP.body(i, up, (SB_URL, SB_KEY), "/portal/")
        elif sub in LIT.SUBS:
            inner = LIT.body(sub, i, lambda k: href(lang, sub, lang, k))
        elif sub == RVW.SUB:
            inner = RVW.body(i, (SB_URL, SB_KEY))
        elif sub == WTH.SUB:
            inner = WTH.body(i, BELLS, CAL.closed(i), BL.T["days"][i], HWX.WX, HWX.PLACE[i], href(lang, sub, lang, ANN.SUB))
        elif sub in CN.SUBS:
            inner = CN.body(sub, i, "{UP}", lambda k: href(lang, sub, lang, k))
        elif sub in ACH.SUBS:
            inner = ACH.body(sub, i, lambda k: href(lang, sub, lang, k), GT2["subj"])
        elif sub == HU.SUB:
            inner = HU.body(i, lambda k: href(lang, sub, lang, k), TG)
        elif sub in AB.GROUP and sub != "ielts/":
            inner = AB.body(sub, lang, i, t, lambda k: href(lang, sub, lang, k), {"PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "TG": TG})
        elif sub == "ielts/":
            inner = AB.tabs(sub, lang, i, lambda k: href(lang, sub, lang, k)) + ACH.ielts_banner(i, href(lang, sub, lang, "achievements/ielts/")) + IE.body(lang, i)
        elif sub in ("admission/", "parents/", "documents/"):
            inner = (HPV.banner(i, up) if sub == "admission/" else "") + (UPC.adm_page_block(lang, AWY.why(i, {**_grad_n(), "th": sum(1 for x in TEACHERS if x[2] == "high"), "tn": len(TEACHERS), "grad": href(lang, sub, lang, "graduates/")})) if sub == "admission/" else "") + (PPS.banner(i, href(lang, sub, lang, PPS.SUB)) if sub == "parents/" else "") + (PGX.top(lang, i, up + "portal/parent.html", href(lang, sub, lang, ABS.SUB), ABS.NAME[i], href(lang, sub, lang, CAL.SUB), href(lang, sub, lang, EVT.SUB)) if sub == "parents/" else "") + EX.body(sub, lang, i, t, ROOT, {"VIDEO": VIDEO_ID, "SB": (SB_URL, SB_KEY), "tour": href(lang, sub, lang, "about/") + "#tour", "BELLS": BELLS, "href_tt": href(lang, sub, lang, "timetable/"), "href_pol": href(lang, sub, lang, POL.SUB) + "#privacy", "pgx_links": [(href(lang, sub, lang, ABS.SUB), ABS.NAME[i]), (href(lang, sub, lang, CAL.SUB), CAL.NAME[i]), (href(lang, sub, lang, "teachers/class-teachers/"), HD.T["h"][i]), (href(lang, sub, lang, POL.SUB), POL.NAME[i]), (href(lang, sub, lang, "documents/"), EX.NAME["documents/"][i]), (href(lang, sub, lang, "canteen/"), CN.NAME[i]), (up + "portal/parent.html", PGX.T["acc_b"][i])], "pgx_faq": PGX.faq(i, {"acc": up + "portal/parent.html", "abs": href(lang, sub, lang, ABS.SUB), "abs_n": ABS.NAME, "cal": href(lang, sub, lang, CAL.SUB), "heads": href(lang, sub, lang, "teachers/class-teachers/")}), "pgx_h": (PGX.T["faq_h"][i], PGX.T["faq_more"][i]), "href_cn": href(lang, sub, lang, "canteen/not-allowed/"), "cn": CN.NAMES["canteen/not-allowed/"][i], "cnd": CN.X["hero_h"][i], "tt": TT_TXT["title"][i], "href_gr": href(lang, sub, lang, "graduates/"), "gr": GT["title"][i],
                                                    "TG": TG, "PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "EMAIL": EMAIL, "MAP": MAP, "KEY": WEB3FORMS_KEY, "FX": FORM_X[lang]})
        elif sub == "about/":
            inner = AU.body(i, up, t, {**{k: href(lang, sub, lang, k) for k, _ in AU.GO}, "history/": href(lang, sub, lang, "history/"), "gallery/": href(lang, sub, lang, "gallery/")})
        elif sub == "study/":
            import classpg as _CP
            inner = STD.body(i, up, [(v_[:4], v_[4]) for v_ in TT_SUBJ.values()], _CP.CLASSES, NW._SB)
        elif sub == "news/":
            inner = NW.body(i, up, TG) + TGA.teaser(i, lambda k: href(lang, sub, lang, k))
        elif sub == CAL.SUB:
            inner = CAL.body(lang, lambda k: href(lang, sub, lang, k), up)
        elif sub in CLB.CSUBS:
            inner = CLB.club_body(sub, i, up, lambda k: href(lang, sub, lang, k))
        elif sub == CUA.SUB:
            inner = CUA.body(i, up, lambda k: href(lang, sub, lang, k), INFO.TG2_NAME)
        elif sub == CRS.SUB:
            inner = CRS.hub(i, up, lambda k: href(lang, sub, lang, k))
        elif sub == CRS.LSUB:
            inner = CRS.lesson(i, up, lambda k: href(lang, sub, lang, k), INFO.TG2_NAME)
        elif sub == CRS.SOP.SUB:
            inner = CRS.SOP.page(i, up, lambda k: href(lang, sub, lang, k), INFO.TG2_NAME)
        elif sub == CRS.CQ.SUB_TEST:
            inner = CRS.test_page(i, up, lambda k: href(lang, sub, lang, k), CD.supabase(), CV.SUB)
        elif sub == CRD.SUB:
            inner = CRD.body(i, up, lambda k: href(lang, sub, lang, k), INFO.TG2_NAME)
        elif sub == ABS.SUB:
            inner = ABS.body(i, lang, PHONE, PHONE_TXT, {c: [r["n"] for r in KG.roster(c)] for c in KG.CLASSES}, {c: HD.name(c, lang) for c in KG.CLASSES if c in HD.HEAD})
        elif sub == CV.SUB:
            inner = CV.body(i, lang, PHONE, PHONE_TXT, EMAIL, TG)
        elif sub == LTV.SUB:
            inner = LTV.body(i, lang, PHONE, PHONE_TXT, EMAIL, TG, href(lang, sub, lang, CV.SUB))
        elif sub == ODV.SUB:
            inner = ODV.body(i, lang, PHONE, PHONE_TXT, EMAIL, TG)
        elif sub == PFV.SUB:
            inner = PFV.body(i, lang, PHONE, PHONE_TXT, EMAIL, TG)
        elif sub == SVF.SUB:
            inner = SVF.body(i, lang, PHONE, PHONE_TXT, EMAIL, TG)
        elif sub == PTV.SUB:
            inner = PTV.body(i, lang, PHONE, PHONE_TXT, EMAIL, TG)
        elif sub == PPS.SUB:
            inner = PPS.body(i, lang, SB_URL, SB_KEY, KG.CLASSES, PHONE, PHONE_TXT)
        elif sub == CC.SUB:
            inner = CC.body(i, up, lambda k: href(lang, sub, lang, k), TP._svg)
        elif sub == WN.SUB:
            inner = WN.body(i, lang, TG)
        elif sub == DON.SUB:
            inner = DON.body(i, lambda k: href(lang, sub, lang, k), EMAIL, TG, TP._svg, lambda d: CAL.fdate(CAL.D(d), lang, year=True), root=href(lang, sub, "kaa", ""))
        elif sub in PRJ.SUBS:
            inner = PRJ.body(sub, i, "{UP}", lambda k: href(lang, sub, lang, k), TP._svg)
        elif sub == CUR.SUB:
            inner = CUR.body(lang, lambda k: href(lang, sub, lang, k), "{UP}", TT, TP_M, TT_SUBJ, TT_ICON, TP._svg)
        elif sub == LG.SUB:
            inner = LG.body(i, href(lang, sub, "kaa", ""), TP._svg, EMAIL, TG)
        elif sub == JOBS.SUB:
            inner = JOBS.body(i, lambda k: href(lang, sub, lang, k), EMAIL, TG, TP._svg, len(TEACHERS), sum(1 for x in TEACHERS if x[2] == "high"), lambda d: CAL.fdate(CAL.D(d), lang, year=True))
        elif sub in ALU.CSUBS:
            inner = ALU.class_page(sub, i, up, lambda k: href(lang, sub, lang, k), TP._svg)
        elif sub in ALU.SSUBS:
            inner = ALU.section_page(sub, i, up, lambda k: href(lang, sub, lang, k), TP._svg)
        elif sub in ALU.PSUBS:
            inner = ALU.profile(sub, i, up, lambda k: href(lang, sub, lang, k), EMAIL, TG, TP._svg)
        elif sub == ALU.SUB:
            inner = ALU.body(i, lambda k: href(lang, sub, lang, k), up, EMAIL, TG, TP._svg)
        elif sub == ANN.SUB:
            inner = ANN.body(i, lambda k: href(lang, sub, lang, k), TG)
        elif sub == "contact/":
            inner = contact_page(t, lang, sub)
        elif sub in (GP.WORDS["sub"], GP.FLAGS["sub"], GP.CHEM["sub"]):
            import classpg as _CP
            _fn = {GP.WORDS["sub"]: GP.words_body, GP.FLAGS["sub"]: GP.flags_body, GP.CHEM["sub"]: GP.chem_body}[sub]
            inner = _fn(i, _CP.CLASSES, NW._SB, lambda k: href(lang, sub, lang, k))
        elif sub == GB.BIO["sub"]:
            import classpg as _CP
            inner = GB.body(i, _CP.CLASSES, NW._SB, lambda k: href(lang, sub, lang, k))
        elif sub == GSP.SPACE["sub"]:
            import classpg as _CP
            inner = GSP.body(i, _CP.CLASSES, NW._SB, lambda k: href(lang, sub, lang, k))
        elif sub == GP.SOZ["sub"]:
            inner = GP.soz_body(i, lambda k: href(lang, sub, lang, k))
        elif sub == GM.SUB:
            inner = GM.body(i, lambda k: href(lang, sub, lang, k), NW._SB)
        elif sub == SPR.SUB:
            import classpg as _CP
            inner = SPR.body(i, _CP.CLASSES, NW._SB)
        elif sub == DTM.SUB:
            inner = DTM.body(i, lambda k: href(lang, sub, lang, k))
        elif sub == EVT.SUB:
            inner = EVT.body(i, lang, KG.CLASSES, SB_URL, SB_KEY)
        elif sub == BLG.SUB:
            inner = BLG.body(i, lang, SB_URL, SB_KEY, up)
        elif sub == BLG.ABOUT_SUB:
            inner = BLG.about_body(i, up)
        elif sub == ART.SUB:
            inner = ART.body(i, lang, SB_URL, SB_KEY, up, href(lang, sub, lang, BLG.SUB))
        elif sub == FRM.SUB:
            inner = FRM.body(i, lang, SB_URL, SB_KEY, up)
        elif sub == LBS.SUB:
            inner = LBS.body(i, lang, SB_URL, SB_KEY, up)
        elif sub == OPP.SUB:
            inner = OPP.body(i, lambda k: href(lang, sub, lang, k))
        elif sub == JET.SUB:
            inner = JET.body(i, lang, SB_URL, SB_KEY)
        elif sub == ESIM.SUB:
            inner = ESIM.body(i, lang, up, href(lang, sub, lang, ESW.SUB))
        elif sub == ESW.SUB:
            inner = ESW.body(i, lang, up, href(lang, sub, lang, ESIM.SUB), up + "logo.png")
        elif sub == CKT.SUB:
            inner = CKT.body(i, lang)
        elif sub == CZ.SUB:
            inner = CZ.body(i, lang, NW._SB)
        elif sub == SL.SUB:
            inner = SL.body(i, up, lambda k: href(lang, sub, lang, k))
        elif sub == SPC.SUB or sub in SPC.SUBS:
            inner = SPC.body(sub, i, lang, up, lambda k: href(lang, sub, lang, k))
        elif sub == MAG.SUB:
            inner = MAG.body(i, lang, up)
        elif sub == AIH.SUB:
            inner = AIH.body(i, lambda k: href(lang, sub, lang, k))
        elif sub == AIH.BP:
            inner = AIH.bp_body(i, lang)
        elif sub == LAB.SUB:
            inner = LAB.body(i, lambda k: href(lang, sub, lang, k))
        elif sub == CPG.SUB:
            inner = CPG.page(i, up, lambda k: href(lang, sub, lang, k), SB_URL, SB_KEY)
        elif sub == CST.SUB:
            inner = CST.body(i, lambda k: href(lang, sub, lang, k))
        elif sub == CMX.SUB:
            inner = CMX.body(i, lang, SB_URL, SB_KEY, href(lang, sub, lang, "teachers/"), up)
        elif sub in TGA.PSUBS:
            inner = TGA.post_page(sub, i, up, lambda k: href(lang, sub, lang, k), NW.fmt, NW._LBJS)
        elif sub in TGA.SUBS:
            inner = TGA.body(sub, i, up, lambda k: href(lang, sub, lang, k), NW.fmt, NW._LBJS)
        elif sub in SPK.SUBS:
            inner = SPK.body(sub, i, lambda k: href(lang, sub, lang, k))
        elif sub == CIS.SUB:
            inner = CIS.body(i, up, lambda k: href(lang, sub, lang, k), EMAIL, TP._svg)
        elif sub == CG.SUB:
            inner = CG.body(i, up, lambda k: href(lang, sub, lang, k), EMAIL, TP._svg)
        elif sub == HIS.SUB:
            inner = HIS.body(i, up, lambda k: href(lang, sub, lang, k))
        elif sub == CLB.JSUB:
            inner = CLB.join_body(i, up, lambda k: href(lang, sub, lang, k), list(TT["classes"]), {"EMAIL": EMAIL, "TG": INFO.TG2})
        elif sub == CLB.SUB:
            inner = CLB.body(i, up, lambda k: href(lang, sub, lang, k))
        elif sub == POL.SUB:
            inner = POL.body(i, up, lambda k: href(lang, sub, lang, k), lambda nm: href(lang, sub, lang, f"leadership/{LP.slug(nm)}/"))
        elif sub == CSL.SUB:
            _h = lambda k: href(lang, sub, lang, k)
            _tools = [(_h("abroad/plan/"), AB.PL.TITLE[i]), (_h("abroad/calendar/"), AB.DLN.NAME[i]), (_h("abroad/checklist/"), AB.CKL.NAME[i]), (_h("abroad/scholarships/"), AB.SUBNAME["abroad/scholarships/"][i]),
                      (_h("ielts/"), IE.NAME[i]), (_h("abroad/sat/"), AB.SAT.NAME[i]), (_h("abroad/essay/"), AB.ESS.NAME[i]), (_h("abroad/commonapp/"), AB.AP.NAME["abroad/commonapp/"][i]),
                      (_h("abroad/ucas/"), AB.AP.NAME["abroad/ucas/"][i]), (_h("abroad/calculator/"), AB.CAL.NAME[i]), (_h("abroad/gpa/"), AB.GPA.NAME[i])]
            inner = CSL.body(i, up, _h, {"PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "EMAIL": EMAIL, "TG": INFO.TG2, "PROFILE": (LP.who("adviser") or {"sub": "leadership/"})["sub"]}, _tools)
        elif sub == SUP.SUB:
            inner = SUP.body(i, up, lambda k: href(lang, sub, lang, k), {"PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "EMAIL": EMAIL, "TG": TG})
        elif sub == INTL.SUB:
            inner = INTL.body(i, up, lambda k: href(lang, sub, lang, k), EMAIL)
        elif sub == GAL.SUB:
            inner = GAL.body(lang, lambda k: href(lang, sub, lang, k), up, lambda c: gal_who(c, lang))
        elif sub == "partners/":
            inner = PT.body(i, up, {"EMAIL": EMAIL, "TG": INFO.TG2, "PHONE": PHONE, "PHONE_TXT": PHONE_TXT, "SUP_HREF": href(lang, sub, lang, SUP.SUB)})
        elif sub == "teachers/":
            inner = f'{HBD.band(lang, i, up, lambda k: href(lang, sub, lang, k))}{teach_tabs(sub, lang, lambda k: href(lang, sub, lang, k))}{staff_strip(lang)}{HPV.staff(i, up)}{TEAM.spotlight(lang, lambda k: href(lang, sub, lang, k), up)}{TP.upcoming_birthdays(lang, up, lambda k: href(lang, sub, lang, k))}<p>{t["teach_p"].format(n=len(TEACHERS))}</p>{teacher_cards(lang, up)}'
        elif sub == "teachers/by-class/":
            inner = f'{teach_tabs(sub, lang, lambda k: href(lang, sub, lang, k))}{by_class(lang, up)}'
        elif sub in NW.PSUBS:
            inner = NW.page(sub, i, up, lambda k: href(lang, sub, lang, k))
        elif sub in SEM.PSUBS:
            inner = SEM.page(sub, lang, lambda k: href(lang, sub, lang, k), TP.sub_of, LP.sub_of, up)
        elif sub in KG.SUBS:
            _h = lambda k: href(lang, sub, lang, k)
            _kctx = {"tt": TT, "M": TP_M, "TT_SUBJ": TT_SUBJ, "BELLS": BELLS, "SB": (SB_URL, SB_KEY)}
            inner = KG.hub(lang, _h, "{UP}") if sub == KG.SUB else KG.class_body(sub, lang, _h, "{UP}", _kctx) if sub in KG.CSUBS else KG.student_body(sub, lang, _h, "{UP}", _kctx, EMAIL)
            if sub == KG.SUB:   # students' birthdays: today's card + next 30 days, all classes (studentbday.py)
                inner = SBD.today_band(lang, i, "{UP}", _h("")) + SBD.upcoming(lang, i, "{UP}", _h("")) + inner + SBD.js(lang, i, SB_URL, SB_KEY)
            elif sub in KG.CSUBS:   # the same for one class: card at the top, list above the students
                _c = KG.CSUBS[sub]
                inner = SBD.today_band(lang, i, "{UP}", _h(""), _c) + inner.replace('<section class="kgsec" id="students">', SBD.upcoming(lang, i, "{UP}", _h(""), _c) + '<section class="kgsec" id="students">', 1) + SBD.js(lang, i, SB_URL, SB_KEY)
        elif sub == HRS.SUB:
            _h = lambda k: href(lang, sub, lang, k)
            inner = f'{teach_tabs(sub, lang, _h)}{HRS.body(lang, _h, up)}'
        elif sub == MON.SUB:
            _h = lambda k: href(lang, sub, lang, k)
            inner = f'{teach_tabs(sub, lang, _h)}{MON.body(lang, _h, up)}'
        elif sub == TEAM.SUB:
            _h = lambda k: href(lang, sub, lang, k)
            inner = f'{teach_tabs(sub, lang, _h)}{TEAM.body(lang, _h, up)}'
        elif sub == SEM.SUB:
            _h = lambda k: href(lang, sub, lang, k)
            inner = f'{teach_tabs(sub, lang, _h)}{SEM.body(lang, _h, TP.sub_of, LP.sub_of)}'
        elif sub == "teachers/class-teachers/":
            inner = f'{teach_tabs(sub, lang, lambda k: href(lang, sub, lang, k))}{heads_html(lang, "../")}'
        else:
            inner = f'<div class="grid">{"".join(person_card(*x, lang) for x in LEADERS)}</div>'
        mid = LIT.crumbs(sub, i, lambda k: href(lang, sub, lang, k)) if sub in LIT.SUBS else f'<a href="{href(lang, sub, lang, AIH.SUB)}">{AIH.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in AIH.SUBS else f'<a href="{href(lang, sub, lang, "achievements/")}">{ACH.NAME["achievements/"][i]}</a> <span aria-hidden="true">›</span> ' if sub == CMX.SUB else f'<a href="{href(lang, sub, lang, "achievements/")}">{ACH.NAME["achievements/"][i]}</a> <span aria-hidden="true">›</span> <a href="{href(lang, sub, lang, CMX.SUB)}">{CMX.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in (CPG.SUB, CST.SUB) else f'<a href="{href(lang, sub, lang, GM.SUB)}">{GM.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub.startswith("games/") and sub != GM.SUB else f'<a href="{href(lang, sub, lang, SPC.SUB)}">{SPC.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in SPC.SUBS else f'<a href="{href(lang, sub, lang, LAB.SUB)}">{LAB.NAME[i]}</a> <span aria-hidden="true">›</span> ' + (f'<a href="{href(lang, sub, lang, ESIM.SUB)}">{ESIM.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub == ESW.SUB else '') if sub.startswith("lab/") and sub != LAB.SUB else PRJ.crumbs(sub, i, lambda k: href(lang, sub, lang, k)) if sub in PRJ.SUBS[1:] else (f'<a href="{href(lang, sub, lang, "abroad/")}">{AB.NAME[i]}</a> <span aria-hidden="true">›</span> <a href="{href(lang, sub, lang, "abroad/scholarships/")}">{AB.SUBNAME["abroad/scholarships/"][i]}</a> <span aria-hidden="true">›</span> ' if sub == HU.SUB else KG.crumbs(sub, i, lambda k: href(lang, sub, lang, k)) if sub in KG.SUBS else f'<a href="{href(lang, sub, lang, "news/")}">{NW.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in NW.PSUBS else TGA.crumbs(sub, i, lambda k: href(lang, sub, lang, k), NW.NAME[i]) if (sub in TGA.SUBS or sub in TGA.PSUBS) else f'<a href="{href(lang, sub, lang, "teachers/")}">{t["teach_h"]}</a> <span aria-hidden="true">›</span> <a href="{href(lang, sub, lang, SEM.SUB)}">{SEM.TAB[i]}</a> <span aria-hidden="true">›</span> ' if sub in SEM.PSUBS else f'<a href="{href(lang, sub, lang, CLB.SUB)}">{CLB.NAME[i]}</a> <span aria-hidden="true">›</span> ' if (sub == CLB.JSUB or sub in CLB.CSUBS) else f'<a href="{href(lang, sub, lang, "achievements/")}">{ACH.NAME["achievements/"][i]}</a> <span aria-hidden="true">›</span> ' if sub in ACH.SUBS[1:] else f'<a href="{href(lang, sub, lang, "canteen/")}">{CN.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in CN.SUBS[1:] else RS.crumbs(sub, i, lambda k: href(lang, sub, lang, k)) if sub in RS.SUBS[1:] else f'<a href="{href(lang, sub, lang, "teachers/")}">{t["teach_h"]}</a> <span aria-hidden="true">›</span> ' if sub in TP.SUB or sub in ("teachers/class-teachers/", "teachers/by-class/", SEM.SUB) else f'<a href="{href(lang, sub, lang, "leadership/")}">{t["lead_h"]}</a> <span aria-hidden="true">›</span> ' if sub in LP.SUB else f'<a href="{href(lang, sub, lang, "documents/")}">{EX.NAME["documents/"][i]}</a> <span aria-hidden="true">›</span> ' if sub.startswith("documents/") and sub != "documents/" else f'<a href="{href(lang, sub, lang, INTL.SUB)}">{INTL.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in (CG.SUB, CIS.SUB) else ALU.pcrumbs(sub, i, lambda k: href(lang, sub, lang, k)) if sub in ALU.PSUBS else f'<a href="{href(lang, sub, lang, ALU.SUB)}">{ALU.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in ALU.CSUBS else f'<a href="{href(lang, sub, lang, ALU.SUB)}">{ALU.NAME[i]}</a> <span aria-hidden="true">›</span> <a href="{href(lang, sub, lang, ALU.chref(ALU.SSUBS[sub][0]))}">{ALU.pname(ALU.chref(ALU.SSUBS[sub][0]), i)}</a> <span aria-hidden="true">›</span> ' if sub in ALU.SSUBS else f'<a href="{href(lang, sub, lang, INTL.SUB)}">{INTL.NAME[i]}</a> <span aria-hidden="true">›</span> <a href="{href(lang, sub, lang, CG.SUB)}">{CG.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub == CC.SUB else f'<a href="{href(lang, sub, lang, CSL.SUB)}">{CSL.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub == CRD.SUB else f'<a href="{href(lang, sub, lang, "admission/")}">{t["nav"][2]}</a> <span aria-hidden="true">›</span> ' if sub == DTM.SUB else f'<a href="{href(lang, sub, lang, EVT.SUB)}">{EVT.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub in SPK.SUBS else f'<a href="{href(lang, sub, lang, BLG.SUB)}">{BLG.NAME[i]}</a> <span aria-hidden="true">›</span> ' if sub == BLG.ABOUT_SUB else "")
        _h2 = _re.search(r"<h2\b[^>]*>(.*?)</h2>", inner[:6000], _re.S)
        _dup = bool(_h2) and _re.sub(r"<[^>]+>", "", _h2.group(1)).strip() == _re.sub(r"<[^>]+>", "", name).strip()
        body = (f'<section class="pagehead{" slim" if _dup else ""}"><div class="wrap"><nav class="crumbs" aria-label="{TGA.CRUMBS[i]}"><a href="{home}">{TL["home"][i]}</a> <span aria-hidden="true">›</span> {mid}<span>{name}</span></nav>'
                f'<h1{" class=vh" if _dup else ""}>{name}</h1></div></section><div class="orn"></div>'
                f'<section class="band" id="{sub.strip("/")}"><div class="wrap">{inner}</div></section>')
    # share card (Open Graph image)
    if sub == "":
        _kick, _ttl = None, t["title"]
    else:
        _top = sub.split("/")[0] + "/"
        _kick, _ttl = (NAMES.get(_top) if _top != sub else None), name
    _ph = og_img(sub)
    _ph = None if _ph == "logo-512.png" or _ph.startswith("http") else _ph
    if sub in ("", "about/", "history/"):
        _ph = "photos/school.jpg"
    if sub in ALU.PSUBS:
        _ph = ALU.PSUBS[sub].get("photo") or _ph
    elif sub in ALU.SSUBS:
        _y, _sec = ALU.SSUBS[sub]; _ph = (ALU.SECS[_y][_sec].get("photos") or [None])[0]
    # cards only for the pages people share most (to keep the site small); other pages keep the photo or logo
    _wants = sub == "" or sub in ALU.PSUBS or sub in ALU.CSUBS or sub in ALU.SSUBS or sub in TP.SUB or sub in LP.SUB or sub in NW.PSUBS
    og_card = OGC.card(t["brand"], _kick, _html_unesc(_ttl), _html_unesc(desc), _ph) if _wants else None
    desc = " ".join(desc.split())   # a line break inside the meta description shows up as a stray space/gap in results
    if len(desc) > 165:
        # prefer a whole sentence (Google shows ~160 signs); only cut mid-sentence with "…" if no sentence fits
        _end = max(desc[:166].rfind(x) for x in (". ", "! ", "? "))
        desc = desc[:_end + 1] if _end >= 70 else desc[:160].rsplit(" ", 1)[0].rstrip(",.;:—-") + "…"
    body = body.replace("{UP}", up)
    ldjs = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, indent=1)}</script>' for x in ld)
    return f"""<!DOCTYPE html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="{t['keywords']}">
<meta name="google-site-verification" content="_ZceBwu3dQ0Ez7WnYUB7kfIozHncBke8m_cyXPJIzLg" />
<link rel="canonical" href="{url}">
{alts}
<meta name="robots" content="{"noindex, follow" if sub in NOINDEX or ((sub in TGA.SUBS or sub in LIT.SAME) and lang != "kaa") else "index, follow"}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{t['og_locale']}">
<meta property="og:site_name" content="{t['brand']}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
{og_meta(og_card, sub, title)}
{f'<link rel="alternate" type="application/rss+xml" title="{NW.NAME[i]}" href="{up}{NW.LP[i]}news/feed.xml">' if (sub == "news/" or sub in NW.PSUBS) else f'<link rel="alternate" type="application/atom+xml" title="{TGA.T["name"][0]}" href="{up}{TGA.SUB}feed.xml">' if sub in TGA.SUBS else ""}
<meta name="theme-color" content="#0e1b24">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="48x48" href="{up}favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="{up}favicon-96.png">
<link rel="icon" type="image/png" href="{up}logo.png">
{_app_head(up, lang, sub)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;600&display=swap&subset=cyrillic,latin-ext" rel="stylesheet" media="print" onload="this.media='all'">
<noscript><link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;600&display=swap&subset=cyrillic,latin-ext" rel="stylesheet"></noscript>
{ldjs}
<script>try{{var m=localStorage.getItem("theme");document.documentElement.dataset.theme=m||"light"}}catch(e){{document.documentElement.dataset.theme="light"}}</script>
<link rel="stylesheet" href="{up}{CSS_FILE}">
</head>
<body>
<!--LiveInternet counter--><script>
new Image().src = "https://counter.yadro.ru/hit?r"+
escape(document.referrer)+((typeof(screen)=="undefined")?"":
";s"+screen.width+"*"+screen.height+"*"+(screen.colorDepth?
screen.colorDepth:screen.pixelDepth))+";u"+escape(document.URL)+
";h"+escape(document.title.substring(0,150))+
";"+Math.random();</script><!--/LiveInternet-->
<a class="skip" href="#main">{SKIPTXT[lang]}</a>
{UPC.adm_strip(lang, LI[lang], href(lang, sub, lang, 'admission/'))}
<header class="top">
  <div class="bar">
    <a class="brand" href="{home}" aria-label="{t['brand']}">
      <img src="{up}logo.png" width="36" height="36" alt="">
      <span>{t['brand']}</span>
    </a>
    <nav class="langs" aria-label="{t['lang_label']}">{langs}{SRCH.button(lang)}<button type="button" id="themebtn" class="tbtn" aria-label="{THEMETXT[lang]}"><svg class="ti-moon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.800A9 9 0 1 1 11.200 3a7 7 0 0 0 9.800 9.800z"/></svg><svg class="ti-sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.900 4.900l1.400 1.400M17.700 17.700l1.400 1.400M2 12h2M20 12h2M4.900 19.100l1.400-1.400M17.700 6.300l1.400-1.400"/></svg></button></nav>
    {ACCT.html(LI[lang], up)}
    <nav class="menu" aria-label="{t['menu_label']}"><ul>{nav}</ul></nav>
    <script>(function(){{var bs=document.querySelectorAll('.ngb');function close(x){{bs.forEach(function(b){{if(b!==x){{b.setAttribute('aria-expanded','false');b.nextElementSibling.hidden=true}}}})}}
    bs.forEach(function(b){{b.addEventListener('click',function(e){{e.stopPropagation();var o=b.getAttribute('aria-expanded')==='true';close(b);b.setAttribute('aria-expanded',!o);b.nextElementSibling.hidden=o}})}});
    document.addEventListener('click',function(e){{if(!e.target.closest('.ng'))close()}});document.addEventListener('keydown',function(e){{if(e.key==='Escape')close()}})}})();</script>
    <script>{HDCUT}</script>
  </div>
  {BL.strip(LI[lang], BELLS, href(lang, sub, lang, 'timetable/') + '#bellh', ANN.bar_items(LI[lang], lambda k: href(lang, sub, lang, k)), CAL.closed(LI[lang]), href(lang, sub, lang, CAL.SUB))}
</header>
{SRCH.config(lang)}
{KAI.config(lang)}
{NYR.site(LI[lang])}
<main id="main" tabindex="-1">
{body}
</main>

{partners_html}
<div class="orn"></div>
<footer class="sf">
  <div class="wrap sfgrid">
    <div class="sfbrand">
      <a class="sflogo" href="{home}"><img src="{up}logo.png" width="48" height="48" alt=""><span><strong>{t['brand']}</strong><em>{FOOT[lang][5]}</em></span></a>
      <p>{FOOT[lang][0]}</p>
      <div class="sfsoc"><a href="{TG}" rel="noopener" aria-label="Telegram">{SOC['tg']}<span>Telegram</span></a><a href="{YTP.URL}" rel="noopener" target="_blank" aria-label="YouTube">{SOC['yt']}<span>YouTube</span></a></div>
    </div>
    <nav class="sfcol" aria-label="{FOOT[lang][1]}"><h4>{FOOT[lang][1]}</h4><ul>{foot_school}</ul></nav>
    <nav class="sfcol" aria-label="{FOOT2[lang]}"><h4>{FOOT2[lang]}</h4><ul>{foot_students}</ul></nav>
    <div class="sfcol sfcontact"><h4>{FOOT[lang][3]}</h4><ul>
      <li>{SOC['pin']}<span>{t['addr_full']}</span></li>
      <li>{SOC['ph']}<a href="tel:{PHONE}">{PHONE_TXT}</a></li>
      <li>{SOC['ml']}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li>{SOC['clk']}<span>{t['hours']}</span></li>
    </ul></div>
  </div>
  <div class="wrap"><ul class="sflinks"><li class="sfhl">{ {"kaa": "Paydalı siltewler", "en": "Useful links", "uz": "Foydali havolalar", "ru": "Полезные ссылки"}[lang] }</li>{foot_more}</ul></div>
  <div class="sfbar"><div class="wrap"><span>© 2022–{_dt.date.today().year} {t['brand']}. {_re.sub(r'^© \d+ ', '', t['rights']).rstrip('.')}.</span>{_foot_dir(lang, t)}{_foot_admin(lang, sub)}<span class="gcv" id="gcv" hidden><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.500-7 10-7 10 7 10 7-3.500 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg><span id="gcpw" hidden>{VIEWS_TXT[lang][0]}: <b id="gcp">…</b></span><span id="gctw" hidden>{VIEWS_TXT[lang][1]}: <b id="gct">…</b></span></span><span class="onl" id="onl" hidden><i aria-hidden="true"></i>{ONLINE_TXT[lang]}: <b id="onc">1</b></span><span class="lvi"><!--LiveInternet logo--><a href="https://www.liveinternet.ru/click"
target="_blank" rel="noopener"><img src="https://counter.yadro.ru/logo?24.6"
title="{LVI_TXT[lang]}"
alt="{LVI_TXT[lang]}" style="border:0" width="88" height="15"/></a><!--/LiveInternet--></span>{topsayt(sub)}<a href="#top" class="sftop">{FOOT[lang][4]} ↑</a></div></div>
</footer>

<script>
{{
  const q=document.getElementById('tq');
  if(q){{
    const cs=[...document.querySelectorAll('.tcard')],none=document.getElementById('tnone'),box=cs.length?cs[0].parentNode:null,cnt=document.getElementById('tcount'),so=document.getElementById('tsort'),SH={json.dumps(TL['shown'][i], ensure_ascii=False)};let sub='all',cat='all';
    const CO={{high:0,first:1,second:2,spec:3,none:4}};
    const run=()=>{{const v=(q.value||'').trim().toLowerCase();let n=0;for(const c of cs){{const ok=(sub==='all'||c.dataset.s===sub)&&(cat==='all'||c.dataset.c===cat)&&(!v||c.dataset.n.includes(v));c.hidden=!ok;if(ok)n++}}none.hidden=n>0;if(cnt)cnt.textContent=SH.replace('{{n}}',n)}};
    const srt=()=>{{if(!box||!so)return;const m=so.value,a=cs.slice().sort((x,y)=>m==='a'?x.dataset.l.localeCompare(y.dataset.l):m==='c'?(CO[x.dataset.c]-CO[y.dataset.c])||x.dataset.l.localeCompare(y.dataset.l):x.dataset.o-y.dataset.o);a.forEach(c=>box.appendChild(c))}};
    if(so)so.addEventListener('change',srt);
    document.querySelectorAll('.chip[data-s]').forEach(b=>b.addEventListener('click',()=>{{document.querySelectorAll('.chip[data-s]').forEach(x=>x.classList.toggle('on',x===b));sub=b.dataset.s;run()}}));
    document.querySelectorAll('.chip[data-c]').forEach(b=>b.addEventListener('click',()=>{{document.querySelectorAll('.chip[data-c]').forEach(x=>x.classList.toggle('on',x===b));cat=b.dataset.c;run()}}));run();
    q.addEventListener('input',run);
  }}

{TT_JS}
{HOME_JS}{BL.JS}
  const f=document.getElementById('f'),ok=document.getElementById('ok');
  if(f)f.addEventListener('submit',async e=>{{
    e.preventDefault();
    if(f.botcheck&&f.botcheck.checked)return;
    if(!f.n.value.trim()||!f.m.value.trim()){{ok.textContent={json.dumps(t['form'][5], ensure_ascii=False)};return}}
    const FX={json.dumps(FORM_X[lang], ensure_ascii=False)},KEY={json.dumps(WEB3FORMS_KEY)},btn=f.querySelector('button');
    if(!KEY){{
      const body=f.m.value.trim()+'\\n\\n'+f.n.value.trim()+(f.ph.value.trim()?'\\n'+f.ph.value.trim():'');
      ok.textContent=FX[3];
      location.href='mailto:{EMAIL}?subject='+encodeURIComponent('kegeyliqm.uz — '+f.n.value.trim())+'&body='+encodeURIComponent(body);
      return}}
    btn.disabled=true;ok.textContent=FX[0];
    try{{
      const r=await fetch('https://api.web3forms.com/submit',{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify({{access_key:KEY,subject:'kegeyliqm.uz — '+f.n.value.trim(),from_name:'kegeyliqm.uz',name:f.n.value.trim(),phone:f.ph.value.trim(),message:f.m.value.trim(),botcheck:''}})}});
      const j=await r.json();
      if(j.success){{ok.textContent=FX[1];f.reset()}}else{{ok.textContent=FX[2]}}
    }}catch(x){{ok.textContent=FX[2]}}
    btn.disabled=false;
  }});
}}
</script>
<script>(function(){{var b=document.getElementById("themebtn");if(!b)return;var r=document.documentElement;function cur(){{return r.dataset.theme||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light")}}function sync(){{b.setAttribute("aria-pressed",cur()==="dark")}}sync();b.addEventListener("click",function(){{var n=cur()==="dark"?"light":"dark";r.dataset.theme=n;try{{localStorage.setItem("theme",n)}}catch(e){{}}sync()}})}})();</script>
<script>window.goatcounter={{path:function(p){{return p.replace(/^\\/(en|uz|ru)(\\/|$)/,"/")||"/"}}}};
(function(){{var C="{GOATCOUNTER}";if(!C)return;var p=location.pathname.replace(/index\\.html$/,"").replace(/^\\/(en|uz|ru)(\\/|$)/,"/")||"/";
function get(x,id){{var c=new AbortController();setTimeout(function(){{c.abort()}},8000);return fetch("https://"+C+".goatcounter.com/counter/"+encodeURIComponent(x)+".json",{{signal:c.signal}}).then(function(r){{if(!r.ok)throw 0;return r.json()}}).then(function(j){{var n=String(j&&j.count!=null?j.count:"").trim();if(!/\\d/.test(n))throw 0;document.getElementById(id).textContent=n;document.getElementById(id+"w").hidden=false;document.getElementById("gcv").hidden=false}}).catch(function(){{}})}}
if(!/^(localhost|127\\.)/.test(location.hostname)){{get(p,"gcp");get("TOTAL","gct")}}}})();</script>
<script>(function(){{if(/^(localhost|127\\.)/.test(location.hostname)||!window.WebSocket)return;
function go(){{var s=document.createElement("script");s.src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0";s.async=true;s.onload=function(){{try{{
var id;try{{id=localStorage.getItem("kq-vid");if(!id){{id=Math.random().toString(36).slice(2)+Date.now().toString(36);localStorage.setItem("kq-vid",id)}}}}catch(e){{id=Math.random().toString(36).slice(2)}}
var sb=supabase.createClient("{SB_URL}","{SB_KEY}",{{auth:{{persistSession:false,autoRefreshToken:false,detectSessionInUrl:false}}}});
var ch=sb.channel("site-online",{{config:{{presence:{{key:id}}}}}}),box=document.getElementById("onl"),n=document.getElementById("onc");
ch.on("presence",{{event:"sync"}},function(){{var c=Object.keys(ch.presenceState()).length;if(c&&box&&n){{n.textContent=c;box.hidden=false}}}}).subscribe(function(st){{if(st==="SUBSCRIBED")ch.track({{at:Date.now()}})}})
}}catch(e){{}}}};document.head.appendChild(s)}}
if(document.readyState==="complete")setTimeout(go,1200);else addEventListener("load",function(){{setTimeout(go,1200)}})}})();</script>
<script>window.kqCount=function(p,t){{var n=0,k=setInterval(function(){{var g=window.goatcounter;if(g&&g.count){{clearInterval(k);g.count({{path:p,title:t,event:true}})}}else if(++n>40)clearInterval(k)}},250)}};
(function(){{try{{if(sessionStorage.getItem("kq-lc"))return;sessionStorage.setItem("kq-lc","1")}}catch(e){{return}}if(Math.random()<.1)kqCount("lang-{lang}","Site language: {lang} (1 visit in 10 is counted)")}})();</script>
<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""

# Testimonial video on the home page (heading, short text); order: kaa, en, uz, ru
VIDEO_ID = "-02FYuXgoaI"
VIDEO_TXT = {
    "h": ("Mektebimiz haqqında pikirler", "What people say about our school", "Maktabimiz haqida fikrlar", "Что говорят о нашей школе"),
    "p": ("Videonı kóriw ushın túymeni basıń.", "Press play to watch the video.", "Videoni ko‘rish uchun tugmani bosing.", "Нажмите на кнопку, чтобы посмотреть видео."),
}

# Phones: scrolling down slides the school name and language row out of sight, only the menu row stays; scrolling up brings them back.
# The header moves with its sticky "top" (style.css, .hdcut), so the page itself never jumps.
HDCUT = ("(function(){var h=document.querySelector('header.top'),m=h&&h.querySelector('.menu');if(!m||!window.matchMedia)return;"
         "var q=matchMedia('(max-width:600px)'),y0=scrollY,on=false,w=false;"
         "function set(v){if(v===on)return;on=v;if(v)document.documentElement.style.setProperty('--hdcut',Math.max(0,m.offsetTop-6)+'px');h.classList.toggle('hdcut',v)}"
         "function f(){w=false;var y=Math.max(0,scrollY),d=y-y0;if(!q.matches||y<120||h.querySelector('.acpop:not([hidden])')){set(false);y0=y;return}"
         "if(Math.abs(d)<(d>0?12:24))return;set(d>0);y0=y}"
         "addEventListener('scroll',function(){if(!w){w=true;requestAnimationFrame(f)}},{passive:true});"
         "h.addEventListener('focusin',function(e){if(!m.contains(e.target))set(false)})})();")

THEMETXT = {"kaa": "Jaqtı yamasa qarańǵı tema", "en": "Light or dark theme", "uz": "Yorug‘ yoki qorong‘i mavzu", "ru": "Светлая или тёмная тема"}
SKIPTXT = {"kaa": "Tiykarǵı mazmunǵa ótiw", "en": "Skip to main content", "uz": "Asosiy mazmunga o‘tish", "ru": "Перейти к основному содержанию"}

HPROOF = {"kaa": ("pitkeriwshi joqarı oqıw orınlarında", "ChSB sapa kórsetkishi", CCT.SHORT[0]),
          "en": ("of graduates go on to university", "ChSB quality rate", CCT.SHORT[1]),
          "uz": ("bitiruvchilar oliygohlarda", "ChSB sifat ko‘rsatkichi", CCT.SHORT[2]),
          "ru": ("выпускников учатся в вузах", "качество знаний по ЧСБ", CCT.SHORT[3])}
HN_SRC = {"tg": ("Telegram kanal", "Telegram channel", "Telegram kanal", "Telegram-канал"),
          "school": ("Mektep jańalıqları", "School news", "Maktab yangiliklari", "Новости школы")}


def home_news(i, lang, up, heading):
    """The one news section of the home page: newest Telegram post, newest school news, newest blog post.
    The blog is read live; until then (or if it is empty) the second newest Telegram post stands in its place."""
    src = lambda name, url: f'<p class="hn-src"><a href="{url}">{name} →</a></p>'
    col = lambda inner: f'<div class="hn-col">{inner}</div>'
    tg_label = src(HN_SRC["tg"][i], TGA.SUB)
    tg = [tg_label + c for c in TGA.home_cards(i, up, NW.fmt)]
    blog = BLG.home_widget(i, lang, SB_URL, SB_KEY, up, "blog/", src(BLG.NAME[i], "blog/"), tg[1] if len(tg) > 1 else "")
    return (f'<section id="news" class="band news"><div class="wrap"><h2>{heading}</h2><div class="hn-grid">'
            + (col(tg[0]) if tg else "") + col(src(HN_SRC["school"][i], "news/") + NW.cards(i, 1, up)) + blog + '</div>'
            + TGA.home_otd(i, up, NW.fmt)
            + f'<p class="btns"><a class="btn p" href="news/">{NW.ALL[i]} →</a><a class="btn s" href="{TGA.SEARCH}">🔍 {TGA.T["search"][i]}</a></p>'
            + f'</div></section>{NW.VIEWS_JS}')


def home_body(lang, t, i, up):
    _mx = max(sum(1 for x in TEACHERS if x[1] == k) for k in SUBJECTS)
    _vis = lambda k: SUBJ_VIS.get(k) or next(iter(SUBJ_VIS.values()))   # a subject typed in the portal has no own picture (sql/211)
    subj_tags = "".join(
        f'<li class="subc" style="--mc:{_vis(k)[1]};--w:{max(8, round(100*sum(1 for x in TEACHERS if x[1] == k)/_mx))}%"><span class="mi">{_I(_vis(k)[0])}</span><span class="sn">{v[lang]}</span><b>{sum(1 for x in TEACHERS if x[1] == k)}</b><i class="sbar"></i></li>'
        for k, v in SUBJECTS.items() if any(x[1] == k for x in TEACHERS))
    _hi = sum(1 for x in TEACHERS if x[2] == "high"); _ns = len({x[1] for x in TEACHERS})
    teach_stats = (f'<div class="tstats"><div><b>{len(TEACHERS)}</b><span>{TSTAT[lang][0]}</span></div><div><b>{_ns}</b><span>{TSTAT[lang][1]}</span></div><div><b>{_hi}</b><span>{CATS["high"][lang]}</span></div></div>')
    high = sum(1 for x in TEACHERS if x[2] == "high")
    _RI = [(_I('<path d="M12 4l9 4-9 4-9-4z"/><path d="M7 10.500v4.500c0 1.400 2.200 3 5 3s5-1.600 5-3v-4.500M21 8v6"/>'), "#e9bc53"), (_I('<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'), "#7dd3a8"), (_I('<rect x="4" y="3.500" width="16" height="14" rx="2"/><path d="M8 8h8M8 11.500h5"/><circle cx="16" cy="18" r="3"/><path d="M14.500 20.500L14 23l2-1 2 1-.5-2.500"/>'), "#f6b896"),
           (_I('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>'), "#92cbf1"), (_I('<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.500 2.700-6 6-6s6 2.500 6 6M16 5.500a3 3 0 0 1 0 5.500M18 14.500c2 .8 3 2.800 3 5.500"/>'), "#d0b8f7"), (_I('<circle cx="12" cy="9" r="5.500"/><path d="M8.500 13.500L7 21l5-3 5 3-1.500-7.500"/>'), "#e9bd8c")]
    def _rs(k, n, l):
        m = _re.match(r"^(\d+(?:[.,]\d+)?)%$", n)
        ring = ""
        if m:
            p = float(m.group(1).replace(",", "."))
            ring = f'<svg class="rsring" viewBox="0 0 44 44"><circle cx="22" cy="22" r="18" class="rb"/><circle cx="22" cy="22" r="18" class="rf" stroke-dasharray="{p*1.131:.1f} 113.1" transform="rotate(-90 22 22)"/></svg>'
        ic, col = _RI[k % len(_RI)]
        return f'<div class="stat rsc" style="--rc:{col}"><span class="rsi">{ic}</span><div class="rsn"><b>{n}</b>{ring}</div><span class="rsl">{l}</span></div>'
    # the teacher figure follows the teacher list (it used to be typed by hand and fell out of date)
    _pct = f"{100 * high / len(TEACHERS):.1f}".replace(".", "." if lang == "en" else ",") + "%"
    _res = [(str(len(TEACHERS)), _re.sub(r"\d+[.,]\d+%", _pct, l)) if _re.fullmatch(r"\d+", n) and _re.search(r"\d+[.,]\d+%", l) and k == 4 else (n, l)
            for k, (n, l) in enumerate(t["results"])]
    stats = "".join(_rs(k, n, l) for k, (n, l) in enumerate(_res))
    # three headline numbers for the hero: graduates at university, ChSB quality, national certificates
    proof = "".join(f'<a class="hpf" href="achievements/"><b>{_res[k][0]}</b><span>{HPROOF[lang][j]}</span></a>' for j, k in enumerate((0, 1, 2)))
    _fk = ["pin", "focus", "meal", "clock", "cal"]
    facts = "".join(f"<li>{fi(_fk[n] if n < len(_fk) else 'cal')}<b>{k}</b><span>{v}</span></li>" for n, (k, v) in enumerate(t["facts"]))
    _SC = [(_I('<path d="M5 8h6M8 5v6M14 5.500l5 5M19 5.500l-5 5M5 18h6M14 18h5M16.500 15.500v5"/>'), "#2a7fd1", None), (_I('<path d="M4 5h16v11H9l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>'), "#7c3aed", "ielts/"),
           (_I('<circle cx="12" cy="12" r="1.800"/><ellipse cx="12" cy="12" rx="9" ry="3.800"/><ellipse cx="12" cy="12" rx="9" ry="3.800" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="3.800" transform="rotate(120 12 12)"/>'), "#0b7a8f", None),
           (_I('<path d="M12 21s-6-5.600-6-10.500a6 6 0 0 1 12 0C18 15.400 12 21 12 21z"/><circle cx="12" cy="10.500" r="2.200"/>'), "#d97706", "abroad/")]
    cards = "".join(
        f'<{"a href=%s" % chr(34) + _SC[k][2] + chr(34) if _SC[k][2] else "div"} class="card sjc" style="--mc:{_SC[k][1]}"><span class="sji">{_SC[k][0]}</span><h3>{h}</h3><p>{p}</p>'
        + (f'<span class="sjgo">→</span></a>' if _SC[k][2] else '</div>')
        for k, (h, p) in enumerate(t["cards"]))
    links = {"mygov": '<a href="https://my.gov.uz/oz/service/854" rel="noopener">my.gov.uz</a>',
             "ariza": '<a href="https://ariza.piima.uz" rel="noopener">ariza.piima.uz</a>'}
    steps = "".join(f"<li><div><h3>{h}</h3><p>{p.format(**links)}</p></div></li>" for h, p in t["steps"])
    docs = "".join(f"<li>{d}</li>" for d in t["docs"])
    news = "".join(f'<article class="card"><time datetime="{dt}">{d}</time><h3>{h}</h3><p>{p}</p></article>'
                   for dt, d, h, p in t["news"])
    gallery = GAL.teaser(lang, up, href(lang, "", lang, GAL.SUB))
    if PHOTOS:
        figs = "".join(f'<figure><img src="{up}photos/{f}" alt="{cap.get(lang, "")}" loading="lazy"><figcaption>{cap.get(lang, "")}</figcaption></figure>' for f, cap in PHOTOS)
        gallery = f'<section id="gallery" class="band"><div class="wrap"><h2>{t["gallery_h"]}</h2><div class="gal">{figs}</div></div></section>'
    faqs = EX.faq_html(t)
    c = t["contact_labels"]
    return f"""{SBD.js(lang, i, SB_URL, SB_KEY)}<section class="hero hero2" aria-labelledby="t">
  <div class="hpic"><img src="{up}photos/school.jpg" alt="{t['brand']}" width="1440" height="810" fetchpriority="high">{HWX.html(i, WTH.SUB)}{HPV.button(i)}</div>
  <div class="htxt">
    <p class="hkick">{HKICK[lang]}</p>
    <h1 id="t">{t['brand']}</h1>
    <p class="lead">{t['lead']}</p>
    <div class="hproof">{proof}</div>
    <div class="hbtns">
      <a class="hb1 t-adm" href="admission/">{NAV_ICON['admission'][0]}{t['btn_adm']}</a>
      <a class="hb1 alt t-tt" href="timetable/">{NAV_ICON['timetable'][0]}{TT_TXT['title'][i]}</a>
      <a class="hb2 t-ab" href="abroad/">{NAV_ICON['abroad'][0]}{AB.NAME[i]}</a>
      <a class="hb2 t-ct" href="contact/">{NAV_ICON['contact'][0]}{t['btn_contact']}</a>
    </div>
  </div>
</section>{HPV.dialog(i)}
{HPL.CSS}{RVW.CSS}{HPL.adm_steps(lang, i, "admission/")}
{HPL.who(lang, i, lambda k: up + k if k == "portal/" else k)}
{RSRC.section(i, WBS.SUB, WBS.COUNT)}
{NYR.band(lang, i)}{HBD.band(lang, i, up)}{SBD.today_band(lang, i, up, "")}
{HPL.happen(i, [ANN.home(LI[lang], lambda k: k), home_news(i, lang, up, t['nav'][3]), UPC.home_band(lang, CAL.SUB, "admission/")])}

<section id="results" class="band results">
  <div class="wrap">
    <h2>{t['results_h']}</h2>
    <div class="stats">{stats}</div>
    <p class="note">{t['results_note']}</p>
    {HPL.asof(i)}
    <p class="btns" style="margin-top:18px"><a class="btn p" href="achievements/">{ACH.NAME['achievements/'][i]} →</a><a class="btn s" href="graduates/">{GT['more'][i]} →</a></p>
  </div>
</section>

{HOF.section(i, (CST.SUB, CST.NAME[i]))}
{CWL.section(i, up, (SB_URL, SB_KEY))}

<section id="about" class="band hab">
  <div class="wrap two">
    <div>
      <span class="kick">{fi('cal')}{FOOT[lang][5]}</span>
      <h2>{t['nav'][0]}</h2>
      <p class="hlead">{t['about1']}</p>
      <div class="hnote"><span class="mi" style="--mc:#d97706">{FACT_ICON['meal'][0]}</span><p>{t['about2']}</p></div>
      <p><a class="btn s" href="about/">{AU.NAME[i]} →</a></p>
    </div>
    <ul class="facts tiles">{facts}</ul>
  </div>
  <div class="wrap hp-ab-sub" id="subjects">
    <h2>{t['nav'][1]}</h2>
    <p>{t['subj_p']}</p>
    <div class="grid">{cards}</div>
    <p class="btns sjall"><a class="btn p" href="curriculum/">{CUR.T['home_btn'][i]} →</a></p>
  </div>
</section>

{STD.home_widget(i, (SB_URL, SB_KEY), "study/")}

<section id="teachers" class="band alt tband">
  <div class="wrap tbwrap">
    <div>
      <h2>{t['teach_h']}</h2>
      <p>{t['teach_p'].format(n=len(TEACHERS)).split('. ')[0].rstrip('.')}.</p>
    </div>
    {teach_stats}
    <p><a class="btn p" href="teachers/">{TL['all_teachers'][i]} ({len(TEACHERS)}) →</a></p>
  </div>
</section>

{HPL.life(i, gallery, f'<div class="tvideo"><iframe src="https://www.youtube-nocookie.com/embed/{VIDEO_ID}" title="{VIDEO_TXT['h'][i]}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div><h3>{VIDEO_TXT['h'][i]}</h3><p>{VIDEO_TXT['p'][i]}</p>', HPL.mag(i, href(lang, "", lang, MAG.SUB), [f"{up}photos/jildirim/jildirim-{x[0]}.webp" for x in MAG.ISSUES]))}
{LIT.home(i, lambda k: href(lang, "", lang, k))}
<section id="faq" class="band alt">
  <div class="wrap" style="max-width:820px">
    <h2>{t['faq_h']}</h2>
    {faqs}
  </div>
</section>

{HPL.contact(i, t, PHONE, PHONE_TXT, TG, LAT, LNG, "contact/", CT_TX['more'][LI[lang]], {'kaa':'uz'}.get(t['html_lang'],t['html_lang']), RVW.home(i, (SB_URL, SB_KEY)))}"""

CT_DESC = ("Kegeyli rayonı qánigelestirilgen mektebi menen baylanıs: telefon, Telegram, e-mail, mánzil, karta hám xabar jiberiw forması.", "Contact Kegeyli District Specialized School: phone, Telegram, email, address, map and a message form.", "Kegeyli tumani ixtisoslashtirilgan maktabi bilan aloqa: telefon, Telegram, e-mail, manzil, xarita va xabar yuborish shakli.", "Связь с Кегейлийской районной специализированной школой: телефон, Telegram, e-mail, адрес, карта и форма сообщения.")
CT_TX = {
 "det": ("Baylanıs maǵlıwmatları", "Contact details", "Aloqa ma’lumotlari", "Контактные данные"),
 "quick": ("Tez baylanıs", "Quick contact", "Tezkor aloqa", "Быстрая связь"),
 "call": ("Qońıraw etiw", "Call us", "Qo‘ng‘iroq qilish", "Позвонить"),
 "tg": ("Telegram kanal", "Telegram channel", "Telegram kanal", "Telegram-канал"),
 "mail": ("Xat jazıw", "Send an email", "Xat yozish", "Написать письмо"),
 "dir": ("Jol kórsetiw", "Get directions", "Yo‘l ko‘rsatish", "Маршрут"),
 "who": ("Qaysı soraw menen kimge múráját etiw kerek", "Who to contact about what", "Qaysi savol bilan kimga murojaat qilish kerak", "К кому обращаться по какому вопросу"),
 "w": [
  ("admission/", "admission", ("Mektepke qabıl", "Admission to the school", "Maktabga qabul", "Поступление в школу"), ("Qabıl shártleri, sınaqlar hám hújjetler.", "Entry rules, tests and documents.", "Qabul shartlari, sinovlar va hujjatlar.", "Условия приёма, испытания и документы.")),
  ("absence/", "absence", ("Balańız sabaqqa kelmese", "Your child will be absent", "Farzandingiz darsga kelmasa", "Ребёнок не придёт на уроки"), ("Klass basshısına onlayn xabar beriń.", "Tell the class teacher online.", "Sinf rahbariga onlayn xabar bering.", "Сообщите классному руководителю онлайн.")),
  ((LP.who("director") or {"sub": "leadership/"})["sub"], "leadership", ("Direktor menen ushırasıw", "Meet the principal", "Direktor bilan uchrashuv", "Встреча с директором"), ("Ushırasıwǵa onlayn jazılıń.", "Book a meeting online.", "Uchrashuvga onlayn yoziling.", "Запишитесь на встречу онлайн.")),
  ("teachers/", "teachers", ("Muǵallim menen baylanıs", "Contact a teacher", "O‘qituvchi bilan bog‘lanish", "Связаться с учителем"), ("Profillerde Telegram baylanısı bar.", "Teacher profiles have a Telegram contact.", "Profillarda Telegram aloqasi bor.", "В профилях есть контакт в Telegram.")),
  ("counseling/", "abroad", ("Universitetke kiriw", "University admission", "Universitetga kirish", "Поступление в университет"), ("Mektep keńesshisinen másláhát.", "Advice from our school counselor.", "Maktab maslahatchisidan maslahat.", "Советы школьного консультанта.")),
  ("verify/", "results", ("Sertifikattı tekseriw", "Verify a certificate", "Sertifikatni tekshirish", "Проверить сертификат"), ("QR yamasa kod arqalı.", "By QR code or check code.", "QR yoki kod orqali.", "По QR-коду или коду проверки.")),
 ],
 "more": ("Barlıq baylanıs hám xabar jiberiw", "All contacts and message form", "Barcha kontaktlar va xabar yuborish", "Все контакты и форма сообщения"),
}

def contact_core(t, lang, pol):
    c = t["contact_labels"]
    return f"""  <div class="two">
    <div>
      <h2>{CT_TX["det"][LI[lang]]}</h2>
      <ul class="facts">
        <li>{fi('pin')}<b>{c[0]}</b><span>{t['addr_full']}</span></li>
        <li>{fi('phone')}<b>{c[1]}</b><span><a href="tel:{PHONE}">{PHONE_TXT}</a></span></li>
        <li>{fi('mail')}<b>{c[2]}</b><span><a href="mailto:{EMAIL}">{EMAIL}</a></span></li>
        <li>{fi('tg')}<b>{c[3]}</b><span><a href="{TG}" rel="noopener">@{INFO.TG_NAME}</a></span></li>
        <li>{fi('clock')}<b>{c[4]}</b><span>{t['hours']}</span></li>
        <li>{fi('map')}<b>{c[5]}</b><span><a href="{MAP}" rel="noopener">{t['map']}</a></span></li>
      </ul>
    </div>
    <form id="f" class="card" novalidate>
      <h3>{t['form'][0]}</h3>
      <label for="n">{t['form'][1]}</label><input id="n" name="n" autocomplete="name" required>
      <label for="ph">{t['form'][2]}</label><input id="ph" name="ph" type="tel" autocomplete="tel">
      <label for="m">{t['form'][3]}</label><textarea id="m" name="m" rows="4" required></textarea>
      <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
      <button type="submit">{t['form'][4]}</button>
      <p id="ok" role="status"></p>
      {PRIV.note(lang, pol)}
    </form>
  </div>
  <div class="map"><iframe title="{t['map_title']}" src="https://maps.google.com/maps?q={LAT},{LNG}&amp;z=17&amp;hl={ {'kaa':'uz'}.get(t['html_lang'],t['html_lang']) }&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
"""

def contact_page(t, lang, sub):
    i = LI[lang]
    h = lambda k: href(lang, sub, lang, k)
    q = [(f"tel:{PHONE}", "phone", CT_TX["call"][i], PHONE_TXT), (TG, "tg", CT_TX["tg"][i], "@" + INFO.TG_NAME),
         (f"mailto:{EMAIL}", "mail", CT_TX["mail"][i], EMAIL), (MAP, "map", CT_TX["dir"][i], t["map"])]
    quick = "".join(f'<a class="ctq" href="{u}" rel="noopener">{fi(k)}<b>{a}</b><small>{b}</small></a>' for u, k, a, b in q)
    who = "".join(f'<a class="ctw card" href="{h(u)}"><span class="mi" style="--mc:{NAV_ICON[ic][1]}">{NAV_ICON[ic][0]}</span><b>{a[i]}</b><small>{b[i]}</small></a>' for u, ic, a, b in CT_TX["w"])
    return (f'<h2 class="ct-h">{CT_TX["quick"][i]}</h2><div class="ctqs">{quick}</div>'
            f'<h2 class="ct-h">{CT_TX["who"][i]}</h2><div class="ctws">{who}</div>'
            f'<div class="ctbox">{contact_core(t, lang, h(POL.SUB) + "#privacy")}</div>')

def sitemap():
    rows = []
    for sub in [x for x in PAGES if x not in NOINDEX]:
        for l in (ORDER[:1] if sub in TGA.SUBS or sub in LIT.SAME else ORDER):
            alts = "" if sub in TGA.SUBS or sub in LIT.SAME else "".join(f'\n    <xhtml:link rel="alternate" hreflang="{a}" href="{DOMAIN + path(a) + sub}"/>' for a in ORDER)
            rows.append(f"  <url>\n    <loc>{DOMAIN + path(l) + sub}</loc>{alts}\n    <lastmod>{LASTMOD.get(path(l) + sub, _TODAY)}</lastmod>\n  </url>")
    rows += [f"  <url>\n    <loc>{DOMAIN + sub}</loc>\n    <lastmod>{LASTMOD.get(sub, _TODAY)}</lastmod>\n  </url>" for sub in TGA.PSUBS if TGA.indexable(TGA.PSUBS[sub])]
    rows += [f"  <url>\n    <loc>{DOMAIN + path(l) + sub}</loc>\n    <lastmod>{LASTMOD.get(sub, _TODAY)}</lastmod>\n  </url>" for sub in TGA.PSUBS if TGA.PSUBS[sub]["id"] in TGA.TR for l in ORDER if path(l)]
    rows.append(f"  <url>\n    <loc>{DOMAIN}school-profile/</loc>\n    <lastmod>{_dt.date.today().isoformat()}</lastmod>\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")

# Real "last modified" dates for the sitemap: a page's date changes only when its main content changes.
# (Before, every page said "changed today" after every nightly build, so Google learned to ignore the dates.)
# Content fingerprints are kept in og/, which the build workflow carries over from the previous build.
_TODAY = _dt.date.today().isoformat()
_LM_FILE = os.path.join(ROOT, "og", "lastmod.json")
try:
    _LM = json.load(open(_LM_FILE, encoding="utf-8"))
except (OSError, ValueError):
    _LM = {}
LASTMOD = {}
for l in ORDER:
    for sub in PAGES:
        out = os.path.join(ROOT, path(l), sub, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        _h = INFO.fit(page(l, sub), sub)
        open(out, "w", encoding="utf-8").write(_h)
        _m = _re.search(r"<main\b[^>]*>(.*?)</main>", _h, _re.S)
        _fp = _hl.md5((_m.group(1) if _m else _h).encode("utf-8")).hexdigest()[:12]
        _k = path(l) + sub
        if _LM.get(_k, [None])[0] != _fp:
            _LM[_k] = [_fp, _TODAY]
        LASTMOD[_k] = _LM[_k][1]
os.makedirs(os.path.join(ROOT, os.path.dirname(TGA.INDEX)), exist_ok=True)  # data for the archive search page
open(os.path.join(ROOT, TGA.SUB, "feed.xml"), "w", encoding="utf-8").write(TGA.feed())          # Atom feed, newest 50 posts
open(os.path.join(ROOT, "news-sitemap.xml"), "w", encoding="utf-8").write(TGA.news_sitemap())   # Google News: last 2 days
open(os.path.join(ROOT, TGA.INDEX), "w", encoding="utf-8").write(TGA.index_json())
_TGL = ("kaa", "en", "uz", "ru")
_TGUI = {"flags": [FLAGS[l] for l in _TGL], "lname": [T[l]["lang_name"] for l in _TGL], "lcode": [T[l]["lang_code"] for l in _TGL],
         "llabel": [T[l]["lang_label"] for l in _TGL], "theme": [THEMETXT[l] for l in _TGL], "skip": [SKIPTXT[l] for l in _TGL],
         "home": TL["home"], "news": NW.NAME, "contact": [T[l]["nav"][5] for l in _TGL]}
for sub in TGA.PSUBS:  # one small page per Telegram post, in 4 languages
    for _i, l in enumerate(_TGL):
        out = os.path.join(ROOT, path(l), sub, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(TGA.light_page(sub, CSS_FILE, NW.fmt, NW._LBJS, _i, lambda k, j: href(l, sub, _TGL[j], k), _TGUI))
        LASTMOD[path(l) + sub] = TGA.PSUBS[sub]["date"]
for _k, _pg in TGA._TGF.SAME_AS_NEWS.items():
    assert _pg in NW.PSUBS, f"tgfeatured.SAME_AS_NEWS {_k}: no News page {_pg}"
for sub in TGA.REDIRECTS:  # merged duplicate posts: their old addresses forward to the kept post
    for l in _TGL:
        out = os.path.join(ROOT, path(l), sub, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(TGA.redirect_page(sub, path(l)))
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sitemap())
os.makedirs(os.path.dirname(_LM_FILE), exist_ok=True)
json.dump({k: v for k, v in _LM.items() if k in LASTMOD}, open(_LM_FILE, "w", encoding="utf-8"), separators=(",", ":"))
NW.write_feeds(ROOT)   # RSS feeds for the News page in 4 languages
open(os.path.join(ROOT, CAL.ICS), "w", encoding="utf-8", newline="").write(CAL.ics())
import school_profile as SP
SP.build(ROOT, DOMAIN)
for l in ORDER:
    man = {"name": T[l]["brand"], "short_name": "Kegeyli QM", "lang": T[l]["html_lang"], "start_url": "timetable/", "scope": "/",
           "display": "standalone", "background_color": "#ffffff", "theme_color": "#0b5f78",
           "icons": [{"src": "/logo.png", "sizes": "192x192", "type": "image/png"}, {"src": "/logo-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"}, {"src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    open(os.path.join(ROOT, path(l), "manifest.webmanifest"), "w", encoding="utf-8").write(json.dumps(man, ensure_ascii=False, indent=1))
    os.makedirs(os.path.join(ROOT, path(l), ABS.SUB), exist_ok=True)   # the parents' absence form is its own installable app
    open(os.path.join(ROOT, path(l), ABS.SUB, "app.webmanifest"), "w", encoding="utf-8").write(
        json.dumps(ABS.manifest(ORDER.index(l), T[l]["html_lang"], "/" + path(l)), ensure_ascii=False, indent=1))
json.dump(TT, open(os.path.join(ROOT, "timetable.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(CHG.upcoming(), open(os.path.join(ROOT, "changes.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for _f in os.listdir(ROOT):
    if _re.fullmatch(r"style\.[0-9a-f]{10}\.css", _f) and _f != CSS_FILE:
        os.remove(os.path.join(ROOT, _f))
open(os.path.join(ROOT, CSS_FILE), "w", encoding="utf-8").write(STYLE_MIN)
open(os.path.join(ROOT, "sw.js"), "w", encoding="utf-8").write(open(os.path.join(SRC, "sw.js"), encoding="utf-8").read())
# Old addresses of merged profiles: small redirect pages (links already shared keep working)
for _lang in ORDER:
    for _old, _new in {**LP.REDIRECTS, **STF.redirects(), "sprint/": SPR.SUB, JET.OLD_SUB: JET.SUB}.items():
        _d = os.path.join(ROOT, path(_lang), _old); os.makedirs(_d, exist_ok=True)
        _to = href(_lang, _old, _lang, _new)
        open(os.path.join(_d, "index.html"), "w", encoding="utf-8").write(
            f'<!DOCTYPE html><html lang="{_lang}"><head><meta charset="utf-8"><title>…</title>'
            f'<link rel="canonical" href="https://kegeyliqm.uz/{path(_lang)}{_new}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0;url={_to}"></head><body><p><a href="{_to}">→ {_new}</a></p>'
            f'<script>location.replace({_to!r})</script></body></html>')
CD.build(ROOT)   # certificate desk (private tool, not in the sitemap)
ABD.build(ROOT)  # absence requests: staff page (private, not in the sitemap)
import portal_data as _PD
STF.save(ROOT)   # portal/data/site-staff.json: spare copy of the teachers and staff; the portal page looks there whether a change is online
TCL.save(ROOT)   # portal/data/site-time.json: spare copy of the timetable and the calendar; the portal page looks there whether a change is online
INFO.save(ROOT)   # portal/data/site-info.json: spare copy of the contact details and admission dates; the portal page looks there whether a change is online
INFO.papers(ROOT)   # letterheads of the portal's papers (published copy only)
NW._NLV.save(ROOT)   # portal/data/site-news.json: spare copy of the news and announcements written in the portal
NW._BDP.write_panel(NW.NEWS, NW.psub)   # control panel tab "Automatic posts": people, previews, posts made
import olymplive as _OLV
_OLV.write_copy(ROOT)   # olympiad results: the copy a later build uses when the portal can't be reached
# Short address for teachers: kegeyliqm.uz/journal -> the phone journal (portal/ejournal.html). Not in any menu, not for search engines.
os.makedirs(os.path.join(ROOT, "journal"), exist_ok=True)
with open(os.path.join(ROOT, "journal", "index.html"), "w", encoding="utf-8") as _jf:
    _jf.write('<!DOCTYPE html><html lang="kaa"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
              '<title>Telefon jurnalı · Kegeyli QM</title><meta name="robots" content="noindex, nofollow">'
              '<meta http-equiv="refresh" content="0;url=/portal/ejournal.html"></head>'
              '<body><p><a href="/portal/ejournal.html">→ Telefon jurnalı</a></p></body></html>')
# Short address for the national programme's students: kegeyliqm.uz/dastur -> portal/dastur.html (sql/198). Not in any menu, not for search engines.
os.makedirs(os.path.join(ROOT, "dastur"), exist_ok=True)
with open(os.path.join(ROOT, "dastur", "index.html"), "w", encoding="utf-8") as _df:
    _df.write('<!DOCTYPE html><html lang="kaa"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
              '<title>Dástúr</title><meta name="robots" content="noindex, nofollow">'
              '<meta http-equiv="refresh" content="0;url=/portal/dastur.html"></head>'
              '<body><p><a href="/portal/dastur.html">→ Dástúr</a></p></body></html>')
_PD.build_teachers(ROOT, TT, TP_M, TT_SUBJ, BELLS)  # portal/data/teachers.json for portal teacher profiles
_PD.build_timetable(ROOT, TT, TP_M, TT_SUBJ, BELLS)  # portal/data/timetable.json for the dashboard card "Today's lessons"
import profilebase as _PFB
_PFB.write(ROOT)  # portal/data/profile-base.json for the School profile generator (portal/schoolprofile.html)
CMX.write_portal(ROOT)  # portal/data/cert-teachers.json for the portal page certs.html
_PD.build(ROOT)  # portal/data/students.json: public test results, achievements and photos for portal student profiles
os.makedirs(os.path.join(ROOT, "absence"), exist_ok=True)   # class lists for the Telegram bot (same names as on /absence/)
SBD.write_map(ROOT, KG)   # /bd-students.json: class|name -> student page + photo, for the students' birthday cards
with open(os.path.join(ROOT, "absence", "roster.json"), "w", encoding="utf-8") as _f:
    json.dump({c: [r["n"] for r in KG.roster(c)] for c in KG.CLASSES}, _f, ensure_ascii=False, separators=(",", ":"))
import slim as _slim
_n, _b, _a, _js, _ic = _slim.run(ROOT)
import homecss as _HC   # after slim.py: it reads the finished home pages and their shared scripts
_hcf, _hcn = _HC.run(ROOT, STYLE_MIN, CSS_FILE, [os.path.join(ROOT, path(l), "index.html") for l in ORDER])
print(f"home page stylesheet: {_hcf} {_hcn // 1024} KB instead of {len(STYLE_MIN.encode()) // 1024} KB")
for _k, _l in enumerate(WN.LANGS):
    _fp = os.path.join(ROOT, WN.LP[_k] + WN.SUB, "feed.xml")
    os.makedirs(os.path.dirname(_fp), exist_ok=True)
    open(_fp, "w", encoding="utf-8").write(WN.feed(_k))
import notfound as _NF   # "page not found" screen; written after slim.py, because its addresses must start with "/"
open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(_NF.page(
    [(k, tuple(n(i) for i in range(4))) for k, n in (("timetable/", lambda i: TT_TXT["title"][i]), ("news/", lambda i: T[ORDER[i]]["nav"][3]),
                                                     ("admission/", lambda i: T[ORDER[i]]["nav"][2]), ("contact/", lambda i: T[ORDER[i]]["nav"][5]))],
    PHONE, PHONE_TXT, EMAIL, TG))
print("share cards: removed", OGC.cleanup(), "unused,", len(OGC.USED), "in use")
_si = SRCH.build_index(ROOT)
print("search index:", ", ".join(f"{k} {v[0]} pages {v[1]} KB" for k, v in _si.items()))
print("built:", ", ".join(ORDER), "x", len(PAGES), "pages;", f"html {_b // 1024} KB -> {_a // 1024} KB, {_js} shared scripts, {_ic} icons")
