"""Bat: what brings back a sitting person behind one inner wall. dB still missing (fit of Owl's runs) and what a 25 mW radio at 2400 to 2483.5 MHz adds once its own shake on still echoes is counted. Calculated; nothing measured.
Usage: PYTHONPATH=sim:sim/lab python sim/lab/bat_second.py <dir with G501.json G502.json>"""
import os, sys
os.environ.update(HARD="1", VILLA="G502"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, people_owl_budget as O, things_physics as T
B, FL = O.load(); S, h, w = O.curve(B)
def nwall(b):
    q = min(O.places(b["v"]), key=lambda q: np.hypot(q[0][0]-b["pos"][0], q[0][1]-b["pos"][1])); return sum(O.walls_between(b["v"], b["fl"], b["pos"], q[0]))
I = [b for b in B if b["post"] == "sitting" and nwall(b) == 1]
E = np.array([(b["own"]*O.dist_gain(b["v"], b["fl"], b["pos"], b["post"], 1.0)).sum() for b in I])
r = [min(np.hypot(q[0][0]-b["pos"][0], q[0][1]-b["pos"][1]) for q in O.places(b["v"])) for b in I]
print(f"sitting behind one inner wall: {len(I)} bodies, nearest place {np.median(r):.1f} m away (middle)")
for rx, g0 in (("8 receivers", 10**0.9), ("1 receiver", 1.0)):
    out = []
    for goal in (.5, .9):
        x = next(d for d in np.arange(-10, 60, .1) if np.mean([O.P(e*g0*10**(d/10), w) for e in E]) >= goal); out.append(f"{x:.1f} dB for {goal:.0%}")
    print(f"  1 m, {rx}: still needs", ", ".join(out))
F = T.F; nb = (F >= 2.4e9) & (F <= 2.4835e9)
if not nb.any(): nb = np.argsort(np.abs(F - 2.44e9))[:12]
for n, t in (("inner", T.T_IN), ("outer", T.T_OUT)):
    a, c = 10*np.log10(np.mean(np.abs(t[nb])**4)), 10*np.log10(np.mean(np.abs(t)**4)); print(f"  {n} wall there and back: {a:.1f} dB at 2.4 to 2.48 GHz, {c:.1f} dB over 1.6 to 4.8 GHz, difference {a-c:+.1f}")
# shake: today's noise per breathing bin (1 uW, 120 s, one receiver) against what shake leaves of a still echo in the same 1.8 m depth cell
kT_F = 1.38e-23*290*10**0.6; N = 10*np.log10(kT_F/(1e-6*10**0.6*120)); lam = 3e8/2.44e9; bins = 10*np.log10((0.5-0.05)*120)
print(f"noise today {N:.0f} dB (channel gain); breathing band holds {bins:.0f} dB worth of bins")
for still in (-84, -90):
    for mm in (0.01, 0.1, 1.0):
        res = still + 20*np.log10(4*np.pi*mm*1e-3/lam) - bins
        row = []
        for rem in (0, 20, 40):
            for P in (38, 44):
                pass
            g = [-10*np.log10(10**(-P/10) + 10**((res-rem-N)/10)) for P in (38, 44)]
            row.append(f"remove {rem} dB: {g[0]:+.0f} to {g[1]:+.0f}")
        print(f"  still echo {still} dB, shake {mm} mm rms: gain over today  " + "; ".join(row))
print("extra two-way loss at 2.44 GHz against the 1.6 to 4.8 GHz power mean, drawn blocks of G501 to G508 (outer + one inner):")
tot = []
for v in (f"G50{i}" for i in range(1, 9)):
    ex = {}
    for kind in ("in", "out"):
        t = T.block(kind, v, 2.02 if kind == "out" else 0.0)[1]; ex[kind] = 2*(10*np.log10(np.mean(np.abs(t)**2)) - 20*np.log10(np.mean(np.abs(t[nb]))))
    tot.append(ex["in"] + ex["out"]); print(f"  {v}: inner {ex['in']:.0f}, outer {ex['out']:.0f}, sum {tot[-1]:.0f} dB")
W = float(np.median(tot)); print(f"  middle {W:.0f}, range {min(tot):.0f} to {max(tot):.0f} dB")
for still in (-84, -90):
    for mm in (0.1, 0.01):
        floor = still + 20*np.log10(4*np.pi*mm*1e-3/lam) - bins - N
        for goal, short in (("half", 13.6), ("9 in 10", 22.2)):
            print(f"  still {still} dB, shake {mm} mm: {goal} of them needs {floor + short + W:.0f} dB of the shake removed")
