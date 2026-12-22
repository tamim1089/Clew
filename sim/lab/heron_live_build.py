"""Puts one house's found marks into app/live.html (its DATA block). One command, standard library only.
    python3 sim/lab/heron_live_build.py G502 [results.json] [--dist 20]
results.json is in the view shape (lynx_assemble): floors.ground / floors.upstairs with walls, boxes, doors, people,
their *_searched flags and not_searched rectangles, and optionally garden = {searched, items:[{kind: wall|gate|car,
from,to or x,y,w,d}]}. Default: docs/debate/agents/lynx/assemble/view_<house>.json at 1 m.
Whatever the file lacks is shown as not searched. A missing file, or none yet, gives an empty house, all hatched.
The file's truth panel is not read. Garden depths and house sizes are the villa model's (sim/villa.py)."""
import argparse, json, os, re

HOUSES = {"G501": (12.14, None), "G502": (11.43, None), "G503": (10.8, None), "G504": (12.06, None), "G505": (11.07, None)}
GAPS = {"G503": dict(front=2.39, west=2.26, east=2.62, back=2.42)}
ANY = dict(front=2.5, west=2.5, east=2.5, back=2.5)

ap = argparse.ArgumentParser()
ap.add_argument("house"); ap.add_argument("results", nargs="?"); ap.add_argument("--dist", type=float)
ap.add_argument("--page", default="app/live.html")
a = ap.parse_args()
path = a.results or f"docs/debate/agents/lynx/assemble/view_{a.house}.json"
d = json.load(open(path)) if os.path.exists(path) else {}
dist = a.dist if a.dist is not None else d.get("dist", 20 if "far20" in path else 1)


def floor(f):
    on = bool(f.get("searched"))
    return dict(searched=dict(walls=on and f.get("walls_searched", True), furniture=bool(f.get("boxes_searched")),
                              doors=bool(f.get("doors_searched")), people=bool(f.get("people_searched"))),
                walls=f.get("walls", []), boxes=f.get("boxes", []), doors=f.get("doors", []), people=f.get("people", []),
                notSearched=f.get("not_searched", []), blind=f.get("blind", []))


floors = d.get("floors", {})
garden = d.get("garden", {})
data = dict(name=a.house, practice="PRACTICE" in d.get("scanned_at", ""), dist=int(dist) if dist == int(dist) else dist,
            house=d.get("house", dict(width=15, depth=HOUSES.get(a.house, (11, None))[0])),
            gaps=d.get("gaps", GAPS.get(a.house, ANY)),
            floors=[floor(floors.get("ground", {})), floor(floors.get("upstairs", {}))],
            garden=dict(searched=bool(garden.get("searched")), items=garden.get("items", [])), note=d.get("note", ""), walks=d.get("walks", []), redo=bool(d.get("redo")))
page = open("app/live.html").read()
page, n = re.subn(r"/\*DATA\*/.*?/\*END\*/", lambda m: "/*DATA*/" + json.dumps(data, separators=(",", ":")) + "/*END*/", page, flags=re.S)
assert n == 1, "DATA block not found in app/live.html"
open(a.page, "w").write(page)
found = {k: sum(len(f[k]) for f in data["floors"]) for k in ("walls", "boxes", "doors", "people")}
print(a.house, "from", path if d else "NO FILE: empty house", f"at {data['dist']} m:", found, "garden", len(data["garden"]["items"]))
