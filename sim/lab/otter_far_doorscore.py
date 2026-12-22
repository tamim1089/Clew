"""Second score for Crane's rule C lines (sim/lab/crane_far_c.py): a line in any doorway of a real wall counts as right, open or shut ("wall here, door under it not known").
From the pole the beam passes over the door to the wall above it (Mole). Reported beside the strict score, never in its place. Simulated. Truth only scores.
  python sim/lab/otter_far_doorscore.py <far20 pole file> [more]
Same lines, same 0.30 m. Right = a wall of either floor within 0.30 m in that lane, doorway lanes included; or a shut door item of the house file, as before.
Walls shown is Crane's number, unchanged. Control: walls and doors both moved 1.0 and 2.5 m."""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_far_c.py", "rb").read()).hexdigest()[:16] == "09fa4ab3cf182ec5"
import numpy as np, crane_far_c as F


def doors(q):
    import villa as V
    W, D, out = 15.0, float(V.OUT["depth"]), []
    for f in V.FURNITURE:
        if f["cls"] != "door": continue
        x0, x1, y0, y1 = f["box"][:4]; d0, d1, u0, u1 = (x0, x1, y0, y1) if q["side"] in ("west", "east") else (y0, y1, x0, x1)
        if d1 - d0 > .1: continue                                        # seen edge on from this side
        d = (d0 + d1) / 2
        if q["side"] in ("east", "back"): d = (W if q["side"] == "east" else D) - d
        out.append((u0, u1, d))
    return out


for path in sys.argv[1:]:
    q = F.load(path); assert q["kind"] == "pole"
    M = F.lines(q, "C"); D = doors(q); shown, strict, total, drawn = F.score(q, M)
    res = []
    for shift in (0.0, 1.0, 2.5):
        P = F.places(q, shift)
        wall = [any(abs(z - p) <= .3 for z in P[k]) for k, p in M]                  # strict, doorway lanes left out
        lintel = [any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] + shift - p) <= .3 for w in q["W"]) for k, p in M]
        door = [not w and (ln or any(u0 < q["u"][k] < u1 and abs(d + shift - p) <= .3 for u0, u1, d in D)) for w, ln, (k, p) in zip(wall, lintel, M)]
        res.append((float(np.mean([not (w or r) for w, r in zip(wall, door)])) if M else 0.0, sum(door) * .1))
    print(f"{q['h']} {q['side']} pole C: walls shown {shown:.2f} of {total:.1f} m | wrong {strict:.2f} strict, {res[0][0]:.2f} with doorways right ({res[0][1]:.1f} m of {drawn:.1f} m drawn are in doorways) "
          f"| truth moved 1.0 m: wrong {res[1][0]:.2f} (doorways {res[1][1]:.1f} m), 2.5 m: {res[2][0]:.2f} (doorways {res[2][1]:.1f} m)", flush=True)
