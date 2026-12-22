"""Where do the false wall echoes come from, part 3a: the fixed pick of places where the real scan is louder than the visible shell (bare_house.py, fair) explains and no inner wall stands. Even walls (H) in both. Shell = its loudest within 0.10 m of the depth, never under -70 dB under the outer wall (as the walls agent). At least 6 dB louder; order = how much louder; first 10. The places (upper-floor agent, 2026-12-22). Simulated scans, as scanned, nothing removed. The rule stands in docs/agents/2026-12-22/upper.md.
Usage: VILLA=G502 HARD=1 python sim/lab/fake_spots3.py <folder of raw scans> <out.json> <folder of raw shell scans> [ending of the shell files, _SHELL_fair]"""
import os, sys, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
C0 = 299792458.; ZP = ((2.0, 2.0), (2.0, 2.3), (2.3, 2.3))

def weights(tx, rx, x):
    """Weight of every pair for the place x, per height pair (3, pair); each row sums to 1."""
    zz = np.sort(np.round(np.c_[tx[:, 2], rx[:, 2]], 2), 1); w = np.clip(1 - np.abs((tx[:, 0] + rx[:, 0]) / 2 - x) / .1, 0, None); w = np.where(w < 1e-4, 0, w)
    W = np.array([w * (np.abs(zz - z).max(1) < .01) for z in ZP]); return W / np.maximum(W.sum(1, keepdims=True), 1e-9)

def kern(off, d, dist, F):
    """What one pair with spacing off is multiplied by to look at depth d: (d, tone)"""
    t = np.hanning(len(F) + 2)[1:-1]; return t / t.sum() * np.exp(2j * np.pi * np.outer(np.sqrt(off ** 2 + 4 * (np.atleast_1d(d) + dist) ** 2), F) / C0)

def image(H, tx, rx, F, dist, x, d):
    """(height pair, d) complex"""
    W = weights(tx, rx, x); off = np.round(np.hypot(tx[:, 0] - rx[:, 0], tx[:, 2] - rx[:, 2]), 4); G = np.zeros((3, len(np.atleast_1d(d))), complex)
    for o in np.unique(off[W.any(0)]): m = off == o; G += (W[:, m] @ H[m]) @ kern(o, d, dist, F).T
    return G

if __name__ == "__main__" and sys.argv[1] == "test":
    F = np.linspace(1.6e9, 4.8e9, 401); t = np.array([(a, -2., z) for a in np.arange(0, 6, .4) for z in (2., 2.3)]); T = np.repeat(t, 38, 0); R = np.concatenate([[(a[0] + u, -2., z) for z in (2., 2.3) for u in np.arange(-.45, .46, .05)] for a in t])
    H = sum(g * np.exp(-2j * np.pi * F * np.sqrt(((T - R) ** 2).sum(1)[:, None] + 4 * (2 + D) ** 2) / C0) for D, g in ((0, 1.), (3, .1))); d = np.arange(-.2, 5, .01); L = (abs(image(H, T, R, F, 2., 2.7, d)) ** 2).mean(0)
    assert abs(L[20] - 1) < 1e-3 and abs(L[320] - .01) < 1e-4 and abs(d[250 + L[250:400].argmax()] - 3) < .006; print("selftest ok"); sys.exit()

