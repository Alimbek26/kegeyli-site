"""Voice recorder (voice.html, sql/216) with a pretend microphone and invented people.
Usage: python3 portal/tests/ui/check_voice.py [output folder] [speech.wav]    the WAV stands in for a voice (silence, speech, silence); without it a made-up tone is used"""
import http.server, json, math, os, random, struct, sys, threading, wave
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-voice'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
def ok(c, what): print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
MIC = os.path.join(OUT, 'mic.wav')
def sound(src=None, lead=6.5, tail=1, loud=.3):   # Chromium plays this file in a circle as the microphone
    R = 48000; body = [loud * math.sin(i / 30) * (.6 + .4 * math.sin(i / 4000)) for i in range(R * 5)]
    if src:
        with wave.open(src) as w: assert w.getframerate() == R and w.getnchannels() == 1; body = [x / 32768 for x in struct.unpack(f'<{w.getnframes()}h', w.readframes(w.getnframes()))]
    rnd = random.Random(1); q = lambda s: [rnd.uniform(-.0012, .0012) for _ in range(int(s * R))]; a = q(lead) + body + q(tail)
    with wave.open(MIC, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(struct.pack(f'<{len(a)}h', *[int(max(-1, min(1, x)) * 32767) for x in a]))
sound(sys.argv[2] if len(sys.argv) > 2 else None)
RPC = r"""(function(){const D=window.__VO={sent:[],c:window.__CLIPS||[],signed:window.__SIGNED?{name:'Reader Example',age:30,sex:'m',place:'kegeyli',use:'free',at:'2027-01-01T10:00:00Z'}:null,n:100,v:0,h:[{id:71,text:'zz',words:'Jaqsı kún keldi.',file:'h1',sec:2},{id:72,text:'zy',words:'Qar jawdı.',file:'h2',sec:2}]};
const out=(x)=>({ok:true,agreed:!!D.signed,signed:D.signed,name:'Reader Example',n:D.c.length,sec:D.c.reduce((s,c)=>s+c.sec,0),today:D.c.filter(c=>c.now).reduce((s,c)=>s+c.sec,0),points:D.c.reduce((s,c)=>s+((c.warn||[]).length?0:2),0)+(D.v||0),hear:D.h[0]||null,hear_n:D.h.length,helpers:D.signed?[{name:'Reader Example',n:D.c.length,points:4},{name:'Second <b>Helper</b>',n:2,points:3}]:[],clips:JSON.parse(JSON.stringify(D.c)),...x});
window.__RPCFN={vo_access:()=>window.__CAN!==false,vo_desk:({p_action:a,p_req:q})=>{D.sent.push([a,q]);if(window.__CAN===false)return{ok:false,error:'rights'};
if(a==='agree')D.signed={...q,at:new Date().toISOString()};if(a==='save'){D.c.unshift({id:++D.n,text:q.text,words:q.words,file:q.file,sec:q.sec,warn:q.sound.warn,at:q.at,now:1});return out({id:D.n})}
if(a==='check'){D.h=D.h.filter(x=>x.id!==q.id);D.v++;return out()}if(a==='delete'){const c=D.c.find(x=>x.id===q.id);D.c=D.c.filter(x=>x!==c);return{ok:true,file:c.file}}return out()}}})();"""
def page(br, width=1280, height=860, scheme='light', lang='en', signed=True, can=True, clips=(), role='admin', dpr=2, mic=True):
    ctx = br.new_context(viewport={'width': width, 'height': height}, color_scheme=scheme, service_workers='block', device_scale_factor=dpr, has_touch=width < 700, is_mobile=width < 700, permissions=['microphone'] if mic else []); st = dict(calls=[], put=[], down=False); errs = []
    def fn(r):
        b = r.request.post_data_json if r.request.method == 'POST' else None; h = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*'}
        if b is None: return r.fulfill(status=200, headers=h)
        if st['down']: return r.abort()
        st['calls'].append(b); a = b['action']
        if a == 'sign-upload': return r.fulfill(json=dict(id=f'f{len(st["calls"])}', upload_url=SITE + 'put', headers={'Content-Type': 'audio/wav'}), headers=h)
        r.fulfill(json=dict(id=b.get('id'), url=SITE + 'got.wav'), headers=h)
    def put(r): st['put'].append(r.request.post_data_buffer); r.fulfill(status=200, body='')
    ctx.route('**/functions/v1/**', fn); ctx.route('**/put', put); ctx.route('**/got.wav', lambda r: r.fulfill(body=open(MIC, 'rb').read(), content_type='audio/wav')); ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SIGNED={json.dumps(signed)};window.__CAN={json.dumps(can)};window.__CLIPS={json.dumps(list(clips))};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});Object.defineProperty(window,'KQSNOW',{{value:null}})"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.set_default_timeout(20000); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/voice.html'); p.wait_for_timeout(700); return ctx, p, st, errs
