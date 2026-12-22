"""P1: is an inner wall missing, buried or thrown away? Plants walls of known strength in the scans of G502 and counts how many the chain finds. Simulated.
Strength = dB under the outer wall's echo in the same scan, corrected for distance (the unit of bare_house_score.level2).
Plant = the outer wall's own pattern moved to depth D, 3 m long, no shadow and no extra bounce. That is the shape the filter looks for, so the curve is the friendly case.
Rule fixed before the run: a mark is a peak in depth above a limit; the limit leaves 0.1 false marks per place (no true wall within 0.30 m). Found = a mark within 0.20 m.
Own strength of a true wall = level of (scan minus exact outside), largest within 0.20 m. Floor = the same at depths 1.5, 2.5 and 4 m further in.
Run: VILLA=G502 HARD=1 SIDE=west PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/claude_plant.py"""
import json
from bare_house_score import *
from garden_sub import outer as OUTR
from up_subtract_test import match as MT
rng = np.random.default_rng(1); LV_ = np.arange(-45, 1, 5.); NP = 10; SHF = (1.5, 2.5, 4.)
def prep(side, row):
    q = np.load(f"{P}REAL_hollow_{v}_{side}.npz"); z, x, d, f, a = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, V.DISTS[side]; L = 15. if side in ("back", "front") else Dp
    lo = z.max(1) < 2.5 if row == "main" else z.min(1) > 2.5; S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f); o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    wi = [u for u in o["windows"] if u[2] - .2 < z.max() and u[3] + .2 > z.min()]; ins = (x > .6) & (x < L - .6); plain = ins & ~near(x, wi, .5) & ~near(x, o["doors"], .5); tell = ins & ~near(x, o["doors"], .3)
    T0 = OUTR(S, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape))
    G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG); g = np.abs(d) < .3; tp = S[:, plain][:, :, g]; tp = np.median(tp.real, 1) + 1j * np.median(tp.imag, 1)
    sh = {k: np.load(f"{P}SHELL_{k}_{v}_{side}.npz")["S"][lo].astype(complex) for k in ("fair_hollow", "fair_slab")}
    return dict(S=S, x=x, d=d, F=F, a=a, tell=tell, T0=T0, G=G, g=np.flatnonzero(g), tp=tp, sh=sh, n=q["n"][lo])
def level(c, S):
    x, d, G, a = c["x"], c["d"], c["G"], c["a"]
    M = np.concatenate([MT(S[:, :, k], x, d[k], c["F"], c["T0"], G[i:i + 25]) for i in range(0, len(G), 25) for k in [np.abs(d - G[i:i + 25].mean()) < .9]], 1) + 20 * np.log10((a + G) / a)[None]
    M[~c["tell"]] = np.nan; M = np.stack([np.nanmedian(M[max(0, i - 7):i + 8], 0) if c["tell"][max(0, i - 7):i + 8].any() else np.full(len(G), np.nan) for i in range(len(x))]); M[~c["tell"]] = np.nan; return M
def plant(c, S, D, x0, lv, ln=3.):
    S = S.copy(); k = int(round(D / (c["d"][1] - c["d"][0]))); j = c["g"] + k; on = (c["x"] >= x0) & (c["x"] < x0 + ln)
    S[np.ix_(range(len(S)), np.flatnonzero(on), j)] += (10 ** (lv / 20) * c["a"] / (c["a"] + D)) * c["tp"][:, None]; return S, on & c["tell"], k * (c["d"][1] - c["d"][0])
