# Useful websites (websites/): the full list behind the folder "Resurslar" of the home page (resources.py). Prefix `ws-`, own <style>.
# Top: "What is your goal?": a goal shows which sites to open first, second, third (GOALS). Below: all sites by category, with search
# and a switch for those who do not read English yet.
# To add a site: one S(...) line in its category + a drawing in IC (or an icon of resources.py). Rules: educational, legal, free at
# least in part (paid=True when a part costs money), no logos (own drawings only). Check the links each term (opened from a computer in Uzbekistan on 26 Dec 2026;
# daad.de, thecrashcourse.com, musopen.org and usaco.guide did not open from there, so they are not in the list).
import html as _html, json
import resources as RS

L = lambda a, b, c, d: (a, b, c, d)
e = _html.escape
SUB = "websites/"
NAME = L("Paydalı saytlar", "Useful websites", "Foydali saytlar", "Полезные сайты")
DESC = L("Oqıwshılar ushın tańlanǵan saytlar: universitetler, stipendiyalar, SAT hám IELTS, matematika, programmalastırıw, kitaplar. Hár biriniń túsindirmesi bar.",
         "Hand-picked websites for students: universities, scholarships, SAT and IELTS, maths, coding, books. Each with a short explanation.",
         "O‘quvchilar uchun tanlangan saytlar: universitetlar, stipendiyalar, SAT va IELTS, matematika, dasturlash, kitoblar. Har birining izohi bor.",
         "Отобранные сайты для учеников: университеты, стипендии, SAT и IELTS, математика, программирование, книги. У каждого есть пояснение.")
T = {
 "goal": L("Maqsetińiz ne?", "What is your goal?", "Maqsadingiz nima?", "Какая у вас цель?"),
 "goalp": L("Maqsetti tańlań, saytlardı qaysı tártipte ashıw kerekligin kórsetemiz.", "Choose a goal and see which sites to open, in order.", "Maqsadni tanlang, saytlarni qaysi tartibda ochishni ko‘rsatamiz.", "Выберите цель, и мы покажем, какие сайты открывать и в каком порядке."),
 "all": L("Barlıq saytlar", "All websites", "Barcha saytlar", "Все сайты"),
 "find": L("Sayt yamasa tema izlew", "Search a site or topic", "Sayt yoki mavzu qidirish", "Поиск сайта или темы"),
 "noen": L("Inglis tilin bilmesem de boladı", "I don’t read English yet", "Ingliz tilini bilmasam ham bo‘ladi", "Без английского"),
 "none": L("Hesh nárse tabılmadı. Basqa sóz benen izlep kóriń.", "Nothing found. Try another word.", "Hech narsa topilmadi. Boshqa so‘z bilan qidirib ko‘ring.", "Ничего не найдено. Попробуйте другое слово."),
 "paid": L("bir bólegi aqılı", "some parts are paid", "bir qismi pullik", "часть платная"),
 "note": L("Bul saytlar mektepke tiyisli emes. Ózińiz haqqında artıqsha maǵlıwmat jazbań, tólem sorasa, aldın ata-anańız yamasa muǵallim menen keńesiń.",
           "These sites do not belong to the school. Do not share more about yourself than needed, and ask a parent or teacher before paying for anything.",
           "Bu saytlar maktabga tegishli emas. O‘zingiz haqingizda ortiqcha ma’lumot yozmang, to‘lov so‘ralsa, avval ota-onangiz yoki o‘qituvchi bilan maslahatlashing.",
           "Эти сайты не принадлежат школе. Не сообщайте о себе лишнего, а перед любой оплатой посоветуйтесь с родителями или учителем."),
 "own": L("Mektep saytındaǵı bet", "On our website", "Maktab saytidagi sahifa", "На нашем сайте"),
}
LG = {"en": L("inglis tilinde", "in English", "ingliz tilida", "на английском"), "uz": L("ózbek tilinde", "in Uzbek", "o‘zbek tilida", "на узбекском"),
      "uzru": L("ózbek hám rus tilinde", "in Uzbek and Russian", "o‘zbek va rus tilida", "на узбекском и русском"), "ruen": L("rus hám inglis tilinde", "in Russian and English", "rus va ingliz tilida", "на русском и английском"),
      "many": L("kóp tilde", "in many languages", "ko‘p tilda", "на многих языках"), "kaa": L("qaraqalpaq tilinde", "in Karakalpak", "qoraqalpoq tilida", "на каракалпакском")}

