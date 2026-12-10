"""E6: path from the front door to person P1 on the rebuilt map (plan section 7), checked
against the true building.

Map: wall cubes from the E4/E9 image (20 cm), upsampled to a 5 cm planning grid. Inflate by
r = r_drone + e_map + e_track using an exact distance transform. A* (8-connected), then
line-of-sight shortcutting. Flight height 1.2 m (doors are 2.1 m tall).

Usage (laptop or desktop, project root): python3 sim/e6_path.py <map.npy> <out_dir>
  map.npy: boolean wall cubes on the e4_image 20 cm grid (XE2, YE2).
"""
import os, sys, json, time, heapq
import numpy as np
from scipy.ndimage import distance_transform_edt, zoom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import building as B

CUBE, FINE = 0.20, 0.05
X0, Y0 = -0.6, -0.6                      # e4_image grid origin
Z_FLY = 1.2
START_OUT, ENTRY = (2.5, -3.0), (2.5, -0.5)
P1 = B.PEOPLE[0]["box"]
GOAL = (P1[0] - 1.0, 0.5 * (P1[2] + P1[3]))   # 1 m west of the person, inside room D


def astar(free, s, g):
    nx, ny = free.shape
    moves = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 2 ** .5), (1, -1, 2 ** .5), (-1, 1, 2 ** .5), (-1, -1, 2 ** .5)]
    h = lambda p: np.hypot(p[0] - g[0], p[1] - g[1])
    openq = [(h(s), 0.0, s)]; came = {s: None}; cost = {s: 0.0}
    while openq:
        _, c, p = heapq.heappop(openq)
        if p == g:
            path = [p]
            while came[path[-1]] is not None:
                path.append(came[path[-1]])
            return path[::-1]
        if c > cost[p]:
            continue
        for dx, dy, w in moves:
            q = (p[0] + dx, p[1] + dy)
            if 0 <= q[0] < nx and 0 <= q[1] < ny and free[q]:
                nc = c + w
                if nc < cost.get(q, 1e18):
                    cost[q] = nc; came[q] = p; heapq.heappush(openq, (nc + h(q), nc, q))
    return None


def los(free, a, b):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) * 2 + 1
    xs = np.linspace(a[0], b[0], n).round().astype(int); ys = np.linspace(a[1], b[1], n).round().astype(int)
    return bool(free[xs, ys].all())


def shortcut(free, path):
    out = [path[0]]; i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not los(free, path[i], path[j]):
            j -= 1
        out.append(path[j]); i = j
    return out


def gap_to_true(pts):
    """Smallest distance (m) from 3D points to any true solid box (0 if inside)."""
    best = np.full(len(pts), np.inf)
    for bx in B.boxes():
        mn, mx = np.array(bx["min"]), np.array(bx["max"])
        d = np.maximum(np.maximum(mn - pts, 0), np.maximum(pts - mx, 0))
        best = np.minimum(best, np.sqrt((d ** 2).sum(1)))
    return best


def densify(wps, step=0.02):
    out = []
    for a, b in zip(wps[:-1], wps[1:]):
        a, b = np.array(a), np.array(b); n = max(int(np.linalg.norm(b - a) / step), 1)
        out += [a + (b - a) * k / n for k in range(n)]
    out.append(np.array(wps[-1]))
    return np.array(out)


