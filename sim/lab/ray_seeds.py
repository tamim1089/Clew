"""How many rays make the inside echoes stable? Same scan windows traced with two seeds each; what differs between seeds is what the rays missed. One sender per trace, whole path list. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 RAY_PASS=0.8 RAYS=8000000 SEED=42 python sim/lab/ray_seeds.py run <x,x> <folder>
       python sim/lab/ray_seeds.py table <folder>"""
import os, sys, time, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
if sys.argv[1] == "run":
    import walk as W, around as A
    side, v = os.environ["SIDE"], os.environ["VILLA"]; os.environ["VILLA"] += f"_seeds_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); Z = (2.0, 2.9)
    for x in map(float, sys.argv[2].split(",")):
        t = [(x, -A.DIST, z) for z in Z]; r = [(a, -A.DIST, z) for z in Z for a in np.arange(x - .275, x + .3, W.RX_DX)]; s = time.time()
        H = np.asarray(W.run_split(xml, objs, [(*q, "p") for q in A.to_house(side, t)], [(*q, "p") for q in A.to_house(side, r)], 8, int(os.environ["RAYS"]))[0]); s = time.time() - s
        os.makedirs(sys.argv[3], exist_ok=True); np.savez(f"{sys.argv[3]}/{v}_{side}_{x}_{int(os.environ['RAYS']) // 1000000}_{W.SEED}.npz", H=H, t=t, r=r, want=W.PATH_COUNT, s=s); print(v, side, x, os.environ["RAYS"], W.SEED, f"{s:.0f} s", W.PATH_COUNT[-2:], flush=True)
else:
    from path_cap_cmp import prof
    F = {tuple(os.path.basename(f)[:-4].split("_")): f for f in glob.glob(sys.argv[2] + "/*.npz")}; P = {k: prof(*[np.load(f)[q] for q in "Htr"]) for k, f in F.items()}; parts = ((.5, 2), (2, 4), (4, 7), (7, 10)); top = max(int(k[3]) for k in P)
    print("dB under the outer wall echo: echo | difference between two seeds | difference to the largest run (rms over pairs)")
    for k in sorted(P, key=lambda k: (k[:3], int(k[3]))):
        if k[4] != "42": continue
        d, a = P[k]; w = np.sqrt((np.abs(a[:, np.abs(d) < .2]) ** 2).mean(0).max()); L = lambda q, m: f"{20 * np.log10(np.sqrt((np.abs(q[:, m]) ** 2).mean()) / w + 1e-12):.0f}"; b, c = P.get((*k[:4], "43")), P.get((*k[:3], str(top), "42")) or P.get((*k[:3], str(top), "43"))
        print(f"{' '.join(k[:3]):16s} {k[3]:>3s} million: " + "   ".join(f"{lo:g}-{hi} m {L(a, m)}|{L(a - b[1], m) if b else '-'}|{L(a - c[1], m) if c and int(k[3]) != top else '-'}" for lo, hi in parts for m in [(d >= lo) & (d < hi)]))
