"""E2 as an object: (a) the gprMax room in plan, to scale: radar, 20 cm concrete wall, brick room, person.
(b) the chest echo over 32 s, taken at the echo time that changes most (behind the wall), and (c) its spectrum
with the breathing peak. Traces: results/figures/inputs/e2 (six gprMax runs, chest 0 to 5 mm)."""
import os, sys, json
import numpy as np
import h5py
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Polygon
from e2_breath import POS_MM, T_OBS, FS_SLOW, F_BREATH, TX, RX, BODY, X_DOM

D = os.path.join(P.INPUTS, "e2")
tr = []
for mm in POS_MM:
    with h5py.File(os.path.join(D, f"e2_{mm}mm.h5"), "r") as f:
        tr.append(f["rxs/rx1/Ez"][()]); dt = f.attrs["dt"]
tr = np.array(tr); t = np.arange(tr.shape[1]) * dt
ts = np.arange(0, T_OBS, 1 / FS_SLOW)
disp = 2.5 * (1 - np.cos(2 * np.pi * F_BREATH * ts))
k = np.clip(np.floor(disp).astype(int), 0, len(POS_MM) - 2); w = (disp - k)[:, None]
slow = tr[k] * (1 - w) + tr[k + 1] * w
gate = t > 12e-9
rng = np.random.default_rng(2)                        # same noise draws as e2_breath.analyse (0 dB, then -10 dB)
cr0 = slow - slow.mean(0, keepdims=True); sig_rms = np.sqrt((cr0 ** 2).mean(0)).max()
spec = {}
for snr in (None, 0.0, -10.0):
    s = slow if snr is None else slow + rng.normal(0, sig_rms * 10 ** (-snr / 20), slow.shape)
    cr = s - s.mean(0, keepdims=True); ib = np.argmax(np.where(gate, cr.var(0), 0))
    N = 1 << 14; X = np.abs(np.fft.rfft(cr[:, ib] * np.hanning(len(ts)), N))
    spec[snr] = (np.fft.rfftfreq(N, 1 / FS_SLOW), X, ib)
fr, X0, ib0 = spec[None]; _, X10, _ = spec[-10.0]
summ = json.load(open(os.path.join(P.ROOT, "results/e2/summary.json")))
f0 = summ["by_noise"]["noise_free"]["rate_hz"]; f10 = summ["by_noise"]["snr_-10dB"]["rate_hz"]
assert abs(fr[np.argmax(np.where(fr > 0.05, X0, 0))] - f0) < 0.002          # same peak as results/e2

fig = plt.figure(figsize=(S.COL2, 3.6))
a = fig.add_axes([0.06, 0.10, 0.30, 0.80])
a.set_xlim(-0.05, 3.05); a.set_ylim(-0.05, 4.0); a.set_aspect("equal"); a.set_anchor("W")
st = P.step_for(a, 0.03)
P.slab(a, 0, X_DOM, 0.80, 1.00, "concrete", step=st, seed=1)
for x0, y0, x1, y1 in ((0.40, 1.00, 0.52, 3.72), (2.48, 1.00, 2.60, 3.72), (0.52, 3.60, 2.48, 3.72)):
    P.slab(a, x0, x1, y0, y1, "brick", step=st, seed=2)
a.add_patch(plt.Rectangle((BODY[0], BODY[2]), BODY[1] - BODY[0], BODY[3] - BODY[2], fc=S.INK, ec="none", zorder=6))
cx = 0.5 * (TX[0] + RX[0])
a.add_patch(Polygon([[cx - 0.12, 0.18], [cx + 0.12, 0.18], [cx + 0.07, 0.36], [cx - 0.07, 0.36]], fc=S.INK, ec="none", zorder=6))
a.plot([cx, cx], [0.40, BODY[2] - 0.04], c=S.INK, lw=0.6, ls=(0, (2, 2)), zorder=2)
a.text(cx + 0.26, 0.27, "radar, 2 GHz", va="center")
a.text(0.03, 0.62, "20 cm concrete", ha="left", va="center")
P.lab(a, "person", (BODY[0], 0.5 * (BODY[2] + BODY[3])), (0.66, 2.0), ha="left", va="center")
a.set_xticks([0, 1, 2, 3]); a.set_yticks([0, 1, 2, 3])
P.ruler(a, x=True, y=True, xlabel="x (m)", ylabel="y (m)")
a.text(0.0, 1.01, "(a) The room to scale; person 36 × 22 cm", transform=a.transAxes, va="bottom")

b = fig.add_axes([0.48, 0.60, 0.50, 0.28])
uv = cr0[:, ib0]
b.plot(ts, uv, c=S.ACCENT, lw=1.0)
b.set_xlim(0, T_OBS); b.set_xticks([0, 8, 16, 24, 32])
P.ruler(b, x=True, y=True, xlabel="Time (s)", ylabel="Echo change\n(V/m)")
b.text(0.0, 1.04, f"(b) Chest echo at {t[ib0] * 1e9:.1f} ns, chest moving 0 to 5 mm", transform=b.transAxes, va="bottom")

c = fig.add_axes([0.48, 0.10, 0.50, 0.28])
m = fr <= 1.0
c.plot(fr[m], X10[m] / X10[m].max(), c=S.SOFT, lw=1.0)
c.plot(fr[m], X0[m] / X0[m].max(), c=S.ACCENT, lw=1.2)
c.plot([F_BREATH, F_BREATH], [0, 1.08], c=S.BASE, ls=(0, (3, 2)), lw=0.8)
c.text(F_BREATH + 0.03, 0.95, f"peak {f0:.3f} Hz (true 0.25 Hz)", va="center")
c.set_xlim(0, 1.0); c.set_ylim(0, 1.1); c.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); c.set_yticks([0.5, 1])
P.ruler(c, x=True, y=True, xlabel="Frequency (Hz)", ylabel="Amplitude\n(peak = 1)")
c.text(0.0, 1.04, f"(c) Spectrum of the chest echo; with noise the peak is {f10:.3f} Hz", transform=c.transAxes, va="bottom")
P.title(fig, f"Breathing behind 20 cm concrete reads {f0:.2f} Hz, also in noise",
        "Red: noise-free. Blue: noise 10 dB stronger than the echo change. Black dashed: true rate.")
P.foot(fig, "Simulated. Six gprMax runs (chest 0, 1, ..., 5 mm) interpolated to 20 frames per second over 32 s; static echo removed.")
p = S.save(fig, "e2_breathing")
with open(os.path.join(S.OUT, "captions_e2.md"), "w") as fh:
    fh.write(f"- e2_breathing.png: The gprMax room to scale (radar, 20 cm concrete, brick room, 36 x 22 cm person), the chest echo "
             f"at {t[ib0] * 1e9:.1f} ns over 32 s, and its spectrum. The breathing peak sits at {f0:.4f} Hz (true 0.25 Hz); with noise "
             f"10 dB above the echo change it is {f10:.4f} Hz. Simulated (gprMax 2D, 2 GHz).\n")
print(p, round(np.abs(uv).max(), 4))
