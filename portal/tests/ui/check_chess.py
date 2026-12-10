"""Chess page (games/chess/, _src/chess.py + _src/chess_app.js) on the BUILT site, in headless Chrome.
Checks: board and pieces in 4 languages at 360/1280 px, a game against the computer (move, answer, take back, hint,
looking back through the moves), pawn promotion, two players on one device (fool's mate), and ONLINE play between
two signed-in students in two browser windows against a small stand-in for the database (lobby, challenge, accept,
moves arriving, clocks, checkmate confirmed by both browsers, rating change, leaderboard, history, admin list).
Invented names only. Run `python3 _src/build.py` first. Usage: python3 portal/tests/ui/check_chess.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('KQ_ROOT') or os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-chess'
os.makedirs(OUT, exist_ok=True)
problems = []
def expect(c, m):
    if not c: problems.append(m)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

# ---------- a small stand-in for portal/sql/72-chess.sql ----------
PEOPLE = {'s1': ('Aq Oyınshı', '9-A', 'student'), 's2': ('Qara Oyınshı', '10-B', 'student'), 'a1': ('Admin Mısal', None, 'admin')}
DB = {'games': {}, 'players': {}, 'n': 0, 'calls': []}
def who(u):
    if not u: return None
    n, c, r = PEOPLE[u]; pl = DB['players'].setdefault(u, {'rating': 1200, 'games': 0, 'w': 0, 'd': 0, 'l': 0})
    return {'id': u, 'name': n, 'cls': c if r == 'student' else r, 'rating': pl['rating'], 'games': pl['games']}
def row(g):
    spent = int((time.time() - g['turn_at']) * 1000) if g['status'] == 'live' else 0
    return {'id': g['id'], 'status': g['status'], 'host': g['host'], 'host_color': g['color'], 'invited': g['invited'], 'white': who(g['white']), 'black': who(g['black']),
            'host_who': who(g['host']), 'base': g['base'], 'inc': g['inc'], 'rated': g['rated'], 'moves': ' '.join(g['moves']), 'ply': len(g['moves']), 'w_ms': g['w_ms'], 'b_ms': g['b_ms'],
            'spent': spent, 'draw_by': g['draw_by'], 'result': g['result'], 'reason': g['reason'], 'w_rating': 1200, 'b_rating': 1200, 'w_delta': g['wd'], 'b_delta': g['bd'], 'started_at': None, 'ended_at': None}
def finish(g, result, reason):
    if g['status'] != 'live': return
    g.update(status='done', result=result, reason=reason, draw_by=None)
    sw = {'1-0': 1, '0-1': 0}.get(result, 0.5); g['wd'] = round(40 * (sw - 0.5)); g['bd'] = -g['wd']
    for u, s, d in ((g['white'], sw, g['wd']), (g['black'], 1 - sw, g['bd'])):
        pl = DB['players'][u]; pl['rating'] += d; pl['games'] += 1; pl['w' if s == 1 else 'l' if s == 0 else 'd'] += 1
def rpc(name, a, u):
    DB['calls'].append((name, u))
    G = DB['games']; g = G.get(a.get('p_id'))
    if name == 'chess_top':
        rows = [dict(who(x), wins=p['w'], draws=p['d'], losses=p['l'], pts=p['w'] + p['d'] / 2, delta=p['rating'] - 1200) for x, p in DB['players'].items() if p['games']]
        return sorted(rows, key=lambda r: -r['rating'])
    if name == 'chess_top_classes': return [{'cls': '10-B', 'players': 1, 'games': 1, 'pts': 1, 'best': 1220}, {'cls': '9-A', 'players': 1, 'games': 1, 'pts': 0, 'best': 1180}]
    if not u: return ('err', 'not_member')
    if name == 'chess_lobby':
        me = who(u); pl = DB['players'][u]
        me.update(blocked=False, admin=PEOPLE[u][2] == 'admin', rank=1, record={'w': pl['w'], 'd': pl['d'], 'l': pl['l'], 'peak': pl['rating']})
        mine = [x['id'] for x in G.values() if x['status'] == 'live' and u in (x['white'], x['black'])]
        return {'me': me, 'mine': mine[0] if mine else None,
                'open': [{'id': x['id'], 'who': who(x['host']), 'base': x['base'], 'inc': x['inc'], 'rated': x['rated'], 'color': x['color'], 'mine': x['host'] == u, 'for_me': x['invited'] == u, 'invited': who(x['invited']) if x['host'] == u else None}
                         for x in G.values() if x['status'] == 'open' and x['invited'] in (None, u) or x['status'] == 'open' and x['host'] == u],
                'live': [{'id': x['id'], 'white': who(x['white']), 'black': who(x['black']), 'base': x['base'], 'inc': x['inc'], 'ply': len(x['moves']), 'rated': x['rated']} for x in G.values() if x['status'] == 'live']}
    if name == 'chess_new':
        DB['n'] += 1; gid = '00000000-0000-4000-8000-%012d' % DB['n']
        G[gid] = dict(id=gid, host=u, color=a['p_color'], invited=a.get('p_invite'), white=None, black=None, base=a['p_base'], inc=a['p_inc'], rated=a['p_rated'], status='open', moves=[],
                      w_ms=None, b_ms=None, turn_at=0, draw_by=None, result=None, reason=None, wd=0, bd=0, claims={})
        return gid
    if name == 'chess_find': return [who(x) for x in PEOPLE if x != u and a['p_q'].lower() in PEOPLE[x][0].lower()]
    if name == 'chess_history':
        return [{'id': x['id'], 'at': '2026-12-10T10:00:00Z', 'white': x['white'] == u, 'opp': who(x['black'] if x['white'] == u else x['white']), 'result': x['result'], 'reason': x['reason'],
                 'delta': x['wd'] if x['white'] == u else x['bd'], 'ply': len(x['moves']), 'base': x['base'], 'inc': x['inc'], 'rated': x['rated']} for x in G.values() if x['status'] == 'done' and u in (x['white'], x['black'])]
    if name == 'chess_admin_data':
        return {'games': [{'id': x['id'], 'status': x['status'], 'white': who(x['white']), 'black': who(x['black']), 'result': x['result'], 'reason': x['reason'], 'rated': x['rated'], 'ply': len(x['moves']),
                           'w_delta': x['wd'], 'b_delta': x['bd'], 'at': None, 'reported_by': None} for x in G.values() if x['status'] != 'open'], 'blocked': []}
    if not g: return None if name == 'chess_game' else ('err', 'gone')
    if name == 'chess_game': return row(g)
    if name == 'chess_cancel': G.pop(g['id'], None); return None
    if name == 'chess_join':
        if g['status'] != 'open': return ('err', 'gone')
        w, b = (g['host'], u) if g['color'] != 'b' else (u, g['host'])
        g.update(white=w, black=b, status='live', w_ms=g['base'] * 1000, b_ms=g['base'] * 1000, turn_at=time.time()); return row(g)
    if name == 'chess_move':
        side = len(g['moves']) % 2
        if g['status'] != 'live': return row(g)
        if a['p_ply'] != len(g['moves']) or u != (g['white'], g['black'])[side]: return ('err', 'not_your_turn')
        k = 'b_ms' if side else 'w_ms'; g[k] = g[k] - int((time.time() - g['turn_at']) * 1000) + g['inc'] * 1000
        g['moves'].append(a['p_uci']); g['turn_at'] = time.time(); g['draw_by'] = None; return row(g)
    if name == 'chess_claim':
        v = a['p_result'] + '|' + a['p_reason']; mine_lost = (u == g['white'] and a['p_result'] == '0-1') or (u == g['black'] and a['p_result'] == '1-0')
        other = g['black'] if u == g['white'] else g['white']
        if mine_lost or g['claims'].get(other) == v: finish(g, a['p_result'], a['p_reason'])
        else: g['claims'][u] = v
        return row(g)
    if name == 'chess_resign': finish(g, '0-1' if u == g['white'] else '1-0', 'resign'); return row(g)
    if name == 'chess_draw':
        my = 'w' if u == g['white'] else 'b'
        if a['p_do'] in ('offer', 'accept') and g['draw_by'] and g['draw_by'] != my: finish(g, '1/2-1/2', 'agreed')
        elif a['p_do'] == 'offer': g['draw_by'] = my
        elif a['p_do'] == 'decline': g['draw_by'] = None
        return row(g)
    return ('err', 'unknown ' + name)
def on_rpc(route):
    name = route.request.url.split('/rpc/')[-1]; body = json.loads(route.request.post_data or '{}')
    tok = (route.request.headers.get('authorization') or '').replace('Bearer ', ''); u = tok[4:] if tok.startswith('tok-') else None
    out = rpc(name, body, u)
    if isinstance(out, tuple): route.fulfill(status=400, body=json.dumps({'message': out[1], 'code': 'P0001'}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    else: route.fulfill(status=200, body=json.dumps(out), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def open_page(br, path, width, user=None, store=None):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/.*'), lambda r: r.abort())             # no live updates here: the page falls back to asking every 2.5 s
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/rest/v1/rpc/.*'), on_rpc)
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/functions/v1/.*'), lambda r: r.fulfill(status=404, body='{}', headers={'Access-Control-Allow-Origin': '*'}))   # referee not deployed
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/auth/.*'), lambda r: r.fulfill(status=500, body='{}', headers={'Access-Control-Allow-Origin': '*'}))
    items = dict(store or {})
    if user:
        items['sb-giktgjvhfsijthmogjna-auth-token'] = json.dumps({'access_token': 'tok-' + user, 'refresh_token': 'r', 'expires_at': int(time.time()) + 36000})
        items['kq-me'] = json.dumps({'id': user, 'role': PEOPLE[user][2], 'name': PEOPLE[user][0]})
    if items: ctx.add_init_script('(function(){var d=' + json.dumps(items) + ';for(var k in d){if(localStorage.getItem(k)===null)localStorage.setItem(k,d[k])}})()')
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(500)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
SQ = lambda n: (ord(n[1]) - 49) * 16 + ord(n[0]) - 97
def tap(p, name):
    el = p.query_selector(f'#czGrid [data-s="{SQ(name)}"]'); el.evaluate('e => e.scrollIntoView({block: "center", behavior: "instant"})'); b = el.bounding_box(); p.mouse.click(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2)
def mv(p, a, b): tap(p, a); p.wait_for_timeout(80); tap(p, b); p.wait_for_timeout(120)
st = lambda p: p.evaluate('(() => { const s = CZ.state(); return {mode: s.mode, moves: s.moves, over: s.over, result: s.result, thinking: s.thinking, orient: s.orient} })()')
def wait_for(p, js, ms=6000):
    try: p.wait_for_function(js, timeout=ms); return True
    except Exception: return False

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # 1. every language, phone and desktop: board, a move against the computer, take back, hint, looking back
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, pre + 'games/chess/', width); lab = f'{lang} {width}'
            expect(len(p.query_selector_all('#czGrid .cz-sq')) == 64 and len(p.query_selector_all('#czGrid svg')) == 32, f'{lab}: board or pieces missing')
            expect(p.inner_text('#czStatus').strip() != '' and p.inner_text('#czPai h3').strip() != '', f'{lab}: no status / panel text')
            tap(p, 'e2'); p.wait_for_timeout(100)
            expect(len(p.query_selector_all('#czGrid .tg')) == 2, f'{lab}: the pawn on e2 should show 2 squares to go to')
            tap(p, 'e4')
            expect(wait_for(p, 'CZ.state().moves.split(" ").length === 2 && !CZ.state().thinking'), f'{lab}: the computer did not answer ({st(p)})')
            p.screenshot(path=f'{OUT}/ai-{lang}-{width}.png')
            p.click('#czPrev'); p.wait_for_timeout(100)
            expect(len(p.query_selector_all('#czGrid svg')) == 32 and '👀' in p.inner_text('#czStatus'), f'{lab}: looking back one move does not work')
            tap(p, 'd2'); expect(len(p.query_selector_all('#czGrid .tg')) == 0, f'{lab}: pieces can be moved while looking at an old position')
            p.click('#czLast'); p.click('#czHint')
            expect(wait_for(p, 'document.querySelectorAll("#czGrid .hnt").length === 2', 4000), f'{lab}: the hint did not light up two squares')
            p.click('#czUndo'); p.wait_for_timeout(200)
            expect(st(p)['moves'] == '', f'{lab}: take back should return to the start ({st(p)})')
            p.click('#czFlip'); p.wait_for_timeout(100)
            expect(p.query_selector('#czGrid .cz-sq').get_attribute('data-s') == '7', f'{lab}: flipping the board')
            check(p, errs, lab); ctx.close()
    # 2. the saved game comes back after a reload; drag and drop; playing Black
    ctx, p, errs = open_page(br, 'en/games/chess/', 1280)
    p.evaluate('document.getElementById("czGrid").scrollIntoView({block: "center", behavior: "instant"})')
    a = p.query_selector(f'#czGrid [data-s="{SQ("g1")}"]').bounding_box(); b = p.query_selector(f'#czGrid [data-s="{SQ("f3")}"]').bounding_box()
    p.mouse.move(a['x'] + 30, a['y'] + 30); p.mouse.down(); p.mouse.move(a['x'] + 10, a['y'] - 40, steps=4); p.mouse.move(b['x'] + 30, b['y'] + 30, steps=4); p.mouse.up()
    expect(wait_for(p, 'CZ.state().moves.split(" ").length === 2 && !CZ.state().thinking') and st(p)['moves'].startswith('g1f3'), f'drag and drop Ng1-f3 failed ({st(p)})')
    saved = st(p)['moves']; p.reload(); p.wait_for_timeout(500)
    expect(st(p)['moves'] == saved, 'the game against the computer is not kept after a reload')
    p.click('#czCol [data-col="b"]'); p.once('dialog', lambda d: d.accept()); p.click('#czNew')
    expect(wait_for(p, 'CZ.state().my === 1 && CZ.state().orient === 1 && CZ.state().moves.split(" ").length === 1 && !CZ.state().thinking'), f'playing Black: the computer should open ({st(p)})')
    check(p, errs, 'reload/drag/black'); ctx.close()
    # 3. two players: promotion to a knight, then fool's mate
    ctx, p, errs = open_page(br, 'en/games/chess/', 360, store={'cz_mode': '"two"', 'cz_two_v1': json.dumps({'m': 'a2a4 b7b5 a4b5 a7a6 b5a6 c8b7 a6b7 b8c6'})})
    p.uncheck('#czAuto'); p.wait_for_timeout(100)
    mv(p, 'b7', 'a8')
    expect(p.query_selector('#czPromo') is not None, 'promotion: no choice of pieces shown')
    p.screenshot(path=f'{OUT}/promotion-360.png')
    p.click('#czPromo [data-pr="2"]'); p.wait_for_timeout(150)
    expect(st(p)['moves'].endswith('b7a8n') and '♞' in p.inner_text('#czMoves'), f'promotion to a knight failed ({st(p)})')
    p.once('dialog', lambda d: d.accept()); p.click('#czNew2'); p.wait_for_timeout(150)
    for a_, b_ in (('f2', 'f3'), ('e7', 'e5'), ('g2', 'g4'), ('d8', 'h4')): mv(p, a_, b_)
    s = st(p); expect(s['over'] and s['result'] == '0-1' and 'Black wins' in p.inner_text('#czEnd'), f"two players: fool's mate should end the game ({s})")
    tap(p, 'a2'); expect(len(p.query_selector_all('#czGrid .tg')) == 0, 'two players: moves are still possible after checkmate')
    p.screenshot(path=f'{OUT}/two-mate-360.png'); check(p, errs, 'two players'); ctx.close()
    # 4. online, not signed in
    ctx, p, errs = open_page(br, 'en/games/chess/', 360); p.click('.cz-mode[data-mode="on"]'); p.wait_for_timeout(200)
    href = p.get_attribute('#czOn a.cz-b', 'href') or ''
    expect('/portal/index.html' in href and 'next=' in href, f'online without an account: no sign-in link ({href})')
    check(p, errs, 'online signed out'); ctx.close()
    # 5. online: two students in two windows
    c1, p1, e1 = open_page(br, 'en/games/chess/', 1280, user='s1', store={'cz_mode': '"on"'})
    c2, p2, e2 = open_page(br, 'en/games/chess/', 360, user='s2', store={'cz_mode': '"on"'})
    expect(wait_for(p1, 'document.querySelector("#czOn .cz-me")') and '1200' in p1.inner_text('#czOn'), 'online: the lobby did not show my rating')
    p1.click('#czOn [data-act="oc"][data-c="w"]'); p1.click('#czOn [data-act="create"]')
    expect(wait_for(p1, 'document.querySelector("#czOn [data-act=copy]")'), 'online: after creating a game there is no invite link button')
    expect(wait_for(p2, 'document.querySelector("#czOn [data-act=join]")', 8000), 'online: the second student does not see the open challenge')
    p2.screenshot(path=f'{OUT}/online-lobby-360.png')
    p2.click('#czOn [data-act="join"]')
    expect(wait_for(p2, 'CZ.state().on.st && CZ.state().on.st.status === "live" && CZ.state().orient === 1'), 'online: the game did not start for the student who accepted (Black at the bottom)')
    expect(wait_for(p1, 'CZ.state().on.st && CZ.state().on.st.status === "live"', 8000), 'online: the game did not start for the host')
    expect('Aq Oyınshı' in p2.inner_text('#czPT') and 'Qara Oyınshı' in p2.inner_text('#czPB') and p2.is_visible('#czPT .cz-clock'), 'online: names or clocks missing')
    tap(p2, 'e7'); expect(len(p2.query_selector_all('#czGrid .tg')) == 0, 'online: Black can move before White')
    for pg, other, a_, b_, n in ((p1, p2, 'f2', 'f3', 1), (p2, p1, 'e7', 'e5', 2), (p1, p2, 'g2', 'g4', 3)):
        mv(pg, a_, b_)
        expect(wait_for(other, f'CZ.state().moves.split(" ").filter(Boolean).length === {n}', 8000), f'online: move {n} did not arrive in the other window')
    p1.screenshot(path=f'{OUT}/online-game-1280.png'); p2.screenshot(path=f'{OUT}/online-game-360.png')
    expect(p1.query_selector('#czOn [data-act="resign"]') is not None and p1.query_selector('#czOn [data-act="draw"]') is not None, 'online: resign / draw buttons missing')
    mv(p2, 'd8', 'h4')
    ok1 = wait_for(p1, 'CZ.state().on.st && CZ.state().on.st.status === "done"', 10000); ok2 = wait_for(p2, 'CZ.state().on.st && CZ.state().on.st.status === "done"', 10000)
    expect(ok1 and ok2, f'online: checkmate was not confirmed in both windows ({ok1}, {ok2})')
    expect('You won' in p2.inner_text('#czEnd') and '+20' in p2.inner_text('#czEnd'), 'online: the winner should see "You won" and +20')
    expect('You lost' in p1.inner_text('#czEnd') and '-20' in p1.inner_text('#czEnd'), 'online: the loser should see the loss and -20')
    expect(any(c[0] == 'chess_claim' for c in DB['calls']), 'online: with the referee away, the browsers should report the ending themselves')
    p1.screenshot(path=f'{OUT}/online-end-1280.png'); p2.screenshot(path=f'{OUT}/online-end-360.png')
    expect(wait_for(p2, 'document.querySelector("#czLbBox tr.me")', 5000) and 'Qara Oyınshı' in p2.inner_text('#czLbBox tbody tr'), 'online: the leaderboard should show the winner first, marked as me')
    p2.click('#czLbTabs [data-lb="class"]'); expect(wait_for(p2, 'document.querySelector("#czLbBox").innerText.includes("10-B")', 4000), 'leaderboard: classes tab is empty')
    expect(p1.query_selector('#czOn [data-act="rematch"]') is not None, 'online: no rematch button after the game')
    p1.click('#czOn [data-act="lobby"]'); expect(wait_for(p1, 'document.querySelector("#czOn [data-act=hist]")'), 'online: back to the lobby failed')
    p1.click('#czOn [data-act="hist"]'); expect(wait_for(p1, 'document.querySelector("#czHist li")') and 'Qara Oyınshı' in p1.inner_text('#czHist'), 'online: my finished game is not listed')
    p1.fill('#czFind', 'qara'); expect(wait_for(p1, 'document.querySelector("#czFound [data-act=invite]")', 4000), 'online: finding a schoolmate by name')
    p1.click('#czFound [data-act="invite"]')
    expect(wait_for(p2.click('#czOn [data-act="lobby"]') or p2, 'document.querySelector("#czOn [data-act=decl]")', 9000), 'online: a personal challenge does not show for the invited student')
    p2.screenshot(path=f'{OUT}/online-challenged-360.png')
    check(p1, e1, 'online host'); check(p2, e2, 'online guest'); c1.close(); c2.close()
    # 6. admin sees the games
    ctx, p, errs = open_page(br, 'en/games/chess/', 1280, user='a1', store={'cz_mode': '"on"'})
    expect(wait_for(p, 'document.querySelector("#czOn [data-act=admin]")'), 'admin: no admin button in the lobby'); p.click('#czOn [data-act="admin"]')
    expect(wait_for(p, 'document.querySelector("#czAdmin [data-act=void]")') and 'Aq Oyınshı' in p.inner_text('#czAdmin'), 'admin: the finished game is not listed')
    p.screenshot(path=f'{OUT}/admin-1280.png'); check(p, errs, 'admin'); ctx.close()
    # 7. the Games page has the card
    ctx, p, errs = open_page(br, 'en/games/', 1280)
    expect(p.query_selector('a.gmcard[href$="chess/"]') is not None, 'the Games page has no chess card'); ctx.close()
    br.close()

if problems:
    print('FAIL'); [print(' -', x) for x in problems]; sys.exit(1)
print(f'PASS  chess page: computer, promotion, two players, online game between two students, leaderboard, admin (screenshots: {OUT})')
