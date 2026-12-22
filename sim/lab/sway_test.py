"""How long must a standing pair listen to see a person sway behind two block walls? Synthetic signal, our noise model (sim/oneside.py).
One focused voxel: coherent sum over 401 tones and NP pairs (assumed ideal). Static echoes are removed by taking out the mean of the window.
Detector: energy of the slow part (0.1 to 1.5 Hz) after mean removal. Threshold from empty runs."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, oneside as O
rng = np.random.default_rng(5); DT = 0.04; F = np.linspace(1.6e9, 4.8e9, 401); K = 2 * np.pi * 3.2e9 / O.C0
_, sig = O.add_noise(np.zeros((1, 401), np.complex64), F, DT, rng)
def stat(x):
    n = x.shape[1]; X = np.fft.fft(x - x.mean(1, keepdims=True), axis=1); f = np.abs(np.fft.fftfreq(n, DT)); return (np.abs(X[:, (f > 1e-6) & (f <= 1.5)]) ** 2).sum(1) / n
def run(echo_db, sway_mm, T, NP, n0=20000, n1=2000, fs=0.3):
    n = int(round(T / DT)); s = sig / np.sqrt(401 * NP); g = lambda m: s / np.sqrt(2) * (rng.standard_normal((m, n)) + 1j * rng.standard_normal((m, n)))
    th = np.sort(stat(g(n0)))[-int(n0 * 1e-3)]; t = np.arange(n) * DT; ph = rng.uniform(0, 2 * np.pi, (n1, 1)); c = rng.uniform(0, 2 * np.pi, (n1, 1))
    x = 10 ** (echo_db / 20) * np.exp(1j * (c + 2 * K * sway_mm / 1000 * np.sin(2 * np.pi * fs * t[None] + ph))); return float((stat(x + g(n1)) > th).mean())
if __name__ == "__main__":
    print("noise per tone and pair, 40 ms sweep: %.1f dB" % (20 * np.log10(sig)))
    for lab, e, sw in (("dry walls, 5 mm sway", -140.7, 5), ("dry walls, 2 mm sway", -140.7, 2), ("damp walls (-32 dB two-way), 5 mm sway", -172.7, 5), ("cat-size echo (-12.7 dB), 5 mm", -153.4, 5)):
        for NP in (1, 16):
            print(f"{lab}, {NP} pairs: share detected at 1 false alarm in 1000:", {T: round(run(e, sw, T, NP), 2) for T in (0.7, 1.5, 3, 6, 12, 30)}, flush=True)