A = 'fill="#f2b230" stroke="none"'
IC = dict(RS.IC)
IC.update({
 "scope": f'<path {A} d="M31 6l10 6-5 9-10-6z"/><path d="M27 14 8 25l4 7 20-11M20 28 13 44M23 26l8 18M20 28v16"/>',
 "tower": f'<circle {A} cx="24" cy="21" r="5"/><path d="M24 2v5M17 12l7-6 7 6M16 12h16v32M16 12v32M12 44h24M24 18v3h2M21 32v6M27 32v6M16 29h16"/>',
 "gate": f'<path {A} d="M8 11h32v6H8z"/><path d="M5 17h38M9 17v24M17 17v24M31 17v24M39 17v24M4 42h40M20 11V7h8v4M24 7V3"/>',
 "pagoda": f'<path {A} d="M10 14h28l5 5H5z"/><path d="M24 4v4M15 14c3 0 6-2 9-6 3 4 6 6 9 6M12 19v7M36 19v7M4 31c4 0 6-2 8-5h24c2 3 4 5 8 5zM11 31v12M37 31v12M4 43h40M20 43V34h8v9"/>',
 "torii": f'<path {A} d="M4 8c13 4 27 4 40 0l-2 7H6z"/><path d="M13 15v29M35 15v29M8 23h32M24 15v8M9 44h8M31 44h8"/>',
 "cap": f'<path {A} d="M24 7 45 17 24 27 3 17z"/><path d="M12 22v11c0 3 5.500 6 12 6s12-3 12-6V22M41 19v14M41 33l-3 8h6z"/>',
 "tulip": f'<path {A} d="M24 6c4 3 5 6 5 9 3-3 5-4 8-4 1 9-4 17-13 17S10 20 11 11c3 0 5 1 8 4 0-3 1-6 5-9z"/><path d="M24 28v16M24 41c-6 0-10-3-12-9 7 0 11 3 12 9zM24 41c6 0 10-3 12-9-7 0-11 3-12 9z"/>',
 "key": f'<circle {A} cx="15" cy="17" r="5"/><circle cx="15" cy="17" r="11"/><path d="M23 25l18 18M34 36l5-5M29 31l4-4"/>',
 "medal": f'<circle {A} cx="24" cy="31" r="8"/><circle cx="24" cy="31" r="13"/><path d="M16 21 9 4h9l6 14 6-14h9l-7 17"/>',
 "table": f'<ellipse {A} cx="24" cy="29" rx="12" ry="6"/><circle cx="24" cy="10" r="4.500"/><circle cx="7" cy="23" r="4"/><circle cx="41" cy="23" r="4"/><path d="M17 20c1-3 4-4 7-4s6 1 7 4M4 41v-6c0-3 1-5 4-5M44 41v-6c0-3-1-5-4-5M24 35v9M16 44h16"/>',
 "timer": f'<path {A} d="M24 27V14a13 13 0 0 1 11.300 19.500z"/><circle cx="24" cy="27" r="17"/><path d="M24 10V4M18 4h12M38 13l3-3M24 27l6 3.500"/>',
 "cup": f'<path {A} d="M10 23h24v6c0 6-5 9-12 9s-12-3-12-9z"/><path d="M8 18h28v10c0 8-6 12-14 12S8 36 8 28zM36 21h3a5 5 0 0 1 0 11h-4M4 44h36M16 13c-3-3 3-5 0-9M26 13c-3-3 3-5 0-9"/>',
 "speech": f'<path {A} d="M28 20h16v14h-4v6l-6-6h-6z"/><path d="M32 16V6H4v20h5v8l8-8h7M10 13h16M10 19h9"/>',
 "pen": f'<path {A} d="M32 5l11 11-6 6L26 11z"/><path d="M26 11 8 29 5 43l14-3 18-18M8 29l11 11M24 44h20"/>',
 "quote": f'<path {A} d="M14 16h8v8c0 4-2 6-6 7v-4c2-1 2-2 2-4h-4zM26 16h8v8c0 4-2 6-6 7v-4c2-1 2-2 2-4h-4z"/><path d="M7 5h27l7 7v31H7zM34 5v7h7M14 37h18"/>',
 "cards": f'<path {A} d="M20 6l24 6-5 21-24-6z"/><path d="M13 13 4 17l8 24 24-8-1-3M24 15l12 3M23 20l8 2"/>',
 "compass": f'<circle {A} cx="24" cy="9" r="5"/><path d="M24 2v2M22 14 10 42M26 14l12 28M15 30c6 4 12 4 18 0M5 44c12-5 26-5 38 0"/>',
 "curve": f'<circle {A} cx="31" cy="15" r="4.500"/><path d="M8 4v40M4 40h40M12 36c6-2 8-22 14-22s7 14 17 16M8 28h3M8 16h3M20 40v-3M32 40v-3"/>',
 "puzzle": f'<path {A} d="M26 26h17v17H26v-5a4 4 0 1 1 0-7z"/><path d="M22 5H5v17h5a4 4 0 1 1 7 0h5v-5a4 4 0 1 0 0-7zM5 26v17h17M26 5h17v17h-5a4 4 0 1 0-7 0h-5"/>',
 "sigma": f'<path {A} d="M30 24h13v13H30z"/><path d="M30 13V7H8l14 17L8 41h17M33 30.500h7M36.500 27v7"/>',
 "graph": f'<circle {A} cx="24" cy="24" r="6"/><circle cx="24" cy="6" r="3.500"/><circle cx="6" cy="31" r="3.500"/><circle cx="42" cy="31" r="3.500"/><circle cx="24" cy="43" r="3"/><path d="M24 10v8M18 26l-9 4M30 26l9 4M24 30v10M21 8C12 12 8 19 7 27M27 8c9 4 13 11 14 19"/>',
 "pendulum": f'<circle {A} cx="38" cy="33" r="6.500"/><path d="M6 5h36M12 5v26M20 5v26M28 5l8 22"/><circle cx="12" cy="36" r="4.500"/><circle cx="21" cy="36" r="4.500"/><path d="M6 45h36"/>',
 "cell": f'<path {A} d="M5 31h12v12H5z"/><path d="M5 5h12v38H5zM5 18h12M17 18h14v25H17M31 18h12v25H31M43 18V5H31v13M5 31h38M22 24h4M36 24h2"/>',
 "dna": f'<path {A} d="M15 19h18v4H15zM15 27h18v4H15z"/><path d="M12 3c0 14 24 14 24 24 0 6-3 10-8 13M36 3c0 14-24 14-24 24 0 7 5 12 12 17M15 9h18M20 40h9"/>',
 "planet": f'<circle {A} cx="24" cy="24" r="11"/><path d="M14 19C6 26 2 33 5 36c4 4 18-3 28-12S46 9 43 7c-3-2-9 1-15 5M38 34v6M35 37h6M9 8v4M7 10h4"/>',
 "stars": f'<path {A} d="M31 5l2.500 6.500L40 14l-6.500 2.500L31 23l-2.500-6.500L22 14l6.500-2.500z"/><path d="M31 14 13 21l4 14 19 4M13 21 6 10"/><circle cx="13" cy="21" r="2"/><circle cx="17" cy="35" r="2"/><circle cx="36" cy="39" r="2"/><circle cx="6" cy="9" r="2"/>',
 "lens": f'<path {A} d="M20 10c5 5 6 13 0 20-6-7-5-15 0-20z"/><circle cx="20" cy="20" r="15"/><path d="M31 31l13 13M20 30v-9M20 25l3-3M20 21l-3-3"/>',
 "blocks": f'<path {A} d="M6 22h6l3 3h6l3-3h18v11H24l-3 3h-6l-3-3H6z"/><path d="M6 6h6l3 3h6l3-3h14v11H24l-3 3h-6l-3-3H6zM6 38v5h26v-5"/>',
 "term": f'<path {A} d="M23 31h13v4H23z"/><path d="M4 7h40v35H4zM4 15h40M9 11h.1M14 11h.1M11 22l7 5.500-7 5.500"/>',
 "brackets": f'<path {A} d="M20 20h8v8h-8z"/><path d="M17 6c-7 0-7 4-7 9s-2 9-6 9c4 0 6 4 6 9s0 9 7 9M31 6c7 0 7 4 7 9s2 9 6 9c-4 0-6 4-6 9s0 9-7 9"/>',
 "chart": f'<path {A} d="M29 14h8v24h-8z"/><path d="M5 5v38h39M11 27h8v11h-8zM20 21h8v17M11 17l8-6 7 4 13-10"/>',
 "net": f'<circle {A} cx="38" cy="24" r="6"/><circle cx="8" cy="9" r="4"/><circle cx="8" cy="24" r="4"/><circle cx="8" cy="39" r="4"/><circle cx="23" cy="16" r="4"/><circle cx="23" cy="32" r="4"/><path d="M12 10l7 4M12 23l7-5M12 25l7 5M12 38l7-4M27 18l6 3M27 30l6-3"/>',
 "cube": f'<path {A} d="M24 4 42 14 24 24 6 14z"/><path d="M6 14v20l18 10 18-10V14M24 24v20M33 19v20"/>',
 "trophy": f'<path {A} d="M14 6h20v13c0 6-4 10-10 10s-10-4-10-10z"/><path d="M14 10H6c0 8 3 12 9 13M34 10h8c0 8-3 12-9 13M24 29v8M16 43c0-4 3-6 8-6s8 2 8 6zM12 44h24"/>',
 "pi": f'<path {A} d="M8 12h32v6H8z"/><path d="M17 18c0 10-1 16-6 22M30 18v16c0 4 2 6 6 5M6 5h36"/>',
 "podium": f'<path {A} d="M17 18h14v25H17z"/><path d="M4 28h13v15M31 33h13v10M4 28v15M2 43h44M24 6l1.500 3 3.500.5-2.500 2.500.5 3.500-3-1.500-3 1.500.5-3.500L19 9.500l3.500-.5z"/>',
 "route": f'<path {A} d="M35 4c5 0 8 4 8 8 0 5-8 13-8 13s-8-8-8-13c0-4 3-8 8-8z"/><circle cx="10" cy="38" r="5"/><path d="M15 38h14c8 0 8-9 0-9H16c-8 0-8-10 0-10h6"/>',
 "exam": f'<path {A} d="M27 26h16v9H27z"/><path d="M4 11h40v7M4 11v28h40v-4M4 11l20 14 6-4M4 39l14-14"/>',
 "box": f'<path {A} d="M5 7h38v9H5z"/><path d="M8 16v26h32V16M18 24h12v5H18zM14 36h20"/>',
 "glasses": f'<circle {A} cx="13" cy="30" r="5"/><circle cx="13" cy="30" r="9"/><circle cx="35" cy="30" r="9"/><path d="M22 29c1-2 3-2 4 0M4 28 9 11h5M44 28l-5-17h-5"/>',
 "globe": f'<path {A} d="M24 24V6a18 18 0 0 1 18 18z"/><circle cx="24" cy="24" r="19"/><path d="M5 24h38M24 5c-9 11-9 27 0 38M24 24c0 7-1 13 0 19 5-6 7-12 7-19"/>',
 "yurt": f'<path {A} d="M19 7h10l3 6H16z"/><path d="M16 13C10 16 6 20 5 25h38c-1-5-5-9-11-12M7 25v17h34V25M19 42V29h10v13M7 33h12M29 33h12M3 43h42M13 25l5-12M35 25l-5-12"/>',
 "lectern": f'<path {A} d="M9 14l30-5v7L9 21z"/><path d="M14 21v22M34 17v26M9 43h30M14 30h20M30 9V4l4 2"/>',
 "window": f'<path {A} d="M10 20h12v12H10z"/><path d="M4 6h40v36H4zM4 14h40M27 21h12M27 27h12M10 37h29M9 10h.1M14 10h.1"/>',
 "cert": f'<circle {A} cx="35" cy="32" r="6"/><path d="M29 36H4V7h40v18M31 37l-2 8 6-3 6 3-2-8M11 15h22M11 22h14M11 29h9"/>',
 "frame": f'<path {A} d="M12 35l9-13 6 8 4-5 5 10z"/><path d="M6 9h36v32H6zM12 15h24v20H12zM18 9l6-6 6 6"/><circle cx="30" cy="20" r="1.500"/>',
 "easel": f'<path {A} d="M16 16h16v11H16z"/><path d="M9 10h30v23H9zM24 4v6M15 33 9 45M33 33l6 12M24 33v8M6 37h36"/>',
 "robot": f'<path {A} d="M15 19h7v7h-7zM26 19h7v7h-7z"/><path d="M8 13h32v22H8zM24 13V6M17 30h14M4 20v8M44 20v8M15 35v8M33 35v8M11 43h8M29 43h8"/><circle cx="24" cy="5" r="2"/>',
 "gear": f'<circle {A} cx="24" cy="24" r="6.500"/><path d="M20.7 9.9L20.9 4.2L27.1 4.2L27.3 9.9L31.7 11.7L35.8 7.8L40.2 12.2L36.3 16.3L38.1 20.7L43.8 20.9L43.8 27.1L38.1 27.3L36.3 31.7L40.2 35.8L35.8 40.2L31.7 36.3L27.3 38.1L27.1 43.8L20.9 43.8L20.7 38.1L16.3 36.3L12.2 40.2L7.8 35.8L11.7 31.7L9.9 27.3L4.2 27.1L4.2 20.9L9.9 20.7L11.7 16.3L7.8 12.2L12.2 7.8L16.3 11.7z"/>',
 "wheel": f'<path {A} d="M12 18h24v8H12z"/><path d="M6 14h36v16H6zM24 14V7M18 7h12M12 18h24M12 26h24"/><circle cx="13" cy="36" r="6"/><circle cx="35" cy="36" r="6"/><path d="M13 36h.1M35 36h.1M19 36h10"/>',
 "case": f'<path {A} d="M20 23h8v7h-8z"/><path d="M5 14h38v27H5zM17 14V8h14v6M5 25c4 2 9 3 15 3M43 25c-4 2-9 3-15 3"/>',
 "ways": f'<circle {A} cx="24" cy="39" r="5"/><path d="M24 34V22M24 22C24 14 12 16 11 7M24 22c0-8 12-6 13-15M24 22V7M6 11l5-5 5 5M32 11l5-5 5 5M19 10l5-5 5 5"/>',
 "steth": f'<circle {A} cx="37" cy="23" r="4.500"/><path d="M8 6v10a9 9 0 0 0 18 0V6M5 6h6M23 6h6M17 25v6c0 7 4 11 10 11s10-4 10-11v-3.500"/>',
 "dict": f'<path {A} d="M31 5h7v14l-3.500-3L31 19z"/><path d="M42 5H11a5 5 0 0 0-5 5v28a5 5 0 0 1 5-5h31zM42 33v10H11a5 5 0 0 1-5-5M15 26l5-14 5 14M17 22h6"/>',
 "scales": f'<path {A} d="M3 27h16a8 8 0 0 1-16 0zM29 27h16a8 8 0 0 1-16 0z"/><path d="M24 5v36M14 43h20M9 12h30M11 12 4 27M11 12l7 15M37 12l-7 15M37 12l7 15"/>',
})

