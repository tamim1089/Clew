"""Beaver: do the stairs show from the street? (2026-12-22, written before the front low files). All data SIMULATED.
Two versions of the same front scan, with and without stairs (impossible in the field). The pictures of
things_score.py are built for both, subtracted, and the strongest change inside the stair block is compared with a
noise-only picture of the same scan. Frozen prediction (predictions_front.md): 20 dB or more over noise.

  things_stairs.py G502 <front scan with stairs> <front scan without stairs>"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as S


def main(villa, with_path, without_path):
    S.forbid(villa)
    Hs = S.house_from_villa(villa)
    import villa as V
    st = V.STAIRS
    d0, d1, u0, u1 = st["y0"], st["y0"] + st["n"] * st["run"], st["x"][0], st["x"][1]     # front face is y = 0
    Z = {}
    for name, path, noise in (("with", with_path, False), ("without", without_path, False), ("noise", with_path, True)):
        out = os.path.join(S.OUT_DIR, "cache", f"{villa}_stairs_front_{name}.npz")
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(path):
            S.make_one(path, "front", f"stairs_{name}", Hs, out, only_noise=noise)
        Z[name] = np.load(out)
    u, d, ref = Z["with"]["u"], Z["with"]["d"], float(Z["with"]["ref"])
    diff = (np.abs(Z["with"]["img"] - Z["without"]["img"]) ** 2).mean((0, 1))
    zn = (np.abs(Z["noise"]["img"]) ** 2).mean((0, 1))
    iu = (u >= u0 - 0.1) & (u <= u1 + 0.1); jd = (d >= d0 - 0.1) & (d <= d1 + 0.1)
    box = diff[np.ix_(iu, jd)]
    i, j = np.unravel_index(np.argmax(box), box.shape)
    over = S.db10(box.max() / np.median(zn[:, jd]))
    print(f"stairs block x {u0:.2f} to {u1:.2f}, depth {d0:.2f} to {d1:.2f} m")
    print(f"strongest change in the block: {S.db10(box.max() / ref):+.1f} dB against the outer wall, {over:+.1f} dB over noise, at x {u[iu][i]:.2f} depth {d[jd][j]:.2f}")
    out_box = diff.copy(); out_box[np.ix_(iu, jd)] = 0
    k, l = np.unravel_index(np.argmax(out_box), out_box.shape)
    print(f"strongest change outside the block: {S.db10(out_box.max() / ref):+.1f} dB at x {u[k]:.2f} depth {d[l]:.2f}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
