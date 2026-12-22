"""Paths that end at the largest depth: D against D+2, one by one, library against sim/s_fix.py; and the distances s, s' the library uses against those from the path's own points. Simulated."""
import os, sys, time; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, collections, walk as K, around as A, sionna.rt as S, s_fix
def catch(D, tx, rx, rays, xml, objs, on):
    got = {}; old = S.PathSolver
    class P:
        def __call__(s, *a, **o): on is None or os.environ.__setitem__('S_FIX', str(int(on))); p = old()(*a, **o); got.update(p=p, names={int(q.object_id): n for n, q in a[0].objects.items()}); return p
    import seams; ap = seams.apply
    def keep(a, *r): b = ap(a, *r); got['a2'] = np.array(b); return b
    S.PathSolver = P; seams.apply = keep
    try: K.run_window(xml, objs, tx, rx, D, rays)
    finally: S.PathSolver = old; seams.apply = ap
    p = got["p"]; n = len(rx) * len(tx); a, tau = p.cir(normalize_delays=False, out_type="numpy"); f = lambda x: np.asarray(x.numpy()).reshape(D, n, -1)
    return dict(a2=got['a2'].reshape(n, -1), a=np.asarray(a).reshape(n, -1), tau=np.asarray(tau).reshape(n, -1), it=f(p.interactions), ob=f(p.objects), v=np.asarray(p.vertices.numpy()).reshape(D, n, -1, 3), ok=np.asarray(p.valid.numpy()).reshape(n, -1).astype(bool), names=got["names"])
def table(g):
    d = collections.defaultdict(list)
    for i, k in zip(*np.nonzero(g["ok"])): it = g["it"][:, i, k]; n = int((it != 0).sum()); d[(i, n, tuple(g["names"].get(int(o), "?") for o in g["ob"][:n, i, k]), tuple(it[:n].tolist()))].append(k)
    return d
def hand(g, i, k, n, T, R):
    """strength change expected from the wrong distance: spreading factor 1/sqrt(s s'(s+s')) alone"""
    it = g["it"][:n, i, k]; v = np.r_[[T], g["v"][:n, i, k], [R]]; e = int(np.flatnonzero(it == 8)[0]) + 1; L = np.linalg.norm(np.diff(v, axis=0), axis=1); sp, s = L[:e].sum(), L[e:].sum(); w = L[e:-1].sum() + np.linalg.norm(v[-2] - v[e]) + np.linalg.norm(v[e] - R); return 10 * np.log10(s * sp * (s + sp) / (w * sp * (w + sp)))
def compare(g, h, tx, rx, show=0):
    G, H = table(g), table(h); N = collections.defaultdict(list)
    for key in G:
        if key in H and len(G[key]) == len(H[key]) == 1:
            i, n, ob, it = key; k, m = G[key][0], H[key][0]; x, y = abs(g["a"][i, k]), abs(h["a"][i, m])
            if min(x, y) <= 0: continue
            q = 20 * np.log10(y / x); dv = np.abs(g["v"][:n, i, k] - h["v"][:n, i, m]).max(); kind = "no edge" if 8 not in it else "edge is the last touch" if it[-1] == 8 else "touches after the edge"; e = hand(g, i, k, n, tx[0][:3], rx[i][:3]) if kind[0] == "t" else 0.; N[kind, n].append((q, dv, x * x, e))
            if abs(q) > .5 and show: show -= 1; print("   example:", it, list(ob), f"{q:+.2f} dB, spreading alone would give {e:+.2f} dB")
    for key in sorted(N): v = np.array(N[key]); b = abs(v[:, 0]) > .5; print(f"   {key[0]:23s} {key[1]} touches: {len(v):5d} matched, {b.mean():6.1%} differ over 0.5 dB, these hold {v[b, 2].sum() / v[:, 2].sum():.1e} of the group's power" + (f", middle {np.median(v[b, 0]):+.1f} dB (spreading alone {np.median(v[b, 3]):+.1f}), same points in {np.mean(v[b, 1] < 1e-3):.0%}" if b.any() else ""), flush=True)
if __name__ == "__main__":
    D, E, rays = map(int, sys.argv[1:4]); K.YAW_DEG = A.YAW["back"]; os.environ["VILLA"] += "_last"; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; z = A.DIST
    tx = [(*p, "p") for p in A.to_house("back", [(6.1, -z, 2.0)])]; rx = [(*p, "p") for p in A.to_house("back", [(6.12, -z, 2.0), (6.4, -z, 2.3)])]
    X = {(q, on): catch(q, tx, rx, rays, xml, objs, on) for on in (False, True) for q in (D, E)}
    for name, p, q, n in ((f"library, depth {D} -> {E}", (D, False), (E, False), 4), (f"s_fix, depth {D} -> {E}", (D, True), (E, True), 0), (f"depth {D}, library -> s_fix", (D, False), (D, True), 0), (f"depth {E}, library -> s_fix", (E, False), (E, True), 0)): print("==", name, flush=True); compare(X[p], X[q], tx, rx, n)
