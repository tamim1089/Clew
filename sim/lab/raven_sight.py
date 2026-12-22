"""Raven: from the true ground floor plan, which metres of inner wall can ever send an echo straight back (or to a second unit) past no other inner wall? No radar, geometry only.
A flat block wall throws the echo like a mirror: one radar hears it only square on; two units hear it when the rays at +a and -a from square are both free.
Usage: python raven_sight.py G502 (one villa per run). Doorways count as open below 2.1 m, outer wall may be crossed, furniture ignored."""
import os, sys
os.environ.update(HARD="1", VILLA=sys.argv[1], SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
HIGH = os.environ.get("HIGH") == "1"   # rays above the door tops (2.1 m, e.g. a 2.3 m pole): doorways are closed
Dp = V.OUT["depth"]; W = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]
def free(P, d, own):
    """sides hit if the ray from P along d leaves the house without crossing another inner wall, else None"""
    ts = [((15. - P[0]) / d[0], "east") if d[0] > 1e-9 else ((-P[0] / d[0], "west") if d[0] < -1e-9 else (1e9, "")), ((Dp - P[1]) / d[1], "back") if d[1] > 1e-9 else ((-P[1] / d[1], "front") if d[1] < -1e-9 else (1e9, ""))]
    tx, side = min(ts)
    for n, w in enumerate(W):
        i = 0 if w["axis"] == "x" else 1; j = 1 - i    # wall runs along coordinate i at coordinate j = at
        if n == own or abs(d[j]) < 1e-9: continue
        t = (w["at"] - P[j]) / d[j]
        if t <= .08 or t >= tx: continue
        s = P[i] + t * d[i]
        if w["a"] <= s <= w["b"] and (HIGH or not any(u <= s <= v for u, v in w["doors"])): return None
    return side
angles = [0, 10, 20, 30, 45, 60]; pts = []
for n, w in enumerate(W):
    for s in np.arange(w["a"] + .05, w["b"], .1):
        if any(u <= s <= v for u, v in w["doors"]): continue
        i = 0 if w["axis"] == "x" else 1; P = np.zeros(2); P[i] = s; P[1 - i] = w["at"]; got = {}
        for a in angles:
            for face in (1, -1):
                for sg in ((1,) if a == 0 else (1, -1)):
                    nrm = np.zeros(2); nrm[1 - i] = face; tan = np.zeros(2); tan[i] = sg
                    r = np.radians(a); d1 = np.cos(r) * nrm + np.sin(r) * tan; d2 = np.cos(r) * nrm - np.sin(r) * tan
                    s1, s2 = free(P, d1, n), free(P, d2, n)
                    if s1 and s2: got.setdefault(a, set()).update({(s1, s2)})
        pts.append((w["name"], s, got))
L = len(pts) * .1
def share(ok): return sum(ok(g) for _, _, g in pts) / len(pts)
one = share(lambda g: 0 in g); front = share(lambda g: ("front", "front") in g.get(0, ()))
two = {m: share(lambda g: any(a in g for a in angles if a <= m)) for m in (10, 20, 30, 45, 60)}
print(f"{sys.argv[1]}: {len(W)} inner walls, {L:.1f} m | one radar, square on: all four sides {one:.2f}, front only {front:.2f} | two units, up to " + ", ".join(f"{m} deg {v:.2f}" for m, v in two.items()) + f" | wall heights {sorted({tuple(w['z']) for w in W})}")
hid = {}
for name, s, g in pts:
    if 0 not in g: hid.setdefault(name, []).append((s, bool(g)))
for k, v in hid.items(): print(f"   not square on: {k} {len(v)*.1:.1f} m, of which a second unit could reach {sum(x for _, x in v)*.1:.1f} m")
for side in ("front", "back", "west", "east"): print(f"   square on from {side}: {share(lambda g: (side, side) in g.get(0, ())):.2f}", end="")
print()
by = {}
for name, s, g in pts:
    for a, b in g.get(0, ()):
        if a == b: by.setdefault(name, {}).setdefault(a, []).append(s)
for k, v in by.items(): print(f"   place for {k}: " + "; ".join(f"{side} face, along wall {min(q):.1f} to {max(q):.1f} m ({len(q) * .1:.1f} m)" for side, q in v.items()))
ax = {w["name"]: w["axis"] for w in W}
for k, lab in (("y", "front-to-back walls (west+east)"), ("x", "left-to-right walls (front+back)")):
    q = [0 in g for name, s, g in pts if ax[name] == k]; print(f"AXIS {sys.argv[1]} {lab}: {len(q) * .1:.1f} m, square on {sum(q) / len(q):.2f}")
