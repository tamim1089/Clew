"""Each floor from its own heights, both men on one plan. Frozen rule C (crane_far_v4) and crane_over.union unchanged. Simulated, seen houses. Truth only scores.
Ground floor: the _low file (1.2 and 1.5 m, through the garden wall). Upstairs: the _z41_59 file (4.1 and 5.9 m). LOW=_lf_z12_16 takes the 0.5 to 1.5 GHz file for the ground floor (limit and drawing shift of its own, crane_lf_calc.py). A floor's lines are judged against that floor's walls only.
Doorways, one antenna height at a time: how far the echo in a true doorway lies under the wall beside it (crane_door_low's way; other walls of the SAME floor only are set aside). One side or both, whatever is home.
  python sim/lab/crane_floors.py G503 [G501 ...]        env LOW, HIGH: other file endings (dry tests)"""
import os, sys, io, contextlib, warnings, tempfile, atexit, shutil, time; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_far_v4 as F, crane_over as O, crane_door_low as D
V, R = F.V, F.R
_lf_load = F._load
END = dict(ground=os.environ.get("LOW", "_low"), up=os.environ.get("HIGH", "_z41_59"))
LF = "_lf_z12_16"      # LOW=_lf_z12_16 scores the low band as the ground floor
NAME = dict(ground="GROUND", up="UPSTAIRS")
TMP = tempfile.mkdtemp(prefix="floors_", dir=V.T.TMP); atexit.register(shutil.rmtree, TMP, True)

_focus = V.S.ns["focus_side_fullband"]      # rule C reads only the map with the face delay (the "late_" copy); the other map, rule A's, is left empty here: half the time, same lines
V.S.ns["focus_side_fullband"] = lambda f, *k: _focus(f, *k) if os.path.basename(f).startswith("late_") else (None, np.array([0., 20.]), np.array([-5., 40.]), np.zeros((2, 2)), 0)

LF_LIMIT, LF_SHIFT = float(os.environ.get("LF_LIMIT", -19.0)), .209      # 0.5 to 1.5 GHz. Primary limit of NIGHT.md 12:22: -19.0 dB, strip g +- 0.40 m unjudged. LF_LIMIT=-12.6 (crane_lf_calc.py) is a second print, no mark
_c = R.load
def is_lf(f): return float(np.load(f)["freqs"][-1]) < 2e9

def load(f):
    lf = is_lf(f); V.S.B_SHIFT = LF_SHIFT if lf else .15; V.T.STRIP = .40 if lf else .25
    with contextlib.redirect_stdout(io.StringIO()):
        if lf:      # the colour curves of v4 are for 1.9 to 4.5 GHz: no wall type is read, one limit
            q = _lf_load(f); q["type"], q["lim"] = "not read", LF_LIMIT
        else: q = _c(f)
        q["heard"], _, _, q["law"] = V.heard(f); q["shift"] = V.S.B_SHIFT; q["strip"] = V.T.STRIP
    return q

def lines(q):
    V.S.B_SHIFT, V.T.STRIP = q["shift"], q["strip"]; return O.lines(q)      # the drawing shift is read when the lines are made

def doors(q, floor):
    """{(wall, doorway start): (open or shut, dB wall beside minus doorway)} on one floor"""
    import villa; q = dict(q, W=O.walls(q, (floor,))); u, v, A = q["u"], q["v"], q["Az"]; out = {}; L = {}
    if not q["heard"]: return out
    for x in villa.FURNITURE:
        if x["name"].startswith("door_"): L.setdefault("_".join(x["name"].split("_")[1:-1]), []).append(x["box"])
    for w in q["W"]:
        j = (v >= w["at"] - .05) & (v <= w["at"] + .35)
        if V.unseen_depth(q, V.from_face(q, w["at"])) or not j.any(): continue
        lanes = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not D.other_wall(q, w, x)]
        lev = {k: A[k, j].max() for k in lanes if A[k, j].max() > -900}
        for a, b in w["doors"]:
            door = [lev[k] for k in lev if a <= u[k] <= b]; beside = [lev[k] for k in lev if not any(c <= u[k] <= e for c, e in w["doors"]) and a - 1 <= u[k] <= b + 1]
            if len(door) >= 3 and len(beside) >= 3: out[w["name"], round(a, 1)] = ("shut" if any(l[0] < (a + b) / 2 < l[1] for l in L.get(w["name"], [])) else "open", float(np.median(beside) - np.median(door)))
    return out

