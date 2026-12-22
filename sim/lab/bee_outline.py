"""Bee: the outline of a house as steps, for wall rules that need the true outer face in front of each antenna (R01, R02 are not rectangles).
face(walls, W, D, side, u) -> metres from the side's own box plane (the plane 'dist' is measured to) to the first outer wall met, at each
place u along the walk (house x for front and back, house y for west and east). NaN where the walk is past the end of the house.
Use: a lane's own outer-wall reference is the echo at depth face-0.15 .. face+0.25 instead of -0.15 .. 0.25; on a rectangle face is 0.
The outline is read from the true plan (an officer could take it from a look round or an aerial picture: assumed, say so with any score).
Run: python sim/lab/bee_outline.py  -> prints the steps and writes docs/debate/agents/bee/outline.json"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
SIDES = ("west", "east", "front", "back")


def face(walls, W, D, side, u):
    axis = "y" if side in ("west", "east") else "x"
    O = [w for w in walls if w["axis"] == axis and (w.get("outer") or w["name"] in ("facade", "back", "west", "east"))]
    out = []
    for q in np.atleast_1d(u):
        d = [dict(west=w["at"], east=W - w["at"], front=w["at"], back=D - w["at"])[side] for w in O if w["a"] - 1e-6 <= q <= w["b"] + 1e-6]
        out.append(min(d) if d else np.nan)
    return np.array(out)


def steps(walls, W, D, side):
    L = D if side in ("west", "east") else W
    axis = "y" if side in ("west", "east") else "x"
    cuts = sorted({0.0, round(L, 3), *[round(v, 3) for w in walls if w["axis"] == axis and w.get("outer") for v in (w["a"], w["b"])]})
    out = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        d = round(float(face(walls, W, D, side, (a + b) / 2)[0]), 2)
        if out and out[-1][2] == d: out[-1][1] = b
        else: out.append([a, b, d])
    return out


if __name__ == "__main__":
    import bee_real
    res = {}
    for n, k in (("R01", 1), ("R02", 2)):
        v = bee_real.make(k); W, D = v["OUT"]["width"], v["OUT"]["depth"]
        res[n] = dict(width=W, depth=D, steps={s: steps(v["WALLS"], W, D, s) for s in SIDES})
        for s in SIDES:
            L = D if s in ("west", "east") else W; u = np.arange(.05, L, .1); d = face(v["WALLS"], W, D, s, u)
            assert np.isfinite(d).all() and (d >= 0).all()
            print(n, s, "u from, to, face depth (m):", res[n]["steps"][s], f"| {100 * np.mean(d > .25):.0f} % of the walk has its face set back")
    json.dump(res, open(os.path.join(ROOT, "docs/debate/agents/bee/outline.json"), "w"))
