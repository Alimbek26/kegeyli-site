# Weather page (weather/), opened from the small label on the home page photo (homewx.py). Prefix `wp-`, own <style> below.
# It answers what a family asks: how cold is it now, what will the next 24 hours be like, what to wear on the way to school
# and home, the week, wind and light, the air (dust matters near the Aral Sea).
# Everything is read in the browser from Open-Meteo (CC BY 4.0: the credit with the link must stay), saved 15 minutes in
# sessionStorage 'kq-wp'; it also refreshes 'kq-wx', so the label and this page show the same number.
# Lesson times = BELLS, days without lessons = CAL.closed (both given by build.py). Advice rules = tip() in JS: plain clothes
# advice by the "feels like" temperature, never a decision about closing the school.
import html as _html, json

L = lambda a, b, c, d: (a, b, c, d)
e = _html.escape
SUB = "weather/"
NAME = L("Kegeylide hawa rayı", "Weather in Kegeyli", "Kegeylida ob-havo", "Погода в Кегейли")
DESC = L("Kegeylide házir hám keyingi 7 kúnde hawa rayı: saatlar boyınsha temperatura, mektep jolında ne kiyiw kerek, samal, hawa sapası hám shań.",
         "Weather in Kegeyli now and for 7 days: temperature by the hour, what to wear on the way to school, wind, air quality and dust.",
         "Kegeylida hozir va keyingi 7 kunda ob-havo: soatlar bo‘yicha harorat, maktab yo‘lida nima kiyish kerak, shamol, havo sifati va chang.",
         "Погода в Кегейли сейчас и на 7 дней: температура по часам, что надеть в школу, ветер, качество воздуха и пыль.")
