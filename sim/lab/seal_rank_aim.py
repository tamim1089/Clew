"""Seal: P8.9.14 on the aimed far west scan. Same count as part of seal_far20.py, other input. Calculated, unfocused."""
import numpy as np
z = np.load("/home/hex/Clew/results/neon/raw_hollow_G502_west_far20_pole_aim.npz", allow_pickle=True)
H, tx, rx = z["H_hollow"], z["tx"], z["rx"]
print("keys", list(z.keys())); print("H", H.shape, "rays", z["rays"])
key = np.round(np.c_[rx[:, 2], rx - tx], 2); u, g = np.unique(key, axis=0, return_inverse=True)
r1, r4, n = [], [], []
for k in range(len(u)):
    i = np.where(g.ravel() == k)[0]
    ax = int(np.argmax(np.ptp(rx[i], axis=0))); i = i[np.argsort(rx[i, ax])]
    if len(i) < 8: continue
    s = np.linalg.svd(H[i], compute_uv=False); e = np.cumsum(s**2) / np.sum(s**2)
    r1.append(np.searchsorted(e, .99) + 1); r4.append(np.searchsorted(e, .9999) + 1); n.append(len(i))
print(f"lines {len(r1)}, places a line {min(n)} to {max(n)}, tones {H.shape[1]}")
for name, r in (("99 %", r1), ("99.99 %", r4)): print(f"patterns for {name}: middle {np.median(r):.0f}, range {min(r)} to {max(r)}")
