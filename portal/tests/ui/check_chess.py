"""Chess page (games/chess/, _src/chess.py + _src/chess_app.js) on the BUILT site, in headless Chrome.
Checks: board and pieces in 4 languages at 360/1280 px, a game against the computer (move, answer, take back, hint,
looking back through the moves), pawn promotion, two players on one device (fool's mate), and ONLINE play between
two signed-in students in two browser windows against a small stand-in for the database (lobby, challenge, accept,
moves arriving, clocks, checkmate confirmed by both browsers, rating change, leaderboard, history, admin list),
the daily puzzle (visitor and member), the lessons in 4 languages, the game review and a tournament (create, join, pairing).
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
            'spent': spent, 'draw_by': g['draw_by'], 'result': g['result'], 'reason': g['reason'], 'w_rating': 1200, 'b_rating': 1200, 'w_delta': g['wd'], 'b_delta': g['bd'], 'started_at': None, 'ended_at': None, 'tour': g.get('tour')}
def finish(g, result, reason):
    if g['status'] != 'live': return
    g.update(status='done', result=result, reason=reason, draw_by=None)
    sw = {'1-0': 1, '0-1': 0}.get(result, 0.5); g['wd'] = round(40 * (sw - 0.5)); g['bd'] = -g['wd']
    for u, s, d in ((g['white'], sw, g['wd']), (g['black'], 1 - sw, g['bd'])):
        pl = DB['players'][u]; pl['rating'] += d; pl['games'] += 1; pl['w' if s == 1 else 'l' if s == 0 else 'd'] += 1
        if g.get('tour'): tp = TOUR[g['tour']]['pl'][u]; tp['score'] += s; tp['games'] += 1; tp['wins'] += int(s == 1)
# daily puzzle (portal/sql/73): one real mate in 2, the same every day
PUZ = {'fen': '4kr2/1b6/rpn2Q2/p5B1/P3p3/2P5/R2KP3/6R1 w - - 1 53', 'sol': 'f6e6 c6e7 e6e7'.split(), 'today': '2026-12-10', 'runs': {}}
PZ_RPC = ('chess_puzzle', 'chess_puzzle_move', 'chess_puzzle_show', 'chess_puzzle_top')
def puzzle_rpc(name, a, u):
    day = a.get('p_day') or PUZ['today']; member = bool(u)
    if name == 'chess_puzzle_top':
        return [{'id': x, 'name': PEOPLE[x][0], 'cls': PEOPLE[x][1] or PEOPLE[x][2], 'pts': 3 if r['mistakes'] == 0 else 2, 'solved': 1, 'clean': int(r['mistakes'] == 0), 'streak': 1} for x, r in PUZ['runs'].items() if r['solved']]
    r = PUZ['runs'].setdefault(u, {'step': 0, 'mistakes': 0, 'solved': False, 'gave_up': False}) if member and day == PUZ['today'] else None
    if name == 'chess_puzzle':
        mine = None
        if r: mine = dict(r, points=(3 if r['mistakes'] == 0 else 2) if r['solved'] else 0, played=' '.join(PUZ['sol'][:len(PUZ['sol']) if r['solved'] or r['gave_up'] else 2 * r['step']]))
        d0 = (int(day[-2:]) - 7) + 1
        return {'day': day, 'today': PUZ['today'], 'first': '2026-12-07', 'no': d0, 'fen': PUZ['fen'], 'mate': 2, 'mine': mine, 'member': member, 'streak': 1 if r and r['solved'] else 0, 'solvers': 0}
    if name == 'chess_puzzle_show':
        if r and not r['solved']: r['gave_up'] = True
        return ' '.join(PUZ['sol'])
    st = a['p_step']; ok = PUZ['sol'][2 * st] == a['p_uci']; fin = ok and 2 * st + 1 == len(PUZ['sol']); pts = None
    if r and not r['solved'] and not r['gave_up'] and st == r['step']:
        if ok: r['step'] += 1; r['solved'] = fin
        else: r['mistakes'] += 1
        if fin: pts = 3 if r['mistakes'] == 0 else 2
    return {'ok': ok, 'reply': PUZ['sol'][2 * st + 1] if ok and not fin else None, 'done': fin, 'points': pts, 'streak': 1 if pts else None}
# tournaments (portal/sql/73): one arena, pairing of two waiting players
TOUR = {}
def tour_head(t):
    return {'id': t['id'], 'name': t['name'], 'state': 'running', 'starts_at': '2026-12-10T10:00:00Z', 'minutes': t['minutes'], 'base': t['base'], 'inc': t['inc'], 'by': 'Admin Mısal', 'starts_in': 0, 'left': 1500, 'players': len(t['pl'])}
def tour_table(t):
    rows = [{'id': x, 'name': PEOPLE[x][0], 'cls': PEOPLE[x][1] or PEOPLE[x][2], 'score': p['score'], 'games': p['games'], 'wins': p['wins'], 'rating': who(x)['rating'], 'playing': False, 'waiting': p['waiting']} for x, p in t['pl'].items()]
    return sorted(rows, key=lambda r: -r['score'])
def tour_rpc(name, a, u):
    if name == 'chess_tour_public':
        t = next(iter(TOUR.values()), None)
        return dict(tour_head(t), table=tour_table(t), classes=[{'cls': '10-B', 'pts': 1, 'players': 1}]) if t else None
    if not u: return ('err', 'not_member')
    if name == 'chess_tours_list':
        return {'staff': PEOPLE[u][2] != 'student', 'list': [dict(tour_head(t), joined=u in t['pl'], winner=None) for t in TOUR.values()]}
    if name == 'chess_tour_new':
        if PEOPLE[u][2] == 'student': return ('err', 'staff_only')
        tid = '00000000-0000-4000-9000-%012d' % (len(TOUR) + 1)
        TOUR[tid] = {'id': tid, 'name': a['p_name'], 'minutes': a['p_minutes'], 'base': a['p_base'], 'inc': a['p_inc'], 'pl': {}}; return tid
    t = TOUR.get(a.get('p_id'))
    if not t: return ('err', 'gone')
    if name == 'chess_tour_join':
        if a.get('p_on', True): t['pl'].setdefault(u, {'score': 0, 'games': 0, 'wins': 0, 'waiting': False})
        else: t['pl'].pop(u, None)
        return None
    me = t['pl'].get(u)
    if name == 'chess_tour_ready':
        if not me: return ('err', 'not_joined')
        me['waiting'] = bool(a.get('p_on', True))
    live = lambda x: next((g['id'] for g in DB['games'].values() if g['status'] == 'live' and x in (g['white'], g['black'])), None)
    if me and me['waiting'] and not live(u):
        o = next((x for x, p in t['pl'].items() if x != u and p['waiting'] and not live(x)), None)
        if o:
            DB['n'] += 1; gid = '00000000-0000-4000-8000-%012d' % DB['n']
            DB['games'][gid] = dict(id=gid, host=u, color='w', invited=None, white=u, black=o, base=t['base'], inc=t['inc'], rated=True, status='live', moves=[], w_ms=t['base'] * 1000, b_ms=t['base'] * 1000,
                                    turn_at=time.time(), draw_by=None, result=None, reason=None, wd=0, bd=0, claims={}, tour=t['id'])
            me['waiting'] = False; t['pl'][o]['waiting'] = False
    return dict(tour_head(t), mine=PEOPLE[u][2] != 'student', me=dict(me, game=live(u)) if me else None, table=tour_table(t), classes=[], live=[])
def rpc(name, a, u):
    DB['calls'].append((name, u))
    G = DB['games']; g = G.get(a.get('p_id'))
    if name in PZ_RPC: return puzzle_rpc(name, a, u)
    if name.startswith('chess_tour'): return tour_rpc(name, a, u)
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
    # 8. daily puzzle as a visitor: wrong move, right moves, solved; kept on the device
    ctx, p, errs = open_page(br, 'en/games/chess/?puzzle', 360)
    expect(wait_for(p, 'CZ.state().mode === "pz" && document.querySelector("#czPz .cz-pzgoal")'), 'puzzle: did not open from ?puzzle')
    expect('mate in 2' in p.inner_text('#czPz') and 'White to move' in p.inner_text('#czPz'), 'puzzle: the goal line is missing')
    mv(p, 'g1', 'g2'); expect(wait_for(p, 'document.querySelector("#czPz .cz-pzmsg.bad")', 4000), 'puzzle: a wrong move should say so')
    p.wait_for_timeout(700); expect(st(p)['moves'] == '', f'puzzle: the wrong move should be taken back ({st(p)})')
    mv(p, 'f6', 'e6'); expect(wait_for(p, 'CZ.state().moves === "f6e6 c6e7"', 5000), f'puzzle: the defender should answer ({st(p)})')
    mv(p, 'e6', 'e7'); expect(wait_for(p, 'document.querySelector("#czPz .cz-banner.ok")', 5000) and 'Solved' in p.inner_text('#czPz'), 'puzzle: solving it should show "Solved"')
    expect('🔥 1' in p.inner_text('#czPz') and '✅' in p.inner_text('#czTilePz'), 'puzzle: streak 1 and the tile at the top should update')
    p.screenshot(path=f'{OUT}/puzzle-solved-360.png')
    p.reload(); expect(wait_for(p, 'document.querySelector("#czPz .cz-banner.ok")', 5000), 'puzzle: a visitor\'s solved puzzle is not remembered after a reload')
    p.click('#czPz [data-pz="prev"]'); expect(wait_for(p, 'CZ.state().moves === "" && document.querySelector("#czPz [data-pz=today]")', 5000), 'puzzle: the previous day should open as a fresh puzzle')
    check(p, errs, 'puzzle visitor'); ctx.close()
    # 9. daily puzzle as a member: points, leaderboard; another member looks at the answer
    ctx, p, errs = open_page(br, 'en/games/chess/', 1280, user='s1', store={'cz_mode': '"pz"'})
    expect(wait_for(p, 'document.querySelector("#czPz .cz-pzgoal")'), 'puzzle (member): did not load')
    p.screenshot(path=f'{OUT}/puzzle-1280.png')
    mv(p, 'f6', 'e6'); wait_for(p, 'CZ.state().moves === "f6e6 c6e7"', 5000); mv(p, 'e6', 'e7')
    expect(wait_for(p, 'document.querySelector("#czPz .cz-banner.ok")', 5000) and '+3' in p.inner_text('#czPz'), 'puzzle (member): a clean solve should give +3')
    p.click('#czLbTabs [data-lb="pz"]'); expect(wait_for(p, 'document.querySelector("#czLbBox tr.me")', 5000), 'puzzle: the member should be on the puzzle leaderboard')
    check(p, errs, 'puzzle member'); ctx.close()
    ctx, p, errs = open_page(br, 'en/games/chess/', 360, user='s2', store={'cz_mode': '"pz"'})
    wait_for(p, 'document.querySelector("#czPz [data-pz=show]")'); p.once('dialog', lambda d: d.accept()); p.click('#czPz [data-pz="show"]')
    expect(wait_for(p, 'CZ.state().moves === "f6e6 c6e7 e6e7" && document.querySelector("#czPz .cz-banner")', 8000) and 'answer' in p.inner_text('#czPz').lower(), 'puzzle: "show the answer" should play the solution')
    check(p, errs, 'puzzle answer'); ctx.close()
    # 10. lessons: list, a stars task, a find-the-move task with a wrong try, progress kept
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        ctx, p, errs = open_page(br, pre + 'games/chess/?learn', 360); lab = f'lessons {lang}'
        expect(wait_for(p, 'document.querySelectorAll("#czLn .cz-lesson").length === 12'), f'{lab}: 12 lessons should be listed')
        if lang == 'en': p.screenshot(path=f'{OUT}/lessons-360.png', full_page=True)
        p.click('#czLn .cz-lesson'); expect(wait_for(p, 'document.querySelectorAll("#czGrid .mk-star").length === 2'), f'{lab}: the first task should show two stars')
        tap(p, 'h1'); expect(len(p.query_selector_all('#czGrid .tg')) == 0, f'{lab}: only the lesson piece may move')
        mv(p, 'a1', 'a5'); mv(p, 'a5', 'e5')
        expect(wait_for(p, 'document.querySelector("#czLn .cz-banner.ok")', 4000), f'{lab}: collecting the stars should finish the task')
        if lang == 'kaa': p.screenshot(path=f'{OUT}/lesson-rook-kaa-360.png')
        p.click('#czLn [data-ln="next"]'); p.wait_for_timeout(150); p.click('#czLn [data-ln="list"]')
        expect(wait_for(p, 'document.querySelector("#czLn .cz-lesson small").innerText.indexOf("1 / 3") >= 0', 3000), f'{lab}: progress 1 / 3 should show in the list')
        check(p, errs, lab); ctx.close()
    ctx, p, errs = open_page(br, 'en/games/chess/?learn', 1280, store={'cz_learn_v1': json.dumps({'rook': 3, 'bishop': 3, 'queen': 2, 'knight': 3, 'king': 2, 'pawn': 3, 'value': 2, 'check': 4})})
    p.click('#czLn .cz-lesson[data-k="8"]'); expect(wait_for(p, 'CZ.state().fen.indexOf("6k1/5ppp") === 0'), 'lessons: the checkmate lesson did not open')
    mv(p, 'a1', 'a7'); expect(wait_for(p, 'document.querySelector("#czLn .cz-pzmsg.bad")', 3000), 'lessons: a wrong move should say so')
    p.wait_for_timeout(1100); mv(p, 'a1', 'a8'); expect(wait_for(p, 'document.querySelector("#czLn .cz-banner.ok")', 3000), 'lessons: Ra8 mate should be accepted')
    p.screenshot(path=f'{OUT}/lesson-mate-1280.png')
    p.click('#czLn [data-ln="list"]'); p.click('#czLn .cz-lesson[data-k="11"]'); wait_for(p, 'CZ.state().fen.indexOf("7k/5Q2/5K2") === 0')
    mv(p, 'f6', 'g6'); expect(wait_for(p, 'document.querySelector("#czLn .cz-pzmsg.bad") && document.querySelector("#czLn .cz-pzmsg.bad").innerText.toLowerCase().indexOf("stalemate") >= 0', 3000), 'lessons: stalemate should get its own warning')
    check(p, errs, 'lessons desktop'); ctx.close()
    # 11. game review of a finished two-player game (fool's mate)
    ctx, p, errs = open_page(br, 'en/games/chess/', 1280, store={'cz_mode': '"two"', 'cz_two_v1': json.dumps({'m': 'f2f3 e7e5 g2g4 d8h4'})})
    expect(wait_for(p, '!document.querySelector("#czRev").hidden && document.querySelector("#czRev [data-rv=go]")'), 'review: no review card after a finished game')
    p.click('#czRev [data-rv="go"]')
    expect(wait_for(p, 'CZX.review.state().res', 20000), 'review: the analysis did not finish')
    rows = p.evaluate('CZX.review.state().res.rows.map(r => r.ply + r.tag)')
    expect('2b' in rows, f'review: 2.g4 should be marked as a blunder ({rows})')
    expect(p.query_selector('#czRev svg.cz-chart') is not None and '%' in p.inner_text('#czRev .cz-acc'), 'review: chart or accuracy missing')
    p.click('#czRev [data-rv="at"][data-ply="2"]'); expect(wait_for(p, 'document.querySelectorAll("#czArr g").length === 2', 3000), 'review: clicking a mistake should draw the two arrows')
    p.screenshot(path=f'{OUT}/review-1280.png')
    check(p, errs, 'review'); ctx.close()
    ctx, p, errs = open_page(br, 'en/games/chess/', 360)
    expect(p.evaluate('document.querySelector("#czRev").hidden'), 'review: must not be offered during a game'); ctx.close()
    # 12. tournament: the admin creates it, two students join, are paired, play; standings
    ca, pa, ea = open_page(br, 'en/games/chess/', 1280, user='a1', store={'cz_mode': '"on"'})
    expect(wait_for(pa, 'document.querySelector("#czOn [data-act=tourform]")', 8000), 'tournament: staff should see "Create a tournament"')
    pa.click('#czOn [data-act="tourform"]'); pa.fill('#czTfName', 'Sınaq arenası'); pa.wait_for_timeout(5600)
    expect(pa.input_value('#czTfName') == 'Sınaq arenası', 'tournament: the form lost what was typed when the lobby refreshed')
    pa.click('#czOn [data-act="toursave"]'); expect(wait_for(pa, 'document.querySelector("#czOn .cz-trhead")', 5000), 'tournament: after creating, its page should open')
    c1, p1, e1 = open_page(br, 'en/games/chess/', 1280, user='s1', store={'cz_mode': '"on"'})
    c2, p2, e2 = open_page(br, 'en/games/chess/', 360, user='s2', store={'cz_mode': '"on"'})
    for pg in (p1, p2):
        expect(wait_for(pg, 'document.querySelector("#czTours [data-act=tour]")', 8000), 'tournament: students should see it in the lobby'); pg.click('#czTours [data-act="tour"]')
        expect(wait_for(pg, 'document.querySelector("#czOn [data-act=tourjoin]")', 5000), 'tournament: no Join button'); pg.click('#czOn [data-act="tourjoin"]')
        expect(wait_for(pg, 'document.querySelector("#czOn [data-act=tourplay]")', 6000), 'tournament: no Play button after joining')
    p2.screenshot(path=f'{OUT}/tournament-360.png')
    p1.click('#czOn [data-act="tourplay"]'); expect(wait_for(p1, 'document.querySelector("#czOn [data-act=tourpause]")', 4000), 'tournament: the first player should be waiting')
    p2.click('#czOn [data-act="tourplay"]')
    ok1 = wait_for(p1, 'CZ.state().on.st && CZ.state().on.st.status === "live"', 10000); ok2 = wait_for(p2, 'CZ.state().on.st && CZ.state().on.st.status === "live"', 10000)
    expect(ok1 and ok2, f'tournament: the two players were not paired into a game ({ok1}, {ok2})')
    p2.once('dialog', lambda d: d.accept()); p2.click('#czOn [data-act="resign"]')
    expect(wait_for(p1, 'document.querySelector("#czOn [data-act=totour]")', 10000), 'tournament: after the game there is no way back to the tournament')
    p1.click('#czOn [data-act="totour"]')
    expect(wait_for(p1, 'document.querySelector("#czOn .cz-t tr.me") && document.querySelector("#czOn .cz-t tr.me").innerText.indexOf("1") >= 0', 8000), 'tournament: the standings should show my point')
    p1.screenshot(path=f'{OUT}/tournament-standings-1280.png')
    p1.click('#czLbTabs [data-lb="tour"]'); expect(wait_for(p1, 'document.querySelector("#czLbBox").innerText.indexOf("Sınaq arenası") >= 0', 5000), 'tournament: the public tab should show it')
    for pg, er, lb in ((pa, ea, 'tournament admin'), (p1, e1, 'tournament s1'), (p2, e2, 'tournament s2')): check(pg, er, lb)
    ca.close(); c1.close(); c2.close()
    br.close()

if problems:
    print('FAIL'); [print(' -', x) for x in problems]; sys.exit(1)
print(f'PASS  chess page: computer, two players, online game, leaderboard, admin, daily puzzle, lessons, review, tournament (screenshots: {OUT})')
