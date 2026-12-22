"""Door test: echo strength along each true side wall, read with and without its doors (control: same villa, doors bricked up).
Usage: VILLA=A door_read.py <tag> <tag of control> <yw>      prints the strength per 0.25 m for both, and the gap score."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ["ABS"] = "1"; os.environ.setdefault("HALF", "0.6")
import numpy as np, villa as V, oneside as O, duplex_map as DM
tag, ctl, yw = sys.argv[1], sys.argv[2], float(sys.argv[3]); walls = O.walls_known("A_bnd"); R = {}
for t in (tag, ctl):
    H, tx, rx, yaw, f, _ = DM.load(t, seed=int(os.environ.get("SEED", "1"))); yc, E = DM.votes(H, tx, rx, yaw, f, yw, walls, ycell=0.25); R[t] = (np.array([a for _, a in E]), [w for w, _ in E])
out = []
for w in V.WALLS:
    if w["axis"] != "y" or not (0.3 < w["at"] < 14.7) or w["z"][0] > 1 or w["a"] > yw - 1: continue
    i = int(round((w["at"] - DM.CS[0]) / 0.05)); g = lambda A: np.nanmax(A[:, i - 2:i + 3, :], 1); a, b = g(R[tag][0]), g(R[ctl][0]); fl = np.nanmedian(R[ctl][0], 1)
    use = np.isfinite(a) & np.isfinite(b) & (b > fl + 8)              # spots that light this piece and whose control wall stands 8 dB over its row
    d = np.array([np.median((a - b)[use[:, j], j]) if use[:, j].any() else np.nan for j in range(len(yc))]); door = np.array([any(s <= y <= e for s, e in w["doors"]) for y in yc])
    print(f"wall x {w['at']}, doors {w['doors']}"); print("  y     ", " ".join(f"{y:6.2f}" for y in yc)); print("  spots ", " ".join(f"{n:6d}" for n in use.sum(0))); print("  change", " ".join(f"{q:6.1f}" for q in d))
    k = lambda m: round(float(np.nanmedian(d[m])), 1) if np.isfinite(d[m]).any() else None
    out.append(dict(wall=w["at"], doors=w["doors"], door_db=k(door), wall_db=k(~door), false_dips=int((d[~door] < -6).sum()), read=int(np.isfinite(d).sum())))
print(json.dumps(dict(status="simulated", tag=tag, walls=out)))
