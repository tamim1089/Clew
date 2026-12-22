"""Bat: 433 MHz as a helper that learns a breathing rhythm for the fine radio. Calculated from Owl's saved echoes and simple range laws; nothing measured.
Assumed at 433 MHz: 6 dB per block wall there and back (bat_bands.py: two walls 12), antenna 10 dB weaker to the back and side each way, same body echo for everyone.
Usage: python sim/lab/bat_rhythm.py <dir with G501.json G502.json>"""
import sys; sys.path.insert(0, "sim/lab")
import numpy as np, people_owl_budget as O
from scipy.stats import chi2, ncx2
from scipy.optimize import brentq
t = chi2.isf(.01/720, 8); e50 = brentq(lambda e: ncx2.sf(t, 8, 2*e) - .5, .1, 200)/.81
print(f"known rhythm, 4 best places: half found at summed echo {e50:.0f} against 82 today: saves {10*np.log10(82/e50):.1f} dB (before the best-4 loss)")
B, FL = O.load(); S, h, w = O.curve(B)
def nwall(b):
    q = min(O.places(b["v"]), key=lambda q: np.hypot(q[0][0]-b["pos"][0], q[0][1]-b["pos"][1])); return sum(O.walls_between(b["v"], b["fl"], b["pos"], q[0]))
print("1 m + 8 receivers: share found, today's detector -> rhythm known (bodies)")
for p in ("sitting", "lying"):
    for n in (None, 0, 1):
        I = [b for b in B if b["post"] == p and (n is None or nwall(b) == n)]
        E = [b["own"]*O.dist_gain(b["v"], b["fl"], b["pos"], b["post"], 1.0)*10**0.9 for b in I]
        a = np.mean([O.P(e.sum(), w) for e in E]); c = np.mean([ncx2.sf(t, 8, 2*np.sort(e)[-4:].sum()*.81) for e in E])
        print(f"  {p}, {'all' if n is None else str(n)+' inner walls'}: {a:.2f} -> {c:.2f} ({len(I)})")
lv = lambda R, walls, pat=0: -40*np.log10(R) - 6*walls - pat
inside = {3: lv(4, 1), 6: lv(7, 2), 10: lv(11, 3)}
print("level against our breathers, dB louder for the one inside (depth 3, 6, 10 m)")
for name, val in [(f"neighbour {r} m, side or behind, 2 walls", lv(r, 2, 20)) for r in (10, 15, 20)] + [(f"neighbour {r} m, antenna rejects nothing", lv(r, 2)) for r in (10, 15, 20)] + [(f"officer {r} m behind the unit", lv(r, 0, 20)) for r in (.7, 10, 20)]:
    print(f"  {name}: " + ", ".join(f"{inside[d]-val:+.0f}" for d in (3, 6, 10)))
# officer sway noise against the target's breathing line
beta = 4*np.pi*.0015/.691; line = 20*np.log10(beta/2); sway = 20*np.log10(4*np.pi*.002/.691) - 10*np.log10(54)
print("breathing line over officer sway noise per bin (2 mm rms sway), dB, officer at 0.7, 10, 20 m:", "; ".join(f"depth {d}: " + ", ".join(f"{line - sway + inside[d] - lv(r, 0, 20):+.0f}" for r in (.7, 10, 20)) for d in (3, 6, 10)))
print("two units on opposite sides, house 12 m deep, dB louder at the front unit:", ", ".join(f"inside {x} m: {40*np.log10((13-x)/(1+x)) + 0:+.0f}" for x in (1, 3, 6, 9, 11)), "| neighbour 10 m behind the back unit:", f"{-40*np.log10(24/10):+.0f}", "| neighbour level with the middle: +0")
rng = np.random.default_rng(1); f = rng.uniform(.2, .33, (200000, 2)); q = np.mean(np.abs(f[:, 0]-f[:, 1]) < 1/120)
print(f"two breathers closer than one 120 s frequency step: {q:.2f} of pairs; a target among 4 breathers: {1-(1-q)**3:.2f}")