def plan(walls20, r_inflate):
    f = int(round(CUBE / FINE))
    walls = np.kron(walls20, np.ones((f, f), bool))
    dist = distance_transform_edt(~walls) * FINE
    free = dist > r_inflate
    to_ij = lambda p: (int(round((p[0] - X0) / FINE - 0.5)), int(round((p[1] - Y0) / FINE - 0.5)))
    to_xy = lambda q: (X0 + (q[0] + 0.5) * FINE, Y0 + (q[1] + 0.5) * FINE)
    s, g = to_ij(ENTRY), to_ij(GOAL)
    free[s] = True; free[g] = True
    t0 = time.time(); raw = astar(free, s, g); t_astar = time.time() - t0
    if raw is None:
        return dict(found=False, astar_s=round(t_astar, 3)), free
    sc = shortcut(free, raw)
    wps = [(*START_OUT, Z_FLY)] + [(*to_xy(q), Z_FLY) for q in sc]
    dense = densify(wps)
    gaps = gap_to_true(dense)
    inside = dense[:, 1] > 0.0
    length = float(np.sum(np.linalg.norm(np.diff(dense, axis=0), axis=1)))
    return dict(found=True, astar_s=round(t_astar, 3), waypoints=[[round(v, 3) for v in w] for w in wps],
                dense_path=dense.round(4).tolist(), length_m=round(length, 2),
                min_gap_true_m=round(float(gaps.min()), 3),
                min_gap_true_inside_m=round(float(gaps[inside].min()), 3),
                crosses_true_wall=bool(gaps.min() <= 0.0),
                drone_radius_hit=bool(gaps.min() < 0.15)), free


def main(map_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    walls20 = np.load(map_path).astype(bool)
    from e4_image import XE2, YE2
    true20 = B.wall_mask_dilated(Z_FLY, XE2, YE2, cells=0)
    res = {}
    for name, m in (("map", walls20), ("true_map", true20)):
        for r in (0.55, 0.30, 0.20):
            out, free = plan(m, r)
            res[f"{name}_r{r}"] = {k: v for k, v in out.items() if k != "dense_path"}
            res[f"{name}_r{r}"]["dense_path"] = out.get("dense_path")
            print(name, r, {k: v for k, v in out.items() if k not in ("waypoints", "dense_path")}, flush=True)
    # chosen path for D2: rebuilt map, smallest inflation from 21.00 (30 cm) that finds a path
    # a path that cuts a true wall cannot be flown in D2; fall back to the true map and say so
    pick = next((k for k in ("map_r0.3", "map_r0.2") if res[k]["found"] and not res[k]["crosses_true_wall"]), None)
    note = "planned on the rebuilt map"
    if pick is None:
        pick = "true_map_r0.3"
        note = "planned on the TRUE map: every path on the rebuilt map crosses a true wall (inner walls missing)"
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 5.6))
    ax.imshow(walls20.T, origin="lower", cmap="Greys", alpha=0.5, extent=[XE2[0], XE2[-1], YE2[0], YE2[-1]])
    for bx in B.boxes():
        if bx["min"][2] <= Z_FLY <= bx["max"][2] and bx["name"] not in ("slab1", "roof"):
            ax.add_patch(plt.Rectangle(bx["min"][:2], bx["max"][0] - bx["min"][0], bx["max"][1] - bx["min"][1],
                                       fc="none", ec="c", lw=0.8))
    for k, c in (("map_r0.3", "r"), ("map_r0.2", "m"), ("true_map_r0.3", "g")):
        if res[k]["found"]:
            w = np.array(res[k]["waypoints"]); ax.plot(w[:, 0], w[:, 1], "-o", c=c, ms=3, lw=1.2,
                                                    label=f"{k}: {res[k]['length_m']} m, gap {res[k]['min_gap_true_m']} m")
    ax.plot(*GOAL, "k*", ms=10); ax.add_patch(plt.Rectangle((P1[0], P1[2]), P1[1] - P1[0], P1[3] - P1[2], fc="orange"))
    ax.set_xlim(-1, 13); ax.set_ylim(-3.3, 8.8); ax.set_aspect("equal"); ax.legend(fontsize=7, loc="upper left")
    ax.set_title("E6: path on the rebuilt map (grey) vs true walls (cyan), z = 1.2 m, simulated", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(out_dir, "e6.png"), dpi=110)
    summary = dict(goal=GOAL, start=START_OUT, z=Z_FLY, variants={k: {kk: vv for kk, vv in v.items() if kk != "dense_path"} for k, v in res.items()},
                   picked=pick, picked_note=note, map_file=map_path)
    if pick:
        summary.update({k: res[pick][k] for k in ("waypoints", "dense_path", "min_gap_true_m", "crosses_true_wall", "length_m")})
        summary["inflate_m"] = float(pick.split("_r")[1])
    json.dump(summary, open(os.path.join(out_dir, "path.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
