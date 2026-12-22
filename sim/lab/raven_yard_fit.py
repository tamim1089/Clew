"""Raven: can the yard echo be predicted from the outer wall's own echo and taken off, at 1 m? G502 east and west, simulated scans, no new tracing.
Model: yard = sum of copies of the outer wall's echo (gated out of the same data), each late by a known depth (garden wall g, neighbour n from the tape measure), one complex number per delay tap, the same for every antenna pair.
Exploratory: the list of depths and taps was tried on this villa only. Usage: PAIRS=west python raven_yard_fit.py <tap half width m>..."""
import os, sys, tempfile
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, neon_hood_reconstruct as H
C = 299792458.; D = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; T = tempfile.mkdtemp(); GN = {"east": (2.08, 4.15), "west": (2.49, 5.65)}
def fit(s, hw):
    a, b = np.load(D % (s, "none")), np.load(D % (s, "noext")); h = a["H_hollow"].astype(complex); f = a["freqs"]; g, n = GN[s]; A = 1.0
    N = 8192; df = f[1] - f[0]; t = np.fft.fft if False else None; p = np.fft.ifft(h, N, axis=1); r = np.arange(N) * C / (N * df) / 2      # one-way range
    gate = np.where(np.abs(r - A - .05) < .25, 1., 0.) + np.where((np.abs(r - A - .05) >= .25) & (np.abs(r - A - .05) < .4), .5 + .5 * np.cos(np.pi * (np.abs(r - A - .05) - .25) / .15), 0.)
    W = np.fft.fft(p * gate, axis=1)[:, :len(f)]
    deps = [g, 2 * g - A, 2 * g, n, n - A, g + n, 2 * n - A, g - A, n - 2 * A, n + g - A]
    taps = sorted({round(float(d + q), 3) for d in deps if d > .5 for q in np.arange(-hw, hw + 1e-9, .05)})
    E = np.exp(-2j * np.pi * np.outer(taps, f) * 2 / C); y = h - W
    G = np.einsum("if,kf->ik", W.conj(), W) if False else None
    ww = (np.abs(W) ** 2).sum(0); M = (E.conj() * ww[None]) @ E.T; v = E.conj() @ (W.conj() * y).sum(0)
    c = np.linalg.solve(M + 1e-6 * np.real(np.trace(M)) / len(taps) * np.eye(len(taps)), v); pred = W * (c @ E)[None]
    out = h - pred; truth = h - b["H_hollow"]
    win = np.hanning(len(f)); q = lambda x: (np.abs(np.fft.ifft(x * win, N, axis=1))[:, (r > A + 1.3) & (r < A + 9)] ** 2).mean()
    print(f"  {s} taps {len(taps)}: yard part 1.3 to 9 m behind the wall: left {10*np.log10(q(truth - pred)/q(truth)):.1f} dB; inside part changed by {10*np.log10(q(pred - truth*0)/q(b['H_hollow']) ):.1f} dB (removed energy over inside energy)", flush=True)
    d = {k: a[k] for k in a.files}; d["H_hollow"] = out; pth = f"{T}/raw_hollow_G502_{s}_fit.npz"; np.savez(pth, **d); _, x, dd, Mm, _ = H.focus_side_fullband(pth, "G502", s); os.remove(pth); return x, dd, Mm
if __name__ == "__main__":
    for k in sys.argv[1:]: S4.score(lambda s, kk: fit(s, float(kk)), k)
