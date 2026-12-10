"""Shared pieces for the Clew drone experiments D0 to D3.

Vehicles, the fake building, an A* planner on a 10 cm grid, path smoothing and a
point-mass speed profile. Numbers carry their status in comments:
SOURCE (plan section), MODELLED (computed here), GUESS (my choice).
"""
import heapq, json, math, os
import numpy as np

G = 9.81
RHO = 1.2                      # air density kg/m3 (plan 8.4)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "drone")

# Two vehicles. 'n' is loaded thrust-to-weight.
VEHICLES = {
    # Plan 8.6 baseline: mass budget about 850 g incl. 100 g payload (SOURCE 8.6).
    # Max thrust 38 N = Agilicious four 5.1-inch motors (SOURCE 21.2 finding 3).
    # Drag area 0.02 m2 "normal frame with payload" (SOURCE 8.4).
    "baseline_8.6": dict(m=0.85, T_max=38.0, CdA=0.020, payload=0.100,
                         J=(1.5e-3, 1.5e-3, 2.5e-3), arm=0.11, radius=0.155),
    # 21.00 recommended version 1: 0.65 to 0.8 kg, n 4.5 to 4.8 loaded, about 30 cm wide,
    # 70 to 90 g kit (SOURCE 21.00). Choice: 0.75 kg, n 4.8, 80 g kit.
    # Drag area 0.015 m2: front bumper, no cage (GUESS between 0.01 and 0.02 of 8.4).
    "recommended_21.00": dict(m=0.75, T_max=4.8 * 0.75 * G, CdA=0.015, payload=0.080,
                              J=(1.3e-3, 1.3e-3, 2.2e-3), arm=0.11, radius=0.15),
}
TAU_MOTOR = 0.039              # motor time constant (SOURCE 21.1 / 8.4, Agilicious 39.1 ms)
DELAY = 0.010                  # extra command-to-motor delay (GUESS; 21.1 gives 35 ms total incl. rise)


def n_of(v):
    return v["T_max"] / (v["m"] * G)


def drag(v, speed):
    return 0.5 * RHO * v["CdA"] * speed ** 2


def a_horiz_max(v, speed=0.0, braking=False):
    """Largest level-flight horizontal acceleration (MODELLED): thrust beyond weight, minus or plus drag."""
    side = math.sqrt(max(v["T_max"] ** 2 - (v["m"] * G) ** 2, 0.0))
    d = drag(v, speed)
    return (side + d) / v["m"] if braking else (side - d) / v["m"]


def v_top(v):
    """Level top speed where drag uses all spare thrust (MODELLED; ignores prop thrust loss at speed)."""
    side = math.sqrt(v["T_max"] ** 2 - (v["m"] * G) ** 2)
    return math.sqrt(2 * side / (RHO * v["CdA"]))


# ---------------------------------------------------------------- building
def load_building():
    with open(os.path.join(ROOT, "results", "e3", "building.json")) as f:
        return json.load(f)


def boxes_at_z(bld, z):
    """Solid boxes cut by the horizontal plane at height z, as (N,2,3) min/max arrays."""
    bs = [b for b in bld["boxes"] if b["min"][2] <= z <= b["max"][2]]
    return np.array([[b["min"], b["max"]] for b in bs], float)


def gap_to_boxes(P, boxes3, radius):
    """Smallest surface gap (m) from sphere centres P (K,3) to any solid box. Negative = contact."""
    mn = boxes3[:, 0][None]; mx = boxes3[:, 1][None]
    p = P[:, None, :]
    d = np.maximum(np.maximum(mn - p, 0.0), p - mx)
    dist = np.sqrt((d ** 2).sum(-1))          # 0 if inside
    return dist.min(1) - radius


def door_centres(bld, z):
    """Centres (x, y) of door gaps at height z (doors run from floor to floor + 2.1 m)."""
    out = []
    for w in bld["walls"]:
        z0, z1 = w["z"]
        if not (z0 <= z <= z1):
            continue
        floor0 = 0.0 if z < 3.0 else 3.0
        if w["name"] == "south" and floor0 > 0:
            continue
        if z > floor0 + 2.1:
            continue
        for a, b in w["doors"]:
            c = 0.5 * (a + b)
            out.append((c, w["at"]) if w["axis"] == "x" else (w["at"], c))
    return np.array(out)