T = {
 "feels": L("{t} bolıp seziledi", "Feels like {t}", "{t} kabi seziladi", "Ощущается как {t}"),
 "n24": L("Keyingi 24 saat", "Next 24 hours", "Keyingi 24 soat", "Ближайшие 24 часа"),
 "now": L("házir", "now", "hozir", "сейчас"),
 "les": L("Sabaqlar", "Lessons", "Darslar", "Уроки"),
 "wind": L("Samal", "Wind", "Shamol", "Ветер"), "ms": L("m/s", "m/s", "m/s", "м/с"),
 "gust": L("eń kúshlisi {v}", "gusts up to {v}", "eng kuchlisi {v}", "порывы до {v}"),
 "pp": L("Jawın itimalı", "Chance of rain or snow", "Yog‘in ehtimoli", "Вероятность осадков"),
 "road": L("Mektep jolında", "On the way to school", "Maktab yo‘lida", "По дороге в школу"),
 "go": L("Mektepke", "To school", "Maktabga", "В школу"), "back": L("Úyge", "Home", "Uyga", "Домой"),
 "today": L("Búgin", "Today", "Bugun", "Сегодня"), "tom": L("Erteń", "Tomorrow", "Ertaga", "Завтра"),
 "nosch": L("Sabaqlar joq.", "No lessons.", "Darslar yo‘q.", "Уроков нет."),
 "out": L("Sırtqa shıqqanda", "Going outside", "Tashqariga chiqqanda", "Выходя на улицу"),
 "pt": (L("Azanda", "Morning", "Ertalab", "Утром"), L("Túste", "Afternoon", "Tushda", "Днём"), L("Keshte", "Evening", "Kechqurun", "Вечером")),
 "week": L("7 kún", "7 days", "7 kun", "7 дней"),
 "weekp": L("Kúndi bassańız, joqarıdaǵı grafik sol kúndi kórsetedi.", "Press a day to see it in the chart above.", "Kunni bossangiz, yuqoridagi grafik o‘sha kunni ko‘rsatadi.", "Нажмите на день, и график выше покажет его."),
 "more": L("Házirgi jaǵday", "Right now", "Hozirgi holat", "Прямо сейчас"),
 "hum": L("Hawa ıǵallıǵı", "Humidity", "Havo namligi", "Влажность"),
 "prs": L("Hawa basımı", "Air pressure", "Havo bosimi", "Давление"), "mm": L("mm", "mmHg", "mm", "мм рт. ст."),
 "rise": L("Quyash shıǵıwı", "Sunrise", "Quyosh chiqishi", "Восход"), "set": L("Quyash batıwı", "Sunset", "Quyosh botishi", "Закат"),
 "light": L("kún uzınlıǵı {h} saat {m} min", "{h} h {m} min of daylight", "kun uzunligi {h} soat {m} daqiqa", "световой день {h} ч {m} мин"),
 "uv": L("Quyash nurı (UV)", "Sun strength (UV)", "Quyosh nuri (UV)", "Солнце (УФ)"),
 "uvl": (L("tómen", "low", "past", "низкий"), L("ortasha", "moderate", "o‘rtacha", "умеренный"), L("joqarı, bas kiyim kiyiń", "high, wear a hat", "yuqori, bosh kiyim kiying", "высокий, наденьте головной убор"), L("júdá joqarı, túste kóleńkede bolıń", "very high, stay in the shade at midday", "juda yuqori, tushda soyada bo‘ling", "очень высокий, в полдень будьте в тени")),
 "air": L("Hawa sapası hám shań", "Air quality and dust", "Havo sifati va chang", "Качество воздуха и пыль"),
 "airl": (L("Jaqsı", "Good", "Yaxshi", "Хорошее"), L("Qanaatlandırarlı", "Fair", "Qoniqarli", "Удовлетворительное"), L("Ortasha", "Moderate", "O‘rtacha", "Среднее"), L("Jaman", "Poor", "Yomon", "Плохое"), L("Júdá jaman", "Very poor", "Juda yomon", "Очень плохое"), L("Oǵada jaman", "Extremely poor", "O‘ta yomon", "Крайне плохое")),
 "airp": (L("Sırtta erkin oynaw múmkin.", "Fine for playing outside.", "Tashqarida bemalol o‘ynash mumkin.", "Можно спокойно гулять."),
          L("Kópshilik ushın jaqsı. Hawaǵa sezgir adamlar ózin baqlasın.", "Fine for most people. Take care if you are sensitive to air.", "Ko‘pchilik uchun yaxshi. Havoga sezgir odamlar o‘zini kuzatsin.", "Для большинства хорошо. Чувствительным людям стоит следить за самочувствием."),
          L("Sırttaǵı awır sporttı azaytıń.", "Cut down on hard sport outside.", "Tashqaridagi og‘ir sportni kamaytiring.", "Сократите тяжёлые тренировки на улице."),
          L("Sırtta az bolıń, áynekti jabıń.", "Spend less time outside and close the windows.", "Tashqarida kam bo‘ling, derazani yoping.", "Меньше бывайте на улице, закройте окна.")),
 "dust": L("Shań", "Dust", "Chang", "Пыль"), "dust0": L("Shań boranı kútilmeydi", "No dust storm expected", "Chang bo‘roni kutilmaydi", "Пыльной бури не ожидается"),
 "dust1": L("Shań kóteriliwi múmkin: {t}", "Dust may rise: {t}", "Chang ko‘tarilishi mumkin: {t}", "Возможна пыль: {t}"),
 "pm": L("Mayda bóleksheler PM2.5", "Fine particles PM2.5", "Mayda zarralar PM2.5", "Мелкие частицы PM2.5"), "pm10": L("Bóleksheler PM10", "Particles PM10", "Zarralar PM10", "Частицы PM10"),
 "ug": L("µg/m³", "µg/m³", "µg/m³", "мкг/м³"),
 "noair": L("Hawa sapası haqqında maǵlıwmat házir joq.", "No air quality data right now.", "Havo sifati haqida ma’lumot hozir yo‘q.", "Данных о качестве воздуха сейчас нет."),
 "upd": L("Jańalanǵan waqtı {t}", "Updated at {t}", "Yangilangan vaqti {t}", "Обновлено в {t}"), "again": L("Jańalaw", "Refresh", "Yangilash", "Обновить"),
 "src": L("Hawa rayı maǵlıwmatları:", "Weather data by", "Ob-havo ma’lumotlari:", "Данные о погоде:"),
 "srcp": L("Bul kompyuter boljawı, mekteptegi termometr emes, sonlıqtan 1–2 gradusqa parıq qılıwı múmkin. Sabaqlar ózgerse, mektep daǵaza beredi.",
           "This is a computer forecast, not a thermometer at the school, so it can be 1–2 degrees off. If lessons change, the school announces it.",
           "Bu kompyuter prognozi, maktabdagi termometr emas, shuning uchun 1–2 darajaga farq qilishi mumkin. Darslar o‘zgarsa, maktab e’lon beradi.",
           "Это компьютерный прогноз, а не термометр в школе, поэтому возможна разница в 1–2 градуса. Если уроки изменятся, школа объявит об этом."),
 "ann": L("Mektep daǵazaları", "School announcements", "Maktab e’lonlari", "Объявления школы"),
 "load": L("Hawa rayı júklenip atır…", "Loading the weather…", "Ob-havo yuklanmoqda…", "Погода загружается…"),
 "err": L("Hawa rayı xızmeti juwap bermedi. Internetti tekserip, «Jańalaw»dı basıń.", "The weather service did not answer. Check your internet and press Refresh.", "Ob-havo xizmati javob bermadi. Internetni tekshirib, «Yangilash»ni bosing.", "Сервис погоды не ответил. Проверьте интернет и нажмите «Обновить»."),
 "nojs": L("Hawa rayın kóriw ushın brauzerde JavaScript qosıwlı bolıwı kerek.", "Turn on JavaScript in your browser to see the weather.", "Ob-havoni ko‘rish uchun brauzerda JavaScript yoqilgan bo‘lishi kerak.", "Чтобы увидеть погоду, включите JavaScript в браузере."),
 # clothes: by "feels like"
 "c": (L("Júdá suwıq: qalıń kiyiń, betińizdi de jabıń", "Very cold: wrap up and cover your face", "Juda sovuq: qalin kiyining, yuzingizni ham yoping", "Очень холодно: оденьтесь тепло, закройте лицо"),
       L("Qalıń kurtka, bas kiyim hám qolǵap", "Thick coat, hat and gloves", "Qalin kurtka, bosh kiyim va qo‘lqop", "Тёплая куртка, шапка и перчатки"),
       L("Jıllı kurtka hám bas kiyim", "Warm coat and a hat", "Issiq kurtka va bosh kiyim", "Тёплая куртка и шапка"),
       L("Kurtka kerek", "You need a jacket", "Kurtka kerak", "Нужна куртка"),
       L("Jeńil kurtka yamasa sviter", "Light jacket or a sweater", "Yengil kurtka yoki sviter", "Лёгкая куртка или свитер"),
       L("Jeńil kiyim jetedi", "Light clothes are enough", "Yengil kiyim yetadi", "Достаточно лёгкой одежды"),
       L("Issı: bas kiyim kiyiń, suw alıń", "Hot: wear a hat and take water", "Issiq: bosh kiyim kiying, suv oling", "Жарко: наденьте головной убор, возьмите воду")),
 "x": {"ice": L("Jol taygaq bolıwı múmkin", "The road may be slippery", "Yo‘l sirpanchiq bo‘lishi mumkin", "Дорога может быть скользкой"), "rain": L("Shatır alıń", "Take an umbrella", "Soyabon oling", "Возьмите зонт"),
       "wind": L("Kúshli samal", "Strong wind", "Kuchli shamol", "Сильный ветер"), "fog": L("Duman, joldan abaylap ótiń", "Fog, cross the road carefully", "Tuman, yo‘ldan ehtiyot bo‘lib o‘ting", "Туман, осторожно переходите дорогу"),
       "dust": L("Shań bolıwı múmkin, áynekti jabıń", "Dust is possible, close the windows", "Chang bo‘lishi mumkin, derazani yoping", "Возможна пыль, закройте окна")},
 "dir": (L("arqadan", "from the north", "shimoldan", "северный"), L("arqa-shıǵıstan", "from the north-east", "shimoli-sharqdan", "северо-восточный"), L("shıǵıstan", "from the east", "sharqdan", "восточный"), L("qubla-shıǵıstan", "from the south-east", "janubi-sharqdan", "юго-восточный"),
         L("qubladan", "from the south", "janubdan", "южный"), L("qubla-batıstan", "from the south-west", "janubi-g‘arbdan", "юго-западный"), L("batıstan", "from the west", "g‘arbdan", "западный"), L("arqa-batıstan", "from the north-west", "shimoli-g‘arbdan", "северо-западный")),
}

