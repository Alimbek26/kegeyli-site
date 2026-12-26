# Tiny weather label on the school photo of the home page: "❄️ Kegeyli −5°". Prefix `hwx-`, styles at the end of style.css.
# Same source, address, weather groups and saved copy (sessionStorage 'kq-wx', used for 15 minutes here) as the portal strip (portal/dash-welcome.js:
# change both). Only the school's place is asked for. No answer = the label stays hidden. The link is the credit Open-Meteo asks for.
import json

L = lambda a, b, c, d: (a, b, c, d)
PLACE = L("Kegeyli", "Kegeyli", "Kegeyli", "Кегейли")
TIP = L("Hawa rayı", "Weather", "Ob-havo", "Погода")
WX = {   # group: picture by day, picture at night, words
 "clear": ("☀️", "🌙", L("Ashıq", "Clear", "Ochiq", "Ясно")),
 "partly": ("⛅", "🌙", L("Az bultlı", "Partly cloudy", "Qisman bulutli", "Переменная облачность")),
 "cloudy": ("☁️", "☁️", L("Bultlı", "Cloudy", "Bulutli", "Облачно")),
 "fog": ("🌫️", "🌫️", L("Duman", "Fog", "Tuman", "Туман")),
 "rain": ("🌧️", "🌧️", L("Jawın", "Rain", "Yomg‘ir", "Дождь")),
 "snow": ("❄️", "❄️", L("Qar", "Snow", "Qor", "Снег")),
 "storm": ("⛈️", "⛈️", L("Gúldirmama", "Thunderstorm", "Momaqaldiroq", "Гроза")),
}
JS = r"""(function(){var a=document.getElementById('hwx');if(!a||!window.fetch)return;var X=JSON.parse(a.dataset.x),K='kq-wx',M=9e5,at=0;
function kind(c){return c===0?'clear':c<=2?'partly':c===3?'cloudy':c<=48?'fog':(c>=71&&c<=77)||c===85||c===86?'snow':c>=95?'storm':'rain'}
function draw(w,t){if(!w||typeof w.t!=='number'||typeof w.code!=='number')return;var g=X[kind(w.code)],n=Math.round(w.t)||0,s=(n<0?'\u2212':n>0?'+':'')+Math.abs(n)+'°';
a.querySelector('i').textContent=g[w.day?0:1];a.querySelector('b').textContent=s;a.title=a.dataset.t+': '+g[2]+' · Open-Meteo';a.setAttribute('aria-label',a.dataset.t+', '+a.dataset.p+': '+s+', '+g[2]+' (Open-Meteo)');a.hidden=false;at=t}
function get(){try{var c=JSON.parse(sessionStorage.getItem(K)||'null');if(c&&Date.now()-c.at<M)return draw(c.w,c.at)}catch(e){}
if(at&&Date.now()-at>36e5)a.hidden=true;fetch('https://api.open-meteo.com/v1/forecast?latitude=42.78&longitude=59.61&current=temperature_2m,weather_code,is_day&daily=temperature_2m_max,temperature_2m_min&timezone=Asia%2FTashkent&forecast_days=1',{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).then(function(j){if(!j||!j.current)return;var d=j.daily||{},w={t:j.current.temperature_2m,code:j.current.weather_code,day:j.current.is_day,hi:(d.temperature_2m_max||[])[0],lo:(d.temperature_2m_min||[])[0]};
try{sessionStorage.setItem(K,JSON.stringify({at:Date.now(),w:w}))}catch(e){}draw(w,Date.now())}).catch(function(){})}
if(document.readyState==='complete')get();else addEventListener('load',get);function back(){if(!document.hidden&&document.readyState==='complete')get()}setInterval(back,3e5);document.addEventListener('visibilitychange',back);addEventListener('pageshow',function(e){if(e.persisted)back()})})()"""


def html(i):
    from html import escape
    x = {k: [d, n, w[i]] for k, (d, n, w) in WX.items()}
    return (f'<a class="hwx" id="hwx" href="https://open-meteo.com/" target="_blank" rel="noopener" hidden data-t="{TIP[i]}" data-p="{PLACE[i]}" '
            f'data-x="{escape(json.dumps(x, ensure_ascii=False, separators=(",", ":")))}"><i aria-hidden="true"></i><span>{PLACE[i]}</span><b></b></a>'
            f'<script>{JS}</script>')
