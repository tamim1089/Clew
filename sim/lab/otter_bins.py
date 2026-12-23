"""Otter: where the wrong ground-floor lines of the frozen reader come from (strict count). Seen houses only. SIMULATED.  slot.sh python sim/lab/otter_bins.py G501"""
import sys, io, os, contextlib, json, importlib; h = sys.argv[1]; assert h in ("G501", "G502", "G503", "G504")
exec(open("sim/lab/raven_house.py").read().split("def work():")[0])
import numpy as np, crane_own_height as C
with contextlib.redirect_stdout(io.StringIO()):
    one, _ = readers(C); Q = [C.load(C.path(h, s, "over")) for s in ("front", "back")]; sides = [(q, one(q)) for q in Q]
    os.environ.update(VILLA=h, HARD="1", SIDE="front"); import villa as V; importlib.reload(V)
D = plan(sides, RING); q0 = Q[0]; V_ = C.O.V
G = C.R.places(dict(q0, W=C.O.walls(q0, ("ground",)))); U = C.R.places(dict(q0, W=C.O.walls(q0, ("up",))))
NAMES = ["second line, same wall", "a other floor's wall", "b wall 0.3-0.6 nearer", "c true wall + g or 2g", "d twice a true depth", "e door or window gap", "f furniture, stairs, slab edge", "g nothing there"]
def edges():
    out = []
    for f in V.FURNITURE:
        x0, x1, y0, y1, z0, z1 = f["box"]
        if z0 < 3.0 and not f["name"].startswith("door_"): out.append((x0, x1, y0, y1))
    S = V.STAIRS; out.append((S["x"][0], S["x"][1], S["y0"], S["y0"] + S["n"] * S["run"]))
    for s in getattr(V, "SLABS", []):
        b = s.get("box") if isinstance(s, dict) else s
        try: x0, x1, y0, y1 = [float(v) for v in b[:4]]
        except Exception: continue
        out += [(x0, x1, y0, y0), (x0, x1, y1, y1)]
    return out
E = edges()
def gap_at(x, p):
    for w in V.WALLS:
        if w["axis"] == "x" and w["z"][0] < 3 and abs(p - w["at"]) <= .3:
            if any(a <= x <= b for a, b in w.get("doors", [])) or any(o[0] <= x <= o[1] and o[2] < 3 for o in w.get("windows", [])): return True
    return False
KIND = []
def kind(x, p):
    for w in V.WALLS:
        if w["axis"] == "x" and w["z"][0] < 3 and abs(p - w["at"]) <= .3:
            if any(o[0] <= x <= o[1] and o[2] < 3 for o in w.get("windows", [])): return "window"
            for a, b in w.get("doors", []):
                if a <= x <= b:
                    shut = any(f["name"].startswith("door_") and w["name"] in f["name"] and f["box"][0] - .05 <= x <= f["box"][1] + .05 for f in V.FURNITURE)
                    return "shut door" if shut else "open doorway"
def sorter(D):
    B = np.zeros(8); n = 0; KIND.clear()
    for k, w in enumerate(G):
        d = D.get(k, []); seen = [z for z in w if any(not C.O.strip(q, z) for q in Q)]; hid = [z for z in w if z not in seen]
        ok = {i for i, _ in pairs(d, seen, .3)}; out = {i for i, p in enumerate(d) if i not in ok and any(abs(p - z) <= .3 for z in hid)}; n += len(d) - len(out)
        for i, p in enumerate(d):
            if i in ok or i in out: continue
            x = q0["u"][k]; men = [q for q, M in SRC if any(j == k and abs(r - p) <= .31 for j, r in M)] or Q
            F = lambda q, z: V_.from_face(q, z)
            if any(abs(p - z) <= .3 for z in seen): b = 0
            elif any(abs(p - z) <= .3 for z in U[k]): b = 1
            elif any(.3 < F(q, p) - F(q, z) <= .6 for q in men for z in w): b = 2
            elif any(abs(F(q, p) - F(q, z) - m * q["gap"]) <= .3 for q in men for z in w for m in (1, 2) if F(q, z) > 0): b = 3
            elif any(F(q, z) > 0 and abs(F(q, p) - 2 * F(q, z)) <= .3 for q in men for z in w): b = 4
            elif gap_at(x, p): b = 5; KIND.append(kind(x, p))
            elif any(x0 <= x <= x1 and y0 - .3 <= p <= y1 + .3 for x0, x1, y0, y1 in E): b = 6
            else: b = 7
            B[b] += 1
    return B, n
SRC = sides; B, n = sorter(D); print(h, {k: round(KIND.count(k) * .1, 1) for k in sorted(set(KIND))}); rng = np.random.default_rng(1); R = np.zeros(8)
for _ in range(60):
    Z = {k: list(rng.uniform(1.2, q0["deep"] - .6, len(d))) for k, d in D.items()}; SRC = [(q, [(k, z) for k, L in Z.items() for z in L]) for q in Q]; R += sorter(Z)[0]
json.dump(dict(B=list(B), n=n, R=list(R / max(R.sum(), 1)), names=NAMES, slabs=len(E)), open(f"/tmp/claude-1000/s/314614984985/scratchpad/bins_{h}.json", "w"))
print(h, "wrong", B.sum() * .1, "of", n * .1, "m =", round(float(B.sum() / max(n, 1)), 2), [round(float(v) * .1, 1) for v in B])
