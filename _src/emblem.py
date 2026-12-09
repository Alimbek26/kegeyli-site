# "Our emblem" section on the About page: an interactive photo of the emblem wall with numbered hotspots,
# a synced list of the emblem's elements, the two flags, colours and downloads. 4 languages.
# The meanings describe each element and its common symbolism; replace NOTE / texts if the school has an official description.
L = lambda a, b, c, d: (a, b, c, d)

H = L("Mektebimizdiń emblemasi", "Our emblem", "Maktabimiz emblemasi", "Наша эмблема")
INTRO = L("Emblema mektebimizdiń kirisinde, Ózbekstan hám Qaraqalpaqstan Respublikası bayraqlarınıń ortasında turadı. Hár bir elementti basıp, onıń mánisin oqıń.",
          "The emblem hangs at the school entrance, between the flags of Uzbekistan and the Republic of Karakalpakstan. Tap any element to see what it stands for.",
          "Emblema maktabimiz kirish qismida, O‘zbekiston va Qoraqalpog‘iston Respublikasi bayroqlari o‘rtasida turadi. Har bir elementni bosib, uning ma’nosini o‘qing.",
          "Эмблема висит у входа в школу, между флагами Узбекистана и Республики Каракалпакстан. Нажмите на любой элемент, чтобы узнать его значение.")
NOTE = L("Tómende emblema elementleri hám olardıń keń tarqalǵan mánisi berilgen; mekteptiń rásmiy túsindirmesi keyinirek qosıladı.",
         "Below are the elements of the emblem and what they commonly symbolise; the school’s official description will be added later.",
         "Quyida emblema elementlari va ularning keng tarqalgan ma’nosi berilgan; maktabning rasmiy izohi keyinroq qo‘shiladi.",
         "Ниже — элементы эмблемы и их распространённое значение; официальное описание школы будет добавлено позже.")
TAP = L("Elementti basıń", "Tap an element", "Elementni bosing", "Нажмите на элемент")
PREV = L("Aldıńǵı", "Previous", "Oldingi", "Назад")
NEXT = L("Keyingi", "Next", "Keyingi", "Далее")
TOUR = L("Barlıǵın kórsetiw", "Show me all", "Hammasini ko‘rsatish", "Показать все")
STOP = L("Toqtatıw", "Stop", "To‘xtatish", "Стоп")
COLORS_H = L("Emblema reńleri", "Emblem colours", "Emblema ranglari", "Цвета эмблемы")
COPY = L("Kóshiriw", "Copy", "Nusxalash", "Копировать")
COPIED = L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓")
DL_H = L("Júklep alıw", "Download", "Yuklab olish", "Скачать")
DL = (("files/logo/kegeyli-logo-1024.png", L("Logotip, PNG (1024 px)", "Logo, PNG (1024 px)", "Logotip, PNG (1024 px)", "Логотип, PNG (1024 px)")),
      ("photos/emblem.jpg", L("Emblema diywalı, súwret", "Emblem wall, photo", "Emblema devori, surat", "Стена с эмблемой, фото")))
DL_NOTE = L("Emblemanı mektep haqqındaǵı materiallarda paydalanıwǵa boladı; ózgertpeń hám reńin buzbań.",
            "You may use the emblem in materials about the school; please don’t alter its shape or colours.",
            "Emblemadan maktab haqidagi materiallarda foydalanish mumkin; shakli va rangini o‘zgartirmang.",
            "Эмблему можно использовать в материалах о школе; не меняйте её форму и цвета.")
ALT = L("Ózbekstan hám Qaraqalpaqstan bayraqları arasındaǵı mektep emblemasi", "The school emblem between the flags of Uzbekistan and Karakalpakstan",
        "O‘zbekiston va Qoraqalpog‘iston bayroqlari orasidagi maktab emblemasi", "Эмблема школы между флагами Узбекистана и Каракалпакстана")

