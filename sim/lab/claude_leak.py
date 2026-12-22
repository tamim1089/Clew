"""Kill test for the crossed channels: real antennas leak part of the normal channel into the crossed one. Adds leak * (VV + HH) with a random phase to HV and VH and scores again. East side of G502, S2 (20 degree beam, 1.83 m), 1 microwatt noise, nothing subtracted. Simulated scan, assumed leak."""
import os, sys, tempfile
os.environ.update(HARD="1", VILLA="G502", SIDE="east"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, neon_hood_reconstruct as H
from scipy.ndimage import maximum_filter1d
tmp = tempfile.mkdtemp(dir="/tmp/claude-1000/s/314614984985/scratchpad"); q = np.load(f"results/neon/standoff_G502_east_{sys.argv[1]}.npz"); rng = np.random.default_rng(1)
def look(h, noise=True):
    p = f"{tmp}/x.npz"; np.savez(p, H_hollow=h, tx=q["tx"], rx=q["rx"], freqs=q["freqs"], dist=q["dist"]); return H.focus_side_fullband(p, "G502", "east", noise)
def ref(h): # strength of the outer wall in this channel, dB
    P = np.fft.ifft(h * np.blackman(h.shape[1]), n=8192, axis=1); L = np.arange(8192) * 299792458. / (8192 * (q["freqs"][1] - q["freqs"][0])); k = np.abs(L - 2 * float(q["dist"])) < .3; return 20 * np.log10(np.median(np.abs(P[:, k]).max(1)))
r = {c: ref(q[c]) for c in ("H_vv", "H_hh", "H_hv", "H_vh")}; print("outer wall in each channel against VV (dB):", {c: round(float(a - r["H_vv"]), 1) for c, a in r.items()})
for leak in (None, -45, -40, -35, -30, -25, -20):
    out = []
    for ch in ("H_hv", "H_vh"):
        h = q[ch] + (0 if leak is None else 10 ** (leak / 20) * (np.exp(2j * np.pi * rng.random()) * q["H_vv"] + np.exp(2j * np.pi * rng.random()) * q["H_hh"]) / np.sqrt(2)); V, x, d, M, a = look(h)
        W = [(15. - w["at"], w["a"], w["b"], w["doors"]) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]; ok = lambda w: (x > w[1]) & (x < w[2]) & ~np.any([(x > u[0]) & (x < u[1]) for u in w[3]] + [np.zeros(len(x), bool)], 0) & np.isfinite(M).any(1)
        has = np.array([ok(w) for w in W]); at = np.array([w[0] for w in W]); A = np.nan_to_num(M, nan=-999.); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); best = {}
        for wl in (.5, .2, .1):
            b = (0., 0.)
            for T in np.arange(-80, 60, .5):
                i, j = np.nonzero(pk & (A > T))
                if len(i) < 5: continue
                D_ = np.where(has[:, i].T, np.abs(at[None] - d[j][:, None]), 9.); wr = (D_.min(1) > .3).mean(); sh = np.mean([(np.abs(d[j][i == k] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n])])
                if wr <= wl and sh > b[0]: b = (sh, T)
            best[wl] = b[0]
        out.append(f"{ch} " + "/".join(f"{best[w]:.2f}" for w in best))
    print(f"leak {leak} dB: shown at wrong up to 0.50/0.20/0.10  " + "   ".join(out), flush=True)