wide = lambda A: np.maximum(maximum_filter1d(np.nan_to_num(A, nan=-999.), 2 * int(.10 / DG) + 1, axis=1), FLOOR)
def near_max(M, G, D): k = np.abs(G - D) <= .2; return np.nanmax(M[k]) if k.any() and np.isfinite(M[k]).any() else np.nan
R = {}
for s in SD:
    C = {r: prep(s, r) for r in ROWS}; c = C["main"]; x, G = c["x"], c["G"]; has, at = truth(s, x)
    B = {r: level(C[r], C[r]["S"]) for r in ROWS}; SH = {k: {r: wide(level(C[r], C[r]["sh"][k])) for r in ROWS} for k in ("fair_hollow", "fair_slab")}; DF = np.mean([level(C[r], C[r]["S"] - C[r]["sh"]["fair_hollow"]) for r in ROWS], 0)
    if s == SD[0]: t = np.mean([level(C[r], plant(C[r], 0 * C[r]["S"], 5., 0., -20., 20.)[0]) for r in ROWS], 0); print("check: a plant of -20 dB alone reads %.1f dB" % np.nanmedian(np.nanmax(t[:, np.abs(G - 5) < .2], 1)))
    ver = {"raw": lambda Q: np.mean([Q[r] for r in ROWS], 0), "minus plain wall model": lambda Q: np.mean([Q[r] - SH["fair_slab"][r] for r in ROWS], 0), "minus exact outside": lambda Q: np.mean([Q[r] - SH["fair_hollow"][r] for r in ROWS], 0)}
    ok = np.isfinite(DF).any(1); own, flo = [], []
    for n in range(len(has)):
        for i in np.flatnonzero(has[n] & ok):
            own.append((n, i, near_max(DF[i], G, at[n, i])))
            for h in SHF:
                if at[n, i] + h < G[-1] and np.abs(at[has[:, i], i] - at[n, i] - h).min() > .5: flo.append(near_max(DF[i], G, at[n, i] + h))
    o = np.array([q[2] for q in own]); fl = np.array(flo); res = dict(own=o.tolist(), floor=fl.tolist()); print(f"== {s}: {len(o) * .1:.1f} m of wall. own strength 25/50/75 %: " + "/".join(f"{u:.0f}" for u in np.nanpercentile(o, (25, 50, 75))) + " dB | same, no wall there: " + "/".join(f"{u:.0f}" for u in np.nanpercentile(fl, (25, 50, 75))))
    P_ = []                                                    # random depths and places, at least 0.6 m from every true wall
    while len(P_) < NP:
        p = (float(rng.uniform(1.2, min(G[-1] - .5, 11.))), float(rng.uniform(.7, (15. if s in ("back", "front") else Dp) - 3.7)))
        if all(np.abs(at[n, i] - p[0]) > .6 for n in range(len(has)) for i in np.flatnonzero(has[n] & (x >= p[1]) & (x < p[1] + 3))): P_.append(p)
    LP = {(p, lv): ({r: level(C[r], plant(C[r], C[r]["S"], p[0], p[1], lv)[0]) for r in ROWS}, *plant(C["main"], C["main"]["S"], p[0], p[1], lv)[1:]) for p in P_ for lv in LV_}
    for nm, fn in ver.items():
        E = fn(B); pk = peaks(np.mean([B[r] for r in ROWS], 0)) & (np.nan_to_num(E, nan=-999.) > -900); i, j = np.nonzero(pk); dist = np.where(has[:, i], np.abs(at[:, i] - G[j]), 9.).min(0); e = np.sort(E[i, j][dist > .30])[::-1]; T = e[int(.1 * ok.sum())]
        hit = lambda E, pk, i, D: bool((pk[i] & (E[i] > T) & (np.abs(G - D) <= .2)).any()); tr = np.array([hit(E, pk, i, at[n, i]) for n, i, _ in own]); mv = np.array([hit(E, pk, i, at[n, i] + 2.5) for n, i, _ in own]); cur = []
        for lv in LV_:
            h = []
            for p in P_: Q, on, D = LP[p, lv]; Eq = fn(Q); pq = peaks(np.mean([Q[r] for r in ROWS], 0)); h += [hit(Eq, pq, i, D) for i in np.flatnonzero(on)]
            cur.append(np.mean(h))
        need = np.array([T + (0. if nm == "raw" else np.mean([SH["fair_slab" if "plain" in nm else "fair_hollow"][r][i][np.abs(G - at[n, i]) <= .05].mean() for r in ROWS])) for n, i, _ in own]); lost = o < np.nanpercentile(fl, 75); three = dict(missing=float(np.mean(lost)), buried=float(np.mean(~lost & (o < need) & ~tr)), thrown_away=float(np.mean(~lost & (o >= need) & ~tr)), found=float(np.mean(~lost & tr)))
        cur = np.array(cur); L = lambda u: float(np.interp(u, np.maximum.accumulate(cur), LV_)) if cur.max() >= u else np.nan; l5, l9 = L(.5), L(.9)
        print(f"  {nm:23s} found: true walls {tr.mean():.2f}, moved {mv.mean():.2f} | planted " + " ".join(f"{int(lv)}:{u:.2f}" for lv, u in zip(LV_, cur)) + f" | half found at {l5:.0f} dB, 90 % at {l9:.0f} dB | true walls stronger than that: {np.mean(o > l5):.2f} / {np.mean(o > l9):.2f}; strong but not found {np.mean((o > l9) & ~tr):.2f}", flush=True)
        print("      true walls: " + ", ".join(f"{k} {u:.2f}" for k, u in three.items()) + f" | short of the limit by {np.nanmedian((need - o)[~tr]) if (~tr).any() else 0:.0f} dB in the middle (places not found)", flush=True)
        res[nm] = dict(split=three, need=need.tolist(), found=float(tr.mean()), moved=float(mv.mean()), curve=dict(zip(map(str, LV_), cur.tolist())), l50=l5, l90=l9, limit=float(T))
    R[s] = res
json.dump(R, open("results/oneside/claude_plant_G502_" + "_".join(SD) + ".json", "w"), indent=1)
