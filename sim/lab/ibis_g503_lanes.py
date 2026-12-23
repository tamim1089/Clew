"""G503 front, rule C: are the 5.07-5.16 m lines in the lanes where the hall wall at 4.99 m is, and not in the others? Simulated; truth only scores."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G503", SIDE="front")
import numpy as np, crane_far_v3 as V3
R, T = V3.R, V3.T
q = R.load("results/neon/raw_hollow_G503_front_far20_pole.npz"); u = q["u"]
L = {k for k, p in R.lines(q, "C") if 5.0 <= T.from_face(q, p) <= 5.25}
for w in q["W"]:
    d = T.from_face(q, w["at"])
    if 4.3 < d < 5.6: print(f"wall at {d:.2f} m, along {w['a']:.2f} to {w['b']:.2f}, doors {w['doors']}")
has = [any(abs(T.from_face(q, z) - 4.99) <= .2 for z in m) for m in R.places(q)]
n = len(u); a = sum(has); hit = sum(has[k] for k in L)
print(f"lanes {n}, along {u[0]:.2f} to {u[-1]:.2f}; with the wall {a}; lanes with a line {len(L)}; of those on the wall {hit}")
print(f"line rate where the wall is {hit / max(a, 1):.2f}, where it is not {(len(L) - hit) / max(n - a, 1):.2f}")
print("lane map (W wall, L line, B both):", "".join("B" if h and k in L else "W" if h else "L" if k in L else "." for k, h in enumerate(has)))
