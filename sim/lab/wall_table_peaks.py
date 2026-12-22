"""Is the change by the wall table (EDGE_TAB, second table) sharp, near a first inner wall in strength, and does it keep its depth along the wall? Five places 0.25 m apart around each window. Simulated, 300,000 rays; first wall calculated for the depth of the peak (wall_budget.py).
Profile as in a scan: pairs of one row within 0.3 m sideways, exact delay for a wall parallel to the side. All numbers dB under the outer wall's peak.
Usage: VILLA=G501 EDGE_TAB_FILE=... python wall_table_peaks.py trace west:5.4      then      VILLA=G501 python wall_table_peaks.py show west:5.4"""
import os, sys, json; mode, q = sys.argv[1:3]; side, x0 = q.split(":"); x0 = float(x0); v = os.environ["VILLA"]; os.environ.update(HARD="1", HOLLOW="0", FAST="1", EDGE_MIX="2", JOINTS="1", RIM_PAIRS="1", SIDE=side); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
OUT = f"results/oneside/around/profile/edge_second/peaks_{v}_{side}_{x0}.npz"; HT = (1.5, 1.8, 2.0, 2.3); U = np.linspace(-.8, .8, 7); X = x0 + np.array([0., -.5, -.25, .25, .5]); C = 299792458.; PART = ((.5, 2), (2, 4), (4, 7))
if mode == "trace":
    import walk_hollow as K, around as A, mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs as P, edge_tab as T_
    rays = int(os.environ.get("RAYS", "300000")); K.PANEL_W = 99; K.TX_PER_TRACE = 0; os.environ["VILLA"] = f"{v}_rp{os.getpid()}"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); H = []
    for x in X:
        T = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, z) for z in HT])]; Q = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in HT for u in U])]; P.ON[0] = True
        def run(seed): K.SEED = seed; return np.array(K.run_split(xml, objs, T, Q, 8, rays)[0]).reshape(4, 7, 4, -1)
        b, s = run(42), run(43); T_.install(); T_.ON[0], T_.DOOR[0] = True, False; c = run(42); T_.ON[0] = T_.DOOR[0] = False; H.append([b, s, c]); print(v, side, x, "edge touches", T_.COUNT, flush=True)
    np.savez_compressed(OUT, H=np.array(H).astype(np.complex64), x=X, F=K.FREQS, dist=A.DIST)
else:
    import villa as V; from wall_budget import slab, g
    z = np.load(OUT); H, F, a = z["H"], z["F"], float(z["dist"]); w = np.hanning(len(F)); d = np.arange(-.3, 7.01, .01); f = np.linspace(1.6e9, 4.8e9, 321); amp = lambda s: 10 * np.log10(np.mean(abs(s) ** 2)); (ro, to), (ri, ti) = slab(f, *g("out"), .2), slab(f, *g("in"), .1); old = {r["row"]: r for r in json.load(open(f"results/oneside/around/profile/rim_pairs_size_{v}_newwall_{side}_{x0}.json"))}
    R = np.arange(0, 12, .03); Z = np.exp(4j * np.pi * np.outer(R, F) / C) / len(F); dd = R - a; order = np.argsort(X)
    for n, k in (("low rows", (0, 1)), ("2 m rows", (2, 3))):
        h = (H[0][:, k][:, :, :, k] * w) @ Z.T; top = abs(h[0][..., abs(dd) < .3]).max(); rms = lambda s: [20 * np.log10(np.sqrt((abs(s[..., (dd >= p) & (dd < e)]) ** 2).mean()) / top) for p, e in PART]; new, seed = rms(h[2] - h[0]), rms(h[1] - h[0])
        S = 0
        for i in k:
            for j in k:
                for u in (2, 3, 4): o = np.hypot(U[u] + .025, HT[i] - HT[j]); S = S + (H[:, :, i, u, j] * w) @ np.exp(2j * np.pi * np.outer(np.sqrt(o ** 2 + 4 * (d + a) ** 2), F) / C).T        # place, version, depth
        for i, (p, e) in enumerate(PART):
            if not old[n]["above_seed"][i]: continue
            m = (d >= p) & (d < e); tops = abs(S[:, 0][:, abs(d) < .1]).max(1)[:, None]; ch = abs(S[:, 2] - S[:, 0])[:, m] / tops; sd = abs(S[:, 1] - S[:, 0])[:, m] / tops; dm = d[m]; fw = lambda D: amp(to ** 2 * ri) - amp(ro) - 20 * np.log10((a + D) / a); pk = 20 * np.log10(ch.max(1)); at = dm[ch.argmax(1)]; b = int(np.argmax(pk - fw(at)))
            print(f"{v} {side} {x0} {n} {p}-{e} m\n   rms: first table {old[n]['change'][i]:6.1f}, second {new[i]:6.1f}, seed {seed[i]:6.1f}\n   along the wall " + " ".join(f"{X[q]:5.2f}" for q in order) + " m\n   peak of change " + " ".join(f"{pk[q]:5.1f}" for q in order) + f"\n   its depth      " + " ".join(f"{at[q]:5.2f}" for q in order) + "\n   seed's peak    " + " ".join(f"{20 * np.log10(sd[q].max()):5.1f}" for q in order) + "\n   first wall there " + " ".join(f"{fw(at[q]):5.1f}" for q in order) + f"\n   closest: {fw(at[b]) - pk[b]:5.1f} dB under a first wall")
            st = 20 * np.log10(np.sort(ch, 0)[-3:].min(0)); D = int(np.argmax(st - fw(dm))); print(f"   strongest depth held at 3 of the 5 places: {dm[D]:.2f} m, {st[D]:.1f} dB, {fw(dm[D]) - st[D]:.1f} dB under a first wall there")
