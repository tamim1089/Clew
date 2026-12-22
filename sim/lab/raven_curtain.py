"""Raven: the frozen wall rule (claude_wall_rule.py) on G502 with the garden left in and the full-wave curtain (results/neon/fd_garden_wide.npz) put in. Simulated.
Garden echo (none minus noext) times the curtain's effect on it; curtain's own extra echo added as face echo times its measured ratio.
Assumed: above 3.2 GHz the curtain acts as it does 1.6 GHz lower; neighbour treated like the garden; curtain echo beyond 3.0 m depth unknown (trace ends).
Cases: clean, garden, cut (garden through curtain), near (own echo 0.9 to 1.45 m deep), full (own echo 0.5 to 3.0 m)."""
import os, sys, tempfile
os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_wall_rule as R, proof_edge_rule as E, crane_controls as C
q = np.load("results/neon/fd_garden_wide.npz"); z = q["z"]; C0 = 299792458.; t = 2 * (z - z[0]) / C0
gz = lambda y, lo, hi: y * np.clip((z - lo) / .1 + .5, 0, 1) * np.clip((hi - z) / .1 + .5, 0, 1)
P = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; T = tempfile.mkdtemp(); foc = E.F.ns["focus_side_fullband"]; CASE = ["clean"]
def ratio(a, b, f):
    g = np.where(f <= 3.2e9, f, f - 1.6e9); S = np.exp(-2j * np.pi * np.outer(g, t)); return (S @ a) / (S @ b)
def build(side, case):
    a, b = np.load(P % (side, "none")), np.load(P % (side, "noext")); A = a["H_hollow"].astype(complex); B = b["H_hollow"].astype(complex); f = a["freqs"]
    Y = 0 if case == "clean" else A - B
    if case in ("cut", "near", "full"): G = ratio(gz(q["yard_1.2"], 1.9, 3.0), gz(q["yard_0.0"], 1.9, 3.0), f); Y = Y * G[None]; INFO["garden"] = 20 * np.log10(np.median(np.abs(G)))
    H = B + Y
    if case in ("near", "full"):
        lo, hi = (.9, 1.45) if case == "near" else (.5, 3.0); K = ratio(gz((q["none_1.2"] - q["none_0.0"]).astype(float), lo, hi), gz(q["none_0.0"].astype(float), -.25, .25), f)
        N = 4096; r = np.arange(N) * C0 / (N * (f[1] - f[0])) / 2; w = np.clip((r - .75) / .15 + .5, 0, 1) * np.clip((1.35 - r) / .15 + .5, 0, 1); face = np.fft.fft(np.fft.ifft(B, N, axis=1) * w, axis=1)[:, :len(f)]
        H = H + face * K[None]
    d = {k: a[k] for k in a.files}; d["H_hollow"] = H; p = f"{T}/raw_hollow_G502_{side}.npz"; np.savez(p, **d); return p
INFO = {}
E.F.ns["focus_side_fullband"] = lambda path, house, side: foc(build(side, CASE[0]), house, side)
for case in sys.argv[1:]:
    CASE[0] = case; u, v, (Aw, Ae) = E.sides("G502"); W = C.plan("G502"); lim, M = R.draw(u, v, Aw, Ae); s, w, d = E.score(u, W, M); m1, m25 = (E.score(u, W, M, m)[0] for m in (1., 2.5))
    print(f"{case:6s}: limit {lim:.1f} dB, shown {s:.2f} wrong {w:.2f}, {d:.1f} m drawn; walls moved 1.0 m {m1:.2f}, 2.5 m {m25:.2f}: {'ALIVE' if s >= .5 and w <= .3 and max(m1, m25) < s / 2 else 'DEAD'}" + (f" (garden {INFO['garden']:.0f} dB)" if case != "clean" and "garden" in INFO and case != "garden" else ""), flush=True)
    np.savez(f"{T}/marks_{case}.npz", u=u, v=v)
    at = np.round([p for k, p in M], 1); h = np.histogram(at, np.arange(0, 15.5, .5))[0]; print("   drawn metres by x (0.5 m bins, over 1 m):", {float(i * .5): round(float(n) * .1, 1) for i, n in enumerate(h) if n > 10}, flush=True)
