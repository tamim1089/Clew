"""Raven: the garden from 20 m outside the garden wall. Calculated by hand formulas, nothing simulated.
1 echo strength of garden things against the outer wall face, 2 knife edge over the garden wall for pole and low antennas, 3 where copies and folds land."""
import numpy as np
L = lambda v: 10 * np.log10(v); lam = .0937; R = 21.0; G2 = 10 ** (-10 / 10)      # outer wall face sends back -10 dB (assumed)
def rel(s): return L(s / (np.pi * R ** 2 * G2))
P = lambda A: 4 * np.pi * A ** 2 / lam ** 2
print("echo against the house face at about 22 m (dB), object 21 m away, no garden wall in the line:")
for n, s in (("person standing 0.5 m2", .5), ("dog 0.1 m2", .1), ("parked car side, 1 to 100 m2, taken 10", 10.), ("tree trunk 0.2 m thick 1.5 m, wet wood", 2 * np.pi * .1 * 1.5 ** 2 / lam * .25),
             ("plastic water tank full, radius 0.6 m, 1.2 m", 2 * np.pi * .6 * 1.2 ** 2 / lam * .7), ("AC unit face 0.9 x 0.8 m, square on", P(.72))): print(f"  {n:46s} {rel(s):+.0f}")
print("  metal gate or shed face 2 x 2 m, square on: +10 (a mirror, like a wall with 10 dB more reflection); off square nearly nothing but edges")
def J(v): return 0. if v <= -.78 else 6.9 + 20 * np.log10(np.hypot(v - .1, 1) + v - .1)
H, g, R0 = 1.96, 2.49, 20.; D = R0 + g
print(f"knife edge over a {H} m garden wall {R0} m away, house face at {D} m, two way loss dB (0 = free); 'through' the wall assumed 25 dB:")
for ha in (1.2, 1.5, 2.3, 2.8, 4.5):
    out = []
    for ht in (.5, 1.0, 1.5, 2.5):
        x = D + 3.; y = ha + (ht - ha) * R0 / x; h = H - y; v = h * np.sqrt(2 * x / (lam * R0 * (x - R0))); j = 2 * J(v); out.append(f"target {ht} m: over {j:4.1f}, used {min(j, 25):4.1f}")
    print(f"  antenna {ha} m (target 3 m inside the face) | " + " | ".join(out))
print("fold: tones every 8 MHz repeat at %.2f m of range; with 4 MHz at %.2f m" % (299792458 / 2 / 8e6, 299792458 / 2 / 4e6))
for n, r in (("house face", D), ("far face", D + 15), ("far garden wall", D + 15 + 2.08)): print(f"  {n:16s} {r:5.2f} m is read as {r % 18.737:5.2f} (8 MHz), {r % 37.474:5.2f} (4 MHz)")
import os, sys; os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]; import villa as V
Dp = V.OUT["depth"]; W = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]
for side, g in V.GAPS.items():
    ax = "y" if side in ("west", "east") else "x"; far = {"west": False, "east": True, "front": False, "back": True}[side]; span = 15. if ax == "y" else Dp
    at = sorted(round(span - w["at"] if far else w["at"], 2) for w in W if w["axis"] == ax)
    print(f"false wall expected seen from {side}: depth {g:.2f} m (copy by the garden wall), weak second {2 * g:.2f} m; true walls at {at}; nearest true wall {min(abs(a - g) for a in at):.2f} m away")