# id, address, icon, name, description, language, paid
def S(k, url, ic, name, d, lg="en", paid=False): return dict(k=k, url=url, ic=ic, name=name, d=d, lg=lg, paid=paid)

CATS = [
 ("uni", L("Universitetler", "Universities", "Universitetlar", "Университеты"), [
  S("commonapp", "https://www.commonapp.org", "form", "Common App", L("Bir anketa menen 1000 nan aslam universitetke, tiykarınan AQShqa, arza beriw.", "One form for applying to more than 1,000 universities, mostly in the US.", "Bitta anketa bilan 1000 dan ortiq universitetga, asosan AQSHga, ariza berish.", "Одна анкета для заявок более чем в 1000 университетов, в основном в США.")),
  S("edusa", "https://educationusa.state.gov", "advice", "EducationUSA", L("AQSh húkimetiniń rásmiy másláhát orayı. Ózbekstanda da orayları bar.", "Official US government advice on studying there, with centres in Uzbekistan too.", "AQSH hukumatining rasmiy maslahat markazi. O‘zbekistonda ham markazlari bor.", "Официальные консультации правительства США. Центры есть и в Узбекистане.")),
  S("bigfuture", "https://bigfuture.collegeboard.org", "scope", "BigFuture", L("Universitetlerdi baha, qánigelik hám jer boyınsha izlep, dizim dúziw.", "Search colleges by cost, subject and place, and build your own list.", "Universitetlarni narx, mutaxassislik va joy bo‘yicha qidirib, ro‘yxat tuzish.", "Поиск университетов по цене, специальности и месту, свой список.")),
  S("ucas", "https://www.ucas.com", "tower", "UCAS", L("Ullı Britaniya universitetlerine arza beriw.", "Find courses and apply to universities in the UK.", "Buyuk Britaniya universitetlariga ariza berish.", "Поиск программ и заявки в университеты Великобритании."), paid=True),
  S("germany", "https://www.deutschland.de/en/studying-in-germany", "gate", "Deutschland.de", L("Germaniyada oqıw: baǵdarlamalar, arza beriw hám paydalı keńesler.", "Studying in Germany: programmes, applying and useful tips.", "Germaniyada o‘qish: dasturlar, ariza berish va foydali maslahatlar.", "Учёба в Германии: программы, поступление и полезные советы."), "many"),
  S("korea", "https://www.studyinkorea.go.kr", "pagoda", "Study in Korea", L("Koreya universitetleri, til kursları, viza hám student turmısı.", "Korean universities, language courses, visas and student life.", "Koreya universitetlari, til kurslari, viza va talabalar hayoti.", "Университеты Кореи, языковые курсы, виза и студенческая жизнь."), "many"),
  S("japan", "https://www.studyinjapan.go.jp/en/", "torii", "Study in Japan", L("Yaponiyada oqıw: mektepler, imtixanlar, qárejetler hám stipendiyalar.", "Studying in Japan: schools, exams, costs and scholarships.", "Yaponiyada o‘qish: maktablar, imtihonlar, xarajatlar va stipendiyalar.", "Учёба в Японии: вузы, экзамены, расходы и стипендии.")),
 ]),
 ("grants", L("Stipendiyalar", "Scholarships", "Stipendiyalar", "Стипендии"), [
  S("grants", "https://my.gov.uz/en/life-situations/535", "medal", L("Mámleketlik bilim grantları", "State educational grants", "Davlat ta’lim grantlari", "Государственные гранты"), L("Ózbekstannıń bilim grantları haqqında my.gov.uz maǵlıwmatı.", "What my.gov.uz says about Uzbekistan’s education grants.", "O‘zbekiston ta’lim grantlari haqida my.gov.uz ma’lumoti.", "Сведения my.gov.uz об образовательных грантах Узбекистана."), "many"),
  S("hungary", "https://stipendiumhungaricum.hu", "cap", "Stipendium Hungaricum", L("Vengriyada oqıw ushın mámleketlik stipendiya.", "Government scholarship for studying in Hungary.", "Vengriyada o‘qish uchun davlat stipendiyasi.", "Государственная стипендия для учёбы в Венгрии.")),
  S("turkey", "https://www.turkiyeburslari.gov.tr", "tulip", "Türkiye Bursları", L("Túrkiyada oqıw, jataqxana, medicinalıq qamsızlandırıw hám ay sayınǵı stipendiya.", "Study in Türkiye with housing, health insurance and a monthly stipend.", "Turkiyada o‘qish, yotoqxona, tibbiy sug‘urta va oylik stipendiya.", "Учёба в Турции с общежитием, страховкой и ежемесячной стипендией."), "many"),
 ]),
 ("careers", L("Kásip tańlaw", "Careers", "Kasb tanlash", "Выбор профессии"), [
  S("mynext", "https://www.mynextmove.org", "ways", "My Next Move", L("Sorawlarǵa juwap berip, qızıǵıwshılıǵıńızǵa sáykes kásiplerdi tabıń.", "Answer questions and find jobs that fit your interests.", "Savollarga javob berib, qiziqishingizga mos kasblarni toping.", "Ответьте на вопросы и найдите профессии по своим интересам.")),
  S("onet", "https://www.onetonline.org", "case", "O*NET OnLine", L("Hár bir kásipte ne isleydi, qanday bilim hám kónlikpe kerek.", "What people do in each job, and the knowledge and skills it needs.", "Har bir kasbda nima qilinadi, qanday bilim va ko‘nikma kerak.", "Что делают в каждой профессии, какие знания и навыки нужны.")),
  S("bfcareers", "https://bigfuture.collegeboard.org/explore-careers", "steth", "BigFuture Careers", L("Kásipler hám olar ushın universitette qaysı qánigelikti oqıw kerek.", "Careers, and which subject to study at university for each.", "Kasblar va ular uchun universitetda qaysi mutaxassislikni o‘qish kerak.", "Профессии и специальности, которые для них нужны в университете.")),
 ]),
 ("exams", L("SAT, IELTS hám DTM", "SAT, IELTS and DTM", "SAT, IELTS va DTM", "SAT, IELTS и DTM"), [
  S("sat", "https://satsuite.collegeboard.org/sat/practice-preparation", "laptop", L("SAT rásmiy testleri", "Official SAT practice", "SAT rasmiy testlari", "Официальные тесты SAT"), L("Bluebook baǵdarlamasındaǵı tolıq testler hám sorawlar bankı.", "Full-length tests in the Bluebook app and a question bank.", "Bluebook dasturidagi to‘liq testlar va savollar banki.", "Полные тесты в приложении Bluebook и банк вопросов.")),
  S("khansat", "https://www.khanacademy.org/sat", "steps", "Khan Academy SAT", L("College Board penen birge islengen, jeke reje menen tayarlıq.", "Made together with the College Board: practice with your own plan.", "College Board bilan birga ishlangan, shaxsiy reja bilan tayyorgarlik.", "Создано вместе с College Board: подготовка по личному плану.")),
  S("schoolhouse", "https://schoolhouse.world/sat-bootcamp", "table", "Schoolhouse.world", L("Kishi toparlarda biypul SAT sabaqları, sabaqtı teńles oqıwshılar ótedi.", "Free SAT lessons in small groups, taught by other students.", "Kichik guruhlarda bepul SAT darslari, darsni tengdosh o‘quvchilar o‘tadi.", "Бесплатные занятия по SAT в малых группах, ведут сверстники.")),
  S("ielts", "https://ielts.org/take-a-test/preparation-resources/sample-test-questions", "phones", L("IELTS test úlgileri", "IELTS sample questions", "IELTS test namunalari", "Примеры заданий IELTS"), L("Tıńlaw, oqıw, jazıw hám sóylew boyınsha rásmiy tapsırmalar.", "Official tasks for listening, reading, writing and speaking.", "Tinglash, o‘qish, yozish va gapirish bo‘yicha rasmiy topshiriqlar.", "Официальные задания по аудированию, чтению, письму и речи.")),
  S("duolingo", "https://englishtest.duolingo.com", "timer", "Duolingo English Test", L("Úyden tapsırılatuǵın inglis tili imtixanı, nátiyjesi shama menen 2 kúnde.", "An English exam you take at home, with results in about two days.", "Uydan topshiriladigan ingliz tili imtihoni, natijasi taxminan 2 kunda.", "Экзамен по английскому из дома, результат примерно за 2 дня."), paid=True),
  S("uzbmb", "https://my.uzbmb.uz/", "target", "my.uzbmb.uz", L("DTM: universitetke arza, diagnostikalıq test, ruxsatnama hám nátiyjeler.", "DTM: university applications, diagnostic tests, permits and results.", "DTM: universitetga ariza, diagnostik test, ruxsatnoma va natijalar.", "DTM: заявка в вуз, диагностический тест, пропуск и результаты."), "uzru"),
 ]),
 ("english", L("Inglis tili", "English", "Ingliz tili", "Английский язык"), [
  S("leteens", "https://learnenglishteens.britishcouncil.org", "abc", "LearnEnglish Teens", L("Óspirimler ushın videolar, oqıw tekstleri hám grammatika.", "Videos, reading and grammar made for teenagers.", "O‘smirlar uchun videolar, o‘qish matnlari va grammatika.", "Видео, тексты и грамматика для подростков.")),
  S("learnenglish", "https://learnenglish.britishcouncil.org", "cup", "LearnEnglish", L("British Council shınıǵıwları A1 den C1 ge shekem, biypul dáreje testi menen.", "British Council practice from beginner to advanced, with a free level test.", "British Council mashqlari boshlang‘ichdan yuqorigacha, bepul daraja testi bilan.", "Упражнения British Council от начального до высокого уровня и тест.")),
  S("cambridge", "https://www.cambridgeenglish.org/learning-english/", "speech", "Cambridge English", L("175 biypul shınıǵıw hám dárejeńizdi anıqlaytuǵın qısqa test.", "175 free activities and a quick test to find your level.", "175 ta bepul mashq va darajangizni aniqlaydigan qisqa test.", "175 бесплатных упражнений и короткий тест на уровень.")),
  S("write", "https://writeandimprove.com/", "pen", "Write & Improve", L("Esse jazasız, sayt qátelerin birden kórsetedi. IELTS ushın júdá paydalı.", "Write a text and see your mistakes at once. Very useful for IELTS.", "Insho yozasiz, sayt xatolarini darhol ko‘rsatadi. IELTS uchun juda foydali.", "Пишете текст, сайт сразу показывает ошибки. Очень полезно для IELTS.")),
  S("owl", "https://owl.purdue.edu", "quote", "Purdue OWL", L("Akademiyalıq jazıw qaǵıydaları: esse, dáreklerge silteme, rezyume.", "Rules of academic writing: essays, citing sources, CVs.", "Akademik yozish qoidalari: insho, manbalarga havola, rezyume.", "Правила академического письма: эссе, ссылки на источники, резюме.")),
  S("quizlet", "https://quizlet.com", "cards", "Quizlet", L("Sózlerdi kartochkalar menen yadlaw. Óz toplamıńızdı da dúze alasız.", "Learn words with flashcards, and make your own sets.", "So‘zlarni kartochkalar bilan yodlash. O‘z to‘plamingizni ham tuza olasiz.", "Слова по карточкам. Можно создавать свои наборы."), "many", True),
 ]),
 ("maths", L("Matematika", "Maths", "Matematika", "Математика"), [
  S("khan", "https://www.khanacademy.org", "board", "Khan Academy", L("Baslanǵıshtan joqarı matematikaǵa shekem video sabaq hám shınıǵıwlar.", "Video lessons and exercises from basic to higher maths.", "Boshlang‘ichdan oliy matematikagacha video dars va mashqlar.", "Видеоуроки и упражнения от основ до высшей математики."), "many"),
  S("geogebra", "https://www.geogebra.org", "compass", "GeoGebra", L("Geometriya, grafik hám 3D figuralardı ekranda qurıw.", "Build geometry, graphs and 3D shapes on the screen.", "Geometriya, grafik va 3D shakllarni ekranda qurish.", "Геометрия, графики и объёмные фигуры на экране."), "many"),
  S("desmos", "https://www.desmos.com/calculator", "curve", "Desmos", L("Grafik kalkulyator. SAT testiniń ishinde de usı kalkulyator bar.", "A graphing calculator. The digital SAT has the same one inside.", "Grafik kalkulyator. SAT testining ichida ham shu kalkulyator bor.", "Графический калькулятор. Такой же встроен в цифровой SAT."), "many"),
  S("nrich", "https://nrich.maths.org/", "puzzle", "NRICH", L("Kembridj universitetiniń oylandıratuǵın máseleleri.", "Problems that make you think, from the University of Cambridge.", "Kembrij universitetining o‘ylantiradigan masalalari.", "Задачи на размышление от Кембриджского университета.")),
  S("wolfram", "https://www.wolframalpha.com", "sigma", "Wolfram Alpha", L("Teńleme jazsańız, juwabın esaplaydı. Juwabıńızdı tekseriw ushın jaqsı.", "Type an equation and it works out the answer. Good for checking yourself.", "Tenglama yozsangiz, javobini hisoblaydi. O‘zingizni tekshirish uchun yaxshi.", "Введите уравнение и получите ответ. Удобно для самопроверки."), paid=True),
  S("euler", "https://www.projecteuler.net/", "graph", "Project Euler", L("Matematika hám programmalastırıw birge kerek bolatuǵın máseleler.", "Problems that need maths and coding together.", "Matematika va dasturlash birga kerak bo‘ladigan masalalar.", "Задачи, где нужны и математика, и программирование.")),
 ]),
 ("science", L("Tábiyiy pánler", "Science", "Tabiiy fanlar", "Естественные науки"), [
  S("phet", "https://phet.colorado.edu/uz/", "magnet", "PhET", L("Fizika, ximiya hám biologiya tájiriybelerin ekranda islew.", "Do physics, chemistry and biology experiments on the screen.", "Fizika, kimyo va biologiya tajribalarini ekranda bajarish.", "Опыты по физике, химии и биологии на экране."), "uz"),
  S("physics", "https://www.physicsclassroom.com", "pendulum", "The Physics Classroom", L("Fizika temaları ápiwayı tilde, interaktiv shınıǵıwlar menen.", "Physics topics in plain words, with interactive exercises.", "Fizika mavzulari sodda tilda, interaktiv mashqlar bilan.", "Темы физики простыми словами и интерактивные задания."), paid=True),
  S("ptable", "https://ptable.com", "cell", "Ptable", L("Janlı Mendeleev kestesi: elementti bassańız, qásiyetleri shıǵadı.", "A live periodic table: press an element to see its properties.", "Jonli Mendeleyev jadvali: elementni bossangiz, xossalari chiqadi.", "Живая таблица Менделеева: нажмите элемент, чтобы увидеть свойства."), "many"),
  S("bio", "https://www.biointeractive.org", "dna", "BioInteractive", L("Biologiya boyınsha filmler, animaciyalar hám haqıyqıy maǵlıwmatlar.", "Biology films, animations and real research data.", "Biologiya bo‘yicha filmlar, animatsiyalar va haqiqiy ma’lumotlar.", "Фильмы, анимации и реальные данные по биологии.")),
  S("eyes", "https://eyes.nasa.gov/apps/solar-system/", "planet", "NASA Eyes", L("Quyash sistemasınıń 3D modeli: planetalar hám kosmos apparatları.", "A 3D model of the Solar System with planets and spacecraft.", "Quyosh sistemasining 3D modeli: sayyoralar va kosmik apparatlar.", "Трёхмерная модель Солнечной системы: планеты и аппараты.")),
  S("stellarium", "https://stellarium-web.org/", "stars", "Stellarium", L("Búgin keshte Kegeyli aspanında qaysı juldızlar bar ekenin kóriń.", "See which stars are over Kegeyli tonight.", "Bugun kechqurun Kegeyli osmonida qaysi yulduzlar borligini ko‘ring.", "Посмотрите, какие звёзды сегодня вечером над Кегейли.")),
  S("zooniverse", "https://www.zooniverse.org", "lens", "Zooniverse", L("Haqıyqıy ilimpazlarǵa járdem beriń: súwretlerdi kórip, jobaǵa úles qosıń.", "Help real scientists: look at pictures and take part in research.", "Haqiqiy olimlarga yordam bering: rasmlarni ko‘rib, loyihaga hissa qo‘shing.", "Помогите настоящим учёным: разбирайте снимки и участвуйте в исследованиях.")),
 ]),
 ("code", L("Texnologiya hám robotlar", "Technology and robotics", "Texnologiya va robotlar", "Технологии и роботы"), [
  S("scratch", "https://scratch.mit.edu", "blocks", "Scratch", L("Bloklardan oyın hám multfilm jasaw. Baslawshılar ushın eń jaqsı birinshi qádem.", "Make games and cartoons from blocks. The best first step.", "Bloklardan o‘yin va multfilm yasash. Boshlovchilar uchun eng yaxshi birinchi qadam.", "Игры и мультфильмы из блоков. Лучший первый шаг."), "many"),
  S("cs50", "https://cs50.harvard.edu/x/", "term", "CS50", L("Garvard universitetiniń informatikaǵa kirisiw kursı, 11 hápte.", "Harvard’s introduction to computer science, 11 weeks.", "Garvard universitetining informatikaga kirish kursi, 11 hafta.", "Введение в информатику от Гарварда, 11 недель."), paid=True),
  S("fcc", "https://www.freecodecamp.org", "brackets", "freeCodeCamp", L("Sayt jasaw hám Python: sabaqlar, jobalar hám biypul sertifikatlar.", "Web development and Python: lessons, projects and free certificates.", "Sayt yasash va Python: darslar, loyihalar va bepul sertifikatlar.", "Создание сайтов и Python: уроки, проекты и бесплатные сертификаты.")),
  S("kaggle", "https://www.kaggle.com/learn", "chart", "Kaggle Learn", L("Python hám maǵlıwmatlar analizi boyınsha qısqa kurslar.", "Short courses in Python and data analysis.", "Python va ma’lumotlar tahlili bo‘yicha qisqa kurslar.", "Короткие курсы по Python и анализу данных.")),
  S("elements", "https://www.elementsofai.com", "net", "Elements of AI", L("Jasalma intellekt degen ne: Xelsinki universitetiniń kursı, kodsız.", "What AI is: a University of Helsinki course with no coding needed.", "Sun’iy intellekt nima: Xelsinki universiteti kursi, kodsiz.", "Что такое ИИ: курс Хельсинкского университета, без кода.")),
  S("tinkercad", "https://www.tinkercad.com", "cube", "Tinkercad", L("3D model sızıw hám elektron sxemalardı sınap kóriw.", "Draw 3D models and try out electronic circuits.", "3D model chizish va elektron sxemalarni sinab ko‘rish.", "Трёхмерные модели и проба электронных схем."), "many"),
  S("vexvr", "https://vr.vex.com", "robot", "VEXcode VR", L("Virtual robotqa kod jazıw. Haqıyqıy robot kerek emes, brauzer jetedi.", "Write code for a virtual robot. No real robot needed, only a browser.", "Virtual robotga kod yozish. Haqiqiy robot kerak emas, brauzer yetadi.", "Пишите код для виртуального робота. Настоящий не нужен, хватит браузера.")),
  S("first", "https://www.firstinspires.org", "gear", "FIRST", L("Mektep komandaları ushın xalıqaralıq robototexnika jarısları.", "International robotics competitions for school teams.", "Maktab jamoalari uchun xalqaro robototexnika musobaqalari.", "Международные соревнования по робототехнике для школьных команд."), paid=True),
  S("vex", "https://www.vexrobotics.com", "wheel", "VEX Robotics", L("Robot jıynaqları hám sabaqları, jarıslarǵa tayarlıq.", "Robot kits and lessons, and getting ready for competitions.", "Robot to‘plamlari va darslari, musobaqalarga tayyorgarlik.", "Наборы роботов и уроки, подготовка к соревнованиям."), paid=True),
 ]),
 ("olymp", L("Olimpiadalar", "Olympiads", "Olimpiadalar", "Олимпиады"), [
  S("imo", "https://www.imo-official.org", "trophy", L("IMO máseleleri", "IMO problems", "IMO masalalari", "Задачи IMO"), L("Xalıqaralıq matematika olimpiadasınıń barlıq jıllardaǵı máseleleri.", "Problems of the International Mathematical Olympiad from every year.", "Xalqaro matematika olimpiadasining barcha yillardagi masalalari.", "Задачи Международной математической олимпиады за все годы."), "many"),
  S("aops", "https://artofproblemsolving.com", "pi", "Art of Problem Solving", L("Olimpiada matematikası: forum, wiki hám Alcumus shınıǵıwları.", "Olympiad maths: a forum, a wiki and Alcumus practice.", "Olimpiada matematikasi: forum, wiki va Alcumus mashqlari.", "Олимпиадная математика: форум, вики и тренажёр Alcumus."), paid=True),
  S("codeforces", "https://codeforces.com", "podium", "Codeforces", L("Programmalastırıw jarısları hápte sayın derlik ótedi, reyting beredi.", "Coding contests almost every week, with a rating.", "Dasturlash musobaqalari deyarli har hafta, reyting beradi.", "Соревнования по программированию почти каждую неделю, с рейтингом."), "ruen"),
  S("cses", "https://cses.fi/problemset/", "route", "CSES Problem Set", L("Informatika olimpiadasına tayarlıq: ápiwayıdan qıyınǵa qaray máseleler.", "Practice for informatics olympiads: problems from easy to hard.", "Informatika olimpiadasiga tayyorgarlik: oddiydan qiyinga masalalar.", "Подготовка к олимпиадам по информатике: задачи от простых к сложным.")),
  S("cemc", "https://cemc.uwaterloo.ca", "exam", "CEMC Waterloo", L("Kanada matematika hám informatika tańlawlarınıń ótken jıllardaǵı variantları.", "Past papers of Canadian maths and computing contests.", "Kanada matematika va informatika tanlovlarining o‘tgan yillardagi variantlari.", "Варианты прошлых лет канадских конкурсов по математике и информатике.")),
 ]),
 ("courses", L("Kurslar hám videolar", "Courses and videos", "Kurslar va videolar", "Курсы и видео"), [
  S("mit", "https://ocw.mit.edu", "lectern", "MIT OpenCourseWare", L("MIT universitetiniń lekciyaları, konspektleri hám imtixanları, dizimnen ótpey.", "MIT lectures, notes and exams, with no sign-up.", "MIT universitetining ma’ruzalari, konspektlari va imtihonlari, ro‘yxatdan o‘tmasdan.", "Лекции, конспекты и экзамены MIT, без регистрации.")),
  S("edx", "https://www.edx.org", "window", "edX", L("Garvard, MIT hám basqa universitetlerdiń onlayn kursları.", "Online courses from Harvard, MIT and other universities.", "Garvard, MIT va boshqa universitetlarning onlayn kurslari.", "Онлайн-курсы Гарварда, MIT и других университетов."), paid=True),
  S("coursera", "https://www.coursera.org", "cert", "Coursera", L("Universitet hám kompaniyalardıń kursları, sertifikat alıw múmkin.", "Courses from universities and companies, with certificates.", "Universitet va kompaniyalarning kurslari, sertifikat olish mumkin.", "Курсы университетов и компаний, можно получить сертификат."), "many", True),
  S("teded", "https://ed.ted.com", "screen", "TED-Ed", L("Bes minutlıq animaciyalı sabaqlar, hár qıylı temalarda.", "Animated lessons of about five minutes on every topic.", "Besh daqiqalik animatsion darslar, turli mavzularda.", "Анимационные уроки минут на пять на любые темы.")),
  S("crash", "https://www.youtube.com/@crashcourse", "clap", "Crash Course", L("Biologiya, ximiya, tariyx hám ekonomika boyınsha video kurslar, YouTube ta.", "Video courses in biology, chemistry, history and economics, on YouTube.", "Biologiya, kimyo, tarix va iqtisodiyot bo‘yicha video kurslar, YouTube da.", "Видеокурсы по биологии, химии, истории и экономике на YouTube.")),
  S("nasaplus", "https://plus.nasa.gov", "rocket", "NASA+", L("Kosmos haqqında filmler hám raketa ushırıwdıń tikkeley efirleri.", "Space films and live rocket launches.", "Koinot haqida filmlar va raketa uchirishning jonli efirlari.", "Фильмы о космосе и прямые трансляции запусков.")),
 ]),
 ("books", L("Kitaplar hám bilim", "Books and reference", "Kitoblar va ma’lumot", "Книги и справочники"), [
  S("openstax", "https://openstax.org/subjects", "book", "OpenStax", L("Universitet dárejesindegi sabaqlıqlar, PDF te biypul.", "University-level textbooks, free as PDF.", "Universitet darajasidagi darsliklar, PDF da bepul.", "Учебники университетского уровня, бесплатно в PDF.")),
  S("openlibrary", "https://openlibrary.org", "card", "Open Library", L("Millionlap kitaptı onlayn alıp oqıw.", "Borrow and read millions of books online.", "Millionlab kitobni onlayn olib o‘qish.", "Миллионы книг для чтения онлайн.")),
  S("gutenberg", "https://www.gutenberg.org", "quill", "Project Gutenberg", L("80 mıńǵa jaqın klassikalıq kitap, dizimnen ótpey.", "Almost 80,000 classic books, with no sign-up.", "80 mingga yaqin mumtoz kitob, ro‘yxatdan o‘tmasdan.", "Почти 80 тысяч классических книг, без регистрации.")),
  S("archive", "https://archive.org", "box", "Internet Archive", L("Eski kitaplar, jurnallar, filmler hám saytlardıń arxivi.", "An archive of old books, magazines, films and websites.", "Eski kitoblar, jurnallar, filmlar va saytlar arxivi.", "Архив старых книг, журналов, фильмов и сайтов.")),
  S("scholar", "https://scholar.google.com", "glasses", "Google Scholar", L("Ilimiy maqalalardı izlew. Joba hám referat ushın isenimli derek.", "Search research papers. A reliable source for projects.", "Ilmiy maqolalarni qidirish. Loyiha va referat uchun ishonchli manba.", "Поиск научных статей. Надёжный источник для проектов."), "many"),
  S("owid", "https://ourworldindata.org", "globe", "Our World in Data", L("Dúnya haqqında sanlar hám grafikler: densawlıq, energiya, bilim.", "The world in numbers and charts: health, energy, education.", "Dunyo haqida raqamlar va grafiklar: sog‘liq, energiya, ta’lim.", "Мир в цифрах и графиках: здоровье, энергия, образование.")),
 ]),
 ("culture", L("Qaraqalpaqstan hám mádeniyat", "Karakalpakstan and culture", "Qoraqalpog‘iston va madaniyat", "Каракалпакстан и культура"), [
  S("kaawiki", "https://kaa.wikipedia.org", "yurt", L("Qaraqalpaqsha Wikipediya", "Karakalpak Wikipedia", "Qoraqalpoqcha Vikipediya", "Каракалпакская Википедия"), L("Ana tilimizde 100 mıńnan aslam maqala. Ózińiz de jaza alasız.", "More than 100,000 articles in our language. You can write too.", "Qoraqalpoq tilida 100 mingdan ortiq maqola. O‘zingiz ham yoza olasiz.", "Более 100 тысяч статей на каракалпакском. Можно писать и самому."), "kaa"),
  S("kaawikt", "https://kaa.wiktionary.org", "dict", L("Qaraqalpaqsha Wikisózlik", "Karakalpak Wiktionary", "Qoraqalpoqcha Vikilug‘at", "Каракалпакский Викисловарь"), L("Qaraqalpaq tiliniń ashıq sózligi. Oǵan sóz qosıwǵa boladı.", "An open dictionary of the Karakalpak language that anyone can add to.", "Qoraqalpoq tilining ochiq lug‘ati. Unga so‘z qo‘shish mumkin.", "Открытый словарь каракалпакского языка. В него можно добавлять слова."), "kaa"),
  S("folkways", "https://folkways.si.edu/uzbekistan-musical-traditions-of-the-karakalpaks/world/music/album/smithsonian", "dutar", L("Qaraqalpaq muzıkası", "Karakalpak music", "Qoraqalpoq musiqasi", "Каракалпакская музыка"), L("UNESCO toplamı: 2000-jılı jazıp alınǵan dástanlar, háyyiwler hám namalar.", "A UNESCO album recorded in 2000: epics, lullabies and folk tunes.", "UNESCO to‘plami: 2000-yilda yozib olingan dostonlar, allalar va kuylar.", "Альбом ЮНЕСКО, записанный в 2000 году: эпос, колыбельные и мелодии."), paid=True),
  S("savitsky", "https://karakalpakstan.travel/en/savitsky-museum", "easel", L("Savickiy muzeyi", "Savitsky Museum", "Savitskiy muzeyi", "Музей Савицкого"), L("Nókistegi dúnyaǵa belgili kórkem óner muzeyi haqqında.", "About the world-famous art museum in Nukus.", "Nukusdagi dunyoga mashhur san’at muzeyi haqida.", "О всемирно известном музее искусств в Нукусе.")),
  S("arts", "https://artsandculture.google.com", "frame", "Google Arts & Culture", L("2000 nan aslam muzeydiń kórgizbelerin úyden kóriw.", "Visit exhibitions of more than 2,000 museums from home.", "2000 dan ortiq muzey ko‘rgazmalarini uydan ko‘rish.", "Выставки более чем 2000 музеев, не выходя из дома."), "many"),
  S("imslp", "https://imslp.org", "notes", "IMSLP", L("Klassikalıq muzıka notalarınıń úlken kitapxanası.", "A huge library of classical sheet music.", "Mumtoz musiqa notalarining katta kutubxonasi.", "Огромная библиотека нот классической музыки."), "many"),
 ]),
 ("state", L("Mámleketlik xızmetler", "Government services", "Davlat xizmatlari", "Государственные сервисы"), [
  S("mygov", "https://my.gov.uz", "gov", "my.gov.uz", L("Anıqlama, arza hám basqa mámleketlik xızmetler onlayn.", "Certificates, applications and other state services online.", "Ma’lumotnoma, ariza va boshqa davlat xizmatlari onlayn.", "Справки, заявления и другие госуслуги онлайн."), "many"),
  S("ariza", "https://ariza.piima.uz", "school", "ariza.piima.uz", L("Prezident hám qánigelestirilgen mekteplerge qabıllaw arzası.", "Applications to presidential and specialized schools.", "Prezident va ixtisoslashtirilgan maktablarga qabul arizasi.", "Заявки в президентские и специализированные школы."), "uzru"),
  S("lex", "https://lex.uz", "scales", "Lex.uz", L("Ózbekstan nızamlarınıń rásmiy toplamı.", "The official collection of Uzbekistan’s laws.", "O‘zbekiston qonunlarining rasmiy to‘plami.", "Официальное собрание законов Узбекистана."), "many"),
 ]),
]
BY = {s["k"]: s for _, _, ss in CATS for s in ss}
COUNT = len(BY)
assert COUNT == sum(len(c[2]) for c in CATS)