# ---------------------------------------------------------------- planning
class Grid:
    def __init__(self, bld, z, inflate, res=0.10, x=(-1.0, 13.0), y=(-4.0, 9.0)):
        from scipy.ndimage import distance_transform_edt
        self.res, self.x0, self.y0 = res, x[0], y[0]
        self.nx = int(round((x[1] - x[0]) / res)); self.ny = int(round((y[1] - y[0]) / res))
        xc = x[0] + (np.arange(self.nx) + 0.5) * res
        yc = y[0] + (np.arange(self.ny) + 0.5) * res
        X, Y = np.meshgrid(xc, yc, indexing="ij")
        occ = np.zeros(X.shape, bool)
        for (mn, mx) in boxes_at_z(bld, z):
            occ |= (X >= mn[0]) & (X <= mx[0]) & (Y >= mn[1]) & (Y <= mx[1])
        # distance from each cell centre to the nearest occupied cell centre (m)
        self.dist = distance_transform_edt(~occ) * res
        self.free = self.dist > inflate
        self.inflate = inflate

    def idx(self, p):
        return (int((p[0] - self.x0) / self.res), int((p[1] - self.y0) / self.res))

    def pos(self, ij):
        return (self.x0 + (ij[0] + 0.5) * self.res, self.y0 + (ij[1] + 0.5) * self.res)

    def is_free_pt(self, p):
        i, j = self.idx(p)
        return 0 <= i < self.nx and 0 <= j < self.ny and self.free[i, j]

    def los(self, a, b, step=0.02):
        n = max(2, int(math.dist(a, b) / step))
        return all(self.is_free_pt((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                   for t in np.linspace(0, 1, n))


def astar(grid, start, goal):
    """8-connected A* on the inflated grid. Returns list of (x, y) or None."""
    s, g = grid.idx(start), grid.idx(goal)
    if not (grid.free[s] and grid.free[g]):
        return None
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142),
          (-1, 1, 1.4142), (-1, -1, 1.4142)]
    h = lambda c: math.hypot(c[0] - g[0], c[1] - g[1])
    openq = [(h(s), 0.0, s)]; came = {s: None}; cost = {s: 0.0}
    while openq:
        _, c, cur = heapq.heappop(openq)
        if cur == g:
            break
        if c > cost[cur]:
            continue
        for di, dj, w in nb:
            n = (cur[0] + di, cur[1] + dj)
            if not (0 <= n[0] < grid.nx and 0 <= n[1] < grid.ny) or not grid.free[n]:
                continue
            nc = c + w
            if nc < cost.get(n, 1e18):
                cost[n] = nc; came[n] = cur
                heapq.heappush(openq, (nc + h(n), nc, n))
    if g not in came:
        return None
    path = []; cur = g
    while cur is not None:
        path.append(grid.pos(cur)); cur = came[cur]
    path = path[::-1]
    path[0] = tuple(start); path[-1] = tuple(goal)
    return path


def shortcut(grid, path):
    """Greedy line-of-sight smoothing: keep only the corners needed."""
    out = [path[0]]; i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not grid.los(path[i], path[j]):
            j -= 1
        out.append(path[j]); i = j
    return out


