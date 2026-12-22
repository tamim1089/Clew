"""Raven: does the pole beat the low antennas on the house face from 20 m? Reads results/neon/raw_hollow_<villa>_<side>_far20_{pole,low}.npz. Simulated files.
Level = median over the walk of the strongest echo within 0.4 m of the house face; the 37.47 m repeat of the tones is wrapped. Also the level at the garden wall's copy depth against the face.
  python sim/lab/raven_far_check.py G502 west 2.49"""
import sys, numpy as np
villa, side, gap = sys.argv[1], sys.argv[2], float(sys.argv[3]); got = {}
for tag in ("pole", "low"):
    q = np.load(f"results/neon/raw_hollow_{villa}_{side}_far20_{tag}.npz"); H, f, a = q["H_hollow"], q["freqs"], float(q["dist"]); n = 8192; c = 299792458.
    P = np.abs(np.fft.ifft(H * np.hanning(len(f)), n, axis=1)); path = np.arange(n) * c / (n * (f[1] - f[0])); W = c / (f[1] - f[0])
    def lev(d):
        m = np.abs((path - 2 * (a + d) % W + W / 2) % W - W / 2) < .8; return 20 * np.log10(np.median(P[:, m].max(1)))
    got[tag] = (lev(0.), lev(gap) - lev(0.)); print(f"{tag}: house face {got[tag][0]:.1f} dB, at copy depth {gap} m {got[tag][1]:+.1f} dB against the face")
print(f"pole minus low on the house face: {got['pole'][0] - got['low'][0]:+.1f} dB (predicted about +25)")
