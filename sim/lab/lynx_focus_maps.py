"""Maps for lynx_wall_slide.py focused over 0.45, 4 and 8 m of walk (Crane's K.Scan.level), antenna place exact. dB against the face echo of the lane, both pole heights added in power. Simulated.
  python sim/lab/lynx_focus_maps.py <scan>     then SLIDE_D=<dir>_L<L> python sim/lab/lynx_wall_slide.py score"""
import sys, re, shutil; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
f = sys.argv[1]; h, side = re.search(r"raw_hollow_(\w+?)_(front|back)_", f).groups()
import crane_controls as C; C.plan(h)
import crane_focus as K
K.LS = (.45, 4., 8.); s = K.Scan(f)
D = "/tmp/claude-1000/s/314614984985/scratchpad/lynx_slide"; old = np.load(f"{D}/{h}_{side}.npz"); u, v, flip = old["u"], old["v"], bool(old["flip"])
d = s.deep - v if flip else v; face = np.arange(-.15, .25, .03)
P = np.zeros((len(u), len(v), 3)); F = np.zeros((len(u), 3))
for z in s.rows:
    for i, x in enumerate(u): P[i] += s.level(z, x, d, Ls=K.LS) ** 2; F[i] += s.level(z, x, face, Ls=K.LS).max(0) ** 2
for j, L in enumerate(K.LS):
    out = f"{D}_L{int(L)}"; import os; os.makedirs(out, exist_ok=True)
    np.savez(f"{out}/{h}_{side}.npz", u=u, v=v, flip=flip, A=10 * np.log10(P[:, :, j] / (F[:, j][:, None] + 1e-30) + 1e-30)); shutil.copy(f"{D}/{h}_{side}.json", out)
print(h, side, s.rows)
