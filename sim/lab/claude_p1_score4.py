"""P1 kill test set by Gemini 19:01: one independent scorer for contact scans and for scans from the allowed distance, four sides of G502 merged. Simulated, 1 microwatt noise in all of them.
Merging rule fixed before the run: each side minus its own middle level, then the stronger of the two opposite sides. A mark = peak in depth, over the limit, in a run of at least 0.8 m. shown: true wall within 0.20 m. wrong: no true wall within 0.30 m, doorways count as wrong. PAIRS=west scores the east and west sides only, TAG= names another scan of the same kind. mirror: wrong marks within 0.15 m of a mirrored garden wall or neighbour."""
import os, sys
os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, oneside as O
from scipy.ndimage import maximum_filter1d
Dp = V.OUT["depth"]; dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1); D = "results/oneside/around/profile_shell/"; F = np.linspace(1.6e9, 4.8e9, 401); rng = np.random.default_rng(3); GAP = dict(V.GAPS); NB = {s: (V.OUT["neighbours"].get(s) or {}).get("d") for s in GAP}
WL = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; near = lambda a, U, m: np.any([(a > u[0] - m) & (a < u[1] + m) for u in U] + [np.zeros(len(a), bool)], 0)
DOORS = os.environ.get("DOORS", "0") == "1"   # DOORS=1: a line across a doorway is forgiven, as in Gemini's scorer
def med(M): return np.stack([np.nanmedian(M[max(0, i - 3):i + 4], 0) for i in range(len(M))])
def yard(s, kind):
    R = np.load(D + f"REAL_hollow_G502_{s}.npz"); S = R["S"].astype(complex); n = R["n"]; tp = 128 / 8 / 1.2 / (np.median(n[:, 5:-5].sum(0)) / .1); s2 = O.KT * 10 ** (O.NF_DB / 10) / (tp / 401 * O.P_INST * O.G_RX)
    if kind != "raw": S = S - np.load(D + f"SHELL_{kind}_G502_{s}.npz")["S"]
    S = S + np.sqrt(s2 * 2 / 3 * n[:, :, None, None] * 38 / 2) * (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape))
    p = (np.abs(S.sum(3)) ** 2).mean(0); return R["x"], R["d"] - dO, med(10 * np.log10(p + 1e-40) + 20 * np.log10(np.maximum(R["d"] + float(R["dist"]), .1)))
def contact(s, kind):
    import neon_hood_reconstruct as H; _, x, d, M, a = H.focus_side_fullband(f"results/neon/raw_hollow_G502_{s}_{os.environ.get('TAG', 'hood05_fb40')}.npz", "G502", s); return x, d, M
def score(get, kind):
    TT = np.arange(3, 60, .5); C = {m: np.zeros((len(TT), 4)) for m in (0., 2.5)}; tot = 0; per = []
    for s1, s2, ax, La, Lc in [q for q in (("west", "east", "y", Dp, 15.), ("front", "back", "x", 15., Dp)) if q[0] in os.environ.get("PAIRS", "west front")]:
        u, v = np.arange(.5, La - .5, .1), np.arange(.6, Lc - .6, .03); B = []
        for s, far in ((s1, 0), (s2, 1)):
            x, d, M = get(s, kind); A = np.array([np.interp(Lc - v if far else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(A - np.nanmedian(A))
        A = np.nan_to_num(np.fmax(*B), nan=-999.); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); W = [w for w in WL if w["axis"] == ax]; at = np.array([w["at"] for w in W]); has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(u, w["doors"], 0) for w in W]); hd = np.array([(u > w["a"]) & (u < w["b"]) & near(u, w["doors"], .3) for w in W]); tot += has.sum() * .1
        mir = [m for s, far in ((s1, 0), (s2, 1)) for m in ([GAP[s], NB[s]] if NB[s] else [GAP[s]]) for m in [Lc - (m - dO) if far else m - dO]]
        for t, T in enumerate(TT):
            on = pk & (A > T); band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
            for j in range(on.shape[1]):
                k = np.flatnonzero(band[:, j])
                for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
                    if len(g) >= 8: keep[g, j] = True
            i, j = np.nonzero(on & keep)
            if not len(i): continue
            for m in C:
                e = np.where(has[:, i].T, np.abs(at[None] + m - v[j][:, None]), 9.); ed = np.where(hd[:, i].T, np.abs(at[None] + m - v[j][:, None]), 9.).min(1) <= .35; w = (e.min(1) > .3) & ~(ed & DOORS); hit = np.array([[(np.abs(v[j][i == k] - at[n] - m) <= .2).any() for k in np.flatnonzero(has[n])] for n in range(len(W))], object); C[m][t] += (sum(np.sum(h) for h in hit) * .1, len(i) * .1, w.sum() * .1, (w & (np.abs(v[j][:, None] - np.array(mir)[None]).min(1) <= .15)).sum() * .1)
    def b(m, wl):
        h, d, w, q = C[m].T; ok = (w <= wl * np.maximum(d, 1e-9)) & (d >= 1); return h[ok].max() / tot if ok.any() else 0.
    k = np.argmin(np.abs(C[0.][:, 0] / tot - .6)); h, d, w, q = C[0.][k]
    print(f"{get.__name__:8s} {kind:12s}: shown at wrong up to 0.50/0.20/0.10/0.01  " + "/".join(f"{b(0., x):.2f}" for x in (.5, .2, .1, .01)) + f"  walls moved 2.5 m {b(2.5, .5):.2f} | at the limit that shows {h / tot:.2f}: {d:.0f} m drawn, {w:.0f} m wrong, {q:.0f} m of them mirrored yard ({tot:.1f} m of wall)", flush=True)
if __name__ == "__main__":
    for a in sys.argv[1:]: score(*{"contact": (contact, os.environ.get("TAG", "hood 40 dB")), "raw": (yard, "raw"), "exact": (yard, "fair_hollow"), "slab": (yard, "fair_slab")}[a])
