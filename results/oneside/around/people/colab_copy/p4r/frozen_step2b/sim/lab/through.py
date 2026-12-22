"""Through the house like a CT scan. Simulated. One unit stands on one side, the other walks along the opposite side; both antennas at Z m (over the 2.1 m door openings and most furniture).
The first arrival passes straight through every wall on the line: each wall makes it later and weaker, whether or not that wall sends an echo back.
Pairs: west to east and front to back, Tx every TXD m, Rx every RXD m, all combinations, 1.8 m from the house wall.
Usage: VILLA=G104 HARD=1 ELEMENT=iso DIFFRACTION=0 FB_DB=20 python through.py trace        -> data/oneside/through_<villa>.npz (H: tone responses, tx, rx)      env SMOKE=1: 3 Tx only"""
import os, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, walk as W, around as A
Z, DIST, TXD, RXD = float(os.environ.get("Z", 2.35)), 1.8, float(os.environ.get("TXD", 1.0)), float(os.environ.get("RXD", 0.25)); NAME = os.environ["VILLA"]; OUT = os.path.join(W.DATA, f"through_{NAME}{os.environ.get('OUTX', '')}.npz")


def lines():
    """(Tx points, Rx points) of the two directions."""
    y, x = lambda d: np.arange(0.3, A.DEPTH - 0.2, d), lambda d: np.arange(0.3, A.W - 0.2, d)
    return [([(-DIST, q, Z, "t") for q in y(TXD)], [(A.W + DIST, q, Z, "t") for q in y(RXD)]), ([(q, -DIST, Z, "t") for q in x(TXD)], [(q, A.DEPTH + DIST, Z, "t") for q in x(RXD)])]


def trace():
    h = V.HARD_INFO["garden_wall_m"]; base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[]); D = A.DEPTH
    V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=D + 2), dict(base, name="plot_e", axis="y", at=17.0, a=-1.9, b=D + 2), dict(base, name="plot_b", axis="x", at=D + 2, a=-2.0, b=17.0)]
    os.environ["VILLA"] += "_through"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; H, T, R = [], [], []; t0 = time.time()
    for tx, rx in lines():
        if os.environ.get("SMOKE"): tx = tx[:3]
        for k in range(0, len(tx), 3):
            h_, _ = W.run_window(xml, objs, tx[k:k + 3], rx, 8, 200000)
            for j, p in enumerate(tx[k:k + 3]): H.append(h_[:, j].reshape(len(rx), -1)); T.append(np.repeat([p[:3]], len(rx), 0)); R.append([q[:3] for q in rx])
            import gc, drjit as dr; gc.collect(); dr.flush_malloc_cache(); print(NAME, k, f"{time.time() - t0:.0f} s", flush=True)
            if os.environ.get("SMOKE"): break
        if os.environ.get("SMOKE"): break
    np.savez(OUT + ".tmp.npz", H=np.concatenate(H).astype(np.complex64), tx=np.concatenate(T), rx=np.concatenate(R), freqs=W.FREQS, status="simulated"); os.replace(OUT + ".tmp.npz", OUT); print("saved", OUT, sum(map(len, H)), "links")


if __name__ == "__main__": trace()
