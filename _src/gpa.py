# GPA calculator (abroad/gpa/, prefix gp-): Uzbek 5-point grades -> estimated US 4.0 GPA.
# All work happens in the browser; grades are kept in localStorage ("kqm_gpa_v1"), nothing is sent anywhere.
import json
def L(a, b, c, d): return (a, b, c, d)
SUB = "abroad/gpa/"
NAME = L("GPA kalkulyatorı", "GPA calculator", "GPA kalkulyator", "Калькулятор GPA")
TAB = L("GPA", "GPA", "GPA", "GPA")
DESC = L("5 ballıq mektep bahaların AQSh 4.0 GPA shkalasına ótkeriń: 9–11-klass, hár jıl hám ulıwma, inglis tilindegi juwmaq hám bahalaw shkalası.",
         "Turn Uzbek 5-point school grades into an estimated US 4.0 GPA: grades 9–11, each year and overall, with an English summary and the grading scale.",
         "5 ballik maktab baholarini AQSH 4.0 GPA shkalasiga o‘tkazing: 9–11-sinf, har yil va umumiy, inglizcha xulosa va baholash shkalasi bilan.",
         "Переведите школьные оценки по 5-балльной шкале в американский GPA 4.0: 9–11 классы, по годам и в целом, с итогом на английском и шкалой.")