def until_(p, s):
    try: p.wait_for_function(f"S==='{s}'")
    except Exception: p.screenshot(path=f'{OUT}/stuck.png'); print('stuck:', p.evaluate("({S,NOTE,mic:!!mic,first:ear&&ear.first,n:ear&&ear.frames.length,noise:ear&&ear.noise,roomNoise})")); raise
S = lambda p: p.evaluate('S'); until = lambda p, s: until_(p, s); wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
ARGS = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-audio-capture={MIC}', '--autoplay-policy=no-user-gesture-required']
with sync_playwright() as pw:
    launch = lambda extra=ARGS: pw.chromium.launch(args=extra, **({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    br = launch()
    # ---- the form
    c, p, st, errs = page(br, 390, 844, signed=False); ok(p.locator('#fm').count() == 1 and p.locator('#stage').count() == 0, 'the form comes first'); ok(p.input_value('#fN') == 'Reader Example', 'the name is filled in'); ok(not wide(p), 'form: no sideways scroll'); p.click('#fGo'); ok(p.is_visible('#fE'), 'an unfinished form is not sent')
    p.click('.vo-sex label:nth-child(1)'); p.select_option('#fP', 'kegeyli'); p.click('input[value=free]'); p.check('#fOk'); p.check('#fS'); p.fill('#fA', '16'); p.click('#fGo'); ok('over 18' in p.inner_text('#fE') and not [x for x in p.evaluate('__VO.sent') if x[0] == 'agree'], 'under 18 is refused'); p.fill('#fA', '30'); p.evaluate("document.querySelector('#fE').hidden=true;document.activeElement.blur();scrollTo(0,0)"); p.screenshot(path=f'{OUT}/1-form-phone.png', full_page=True)
    p.click('#fGo'); p.wait_for_selector('#stage'); a = [x[1] for x in p.evaluate('__VO.sent') if x[0] == 'agree']; ok(a == [dict(name='Reader Example', age=30, sex='m', place='kegeyli', use='free', show=True, terms=1)], 'the form is sent once'); ok(not errs, 'no errors: ' + str(errs)); c.close(); br.close()
    # ---- a phone: room, read, save
    old = [dict(id=i, text='x' * 10, words=w, file='o', sec=s, warn=n, at='2027-01-01T10:0%d:00Z' % i) for i, w, s, n in ((3, 'Bul jılı dizimde ásirese kinofilmler kóp.', 3.4, []), (2, 'Ol heshqashan monokl taqpaǵan.', 2.6, ['low']))]
    for w, h, dark, tag in ((390, 844, 'light', 'phone'), (1280, 860, 'dark', 'mac')):
        br = launch(); c, p, st, errs = page(br, w, h, scheme=dark, clips=old); ok(S(p) == 'check', tag + ': the room check is first'); ok(p.locator('#nav a[href="voice.html"]').count() > 0, tag + ': the administrator has it in the menu'); p.screenshot(path=f'{OUT}/2-{tag}-room.png'); p.click('#main'); p.wait_for_timeout(2500); p.screenshot(path=f'{OUT}/3-{tag}-silent.png'); until(p, 'ready'); ok(p.evaluate('roomNoise') < -55, f'{tag}: a quiet room, {p.evaluate("roomNoise"):.0f} dB')
        kr = p.inner_text('.vo-text p'); ok(any('а' <= x <= 'я' for x in kr.lower()), 'Cyrillic letters: ' + kr); p.screenshot(path=f'{OUT}/4-{tag}-read.png'); m = p.locator('#main').bounding_box(); ok(m['y'] + m['height'] < h - (66 if w < 700 else 0), f'{tag}: the big button is on the first screen'); ok(not wide(p), tag + ': no sideways scroll')
        p.click('[data-l=la]'); ok(p.inner_text('.vo-text p') == p.evaluate('CUR[1]'), 'Latin letters'); p.click('[data-l=kr]'); first = p.evaluate('CUR')
        p.keyboard.press('Space') if w > 700 else p.click('#main'); until(p, 'rec'); p.wait_for_function('live.length>90&&live[live.length-1]>.05'); p.wait_for_timeout(900); p.screenshot(path=f'{OUT}/5-{tag}-speaking.png'); until(p, 'review'); t = p.evaluate('({sec:take.sec,rate:take.rate,sound:take.sound,n:take.wav.byteLength,end:ear.frames.length*.05-(ear.last+1)*.05})'); ok(1.2 <= t['end'] <= 1.5, f"{tag}: it stopped by itself {t['end']:.2f} s after the voice; {t}"); p.wait_for_timeout(200); p.screenshot(path=f'{OUT}/6-{tag}-review.png')
        p.wait_for_timeout(500)
        if w < 700: p.click('[data-play=take]'); p.wait_for_timeout(400); ok(p.evaluate("playing==='take'&&player.currentTime>0"), 'listen back'); p.evaluate("take.warn=[];draw()"); p.click('#main')
        elif S(p) == 'review': p.evaluate("take.warn=[];draw()"); p.keyboard.press('Space')
        p.wait_for_function('Q.length===0&&!SENDING'); sv = [x[1] for x in p.evaluate('__VO.sent') if x[0] == 'save']; ok(len(sv) == 1 and sv[0]['text'] == first[0] and sv[0]['words'] == first[1] and sv[0]['rate'] in (44100, 48000), tag + ': saved with exactly the sentence on the screen'); up = [x for x in st['calls'] if x['action'] == 'sign-upload']; ok(len(up) == 1 and up[0]['purpose'] == 'voice' and up[0]['visibility'] == 'private' and up[0]['mime'] == 'audio/wav' and up[0]['size'] == len(st['put'][0]), 'private WAV'); ok(st['put'][0][:4] == b'RIFF' and first[1].encode() in st['put'][0], 'the sentence is inside the file')
        open(f'{OUT}/saved-{tag}.wav', 'wb').write(st['put'][0]); json.dump(first, open(f'{OUT}/saved-{tag}.json', 'w'), ensure_ascii=False); ok(p.evaluate('CUR[0]') != first[0] and S(p) == 'ready', 'the next sentence comes by itself'); ok(p.locator('#list li').count() == 3, 'in the list')
        if w > 700: p.evaluate('scrollTo(0,9999)'); p.wait_for_timeout(200); p.screenshot(path=f'{OUT}/7-{tag}-list.png')
        # ---- checking somebody else's recording
        ok(p.is_disabled('#hYes'), 'no answer before listening'); p.click('[data-play=hear]'); p.wait_for_timeout(200); p.evaluate('player.onended()'); ok(not p.is_disabled('#hYes'), 'heard to the end'); p.click('#hYes'); p.wait_for_function('D.hear_n===1'); ok(p.evaluate('__VO.v') == 1 and 'Qar' in p.inner_text('#hear'), 'answered, the next one comes'); ok(p.locator('#help li').count() == 2 and p.locator('#help li b b').count() == 0, 'the list of helpers'); p.evaluate('scrollTo(0,0)')
        # ---- the internet breaks, the page is closed, it comes back
        st['down'] = True; p.evaluate("go('ready')"); p.click('#main'); until(p, 'review'); p.wait_for_timeout(600); p.evaluate("take.warn=[];draw()"); p.click('#main'); p.wait_for_function('Q.length===1&&!SENDING'); ok('wait' in p.inner_text('#wait'), 'without internet it waits: ' + p.inner_text('#wait').replace('\n', ' ')); p.evaluate('scrollTo(0,0)'); p.screenshot(path=f'{OUT}/8-{tag}-offline.png'); n = len(st['put']); p.reload(); p.wait_for_function("typeof Q!=='undefined'&&Q.length===1"); st['down'] = False; p.evaluate('send()'); p.wait_for_function('Q.length===0&&!SENDING'); ok(len(st['put']) == n + 1, 'still there after the page was closed, then sent')
        p.click('[data-del] >> nth=0'); p.click('dialog.ask [value="1"]'); p.wait_for_timeout(300); ok(any(x['action'] == 'delete' for x in st['calls']), 'deleted with its file'); ok(not errs, tag + ': no errors ' + str(errs)); c.close(); br.close()
    # ---- skip, silence, no permission, not on the list
    sound(loud=0); br = launch(); c, p, st, errs = page(br, 390, 844, lang='kaa'); p.click('#main'); until(p, 'ready'); a = p.evaluate('CUR[0]'); p.click('#bSkip'); ok(p.evaluate('CUR[0]') != a, 'skip'); p.click('#main'); p.wait_for_function("S==='ready'&&NOTE", timeout=15000); ok('esitilmedi' in p.inner_text('#msg'), 'nobody spoke: said so, nothing kept'); p.screenshot(path=f'{OUT}/9-phone-silent.png'); p.evaluate('micGone()'); ok('toqtap' in p.inner_text('#msg'), 'a phone call stops the microphone: said so'); ok(not errs, 'no errors ' + str(errs)); c.close()
    for l in ('kaa', 'uz', 'ru'): c, p, st, errs = page(br, 360, 740, lang=l); ok(not wide(p) and not p.evaluate("/vo_|undefined|\\{n\\}/.test(document.querySelector('main').innerText)"), l + ': words and width'); c.close()
    c, p, st, errs = page(br, can=False); ok(p.locator('#stage').count() == 0 and p.locator('#nav a[href="voice.html"]').count() == 0, 'not on the list: no page, no menu line'); c.close(); c, p, st, errs = page(br, role='student'); ok('dashboard' in p.url, 'a pupil is sent away'); c.close(); br.close()
    br = launch(['--use-fake-device-for-media-stream', '--deny-permission-prompts']); c, p, st, errs = page(br, mic=False); p.evaluate("void(navigator.mediaDevices.getUserMedia=()=>Promise.reject(new DOMException('no','NotAllowedError')))"); p.click('#main'); p.wait_for_function('NOTE'); ok('not allowed' in p.inner_text('#msg'), 'microphone refused: what to do: ' + p.inner_text('#msg')); c.close(); br.close()
print('\n' + (f'{len(problems)} PROBLEMS: ' + '; '.join(problems) if problems else 'ALL PASS')); sys.exit(bool(problems))
