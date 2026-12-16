# Public facts about students for the school portal's student profile (portal/student.html).
# Everything here is already public on the website (class pages): CHSB test results, achievements, photos.
# Written to portal/data/students.json by build.py. Keyed by the exact name used in results_data / the portal database.
import json, os
import classpg as CP
import results as RS
import heads as HD
import tprofile as TP


def build(root):
    out = {"subj": {k: [list(v[0]), v[1], v[2]] for k, v in RS.SUBJ.items()},
           "heads": {}, "students": {}}
    for c in CP.CLASSES:
        if c in HD.HEAD:
            out["heads"][c] = {"n": [HD.name(c, l) for l in ("kaa", "en", "uz", "ru")], "sub": TP.slug(HD.HEAD[c][0])}
    stats = {c: CP.cstats(c) for c in CP.CLASSES}
    for c in CP.CLASSES:
        rs = sorted((r for r in CP.roster(c) if r["t"] is not None), key=lambda r: -r["t"])   # students without a CHSB result have no public facts yet
        for k, r in enumerate(rs):
            st = stats[c]
            sl = CP._sslug(r)
            cf = CP.PHOTOS.get(sl)
            ph = cf["s"] if cf else ("photos/students/" + sl + ".jpg" if os.path.exists(os.path.join(root, "photos", "students", sl + ".jpg")) else "")
            # 3:4 portrait (720×960) for the portfolio page and its PDF; "" until the photo is taken
            pp = cf.get("p", "") if cf else ("photos/students/" + sl + "-p.jpg" if os.path.exists(os.path.join(root, "photos", "students", sl + "-p.jpg")) else "")
            ach = [{"e": a[0], "t": list(a[1]), "d": list(a[2]), "date": a[3], "link": a[5]} for a in CP.STU_ACH.get(r["n"], [])]
            out["students"][r["n"]] = {
                "sub": r["sub"], "c": c, "ph": ph, "pp": pp,
                "test": {"date": r["date"], "g": r["g"], "t": r["t"], "ok": r.get("ok"), "qn": r.get("qn"), "s": r["s"],
                         "rank": k + 1, "n": len(rs), "cavg": st["avg"], "gavg": st["gavg"],
                         "savg": {s: list(v) for s, v in st["subj"].items()}},
                "ach": ach}
    d = os.path.join(root, "portal", "data"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "students.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    return len(out["students"])


def build_teachers(root, tt, M, tt_subj, bells):
    """portal/data/teachers.json: the public teacher pages' facts for the portal teacher profiles (no phone/Telegram:
    those stay in Supabase table teacher_contacts, members only). Birth year is left out on purpose."""
    from teachers import TEACHERS, SUBJECTS, CATS
    from profiles import PROFILES, UNI, DEG, SPEC
    import experience as EX, birthdays as BD, emails as EM, clubs as CLB
    L4 = ("kaa", "en", "uz", "ru")
    out = {"bells": bells, "days": 5, "teachers": []}
    for j, (cy, sk, ck) in enumerate(TEACHERS):
        sl = TP.slug(cy); pr = PROFILES[j]
        S = TP.schedule(j, tt, M)
        sched = []
        per = {}
        for (d, p), xs in sorted(S.items()):
            for c, s in xs:
                lab = tt_subj.get(s, (s, s, s, s, "#0b7a8f"))
                sched.append([d, p, c, list(lab[:4]), lab[4]])
                per.setdefault(c, {}).setdefault(s, 0); per[c][s] += 1
        classes = [{"c": c, "n": sum(v.values()), "s": [list(tt_subj.get(s, (s,) * 4)[:4]) for s in v]} for c, v in
                   sorted(per.items(), key=lambda kv: (int(kv[0].split("-")[0]), kv[0]))]
        bd = BD.BDAY.get(cy); ex = EX.EXP.get(cy)
        photo = os.path.exists(os.path.join(root, "photos", "teachers", sl + ".jpg"))
        out["teachers"].append({
            "slug": sl, "cy": cy, "n": [TP.name(j, l) for l in L4], "subj": [SUBJECTS[sk][l] for l in L4], "sk": sk,
            "cat": [CATS[ck][l] for l in L4] if ck else None, "ck": ck, "col": TP.CATCOL.get(ck, "#5b6472"),
            "ph": f"photos/teachers/{sl}.jpg" if photo else "",
            "edu": [[y, list(UNI[u]), list(DEG[d])] for y, u, d in sorted(pr["edu"])],
            "spec": list(SPEC[pr["spec"]]) if pr.get("spec") else None, "train": pr.get("train"),
            "pos": list(pr["pos"]) if pr.get("pos") else None,
            "ach": [list(a) for a in pr["ach"]], "exp": ex[0] if ex else None,
            "bd": [bd[0], bd[1]] if bd else None, "email": EM.EMAIL.get(cy) or "",
            "lpw": None if TP.hide_lpw(j) else len(S), "sched": sched, "classes": classes,
            "head": [c for c in HD.HEAD if HD.HEAD[c][0] == cy],
            "clubs": [{"n": list(c["name"]), "sub": CLB.csub(c)} for c in CLB.CLUBS if c.get("leader") and c["leader"][1] == sl],
            "sub": TP.sub_of(j)})
    # administration (website: leadership/ pages, lprofile.py). Their phone/Telegram are public on the website already.
    import lprofile as LP
    from teachers import LEADERS, ROLES, LEADER_INFO
    dirn = next((k for k, l in enumerate(LEADERS) if l[2] == "director"), None)
    out["leaders"] = []
    # Portal layout: the school counselor sits in the deputies' row, right after the deputy for spiritual affairs (asked 5 Dec 2026)
    PORTAL_LEVEL = {"adviser": 1}
    ORDER = ["director", "dep_edu", "dep_spirit", "adviser", "dep_econ"]
    idx = sorted(range(len(LEADERS)), key=lambda k: (ORDER.index(LEADERS[k][2]) if LEADERS[k][2] in ORDER else len(ORDER), k))
    for n in idx:
        la, cy, r = LEADERS[n]
        sl = LP.slug(la); t = LP.MERGED.get(n)
        ph = os.path.exists(os.path.join(root, "photos", "leaders", sl + ".jpg"))
        pc = LP.PERSONAL.get(la) or (None, None)
        xr = [LP.EXTRA_ROLE[k] for k in LP.EXTRA.get(la, [])]
        out["leaders"].append({
            "slug": sl, "cy": cy, "n": [LP.name(n, l) for l in L4], "role": r, "rn": [ROLES[r][l] for l in L4],
            "col": LP.ROLECOL.get(r, "#0b7a8f"), "lv": PORTAL_LEVEL.get(r, LP.level(r)),
            "ph": f"photos/leaders/{sl}.jpg" if ph else (f"photos/teachers/{TP.slug(TEACHERS[t][0])}.jpg" if t is not None and os.path.exists(os.path.join(root, "photos", "teachers", TP.slug(TEACHERS[t][0]) + ".jpg")) else ""),
            "info": [list(x) for x in LEADER_INFO.get(la, [])],
            "duties": [list(d) for d in LP.DUTY.get(r, [])] + [list(d) for e in xr for d in e["duties"]],
            "extra": [list(e["name"]) for e in xr],
            "phone": pc[0] or "", "tg": pc[1] or "", "email": EM.EMAIL.get(la) or "",
            "li": LP.LINKEDIN.get(la, ""), "boss": LP.slug(LEADERS[dirn][0]) if dirn is not None and LP.level(r) > 0 else None,
            "teacher": TP.slug(TEACHERS[t][0]) if t is not None else None, "sub": LP.sub_of(n)})
    d = os.path.join(root, "portal", "data"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "teachers.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    return len(out["teachers"])


def build_timetable(root, tt, M, tt_subj, bells):
    """portal/data/timetable.json: the dashboard card "Today's lessons" (portal/dash-today.js).
    Classes and lessons as on the website's Timetable page, subject names in 4 languages, teacher names and pages,
    bell times, and the school calendar (holidays, days off) so the card knows which day is a school day.
    Changes for a single day (substitutes, cancelled lessons) are read live from /changes.json by the card."""
    from teachers import TEACHERS
    import schoolcal as CAL
    L4 = ("kaa", "en", "uz", "ru")
    names = {x[1] for cl in tt["classes"].values() for d in cl.values() for p in d.values() for x in p if x[1]}
    tmap = {}
    for t in sorted(names):
        j = M.get(t)
        if j is None:
            continue
        tmap[t] = [TP.slug(TEACHERS[j][0]), [TP.name(j, l) for l in L4]]
    subj = {k: list(v[:5]) for k, v in tt_subj.items()}
    out = {"date": tt["date"], "bells": [list(b) for b in bells], "subj": subj, "teachers": tmap, "classes": tt["classes"],
           "cal": {"terms": [list(x) for x in CAL.TERMS], "breaks": [[k, a, b, list(CAL.BREAK[k])] for k, a, b in CAL.BREAKS],
                   "off": [[d, list(CAL.OFF[k])] for d, k in CAL.DAYS_OFF]}}
    d = os.path.join(root, "portal", "data"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "timetable.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    return len(out["classes"])
