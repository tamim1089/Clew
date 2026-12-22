"""Beaver: what a street-only mission can and cannot say. From the TRUE ground-floor walls of G501 to G505 (no radar):
the share of inner wall that faces the street, and how often floor between two facing walls in fact holds a side wall."""
import sys; sys.path[:0] = ["sim/lab"]
import numpy as np, beaver_join as J

tot_face = tot_side = 0.0; gap_all = gap_side = 0.0
for v in ("G501", "G502", "G503", "G504", "G505"):
    q = J.truth(v); W, D = q["W"], q["D"]
    face = [(w["at"], a, b) for w in q["inner"] if w["axis"] == "x" for a, b in J.solid_parts(w)]     # runs along the street
    side = [(w["at"], a, b) for w in q["inner"] if w["axis"] == "y" for a, b in J.solid_parts(w)]     # runs away from it
    f = sum(b - a for _, a, b in face); s = sum(b - a for _, a, b in side); tot_face += f; tot_side += s
    g = h = 0.0
    for u in np.arange(0.05, W, 0.1):                                   # one lane every 10 cm along the front
        cuts = sorted({0.0, D, *(at for at, a, b in face if a <= u <= b)})
        for y0, y1 in zip(cuts, cuts[1:]):
            if y1 - y0 < 1.0:
                continue
            g += y1 - y0
            if any(abs(x - u) <= 0.75 and min(b, y1) - max(a, y0) >= 0.5 for x, a, b in side):
                h += y1 - y0
    gap_all += g; gap_side += h
    print(f"{v}: inner wall {f + s:5.1f} m, {f / (f + s):.0%} faces the street | floor between facing walls with a side wall within 0.75 m: {h / g:.0%}")
print(f"all five: {tot_face / (tot_face + tot_side):.0%} of inner wall faces the street; {gap_side / gap_all:.0%} of the floor between facing walls has a side wall within 0.75 m")
