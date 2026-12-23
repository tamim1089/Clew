"""Two men over the garden wall, one plan (crane_over.py's union). The frozen rule picks its level limit by reading the wall type (-32 dB hollow, -44.6 dB solid), and reads 'solid' on some houses although every scan here is of hollow block.
What if every house used the same limit? A look at seen houses, simulated, after the scores: it can only suggest a rule for unseen houses, never pass.
Printed per limit: shown / wrong / false as 'wall or shut door' (claude_shut_solid.py) / shown when the plan is moved 1 m.   python sim/lab/claude_one_limit.py"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import crane_over as O
R, V = O.R, O.V; H = ("G501", "G502", "G503", "G504"); LIM = list(range(-46, -27, 2)); out = {}
def lines(q, lim): return [(k, p) for k, p in R.lines(q, "C", lim) if not V.unseen_depth(q, V.from_face(q, p))] if q["heard"] else []
for h in H:
    Q = [O.load(h, s) for s in ("front", "back")]; import villa
    L = {}
    for f in villa.FURNITURE:
        if f["name"].startswith("door_"): L.setdefault("_".join(f["name"].split("_")[1:-1]), []).append(f["box"])
    q0 = Q[0]; U = q0["u"]; All = R.places(q0, 0.); leaf = {}
    for k in range(len(U)):
        leaf[k] = [w["at"] for w in q0["W"] for a, b in w["doors"] if a <= U[k] <= b and w["a"] < U[k] < w["b"] and any((l[0] < (a + b) / 2 < l[1]) if w["axis"] == "x" else (l[2] < (a + b) / 2 < l[3]) for l in L.get(w["name"], []))]
    print(h, "frozen limits", [round(float(q["lim"]), 1) for q in Q], "type read", [q["type"] for q in Q], flush=True)
    for lim in LIM:
        S = [(q, lines(q, lim)) for q in Q]; a, m = O.union(S), O.union(S, shift=1.); pool = []
        for q, M in S:
            pool += [(k, p) for k, p in M if not any(j == k and abs(r - p) <= .3 for j, r in pool)]
        bad = [(k, p) for k, p in pool if not any(abs(z - p) <= .3 for z in All[k])]; sh = sum(any(abs(z - p) <= .3 for z in leaf[k]) for k, p in bad)
        out[h, lim] = (a[0] / a[1], a[2] / max(a[3], 1), (a[2] - sh) / max(a[3], 1), m[0] / max(m[1], 1))
print("limit  " + "   ".join(f"{h:>20s}" for h in H) + "   houses with shown 0.30, wrong 0.30, moved under 0.05 | same with 'wall or shut door'")
for lim in LIM:
    r = [out[h, lim] for h in H]; ok = lambda i: sum(x[0] >= .3 and x[i] <= .3 and x[3] < .05 for x in r)
    print(f"{lim:4d}   " + "   ".join("/".join(f"{y:.2f}" for y in x) for x in r) + f"   {ok(1)} of 4 | {ok(2)} of 4")
