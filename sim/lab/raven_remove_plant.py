"""Does the own-file template eat a real wall? A made-up flat echo (face echo x level, depth d) is added to part of the places of a stored file; the removal is run; the share of the made-up echo that is left is read. Simulated file + made-up wall."""
import sys, numpy as np; sys.path[:0] = ["sim/lab"]
import raven_remove as M
src = sys.argv[1]; how = sys.argv[2] if len(sys.argv) > 2 else "own"; z, X, G, A, L, f, keys = M.read(src); tx, rx = z["tx"].astype(float), z["rx"].astype(float)
i = int(np.argmax(np.ptp(tx[:, :2], 0))); x = (tx[:, i] + rx[:, i]) / 2; base = M.removed(src, how)["H_hollow"].astype(complex)
p = f"{M.D}/raw_hollow_plant_far20_{how}.npz"
print(f"{src} method {how}\nshare of the places covered | depth of made-up wall 0.45, 0.9, 1.15, 2.0, 4.0 m: echo left after removal, as dB against what was added (0 = untouched)")
for part in (.2, .4, .5, .6, .8, 1.0):
    row = []
    for d in (.45, .9, 1.15, 2.0, 4.0):
        m = x <= np.quantile(x, part); add = m[:, None] * A[:, None] * 10**(-35 / 20) * np.exp(-2j * np.pi * f * (L + 2 * d)[:, None] / M.C0)
        q = dict(z); q["H_hollow"] = (X + add).astype(np.complex64); np.savez(p, **q)
        left = M.removed(p, how)["H_hollow"].astype(complex) - base
        row.append(10 * np.log10(np.sum(np.abs(left[m])**2) / np.sum(np.abs(add[m])**2)))
    print(f"{part:4.1f} | " + " ".join(f"{v:6.1f}" for v in row), flush=True)
import os; os.remove(p)
