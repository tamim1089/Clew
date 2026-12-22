"""Check of a far scan before trusting its score: the outer wall's echo against the mirror law (strength falls as 1/distance, against the 1.0 m scan of the same wall), and where the echoes sit. Simulated.
  ... crane_far_face.py G502 west pole"""
import sys, numpy as np
h, side, kind = sys.argv[1:4]; C0 = 299792458.
def prof(f):
    q = np.load(f); H = q["H_hollow"].astype(complex); tx, rx, fr = q["tx"].astype(float), q["rx"].astype(float), q["freqs"].astype(float); a = float(q["dist"])
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; dL = C0 / (n * (fr[1] - fr[0])); w = np.blackman(len(fr))
    P = np.abs(np.fft.ifft(H[c] * w, n=n, axis=1)) / w.mean(); L0 = np.sqrt(((rx[c] - tx[c])**2)[:, [0, 2]].sum(1) + (2 * a)**2)
    depth = np.arange(-4., 14.7, .01); at = ((L0[:, None] + 2 * depth[None, :]) / dL) % n; i = at.astype(int); t = at - i
    V = (1 - t) * np.take_along_axis(P, i % n, 1) + t * np.take_along_axis(P, (i + 1) % n, 1); return a, depth, V
a1, d, near = prof(f"results/neon/raw_hollow_{h}_{side}_d100_noext_fb40.npz"); a2, _, far = prof(f"results/neon/raw_hollow_{h}_{side}_far20_{kind}.npz")
face = lambda V: (np.median(V[:, np.abs(d) <= .3].max(1)), np.median(d[np.abs(d) <= .3][V[:, np.abs(d) <= .3].argmax(1)]))
(A1, z1), (A2, z2) = face(near), face(far)
print(f"face echo: 1.0 m scan {20*np.log10(A1):.1f} dB at depth {z1:+.2f} m; {a2:.2f} m scan {20*np.log10(A2):.1f} dB at {z2:+.2f} m")
print(f"fall {20*np.log10(A2/A1):.1f} dB, mirror law {20*np.log10(a1/a2):.1f} dB, difference {20*np.log10(A2/A1*a2/a1):+.1f} dB")
m = 20 * np.log10(np.median(far, 0) / A2 + 1e-12); j = np.flatnonzero((m[1:-1] > m[:-2]) & (m[1:-1] >= m[2:])) + 1; top = sorted(sorted(j, key=lambda k: -m[k])[:8], key=lambda k: d[k])
print("strongest echoes against the face (depth m, dB; 18.74 m folds):", [(round(float(d[k]), 2), round(float(m[k]), 1)) for k in top])