if __name__ == "__main__":
    import villa as V; from wall_budget import slab, g
    v = os.environ["VILLA"]; Dp = V.OUT["depth"]; f = np.linspace(1.6e9, 4.8e9, 321); amp = lambda q: 10 * np.log10(np.mean(abs(q) ** 2)); (ro, to), (ri, ti) = slab(f, *g("out"), .2), slab(f, *g("in"), .1); dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    d = np.round(np.arange(-.2, 9.3, .01), 2); C = []; info = {}
    for side in ("west", "east", "back"):
        q = np.load(f"{sys.argv[1]}/walk_A_bnd_h_{side}_v{v}.npz"); tx, rx = q["tx"], q["rx"]; lo = (tx[:, 2] < 2.5) & (rx[:, 2] < 2.5); tx, rx = tx[lo].astype(float), rx[lo].astype(float); H = q["H"]; H = H.reshape(len(lo), -1, H.shape[-1])[lo, 0]; F = q["freqs"]; a = float(q["dist"]); L = 15. if side == "back" else Dp; ax = "x" if side == "back" else "y"
        e_ = np.load(f"{sys.argv[3]}/walk_A_bnd_h_{side}_v{v}{sys.argv[4] if len(sys.argv) > 4 else '_SHELL_fair'}.npz"); lo2 = (e_["tx"][:, 2] < 2.5) & (e_["rx"][:, 2] < 2.5); assert np.allclose(e_["tx"][lo2], tx, atol=1e-4) and np.allclose(e_["rx"][lo2], rx, atol=1e-4) and all(str(e_[k]) == str(q[k]) for k in ("rays", "edge_tones", "short_bounces", "fb_db")), "shell and scan differ in pairs or settings"; HS = e_["H"].reshape(len(lo2), -1, H.shape[-1])[lo2, 0]
        pos = dict(west=lambda s: s, east=lambda s: 15. - s, back=lambda s: Dp - s)[side]; xs = np.round(np.arange(0, L + .01, .1), 2); P = np.array([(abs(image(H, tx, rx, F, a, x, d)) ** 2).mean(0) for x in xs]); P = 10 * np.log10(P + 1e-30); PS = 10 * np.log10(np.array([(abs(image(HS, tx, rx, F, a, x, d)) ** 2).mean(0) for x in xs]) + 1e-30)
        o = next(w for w in V.WALLS if w["name"] == side); near = lambda x, U, m: any(u[0] - m < x < u[1] + m for u in U); plain = np.array([.6 < x < L - .6 and not near(x, o["windows"], .5) and not near(x, o["doors"], .5) for x in xs]); ref = float(np.median(P[plain][:, abs(d) < .1].max(1))); inn = [(pos(w["at"]), w) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; info[side] = dict(outer_wall_db=ref, dist=a, garden=V.GAPS[side], neighbour=(V.OUT["neighbours"].get(side) or {}).get("d"), plain_m=round(plain.sum() * .1, 1))
        for x, p, sh in zip(xs, P - ref, PS - ref):
            F_ = sorted(D for D, w in inn if w["a"] - .3 <= x <= w["b"] + .3); seen = [D + dO + dI * k for k, D in enumerate(F_)]
            for j in np.flatnonzero((p[1:-1] > p[:-2]) & (p[1:-1] >= p[2:])) + 1:
                if not 1 <= d[j] <= 9 or any(abs(d[j] - s) <= .3 for s in seen): continue
                on = [D for D, w in inn if w["a"] < x < w["b"] and not any(u[0] < x < u[1] for u in w["doors"])]; k = sum(D + dO < d[j] for D in on); e = amp((to * ti ** k) ** 2 * ri) - amp(ro) - 20 * np.log10((a + d[j]) / a)
                zero = max(float(sh[abs(d - d[j]) <= .1001].max()), -70.); louder = float(p[j]) - zero
                if louder < 6: continue
                C.append(dict(louder=round(louder, 2), shell_db=round(zero, 2), villa=v, side=side, x=float(x), d=float(d[j]), db=round(float(p[j]), 2), expected=round(float(e), 2), over=round(float(p[j] - e), 2), walls_in_front=int(k), behind="window" if near(x, [u for u in o["windows"] if u[2] < 2.6], .2) else "plain" if not near(x, o["doors"], .2) else "door"))
    def pick(key):
        out = []
        for c in sorted(C, key=lambda c: -c[key]):
            if all(c["side"] != q["side"] or abs(c["x"] - q["x"]) >= .5 - 1e-6 or abs(c["d"] - q["d"]) >= .2 - 1e-6 for q in out): out.append(c)
            if len(out) == 10: break
        return out
    r = dict(status="simulated", rule="see docs/agents/2026-12-22/upper.md", info=info, candidates=len(C), spots=pick("louder")); os.makedirs(os.path.dirname(sys.argv[2]), exist_ok=True); json.dump(r, open(sys.argv[2], "w"), indent=0)
    print(v, info, len(C), "candidates")
    for n in ("spots",): print(n); [print("  {louder:5.1f} dB over the shell, {side:5s} x {x:5.1f} depth {d:5.2f}  {db:6.1f} dB, a wall there {expected:6.1f}, over it {over:5.1f}, {behind}".format(**c)) for c in r[n]]
