# Teachers' birthdays (month, day, year) — published with the teachers' consent (Nov 2026).
BDAY = {
 "Аманбаева Қуралай": (12, 13, 2004),
 "Артикова Шахноза": (8, 8, 1995),
 "Арзибаев Толисбай": (11, 1, 1999),
 "Айназаров Ажинияз": (12, 10, 1995),
 "Айназаров Қурбаназар": (8, 26, 1992),
 "Айтмуратова Дилфуза": (9, 17, 1993),
 "Бегалиева Жарқин": (2, 21, 1993),
 "Бердибаев Саламат": (2, 19, 2005),
 "Давирханов Женисбай": (5, 2, 1997),
 "Дилмуратов Дамир": (5, 24, 2003),
 "Елмуратова Тоти": (2, 19, 1984),
 "Ережепов Зухратдин": (11, 12, 1996),
 "Есбергенов Атабек": (6, 19, 1999),
 "Исмайлова Гулмира": (7, 27, 1991),
 "Жалғасова Оркенай": (6, 25, 2003),
 "Жангабаева Наргиза": (3, 9, 1999),
 "Жарилқасинов Айназар": (2, 18, 2002),
 "Жолдасбаев Базарбай": (11, 16, 1997),
 "Кеунимжаев Абдуғаний": (12, 26, 2000),
 "Мамутова Зинехан": (5, 10, 1991),
 "Назбергенова Зияда": (7, 15, 1987),
 "Оразалиева Рисгул": (9, 25, 1993),
 "Осербаева Зулфия": (3, 30, 1996),
 "Пиримбетов Алписбай": (2, 23, 1977),
 "Қарлибаева Гулшахра": (1, 12, 1992),
 "Қудайбергенов Махмут": (2, 28, 1999),
 "Қурбанбаева Малика": (8, 30, 1998),
 "Қутлимуратов Сарманбек": (8, 8, 1997),
 "Салиева Элмира": (5, 3, 1996),
 "Сапаров Мансур": (11, 1, 1995),
 "Сарсенбаев Данияр": (2, 13, 1994),
 "Сейтназаров Темирбек": (9, 25, 1980),
 "Шукириллаев Науризбай": (3, 15, 1998),
 "Тажимуратова Зияда": (11, 17, 1974),
 "Темирханова Айнура": (8, 10, 2003),
 "Тулепов Султан": (2, 6, 1993),
 "Умирбекова Фатима": (2, 17, 2000),
 "Утениязова Абадан": (11, 18, 1992),
 "Утешова Гулбахар": (9, 13, 2003),
 "Узақбаева Айсанем": (11, 13, 2001),
 "Худайбергенова Қумар": (10, 6, 1996),
 "Зарипбаев Ажиняз": (6, 12, 1998),
}

MONTHS = {"kaa": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
          "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
          "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]}

def fmt(md, lang, year=True):
    mo, d = md[0], md[1]
    y = f" {md[2]}" if year and len(md) > 2 else ""
    if lang == "ru":
        return f"{d} {MONTHS[lang][mo - 1]}{y}" + (" г." if y else "")
    if lang == "en":
        return f"{d} {MONTHS[lang][mo - 1]}{y}"
    return (f"{md[2]}-jıl " if y and lang == "kaa" else f"{md[2]}-yil " if y else "") + f"{d}-{MONTHS[lang][mo - 1]}"

T = {"bd": ("Tuwılǵan kúni", "Birthday", "Tug‘ilgan kuni", "День рождения"),
     "today": ("Búgin {n} tuwılǵan kúni! Qutlıqlaymız! 🎉", "Today is {n}’s birthday! Happy birthday! 🎉", "Bugun {n}ning tug‘ilgan kuni! Tabriklaymiz! 🎉", "Сегодня день рождения у {n}! Поздравляем! 🎉"),
     "tomorrow": ("erteń", "tomorrow", "ertaga", "завтра"),
     "in": ("{n} kúnnen keyin", "in {n} days", "{n} kundan keyin", "через {n} дн."),
     "today_s": ("búgin! 🎉", "today! 🎉", "bugun! 🎉", "сегодня! 🎉"),
     "up_h": ("Jaqın arada tuwılǵan kúnler", "Upcoming birthdays", "Yaqinlashayotgan tug‘ilgan kunlar", "Ближайшие дни рождения"),
     "up_p": ("Ustazlarımızdı tuwılǵan kúni menen qutlıqlawdı umıtpań!", "Don’t forget to congratulate our teachers!", "Ustozlarimizni tabriklashni unutmang!", "Не забудьте поздравить наших учителей!"),
     "age": ("{n} jas", "{n} years old", "{n} yosh", "{n} {y}"),
     "turns": ("Búgin {n} jasqa toldı!", "Turns {n} today!", "Bugun {n} yoshga to‘ldi!", "Сегодня исполняется {n}!"),
     "turns_s": ("{n} jasqa toladı", "turns {n}", "{n} yoshga to‘ladi", "исполнится {n}"),
     "wish": ("Qutlıqlaw", "Send wishes", "Tabriklash", "Поздравить")}

JS = r"""<script>(function(){var f=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date()).split('-'),Y=+f[0],M=+f[1],D=+f[2];
var t0=Date.UTC(Y,M-1,D);function left(m,d){var t=Date.UTC(Y,m-1,d);if(t<t0)t=Date.UTC(Y+1,m-1,d);return Math.round((t-t0)/864e5)}
window.__bdLeft=left;
document.querySelectorAll('[data-bd]').forEach(function(e){var p=e.dataset.bd.split('-'),n=left(+p[0],+p[1]),o=e.querySelector('.bdleft');
 if(p[2]){var a=Y-(+p[2])-((M<+p[0]||(M==+p[0]&&D<+p[1]))?1:0),g=e.querySelector('.bdage');if(g){var v=n===0?a:(g.dataset.next?a+1:a),m10=v%10,m100=v%100;g.textContent=g.dataset.f.replace('{n}',v).replace('{y}',(m10==1&&m100!=11)?'год':(m10>=2&&m10<=4&&(m100<12||m100>14))?'года':'лет');g.hidden=false}}
 if(o){o.textContent=n===0?o.dataset.t:n===1?o.dataset.tm:o.dataset.in.replace('{n}',n);o.hidden=false}
 if(n===0){e.classList.add('bdtoday');var b=document.getElementById('bdban');if(b)b.hidden=false}});
var L=document.getElementById('bdup');if(L){var it=[].slice.call(L.children);it.forEach(function(c){var p=c.dataset.bd.split('-');c.dataset.n=left(+p[0],+p[1])});
 it.sort(function(a,b){return a.dataset.n-b.dataset.n});it.forEach(function(c,k){if(k<6){L.appendChild(c);c.hidden=false}else c.remove()})}
})();</script>"""
