"""Makes sky-stars.json for the Constellation of the month page (_src/spaceconst.py).

Source: d3-celestial by Olaf Frohn (BSD 3-clause), data/stars.6.json and data/constellations.lines.json
(star positions from the Hipparcos catalogue, J2000). Download both files from
https://github.com/ofrohn/d3-celestial/tree/master/data and run:
    python3 _src/data/make_sky_stars.py stars.6.json constellations.lines.json
Stars down to magnitude 5.0 north of -50° declination; constellation stick figures for all 88 constellations.
"""
import json, os, sys

stars, lines = (json.load(open(p))["features"] for p in sys.argv[1:3])
out = []
for f in stars:
    ra, dec = f["geometry"]["coordinates"]
    m = f["properties"]["mag"]
    if m > 5.0 or dec < -50:
        continue
    try:
        bv = round(float(f["properties"]["bv"]), 1)
    except (TypeError, ValueError):
        bv = 0.6
    row = [round(ra % 360, 2), round(dec, 2), round(m, 2), bv]
    if m <= 4.6:
        row.append(f["id"])          # Hipparcos number, used by the page to point at named stars
    out.append(row)
out.sort(key=lambda r: r[2])
ln = {}
for f in lines:
    ln[f["id"]] = [[[round(p[0] % 360, 2), round(p[1], 2)] for p in seg] for seg in f["geometry"]["coordinates"]]
res = {"src": "d3-celestial (c) 2015 Olaf Frohn, BSD 3-clause; Hipparcos J2000", "stars": out, "lines": ln}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sky-stars.json")
json.dump(res, open(path, "w"), separators=(",", ":"))
print(path, len(out), "stars", os.path.getsize(path), "bytes")
