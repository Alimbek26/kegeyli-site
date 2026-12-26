# portal/data/profile-base.json: what the School profile generator of the portal (portal/schoolprofile.html) takes from the website:
# graduates by year, destinations, fields of study, offers from abroad, ChSB, olympiads, contacts, school year. Totals only: never a student's name.
# Written by build.py at every build; by hand: python3 _src/profilebase.py
import collections, json, os, sys


def data():
    import graduates as G, achieve as A, offers as OF, profile_data as PD, schoolcal as CAL, infolive as INFO, lprofile as LP
    grads = []
    for y, n in G.YEARS:
        pl = G.PLACED[y]
        kinds = collections.Counter(G.INST[k][5] for k, f in pl)
        grads.append(dict(y=int(y.split("/")[1]), n=n, uni=kinds["uni"], col=kinds["college"],
                          to=[[k, v] for k, v in collections.Counter(G.INST[k][1] for k, f in pl).most_common()],
                          fields=[[k, v] for k, v in collections.Counter(G.FIELD[f][1] for k, f in pl).most_common()]))
    by = collections.OrderedDict()
    for o in sorted(OF.OFFERS, key=lambda o: (OF.UNI[o["uni"]][1] or 9999, o["uni"])):
        by.setdefault(o["uni"], []).append(o)
    offers = []
    for uni, os_ in by.items():
        notes = []
        for x in os_:
            n = ("Conditional offer, foundation pathway" if x.get("status") else f'${x["grant"]:,} grant' if x.get("grant") else x["award"][1] if x.get("award") else "Admitted")
            if n not in notes:
                notes.append(n)
        offers.append([uni, OF.COUNTRY[os_[0]["country"]][1][1], "; ".join(dict.fromkeys(x["prog"][1] for x in os_ if x.get("prog"))), "; ".join(notes)])
    ys = sorted({int(o["grad"].split("/")[1]) for o in OF.OFFERS})
    cy = max(PD.CHSB)
    names = dict(math="Mathematics", phys="Physics", chem="Chemistry", bio="Biology")
    c = INFO.C
    ph = c["phone"]
    d, a = LP.who("director"), LP.who("adviser")
    return dict(
        year=CAL.TERMS[0][1][:4] + "–" + CAL.TERMS[-1][2][:4], from_=CAL.TERMS[0][1], to=CAL.TERMS[-1][2], terms=len(CAL.TERMS),
        contact=dict(address=c["addr"]["en"], email=c["email"], phone=f"{ph[:4]} {ph[4:6]} {ph[6:9]} {ph[9:11]} {ph[11:]}"),
        director=d["key"] if d else "", adviser=a["key"] if a else "",
        grads=grads, offers=offers, offers_n=len(OF.OFFERS), offers_people=len({o["student"][1] for o in OF.OFFERS}), offers_years=ys,
        chsb=dict(y=cy.replace("/", "–"), rows=[[names[k], *v] for k, v in PD.CHSB[cy][11].items()]),
        olymp=[[o["name"][1], A.AWARD[o["award"]][0][1], (o["year"] or "").replace("/", "–")] for o in A.OLYMP if o["stage"] in ("republic", "intl", "region")],
        asof=PD.AS_OF)


def write(root):
    d = os.path.join(root, "portal", "data"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "profile-base.json"), "w", encoding="utf-8") as f:
        json.dump(data(), f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    write(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
