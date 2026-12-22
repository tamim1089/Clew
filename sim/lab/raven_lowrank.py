"""Raven: take out what stays the same along the facade (mean per antenna pair type), or the k strongest patterns, then score. G502 east and west at 1 m, simulated. none = with yard, noext = yard absent (to see what the filter costs the walls)."""
import os, sys, tempfile
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, neon_hood_reconstruct as H
D = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; T = tempfile.mkdtemp()
def get(s, kind):
    k, src = kind.split(":"); a = np.load(D % (s, "none")); b = np.load(D % (s, "noext")); dr = {"none": 0., "noext": 999.}.get(src); dr = float(src) if dr is None else dr; h = b["H_hollow"] + 10 ** (-dr / 20) * (a["H_hollow"].astype(complex) - b["H_hollow"]); tx, rx = a["tx"], a["rx"]
    j = float(os.environ.get("JIT_MM", 0)) * 1e-3
    if j: pos, ip = np.unique(np.round(tx, 3), axis=0, return_inverse=True); e = np.random.default_rng(3 if s == "west" else 4).normal(0, j, len(pos))[ip.ravel()]; h *= np.exp(-4j * np.pi * a["freqs"][None] * e[:, None] / 299792458.)
    ow = float(os.environ.get("OWN", 99))  # screen's own echo, dB down (99 = none), as in claude_p2_blend
    if ow < 99: h = h * (1 + 10 ** (-ow / 20) * np.exp(-2j * np.pi * a["freqs"] * 2 * (float(a["dist"]) + .08) / 299792458.))[None]
    key = np.round(np.c_[rx - tx, tx[:, 1:], rx[:, 1:]], 2); _, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel()
    if k == "off":
        pass
    elif k == "mean":
        for q in np.unique(g):
            if (g == q).sum() >= int(os.environ.get("MIN", 1)): h[g == q] -= h[g == q].mean(0)
        if s == "west": print(f"  share of pairs in groups under 4: {np.mean(np.bincount(g)[g] < 4):.3f}")
    else:
        for q in np.unique(g):
            U, S_, V = np.linalg.svd(h[g == q], full_matrices=False); S_[:int(k)] = 0; h[g == q] = (U * S_) @ V
    d = {n: a[n] for n in a.files}; d["H_hollow"] = h; p = f"{T}/raw_hollow_G502_{s}_lr.npz"; np.savez(p, **d); _, x, dd, M, _ = H.focus_side_fullband(p, "G502", s); os.remove(p)
    if s == "west": print(f"  {s} pair groups {g.max()+1}, sizes {np.bincount(g).min()} to {np.bincount(g).max()}", flush=True)
    return x, dd, M
if __name__ == "__main__":
    for k in sys.argv[1:]: print(k); S4.score(get, k)
