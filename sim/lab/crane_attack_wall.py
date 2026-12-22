"""Control for claude_wall_rule.py (frozen): what it draws when the house has few or no inner walls. Wall echoes are cut out of the cached west/east maps (+-0.4 m), NOT new traces. Also what sets the limit. Truth used to cut and count. Simulated. No arguments."""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_wall_rule as R, claude_own_level as O, crane_controls as C
assert hashlib.sha256(open("sim/lab/claude_wall_rule.py", "rb").read()).hexdigest()[:16] == "93b795336bb97c44"
for h in ("G501", "G502", "G503", "G504", "G505"):
    u, v, Aw, Ae = O.maps(h); W = [w for w in C.plan(h) if w["axis"] == "y"]; n = len(u)
    near = np.zeros((n, len(v)), bool)
    for w in W: near |= ((u > w["a"]) & (u < w["b"]))[:, None] & (np.abs(v - w["at"]) <= .4)[None, :]
    out = []
    for f in (1., .5, .25, 0.):
        res = []
        for flip in (False, True):
            keep = np.arange(n) < f * n; keep = keep[::-1] if flip else keep; cut = near & ~keep[:, None]
            lim, M = R.draw(u, v, np.where(cut, -999., Aw), np.where(cut, -999., Ae))
            false = sum(not any(keep[k] and w["a"] < u[k] < w["b"] and abs(w["at"] - p) <= .3 for w in W) for k, p in M) * .1
            res.append((false, len(M) * .1, lim))
        out.append(f"{f:.0%}: {min(r[0] for r in res):.1f}-{max(r[0] for r in res):.1f} of {min(r[1] for r in res):.1f}-{max(r[1] for r in res):.1f} m (limit {min(r[2] for r in res):.0f} to {max(r[2] for r in res):.0f})")
    print(f"{h} wrong metres drawn, walls left in | " + " | ".join(out))
import claude_wall_rule_fb as FB
u, v, a, b = FB.maps("G504"); A = np.maximum(a, b); W = [w for w in C.plan("G504") if w["axis"] == "x"]; top = A.max(axis=1); ref = O.ref(a, b, 75); loud = np.flatnonzero(top >= ref); got = {}
for k in loud:
    p = v[A[k].argmax()]; name = next((w["name"] for w in W if w["a"] < u[k] < w["b"] and abs(w["at"] - p) <= .3), "no wall there"); got[name] = got.get(name, 0) + .1
print(f"G504 front/back: the {len(loud)*.1:.1f} m of lanes at or above the 75th percentile ({ref:.1f} dB) peak on:", {k: round(x, 1) for k, x in got.items()})
