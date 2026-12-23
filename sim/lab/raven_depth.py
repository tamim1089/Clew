"""Why walls are drawn too deep, and whether front against back removes it. Stored scans G501-G504, two men over the garden wall, frozen rule C. Simulated; a LOOK, the rule was chosen after seeing G503.
RULE, fixed before the first score (no knowledge of the house): pair each street line with the back line of the same lane (+-1 lane) with -0.2 <= p_street - p_back <= 1.2 m, nearest first. e = median (p_street - p_back) / 2.
With 10 pairs or more, move every street line by -e and every back line by +e (each toward its own man); with fewer, move nothing.
  /home/hex/ai-bridge/slot.sh python sim/lab/raven_depth.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
R = O.R
def estimate(A, B):
    d = []
    for k, p in A:
        n = [p - r for j, r in B if abs(j - k) <= 1 and -.2 <= p - r <= 1.2]
        if n: d.append(min(n, key=abs))
    return (float(np.median(d)) / 2 if len(d) >= 10 else 0.), len(d)

ERR = {}; TOT = [np.zeros(6), np.zeros(6)]
for h in ("G501", "G502", "G503", "G504"):
    S = []
    with contextlib.redirect_stdout(io.StringIO()):
        for s in ("front", "back"): q = O.load(h, s); S.append((s, q, O.lines(q)))
    import villa as V
    e, n = estimate(S[0][2], S[1][2]); out = f"{h}: pairs {n}, e = {e:+.2f} m"
    for i, sides in enumerate(([(q, M) for s, q, M in S], [(q, [(k, p - e if s == "front" else p + e) for k, p in M]) for s, q, M in S])):
        a, m = O.union(sides), O.union(sides, shift=1.); g, u = O.union(sides, ("ground",)), O.union(sides, ("up",))
        TOT[i] += [a[0], a[1], a[2], a[3], m[0], m[1]]
        out += f"\n  {'old' if not i else 'new'}: shown {a[0] / a[1]:.2f} of {a[1] * .1:.1f} m, wrong {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m, moved 1 m {m[0] / max(m[1], 1):.2f} | ground {g[0] / max(g[1], 1):.2f}, up {u[0] / max(u[1], 1):.2f}"
    print(out, flush=True)
    for s, q, M in S:
        for k, p in M:
            x = q["u"][k]; c = [((p - w["at"]) * (1 if s == "front" else -1), "up" if w["z"][0] > 3 else "ground") for w in V.WALLS if w["axis"] == "x" and w["name"] not in ("facade", "back") and w["a"] < x < w["b"]]
            if c:
                d, fl = min(c, key=lambda t: abs(t[0]))
                if abs(d) <= .6: ERR.setdefault((h, fl), []).append(d); ERR.setdefault(("all", fl), []).append(d)
for i, t in enumerate(TOT): print(f"all four {'old' if not i else 'new'}: shown {t[0] / t[1]:.3f}, wrong {t[2] / t[3]:.3f} of {t[3] * .1:.1f} m, moved {t[4] / t[5]:.3f}")
print("signed depth error, + = farther from the man than the wall (lines within 0.6 m of a wall of that lane):")
for k in sorted(ERR): d = np.array(ERR[k]); print(f"  {k[0]} {k[1]:6s}: median {np.median(d):+.2f} m, {len(d) * .1:.1f} m of line, {np.mean(d > .3):.2f} of it over +0.30")
