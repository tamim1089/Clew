"""Is the bright spot of G502 west at 5.5 m real or a fault of the ray tracer? Full field from above (cross6.py, 1 to 2 GHz, 1 cm) against the scan (small copy, 1.6 to 2.4 GHz part, 2.0/2.3 m row), level by depth at 5.5 m and at 4.0 m along. Only the step from 4.0 to 5.5 m is compared: the full field is flat (2D). Simulated.
Field: receivers 0.3 m to 1.0 m beside the sender. inner = with inner walls minus without, so only what the inner walls add; all = everything, as a scan sees it.
NOT in the field: furniture, ceilings, ground, neighbours, height. An oven stands at 4.86 to 5.46 m, 0.53 to 1.12 m deep, up to 0.9 m high, and a concrete column in the outer wall at 5.56 to 5.86 m (the column is in the field, in both runs).
Usage: VILLA=G502 python spot_west.py run <shut|none> <4.0,5.5> <folder>   | table <folder>"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, cross6 as X6
from cross6 import C, F, H, A, solve, bodies, G, W, D
OFF = [s * o for o in np.arange(.3, 1.01, .1).round(1) for s in (-1, 1)]; a = A["west"]; DEP = np.arange(-.3, 9.01, .05); LIM = (3.3, 4.2, 6.3)
def run(kind, us, out):
    os.makedirs(out, exist_ok=True); X0, Y0 = -G["west"] - 1., -G["front"] - 1.; nx, ny = round((W + G["east"] + 1. - X0) / H), round((D + G["back"] + 1. - Y0) / H); e, s = np.ones((nx, ny), np.float32), np.zeros((nx, ny), np.float32); ix = lambda q, o: int(round((q - o) / H))
    for (ep, sg), p, b, c, d in bodies(kind): q = np.s_[max(ix(p, X0), 0):max(ix(b, X0), ix(p, X0) + 1), max(ix(c, Y0), 0):max(ix(d, Y0), ix(c, Y0) + 1)]; e[q] = ep; s[q] = sg
    for u in us: rx = np.array([(ix(-a, X0), ix(u + o, Y0)) for o in OFF]); R, late = solve(e, s, (ix(-a, X0), ix(u, Y0)), rx, 115e-9); np.savez(f"{out}/spot_{kind}_{u}.npz", X=R.astype(np.complex64), off=OFF); print(kind, u, f"left at the end {late:.0f} dB", flush=True)
w = np.hanning(len(F) + 2)[1:-1]; PULSE = np.exp(-(np.pi * (F - 1.5e9) * .6e-9) ** 2 - 2j * np.pi * F * 2.4e-9)      # spectrum of the source in cross6.solve; run() saves the field with it still in
def depth(R):
    """level by depth (offset, depth) in dB, focused for each offset"""
    return np.array([20 * np.log10(np.abs((r * w) @ np.exp(2j * np.pi * np.outer(F, np.sqrt(o ** 2 + 4 * (a + DEP) ** 2)) / C)) + 1e-30) for r, o in zip(R, OFF)])
mean = lambda L, ax=0: 10 * np.log10(np.mean(10 ** (L / 10), ax))
def table(folder):
    P = {}
    for u in (4.0, 5.5):
        s, n = (np.load(f"{folder}/spot_{k}_{u}.npz")["X"] / PULSE for k in ("shut", "none")); z = depth(n)[:, np.abs(DEP) < .2].max(1)[:, None]; P["field inner, 0.3 m", u] = mean((depth(s - n) - z)[:2]); P["field inner, all offsets", u] = mean(depth(s - n) - z); P["field all, 0.3 m", u] = mean((depth(s) - z)[:2])
    P.update(scans()); show(P)
def scans():
    from up_subtract import subtract
    q = np.load("results/oneside/around/profile/G502_west.npz"); lo = q["z"].max(1) < 2.5; x, d, f = q["x"], q["d"], q["f"] * 1e9; S = q["S"][lo].astype(complex); n = X6.V.OUT["neighbours"]["west"]["d"]; Y = S.copy(); P = {}
    for q_ in (n - a, n, 2 * n - a):
        if q_ < d[-1] - .5: Y = Y - subtract(Y, x, d, f, q_, 1, 0, (0,))
    for nm, Q in (("scan before", S), ("scan after", Y)):
        for u in np.arange(3.5, 6.51, .1).round(1): i = int(np.abs(x - u).argmin()); L = 20 * np.log10(np.abs(Q[:, i, :, 0]) + 1e-30) - 20 * np.log10(np.abs(S[:, i][:, np.abs(d) < .2, 0]).max(1))[:, None]; P[nm, u] = np.interp(DEP, d, mean(L))
    return P
def show(P):
    at = lambda L, t: L[np.abs(DEP - t) <= .15].max()
    names = list(dict.fromkeys(k[0] for k in P)); print("dB against the outer wall's echo at the same place, strongest within 0.15 m of the depth: 4.0 m / 5.5 m / step"); T = [*np.arange(.5, 9.01, .5), *LIM]
    for t in T: print(f"  {t:3.1f} m " + " | ".join(f"{n}: {at(P[n, 4.0], t):6.1f} {at(P[n, 5.5], t):6.1f} {at(P[n, 5.5], t) - at(P[n, 4.0], t):+6.1f}" for n in names))
    if ("scan after", 5.5) in P: print("scan after, level by place along (3.5 to 6.5 m):"); [print(f"  {t} m deep: " + " ".join(f"{at(P['scan after', u], t):.0f}" for u in np.arange(3.5, 6.51, .1).round(1))) for t in LIM]
if __name__ == "__main__":
    if sys.argv[1] == "run": run(sys.argv[2], [float(u) for u in sys.argv[3].split(",")], sys.argv[4])
    else: table(sys.argv[2])
