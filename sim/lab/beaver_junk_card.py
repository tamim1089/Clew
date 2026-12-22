"""Beaver: street, garden and facade objects from 20 m, on the card (test group 9 OUTJUNK, 28 rows). SIMULATED. Queue only after the scan check has passed.

  AIM=0.9 EVEN=1 UNION=2 NEON_RAYS=1000000 python3 -u sim/lab/beaver_junk_card.py
  -> /content/neon_out/beaver_junk.txt and .json (small, bring home); raw scans in /content/neon_out/beaver_junk/ (stay on the card)
  CARD_DRY=1 (laptop): no trace; a reflector 6 m inside the house stands for every other object, to check the reading.

Same engine, scene and passes as beaver_furn_card.py. Looks: A = as it is; B = A plus 17 ground objects, each in its own lane along the walk;
C = A plus the upper and wide objects (balcony, roof tank, parapet, roof unit, two cars, palm), traced only on the windows within 1 m of their lanes;
A2 = A again with other random numbers near two lanes a side (the luck floor). Read on Crane's far maps (crane_far_c.py, depth zero on the face's own echo, dB against it):
  copy   the strongest cell in the object's lane, at any inner depth, that the object raised by 3 dB or more
  line   metres of rule-C wall line in the lane that are not there without the object
PASS copy under -34 dB (the group's line); copy under -32 dB (rule C's own limit) is reported too; RULED OUT as a concern under -46 dB everywhere.
The house's outer corner (P2.3.18) is read on A: strongest inner cell in the first and last half metre of the walk. P3.1.16 (where to stand) is not an object and is not tested.

PREDICTION, written 2026-12-23 00:15 before any run:
  over -34 dB: 2 to 6 objects, among them flat metal facing the house (mesh fence, ground unit, outdoor kitchen) and at least one car in the west street;
  under -46 dB everywhere: 8 or more of the 24 (bush, tree, gas bottles, posts and the roof things among them);
  new rule-C line longer than 0.5 m: at most 3 objects;  the luck floor at the twin lanes: under -46 dB.
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import beaver_furn_card as E
from beaver_furn_card import part, legs, new_lines

TWIN = dict(west=[1.05, 5.6], front=[3.18, 8.9])


def bars(x0, x1, y0, y1, z0, z1, mat, step=0.1, s=0.012, along="y"):
    """upright bars every `step` metres with a top rail: a mesh or a railing"""
    a, b = (y0, y1) if along == "y" else (x0, x1)
    out = []
    for p in np.arange(a, b - s + 1e-9, step):
        out.append(part(x0, x0 + s, p, p + s, z0, z1, mat) if along == "y" else part(p, p + s, y0, y0 + s, z0, z1, mat))
    out.append(part(x0, x0 + s, y0, y1, z1 - .03, z1, mat) if along == "y" else part(x0, x1, y0, y0 + s, z1 - .03, z1, mat))
    return out


def car(x0, x1, y0, y1, long="y"):
    """a body and a cabin on it, long side along x or y"""
    if long == "y":
        L = y1 - y0
        return [part(x0, x1, y0, y1, .35, 1.0, "itu_metal"), part(x0 + .1, x1 - .1, y0 + .25 * L, y0 + .7 * L, 1.0, 1.5, "itu_metal")]
    L = x1 - x0
    return [part(x0, x1, y0, y1, .35, 1.0, "itu_metal"), part(x0 + .25 * L, x0 + .7 * L, y0 + .1, y1 - .1, 1.0, 1.5, "itu_metal")]


def objects():
    """name -> look, side the lane belongs to, lane along the walk (x for the front, y for the west), half width, rows, parts (house frame)"""
    O = {}

    def put(name, look, side, lane, half, rows, parts):
        O[name] = dict(look=look, side=side, lane=lane, half=half, rows=rows, parts=parts)
    # front: garden 1.82 m deep (y -1.82..0), street beyond
    put("gas_bottles", "B", "front", .96, .45, "P2.2.11", [part(.62, .92, -1.0, -.7, 0, 1.2, "itu_metal"), part(1.0, 1.3, -1.0, -.7, 0, 1.2, "itu_metal")])
    put("steps_to_door", "B", "front", 3.18, .55, "P2.2.7", [part(2.65, 3.7, -1.35, -1.05, 0, .15, "itu_concrete"), part(2.65, 3.7, -1.05, -.75, 0, .3, "itu_concrete"), part(2.65, 3.7, -.75, -.62, 0, .45, "itu_concrete")])
    put("bush", "B", "front", 4.8, .55, "P2.2.9", [part(4.4, 5.2, -1.5, -.9, 0, .9, "leaf")])
    put("window_frame_front", "B", "front", 7.12, .55, "P2.3.5", [part(6.08, 6.14, -.06, 0, .95, 2.25, "itu_metal"), part(8.09, 8.15, -.06, 0, .95, 2.25, "itu_metal"),
                                                                 part(6.08, 8.15, -.06, 0, 2.19, 2.25, "itu_metal"), part(6.08, 8.15, -.06, 0, .95, 1.01, "itu_metal")])
    put("car_in_street", "B", "front", 8.9, .55, "P10.5.9 P1.2.20 P8.7.17", car(8.0, 9.8, -7.0, -2.6, "y"))
    put("tree", "B", "front", 10.5, .55, "P2.1.13", [part(10.35, 10.65, -3.0, -2.7, 0, 2.5, "itu_wood"), part(9.7, 11.3, -3.65, -2.05, 2.5, 4.1, "leaf")])
    put("rubbish_bins", "B", "front", 12.1, .5, "P2.1.14", [part(11.75, 12.45, -2.65, -2.05, 0, 1.15, "itu_metal")])
    put("ac_on_ground", "B", "front", 13.45, .45, "P2.2.10 P1.4.11", [part(13.05, 13.85, -1.15, -.8, 0, .8, "itu_metal")])
    put("bicycle_and_toys", "B", "front", 14.45, .4, "P2.2.17", [part(14.45, 14.48, -1.6, -.5, .5, .54, "itu_metal"), part(14.44, 14.47, -1.6, -1.05, 0, .65, "itu_metal"),
                                                                part(14.44, 14.47, -1.0, -.5, 0, .65, "itu_metal"), part(14.25, 14.65, -.45, -.2, 0, .35, "itu_chipboard")])
    # west: garden 2.49 m deep (x -2.49..0), street beyond
    put("porch_columns", "B", "west", 1.05, .55, "P2.3.15 P4.6.10", [part(-1.5, -1.2, .55, .85, 0, 3.0, "itu_concrete"), part(-1.5, -1.2, 1.25, 1.55, 0, 3.0, "itu_concrete")])
    put("lamp_post", "B", "west", 2.52, .55, "P2.1.12", [part(-3.2, -3.05, 2.45, 2.6, 0, 6.0, "itu_metal")])
    put("steel_gate", "B", "west", 4.0, .55, "P2.1.5", [part(-2.52, -2.46, 3.4, 4.6, .05, 1.94, "itu_metal")])
    put("garden_furniture", "B", "west", 5.6, .55, "P2.2.8", [part(-1.6, -.8, 5.2, 6.0, .72, .75, "itu_metal")] + legs(-1.6, -.8, 5.2, 6.0, .72, "itu_metal")
        + [part(-1.5, -1.05, 4.75, 5.1, .42, .46, "itu_metal"), part(-1.5, -1.05, 4.75, 4.79, .46, .9, "itu_metal")])
    put("metal_mesh_fence", "B", "west", 7.2, .55, "P2.1.15", bars(-1.2, -1.188, 6.6, 7.8, 0, 1.2, "itu_metal"))
    put("window_frame_west", "B", "west", 8.33, .5, "P2.3.5", [part(-.06, 0, 7.93, 7.99, 1.55, 2.25, "itu_metal"), part(-.06, 0, 8.66, 8.72, 1.55, 2.25, "itu_metal"),
                                                              part(-.06, 0, 7.93, 8.72, 2.2, 2.25, "itu_metal"), part(-.06, 0, 7.93, 8.72, 1.55, 1.6, "itu_metal")])
    put("outdoor_kitchen", "B", "west", 9.6, .55, "P2.2.15", [part(-1.9, -1.3, 9.05, 10.15, 0, .86, "itu_chipboard"), part(-1.9, -1.3, 9.05, 10.15, .86, .9, "itu_marble"),
                                                             part(-1.8, -1.4, 9.2, 9.8, .9, 1.15, "itu_metal")])
    put("shade_sail_and_posts", "B", "west", 10.8, .5, "P2.2.16", [part(-1.9, -1.8, 10.75, 10.85, 0, 2.6, "itu_metal"), part(-.5, -.4, 10.75, 10.85, 0, 2.6, "itu_metal"),
                                                                  part(-1.9, -.4, 10.45, 11.15, 2.6, 2.62, "sofa")])
    # upper and wide objects
    put("balcony_and_rail", "C", "front", 2.5, .55, "P2.3.9", [part(1.6, 3.4, -.9, 0, 3.38, 3.5, "itu_concrete")] + bars(1.6, 3.4, -.9, -.888, 3.5, 4.45, "itu_metal", step=.15, along="x"))
    put("roof_water_tank", "C", "front", 6.0, .55, "P2.3.17 P4.7.17 P1.2.20", [part(5.4, 6.6, .3, 1.5, 7.0, 8.2, "water")])
    put("roof_parapet", "C", "front", 10.5, .55, "P1.4.9 P2.3.10", [part(9.7, 11.3, -.02, .18, 7.0, 8.0, "itu_concrete")])
    put("roof_ac_unit", "C", "front", 13.5, .55, "P4.7.17 P1.4.11", [part(13.0, 14.0, .3, .9, 7.0, 7.8, "itu_metal")])
    put("garage_car_1", "C", "west", 2.5, .8, "P7.2.13", car(-8.4, -3.9, 1.6, 3.4, "x"))
    put("garage_car_2", "C", "west", 4.8, .8, "P7.2.13", car(-8.4, -3.9, 3.9, 5.7, "x"))
    put("palm", "C", "west", 9.0, .55, "P2.1.13", [part(-3.4, -3.1, 8.85, 9.15, 0, 5.0, "itu_wood"), part(-4.0, -2.55, 8.3, 9.7, 4.6, 5.8, "leaf")])
    return O


class Junk:
    name = "junk"

    def __init__(self):
        self.O = objects(); self.rows = []; self.notes = []

    def looks(self, side):
        return {k: [dict(name=f"bv_{n}_{i}", cls="beaver", mat=m, box=b) for n, o in self.O.items() if o["look"] == k for i, (b, m) in enumerate(o["parts"])] for k in ("B", "C")}

    def wanted(self, look, side, starts):
        if look == "B":
            return set(starts)
        lanes = TWIN[side] if look == "A2" else [o["lane"] for o in self.O.values() if o["look"] == "C" and o["side"] == side]
        return {a for a in starts if any(abs(a - u) <= 1.0 for u in lanes)}

    def fake_points(self, look, side):
        return [(o["lane"], 6.0, 0.0, -20) for n, o in enumerate(self.O.values()) if o["side"] == side and o["look"] == look and n % 2 == 0]

    def read(self, st, side, h, dist, files, extent):
        import crane_far_c as C3
        base = np.load(files["A"])

        def subset(look):
            """A restricted to the windows of another look, so that the two maps come from the same antennas"""
            keep = np.isin(base["win"], np.unique(np.load(files[look])["win"]))
            path = files["A"].replace(f"_{self.name}A", f"_{self.name}A{look}ref")
            np.savez_compressed(path, **{k: (base[k][keep] if k in ("H_hollow", "tx", "rx", "win") else base[k]) for k in base.files})
            return path
        q = {look: C3.load(files[look]) for look in files}
        ref = {"B": q["A"]}
        for look in ("C", "A2"):
            if look in files:
                ref[look] = C3.load(subset(look))
        M = {look: C3.lines(q[look], "C") for look in q}
        Mref = {look: C3.lines(ref[look], "C") for look in ref}

        def raised(look, u0, half):
            k = np.abs(q[look]["u"] - u0) <= half
            X, R = q[look]["Az"][k], ref[look]["Az"][k]
            up = X >= R + 3
            return float(X[up].max()) if up.any() else -99.0
        floor = max(raised("A2", u0, .45) for u0 in TWIN[side])
        u = q["A"]["u"]
        corner = [float(q["A"]["Az"][(u >= lo) & (u <= lo + .5)].max()) for lo in (u.min(), u.max() - .5)]
        self.notes.append(f"{side} {h} m: luck floor at the twin lanes {floor:.1f} dB; outer corners on A {corner[0]:.1f} and {corner[1]:.1f} dB (P2.3.18)")
        for name, o in self.O.items():
            if o["side"] != side or o["look"] not in q:
                continue
            look = o["look"]
            lines = new_lines(C3, ref[look], Mref[look], M[look])
            copy = raised(look, o["lane"], o["half"])
            line = 0.1 * sum(abs(x - o["lane"]) <= o["half"] for x, _ in lines)
            self.rows.append(dict(object=name, rows=o["rows"], side=side, row=h, lane=o["lane"], copy=round(copy, 1), line=round(line, 1), under34=copy < -34, under32=copy < -32, under46=copy < -46))

    def write(self, st):
        json.dump(dict(status="made-up" if E.DRY else "simulated", rays=E.RAYS, passes=st["done"], left_out=st["left"], rows=self.rows, notes=self.notes,
                       objects={n: dict(rows=o["rows"], side=o["side"], lane=o["lane"], look=o["look"]) for n, o in self.O.items()}), open(f"{E.OUT}/beaver_junk.json", "w"))
        worst = {}
        for r in self.rows:
            w = worst.setdefault(r["object"], dict(copy=-99.0, line=0.0))
            w["copy"] = max(w["copy"], r["copy"]); w["line"] = max(w["line"], r["line"])
        out = [f"OUTJUNK from 20 m, G502, {'MADE-UP DRY RUN' if E.DRY else 'SIMULATED'}, rays {E.RAYS}, AIM {os.environ.get('AIM')} EVEN {os.environ.get('EVEN')} UNION {os.environ.get('UNION')}",
               f"passes read {st['done']}, left out {st['left']}; dB against the house face's echo; worst pass of each object below",
               f"objects read {len(worst)} of {len(self.O)}; over -34 dB: {' '.join(n for n, w in worst.items() if w['copy'] >= -34) or 'none'}",
               f"over -32 dB: {' '.join(n for n, w in worst.items() if w['copy'] >= -32) or 'none'};  under -46 dB everywhere: {sum(w['copy'] < -46 for w in worst.values())}",
               f"new rule-C line over 0.5 m: {' '.join(n for n, w in worst.items() if w['line'] > 0.5) or 'none'}", ""] + self.notes + ["", "pass        object                 copy  line  rows"]
        for r in self.rows:
            out.append(f"{r['side']:5s} {r['row']}  {r['object']:21s} {r['copy']:6.1f} {r['line']:4.1f}  {r['rows']}" + ("  OVER -34" if not r["under34"] else ""))
        open(f"{E.OUT}/beaver_junk.txt", "w").write("\n".join(out) + "\n")
        print("\n".join(out[:5]), flush=True)


if __name__ == "__main__":
    E.engine(Junk())
