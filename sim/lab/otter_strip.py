"""Otter: how much real ground-floor wall the low band's left-out strip hides (g +- 0.40 m). Geometry from the plans, no echo, no low band file read. CALCULATED."""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
V, R = O.V, O.R
TOT = {}
for h in ("G501", "G502", "G503", "G504"):
    q = {}
    for s, end in (("front", ""), ("back", "_over")):
        with contextlib.redirect_stdout(io.StringIO()): q[s] = R.load(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10{end}.npz")
    P = R.places(dict(q["front"], W=O.walls(q["front"], ("ground",))))
    def hid(s, z, w, twice): d = V.from_face(q[s], z); g = q[s]["gap"]; return abs(d - g) <= w or (twice and abs(d - 2 * g) <= w) or d < 1.2
    n = sum(map(len, P)); out = [f"{h}: {n * .1:.1f} m of ground wall places; gap front {q['front']['gap']:.2f}, back {q['back']['gap']:.2f} m"]
    for label, w, twice in (("g+-0.40", .4, False), ("g and 2g +-0.40", .4, True)):
        a = [sum(hid(s, z, w, twice) for m in P for z in m) for s in ("front", "back")]; b = sum(hid("front", z, w, twice) and hid("back", z, w, twice) for m in P for z in m)
        out.append(f"{label}: hidden front {a[0] * .1:.1f}, back {a[1] * .1:.1f}, both sides {b * .1:.1f} m")
        t = TOT.setdefault(label, np.zeros(4)); t += [a[0], a[1], b, n]
    print(" | ".join(out))
for k, t in TOT.items(): print(f"ALL {k} (with the first 1.2 m): front {t[0] / t[3]:.0%}, back {t[1] / t[3]:.0%}, hidden from both {t[2] / t[3]:.0%} = {t[2] * .1:.1f} of {t[3] * .1:.1f} m")
