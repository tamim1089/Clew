"""Runs fox_drone.py (frozen 578875fd...) on any one side. The rule is untouched: for front and back the house is turned so that the
side looked at becomes "west" (along and depth swapped; for back and east the depth is counted from that wall).
  fox_drone_side.py <villa> <tag> <west | east | front | back>"""
import sys
sys.path[:0] = ["sim", "sim/lab"]
import things_score as T
villa, tag, side = sys.argv[1:4]
H = T.house_from_villa(villa); W, D = H["W"], H["D"]
if side != "west":
    deep = W if side in ("west", "east") else D
    swap = side in ("front", "back"); flip = side in ("east", "back")
    def box(b):
        x0, x1, y0, y1 = (b[2], b[3], b[0], b[1]) if swap else b[:4]
        if flip: x0, x1 = deep - x1, deep - x0
        return [x0, x1, y0, y1] + list(b[4:])
    H["pieces"] = [dict(p, box=box(p["box"])) for p in H["pieces"]]
    H["walls"] = [dict(w, axis="y" if (w["axis"] == ("x" if swap else "y")) else "x", at=deep - w["at"] if flip and w["axis"] == ("x" if swap else "y") else w["at"]) for w in H["walls"]]
    if swap: H["W"], H["D"] = D, W
T.house_from_villa = lambda v: H
src = open("sim/lab/fox_drone_w.py").read()
old = 'B = {s: side_boxes(s) for s in ("west", "east")}'
assert src.count(old) == 1
src = src.replace(old, 'raw_side = SIDE_FILE\nimport numpy as _n\n_load = T.load\nT.load = lambda path, seed: _load(path.replace("_west_", f"_{raw_side}_"), seed)\nB = {"west": side_boxes("west")}')
sys.argv = ["fox_drone.py", villa, tag]
exec(compile(src, "sim/lab/fox_drone.py", "exec"), {"__name__": "__main__", "__file__": "sim/lab/fox_drone.py", "SIDE_FILE": side})
