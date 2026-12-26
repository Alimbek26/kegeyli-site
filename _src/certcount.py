# Student certificates of the portal, read once per build (nightly and on every push): cert_public()
# (portal/sql/188-cert-public.sql, 189). RAW = its answer; certlive.py makes the lists of the website from it.
# TOTAL is the ONE number of certificates on the website (home, About, History, Achievements, Certificates, Director pages):
# the certificates the website shows. Records without a file that repeat another one, and students who moved to another
# school, are not in it, so it is smaller than the number of rows in the portal.
# If the portal can't be reached during a build, RAW is empty and the last saved number (data/cert_count.json) is used.
import json, os, time, urllib.request

SB_URL = "https://giktgjvhfsijthmogjna.supabase.co"
SB_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"   # public key, same as in build.py
_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cert_count.json")

# label after the number, per language (kaa, en, uz, ru)
LABEL = ("oqıwshı sertifikatı (milliy hám xalıqaralıq)", "student certificates (national and international)",
         "ta o‘quvchi sertifikati (milliy va xalqaro)", "сертификатов у учеников (национальные и международные)")
SHORT = ("oqıwshı sertifikatı", "student certificates", "ta o‘quvchi sertifikati", "сертификатов у учеников")


def _load():
    f = os.environ.get("KQ_CERT_FILE")   # a saved answer of cert_public(), for trying the pages without the portal
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    for n in range(3):
        try:
            req = urllib.request.Request(SB_URL + "/rest/v1/rpc/cert_public", data=b"{}", method="POST",
                                         headers={"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.loads(r.read().decode("utf-8"))
            if d:
                try:
                    with open(_CACHE, "w", encoding="utf-8") as h:
                        json.dump({"total": len(d)}, h)
                except OSError:
                    pass
            return d
        except Exception as e:   # no network, portal down: the pages keep the lists written by hand and the saved number
            err = e
            time.sleep(2 * n)
    print("certcount: portal not reached, using the saved number and the lists in the source:", err)
    return []


def _saved():
    with open(_CACHE, encoding="utf-8") as f:
        return int(json.load(f)["total"])


RAW = _load()
TOTAL = len(RAW) or _saved()