# (x %, y %) on photos/emblem.jpg, colour, icon, title, text
PARTS = [
 (31.5, 38.5, "#1f3fd6", '<path d="M12 2l3 5 6 1-4 4 1 6-6-3-6 3 1-6-4-4 6-1z"/>',
  L("Segiz múyeshli juldız", "Eight-pointed star", "Sakkiz qirrali yulduz", "Восьмиконечная звезда"),
  L("Sırtqı ramka — bir-birin kesip ótetuǵın eki kvadrat. Bul Orta Aziya oyıw-órnekleriniń klassik motivi; kóbinese úylesimlilik hám teń salmaqlılıqtı ańlatadı.",
    "The outer frame: two overlapping squares that form an eight-pointed star, a classic motif of Central Asian ornament. It is commonly read as harmony and balance.",
    "Tashqi ramka — bir-birini kesib o‘tadigan ikki kvadrat. Bu O‘rta Osiyo naqshlarining klassik motivi; ko‘pincha uyg‘unlik va muvozanatni anglatadi.",
    "Внешняя рамка — два наложенных квадрата, образующих восьмиконечную звезду, классический мотив среднеазиатского орнамента. Обычно её понимают как гармонию и равновесие.")),
 (53.5, 26.0, "#0b5f78", '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
  L("Baylanısqan noqatlı globus", "Globe with linked points", "Bog‘langan nuqtali globus", "Глобус со связанными точками"),
  L("Meridian hám parallelleri bar globus, onıń ústinde tarmaq sıyaqlı baylanısqan noqatlar. Bul xalıqaralıq kózqarastı hám zamanagóy ilim-texnologiyanı — mektebimizdiń matematika, inglis tili hám STEM baǵdarın eske saladı.",
    "A globe with lines of latitude and longitude, and points linked like a network. It suggests an international outlook and modern science and technology — our focus on maths, English and STEM.",
    "Meridian va parallellari bor globus, uning ustida tarmoq kabi bog‘langan nuqtalar. Bu xalqaro dunyoqarash va zamonaviy fan-texnologiyani — maktabimizning matematika, ingliz tili va STEM yo‘nalishini eslatadi.",
    "Глобус с меридианами и параллелями и точками, связанными, как сеть. Он напоминает о международном кругозоре и современной науке и технике — нашем профиле: математика, английский и STEM.")),
 (48.7, 37.4, "#2a7fd1", '<path d="M3 13c4 0 6-3 8-7 1 3 3 5 6 5l4-2-2 4c-2 4-6 6-11 6-2 0-4-1-5-2l3-1z"/>',
  L("Kepter", "Dove", "Kaptar", "Голубь"),
  L("Globustıń ortasındaǵı ushıp baratırǵan kepter — tınıshlıq hám meyirimliliktiń álemlik belgisi.",
    "A dove in flight at the heart of the globe — the universal sign of peace and kindness.",
    "Globus markazidagi uchib borayotgan kaptar — tinchlik va mehribonlikning umumjahon belgisi.",
    "Летящий голубь в центре глобуса — всемирный символ мира и доброты.")),
 (62.0, 34.0, "#7c3aed", '<path d="M4 18c2-8 6-12 14-14-2 4-2 8 0 12-5 0-9 1-14 2z"/>',
  L("Eki qanat", "Two wings", "Ikki qanot", "Два крыла"),
  L("Globustı eki tárepten qorshap turǵan iymek qanatlar. Olar ǵamxorlıq hám qollap-quwatlawdı, sonday-aq joqarıǵa umtılıwdı ańlatadı.",
    "Curved wings hold the globe from both sides. They are often seen as care and support — and as aspiration, the wish to rise higher.",
    "Globusni ikki tomondan o‘rab turgan egilgan qanotlar. Ular g‘amxo‘rlik va qo‘llab-quvvatlashni, shuningdek yuqoriga intilishni anglatadi.",
    "Изогнутые крылья обнимают глобус с двух сторон. Их часто понимают как заботу и поддержку — и как стремление подняться выше.")),
 (49.7, 46.2, "#b45309", '<path d="M2 5h7a3 3 0 0 1 3 3v12a2 2 0 0 0-2-2H2zM22 5h-7a3 3 0 0 0-3 3v12a2 2 0 0 1 2-2h8z"/>',
  L("Ashıq kitap", "Open book", "Ochiq kitob", "Открытая книга"),
  L("Bilim hám oqıw — mekteptiń tiykarı. Kitap barlıq basqa elementlerdi kóterip turǵanday kórinedi.",
    "Knowledge and learning — the foundation of the school. The book seems to carry every other element above it.",
    "Bilim va o‘qish — maktabning asosi. Kitob boshqa barcha elementlarni ko‘tarib turgandek ko‘rinadi.",
    "Знания и учёба — основа школы. Книга словно держит на себе все остальные элементы.")),
 (49.8, 53.6, "#0f766e", '<path d="M12 2c4 5 5 9 0 20C7 11 8 7 12 2z"/><path d="M12 9v13"/>',
  L("Ushlı element", "Pointed tip", "Uchli element", "Остриё"),
  L("Kitaptıń astındaǵı qálemniń ushı yamasa ónip shıǵıp kiyatırǵan búrshik sıyaqlı ushlı forma — jazıw, ósiw hám oqıwshı jolınıń birinshi qádemi.",
    "Below the book, a pointed shape like a pen nib or a sprouting bud — writing, growth and the first step on a student’s path.",
    "Kitob ostidagi qalam uchi yoki unib chiqayotgan kurtak kabi uchli shakl — yozish, o‘sish va o‘quvchi yo‘lining birinchi qadami.",
    "Под книгой — заострённая форма, похожая на перо или распускающийся бутон: письмо, рост и первый шаг на пути ученика.")),
 (11.5, 46.5, "#1d4ed8", '<path d="M5 21V4M5 4h12l-2 4 2 4H5"/>',
  L("Ózbekstan Respublikasınıń mámleketlik bayraǵı", "State flag of Uzbekistan", "O‘zbekiston Respublikasi Davlat bayrog‘i", "Государственный флаг Узбекистана"),
  L("Kók, aq hám jasıl jolaqlar, olardıń arasında jińishke qızıl sızıqlar, aysha hám 12 juldız.",
    "Blue, white and green bands separated by thin red stripes, with a crescent moon and 12 stars.",
    "Ko‘k, oq va yashil yo‘llar, ular orasida ingichka qizil chiziqlar, oy va 12 yulduz.",
    "Синяя, белая и зелёная полосы, разделённые тонкими красными линиями, с полумесяцем и 12 звёздами.")),
 (90.5, 52.0, "#ca8a04", '<path d="M5 21V4M5 4h12l-2 4 2 4H5"/>',
  L("Qaraqalpaqstan Respublikasınıń bayraǵı", "Flag of the Republic of Karakalpakstan", "Qoraqalpog‘iston Respublikasi bayrog‘i", "Флаг Республики Каракалпакстан"),
  L("Kók, sarı hám jasıl jolaqlar, olardıń arasında jińishke qızıl hám aq sızıqlar, aysha hám bes juldız.",
    "Blue, yellow and green bands separated by thin red and white stripes, with a crescent moon and five stars.",
    "Ko‘k, sariq va yashil yo‘llar, ular orasida ingichka qizil va oq chiziqlar, oy va besh yulduz.",
    "Синяя, жёлтая и зелёная полосы, разделённые тонкими красными и белыми линиями, с полумесяцем и пятью звёздами.")),
]
ALLV = L("Barlıq versiyalar hám ólshemler", "All versions and sizes", "Barcha versiyalar va o‘lchamlar", "Все версии и размеры")
COLORS = [("#0303ed", L("Emblema kógi", "Emblem blue", "Emblema ko‘ki", "Синий эмблемы")),
          ("#161982", L("Logotip fonı", "Logo background", "Logotip foni", "Фон логотипа")),
          ("#dbccc4", L("Logotip sızıqları", "Logo lines", "Logotip chiziqlari", "Линии логотипа")),
          ("#ccd4fb", L("Jaqtılıq", "Glow", "Yorug‘lik", "Подсветка"))]


