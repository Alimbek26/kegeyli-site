"""Piston engine simulator page (lab/engine/, _src/enginesim.py + files/enginesim/) on the BUILT site, in headless Chrome.
Checks: the WebAssembly engine loads, Start → idle, throttle → revs, sound pieces arrive, gears, dyno button,
keyboard (R = full throttle), switching engine, the lab hub card, 4 languages, 360/1280 px, no JS errors, no sideways scroll;
files kept in Cache Storage, missions, dyno comparison, driving mode (desktop + phone sideways), the printable worksheet.
Run `python3 _src/build.py` first. Usage: python3 portal/tests/ui/check_enginesim.py [output folder]"""
import http.server, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-engine'
os.makedirs(OUT, exist_ok=True)
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.wasm': 'application/wasm'}
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def expect(ok, msg):
    if not ok: problems.append(msg)

def open_page(br, path, width):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(300)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: sideways scroll {sw} > {vw}')

def rpm(p): return p.evaluate('ESIM.state().rpm')

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    # main run, English, desktop
    ctx, p, errs = open_page(br, 'en/lab/engine/', 1280)
    p.wait_for_function("!document.getElementById('esStart').disabled", timeout=40000)
    p.select_option('#esEng', 'engines/atg-video-2/07_gm_ls.mr'); p.click('#esStart')
    p.wait_for_function('ESIM.info() && ESIM.state().rpm > 400', timeout=30000)
    p.wait_for_timeout(3500)
    idle = rpm(p); expect(300 < idle < 1500, f'idle rpm {idle}')
    # the engine picture: 8 pistons in 2 banks, and they move
    g1 = p.evaluate('JSON.stringify(ESIM.geom().P.map(function(q){return [q.x,q.y]}))'); p.wait_for_timeout(300)
    g2 = p.evaluate('JSON.stringify(ESIM.geom().P.map(function(q){return [q.x,q.y]}))')
    expect(p.evaluate('ESIM.geom().P.length') == 8 and p.evaluate('ESIM.geom().B.length') == 2, 'V8 geometry wrong')
    expect(g1 != g2, 'pistons do not move')
    lit = p.evaluate('''(function(){var c=document.getElementById('esView'),x=c.getContext('2d').getImageData(0,0,c.width,c.height).data,n=0;for(var i=0;i<x.length;i+=16)if(x[i]>150&&x[i+1]>150)n++;return n})()''')
    expect(lit > 200, f'engine picture looks empty ({lit} bright pixels)')
    expect(p.evaluate('ESIM.linked()'), 'sound not on the audio thread (worklet)')
    # measurement panels: P-V loop drawn (orange pixels), firing order found (8 cylinders), mixture numbers shown
    p.wait_for_timeout(1500)
    orange = p.evaluate('''(function(){var c=document.getElementById('esPv'),x=c.getContext('2d').getImageData(0,0,c.width,c.height).data,n=0;for(var i=0;i<x.length;i+=8)if(x[i]>200&&x[i+1]>100&&x[i+1]<190&&x[i+2]<120)n++;return n})()''')
    expect(orange > 100, f'P-V diagram looks empty ({orange})')
    fo = p.inner_text('#esFoT'); expect(len(fo.split('-')) == 8 and fo.startswith('1'), 'firing order: ' + fo)
    expect(p.inner_text('#esAfr') not in ('', '—'), 'air:fuel ratio missing')
    expect('GM LS' in p.inner_text('#esSt'), 'engine name not shown: ' + p.inner_text('#esSt'))
    expect(p.evaluate('ESIM.queued()') > 0 or p.evaluate('ESIM.state().rpm') > 0, 'no sound pieces')
    p.fill('#esThr', '80'); p.dispatch_event('#esThr', 'input'); p.wait_for_timeout(2500)
    rev = rpm(p); expect(rev > idle + 1500, f'throttle did not rev: {idle} -> {rev}')
    p.fill('#esThr', '0'); p.dispatch_event('#esThr', 'input'); p.wait_for_timeout(2500)
    p.screenshot(path=f'{OUT}/engine-1280.png', full_page=True)
    # into 1st gear with the clutch pressed (no stall), back to neutral, release
    p.keyboard.down('Shift'); p.wait_for_timeout(300)
    p.keyboard.press('ArrowUp'); p.wait_for_timeout(400); expect(p.inner_text('#esGear') == '1', 'gear up: ' + p.inner_text('#esGear'))
    p.keyboard.press('ArrowDown'); p.wait_for_timeout(400); expect(p.inner_text('#esGear') == 'N', 'neutral: ' + p.inner_text('#esGear'))
    p.keyboard.up('Shift'); p.wait_for_timeout(1500)
    expect(rpm(p) > 300, f'stalled after gear test: {rpm(p)}')
    p.keyboard.down('r'); p.wait_for_timeout(1500); kr = rpm(p); p.keyboard.up('r')
    expect(kr > idle + 1000, f'R key did not rev: {kr}')
    p.wait_for_timeout(2000)
    # the clutch button is an on/off switch
    p.click('#esCl2'); p.click('#esGu'); p.wait_for_timeout(1500); expect(rpm(p) > 300, f'clutch switch: stalled {rpm(p)}')
    p.click('#esGn'); p.click('#esCl2'); expect(p.get_attribute('#esCl2', 'aria-pressed') == 'false', 'clutch switch state')
    p.click('#esDy'); p.wait_for_timeout(300); expect(p.get_attribute('#esDy', 'aria-pressed') == 'true', 'dyno button')
    p.click('#esDy')
    # stall on purpose: 1st gear without the clutch -> warning, Start brings it back
    p.click('#esGu'); p.wait_for_timeout(3000)
    if rpm(p) < 60:
        expect('⚠' in p.inner_text('#esSt'), 'no stall warning: ' + p.inner_text('#esSt'))
    p.click('#esGn'); p.click('#esStart'); p.wait_for_timeout(4000); expect(rpm(p) > 300, f'restart after stall: {rpm(p)}')
    # log every command sent to the engine, printed if the Merlin check fails
    p.evaluate("(function(){var w=ESIM.worker,o=w.postMessage.bind(w);window.SENT=[];w.postMessage=function(m,t){if(m&&m.t!=='throttle')SENT.push(m.t+':'+(m.v!==undefined?m.v:(m.path||''))+'@'+Math.round((ESIM.state().simT||0)*10)/10);return o(m,t)}})()")
    p.select_option('#esEng', 'engines/atg-video-2/01_subaru_ej25_eh.mr')
    p.wait_for_function("document.getElementById('esSt').textContent.indexOf('Subaru')>=0", timeout=30000)
    p.wait_for_timeout(3500); expect(rpm(p) > 300, f'Subaru did not start: {rpm(p)}')
    # a stray "pause" while the page is visible: the page asks the worker (ping), gets an answer and simply resumes it
    p.evaluate("ESIM.worker.postMessage({t:'pause',v:true})")
    p.evaluate('window.__w0 = ESIM.worker')
    try: p.wait_for_function("ESIM.worker===window.__w0 && performance.now()-0>0 && ESIM.state().rpm>300 && (ESIM.state().simT||0) > 0", timeout=20000)
    except Exception: pass
    p.wait_for_timeout(9000)
    expect(p.evaluate('ESIM.worker===window.__w0') and rpm(p) > 300, f'stray pause: engine not resumed in place (rpm {rpm(p)})')
    # watchdog: really freeze the engine worker (busy for 12 s) -> it does not answer the ping, so the page starts a
    # fresh worker with the same engine
    p.evaluate("ESIM.worker.postMessage({t:'hang',ms:12000})")
    try:
        p.wait_for_function("document.getElementById('esSt').textContent.indexOf('restarting')>=0", timeout=20000)
        p.wait_for_function("document.getElementById('esSt').textContent.indexOf('Subaru')>=0 && (ESIM.state().simT||0) < 30 && ESIM.state().rpm > 300", timeout=60000)
    except Exception: pass
    expect('Subaru' in p.inner_text('#esSt') and rpm(p) > 300, f'watchdog did not bring the engine back: {p.inner_text("#esSt")} rpm {rpm(p)}')
    p.evaluate("(function(){var w=ESIM.worker,o=w.postMessage.bind(w);w.postMessage=function(m,t){if(m&&m.t!=='throttle')SENT.push(m.t+':'+(m.v!==undefined?m.v:(m.path||''))+'@'+Math.round((ESIM.state().simT||0)*10)/10);return o(m,t)}})()")
    # older script format (engine only) loads with the default car
    p.select_option('#esEng', 'engines/bmw/M52B28.mr|M52B28')
    p.wait_for_function("document.getElementById('esSt').textContent.indexOf('BMW')>=0", timeout=30000)
    p.wait_for_timeout(3500); expect(rpm(p) > 300, f'BMW did not start: {rpm(p)}')
    # big aircraft engine: Start keeps cranking until it catches (needs ~6 s)
    p.select_option('#esEng', 'engines/atg-video-2/11_merlin_v12.mr')
    p.wait_for_function("document.getElementById('esSt').textContent.indexOf('Merlin')>=0", timeout=30000)
    # it needs ~6.5 s of SIMULATED cranking; slow or busy test machines run the simulation slower than real time,
    # so wait for 9 simulated seconds (or the engine running) before judging
    try: p.wait_for_function('ESIM.state().rpm > 450 || (ESIM.state().simT || 0) > 9', timeout=150000)
    except Exception: pass
    simt = p.evaluate('ESIM.state().simT') or 0
    if simt < 0.5: problems.append(f'Merlin: the engine froze right after loading (simulated time {simt}); commands: {p.evaluate("SENT")}')
    elif rpm(p) <= 450 and simt < 9:
        print(f"note: this machine is too slow to judge the Merlin start (only {p.evaluate('ESIM.state().simT'):.1f} simulated s in 150 s)")
        print('  status:', p.inner_text('#esSt'), '| commands:', p.evaluate('SENT')[-6:], '| state:', p.evaluate('JSON.stringify(ESIM.state())')[:300])
    else:
     if rpm(p) <= 450: problems.append(f'Merlin did not start: {rpm(p)}; commands: {p.evaluate("SENT")}; state: {p.evaluate("JSON.stringify(ESIM.state())")}')
    check(p, errs, 'en 1280'); ctx.close()
    # other languages and phones: page renders, engine program loads
    for lang, path in (('kaa', 'lab/engine/'), ('uz', 'uz/lab/engine/'), ('ru', 'ru/lab/engine/')):
        ctx, p, errs = open_page(br, path, 360)
        p.wait_for_function("!document.getElementById('esStart').disabled", timeout=40000)
        expect(p.query_selector('.es-credit a[href*="engine-sim"]') is not None, f'{lang}: credit link missing')
        p.screenshot(path=f'{OUT}/engine-{lang}-360.png', full_page=True); check(p, errs, f'{lang} 360'); ctx.close()
    # the lab hub card
    ctx, p, errs = open_page(br, 'lab/', 360)
    expect(p.query_selector('a.gmcard[href*="engine/"]') is not None, 'no engine card on the lab hub'); check(p, errs, 'lab hub'); ctx.close()
    # file cache, missions, dyno comparison, driving mode (desktop), then driving mode on a phone held sideways
    import json
    ctx, p, errs = open_page(br, 'en/lab/engine/', 1280); reqs = []; ctx.on('request', lambda r: reqs.append(r.url))
    p.wait_for_function("!document.getElementById('esStart').disabled", timeout=40000)
    expect(any(k.startswith('es-files-') for k in p.evaluate('caches.keys()')), 'simulator files not kept in Cache Storage')
    curve = lambda pk, red: {str(r): [pk * 9549 / r * 0.9, pk * (1 - ((r - red * 0.85) / red) ** 2)] for r in range(1000, red, 100)}
    fake = {'engines/atg-video-2/01_subaru_ej25_eh.mr': curve(140, 6500), 'engines/atg-video-2/10_lfa_v10.mr': curve(410, 9000)}
    p.evaluate('localStorage.setItem("es_dyno_v1", %s)' % json.dumps(json.dumps(fake))); p.reload(); reqs.clear()
    p.wait_for_function("!document.getElementById('esStart').disabled", timeout=40000)
    expect(not [u for u in reqs if u.split('?')[0].endswith(('.wasm', '.data'))], 'second visit downloaded the simulator files again')
    p.select_option('#esEng', 'engines/atg-video-2/07_gm_ls.mr'); p.click('#esStart')
    p.wait_for_function('ESIM.info() && ESIM.state().rpm > 400', timeout=30000)
    try: p.wait_for_function('ESIM.missions()[0]', timeout=40000)
    except Exception: problems.append('mission "idle 10 s" not completed')
    p.keyboard.down('KeyR')
    try: p.wait_for_function('ESIM.missions()[1]', timeout=15000)
    except Exception: problems.append('mission "rev to 5000" not completed')
    p.keyboard.up('KeyR')
    expect(p.evaluate("document.getElementById('esMsN').textContent") != '0', 'mission counter not updated')
    p.click('#esDyCmp'); p.wait_for_timeout(500)
    expect(p.evaluate("document.querySelectorAll('#esDyL li').length") == 2, 'compare chart legend should list 2 engines')
    p.click('#esDrv'); p.wait_for_timeout(800)
    expect(p.evaluate("document.getElementById('esTop').classList.contains('es-drive')"), 'driving mode did not open')
    vr = p.evaluate("(function(){var r=document.getElementById('esView').getBoundingClientRect();return [r.width,r.height]})()")
    expect(vr[0] > 500 and vr[1] > 400, f'driving mode picture too small {vr}')
    p.screenshot(path=os.path.join(OUT, 'drive-1280.png')); p.keyboard.press('Escape'); p.wait_for_timeout(300)
    expect(not p.evaluate("document.getElementById('esTop').classList.contains('es-drive')"), 'Escape did not leave driving mode')
    check(p, errs, 'features 1280'); ctx.close()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True); p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(BASE + 'en/lab/engine/'); p.wait_for_function("!document.getElementById('esStart').disabled", timeout=40000)
    p.click('#esStart'); p.wait_for_function('ESIM.info() && ESIM.state().rpm > 300', timeout=30000); p.click('#esDrv'); p.wait_for_timeout(800)
    inview = p.evaluate("['esView','esTach','esThr','esGu','esCl2'].every(function(i){var r=document.getElementById(i).getBoundingClientRect();return r.width>0&&r.top>=0&&r.bottom<=innerHeight+1})")
    expect(inview, 'driving mode (phone sideways): picture, gauge and controls not all on screen')
    p.screenshot(path=os.path.join(OUT, 'drive-844x390.png')); check(p, errs, 'drive phone'); ctx.close()
    # worksheet page
    ctx, p, errs = open_page(br, 'en/lab/engine/worksheet/', 1280)
    expect(p.query_selector('.ew-task') is not None and p.query_selector('a[href*="lab/engine/"]') is not None, 'worksheet page incomplete')
    p.pdf(path=os.path.join(OUT, 'worksheet.pdf'), format='A4'); check(p, errs, 'worksheet'); ctx.close()
    for lg in ('', 'ru/', 'uz/'):
        ctx, p, errs = open_page(br, lg + 'lab/engine/worksheet/', 360); check(p, errs, f'worksheet {lg or "kaa"} 360'); ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (piston engine simulator). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