GOALS = [
 ("us", L("AQShta oqıw", "Study in the US", "AQSHda o‘qish", "Учиться в США"), [
  ("edusa", L("Qabıllaw qalay ótetuǵının oqıń", "Read how admission works", "Qabul qanday o‘tishini o‘qing", "Прочитайте, как проходит приём")),
  ("bigfuture", L("Ózińizge sáykes 8–10 universitet tańlań", "Pick 8–10 universities that suit you", "O‘zingizga mos 8–10 universitet tanlang", "Выберите 8–10 подходящих университетов")),
  ("sat", L("SAT testine tayarlanıń", "Prepare for the SAT", "SAT testiga tayyorlaning", "Подготовьтесь к SAT")),
  ("commonapp", L("Arzanı toltırıp jiberiń", "Fill in and send the application", "Arizani to‘ldirib yuboring", "Заполните и отправьте заявку"))]),
 ("ielts", L("IELTS ballın kóteriw", "Raise my IELTS score", "IELTS balini oshirish", "Поднять балл IELTS"), [
  ("cambridge", L("Dárejeńizdi anıqlań", "Find your level", "Darajangizni aniqlang", "Определите свой уровень")),
  ("learnenglish", L("Eń ázzi bóliminizdi hár kúni shınıqtırıń", "Practise your weakest skill every day", "Eng kuchsiz bo‘limingizni har kuni mashq qiling", "Каждый день тренируйте слабое место")),
  ("write", L("Háptesine eki esse jazıp, qátelerdi dúzetiń", "Write two essays a week and fix the mistakes", "Haftasiga ikki insho yozib, xatolarni tuzating", "Пишите два эссе в неделю и исправляйте ошибки")),
  ("ielts", L("Rásmiy tapsırmalardı waqıt penen islep kóriń", "Do the official tasks against the clock", "Rasmiy topshiriqlarni vaqt bilan bajarib ko‘ring", "Выполните официальные задания на время"))]),
 ("sat", L("SATqa tayarlıq", "Prepare for the SAT", "SATga tayyorgarlik", "Подготовка к SAT"), [
  ("sat", L("Bluebookta bir tolıq test islep, ballıńızdı kóriń", "Do one full test in Bluebook to see your score", "Bluebookda bitta to‘liq test ishlab, balingizni ko‘ring", "Пройдите полный тест в Bluebook и узнайте балл")),
  ("khansat", L("Qáte ketken temalardı oqıń", "Study the topics you got wrong", "Xato ketgan mavzularni o‘rganing", "Изучите темы, где были ошибки")),
  ("schoolhouse", L("Toparǵa qosılıp, basqalar menen tayarlanıń", "Join a group and prepare with others", "Guruhga qo‘shilib, boshqalar bilan tayyorlaning", "Вступите в группу и готовьтесь вместе"))]),
 ("career", L("Kásip tańlaw", "Choose a career", "Kasb tanlash", "Выбрать профессию"), [
  ("mynext", L("Qızıǵıwshılıqlar testinen ótiń", "Take the interests test", "Qiziqishlar testidan o‘ting", "Пройдите тест на интересы")),
  ("onet", L("Unaǵan 3 kásiptiń kúndelikli jumısın oqıń", "Read what people do in 3 jobs you like", "Yoqqan 3 kasbning kundalik ishini o‘qing", "Прочитайте о 3 профессиях, которые понравились")),
  ("bfcareers", L("Qaysı qánigelikti oqıw kerekligin bilip alıń", "Find out what to study for it", "Qaysi mutaxassislikni o‘qish kerakligini bilib oling", "Узнайте, на кого для этого учиться"))]),
 ("money", L("Stipendiya tabıw", "Find a scholarship", "Stipendiya topish", "Найти стипендию"), [
  ("grants", L("Ózbekstannıń óz grantlarınan baslań", "Start with Uzbekistan’s own grants", "O‘zbekistonning o‘z grantlaridan boshlang", "Начните с грантов Узбекистана")),
  ("turkey", L("Túrkiya shártlerin hám múddetin tekseriń", "Check Türkiye’s rules and deadline", "Turkiya shartlari va muddatini tekshiring", "Проверьте условия и сроки Турции")),
  ("hungary", L("Vengriya baǵdarlamaların kóriń", "Look at Hungary’s programmes", "Vengriya dasturlarini ko‘ring", "Посмотрите программы Венгрии")),
  ("japan", L("Yaponiya stipendiyaların oqıń", "Read about scholarships for Japan", "Yaponiya stipendiyalarini o‘qing", "Прочитайте о стипендиях Японии"))]),
 ("code", L("Kod jazıwdı úyreniw", "Learn to code", "Kod yozishni o‘rganish", "Научиться писать код"), [
  ("scratch", L("Birinshi oyınıńızdı bloklardan jasań", "Make your first game from blocks", "Birinchi o‘yiningizni bloklardan yasang", "Сделайте первую игру из блоков")),
  ("fcc", L("Óz saytıńızdı yamasa Python baǵdarlamasın jazıń", "Write your own website or a Python program", "O‘z saytingizni yoki Python dasturini yozing", "Напишите свой сайт или программу на Python")),
  ("cs50", L("Garvard kursın tolıq ótiń", "Take the whole Harvard course", "Garvard kursini to‘liq o‘ting", "Пройдите весь курс Гарварда")),
  ("codeforces", L("Jarısta kúshińizdi sınań", "Test yourself in a contest", "Musobaqada kuchingizni sinang", "Проверьте себя на соревновании"))]),
 ("olymp", L("Matematika olimpiadası", "Maths olympiads", "Matematika olimpiadasi", "Олимпиада по математике"), [
  ("nrich", L("Qızıqlı máselelerden baslań", "Start with interesting problems", "Qiziqarli masalalardan boshlang", "Начните с интересных задач")),
  ("cemc", L("Ótken jıllardaǵı variantlardı sheshiń", "Solve papers from past years", "O‘tgan yillardagi variantlarni yeching", "Решите варианты прошлых лет")),
  ("aops", L("Sheshiw usılların forumda talqılań", "Discuss methods in the forum", "Yechish usullarini forumda muhokama qiling", "Обсудите методы на форуме")),
  ("imo", L("Eń qıyın máselelerge ótiń", "Move on to the hardest problems", "Eng qiyin masalalarga o‘ting", "Переходите к самым трудным задачам"))]),
]


