"""Claude: does the edge of the made-up ground sheet, wrapped round the 18.74 m range limit (8 MHz tone step), show as a false wall in the 20 m villa scans? Reads stored scans only, traces nothing. SIMULATED.
Each row of stops alone: mean echo power over the stops against the face's own echo, by depth behind the face. The two rows stand 0.5 m apart in height, so the sheet edge must move between them by the predicted amount; a wall inside must not."""
import numpy as np, glob, re
C0 = 299792458.; G = 25.
for f in sorted(glob.glob("results/neon/raw_hollow_G90[123]_*_far20_pole_back10_over.npz")):
    d = np.load(f); H, t, r, F = d["H_hollow"], d["tx"], d["rx"], d["freqs"]; wrap = C0 / 2 / (F[1] - F[0]); R = -float(t[0, 1])
    print("\n" + re.search(r"G90\d_\w+?_far", f).group(0)[:-4], f"man {R:.2f} m from the face, sheet edge {G - R:.2f} m behind him, wrap {wrap:.2f} m")
    N = 16384; w = np.hanning(len(F)); rg = np.arange(N) / N * wrap
    for z in np.unique(t[:, 2]):
        k = (t[:, 2] == z) & (np.abs(H).sum(1) > 0); p = (np.abs(np.fft.ifft(H[k] * w, N, axis=1)) ** 2).mean(0)
        at = lambda D: p[int(round(((R + D) % wrap) / wrap * N)) % N]
        D = np.arange(-1., 4.0, .02); L = 10 * np.log10(np.array([at(x) for x in D])); L -= L[(D > -.4) & (D < .4)].max()
        pk = [(round(float(D[i]), 2), round(float(L[i]))) for i in range(1, len(D) - 1) if L[i] > L[i - 1] and L[i] >= L[i + 1] and L[i] > -55 and (abs(D[i]) > .3)]
        say = np.hypot(G - R, z) + wrap - R
        print(f"  row {z:.2f} m: sheet edge would show at {say:.2f} m | peaks (depth m, dB to face): {pk[:14]}")
