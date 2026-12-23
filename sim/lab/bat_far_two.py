"""Bat: my far rows, assuming two units on the street front (my assumption; the units may go round), both toward one end, 16 m apart, halfway point past the corner (Lynx's stance), 22.1 m from the house face. Straight lines in plan, ground floor, open doors. Calculated. Usage: python bat_far_two.py"""
import os, numpy as np
here = os.path.dirname(os.path.abspath(__file__)); S = open(f"{here}/bat_far_rows.py").read(); exec(S[:S.index("for v in [f\"G{i}\"")].replace("here = os.path.dirname(os.path.abspath(__file__)); ", ""))
for end, U in (("west end", [(-9., -F0), (7., -F0)]), ("east end", [(8., -F0), (24., -F0)])):
    for v in [f"G{i}" for i in range(501, 506)]:
        inner, L, D = walls_of(v); N = np.array([[sum(crosses(np.array([x, y]), np.array(a), w) for w in inner) for a in U] for x in np.arange(.5, L - .4, .5) for y in np.arange(.5, D - .4, .5)]); m = N.min(1)
        print(f"{v} {end}: ground spots with a wall-free line to both {100 * np.mean((N == 0).all(1)):.0f} %, to at least one {100 * np.mean(m == 0):.0f} %; nearest line crosses 1 wall {100 * np.mean(m == 1):.0f} %, 2 {100 * np.mean(m == 2):.0f} %, 3+ {100 * np.mean(m >= 3):.0f} %")
def blocked(box, P, A):
    x0, x1, y0, y1 = box; s = np.linspace(0, 1, 3000)[:, None]; X = P + s * (np.array(A) - P); return ((X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1)).any()
for name, w, d in (("fridge 0.7 x 0.7", .7, .7), ("metal shield 1.2 x 0.05", 1.2, .05), ("car 4.5 x 1.8", 4.5, 1.8)):
    for face, u in (("towards the street", (0, -1)), ("to one side", (1, 0))):
        r = np.random.default_rng(1); n = []
        for _ in range(600):
            P = np.array([r.uniform(1.5, 13.5), r.uniform(1.5, 10.5)]); cen = P + np.array(u) * (.3 + d / 2); hw, hd = (d / 2, w / 2) if u[0] else (w / 2, d / 2)
            n.append(sum(not blocked((cen[0] - hw, cen[0] + hw, cen[1] - hd, cen[1] + hd), P, a) for a in [(-9., -F0), (7., -F0)]))
        n = np.array(n); print(f"{name} m, 0.3 m from the person, {face}: both units clear {100 * np.mean(n == 2):.0f} %, one {100 * np.mean(n == 1):.0f} %, none {100 * np.mean(n == 0):.0f} %")
for bw in (80e6, 320e6, 3.2e9): print(f"depth cell at {bw / 1e6:.0f} MHz: {299792458 / (2 * bw):.2f} m")
for R in (6., 27.): print(f"person -11 dBsm under an endless inner wall (reflects 0.4) at {R:.0f} m: {10 * np.log10(np.pi * R ** 2 * .16) + 11:.0f} dB")
for A, what in ((.5, "rows 2.3 and 2.8 m"), (3.7, "a pole moved 2.3 to 6 m")): print(f"height cell at 27 m, 3.2 GHz, {what}: {.094 * 27 / (2 * A):.2f} m")
print(f"small thing against an endless wall, 3 m inside, 1 m -> 22 m standoff: loses {20 * np.log10(25.1 / 4):.0f} dB more than the wall; an edge (line) {10 * np.log10(25.1 / 4):.0f} dB")