def _n(x, i): return x if isinstance(x, str) else x[i]
def _svg(k, s=44): return f'<svg viewBox="0 0 48 48" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[k]}</svg>'
def host(u): return u.split("//")[-1].split("/")[0].removeprefix("www.")


def _row(i, s):
    n = _n(s["name"], i); tail = ", ".join([LG[s["lg"]][i]] + ([T["paid"][i]] if s["paid"] else []))
    return (f'<li data-q="{e(" ".join([n, host(s["url"]), s["d"][i], _n(s["name"], 1)]))}" data-l="{s["lg"]}"><a href="{e(s["url"])}" target="_blank" rel="noopener">{_svg(s["ic"])}<span class="ws-t"><b>{e(n)}</b><span>{e(s["d"][i])}</span>'
            f'<small>{e(host(s["url"]))}<br>{e(tail)}</small><span class="ws-sr"> ({e(RS.NEW[i])})</span></span></a></li>')


def body(i, links=()):
    """links = [(address, name)] pages of our own site shown under the list."""
    goals = "".join(f'<button type="button" role="tab" id="ws-g-{k}" aria-controls="ws-gp-{k}" aria-selected="{"false" if n else "true"}" tabindex="{-1 if n else 0}">{e(name[i])}</button>' for n, (k, name, _) in enumerate(GOALS))
    panes = "".join(f'<div class="ws-gp" id="ws-gp-{k}"><h3>{e(name[i])}</h3><ol>' + "".join(
        f'<li><a href="{e(BY[s]["url"])}" target="_blank" rel="noopener">{_svg(BY[s]["ic"], 40)}<span><b>{e(txt[i])}</b><span>{e(_n(BY[s]["name"], i))}</span><span class="ws-sr"> ({e(RS.NEW[i])})</span></span></a></li>' for s, txt in steps) + '</ol></div>' for k, name, steps in GOALS)
    nav = "".join(f'<a href="#ws-{k}">{e(name[i])}</a>' for k, name, _ in CATS)
    secs = "".join(f'<section class="ws-c" id="ws-{k}" aria-labelledby="ws-h-{k}"><h3 id="ws-h-{k}">{e(name[i])}</h3><ul>{"".join(_row(i, s) for s in ss)}</ul></section>' for k, name, ss in CATS)
    own = " ".join(f'<a href="{e(h)}">{e(n)}</a>' for h, n in links); ownp = f'<p><b>{e(T["own"][i])}:</b> {own}</p>' if own else ""
    return (f'{CSS}<div class="ws"><section class="ws-goal" aria-labelledby="ws-gh"><div class="ws-gl"><h2 id="ws-gh">{e(T["goal"][i])}</h2><p>{e(T["goalp"][i])}</p><div class="ws-gs" role="tablist" aria-labelledby="ws-gh" hidden>{goals}</div></div><div class="ws-gr">{panes}</div></section>'
            f'<div class="ws-top"><h2>{e(T["all"][i])} <small id="ws-n" aria-live="polite">{COUNT}</small></h2><div class="ws-f" hidden><label class="ws-in"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><input type="search" id="ws-q" placeholder="{e(T["find"][i])}" aria-label="{e(T["find"][i])}" autocomplete="off"></label>'
            f'<label class="ws-sw"><input type="checkbox" id="ws-l"><i aria-hidden="true"></i><span>{e(T["noen"][i])}</span></label></div></div>'
            f'<nav class="ws-nav" aria-label="{e(T["all"][i])}">{nav}</nav>{secs}<p class="ws-none" id="ws-none" role="status" hidden>{e(T["none"][i])}</p>'
            f'<div class="ws-end">{ownp}<p>{e(T["note"][i])}</p></div></div><script>{JS}</script>')