SUBJ = [  # key, hours a week (typical), academic?, labels
 ("nat", 2, 1, L("Ana tili", "Native language", "Ona tili", "Родной язык")),
 ("lit", 2, 1, L("Ádebiyat", "Literature", "Adabiyot", "Литература")),
 ("uzb", 2, 1, L("Ózbek tili", "Uzbek language", "O‘zbek tili", "Узбекский язык")),
 ("rus", 2, 1, L("Rus tili", "Russian", "Rus tili", "Русский язык")),
 ("eng", 4, 1, L("Inglis tili", "English", "Ingliz tili", "Английский язык")),
 ("alg", 4, 1, L("Algebra", "Algebra", "Algebra", "Алгебра")),
 ("geo", 2, 1, L("Geometriya", "Geometry", "Geometriya", "Геометрия")),
 ("phy", 3, 1, L("Fizika", "Physics", "Fizika", "Физика")),
 ("che", 2, 1, L("Ximiya", "Chemistry", "Kimyo", "Химия")),
 ("bio", 2, 1, L("Biologiya", "Biology", "Biologiya", "Биология")),
 ("inf", 2, 1, L("Informatika", "Computer science", "Informatika", "Информатика")),
 ("his", 3, 1, L("Tariyx", "History", "Tarix", "История")),
 ("gge", 2, 1, L("Geografiya", "Geography", "Geografiya", "География")),
 ("law", 1, 1, L("Huqıq", "Law", "Huquq", "Право")),
 ("pe", 2, 0, L("Dene tárbiyası", "Physical education", "Jismoniy tarbiya", "Физкультура")),
 ("def", 2, 0, L("Shaqırıqqa shekem tayarlıq", "Pre-conscription training", "Chaqiruvga qadar tayyorgarlik", "Допризывная подготовка")),
]
UI = {
 "lead": L("Hár bir pánniń jıllıq bahasın (5, 4, 3 yamasa 2) basıń — GPA birden esaplanadı. 9, 10 hám 11-klass bólek, ulıwma nátiyje de kórinedi.",
           "Tap each subject’s yearly grade (5, 4, 3 or 2) and the GPA updates at once. Grades 9, 10 and 11 are separate, and you also see the overall result.",
           "Har bir fanning yillik bahosini (5, 4, 3 yoki 2) bosing — GPA darhol hisoblanadi. 9, 10 va 11-sinf alohida, umumiy natija ham ko‘rinadi.",
           "Нажмите годовую оценку (5, 4, 3 или 2) по каждому предмету — GPA сразу пересчитается. 9, 10 и 11 классы отдельно, виден и общий итог."),
 "stu": L("Oqıwshınıń atı", "Student name", "O‘quvchi ismi", "Имя ученика"), "cls": L("Klass", "Class", "Sinf", "Класс"),
 "pStu": L("mısalı, Aziza Karimova", "e.g. Aziza Karimova", "masalan, Aziza Karimova", "напр., Азиза Каримова"), "pCls": L("mısalı, 11-A", "e.g. 11-A", "masalan, 11-A", "напр., 11-А"),
 "tab": L("{g}-klass", "Grade {g}", "{g}-sinf", "{g} класс"),
 "subj": L("Pán", "Subject", "Fan", "Предмет"), "hrs": L("Saat/hápte", "Hours/week", "Soat/hafta", "Часов/нед."), "core": L("Akademiyalıq", "Academic", "Akademik", "Академ."),
 "add": L("+ Pán qosıw", "+ Add subject", "+ Fan qo‘shish", "+ Добавить предмет"), "sample": L("Úlgi menen toltırıw", "Fill with sample", "Namuna bilan to‘ldirish", "Заполнить примером"),
 "clear": L("Bahalardı tazalaw", "Clear grades", "Baholarni tozalash", "Очистить оценки"), "reset": L("Basınan baslaw", "Start over", "Boshidan boshlash", "Начать заново"),
 "sure": L("Anıq pa? Jáne basıń", "Sure? Tap again", "Aniqmi? Yana bosing", "Точно? Нажмите ещё"),
 "yourGpa": L("Shamalı GPA", "Estimated GPA", "Taxminiy GPA", "Примерный GPA"), "of": L("4.0 den", "out of 4.0", "4.0 dan", "из 4.0"),
 "avg5": L("5 ballıq ortasha", "5-point average", "5 ballik o‘rtacha", "Средний балл"), "letter": L("Hárip", "Letter", "Harf", "Буква"),
 "subjects": L("Bahalanǵan pán", "Graded subjects", "Baholangan fan", "Предметов"), "byYear": L("Jıllar boyınsha", "By year", "Yillar bo‘yicha", "По годам"), "tot": L("Ulıwma", "Overall", "Umumiy", "Итого"),
 "wBy": L("Háptelik saat boyınsha salmaqlaw", "Weight by weekly hours", "Haftalik soat bo‘yicha vaznlash", "Учитывать часы в неделю"),
 "acOnly": L("Tek akademiyalıq pánler", "Academic subjects only", "Faqat akademik fanlar", "Только академические предметы"),
 "copy": L("Juwmaqtı kóshiriw", "Copy summary", "Xulosani nusxalash", "Копировать итог"), "copied": L("Kóshirildi", "Copied", "Nusxalandi", "Скопировано"),
 "print": L("Basıp shıǵarıw", "Print", "Chop etish", "Печать"), "showSum": L("Juwmaq tekstı (inglis tilinde)", "Summary text (English)", "Xulosa matni (ingliz tilida)", "Текст итога (на английском)"),
 "empty": L("Baslaw ushın pánniń qasındaǵı bahanı basıń.", "Tap a grade next to a subject to begin.", "Boshlash uchun fan yonidagi bahoni bosing.", "Нажмите оценку рядом с предметом."),
 "qT": L("Ortasha balldan tez esaplaw", "Quick convert an average", "O‘rtacha balldan tez hisoblash", "Быстрый перевод среднего балла"),
 "qL": L("Jıllıq ortasha ballıńızdı bilseńiz, kirgiziń.", "Already know your yearly average? Enter it to see the GPA.", "Yillik o‘rtacha ballingizni bilsangiz, kiriting.", "Знаете годовой средний балл? Введите его."),
 "qAvg": L("5 ballıq ortasha", "5-point average", "5 ballik o‘rtacha", "Средний балл (из 5)"),
 "scT": L("Bahalaw shkalası", "Grading scale used", "Baholash shkalasi", "Шкала перевода"),
 "scL": L("Bul kesteni qabıllaw komissiyalarına jiberiń — mektep bahalarınıń AQSh shkalasına qalay sáykes keletuǵının túsindiredi.",
          "Send this table to admissions offices: it explains how the school’s grades match the US scale.",
          "Bu jadvalni qabul komissiyalariga yuboring — maktab baholari AQSH shkalasiga qanday mos kelishini tushuntiradi.",
          "Отправьте эту таблицу в приёмные комиссии — она объясняет, как оценки школы соответствуют шкале США."),
 "cols": L(["Mektep bahası", "Mánisi", "AQSh háripi", "GPA ball"], ["School grade", "Meaning", "US letter", "GPA points"], ["Maktab bahosi", "Ma’nosi", "AQSH harfi", "GPA ball"], ["Оценка", "Значение", "Буква США", "Баллы GPA"]),
 "mean": L(["Ayrıqsha", "Jaqsı", "Qanaatlandırarlı", "Qanaatlandırarsız"], ["Excellent", "Good", "Satisfactory", "Fail"], ["A’lo", "Yaxshi", "Qoniqarli", "Qoniqarsiz"], ["Отлично", "Хорошо", "Удовлетворительно", "Неудовлетворительно"]),
 "nT": L("Bilip qoyıń", "Good to know", "Bilib qo‘ying", "Важно знать"),
 "notes": L(["Bul shamalı nátiyje. Hár bir universitet yamasa bahalaw xızmeti (mısalı, WES) GPA-dı rásmiy tabel tiykarında ózi qayta esaplaydı.",
             "Universitetler ádette 9–11-klass bahalarına qaraydı. Sheyreklik emes, jıllıq bahalardı kirgiziń.",
             "Saat boyınsha salmaqlawda 4 saatlıq pán 2 saatlıqtan eki ese kóp esaplanadı. Ápiwayı ortasha ushın óshiriń.",
             "Dene tárbiyası hám shaqırıqqa shekem tayarlıq ádette akademiyalıq esaplanbaydı; qosıw ushın «Akademiyalıq»tı belgileń.",
             "Maǵlıwmatlar tek usı brauzerde saqlanadı, hesh qayaqqa jiberilmeydi."],
            ["This is an estimate. Each university or credential service (such as WES) recalculates the GPA itself from the official transcript.",
             "Universities usually look at grades 9–11. Enter yearly (final) grades, not quarter grades.",
             "Weighting by hours counts a 4-hour subject twice as much as a 2-hour one. Turn it off for a simple average.",
             "Physical education and pre-conscription training are not counted as academic by default; tick Academic to include a subject.",
             "Your data stays only in this browser. Nothing is sent anywhere."],
            ["Bu taxminiy natija. Har bir universitet yoki baholash xizmati (masalan, WES) GPA ni rasmiy tabel asosida o‘zi qayta hisoblaydi.",
             "Universitetlar odatda 9–11-sinf baholariga qaraydi. Choraklik emas, yillik baholarni kiriting.",
             "Soat bo‘yicha vaznlashda 4 soatlik fan 2 soatlikdan ikki baravar ko‘p hisoblanadi. Oddiy o‘rtacha uchun o‘chiring.",
             "Jismoniy tarbiya va chaqiruvga qadar tayyorgarlik odatda akademik hisoblanmaydi; kiritish uchun «Akademik»ni belgilang.",
             "Ma’lumotlar faqat shu brauzerda saqlanadi, hech qayerga yuborilmaydi."],
            ["Это примерный результат. Каждый университет или служба оценки (например, WES) пересчитывает GPA сам по официальному табелю.",
             "Университеты обычно смотрят оценки 9–11 классов. Вводите годовые оценки, а не четвертные.",
             "При учёте часов предмет на 4 часа весит вдвое больше, чем на 2. Отключите для простого среднего.",
             "Физкультура и допризывная подготовка по умолчанию не считаются академическими; отметьте «Академ.», чтобы учесть предмет.",
             "Данные хранятся только в этом браузере и никуда не отправляются."]),
 "sampleNote": L("Úlgi bahalar — ózińizdikine almastırıń.", "Sample grades — replace them with your own.", "Namuna baholar — o‘zingiznikiga almashtiring.", "Оценки-примеры — замените своими."),
 "hoursNote": L("Saatlar shamalı; sabaq kestesine sáykes ózgertiń.", "Hours are typical values; edit them to match your timetable.", "Soatlar taxminiy; dars jadvalingizga moslab o‘zgartiring.", "Часы примерные; измените их по своему расписанию."),
 "remove": L("Óshiriw", "Remove", "O‘chirish", "Удалить"), "newSub": L("Jańa pán", "New subject", "Yangi fan", "Новый предмет"),
}