def _svg(p, s=20):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'


def section(i, up):
    dots = "".join(f'<button type="button" class="emdot" data-k="{k}" style="left:{x}%;top:{y}%;--c:{c}" aria-label="{t[i]}"><span>{k + 1}</span></button>'
                   for k, (x, y, c, ic, t, p) in enumerate(PARTS))
    items = "".join(f'<li><button type="button" class="emit" data-k="{k}" style="--c:{c}" aria-expanded="false"><span class="emn">{k + 1}</span>'
                    f'<span class="emic">{_svg(ic)}</span><b>{t[i]}</b><i aria-hidden="true">›</i></button><div class="emtx"><p>{p[i]}</p></div></li>'
                    for k, (x, y, c, ic, t, p) in enumerate(PARTS))
    cols = "".join(f'<button type="button" class="emcol" data-hex="{h}" data-ok="{COPIED[i]}" title="{COPY[i]}"><span style="background:{h}"></span><b>{n[i]}</b><code>{h}</code></button>' for h, n in COLORS)
    dls = "".join(f'<a class="btn s" href="{up}{f}" download>⤓ {n[i]}</a>' for f, n in DL)
    dls += f'<a class="btn p" href="{up}{("", "en/", "uz/", "ru/")[i]}logo/">{ALLV[i]} →</a>'
    js = ("<script>(function(){var r=document.getElementById('emblem');if(!r)return;var D=r.querySelectorAll('.emdot'),I=r.querySelectorAll('.emit'),cap=r.querySelector('.emcap'),n=I.length,cur=-1,tm=null,tb=r.querySelector('.emtour');"
          "function set(k,scroll){cur=k;D.forEach(function(d,j){d.classList.toggle('on',j===k);d.setAttribute('aria-pressed',j===k)});I.forEach(function(b,j){var on=j===k;b.classList.toggle('on',on);b.setAttribute('aria-expanded',on);b.parentNode.classList.toggle('open',on)});"
          "r.querySelector('.emfig').classList.toggle('focus',k>=0);if(k>=0){var b=I[k];cap.innerHTML='<b>'+(k+1)+' · '+b.querySelector('b').textContent+'</b>';cap.style.setProperty('--c',b.style.getPropertyValue('--c'));"
          "if(scroll&&window.innerWidth<820)b.scrollIntoView({block:'nearest',behavior:'smooth'})}}"
          "function stop(){if(tm){clearInterval(tm);tm=null;tb.textContent=tb.dataset.go;tb.classList.remove('on')}}"
          "D.forEach(function(d){d.onclick=function(){stop();set(+d.dataset.k,true)}});I.forEach(function(b){b.onclick=function(){stop();var k=+b.dataset.k;set(cur===k?-1:k,false)}});"
          "r.querySelector('.emprev').onclick=function(){stop();set((cur-1+n)%n,true)};r.querySelector('.emnext').onclick=function(){stop();set((cur+1)%n,true)};"
          "tb.onclick=function(){if(tm){stop();return}tb.textContent=tb.dataset.stop;tb.classList.add('on');set((cur+1)%n,false);tm=setInterval(function(){if(cur>=n-1){stop();return}set(cur+1,false)},3200)};"
          "r.addEventListener('keydown',function(e){if(e.key==='ArrowRight'){stop();set((cur+1)%n,true)}else if(e.key==='ArrowLeft'){stop();set((cur-1+n)%n,true)}});"
          "r.querySelectorAll('.emcol').forEach(function(c){c.onclick=function(){var h=c.dataset.hex,o=c.querySelector('code');(navigator.clipboard?navigator.clipboard.writeText(h):Promise.reject()).then(function(){o.textContent=c.dataset.ok;setTimeout(function(){o.textContent=h},1500)},function(){})}});"
          "set(0,false)})();</script>")
    return (f'<section id="emblem" class="emsec"><h2 class="ah">{H[i]}</h2><p>{INTRO[i]}</p>'
            f'<div class="emwrap"><figure class="emfig"><img src="{up}photos/emblem.jpg" alt="{ALT[i]}" width="1100" height="1138" loading="lazy">{dots}'
            f'<figcaption class="emcap">{TAP[i]}</figcaption></figure>'
            f'<div class="empanel"><div class="emctl"><button type="button" class="emprev" aria-label="{PREV[i]}">‹</button><button type="button" class="emnext" aria-label="{NEXT[i]}">›</button>'
            f'<button type="button" class="emtour" data-go="▶ {TOUR[i]}" data-stop="■ {STOP[i]}">▶ {TOUR[i]}</button></div>'
            f'<ol class="emlist">{items}</ol><p class="note">{NOTE[i]}</p></div></div>'
            f'<div class="emfoot"><div><h3>{COLORS_H[i]}</h3><div class="emcols">{cols}</div></div>'
            f'<div><h3>{DL_H[i]}</h3><div class="emdl"><img src="{up}logo-512.png" alt="" width="72" height="72" loading="lazy"><div><p class="btns">{dls}</p><p class="note">{DL_NOTE[i]}</p></div></div></div></div>'
            f'</section>' + js)
