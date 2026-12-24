# News post of 24 December 2026: the 25 national certificates issued on 23 December (maths, physics, chemistry).
# block() draws the numbers and a wall of the certificates, best result first (tap to enlarge; prefix nc24-, own styles).
# Pictures: photos/news/2026-12-23-milliy-sertifikatlar/<student>.jpg and -t.jpg. On every picture the personal code, the
# certificate number and the QR code are covered (the QR code opens the original with the personal code): never put an uncovered one here.
import tprofile as _TP

DIR = "news/2026-12-23-milliy-sertifikatlar/"
M, P, C = "mat", "fiz", "kim"
SUBJ = {M: ("Matematika", "Mathematics", "Matematika", "Математика"), P: ("Fizika", "Physics", "Fizika", "Физика"),
        C: ("Ximiya", "Chemistry", "Kimyo", "Химия")}
# subject, level, % of the full score, name, class, address of the student page
ROWS = [
 (M, "B+", "93.25", "Menlimuratov Asadbek", "11-A", "classes/11-a/menlimuratov-asadbek/"),
 (M, "B", "89.03", "Moyatdinov Muxitdin", "10-B", "classes/10-b/moyatdinov-muxitdin/"),
 (M, "B", "87.09", "Sadıkov Mansurbek", "9-A", "classes/9-a/sidikov-mansurbek/"),
 (M, "B", "86.91", "Matbaev Jasurbek", "9-B", "classes/9-b/matbaev-jasurbek/"),
 (M, "B", "85.52", "Ospanov Ramazan", "10-B", "classes/10-b/ospanov-ramazan/"),
 (M, "B", "84.65", "Atabaeva Gulaysha", "9-A", "classes/9-a/atabaeva-gulaysha/"),
 (C, "C+", "83.14", "Torebaeva Hurliman", "10-C", "classes/10-c/torebayeva-xurliman/"),
 (M, "C+", "80.51", "Maratbaev Sultanbek", "10-B", "classes/10-b/maratbaev-sultanbek/"),
 (M, "C+", "80.51", "Sabırbaev Rustem", "10-B", "classes/10-b/sabirbaev-rustem/"),
 (M, "C+", "80.42", "Jalgasbaeva Nilufar", "10-B", "classes/10-b/jalgasbaeva-nilufar/"),
 (M, "C+", "78.43", "Torambetov Beksultan", "11-A", "classes/11-a/torambetov-beksultan/"),
 (P, "C+", "76.98", "Ómirzakov Berdax", "11-A", "classes/11-a/omirzakov-berdax/"),
 (M, "C", "76.82", "Egizbaev Iklas", "9-B", "classes/9-b/egizbaev-iqlas/"),
 (P, "C", "75.89", "Aynazarov Allanazar", "11-A", "classes/11-a/aynazarov-allanazar/"),
 (M, "C", "74.23", "Jiemuratova Sarbinaz", "9-A", "classes/9-a/jiemuratova-sarbinaz/"),
 (M, "C", "72.85", "Esemuratov Javohir", "10-B", "classes/10-b/yesemuratov-javoxir/"),
 (M, "C", "72.85", "Asamatdinov Aymuxammed", "9-A", "classes/9-a/asamatdinov-aymuxammed/"),
 (M, "C", "72.23", "Quatbaev Karamatdin", "9-B", "classes/9-b/quatbaev-karamatdin/"),
 (M, "C", "72.18", "Xabibullaev Ulasbek", "10-A", "classes/10-a/xabibullaev-ulasbek/"),
 (P, "C", "71.98", "Erkebaev Jasurbek", "11-A", "classes/11-a/erkebaev-jasurbek/"),
 (M, "C", "71.91", "Atabaev Aydar", "10-B", "classes/10-b/atabaev-aydar/"),
 (M, "C", "71.48", "Jumabaeva Jarqınay", "11-B", "classes/11-b/jumabaeva-jarqinay/"),
 (M, "C", "71.43", "Bekbaeva Guldana", "9-B", "classes/9-b/bekbaeva-guldana/"),
 (M, "C", "71.4", "Berkinbaev Aqılbek", "10-B", "classes/10-b/berkinbaev-aqilbek/"),
 (M, "C", "70.98", "Reymbaev Nurasıl", "9-B", "classes/9-b/reymbaev-nurasil/"),
]
LEVELS = [("B+", "#0b7a8f"), ("B", "#2a7fd1"), ("C+", "#7c3aed"), ("C", "#b45309")]
H = {"glance": ("Nátiyjeler sanlarda", "The results in numbers", "Natijalar raqamlarda", "Результаты в цифрах"),
     "certs": ("sertifikat", "certificates", "ta sertifikat", "сертификатов"),
     "lv": ("Dárejeler boyınsha", "By level", "Darajalar bo‘yicha", "По уровням"),
     "wall": ("Oqıwshılarımız hám olardıń sertifikatları", "Our students and their certificates", "O‘quvchilarimiz va ularning sertifikatlari", "Наши ученики и их сертификаты"),
     "tap": ("Sertifikattı úlkeytiw ushın ústine basıń. Jeke kod, sertifikat nomeri hám QR-kod jasırılǵan.",
             "Tap a certificate to enlarge it. The personal code, certificate number and QR code are hidden.",
             "Sertifikatni kattalashtirish uchun ustiga bosing. Shaxsiy kod, sertifikat raqami va QR-kod yashirilgan.",
             "Нажмите на сертификат, чтобы увеличить. Личный код, номер сертификата и QR-код скрыты.")}

