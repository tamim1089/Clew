"""Practice only: G502, G503, G504. Picks family, D, gap. Choice rule written here before the first run: highest mean rise in shown over the three, among settings whose joined wrong
is at most max(0.30, the house's own wrong without added marks) on every house and whose added marks score at least twice their moved-wall score in sum."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, otter_hidden_lib as L
H = ("G502", "G503", "G504"); rows = []
for fam in ("house", "front"):
    for D in (4, 8, 12, 16, 20, 24):
        for gap in (.5, .8, 1.2):
            r = {h: L.scores(h, fam, D, gap) for h in H}; gain = np.mean([r[h]["join"][0] - r[h]["base"][0] for h in H])
            ok = all(r[h]["join"][1] <= max(.30, r[h]["base"][1]) + 1e-9 for h in H) and sum(r[h]["addshown"] for h in H) >= 2 * sum(r[h]["moved"] for h in H) and gain > 0
            rows.append((ok, gain, fam, D, gap, r))
good = sorted([q for q in rows if q[0]], key=lambda q: -q[1])
print(f"{len(good)} of {len(rows)} settings pass the conditions")
for q in (good[:3] or sorted(rows, key=lambda q: -q[1])[:3]):
    print(f"-- {q[2]} D {q[3]} gap {q[4]}: mean rise {q[1]:.3f}, passes {q[0]}"); [print("  " + L.line(h, q[5][h])) for h in H]
