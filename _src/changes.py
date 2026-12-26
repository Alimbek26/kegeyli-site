# Timetable changes for a single day (substitutes, cancelled, extra and moved lessons, teachers away).
# Since sql/212 they are written in the portal (portal/sitetime.html#day) and shown at once; the list CH here is empty and stays empty.
# Each change applies only on its own date and disappears by itself afterwards.
# The build writes the upcoming ones to /changes.json; the Timetable page loads it fresh every visit.
#
# Teacher names are written as in the timetable ("Uteniyazova A"); subjects as in the timetable ("Ximiya").
# Kinds:
#   dict(d="2026-12-07", k="sub",    c="7-C", p=3, t="Uteniyazova A", o="Tajimuratova Z", s="Ximiya", n="note")
#        substitute: t teaches instead of o (o can be left out when the lesson has one teacher);
#        s only when the subject changes too
#   dict(d=..., k="cancel", c="7-C", p=3, n="...")             lesson does not happen
#   dict(d=..., k="add",    c="7-C", p=8, s="Matematika", t="Daurxanov J")   extra lesson
#   dict(d=..., k="move",   c="7-C", p=3, q=6)                lesson 3 moves to lesson 6
#   dict(d=..., k="away",   t="Salieva E", n="...")           teacher is away all day (no class)
import datetime as _dt

CH = [
]

KINDS = {"sub", "cancel", "add", "move", "away"}


def check(tt):
    cls = tt["classes"]
    tnames = {x[1] for c in cls.values() for d in c.values() for p in d.values() for x in p if x[1]}
    subjs = {x[0] for c in cls.values() for d in c.values() for p in d.values() for x in p}
    K = ["mon", "tue", "wed", "thu", "fri"]
    for x in CH:
        where = f"changes.py {x}"
        assert x.get("k") in KINDS, where + ": unknown kind"
        day = _dt.date.fromisoformat(x["d"])
        assert day.weekday() < 5, where + ": not a school day"
        if x.get("t"):
            assert x["t"] in tnames, where + f": unknown teacher {x['t']!r}"
        if x.get("o"):
            assert x["o"] in tnames, where + f": unknown teacher {x['o']!r}"
        if x.get("s"):
            assert x["s"] in subjs, where + f": unknown subject {x['s']!r}"
        if x["k"] == "away":
            assert x.get("t"), where + ": away needs t"
            continue
        assert x.get("c") in cls, where + ": unknown class"
        base = cls[x["c"]].get(K[day.weekday()], {}).get(str(x["p"]))
        if x["k"] in ("sub", "cancel", "move"):
            assert base, where + ": the class has no lesson then"
        if x["k"] == "sub":
            assert x.get("t"), where + ": sub needs t"
            if x.get("o"):
                assert any(b[1] == x["o"] for b in base), where + ": o does not teach that lesson"
            else:
                assert len(base) == 1, where + ": split lesson, say which teacher (o)"
        if x["k"] == "add":
            assert x.get("s"), where + ": add needs s"
        if x["k"] == "move":
            assert x.get("q"), where + ": move needs q"
    # a substitute or extra-lesson teacher must be free at that time
    for x in CH:
        if x["k"] not in ("sub", "add"):
            continue
        day = _dt.date.fromisoformat(x["d"]); k = K[day.weekday()]
        for c, cl in cls.items():
            for y in cl.get(k, {}).get(str(x["p"]), []):
                if y[1] != x["t"] or c == x["c"]:
                    continue
                freed = any(z["d"] == x["d"] and z.get("c") == c and z.get("p") == x["p"] and
                            (z["k"] in ("cancel", "move") or (z["k"] == "sub" and z.get("o", y[1]) == y[1]))
                            for z in CH)
                assert freed, f"changes.py {x}: {x['t']} already teaches {c} then"


def upcoming(today=None):
    today = today or (_dt.datetime.utcnow() + _dt.timedelta(hours=5)).date()
    keep = today - _dt.timedelta(days=1)
    return [x for x in CH if _dt.date.fromisoformat(x["d"]) >= keep]