CSS = """<style>.nc24{margin:26px 0 8px}.nc24 h2{font-size:19px;margin:28px 0 12px}
.nc24-s{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.nc24-s div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px}
.nc24-s b{display:block;font-size:30px;line-height:1.1}.nc24-s small{color:var(--soft);font-size:13px}
.nc24-s .a{background:#0b5f70;border-color:#0b5f70;color:#fff}.nc24-s .a small{color:#fff}
.nc24-b{display:flex;gap:4px;margin:0;padding:0;list-style:none}
.nc24-b li{min-width:58px;border-radius:10px;color:#fff;padding:8px 10px;background:var(--k)}
.nc24-b b{display:block;font-size:17px}.nc24-b span{font-size:13px}
.nc24-t{color:var(--soft);font-size:14px;margin:-4px 0 14px}
.nc24-w{display:grid;grid-template-columns:repeat(auto-fill,minmax(168px,1fr));gap:14px}
.nc24-c{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.nc24-c button{display:block;width:100%;padding:0;margin:0;border:0;border-radius:0;min-height:0;background:none;box-shadow:none;cursor:zoom-in;position:relative}
.nc24-c img{display:block;width:100%;height:auto}
.nc24-c button i{position:absolute;right:8px;top:8px;font-style:normal;font-weight:800;font-size:15px;color:#fff;background:var(--k);border-radius:9px;padding:3px 9px}
.nc24-c a{display:block;padding:10px 12px 12px;text-decoration:none;color:var(--ink)}.nc24-c a:hover b{text-decoration:underline}
.nc24-c a b{display:block;font-size:14.5px;line-height:1.3}.nc24-c a small{color:var(--soft);font-size:13px}
@media(max-width:620px){.nc24-s{grid-template-columns:1fr 1fr}.nc24-w{grid-template-columns:1fr 1fr;gap:10px}.nc24-b li{min-width:52px;padding:8px}}</style>"""


