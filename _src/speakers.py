# Guest speaker profile pages: events/speakers/<slug>/ (4 languages).
# A speaker's page is linked from the event page ("Speaker" row). Add a new speaker to SPEAKERS;
# then put the page path (e.g. events/speakers/jozsef-rozsa/) in the event's "Speaker's profile" field in the portal.
# Facts only from public sources, listed in "sources". No photos of the speaker (we only use photos we have rights to).
import html as _html

L = lambda a, b, c, d: (a, b, c, d)
EVENTS = "events/"

SPEAKERS = {
 "events/speakers/jozsef-rozsa/": {
  "name": L("Jójef Rója", "József Rózsa", "Jojef Roja", "Йожеф Рожа"),
  "ini": "JR",
  "flag": ("#CE2939", "#FFFFFF", "#477050"),
  "role": L("Vengriyanıń Ózbekstandaǵı Tóteninshe hám Tolıq huqıqlı Elshisi",
            "Ambassador Extraordinary and Plenipotentiary of Hungary to Uzbekistan",
            "Vengriyaning O‘zbekistondagi Favqulodda va Muxtor elchisi",
            "Чрезвычайный и Полномочный посол Венгрии в Узбекистане"),
  "org": L("Vengriya Elshixanası, Tashkent", "Embassy of Hungary, Tashkent", "Vengriya elchixonasi, Toshkent", "Посольство Венгрии, Ташкент"),
  "facts": [
   L("2023-jıl sentyabrden beri Vengriyanıń Ózbekstandaǵı Elshisi", "Ambassador of Hungary to Uzbekistan since September 2023",
     "2023-yil sentabrdan beri Vengriyaning O‘zbekistondagi elchisi", "Посол Венгрии в Узбекистане с сентября 2023 года"),
   L("Túrkmenstanda da Vengriya Elshisi", "Also Hungary’s Ambassador to Turkmenistan", "Turkmanistonda ham Vengriya elchisi", "Также посол Венгрии в Туркменистане"),
   L("Vengriya Elshixanası Tashkentte 2016-jılı ashılǵan", "The Embassy of Hungary in Tashkent opened in 2016", "Vengriya elchixonasi Toshkentda 2016-yilda ochilgan", "Посольство Венгрии в Ташкенте открылось в 2016 году"),
  ],
  "talks": [{
   "slug": "hungary-ambassador",
   "title": L("Vengriyada oqıw: Elshi menen ushırasıw", "Studying in Hungary: meeting with the Ambassador", "Vengriyada o‘qish: elchi bilan uchrashuv", "Учёба в Венгрии: встреча с послом"),
   "when": L("10-dekabr 2026, 14:00–15:00", "10 December 2026, 14:00–15:00", "10-dekabr 2026, 14:00–15:00", "10 декабря 2026, 14:00–15:00"),
   "where": L("Mektep konferenc-zalı, 2-qabat · Elshi onlayn qosıldı", "School conference hall, 2nd floor · the Ambassador joined online",
              "Maktab konferens-zali, 2-qavat · Elchi onlayn ulandi", "Конференц-зал школы, 2-й этаж · посол подключился онлайн"),
   "past": True,   # the event is over: the button says "Event page", not "Sign up"
   "about": L("Vengriyada studentlik turmısı, Stipendium Hungaricum granti hám nege Vengriya oqıw ushın jaqsı el ekeni haqqında.",
              "Student life in Hungary, the Stipendium Hungaricum scholarship and why Hungary is a good country to study in.",
              "Vengriyadagi talabalik hayoti, Stipendium Hungaricum granti va nega Vengriya o‘qish uchun yaxshi davlat ekani haqida.",
              "О студенческой жизни в Венгрии, стипендии Stipendium Hungaricum и о том, почему Венгрия — хорошая страна для учёбы."),
   "guide": "abroad/hungary/",
  }],
  "sources": [("Kun.uz: József Rózsa appointed Ambassador (Sept 2023)", "https://kun.uz/en/news/2023/09/25/hungary-appoints-new-ambassador-to-uzbekistan")],
 },
}
SUBS = list(SPEAKERS)

