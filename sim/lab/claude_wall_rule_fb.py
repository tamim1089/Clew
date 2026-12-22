"""The frozen wall rule (claude_wall_rule.py: 7 dB under the house's own loudest inner echoes, 15 cm nearer) on front and back scans: walls running left to right. Simulated.
Same three numbers, nothing set on front or back data. Written before I saw any front or back score. Limit R is taken from front and back lanes themselves.
Lines as before: 0.50 shown or more, 0.30 wrong or less, walls moved under half. Prediction G503 0.45 (0.25 to 0.65) / 0.25, G504 0.50 (0.3 to 0.7) / 0.30: doors in these walls and wardrobes along them cost metres.
  python sim/lab/claude_wall_rule_fb.py G503 G504      once"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, os, importlib, hashlib, claude_wall_rule as R, claude_own_level as O, crane_controls as C, crane_factory as F
assert hashlib.sha256(open("sim/lab/claude_wall_rule.py", "rb").read()).hexdigest()[:16] == "93b795336bb97c44"
S = O.S
def maps(h):
    p = f"{S}/FB_{h}.npz"
    if not os.path.exists(p):
        os.environ.update(HARD="1", VILLA=h, SIDE="west"); import villa as V; importlib.reload(V); Dp = float(V.OUT["depth"]); u = np.arange(.5, 14.5, .1); v = np.arange(.6, Dp - .6, .03); A = []
        for s, far in (("front", False), ("back", True)):
            _, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_{h}_{s}_d100_noext_fb40.npz", h, s)
            col = lambda q, g: np.interp(g, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan)
            wall = np.array([col(q, np.arange(-.15, .25, .03)).max() for q in u]); A.append(np.nan_to_num(np.array([col(q, Dp - v if far else v) for q in u]) - wall[:, None], nan=-999.))
        np.savez(p, u=u, v=v, a=A[0], b=A[1])
    q = np.load(p); return q["u"], q["v"], q["a"], q["b"]
def score(u, W, M, shift=0.):
    at = np.array([w["at"] for w in W]) + shift; has = np.array([(u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0) for w in W]); tot = has.sum(); got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    bad = [not (has[:, k].any() and np.abs(at[has[:, k]] - p).min() <= .3) for k, p in M]
    hit = {n: [bool(k in got and (np.abs(np.array(got[k]) - at[n]) <= .2).any()) for k in np.flatnonzero(has[n])] for n in range(len(W))}
    return sum(map(sum, hit.values())) / tot, float(np.mean(bad)) if M else 0., tot * .1, len(M) * .1, {W[n]["name"]: (round(float(np.mean(z)), 2), round(len(z) * .1, 1), W[n]["at"]) for n, z in hit.items() if z}
if __name__ == "__main__":
    for h in sys.argv[1:]:
        u, v, a, b = maps(h); W = [w for w in C.plan(h) if w["axis"] == "x"]; lim, M = R.draw(u, v, a, b); s, w, t, d, per = score(u, W, M); m = [score(u, W, M, z)[0] for z in (1., 2.5)]
        print(f"{h} left-to-right walls: limit {lim:.1f} dB, shown {s:.2f} of {t:.1f} m, wrong {w:.2f} of {d:.1f} m drawn; moved 1.0 m {m[0]:.2f}, 2.5 m {m[1]:.2f}: {'ALIVE' if s >= .5 and w <= .3 and max(m) < s / 2 else 'DEAD'}\n   " + "; ".join(f"{k} at {q[2]:.2f} m, {q[1]} m, {q[0]}" for k, q in per.items()), flush=True)
