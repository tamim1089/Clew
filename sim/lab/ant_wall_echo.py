"""Raw range profile (no picture) behind the face, 0.30 to 1.50 m in 0.05 m steps: pairs under 0.15 m apart, zero = straight-on face echo, dB under the HOLLOW file's face, middle of all pairs.
hollow and even are the same rays (G502 west pole). In the even file the wall's reflection is one number for all tones (hollow.py, mode solid), so that wall cannot echo inside itself. Also: the block alone, calculated. Simulated."""
import io, contextlib, sys, numpy as np; sys.path[:0] = ["sim/lab", "sim"]
import ant_even_score as S
D = np.round(np.arange(.30, 1.501, .05), 2)
def prof(path, ref=None):
    A, d = S.load(path); z = np.load(path); tx, rx = z["tx"].astype(float), z["rx"].astype(float); c = np.abs(rx[:, 0] - tx[:, 0]) < .15
    face = A[:, np.abs(d) < .1].max(1) if ref is None else ref; k = face > .5 * np.median(face); V = np.array([np.interp(D, d, a) for a in A])
    return 20 * np.log10(np.median(V[k] / face[k, None], 0)), face, V, k, tx[c][:, 2], rx[c][:, 2]
base = "results/neon/raw_hollow_G502_west_far20_pole"
h, face, Vh, k, tz, rz = prof(base + ".npz"); e, _, Ve, _, _, _ = prof(base + "_even.npz", face); g3 = prof("results/neon/raw_hollow_G503_front_far20_pole.npz")[0]
with contextlib.redirect_stdout(io.StringIO()):
    src = open("sim/lab/ant_ridge.py").read().split("for side in")[0]; g = {}; exec(src, g)
r = np.abs(g["R"]); alone = 20 * np.log10(np.interp(D, np.arange(2000) * g["dd"], r[:2000]) / r.max())
print("depth m | hollow | even | block alone, calculated | G503 front hollow")
for i, x in enumerate(D): print(f"{x:4.2f} | {h[i]:5.0f} | {e[i]:5.0f} | {alone[i]:5.0f} | {g3[i]:5.0f}")
print("\neven file, by antenna heights (tx-rx), dB:")
for a, b in ((2.3, 2.3), (2.3, 2.8), (2.8, 2.3), (2.8, 2.8)):
    m = k & (np.abs(tz - a) < .05) & (np.abs(rz - b) < .05); print(f"{a}-{b}:", " ".join(f"{v:.0f}" for v in 20 * np.log10(np.median(Ve[m] / face[m, None], 0))))
