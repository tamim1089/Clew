"""Beaver: compact spots in a far pole map (Crane's loader, unchanged) against the furniture, with chance. SIMULATED.
Rule and prediction: docs/debate/agents/things/furniture_far_pred.md (written before the first run).

  python sim/lab/beaver_far_spots.py results/neon/raw_hollow_G502_front_far20_pole.npz [more files of one villa]"""
import os, re, sys, json, subprocess
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from math import comb
from scipy.ndimage import maximum_filter
import crane_far_score as F

PIECE = {"bed", "sofa", "table", "chair", "wardrobe", "cabinet", "kitchen", "metal"}
SCR = "/tmp/claude-1000/s/314614984985/scratchpad/join"


def house(villa):
    """furniture and walls, read in a process of its own (the house import is cached)"""
    subprocess.run([sys.executable, f"{SCR}/furn.py", villa], check=True, capture_output=True)
    return json.load(open(f"{SCR}/{villa}_furn.json"))


def near(x, y, boxes, r=0.3):
    return [f["name"] for f in boxes if np.hypot(max(f["box"][0] - x, 0, x - f["box"][1]), max(f["box"][2] - y, 0, y - f["box"][3])) <= r]


def main(files):
    for path in files:
        villa, side = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20", path).groups()
        u, v, deep, flip, A0, _, _, _ = F.one(path, villa, side)
        H = house(villa); D = H["D"]
        boxes = [f for f in H["furniture"] if f["cls"] in PIECE]
        boxes += [dict(name="stairs", box=[*H["stairs"]["x"], H["stairs"]["y0"], H["stairs"]["y0"] + H["stairs"]["n"] * H["stairs"]["run"]])]
        xy = lambda uu, vv: (uu, vv) if side in ("front", "back") else (vv, uu)     # v is measured from the front or west face
        M = np.where(np.isfinite(A0), A0, -999.)
        du, dv = u[1] - u[0], v[1] - v[0]
        top = (M == maximum_filter(M, size=(int(round(0.5 / du)) | 1, int(round(0.5 / dv)) | 1))) & (M > -900)
        spots = []
        for i, j in sorted(zip(*np.nonzero(top)), key=lambda q: -M[q]):
            k = int(round(0.8 / du)); band = M[:, max(j - 3, 0):j + 4].max(1)
            sides = [band[q] for q in (i - k, i + k) if 0 <= q < len(u)]
            if not sides or max(sides) > M[i, j] - 6:
                continue
            x, y = xy(float(u[i]), float(v[j]))
            if any(np.hypot(x - a, y - b) < 0.5 for a, b, *_ in spots):
                continue
            spots.append((x, y, float(M[i, j])))
            if len(spots) == 10:
                break
        rng = np.random.default_rng(0)
        pts = [xy(rng.uniform(u[0], u[-1]), rng.uniform(v[0], v[-1])) for _ in range(20000)]
        p = float(np.mean([bool(near(x, y, boxes)) for x, y in pts]))
        hit = [(x, y, db, near(x, y, boxes)) for x, y, db in spots]
        k = sum(bool(h[3]) for h in hit)
        tail = sum(comb(len(hit), n) * p ** n * (1 - p) ** (len(hit) - n) for n in range(k, len(hit) + 1))
        print(f"{villa} {side}: {len(hit)} spots, {k} on a piece or the stairs; chance expects {p * len(hit):.1f}; a result this high by luck {tail:.0%}")
        for x, y, db, who in hit:
            print(f"    x {x:5.2f} y {y:5.2f}  {db:6.1f} dB  {', '.join(who) if who else '-'}")
        for name, (x0, y0) in (("named strong spot", (10.2, 1.6)), ("named soft spot", (7.5, 3.5))):
            if villa == "G502" and side == "front":
                near_cells = (np.abs(u - x0) <= (0.3 if "strong" in name else 1.5))[:, None] & (np.abs(v - y0) <= (0.25 if "strong" in name else 0.5))[None, :]
                i, j = np.unravel_index(np.argmax(np.where(near_cells, M, -999.)), M.shape)
                print(f"  {name}: strongest cell x {u[i]:.2f} y {v[j]:.2f} at {M[i, j]:.1f} dB; within 0.3 m: {near(u[i], v[j], boxes) or 'nothing'}")


if __name__ == "__main__":
    main(sys.argv[1:])
