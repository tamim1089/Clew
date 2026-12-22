"""What the radar hears of the still house from the ten standing places, kept path by path, so the echo can be recomputed when the radar itself moves by millimetres. Simulated.
Moving the radar by d changes each path's length by -(first direction + last direction) . d (Fermat: exact to first order in the path, all orders in the phase), so no two traces are subtracted.
Same scene, antennas and places as people_around.py; both antennas are the real element. Usage: VILLA=G41 HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 python people_v3_paths.py   -> /content/p3/paths_<villa>.npz"""
import os, sys, inspect, time
import numpy as np, people_around as PA
W, V, D = PA.W, PA.V, PA.D
KEEP = []


def main():
    s = inspect.getsource(W.run_window); old = "H[i, j] = tone_sum(a[i, j][:, k], tau[i, j, k] + dtau[i, j, k])"; assert s.count(old) == 1
    new = """V_ = verts[:, i, j, k]; n_ = (inter[:, i, j, k] != 0).sum(0); q_ = np.arange(len(k)); u_ = V_[0, q_] - tx_pos[j]; w_ = V_[np.maximum(n_ - 1, 0), q_] - rx_pos[i]
            KEEP.append((j, i, a[i, j][0, k], tau[i, j, k] + dtau[i, j, k], u_ / np.linalg.norm(u_, axis=1)[:, None] + w_ / np.linalg.norm(w_, axis=1)[:, None]))"""
    W.KEEP = KEEP; exec(compile(s.replace(old, new), "run_window_paths", "exec"), W.__dict__)
    h = V.HARD_INFO["garden_wall_m"]; base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
    V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=D + 2), dict(base, name="plot_e", axis="y", at=17.0, a=-1.9, b=D + 2), dict(base, name="plot_b", axis="x", at=D + 2, a=-2.0, b=17.0)]
    os.environ["VILLA"] += "_v3paths"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; t0 = time.time(); R = []
    for st, (side, q) in enumerate(PA.STOPS):
        W.YAW_DEG = PA.A.YAW[side]
        for r, z in enumerate(PA.ZA):
            p = [(*x, "p") for x in PA.ants(side, q, z)]; KEEP.clear()
            for k in range(12):
                try: W.run_window(xml, objs, [p[i] for i in PA.TX], [p[i] for i in PA.RX], 6, 200000); break
                except RuntimeError as e: print("waiting", str(e)[:80], flush=True); KEEP.clear(); PA.free(); time.sleep(15)
            for j, i, a, t, u in KEEP: R.append(np.c_[np.full(len(a), st), np.full(len(a), r * 16 + j * 4 + i), a.real, a.imag, t.real, t.imag, u])
            PA.free()
        print(side, q, sum(map(len, R)), "paths", f"{time.time() - t0:.0f} s", flush=True)
    np.savez(f"/content/p3/paths_{PA.NAME}.npz", R=np.concatenate(R))          # stop, pair (same order as people_fuse pairs), a (2), delay (2), direction sum (3)


if __name__ == "__main__": main()
