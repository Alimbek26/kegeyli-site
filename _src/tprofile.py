# Individual teacher profile pages: teachers/<slug>/ (4 languages). Built from teachers.py, profiles.py, heads.py and timetable.json.
import html as _html, json, os, re
from teachers import TEACHERS, SUBJECTS, CATS, latin, latin_raw, shown
from profiles import PROFILES, UNI, DEG, SPEC
import heads as HD
import stafflive as _STF

LANGS = ["kaa", "en", "uz", "ru"]
def slug(n):
    if n in _STF.SLUG:   # the address stays when the name is corrected
        return _STF.SLUG[n]
    return re.sub(r"[^a-z0-9]+", "-", latin_raw(n).lower().replace("ǵ", "g")).strip("-")
SUB = {f"teachers/{slug(t[0])}/": j for j, t in enumerate(TEACHERS)}
_PH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "photos")
def small(cy, up, alt, ini=""):
    """Round avatar: small face photo if there is one, otherwise the initials."""
    s = slug(cy)
    if os.path.exists(os.path.join(_PH, "teachers", s + "-s.jpg")):
        return f'<img src="{up}photos/teachers/{s}-s.jpg" alt="" width="160" height="160" loading="lazy" decoding="async">'
    return ini
def portrait(folder, s, up, alt, cap, src=None):
    """Profile hero photo: 3:4 portrait card that opens larger, or None. `src` = full URL of a photo kept elsewhere (Cloudflare)."""
    if not src:
        if not os.path.exists(os.path.join(_PH, folder, s + "-p.jpg")):
            return None
        src = f"{up}photos/{folder}/{s}-p.jpg"
    return (f'<button type="button" class="tpport" data-lb="{src}" data-cap="{cap}" aria-label="{alt}">'
            f'<img src="{src}" alt="{alt}" width="720" height="960" fetchpriority="high" decoding="async"><span class="tpzoom" aria-hidden="true">'
            '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg></span></button>')
LB_JS = ("<dialog class=\"tplb\" id=\"tplb\"><button type=\"button\" class=\"tplbx\" aria-label=\"×\">×</button><img alt=\"\"><p></p></dialog>"
         "<script>(function(){var d=document.getElementById('tplb');if(!d||!d.showModal)return;var im=d.querySelector('img'),p=d.querySelector('p');"
         "document.querySelectorAll('[data-lb]').forEach(function(b){b.addEventListener('click',function(){im.src=b.dataset.lb;im.alt=b.getAttribute('aria-label');p.textContent=b.dataset.cap;d.showModal()})});"
         "d.addEventListener('click',function(e){if(e.target===d||e.target.closest('.tplbx'))d.close()})})();</script>")
def sub_of(j):
    return f"teachers/{slug(TEACHERS[j][0])}/"
def name(j, lang):
    return shown(TEACHERS[j][0], lang)

# timetable "Surname I" -> teacher index
def _norm(s):
    s = s.lower()
    for a, b in [("ǵ", "g"), ("q", "k"), ("w", "u"), ("v", "u"), ("ı", "i"), ("á", "a"), ("ó", "o"), ("ú", "u"), ("ń", "n"), ("x", "h"), ("sh", "s")]:
        s = s.replace(a, b)
    return s
# Teachers whose weekly lesson count must not be shown (latin name prefix)
HIDE_LPW = ["Shukirillaev"]
def hide_lpw(j):
    return any(latin_raw(TEACHERS[j][0]).startswith(x) for x in HIDE_LPW)
MANUAL = {"Daurxanov J": "Davirxanov"}
def tt_index(tt):
    names = {x[1] for cl in tt["classes"].values() for day in cl.values() for p in day.values() for x in p if x[1]}
    M = {}
    for t in names:
        if t in MANUAL:
            c = [j for j, x in enumerate(TEACHERS) if latin_raw(x[0]).startswith(MANUAL[t])]
        else:
            sur, ini = t.split()[0], t.split()[1]
            c = [j for j, x in enumerate(TEACHERS) if _norm(latin_raw(x[0]).split()[0])[:5] == _norm(sur)[:5] and _norm(latin_raw(x[0]).split()[1])[:1] == _norm(ini)[:1]]
            if len(c) != 1:
                c = [j for j, x in enumerate(TEACHERS) if _norm(latin_raw(x[0]).split()[0])[:4] == _norm(sur)[:4]]
        if len(c) == 1:
            M[t] = c[0]
    return M

