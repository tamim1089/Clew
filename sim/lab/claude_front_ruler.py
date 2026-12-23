"""The house front as a measured pulse: its own echo has gone through the garden wall twice, so it carries the garden wall's ringing and delay. Divide every echo by it (seismics: wavelet deconvolution).
Per antenna height: line all pairs up on the front's straight path, average, keep -0.3 to +1.2 m of depth around the front (before gap echo and first inner wall), that is W(f). H' = H conj(W) / (|W|^2 + e max|W|^2) x rms|W|, e = 0.03 fixed here, not tuned.
Nothing in it comes from the plan of the house: only the distance to the front, which the radar measures. Writes a copy with H_hollow replaced.  slot.sh python sim/lab/claude_front_ruler.py <in.npz> <out folder>"""
import sys, os, numpy as np
E, C0, NEAR, FAR = .03, 299792458., -.3, 1.2
def ruler(q):
    H = q["H_hollow"].astype(complex); tx, rx, f = (q[k].astype(float) for k in ("tx", "rx", "freqs")); a = float(q["dist"]); out = H.copy(); n = 8192; d = np.arange(n) * C0 / (n * (f[1] - f[0])) / 2; d = np.where(d > d[-1] / 2, d - (d[-1] + d[1]), d)
    gate = np.where((d > NEAR) & (d < FAR), 1., 0.); k = np.hanning(int(.3 / d[1]) | 1); gate = np.real(np.fft.ifft(np.fft.fft(gate) * np.fft.fft(np.roll(np.pad(k / k.sum(), (0, n - len(k))), -(len(k) // 2)))))
    for h in np.unique(tx[:, 2]):
        I = tx[:, 2] == h; L = np.sqrt((rx[I, 0] - tx[I, 0]) ** 2 + (rx[I, 2] - tx[I, 2]) ** 2 + 4 * a * a)
        A = (H[I] * np.exp(2j * np.pi * f * L[:, None] / C0)).mean(0); W = np.fft.fft(np.fft.ifft(A, n) * gate)[:len(f)]; w2 = np.abs(W) ** 2
        out[I] = H[I] * np.conj(W) / (w2 + E * w2.max()) * np.sqrt(w2.mean())
    return out
if __name__ == "__main__":
    q = dict(np.load(sys.argv[1])); q["H_hollow"] = ruler(q).astype(np.complex64); p = os.path.join(sys.argv[2], os.path.basename(sys.argv[1])); np.savez(p, **q); print("wrote", p)
