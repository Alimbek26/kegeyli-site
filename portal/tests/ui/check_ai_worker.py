"""Phone worker of the AI check (portal/ai-worker.html, ai-worker.js, sql/133) in headless Chrome with a fake model and a fake database.
No WebGPU → the help text. Setup with a wrong and a right one-time code (only a sha256 is sent, the password stays in localStorage),
start (model loads, screen kept on), jobs taken only with qb_ai_claim_web for the chosen web model, answers parsed and sent with
qb_ai_finish, pause from the portal, restart command, "not on a phone" for install commands, a forgotten password stops it.
4 languages, 360 px, no JS errors, no question text on the page. Usage: python3 portal/tests/ui/check_ai_worker.py [output folder]"""
import hashlib, http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-ai-worker'
os.makedirs(OUT, exist_ok=True)
FAKE_LLM = """export async function CreateMLCEngine(id, cfg) {
  window.__LOADED = id; cfg.initProgressCallback({ progress: 0.5 }); await new Promise(r => setTimeout(r, 50)); cfg.initProgressCallback({ progress: 1 });
  return { chat: { completions: { create: async (req) => { window.__ASKED = (window.__ASKED || []).concat([req]);
    const q = req.messages[0].content; if (q.includes('BROKEN')) throw new Error('out of memory');
    return { choices: [{ message: { content: q.includes('HARD') ? 'I am not sure.' : 'thinking...\\nANSWER: **B**' } }], usage: { completion_tokens: 120 } }; } } } };
}"""
problems = []
def expect(c, m):
    if not c: problems.append(m)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

def t_big(p, k): return '·' in p.eval_on_selector(f'#awModel option[value="{k}"]', 'o => o.textContent.split(" GB")[1] || ""')

