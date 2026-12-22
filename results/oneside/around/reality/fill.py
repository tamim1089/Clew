"""Fill switched-off tones of a stepped-frequency scan from the tones that are left. Every echo is a sharp point in delay, so few delays explain a whole sweep: find them on the good tones
(accelerated soft thresholding, threshold lowered step by step), then compute what they would give on the bad ones. Uses only the scan itself. Known idea: Nguyen and Do, US Army lab, recovery of missing bands in ultra-wideband SAR."""
import numpy as np
C0 = 299792458.0
def fill(H, f, it=40, steps=(.3, .1, .03, .01, .003), reach=36.0, over=4):
    H = np.asarray(H, np.complex64); nf = len(f); N = 1 << int(np.ceil(np.log2(nf * over))); bad = np.all(H == 0, 0); ok = ~bad; K = int(reach / (C0 / (N * (f[1] - f[0]))))
    out = H.copy()
    for a in range(0, len(H), 400):
        y = H[a:a + 400]; x = np.zeros((len(y), N), np.complex64); z = x; t = 1.0; L = N                                  # model: tones = fft(x)[:nf]; largest eigenvalue of the step is N
        g0 = np.abs(np.fft.ifft(np.where(ok, y, 0), n=N, axis=1)[:, :K]).max(1, keepdims=True)
        for s in steps:
            z = x; t = 1.0
            for _ in range(it):
                r = np.fft.fft(z, axis=1)[:, :nf]; r = np.where(ok, y - r, 0); q = z + np.fft.ifft(r, n=N, axis=1); q[:, K:] = 0
                m = np.abs(q); xn = q * np.maximum(1 - s * g0 / np.maximum(m, 1e-20), 0); tn = (1 + np.sqrt(1 + 4 * t * t)) / 2; z = xn + (t - 1) / tn * (xn - x); x = xn.astype(np.complex64); z = z.astype(np.complex64); t = tn
        out[a:a + 400][:, bad] = np.fft.fft(x, axis=1)[:, :nf][:, bad]
    return out
if __name__ == "__main__":
    import sys, time
    z = np.load(sys.argv[1]); f = z["freqs"].astype(float); T = z["H"][::int(sys.argv[2])]; B = [(1.559, 1.610), (1.805, 1.880), (2.110, 2.170), (2.400, 2.4835), (2.500, 2.690), (3.300, 3.800)]
    bad = np.any([(f >= a * 1e9) & (f <= b * 1e9) for a, b in B], 0); G = T.copy(); G[:, bad] = 0; w = np.hanning(len(f)); r = np.arange(len(f)) * C0 / (len(f) * (f[1] - f[0])) / 2
    P = lambda X: np.mean(abs(np.fft.ifft(X * w, axis=1)) ** 2, 0); k = (r > 3) & (r < 14); db = lambda a: 10 * np.log10(a)
    print("inside echo power %.1f dB; error with the tones missing %.1f dB" % (db(P(T)[k].mean()), db(P(T - G)[k].mean())))
    for kw in (dict(), dict(it=100), dict(it=40, steps=(.3, .1, .03, .01, .003, .001, .0003))):
        t = time.time(); F = fill(G, f, **kw); print(kw, "error after filling %.1f dB, %.1f s for %d sweeps" % (db(P(T - F)[k].mean()), time.time() - t, len(T)), flush=True)
