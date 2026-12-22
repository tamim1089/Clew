"""How many rays does a link from an antenna to a body need? One place of one villa, 2 antennas (one at 2.0 m, one at 0.6 m), all body spots of the ground floor at chest height. Simulated.
Usage: VILLA=G501 ... PSIDE=back Q=7.5 RAY_SHARE=1 RAYS=200000 python people_v4_rays.py <out.npz>      then  python people_v4_rays.py compare <reference.npz> <others ...>"""
import os, sys, time, numpy as np
if sys.argv[1] == "compare":
    R = np.load(sys.argv[2]); db = lambda x: 10 * np.log10(np.maximum(x, 1e-30)); w = R["walls"]
    for f in sys.argv[2:]:
        Z = np.load(f); d = db(Z["pc"]) - db(R["pc"]); e = db(Z["pi"]) - db(R["pi"]); first = np.abs(Z["t0"] - R["t0"]) * 299792458.0 > .05; print(f"\n{os.path.basename(f)}  {float(Z['sec']):.0f} s, corner paths {int(Z['np'].sum())}")
        for lo, hi, nm in ((0, 0, "outer wall only"), (1, 1, "outer + 1 inner"), (2, 2, "outer + 2 inner"), (3, 9, "outer + 3 or more")):
            k = (w >= lo) & (w <= hi)
            if k.any(): print(f"  {nm:18s} {int(k.sum()):3d} links: paths each {np.median(Z['np'][k]):5.0f} | whole-band power against reference, middle {np.median(d[k]):+.1f}, 10 to 90 % {np.quantile(d[k], .1):+.1f} to {np.quantile(d[k], .9):+.1f} dB, within 1 dB {np.mean(np.abs(d[k]) < 1):.2f} | sum of path powers {np.median(e[k]):+.1f} dB | first strong path differs {np.mean(first[k]):.2f}")
    sys.exit()