def row_files(f, h, s):
    """one file per antenna height (pairs with both ends at it), in this run's own folder"""
    d = dict(np.load(f)); tz, rz = np.round(d["tx"][:, 2], 2), np.round(d["rx"][:, 2], 2); out = {}
    for z in sorted(set(tz.tolist()) & set(rz.tolist())):
        k = (tz == z) & (rz == z); p = f"{TMP}/raw_hollow_{h}_{s}_far20_row{int(round(z * 100))}.npz"
        np.savez(p, **{n: (x[k] if n in ("tx", "rx", "H_hollow") else x) for n, x in d.items()}); out[round(float(z), 2)] = p
    return out

def line(label, sides, floor):
    a, m = O.union(sides, (floor,)), O.union(sides, (floor,), 1.)
    print(f"   {label:24s} shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m, wrong {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m, moved 1 m {m[0] / max(m[1], 1):.2f}")
    return np.array(a, float), np.array(m, float)

if __name__ == "__main__":
    t0 = time.time(); houses = sys.argv[1:]; openv = []; groundv = []; lowband = False
    for h in houses:
        tot = []; print(f"== {h}")
        for floor in ("ground", "up"):
            sides, per = [], {}
            for s in ("front", "back"):
                f = f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10{END[floor]}.npz"
                if not os.path.exists(f): continue
                q = load(f); hz = sorted(set(np.round(np.load(f)["tx"][:, 2], 2).tolist()))
                print(f"{NAME[floor]} {s}: rows {'/'.join(f'{z:.2f}' for z in hz)} m, garden gap {q['gap']:.2f} m (strips at {q['gap']:.2f} and {2 * q['gap']:.2f} m), face {q['law']:+.1f} dB against the mirror law, {'heard' if q['heard'] else 'NOT HEARD'}, type {q['type']}, limit {q['lim']:.1f} dB")
                qf = dict(q, W=O.walls(q, (floor,))); sides.append((qf, lines(qf)))
                for z, p in row_files(f, h, s).items():
                    r = load(p); rf = dict(r, W=O.walls(r, (floor,))); per.setdefault(z, []).append((rf, lines(rf)))
                    for key, (t, d) in doors(r, floor).items(): per.setdefault("d", {}).setdefault((s, *key, t), {})[z] = d
            if not sides: print(f"{NAME[floor]}: no file home"); continue
            dd = per.pop("d", {}); lowband = floor == "ground" and END[floor] == LF; tot.append(line(f"BOTH HEIGHTS, {len(sides)} side(s)", sides, floor))
            for z, x in sorted(per.items()): line(f"{z:.2f} m alone", x, floor)
            for (s, w, a, t), d in sorted(dd.items()):
                print(f"   doorway {s:5s} {w:12s} at x {a:4.1f} {t:4s}: " + ", ".join(f"{z:.2f} m {x:+5.1f} dB" for z, x in sorted(d.items())))
                if floor == "up" and t == "open": openv.append(d)
                if floor == "ground" and t == "open" and lowband: groundv.append(d)
            for t in ("open", "shut"):
                for z in sorted(per):
                    x = [d[z] for k, d in dd.items() if k[3] == t and z in d]
                    if x: print(f"   {t} doorways, {z:.2f} m: {len(x)} views, {sum(y >= 6 for y in x)} at 6 dB or more, median {np.median(x):+.1f} dB")
        if tot:
            a, m = sum(x[0] for x in tot), sum(x[1] for x in tot); sh, wr, mv = a[0] / max(a[1], 1), a[2] / max(a[3], 1), m[0] / max(m[1], 1)
            print(f"MARK B {h}, {len(tot)} of 2 floors: shown {sh:.3f} of {a[1] * .1:.1f} m, wrong {wr:.3f} of {a[3] * .1:.1f} m, moved {mv:.3f}: {'MET' if sh >= .3 and wr <= .3 and mv < .05 else 'NOT MET'}{'' if len(tot) == 2 else ' (one floor only, not the mark)'}")
    both = [d for d in openv if 4.1 in d and 5.9 in d]; good = sum(d[4.1] >= 6 and d[5.9] < 5 for d in both)
    print(f"MARK A ({', '.join(houses)}; the mark is G501 and G503 together): " + (f"{good} of {len(both)} open upstairs views at 6 dB or more at 4.1 m and under 5 dB at 5.9 m: {'MET' if 2 * good >= len(both) else 'NOT MET'}" if both else "no open upstairs view with rows 4.1 and 5.9, not decided"))
    g = [d[1.2] for d in groundv if 1.2 in d]
    if END["ground"] == LF: print("LOW BAND DOOR MARK: " + (f"{sum(x >= 4 for x in g)} of {len(g)} open ground views 4 dB or more at 1.2 m: {'MET' if 2 * sum(x >= 4 for x in g) >= len(g) else 'NOT MET'}" if g else "no open ground view, not decided"))
    print(f"{time.time() - t0:.0f} s")
