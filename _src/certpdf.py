# Public certificates report: certificates/sertifikatlar-esabati.pdf, made on GitHub's servers after build.py (every push and every night).
# Data: cert_matrix(), the same public function the page certificates/ reads, so the PDF tells nothing new about a student.
# Pages: portal/cert-mag-core.js with pub = true (no "next steps", no ranking of everybody). The PDF is never committed: the repository is public.
# Usage: python3 _src/certpdf.py [output.pdf] [matrix.json]     Needs node and Google Chrome (both are on GitHub's Ubuntu machines).
import datetime, functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, urllib.request
import certcount as CC, certmatrix as CMX, classpg as KG

ROOT = CMX.ROOT
SITE = "https://kegeyliqm.uz/"
NODE = """const M=require(process.argv[1]),qr=require(process.argv[3]),fs=require('fs');const {m,pages}=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(M.build({...M.fromMatrix(m),today:process.argv[2],pub:true,pages,qr}).pages.join(''));"""


def matrix(path=None):
    if path:
        return open(path, encoding="utf-8").read()
    req = urllib.request.Request(CC.SB_URL + "/rest/v1/rpc/cert_matrix", data=b"{}", method="POST",
                                 headers={"apikey": CC.SB_KEY, "Authorization": "Bearer " + CC.SB_KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def main(out, src=None):
    day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)).date().isoformat()   # Tashkent
    core = os.path.join(ROOT, "portal", "cert-mag-core.js")
    # QR code of each student = the public page classes/<class>/<student>/, which shows the same certificates (stucerts.py)
    links = {f'{r["n"]}|{r["c"]}': SITE + sub for sub, r in KG.STU.items()}
    data = json.dumps({"m": json.loads(matrix(src)), "pages": links}, ensure_ascii=False)
    pages = subprocess.run(["node", "-e", NODE, core, day, os.path.join(ROOT, "portal", "qr.js")], input=data, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    if not pages:
        raise SystemExit("certpdf: no certificates, no report")
    page = open(os.path.join(ROOT, "portal", "cert-mag.html"), encoding="utf-8").read()
    fonts = page[page.index('<link rel="preconnect"'):page.index('<link rel="stylesheet" href="cert-mag.css')]
    html = (f'<!doctype html><html lang="kaa"><meta charset="utf-8"><title>Sertifikatlar esabatı {day}</title>{fonts}<link rel="stylesheet" href="/portal/cert-mag.css">'
            f'<main id="sheets">{pages}</main><script>{open(os.path.join(ROOT, "portal", "cert-core.js"), encoding="utf-8").read()}</script>'
            f'<script>{open(core, encoding="utf-8").read()}</script><script>document.fonts.ready.then(function(){{CMAG.fit(document)}});addEventListener("load",function(){{CMAG.fit(document)}})</script></html>').encode("utf-8")

    class H(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                return super().do_GET()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(html))); self.end_headers(); self.wfile.write(html)
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    chrome = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "r.pdf")
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={tmp}/p", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                        f"--print-to-pdf={pdf}", f"http://127.0.0.1:{srv.server_address[1]}/"], check=True, timeout=120, stderr=subprocess.DEVNULL)
        data = open(pdf, "rb").read()
        if not data.startswith(b"%PDF") or len(data) < 100000:
            raise SystemExit("certpdf: the PDF looks wrong, not published")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
    print(f"certpdf: {out}, {len(data) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, *CMX.PDF.split("/")), sys.argv[2] if len(sys.argv) > 2 else None)
