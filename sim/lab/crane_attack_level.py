"""Attack on claude_own_level.py: limit = percentile of the loudest echo per lane minus D (never under -46). Map surgery on cached G502 to G504 maps, NOT new traces. Truth used to cut and score. Simulated. No arguments.
few walls: wall echoes cut (+-0.4 m) in all lanes beyond the first fraction f. metal: a strong flat thing (-12 dB against the outer wall, as a fridge 2 m in) put into a fraction g of lanes."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_own_level as O, proof_edge_rule as E, crane_controls as C
D = 8
def run(u, v, Aw, Ae, pc):
    lim = max(O.ref(Aw, Ae, pc) - D, -46.); return lim, O.marks(u, v, Aw, Ae, 1, lim)
for h in ("G502", "G503", "G504"):
    u, v, Aw, Ae = O.maps(h); W = [w for w in C.plan(h) if w["axis"] == "y"]
    near = np.zeros((len(u), len(v)), bool); has = np.array([(u > w["a"]) & (u < w["b"]) for w in W])
    for n, w in enumerate(W): near |= has[n][:, None] & (np.abs(v - w["at"]) <= .4)[None, :]
    print(f"{h}: {len(u)*.1:.1f} m of walk, {len(W)} front-to-back walls")
    for f in (0., .25, .5, .75, 1.):
        cut = near & (np.arange(len(u)) >= f * len(u))[:, None]; a, b = np.where(cut, -999., Aw), np.where(cut, -999., Ae); out = []
        for pc in (50, 75, 90):
            lim, M = run(u, v, a, b, pc); false = sum(cut[k].any() or True for k, p in M if not any(has[n, k] and k < f * len(u) and abs(w["at"] - p) <= .3 for n, w in enumerate(W))) * .1
            out.append(f"p{pc}: limit {lim:.1f}, false {false:.1f} m of {len(M)*.1:.1f}")
        print(f"  walls left in {f:.0%} of lanes | " + " | ".join(out))
    j0 = int(np.argmin(np.abs(v - 2.0)))
    for g in (.05, .15, .3, .55):
        n = int(round(g * len(u))); a = Aw.copy()
        for dj, lv in ((-1, -15.), (0, -12.), (1, -15.)): a[len(u)//3:len(u)//3 + n, j0 + dj] = np.maximum(a[len(u)//3:len(u)//3 + n, j0 + dj], lv)
        out = []
        for pc in (50, 75, 90):
            lim, M = run(u, v, a, Ae, pc); s, w, d = E.score(u, W, M); out.append(f"p{pc}: limit {lim:.1f}, shown {s:.2f} wrong {w:.2f}")
        print(f"  metal over {n*.1:.1f} m ({g:.0%} of lanes) | " + " | ".join(out))
# how strong must the metal be? 30 % of lanes, p75 (every control swept over its setting)
for h in ("G502", "G503", "G504"):
    u, v, Aw, Ae = O.maps(h); W = [w for w in C.plan(h) if w["axis"] == "y"]; j0 = int(np.argmin(np.abs(v - 2.0))); n = int(round(.3 * len(u))); out = []
    for lv in (-32., -28., -24., -20., -16., -12.):
        a = Aw.copy()
        for dj, off in ((-1, -3.), (0, 0.), (1, -3.)): a[len(u)//3:len(u)//3 + n, j0 + dj] = np.maximum(a[len(u)//3:len(u)//3 + n, j0 + dj], lv + off)
        lim, M = run(u, v, a, Ae, 75); s_, w_, d = E.score(u, W, M); out.append(f"{lv:.0f} dB: {s_:.2f}/{w_:.2f}")
    print(h, "metal in 30 % of lanes, p75, shown/wrong |", " | ".join(out))