# 48×48 drawings of one family with resources.py: line = currentColor, one amber part
A = 'fill="#f2b230" stroke="none"'
_CL = '<path d="M14 38a9 9 0 0 1-1-17.900A12 12 0 0 1 36 18a10 10 0 0 1-1 20z"/>'
_CU = '<path d="M14 31a8.500 8.500 0 0 1-1-16.900A12 12 0 0 1 36 12a9.500 9.500 0 0 1-1 19z"/>'
IC = {
 "clear": f'<circle {A} cx="24" cy="24" r="9"/><path d="M24 4v6M24 38v6M4 24h6M38 24h6M10 10l4 4M34 34l4 4M38 10l-4 4M14 34l-4 4"/>',
 "clearn": f'<path {A} d="M39 29A17 17 0 1 1 20 8a13.500 13.500 0 0 0 19 21z"/><path d="M36 8v8M32 12h8M42 20v4M40 22h4"/>',
 "partly": f'<circle {A} cx="32" cy="15" r="8"/><path d="M32 2v2M45 15h-2M41 6l-1 1M23 6l1 1"/><path d="M13 42a8.500 8.500 0 0 1-1-16.900A11 11 0 0 1 33 24a9 9 0 0 1-1 18z"/>',
 "partlyn": f'<path {A} d="M44 17A11 11 0 1 1 31 4a9 9 0 0 0 13 13z"/><path d="M13 42a8.500 8.500 0 0 1-1-16.900A11 11 0 0 1 33 24a9 9 0 0 1-1 18z"/>',
 "cloudy": f'<path {A} d="M30 11a9 9 0 0 1 9 7 8 8 0 0 1 4 12c-1-7-6-8-8-9-1-5-5-8-10-9z"/>{_CL}',
 "fog": f'<path {A} d="M10 27h28v4H10z"/><path d="M12 20a12 12 0 0 1 24 0M6 20h36M14 38h30M4 38h4M10 45h22"/>',
 "rain": f'<path {A} d="M24 34c3 4 4 6 4 7.500a4 4 0 0 1-8 0c0-1.500 1-3.500 4-7.500z"/>{_CU}<path d="M14 36l-2 5M35 36l-2 5"/>',
 "snow": f'<circle {A} cx="24" cy="40" r="3.500"/>{_CU}<path d="M13 36v6M10 39h6M35 36v6M32 39h6"/>',
 "storm": f'<path {A} d="M27 23 17 36h6l-3 10 11-14h-6l4-9z"/><path d="M12 31a8.500 8.500 0 0 1 1-16.900A12 12 0 0 1 36 12a9.500 9.500 0 0 1 1 18.900"/>',
}


def body(i, bells, closed, days, wx, place, ann_href):
    """bells = BELLS, closed = CAL.closed(i), days = weekday names (Monday first), wx = words of homewx.WX."""
    t = {k: ([x[i] for x in v] if isinstance(v[0], tuple) else v[i]) if isinstance(v, tuple) else {a: b[i] for a, b in v.items()} for k, v in T.items()}
    data = {"t": t, "b": [bells[0][0], bells[-1][1]], "o": [list(x[:3]) for x in closed], "d": list(days), "w": {k: v[2][i] for k, v in wx.items()}, "ic": IC}
    return (f'{CSS}<div class="wp" id="wp" aria-busy="true"><section class="wp-sky" aria-label="{e(NAME[i])}"><p class="wp-wait" id="wp-msg" role="status">{e(T["load"][i])}</p><noscript><p class="wp-wait">{e(T["nojs"][i])}</p></noscript><div id="wp-now"></div><div id="wp-ch"></div></section>'
            f'<div class="wp-two"><section id="wp-road" hidden></section><section id="wp-week" hidden></section></div>'
            f'<div class="wp-two wp-low"><section id="wp-more" hidden></section><section id="wp-air" hidden></section></div>'
            f'<div class="wp-src"><p><span id="wp-upd"></span> <button type="button" id="wp-again">{e(T["again"][i])}</button></p>'
            f'<p>{e(T["src"][i])} <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo.com</a> (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>). {e(T["srcp"][i])} <a href="{e(ann_href)}">{e(T["ann"][i])}</a></p></div></div>'
            f'<script id="wp-data" type="application/json">{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<" + chr(92) + "/")}</script><script>{JS}</script>')


