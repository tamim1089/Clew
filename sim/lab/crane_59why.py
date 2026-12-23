"""Why is the 5.9 m row so wrong on G503 street? Each wrong upstairs line (rule C, -32 dB, own floor) is put under the first cause that fits. The same shares for the lines moved 1 m say what chance gives. Simulated, a look.
  python sim/lab/crane_59why.py [house]"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_own_height as H
V, O = H.V, H.O; h = sys.argv[1] if len(sys.argv) > 1 else "G503"; f = H.path(h, "front", "z41_59")
for z in (4.1, 5.9):
    d = dict(np.load(f)); k = (np.abs(d["tx"][:, 2] - z) < .02) & (np.abs(d["rx"][:, 2] - z) < .02); p = f"{H.TMP}/raw_hollow_{h}_front_far20_row{int(z * 100)}.npz"
    np.savez(p, **{n: (x[k] if n in ("tx", "rx", "H_hollow") else x) for n, x in d.items()}); q = H.load(p); q["lim"] = H.UP_LIMIT; M = O.lines(q)
    W = q["W"]; u = q["u"]; up = [w for w in W if w["z"][0] > 3]; dn = [w for w in W if w["z"][0] <= 3]; All = H.R.places(dict(q, W=up)); g = q["gap"]
    on = lambda ws, x, p_: any(w["a"] < x < w["b"] and abs(w["at"] - p_) <= .3 for w in ws)
    bad = [(u[k_], p_) for k_, p_ in M if not any(abs(a - p_) <= .3 for a in All[k_])]
    def causes(L):
        c = dict.fromkeys(("upstairs doorway (wall above the door)", "ground-floor wall depth", "twice an upstairs wall's depth", "within 0.6 m of a garden strip", "past the end of an upstairs wall (0.6 m)", "none of these"), 0)
        for x, p_ in L:
            dp = V.from_face(q, p_)
            if on(up, x, p_): n = 0
            elif on(dn, x, p_): n = 1
            elif any(w["a"] < x < w["b"] and abs(2 * V.from_face(q, w["at"]) - dp) <= .3 for w in up): n = 2
            elif min(abs(dp - g), abs(dp - 2 * g)) <= .6: n = 3
            elif any((w["a"] - .6 < x < w["b"] + .6) and abs(w["at"] - p_) <= .3 for w in up): n = 4
            else: n = 5
            c[list(c)[n]] += 1
        return c
    a, b = causes(bad), causes([(x, p_ + 1.0) for x, p_ in bad])
    print(f"{h} front, {z} m row: {len(M) * .1:.1f} m drawn, {len(bad) * .1:.1f} m on no upstairs wall (face {q['law']:+.1f} dB)")
    for n in a: print(f"   {n:42s} {a[n] * .1:5.1f} m ({a[n] / max(len(bad), 1):.2f})   moved 1 m: {b[n] / max(len(bad), 1):.2f}")
    dep = np.round([V.from_face(q, p_) for x, p_ in bad]).astype(int); print("   wrong metres by depth behind the face:", {int(m): round(float((dep == m).sum()) * .1, 1) for m in sorted(set(dep))})
    lanes = np.array([x for x, p_ in bad]); import villa; fac = next(w for w in villa.WALLS if w["name"] == "facade") if any(w["name"] == "facade" for w in villa.WALLS) else None
    if fac is not None and len(lanes): win = [(a_, b_) for a_, b_, z0, z1, m in fac.get("windows", []) if z0 > 3]; print(f"   in lanes of an upstairs front window: {np.mean([any(a_ <= x <= b_ for a_, b_ in win) for x in lanes]):.2f} (of all lanes {np.mean([any(a_ <= x <= b_ for a_, b_ in win) for x in u]):.2f})")
    near = [(x, V.from_face(q, p_)) for x, p_ in bad if V.from_face(q, p_) < 2]
    if near: print(f"   near-face wrong lines: depth {min(a[1] for a in near):.2f} to {max(a[1] for a in near):.2f} m (middle {np.median([a[1] for a in near]):.2f}), lanes x {sorted({int(a[0]) for a in near})}; ceilings at heights {sorted({round(float(v_[2]), 2) for quad in villa.CEILINGS for v_ in quad})} m, stairs x {villa.STAIRS['x']}")
