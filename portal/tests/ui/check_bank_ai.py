"""AI check tab (bank.html#ai, bank-ai.js, sql/128 + 129) in headless Chrome with invented questions (the repository is public).
Admin: computers (state, models, memory, last commands), add a computer (one-time code shown), settings (sent cleaned), pause, install a model,
restart, switch off (asks first); queue: add work (subjects, status, model), retry without answer (bigger limit), empty (asks first);
results; review list (open by default): "fine" and "needs fixing" with a note, undo. Subject teacher: own numbers + review only.
4 languages, 360 px and 1280 px, no JS errors, no raw keys, question HTML escaped.
Usage: python3 portal/tests/ui/check_bank_ai.py [output folder]"""
import hashlib, http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank-ai'
os.makedirs(OUT, exist_ok=True)
RPC = """
const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];
const row = (i, kind) => ({ id: 70 + i, model: 'sample-model:9b', worker: 'laptop-a', model_answer: kind === 'none' ? null : kind === 'agree' ? 1 : 2, bank_answer: 1,
  answer_now: i === 1 ? 3 : 1, agrees: kind === 'none' ? null : kind === 'agree', seconds: 50 + i, tokens: 1000 + i, checked_at: '2026-12-19T12:00:00Z',
  review: kind === 'reviewed' ? (i % 2 ? 'fix' : 'ok') : null, status: kind === 'reviewed' && i % 2 ? 'fix' : 'ok', note: 'JI: sample <b>note</b>',
  lang: 'uz', prompt: i + ' + ' + i + ' = ? <b>x</b>', options: ['1', '2', '<i>3</i>', '4'], image: null, subject: 'ma', pos: i, topic: 'Sample <u>topic</u>',
  reply: 'thinking <script>x</script>... ANSWER: C', pending: i === 3,
  others: i === 2 ? [{ model: 'judge<b>:1</b>', a: 3, ok: false, old: false, reply: 'judge <script>y</script> ANSWER: D' }] : i === 4 ? [{ model: 'judge:1', a: 1, ok: true, old: false, reply: null }] : [] });
window.__RPCFN = {
  qb_access: () => window.__ROLE === 'admin' ? SJ.map(s => ({ subject: s, lang: '' })) : [{ subject: 'ma', lang: '' }],
  qb_overview: () => [], qb_list: () => [],
  qb_ai_overview: () => ({ now: '2026-12-19T12:10:00Z', last_hour: 60, bank: { ma: 300, fiz: 120 },
    workers: [{ name: 'laptop-a', active: true, online: true, paused: false, enrol: false, last_seen: '2026-12-19T12:09:50Z', taken: 3, done_24h: 120, tok_s: 57.2,
                settings: { workers: 3, hours: '18-07' }, info: { version: '2.3', loaded: [{ name: 'sample-model:9b', gb: 8.2, vram: 8.2, ctx: 20480 }], ram_gb: 16, disk_free_gb: 80.5, ollama: true, models: [{ name: 'sample-model:9b', gb: 6.6 }, { name: 'other<b>:1</b>', gb: 9 }] },
                commands: [{ id: 3, cmd: 'pull', arg: 'sample-model:14b', status: 'failed', result: 'no <b>space</b>', at: new Date().toISOString() }] },
              { name: 'school-pc', active: true, online: false, paused: true, enrol: true, last_seen: null, taken: 0, done_24h: 0, tok_s: null, settings: {}, info: null, commands: [] },
              { name: 'iphone', active: true, online: false, web: true, paused: false, enrol: false, last_seen: '2026-12-19T11:00:00Z', taken: 0, done_24h: 14, tok_s: 12.5, settings: {},
                info: { kind: 'web', version: 'web-1.0', state: 'crashed', toobig: ['web:qwen3-4b'], models: [{ name: 'web:qwen2.5-1.5b', gb: 1.6 }] }, commands: [] },
              { name: 'old-box', active: false, online: false, paused: false, enrol: false, last_seen: null, taken: 0, done_24h: 0, tok_s: null, settings: {}, info: null, commands: [] }],
    queue: [{ model: 'sample-model:9b', waiting: 240, taken: 3, done: 120, failed: 1 }],
    auto: { model: null, tokens: 12000, day: 0, digest: false, digest_at: null, watch: false, retry: true, retry_day: 2, judge: null, judge_tokens: 16000, judge_wait: 0 },
    subjects: [{ subject: 'ma', agree: 110, differ: 4, none: 6, open: 9, cleared: 5, fixed: 1, secs: 61 }, { subject: 'fiz', agree: 0, differ: 0, none: 0, open: 0, cleared: 0, fixed: 0, secs: null }] }),
  qb_ai_stats: (a) => { const day = (k) => { const d = new Date(Date.now() + 5 * 36e5 - k * 864e5); return d.toISOString().slice(0, 10); };
    const sl = (k) => '0'.repeat(48) + (k % 2 ? '1'.repeat(30) : '2'.repeat(20) + '1'.repeat(10)) + '0'.repeat(66);
    return { now: '2026-12-19T12:10:00Z', days: a.p_days, today: day(0),
      workers: [{ name: 'laptop-a', active: true, n: 140, n_days: 120, secs: 61, tok: 3400, tok_p90: 7100, tok_s: 57.2, agree_pct: 92, on_h: 40.5, busy_h: 30 },
                { name: 'old-<b>box</b>', active: false, n: 5, n_days: 0, secs: null, tok: null, tok_p90: null, tok_s: null, agree_pct: null, on_h: 0, busy_h: 0 }],
      models: [{ model: 'sample-model:9b', n: 140, answered: 120, none: 20, hit: 18, limit: 12000, p50: 3000, p90: 7000, p95: 9000, max: 11800, secs: 61 },
               { model: 'small:<i>3b</i>', n: 60, answered: 60, none: 0, hit: 0, limit: 20000, p50: 1500, p90: 3000, p95: 4000, max: 5000, secs: 20 }],
      timeline: [{ name: 'laptop-a', days: Array.from({ length: Math.min(a.p_days, 14) }, (_, k) => ({ day: day(k), s: sl(k) })) }],
      daily: Array.from({ length: a.p_days }, (_, k) => ({ day: day(a.p_days - 1 - k), n: k * 3, agree: k * 2, differ: k, none: 0 })),
      progress: { usable: 420, checked: 200, answered: 180 },
      cost: { n: 200, out_tokens: 680000, in_chars: 120000, n_days: 120, out_days: 400000, in_days: 70000 } }; },
  qb_ai_live_get: () => ({ now: new Date().toISOString(), subjects: { '4021': 'ma' },
    workers: [{ name: 'laptop-a', paused: false, at: new Date(Date.now() - 1000).toISOString(),
      live: { v: '2.2', jobs: [{ q: 4021, j: 9, m: 'sample-model:9b', max: 12000, tok: 10800, secs: 240, phase: 'think', tail: 'let me <script>z</script> check option B again' }],
              sys: { ram: 16, used: 15.4, swap: 1.9, load: 3.2, cpus: 10, models: [{ name: 'sample-model:9b', gb: 8, vram: 8, ctx: 4096 }, { name: 'big<b>:14b</b>', gb: 13, vram: 10.7 }] } } },
      { name: 'school-pc', paused: true, at: null, live: null }] }),
  qb_ai_result_sources: () => [{ worker: 'laptop-a', model: 'sample-model:9b', n: 80, agree: 70, differ: 0, none: 10, reviewed: 2, last: '2026-12-19T12:00:00Z', active: true },
    { worker: 'old-<b>phone</b>', model: 'web:tiny', n: 82, agree: 40, differ: 28, none: 14, reviewed: 0, last: '2026-12-19T11:00:00Z', active: false }],
  qb_ai_removals_list: () => [{ id: 1, worker: 'old-phone', model: 'web:tiny', removed: 82, kept: 0, requeue_model: 'sample-model:9b', requeued: 78, at: '2026-12-19T12:00:00Z', restored_at: null, restored: null }],
  qb_ai_results_remove: (a) => ({ id: 2, removed: 82, kept: 0, requeued: a.p_requeue_model ? 78 : 0 }),
  qb_ai_results_restore: () => 82,
  qb_ai_upcoming_stats: () => ({ tests: 2, questions: 150, checked: 120, open: 3, waiting: { 1: 30, 2: 200, 5: 40 } }),
  qb_ai_mine: () => [{ subject: 'ma', open: 9, cleared: 5, checked: 120, agree: 110, fixed: 1 }],
  qb_ai_list: (a) => { const k = a.p_kind === 'open' || a.p_kind === 'all' ? 'differ' : a.p_kind;
    if (a.p_offset >= 40) return []; return Array.from({ length: a.p_offset ? 10 : 30 }, (_, i) => row(i + 1 + a.p_offset, k)); },
  qb_ai_review: (a) => ({ review: a.p_action === 'undo' ? null : a.p_action }),
  qb_ai_worker_add: (a) => ({ name: a.p_name, code: 'ABCDE23456', until: '2026-12-19T12:40:00Z' }),
  qb_ai_worker_set: () => null, qb_ai_worker_off: () => null, qb_ai_command: () => 9,
  qb_tag_stats: () => window.__ROLE === 'admin' ? [{ subject: 'ma', total: 300, auto: 20, ai: 40, ok: 0, waiting: 200, failed: 1, on_: !!window.__TAGON, model: 'qwen3.5:9b' }] : null,
  qb_tag_add: (a) => ({ auto: 2, queued: a.p_n || 99, left: 0, model: 'qwen3.5:9b' }),
  qb_tag_pause: (a) => { window.__TAGON = a.p_on; return a.p_on; },
  qb_rate_stats: () => window.__ROLE === 'admin' ? [{ subject: 'ma', total: 300, rule: 250, ai: 40, better: 10, waiting: 120, failed: 2, easy: 12, medium: 20, hard: 8, on_: !!window.__RATEON, model: 'qwen3.5:9b' }] : null,
  qb_rate_add: (a) => ({ queued: a.p_n || 99, left: 7, model: 'qwen3.5:9b' }),
  qb_rate_pause: (a) => { window.__RATEON = a.p_on; return a.p_on; },
  qb_rate_clear: () => 120,
  qb_tag_clear: () => 200,
  qb_ai_chat_list: () => (window.__CHAT = window.__CHAT || []),
  qb_ai_chat_send: (a) => { const c = window.__CHAT = window.__CHAT || []; c.push({ id: c.length + 1, role: 'user', content: a.p_text, status: 'done' });
    c.push({ id: c.length + 1, role: 'assistant', content: 'Salem! <b>hi</b> see #4021\\n[[do tag_add fiz 500]]\\n[[do rm_rf all]]', model: a.p_model, think: a.p_think, status: 'done', seconds: 4 }); return c.length; },
  qb_one: (a) => [{ id: a.p_id, subject: 'ma', lang: 'uz', place: 'Sample place', pos: 3, level: 'b', prompt: 'Invented question <i>x</i>?', options: ['1', '2', '3', '4'], answer: 1, status: 'fix', note: null, topic: 'Sample topic', image: null }],
  qb_set: () => null,
  qb_ai_chat_stop: () => 0, qb_ai_chat_clear: () => { window.__CHAT = []; return 2; },
  qb_ai_queue: () => 250, qb_ai_auto_set: (a) => ({ model: a.p_model, tokens: a.p_tokens }), qb_ai_digest_set: (a) => a.p_on, qb_ai_watch_set: (a) => a.p_on, qb_ai_retry_set: (a) => a.p_on, qb_ai_judge_set: (a) => ({ model: a.p_model, tokens: a.p_tokens, queued: a.p_backlog ? 7 : 0 }), qb_ai_retry: () => 6, qb_ai_cancel: () => 240,
  qb_text_counts: () => ({ ma: 3, kim: 1 }),
  qb_text_list: (a) => a.p_kind === 'fine' ? [] : [{ id: 501, lang: 'en', status: 'ok', prompt: 'Sample <b>text</b> 114. with a page number', options: ['a', 'b', 'b', 'd'], answer: 0, image: null, note: null,
      subject: 'ma', level: 'b', pos: 3, topic: 'Sample topic', codes: ['page_no', 'dup_opt', 'made_up'], found_at: '2026-12-19T12:00:00Z', ok_at: null, ai_none: true, ai_differ: false },
    { id: 502, lang: 'uz', status: 'fix', prompt: 'Sample $x', options: ['1', '2', '3', '4'], answer: 1, image: null, note: null, subject: 'kim', level: 'b', pos: 1, topic: 'T', codes: ['dollar'], found_at: null, ok_at: null, ai_none: false, ai_differ: true }],
  qb_text_ok: () => true
};"""
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
DATA = {'notifications': []}
BRIDGE = b'#!/usr/bin/env python3\nVERSION = "2.4"\nWHATS_NEW = "Sample <b>news</b>."\n'
BRIDGE_SHA = hashlib.sha256(BRIDGE).hexdigest()
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}'); window.__BADGE = []; navigator.setAppBadge = (n) => {{ window.__BADGE.push(n); return Promise.resolve(); }}; navigator.clearAppBadge = () => {{ window.__BADGE.push(0); return Promise.resolve(); }};" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    ctx.route(re.compile(r'https://raw\.githubusercontent\.com/.*qb_bridge\.py.*'), lambda r: r.fulfill(body=BRIDGE, content_type='text/plain', headers={'Access-Control-Allow-Origin': '*'}))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'bank.html#ai'); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)) - {'qb_bridge'})   # qb_bridge.py = file name in the setup steps
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt or '[object' in txt: problems.append(f'{label}: "undefined", "NaN" or an object on the page')
    if p.locator('#view .qb-q i:not([class]), #view .qb-q u, #view .qb-p b, #view script, .qb-ai-facts b, .qb-ai-cmds b, .qb-ai-c p.muted b').count(): problems.append(f'{label}: HTML from the data was not escaped')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]
