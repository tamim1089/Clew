"""What the radar hears of the still house from the ten standing places, kept path by path, so the echo can be recomputed when the radar itself moves by millimetres. Simulated.
Moving the radar by d changes each path's length by -(first direction + last direction) . d (Fermat: exact to first order in the path, all orders in the phase), so no two traces are subtracted.
Same scene, antennas and places as people_around.py; both antennas are the real element. Usage: VILLA=G41 HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 python people_v3_paths.py   -> /content/p3/paths_<villa>.npz"""
import os, sys, inspect, time
import numpy as np, people_around as PA
W, V, D = PA.W, PA.V, PA.D
KEEP = []


def main():
    import people_v4_paths as P4; pos = {}
    def store(j, i, a, t, v, c):
        m = np.arange(len(a)); u = v[0, m] - pos["tx"][j]; w = v[np.maximum(c - 1, 0), m] - pos["rx"][i]; KEEP.append((j, i, a, t, u / np.linalg.norm(u, axis=1)[:, None] + w / np.linalg.norm(w, axis=1)[:, None]))
    P4.patch(W, store)
    h = V.HARD_INFO["garden_wall_m"]; base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
    if getattr(V, "OUT", None) is None: V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=D + 2), dict(base, name="plot_e", axis="y", at=17.0, a=-1.9, b=D + 2), dict(base, name="plot_b", axis="x", at=D + 2, a=-2.0, b=17.0)]
    os.environ["VILLA"] += "_v3paths"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; t0 = time.time(); R = []
    if os.environ.get("ALL28"): PA.STOPS = P4.STOPS          # the 32 places of version 4, saved under /content/p4
    for st, (side, q) in enumerate(PA.STOPS):
        W.YAW_DEG = PA.A.YAW[side]
        for r, z in enumerate(PA.ZA):
            p = [(*x, "p") for x in (P4.ants if os.environ.get("ALL28") else PA.ants)(side, q, z)]; KEEP.clear(); pos.update(tx=np.array([p[i][:3] for i in PA.TX]), rx=np.array([p[i][:3] for i in PA.RX]))
            for k in range(12):
                try: W.run_window(xml, objs, [p[i] for i in PA.TX], [p[i] for i in PA.RX], 6, P4.RAYS); break
                except RuntimeError as e: print("waiting", str(e)[:80], flush=True); KEEP.clear(); PA.free(); time.sleep(15)
            for j, i, a, t, u in KEEP: R.append(np.c_[np.full(len(a), st), np.full(len(a), r * 16 + j * 4 + i), a.real, a.imag, t.real, t.imag, u])
            PA.free()
        print(side, q, sum(map(len, R)), "paths", f"{time.time() - t0:.0f} s", flush=True)
    np.savez(f"/content/p4/still_{PA.NAME}.npz" if os.environ.get("ALL28") else f"/content/p3/paths_{PA.NAME}.npz", R=np.concatenate(R), switches=P4.switches())          # stop, pair (same order as people_fuse pairs), a (2), delay (2), direction sum (3)


if __name__ == "__main__": main()
