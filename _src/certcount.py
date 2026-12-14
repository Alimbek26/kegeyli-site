# How many student certificates the portal holds (portal/sql/77-cert-count.sql → cert_count()).
# Read once per build (nightly and on every push), so the number on the home, About, Achievements and
# Director pages follows the portal's student certificates instead of being typed by hand.
# If the portal can't be reached during a build, the last saved number (data/cert_count.json) is used.
import json, os, urllib.request

SB_URL = "https://giktgjvhfsijthmogjna.supabase.co"
SB_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"   # public key, same as in build.py
_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cert_count.json")

# label after the number, per language (kaa, en, uz, ru)
LABEL = ("oqıwshı sertifikatı (milliy hám xalıqaralıq)", "student certificates (national and international)",
         "ta o‘quvchi sertifikati (milliy va xalqaro)", "сертификатов у учеников (национальные и международные)")
SHORT = ("oqıwshı sertifikatı", "student certificates", "ta o‘quvchi sertifikati", "сертификатов у учеников")


def _load():
    try:
        req = urllib.request.Request(SB_URL + "/rest/v1/rpc/cert_count", data=b"{}", method="POST",
                                     headers={"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY,
                                              "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode("utf-8"))
        if isinstance(d, dict) and int(d.get("total", 0)) > 0:
            try:
                with open(_CACHE, "w", encoding="utf-8") as f:
                    json.dump(d, f)
            except OSError:
                pass
            return d
    except Exception as e:   # no network, portal down: keep the last known number
        print("certcount: portal not reached, using saved number:", e)
    with open(_CACHE, encoding="utf-8") as f:
        return json.load(f)


COUNTS = _load()
TOTAL = int(COUNTS["total"])
