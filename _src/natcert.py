# National certificates (Milliy sertifikat) of our students, published with the students' consent.
# Source: the certificate PDFs issued by the Knowledge and Skills Assessment Agency (Bilim va malakalarni baholash agentligi).
# Personal ID codes (JShShIR), certificate numbers, photos and the PDFs themselves are NOT published.
#
# To add a certificate: copy one line in CERTS and fill it in, then run  python3 _src/build.py
#   subj     : subject key (see SUBJ below; add a new subject there first)
#   name     : "Surname Firstname" as written on the certificate (Latin)
#   level    : A+ | A | B+ | B | C+ | C           total / pct : "Umumiy to'plagan bali" and the % next to it
#   test     : test result      written : written-work result (Jazba jumıs / Jazba sawatxanlıq)
#   sec      : optional - test sections from older certificates (4 numbers, see SEC below)
#   issued / valid : "YYYY-MM-DD"
#   grad + cy: for graduates - graduation year and the Cyrillic name exactly as in graduates.NAMES (links them to the graduates page)
#   cls      : optional - class for current students, e.g. "11-A"
import datetime as _dt, html as _html, json
import graduates as G
import certlive as CL

SUB = "achievements/national/"
CERTS = [
 dict(subj="kaa", name="Ubaydullaeva Gulbanu", level="A+", total=72.08, pct=100, test=72.16, written=72, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Убайдуллаева Гүлбаныў Исметулла қызы"),
 dict(subj="kaa", name="Dawrxanova Gulmira", level="A", total=66.34, pct=100, test=62.17, written=70.5, sec=(16.457, 5.486, 23.771, 16.457), issued="2025-05-27", valid="2028-05-26", grad="2024/2025", cy="Даурханова Гулмира"),
 dict(subj="kaa", name="Buxarbaeva Barshınay", level="A", total=66.12, pct=100, test=69.23, written=63, issued="2026-03-10", valid="2029-03-09", cls="11-A"),
 dict(subj="kaa", name="Rzambetova Perijamal", level="B+", total=62.36, pct=95.94, test=61.73, written=63, sec=(16.245, 6.498, 22.743, 16.245), issued="2025-05-27", valid="2028-05-26", grad="2025/2026", cy="Рзамбетова Перижамал Боранбай қызы"),
 dict(subj="kaa", name="Jumambetova Gulsima", level="B+", total=61.76, pct=95.02, test=55.02, written=68.5, sec=(10.581, 4.232, 25.394, 14.813), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Жумамбетова Гүлсима Зийнатдин қызы"),
 dict(subj="kaa", name="Janabaeva Elmira", level="B+", total=61.49, pct=94.6, test=56.48, written=66.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Жаңабаева Элмира Сәлменовна"),
 dict(subj="kaa", name="Tolıbaeva Hurlixa", level="B+", total=61.47, pct=94.57, test=52.44, written=70.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Толыбаева Хурлиха Батырбай қызы"),
 dict(subj="kaa", name="Kenesbaeva Gulsevar", level="B+", total=60.88, pct=93.66, test=53.25, written=68.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Кеңесбаева Гүлсевар Алийшер қызы"),
 dict(subj="kaa", name="Niyetbayeva Gulnura", level="B+", total=60.45, pct=93, test=51.89, written=69, issued="2026-11-20", valid="2029-11-19", cls="9-B"),
 dict(subj="kaa", name="Tlepbaeva Tursınay", level="B", total=58.83, pct=90.51, test=50.16, written=67.5, sec=(16.051, 2.006, 26.083, 6.019), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Тлепбаева Турсынай Саламат қызы"),
 dict(subj="kaa", name="Tolebaev Muxammed", level="B", total=58.73, pct=90.35, test=50.95, written=66.5, sec=(11.58, 4.632, 23.159, 11.58), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Толебаев Мухаммед Асанбекович"),
 dict(subj="kaa", name="Maxsetova Dilbar", level="B", total=58.5, pct=90, test=51.49, written=65.5, issued="2026-06-15", valid="2029-06-14", cls="11-B"),
 dict(subj="kaa", name="Ubaydullaeva Dilafruz", level="B", total=57.6, pct=88.62, test=55.69, written=59.5, issued="2026-11-20", valid="2029-11-19", cls="11-A"),
 dict(subj="kaa", name="Tleubaeva Ayziya", level="B", total=57.26, pct=88.09, test=52.01, written=62.5, issued="2026-11-20", valid="2029-11-19", cls="10-C"),
 dict(subj="kaa", name="Seytekova Nargiza", level="B", total=56.8, pct=87.38, test=52.09, written=61.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Сейтекова Наргиза Халықназар қызы"),
 dict(subj="kaa", name="Muratbaeva Gulbahar", level="B", total=56, pct=86.15, test=54, written=58, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Муратбаева Гүлбәҳәр Досназар қызы"),
 dict(subj="kaa", name="Nietbaeva Dilnaza", level="B", total=55.83, pct=85.89, test=53.66, written=58, issued="2026-06-15", valid="2029-06-14", cls="11-B"),
 dict(subj="kaa", name="Jadigerova Zarina", level="B", total=55.54, pct=85.45, test=56.57, written=54.5, sec=(12.122, 6.061, 18.183, 20.204), issued="2025-05-27", valid="2028-05-26", grad="2024/2025", cy="Жадигерова Зарина Амангелди қизи"),
 dict(subj="kaa", name="Balǵabaeva Nurzada", level="B", total=55.36, pct=85.17, test=49.21, written=61.5, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Балғабаева Нурзада Дарябай қызы"),
 dict(subj="kaa", name="Maratov Bekpolat", level="B", total=55.34, pct=85.14, test=47.67, written=63, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Маратов Бекполат Илхаматдин улы"),
 dict(subj="kaa", name="Dauletbaeva Sayyora", level="C+", total=54.58, pct=83.97, test=48.66, written=60.5, sec=(10.813, 5.407, 18.022, 14.418), issued="2025-05-27", valid="2028-05-26", grad="2024/2025", cy="Даўлетбаева Сайёра Сағийдулла қизи"),
 dict(subj="kaa", name="Torambetov Beksultan", level="C+", total=54.06, pct=83.17, test=44.12, written=64, issued="2026-11-20", valid="2029-11-19", cls="11-A"),
 dict(subj="kaa", name="Dalibaeva Ziyba", level="C+", total=54.02, pct=83.11, test=47.53, written=60.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Далибаева Зийба Рүстем қызы"),
 dict(subj="kaa", name="Kuanıshbaeva Naǵıyma", level="C+", total=53.46, pct=82.25, test=41.41, written=65.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Қуўанышбаева Нағийма Бахтияровна"),
 dict(subj="kaa", name="Tolıbaeva Aydınay", level="C+", total=53.36, pct=82.09, test=49.21, written=57.5, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Толыбаева Айдынай Жалалатдин қызы"),
 dict(subj="kaa", name="Muratbaeva Zulayxa", level="C+", total=52.68, pct=81.05, test=45.35, written=60, sec=(11.83, 3.943, 21.689, 7.887), issued="2025-01-22", valid="2028-01-21", grad="2024/2025", cy="Муратбаева Зулайха Қурбанбай қызы"),
 dict(subj="kaa", name="Ongarbaeva Nilufar", level="C+", total=52.13, pct=80.2, test=50.25, written=54, sec=(15.075, 7.538, 15.075, 12.562), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Оңғарбаева Нилуфар Ерполатовна"),
 dict(subj="kaa", name="Jumabaev Berdiniyaz", level="C+", total=50.96, pct=78.4, test=54.92, written=47, issued="2026-06-15", valid="2029-06-14", cls="11-A"),
 dict(subj="kaa", name="Mnajatdinov Salauatdin", level="C+", total=50.95, pct=78.38, test=38.4, written=63.5, sec=(9.6, 3.2, 16, 9.6), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Мнажатдинов Салауатдин Махмутдин улы"),
 dict(subj="kaa", name="Alibaeva Ilmira", level="C+", total=50.17, pct=77.18, test=43.33, written=57, issued="2026-11-20", valid="2029-11-19", cls="10-B"),
 dict(subj="kaa", name="Begmuratova Guldana", level="C", total=49.97, pct=76.88, test=40.94, written=59, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Бегмуратова Гүлдана Азамат қызы"),
 dict(subj="kaa", name="Sarsenbaeva Biybiruza", level="C", total=48.18, pct=74.12, test=46.35, written=50, issued="2026-06-15", valid="2029-06-14", cls="10-B"),
 dict(subj="kaa", name="Usenov Kaxraman", level="C", total=47.58, pct=73.2, test=38.66, written=56.5, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Усенов Қахраман Куанишбай ули"),
 # Russian language and literature
 dict(subj="rus", name="Matyakupova Alina", level="A", total=66.85, pct=100, test=70.7, written=63, issued="2026-06-15", valid="2029-06-14", cls="11-B"),
 dict(subj="rus", name="Esemuratov Javohir", level="B+", total=63.27, pct=97.34, test=72.54, written=54, issued="2026-11-20", valid="2029-11-19", cls="10-B"),
 dict(subj="rus", name="Arıslanbaev Dawıtbek", level="B+", total=60.24, pct=92.68, test=64.48, written=56, issued="2026-11-20", valid="2029-11-19", cls="11-B"),
 dict(subj="rus", name="Menlimuratov Asadbek", level="B", total=59.05, pct=90.85, test=62.59, written=55.5, issued="2026-11-20", valid="2029-11-19", cls="11-A"),
 dict(subj="rus", name="Sharibaeva Ulmeken", level="B", total=57.29, pct=88.14, test=62.08, written=52.5, issued="2026-11-20", valid="2029-11-19", cls="11-B"),
 dict(subj="rus", name="Menlimuratova Shaxzoda", level="B", total=56.41, pct=86.78, test=62.31, written=50.5, issued="2026-11-20", valid="2029-11-19", cls="10-B"),
 dict(subj="rus", name="Jumabaev Begzad", level="B", total=56.2, pct=86.46, test=52.89, written=59.5, issued="2026-06-15", valid="2029-06-14", cls="11-A"),
 dict(subj="rus", name="Abdullaeva Gulnur", level="C+", total=51.41, pct=79.09, test=53.81, written=49, issued="2026-06-15", valid="2029-06-14", cls="11-B"),
 dict(subj="rus", name="Aybarov Ǵayrat", level="C", total=48.95, pct=75.31, test=46.4, written=51.5, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Айбаров Ғайрат Бахтияр улы"),
 # Foreign language (CEFR) certificates: four skills, each out of 75; overall = their average; valid 2 years
 dict(subj="tur", name="Isakova Guldana", level="B2", total=53, skills=(69, 56, 40, 45), issued="2025-12-12", valid="2027-12-11", grad="2025/2026"),
 dict(subj="tur", name="Abdullayeva Sabrina", level="B2", total=53, skills=(53, 71, 48, 40), issued="2025-12-12", valid="2027-12-11", grad="2025/2026"),
 dict(subj="tur", name="Tolıbaeva Aydınay", level="B2", total=53, skills=(51, 59, 59, 42), issued="2026-01-15", valid="2028-01-14", grad="2025/2026", cy="Толыбаева Айдынай Жалалатдин қызы"),
 dict(subj="tur", name="Keunimjaeva Biybinaz", level="B1", total=49, skills=(46, 60, 45, 45), issued="2026-01-15", valid="2028-01-14", grad="2025/2026"),
 # Physics: test only (no written work); total = test result
 dict(subj="phys", name="Ómirzakov Berdax", level="C", total=48.44, pct=74.52, test=48.44, issued="2026-05-06", valid="2029-05-05", cls="11-A"),
 dict(subj="phys", name="Jumabaev Azizbek", level="B", total=59.21, pct=91.09, test=59.21, issued="2026-02-13", valid="2029-02-12", cls="10-A"),
 dict(subj="phys", name="Arıslanbaev Dawıtbek", level="A+", total=71.99, pct=100, test=71.99, issued="2026-05-06", valid="2029-05-05", cls="11-B"),
 dict(subj="phys", name="Allamuratov Islam", level="C", total=46.54, pct=71.6, test=46.54, issued="2026-05-06", valid="2029-05-05", cls="11-B"),
 dict(subj="phys", name="Duysenbaeva Larisa", level="B", total=58.19, pct=89.52, test=58.19, issued="2026-05-06", valid="2029-05-05", cls="11-A"),
 dict(subj="phys", name="Urazbaev Mamanbiy", level="B", total=58.61, pct=90.17, test=58.61, issued="2026-02-13", valid="2029-02-12", cls="10-A"),
 dict(subj="phys", name="Ubaydullaeva Dilafruz", level="A+", total=71.38, pct=100, test=71.38, issued="2026-05-06", valid="2029-05-05", cls="11-A"),
 dict(subj="phys", name="Temirbaev Begis", level="A+", total=71.15, pct=100, test=71.15, issued="2026-05-06", valid="2029-05-05", cls="11-A"),
 dict(subj="phys", name="Maxsetbaev Usnatdin", level="C+", total=50.22, pct=77.26, test=50.22, issued="2026-05-06", valid="2029-05-05", grad="2025/2026", cy="Махсетбаев Уснатдин Айдосович"),
 dict(subj="phys", name="Karimbaev Sabit", level="B+", total=60.35, pct=92.85, test=60.35, sec=(14.63, 9.144, 16.459, 14.63, 5.486), issued="2025-12-25", valid="2028-12-24", cls="11-B"),
 dict(subj="phys", name="Raxmetdinov Salawatdin", level="C+", total=53.21, pct=81.86, test=53.21, sec=(14.512, 11.287, 12.899, 11.287, 3.225), issued="2024-12-25", valid="2027-12-24", grad="2024/2025", cy="Рахметдинов Салаўатдин Бахрам ўғли"),
 dict(subj="phys", name="Hamidullaeva Feruza", level="C+", total=52.45, pct=80.69, test=52.45, sec=(15.298, 8.742, 17.483, 10.927, 0.0), issued="2025-03-20", valid="2028-03-19", grad="2024/2025", cy="Хамидуллаева Феруза Даулетовна"),
 dict(subj="phys", name="Karimbaev Asadbek", level="C", total=49.88, pct=76.74, test=49.88, sec=(17.605, 7.335, 14.671, 8.802, 1.467), issued="2024-10-25", valid="2027-10-24", grad="2024/2025", cy="Каримбаев Асадбек Данияр улы"),
 dict(subj="phys", name="Duysenbaev Tursınbay", level="B", total=58.88, pct=90.58, test=58.88, sec=(18.994, 13.295, 9.497, 11.396, 5.698), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Дуйсенбаев Турсинбай Есенбай ули"),
 dict(subj="phys", name="Abatov Edilbek", level="C+", total=51.84, pct=79.75, test=51.84, sec=(18.031, 6.762, 13.523, 9.016, 4.508), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Абатов Едилбек Адилбекович"),
 dict(subj="phys", name="Hamidullaeva Aynur", level="A", total=66.35, pct=100, test=66.35, sec=(15.714, 10.476, 17.461, 19.207, 3.492), issued="2025-12-25", valid="2028-12-24", grad="2025/2026", cy="Хамидуллаева Айнур Дәўлетовна"),
 dict(subj="phys", name="Tolıbaeva Hurlixa", level="A", total=69, pct=100, test=69, sec=(13.143, 13.143, 19.714, 19.714, 3.286), issued="2025-12-25", valid="2028-12-24", grad="2025/2026", cy="Толыбаева Хурлиха Батырбай қызы"),
 dict(subj="phys", name="Jiemuratov Sultanbek", level="C+", total=51.49, pct=79.22, test=51.49, sec=(16.26, 10.84, 16.26, 5.42, 2.71), issued="2025-12-25", valid="2028-12-24", grad="2025/2026", cy="Жиемуратов Султанбек Тошкентбай улы"),
 dict(subj="phys", name="Adilbaev Arman", level="C+", total=51.05, pct=78.54, test=51.05, sec=(18.808, 10.747, 10.747, 5.374, 5.374), issued="2025-05-30", valid="2028-05-29", grad="2025/2026", cy="Әдилбаев Әрман Нурлыбай улы"),
 # Biology: test + written work, like language and literature
 dict(subj="bio", name="Tolebaev Muxammed", level="B+", total=60.41, pct=92.94, test=75.0, written=45.81, sec=(12.725, 5.09, 20.36, 7.635), issued="2025-05-30", valid="2028-05-29", grad="2025/2026", cy="Толебаев Мухаммед Асанбекович"),
 dict(subj="bio", name="Aymuratov Tazabay", level="A", total=68.27, pct=100, test=61.53, written=75.0, sec=(19.848, 3.97, 19.848, 17.864), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Аймуратов Тазабай Байрамбай улы"),
 dict(subj="bio", name="Jumambetova Gulsima", level="B+", total=63.38, pct=97.51, test=57.71, written=69.04, issued="2026-05-06", valid="2029-05-05", grad="2025/2026", cy="Жумамбетова Гүлсима Зийнатдин қызы"),
 dict(subj="bio", name="Dauletbaeva Shaxsanem", level="B+", total=60.3, pct=92.77, test=73.7, written=46.89, sec=(16.412, 2.344, 18.756, 9.378), issued="2025-05-30", valid="2028-05-29", grad="2025/2026", cy="Даулетбаева Шахсанем Азамат қызы"),
 dict(subj="bio", name="Begmuratova Guldana", level="B", total=57.2, pct=88, test=55.85, written=58.55, issued="2026-02-13", valid="2029-02-12", grad="2025/2026", cy="Бегмуратова Гүлдана Азамат қызы"),
 dict(subj="bio", name="Kuanıshbaeva Naǵıyma", level="B", total=56.88, pct=87.51, test=53.28, written=60.47, sec=(12.686, 5.074, 17.76, 17.76), issued="2025-12-25", valid="2028-12-24", grad="2025/2026", cy="Қуўанышбаева Нағийма Бахтияровна"),
 dict(subj="bio", name="Muratbaeva Zulayxa", level="C+", total=54.58, pct=83.97, test=48.08, written=61.07, sec=(17.484, 6.556, 13.113, 10.927), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Муратбаева Зулайха Қурбанбай қызы"),
 dict(subj="bio", name="Minajatdinova Shaxnoza", level="C+", total=54.43, pct=83.74, test=60.78, written=48.08, sec=(8.742, 4.371, 17.484, 17.484), issued="2025-05-30", valid="2028-05-29", grad="2025/2026", cy="Мнажатдинова Шахноза Азамат қызы"),
 dict(subj="bio", name="Aybarov Ǵayrat", level="C+", total=51.62, pct=79.42, test=51.95, written=51.29, issued="2026-05-06", valid="2029-05-05", grad="2025/2026", cy="Айбаров Ғайрат Бахтияр улы"),
 dict(subj="bio", name="Bazarbaev Batır", level="C+", total=51.18, pct=78.74, test=47.2, written=55.15, sec=(20.65, 2.95, 8.85, 14.75), issued="2025-12-25", valid="2028-12-24", grad="2025/2026", cy="Базарбаев Батыр Саламат улы"),
 dict(subj="bio", name="Babaxanova Riana", level="C", total=49.15, pct=75.62, test=46.71, written=51.59, sec=(12.898, 4.299, 19.346, 15.047), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Бабаханова Риана Матимурат қизи"),
 dict(subj="bio", name="Maxsudova Dilnoza", level="C", total=48.52, pct=74.65, test=46.89, written=50.15, sec=(9.378, 0.0, 25.79, 11.722), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Махсудова Дилноза Азамат қизи"),
 dict(subj="bio", name="Turǵanbaeva Ayzada", level="C", total=46.98, pct=72.28, test=45.81, written=48.14, sec=(10.18, 2.545, 22.905, 10.18), issued="2025-05-30", valid="2028-05-29", grad="2025/2026", cy="Турғанбаева Айзада Ерполат қызы"),
 dict(subj="bio", name="Kudiyarova Zarina", level="C", total=46.32, pct=71.26, test=50.53, written=42.1, issued="2026-05-06", valid="2029-05-05", grad="2025/2026", cy="Қудиярова Зарина Хожабай қызы"),
 dict(subj="bio", name="Balǵabaeva Nurzada", level="C", total=46.04, pct=70.83, test=48.43, written=43.65, issued="2026-02-13", valid="2029-02-12", grad="2025/2026", cy="Балғабаева Нурзада Дарябай қызы"),
 # Chemistry: test + written work
 dict(subj="chem", name="Tolebaev Muxammed", level="A", total=65.08, pct=100, test=58.81, written=71.34, issued="2026-03-26", valid="2029-03-25", grad="2025/2026", cy="Толебаев Мухаммед Асанбекович"),
 dict(subj="chem", name="Minajatdinova Shaxnoza", level="B", total=56.83, pct=87.43, test=55.63, written=58.03, issued="2026-03-26", valid="2029-03-25", grad="2025/2026", cy="Мнажатдинова Шахноза Азамат қызы"),
 dict(subj="chem", name="Bazarbaev Batır", level="C+", total=54.64, pct=84.06, test=61.37, written=47.9, issued="2026-03-26", valid="2029-03-25", grad="2025/2026", cy="Базарбаев Батыр Саламат улы"),
 dict(subj="chem", name="Kuanıshbaeva Naǵıyma", level="C+", total=52.64, pct=80.98, test=53.11, written=52.17, issued="2026-03-26", valid="2029-03-25", grad="2025/2026", cy="Қуўанышбаева Нағийма Бахтияровна"),
 dict(subj="chem", name="Begmuratova Guldana", level="C+", total=52.07, pct=80.11, test=52.51, written=51.63, issued="2026-03-26", valid="2029-03-25", grad="2025/2026", cy="Бегмуратова Гүлдана Азамат қызы"),
 dict(subj="chem", name="Qalbaeva Baxıtgul", level="C+", total=52.05, pct=80.08, test=51.81, written=52.29, sec=(25.905, 6.476, 16.191, 3.238), issued="2025-11-03", valid="2028-11-02", grad="2024/2025", cy="Қалбаева Бахитгул Рашид қизи"),
 dict(subj="chem", name="Jumambetova Gulsima", level="C+", total=51.92, pct=79.88, test=50.66, written=53.17, sec=(7.237, 21.711, 10.856, 10.856), issued="2025-11-03", valid="2028-11-02", grad="2025/2026", cy="Жумамбетова Гүлсима Зийнатдин қызы"),
 dict(subj="chem", name="Aymuratov Tazabay", level="C+", total=50.48, pct=77.66, test=51.27, written=49.68, sec=(15.079, 21.111, 9.048, 6.032), issued="2025-05-30", valid="2028-05-29", grad="2024/2025", cy="Аймуратов Тазабай Байрамбай улы"),
 dict(subj="chem", name="Maxsudova Dilnoza", level="C", total=49.13, pct=75.58, test=50.1, written=48.15, sec=(17.682, 8.841, 14.735, 8.841), issued="2025-04-14", valid="2028-04-13", grad="2024/2025", cy="Махсудова Дилноза Азамат қизи"),
 dict(subj="chem", name="Balǵabaeva Nurzada", level="C", total=48.84, pct=75.14, test=51.36, written=46.31, issued="2026-03-26", valid="2029-03-25", grad="2025/2026", cy="Балғабаева Нурзада Дарябай қызы"),
 dict(subj="chem", name="Dauletbaeva Shaxsanem", level="C", total=48.61, pct=74.78, test=51.76, written=45.47, issued="2026-01-27", valid="2029-01-26", grad="2025/2026", cy="Даулетбаева Шахсанем Азамат қызы"),
 # left=True: earned while studying here, then moved to another school (new school is not named)
 dict(subj="uzb", name="Dauletbaeva Xurliman", level="B", total=57.55, pct=88.54, test=57.59, written=57.5, issued="2026-06-15", valid="2029-06-14", left=True),
 # Uzbek language and literature
 dict(subj="uzb", name="Kurbanbaeva Dilnaz", level="A", total=65.59, pct=100, test=66.18, written=65, issued="2026-06-15", valid="2029-06-14", cls="11-B"),
 dict(subj="uzb", name="Dauletbaeva Alfiya", level="A", total=65.39, pct=100, test=66.78, written=64, sec=(15.582, 6.678, 24.486, 20.034), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Дәўлетбаева Алфия Палуанбай қызы"),
 dict(subj="uzb", name="Tanatarova Gulmira", level="B+", total=64.41, pct=99.09, test=65.33, written=63.5, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Таңатарова Гулмира Қалбай қызы"),
 dict(subj="uzb", name="Allambergenova Jarqınay", level="B+", total=61.65, pct=94.85, test=59.29, written=64, issued="2026-11-20", valid="2029-11-19", cls="10-B"),
 dict(subj="uzb", name="Minajatdinova Shaxnoza", level="B+", total=60.13, pct=92.51, test=63.25, written=57, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Мнажатдинова Шахноза Азамат қызы"),
 dict(subj="uzb", name="Turǵanbaeva Aynura", level="B", total=59.6, pct=91.69, test=58.69, written=60.5, sec=(19.563, 8.695, 17.39, 13.042), issued="2025-05-27", valid="2028-05-26", grad="2024/2025", cy="Турғанбаева Айнура Муратбай қызы"),
 dict(subj="uzb", name="Mambetmuratova Diana", level="B", total=59.53, pct=91.58, test=55.55, written=63.5, issued="2026-03-10", valid="2029-03-09", cls="11-B"),
 dict(subj="uzb", name="Ismailova Xurshida", level="B", total=58.45, pct=89.92, test=51.39, written=65.5, sec=(20.556, 3.426, 8.565, 18.843), issued="2025-01-22", valid="2028-01-21", grad="2024/2025", cy="Исмайлова Хуршида Юсупбек қызы"),
 dict(subj="uzb", name="Bazarbaeva Gulzar", level="B", total=57.51, pct=88.48, test=64.01, written=51, sec=(21.337, 8.535, 23.47, 10.668), issued="2025-05-27", valid="2028-05-26", grad="2024/2025", cy="Базарбаева Гулзар Муратбай қизи"),
 dict(subj="uzb", name="Jalgasbaeva Muyazzana", level="B", total=56.65, pct=87.15, test=60.3, written=53, issued="2026-06-15", valid="2029-06-14", cls="10-A"),
 dict(subj="uzb", name="Esemuratova Shaxnoza", level="B", total=56.56, pct=87.02, test=57.62, written=55.5, issued="2026-11-20", valid="2029-11-19", cls="10-B"),
 dict(subj="uzb", name="Bazarbaev Batır", level="B", total=56.49, pct=86.91, test=54.47, written=58.5, sec=(14.334, 8.601, 20.068, 11.467), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Базарбаев Батыр Саламат улы"),
 dict(subj="uzb", name="Jumamuratova Mexriban", level="B", total=56.3, pct=86.62, test=52.6, written=60, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Жумамуратова Мехрибан Бегжан қызы"),
 dict(subj="uzb", name="Jumamuratova Ramila", level="B", total=56, pct=86.15, test=53.5, written=58.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Жумамуратова Рамила Хожамуратовна"),
 dict(subj="uzb", name="Kaldıbaeva Dilafruz", level="B", total=55.93, pct=86.05, test=52.86, written=59, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Калдибаева Дилафруз Айболсын қызы"),
 dict(subj="uzb", name="Umarbaeva Madina", level="B", total=55.11, pct=84.78, test=55.22, written=55, sec=(16.566, 2.761, 16.566, 19.327), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Умарбаева Мадина Давлеткелди қызы"),
 dict(subj="uzb", name="Joldasbaeva Janılsın", level="B", total=55, pct=84.62, test=56.99, written=53, issued="2026-06-15", valid="2029-06-14", cls="10-B"),
 dict(subj="uzb", name="Jalgasbaeva Gulnura", level="C+", total=54.07, pct=83.18, test=47.63, written=60.5, issued="2026-06-15", valid="2029-06-14", grad="2025/2026", cy="Жалғасбаева Гулнура Камалатдин қызы"),
 dict(subj="uzb", name="Kudiyarova Zarina", level="C+", total=52.36, pct=80.55, test=47.71, written=57, sec=(11.928, 5.964, 11.928, 17.891), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Қудиярова Зарина Хожабай қызы"),
 dict(subj="uzb", name="Tolıbaeva Aygul", level="C+", total=52.15, pct=80.23, test=49.3, written=55, issued="2026-11-20", valid="2029-11-19", cls="11-B"),
 dict(subj="uzb", name="Allaniyazova Gulzada", level="C+", total=51.22, pct=78.8, test=45.93, written=56.5, sec=(18.912, 2.702, 10.807, 13.509), issued="2025-05-27", valid="2028-05-26", grad="2024/2025", cy="Алланиязова Гулзада Жанибек қызы"),
 dict(subj="uzb", name="Jumabaeva Jarqınay", level="C+", total=50.76, pct=78.09, test=51.02, written=50.5, issued="2026-03-10", valid="2029-03-09", cls="11-B"),
 dict(subj="uzb", name="Atabaeva Azada", level="C+", total=50.41, pct=77.55, test=50.81, written=50, issued="2026-03-10", valid="2029-03-09", cls="11-A"),
 dict(subj="uzb", name="Muratbaeva Aysulıw", level="C+", total=50.3, pct=77.38, test=42.1, written=58.5, issued="2026-06-15", valid="2029-06-14", cls="10-A"),
 dict(subj="uzb", name="Turǵanbaeva Ayzada", level="C+", total=50.11, pct=77.09, test=41.22, written=59, sec=(16.488, 4.122, 12.366, 8.244), issued="2025-12-09", valid="2028-12-08", grad="2025/2026", cy="Турғанбаева Айзада Ерполат қызы"),
 dict(subj="uzb", name="Paraxatova Xurliman", level="C", total=49.47, pct=76.11, test=48.43, written=50.5, issued="2026-06-15", valid="2029-06-14", cls="10-A"),
 dict(subj="uzb", name="Yakıpbaeva Matluba", level="C", total=49.26, pct=75.78, test=51.02, written=47.5, issued="2026-03-10", valid="2029-03-09", cls="11-B"),
 dict(subj="uzb", name="Turganbaeva Guldana", level="C", total=48.79, pct=75.06, test=44.07, written=53.5, issued="2026-03-10", valid="2029-03-09", cls="11-A"),
 dict(subj="uzb", name="Ayapbergenov Shaxruxbek", level="C", total=47.35, pct=72.85, test=45.2, written=49.5, issued="2026-03-10", valid="2029-03-09", grad="2025/2026", cy="Аяпбергенов Шахрухбек Бекберген улы"),
 dict(subj="uzb", name="Sharibaeva Xurliman", level="C", total=46.21, pct=71.09, test=43.91, written=48.5, sec=(14.637, 7.318, 14.637, 7.318), issued="2025-12-09", valid="2028-12-08", cls="11-A"),
 dict(subj="chem", name="Tursınbaev Jaxangir", level="C", total=48.69, pct=74.91, test=50.23, written=47.16, issued="2026-10-27", valid="2029-10-26", cls="10-C"),
 dict(subj="chem", name="Atabaeva Patpa", level="C", total=48.1, pct=74, test=50.23, written=45.97, issued="2026-10-27", valid="2029-10-26", cls="10-C"),
]

SUBJ = {"kaa": ("Qaraqalpaq tili hám ádebiyatı", "Karakalpak language and literature", "Qoraqalpoq tili va adabiyoti", "Каракалпакский язык и литература", "#a3202c"),
        "rus": ("Rus tili hám ádebiyatı", "Russian language and literature", "Rus tili va adabiyoti", "Русский язык и литература", "#1d4ed8"),
        "uzb": ("Ózbek tili hám ádebiyatı", "Uzbek language and literature", "O‘zbek tili va adabiyoti", "Узбекский язык и литература", "#0369a1"),
        "chem": ("Ximiya", "Chemistry", "Kimyo", "Химия", "#b45309"),
        "bio": ("Biologiya", "Biology", "Biologiya", "Биология", "#15803d"),
        "phys": ("Fizika", "Physics", "Fizika", "Физика", "#0e7490"),
        "math": ("Matematika", "Mathematics", "Matematika", "Математика", "#2a7fd1"),
        "hist": ("Tariyx", "History", "Tarix", "История", "#92400e"),
        "geo": ("Geografiya", "Geography", "Geografiya", "География", "#4d7c0f"),
        "eng": ("Inglis tili", "English", "Ingliz tili", "Английский язык", "#7c3aed"),
        "tur": ("Túrk tili", "Turkish", "Turk tili", "Турецкий язык", "#c2410c")}
LEAD_LIVE = ("Bilim hám malakalardı bahalaw agentligi bergen milliy sertifikatlar. Hár bir oqıwshınıń hár pánnen eń joqarı sertifikatı kórsetiledi; dizim mektep portalınan alınadı.",
             "National certificates issued by the Knowledge and Skills Assessment Agency. Each student’s best certificate in each subject is shown; the list comes from the school portal.",
             "Bilim va malakalarni baholash agentligi bergan milliy sertifikatlar. Har bir o‘quvchining har fandan eng yuqori sertifikati ko‘rsatiladi; ro‘yxat maktab portalidan olinadi.",
             "Национальные сертификаты, выданные Агентством по оценке знаний и навыков. Показан лучший сертификат каждого ученика по каждому предмету; список берётся из портала школы.")
if CL.ROWS:   # every student's best certificate in each subject, from the portal; the lines above add the parts of the result
    CERTS = CL.national(CERTS, SUBJ)
CEFR = {"tur", "eng"}  # foreign-language certificates (CEFR levels)
CSCALE = [("C1", 65), ("B2", 51), ("B1", 38)]
SKILL = [("Tıńlap túsiniw", "Listening", "Tinglab tushunish", "Аудирование"), ("Oqıp túsiniw", "Reading", "O‘qib tushunish", "Чтение"),
         ("Jazıw", "Writing", "Yozish", "Письмо"), ("Sóylew", "Speaking", "Gapirish", "Говорение")]
# Lower bound of each level (national certificate scale)
SCALE = [("A+", 70), ("A", 65), ("B+", 60), ("B", 55), ("C+", 50), ("C", 46)]
LVCOL = {"A+": "#a3202c", "A": "#d6452f", "B+": "#e07a1f", "B": "#d4a017", "C+": "#3e95ad", "C": "#7fb3c4",
         "C2": "#4c1d95", "C1": "#6d28d9", "B2": "#7c3aed", "B1": "#a78bfa", "A2": "#94a3b8", "A1": "#94a3b8"}   # every level the portal can send (CL.RANK)
SEC = [("Til bilimi", "Language knowledge", "Til bilimi", "Языкознание"),
       ("Ádebiyat teoriyası hám tariyxı", "Literary theory and history", "Adabiyot nazariyasi va tarixi", "Теория и история литературы"),
       ("Oqıw sawatxanlıǵı", "Reading literacy", "O‘qish savodxonligi", "Читательская грамотность"),
       ("Lingvistikalıq hám kórkem analiz", "Linguistic and literary analysis", "Lingvistik va badiiy tahlil", "Лингвистический и художественный анализ")]
SECF = [("Mexanika", "Mechanics", "Mexanika", "Механика"),
        ("Molekulalıq fizika hám termodinamika", "Molecular physics and thermodynamics", "Molekulyar fizika va termodinamika", "Молекулярная физика и термодинамика"),
        ("Elektr hám magnetizm", "Electricity and magnetism", "Elektr va magnetizm", "Электричество и магнетизм"),
        ("Házirgi zaman fizikası hám optika", "Modern physics and optics", "Zamonaviy fizika va optika", "Современная физика и оптика"),
        ("Ámeliy, turmıslıq hám logikalıq máseleler", "Applied, real-life and logical problems", "Amaliy, hayotiy va mantiqiy masalalar", "Прикладные, жизненные и логические задачи")]
SECB = [("Citologiya tiykarları", "Basics of cytology", "Sitologiya asoslari", "Основы цитологии"),
        ("Genetika hám selekciya tiykarları", "Basics of genetics and breeding", "Genetika va seleksiya asoslari", "Основы генетики и селекции"),
        ("Organizmlerdiń kóp túrliligi", "Diversity of organisms", "Organizmlarning xilma-xilligi", "Многообразие организмов"),
        ("Evolyuciya, ekologiya hám biosfera tiykarları", "Evolution, ecology and the biosphere", "Evolutsiya, ekologiya va biosfera asoslari", "Основы эволюции, экологии и биосферы")]
SECC = [("Ulıwma ximiya", "General chemistry", "Umumiy kimyo", "Общая химия"), ("Anorganikalıq ximiya", "Inorganic chemistry", "Anorganik kimyo", "Неорганическая химия"),
        ("Organikalıq ximiya", "Organic chemistry", "Organik kimyo", "Органическая химия"), ("Ximiyalıq analiz", "Chemical analysis", "Kimyoviy tahlil", "Химический анализ")]
NAME = ("Milliy sertifikatlar", "National certificates", "Milliy sertifikatlar", "Национальные сертификаты")
DESC = ("Oqıwshılarımızdıń milliy sertifikatları: hár bir sertifikat — dáreje, ball, test hám jazba jumıs nátiyjeleri, berilgen sánesi.",
        "Our students’ national certificates: each certificate with level, score, test and written-work results and date issued.",
        "O‘quvchilarimizning milliy sertifikatlari: har bir sertifikat — daraja, ball, test va yozma ish natijalari, berilgan sanasi.",
        "Национальные сертификаты наших учеников: уровень, балл, результаты теста и письменной работы, дата выдачи.")
LANGS = ["kaa", "en", "uz", "ru"]
X = {
 "lead": ("Bilim hám malakalardı bahalaw agentligi bergen milliy sertifikatlar. Hár bir sertifikat oqıwshınıń ruqsatı menen járiyalandı.",
          "National certificates issued by the Knowledge and Skills Assessment Agency. Every certificate is published with the student’s consent.",
          "Bilim va malakalarni baholash agentligi bergan milliy sertifikatlar. Har bir sertifikat o‘quvchining roziligi bilan e’lon qilindi.",
          "Национальные сертификаты, выданные Агентством по оценке знаний и навыков. Каждый сертификат опубликован с согласия ученика."),
 "t_all": ("sertifikat", "certificates", "sertifikat", "сертификатов"),
 "t_top": ("A+ hám A dárejesi", "A+ and A level", "A+ va A darajasi", "уровня A+ и A"),
 "t_bplus": ("B+ hám joqarı", "B+ or higher", "B+ va yuqori", "B+ и выше"),
 "t_avg": ("ortasha ball", "average score", "o‘rtacha ball", "средний балл"),
 "t_best": ("eń joqarı ball", "best score", "eng yuqori ball", "лучший балл"),
 "ladder_h": ("Dárejeler", "Levels", "Darajalar", "Уровни"),
 "ladder_p": ("Dárejeni basıp, tek sol sertifikatlardı kóriń.", "Tap a level to show only those certificates.", "Darajani bosib, faqat o‘sha sertifikatlarni ko‘ring.", "Нажмите на уровень, чтобы показать только его."),
 "chart_h": ("Ballar shkalada", "Scores on the scale", "Ballar shkalada", "Баллы на шкале"),
 "chart_p": ("Hár bir noqat — bir sertifikat. Noqattı basıń.", "Each dot is one certificate. Tap a dot.", "Har bir nuqta — bitta sertifikat. Nuqtani bosing.", "Каждая точка — один сертификат. Нажмите на точку."),
 "list_h": ("Barlıq sertifikatlar", "All certificates", "Barcha sertifikatlar", "Все сертификаты"),
 "search": ("Atı yamasa pán boyınsha izlew", "Search by name or subject", "Ism yoki fan bo‘yicha qidirish", "Поиск по имени или предмету"),
 "all": ("Barlıǵı", "All", "Barchasi", "Все"),
 "g_grad": ("Pitkeriwshiler", "Graduates", "Bitiruvchilar", "Выпускники"),
 "g_cur": ("Házirgi oqıwshılar", "Current students", "Hozirgi o‘quvchilar", "Нынешние ученики"),
 "sort": ("Tártip", "Sort", "Tartib", "Сортировка"),
 "s_score": ("Ball boyınsha", "Highest score", "Ball bo‘yicha", "По баллу"),
 "s_new": ("Eń jańaları", "Newest first", "Eng yangilari", "Сначала новые"),
 "s_name": ("Atı boyınsha (A–Z)", "Name (A–Z)", "Ism bo‘yicha (A–Z)", "По имени (А–Я)"),
 "shown": ("{n} sertifikat kórsetilgen", "{n} certificates shown", "{n} ta sertifikat ko‘rsatilgan", "Показано: {n}"),
 "none": ("Hesh nárse tabılmadı", "Nothing found", "Hech narsa topilmadi", "Ничего не найдено"),
 "reset": ("Filtrlerdi tazalaw", "Clear filters", "Filtrlarni tozalash", "Сбросить фильтры"),
 "grad": ("{y} pitkeriwshisi", "{y} graduate", "{y} bitiruvchisi", "Выпускник {y}"),
 "left": ("Burınǵı oqıwshı", "Former student", "Sobiq o‘quvchi", "Бывший ученик"),
 "g_left": ("Burınǵı oqıwshılar", "Former students", "Sobiq o‘quvchilar", "Бывшие ученики"),
 "cur": ("Mektep oqıwshısı", "Current student", "Maktab o‘quvchisi", "Ученик школы"),
 "total": ("ulıwma ball", "total score", "umumiy ball", "общий балл"),
 "test": ("Test", "Test", "Test", "Тест"),
 "written": ("Jazba jumıs", "Written work", "Yozma ish", "Письменная работа"),
 "secs": ("Test bólimleri", "Test sections", "Test bo‘limlari", "Разделы теста"),
 "issued": ("Berilgen", "Issued", "Berilgan", "Выдан"),
 "valid": ("Ámel etiw múddeti", "Valid until", "Amal qilish muddati", "Действует до"),
 "ok": ("Ámelde", "Valid", "Amalda", "Действует"),
 "exp": ("Múddeti ótken", "Expired", "Muddati o‘tgan", "Истёк"),
 "studies": ("Házir: {u}", "Now at: {u}", "Hozir: {u}", "Сейчас: {u}"),
 "how_h": ("Ball qalay esaplanadı?", "How is the score worked out?", "Ball qanday hisoblanadi?", "Как считается балл?"),
 "how_1": ("Ulıwma ball — test nátiyjesi menen jazba jumıs nátiyjesiniń ortashası.", "The total score is the average of the test result and the written-work result.", "Umumiy ball — test natijasi va yozma ish natijasining o‘rtachasi.", "Общий балл — среднее результатов теста и письменной работы."),
 "how_1f": ("Shet tili sertifikatında ulıwma ball — tórt kónlikpe (tıńlaw, oqıw, jazıw, sóylew) nátiyjeleriniń ortashası; dáreje CEFR boyınsha beriledi hám sertifikat 2 jıl ámel etedi.",
            "For a foreign-language certificate, the overall score is the average of the four skills (listening, reading, writing, speaking); the level follows CEFR and the certificate is valid for 2 years.",
            "Chet tili sertifikatida umumiy ball — to‘rt ko‘nikma (tinglash, o‘qish, yozish, gapirish) natijalarining o‘rtachasi; daraja CEFR bo‘yicha beriladi va sertifikat 2 yil amal qiladi.",
            "В сертификате по иностранному языку общий балл — среднее четырёх навыков (аудирование, чтение, письмо, говорение); уровень присваивается по CEFR, сертификат действует 2 года."),
 "cefr": ("Shet tili (CEFR)", "Foreign language (CEFR)", "Chet tili (CEFR)", "Иностранный язык (CEFR)"),
 "overall": ("ulıwma ball", "overall score", "umumiy ball", "общий балл"),
 "how_1p": ("Fizika sertifikatında jazba jumıs joq: ulıwma ball — test nátiyjesi.", "Physics certificates have no written work: the total score is the test result.", "Fizika sertifikatida yozma ish yo‘q: umumiy ball — test natijasi.", "В сертификате по физике нет письменной работы: общий балл — результат теста."),
 "how_2": ("Bul shkaladaǵı sertifikat 3 jıl ámel etedi.", "A certificate on this scale is valid for 3 years.", "Ushbu shkaladagi sertifikat 3 yil amal qiladi.", "Сертификат по этой шкале действует 3 года."),
 "how_3": ("Dáreje ulıwma ball boyınsha beriledi:", "The level depends on the total score:", "Daraja umumiy ball bo‘yicha beriladi:", "Уровень зависит от общего балла:"),
 "from": ("{n} balldan", "from {n}", "{n} balldan", "от {n}"),
 "note": ("Derek: oqıwshılardıń milliy sertifikatları. Jeke kodlar, sertifikat nomerleri hám súwretler járiyalanbaydı.",
          "Source: the students’ national certificates. Personal ID codes, certificate numbers and photos are not published.",
          "Manba: o‘quvchilarning milliy sertifikatlari. Shaxsiy kodlar, sertifikat raqamlari va suratlar e’lon qilinmaydi.",
          "Источник: национальные сертификаты учеников. Личные коды, номера сертификатов и фотографии не публикуются."),
 "prof_h": ("Oqıwshılardıń milliy sertifikatları", "Students’ national certificates", "O‘quvchilarning milliy sertifikatlari", "Национальные сертификаты учеников"),
 "prof_p": ("{s} boyınsha {n} sertifikat, olardıń {t} — A+ yamasa A.", "{n} certificates in {s}, {t} of them at A+ or A.", "{s} bo‘yicha {n} ta sertifikat, ulardan {t} tasi — A+ yoki A.", "{n} сертификатов по предмету «{s}», из них {t} — уровня A+ или A."),
 "open": ("Sertifikatlardı kóriw", "See the certificates", "Sertifikatlarni ko‘rish", "Смотреть сертификаты"),
}
MON = {"kaa": ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
       "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       "uz": ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
       "ru": ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]}

def _num(v, i, d=2):
    s = f"{v:.{d}f}".rstrip("0").rstrip(".") if d else str(v)
    return s if i == 1 else s.replace(".", ",")
def _date(s, lang):
    d = _dt.date.fromisoformat(s)
    return f"{d.day} {MON[lang][d.month - 1]} {d.year}"
def _where(c):
    """University/college of a graduate, from graduates.py"""
    y, cy = c.get("grad"), c.get("cy")
    if not y or cy not in G.NAMES.get(y, []):
        return None
    k, f = G.PLACED[y][G.NAMES[y].index(cy)]
    return k
def stats(subj=None):
    A = [c for c in CERTS if subj in (None, c["subj"])]
    if not A:
        return None
    L = [c for c in A if c["subj"] not in CEFR] or A  # A+…C scale (CEFR certificates are counted but not averaged with it)
    return dict(n=len(A), ln=len(L), top=sum(c["level"] in ("A+", "A") for c in L), bplus=sum(c["level"] in ("A+", "A", "B+") for c in L),
                avg=sum(c["total"] or 0 for c in L) / max(sum(1 for c in L if c["total"]), 1), best=max(L, key=lambda c: c["total"] or 0))

def _card(c, k, i, lang, href):
    esc = _html.escape; col = LVCOL[c["level"]]; sc = SUBJ[c["subj"]]
    who = X["grad"][i].format(y=c["grad"]) if c.get("grad") else X["left"][i] if c.get("left") else X["cur"][i] + (f' · {esc(c["cls"])}' if c.get("cls") else "")
    w = _where(c)
    where = f'<p class="ncwhere">{X["studies"][i].format(u=esc(G.INST[w][i]))}</p>' if w else ""
    bar = lambda lab, v: (f'<div class="ncbar"><span>{lab}</span><div><i style="width:{min(v, 75) / 75 * 100:.1f}%"></i></div><b>{_num(v, i)}</b></div>')
    secs = ""
    cefr = c["subj"] in CEFR
    if "skills" not in c and "test" not in c:   # the portal knows only the total
        bars = bar(X["overall" if cefr else "total"][i], c["total"]) if c["total"] else ""
        sc_small = X["overall" if cefr else "total"][i]
    elif cefr:
        bars = "".join(bar(SKILL[j][i], v) for j, v in enumerate(c["skills"]))
        sc_small = X["overall"][i]
    else:
        bars = bar(X["test"][i], c["test"]) + (bar(X["written"][i], c["written"]) if "written" in c else "")
        sc_small = X["total"][i] + (f' · {_num(c["pct"], i)}%' if "pct" in c else "")
    if c.get("sec"):
        tot = sum(c["sec"])
        SN = {"phys": SECF, "bio": SECB, "chem": SECC}.get(c["subj"], SEC)
        rows = "".join(f'<li><span>{SN[j][i]}</span><b>{_num(v, i, 3)}</b></li>' for j, v in enumerate(c["sec"]))
        stack = "".join(f'<i style="width:{v / tot * 100:.1f}%" class="s{j}"></i>' for j, v in enumerate(c["sec"]))
        secs = f'<details class="ncsec"><summary>{X["secs"][i]}</summary><div class="ncstack">{stack}</div><ul>{rows}</ul></details>'
    return (f'<article class="nccard card" id="nc{k}" data-k="{k}" data-l="{c["level"]}" data-s="{c["subj"]}" data-g="{"g" if c.get("grad") else "f" if c.get("left") else "c"}" '
            f'data-t="{c["total"] or 0}" data-d="{c["issued"] or ""}" data-n="{esc((c["name"] + " " + sc[i]).lower())}" data-v="{c["valid"] or "9999"}" style="--lc:{col}">'
            f'<div class="nchead"><span class="nclv">{c["level"]}</span><div class="nchd"><h3>{esc(c["name"])}</h3><p>{who}</p></div>'
            f'<div class="ncsc"><b>{_num(c["total"], i) if c["total"] else "—"}</b><small>{sc_small}</small></div></div>'
            f'<p class="ncsubj" style="--sc:{sc[4]}">{sc[i]}</p>{where}'
            f'<div class="ncbars">{bars}</div>{secs}'
            f'<div class="ncfoot"><span>{X["issued"][i]}: <b>{_date(c["issued"], lang) if c["issued"] else "—"}</b></span><span>{X["valid"][i]}: <b>{_date(c["valid"], lang) if c["valid"] else "—"}</b> '
            f'<em class="ncst" hidden></em></span></div></article>')

def page(i, href, tabs):
    lang = LANGS[i]; esc = _html.escape; st = stats()
    order = sorted(range(len(CERTS)), key=lambda k: (-(CERTS[k]["total"] or 0), CERTS[k]["name"]))
    tiles = "".join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in [
        (st["n"], X["t_all"][i]), (st["top"], X["t_top"][i]), (f'{round(st["bplus"] / st["ln"] * 100)}%', X["t_bplus"][i]),
        (_num(st["avg"], i, 1), X["t_avg"][i]), (_num(st["best"]["total"], i), X["t_best"][i] + f' — {esc(st["best"]["name"])}')])
    # subject chips
    subs = sorted({c["subj"] for c in CERTS}, key=lambda s: list(SUBJ).index(s))
    schips = (f'<button type="button" class="chip on" data-s="all">{X["all"][i]} <em>{len(CERTS)}</em></button>' if len(subs) > 1 else "") + "".join(
        f'<button type="button" class="chip{"" if len(subs) > 1 else " on"}" data-s="{s}" style="--sc:{SUBJ[s][4]}">{SUBJ[s][i]} <em>{sum(c["subj"] == s for c in CERTS)}</em></button>' for s in subs)
    # level ladder
    hasf = any(c["subj"] in CEFR for c in CERTS)
    cnt = {l: sum(c["level"] == l for c in CERTS) for l, _ in SCALE + (CSCALE if hasf else [])}; m = max(cnt.values()) or 1
    rung = lambda l, lo: (f'<button type="button" class="ncrung" data-l="{l}" style="--lc:{LVCOL[l]}"><span class="nclv">{l}</span>'
                          f'<span class="ncrb"><i style="width:{cnt[l] / m * 100:.0f}%"></i></span><b>{cnt[l]}</b><small>{X["from"][i].format(n=lo)}</small></button>')
    ladder_f = (f'<h3 class="ncfh">{X["cefr"][i]}</h3>' + "".join(rung(l, lo) for l, lo in CSCALE)) if hasf else ""
    ladder = "".join(f'<button type="button" class="ncrung" data-l="{l}" style="--lc:{LVCOL[l]}"><span class="nclv">{l}</span>'
                     f'<span class="ncrb"><i style="width:{cnt[l] / m * 100:.0f}%"></i></span><b>{cnt[l]}</b><small>{X["from"][i].format(n=lo)}</small></button>'
                     for l, lo in SCALE) + ladder_f
    # score strip chart (45 - 75)
    lo_, hi_ = 45, 75; pos = lambda v: (min(max(v, lo_), hi_) - lo_) / (hi_ - lo_) * 100
    bands = ""; prev = hi_
    for l, lo in SCALE:
        bands += f'<i class="ncband" style="left:{pos(lo):.2f}%;width:{pos(prev) - pos(lo):.2f}%;--lc:{LVCOL[l]}"><span>{l}</span></i>'; prev = lo
    lanes = []; dots = ""
    for k in sorted((k for k in range(len(CERTS)) if CERTS[k]["subj"] not in CEFR and CERTS[k]["total"]), key=lambda k: CERTS[k]["total"]):
        c = CERTS[k]; x = pos(c["total"]); lane = 0
        while lane < len(lanes) and x - lanes[lane] < 2.2:
            lane += 1
        if lane == len(lanes):
            lanes.append(x)
        else:
            lanes[lane] = x
        dots += (f'<button type="button" class="ncdot{" r" if x > 72 else " l" if x < 22 else ""}" data-k="{k}" data-l="{c["level"]}" data-s="{c["subj"]}" data-g="{"g" if c.get("grad") else "f" if c.get("left") else "c"}" '
                 f'style="left:{x:.2f}%;bottom:{10 + lane * 15}px;--lc:{LVCOL[c["level"]]}" aria-label="{esc(c["name"])}: {_num(c["total"], i)} ({c["level"]})">'
                 f'<span class="nctip">{esc(c["name"])} · <b>{_num(c["total"], i)}</b></span></button>')
    ticks = "".join(f'<span style="left:{pos(v):.2f}%">{v}</span>' for v in range(45, 76, 5))
    chart = (f'<div class="ncchart card"><div class="ncplot" style="height:{30 + len(lanes) * 15}px">{bands}{dots}</div>'
             f'<div class="ncticks">{ticks}</div></div>')
    cards = "".join(_card(CERTS[k], k, i, lang, href) for k in order)
    tools = (f'<div class="nctools"><input type="search" id="ncq" placeholder="{X["search"][i]}" aria-label="{X["search"][i]}">'
             f'<div class="chips ncg" role="group"><button type="button" class="chip on" data-g="all">{X["all"][i]}</button>'
             f'<button type="button" class="chip" data-g="g">{X["g_grad"][i]} <em>{sum(1 for c in CERTS if c.get("grad"))}</em></button>'
             f'<button type="button" class="chip" data-g="c">{X["g_cur"][i]} <em>{sum(1 for c in CERTS if not c.get("grad") and not c.get("left"))}</em></button>'
             + (f'<button type="button" class="chip" data-g="f">{X["g_left"][i]} <em>{sum(1 for c in CERTS if c.get("left"))}</em></button>' if any(c.get("left") for c in CERTS) else "") + '</div>'
             f'<label class="ncsort">{X["sort"][i]} <select id="ncsort"><option value="t">{X["s_score"][i]}</option><option value="d">{X["s_new"][i]}</option>'
             f'<option value="n">{X["s_name"][i]}</option></select></label></div>'
             f'<p class="ncshown"><span id="ncn"></span> <button type="button" class="ncreset" id="ncr" hidden>{X["reset"][i]} ×</button></p>')
    how = (f'<div class="card nchow"><h2>{X["how_h"][i]}</h2><ul><li>{X["how_1"][i]}</li>{"<li>" + X["how_1p"][i] + "</li>" if any(c["subj"] == "phys" for c in CERTS) else ""}<li>{X["how_2"][i]}</li><li>{X["how_3"][i]}</li></ul>'
           f'<div class="ncscale">' + "".join(f'<span style="--lc:{LVCOL[l]}"><b>{l}</b>{lo}+</span>' for l, lo in SCALE) + '</div>'
           + (f'<ul><li>{X["how_1f"][i]}</li></ul><div class="ncscale">' + "".join(f'<span style="--lc:{LVCOL[l]}"><b>{l}</b>{lo}+</span>' for l, lo in CSCALE) + '</div>' if hasf else "") + '</div>')
    T = {"shown": X["shown"][i], "ok": X["ok"][i], "exp": X["exp"][i]}
    js = ("<script>(function(){var T=" + json.dumps(T, ensure_ascii=False) + r""",today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date());
var grid=document.getElementById('ncgrid'),cards=[].slice.call(grid.children),q=document.getElementById('ncq'),F={l:'all',g:'all',s:document.querySelector('.ncsubjs .chip.on').dataset.s};
cards.forEach(function(c){var e=c.querySelector('.ncst');e.hidden=false;var ok=c.dataset.v>=today;e.textContent=ok?T.ok:T.exp;e.className='ncst '+(ok?'ok':'exp')});
function run(){var v=q.value.trim().toLowerCase(),n=0;cards.forEach(function(c){var ok=(F.l==='all'||c.dataset.l===F.l)&&(F.g==='all'||c.dataset.g===F.g)&&(F.s==='all'||c.dataset.s===F.s)&&(!v||c.dataset.n.indexOf(v)>=0);c.hidden=!ok;if(ok)n++});
 document.querySelectorAll('.ncdot').forEach(function(d){var c=document.getElementById('nc'+d.dataset.k);d.classList.toggle('dim',c.hidden)});
 document.querySelectorAll('.ncrung').forEach(function(r){r.classList.toggle('on',r.dataset.l===F.l);r.classList.toggle('dim',F.l!=='all'&&r.dataset.l!==F.l)});
 document.getElementById('ncn').textContent=T.shown.replace('{n}',n);document.getElementById('ncnone').hidden=n>0;
 document.getElementById('ncr').hidden=!(F.l!=='all'||F.g!=='all'||v)}
function chips(sel,key){var bs=document.querySelectorAll(sel+' .chip');bs.forEach(function(b){b.addEventListener('click',function(){bs.forEach(function(x){x.classList.toggle('on',x===b)});F[key]=b.dataset[key];run()})})}
chips('.ncg','g');chips('.ncsubjs','s');
document.querySelectorAll('.ncrung').forEach(function(r){r.addEventListener('click',function(){F.l=F.l===r.dataset.l?'all':r.dataset.l;run();document.getElementById('nclist').scrollIntoView({behavior:'smooth',block:'start'})})});
document.querySelectorAll('.ncdot').forEach(function(d){d.addEventListener('click',function(){var c=document.getElementById('nc'+d.dataset.k);if(c.hidden){F.l='all';F.g='all';q.value='';document.querySelectorAll('.ncg .chip').forEach(function(x){x.classList.toggle('on',x.dataset.g==='all')});run()}
 c.scrollIntoView({behavior:'smooth',block:'center'});c.classList.remove('flash');void c.offsetWidth;c.classList.add('flash')})});
document.getElementById('ncsort').addEventListener('change',function(e){var k=e.target.value;cards.sort(function(a,b){return k==='t'?b.dataset.t-a.dataset.t:k==='d'?(a.dataset.d<b.dataset.d?1:a.dataset.d>b.dataset.d?-1:b.dataset.t-a.dataset.t):a.dataset.n.localeCompare(b.dataset.n)});cards.forEach(function(c){grid.appendChild(c)})});
document.getElementById('ncr').addEventListener('click',function(){F.l='all';F.g='all';q.value='';document.querySelectorAll('.ncg .chip').forEach(function(x){x.classList.toggle('on',x.dataset.g==='all')});run()});
q.addEventListener('input',run);run()})();</script>""")
    return (f'{tabs(SUB, i, href)}<p class="lead2">{(LEAD_LIVE if CL.ROWS else X["lead"])[i]}</p><div class="chips ncsubjs" role="group">{schips}</div>'
            f'<div class="stats gstats ncstats">{tiles}</div>'
            f'<div class="nctwo"><div class="card ncladder"><h2>{X["ladder_h"][i]}</h2><p class="note">{X["ladder_p"][i]}</p>{ladder}</div>'
            f'<div><h2>{X["chart_h"][i]}</h2><p class="note">{X["chart_p"][i]}</p>{chart}{how}</div></div>'
            f'<h2 id="nclist">{X["list_h"][i]}</h2>{tools}<div class="ncgrid" id="ncgrid">{cards}</div>'
            f'<p class="note" id="ncnone" hidden>{X["none"][i]}</p><p class="note">{X["note"][i]}</p>{js}')

def teaser(subj, i, href):
    """Block for a subject teacher's profile."""
    st = stats(subj)
    if not st:
        return ""
    return (f'<h2>{X["prof_h"][i]}</h2><a class="card ncteaser" href="{href(SUB)}"><span class="nclv" style="--lc:{LVCOL["A+"]}">{st["n"]}</span>'
            f'<div><b>{SUBJ[subj][i]}</b><p>{X["prof_p"][i].format(s=SUBJ[subj][i], n=st["n"], t=st["top"])}</p></div><span class="acgo2">{X["open"][i]} →</span></a>')
