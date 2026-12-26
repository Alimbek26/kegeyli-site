"""Certificate congratulation posts (_src/certpost.py): words, teachers, one post a week. Invented names. Usage: python3 portal/tests/unit/cert_posts_test.py"""
import json, os, re, sys, tempfile
R = [dict(d="2027-01-04", n="Mısalov Bir Atası", c="10-A", k="sat", s="SAT", y="Digital SAT", l=None, r="1040", t=["@0", "@1"]),
     dict(d="2027-01-04", n="Mısalov Bir Atası", c="10-A", k="nat", s="Matematika", y="x", l="A+", r="74.21", t=["@0"]),
     dict(d="2027-01-04", n="Mısalova <b>Eki", c="9-B", k="ielts", s="Ingliz tili", y="IELTS", l="C1", r="7", t=["nobody"]),
     dict(d="2027-01-11", n="Mısalova Eki", c="9-B", k="intl", s="Nemis tili", y="Goethe & Co", l="B2", r=None, t=[]),
     dict(d="2027-01-18", n="Mısalova Eki", c="9-B", k="sat", s="SAT", y="x", l=None, r="1300", t=[])]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_src"))
f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); f.write("[]"); f.close()
os.environ.update(KQ_AUTO_CERT_FILE=f.name, KQ_TODAY="2027-01-12")
import certpost as C
sl = list(C._J)[:2]
for r in R:
    r["t"] = [sl[int(t[1])] if t[0] == "@" else t for t in r["t"]]
json.dump(R, open(f.name, "w"))
C.picture = lambda pp, day: "x.jpg"; C.COPY = "portal/data/auto-certs-test.json"; C._page = lambda r: (None, None)
E = C.entries(); os.remove(os.path.join(C.B.ROOT, C.COPY)); os.remove(f.name)
assert [e["date"] for e in E] == ["2027-01-04", "2027-01-11"], "one post for each Monday, never a coming one"
a, b = E
assert "2 of our students" in a["title"][1] and a["text"][1].count("Bir Misalov") == 1, "a student with two results is named once"
assert "SAT: 1040 points" in a["text"][1] and "IELTS: 7.0" in a["text"][1] and "IELTS: 7,0" in a["text"][3] and "74,21 ball" in a["text"][0]
two = [" ".join(C.B.names(C._J[s])[1]) for s in sl]
assert f"<b>Teachers:</b> {two[0]}, {two[1]}" in a["text"][1] and "nobody" not in str(a), "all teachers; an unknown one is left out"
assert "<b>Eki" not in a["text"][0] and "Goethe &amp; Co: B2" in b["text"][1], "nothing from the portal becomes HTML"
assert len(b["title"]) == 4 and "Eki Misalova" in b["title"][1] and b["auto"] == "cert"
for e in E:
    assert not re.search(r"\{|None", " ".join(e["title"] + e["text"]))
assert set(C.SUBJ) and all(len(v) == 5 for v in C.SUBJ.values())
print("ALL PASSED")
