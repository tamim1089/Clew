"""Third yardstick: a copy by way of the garden wall must look like outer wall echo squared times garden wall echo, both measured from the walking line. Simulated echoes of G501 (low rows) with ripple put on afterwards; see colour_real.py for the rules. One threshold for all houses.
Score 'shape' = distance (standard deviation over the four band parts, dB) from the yardstick; 'tilt' = wall has the higher tilt. Walls louder than WMIN (default -65 dB, so that loudness does not do the work)."""
import os; os.environ.setdefault("WMIN", "-65")
from colour_real import *
xk, xw = np.array([r[3] for r in K]), np.array([r[3] for r in W]); sk, sw_ = np.array([r[0] for r in K]), np.array([r[0] for r in W]); g_, nv, nd = ~nb, nb & ~dr, dr; H = 150
def local(x, sides, s, one):
    """Ripple that changes along each wall: a new value every metre (one = value at the place where the wall is measured once)"""
    v = np.zeros((len(x), 4)); m = np.zeros((len(x), 4))
    for q in set(sides): t = rng.normal(0, s, (20, 4)); i = sides == q; v[i] = t[x[i].astype(int)]; m[i] = t[7]
    return v, (m if one else v)
def run(name, draw, eg=0., lg=0., lo=0., one=False, e=0., ex=0., noise=None):
    out = {(y, c): ([], []) for y in ("flat", "squared", "both") for c in ("garden", "neighbour, outer", "neighbour, back")}; tl = {c: ([], []) for c in ("garden",)}; WT = []
    for _ in range(H):
        ro, rg, rn, ri, to = draw(); er, mg = rng.normal(0, e, 4), rng.normal(0, eg, 4); al, am = local(np.r_[xk, xw], np.r_[sk, sw_], lo, False); al, aw = al[:len(xk)], al[len(xk):]; gl, gm = local(np.r_[xk, xw], np.r_[sk, sw_], lg, one); gl, gmk, gmw = gl[:len(xk)], gm[:len(xk)], gm[len(xk):]
        oth = np.where(nb[:, None], rn, rg + gl); cl = k + np.where(dr[:, None], oth - ro - al, ro + al + oth); wl = w + 2 * (to - .5 * aw) + ri - ro - aw
        if noise is not None: z = lambda v: 20 * np.log10(abs(10 ** (v / 20) + 10 ** (noise / 20) * (rng.normal(size=v.shape) + 1j * rng.normal(size=v.shape)) / 2 ** .5)); wl, cl = z(wl), z(cl)
        wl, cl = wl + rng.normal(0, ex, wl.shape), cl + rng.normal(0, ex, cl.shape); WT.append(w @ U + (2 * to + ri - ro) @ U)
        Y = dict(flat=(0 * w, 0 * k), squared=(wo + ro + aw + er, ko + ro + al + er)); Y["both"] = (Y["squared"][0] + rg + gmw + mg, Y["squared"][1] + rg + gmk + mg)
        for y, (a, b) in Y.items():
            p, q = wl - a, cl - b
            for c, i in (("garden", g_), ("neighbour, outer", nv), ("neighbour, back", nd)): out[y, c][0].append(cen(p).std(-1)); out[y, c][1].append(cen(q[i]).std(-1))
            if y == "both": tl["garden"][0].append(p @ U); tl["garden"][1].append(q[g_] @ U)
    S = {q: auc2(np.concatenate(a), np.concatenate(b)) for q, (a, b) in out.items()}; t = np.concatenate(WT); T = auc2(np.concatenate(tl["garden"][0]), np.concatenate(tl["garden"][1]))
    print(f"{name:66s} garden copies: flat {S['flat', 'garden']:.2f} squared {S['squared', 'garden']:.2f} BOTH {S['both', 'garden']:.2f} (tilt {T:.2f}) | neighbour copies by the outer wall: squared {S['squared', 'neighbour, outer']:.2f}, by the back only: flat {S['flat', 'neighbour, back']:.2f} | walls' tilt {np.median(t):4.1f} ({np.percentile(t, 25):5.1f} to {np.percentile(t, 75):4.1f}), {100 * (t > 1).mean():.0f} % over 1", flush=True)
if __name__ == "__main__":
    print(len(W), "walls;", int(g_.sum()), "garden copies,", int(nv.sum()), "neighbour copies by the outer wall,", int(nd.sum()), "by the back only")
    run("nothing added", lambda: (Z,) * 5)
    for x in (1, 2, 3, 5): run(f"ripple {x} dB, all walls", ripple(x, x, x))
    for x in (1, 2, 3, 5): run(f"ripple {x} dB, garden wall and neighbour only", ripple(0, x))
    for x in (.5, 1, 2): run(f"ripple 2 dB garden only, garden wall measured {x} dB wrong per part", ripple(0, 2), eg=x)
    for x in (.5, 1, 2): run(f"ripple 2 dB all, garden wall measured {x} dB wrong per part", ripple(2, 2, 2), eg=x)
    for x in (1, 2, 3): run(f"plus {x} dB from metre to metre (both walls), measured all along", ripple(2, 2, 2), lg=x, lo=x)
    for x in (1, 2, 3): run(f"plus {x} dB from metre to metre, garden wall measured at ONE place", ripple(2, 2, 2), lg=x, lo=x, one=True)
    for x in (1, 2, 3): run(f"the same with {x} dB, but outer wall even", ripple(0, 2, 2), lg=x, one=True)
    r0, t0 = (B.peaks(v) for v in B.curve([(.2, [(1., lambda f: 3.5 * .91 + 1j * .117 * (f / 3.2e9) ** .268 / (2 * np.pi * f * B.E0))])])); c_ = lambda v: v - v.mean(); Q = {n: [B.peaks(v) for v in B.curve(B.hollow(**o))] for n, o in (("plaster", {}), ("bare", dict(plaster=0)))}
    for o in Q:
        for g in Q: run(f"calculated: outer wall {o}, garden wall and neighbour {g}", lambda: (c_(Q[o][0] - r0), c_(Q[g][0]), c_(Q[g][0]), Z, c_(Q[o][1] - t0)))
    P = lambda: rng.normal(0, 1, 4); print("everything together: ripple x on all, garden wall 0.5 dB wrong, antenna 0.5 dB, 0.5 dB by place, 1 dB from metre to metre, noise -70 dB")
    for x in (1, 2, 3, 5): run(f"   x = {x} dB, measured all along", ripple(x, x, x), eg=.5, e=.5, ex=.5, lg=1, lo=1, noise=-70)