def block(i, href, up):
    col = dict(LEVELS)
    n = lambda k, v: sum(r[k] == v for r in ROWS)
    stats = f'<div class="a"><b>{len(ROWS)}</b><small>{H["certs"][i]}</small></div>' + "".join(
        f'<div><b>{n(0, s)}</b><small>{SUBJ[s][i]}</small></div>' for s in (M, P, C))
    bars = "".join(f'<li style="--k:{c};flex:{n(1, lv)}"><b>{lv}</b><span>{n(1, lv)}</span></li>' for lv, c in LEVELS)
    cards = ""
    for s, lv, pct, nm, cl, sub in ROWS:
        f = DIR + sub.rstrip("/").split("/")[-1]
        cap = f'{nm}, {cl} — {SUBJ[s][i]}, {lv}'
        cards += (f'<div class="nc24-c" style="--k:{col[lv]}"><button type="button" data-lb="{up}photos/{f}.jpg" data-cap="{cap}" aria-label="{cap}">'
                  f'<img src="{up}photos/{f}-t.jpg" alt="{cap}" width="420" height="594" loading="lazy" decoding="async"><i>{lv}</i></button>'
                  f'<a href="{href(sub)}"><b>{nm}</b><small>{cl} · {SUBJ[s][i]}<br>{pct if i == 1 else pct.replace(".", ",")}%</small></a></div>')
    return (f'{CSS}<section class="nc24"><h2>{H["glance"][i]}</h2><div class="nc24-s">{stats}</div>'
            f'<h2>{H["lv"][i]}</h2><ul class="nc24-b">{bars}</ul>'
            f'<h2>{H["wall"][i]}</h2><p class="nc24-t">{H["tap"][i]}</p><div class="nc24-w">{cards}</div></section>{_TP.LB_JS}')


