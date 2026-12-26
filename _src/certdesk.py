# Certificate desk: the school's tool for making, printing, confirming and revoking certificates.
# Since 7 Dec 2026 it lives in the portal: portal/cert-desk.html (built here, not kept in git), signed in with the
# portal account, register in Supabase (portal/sql/29-cert-desk.sql). The old address cert-desk/ only redirects there.
# Files: _src/certs/  (cert.js = certificate design, desk.js = the tool, i18n.js = texts)
import json, os, re

# Apps Script web app: still used by the absence desk and parents' absence form (absence.py, absdesk.py).
# Certificates no longer use it.
API_URL = "https://script.google.com/macros/s/AKfycby-C3LpmX_3IxBIsTZGlI_Xd5num5IuSz5jU9hErY9KzTCag84Uq4tESEmTC_aBukB4rQ/exec"
API_URL = os.environ.get("CERT_API_TEST", API_URL)   # only for testing on a computer
SHEET_URL = "https://docs.google.com/spreadsheets/d/1i6uz_tRtmHj3iIevhOrt_npSHx0JQVUAqph8bYhVC7E/edit"
SUB = "cert-desk/"
NAME = ("Sertifikat beriw", "Issue certificates", "Sertifikat berish", "Выдача сертификатов")   # menu and footer link

_D = os.path.join(os.path.dirname(__file__), "certs")


def _r(name):
    return open(os.path.join(_D, name), encoding="utf-8").read()


def students():
    """Class lists for the desk's picker, from the CHSB results (the same lists as the public class pages)."""
    try:
        import classpg as K
        return {c: [r["n"] for r in K.roster(c)] for c in K.CLASSES}
    except Exception:
        return {}


def teachers():
    """Teachers for "Issued by" and the teacher's signature line (same list as the site's Teachers page)."""
    try:
        from teachers import TEACHERS, SUBJECTS, latin, cyr
        out = [{"n": latin(n), "ru": cyr(n), "s": SUBJECTS.get(s, {})} for n, s, *_ in TEACHERS]
        return sorted(out, key=lambda t: t["n"])
    except Exception:
        return []


def supabase():
    """The portal's Supabase address and publishable key (portal/config.js is the one place they are written)."""
    c = open(os.path.join(os.path.dirname(__file__), "..", "portal", "config.js"), encoding="utf-8").read()
    return re.search(r"SUPABASE_URL = '([^']+)'", c).group(1), re.search(r"SUPABASE_KEY = '([^']+)'", c).group(1)


def leaders():
    """Leadership for "Issued by" and the second signature (same list as the site's Leadership page), director left out."""
    try:
        from teachers import LEADERS, ROLES, lead_shown
        return [{"n": lead_shown(n, ru, "kaa"), "ru": lead_shown(n, ru, "ru"), "r": ROLES.get(r, {})} for n, ru, r in LEADERS if r != "director"]
    except Exception:
        return []


def page():
    """A portal page: the portal's header, menu, language switch, sign-in and look; the desk inside it."""
    cfg = {"portal": True, "logo": "/logo-512.png"}
    v = "20261220mf"
    return f"""<!DOCTYPE html>
<html lang="kaa">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sertifikat beriw · School Portal</title>
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0e1b24">
<link rel="icon" href="/favicon.ico">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;500;600;700&family=Noto+Serif:ital,wght@0,400;0,700;1,400&family=Noto+Sans+Mono:wght@700&display=swap&subset=cyrillic,latin-ext" rel="stylesheet">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('kq-theme')||''}}catch(e){{}}</script>
<link rel="stylesheet" href="style.css?v={v}">
<style>
{_r("cert.css")}
{_r("desk.css")}
</style>
</head>
<body>
<header class="top">
<div class="bar">
<a class="brand" href="/"><img src="/logo-80.png" alt=""><span><b>Kegeyli QM</b><small data-i18n="portal">School Portal</small></span></a>
<nav class="tabs" id="nav"></nav>
<div class="user">
<div data-lang-switch></div>
<span class="avatar" id="avatar"></span>
</div>
</div>
</header>
<div class="dk-top"><div class="in">
  <h1><span id="hd-title">Sertifikat beriw</span><small>Kegeyli rayonı qánigelestirilgen mektebi</small></h1>
  <span class="mode" id="mode"></span>
  <select id="ui-lang" hidden></select>
  <nav class="dk-tabs" role="tablist" id="tabs"></nav>
</div></div>
<main class="wrap">
  <section class="cqd" id="cq-req" hidden></section>
  <section class="panel" id="p-create"></section>
  <section class="panel" id="p-register" hidden></section>
  <section class="panel" id="p-stats" hidden></section>
  <section class="panel" id="p-settings" hidden></section>
</main>
<nav class="btabs" id="btabs" role="tablist"></nav>
<div id="print"></div>
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0"></script>
<script src="i18n.js?v={v}"></script>
<script src="config.js?v={v}"></script>
<script>
// Portal sign-in: only teachers and admins may open the desk.
window.DESK_READY = getMe().then(function (me) {{
  if (!me) {{ location.replace("index.html?next=" + encodeURIComponent(location.pathname + location.hash)); return null; }}
  if (!isStaff(me.profile)) {{ location.replace("dashboard.html"); return null; }}
  fillUser(me.profile, me.user);
  document.getElementById("nav").innerHTML = navHtml("cd_title", me.profile);
  hydrateIcons();
  return me;
}});
</script>
<script>window.DESK_CFG={json.dumps(cfg)};window.DESK_STUDENTS={json.dumps(students(), ensure_ascii=False)};window.DESK_TEACHERS={json.dumps(teachers(), ensure_ascii=False)};window.DESK_LEADERS={json.dumps(leaders(), ensure_ascii=False)};</script>
<script>{_r("qr.js")}</script>
<script>{_r("cert.js")}</script>
<script>{_r("pdftext.js")}</script>
<script>{_r("i18n.js")}</script>
<script>{_r("templates.js")}</script>
<script>{_r("desk.js")}</script>
<script>{_r("courseq.js")}</script>
</body>
</html>
"""


REDIRECT = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Sertifikat beriw — Kegeyli QM</title>
<meta name="robots" content="noindex, nofollow">
<script>location.replace("/portal/cert-desk.html" + location.hash);</script>
<meta http-equiv="refresh" content="0; url=/portal/cert-desk.html">
</head><body><p><a href="/portal/cert-desk.html">Sertifikat beriw → Portal</a></p></body></html>
"""


def build(root):
    open(os.path.join(root, "portal", "cert-desk.html"), "w", encoding="utf-8").write(page())
    d = os.path.join(root, SUB)   # old address: bookmarks and links keep working
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(REDIRECT)