JS = r"""(function(){var $=function(i){return document.getElementById(i)},w=document.querySelector('.ws'),bar=w.querySelector('.ws-gs'),B=[].slice.call(bar.children),P=[].slice.call(w.querySelectorAll('.ws-gp'));
function show(k,f){B.forEach(function(b,j){var on=j===k;b.setAttribute('aria-selected',on);b.tabIndex=on?0:-1;P[j].classList.toggle('ws-off',!on)});if(f)B[k].focus()}
P.forEach(function(p,j){p.setAttribute('role','tabpanel');p.setAttribute('aria-labelledby',B[j].id)});
B.forEach(function(b,k){b.onclick=function(){show(k)};b.onkeydown=function(ev){var n={ArrowRight:k+1,ArrowDown:k+1,ArrowLeft:k-1,ArrowUp:k-1,Home:0,End:B.length-1}[ev.key];if(n===undefined)return;ev.preventDefault();show((n+B.length)%B.length,1)}});
bar.hidden=false;w.classList.add('ws-on');show(0);w.querySelector('.ws-f').hidden=false;
/* letters without marks, so that "matematika", "Qaraqalpaq" and "qaraqalpaq muzikasi" all work */
function norm(s){return s.toLowerCase().replace(/ı/g,'i').normalize('NFD').replace(/[\u0300-\u036f‘’'`]/g,'')}
var R=[].slice.call(w.querySelectorAll('.ws-c li')).map(function(l){return{l:l,q:norm(l.dataset.q),c:norm(l.closest('section').querySelector('h3').textContent),en:l.dataset.l==='en'}}),C=[].slice.call(w.querySelectorAll('.ws-c')),N=[].slice.call(w.querySelectorAll('.ws-nav a'));
function run(){var W=norm($('ws-q').value).split(/\s+/).filter(Boolean),no=$('ws-l').checked,n=0;R.forEach(function(r){var ok=!(no&&r.en)&&W.every(function(x){return(r.q+' '+r.c).indexOf(x)>=0});r.l.hidden=!ok;if(ok)n++});
C.forEach(function(c,j){c.hidden=!c.querySelector('li:not([hidden])');N[j].hidden=c.hidden});$('ws-n').textContent=n;$('ws-none').hidden=n>0}
$('ws-q').addEventListener('input',run);$('ws-l').addEventListener('change',run);if($('ws-q').value||$('ws-l').checked)run()})()"""

