"""DOOR FINDER test, frozen (mark in docs/debate/NIGHT.md). Upper floor, 4.1 m row, 8 m of walk, 6 dB under the wall beside, window -0.20 to +1.20 m, the depth picked on the wall beside. Simulated.
It finds doorways in walls whose place is TOLD by the plan (diagnosis); it does not tell open from shut. Same working as crane_depth_window.py.
  python sim/lab/crane_door_finder.py <z41_59 or z41_41 file> [...]       the mark is the pool of the G501 front, G503 back and G501 back files"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_focus as F, crane_door_low as D
Z, L, DROP, WIN = 4.1, 8., 6., (-.2, 1.2); SEEN = "raw_hollow_G503_front_"; u = np.arange(.5, 14.5, .1)

def one(f):
    """(doorways: (first wall?, shut?, found?), plain stretches: (first?, called?))"""
    s = F.Scan(f); boxes = {}; doors, plain = [], []
    for x in s.V.FURNITURE:
        if x["name"].startswith("door_"): boxes.setdefault("_".join(x["name"].split("_")[1:-1]), []).append(x["box"])
    W = [w for w in s.W if w["z"][0] > 3]; wall_at = lambda w, x: w["a"] < x < w["b"]
    for w in W:
        if not w["doors"]: continue
        lanes = [x for x in u if wall_at(w, x) and not D.other_wall(dict(W=W), w, x)]
        if len(lanes) < 6: continue
        X = np.array(lanes); depths = s.depth(w["at"]) + np.arange(WIN[0], WIN[1] + .001, .03); A = np.array([s.level(Z, x, depths, (L,))[:, 0] for x in lanes])
        indoor = lambda x: any(c - .15 <= x <= e + .15 for c, e in w["doors"])
        def first(a, b):      # no wall of this floor stands nearer the scanned face in most lanes of the stretch (a doorway there counts as open)
            behind = [any(o is not w and wall_at(o, x) and not any(c <= x <= e for c, e in o["doors"]) and s.depth(o["at"]) < s.depth(w["at"]) - .2 for o in W) for x in np.arange(a, b + .01, .1)]
            return np.mean(behind) < .5
        def drop(a, b):
            door = np.flatnonzero((X >= a + .15) & (X <= b - .15)); beside = np.array([i for i, x in enumerate(X) if not indoor(x) and not (a <= x <= b) and a - 1.2 <= x <= b + 1.2], int)
            if len(door) < 3 or len(beside) < 3: return None
            k = int(np.median(A[beside], 0).argmax()); return 20 * np.log10((np.median(A[beside, k]) + 1e-30) / (np.median(A[door, k]) + 1e-30))
        for a, b in w["doors"]:
            d = drop(a, b)
            if d is not None: doors.append((first(a, b), any(l[0] < (a + b) / 2 < l[1] and l[4] > 3 for l in boxes.get(w["name"], [])), d >= DROP, d, w["name"], a))
        for a, b in w["doors"]:      # stretches of plain wall as wide as each doorway, side by side, each counted once
            for c in np.arange(w["a"] + .1, w["b"] - (b - a), b - a):
                if not any(c - .15 < e and c + (b - a) + .15 > d_ for d_, e in w["doors"]) and (w["name"], round(c, 1)) not in [p[3:] for p in plain]:
                    d = drop(c, c + b - a)
                    if d is not None: plain.append((first(c, c + b - a), d >= DROP, d, w["name"], round(c, 1)))
    return doors, plain

def report(name, doors, plain):
    say = lambda L_: f"{sum(x[2] for x in L_)} of {len(L_)}"
    print(f"{name}")
    for label, first in (("first walls", True), ("walls behind a wall", False)):
        d = [x for x in doors if x[0] == first]; p = [x for x in plain if x[0] == first]
        print(f"   {label:20s} doorways found {say(d)} (open {say([x for x in d if not x[1]])}, shut {say([x for x in d if x[1]])}) | plain stretches called doorway {sum(x[1] for x in p)} of {len(p)}")
    for t, shut in (("open", False), ("shut", True)):
        x = [r[3] for r in doors if r[1] == shut]
        if x: print(f"   {t} doorways: middle drop {np.median(x):+.1f} dB over {len(x)}")

if __name__ == "__main__":
    PD, PP, pool = [], [], []
    for f in sys.argv[1:]:
        d, p = one(f); n = os.path.basename(f); seen = n.startswith(SEEN); report(n + ("  (seen, not in the pool)" if seen else ""), d, p); sys.stdout.flush()
        if not seen: PD += d; PP += p; pool.append(n)
    if pool:
        report(f"POOLED over {len(pool)} file(s)", PD, PP); fd = [x for x in PD if x[0]]
        found = sum(x[2] for x in fd) / max(len(fd), 1); called = sum(x[1] for x in PP) / max(len(PP), 1)
        print(f"MARK ({len(pool)} of 3 files): first-wall doorways {found:.2f} (0.50 or more), plain stretches called {called:.2f} (0.10 or less): " + ("MET" if fd and PP and found >= .5 and called <= .1 else "NOT MET" if fd and PP else "not decided"))