T = {
 "kicker": L("Ilaj spikeri", "Event speaker", "Tadbir spikeri", "Спикер мероприятия"),
 "facts_h": L("Qısqasha", "In brief", "Qisqacha", "Коротко"),
 "talks_h": L("Kegeyli QM-daǵı ilajları", "Events at Kegeyli QM", "Kegeyli QMdagi tadbirlari", "Мероприятия в Kegeyli QM"),
 "signup": L("Ilajǵa jazılıw", "Sign up for the event", "Tadbirga yozilish", "Записаться"),
 "ev_page": L("Ilaj beti", "Event page", "Tadbir sahifasi", "Страница мероприятия"),
 "guide": L("Stipendium Hungaricum qollanbası", "Stipendium Hungaricum guide", "Stipendium Hungaricum qo‘llanmasi", "Гид по Stipendium Hungaricum"),
 "all": L("Barlıq ilajlar", "All events", "Barcha tadbirlar", "Все мероприятия"),
 "src": L("Derekler", "Sources", "Manbalar", "Источники"),
 "note": L("Bul bet mektep tárepinen ilaj ushın ashıq dereklerden tayarlandı.", "This page was prepared by the school for the event, from public sources.",
           "Bu sahifa maktab tomonidan tadbir uchun ochiq manbalardan tayyorlandi.", "Эта страница подготовлена школой к мероприятию по открытым источникам."),
}

def name(sub, i):
    return SPEAKERS[sub]["name"][i]
def desc(sub):
    s = SPEAKERS[sub]
    return tuple(f"{s['name'][i]} — {s['role'][i]}. {T['kicker'][i]}: Kegeyli QM." for i in range(4))

def body(sub, i, href):
    s, E = SPEAKERS[sub], _html.escape
    a, b, c = s["flag"]
    facts = "".join(f"<li>{E(f[i])}</li>" for f in s["facts"])
    talks = "".join(
        f'<article class="sp-talk"><h3>{E(t["title"][i])}</h3>'
        f'<p class="sp-meta"><span>📅 {E(t["when"][i])}</span><span>📍 {E(t["where"][i])}</span></p><p>{E(t["about"][i])}</p>'
        f'<div class="sp-acts"><a class="btn p" href="{href(EVENTS)}#e/{t["slug"]}">{E(T["ev_page" if t.get("past") else "signup"][i])} →</a>'
        + (f'<a class="btn s" href="{href(t["guide"])}">{E(T["guide"][i])}</a>' if t.get("guide") else "")
        + '</div></article>' for t in s["talks"])
    src = "".join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(n)}</a></li>' for n, u in s["sources"])
    return (f'<div class="sp-card"><div class="sp-av" style="--a:{a};--b:{b};--c:{c}" aria-hidden="true"><span>{E(s["ini"])}</span></div>'
            f'<div><p class="sp-kick">{E(T["kicker"][i])}</p><h2 class="sp-name">{E(s["name"][i])}</h2>'
            f'<p class="sp-role">{E(s["role"][i])}</p><p class="sp-org">{E(s["org"][i])}</p></div></div>'
            f'<div class="sp-grid"><section class="sp-box"><h3>{E(T["facts_h"][i])}</h3><ul class="sp-facts">{facts}</ul></section>'
            f'<section class="sp-box"><h3>{E(T["talks_h"][i])}</h3>{talks}</section></div>'
            f'<p class="sp-foot"><a href="{href(EVENTS)}">← {E(T["all"][i])}</a></p>'
            f'<details class="sp-src"><summary>{E(T["src"][i])}</summary><ul>{src}</ul><p>{E(T["note"][i])}</p></details>')
