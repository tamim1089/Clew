"""What does face_delay really find in a file? The function's own answer, and the same search with a wider window and per height, so that a wrong peak shows. slot.sh python sim/lab/claude_face_delay.py <file> ..."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S
C0 = 299792458.
for p in sys.argv[1:]:
    q = np.load(p); H = q["H_hollow"].astype(complex); tx, rx, f = (q[k].astype(float) for k in ("tx", "rx", "freqs")); a = float(q["dist"]); n = 8192; dL = C0 / (n * (f[1] - f[0]))
    print(p.split("/")[-1], "| face_delay says %+.3f m | gap garden to front %.2f m" % (S.face_delay(p), a - 20.))
    for h in np.unique(tx[:, 2]):
        c = (np.abs(rx[:, 0] - tx[:, 0]) < .15) & (tx[:, 2] == h) & (rx[:, 2] == h)
        if not c.any(): print("   height %.1f: no close pairs" % h); continue
        P = np.abs(np.fft.ifft(H[c] * np.blackman(len(f)), n=n, axis=1)); L0 = np.sqrt((rx[c, 0] - tx[c, 0]) ** 2 + 4 * a * a); off = np.arange(-1.2, 2.4, .02)
        i = np.rint((L0[:, None] + off) / dL).astype(int) % n; m = 20 * np.log10(np.median(np.take_along_axis(P, i, 1), 0)); k = [j for j in range(1, len(m) - 1) if m[j] > m[j - 1] and m[j] >= m[j + 1] and m[j] > m.max() - 15]
        print("   height %.1f, %d pairs, peaks (depth late m, dB): " % (h, c.sum()) + ", ".join("%+.2f %.0f" % (off[j] / 2, m[j] - m.max()) for j in k))
