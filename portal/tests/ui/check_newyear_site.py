"""New Year card on the home page (_src/newyear.py) in headless Chrome. Needs a build (python3 _src/build.py).
Checks: card, countdown, snow and both buttons in 4 languages, phone and dark mode, music on a tap (Web Audio), the
choices kept for the next visit, 1 January text, the card gone in February, no snow with 'reduce motion'.
Usage: python3 portal/tests/ui/check_newyear_site.py [output folder]"""
import http.server, os, socketserver, threading, sys, functools
from playwright.sync_api import sync_playwright
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/kq-shots-newyear'
os.makedirs(OUT,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
B=f'http://127.0.0.1:{port}/'
bad=[]
def ex(c,m):
    if not c: bad.append(m)
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--autoplay-policy=no-user-gesture-required'])
    for name,w,h,scheme,path in [('desk',1280,860,'light',''),('phone',380,800,'light','uz/'),('dark',1280,860,'dark','en/'),('ru',1280,860,'light','ru/')]:
        ctx=br.new_context(viewport={'width':w,'height':h},color_scheme=scheme)
        ctx.route(lambda u: not u.startswith(B), lambda r: r.abort())
        p=ctx.new_page(); errs=[]
        p.on('pageerror',lambda e: errs.append(str(e)))
        p.clock.install(time='2026-12-20T07:00:00Z')   # inside the dates, whatever today is
        p.goto(B+path); p.wait_for_timeout(1500)
        ex(p.is_visible('#ny'), f'{name}: card not visible')
        st=p.evaluate('KQNY.state()'); ex(st['snow'] and st['flakes']>=36, f'{name}: snow {st}')
        ex(p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), f'{name}: sideways scroll')
        txt=p.inner_text('#ny'); ex('{y}' not in txt and '2027' in txt, f'{name}: title {txt[:80]}')
        p.screenshot(path=f'{OUT}/ny-{name}.png')
        if name=='desk':
            a=p.inner_text('.ny-cd span:last-child b'); p.wait_for_timeout(1300); ex(a!=p.inner_text('.ny-cd span:last-child b'),'countdown not ticking')
            col=p.evaluate("getComputedStyle(document.querySelector('.ny-cv')).color"); print('snow colour light:',col)
            p.click('#nyMusic'); p.wait_for_timeout(1200); st=p.evaluate('KQNY.state()'); ex(st['music'] and st['ctx']=='running', f'music {st}')
            ex(p.get_attribute('#nyMusic','aria-pressed')=='true' and 'ny-on' in p.get_attribute('#ny','class'),'music button state')
            p.click('#nyMusic'); p.wait_for_timeout(300); ex(not p.evaluate('KQNY.state()')['music'],'music should stop')
            p.click('#nySnow'); p.wait_for_timeout(200); ex(not p.evaluate('KQNY.state()')['snow'] and p.evaluate("localStorage.getItem('kq-ny-snow')")=='0','snow off')
            p.click('#nyMusic'); p.reload(); p.wait_for_timeout(800)
            ex(not p.evaluate('KQNY.state()')['snow'] and not p.evaluate('KQNY.state()')['music'],'after reload: snow stays off, music waits for a tap')
            p.mouse.click(600,500); p.wait_for_timeout(600); ex(p.evaluate('KQNY.state()')['music'],'music should start at the first tap when chosen before')
        ex(not errs, f'{name}: js errors {errs}')
        ctx.close()
    # outside the dates: removed; reduced motion: no snow
    ctx=br.new_context(viewport={'width':1280,'height':800}); p=ctx.new_page(); ctx.route(lambda u: not u.startswith(B), lambda r: r.abort())
    p.clock.install(time='2027-02-03T10:00:00Z'); p.goto(B); p.wait_for_timeout(600); ex(p.query_selector('#ny') is None and p.query_selector('.ny-cv') is None,'February: card should be gone')
    p.goto(B+'?ny=1'); p.wait_for_timeout(600); ex(p.is_visible('#ny') and not p.is_visible('.ny-cd'),'?ny=1 preview')
    ctx.close()
    ctx=br.new_context(viewport={'width':1280,'height':800}); p=ctx.new_page(); ctx.route(lambda u: not u.startswith(B), lambda r: r.abort())
    p.clock.install(time='2027-01-01T06:00:00Z'); p.goto(B+'en/'); p.wait_for_timeout(600); t=p.inner_text('#nyH'); ex(t=='Happy New Year 2027!' and not p.is_visible('.ny-cd'), f'1 January: {t}'); p.screenshot(path=f'{OUT}/ny-jan1.png'); ctx.close()
    ctx=br.new_context(viewport={'width':1280,'height':800},reduced_motion='reduce'); p=ctx.new_page(); ctx.route(lambda u: not u.startswith(B), lambda r: r.abort())
    p.goto(B); p.wait_for_timeout(600); ex(not p.evaluate('KQNY.state()')['snow'],'reduced motion: snow off by default'); ctx.close()
    br.close()
print('\n'.join(bad) or 'OK: New Year card checks passed'); sys.exit(1 if bad else 0)
