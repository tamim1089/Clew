"""Hollow against solid walls, same windows (G502 west far pole and pole_even). Per true wall: level of its echo and of the nearest place in the same lane with no wall, both against the face and absolute. Then rule C at lower limits on the solid file. Simulated. Truth only scores."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v3 as V3, crane_far_c as R
P = "results/neon/raw_hollow_G502_west_far20_{}.npz"; Q = {}
for k, n in (("hollow", "pole"), ("solid", "pole_even")):
    q, M = V3.face(P.format(n), say=True); Q[k] = (q, M, V3.heard(P.format(n))[1]); d = np.load(P.format(n))
    print(k, "pairs", len(d["tx"]), "rays", int(d["rays"]), "aim", d["aim"] if "aim" in d.files else "-", "| rule C draws", round(len(M) * .1, 1), "m")
q = Q["hollow"][0]; u, v = q["u"], q["v"]; dep = q["deep"] - v if q["flip"] else v
W = sorted(q["W"], key=lambda w: w["at"]); truth = [[w["at"] for w in q["W"] if w["a"] < x < w["b"]] for x in u]
free = [np.flatnonzero((dep >= 1.3) & (dep <= 14) & (np.min([np.abs(dep - z) for z in truth[k]] + [np.full(len(dep), 9.)], 0) >= .6)) for k in range(len(u))]
print("\nwall (depth, floor)         metres | wall echo vs face: hollow -> solid | no-wall place vs face: hollow -> solid | (absolute change: wall, no-wall)")
allw, alln, lv = [], [], {k: Q[k][2] for k in Q}
for w in W:
    I = [k for k in range(len(u)) if w["a"] < u[k] < w["b"] and not V3.T.C.near(np.array([u[k]]), w["doors"], 0)[0]]
    at = w["at"]; r = {}
    for kind in Q:
        A = Q[kind][0]["Az"]; a, b = [], []
        for k in I:
            j = np.abs(dep - at) <= .25; f = free[k]
            if not j.any() or not len(f): continue
            c = dep[f][np.argmin(np.abs(dep[f] - at))]; h = f[np.abs(dep[f] - c) <= .25]
            a.append(A[k, j].max()); b.append(A[k, h].max())
        r[kind] = (np.median(a), np.median(b)) if a else None
    if r["hollow"] is None: continue
    (a1, b1), (a2, b2) = r["hollow"], r["solid"]; allw.append((len(I), a1, a2)); alln.append((len(I), b1, b2))
    print(f"{w['name']:14s} {at:5.2f} {'up' if w['z'][0] > 3 else 'gr'} {len(I) * .1:5.1f} | {a1:6.1f} -> {a2:6.1f} | {b1:6.1f} -> {b2:6.1f} | {a2 - a1 + lv['solid'] - lv['hollow']:+.1f}, {b2 - b1 + lv['solid'] - lv['hollow']:+.1f}")
med = lambda rows, i: float(np.median(np.concatenate([[r[i]] * r[0] for r in rows])))
print(f"all walls, weighted by metres: wall echo {med(allw, 1):.1f} -> {med(allw, 2):.1f} dB | no-wall place {med(alln, 1):.1f} -> {med(alln, 2):.1f} dB | face echo {lv['hollow']:.1f} -> {lv['solid']:.1f} dB")
print("\nsolid file, rule C at lower limits (limit: shown of all walls / wrong, metres drawn | with wall echoes cut: metres drawn | walls moved 2.5 m)")
q2 = Q["solid"][0]; both = ("ground", "up")
for lim in (-32, -36, -40, -44, -48, -52):
    keep = lambda M: [(k, p) for k, p in M if not V3.unseen_depth(q2, V3.from_face(q2, p))]
    M = keep(R.lines(q2, "C", lim)); a = V3.score(q2, M, both); m = V3.score(q2, M, both, 2.5); c = keep(R.lines(q2, "C", lim, R.walls_cut(q2)))
    print(f"  {lim}: {a[0] / a[1]:.2f} / {a[2] / a[3] if a[3] else 0:.2f}, {a[3] * .1:5.1f} m | cut {len(c) * .1:5.1f} m | moved {m[0] / m[1]:.2f}")

# Badger's rule: depth to 10 m only; and is the floor under the walls radio noise or the house's own clutter?
for kind in Q:
    q_, M, _ = Q[kind]; cut = [w for w in q_["W"] if w["at"] < 10]; qq = dict(q_, W=cut); d = [p for k, p in M if V3.from_face(q_, p) < 10]
    for lim in ((-32,) if kind == "hollow" else (-32, -44)):
        Mk = [(k, p) for k, p in R.lines(q_, "C", lim) if V3.from_face(q_, p) < 10 and not V3.unseen_depth(q_, V3.from_face(q_, p))]
        a = V3.score(qq, Mk, ("ground", "up")); c = [(k, p) for k, p in R.lines(q_, "C", lim, R.walls_cut(q_)) if V3.from_face(q_, p) < 10 and not V3.unseen_depth(q_, V3.from_face(q_, p))]
        print(f"under 10 m, {kind} at {lim}: shown {a[0] / a[1]:.2f} of {a[1] * .1:.1f} m, wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m, cut {len(c) * .1:.1f} m; shallowest line {min((V3.from_face(q_, p) for k, p in Mk), default=0):.2f} m")
for n in ("pole", "pole_even"):
    for noise in (True, False):
        _, x, d, M, _ = V3.S.ns["focus_side_fullband"](P.format(n), "G502", "west", add_thermal_noise=noise)
        face = np.nanmedian(np.nanmax(M[:, np.abs(d) <= .25], 1)); I = (x > .5) & (x < 11)
        print(f"{n} noise {noise}: median level against face", {f"{a}-{a + 2} m": round(float(np.nanmedian(M[I][:, (d >= a) & (d < a + 2)]) - face), 1) for a in (6, 9, 12)})
