"""Two men over the garden wall, one plan (crane_over.py's union, frozen rule C). Of the wrong drawn metres: how many lie on a real SHUT door leaf (solid, only the name is wrong), in an OPEN doorway, or where nothing stands?
A look at seen houses after the scores, simulated. It moves no mark: 'wrong' in the exam stays as it is, the second number only says how often the sentence 'something solid stands here: a wall or a shut door' would be false.
Control: the same count with all doors moved 1 m along their wall's depth, which shows what luck gives.
  python sim/lab/claude_shut_solid.py"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import crane_over as O
R = O.R; T = [0] * 6
for h in ("G501", "G502", "G503", "G504"):
    S = []
    for s in ("front", "back"): q = O.load(h, s); S.append((q, O.lines(q)))
    import villa
    L = {}
    for f in villa.FURNITURE:
        if f["name"].startswith("door_"): L.setdefault("_".join(f["name"].split("_")[1:-1]), []).append(f["box"])
    q0 = S[0][0]; All = R.places(q0, 0.); U = q0["u"]
    def doors(k, shift=0.):
        out = []
        for w in q0["W"]:
            for a, b in w["doors"]:
                if a <= U[k] <= b and w["a"] < U[k] < w["b"]:
                    shut = any(l[0] < (a + b) / 2 < l[1] for l in L.get(w["name"], [])) if w["axis"] == "x" else any(l[2] < (a + b) / 2 < l[3] for l in L.get(w["name"], []))
                    out.append((w["at"] + shift, shut))
        return out
    pool = []
    for q, M in S:
        new = []
        for k, p in M:
            near = [z for z in All[k] if abs(z - p) <= .3]; st = 2 if any(not O.strip(q, z) for z in near) else 1 if near else 0
            same = [e for e in pool if e[0] == k and abs(e[1] - p) <= .3]
            if same: same[0][2] = max(same[0][2], st)
            else: new.append([k, p, st])
        pool += new
    bad = [(k, p) for k, p, st in pool if st == 0]; judged = sum(e[2] != 1 for e in pool); a = O.union(S); assert (a[2], a[3]) == (len(bad), judged), "does not match crane_over.union"
    on = lambda k, p, want, sh=0.: any(abs(z - p) <= .3 and s == want for z, s in doors(k, sh))
    shut = sum(on(k, p, True) for k, p in bad); opn = sum(on(k, p, False) and not on(k, p, True) for k, p in bad); luck = sum(on(k, p, True, 1.) or on(k, p, True, -1.) for k, p in bad) / 2
    none = len(bad) - shut - opn; T = [x + y for x, y in zip(T, (judged, len(bad), shut, opn, none, luck))]
    print(f"{h}: shown {a[0] / a[1]:.2f}, wrong {len(bad) / judged:.2f} of {judged * .1:.1f} m | on a shut door {shut * .1:.1f} m, open doorway {opn * .1:.1f} m, nothing there {none * .1:.1f} m | luck, doors moved 1 m: {luck * .1:.1f} m | 'wall or shut door' false: {(opn + none) / judged:.2f}", flush=True)
print(f"all four: wrong {T[1] / T[0]:.2f}; shut door {T[2] / T[0]:.2f}, open doorway {T[3] / T[0]:.2f}, nothing {T[4] / T[0]:.2f}; luck {T[5] / T[0]:.2f}; 'wall or shut door' false {(T[3] + T[4]) / T[0]:.2f}")
