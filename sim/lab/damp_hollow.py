"""Can the radar tell how much a damp hollow block wall swallows, from that wall's own echo? Calculated, no scan: blocks with drawn sizes (ranges of sim/hollow.py), solved in full by block_shape.layers at right angle, 1.6 to 4.8 GHz.
Damp raises the loss factor by x; case "eps" also raises the permittivity by the ratio measured on solid brick (Sensors 2026, 26(9) 2693: 3.0 to 6.4 while the loss factor grows by about 0.2). The reader learns from other blocks (10 folds) and never sees the sizes.
Usage: python sim/lab/damp_hollow.py [number of blocks]"""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, block_shape as B, hollow as Hw
C0 = 299792458.0; f = np.arange(1.6e9, 4.81e9, .1e9); n = int(sys.argv[1]) if len(sys.argv) > 1 else 200; R = Hw.RANGE
def wall(r, kind):
    u = lambda k: float(r.uniform(*R[k])); x = r.uniform(0, .2) if r.random() < .6 else 0.; g = 1 + 5.6 * x if kind == "eps" else 1.
    sh, sr, per, pl = u("shell20"), u("share"), u("period20"), u("plaster"); a = 2 * sh / .20      # webs from the share of concrete, as sim/hollow.py since 2026-12-22 (older runs: webs drawn alone, lighter blocks)
    L = B.hollow(sh, (sr - a) / (1 - a) * per, per, pl, B.eps(u("eps") * g, u("loss") + x), B.eps(u("plaster_eps") * g, .03 + x), .20)
    v = np.array([B.layers([(t, [(w, e(q)) for w, e in c]) for t, c in L], q, per, 0., N=6)[:2] for q in f]); return x, v[:, 0], v[:, 1]
def learn(X, y, k=10):
    """Smooth learner (Gaussian kernel), every fold predicted from the others; width and stiffness picked inside the training folds."""
    i = np.random.default_rng(0).permutation(len(y)) % k; out = np.zeros(len(y))
    def go(A, b, C, s, l): D = lambda P, Q: ((P[:, None] - Q[None]) ** 2).mean(-1); K = np.exp(-D(A, A) / 2 / s ** 2); return b.mean() + np.exp(-D(C, A) / 2 / s ** 2) @ np.linalg.solve(K + l * np.eye(len(A)), b - b.mean())
    for q in range(k):
        t = i != q; m, sd = X[t].mean(0), X[t].std(0) + 1e-9; A, C, b = (X[t] - m) / sd, (X[~t] - m) / sd, y[t]; j = np.arange(len(b)) % 4; best = min(((np.mean([np.mean((go(A[j != h], b[j != h], A[j == h], s, l) - b[j == h]) ** 2) for h in range(4)]), s, l) for s in (.7, 1.5, 3, 6, 12) for l in (.003, .03, .3))); out[~t] = go(A, b, C, *best[1:])
    return out
if __name__ == "__main__":
    for kind in ("loss", "eps"):
        r = np.random.default_rng(5); q = [wall(r, kind) for _ in range(n)]; x = np.array([a[0] for a in q]); E = np.array([a[1] for a in q]); T = np.array([a[2] for a in q]); y = -10 * np.log10((np.abs(T) ** 2).mean(1)); print(f"case {kind}: {n} walls, loss one way (band mean) {y.min():.0f} to {y.max():.0f} dB, middle {np.median(y):.1f}; dry walls {np.median(y[x == 0]):.1f}; guessing the mean misses by {np.median(np.abs(y - y.mean())):.1f} dB (middle), {np.percentile(np.abs(y - y.mean()), 90):.1f} (one in ten)", flush=True)
        for err in (-60, -40, -30, -20):
            m = np.random.default_rng(9); N = np.array([sum((m.normal() + 1j * m.normal()) * np.exp(-4j * np.pi * f * a / C0) for a in m.uniform(-.1, .5, 12)) for _ in E]); N *= 10 ** (err / 20) * np.sqrt((np.abs(E) ** 2).mean() / (np.abs(N) ** 2).mean()); Z = E + N; lv = 20 * np.log10(np.abs(Z) + 1e-3); sh = lv - lv.mean(1, keepdims=True); s = []
            for nm, X in (("echo strength per tone", lv), ("shape only (strength unknown)", sh), ("strength and phase", np.c_[Z.real, Z.imag])): p = learn(X, y); e = np.abs(p - y); hv = y > np.percentile(y, 70); s.append(f"{nm} {np.median(e):.1f} / {np.percentile(e, 90):.1f} dB, picks the weakest 30 % of walls right {np.mean((p > np.percentile(p, 70))[hv]):.2f}")
            print(f"   echo error {err} dB, miss middle / one in ten: " + "; ".join(s), flush=True)