if sys.argv[1] == "union":
    # a path is a fixed thing of the house (order of surfaces, delay): the union of all runs is the yardstick. First number: paths of 5 touches or fewer; second: all paths
    F = [np.load(f) for f in sys.argv[2:]]; w = F[0]["walls"].ravel(); nl = len(w); cat = lambda k: np.concatenate([z[k] for z in F]); L, h, t, a, c = cat("L").astype(int), cat("h"), cat("tau"), cat("a"), cat("c"); run = np.repeat(np.arange(len(F)), [len(z["L"]) for z in F])
    import json; bad = [f for f, z in zip(sys.argv[2:], F) if json.loads(str(z["switches"])).get("s_fix") != "1"]; assert not bad, ("made without the repair of the edge distance", bad)
    o = np.lexsort((t.real, h, L)); L, h, t, a, c, run = (x[o] for x in (L, h, t, a, c, run)); new = np.r_[True, (L[1:] != L[:-1]) | (h[1:] != h[:-1]) | (np.diff(t.real) > 3.3e-13)]; g = np.cumsum(new) - 1; first = np.flatnonzero(new); p = np.abs(a) ** 2; spread = np.maximum.reduceat(p, first) / np.minimum.reduceat(p, first)
    print("paths in the union", len(first), "| same path in two runs, power ratio", np.round(np.quantile(spread[np.bincount(g) > 1], [.5, .9, .99]), 3).tolist(), "(middle, 90 %, 99 %)"); f = np.arange(1.6e9, 4.8e9 + 1, 8e6); f -= f.mean(); G = [(0, 0), (1, 1), (2, 2), (3, 9)]
    def power(k, coh=False):
        if not coh: return np.bincount(L[k], p[k], nl)
        H = np.zeros((nl, len(f)), complex)
        for s in np.array_split(k, len(k) // 20000 + 1): np.add.at(H, L[s], a[s][:, None] * np.exp(-2j * np.pi * t[s][:, None] * f))
        return (np.abs(H) ** 2).mean(1)
    print("dB against the union, middle of the links, for 0 / 1 / 2 / 3+ inner walls; links", [int(((w >= x) & (w <= y)).sum()) for x, y in G]); U5, UA, UC = power(first[c[first] <= 5]), power(first), power(first, True)
    def row(x, u): d = 10 * np.log10(np.maximum(x, 1e-30) / np.maximum(u, 1e-30)); return "  ".join(f"{np.median(d[(w >= lo) & (w <= hi)]):+6.2f}" for lo, hi in G)
    def near(x, u): d = np.abs(10 * np.log10(np.maximum(x, 1e-30) / np.maximum(u, 1e-30))); return " ".join(f"{np.mean(d[(w >= lo) & (w <= hi)] < 1):.2f}" for lo, hi in G)
    for r, z in enumerate(F):
        k = np.flatnonzero(run == r); k = k[np.r_[True, g[k][1:] != g[k][:-1]]]; five = power(k[c[k] <= 5]); al = power(k); print(f"{os.path.basename(sys.argv[2 + r]):22s} {float(z['sec']):5.0f} s {len(k):7d} paths | up to 5 touches {row(five, U5)} | all {row(al, UA)} | whole band, all {row(power(k, True), UC)} | links within 1 dB (all) {near(al, UA)}", flush=True)
    for n in range(1, 13):
        k = first[c[first] <= n]
        if len(k): print(f"union, up to {n:2d} touches: {row(power(k), UA)}")
    sys.exit()
import people_v4_paths as P4
import sionna.rt as RT
W, V, PA, D = P4.W, P4.V, P4.PA, P4.D; got = {}
ALL = []
def store(j, i, a, t, v, c, h): j += j0; got[j, i] = (a.astype(complex), t.astype(complex)); ALL.append((j, b0 + i, a.astype(np.complex64), t.astype(complex), c.astype(np.int8), h))
P4.patch(W, store, True); os.environ["VILLA"] += f"_v4rays{os.getpid()}"; P = P4.spots(0)[:int(os.environ.get("NS", 999))]; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = RT.PlanarArray, [0]
def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
RT.PlanarArray = arr; side, q = os.environ.get("PSIDE", "back"), float(os.environ.get("Q", 7.5)); W.YAW_DEG = PA.A.YAW[side]; an = [(*P4.ants(side, q, z)[3], "p") for z in PA.ZA]; F = np.asarray(W.FREQS); N = len(P); npth, pc, pi, t0, wl = (np.zeros((2, N)) for _ in range(5)); s0 = time.time()
def walls(a, b):
    c = 0
    for w in V.WALLS:
        if not w["z"][0] < 1.2 < w["z"][1]: continue
        k = 1 if w["axis"] == "x" else 0; u, v = a[k] - w["at"], b[k] - w["at"]
        if u * v < 0: s = a[1 - k] + (b[1 - k] - a[1 - k]) * u / (u - v); c += w["a"] <= s <= w["b"]
    return c - 1
RB, NAR = int(os.environ.get("RB", 8)), int(os.environ.get("NAR", 1))          # receivers and senders in one call
for b0, j0 in ((b, j) for b in range(0, N, RB) for j in range(0, 2, NAR)):
    got.clear(); P4.window(xml, objs, an[j0:j0 + NAR], [(x, y, 1.2, "p") for x, y in P[b0:b0 + RB]], n)
    for (j, i), (a, t) in got.items(): H = (a[:, None] * np.exp(-2j * np.pi * t[:, None] * (F - W.FC))).sum(0); m = np.abs(a) ** 2; npth[j, b0 + i], pc[j, b0 + i], pi[j, b0 + i], t0[j, b0 + i] = len(a), (np.abs(H) ** 2).mean(), m.sum(), t.real[m > .1 * m.max()].min()
for j in range(2):
    for i in range(N): wl[j, i] = walls(an[j][:2], P[i])
np.savez(sys.argv[1], P=P, np=npth, pc=pc, pi=pi, t0=t0, walls=wl, switches=P4.switches(), L=np.concatenate([np.full(len(q[2]), q[0] * N + q[1], np.int16) for q in ALL]), a=np.concatenate([q[2] for q in ALL]), tau=np.concatenate([q[3] for q in ALL]), c=np.concatenate([q[4] for q in ALL]), h=np.concatenate([q[5] for q in ALL]), sec=time.time() - s0); print(sys.argv[1], "paths", int(npth.sum()), f"{time.time() - s0:.0f} s", flush=True)
C = np.array(getattr(W, "PATH_COUNT", [])).reshape(-1, 2); print("receivers a call", RB, "senders", NAR, "| wanted and room of each call", C.tolist(), "| calls over 1,000,000:", int((C[:, 0] >= 1e6).sum()), "of", len(C), flush=True)
