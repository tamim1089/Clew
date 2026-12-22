"""P1/P2 lead: do the crossed channels (send V, receive H and the reverse) show inner walls from the allowed distance, or the mirrored yard again? East side of G502, Gemini's scans, Gemini's focusing, nothing subtracted, 1 microwatt noise. Simulated.
For every noise seed: where the strongest marks sit in depth, and whether they stop where the wall stops."""
import os, sys, tempfile
os.environ.update(HARD="1", VILLA="G502", SIDE="east"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, neon_hood_reconstruct as H
from scipy.ndimage import maximum_filter1d
tmp = tempfile.mkdtemp(dir="/tmp/claude-1000/s/314614984985/scratchpad")
for tag in sys.argv[1:]:
    q = np.load(f"results/neon/standoff_G502_east_{tag}.npz")
    for ch in ("H_vv", "H_hv", "H_vh"):
        for seed in (42, 7, None):
            p = f"{tmp}/x.npz"; np.savez(p, H_hollow=q[ch], tx=q["tx"], rx=q["rx"], freqs=q["freqs"], dist=q["dist"]); V, x, d, M, a = H.focus_side_fullband(p, "G502", "east", seed is not None, seed or 0)
            W = [(w["name"], 15. - w["at"], w["a"], w["b"], w["doors"]) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]; A = np.nan_to_num(M, nan=-999.); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
            v = np.sort(A[pk])[::-1]; T = v[min(60, len(v) - 1)]; i, j = np.nonzero(pk & (A > T)); g, n = V.GAPS["east"], V.OUT["neighbours"]["east"]["d"]; dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
            lab = []
            for a_, b_ in zip(i, j):
                on = [w[0] for w in W if abs(d[b_] - w[1]) <= .2 and w[2] < x[a_] < w[3]]; off = [w[0] for w in W if abs(d[b_] - w[1]) <= .2 and not w[2] < x[a_] < w[3]]; mir = [t for t, u in (("garden mirror", g - dO), ("neighbour mirror", n - dO), ("garden twice", 2 * g - dO)) if abs(d[b_] - u) <= .15]
                lab.append(on[0] + " (true)" if on else ("beyond the end of " + off[0] if off else (mir[0] if mir else "other")))
            c = {k: round(lab.count(k) * .1, 1) for k in sorted(set(lab), key=lab.count, reverse=True)}
            print(f"{tag} {ch} noise {seed}: metres of the 60 strongest marks {c}")
            if seed == 42 and ch != "H_vv":
                for w in W:
                    r = lambda s: np.nanmedian([np.nanmax(A[k][np.abs(d - w[1]) <= .15]) for k in np.flatnonzero(s) if np.isfinite(M[k]).any()] or [np.nan]); ins = (x > w[2]) & (x < w[3]); print(f"     {w[0]:12s} {w[1]:.2f} m deep, from {w[2]:.1f} to {w[3]:.1f} m: level along the wall {r(ins):.0f} dB, same depth beyond its ends {r(~ins):.0f} dB")