def body(i, tabs_html):
    ui = {k: v[i] for k, v in UI.items()}
    data = {"ui": ui, "subs": [[k, h, c, n[i]] for k, h, c, n in SUBJ]}
    js = GPA_JS.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    return (f'{tabs_html}<p class="lead2">{ui["lead"]}</p>'
            f'<section id="gp" class="gp"><div class="gp-who"><label>{ui["stu"]}<input id="gpstu" autocomplete="off" maxlength="60" placeholder="{ui["pStu"]}"></label>'
            f'<label class="gp-c">{ui["cls"]}<input id="gpcls" autocomplete="off" maxlength="12" placeholder="{ui["pCls"]}"></label></div>'
            f'<div class="gp-main"><div class="gp-ed"><div class="gp-tabs" role="tablist" id="gptabs"></div>'
            f'<div class="gp-head"><span>{ui["subj"]}</span><span>{ui["hrs"]} · {ui["core"]}</span><span>5 · 4 · 3 · 2</span><span></span></div><div id="gprows"></div>'
            f'<div class="gp-tools"><button type="button" class="btn s" id="gpadd">{ui["add"]}</button><button type="button" class="btn s" id="gpsample">{ui["sample"]}</button>'
            f'<button type="button" class="btn s" id="gpclear">{ui["clear"]}</button><button type="button" class="btn s" id="gpreset">{ui["reset"]}</button></div>'
            f'<p class="gp-flag" id="gpsmp" hidden>{ui["sampleNote"]}</p><p class="note">{ui["hoursNote"]}</p></div>'
            f'<aside class="gp-res" aria-live="polite"><h3>{ui["yourGpa"]}</h3><div class="gp-dial"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="gp-tr" cx="60" cy="60" r="52"/><circle class="gp-ar" id="gparc" cx="60" cy="60" r="52" stroke-dasharray="326.7" stroke-dashoffset="326.7"/></svg>'
            f'<div class="gp-v"><b id="gpgpa">—</b><span>{ui["of"]}</span></div></div><p class="gp-emp" id="gpemp">{ui["empty"]}</p>'
            f'<div class="gp-kp"><div><b id="gpltr">—</b><span>{ui["letter"]}</span></div><div><b id="gpavg">—</b><span>{ui["avg5"]}</span></div><div><b id="gpcnt">0</b><span>{ui["subjects"]}</span></div></div>'
            f'<h3>{ui["byYear"]}</h3><div id="gpyears"></div>'
            f'<label class="gp-sw"><input type="checkbox" id="gpw">{ui["wBy"]}</label><label class="gp-sw"><input type="checkbox" id="gpac">{ui["acOnly"]}</label>'
            f'<div class="gp-acts"><button type="button" class="gp-b" id="gpcopy">{ui["copy"]}</button><button type="button" class="gp-b gh" id="gpprint">{ui["print"]}</button></div>'
            f'<details id="gpsumbox"><summary>{ui["showSum"]}</summary><pre id="gpsum"></pre></details></aside></div>'
            f'<div class="card gp-quick"><h2>{ui["qT"]}</h2><p class="note">{ui["qL"]}</p><div class="gp-qg"><label for="gpqn">{ui["qAvg"]}</label>'
            f'<div class="gp-qrow"><input type="range" id="gpqr" min="2" max="5" step="0.01" value="4.5" aria-label="{ui["qAvg"]}"><input type="number" id="gpqn" min="2" max="5" step="0.01" value="4.50" inputmode="decimal"></div>'
            f'<div class="gp-qout"><b id="gpqg">3.50</b><span id="gpql">A−</span></div></div></div>'
            f'<h2>{ui["scT"]}</h2><p>{ui["scL"]}</p><div class="scroll"><table class="gp-scale"><thead><tr>{"".join(f"<th>{c}</th>" for c in ui["cols"])}</tr></thead><tbody>'
            + "".join(f'<tr><td><span class="gp-pill g{g}"></span>{g}</td><td>{ui["mean"][j]}</td><td>{"ABCF"[j]}</td><td>{p}</td></tr>' for j, (g, p) in enumerate(((5, "4.0"), (4, "3.0"), (3, "2.0"), (2, "0.0"))))
            + f'</tbody></table></div><h2>{ui["nT"]}</h2><ul class="gp-notes">{"".join(f"<li>{n}</li>" for n in ui["notes"])}</ul></section>'
            f'<div class="gp-mini" id="gpmini"><span>GPA</span><b id="gpminiv">—</b></div><script>{js}</script>')