js_click = lambda p, sel: p.eval_on_selector(sel, 'e => e.click()')
def dlg_ok(p): js_click(p, 'dialog.qb-dlg [data-ok]'); p.wait_for_timeout(300)

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, 'admin', width); check(p, errs, f'overview {L}')
            expect(p.locator('#tabs a').count() == 9 and p.locator('#tabs a.on').get_attribute('href') == '#ai', f'{L}: tabs for an admin')
            expect(p.locator('.qb-ai-m').count() == 3 and p.locator('.qb-ai-dot.online').count() == 1 and p.locator('.qb-ai-dot.enrol').count() == 1, f'{L}: computers / states (switched-off one hidden)')
            expect(p.locator('.qb-ai-dot.sleep').count() == 1 and not p.locator('[data-w="iphone"] [data-wa=model]').count() and p.locator('[data-w="laptop-a"] [data-wa=model]').count() == 1, f'{L}: the phone is "asleep", not offline, and has no model button')
            ph = p.locator('.qb-ai-m:has([data-w="iphone"])')
            expect(ph.locator('.qb-ai-ws.crashed').count() == 1 and 'web:qwen3-4b' in ph.inner_text(), f'{L}: phone state and too-big model shown')
            expect(p.locator('#qbAa [data-aa-open]').count() == 1 and p.locator('#qbAa a[href="ai-worker.html"]').count() == 1, f'{L}: Home Screen card with the phone-worker link')
            expect(p.evaluate('window.__BADGE')[-1:] == [9], f'{L}: number on the app icon {p.evaluate("window.__BADGE")}')
            expect(p.locator('link[rel=manifest][href="ai.webmanifest"]').count() == 1, f'{L}: manifest')
            expect('57.2' in p.inner_text('#view') and '33%' in p.inner_text('#view') and '80.5' in p.inner_text('#view') and 'sample-model:14b' in p.inner_text('.qb-ai-cmds'), f'{L}: speed, progress, disk or commands missing')
            expect(p.locator('.qb-ai-eta').count() == 1 and '4' in p.inner_text('.qb-ai-eta'), f'{L}: time left (243 left at 60 an hour = 4 h)')
            expect(p.locator('.qb-ai-t tbody tr').count() == 2, f'{L}: subject table')
            expect(calls(p, 'qb_ai_list')[-1] == {'p_kind': 'open', 'p_subject': None, 'p_limit': 30, 'p_offset': 0}, f'{L}: first list call {calls(p, "qb_ai_list")}')
            expect(p.locator('.qb-ai-c').count() == 30 and p.locator('.qb-ai-c >> nth=0').locator('[data-rv]').count() == 2 and p.locator('.qb-ai-c >> nth=0').locator('.qb-fixn').count() == 1, f'{L}: review cards')
            expect(p.locator('.qb-ai-c[data-id="72"] .qb-ai-oth li.bad').count() == 1 and p.locator('.qb-ai-c[data-id="74"] .qb-ai-oth li.ok').count() == 1
                   and p.locator('.qb-ai-c[data-id="73"] .qb-ai-wait').count() == 1 and p.locator('.qb-ai-oth b b').count() == 0, f'{L}: second opinion on the cards')
            expect(p.locator('[data-k=cleared]').count() == 1 and '5' in p.inner_text('[data-k=cleared]'), f'{L}: cleared filter')
            # live view while solving (sql/142, bank-ai-live.js): every second, only for the computer that sends something
            p.wait_for_timeout(2300)
            lv = p.locator('[data-ail="laptop-a"]')
            expect(not lv.is_hidden() and p.locator('[data-ail="school-pc"]').is_hidden() and not p.locator('[data-ail="iphone"]').count(), f'{L}: live box only on the solving computer')
            expect(len(calls(p, 'qb_ai_live_get')) >= 2, f'{L}: live view should ask every second ({len(calls(p, "qb_ai_live_get"))} calls)')
            lt = lv.inner_text() if not lv.is_hidden() else ''
            expect('4021' in lt and '90%' in lt and '10,800' in lt.replace('\u202f', ',').replace('\xa0', ',').replace(' ', ',') or '10800' in lt, f'{L}: question number / bar numbers: {lt!r}')
            expect(lv.locator('.qb-ail-bar.near').count() == 1 and lv.locator('.qb-ail-warn').count() == 1 and lv.locator('.qb-ail-tail').count() == 1
                   and lv.locator('.qb-ail-tail script').count() == 0 and lv.locator('.qb-ail-tail').inner_text().startswith('let me <script>'), f'{L}: near-limit warning / escaped thinking text')
            expect('15.4' in lt and '1.9' in lt and '82%' in lt and lv.locator('.qb-ail-ram.full').count() == 1 and lv.locator('.qb-ail-sys b').count() == 0 and lv.locator('.qb-ail-sys .qb-ail-bad').count() >= 1, f'{L}: memory line: {lt!r}')
            p.screenshot(path=f'{OUT}/ai-{lang}-{width}.png', full_page=width > 400)
            lv.screenshot(path=f'{OUT}/live-{lang}-{width}.png')
            # queue order line (sql/137)
            up = p.inner_text('#aiUp') if p.locator('#aiUp').count() else ''
            expect('120' in up and '150' in up and p.locator('#aiUp .qb-aip-chip').count() == 3 and p.locator('#aiUp .qb-aip-t.todo').count() == 1, f'{L}: coming tests line / order chips: {up!r}')
            # statistics: closed at first, loaded when opened
            expect(p.locator('#aiStatsD:not([open])').count() == 1 and not calls(p, 'qb_ai_stats'), f'{L}: statistics should start closed and unread')
            js_click(p, '#aiStatsD > summary'); p.wait_for_timeout(400); check(p, errs, f'stats {L}')
            expect(calls(p, 'qb_ai_stats')[-1:] == [{'p_days': 14}], f'{L}: stats call {calls(p, "qb_ai_stats")}')
            expect(p.locator('.qb-ais-bar').count() == 14 and p.locator('.qb-ais-row svg').count() == 14 and p.locator('.qb-ais-t tbody tr').count() == 2, f'{L}: chart, timeline or speed table')
            st = p.inner_text('#aiStats')
            # 200 checks: in = 120000/3 + 200*300 = 100000 tokens x $2 = $0.20, out = 680000 x $10 = $6.80 -> $7.00
            expect('$7.00' in st and '$0.035' in st, f'{L}: money saved (Sonnet) wrong')
            expect(p.locator('.qb-ais-adv.up').count() == 1 and '18,000' in re.sub(r'[\u00a0\u202f ]', ',', st), f'{L}: limit advice to raise (12000 -> 18000)')
            expect(p.locator('.qb-ais-adv.down').count() == 1 and '5,000' in re.sub(r'[\u00a0\u202f ]', ',', st), f'{L}: limit advice to lower (p95 4000 -> 5000)')
            expect('220' in st and '≈ 8' in st and '39' in st, f'{L}: today 39, left 220 at ~30 a day = 8 days')
            p.select_option('#aisPm', 'haiku'); p.check('#aisPb'); p.wait_for_timeout(150)
            # Haiku 5.5 batch: (100000 x 0.10 + 680000 x 0.50) / 2 / 1e6 = $0.175
            expect('$0.175' in p.inner_text('#aiStats') and '"haiku"' in p.evaluate("localStorage.getItem('kq-ai-price')"), f'{L}: price choice not used or not kept')
            p.select_option('#aisPm', 'sonnet'); p.uncheck('#aisPb'); p.wait_for_timeout(100)
            p.select_option('#aisDays', '7'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_ai_stats')[-1] == {'p_days': 7} and p.locator('.qb-ais-bar').count() == 7, f'{L}: days choice')
            p.select_option('#aisDays', '14'); p.wait_for_timeout(300)
            if 'old-<b>box</b>' not in p.inner_text('#aiStats') or 'small:<i>3b</i>' not in p.inner_text('#aiStats'): problems.append(f'{L}: HTML from the data was not escaped in the statistics')
            p.locator('#aiStatsD').screenshot(path=f'{OUT}/stats-{lang}-{width}.png')
            js_click(p, '#aiStatsD > summary'); p.wait_for_timeout(150)
            # review: fine removes the card from the open list; needs fixing sends the note
            js_click(p, '.qb-ai-c[data-id="71"] [data-rv=ok]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_review')[-1] == {'p_id': 71, 'p_model': 'sample-model:9b', 'p_action': 'ok', 'p_note': None} and not p.locator('.qb-ai-c[data-id="71"]').count(), f'{L}: fine {calls(p, "qb_ai_review")[-1:]}')
            p.fill('.qb-ai-c[data-id="72"] .qb-ai-note', 'two right'); js_click(p, '.qb-ai-c[data-id="72"] [data-rv=fix]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_review')[-1]['p_note'] == 'two right' and calls(p, 'qb_ai_review')[-1]['p_action'] == 'fix', f'{L}: needs fixing {calls(p, "qb_ai_review")[-1:]}')
            js_click(p, '.qb-ai-r summary'); p.wait_for_timeout(100); expect('ANSWER: C' in p.inner_text('.qb-ai-r >> nth=0'), f'{L}: reasoning')
            js_click(p, '#aiMore'); p.wait_for_timeout(300); check(p, errs, f'more {L}')
            expect(calls(p, 'qb_ai_list')[-1]['p_offset'] == 28, f'{L}: show more after two reviews asks from 28: {calls(p, "qb_ai_list")[-1]}')
            # computers
            js_click(p, '#aiAddW'); p.wait_for_timeout(200); p.fill('dialog.qb-dlg input[name=n]', 'Bad Name!'); dlg_ok(p)
            expect(not calls(p, 'qb_ai_worker_add') and p.is_visible('dialog.qb-dlg .ask-err'), f'{L}: a bad computer name was sent')
            p.fill('dialog.qb-dlg input[name=n]', 'school-pc2'); dlg_ok(p); p.wait_for_timeout(200); check(p, errs, f'code {L}')
            expect(calls(p, 'qb_ai_worker_add')[-1] == {'p_name': 'school-pc2'} and 'ABCDE23456' in p.inner_text('#aiCode') and 'qb_bridge.py --setup ABCDE23456' in p.inner_text('dialog[open]'), f'{L}: one-time code not shown')
            expect(p.locator('dialog[open] .qb-ai-phone').count() == 1 and 'ai-worker.html' in p.inner_text('dialog[open] .qb-ai-phone'), f'{L}: phone step in the code dialog')
            p.screenshot(path=f'{OUT}/code-{lang}-{width}.png'); js_click(p, 'dialog[open] [data-close]'); p.wait_for_timeout(200)
            # Home Screen sheet: steps (no install prompt in a test browser), closing it with "later" hides the card
            js_click(p, '#qbAa [data-aa-open]'); p.wait_for_timeout(200); check(p, errs, f'app sheet {L}')
            expect(p.locator('dialog.qb-aa-dlg .qb-aa-steps li').count() == 2 and p.locator('dialog.qb-aa-dlg a[href="profile.html#notify"]').count() == 1, f'{L}: Home Screen sheet')
            p.screenshot(path=f'{OUT}/app-{lang}-{width}.png'); js_click(p, 'dialog.qb-aa-dlg [data-close]'); p.wait_for_timeout(150)
            js_click(p, '[data-w="laptop-a"] [data-wa=set]'); p.wait_for_timeout(200)
            p.fill('dialog.qb-dlg input[name=hours]', '25-99'); dlg_ok(p); expect(not calls(p, 'qb_ai_worker_set'), f'{L}: wrong hours were sent')
            p.fill('dialog.qb-dlg input[name=hours]', '19-06'); p.fill('dialog.qb-dlg input[name=workers]', '2'); p.select_option('dialog.qb-dlg select[name=num_ctx]', '16384'); p.select_option('dialog.qb-dlg select[name=mix]', 'tag'); p.fill('dialog.qb-dlg input[name=mix_n]', '15'); dlg_ok(p)
            expect(calls(p, 'qb_ai_worker_set')[-1:] == [{'p_name': 'laptop-a', 'p_paused': None, 'p_settings': {'workers': '2', 'hours': '19-06', 'claim_batch': None, 'lease_hours': None, 'num_ctx': '16384', 'mix': 'tag', 'mix_n': '15'}}], f'{L}: settings {calls(p, "qb_ai_worker_set")[-1:]}')
            js_click(p, '[data-w="laptop-a"] [data-wa=pause]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_worker_set')[-1]['p_paused'] is True, f'{L}: pause')
            js_click(p, '[data-w="laptop-a"] [data-wa=model]'); p.wait_for_timeout(200); p.fill('dialog.qb-dlg input[name=pull]', 'qwen3.5:14b'); dlg_ok(p)
            expect(calls(p, 'qb_ai_command')[-1:] == [{'p_worker': 'laptop-a', 'p_cmd': 'pull', 'p_arg': 'qwen3.5:14b'}], f'{L}: install a model {calls(p, "qb_ai_command")[-1:]}')
            js_click(p, '[data-w="laptop-a"] [data-wa=restart]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_command')[-1]['p_cmd'] == 'restart', f'{L}: restart')
            # update from the portal (sql/144, bridge 2.4): the card offers 2.4, the dialog sends the fingerprint of the file it read
            up = p.locator('[data-aix-up="laptop-a"]')
            expect(not up.is_hidden() and '2.4' in up.inner_text() and up.locator('[data-aix=update]').count() == 1, f'{L}: update offer on the card')
            js_click(p, '[data-aix-up="laptop-a"] [data-aix=update]'); p.wait_for_timeout(400); check(p, errs, f'update dialog {L}')
            dt = p.inner_text('dialog.qb-dlg')
            expect('2.3' in dt and '2.4' in dt and BRIDGE_SHA[:16] in dt and 'Sample <b>news</b>.' in dt and p.locator('dialog.qb-dlg .qb-ax-news b').count() == 0, f'{L}: update dialog: {dt[:200]!r}')
            p.locator('dialog.qb-dlg').screenshot(path=f'{OUT}/update-{lang}-{width}.png'); dlg_ok(p)
            expect(calls(p, 'qb_ai_command')[-1:] == [{'p_worker': 'laptop-a', 'p_cmd': 'update', 'p_arg': BRIDGE_SHA}], f'{L}: update command {calls(p, "qb_ai_command")[-1:]}')
            # free memory: it is solving, so it asks; "no" sends nothing, "yes" pauses and then frees
            n0 = len(calls(p, 'qb_ai_command'))
            js_click(p, '[data-aix-w="laptop-a"] [data-aix=free]'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="0"]'); p.wait_for_timeout(200)
            expect(len(calls(p, 'qb_ai_command')) == n0, f'{L}: freed memory without asking')
            js_click(p, '[data-aix-w="laptop-a"] [data-aix=free]'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_ai_worker_set')[-1]['p_paused'] is True and calls(p, 'qb_ai_command')[-1:] == [{'p_worker': 'laptop-a', 'p_cmd': 'unload', 'p_arg': 'sample-model:9b'}], f'{L}: free memory {calls(p, "qb_ai_command")[-1:]}')
            # remove results: two sources, the summary follows the choices, it asks before removing, earlier removals can be undone
            js_click(p, '#aiRm'); p.wait_for_timeout(400); check(p, errs, f'remove dialog {L}')
            expect(p.locator('dialog.qb-dlg .qb-ax-src').count() == 2 and p.locator('dialog.qb-dlg .qb-ax-src b b').count() == 0 and p.evaluate("[...document.querySelectorAll('dialog.qb-dlg .qb-ax-src input')].every(i => i.getBoundingClientRect().width <= 24)") and p.locator('dialog.qb-dlg [data-undo]').count() == 1, f'{L}: remove dialog lists')
            expect('78' in p.inner_text('dialog.qb-dlg .qb-ax-sum') or 'sample-model' in p.inner_text('dialog.qb-dlg .qb-ax-sum'), f'{L}: summary')
            p.check('dialog.qb-dlg input[name=src][value="1"]'); p.wait_for_timeout(100)
            p.locator('dialog.qb-dlg').screenshot(path=f'{OUT}/remove-{lang}-{width}.png')
            js_click(p, 'dialog.qb-dlg [data-ok]'); p.wait_for_timeout(250); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(500)
            expect(calls(p, 'qb_ai_results_remove')[-1:] == [{'p_worker': 'old-<b>phone</b>', 'p_model': 'web:tiny', 'p_requeue_model': 'sample-model:9b', 'p_max_tokens': 12000}], f'{L}: remove call {calls(p, "qb_ai_results_remove")[-1:]}')
            js_click(p, '#aiRm'); p.wait_for_timeout(400); js_click(p, 'dialog.qb-dlg [data-undo]'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(500)
            expect(calls(p, 'qb_ai_results_restore')[-1:] == [{'p_id': 1}], f'{L}: undo {calls(p, "qb_ai_results_restore")[-1:]}')
            js_click(p, '[data-w="school-pc"] [data-wa=off]'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="0"]'); p.wait_for_timeout(200)
            expect(not calls(p, 'qb_ai_worker_off'), f'{L}: switched off without asking')
            js_click(p, '[data-w="school-pc"] [data-wa=off]'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_worker_off')[-1:] == [{'p_name': 'school-pc'}], f'{L}: switch off')
            # queue
            js_click(p, '#aiAddQ'); p.wait_for_timeout(200); check(p, errs, f'queue dialog {L}')
            expect(p.locator('dialog.qb-dlg input[name=sj]').count() == 2, f'{L}: subjects in the queue dialog')
            # Add-work helper (bank-ai-addq.js): who has the model, install, time estimate; a model nobody has gets a warning
            p.wait_for_timeout(300)
            box = p.inner_text('dialog.qb-dlg .qb-aq')
            expect(p.locator('dialog.qb-dlg .qb-aq-r.ready').count() == 1 and 'laptop-a' in box and 'iphone' not in box and p.locator('dialog.qb-dlg .qb-aq-t').count() == 1, f'{L}: model helper {box!r}')
            js_click(p, 'dialog.qb-dlg [data-aq-pull="school-pc"]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_command')[-1:] == [{'p_worker': 'school-pc', 'p_cmd': 'pull', 'p_arg': 'sample-model:9b'}] and p.locator('dialog.qb-dlg .qb-aq-r.pulling').count() == 1, f'{L}: install from the dialog {calls(p, "qb_ai_command")[-1:]}')
            p.fill('dialog.qb-dlg input[name=model]', 'new-model:1b'); p.wait_for_timeout(300)
            expect(p.locator('dialog.qb-dlg .qb-aq-warn').count() == 1 and p.locator('dialog.qb-dlg [data-aq-pull]').count() == 2, f'{L}: nobody has the model')
            p.fill('dialog.qb-dlg input[name=model]', 'sample-model:9b'); p.wait_for_timeout(300)
            p.locator('dialog.qb-dlg').screenshot(path=f'{OUT}/addq-{lang}-{width}.png')
            p.check('dialog.qb-dlg input[name=sj][value=fiz]'); p.select_option('dialog.qb-dlg select[name=st]', 'both'); p.fill('dialog.qb-dlg input[name=n]', '500'); dlg_ok(p)
            expect(calls(p, 'qb_ai_queue')[-1:] == [{'p_model': 'sample-model:9b', 'p_subjects': ['ma', 'fiz'], 'p_status': ['ok', 'draft'], 'p_lang': None, 'p_limit': 500, 'p_max_tokens': 12000, 'p_redo': False}], f'{L}: queue {calls(p, "qb_ai_queue")[-1:]}')
            # chat with the local AI has its own tab #chat (21 Dec 2026): not on the AI tab any more
            expect(p.locator('#achCard, #aclCard').count() == 0, f'{L}: chat or Claude card still on the AI tab')
            p.evaluate("location.hash = '#chat'"); p.wait_for_timeout(700)
            expect(p.locator('#achCard').count() == 1 and p.locator('#achCard').evaluate('e => e.open') and p.locator('#tabs a[href="#chat"].on').count() == 1, f'{L}: chat tab')
            p.fill('#achT', 'Salem, qalaysań?'); p.check('#achTh'); p.press('#achT', 'Enter'); p.wait_for_timeout(600)
            sent = calls(p, 'qb_ai_chat_send')
            expect(sent[-1:] and sent[-1]['p_text'] == 'Salem, qalaysań?' and sent[-1]['p_think'] is True and sent[-1]['p_model'], f'{L}: chat send {sent[-1:]}')
            expect(p.locator('.qb-ach-m.me').count() == 1 and '<b>hi</b>' in p.inner_text('.qb-ach-m.ai') and p.locator('.qb-ach-m.ai b').count() == 0, f'{L}: chat answer shown as text')
            # tappable question number, action card for a known action only, question window
            expect(p.locator('.qb-ach-qn[data-q="4021"]').count() == 1 and p.locator('.qb-ach-act [data-act]').count() == 1 and '[[do rm_rf all]]' in p.inner_text('.qb-ach-m.ai'), f'{L}: answer formatting')
            p.locator('#achCard').screenshot(path=f'{OUT}/chat-{lang}-{width}.png')
            js_click(p, '.qb-ach-act [data-act]'); p.wait_for_timeout(400)
            expect(calls(p, 'qb_tag_add')[-1:] == [{'p_subject': 'fiz', 'p_n': 500}] and calls(p, 'qb_tag_pause')[-1:] == [{'p_on': True}] and p.locator('.qb-ach-act.did').count() == 1, f'{L}: action ran {calls(p, "qb_tag_add")[-1:]}')
            js_click(p, '.qb-ach-qn[data-q="4021"]'); p.wait_for_timeout(400)
            expect(p.locator('dialog.qb-ach-qd').count() == 1 and 'Sample topic' in p.inner_text('dialog.qb-ach-qd') and p.locator('dialog.qb-ach-qd i').count() == 0, f'{L}: question window')
            js_click(p, 'dialog.qb-ach-qd [data-st="ok"]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_set')[-1:] == [{'p_ids': [4021], 'p_status': 'ok'}] and p.locator('dialog.qb-ach-qd').count() == 0, f'{L}: approve from the window {calls(p, "qb_set")[-1:]}')
            n0 = len(calls(p, 'qb_ai_chat_send')); js_click(p, '[data-quick="0"]'); p.wait_for_timeout(400)
            expect(len(calls(p, 'qb_ai_chat_send')) == n0 + 1, f'{L}: quick question sent')
            p.fill('#achT', 'half-written'); p.evaluate('viewAiChat()'); p.wait_for_timeout(500)
            expect(p.input_value('#achT') == 'half-written' and p.locator('#achCard').count() == 1, f'{L}: chat kept over a redraw')
            js_click(p, '#achClr'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_ai_chat_clear') and p.locator('.qb-ach-m').count() == 0, f'{L}: chat cleared')
            p.fill('#achT', ''); p.evaluate("window.__TAGON = false; location.hash = '#ai'"); p.wait_for_timeout(700)
            # topic tagging lives in the same queue card and the same "Add work" dialog
            expect(p.locator('.qb-ai-tagq').count() == 1 and '60 / 300' in p.inner_text('.qb-ai-tagq'), f'{L}: tagging row in the queue')
            js_click(p, '#aiTagOn'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_tag_pause')[-1:] == [{'p_on': True}], f'{L}: tagging on from the AI tab')
            js_click(p, '#aiTagClr'); p.wait_for_timeout(200)
            expect(not calls(p, 'qb_tag_clear'), f'{L}: queue cleared without asking')
            js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_tag_clear') == [{}], f'{L}: clear the tag queue {calls(p, "qb_tag_clear")}')
            n0 = len(calls(p, 'qb_ai_queue'))
            js_click(p, '#aiAddQ'); p.wait_for_timeout(200)
            p.check('dialog.qb-dlg input[name=kind][value=tag]'); p.wait_for_timeout(100)
            expect(p.locator('dialog.qb-dlg .qb-ai-only-check').first.is_hidden() and p.locator('dialog.qb-dlg .qb-ai-only-tag').is_visible(), f'{L}: tag fields shown, check fields hidden')
            p.check('dialog.qb-dlg input[name=sj][value=fiz]'); p.select_option('dialog.qb-dlg select[name=tn]', '1000'); dlg_ok(p)
            expect(calls(p, 'qb_tag_add')[-2:] == [{'p_subject': 'ma', 'p_n': 500}, {'p_subject': 'fiz', 'p_n': 500}] and len(calls(p, 'qb_ai_queue')) == n0, f'{L}: tag work added {calls(p, "qb_tag_add")[-2:]}')
            # difficulty rating (sql/170): its own row in the queue card and a third kind in "Add work"
            expect(p.locator('.qb-ai-rateq').count() == 1 and '50 / 300' in p.inner_text('.qb-ai-rateq') and '30%' in p.inner_text('.qb-ai-rateq'), f'{L}: difficulty row in the queue')
            js_click(p, '#aiRateOn'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_rate_pause')[-1:] == [{'p_on': True}], f'{L}: rating on from the AI tab')
            js_click(p, '#aiRateClr'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_rate_clear') == [{}], f'{L}: clear the rating queue')
            p.evaluate("localStorage.removeItem('qb-aq-last')")   # the last choices come back (bank-ai-addq.js); start clean here
            js_click(p, '#aiAddQ'); p.wait_for_timeout(200)
            p.check('dialog.qb-dlg input[name=kind][value=rate]'); p.wait_for_timeout(100)
            expect(p.locator('dialog.qb-dlg .qb-ai-only-raten').is_visible() and p.locator('dialog.qb-dlg .qb-ai-only-tagn').is_hidden() and p.locator('dialog.qb-dlg .qb-ai-only-check').first.is_hidden(), f'{L}: rate fields shown')
            p.select_option('dialog.qb-dlg select[name=tn]', '200'); dlg_ok(p)
            expect(calls(p, 'qb_rate_add')[-1:] == [{'p_subject': 'ma', 'p_n': 200}] and calls(p, 'qb_rate_pause')[-1:] == [{'p_on': True}] and len(calls(p, 'qb_ai_queue')) == n0, f'{L}: rating work added {calls(p, "qb_rate_add")[-1:]}')
            js_click(p, '[data-qa=none]'); p.wait_for_timeout(200); dlg_ok(p)
            expect(calls(p, 'qb_ai_retry')[-1:] == [{'p_kind': 'none', 'p_model': 'sample-model:9b', 'p_max_tokens': 20000}], f'{L}: retry {calls(p, "qb_ai_retry")[-1:]}')
            js_click(p, '[data-qa=cancel]'); p.wait_for_timeout(200); js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_cancel')[-1:] == [{'p_model': 'sample-model:9b'}], f'{L}: empty the queue')
            # automatic check: switched on with the model of the computers
            expect(p.locator('.qb-ai-auto:not(.on)').count() == 1, f'{L}: automatic check box')
            expect('2' in p.inner_text('.qb-ai-auto'), f'{L}: retries in 24 h not shown')
            js_click(p, '#aiAuto'); p.wait_for_timeout(200); check(p, errs, f'auto dialog {L}'); p.check('dialog.qb-dlg input[name=on]'); p.check('dialog.qb-dlg input[name=dg]'); p.check('dialog.qb-dlg input[name=wt]')
            expect(p.is_checked('dialog.qb-dlg input[name=rt]'), f'{L}: retry box should start ticked'); p.uncheck('dialog.qb-dlg input[name=rt]'); dlg_ok(p)
            expect(calls(p, 'qb_ai_retry_set')[-1:] == [{'p_on': False}], f'{L}: retry switch {calls(p, "qb_ai_retry_set")[-1:]}')
            expect(calls(p, 'qb_ai_watch_set')[-1:] == [{'p_on': True}], f'{L}: stop/finished notice {calls(p, "qb_ai_watch_set")[-1:]}')
            expect(calls(p, 'qb_ai_digest_set')[-1:] == [{'p_on': True}], f'{L}: daily notice {calls(p, "qb_ai_digest_set")[-1:]}')
            expect(calls(p, 'qb_ai_auto_set')[-1:] == [{'p_model': 'sample-model:9b', 'p_tokens': 12000}], f'{L}: switch on {calls(p, "qb_ai_auto_set")[-1:]}')
            expect(not calls(p, 'qb_ai_judge_set'), f'{L}: judge set without being asked')
            # second opinion: the same model as the automatic check is refused in the page, another one is sent with the open questions
            js_click(p, '#aiAuto'); p.wait_for_timeout(200); p.check('dialog.qb-dlg input[name=on]'); p.check('dialog.qb-dlg input[name=jd]')
            p.fill('dialog.qb-dlg input[name=jm]', 'sample-model:9b'); dlg_ok(p)
            expect(not calls(p, 'qb_ai_judge_set') and p.is_visible('dialog.qb-dlg .ask-err'), f'{L}: the same model was sent as the judge')
            p.fill('dialog.qb-dlg input[name=jm]', 'judge-model:14b'); dlg_ok(p); p.wait_for_timeout(250); check(p, errs, f'judge {L}')
            expect(calls(p, 'qb_ai_judge_set')[-1:] == [{'p_model': 'judge-model:14b', 'p_tokens': 16000, 'p_backlog': True}], f'{L}: judge {calls(p, "qb_ai_judge_set")[-1:]}')
            # text problems (sql/137): chip with the number, cards with reasons, "fine", "open in the bank"
            expect(p.locator('[data-k=text]').count() == 1 and '4' in p.inner_text('[data-k=text]'), f'{L}: text problems chip')
            js_click(p, '[data-k=text]'); p.wait_for_timeout(300); check(p, errs, f'text {L}')
            expect(calls(p, 'qb_text_list')[-1] == {'p_kind': 'open', 'p_subject': None, 'p_limit': 30, 'p_offset': 0}, f'{L}: text list call {calls(p, "qb_text_list")[-1:]}')
            expect(p.locator('.qb-at-c').count() == 2 and p.locator('.qb-at-c[data-id="501"] .qb-at-why li').count() == 2 and p.locator('.qb-at-c[data-id="501"] .qb-at-ai').count() == 1
                   and p.locator('.qb-at-c b b').count() == 0, f'{L}: text cards (unknown codes hidden, text escaped)')
            p.screenshot(path=f'{OUT}/text-{lang}-{width}.png', full_page=width > 400)
            js_click(p, '.qb-at-c[data-id="502"] [data-at=ok]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_text_ok')[-1:] == [{'p_id': 502, 'p_undo': False}] and not p.locator('.qb-at-c[data-id="502"]').count() and '3' in p.inner_text('[data-k=text]'), f'{L}: text is fine')
            js_click(p, '#atFine'); p.wait_for_timeout(300); expect(calls(p, 'qb_text_list')[-1]['p_kind'] == 'fine', f'{L}: fine list')
            js_click(p, '#atFine'); p.wait_for_timeout(300)
            js_click(p, '.qb-at-c[data-id="501"] [data-at=edit]'); p.wait_for_timeout(500)
            expect(p.evaluate('location.hash') in ('', '#') and p.evaluate('F.q') == '501' and p.evaluate('F.subject') == 'ma' and p.evaluate('F.level') == 'b', f'{L}: open in the bank')
            p.evaluate("location.hash = '#ai'"); p.wait_for_timeout(400); js_click(p, '[data-k=open]'); p.wait_for_timeout(300)
            # reviewed list: undo
            js_click(p, '[data-k=reviewed]'); p.wait_for_timeout(300); check(p, errs, f'reviewed {L}')
            expect(p.locator('[data-rv=undo]').count() == 30 and p.locator('[data-rv=fix]').count() == 0, f'{L}: reviewed cards')
            js_click(p, '.qb-ai-c [data-rv=undo]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_ai_review')[-1]['p_action'] == 'undo', f'{L}: undo')
            p.select_option('#aiSj', 'ma'); p.wait_for_timeout(300); expect(calls(p, 'qb_ai_list')[-1]['p_subject'] == 'ma', f'{L}: subject filter')
            check(p, errs, f'end {L}'); ctx.close()
        ctx, p, errs = open_page(br, lang, 'teacher', 360); check(p, errs, f'teacher {lang}')
        expect(p.locator('#tabs a').count() == 4 and not calls(p, 'qb_ai_overview') and calls(p, 'qb_ai_mine'), f'{lang}: teacher tabs / calls')
        expect(p.locator('#qbAa [data-aa-open]').count() == 1 and not p.locator('#qbAa a[href="ai-worker.html"]').count(), f'{lang}: a teacher gets the Home Screen card, not the phone-worker link')
        js_click(p, '#qbAa [data-aa-hide]'); p.wait_for_timeout(100)
        expect(not p.locator('#qbAa').count() and p.evaluate("localStorage.getItem('qb-aa-hide')") == '1', f'{lang}: closing the card hides it')
        expect(not p.locator('#aiAddW, #aiAddQ, [data-wa], [data-k=agree], .qb-ai-tagq, #achCard').count() and p.locator('.qb-ai-t tbody tr').count() == 1, f'{lang}: a teacher sees admin controls')
        js_click(p, '.qb-ai-c [data-rv=ok]'); p.wait_for_timeout(250)
        expect(len(calls(p, 'qb_ai_review')) == 1, f'{lang}: a teacher cannot review')
        p.screenshot(path=f'{OUT}/teacher-{lang}.png'); ctx.close()
    br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS'); sys.exit(1 if problems else 0)