def round_corners(poly, r_max=0.5, ds=0.02):
    """Dense path through a polyline with circular arcs at corners.
    Returns s (arc length), xy (K,2), kappa (K,) curvature."""
    P = [np.array(p, float) for p in poly]
    pieces = []          # list of (xy samples, kappa)
    cur = P[0]
    for k in range(1, len(P) - 1):
        a, b, c = P[k - 1], P[k], P[k + 1]
        u1 = (b - a) / np.linalg.norm(b - a); u2 = (c - b) / np.linalg.norm(c - b)
        th = math.acos(np.clip(u1 @ u2, -1, 1))            # turn angle
        if th < 1e-3:
            continue
        L1 = np.linalg.norm(b - a) / 2 if k > 1 else np.linalg.norm(b - a)
        L2 = np.linalg.norm(c - b) / 2 if k < len(P) - 2 else np.linalg.norm(c - b)
        # small kinks get large radii: cut the corner by at most 3 cm (otherwise a 3 deg kink gets the
        # same 0.5 m radius, and the same speed limit, as a sharp turn)
        r_cut = 0.03 / max(1.0 / math.cos(th / 2) - 1.0, 1e-9)
        r = min(max(r_max, r_cut), min(L1, L2) / math.tan(th / 2))
        t = r * math.tan(th / 2)
        p_in, p_out = b - u1 * t, b + u2 * t
        seg = np.linspace(cur, p_in, max(2, int(np.linalg.norm(p_in - cur) / ds)))
        pieces.append((seg, np.zeros(len(seg))))
        # arc centre on the inside of the turn
        nrm = np.array([-u1[1], u1[0]]) * np.sign(u1[0] * u2[1] - u1[1] * u2[0])
        ctr = p_in + nrm * r
        a0 = math.atan2(*(p_in - ctr)[::-1]); a1 = math.atan2(*(p_out - ctr)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        m = max(3, int(abs(da) * r / ds))
        ang = a0 + da * np.linspace(0, 1, m)
        arc = ctr + r * np.c_[np.cos(ang), np.sin(ang)]
        pieces.append((arc, np.full(m, 1.0 / r)))
        cur = p_out
    seg = np.linspace(cur, P[-1], max(2, int(np.linalg.norm(P[-1] - cur) / ds)))
    pieces.append((seg, np.zeros(len(seg))))
    xy = np.vstack([p[0] for p in pieces]); kap = np.concatenate([p[1] for p in pieces])
    keep = np.r_[True, np.linalg.norm(np.diff(xy, axis=0), axis=1) > 1e-9]
    xy, kap = xy[keep], kap[keep]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    return s, xy, kap


def speed_profile(s, vlim, a_acc, a_brk, v0=0.0, v_end=0.0):
    """Forward-backward point-mass profile. a_acc, a_brk: functions of speed (m/s2)."""
    v = np.minimum(vlim.copy(), 1e9)
    v[0] = min(v[0], v0); v[-1] = min(v[-1], v_end)
    for i in range(len(s) - 1):
        ds = s[i + 1] - s[i]
        v[i + 1] = min(v[i + 1], math.sqrt(v[i] ** 2 + 2 * a_acc(v[i]) * ds))
    for i in range(len(s) - 2, -1, -1):
        ds = s[i + 1] - s[i]
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * a_brk(v[i + 1]) * ds))
    return v


def profile_time(s, v):
    vm = np.maximum(0.5 * (v[1:] + v[:-1]), 1e-3)
    return float(np.sum(np.diff(s) / vm))


def time_param(s, v, dt=0.002):
    """Turn a speed profile into s(t), v(t), a(t) sampled every dt."""
    t_nodes = np.r_[0, np.cumsum(np.diff(s) / np.maximum(0.5 * (v[1:] + v[:-1]), 1e-3))]
    t = np.arange(0, t_nodes[-1], dt)
    st = np.interp(t, t_nodes, s); vt = np.interp(t, t_nodes, v)
    at = np.gradient(vt, dt)
    return t, st, vt, at


def plan_building_path(bld, z=1.2, inflate=0.25, start=(2.5, -3.0), goal=(9.6, 6.8)):
    grid = Grid(bld, z, inflate)
    raw = astar(grid, start, goal)
    if raw is None:
        return None, None, grid
    return raw, shortcut(grid, raw), grid


def save_json(name, obj):
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, name), "w") as f:
        json.dump(obj, f, indent=1)


def smooth_timing(t, st, w=0.15):
    """Re-time a profile s(t) with a centred moving average of width w (s).
    The path geometry is unchanged; acceleration becomes continuous (finite jerk).
    Returns t, s, v, a with padding of w at both ends."""
    dt = t[1] - t[0]
    n = max(3, int(round(w / dt)) | 1)
    pad = n                                   # constant padding wider than half the window,
    sp = np.r_[np.full(pad, st[0]), st, np.full(pad, st[-1])]
    sf = np.convolve(sp, np.ones(n) / n, mode="valid")   # 'valid' never averages in zeros
    tf = np.arange(len(sf)) * dt
    vf = np.gradient(sf, dt); af = np.gradient(vf, dt)
    return tf, sf, vf, af