X = {
 "ct_h": ("Baylanıs", "Contact", "Bog‘lanish", "Контакты"),
 "ct_phone": ("Telefon", "Phone", "Telefon", "Телефон"),
 "ct_mail": ("Elektron pochta", "Email", "Elektron pochta", "Электронная почта"),
 "ct_call": ("Qońıraw", "Call", "Qo‘ng‘iroq", "Позвонить"),
 "ct_write": ("Jazıw", "Write", "Yozish", "Написать"),
 "ct_open": ("Ashıw", "Open", "Ochish", "Открыть"),
 "ct_copy": ("Kóshiriw", "Copy", "Nusxalash", "Копировать"),
 "ct_copied": ("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "ct_save": ("Kontaktqa saqlaw", "Save contact", "Kontaktga saqlash", "Сохранить контакт"),
 "ct_school": ("Mektep arqalı", "Through the school", "Maktab orqali", "Через школу"),
 "ct_school_p": ("Muǵallim menen mektep arqalı baylanısıń.", "Reach this teacher through the school.", "O‘qituvchi bilan maktab orqali bog‘laning.", "Свяжитесь с учителем через школу."),
 "mem_h": ("Telefon hám Telegram tek portal paydalanıwshılarına kórinedi", "Phone and Telegram are visible to portal members only", "Telefon va Telegram faqat portal foydalanuvchilariga ko‘rinadi", "Телефон и Telegram видны только участникам портала"),
 "mem_p": ("Mektep oqıwshıları hám xızmetkerleri portalǵa kirip, muǵallimniń tolıq baylanıs maǵlıwmatların kóre aladı.", "Students and staff of the school can log in to the portal to see the teacher's full contact details.", "Maktab o‘quvchilari va xodimlari portalga kirib, o‘qituvchining to‘liq kontaktlarini ko‘rishi mumkin.", "Ученики и сотрудники школы могут войти в портал и увидеть полные контакты учителя."),
 "mem_login": ("Portalǵa kiriw", "Log in to the portal", "Portalga kirish", "Войти в портал"),
 "mem_wait": ("Akkauntıńız ele tastıyıqlanbaǵan. Tastıyıqlanǵannan keyin baylanıs maǵlıwmatları kórinedi.", "Your account is not approved yet. Contacts appear once it is approved.", "Akkauntingiz hali tasdiqlanmagan. Tasdiqlangach kontaktlar ko‘rinadi.", "Ваш аккаунт ещё не подтверждён. Контакты появятся после подтверждения."),
 "mem_badge": ("Tek portal paydalanıwshıları ushın", "Visible to portal members only", "Faqat portal a’zolari uchun", "Только для участников портала"),
 "mem_none": ("Bul muǵallimniń baylanıs maǵlıwmatı kirgizilmegen.", "No contact details have been added for this teacher.", "Bu o‘qituvchining kontaktlari kiritilmagan.", "Контакты этого учителя не добавлены."),
 "ct_hours": ("Mektep jumıs waqtı: dúyshembi–shembi, 08:30–17:00", "School hours: Monday–Saturday, 08:30–17:00", "Maktab ish vaqti: dushanba–shanba, 08:30–17:00", "Часы работы школы: понедельник–суббота, 08:30–17:00"),
 "nav_sem": ("Seminarlar", "Seminars", "Seminarlar", "Семинары"),
 "nav_coll": ("Kásiplesleri", "Colleagues", "Hamkasblari", "Коллеги"),
 "nav_prof": ("Profil", "Profile", "Profil", "Профиль"),
 "nav_cls": ("Klassları", "Classes", "Sinflari", "Классы"),
 "nav_sched": ("Keste", "Schedule", "Jadval", "Расписание"),
 "nav_clubs": ("Klubları", "Clubs", "To‘garaklari", "Клубы"),
 "back": ("Barlıq muǵallimler", "All teachers", "Barcha o‘qituvchilar", "Все учителя"),
 "teacher": ("{s} muǵallimi", "{s} teacher", "{s} o‘qituvchisi", "Учитель: {s}"),
 "lead": ("{c} klass basshısı", "Class teacher of {c}", "{c} sinf rahbari", "Классный руководитель {c}"),
 "lpw": ("sabaq háptesine", "lessons a week", "ta dars haftasiga", "уроков в неделю"),
 "ncls": ("klassta sabaq beredi", "classes taught", "ta sinfda dars beradi", "классов"),
 "nach": ("jetiskenlik", "achievements", "ta yutuq", "достижений"),
 "grad": ("pitkergen jılı", "graduated", "bitirgan yili", "год окончания"),
 "edu_h": ("Bilimi", "Education", "Ma’lumoti", "Образование"),
 "about_h": ("Qánigelik", "Professional profile", "Mutaxassislik", "Профессиональный профиль"),
 "spec": ("Qánigeligi", "Specialization", "Mutaxassisligi", "Специальность"),
 "cat": ("Kategoriyası", "Category", "Toifasi", "Категория"),
 "train": ("Sońǵı malaka asırıw", "Latest professional development", "So‘nggi malaka oshirish", "Последнее повышение квалификации"),
 "t_since": ("Muǵallimlik etip kiyatır", "Teaching since", "O‘qituvchilik qilmoqda", "Преподаёт с"),
 "exp_n": ("jıl muǵallimlik tájiriybesi", "years of teaching", "yil o‘qituvchilik tajribasi", "лет педагогического стажа"),
 "exp_1": ("jıl — birinshi oqıw jılı", "year — first year of teaching", "yil — birinchi o‘quv yili", "год — первый год работы"),
 "exp_chip": ("{n} jıllıq tájiriybe", "{n} years’ experience", "{n} yillik tajriba", "Стаж {n} лет"),
 "exp_new": ("Jas qánige", "New teacher", "Yosh mutaxassis", "Молодой специалист"),
 "prevwork": ("Aldınǵı jumıs ornı", "Previous workplace", "Avvalgi ish joyi", "Прежнее место работы"),
 "prev": ("Mekteptegi aldınǵı lawazımı", "Earlier role at the school", "Maktabdagi avvalgi lavozimi", "Прежняя должность в школе"),
 "since": ("Mektepte", "At the school since", "Maktabda", "В школе с"),
 "pos": ("Lawazımı", "Position", "Lavozimi", "Должность"),
 "ach_h": ("Jetiskenlikleri", "Achievements", "Yutuqlari", "Достижения"),
 "cls_h": ("Bul jılı sabaq beretuǵın klassları", "Classes this year", "Bu yil dars beradigan sinflari", "Классы в этом году"),
 "cls_n": ("{n} sabaq/hápte", "{n} lessons/week", "{n} dars/hafta", "{n} ур./нед."),
 "sched_h": ("Háptelik keste", "Weekly schedule", "Haftalik jadval", "Расписание на неделю"),
 "days": (("Dú", "Si", "Sá", "Pi", "Ju"), ("Mon", "Tue", "Wed", "Thu", "Fri"), ("Du", "Se", "Ch", "Pa", "Ju"), ("Пн", "Вт", "Ср", "Чт", "Пт")),
 "les": ("Sabaq", "Lesson", "Dars", "Урок"),
 "tt": ("Tolıq sabaq kestesi", "Full timetable", "To‘liq dars jadvali", "Полное расписание"),
 "call": ("Qońıraw etiw", "Call", "Qo‘ng‘iroq qilish", "Позвонить"),
 "tgmsg": ("Telegramda jazıw", "Message on Telegram", "Telegramda yozish", "Написать в Telegram"),
 "share": ("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copied": ("Silteme kóshirildi", "Link copied", "Havola nusxalandi", "Ссылка скопирована"),
 "coll_h": ("Kásiplesleri", "Colleagues in {s}", "Hamkasblari", "Коллеги"),
 "none_tt": ("Bul muǵallim ushın keste joq.", "No timetable entries for this teacher.", "Bu o‘qituvchi uchun jadval yo‘q.", "Для этого учителя нет расписания."),
 "desc": ("{n} — Kegeyli rayonı qánigelestirilgen mektebiniń {s} muǵallimi: bilimi, jetiskenlikleri hám sabaq kestesi.",
          "{n}, {s} teacher at Kegeyli District Specialized School: education, achievements and weekly schedule.",
          "{n} — Kegeyli tumani ixtisoslashtirilgan maktabining {s} o‘qituvchisi: ma’lumoti, yutuqlari va dars jadvali.",
          "{n} — учитель ({s}) Кегейлийской районной специализированной школы: образование, достижения и расписание."),
}
CATCOL = {"high": "#0b5f78", "first": "#2a8a9e", "second": "#a3202c", "spec": "#7a6a4f", None: "#5b6472"}

def _svg(p, s=22, w=2):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
I_CAP = '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5M22 9v6"/>'
I_STAR = '<path d="M12 3l2.700 5.600 6.100.9-4.400 4.300 1 6.100L12 17l-5.400 2.900 1-6.100L3.200 9.500l6.100-.9z"/>'
I_CERT = '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M7 9h10M7 12h6"/><circle cx="16" cy="17" r="3"/>'
I_MEDAL = '<circle cx="12" cy="15" r="6"/><path d="M8.500 10.200L5 3h4l3 6 3-6h4l-3.500 7.200"/>'
I_BOOK = '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M9 7h6"/>'
I_CLK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
I_USR = '<circle cx="9" cy="8" r="3"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500"/><path d="M16 6a3 3 0 0 1 0 5.500M18 14.500c1.700.8 2.700 2.500 3 5"/>'
I_PHONE = '<path d="M6 3h3l2 5-2 1.5a11 11 0 0 0 6 6l1.5-2 5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z"/>'
I_MAIL = '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'
I_SAVE = '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.600 3.200-5.800 6.500-5.800 1.400 0 2.700.4 3.700 1.100M18 13v7M14.500 16.500h7"/>'
I_COPY = '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>'
I_GRID = '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18M8 2v4M16 2v4M8 13h2M14 13h2M8 17h2"/>'
I_TEAM = '<circle cx="8" cy="9" r="3"/><circle cx="16" cy="9" r="3"/><path d="M2 20c.5-3 3-5 6-5s5.500 2 6 5M14 15.300c.6-.2 1.300-.3 2-.3 3 0 5.500 2 6 5"/>'
I_CAKE = '<path d="M4 21h16M5 21v-7a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v7"/><path d="M5 16c1.300 1 2.700 1 4 0s2.700-1 4 0 2.700 1 4 0 1.700-.7 2-.7"/><path d="M12 12V8M12 5.500c.8-.6 1-1.700 0-2.500-1 .8-.8 1.900 0 2.500z"/>'
I_SHARE = '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.600 13.500l6.800 4M15.400 6.500l-6.800 4"/>'
I_TG = '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/>'
I_UP = '<path d="M4 15l4-4 4 3 7-7"/><path d="M15 7h4v4"/>'

def _ach_icon(a):
    s = a.lower()
    if any(k in s for k in ("sat", "ielts", "sertif", "certif", "cefr", "toefl")):
        return I_CERT, "#7c3aed"
    if any(k in s for k in ("olimp", "olymp", "medal", "orın", "place", "o‘rin", "место", "jeńimpaz", "winner", "g‘olib", "побед")):
        return I_MEDAL, "#d4a017"
    if any(k in s for k in ("malaka", "training", "kurs", "course", "kurs", "трен")):
        return I_UP, "#0b7a8f"
    return I_STAR, "#d6452f"

def schedule(j, tt, M):
    """returns {(day, period): [(class, subj_sheet_name)]}"""
    K = ["mon", "tue", "wed", "thu", "fri"]; out = {}
    for c, cl in tt["classes"].items():
        for d, k in enumerate(K):
            for p, xs in (cl.get(k) or {}).items():
                for s, t in xs:
                    if t and M.get(t) == j:
                        out.setdefault((d, int(p)), []).append((c, s))
    return out

def _expchip(cy, i):
    import experience as _E, datetime as _d
    ex = _E.EXP.get(cy)
    if not ex:
        return ""
    yrs = _d.date.today().year - ex[0]
    if i == 3:
        w = "год" if yrs % 10 == 1 and yrs % 100 != 11 else "года" if 2 <= yrs % 10 <= 4 and not 12 <= yrs % 100 <= 14 else "лет"
        txt = f"Стаж {yrs} {w}" if yrs >= 2 else X["exp_new"][i]
    else:
        txt = X["exp_chip"][i].format(n=yrs) if yrs >= 2 else X["exp_new"][i]
    return f'<span class="tpchip">{_svg(I_CAP, 16)} {txt}</span>'

I_LI = '<path fill="currentColor" stroke="none" d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56zM22.23 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/>'
LI_T = {"view": ("Profildi kóriw", "View profile", "Profilni ko‘rish", "Открыть профиль"), "conn": ("Baylanısqa qosılıw", "Connect", "Bog‘lanish", "Связаться")}
def contact_block(i, up, ph, tg, em, fam_giv, title_en, sub, vslug, ctx, note=None, li=None, mem=None):
    """Quick-action buttons for the hero + the contact card (shared by teacher and leadership profiles)."""
    esc = _html.escape; ROOT = ctx["ROOT"]
    nice = f"{ph[:4]} {ph[4:6]} {ph[6:9]} {ph[9:11]} {ph[11:]}" if ph else ""
    vcf = ""
    if (ph or em) and not mem:
        fam, giv = fam_giv
        card = ["BEGIN:VCARD", "VERSION:3.0", f"N:{fam};{giv};;;", f"FN:{giv} {fam}", "ORG:Kegeyli District Specialized School",
                f"TITLE:{title_en}"] + ([f"TEL;TYPE=CELL:{ph}"] if ph else []) + ([f"EMAIL:{em}"] if em else []) + \
               [f"URL:https://kegeyliqm.uz/{sub}"] + ([f"X-SOCIALPROFILE;TYPE=linkedin:{li}"] if li else []) + ["END:VCARD"]
        os.makedirs(os.path.join(ROOT, "files", "vcf"), exist_ok=True)
        with open(os.path.join(ROOT, "files", "vcf", vslug + ".vcf"), "w", encoding="utf-8", newline="") as _f:
            _f.write("\r\n".join(card) + "\r\n")
        vcf = f"{up}files/vcf/{vslug}.vcf"
    tgnum = bool(tg) and tg.startswith("+")
    tgv = (f"{tg[:4]} {tg[4:6]} {tg[6:9]} {tg[9:11]} {tg[11:]}" if len(tg) == 13 else tg) if tgnum else ("@" + tg if tg else "")
    q = ""
    if ph:
        q += f'<a class="tpq call" href="tel:{ph}">{_svg(I_PHONE, 18)}<span>{X["ct_call"][i]}</span></a>'
    if tg:
        q += f'<a class="tpq tg" href="https://t.me/{tg}" rel="noopener" target="_blank">{_svg(I_TG, 18)}<span>Telegram</span></a>'
    if em:
        q += f'<a class="tpq mail" href="mailto:{em}">{_svg(I_MAIL, 18)}<span>{"Gmail" if em.endswith("@gmail.com") else "Email"}</span></a>'
    if li:
        q += f'<a class="tpq li" href="{li}" rel="noopener me" target="_blank">{_svg(I_LI, 18)}<span>LinkedIn</span></a>'
    q += f'<button type="button" class="tpq" id="tpsh">{_svg(I_SHARE, 18)}<span>{X["share"][i]}</span></button><span id="tpok" role="status"></span>'
    def row(cls, icon, label, value, acts):
        return (f'<li class="{cls}"><span class="tpci">{_svg(icon, 20)}</span><div class="tpcv"><small>{label}</small><b>{value}</b></div>'
                f'<div class="tpca">{acts}</div></li>')
    cp = lambda v: f'<button type="button" class="tpcb" data-copy="{esc(v)}" aria-label="{X["ct_copy"][i]}">{_svg(I_COPY, 16)}</button>'
    rows = ""
    if ph:
        rows += row("call", I_PHONE, X["ct_phone"][i], nice, f'<a class="tpcb go" href="tel:{ph}">{X["ct_call"][i]}</a>' + cp(ph))
    if tg:
        rows += row("tg", I_TG, "Telegram", esc(tgv), f'<a class="tpcb go" href="https://t.me/{tg}" rel="noopener" target="_blank">{X["ct_open"][i]}</a>' + cp(tg if tgnum else "@" + tg))
    if em:
        rows += row("mail", I_MAIL, "Gmail" if em.endswith("@gmail.com") else X["ct_mail"][i], f'<span class="tpem">{esc(em)}</span>',
                    f'<a class="tpcb go" href="mailto:{em}">{X["ct_write"][i]}</a>' + cp(em))
    if li:
        lh = li.rstrip("/").split("/in/")[-1]
        rows += row("li", I_LI, "LinkedIn", f'<span class="tpem">in/{esc(lh)}</span>',
                 f'<a class="tpcb go" href="{li}" rel="noopener me" target="_blank">{LI_T["view"][i]}</a>' + cp(li))
    sch = ctx.get("PHONE")
    if not ph and sch:
        rows += row("school", I_PHONE, X["ct_school"][i], ctx["PHONE_TXT"], f'<a class="tpcb go" href="tel:{sch}">{X["ct_call"][i]}</a>')
    if not tg and ctx.get("TG"):
        rows += row("tg school", I_TG, X["ct_school"][i], "Telegram", f'<a class="tpcb go" href="{ctx["TG"]}" rel="noopener" target="_blank">{X["ct_open"][i]}</a>')
    card = (f'<div class="card tpct" id="tp-contact"><h3>{_svg(I_PHONE, 20)} {X["ct_h"][i]}</h3>'
            + ("" if (ph or tg or em or li or mem) else f'<p class="note">{X["ct_school_p"][i]}</p>') + (note or "")
            + (mem_panel(i, up, mem, fam_giv, title_en, sub) if mem else "")
            + f'<ul>{rows}</ul>' + (f'<a class="tpsave" href="{vcf}" download="{vslug}.vcf">{_svg(I_SAVE, 18)} {X["ct_save"][i]}</a>' if vcf else "")
            + f'<p class="tphours">{_svg(I_CLK, 16)} {X["ct_hours"][i]}</p></div>')
    return f'<div class="tpqs">{q}</div>', card

# ---------- Teachers' phone + Telegram: only for logged-in portal members ----------
# The numbers are NOT in the website files. They live in Supabase (table teacher_contacts), readable only by
# approved portal accounts (student / teacher / admin). The page asks for them with the visitor's own portal login.
_SB_URL = "https://giktgjvhfsijthmogjna.supabase.co"
_SB_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"   # publishable key, safe in pages (see portal/config.js)
I_LOCK = '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>'
MEM_FETCH = ("<script>window.KQM_CONTACTS=window.KQM_CONTACTS||function(cb){var U='" + _SB_URL + "',A='" + _SB_KEY + "',K='sb-giktgjvhfsijthmogjna-auth-token',s=null;"
    "try{s=JSON.parse(localStorage.getItem(K)||'null')}catch(e){}if(!s||!s.access_token||!s.refresh_token){cb('out');return}"
    "function refresh(){return fetch(U+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{apikey:A,'Content-Type':'application/json'},body:JSON.stringify({refresh_token:s.refresh_token})})"
    ".then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(n){if(!n.expires_at)n.expires_at=Math.floor(Date.now()/1e3)+(n.expires_in||3600);try{localStorage.setItem(K,JSON.stringify(n))}catch(e){}return n.access_token})}"
    "var t=(s.expires_at&&s.expires_at*1e3<Date.now()+6e4)?refresh():Promise.resolve(s.access_token);"
    "t.then(function(tok){return fetch(U+'/rest/v1/teacher_contacts?select=slug,phone,tg',{headers:{apikey:A,Authorization:'Bearer '+tok}})})"
    ".then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(rows){cb(rows.length?'ok':'wait',rows)}).catch(function(){cb('out')})};"
    "window.KQM_FMT=function(p){return p&&p.length===13?p.slice(0,4)+' '+p.slice(4,6)+' '+p.slice(6,9)+' '+p.slice(9,11)+' '+p.slice(11):p||''};</script>")


def mem_panel(i, up, slug_, fam_giv, title_en, sub):
    login = f'{up}portal/index.html'
    return (f'<div class="tpmem" id="tpmem" data-slug="{slug_}" data-login="{login}" data-fam="{_html.escape(fam_giv[0])}" data-giv="{_html.escape(fam_giv[1])}" data-title="{_html.escape(title_en)}" data-url="https://kegeyliqm.uz/{sub}">'
            f'<div class="tpmlock"><span class="tpmli">{_svg(I_LOCK, 22)}</span><div><b>{X["mem_h"][i]}</b><p>{X["mem_p"][i]}</p>'
            f'<a class="btn p tpmbtn" href="{login}">{X["mem_login"][i]} →</a><p class="tpmwait" hidden>{X["mem_wait"][i]}</p></div></div>'
            f'<p class="tpmbadge" hidden>{_svg(I_LOCK, 14)} {X["mem_badge"][i]}</p><ul class="tpmrows" hidden></ul></div>')


def mem_js(i):
    L = {k: X[k][i] for k in ("ct_phone", "ct_call", "ct_open", "ct_copy", "ct_copied", "ct_save", "mem_none")}
    ic = {k: _svg(v, z) for k, v, z in (("ph", I_PHONE, 20), ("tg", I_TG, 20), ("cp", I_COPY, 16), ("sv", I_SAVE, 18), ("qph", I_PHONE, 18), ("qtg", I_TG, 18))}
    return MEM_FETCH + ("<script>(function(){var M=document.getElementById('tpmem');if(!M)return;var L=" + json.dumps(L, ensure_ascii=False) + ",I=" + json.dumps(ic) + ";"
        "M.querySelector('.tpmbtn').href=M.dataset.login+'?next='+encodeURIComponent(location.pathname);"
        "function e(t){var d=document.createElement('div');d.textContent=t;return d.innerHTML}"
        "function row(c,ic,lab,val,act,cp){return '<li class=\"'+c+'\"><span class=\"tpci\">'+ic+'</span><div class=\"tpcv\"><small>'+lab+'</small><b>'+e(val)+'</b></div><div class=\"tpca\">'+act+"
        "'<button type=\"button\" class=\"tpcb\" data-mcopy=\"'+e(cp)+'\" aria-label=\"'+L.ct_copy+'\">'+I.cp+'</button></div></li>'}"
        "KQM_CONTACTS(function(st,rows){if(st==='wait'){M.querySelector('.tpmbtn').hidden=true;M.querySelector('.tpmwait').hidden=false;return}if(st!=='ok')return;"
        "var c=rows.filter(function(r){return r.slug===M.dataset.slug})[0]||{},ph=c.phone||(c.tg&&c.tg[0]==='+'?c.tg:''),tg=c.tg||'',h='',q='';"
        "M.querySelector('.tpmlock').hidden=true;M.querySelector('.tpmbadge').hidden=false;var U=M.querySelector('.tpmrows');U.hidden=false;"
        "if(ph){h+=row('call',I.ph,L.ct_phone,KQM_FMT(ph),'<a class=\"tpcb go\" href=\"tel:'+e(ph)+'\">'+L.ct_call+'</a>',ph);q+='<a class=\"tpq call\" href=\"tel:'+e(ph)+'\">'+I.qph+'<span>'+L.ct_call+'</span></a>'}"
        "if(tg){var tv=tg[0]==='+'?KQM_FMT(tg):'@'+tg;h+=row('tg',I.tg,'Telegram',tv,'<a class=\"tpcb go\" href=\"https://t.me/'+e(tg)+'\" rel=\"noopener\" target=\"_blank\">'+L.ct_open+'</a>',tg[0]==='+'?tg:'@'+tg);"
        "q+='<a class=\"tpq tg\" href=\"https://t.me/'+e(tg)+'\" rel=\"noopener\" target=\"_blank\">'+I.qtg+'<span>Telegram</span></a>'}"
        "U.innerHTML=h||'<li><p class=\"note\">'+L.mem_none+'</p></li>';var Q=document.querySelector('.tpqs');if(Q&&q)Q.insertAdjacentHTML('afterbegin',q);"
        "if(ph){var v=['BEGIN:VCARD','VERSION:3.0','N:'+M.dataset.fam+';'+M.dataset.giv+';;;','FN:'+M.dataset.giv+' '+M.dataset.fam,'ORG:Kegeyli District Specialized School','TITLE:'+M.dataset.title,'TEL;TYPE=CELL:'+ph,'URL:'+M.dataset.url,'END:VCARD'].join('\\r\\n')+'\\r\\n',"
        "a=document.createElement('a');a.className='tpsave';a.download=M.dataset.slug+'.vcf';a.href=URL.createObjectURL(new Blob([v],{type:'text/vcard'}));a.innerHTML=I.sv+' '+L.ct_save;U.after(a)}"
        "U.querySelectorAll('[data-mcopy]').forEach(function(b){b.onclick=function(){navigator.clipboard&&navigator.clipboard.writeText(b.dataset.mcopy).then(function(){b.classList.add('ok');b.title=L.ct_copied;setTimeout(function(){b.classList.remove('ok')},2000)})}});"
        "document.querySelectorAll('#tp-contact li.school').forEach(function(x){if((x.classList.contains('tg')&&tg)||(!x.classList.contains('tg')&&ph))x.hidden=true})})})();</script>")


def share_js(i):
    return ("<script>(function(){var u=location.href,t=document.title,ok=document.getElementById('tpok'),C=" + json.dumps(X["copied"][i]) + ",K=" + json.dumps(X["ct_copied"][i]) + ";"
          "document.getElementById('tpsh').addEventListener('click',function(){if(navigator.share){navigator.share({title:t,url:u}).catch(function(){})}"
          "else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){ok.textContent=C;setTimeout(function(){ok.textContent=''},2500)})}});"
          "document.querySelectorAll('.tpcb[data-copy]').forEach(function(b){b.addEventListener('click',function(){var v=b.dataset.copy;"
          "(navigator.clipboard?navigator.clipboard.writeText(v):Promise.reject()).then(function(){b.classList.add('ok');b.setAttribute('aria-label',K);b.title=K;"
          "setTimeout(function(){b.classList.remove('ok')},1800)}).catch(function(){})})})})();</script>")

# Certificates of the students this teacher prepared (portal/sql/189). Only on the teacher's own page, with no place,
# average or comparison with colleagues. Off until the school decides (certlive.TEACHER_COUNTS).
CT = {"h": ("Oqıwshılarınıń sertifikatları", "Students' certificates", "O‘quvchilarining sertifikatlari", "Сертификаты учеников"),
      "p": ("Bul muǵallim tayarlaǵan oqıwshılar. Mektep portalında tastıyıqlanǵan sertifikatlar ǵana kórsetiledi.",
            "Students this teacher prepared. Only certificates confirmed in the school portal are shown.",
            "Bu o‘qituvchi tayyorlagan o‘quvchilar. Faqat maktab portalida tasdiqlangan sertifikatlar ko‘rsatiladi.",
            "Ученики, которых подготовил этот учитель. Показаны только сертификаты, подтверждённые на школьном портале."),
      "c": ("Sertifikat", "Certificates", "Sertifikat", "Сертификатов"), "s": ("Oqıwshı", "Students", "O‘quvchi", "Учеников")}
def cert_part(sl, i):
    import certlive as CL, certs_data as CE
    rows = CL.of_teacher(sl) if CL.TEACHER_COUNTS else []
    if not rows:
        return ""
    esc = _html.escape
    li = "".join(f'<li class="card"><span class="scert-lv">{esc(r.level if r.kind in ("nat", "cefr") else f"{r.result or 0:g}")}</span><div><b>{esc(" ".join(r.name.split()[:2]))}</b>'
                 f'<small>{esc(r.cls or "")} · {esc(CE.SUBJ.get(r.subject, (r.subject,) * 4)[i])}{" · IELTS" if r.kind == "ielts" else ""}</small></div></li>' for r in rows)
    n = len(rows); st = len({(r.grp, r.name) for r in rows})
    return (f'<section class="tpsec" id="tp-certs"><h2>{_svg(I_CERT, 26)} {CT["h"][i]}</h2><p class="note">{CT["p"][i]}</p>'
            f'<p><b>{CT["c"][i]}: {n}</b> · {CT["s"][i]}: {st}</p><ul class="scert">{li}</ul></section>')

def body(sub, lang, up, href, ctx):
    i = LANGS.index(lang); esc = _html.escape; j = SUB[sub]
    cy, sk, ck = TEACHERS[j]; pr = PROFILES[j]; nm = name(j, lang); subj = SUBJECTS[sk][lang]
    tt, M, TT_SUBJ, BELLS, ROOT = ctx["tt"], ctx["M"], ctx["TT_SUBJ"], ctx["BELLS"], ctx["ROOT"]
    col = CATCOL.get(ck, "#5b6472"); sl = slug(cy)
    photo = os.path.exists(os.path.join(ROOT, "photos", "teachers", sl + ".jpg"))
    ini = "".join(w[0] for w in nm.split()[:2])
    av = f'<img src="{up}photos/teachers/{sl}.jpg" alt="{esc(nm)}">' if photo else f'<span>{ini}</span>'
    port = portrait("teachers", sl, up, esc(nm), esc(nm + " — " + X["teacher"][i].format(s=subj)))
    leads = [c for c in HD.HEAD if HD.HEAD[c][0] == cy]
    import clubs as _CLB
    clubs = [c for c in _CLB.CLUBS if c.get("leader") and c["leader"][1] == sl]
    S = schedule(j, tt, M)
    per_cls = {}
    for (d, p), xs in S.items():
        for c, s in xs:
            per_cls.setdefault(c, {}).setdefault(s, 0); per_cls[c][s] += 1
    lpw = len(S)
    import lprofile as _LPr, birthdays as _BD
    bd = _BD.BDAY.get(cy)
    bdattr = f'{bd[0]}-{bd[1]}' + (f'-{bd[2]}' if bd and len(bd) > 2 else "") if bd else ""
    bdage = f'<span class="bdage" hidden data-f="{_BD.T["age"][i]}"></span>' if bd and len(bd) > 2 else ""
    bdleft = (f'<em class="bdleft" hidden data-t="{_BD.T["today_s"][i]}" data-tm="{_BD.T["tomorrow"][i]}" data-in="{_BD.T["in"][i]}"></em>') if bd else ""
    bdchip = (f'<span class="tpchip bday" data-bd="{bdattr}" title="{_BD.T["bd"][i]}">{_svg(I_CAKE, 16)} {_BD.fmt(bd, lang)}{bdleft}</span>') if bd else ""
    chips = _LPr.role_block(j, i, _svg, _LPr.I_OK)[0] + (f'<span class="tpchip" style="--ac:{col}">{_svg(I_BOOK, 16)} {X["teacher"][i].format(s=subj)}</span>'
             + (f'<span class="tpchip gold">{_svg(I_STAR, 16)} {CATS[ck][lang]}</span>' if ck else "")
             + "".join(f'<a class="tpchip lead" href="{href("classes/" + c.lower() + "/")}">{_svg(I_USR, 16)} {X["lead"][i].format(c=c)}</a>' for c in leads)
             + (f'<span class="tpchip lead">{_svg(I_STAR, 16)} {pr["pos"][i]}</span>' if pr.get("pos") else "")
             + "".join(f'<a class="tpchip lead" href="{href(_CLB.csub(c))}">{_svg(c["icon"], 16)} {_CLB.T["club_lead"][i].format(c=c["name"][i])}</a>' for c in clubs)) + _expchip(cy, i) + bdchip
    tg = ph = None   # phone + Telegram are shown only to logged-in portal members (mem_panel / mem_js)
    from emails import EMAIL as _EM
    em = _EM.get(cy)
    la_ = latin_raw(cy).split()
    share, contact = contact_block(i, up, ph, tg, em, (la_[0], " ".join(la_[1:2])), X["teacher"][1].format(s=SUBJECTS[sk]["en"]), sub, slug(cy), ctx, mem=slug(cy))
    banner = (f'<div class="bdban" id="bdban" data-bd="{bdattr}" hidden><span class="bdconf" aria-hidden="true"></span>{_svg(I_CAKE, 28)}<b>{_BD.T["today"][i].format(n=esc(nm))}</b>' + (f'<span class="bdage bdturns" hidden data-f="{_BD.T["turns"][i]}"></span>' if bdage else "") + f'<button type="button" class="hbd-b bdfx" data-fx="1">{_BD.T["fx"][i]}</button></div>') if bd else ""
    if bd: banner += _BD.wish_zone("teacher", slug(cy), nm).replace('class="kqw-zone"', 'class="kqw-zone kqw-solo" id="bdwish"', 1) + _BD.wish_js(i)
    hero = (f'<p class="rsback"><a href="{href("teachers/")}">← {X["back"][i]}</a></p>{banner}'
            f'<div class="tphero{" hasp" if port else ""}" style="--ac:{col}">{port or f'<div class="tpav">{av}</div>'}<div class="tpht"><h2>{esc(nm)}</h2><div class="tpchips">{chips}</div>{share}</div></div>')
    grad = max((y for y, u, d in pr["edu"]), default=None)
    tiles = ([] if hide_lpw(j) else [(lpw or "—", X["lpw"][i], I_CLK, "#2a7fd1")]) + [(len(per_cls) or "—", X["ncls"][i], I_USR, "#0b7a8f"),
             (len(pr["ach"]), X["nach"][i], I_STAR, "#d4a017")]
    import experience as _EXP0, datetime as _dt0
    ex0 = _EXP0.EXP.get(cy)
    if ex0:
        yrs = _dt0.date.today().year - ex0[0]
        lab = X["exp_n"][i]
        if i == 3:
            lab = ("год" if yrs % 10 == 1 and yrs % 100 != 11 else "года" if 2 <= yrs % 10 <= 4 and not 12 <= yrs % 100 <= 14 else "лет") + " педагогического стажа"
        tiles.append((yrs if yrs > 0 else "1", lab if yrs > 0 else X["exp_1"][i], I_CAP, "#7c3aed"))
    elif grad:
        tiles.append((grad, X["grad"][i], I_CAP, "#7c3aed"))
    tiles = '<div class="actiles">' + "".join(f'<div class="actile" style="--ac:{c}"><span class="aci">{_svg(p)}</span><b>{v}</b><span>{l}</span></div>' for v, l, p, c in tiles) + '</div>'
    # education timeline + profile facts
    edu = "".join(f'<li><span class="tpy">{y}</span><div><b>{UNI[u][i]}</b><small>{DEG[d][i]}</small></div></li>' for y, u, d in sorted(pr["edu"]))
    facts = ""
    if pr.get("pos"):
        facts += f'<div><dt>{X["pos"][i]}</dt><dd>{pr["pos"][i]}</dd></div>'
    if pr["spec"]:
        facts += f'<div><dt>{X["spec"][i]}</dt><dd>{SPEC[pr["spec"]][i]}</dd></div>'
    if ck:
        facts += f'<div><dt>{X["cat"][i]}</dt><dd>{CATS[ck][lang]}</dd></div>'
    import experience as _EXP, birthdays as _BDm, datetime as _dt
    ex = _EXP.EXP.get(cy)
    if ex:
        facts += f'<div><dt>{X["t_since"][i]}</dt><dd>{ex[0]}</dd></div>'
        if ex[1]:
            jd = ex[1]
            if len(jd) == 3:
                js_ = _BDm.fmt((jd[1], jd[2], jd[0]), lang)
            elif len(jd) == 2:
                js_ = f"{_BDm.MONTHS[lang][jd[1] - 1]} {jd[0]}" if lang in ("en", "ru") else f"{jd[0]}-jıl {_BDm.MONTHS[lang][jd[1] - 1]}" if lang == "kaa" else f"{jd[0]}-yil {_BDm.MONTHS[lang][jd[1] - 1]}"
            else:
                js_ = str(jd[0])
            facts += f'<div><dt>{X["since"][i]}</dt><dd>{js_}</dd></div>'
    if pr.get("prev"):
        facts += f'<div><dt>{X["prev"][i]}</dt><dd>{pr["prev"][i]}</dd></div>'
    if pr.get("prevwork"):
        facts += f'<div><dt>{X["prevwork"][i]}</dt><dd>{pr["prevwork"][i]}</dd></div>'
    if pr.get("since") and not (ex and ex[1]):
        facts += f'<div><dt>{X["since"][i]}</dt><dd>{pr["since"]}</dd></div>'
    if pr["train"]:
        facts += f'<div><dt>{X["train"][i]}</dt><dd>{pr["train"]}</dd></div>'
    if bd:
        facts += (f'<div class="bdfact" data-bd="{bdattr}"><dt>{_BD.T["bd"][i]}</dt><dd>{_svg(I_CAKE, 18)} {_BD.fmt(bd, lang)} {bdage}{bdleft}</dd></div>')
    import lprofile as _LPm
    rchip, rcard = _LPm.role_block(j, i, _svg, _LPm.I_OK)
    achl = ""
    if pr["ach"]:
        for a_ in pr["ach"]:
            ic, c = _ach_icon(a_[1] + " " + a_[i])
            _lk = "".join(f' <a class="tpachl" href="{href(u_)}">{t_[i]} →</a>' for u_, t_ in (a_[4] if len(a_) > 4 else []))
            achl += f'<li style="--ac:{c}"><span>{_svg(ic, 20)}</span><p>{esc(a_[i])}{_lk}</p></li>'
    # cards without content (a new teacher whose details are not filled in yet) are left out
    two = ((f'<div class="actwo tprow">{contact}<div class="card tpfacts" id="tp-prof"><h3>{_svg(I_BOOK, 20)} {X["about_h"][i]}</h3><dl>{facts}</dl></div></div>'
            if facts else f'<div class="tprow">{contact}</div>')
           + rcard
           + ((f'<div class="{"actwo " if (achl and edu) else ""}tprow">'
               + (f'<div class="card tpedu" id="tp-edu"><h3>{_svg(I_CAP, 20)} {X["edu_h"][i]}</h3><ol>{edu}</ol></div>' if edu else "")
               + (f'<div class="card tpachc" id="tp-ach"><h3>{_svg(I_STAR, 20)} {X["ach_h"][i]} <em>{len(pr["ach"])}</em></h3><ul class="tpach">{achl}</ul></div>' if achl else "")
               + '</div>') if (edu or achl) else ""))
    ach = ""
    if clubs:
        ach += f'<section class="tpsec" id="tp-clubs"><h2>{_CLB.T["clubs_h"][i]}</h2>' + "".join(
            f'<a class="tpclub" href="{href(_CLB.csub(c))}" style="--c:{c["colour"]}"><span class="clic">{_svg(c["icon"], 28)}</span>'
            f'<span><small>{_CLB.T["leader"][i]}</small><b>{c["name"][i]}</b><em>{c["when"][i] if c.get("when") else ""}</em></span><i aria-hidden="true">→</i></a>' for c in clubs) + '</section>'
    # classes
    cls = ""
    if per_cls:
        order = sorted(per_cls, key=lambda c: (int(c.split("-")[0]), c))
        cc = ""
        for c in order:
            n = sum(per_cls[c].values()); ss = ", ".join(TT_SUBJ.get(s, (s,) * 4)[i] for s in per_cls[c])
            cc += f'<li class="{"lead" if c in leads else ""}"><a class="tpclsa" href="{href("classes/" + c.lower() + "/")}"><b>{c}</b><span>{ss}</span>' + ("" if hide_lpw(j) else f'<small>{X["cls_n"][i].format(n=n)}</small>') + '</a></li>'
        import classpg as _KG
        mine = ""
        for c in leads:
            if c in _KG.CLASSES:
                stc = _KG.cstats(c); rs_ = _KG.roster(c)
                faces = "".join(f'<i>{esc(_KG._ini(r["n"]))}</i>' for r in rs_[:8])
                mine += (f'<a class="tpmycls" href="{href("classes/" + c.lower() + "/")}" style="--ac:{_KG.RS.gcol(stc["g"])}"><span class="tpmyb">{c}</span>'
                         f'<span class="tpmyi"><small>{X["lead"][i].format(c=c)}</small><span class="kgf" style="--ac:{_KG.RS.gcol(stc["g"])}">{faces}<em>+{max(stc["n"] - 8, 0)}</em></span>'
                         f'<b>{stc["n"]} {_KG.T["students"][i]}{"" if stc["avg"] is None else f' · {_KG._pct(stc["avg"])}% {_KG.T["avg"][i]}'}</b></span><i aria-hidden="true">→</i></a>')
        cls = f'<section class="tpsec" id="tp-cls"><h2>{_svg(I_USR, 26)} {X["cls_h"][i]}</h2>{mine}<ul class="tpcls">{cc}</ul></section>'
    # weekly grid
    sched = ""
    if S and not hide_lpw(j):
        P = sorted({p for d, p in S}); rows = ""
        head = "".join(f"<th>{d}</th>" for d in X["days"][i])
        for p in range(1, max(P) + 1):
            cells = ""
            for d in range(5):
                xs = S.get((d, p))
                if xs:
                    c, s = xs[0]; scol = TT_SUBJ.get(s, ("",) * 4 + ("#0b7a8f",))[4]
                    cells += f'<td><span class="tpcell" style="--ac:{scol}"><b>{c}</b><small>{TT_SUBJ.get(s, (s,) * 4)[i]}</small></span></td>'
                else:
                    cells += "<td></td>"
            a, e = BELLS[p - 1] if p - 1 < len(BELLS) else ("", "")
            rows += f'<tr><th><b>{p}</b><small>{a}</small></th>{cells}</tr>'
        sched = (f'<section class="tpsec" id="tp-sched"><h2>{_svg(I_GRID, 26)} {X["sched_h"][i]}</h2><div class="card tpsched"><table><thead><tr><th></th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
                 f'<p><a class="btn s" href="{href("timetable/")}">{X["tt"][i]} →</a></p></section>')
    colls = [k for k, t in enumerate(TEACHERS) if t[1] == sk and k != j]
    coll = ""
    if colls:
        coll = f'<section class="tpsec" id="tp-coll"><h2>{_svg(I_TEAM, 26)} {X["coll_h"][i].format(s=subj)}</h2><div class="tpcoll">' + "".join(
            f'<a href="{href(sub_of(k))}" style="--ac:{CATCOL.get(TEACHERS[k][2], "#5b6472")}"><span>{small(TEACHERS[k][0], up, "", "".join(w[0] for w in name(k, lang).split()[:2]))}</span>{esc(name(k, lang))}</a>' for k in colls) + '</div></section>'
    js = share_js(i) + mem_js(i) + (_BD.JS if bd else '')
    import seminars as _SEM, lprofile as _LP
    sem = _SEM.for_person(cy, lang, href, sub_of, _LP.sub_of)
    import natcert as _NC
    sem += _NC.teaser(sk, i, href) if sk in _NC.SUBJ else ""
    if sem:
        sem = f'<section class="tpsec" id="tp-sem">{sem}</section>'
    import qa as _QA0
    nav = [("tp-contact", X["ct_h"][i], I_PHONE)] + ([("tp-edu", X["edu_h"][i], I_CAP)] if edu else []) + ([("tp-ach", X["ach_h"][i], I_STAR)] if achl else []) + ([("tp-qa", _QA0.H[i], I_USR)] if _QA0.has(cy) else []) + \
          ([("tp-clubs", X["nav_clubs"][i], I_STAR)] if clubs else []) + ([("tp-sem", X["nav_sem"][i], I_BOOK)] if sem else []) + \
          ([("tp-cls", X["nav_cls"][i], I_USR)] if cls else []) + ([("tp-sched", X["nav_sched"][i], I_GRID)] if sched else []) + \
          ([("tp-coll", X["nav_coll"][i], I_TEAM)] if coll else [])
    nav = '<nav class="tpnav" aria-label="' + esc(nm) + '">' + "".join(f'<a href="#{a_}">{_svg(ic, 16)} {t_}</a>' for a_, t_, ic in nav) + '</nav>'
    import qa as _QA
    qa = _QA.section(cy, i, esc, _svg, I_USR)
    import attendance as _ATT
    lz = None
    if S and not hide_lpw(j):
        lz = {"d": {}, "b": BELLS, "h": href("classes/")}
        for (d, p), xs in S.items():
            lz["d"].setdefault(d, {})[p] = [", ".join(dict.fromkeys(c for c, _ in xs)), TT_SUBJ.get(xs[0][1], (xs[0][1],) * 4)[i]]
    att = _ATT.card(sl, i, _svg, I_CLK, lz) + _ATT.history(sl, i, _svg, I_GRID, href)
    import lfeat as _LF
    creds = _LF.tsection(sl, i, up)
    if creds:
        nav = nav.replace('</nav>', f'<a href="#tp-creds">{_svg(I_CERT, 16)} {_LF.T["wall"][i]}</a></nav>', 1)
    import clubprep as _CPG
    prep = _CPG.teacher(i, up, href, sl, *_CLB.SB, _svg(I_TEAM, 26))
    nav = nav.replace('</nav>', f'<a href="#tp-prep" id="tpnprep" hidden>{_svg(I_TEAM, 16)} {_CPG.T["h"][i]}</a></nav>', 1)
    certs = cert_part(sl, i)
    if certs:
        nav = nav.replace('</nav>', f'<a href="#tp-certs">{_svg(I_CERT, 16)} {CT["h"][i]}</a></nav>', 1)
    import tgnews as _TGA, news as _NWS  # posts of the school's Telegram channel that mention this teacher
    tnews = _TGA.teacher_section(latin(cy), i, up, _NWS.fmt)
    if tnews:
        nav = nav.replace('</nav>', f'<a href="#tp-news">{_svg(I_BOOK, 16)} {_TGA.T["t_news"][i]}</a></nav>', 1)
    return f'{hero}{att}{tiles}{nav}{two}{creds}{qa}{ach}{certs}{prep}{sem}{tnews}{cls}{sched}{coll}{js}' + (LB_JS if port else '')

def upcoming_birthdays(lang, up, href):
    import birthdays as _BD
    i = LANGS.index(lang); esc = _html.escape
    items = ""
    for j, t in enumerate(TEACHERS):
        bd = _BD.BDAY.get(t[0])
        if not bd:
            continue
        nm = name(j, lang); ini = "".join(w[0] for w in nm.split()[:2])
        left = (f'<em class="bdleft" hidden data-t="{_BD.T["today_s"][i]}" data-tm="{_BD.T["tomorrow"][i]}" data-in="{_BD.T["in"][i]}"></em>')
        yy = f"-{bd[2]}" if len(bd) > 2 else ""
        turns = f'<span class="bdage" hidden data-next="1" data-f="{_BD.T["turns_s"][i]}"></span>' if yy else ""
        items += (f'<a class="bdcard" hidden data-bd="{bd[0]}-{bd[1]}{yy}" href="{href(sub_of(j))}" style="--ac:{CATCOL.get(t[2], "#5b6472")}">'
                  f'<span class="bdav">{small(t[0], up, "", ini)}</span><span class="bdt"><b>{esc(nm)}</b><small>{_svg(I_CAKE, 14)} {_BD.fmt(bd, lang, year=False)} {turns}</small>{left}</span></a>')
    if not items:
        return ""
    return (f'<section class="bdup bdrow"><h2>{_svg(I_CAKE, 20)} {_BD.T["up_h"][i]}</h2>'
            f'<div class="bdgrid" id="bdup">{items}</div></section>{_BD.JS}')

def desc(j):
    sk = TEACHERS[j][1]
    return tuple(X["desc"][n].format(n=name(j, l), s=SUBJECTS[sk][l].lower() if n != 1 else SUBJECTS[sk][l]) for n, l in enumerate(LANGS))
