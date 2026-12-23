"""Doorways at rows 1.2 and 1.5 m with the street garden wall taken out, read exactly as step 1 of crane_door.py. Simulated, seen houses, diagnosis only.
Mark, written in docs/debate/NIGHT.md before these files existed: open doorways fall 6 dB or more under the wall beside them in at least half of the views, all houses together. Shut doors are read apart and decide nothing.
  python sim/lab/crane_door_low.py                reads whatever of the three low files is home
  python sim/lab/crane_door_low.py <low files>    (names must be raw_hollow_<house>_front_far20_<kind>.npz)"""
import os, sys, io, glob, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
V, R = F.V, F.R

def other_wall(q, w, u): return any(o is not w and abs(o["at"] - w["at"]) <= .5 and o["a"] < u < o["b"] and not any(c <= u <= e for c, e in o["doors"]) for o in q["W"])

def views(f):
    """{(wall, doorway start): (shut or open, ground or upstairs, dB wall beside minus doorway)}"""
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f); heard = V.heard(f)[0]
    if not heard: print(f"   {os.path.basename(f)}: house face NOT HEARD, no views"); return {}
    import villa; u, v, A = q["u"], q["v"], q["Az"]; L = {}; out = {}
    for x in villa.FURNITURE:
        if x["name"].startswith("door_") and "doors_open" not in f: L.setdefault("_".join(x["name"].split("_")[1:-1]), []).append(x["box"])
    for w in q["W"]:
        if V.unseen_depth(q, V.from_face(q, w["at"])): continue
        j = (v >= w["at"] - .05) & (v <= w["at"] + .35)
        if not j.any(): continue
        lanes = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not other_wall(q, w, x)]
        door_of = lambda k: next(((a, b) for a, b in w["doors"] if a <= u[k] <= b), None)
        lev = {k: A[k, j].max() for k in range(len(u)) if A[k, j].max() > -900}
        for a, b in w["doors"]:
            door = [lev[k] for k in lanes if a <= u[k] <= b and k in lev]; beside = [lev[k] for k in lanes if door_of(k) is None and (a - 1 <= u[k] < a or b < u[k] <= b + 1) and k in lev]
            if len(door) >= 3 and len(beside) >= 3:
                shut = any(l[0] < (a + b) / 2 < l[1] for l in L.get(w["name"], []))
                out[w["name"], round(a, 1)] = ("shut" if shut else "open", "upstairs" if w["z"][0] > 3 else "ground", float(np.median(beside) - np.median(door)))
    return out

def rows(f): return "/".join(f"{z:.2f}" for z in sorted(set(np.round(np.load(f)["tx"][:, 2], 2).tolist())))

if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob("results/neon/raw_hollow_G50[134]_front_far20_pole_back10_low_v_raven_yard_gone.npz"))
    if not files: sys.exit("no low file is home yet")
    total = {"open": [], "shut": []}; ground = []
    for f in files:
        h = os.path.basename(f).split("_")[2]; print(f"== {h}: {os.path.basename(f)}, rows {rows(f)} m"); low = views(f)
        pole = {}
        for end in ("", "_over"):
            p = f"results/neon/raw_hollow_{h}_front_far20_pole_back10{end}.npz"
            if os.path.exists(p): pole[rows(p)] = views(p)
        for key, (t, floor, d) in low.items():
            total[t].append(d); ground += [d] if t == "open" and floor == "ground" else []
            print(f"   {key[0]:13s} at x {key[1]:5.1f} {t:4s} {floor:8s}: low rows {d:+5.1f} dB" + "".join(f" | pole {n} m {pole[n][key][2]:+5.1f}" if key in pole[n] else f" | pole {n} m no view" for n in pole))
    for t, d in total.items():
        print(f"{t}: {len(d)} views in {len(files)} file(s), {sum(x >= 6 for x in d)} at 6 dB or more, median {np.median(d) if d else float('nan'):+.1f} dB")
    d = total["open"]
    print(f"MARK ({len(files)} of 3 files): " + ("no open doorway view, not decided" if not d else f"{sum(x >= 6 for x in d)} of {len(d)} open views at 6 dB or more: {'MET' if sum(x >= 6 for x in d) * 2 >= len(d) else 'NOT MET'}") + f" | ground floor only (not the mark): {sum(x >= 6 for x in ground)} of {len(ground)}")