CSS = """<style>
.ws{--rf:light-dark(#f4dfa9,#3b3420);--rfi:light-dark(#5a3d00,#f0d48a);--rl:light-dark(#e0ddd3,#22373f)}
.ws h2,.ws h3,.ws p{margin:0}.ws ol,.ws ul{list-style:none;margin:0;padding:0}.ws [hidden]{display:none!important}
.ws-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.ws-goal{display:grid;grid-template-columns:minmax(260px,.8fr) 1.2fr;border-radius:22px;background:var(--rf);color:light-dark(#0e1b24,#e9f1f3)}
.ws-gl{padding:34px 0 34px 34px}.ws-gl h2{font-size:clamp(28px,3.4vw,40px);line-height:1.05}.ws-gl>p{margin:10px 28px 22px 0;color:var(--rfi)}
.ws-gs{display:grid}.ws-gs button{width:100%;box-sizing:border-box;min-height:50px;padding:10px 20px;margin:0;border:0;border-radius:12px 0 0 12px;background:none;color:inherit;font:600 17px/1.25 Inter,sans-serif;text-align:left;cursor:pointer}
.ws-gs button:hover{background:light-dark(#efd592,#4a4128)}.ws-gs button[aria-selected=true]{background:var(--card);font-weight:700}.ws-gs button:focus-visible{outline:3px solid var(--ink);outline-offset:-4px}
.ws-gr{display:grid;margin:12px 12px 12px 0;padding:14px 34px;border-radius:14px;background:var(--card);color:var(--ink);align-content:center}
.ws-gp{padding:12px 0}.ws-on .ws-gp{grid-area:1/1}.ws-on .ws-gp h3{display:none}.ws-on .ws-off{visibility:hidden}
.ws-gp ol{counter-reset:s}.ws-gp li{counter-increment:s;position:relative;padding-left:54px}
.ws-gp li::before{content:counter(s);position:absolute;left:0;top:16px;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:#f2b230;color:#0e1b24;font:800 17px "Inter Tight",Inter,sans-serif}
.ws-gp li:not(:last-child)::after{content:"";position:absolute;left:16px;top:50px;bottom:-16px;border-left:2px solid #f2b230}
.ws-gp a{display:grid;grid-template-columns:40px 1fr;gap:16px;align-items:start;min-height:52px;padding:12px 0;color:inherit;text-decoration:none}
.ws-gp svg{margin-top:1px}.ws-gp a b{display:block;font-size:16.500px;line-height:1.3}.ws-gp a span span{color:var(--soft);font-size:14.500px}
.ws a:hover b{text-decoration:underline;text-decoration-color:#f2b230;text-decoration-thickness:3px;text-underline-offset:4px}.ws a:focus-visible{outline:3px solid #f2b230;outline-offset:2px;border-radius:6px}
.ws-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 28px;margin:56px 0 18px}.ws-top h2{font-size:clamp(26px,3vw,34px)}.ws-top h2 small{margin-left:6px;font-weight:600;font-size:.6em;color:var(--soft);letter-spacing:0}
.ws-f{display:flex;flex-wrap:wrap;align-items:center;gap:12px 24px}
.ws-in{display:flex;align-items:center;gap:10px;min-width:280px;padding:0 16px;border:1.500px solid var(--ink);border-radius:12px;background:var(--card)}.ws-in:focus-within{outline:3px solid #f2b230;outline-offset:1px}
.ws-in input{flex:1;min-width:0;height:48px;padding:0;border:0;background:none;color:var(--ink);font:16px Inter,sans-serif;outline:none}
.ws-sw{position:relative;display:flex;align-items:center;gap:10px;min-height:44px;font-weight:600;font-size:15px;cursor:pointer}.ws-sw input{position:absolute;opacity:0;width:44px!important;height:26px;min-width:0;margin:0}.ws-sw i{position:relative;flex:none;width:44px;height:26px;border-radius:13px;background:light-dark(#8a959a,#48606a);transition:background .15s}.ws-sw i::after{content:"";position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:50%;background:#fff;transition:transform .15s}
.ws-sw input:checked+i{background:light-dark(#8a5a00,#f2b230)}.ws-sw input:checked+i::after{transform:translateX(18px)}.ws-sw input:focus-visible+i{outline:3px solid #f2b230;outline-offset:2px}
.ws-nav{display:flex;flex-wrap:wrap;gap:4px 22px;padding-bottom:22px}.ws-nav a{flex:none;width:auto;padding:8px 0;color:var(--ink);font-weight:600;font-size:15.500px;text-decoration:underline;text-decoration-color:var(--rf);text-decoration-thickness:3px;text-underline-offset:6px}.ws-nav a:hover{text-decoration-color:#f2b230}
.ws-c{display:grid;grid-template-columns:230px 1fr;gap:0 40px;padding:30px 0 12px;border-top:2px solid var(--ink);scroll-margin-top:150px}
.ws-c h3{font-size:25px;line-height:1.15;padding-top:16px;overflow-wrap:break-word;hyphens:auto}
.ws-c ul{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:44px;overflow:hidden}.ws-c li{border-bottom:1px solid var(--rl);margin-bottom:-1px}.ws-c a:focus-visible{outline-offset:-3px}
.ws-c a{display:grid;grid-template-columns:44px minmax(0,1fr);gap:18px;height:100%;box-sizing:border-box;padding:18px 0 20px;color:var(--ink);text-decoration:none}.ws-c a svg{margin-top:2px}
.ws-t b{display:block;font:700 18.500px/1.25 "Inter Tight",Inter,sans-serif;letter-spacing:-.01em}.ws-t>span:not(.ws-sr){display:block;margin-top:4px;font-size:15px;line-height:1.45;color:var(--soft)}.ws-t small{display:block;margin-top:8px;font-size:13px;line-height:1.45;color:var(--soft);overflow-wrap:anywhere}
.ws-none{padding:36px 0;border-top:2px solid var(--ink);font-size:18px}
.ws-end{margin-top:26px;padding-top:22px;border-top:2px solid var(--ink);color:var(--soft)}.ws-end p b{margin-right:8px}.ws-end p{max-width:76ch;margin-bottom:12px}.ws-end a{display:inline-block;margin:4px 14px 4px 0;color:var(--ink);font-weight:600}
@media(max-width:1000px){.ws-c{grid-template-columns:1fr}.ws-c h3{padding-top:0}}
@media(max-width:760px){.ws-goal{grid-template-columns:minmax(0,1fr)}.ws-gl{min-width:0}.ws-gl{padding:24px 0 0 20px}.ws-gl>p{margin:8px 20px 16px 0}.ws-gs{grid-template-columns:1fr 1fr;gap:6px;padding:0 20px 14px 0}.ws-gs button{border-radius:10px;padding:8px 12px;font-size:15px;background:light-dark(#efd592,#4a4128)}
.ws-gr{margin:0 8px 8px;padding:4px 16px;border-radius:12px;align-content:start}.ws-gp li{padding-left:46px}.ws-gp a{grid-template-columns:34px 1fr;gap:12px}.ws-gp svg{width:34px;height:34px}
.ws-top{margin-top:40px}.ws-f,.ws-in{width:100%;box-sizing:border-box}.ws-in{min-width:0}.ws-nav{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:calc(-1*max(5vw,16px));padding-bottom:16px}.ws-nav a{white-space:nowrap}
.ws-c ul{grid-template-columns:1fr}.ws-c{padding-top:22px}.ws-c a{grid-template-columns:40px minmax(0,1fr);gap:15px;padding:16px 0}.ws-c svg{width:40px;height:40px}}
@media(prefers-reduced-motion:reduce){.ws-sw i,.ws-sw i::after{transition:none}}
@media print{.ws-f,.ws-nav{display:none}}
</style>"""
