"""E1 as a scene: radar, wall and target drawn to scale, with the real 2 GHz gprMax echoes laid on the
same distance axis, so the 26 cm shift is read off the object itself.
Prototype for the 'cut-paper object from real data' style (user, 10 Dec 2026)."""
import os, sys, json
import numpy as np
import h5py
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import figstyle as S
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper as P
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN = os.path.join(ROOT, "results", "figures", "inputs", "e1")
C = 299792458.0
ANT_Y, WALL0, WALL1, TGT_Y, R_TGT = 0.30, 0.80, 1.00, 3.00, 0.05     # geometry of sim/e1_wall.py
FRONT = TGT_Y - R_TGT - ANT_Y                                       # 2.65 m: target front face


def trace(case):
    with h5py.File(os.path.join(IN, f"e1_2GHz_{case}.h5")) as f:
        ez = f["rxs"]["rx1"]["Ez"][:]; dt = f.attrs["dt"]
    return np.arange(len(ez)) * dt, ez


def envelope(x):
    X = np.fft.fft(x); h = np.zeros(len(x)); h[0] = 1; h[1:(len(x) + 1) // 2] = 2
    if len(x) % 2 == 0: h[len(x) // 2] = 1
    return np.abs(np.fft.ifft(X * h))


t, w = trace("W"); _, wt = trace("WT"); _, tt = trace("T")
gate = t > 12e-9                                   # after the direct coupling and the wall echo
e0 = envelope(np.where(gate, tt, 0)); e1 = envelope(np.where(gate, wt - w, 0))
i0, i1 = np.argmax(e0), np.argmax(e1)
off = FRONT - t[i0] * C / 2                        # calibrate: no-wall echo peak sits on the target's front face
d = t * C / 2 + off
shift_cm = (d[i1] - d[i0]) * 100
summ = json.load(open(os.path.join(ROOT, "results", "e1", "summary.json")))
rows = summ["results"] if isinstance(summ, dict) and "results" in summ else summ
loss_db = 20 * np.log10(e0[i0] / e1[i1])

fig = plt.figure(figsize=(S.COL2, 3.3))
ax = fig.add_axes([0.03, 0.20, 0.95, 0.59])
ax.set_xlim(-0.25, 3.35); ax.set_ylim(-1.15, 1.55)  # 3.6 m by 2.7 units
for s_ in ("left", "right", "top"): ax.spines[s_].set_visible(False)
ax.set_yticks([]); ax.set_xticks(np.arange(0, 3.01, 0.5))
ax.set_xlabel("Distance from the radar (m)")
bb = ax.get_position(); W_IN, H_IN = fig.get_size_inches()
SX = bb.width * W_IN / 3.6; SY = bb.height * H_IN / 2.7               # inches per data unit, x and y

# --- scene (lower band): flat paper shapes, to scale along x
ax.add_patch(Polygon([[-0.02, -0.75], [-0.02, -0.35], [0.10, -0.25], [0.10, -0.85]], closed=True, fc=S.INK, ec="none"))
ax.text(0.04, -0.93, "radar", ha="center", va="top")
w0, w1 = WALL0 - ANT_Y, WALL1 - ANT_Y
P.slab(ax, w0, w1, -1.0, -0.1, "concrete", slope=SX / SY, step=0.03 / SX * 1.4142)
ax.text((w0 + w1) / 2, -0.04, "20 cm concrete", ha="center", va="bottom")
P.lab(ax, "wave is 2.3 times slower\ninside the wall", (w1, -0.88), (w1 + 0.12, -0.88), va="center")
yc = -0.55
ms = 2 * R_TGT * SX * 72                                             # marker size in points = 10 cm to scale
ax.plot([0.10, w0], [yc, yc], color=S.INK, lw=0.6, zorder=0)          # the wave's path, outside the wall
ax.plot([w1, FRONT], [yc, yc], color=S.INK, lw=0.6, zorder=0)
ax.plot([FRONT + R_TGT], [yc], "o", ms=ms, mfc=S.INK, mec="none")
ax.plot([FRONT + R_TGT + shift_cm / 100], [yc], "o", ms=ms, mfc="none", mec=S.ACCENT, mew=1.2)
ax.text(FRONT + R_TGT - 0.04, yc - 0.2, "metal target", ha="right", va="top")
ax.text(FRONT + R_TGT + shift_cm / 100 - 0.06, yc - 0.2, "where the radar\nputs it", ha="left", va="top")

# --- echoes (upper band): the real 2 GHz traces on the same distance axis
base, amp = 0.35, 0.95
for env, sig, col, z, ls in ((e0, np.where(gate, tt, 0), S.BASE, 2, (0, (3, 1.5))),
                             (e1, np.where(gate, wt - w, 0), S.ACCENT, 3, "-")):
    m = (d > 2.2) & (d < 3.3)
    ax.plot(d[m], base + amp * sig[m] / env.max(), color=col, lw=1.0, ls=ls, zorder=z)
k0, k1 = d[i0], d[i1]
ax.text(2.18, base + 0.55, "echo with\nno wall", ha="right", va="center")
ax.plot([2.215, k0 - 0.04], [base + 0.55, base + 0.55], color=S.INK, lw=0.6)
ax.text(3.32, base + 0.55, "echo through\nthe wall", ha="right", va="center")
for k, col in ((k0, S.BASE), (k1, S.ACCENT)):
    ax.plot([k, k], [yc + 0.12, base + 1.05], color=col, lw=0.6, ls=(0, (2, 2)), zorder=1)
ax.annotate("", xy=(k1, base + 1.05), xytext=(k0, base + 1.05),
            arrowprops=dict(arrowstyle="<->", color=S.INK, lw=0.8, shrinkA=0, shrinkB=0, mutation_scale=7))
ax.text((k0 + k1) / 2, base + 1.09, f"{shift_cm:.0f} cm", ha="center", va="bottom", fontsize=9)

P.title(fig, "A 20 cm concrete wall makes the target look 26 cm farther",
        "Same shift at 1, 2, 3, 4 and 5 GHz: 26.2, 26.3, 26.1, 26.2, 26.1 cm. Formula $d(\\sqrt{\\varepsilon_r}-1)$ = 25.8 cm.", dy=0.075)
P.foot(fig, f"gprMax 2D simulation, 2 GHz pulse. Echoes scaled to equal height (the one through the wall is {loss_db:.1f} dB "
       f"weaker).\nNo-wall echo peak placed on the target's front face.")
print("shift", round(shift_cm, 2), "cm; loss", round(loss_db, 2), "dB")
assert abs(shift_cm - 26.3) < 1.0, shift_cm         # must match results/e1/summary.json at 2 GHz
S.save(fig, "e1_scene")