JS = r"""(function(){
var D=JSON.parse(document.getElementById('wp-data').textContent),T=D.t,$=function(i){return document.getElementById(i)},K='kq-wp',M=9e5,W=null,AIR=null,AT=0,SEL=-1,CUR=0;
var B='latitude=42.78&longitude=59.61&timezone=Asia%2FTashkent';
var U='https://api.open-meteo.com/v1/forecast?'+B+'&forecast_days=8&wind_speed_unit=ms&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,is_day,wind_speed_10m,wind_direction_10m,wind_gusts_10m,surface_pressure&hourly=temperature_2m,apparent_temperature,precipitation_probability,weather_code,is_day,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,precipitation_probability_max,uv_index_max';
var V='https://air-quality-api.open-meteo.com/v1/air-quality?'+B+'&forecast_days=2&current=european_aqi,pm10,pm2_5&hourly=dust';
function kind(c){return c===0?'clear':c<=2?'partly':c===3?'cloudy':c<=48?'fog':(c>=71&&c<=77)||c===85||c===86?'snow':c>=95?'storm':'rain'}
function svg(c,day,s){var k=kind(c);if(!day&&(k==='clear'||k==='partly'))k+='n';return '<svg viewBox="0 0 48 48" width="'+s+'" height="'+s+'" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+D.ic[k]+'</svg>'}
function deg(v){var n=Math.round(v)||0;return(n<0?'\u2212':n>0?'+':'')+Math.abs(n)+'°'}
function f(s,o){return s.replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function pad(n){return(n<10?'0':'')+n}
/* Tashkent time (UTC+5, no summer time) */
function now(){var d=new Date(Date.now()+18e6);return{d:d.toISOString().slice(0,10),h:d.getUTCHours(),m:d.getUTCHours()*60+d.getUTCMinutes()}}
function min(s){var p=s.slice(-5).split(':');return +p[0]*60+ +p[1]}
function wd(d){return(new Date(d+'T00:00:00Z').getUTCDay()+6)%7}
function add(d,n){return new Date(Date.parse(d+'T00:00:00Z')+n*864e5).toISOString().slice(0,10)}
function school(d){return wd(d)<5&&!D.o.some(function(x){return d>=x[0]&&d<=x[1]})}
function dname(d){var N=now().d;return d===N?T.today:d===add(N,1)?T.tom:D.d[wd(d)]}
function idx(d,h){return W.hourly.time.indexOf(d+'T'+pad(h)+':00')}
function hour(k){var h=W.hourly;return{t:h.temperature_2m[k],a:h.apparent_temperature[k],p:h.precipitation_probability[k]||0,c:h.weather_code[k],day:h.is_day[k],w:h.wind_speed_10m[k],time:h.time[k]}}
function dust(iso){if(!AIR||!AIR.hourly)return 0;var k=AIR.hourly.time.indexOf(iso);return k<0?0:AIR.hourly.dust[k]||0}
function tip(x){var a=x.a,c=T.c[a<=-20?0:a<=-7?1:a<=3?2:a<=12?3:a<=19?4:a<=29?5:6],q=[c],k=kind(x.c),wet=k==='rain'||k==='storm'||k==='snow'||x.p>=50;
 if(wet&&x.t<=1)q.push(T.x.ice);else if(wet)q.push(T.x.rain);if(k==='fog')q.push(T.x.fog);if(x.w>=10)q.push(T.x.wind);if(dust(x.time)>=150)q.push(T.x.dust);return q}
/* ---- now ---- */
function drawNow(){var c=W.current,k=kind(c.weather_code);
 $('wp-now').innerHTML='<div class="wp-n"><div class="wp-ni">'+svg(c.weather_code,c.is_day,92)+'</div><div><b class="wp-big">'+deg(c.temperature_2m)+'</b></div><p class="wp-say"><b>'+D.w[k]+'</b><span>'+f(T.feels,{t:deg(c.apparent_temperature)})+'</span></p></div>'}
/* ---- the ribbon: 24 hours over the colour of the sky ---- */
function span(){var N=now(),d=SEL<0?N.d:W.daily.time[SEL],s=idx(d,SEL<0?N.h:0),n=Math.min(25,W.hourly.time.length-s),r=[];for(var j=0;j<n;j++)r.push(hour(s+j));return r}
var G=null;
function chart(){var P=span(),box=$('wp-ch'),w=Math.max(300,box.clientWidth),H=w<560?248:270,n=P.length,x=function(j){return 26+j*(w-52)/(n-1)},ts=P.map(function(p){return p.t}),lo=Math.min.apply(0,ts),hi=Math.max.apply(0,ts),r=Math.max(6,hi-lo),y=function(t){return 142-(t-(lo+hi-r)/2)/r*72},step=w<560?4:3;
 var stops='',t0=Date.parse(P[0].time+'Z'),t1=Date.parse(P[n-1].time+'Z'),off=function(s,dm){return((Date.parse(s+'Z')+dm*6e4-t0)/(t1-t0))},pts=[];
 W.daily.time.forEach(function(d,j){var a=W.daily.sunrise[j],b=W.daily.sunset[j];pts.push([off(a,-75),'#0e1b24'],[off(a,-5),'#8f5538'],[off(a,70),'#1f6377'],[off(b,-70),'#1f6377'],[off(b,5),'#8f5538'],[off(b,75),'#0e1b24'])});
 function mix(a,b,q){return'#'+[1,3,5].map(function(z){var u=parseInt(a.substr(z,2),16),v=parseInt(b.substr(z,2),16);return('0'+Math.round(u+(v-u)*q).toString(16)).slice(-2)}).join('')}
 function at(q){for(var j=1;j<pts.length;j++)if(pts[j][0]>=q){var A=pts[j-1],Z=pts[j];if(q<=A[0])return A[1];return mix(A[1],Z[1],(q-A[0])/(Z[0]-A[0]))}return'#0e1b24'}
 [[0,at(0)]].concat(pts.filter(function(p){return p[0]>0&&p[0]<1}),[[1,at(1)]]).forEach(function(p){stops+='<stop offset="'+p[0].toFixed(4)+'" stop-color="'+p[1]+'"/>'});
 var line='',les='',bars='',lab='',day='';
 P.forEach(function(p,j){var X=x(j),Y=y(p.t);if(!j)line='M'+X.toFixed(1)+' '+Y.toFixed(1);else{var q=x(j-1),z=y(P[j-1].t),sl=function(v){return v<=0||v>=n-1?0:(y(P[v+1].t)-y(P[v-1].t))/2},g=(X-q)/3;line+='C'+(q+g).toFixed(1)+' '+(z+sl(j-1)/3).toFixed(1)+' '+(X-g).toFixed(1)+' '+(Y-sl(j)/3).toFixed(1)+' '+X.toFixed(1)+' '+Y.toFixed(1)}
  if(p.p>=20){var hh=p.p/100*34;bars+='<rect x="'+(X-(w-52)/(n-1)*.3).toFixed(1)+'" y="'+(H-32-hh).toFixed(1)+'" width="'+((w-52)/(n-1)*.6).toFixed(1)+'" height="'+hh.toFixed(1)+'" rx="2" fill="#a9d8ee" opacity=".75"/>'}
  if(j%step===0&&(j<n-1||n<25)||j===n-1&&(n-1)%step===0){lab+='<text x="'+X+'" y="'+(H-11)+'">'+(SEL<0&&!j?T.now:p.time.slice(11))+'</text><text class="wp-tt" x="'+X+'" y="'+(Y-13).toFixed(1)+'">'+deg(p.t)+'</text><g transform="translate('+(X-12)+' 16)">'+svg(p.c,p.day,24)+'</g>'}
  if(p.time.slice(11)==='00:00'&&j>0&&j<n-1)day+='<path d="M'+X+' 52V'+(H-32)+'" stroke="#fff" stroke-opacity=".3" stroke-dasharray="2 5"/>'});
 var ds={};P.forEach(function(p){ds[p.time.slice(0,10)]=1});Object.keys(ds).forEach(function(d){if(!school(d))return;var a=(Date.parse(d+'T'+('0'+D.b[0]).slice(-5)+'Z')-t0)/(t1-t0),b=(Date.parse(d+'T'+('0'+D.b[1]).slice(-5)+'Z')-t0)/(t1-t0);a=Math.max(0,a);b=Math.min(1,b);if(b-a<.04)return;var X1=26+a*(w-52),X2=26+b*(w-52);
  les+='<path d="M'+X1+' '+(H-32)+'H'+X2+'" stroke="#f2b230" stroke-width="4"/>'+(X2-X1>76?'<text class="wp-ls" x="'+(X1+X2)/2+'" y="'+(P.some(function(p,j){return p.p>=20&&x(j)>X1-20&&x(j)<X2+20})?H-76:H-41)+'">'+T.les+'</text>':'')});
 G={P:P,x:x,y:y,w:w,H:H,n:n};if(CUR>=n)CUR=0;
 box.innerHTML='<div class="wp-rd"><b id="wp-rt"></b><span id="wp-rs"></span></div><svg class="wp-svg" id="wp-svg" viewBox="0 0 '+w+' '+H+'" height="'+H+'" role="slider" tabindex="0" aria-label="'+(SEL<0?T.n24:dname(W.daily.time[SEL]))+'" aria-valuemin="0" aria-valuemax="'+(n-1)+'"><defs><linearGradient id="wp-g" x1="26" x2="'+(w-26)+'" gradientUnits="userSpaceOnUse">'+stops+'</linearGradient></defs><rect width="'+w+'" height="'+H+'" fill="url(#wp-g)"/>'+day+bars+'<path d="M26 '+(H-32)+'H'+(w-26)+'" stroke="#fff" stroke-opacity=".28"/>'+les+'<path d="'+line+'" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><g id="wp-cur"><path id="wp-cl" stroke="#f2b230" stroke-width="1.500"/><circle id="wp-cc" r="7" fill="#f2b230" stroke="#0e1b24" stroke-width="2.500"/></g><g class="wp-lab">'+lab+'</g></svg>';
 var s=$('wp-svg'),go=function(ev){var b=s.getBoundingClientRect();pick(Math.round(((ev.clientX-b.left)/b.width*w-26)/((w-52)/(n-1))))};
 s.addEventListener('pointerdown',go);s.addEventListener('pointermove',function(ev){if(ev.pointerType==='mouse'||ev.buttons)go(ev)});
 s.addEventListener('keydown',function(ev){var k={ArrowRight:CUR+1,ArrowLeft:CUR-1,Home:0,End:n-1}[ev.key];if(k===undefined)return;ev.preventDefault();pick(k)});pick(CUR)}
function pick(j){j=Math.max(0,Math.min(G.n-1,j));CUR=j;var p=G.P[j],X=G.x(j),Y=G.y(p.t),d=p.time.slice(0,10);
 $('wp-cc').setAttribute('cx',X);$('wp-cc').setAttribute('cy',Y);$('wp-cl').setAttribute('d','M'+X+' '+Y+'V'+(G.H-32));
 var a=dname(d)+', '+p.time.slice(11)+'  '+deg(p.t),b=[D.w[kind(p.c)],f(T.feels,{t:deg(p.a)}).replace(/^./,function(z){return z.toLowerCase()}),T.wind.toLowerCase()+' '+Math.round(p.w)+' '+T.ms];if(p.p>=10)b.push(T.pp.toLowerCase()+' '+p.p+'%');
 $('wp-rt').textContent=a;$('wp-rs').textContent=b.join(', ');var s=$('wp-svg');s.setAttribute('aria-valuenow',j);s.setAttribute('aria-valuetext',a+', '+b.join(', '))}
/* ---- way to school and home ---- */
function road(){var N=now(),s=min(D.b[0]),z=min(D.b[1]),L=[];for(var n=0;n<7&&L.length<2;n++){var d=add(N.d,n);if(!school(d))continue;if(n||N.m<s)L.push([T.go,d,s-30]);if(L.length<2&&(n||N.m<z+20))L.push([T.back,d,z])}
 var el=$('wp-road'),h='<h2>'+T.road+'</h2>',hol=D.o.filter(function(x){return N.d>=x[0]&&N.d<=x[1]})[0];
 if(!L.length){h='<h2>'+T.out+'</h2><p class="wp-none">'+(hol?hol[2]+'. ':'')+T.nosch+'</p>';for(n=0;n<2&&L.length<2;n++)[600,840,1140].forEach(function(z,j){if(L.length<2&&(n||N.m<z))L.push([T.pt[j],add(N.d,n),z])})}
 L.forEach(function(r){var k=idx(r[1],Math.round(r[2]/60));if(k<0)return;var x=hour(k),q=tip(x);h+='<div class="wp-r"><div class="wp-ri">'+svg(x.c,x.day,52)+'</div><div><h3>'+r[0]+'</h3><p class="wp-rw">'+dname(r[1])+', '+Math.floor(r[2]/60)+':'+pad(r[2]%60)+'</p></div><p class="wp-rt"><b>'+deg(x.t)+'</b><span>'+f(T.feels,{t:deg(x.a)})+'</span></p><ul>'+q.map(function(y){return'<li>'+y+'</li>'}).join('')+'</ul></div>'});
 el.innerHTML=h;el.hidden=false}
/* ---- 7 days ---- */
function week(){var N=now().d,Y=W.daily,o=[],lo=99,hi=-99;Y.time.forEach(function(d,j){if(d<N||o.length>=7)return;o.push(j);lo=Math.min(lo,Y.temperature_2m_min[j]);hi=Math.max(hi,Y.temperature_2m_max[j])});var r=Math.max(1,hi-lo);
 $('wp-week').innerHTML='<h2>'+T.week+'</h2><p class="wp-hp">'+T.weekp+'</p><div class="wp-ds">'+o.map(function(j){var a=Y.temperature_2m_min[j],b=Y.temperature_2m_max[j],p=Y.precipitation_probability_max[j]||0,d=Y.time[j];
  return'<button type="button" data-j="'+j+'" aria-pressed="'+(SEL===j)+'"><span class="wp-dn"><b>'+dname(d)+'</b><small>'+(+d.slice(8))+'.'+d.slice(5,7)+'</small></span>'+svg(Y.weather_code[j],1,34)+'<span class="wp-pp">'+(p>=20?p+'%':'')+'</span><span class="wp-lo">'+deg(a)+'</span><span class="wp-bar"><i style="left:'+((a-lo)/r*100).toFixed(1)+'%;right:'+((hi-b)/r*100).toFixed(1)+'%"></i></span><b class="wp-hi">'+deg(b)+'</b></button>'}).join('')+'</div>';
 $('wp-week').hidden=false;[].forEach.call($('wp-week').querySelectorAll('button'),function(b){b.onclick=function(){var j=+b.dataset.j;SEL=SEL===j?-1:j;CUR=SEL<0?0:12;chart();[].forEach.call(b.parentNode.children,function(x){x.setAttribute('aria-pressed',+x.dataset.j===SEL)});var t=$('wp-ch').getBoundingClientRect().top;if(t<90||t>innerHeight-200)$('wp-ch').scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}})}
/* ---- numbers of now ---- */
function more(){var c=W.current,j=Math.max(0,W.daily.time.indexOf(now().d)),a=W.daily.sunrise[j],b=W.daily.sunset[j],l=min(b)-min(a),u=W.daily.uv_index_max[j]||0,dg=c.wind_direction_10m;
 function row(n,v,s,x){return'<div><dt>'+n+'</dt><dd>'+(x||'')+'<b>'+v+'</b>'+(s?'<span>'+s+'</span>':'')+'</dd></div>'}
 $('wp-more').innerHTML='<h2>'+T.more+'</h2><dl>'+row(T.wind,(Math.round(c.wind_speed_10m*10)/10+'').replace('.',document.documentElement.lang==='en'?'.':',')+' '+T.ms,T.dir[Math.round(dg/45)%8]+', '+f(T.gust,{v:Math.round(c.wind_gusts_10m)+' '+T.ms}),'<svg class="wp-ar" viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" style="transform:rotate('+(dg+180)+'deg)"><path d="M12 2l6 18-6-4-6 4z" fill="#f2b230"/></svg>')
  +row(T.hum,c.relative_humidity_2m+'%')+row(T.prs,Math.round(c.surface_pressure*.750062)+' '+T.mm)+row(T.rise,a.slice(11))+row(T.set,b.slice(11),f(T.light,{h:Math.floor(l/60),m:l%60}))+row(T.uv,Math.round(u),T.uvl[u<3?0:u<6?1:u<8?2:3])+'</dl>';$('wp-more').hidden=false}
/* ---- air ---- */
function air(){var el=$('wp-air'),h='<h2>'+T.air+'</h2>';if(!AIR||!AIR.current||AIR.current.european_aqi==null)h+='<p class="wp-none">'+T.noair+'</p>';else{var c=AIR.current,q=c.european_aqi,l=q<=20?0:q<=40?1:q<=60?2:q<=80?3:q<=100?4:5,top=0,when='',N=now(),k0=AIR.hourly.time.indexOf(N.d+'T'+pad(N.h)+':00');
 for(var k=Math.max(0,k0);k<Math.min(AIR.hourly.time.length,k0+24);k++)if((AIR.hourly.dust[k]||0)>top){top=AIR.hourly.dust[k];when=AIR.hourly.time[k]}
 h+='<p class="wp-al"><b>'+T.airl[l]+'</b><span>'+T.airp[[0,0,1,2,3,3][l]]+'</span></p><div class="wp-sc" aria-hidden="true">'+[0,1,2,3,4,5].map(function(z){return'<i'+(z===l?' class="on"':'')+'></i>'}).join('')+'</div><dl><div><dt>'+T.pm+'</dt><dd><b>'+Math.round(c.pm2_5)+'</b><span>'+T.ug+'</span></dd></div><div><dt>'+T.pm10+'</dt><dd><b>'+Math.round(c.pm10)+'</b><span>'+T.ug+'</span></dd></div><div><dt>'+T.dust+'</dt><dd><span>'+(top>=150?f(T.dust1,{t:dname(when.slice(0,10)).toLowerCase()+' '+when.slice(11)}):T.dust0)+'</span></dd></div></dl>'}
 el.innerHTML=h;el.hidden=false}
function draw(){$('wp-msg').hidden=true;$('wp').setAttribute('aria-busy','false');drawNow();chart();road();week();more();air();var d=new Date(AT+18e6);$('wp-upd').textContent=f(T.upd,{t:pad(d.getUTCHours())+':'+pad(d.getUTCMinutes())})}
function js(u){return fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()})}
var busy=false;
function load(force){if(busy)return;if(!force)try{var c=JSON.parse(sessionStorage.getItem(K)||'null');if(c&&Date.now()-c.at<M){if(AT!==c.at){W=c.w;AIR=c.a;AT=c.at;draw()}return}}catch(e){}
 busy=true;$('wp-again').disabled=true;Promise.all([js(U),js(V).catch(function(){return null})]).then(function(r){if(!r[0].current||!r[0].hourly)throw 0;W=r[0];AIR=r[1];AT=Date.now();
  try{sessionStorage.setItem(K,JSON.stringify({at:AT,w:W,a:AIR}));var q=W.current;sessionStorage.setItem('kq-wx',JSON.stringify({at:AT,w:{t:q.temperature_2m,code:q.weather_code,day:q.is_day,hi:W.daily.temperature_2m_max[0],lo:W.daily.temperature_2m_min[0]}}))}catch(e){}draw()})
 .catch(function(){$('wp-msg').textContent=T.err;$('wp-msg').hidden=false}).then(function(){busy=false;$('wp-again').disabled=false})}
$('wp-again').onclick=function(){load(true)};
function back(){if(!document.hidden)load()}document.addEventListener('visibilitychange',back);addEventListener('pageshow',function(e){if(e.persisted)back()});setInterval(back,3e5);
var rz,lw=innerWidth;addEventListener('resize',function(){if(innerWidth===lw)return;lw=innerWidth;clearTimeout(rz);rz=setTimeout(function(){if(W)chart()},120)});load()})()"""

