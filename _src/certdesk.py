# Certificate desk (cert-desk/): the counselor's private tool for making certificates.
# Not linked from the menu and hidden from search engines. Every change to the register needs the secret ADMIN KEY,
# which only the counselor has (it is never written in this repository).
# Files: _src/certs/  (cert.js = certificate design, desk.js = the tool, Code.gs = Google Apps Script, SETUP.md = how to connect)
import json, os

# Paste the Apps Script web app address here after deploying it (see _src/certs/SETUP.md).
# While it is empty, the desk works in DEMO mode and the verify page says "coming soon".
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


def page():
    cfg = {"api": API_URL, "logo": "/logo-512.png", "sheet": SHEET_URL}
    code = json.dumps(_r("Code.gs")).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="kaa">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sertifikat beriw — Kegeyli QM</title>
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#353E81">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Noto+Serif:ital,wght@0,400;0,700;1,400&family=Noto+Sans+Mono:wght@700&display=swap&subset=cyrillic,latin-ext" rel="stylesheet">
<style>
{_r("cert.css")}
{_r("desk.css")}
</style>
</head>
<body>
<header class="top"><div class="in">
  <img src="/logo.png" alt="">
  <h1><span id="hd-title">Sertifikat beriw</span><small>Kegeyli rayonı qánigelestirilgen mektebi</small></h1>
  <span class="mode" id="mode"></span>
  <select id="ui-lang" class="uil"></select>
  <nav class="tabs" role="tablist" id="tabs"></nav>
</div></header>
<main class="wrap">
  <section class="panel" id="p-create"></section>
  <section class="panel" id="p-register" hidden></section>
  <section class="panel" id="p-stats" hidden></section>
  <section class="panel" id="p-settings" hidden></section>
</main>
<nav class="btabs" id="btabs" role="tablist"></nav>
<div id="print"></div>
<script>window.DESK_CFG={json.dumps(cfg)};window.DESK_CODE={code};window.DESK_STUDENTS={json.dumps(students(), ensure_ascii=False)};window.DESK_TEACHERS={json.dumps(teachers(), ensure_ascii=False)};</script>
<script>{_r("qr.js")}</script>
<script>{_r("cert.js")}</script>
<script>{_r("fakegas.js")}</script>
<script>{_r("i18n.js")}</script>
<script>{_r("desk.js")}</script>
</body>
</html>
"""


def build(root):
    d = os.path.join(root, SUB)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
