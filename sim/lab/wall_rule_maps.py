"""Level maps (place, depth) for wall_rule.py, the same as in wall_ceiling_band.py with all four bands (2.0/2.3 m row, garden wall or neighbour taken out). A rule may read: M, x, G, plain, a, copies, ext. Only the scoring may read: K, Tin, walls (place mask, apparent depth, walls in front). Simulated.
Usage: VILLA=G501 python sim/lab/wall_rule_maps.py"""
import os, sys, pickle; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract import subtract; from up_subtract_test import match; from wall_budget import slab, g as mat
v, Dp = os.environ["VILLA"], V.OUT["depth"]; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q); out = {}
dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); f0 = np.linspace(1.6e9, 4.8e9, 321); amp = lambda x: 10 * np.log10(np.mean(abs(x) ** 2)); (ro, to), (ri, ti) = slab(f0, *mat("out"), .2), slab(f0, *mat("in"), .1)
E = [amp((to * ti ** k) ** 2 * ri) - amp(ro) for k in range(6)]
for side in ("west", "east", "back"):
    q = np.load(f"results/oneside/around/profile/{v}_{side}.npz"); z, x, d, f, a, g = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; lo = z.max(1) < 2.5; S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f); L = 15. if side == "back" else Dp; nb = V.OUT["neighbours"].get(side); R0 = S; low = z.max() <= V.BOUNDARY_H - .1
    if low: S = clean(S, x, d, f, z, a, g)[0]
    elif nb:
        for D in (nb["d"] - a, nb["d"], 2 * nb["d"] - a):
            if D < d[-1] - .5: S = S - subtract(S, x, d, f, D, 1, 0, (0,))
    o = next(w for w in V.WALLS if w["name"] == side); near = lambda U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0); plain = (x > .6) & (x < L - .6) & ~near([u for u in o["windows"] if u[2] - .6 < z.max() and u[3] + .6 > z.min()], .5) & ~near(o["doors"], .5)
    T0 = outer(R0, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.3, d[-1] - .3, .02); M = np.concatenate([match(S[:, :, k], x, d[k], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k in [np.abs(d - G[i:i + 25].mean()) < .9]], 1)
    cop = [g, 2 * g - a, 2 * g] + ([nb["d"] - a, nb["d"], 2 * nb["d"] - a] if nb else []); W = []; inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ("x" if side == "back" else "y")]; P = np.array([place[side](w["at"]) for w in inn]); has = np.array([(x > w["a"]) & (x < w["b"]) for w in inn])
    for n, w in enumerate(inn): k = (has & (P[:, None] < P[n] - .02)).sum(0); W.append((w["name"], has[n] & ~near(w["doors"], 0.), P[n] + dO + dI * k, k, has[n]))
    out[side] = dict(M=M.astype("f4"), x=x, G=G, plain=plain, a=a, copies=cop, ext=(Dp if side == "back" else 15.), walls=W); print(v, side, M.shape, "a", a, "copies", np.round(cop, 2), "plain", plain.sum() / 10)
out["truth"] = dict(E=E, dO=dO, dI=dI); print(v, "true K by walls in front", np.round(E[:3], 1), f"dO {dO:.3f} dI {dI:.3f}"); os.makedirs("results/oneside/around/profile/rule", exist_ok=True); pickle.dump(out, open(f"results/oneside/around/profile/rule/{v}.pkl", "wb"))
