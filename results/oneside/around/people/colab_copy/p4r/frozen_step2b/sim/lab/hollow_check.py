"""Checks of sim/hollow.py. table: energy and levels of this villa's blocks. place: a few places at G501 back; H with and without HOLLOW must be the same bits, table = simulator's slab must give H back, table = even slab solved in full shows what the simulator's fixed-at-3.2-GHz slab costs."""
import os, sys, time; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, walk_hollow as K, hollow as Q, block_shape as B, villa as V
if sys.argv[1] == "table":
    for v in sys.argv[2:]:
        for k in Q.KINDS:
            L, p = Q.draw(k, v, V.HARD_INFO["damp_db"]); E = [sum(B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, p["period"], a, True, 6)[2:]) for a in (0, 20, 45, 70) for f in np.arange(1.6e9, 4.81e9, .1e9)]; o = [B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, p["period"], 0., True, 6) for f in np.arange(1.6e9, 4.81e9, .05e9)]; side_ = 10 * np.log10(np.mean([q[2] + q[3] - abs(q[0]) ** 2 - abs(q[1]) ** 2 for q in o])); print(v, k, {n: (round(x, 3) if n != "kind" else x) for n, x in p.items()}, f"| energy at most {max(E):.3f} | straight on, power mean: back {10 * np.log10(np.mean([abs(q[0]) ** 2 for q in o])):.1f}, through {10 * np.log10(np.mean([abs(q[1]) ** 2 for q in o])):.1f}, sideways (left out) {side_:.1f} dB", flush=True)
    T = Q.ratios(K); print("simulator's slab, back and through, dB:", {k: (round(float(20 * np.log10(abs(T[k][4][:, 0])).mean()), 1), round(float(10 * np.log10((abs(T[k][5][:, 0]) ** 2).mean())), 1)) for k in Q.KINDS})
elif sys.argv[1] == "split":                                   # senders traced one at a time and all four together: is H_hollow joined in the order of H?
    import around as A; K.YAW_DEG = A.YAW["back"]; os.environ["VILLA"] += "_spl"; os.environ["HOLLOW"] = "1"; xml, objs = K.build("A_bnd"); D = A.DIST; ray = int(os.environ.get("RAYS", "200000")); dB = lambda a, b: round(float(10 * np.log10((abs(a - b) ** 2).sum() / (abs(b) ** 2).sum() + 1e-30)), 1); R = {}
    tx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for z in (2., 2.3) for x in (4., 9.2)])]; rx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for z in (2., 2.3) for x in (4.02, 9.22)])]; K.PANEL_W = 99
    for mode in ("solid", "hollow"):
        for n, k in (("1", 1), ("4", 4), ("4 again", 4)):
            Q.MODE = mode; K.TX_PER_TRACE = k; t = time.time(); H, m = K.run_split(xml, objs, tx, rx, 8, ray); h = K.H_HOLLOW.copy(); R[mode, n] = H, h; o = [[dB(h[:, i], H[:, j]) for j in range(4)] for i in range(4)]; print(f"{mode:6s} TX_PER_TRACE {n:8s} shapes {H.shape} {h.shape}, {m} paths, {time.time() - t:.1f} s", "| sender i of H_hollow against sender i of H: worst " + str(max(o[i][i] for i in range(4))) + ", against another sender: best " + str(min(o[i][j] for i in range(4) for j in range(4) if i != j)) + " dB" if mode == "solid" else "", flush=True)
        for a, b in (("1", "4"), ("4 again", "4")): print(f"   {mode}: TX_PER_TRACE {a} against {b}: H {dB(R[mode, a][0], R[mode, b][0])} dB, H_hollow {dB(R[mode, a][1], R[mode, b][1])} dB")
elif sys.argv[1] == "sheets":                                  # reflection straight on in the four band parts, and that nothing changes at 3.2 GHz
    xml, objs = K.build("A_bnd"); done = set(); w = 200
    for k, o in objs.items():
        key = (o["mat"], o["t"])
        if o["mat"] == "hollow_block" or key in done or not (o["mat"] in V.CUSTOM or o["mat"].startswith("itu_")): continue
        done.add(key); R, T = Q.sheet(K, o, 0); R2, T2 = Q.sheet(K, o, 1); mid = max(abs(x[w] - 1).max() for x in (R, T, R2, T2)); p = lambda x: np.round([10 * np.log10(np.mean(abs(x[(K.FREQS >= a) & (K.FREQS < a + .8e9), 0]) ** 2)) for a in (1.6e9, 2.4e9, 3.2e9, 4e9)], 1); print(f"{k:22s} {key} back {p(R)}, through {p(T)} dB against the simulator | at 3.2 GHz off by {mid:.1e} | largest at any angle {20 * np.log10(max(abs(R).max(), abs(R2).max())):.0f} dB", flush=True)
else:
    import around as A; K.YAW_DEG = A.YAW["back"]; os.environ["VILLA"] += "_hol"; xml, objs = K.build("A_bnd"); D = A.DIST; R = {}; ray = int(os.environ.get("RAYS", "200000")); Q._T.clear()
    tx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for z in (2., 2.3) for x in (4., 4.2)])]; rx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for z in (2., 2.3) for x in (3.97, 4.22)])]
    if sys.argv[1] == "bits":                                   # one set of traced paths for all runs, because the tracer never gives the same set twice
        import sionna.rt as S; real, kept = S.PathSolver, []
        class Once:
            def __call__(s, *a, **o): kept or kept.append(real()(*a, **o)); return kept[0]
        S.PathSolver = Once; load0, mat0, scenes = S.load_scene, K.materials, []
        def load(*a, **o):
            if not scenes: scenes.append(load0(*a, **o)); return scenes[0]
            for q in list(scenes[0].transmitters) + list(scenes[0].receivers): scenes[0].remove(q)
            return scenes[0]
        S.load_scene = load; K.materials = lambda sc, o: None if len(kept) else mat0(sc, o)
    for n, on, mode in (("off", "0", "solid"), ("solid table", "1", "solid"), ("slab, solved in full", "1", "slab"), ("hollow", "1", "hollow"), ("hollow, others off", "1", "hollow"), ("hollow, on the processor", "1", "hollow")):
        os.environ["HOLLOW"] = on; Q.MODE = mode; Q.OTHERS = "off" not in n; Q.CARD = "processor" not in n; t = time.time(); H, m = K.run_window(xml, objs, tx, rx, 8, ray); c = Q.COUNT["seconds"]; Q.COUNT["seconds"] = 0; R[n] = (H.copy(), None if K.H_HOLLOW is None else K.H_HOLLOW.copy()); print(f"{n:22s} {m} paths, {time.time() - t:.1f} s, hollow part {c:.1f} s", "H the same bits as without:", np.array_equal(H, R["off"][0]), "" if on == "0" else f"| H_hollow against H of the same run: {10 * np.log10((abs(R[n][1] - H) ** 2).sum() / (abs(H) ** 2).sum() + 1e-30):.1f} dB", flush=True)
    d = lambda a, b: 10 * np.log10((abs(R[a][1] - R[b][1]) ** 2).sum() / (abs(R[a][1]) ** 2).sum() + 1e-30); print("other sheets by frequency change H_hollow by", round(d("hollow", "hollow, others off"), 1), "dB of the whole echo"); print("card against processor version:", round(d("hollow, on the processor", "hollow"), 1), "dB"); sh = Q.COUNT.get("events"); print("wall meetings with a table of their own, by kind:", sh)
