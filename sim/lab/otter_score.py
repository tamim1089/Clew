"""Otter: claude_p1_score4 with (a) both sides must agree, (b) marks past a wall end and share of each wall marked. Uses raven_lowrank get(). G502 east and west at 1 m, simulated."""
import os, sys
os.environ["PAIRS"] = "west"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
import claude_p1_score4 as S4, raven_lowrank as RL
INFO = {}
exec_ns = S4.__dict__; exec_ns["INFO"] = INFO
exec('''def score_and(get, kind):
    TT = np.arange(3, 60, .5); C = {m: np.zeros((len(TT), 4)) for m in (0., 2.5)}; tot = 0; per = []
    for s1, s2, ax, La, Lc in [q for q in (("west", "east", "y", Dp, 15.), ("front", "back", "x", 15., Dp)) if q[0] in os.environ.get("PAIRS", "west front")]:
        u, v = np.arange(.5, La - .5, .1), np.arange(.6, Lc - .6, .03); B = []
        for s, far in ((s1, 0), (s2, 1)):
            x, d, M = get(s, kind); A = np.array([np.interp(Lc - v if far else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(A - np.nanmedian(A))
        A = np.nan_to_num(np.fmin(*B), nan=-999.); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); W = [w for w in WL if w["axis"] == ax]; at = np.array([w["at"] for w in W]); has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(u, w["doors"], 0) for w in W]); hd = np.array([(u > w["a"]) & (u < w["b"]) & near(u, w["doors"], .3) for w in W]); tot += has.sum() * .1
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
def score_info(get, kind):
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
            E = np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.); bad = E.min(1) > .3; beyond = bad & (np.abs(at[None] - v[j][:, None]).min(1) <= .3)
            INFO.setdefault((ax, t), (float(len(i) * .1), float(bad.sum() * .1), float(beyond.sum() * .1), {W[n]['name']: round(float(np.mean([(np.abs(v[j][i == k] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])])), 2) for n in range(len(W))}))
            for m in C:
                e = np.where(has[:, i].T, np.abs(at[None] + m - v[j][:, None]), 9.); ed = np.where(hd[:, i].T, np.abs(at[None] + m - v[j][:, None]), 9.).min(1) <= .35; w = (e.min(1) > .3) & ~(ed & DOORS); hit = np.array([[(np.abs(v[j][i == k] - at[n] - m) <= .2).any() for k in np.flatnonzero(has[n])] for n in range(len(W))], object); C[m][t] += (sum(np.sum(h) for h in hit) * .1, len(i) * .1, w.sum() * .1, (w & (np.abs(v[j][:, None] - np.array(mir)[None]).min(1) <= .15)).sum() * .1)
    def b(m, wl):
        h, d, w, q = C[m].T; ok = (w <= wl * np.maximum(d, 1e-9)) & (d >= 1); return h[ok].max() / tot if ok.any() else 0.
    for wl_ in (.2, .5):
        h, d, w, q = C[0.].T; ok = np.flatnonzero((w <= wl_ * np.maximum(d, 1e-9)) & (d >= 1))
        if len(ok):
            bt = ok[np.argmax(h[ok])]
            for ax_ in ('x', 'y'):
                if (ax_, bt) in INFO: print(f'  threshold for {wl_} wrong: drawn {INFO[(ax_, bt)][0]:.1f} m, wrong {INFO[(ax_, bt)][1]:.1f} m, of which past a wall end {INFO[(ax_, bt)][2]:.1f} m; share of each wall marked {INFO[(ax_, bt)][3]}')
    k = np.argmin(np.abs(C[0.][:, 0] / tot - .6)); h, d, w, q = C[0.][k]
    print(f"{get.__name__:8s} {kind:12s}: shown at wrong up to 0.50/0.20/0.10/0.01  " + "/".join(f"{b(0., x):.2f}" for x in (.5, .2, .1, .01)) + f"  walls moved 2.5 m {b(2.5, .5):.2f} | at the limit that shows {h / tot:.2f}: {d:.0f} m drawn, {w:.0f} m wrong, {q:.0f} m of them mirrored yard ({tot:.1f} m of wall)", flush=True)
''', exec_ns)
for kind in sys.argv[1:]:
    INFO.clear(); print(kind, "either side:"); S4.score_info(RL.get, kind); print(kind, "both sides must agree:"); S4.score_and(RL.get, kind)
