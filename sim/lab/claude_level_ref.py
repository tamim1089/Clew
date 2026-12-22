"""Practice (G502, G503, G504 after its one frozen score): how loud is the outer wall itself, and how loud are inner walls with nothing in front, in raw level and against the outer wall. Simulated.
If raw levels agree between houses better than levels against the outer wall, the limit should hang on the radar's own calibration."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
for h in sys.argv[1:]:
    W = [w for w in C.plan(h) if w["axis"] == "y"]
    for side in ("west", "east"):
        V, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_{h}_{side}_d100_noext_fb40.npz", h, side)
        u = np.arange(.5, V.OUT["depth"] - .5, .1); L = np.array([M[np.argmin(np.abs(x - p))] for p in u]); has = np.array([(u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0) for w in W])
        o = L[:, (d > -.15) & (d < .25)].max(1); quiet = np.median(L[:, (d > 2) & (d < 13)], 1)
        print(f"{h} {side}: outer wall {np.median(o):6.1f} dB raw, middle of the house {np.median(quiet - o):6.1f} against it", flush=True)
        for n, w in enumerate(W):
            dep = w["at"] if side == "west" else 15 - w["at"]; k = [i for i in np.flatnonzero(has[n]) if not any(has[m][i] and ((W[m]["at"] < w["at"]) if side == "west" else (W[m]["at"] > w["at"])) for m in range(len(W)))]
            if len(k) < 4: continue
            z = L[k][:, (d > dep - .1) & (d < dep + .4)]; p = z.max(1); at = d[(d > dep - .1) & (d < dep + .4)][z.argmax(1)] - dep
            print(f"   {w['name']:12s} depth {dep:5.2f} m, nothing in front on {len(k)*.1:.1f} m: raw {np.median(p):6.1f}, against the outer wall {np.median(p - o[k]):6.1f} dB, reads {100*np.median(at):4.0f} cm deep", flush=True)