def run(br, lang):
    db = {'calls': [], 'hash': None, 'jobs': [
        {'job_id': 1, 'question_id': 501, 'model': 'web:qwen2.5-1.5b', 'max_tokens': 3000, 'lang': 'uz', 'prompt': 'SECRET-TEXT 2+2 <b>x</b>', 'options': ['1', '4', '5', '6']},
        {'job_id': 2, 'question_id': 502, 'model': 'web:qwen2.5-1.5b', 'max_tokens': 3000, 'lang': 'uz', 'prompt': 'HARD one', 'options': ['1', '2']},
        {'job_id': 3, 'question_id': 503, 'model': 'web:qwen2.5-1.5b', 'max_tokens': 3000, 'lang': 'uz', 'prompt': 'BROKEN one', 'options': ['1', '2']}],
        'paused': False, 'commands': [], 'badpw': False}
    def rpc(route):
        name = route.request.url.rsplit('/', 1)[1]; body = json.loads(route.request.post_data or '{}'); db['calls'].append((name, body))
        if name == 'qb_ai_enrol':
            if body['p_code'] != 'GOODCODE12': return route.fulfill(status=400, content_type='application/json', body=json.dumps({'message': 'code not valid'}))
            db['hash'] = body['p_hash']; return route.fulfill(content_type='application/json', body=json.dumps('iphone'))
        if db['badpw'] or hashlib.sha256(body.get('p_token', '').encode()).hexdigest() != db['hash']:
            return route.fulfill(status=400, content_type='application/json', body=json.dumps({'message': 'bad token'}))
        if name == 'qb_ai_hello':
            cm, db['commands'] = db['commands'], []
            return route.fulfill(content_type='application/json', body=json.dumps({'name': 'iphone', 'paused': db['paused'], 'settings': {}, 'commands': cm}))
        if name == 'qb_ai_claim_web':
            if db['paused'] or not db['jobs']: return route.fulfill(content_type='application/json', body='[]')
            return route.fulfill(content_type='application/json', body=json.dumps([db['jobs'].pop(0)]))
        return route.fulfill(content_type='application/json', body='null')
    ctx = br.new_context(viewport={'width': 360, 'height': 800}, is_mobile=True, has_touch=True)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
    ctx.route(re.compile(r'https://giktgjvhfsijthmogjna\.supabase\.co/rest/v1/rpc/.*'), rpc)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@mlc-ai/.*'), lambda r: r.fulfill(body=FAKE_LLM, content_type='application/javascript', headers={'Access-Control-Allow-Origin': '*'}))
    url = f'http://127.0.0.1:{port}/portal/ai-worker.html'
    # 1. no WebGPU
    p.add_init_script(f"localStorage.setItem('aw-lang', '{lang}'); window.AW_TICK = 400;")
    p.goto(url); p.wait_for_timeout(200)
    has_gpu = p.evaluate('!!navigator.gpu')
    if not has_gpu: expect(p.locator('#awBox h2').count() == 1 and 'WebGPU' in p.inner_text('#awBox'), f'{lang}: no-WebGPU help')
    p.screenshot(path=f'{OUT}/nogpu-{lang}.png')
    p.add_init_script("if (!navigator.gpu) Object.defineProperty(navigator, 'gpu', { value: {} }); Object.defineProperty(navigator, 'wakeLock', { configurable: true, value: { request: async () => { window.__WAKE = (window.__WAKE || 0) + 1; return { release() {} }; } } });")
    p.goto(url); p.wait_for_timeout(200)
    # 2. setup
    expect(p.locator('#awJoin input[name=code]').count() == 1, f'{lang}: setup form')
    p.fill('#awJoin input[name=code]', 'wrong'); p.click('#awJoin button'); p.wait_for_timeout(200)
    expect(p.inner_text('#awErr').strip() != '' and not p.evaluate("localStorage.getItem('aw-cfg')"), f'{lang}: wrong code')
    p.fill('#awJoin input[name=code]', 'goodcode12'); p.click('#awJoin button'); p.wait_for_timeout(300)
    cfg = json.loads(p.evaluate("localStorage.getItem('aw-cfg')") or 'null')
    expect(cfg and cfg['name'] == 'iphone' and len(cfg['pw']) == 64 and hashlib.sha256(cfg['pw'].encode()).hexdigest() == db['hash'], f'{lang}: enrol stores the password and sends only its sha256')
    expect(not any(cfg and cfg['pw'] in json.dumps(b) for n, b in db['calls'] if n == 'qb_ai_enrol'), f'{lang}: the password itself was sent')
    p.screenshot(path=f'{OUT}/ready-{lang}.png')
    hl = lambda: [b['p_info'] for n, b in db['calls'] if n == 'qb_ai_hello']
    expect(hl() and hl()[-1]['state'] == 'idle' and hl()[-1]['models'][0]['name'] == 'web:qwen2.5-1.5b', f'{lang}: the phone reports itself right after joining {hl()[-1:]}')
    p.select_option('#awModel', 'web:qwen2.5-3b'); p.wait_for_timeout(200)
    expect(hl()[-1]['models'][0]['name'] == 'web:qwen2.5-3b', f'{lang}: a new model choice is reported at once')
    p.select_option('#awModel', 'web:qwen2.5-1.5b'); p.wait_for_timeout(200)
    n0 = len(hl()); p.goto(url); p.wait_for_timeout(300)
    expect(len(hl()) == n0 + 1 and hl()[-1]['state'] == 'idle', f'{lang}: opening the page reports the phone')
    # 3. start: model loads, jobs are solved and sent (the crash mark is set during the load and gone after it)
    p.click('#awStart'); p.wait_for_timeout(2500)
    expect(p.evaluate("localStorage.getItem('aw-loading')") is None, f'{lang}: crash mark left after a good load')
    fin = [b for n, b in db['calls'] if n == 'qb_ai_finish']
    expect(p.evaluate('window.__LOADED') == 'Qwen2.5-1.5B-Instruct-q4f16_1-MLC' and (p.evaluate('window.__WAKE') or 0) >= 1, f'{lang}: model / wake lock')
    expect(all(b['p_model'] == 'web:qwen2.5-1.5b' and b['p_n'] == 1 for n, b in db['calls'] if n == 'qb_ai_claim_web') and not any(n == 'qb_ai_claim' for n, b in db['calls']), f'{lang}: claims')
    expect(len(fin) == 3 and fin[0]['p_job_id'] == 1 and fin[0]['p_answer'] == 1 and fin[0]['p_tokens'] == 120 and fin[1]['p_answer'] is None and fin[2].get('p_error') == 'out of memory', f'{lang}: answers {fin}')
    expect(all(r['max_tokens'] <= 3000 and r['temperature'] == 0.2 for r in p.evaluate('window.__ASKED')), f'{lang}: limits')
    hello = [b for n, b in db['calls'] if n == 'qb_ai_hello']
    expect(hello and hello[0]['p_info']['kind'] == 'web' and hello[0]['p_info']['models'][0]['name'] == 'web:qwen2.5-1.5b', f'{lang}: hello info {hello[:1]}')
    st = p.evaluate('AWX.state()')
    states = [i['state'] for i in hl()]
    expect('loading' in states and 'solving' in states and states[-1] in ('waiting', 'solving'), f'{lang}: states while working {states}')
    expect(st['run'] and st['done'] == 2 and len(st['log']) == 2 and p.locator('#awLog li').count() == 2, f'{lang}: counter / log {st}')
    expect('SECRET-TEXT' not in p.inner_text('body') and not p.locator('#awLog b b, body > b').count(), f'{lang}: question text on the page')
    p.screenshot(path=f'{OUT}/working-{lang}.png', full_page=True)
    # 4. pause, commands
    db['paused'] = True; db['commands'] = [{'id': 7, 'cmd': 'pull', 'arg': 'x'}]; p.wait_for_timeout(1300)
    done = [b for n, b in db['calls'] if n == 'qb_ai_cmd_done']
    expect(done and done[-1]['p_id'] == 7 and done[-1]['p_ok'] is False, f'{lang}: install command answered "not on a phone" {done}')
    expect(p.evaluate('AWX.state().paused'), f'{lang}: paused from the portal')
    n_claim = len([1 for n, b in db['calls'] if n == 'qb_ai_claim_web']); p.wait_for_timeout(900)
    expect(len([1 for n, b in db['calls'] if n == 'qb_ai_claim_web']) == n_claim, f'{lang}: a paused phone still asks for work')
    # 5. stop, a password the portal no longer knows
    p.click('#awStop'); p.wait_for_timeout(300); expect(not p.evaluate('AWX.state().run') and p.locator('#awStart').count() == 1 and hl()[-1]['state'] == 'stopped', f'{lang}: stop')
    db['paused'] = False; db['badpw'] = True; p.click('#awStart'); p.wait_for_timeout(1200)
    expect(not p.evaluate('AWX.state().run') and p.locator('#awForget').count() == 1, f'{lang}: bad password stops the work')
    p.once('dialog', lambda d: d.accept()); p.click('#awForget'); p.wait_for_timeout(200)
    expect(not p.evaluate("localStorage.getItem('aw-cfg')") and p.locator('#awJoin').count() == 1, f'{lang}: forget this phone')
    # 6. a crash while loading (white screen on iPhone): next time a smaller model is chosen and the big one is marked
    # a killed page gets no pagehide, so the mark is written from another page while this one is closed
    def crash(model, cfg_model=None):
        nonlocal p
        p.close(); h = ctx.new_page(); h.goto(f'http://127.0.0.1:{port}/portal/ai-worker.css')
        h.evaluate(f"(cm) => {{ if (cm) localStorage.setItem('aw-cfg', JSON.stringify({{name: 'iphone', pw: 'x', model: cm}})); localStorage.setItem('aw-loading', '{model}'); }}", cfg_model)
        h.close(); p = ctx.new_page()
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.add_init_script(f"localStorage.setItem('aw-lang', '{lang}'); window.AW_TICK = 400; if (!navigator.gpu) Object.defineProperty(navigator, 'gpu', {{ value: {{}} }});")
        p.goto(url); p.wait_for_timeout(200)
    crash('web:qwen3-4b', 'web:qwen3-4b')
    expect(p.locator('#awCrash').count() == 1 and 'web:qwen3-4b' in p.inner_text('#awCrash') and p.input_value('#awModel') == 'web:qwen2.5-1.5b'
           and p.evaluate("JSON.parse(localStorage.getItem('aw-toobig'))") == ['web:qwen3-4b'] and not p.evaluate("localStorage.getItem('aw-loading')"), f'{lang}: crash while loading')
    expect(t_big(p, 'web:qwen3-4b') and not t_big(p, 'web:qwen2.5-1.5b'), f'{lang}: too-big label on the model list')
    expect(hl()[-1]['state'] == 'crashed' and hl()[-1]['toobig'] == ['web:qwen3-4b'], f'{lang}: the crash is reported to the portal {hl()[-1:]}')
    p.screenshot(path=f'{OUT}/crash-{lang}.png')
    p.goto(url); p.wait_for_timeout(150)
    expect(not p.locator('#awCrash').count(), f'{lang}: crash note shown again after a normal reload')
    crash('web:qwen2.5-1.5b')
    expect(p.locator('#awCrash').count() == 1 and p.input_value('#awModel') == 'web:qwen2.5-1.5b' and 'WebGPU' not in p.inner_text('#awCrash'), f'{lang}: smallest model crashed too')
    p.evaluate("localStorage.removeItem('aw-toobig'); localStorage.removeItem('aw-cfg')")
    txt = p.inner_text('body')
    if 'undefined' in txt or 'NaN' in txt or re.search(r'\{[a-z]+\}', txt): problems.append(f'{lang}: raw text on the page')
    sw = p.evaluate('document.documentElement.scrollWidth')
    if sw > 361: problems.append(f'{lang}: page is {sw}px wide')
    if errs: problems.append(f'{lang}: JS errors {errs}')
    ctx.close()

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'): run(br, lang)
    br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS'); sys.exit(1 if problems else 0)
