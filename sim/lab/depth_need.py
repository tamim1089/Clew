"""Wall echoes by depth, dB under the outer wall echo: largest touch number 8, 9 (9-touch paths dropped), 12, second seed, edge distance as in the library (S_FIX=0), textbook edge terms (EDGE_MIX=1). Also the strength by number of touches at depth 12. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 RAYS=4000000 python sim/lab/depth_need.py"""
import os, sys, time; sys.path[:0] = ["sim", "sim/lab"]; os.environ["HARD"] = "1"; import numpy as np, walk as K, around as A, fast_sum, s_fix, edge_mix, collections
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_dn{os.getpid()}"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); rays = int(os.environ["RAYS"]); K.PANEL_W = 99; P = {}
keep0, sum0 = fast_sum.keep_first, fast_sum.tone_sums
def keep(pair, tau, inter, *r): k = keep0(pair, tau, inter, *r); P["n"] = (inter[:, k] != 0).sum(0); P["edge"] = (inter[:, k] == 8).any(0); return k
def sums(pair, a, t, freqs, fc, **o):
    u, h = sum0(pair, a, t, freqs, fc, **o); P["u"] = u; P["by"] = {}
    for q in range(1, 13):
        m = P["n"] == q
        if m.any(): b = a.copy(); b[~m] = 0; P["by"][q] = sum0(pair, b, t, freqs, fc, **o)[1]
    P["count"] = np.bincount(P["n"], minlength=13); return u, h
fast_sum.keep_first, fast_sum.tone_sums = keep, sums
F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 14, .02); X = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); d = G - A.DIST; B = ((.5, 2), (2, 4), (4, 7), (7, 10))
for x in (6.1, 9.1):
    tx = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, z) for z in (2.0, 2.3)])]; rx = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in (2.0, 2.3) for u in np.linspace(-.85, .85, 9)])]; H, BY = {}, {}
    for name, D, s, mix, seed in (("8", 8, "1", 0, 42), ("8 again", 8, "1", 0, 42), ("8 seed 43", 8, "1", 0, 43), ("8 library distance", 8, "0", 0, 42), ("8 metal form", 8, "1", 1, 42), ("8 thin slab", 8, "1", 2, 42), ("9", 9, "1", 0, 42), ("12", 12, "1", 0, 42)):
        os.environ["S_FIX"] = s; edge_mix.switch(mix); K.SEED = seed; t = time.time(); hs = []; by = collections.defaultdict(list)
        for q in tx:
            import gc, drjit as dr; gc.collect(); dr.flush_malloc_cache(); h, n = K.run_window(xml, objs, [q], rx, D, rays); hs.append(h[:, 0]); lay = lambda z: np.array([z[list(P["u"]).index(i), 0] if i in P["u"] else np.zeros(len(F)) for i in range(len(rx))])
            for c in range(1, 13): by[c].append(lay(P["by"][c]) if c in P["by"] else np.zeros((len(rx), len(F))))
        H[name] = np.concatenate(hs); BY[name] = {c: np.concatenate(v) for c, v in by.items()}; print(f"x {x} {name}: {time.time() - t:.0f} s, paths by touches {P['count'].tolist()}, most wanted {max(p[0] for p in K.PATH_COUNT):,}", flush=True); K.PATH_COUNT.clear()
    f = lambda h: np.abs((h * w) @ X.T); top = f(H["8"])[:, np.abs(d) < .3].max(); L = lambda h: "".join(f"{20 * np.log10(np.sqrt((f(h)[:, (d >= a) & (d < b)] ** 2).mean()) / top + 1e-15):7.1f}" for a, b in B)
    q_ = np.abs(H['8 again'] - H['8']).max() / np.abs(H['8']).max(); print(f'same setting twice, largest difference {q_:.1e}'); assert q_ < .01, 'the same setting twice does not agree'
    np.savez(os.environ.get('OUT_NPZ', '/tmp/dn') + f'_{x}.npz', by12=np.array([BY['12'][c] for c in range(1, 13)]).astype(np.complex64), **{'h_' + k.replace(' ', '_'): v for k, v in H.items()}); assert all(np.isfinite(v).all() for v in H.values())
    H["9 cut"] = H["9"] - BY["9"][9]; print(f"x {x} m, dB under the outer wall echo, parts 0.5-2, 2-4, 4-7, 7-10 m deep\n  echo, depth 8              {L(H['8'])}\n  echo, depth 12             {L(H['12'])}")
    for a in ("8 again", "8 seed 43", "9 cut", "9", "12", "8 library distance", "8 metal form", "8 thin slab"): print(f"  8 minus {a:19s}{L(H['8'] - H[a])}")
    for c in range(1, 13): print(f"  only {c:2d} touches (depth 12) {L(BY['12'][c])}")
    sys.stdout.flush()