GPA_JS = r"""(function(){var D=__DATA__,U=D.ui,PTS={5:4,4:3,3:2,2:0},YRS=[9,10,11],KEY='kqm_gpa_v1',C=326.7,uid=0;
var SMP={9:[5,5,4,5,5,5,4,4,5,5,5,4,5,5,5,5],10:[5,4,5,4,5,5,5,4,5,4,5,5,4,5,5,5],11:[5,5,5,5,5,5,4,5,5,5,5,4,5,5,5,5]};
var $=function(i){return document.getElementById(i)};
var esc=function(v){return String(v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
function mk(k,h,c){return {id:'s'+Date.now().toString(36)+(uid++),k:k,h:h,c:!!c,g:null}}
function fresh(){var y={};YRS.forEach(function(g){y[g]=D.subs.map(function(s){return mk(s[0],s[1],s[2])})});return {name:'',cls:'',w:true,ac:true,act:10,smp:false,y:y}}
var S=null;try{S=JSON.parse(localStorage.getItem(KEY))}catch(e){}
if(!S||!S.y||!S.y[9])S=fresh();
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
var NAMES={};D.subs.forEach(function(s){NAMES[s[0]]=s[3]});
function nm(s){return s.t!=null?s.t:(NAMES[s.k]||'')}
function letter(g){return g==null?'—':g>=3.85?'A':g>=3.5?'A−':g>=3.15?'B+':g>=2.85?'B':g>=2.5?'B−':g>=2.15?'C+':g>=1.85?'C':g>=1.5?'C−':g>=1.15?'D+':g>=.85?'D':'F'}
function calc(list){var s=0,s5=0,W=0,n=0;list.forEach(function(x){if(x.g==null)return;if(S.ac&&!x.c)return;var w=S.w?Math.max(0,+x.h||0):1;if(!w)return;s+=PTS[x.g]*w;s5+=x.g*w;W+=w;n++});return W?{gpa:s/W,avg:s5/W,n:n}:{gpa:null,avg:null,n:0}}
function all(){return [].concat(S.y[9],S.y[10],S.y[11])}
function f2(v){return v==null?'—':v.toFixed(2)}
function tabs(){$('gptabs').innerHTML=YRS.map(function(g){var n=S.y[g].filter(function(x){return x.g!=null}).length;return '<button type="button" role="tab" data-g="'+g+'" aria-selected="'+(S.act==g)+'">'+esc(U.tab.replace('{g}',g))+'<small>'+n+'/'+S.y[g].length+'</small></button>'}).join('')}
function rows(){$('gprows').innerHTML=S.y[S.act].map(function(x){return '<div class="gp-row'+(x.c?'':' off')+'" data-id="'+esc(x.id)+'"><input class="gp-nm" value="'+esc(nm(x))+'" placeholder="'+esc(U.newSub)+'" aria-label="'+esc(U.subj)+'" maxlength="40">'
+'<div class="gp-meta"><label class="gp-hl"><input class="gp-hr" type="number" min="0" max="12" inputmode="numeric" value="'+esc(x.h)+'" aria-label="'+esc(U.hrs)+'"><span>'+esc(U.hrs)+'</span></label>'
+'<label class="gp-ck"><input type="checkbox" class="gp-cc"'+(x.c?' checked':'')+'>'+esc(U.core)+'</label></div>'
+'<div class="gp-seg" role="group" aria-label="'+esc(nm(x))+'">'+[5,4,3,2].map(function(g){return '<button type="button" class="g'+g+(x.g===g?' on':'')+'" data-v="'+g+'" aria-pressed="'+(x.g===g)+'">'+g+'</button>'}).join('')+'</div>'
+'<button type="button" class="gp-rm" aria-label="'+esc(U.remove)+'" title="'+esc(U.remove)+'">×</button></div>'}).join('')}
function summary(o){var d=new Date(),ds=d.getDate()+'.'+String(d.getMonth()+1).padStart(2,'0')+'.'+d.getFullYear();
var t='GPA ESTIMATE - Kegeyli District Specialized School (kegeyliqm.uz)\n';if(S.name)t+='Student: '+S.name+'\n';if(S.cls)t+='Class: '+S.cls+'\n';t+='Date: '+ds+'\n\n';
YRS.forEach(function(g){var c=calc(S.y[g]);if(c.n)t+='Grade '+g+': GPA '+f2(c.gpa)+' (5-point avg '+f2(c.avg)+', '+c.n+' subjects)\n'});
t+='\nOverall GPA: '+f2(o.gpa)+' / 4.0 ('+letter(o.gpa)+')\n5-point average: '+f2(o.avg)+' / 5\n\nScale: 5 = A (4.0), 4 = B (3.0), 3 = C (2.0), 2 = F (0.0).\n'
+(S.w?'Weighted by weekly hours':'Simple average')+(S.ac?', academic subjects only':', all subjects')+'.\nUnofficial estimate; the official transcript is issued by the school.';return t}
function result(){var o=calc(all());$('gpgpa').textContent=f2(o.gpa);$('gpltr').textContent=letter(o.gpa);$('gpavg').textContent=f2(o.avg);$('gpcnt').textContent=o.n;
$('gparc').style.strokeDashoffset=o.gpa==null?C:C*(1-o.gpa/4);$('gpemp').hidden=o.n>0;
var yr=YRS.map(function(g){return [U.tab.replace('{g}',g),calc(S.y[g]).gpa]});yr.push([U.tot,o.gpa]);
$('gpyears').innerHTML=yr.map(function(r,i){return '<div class="gp-yr'+(i==3?' tot':'')+'"><span>'+esc(r[0])+'</span><i><u style="width:'+(r[1]==null?0:r[1]/4*100)+'%"></u></i><b>'+f2(r[1])+'</b></div>'}).join('');
$('gpw').checked=S.w;$('gpac').checked=S.ac;$('gpsmp').hidden=!S.smp;$('gpminiv').textContent=o.gpa==null?'—':f2(o.gpa)+' · '+letter(o.gpa);$('gpsum').textContent=summary(o);mini();save()}
function find(id){return S.y[S.act].filter(function(x){return x.id==id})[0]}
function draw(){tabs();rows();result()}
$('gptabs').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;S.act=+b.dataset.g;tabs();rows();save()});
$('gprows').addEventListener('click',function(e){var r=e.target.closest('.gp-row');if(!r)return;var x=find(r.dataset.id);if(!x)return;var b=e.target.closest('.gp-seg button');
if(b){var v=+b.dataset.v;x.g=x.g===v?null:v;r.querySelectorAll('.gp-seg button').forEach(function(q){var on=+q.dataset.v===x.g;q.classList.toggle('on',on);q.setAttribute('aria-pressed',on)});tabs();result();return}
if(e.target.closest('.gp-rm')){S.y[S.act]=S.y[S.act].filter(function(q){return q!==x});tabs();rows();result()}});
$('gprows').addEventListener('input',function(e){var r=e.target.closest('.gp-row');if(!r)return;var x=find(r.dataset.id);if(!x)return;var c=e.target.classList;
if(c.contains('gp-nm')){x.t=e.target.value;delete x.k;result()}else if(c.contains('gp-hr')){x.h=Math.min(12,Math.max(0,+e.target.value||0));result()}else if(c.contains('gp-cc')){x.c=e.target.checked;r.classList.toggle('off',!x.c);result()}});
$('gpadd').addEventListener('click',function(){var x=mk(null,2,1);delete x.k;x.t='';S.y[S.act].push(x);tabs();rows();var ins=document.querySelectorAll('#gprows .gp-nm');ins[ins.length-1].focus()});
$('gpsample').addEventListener('click',function(){YRS.forEach(function(g){S.y[g].forEach(function(x,i){if(SMP[g][i]!=null)x.g=SMP[g][i]})});S.smp=true;draw()});
$('gpclear').addEventListener('click',function(){YRS.forEach(function(g){S.y[g].forEach(function(x){x.g=null})});S.smp=false;draw()});
var armed=0;$('gpreset').addEventListener('click',function(e){var b=e.currentTarget;if(Date.now()-armed>3000){armed=Date.now();b.textContent=U.sure;setTimeout(function(){b.textContent=U.reset},3000);return}
S=fresh();$('gpstu').value='';$('gpcls').value='';b.textContent=U.reset;draw()});
$('gpw').addEventListener('change',function(e){S.w=e.target.checked;result()});
$('gpac').addEventListener('change',function(e){S.ac=e.target.checked;result()});
$('gpstu').value=S.name||'';$('gpcls').value=S.cls||'';
$('gpstu').addEventListener('input',function(e){S.name=e.target.value;result()});
$('gpcls').addEventListener('input',function(e){S.cls=e.target.value;result()});
$('gpcopy').addEventListener('click',function(e){var b=e.currentTarget,t=$('gpsum').textContent;function ok(){b.textContent=U.copied;setTimeout(function(){b.textContent=U.copy},1800)}
try{navigator.clipboard.writeText(t).then(ok,function(){$('gpsumbox').open=true})}catch(err){$('gpsumbox').open=true}});
$('gpprint').addEventListener('click',function(){try{window.print()}catch(e){}});
function qv(a){return a>=3?a-1:2*(a-2)}
function quick(v,src){v=Math.min(5,Math.max(2,+v||2));if(src!='r')$('gpqr').value=v;if(src!='n')$('gpqn').value=v.toFixed(2);var g=qv(v);$('gpqg').textContent=g.toFixed(2);$('gpql').textContent=letter(g)}
$('gpqr').addEventListener('input',function(e){quick(e.target.value,'r')});
$('gpqn').addEventListener('change',function(e){quick(e.target.value,'n')});
var vis=true,res=document.querySelector('.gp-res');function mini(){$('gpmini').classList.toggle('show',!vis&&calc(all()).n>0)}
if('IntersectionObserver' in window)new IntersectionObserver(function(es){es.forEach(function(x){vis=x.isIntersecting});mini()}).observe(res);
draw();quick(4.5)})();"""
