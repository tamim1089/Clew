"""Hidden wall against a double bounce, by band, from the simulator's block models. hidden/bounce = |T_in|^2 / (|R_in| |R_out|) (the outer passage cancels).
CALCULATED, straight on, dry drawn blocks. Run: ... otter_margin.py"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", SIDE="west")
import numpy as np, importlib, villa as V, hollow, block_shape as B
BANDS = [(0.4, 1.0), (0.6, 1.4), (1.0, 2.0), (1.6, 2.6), (2.6, 3.7), (3.7, 4.8), (1.6, 4.8)]
for h in ("G502", "G503", "G504"):
    os.environ["VILLA"] = h; importlib.reload(V); damp = float(V.HARD_INFO.get("damp_db", 0.0))
    L = {k: hollow.draw(k, h, damp) for k in ("in", "out")}
    for lo, hi in BANDS:
        fs = np.arange(lo, hi + 1e-6, 0.05) * 1e9; m = {}
        for k, (layers, p) in L.items():
            r = np.array([B.layers([(t, [(w, e(q)) for w, e in cc]) for t, cc in layers], q, p["period"], 0.0, N=6) for q in fs]); m[k] = 10 * np.log10(np.mean(np.abs(r) ** 2, 0))
        Ri, Ti = m["in"]; Ro = m["out"][0]
        print(f"{h} {lo:.1f}-{hi:.1f} GHz: inner passage {Ti:5.1f} dB, inner echo {Ri:5.1f}, outer echo {Ro:5.1f} | hidden wall minus double bounce {2*Ti - Ri - Ro:+5.1f} dB | two passages cost {2*Ti:5.1f} dB", flush=True)
