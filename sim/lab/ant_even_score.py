"""Hollow against even-slab run, G502 west pole. Frozen before the even file exists. Levels of both files are taken against the HOLLOW file's face echo (same rays), so a changed face strength cannot fake a drop.
  BLOCK CELLS: the line at 1.05 and 1.20 m is -52 dB or lower in the even file (it is -42 and -41 in the hollow file).
  NOT THE CELLS: it stays between -45 and -38 dB at both.  Anything else: mixed, and reported as that.
  My bet: mixed, about -48 at 1.05 and -44 at 1.20 (the block alone gives only -48 and -56 there)."""
import numpy as np
C0 = 299792458.0; n = 8192
def load(path):
    z = np.load(path); X = z["H_hollow"].astype(complex); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"].astype(float); a = float(z["dist"]); dd = C0 / (2 * n * (f[1] - f[0]))
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; P = np.fft.ifft(X[c] * np.blackman(len(f)), n=n, axis=1); L0 = np.sqrt((rx[c, 0] - tx[c, 0]) ** 2 + (rx[c, 2] - tx[c, 2]) ** 2 + (2 * a) ** 2)
    ks = np.arange(-40, int(2 / dd)); idx = (L0[:, None] / (2 * dd) + ks[None, :]) % n; i = idx.astype(int); w = idx - i
    return np.abs((1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)), ks * dd
if __name__ == "__main__":
    base = "results/neon/raw_hollow_G502_west_far20_pole"
    H, d = load(base + ".npz"); face = np.abs(H[:, np.abs(d) < .1]).max(1); keep = face > .5 * np.median(face)
    for name, path in (("hollow", base + ".npz"), ("even", base + "_even.npz")):
        A, d = load(path); assert len(A) == len(face), (len(A), len(face))
        out = [20 * np.log10(np.median(A[keep][:, np.abs(d - x) <= .075].max(1) / face[keep])) for x in (0., .3, .6, 1.05, 1.2, 1.5)]
        print(f"{name:7s} dB against the hollow face at 0, 0.3, 0.6, 1.05, 1.20, 1.50 m:", " ".join(f"{v:.0f}" for v in out))
