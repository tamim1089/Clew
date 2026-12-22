"""Lynx: what a split pair loses on the person, from Wolf's traced one-way paths (simulated, NOT converged). Echo of pair (A,B) = one-way power A times one-way power B (reciprocity).  usage: folder with slim_*.npz"""
import sys, numpy as np
F = np.linspace(2.400e9, 2.4835e9, 13); FC = 3.2e9
for v in ("G501", "G503"):
    Z = np.load(f"{sys.argv[1]}/slim_{v}.npz"); I, a, tau, fac, P = Z["I"].astype(int), Z["a"], Z["tau"], Z["fac"], Z["P"]; ns, na, nb = len(Z["stops"]), 16, len(P)
    k = I[:, 2] < nb; G = np.zeros((ns, na, nb, len(F)), np.complex128)
    for t, f in enumerate(F):
        w = (f - 2.4e9) / .2e9; x = a[k] * np.exp(-2j * np.pi * tau[k] * (f - FC)) * (fac[k, 0] * (1 - w) + fac[k, 1] * w) * (FC / f); np.add.at(G[:, :, :, t], (I[k, 0], I[k, 1], I[k, 2]), x)
    p = 10 * np.log10((np.abs(G[:, :8]) ** 2).mean((1, 3)) + 1e-30)          # row 2.8 m: [place, spot], dB one way
    side = Z["stops"][:, 0].astype(int); front = np.flatnonzero(side == 0); ws = np.flatnonzero(side >= 2)
    for name, pairs in (("corner (front + side)", [(i, j) for i in front for j in ws]), ("front + back", [(i, j) for i in front for j in np.flatnonzero(side == 1)]), ("front split, same street", [(i, j) for i in front for j in front if i < j])):
        d = np.concatenate([(p[j] - p[i]) for i, j in pairs])          # split echo (pA+pB) against unit A's own (2 pA)
        best = max(pairs, key=lambda q: np.median(p[q[0]] + p[q[1]]))
        print(f"{v} {name:26s}: split against front unit alone, middle {np.median(d):+.1f} dB, nine in ten within {np.percentile(d, 5):+.0f} to {np.percentile(d, 95):+.0f}")
    own = np.stack([2 * p[i] for i in front]).max(0); c = np.stack([p[i] + p[j] for i in front for j in ws]).max(0)
    print(f"{v} best corner pair per spot against best front unit per spot: middle {np.median(c - own):+.1f} dB, spots {np.round(c - own).astype(int).tolist()}")