# slug: the address was already shared when the 25th certificate was added; it stays as it is (comments are kept under it too)
POST = dict(date="2026-12-24", slug="2026-12-24-24-national-certificates-in-one-day", tag="result", photo=DIR + "hero.jpg", html=block,
  link="certificates/", link_t=("Barlıq oqıwshılar sertifikatları", "All students’ certificates", "Barcha o‘quvchilar sertifikatlari", "Сертификаты всех учеников"),
  card=("25 oqıwshımız milliy sertifikat aldı", "25 of our students earn national certificates", "25 nafar o‘quvchimiz milliy sertifikat oldi", "25 наших учеников получили национальные сертификаты"),
  title=("Bir kúnde 25 milliy sertifikat: oqıwshılarımız matematika, fizika hám ximiyadan bilimin dálilledi",
         "25 national certificates in one day: our students prove their knowledge in maths, physics and chemistry",
         "Bir kunda 25 ta milliy sertifikat: o‘quvchilarimiz matematika, fizika va kimyodan bilimini isbotladi",
         "25 национальных сертификатов за один день: наши ученики подтвердили знания по математике, физике и химии"),
  text=("23-dekabr kúni mektebimizdiń 25 oqıwshısına milliy sertifikat berildi: 21 oqıwshıǵa matematikadan, 3 oqıwshıǵa fizikadan, 1 oqıwshıǵa ximiyadan. Sertifikatlardı Bilim hám malakalardı bahalaw agentligi beredi, olar 2029-jıl 22-dekabrge shekem jaramlı.\n\n"
        "<b>Eń joqarı nátiyje — B+.</b> 11-«A» klass oqıwshısı Asadbek Menlimuratov matematikadan 60,61 ball (93,25%) topladı. Matematikadan B dárejesin bes oqıwshı aldı: Muxitdin Moyatdinov hám Ramazan Ospanov (10-«B»), Mansurbek Sadıkov hám Gulaysha Atabaeva (9-«A»), Jasurbek Matbaev (9-«B»).\n\n"
        "<b>25 sertifikattıń toǵızı — 9-klass oqıwshılarınıki.</b> Olar mektepti pitkeriwge ele eki jıl qalǵanda matematikadan milliy sertifikatqa iye boldı, úshewi B dárejesine jetti.\n\n"
        "<b>Qaytadan tapsırıp, dárejesin kótergenler de bar.</b> Nilufar Jalgasbaeva (10-«B») matematikadan, Berdax Ómirzakov (11-«A») fizikadan aldın C dárejesin alǵan edi, endi ekewi de C+ aldı.\n\n"
        "Barlıq 25 oqıwshını shın júrekten qutlıqlaymız! Olardı tayarlaǵan muǵallimlerge hám qollap-quwatlaǵan ata-analarǵa raxmet aytamız.",
        "On 23 December, 25 students of our school were awarded national certificates: 21 in mathematics, 3 in physics and 1 in chemistry. The certificates are issued by the Knowledge and Skills Assessment Agency and are valid until 22 December 2029.\n\n"
        "<b>The top result is B+.</b> Asadbek Menlimuratov (Grade 11-A) scored 60.61 points (93.25%) in mathematics. Five students reached level B in mathematics: Muxitdin Moyatdinov and Ramazan Ospanov (10-B), Mansurbek Sadikov and Gulaysha Atabaeva (9-A), and Jasurbek Matbaev (9-B).\n\n"
        "<b>Nine of the 25 certificates belong to Grade 9 students.</b> They earned a national certificate in mathematics with two more years of school ahead of them, and three of them reached level B.\n\n"
        "<b>Some students came back and moved up a level.</b> Nilufar Jalgasbaeva (10-B) in mathematics and Berdax Omirzakov (11-A) in physics each held a C before. Now both have a C+.\n\n"
        "Congratulations to all 25 students! Thank you to the teachers who prepared them and to the parents who supported them.",
        "23-dekabr kuni maktabimizning 25 nafar o‘quvchisiga milliy sertifikat berildi: 21 nafariga matematikadan, 3 nafariga fizikadan, 1 nafariga kimyodan. Sertifikatlarni Bilim va malakalarni baholash agentligi beradi, ular 2029-yil 22-dekabrgacha amal qiladi.\n\n"
        "<b>Eng yuqori natija — B+.</b> 11-«A» sinf o‘quvchisi Asadbek Menlimuratov matematikadan 60,61 ball (93,25%) to‘pladi. Matematikadan B darajasini besh o‘quvchi oldi: Muxitdin Moyatdinov va Ramazan Ospanov (10-«B»), Mansurbek Sadikov va Gulaysha Atabayeva (9-«A»), Jasurbek Matbayev (9-«B»).\n\n"
        "<b>25 sertifikatning to‘qqiztasi 9-sinf o‘quvchilariniki.</b> Ular maktabni bitirishiga hali ikki yil borida matematikadan milliy sertifikatga ega bo‘ldi, uch nafari B darajasiga yetdi.\n\n"
        "<b>Qayta topshirib, darajasini oshirganlar ham bor.</b> Nilufar Jalgasbayeva (10-«B») matematikadan, Berdax Omirzakov (11-«A») fizikadan avval C darajasini olgan edi, endi ikkalasi ham C+ oldi.\n\n"
        "Barcha 25 nafar o‘quvchini chin yurakdan tabriklaymiz! Ularni tayyorlagan o‘qituvchilarga va qo‘llab-quvvatlagan ota-onalarga rahmat aytamiz.",
        "23 декабря 25 учеников нашей школы получили национальные сертификаты: 21 по математике, 3 по физике и 1 по химии. Сертификаты выдаёт Агентство по оценке знаний и навыков, они действуют до 22 декабря 2029 года.\n\n"
        "<b>Лучший результат — B+.</b> Асадбек Менлимуратов (11 «А») набрал по математике 60,61 балла (93,25%). Уровень B по математике получили пять учеников: Мухитдин Моятдинов и Рамазан Оспанов (10 «Б»), Мансурбек Садыков и Гулайша Атабаева (9 «А»), Жасурбек Матбаев (9 «Б»).\n\n"
        "<b>Девять из 25 сертификатов — у девятиклассников.</b> Они получили национальный сертификат по математике, когда до окончания школы остаётся ещё два года, а трое из них достигли уровня B.\n\n"
        "<b>Есть и те, кто пересдал экзамен и поднялся на уровень выше.</b> У Нилуфар Жалгасбаевой (10 «Б») по математике и у Бердаха Омирзакова (11 «А») по физике раньше был уровень C, теперь у обоих C+.\n\n"
        "Поздравляем всех 25 учеников! Спасибо учителям, которые их подготовили, и родителям, которые их поддержали."))