CSS = """<style>
.wp{--wl:light-dark(#e2e0d8,#22373f);--wa:light-dark(#8a5a00,#f2b230)}
.wp h2{margin:0 0 6px;font-size:clamp(22px,2.4vw,27px)}.wp h3,.wp p,.wp dl,.wp dd,.wp ul{margin:0}
.wp-sky{background:#0e1b24;color:#fff;border-radius:26px;overflow:hidden;min-height:430px}
.wp-wait{padding:34px;font-size:17px;color:#dfe9ec}.wp-wait[hidden]{display:none}
.wp-n{display:flex;align-items:center;gap:26px;padding:34px 38px 12px}.wp-ni svg{display:block}
.wp-big{display:block;font:800 clamp(76px,12vw,136px)/.9 "Inter Tight",Inter,sans-serif;letter-spacing:-.045em;font-variant-numeric:tabular-nums}
.wp-say b{display:block;font:700 clamp(21px,2.6vw,30px)/1.15 "Inter Tight",Inter,sans-serif;letter-spacing:-.01em}.wp-say span{display:block;margin-top:5px;font-size:17px;color:#c5d5da}
.wp-rd{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 16px;padding:14px 38px 16px;min-height:28px}.wp-rd b{font-size:17px;color:#f2b230;white-space:pre;font-variant-numeric:tabular-nums}.wp-rd span{font-size:15px;color:#dfe9ec}
.wp-svg{display:block;width:100%;touch-action:pan-y;cursor:crosshair;user-select:none;-webkit-user-select:none}.wp-svg:focus{outline:none}.wp-svg:focus-visible{outline:3px solid #f2b230;outline-offset:-5px;border-radius:0 0 26px 26px}
.wp-lab text,.wp-ls{fill:#fff;font:600 13px Inter,sans-serif;text-anchor:middle;font-variant-numeric:tabular-nums}.wp-lab .wp-tt{font:700 16px "Inter Tight",Inter,sans-serif;paint-order:stroke;stroke:rgba(14,27,36,.45);stroke-width:3px}
.wp-lab g{color:#fff}.wp-lab{pointer-events:none}.wp-ls{fill:#ffd98a;font-size:12.500px}
.wp-two{display:grid;grid-template-columns:1fr 1fr;gap:28px 64px;margin-top:44px;align-items:start}
.wp-r{display:grid;grid-template-columns:52px 1fr auto;gap:4px 18px;padding:20px 0;border-bottom:1px solid var(--wl)}.wp-r:last-child{border-bottom:0}
.wp-ri svg{display:block}.wp-r h3{font-size:19px}.wp-rw{color:var(--soft);font-size:15px}
.wp-rt{text-align:right}.wp-rt b{display:block;font:800 32px/1 "Inter Tight",Inter,sans-serif;letter-spacing:-.02em}.wp-rt span{font-size:13.500px;color:var(--soft)}
.wp-r ul{grid-column:2/4;list-style:none;padding:0;margin-top:8px}.wp-r li{margin:0 0 3px;font-size:16.500px}.wp-r li:first-child{font-weight:700}
.wp-r li+li{color:var(--wa);font-weight:600}
.wp-none,.wp-hp{color:var(--soft)}.wp-hp{font-size:14.500px;margin-bottom:8px!important}
.wp-ds button{display:grid;grid-template-columns:minmax(104px,1.1fr) 34px 38px 42px minmax(60px,2fr) 42px;align-items:center;gap:10px;width:100%;min-height:54px;padding:6px 10px;margin:0 -10px;box-sizing:content-box;max-width:100%;border:0;border-radius:0;border-top:1px solid var(--wl);background:none;color:var(--ink);font:inherit;text-align:left;cursor:pointer}
.wp-ds button:first-child{border-top-color:transparent}.wp-ds button:hover{background:light-dark(#fff,#10232a)}.wp-ds button[aria-pressed=true]{background:light-dark(#f8e9c0,#33301f);border-radius:10px;border-top-color:transparent}
.wp-ds button:focus-visible{outline:3px solid #f2b230;outline-offset:-2px}
.wp-dn b{display:block;font-size:16px;line-height:1.2}.wp-dn small{color:var(--soft);font-size:13px}.wp-pp{font-size:13px;font-weight:600;color:light-dark(#1f6377,#8fd0e4)}
.wp-lo,.wp-hi{text-align:right;font-variant-numeric:tabular-nums}.wp-lo{color:var(--soft)}
.wp-bar{position:relative;height:8px;border-radius:4px;background:var(--wl)}.wp-bar i{position:absolute;top:0;bottom:0;min-width:8px;border-radius:4px;background:#f2b230}
.wp-low{padding-top:36px;border-top:1px solid var(--wl)}
.wp dl>div{display:flex;justify-content:space-between;align-items:baseline;gap:20px;padding:12px 0;border-top:1px solid var(--wl)}.wp dl>div:first-child{border-top:0}
.wp dt{color:var(--soft);flex:none;max-width:50%}.wp dd{text-align:right}.wp dd b{font:700 19px "Inter Tight",Inter,sans-serif;font-variant-numeric:tabular-nums}.wp dd span{display:block;font-size:14px;color:var(--soft)}
#wp-air dd span{display:inline;margin-left:5px}.wp-ar{vertical-align:-6px;margin-right:8px}
.wp-al b{display:block;font:800 30px/1.1 "Inter Tight",Inter,sans-serif;letter-spacing:-.02em;margin:16px 0 4px}.wp-al span{color:var(--soft)}
.wp-sc{display:grid;grid-template-columns:repeat(6,1fr);gap:4px;margin:16px 0 8px}.wp-sc i{height:8px;border-radius:4px;background:var(--wl)}.wp-sc i.on{background:#f2b230;height:14px;margin-top:-3px}
.wp-src{margin-top:36px;padding-top:20px;border-top:1px solid var(--wl);font-size:14.500px;color:var(--soft)}.wp-src p+p{margin-top:10px;max-width:78ch}.wp-src a{color:var(--ink)}
.wp-src button{min-height:40px;margin-left:8px;padding:6px 16px;border:1.500px solid var(--ink);border-radius:10px;background:none;color:var(--ink);font:600 14.500px Inter,sans-serif;cursor:pointer}.wp-src button:disabled{opacity:.5}.wp-src button:focus-visible{outline:3px solid #f2b230;outline-offset:2px}
@media(max-width:900px){.wp-two{grid-template-columns:1fr;gap:40px;margin-top:36px}}
@media(max-width:560px){.wp-sky{border-radius:20px;min-height:470px}.wp-n{flex-wrap:wrap;gap:8px 16px;padding:24px 20px 6px}.wp-ni svg{width:64px;height:64px}.wp-say{flex-basis:100%}.wp-big{font-size:92px}.wp-rd{padding:12px 20px 14px;min-height:66px;align-content:flex-start}
.wp-lab .wp-tt{font-size:15px}.wp-r{grid-template-columns:44px 1fr auto;gap:4px 14px}.wp-ri svg{width:44px;height:44px}.wp-ds button{grid-template-columns:minmax(98px,1fr) 28px 30px 37px minmax(30px,1.2fr) 37px;gap:6px}.wp-dn b{font-size:15px}.wp-ds svg{width:28px;height:28px}}
@media print{.wp-src button,.wp-hp{display:none}}
</style>"""
