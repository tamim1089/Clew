"""Delay from the scan alone: the echo behind the outer wall's front face, median over all lanes of west and east. Simulated.
Run: ... otter_backface.py <G5xx>"""
import sys, importlib, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F
T = 0.20   # m, from a window reveal
def profile(villa):
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); import villa as V; importlib.reload(V)
    removed = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1); g = np.arange(-.20, 1.0, .005); P = []
    for s in ("west", "east"):
        _, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_{villa}_{s}_d100_noext_fb40.npz", villa, s)
        P += [np.interp(g, d, r) for r in M if np.isfinite(r).any()]
    return g, np.nanmedian(np.array(P), 0), removed
if __name__ == "__main__":
    g, p, removed = profile(sys.argv[1]); pk = [i for i in range(1, len(g) - 1) if p[i] >= p[i - 1] and p[i] > p[i + 1]]
    front = max((i for i in pk if -.15 <= g[i] <= .10), key=lambda i: p[i])
    after = [i for i in pk if .10 <= g[i] - g[front] <= .90]
    print(f"{sys.argv[1]}: front {g[front]*100:+.1f} cm at {p[front]:.1f} dB; code removes {removed*100:.1f} cm")
    for i in after:
        gap = g[i] - g[front]; off = gap + removed - T - removed
        print(f"  peak {gap*100:5.1f} cm behind front, {p[i]-p[front]:6.1f} dB | if this is the back face: offset {100*(gap + removed - T - removed):+.1f} cm (delay {100*(gap+removed-T):.1f})")
    cand = [i for i in after if g[i] - g[front] >= T]   # frozen rule: the strongest peak at least one wall thickness behind the front, up to 0.90 m
    best = max(cand, key=lambda i: p[i]); a = 100 * (g[best] - g[front] - T)
    print(f"{sys.argv[1]} FROZEN RULE: back face {100*(g[best]-g[front]):.1f} cm behind front | A (no constant) offset {a:+.1f} cm | B (A + 7.5 cm set on G502 and G503) {a + 7.5:+.1f} cm")
