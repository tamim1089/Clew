"""Low-slice (1.6 to 2.6 GHz) side maps and the added marks behind walls the frozen rule (claude_wall_rule.py) has drawn. Simulated."""
import sys, os, tempfile; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C, claude_own_level as O, claude_wall_rule as R, proof_edge_rule as E
S = os.environ.get("MAPS", O.S); SHIFT = .15

def low(h):
    p = f"{S}/AwAe_low_{h}.npz"
    if not os.path.exists(p):
        T = tempfile.mkdtemp(); out = []
        for side in ("west", "east"):
            a = np.load(f"results/neon/raw_hollow_{h}_{side}_d100_noext_fb40.npz"); d = {n: a[n] for n in a.files}; k = (d["freqs"] >= 1.6e9 - 1) & (d["freqs"] <= 2.6e9 + 1); d["freqs"] = d["freqs"][k]; d["H_hollow"] = d["H_hollow"][:, k]; q = f"{T}/b.npz"; np.savez(q, **d)
            V, x, dd, M, _ = F.ns["focus_side_fullband"](q, h, side); os.remove(q)
            u = np.arange(.5, V.OUT["depth"] - .5, .1); v = np.arange(.6, 15. - .6, .03); col = lambda p_, g: np.interp(g, dd, M[np.argmin(np.abs(x - p_))], left=np.nan, right=np.nan)
            wall = np.array([col(p_, np.arange(-.15, .25, .03)).max() for p_ in u]); out.append(np.nan_to_num(np.array([col(p_, 15. - v if side == "east" else v) for p_ in u]) - wall[:, None], nan=-999.))
        np.savez(p, u=u, v=v, Aw=out[0], Ae=out[1])
    q = np.load(p); return q["u"], q["v"], q["Aw"], q["Ae"]

def added(u, v, M, Lw, Le, family, D, gap):
    """marks added from the low maps. M: (lane, depth) of the frozen rule. family 'house': limit = the house's 75th percentile loudest inner echo minus D.
    family 'front': limit per lane = level of the drawn wall in front minus D. Only deeper than a drawn wall by gap, seen from that side; nothing within 0.4 m of a drawn mark."""
    out = []
    for side, L, sg in (("west", Lw, 1), ("east", Le, -1)):
        house = O.ref(Lw, Le, 75)
        allow = np.zeros(L.shape, bool); lim = np.full(L.shape, np.inf)
        for k in range(len(u)):
            m = sorted([p for kk, p in M if kk == k], key=lambda p: sg * p)
            if not m: continue
            front = m[0]; allow[k] = sg * (v - front) >= gap
            for p in m: allow[k] &= np.abs(v - p) > .4
            near = np.abs(v - (front + sg * SHIFT)) <= .2
            lim[k] = (house if family == "house" else L[k, near].max()) - D
        A = np.where(allow, L - np.where(np.isfinite(lim), lim, 0.), -999.); on = C.on_at(A, 0.) & allow
        out += [(k, v[j] - sg * SHIFT) for k, j in zip(*np.nonzero(on))]
    return out

def scores(h, family, D, gap, cache={}):
    if h not in cache:
        u, v, Aw, Ae = O.maps(h); _, M = R.draw(u, v, Aw, Ae); cache[h] = (u, v, M, low(h)[2:], C.plan(h))
    u, v, M, (Lw, Le), W = cache[h]; add = added(u, v, M, Lw, Le, family, D, gap); s0, w0, d0 = E.score(u, W, M); s1, w1, d1 = E.score(u, W, M + add); sa, wa, da = E.score(u, W, add)
    return dict(base=(s0, w0), join=(s1, w1), addm=len(add) * .1, addwrong=wa * len(add) * .1, addshown=sa, moved=E.score(u, W, add, 1.)[0], moved25=E.score(u, W, add, 2.5)[0])

def line(h, r):
    return (f"{h}: frozen rule alone {r['base'][0]:.2f}/{r['base'][1]:.2f}; joined {r['join'][0]:.2f}/{r['join'][1]:.2f}; added {r['addm']:.1f} m, of it {r['addwrong']:.1f} m where no wall stands; "
            f"added marks alone show {r['addshown']:.3f}, against walls moved 1.0 m {r['moved']:.3f}, 2.5 m {r['moved25']:.3f}")
