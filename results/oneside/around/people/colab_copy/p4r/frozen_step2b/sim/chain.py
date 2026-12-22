"""Clew chain run: radar wall map -> three-state grid -> planner -> 6-DoF flight on an ESTIMATED
state -> score against the true building. The true building is used only to score.

Run (project root):
  python3 sim/chain.py check        planner self-check (asserts)
  python3 sim/chain.py run [N]      full run, N noise draws per variant (default 50)

Rules fixed at 21:35 on 10 Dec 2026, before any scoring against the true building:
- occupied: wall cubes from e10_specular.walls_runs(map), plus the outer wall ring of the footprint
  (outside-visible: truck camera and lidar), plus the cubes of the chosen goal blob (the person is an
  object the drone keeps clear of). The outer-wall door opening is camera-confirmed open.
- seen: a cube is seen if a flat wall through its centre would give a specular echo to at least one
  transmitter-receiver pair of the trucks used, for BOTH wall orientations (a line along x and a
  line along y). Specular point formula as in e10_specular._family. Walls are assumed axis-aligned
  (the same assumption e10 makes).
- free: inside the footprint, not occupied, seen, and echo below LOW_DB relative to the strongest
  cube more than 0.4 m inside the outer wall line. Outside the footprint and off the wall ring:
  free (open ground, visible to truck camera and lidar). Everything else: unknown.
- goal: results/people/detections.json if present; else the compact bright blob with the highest
  peak in (map minus e10_specular.runs(map)), cubes above BLOB_FRAC of the inside maximum, more
  than 0.4 m inside the outer wall line, shorter than 0.6 m in both directions. Goal region radius
  0.5 m around its intensity-weighted centre. Labelled "blob stand-in, not a breathing detection".
- planner: A* on 5 cm nodes, 8-connected, a diagonal needs both side neighbours valid. A node is
  valid if its distance to the nearest blocked 20 cm cube SURFACE is at least R_CLEAR = 0.15 m drone
  radius + 0.10 m margin (exact cube geometry on a 1 cm field, minus 1.4 cm for the field
  discretisation). Blocked = occupied and unknown ("forbid") or occupied only ("cost", unknown
  costs UNK_COST per metre). Start and goal are checked, never forced free. Every straight segment
  of the shortcut path and every point of the rounded path is checked at R_CLEAR (shortcuts are
  chosen at R_CLEAR + 5 cm so rounding keeps R_CLEAR). No route: REFUSE.
- flight: drone/sixdof.py Quad and PathFollower with the D2 choices (indoor cap 12 m/s, corner
  acceleration 15 m/s2), but slowed to 3 m/s where the MAP clearance to any non-free cube is under
  0.5 m (interior door positions are not known, so the D2 door zones cannot be used). Controller
  position and velocity come from the estimator model EST; attitude and body rate are the true
  values (gyro). Contact with a true wall or the person (drone radius 0.15 m) ends the run.
- success: true drone centre within 0.5 m (horizontal) of the true person box, speed under 2 m/s,
  and no contact during the run. Timeout 30 s.

Changes made at 21:35-21:40 after a 3-draw smoke run, before the 50-draw run (none uses the truth):
- detections.json appeared during the smoke run, so the goal is now the people agent's detection
  (highest confidence on the ground floor); cubes within its radius_m are occupied (the person).
- goal region radius = radius_m + 0.5 m (within 0.5 m of the detected body disc). With radius_m =
  0.125 m alone no node could pass the 0.25 m clearance next to the person echo.
- the planner aims at the reachable region node nearest the goal centre (A* stopped on the region edge).
- the truth diagnostics plan on exact true walls rasterised at 1 cm (20 cm truth cubes shifted the
  y = 5 m wall by up to 6 cm and gave false contacts).
- two speed settings and two drift values are flown as a sensitivity check (SPEEDS, ESTS).
"""
import os, sys, json, time, heapq, math
import numpy as np
from scipy.ndimage import distance_transform_edt, label

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sim")); sys.path.insert(0, os.path.join(ROOT, "drone"))
import e4_image as E
import e10_specular as S
import building as B
import common as c
import sixdof as sx

OUT = os.path.join(ROOT, "results", "chain")
CUBE, RES, NODE = 0.20, 0.01, 0.05
PAD = 10                                   # 2 m of open ground added round the radar grid
X0, Y0 = E.XE2[0] - PAD * CUBE, E.YE2[0] - PAD * CUBE
NX, NY = len(E.XE2) - 1 + 2 * PAD, len(E.YE2) - 1 + 2 * PAD
XC = X0 + (np.arange(NX) + 0.5) * CUBE
YC = Y0 + (np.arange(NY) + 0.5) * CUBE
FOOT = (0.0, 12.0, 0.0, 8.0)               # outer wall centre lines (outside-visible)
EXT_T = 0.25                               # outer wall thickness (outside-visible)
Z_FLY = 1.2
R_DRONE, MARGIN = 0.15, 0.10
MARGIN = float(os.environ.get("CLEW_MARGIN", MARGIN))     # sense-mode sensitivity only (22:05); default 0.10 m
R_CLEAR = R_DRONE + MARGIN
SFX_M = "" if MARGIN == 0.10 else f"_margin{MARGIN:.2f}"
SC_EXTRA = 0.05                            # shortcuts keep 5 cm more, so corner rounding (cut <= 3 cm) stays above R_CLEAR
LOW_DB, BLOB_FRAC, INSET, UNK_COST = -25.0, 0.30, 0.4, 4.0
START = (2.5, -1.5)                        # 1.4 m outside the front door face
GOAL_R = 0.5
V_IN_CAP, A_LAT, V_NEAR, NEAR = 12.0, 15.0, 3.0, 0.5
EST = dict(sigma_p=0.03, sigma_v=0.05, drift=0.01, delay=0.030, rate_hz=200.0,
           status="assumed (no VIO or radar-inertial source checked in this run)")
EST_SRC = dict(EST, drift=0.004, status="drift from source: Nissov, Singh, Alexis, 'Tightly-Coupled Radar-Visual-Inertial "
               "Odometry', arXiv 2603.23052 (2026), Table II, indoor final-position drift 0.21-0.39 cm/m (worst RadVIO "
               "0.394 cm/m); noise and delay still assumed")
ESTS = {"assumed: 3 cm noise, 1 % drift, 30 ms delay": EST,
        "source drift: 3 cm noise, 0.4 % drift, 30 ms delay": EST_SRC}      # v2 sensitivity, added after the smoke run
T_END, DT = 30.0, 5e-4
VEH = c.VEHICLES["recommended_21.00"]
MAPS = {"S+N (2 trucks)": ("spec2_z1.5_S+N_intra.npy", (0, 2), "intra"),
        "all 4 sides (2 trucks moved)": ("spec2_z1.5_all4_intra.npy", (0, 1, 2, 3), "intra"),
        "all 4 sides + cross-truck pairs": ("spec_z1.5_multi_amp_coh.npy", (0, 1, 2, 3), "multi")}


# ------------------------------------------------------------------ three-state grid
def truck_rows(z=1.5):
    """Copy of sim/e3_scene.truck_rows (that module imports Sionna). Sides 0=S, 1=E, 2=N, 3=W."""
    s = 3.0; tx, txs, rx, rxs = [], [], [], []
    lines = [(0, (-s, -s), (12 + s, -s)), (1, (12 + s, -s + 1), (12 + s, 8 + s - 1)),
             (2, (12 + s, 8 + s), (-s, 8 + s)), (3, (-s, 8 + s - 1), (-s, -s + 1))]
    for side, a, b in lines:
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L
        for t in np.arange(0, L + 1e-9, 1.0):
            tx.append([*(a + t * u), z]); txs.append(side)
        for t in np.arange(0, L + 1e-9, 0.05):
            rx.append([*(a + t * u), z - 0.15]); rxs.append(side)
    return np.array(tx), np.array(txs), np.array(rx), np.array(rxs)


def coverage(sides, mode):
    """seen[fam]: a wall line through the cube centre (fam 'h': along x, 'v': along y) has a specular
    point inside that cube for at least one pair of the trucks used."""
    tx, txs, rx, rxs = truck_rows()
    pairs = E.pair_list(txs, rxs, list(sides), mode)
    T, R = tx[pairs[:, 1]], rx[pairs[:, 0]]
    seen = {}
    for fam in ("h", "v"):
        a, b = (1, 0) if fam == "h" else (0, 1)
        offs, lo, n_al = (YC, X0, NX) if fam == "h" else (XC, Y0, NY)
        m = np.zeros((NX, NY), bool)
        for oi, o in enumerate(offs):
            same = np.sign(T[:, a] - o) == np.sign(R[:, a] - o)
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (o - R[:, a]) / ((o - T[:, a]) + (o - R[:, a]))
                bs = R[:, b] + t * (T[:, b] - R[:, b])
            ok = same & np.isfinite(bs) & (bs >= lo) & (bs < lo + n_al * CUBE)
            idx = np.unique(np.floor((bs[ok] - lo) / CUBE).astype(int))
            if fam == "h":
                m[idx, oi] = True
            else:
                m[oi, idx] = True
        seen[fam] = m
    return seen["h"] & seen["v"], seen


def _overlap(lo, hi, cen):
    return (cen + CUBE / 2 > lo) & (cen - CUBE / 2 < hi)


def outer_walls():
    """Outer wall ring of the footprint and the outer-wall openings, both outside-visible."""
    h = EXT_T / 2; x0, x1, y0, y1 = FOOT
    inx = _overlap(x0 - h, x1 + h, XC)[:, None]; iny = _overlap(y0 - h, y1 + h, YC)[None, :]
    ring = inx & (_overlap(y0 - h, y0 + h, YC) | _overlap(y1 - h, y1 + h, YC))[None, :]
    ring |= iny & (_overlap(x0 - h, x0 + h, XC) | _overlap(x1 - h, x1 + h, XC))[:, None]
    door = np.zeros_like(ring)
    for name, d0, d1 in E.OPENINGS:
        w = next(w for w in B.WALLS if w["name"] == name)
        within = lambda cen: (cen - CUBE / 2 >= d0 - 1e-9) & (cen + CUBE / 2 <= d1 + 1e-9)
        if w["axis"] == "x":
            door |= within(XC)[:, None] & _overlap(w["at"] - h, w["at"] + h, YC)[None, :]
        else:
            door |= _overlap(w["at"] - h, w["at"] + h, XC)[:, None] & within(YC)[None, :]
    return ring & ~door, door


def padded(a, val):
    return np.pad(a, PAD, constant_values=val)


def find_goal(m):
    """Goal from detections.json if present, else the blob stand-in. Returns dict and blob cube mask."""
    xin_s = ((E.XE2[:-1] + 0.1 > INSET) & (E.XE2[:-1] + 0.1 < 12 - INSET))[:, None] & \
            ((E.YE2[:-1] + 0.1 > INSET) & (E.YE2[:-1] + 0.1 < 8 - INSET))[None, :]
    det = os.path.join(ROOT, "results", "people", "detections.json")
    if os.path.exists(det):
        d = [x for x in json.load(open(det)) if abs(x.get("floor_z", 1.5) - 1.5) < 0.5]
        if d:
            conf = lambda x: x.get("confidence", x.get("confidence_db", 0))
            best = max(d, key=conf)
            rm = float(best.get("radius_m", GOAL_R))
            body = (np.hypot(XC[:, None] - best["x"], YC[None, :] - best["y"]) <= rm)     # person cubes: occupied
            return dict(x=float(best["x"]), y=float(best["y"]), radius_m=rm, confidence=conf(best),
                        layout=best.get("layout"), method=best.get("method"),
                        source="results/people/detections.json (people agent)", n_candidates=len(d),
                        others=[dict(x=o["x"], y=o["y"], confidence=conf(o)) for o in d if o is not best]), body
    ref = m[xin_s].max()
    r = m - S.runs(m)
    cand = xin_s & (r > BLOB_FRAC * ref)
    lab, n = label(cand)
    blobs = []
    for k in range(1, n + 1):
        ii, jj = np.nonzero(lab == k)
        if max(np.ptp(ii), np.ptp(jj)) * CUBE >= 0.6:
            continue
        w = r[ii, jj]
        blobs.append(dict(peak=float(w.max() / ref), cubes=len(ii), k=k,
                          x=float((XC[ii + PAD] * w).sum() / w.sum()), y=float((YC[jj + PAD] * w).sum() / w.sum())))
    blobs.sort(key=lambda b: -b["peak"])
    if not blobs:
        return None, np.zeros((NX, NY), bool)
    b = blobs[0]
    mask = padded(lab == b["k"], False)
    return dict(x=b["x"], y=b["y"], radius_m=GOAL_R, source="blob stand-in, not a breathing detection",
                peak_rel=round(b["peak"], 3), n_candidates=len(blobs),
                others=[dict(x=round(o["x"], 2), y=round(o["y"], 2), peak_rel=round(o["peak"], 3)) for o in blobs[1:6]]), mask


def three_state(m, sides, mode):
    """0 free, 1 occupied, 2 unknown on the padded 20 cm grid."""
    mp = padded(m, 0.0)
    occ_r = padded(S.walls_runs(m)[0], False)
    ring, door = outer_walls()
    xin = ((XC > INSET) & (XC < 12 - INSET))[:, None] & ((YC > INSET) & (YC < 8 - INSET))[None, :]
    db = 20 * np.log10(mp / mp[xin].max() + 1e-12)
    inside = ((XC > FOOT[0]) & (XC < FOOT[1]))[:, None] & ((YC > FOOT[2]) & (YC < FOOT[3]))[None, :] & ~ring & ~door
    goal, blob = find_goal(m)
    seen2, seen = coverage(sides, mode)
    occ = (occ_r | ring | blob) & ~door
    free = (~inside & ~occ) | door | (inside & ~occ & (db < LOW_DB) & seen2)
    st = np.full((NX, NY), 2, np.int8); st[free] = 0; st[occ] = 1
    info = dict(inside_cubes=int(inside.sum()), inside_free=int((free & inside).sum()),
                inside_occupied=int((occ & inside).sum()), inside_unknown=int(((st == 2) & inside).sum()),
                inside_seen_both=int((seen2 & inside).sum()), inside_seen_h=int((seen["h"] & inside).sum()),
                inside_seen_v=int((seen["v"] & inside).sum()))
    return st, goal, info


# ------------------------------------------------------------------ planner
class Field:
    """Lower bound on the distance (m) from a point to the nearest blocked 20 cm cube surface."""
    def __init__(self, blocked):
        f = int(round(CUBE / RES))
        fine = np.kron(blocked, np.ones((f, f), bool))
        self.d = distance_transform_edt(~fine) * RES - RES * math.sqrt(2)
        self.d[0, :] = self.d[-1, :] = self.d[:, 0] = self.d[:, -1] = -1.0    # map edge counts as blocked

    def at(self, xy):
        xy = np.atleast_2d(np.asarray(xy, float))
        i = np.floor((xy[:, 0] - X0) / RES).astype(int); j = np.floor((xy[:, 1] - Y0) / RES).astype(int)
        out = np.full(len(xy), -1.0)
        ok = (i >= 0) & (i < self.d.shape[0]) & (j >= 0) & (j < self.d.shape[1])
        out[ok] = self.d[i[ok], j[ok]]
        return out


NNX, NNY = int(round(NX * CUBE / NODE)), int(round(NY * CUBE / NODE))
NXC = X0 + (np.arange(NNX) + 0.5) * NODE; NYC = Y0 + (np.arange(NNY) + 0.5) * NODE


def node_of(p):
    return (int(np.floor((p[0] - X0) / NODE)), int(np.floor((p[1] - Y0) / NODE)))


def node_xy(q):
    return (float(NXC[q[0]]), float(NYC[q[1]]))


def astar(valid, cost, s, goal, hc, hr):
    """valid: bool nodes. cost: per-node multiplier or None. goal: bool node mask.
    Heuristic: distance to centre hc minus hr (node units), never negative, so it never overestimates.
    A diagonal step needs both side neighbours valid (no corner cutting)."""
    nx, ny = valid.shape
    if not valid[s]:
        return None
    moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
             (1, 1, 2 ** .5), (1, -1, 2 ** .5), (-1, 1, 2 ** .5), (-1, -1, 2 ** .5)]
    h = lambda p: max(0.0, math.hypot(p[0] - hc[0], p[1] - hc[1]) - hr)
    openq = [(h(s), 0.0, s)]; came = {s: None}; g = {s: 0.0}
    while openq:
        _, gc, p = heapq.heappop(openq)
        if gc > g[p]:
            continue
        if goal[p]:
            path = [p]
            while came[path[-1]] is not None:
                path.append(came[path[-1]])
            return path[::-1]
        for dx, dy, w in moves:
            q = (p[0] + dx, p[1] + dy)
            if not (0 <= q[0] < nx and 0 <= q[1] < ny) or not valid[q]:
                continue
            if dx and dy and not (valid[p[0] + dx, p[1]] and valid[p[0], p[1] + dy]):
                continue
            step = w if cost is None else w * 0.5 * (cost[p] + cost[q])
            nc = gc + step
            if nc < g.get(q, 1e18):
                g[q] = nc; came[q] = p; heapq.heappush(openq, (nc + h(q), nc, q))
    return None


def seg_clear(field, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, int(np.linalg.norm(b - a) / 0.01) + 2)
    return float(field.at(a + (b - a) * np.linspace(0, 1, n)[:, None]).min())


def plan(state, goal_c, goal_r, mode, goal_mask_fn=None, field=None, start=START):
    """Returns dict with status FOUND or REFUSE (+ reason). mode 'forbid' or 'cost'.
    field: optional precomputed clearance field (used only for the exact true-geometry diagnostic)."""
    if field is None:
        blocked = (state != 0) if mode == "forbid" else (state == 1)
        field = Field(blocked)
        any_field = field if mode == "forbid" else Field(state != 0)
    else:
        any_field = field
    clr = field.d[(np.arange(NNX) * NODE / RES + NODE / RES / 2).astype(int)][:, (np.arange(NNY) * NODE / RES + NODE / RES / 2).astype(int)]
    valid = clr >= R_CLEAR
    cost = None
    if mode == "cost":
        ci = np.minimum((np.arange(NNX) * NODE / CUBE).astype(int), NX - 1)
        cj = np.minimum((np.arange(NNY) * NODE / CUBE).astype(int), NY - 1)
        cost = np.where(state[ci][:, cj] == 2, UNK_COST, 1.0)
    s = node_of(start)
    out = dict(mode=mode, status="REFUSE")
    if not valid[s] and start != START:
        # in-flight replan: the drone may sit closer than R_CLEAR to a newly seen wall. Use the nearest valid
        # node within 0.3 m that the drone can reach on a straight line keeping its radius + 2 cm.
        ii, jj = np.nonzero(valid[max(s[0] - 6, 0):s[0] + 7, max(s[1] - 6, 0):s[1] + 7])
        ii += max(s[0] - 6, 0); jj += max(s[1] - 6, 0)
        dd = np.hypot(NXC[ii] - start[0], NYC[jj] - start[1])
        for kk in np.argsort(dd):
            if dd[kk] <= 0.3 and seg_clear(field, start, node_xy((ii[kk], jj[kk]))) >= R_DRONE + 0.02:
                s = (int(ii[kk]), int(jj[kk])); break
    if not valid[s]:
        out["reason"] = "start node fails the clearance check"; return out, field, any_field
    GX, GY = np.meshgrid(NXC, NYC, indexing="ij")
    gm = goal_mask_fn(GX, GY) if goal_mask_fn else (np.hypot(GX - goal_c[0], GY - goal_c[1]) <= goal_r)
    gm &= valid
    if not gm.any():
        out["reason"] = "no node in the goal region passes the clearance check"; return out, field, any_field
    # v2 (after the smoke run): aim at the reachable region node nearest the goal centre, because the first
    # node A* reaches lies on the region edge. Reachable = in the start's 4-connected component of valid nodes.
    lab, _ = label(valid)
    reach = gm & (lab == lab[s])
    if not reach.any():
        out["reason"] = "no route from the start to the goal region"; return out, field, any_field
    dc = np.where(reach, np.hypot(GX - goal_c[0], GY - goal_c[1]), np.inf)
    gq = np.unravel_index(np.argmin(dc), dc.shape)
    gm = np.zeros_like(gm); gm[gq] = True
    t0 = time.time()
    raw = astar(valid, cost, s, gm, (gq[0], gq[1]), 0.0)
    out["astar_s"] = round(time.time() - t0, 2)
    if raw is None:
        out["reason"] = "no route from the start to the goal region"; return out, field, any_field
    pts = [node_xy(q) for q in raw]
    pts[0] = tuple(map(float, start))
    wps = [pts[0]]; i = 0; flagged = 0
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and seg_clear(field, pts[i], pts[j]) < R_CLEAR + SC_EXTRA:
            j -= 1
        if seg_clear(field, pts[i], pts[j]) < R_CLEAR:
            flagged += 1
        wps.append(pts[j]); i = j
    inflight = tuple(start) != tuple(START)
    segs = list(zip(wps[:-1], wps[1:]))
    if inflight:      # the drone is already at the start: its first leg needs only radius + 2 cm
        if seg_clear(field, *segs[0]) < R_DRONE + 0.02:
            out.update(reason="first leg from the drone's position is blocked"); return out, field, any_field
        segs = segs[1:]
    seg_min = min([seg_clear(field, a, b) for a, b in segs] or [R_CLEAR])
    if seg_min < R_CLEAR:
        out.update(reason=f"a straight segment of the shortcut path has clearance {seg_min:.3f} m < {R_CLEAR} m",
                   waypoints=[list(map(float, w)) for w in wps])
        return out, field, any_field
    for r_max in (0.5, 0.3, 0.15, 0.05):
        sd, xy, kap = c.round_corners(wps, r_max=r_max)
        need = np.where(inflight & (np.hypot(xy[:, 0] - start[0], xy[:, 1] - start[1]) < 0.3), R_DRONE + 0.02, R_CLEAR)
        if (field.at(xy) >= need).all():
            break
    else:
        out.update(reason="rounded path fails the clearance check at every corner radius tried",
                   waypoints=[list(map(float, w)) for w in wps])
        return out, field, any_field
    ci = np.clip(np.floor((xy[:, 0] - X0) / CUBE).astype(int), 0, NX - 1)
    cj = np.clip(np.floor((xy[:, 1] - Y0) / CUBE).astype(int), 0, NY - 1)
    unk = state[ci, cj] == 2
    ds = np.r_[0, np.diff(sd)]
    out.update(status="FOUND", waypoints=[[round(v, 3) for v in w] for w in wps], corner_r_max=r_max,
               length_m=round(float(sd[-1]), 2), min_clear_map_m=round(float(field.at(xy).min()), 3),
               unknown_length_m=round(float(ds[unk].sum()), 2), end=list(map(float, xy[-1])))
    out["_dense"] = (sd, xy, kap)
    return out, field, any_field


# ------------------------------------------------------------------ flight on an estimated state
class EstQuad(sx.Quad):
    """sixdof.Quad.step with the outer loop fed by estimated position and velocity.
    Physics (drag, rigid body) uses the true state. Attitude loop uses true attitude and rate."""

    def step_est(self, pr, vr, ar, pe, ve):
        N, dt, m = self.N, self.dt, self.m
        Fd = 0.5 * c.RHO * self.CdA * np.linalg.norm(self.v, axis=1, keepdims=True) * self.v
        Fd_e = 0.5 * c.RHO * self.CdA * np.linalg.norm(ve, axis=1, keepdims=True) * ve
        acmd = ar - self.kp * (pe - pr) - self.kd * (ve - vr)
        Fdes = m * (acmd + np.array([0, 0, sx.G])) + Fd_e
        b3 = self.R[:, :, 2]
        Faim = Fdes.copy()
        Faim[:, 2] = np.maximum(Faim[:, 2], 0.18 * np.linalg.norm(Faim[:, :2], axis=1))
        b3d = Faim / np.linalg.norm(Faim, axis=1, keepdims=True)
        T = np.sum(Fdes * b3, 1)
        k = np.cross(b3, b3d)
        ang = np.arctan2(np.linalg.norm(k, axis=1), np.sum(b3 * b3d, 1))
        e_w = k / np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-9) * ang[:, None]
        e_b = np.einsum("nji,nj->ni", self.R, e_w)
        tau = self.KR * e_b - self.Kw * self.w + np.cross(self.w, self.J * self.w)
        tau[:, 2] = -self.J[2] * 12.0 * self.w[:, 2]
        ft = tau @ self.Ainv[:, 1:].T
        spread = ft.max(1) - ft.min(1)
        sc = np.where(spread > self.f_max, self.f_max / np.maximum(spread, 1e-9), 1.0)
        ft *= sc[:, None]; lo, hi = -ft.min(1), self.f_max - ft.max(1)
        base = np.clip(T / 4.0, lo, np.maximum(lo, hi))
        fcmd = np.clip(base[:, None] + ft, 0.0, self.f_max)
        self.fbuf[self.k % self.nd] = fcmd
        fdel = self.fbuf[(self.k + 1) % self.nd]
        self.f += (fdel - self.f) * (dt / c.TAU_MOTOR)
        Tsum = self.f.sum(1)
        tq = np.stack([self.f @ self.my, -(self.f @ self.mx), self.kq * (self.f @ self.spin)], -1)
        acc = (self.R[:, :, 2] * Tsum[:, None] - Fd) / m - np.array([0, 0, sx.G])
        wdot = (tq - np.cross(self.w, self.J * self.w)) / self.J
        self.v += acc * dt; self.p += self.v * dt
        self.w += wdot * dt; self.R = self.R @ sx.expm_so3(self.w, dt)
        self.k += 1


class Estimator:
    """Odometry output = true state from `delay` ago + drift bias + white noise, at rate_hz (held).
    Bias grows by drift x horizontal distance flown along one random horizontal direction per draw.
    Velocity carries the matching drift rate. Start pose known (bias 0 at the start)."""

    def __init__(self, N, rng, est, p0, zero=False):
        self.N, self.rng, self.e, self.zero = N, rng, est, zero
        self.nd = max(1, int(round(est["delay"] / DT))); self.every = max(1, int(round(1 / (est["rate_hz"] * DT))))
        self.hp = np.repeat(p0[None], self.nd + 1, 0); self.hv = np.zeros((self.nd + 1, N, 3))
        a = rng.uniform(0, 2 * np.pi, N); self.u = np.c_[np.cos(a), np.sin(a), np.zeros(N)]
        self.b = np.zeros((N, 3)); self.pe = p0.copy(); self.ve = np.zeros((N, 3)); self.k = 0

    def update(self, p, v, p_prev):
        if self.zero:
            self.pe, self.ve = p.copy(), v.copy(); return
        e = self.e
        self.b += e["drift"] * np.linalg.norm((p - p_prev)[:, :2], axis=1)[:, None] * self.u
        i = self.k % (self.nd + 1)
        self.hp[i] = p + self.b
        self.hv[i] = v + e["drift"] * np.linalg.norm(v[:, :2], axis=1)[:, None] * self.u
        if self.k % self.every == 0:
            j = (self.k + 1) % (self.nd + 1)
            self.pe = self.hp[j] + self.rng.normal(0, e["sigma_p"], (self.N, 3))
            self.ve = self.hv[j] + self.rng.normal(0, e["sigma_v"], (self.N, 3))
        self.k += 1


P1 = B.PEOPLE[0]["box"]


def dist_person(p):
    dx = np.maximum(np.maximum(P1[0] - p[:, 0], 0), p[:, 0] - P1[1])
    dy = np.maximum(np.maximum(P1[2] - p[:, 1], 0), p[:, 1] - P1[3])
    return np.hypot(dx, dy)


def truth_boxes():
    bld = c.load_building()
    bx = c.boxes_at_z(bld, Z_FLY)
    person = np.array([[[P1[0], P1[2], P1[4]], [P1[1], P1[3], P1[5]]]])
    return np.concatenate([bx, person], 0)


SPEEDS = {"D2 speeds (cap 12 m/s, 3 m/s near walls)": (V_IN_CAP, V_NEAR),
          "slow (cap 2 m/s, 1 m/s near walls)": (2.0, 1.0)}     # v2 sensitivity, added after the smoke run


def reference(pl, any_field, cap=V_IN_CAP, near_v=V_NEAR):
    import d2 as D2
    sd, xy, kap = pl["_dense"]
    vlim = np.full(len(sd), cap)
    vlim = np.minimum(vlim, np.where(kap > 0, np.sqrt(A_LAT / np.maximum(kap, 1e-9)), 1e9))
    vlim = np.where(any_field.at(xy) < NEAR, np.minimum(vlim, near_v), vlim)
    vp = c.speed_profile(sd, vlim, lambda u: D2.a_plan(VEH, u), lambda u: D2.a_plan(VEH, u, True), v0=1.0)
    return sd, xy, vp


def fly(sd, xy, vp, N, seed, zero=False, est_model=EST):
    rng = np.random.default_rng(seed)
    boxes = truth_boxes()
    pf = sx.PathFollower(sd, xy, vp, Z_FLY, look=0.08)
    q = EstQuad(VEH, N=N, dt=DT)
    p0 = np.tile([xy[0, 0], xy[0, 1], Z_FLY], (N, 1)); q.reset(p=p0)
    est = Estimator(N, rng, est_model, p0, zero=zero)
    goal = np.array([xy[-1, 0], xy[-1, 1], Z_FLY])
    sig = np.zeros(N); active = np.ones(N, bool)
    contact_t = np.full(N, np.nan); arrive_t = np.full(N, np.nan); stop_t = np.full(N, np.nan)
    min_gap = np.full(N, np.inf); final_d = np.full(N, np.nan); max_err = np.zeros(N); vmax = np.zeros(N)
    cxy = np.full((N, 2), np.nan)
    track = []
    for k in range(int(T_END / DT)):
        pe, ve = est.pe, est.ve
        sig = pf.project(pe[:, :2], sig)
        P, V, A = pf.reference(pe, ve, sig)
        end = sd[-1] - sig < 0.5
        P[end] = goal; V[end] = 0; A[end] = 0
        pp = q.p.copy()
        q.step_est(P, V, A, pe, ve)
        est.update(q.p, q.v, pp)
        if k % 2 == 0:
            gap = c.gap_to_boxes(q.p, boxes, R_DRONE)
            min_gap = np.where(active, np.minimum(min_gap, gap), min_gap)
            hit = active & (gap < 0); contact_t[hit] = k * DT; cxy[hit] = q.p[hit, :2]; final_d[hit] = dist_person(q.p)[hit]; active &= ~hit
            dper = dist_person(q.p); spd = np.linalg.norm(q.v, axis=1)
            vmax = np.where(active, np.maximum(vmax, spd), vmax)
            arr = active & np.isnan(arrive_t) & (dper <= GOAL_R) & (spd < 2.0); arrive_t[arr] = k * DT
            max_err = np.where(active, np.maximum(max_err, np.linalg.norm((est.pe - q.p)[:, :2], axis=1)), max_err)
            stop = active & (np.linalg.norm(pe - goal, axis=1) < 0.05) & (np.linalg.norm(ve, axis=1) < 0.2)
            stop_t[stop] = k * DT; final_d[stop] = dper[stop]; active &= ~stop
            if k % 40 == 0:
                track.append(q.p[:min(N, 5), :2].copy())
        if not active.any():
            break
    timeout = active.copy(); final_d[timeout] = dist_person(q.p)[timeout]
    contact = ~np.isnan(contact_t)
    success = ~contact & ~np.isnan(arrive_t)
    outcome = np.where(contact, "contact", np.where(success, "success", np.where(timeout, "timeout", "stopped_far")))
    return dict(outcome=outcome.tolist(), arrive_t=arrive_t, contact_t=contact_t, min_gap=min_gap,
                final_d=final_d, max_est_err=max_err, vmax=vmax, contact_xy=cxy, track=np.array(track))


# ------------------------------------------------------------------ truth diagnostics (evaluation only)
def true_field():
    """Exact true walls and person rasterised at 1 cm (evaluation only)."""
    bx = truth_boxes()
    f = Field(np.zeros((NX, NY), bool))
    mask = np.zeros(f.d.shape, bool)
    for mn, mx in bx:
        i0, i1 = int(np.floor((mn[0] - X0) / RES)), int(np.ceil((mx[0] - X0) / RES))
        j0, j1 = int(np.floor((mn[1] - Y0) / RES)), int(np.ceil((mx[1] - Y0) / RES))
        mask[max(i0, 0):i1, max(j0, 0):j1] = True
    f.d = distance_transform_edt(~mask) * RES - RES * math.sqrt(2)
    f.d[0, :] = f.d[-1, :] = f.d[:, 0] = f.d[:, -1] = -1.0
    return f


def true_state():
    occ = padded(B.wall_mask_dilated(Z_FLY, E.XE2, E.YE2, cells=0), False)
    occ |= (_overlap(P1[0], P1[1], XC)[:, None] & _overlap(P1[2], P1[3], YC)[None, :])
    return np.where(occ, 1, 0).astype(np.int8)


def near_person_mask(GX, GY):
    dx = np.maximum(np.maximum(P1[0] - GX, 0), GX - P1[1]); dy = np.maximum(np.maximum(P1[2] - GY, 0), GY - P1[3])
    return np.hypot(dx, dy) <= GOAL_R


# ------------------------------------------------------------------ self-check
def check():
    # 1. a diagonal must not cut a blocked corner
    v = np.ones((2, 2), bool); v[1, 0] = v[0, 1] = False
    assert astar(v, None, (0, 0), np.array([[False, False], [False, True]]), (1, 1), 0) is None
    v = np.ones((2, 2), bool); v[1, 0] = False
    p = astar(v, None, (0, 0), np.array([[False, False], [False, True]]), (1, 1), 0)
    assert p == [(0, 0), (0, 1), (1, 1)], p
    # 2. goal inside a closed room must give REFUSE; the same room with a 1.2 m door must give a route
    st = np.zeros((NX, NY), np.int8)
    gx, gy = 6.0, 4.0
    room = (np.abs(XC - gx) < 1.4)[:, None] & (np.abs(YC - gy) < 1.4)[None, :]      # one-cube ring at 1.3 m
    inner = (np.abs(XC - gx) < 1.2)[:, None] & (np.abs(YC - gy) < 1.2)[None, :]
    st[room & ~inner] = 1
    r, _, _ = plan(st, (gx, gy), 0.5, "forbid")
    assert r["status"] == "REFUSE" and r["reason"].startswith("no route"), {k: v for k, v in r.items() if k != "_dense"}
    st2 = st.copy(); st2[(np.abs(XC - gx) < 0.6)[:, None] & (np.abs(YC - (gy - 1.4)) < 0.2)[None, :]] = 0
    r2, f2, _ = plan(st2, (gx, gy), 0.5, "forbid")
    assert r2["status"] == "FOUND", r2.get("reason")
    w = r2["waypoints"]
    assert all(seg_clear(f2, a, b) >= R_CLEAR for a, b in zip(w[:-1], w[1:]))
    # 3. unknown wall instead of occupied: forbid refuses, cost finds a route through unknown
    st3 = np.where(st == 1, 2, 0).astype(np.int8)
    assert plan(st3, (gx, gy), 0.5, "forbid")[0]["status"] == "REFUSE"
    r3 = plan(st3, (gx, gy), 0.5, "cost")[0]
    assert r3["status"] == "FOUND" and r3["unknown_length_m"] > 0, r3.get("reason")
    # 4. the goal centre itself inside an occupied blob is not forced free; a nearby node is used
    st4 = np.zeros((NX, NY), np.int8); st4[(np.abs(XC - gx) < 0.15)[:, None] & (np.abs(YC - gy) < 0.15)[None, :]] = 1
    r4, f4, _ = plan(st4, (gx, gy), 0.5, "forbid")
    assert r4["status"] == "FOUND" and f4.at(r4["end"])[0] >= R_CLEAR
    print("chain check ok: corner cut blocked, closed room refused, door found, unknown forbidden/costed, goal not forced free")


# ------------------------------------------------------------------ run
def summarise(fl):
    o = np.array(fl["outcome"]); n = len(o)
    at = fl["arrive_t"][o == "success"]
    return dict(n=n, success=int((o == "success").sum()), contact=int((o == "contact").sum()),
                timeout=int((o == "timeout").sum()), stopped_far=int((o == "stopped_far").sum()),
                success_rate=round(float((o == "success").mean()), 3),
                flight_time_s_median=round(float(np.median(at)), 2) if len(at) else None,
                flight_time_s_p90=round(float(np.percentile(at, 90)), 2) if len(at) else None,
                min_gap_true_m_median=round(float(np.median(fl["min_gap"])), 3),
                min_gap_true_m_min=round(float(fl["min_gap"].min()), 3),
                final_dist_to_person_m_median=round(float(np.nanmedian(fl["final_d"])), 2),
                est_err_max_m_median=round(float(np.median(fl["max_est_err"])), 3),
                peak_speed_mps_median=round(float(np.median(fl["vmax"])), 2),
                contact_places_m=_places(fl["contact_xy"]))


def _places(cxy):
    """Contact positions rounded to 0.25 m, with counts."""
    ok = ~np.isnan(cxy[:, 0])
    if not ok.any():
        return []
    r = np.round(cxy[ok] * 4) / 4
    u, n = np.unique(r, axis=0, return_counts=True)
    return [dict(x=float(a), y=float(b), n=int(k)) for (a, b), k in sorted(zip(u, n), key=lambda t: -t[1])]


def run(N=50):
    t_start = time.time()
    true_st = true_state(); tb = truth_boxes(); tfield = true_field()
    res = dict(created=time.strftime("%Y-%m-%d %H:%M"), N_draws=N, est_models=ESTS, speeds=SPEEDS, r_clear_m=R_CLEAR, drone_radius_m=R_DRONE,
               margin_m=MARGIN, low_db=LOW_DB, blob_frac=BLOB_FRAC, unknown_cost_per_m=UNK_COST, start=START,
               goal_radius_m=GOAL_R, success_rule="true centre within 0.5 m of true person box, speed < 2 m/s, no contact",
               variants={})
    figdata = {}
    for vi, (name, (fn, sides, mode)) in enumerate(MAPS.items()):
        m = np.load(os.path.join(OUT, fn))
        st, goal, info = three_state(m, sides, mode)
        tw_in = (true_st == 1) & (st == 0)
        mp_db = 20 * np.log10(padded(m, 0.0) / padded(m, 0.0)[(st != 9)].max() + 1e-12)
        free_in = (st == 0) & ((XC > 0) & (XC < 12))[:, None] & ((YC > 0) & (YC < 8))[None, :]
        diag_db = dict(note="truth-derived diagnostic: echo (dB re map maximum) at true wall cubes the map labels free",
                       n_true_wall_cubes_labelled_free=int(tw_in.sum()),
                       db_at_those_p10_p50_p90=np.percentile(mp_db[tw_in], [10, 50, 90]).round(1).tolist() if tw_in.any() else None,
                       db_at_all_free_inside_p10_p50_p90=np.percentile(mp_db[free_in], [10, 50, 90]).round(1).tolist() if free_in.any() else None)
        v = dict(map_file=fn, sides=list(sides), pair_mode=mode, grid=info, diag_free_wall_echo=diag_db,
                 map_score_vs_truth=E.score(S.walls_runs(m)[0], E.truth(1.5)))
        if goal is None:
            v["goal"] = None; v["note"] = "no goal candidate: chain stops"; res["variants"][name] = v; continue
        gd = float(dist_person(np.array([[goal["x"], goal["y"]]]))[0])
        v["goal"] = dict(goal, x=round(goal["x"], 2), y=round(goal["y"], 2), dist_to_true_person_box_m=round(gd, 2))
        figdata[name] = dict(st=st, goal=goal, plans={})
        for pm in ("forbid", "cost"):
            goal_r = goal["radius_m"] + GOAL_R      # v2: within 0.5 m of the detected body disc (success uses 0.5 m from the body box)
            pl, field, anyf = plan(st, (goal["x"], goal["y"]), goal_r, pm)
            key = f"unknown_{'forbidden' if pm == 'forbid' else 'costed'}"
            # truth diagnostics: same planner on the true walls, to the same goal region and to the true person
            tr_goal, _, tr_any = plan(true_st, (goal["x"], goal["y"]), goal_r, "forbid", field=tfield)
            tr_person = plan(true_st, (0.5 * (P1[0] + P1[1]), 0.5 * (P1[2] + P1[3])), GOAL_R + 0.25, "forbid",
                             goal_mask_fn=near_person_mask, field=tfield)[0]
            d = {k: vv for k, vv in pl.items() if not k.startswith("_")}
            d["true_map_route_to_this_goal_region"] = tr_goal["status"] == "FOUND"
            d["true_map_route_to_true_person"] = tr_person["status"] == "FOUND"
            d["refusal_correct"] = (pl["status"] == "REFUSE") and not d["true_map_route_to_true_person"]
            d["goal_region_radius_m"] = goal_r
            if pm == "forbid" and tr_goal["status"] == "FOUND":
                # DIAGNOSTIC, truth-derived: the same flight stack on a route planned on the TRUE walls to the same
                # goal region. Separates estimator and controller faults from map faults. Not part of the chain.
                v["diag_true_route_flight"] = dict(note="truth-derived route on exact true walls (evaluation only)",
                                                   length_m=tr_goal["length_m"], end=tr_goal["end"])
                for si, (sname, (cap, nv)) in enumerate(SPEEDS.items()):
                    sd_t, xy_t, vp_t = reference(tr_goal, tr_any, cap, nv)
                    dd = dict(perfect_state=summarise(fly(sd_t, xy_t, vp_t, 1, 0, zero=True)))
                    for ei, (ename, em) in enumerate(ESTS.items()):
                        dd[ename] = dict(summarise(fly(sd_t, xy_t, vp_t, N, 2000 + 100 * vi + 10 * si + ei, est_model=em)),
                                         seed=2000 + 100 * vi + 10 * si + ei)
                        print(name, "diag true route", sname, ename, {k: dd[ename][k] for k in ("success", "contact", "timeout", "stopped_far")}, flush=True)
                    v["diag_true_route_flight"][sname] = dd
            if pl["status"] == "FOUND":
                sd, xy, kap = pl["_dense"]
                g = c.gap_to_boxes(np.c_[xy, np.full(len(xy), Z_FLY)], tb, R_DRONE)
                d["plan_min_gap_true_m"] = round(float(g.min()), 3)
                d["plan_clear_on_true_building"] = bool(g.min() >= 0)
                d["plan_end_dist_to_true_person_m"] = round(float(dist_person(xy[-1:])[0]), 2)
                # route-level map check: true wall cubes within 0.5 m of the path, and how the map labelled them
                tw = (true_st == 1)
                ci = np.clip(np.floor((xy[:, 0] - X0) / CUBE).astype(int), 0, NX - 1)
                cj = np.clip(np.floor((xy[:, 1] - Y0) / CUBE).astype(int), 0, NY - 1)
                nearp = np.zeros((NX, NY), bool)
                for di in range(-3, 4):
                    for dj in range(-3, 4):
                        if math.hypot(di, dj) * CUBE <= 0.5 + 1e-9:
                            nearp[np.clip(ci + di, 0, NX - 1), np.clip(cj + dj, 0, NY - 1)] = True
                rw = tw & nearp
                d["true_wall_cubes_near_route"] = int(rw.sum())
                d["of_those_map_says"] = dict(occupied=int((rw & (st == 1)).sum()), free=int((rw & (st == 0)).sum()),
                                              unknown=int((rw & (st == 2)).sum()))
                d["flights"] = {}
                for si, (sname, (cap, nv)) in enumerate(SPEEDS.items()):
                    sd, xy, vp = reference(pl, anyf, cap, nv)
                    t0 = time.time()
                    d["flights"][sname] = dict(planned_time_s=round(c.profile_time(sd, vp), 2),
                                               perfect_state=summarise(fly(sd, xy, vp, 1, 0, zero=True)))
                    for ei, (ename, em) in enumerate(ESTS.items()):
                        seed = 1000 + 100 * vi + 10 * si + 2 * ei + (pm == "cost")
                        fl = fly(sd, xy, vp, N, seed, est_model=em)
                        d["flights"][sname][ename] = dict(summarise(fl), seed=seed)
                        if si == 0 and ei == 0:
                            figdata[name]["plans"][pm] = dict(xy=xy, track=fl["track"], outcome=fl["outcome"][:5])
                        print(name, pm, sname, ename, {k: d["flights"][sname][ename][k] for k in ("success", "contact", "timeout", "stopped_far")}, flush=True)
                    d["flights"][sname]["wall_s"] = round(time.time() - t0, 1)
            else:
                print(name, pm, "REFUSE:", pl.get("reason"), flush=True)
            v[key] = d
        res["variants"][name] = v
    res["run_s"] = round(time.time() - t_start, 1)
    json.dump(res, open(os.path.join(OUT, "chain.json"), "w"), indent=1, default=float)
    figure(figdata)
    print("done", res["run_s"], "s", flush=True)


def figure(figdata):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 9})
    n = len(figdata)
    fig, axs = plt.subplots(1, n, figsize=(5.2 * n, 4.6), squeeze=False)
    cm = ListedColormap(["white", "black", "#b8b8b8"])
    bld = c.load_building(); boxes = c.boxes_at_z(bld, Z_FLY)
    for ax, (name, fd) in zip(axs[0], figdata.items()):
        ax.imshow(fd["st"].T, origin="lower", cmap=cm, vmin=0, vmax=2, interpolation="nearest",
                  extent=[X0, X0 + NX * CUBE, Y0, Y0 + NY * CUBE])
        for b in boxes:
            ax.add_patch(plt.Rectangle(b[0][:2], *(b[1][:2] - b[0][:2]), fc="none", ec="#0072B2", lw=0.8))
        ax.add_patch(plt.Rectangle((P1[0], P1[2]), P1[1] - P1[0], P1[3] - P1[2], fc="#009E73", ec="none"))
        g = fd["goal"]
        ax.add_patch(plt.Circle((g["x"], g["y"]), g["radius_m"] + GOAL_R, fc="none", ec="#D55E00", lw=1.2))
        cols = {"forbid": "#D55E00", "cost": "#CC79A7"}
        for pm, p in fd["plans"].items():
            ax.plot(p["xy"][:, 0], p["xy"][:, 1], c=cols[pm], lw=1.4, label=f"plan, unknown {'forbidden' if pm == 'forbid' else 'costed'}")
            for k in range(p["track"].shape[1]):
                ax.plot(p["track"][:, k, 0], p["track"][:, k, 1], c=cols[pm], lw=0.5, alpha=0.6)
        ax.plot(*START, "k^", ms=5)
        ax.set(xlim=(-1, 13), ylim=(-2, 9), aspect="equal", xlabel="x (m)", ylabel="y (m)")
        ax.set_title(f"{name}\nwhite free, grey unknown, black occupied (simulated)", fontsize=8)
        if fd["plans"]:
            ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "chain.png"), dpi=150, facecolor="white")


def lowdb_sensitivity(N=50):
    """TRUTH-INFORMED sensitivity, not a chain result: the free threshold LOW_DB was swept after the truth
    diagnostic showed missed walls at -57 to -27 dB. Plan with unknown forbidden on the all-4-sides map and
    fly the slow setting with the source drift. Writes results/chain/sensitivity_low_db.json."""
    global LOW_DB
    out = {}
    tb = truth_boxes()
    fn, sides, mode = MAPS["all 4 sides (2 trucks moved)"]
    m = np.load(os.path.join(OUT, fn))
    keep = LOW_DB
    for thr in (-25.0, -35.0, -45.0, -60.0):
        LOW_DB = thr
        st, goal, info = three_state(m, sides, mode)
        pl, field, anyf = plan(st, (goal["x"], goal["y"]), goal["radius_m"] + GOAL_R, "forbid")
        ts = true_state()
        ins = ((XC > 0.2) & (XC < 11.8))[:, None] & ((YC > 0.2) & (YC < 7.8))[None, :]
        d = dict(grid=info, status=pl["status"], reason=pl.get("reason"),
                 true_wall_cubes_labelled_free=int(((ts == 1) & (st == 0) & ins).sum()),
                 truly_free_cubes_labelled_free=int(((ts == 0) & (st == 0) & ins).sum()))
        if pl["status"] == "FOUND":
            sd, xy, kap = pl["_dense"]
            g = c.gap_to_boxes(np.c_[xy, np.full(len(xy), Z_FLY)], tb, R_DRONE)
            d.update(length_m=pl["length_m"], plan_min_gap_true_m=round(float(g.min()), 3))
            sd, xy, vp = reference(pl, anyf, 2.0, 1.0)
            d["slow_source_drift"] = summarise(fly(sd, xy, vp, N, 3000 + int(-thr), est_model=EST_SRC))
            d["slow_assumed_drift"] = summarise(fly(sd, xy, vp, N, 3100 + int(-thr), est_model=EST))
        out[f"{thr:.0f} dB"] = d
        print(thr, {k: v for k, v in d.items() if k != "grid"}, flush=True)
    LOW_DB = keep
    json.dump(dict(note=lowdb_sensitivity.__doc__, map="all 4 sides (2 trucks moved)", results=out),
              open(os.path.join(OUT, "sensitivity_low_db.json"), "w"), indent=1, default=float)

# ------------------------------------------------------------------ sense mode (coordinator request, 21:55)
SENSE = dict(range_m=4.0, fov_deg=90.0, rate_hz=30.0, sigma_r_m=0.02, rays=46, free_step_m=0.05,
             status="assumed: forward indoor depth sensor (ToF or stereo class), points along the planned path")
SENSE_CASES = [("all 4 sides (2 trucks moved)", "forbid", "source"), ("all 4 sides (2 trucks moved)", "forbid", "assumed"),
               ("S+N (2 trucks)", "cost", "source"), ("S+N (2 trucks)", "cost", "assumed")]
SENSE_DT = 1e-3
FS = 0.05                                  # onboard layer cell (m); 20 cm cells closed doors under 3 cm pose noise (21:58 test)
NXF, NYF = NX * 4, NY * 4
XF = X0 + (np.arange(NXF) + 0.5) * FS; YF = Y0 + (np.arange(NYF) + 0.5) * FS


def raycast(p, ang, b2):
    """Range (m) from 2D point p along angles ang to the nearest axis-aligned box in b2 (K,2,2). inf: no hit."""
    d = np.c_[np.cos(ang), np.sin(ang)]
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    t1 = (b2[None, :, 0, :] - p[None, None, :]) / d[:, None, :]
    t2 = (b2[None, :, 1, :] - p[None, None, :]) / d[:, None, :]
    tmin = np.minimum(t1, t2).max(-1); tmax = np.maximum(t1, t2).min(-1)
    hit = tmax >= np.maximum(tmin, 0.0)
    return np.where(hit, np.maximum(tmin, 0.0), np.inf).min(1)


LOGODDS = dict(hit=0.85, miss=-0.4, lo=-2.0, hi=3.5, occ=1.5, free=-0.4,
               status="OctoMap default hit/miss/clamp values (Hornung et al. 2013); occupied needs 2 net hits "
                      "(added at 21:59 after single hits from the noisy pose closed the 1 m front door in the test)")


def scan(L, p_true, p_est, heading, b2, rng):
    """Ray cast from the TRUE pose (sensor model); place the returns with the ESTIMATED pose (what the drone
    knows). Log-odds update on 5 cm cells: hit cell +0.85, cells before the hit (or along a no-return ray) -0.4.
    Returns the cells that became occupied in this scan."""
    ang = heading + np.radians(np.linspace(-SENSE["fov_deg"] / 2, SENSE["fov_deg"] / 2, SENSE["rays"]))
    r = raycast(p_true, ang, b2)
    hit = r <= SENSE["range_m"]
    rr = np.where(hit, r + rng.normal(0, SENSE["sigma_r_m"], len(r)), SENSE["range_m"])
    d = np.c_[np.cos(ang), np.sin(ang)]
    st = np.arange(0.025, SENSE["range_m"], 0.025)
    pts = p_est[None, None, :] + st[None, :, None] * d[:, None, :]
    ok = st[None, :] < (rr[:, None] - 0.05)
    fi = np.floor((pts[..., 0][ok] - X0) / FS).astype(int); fj = np.floor((pts[..., 1][ok] - Y0) / FS).astype(int)
    m = (fi >= 0) & (fi < NXF) & (fj >= 0) & (fj < NYF)
    fi, fj = fi[m], fj[m]
    hp = p_est[None, :] + (rr[hit, None] + 0.02) * d[hit]       # mark 2 cm past the return, inside the obstacle
    hi = np.floor((hp[:, 0] - X0) / FS).astype(int); hj = np.floor((hp[:, 1] - Y0) / FS).astype(int)
    m = (hi >= 0) & (hi < NXF) & (hj >= 0) & (hj < NYF)
    hset = set(zip(hi[m].tolist(), hj[m].tolist()))
    fset = set(zip(fi.tolist(), fj.tolist())) - hset
    was = L >= LOGODDS["occ"]
    for a, b in fset:
        L[a, b] = max(LOGODDS["lo"], L[a, b] + LOGODDS["miss"])
    for a, b in hset:
        L[a, b] = min(LOGODDS["hi"], L[a, b] + LOGODDS["hit"])
    return [(a, b) for a, b in hset if L[a, b] >= LOGODDS["occ"] and not was[a, b]]


def path_hits(xy_rem, cubes):
    """Smallest distance (m) from path points to the surfaces of the given cubes."""
    if not cubes or len(xy_rem) == 0:
        return np.inf
    cc = np.array([[XF[a], YF[b]] for a, b in cubes])
    dx = np.maximum(np.abs(xy_rem[:, None, 0] - cc[None, :, 0]) - FS / 2, 0)
    dy = np.maximum(np.abs(xy_rem[:, None, 1] - cc[None, :, 1]) - FS / 2, 0)
    return float(np.hypot(dx, dy).min())


def sensed_fields(st0, L, mode):
    """Clearance fields from the radar grid with the onboard 5 cm layer on top (sensed free clears, sensed
    occupied blocks). Returns (blocking field, field of everything not free, 20 cm state for the unknown cost)."""
    occ = L >= LOGODDS["occ"]; fr = L <= LOGODDS["free"]
    k5 = np.ones((5, 5), bool); k20 = np.ones((20, 20), bool)
    occ1 = np.kron(occ, k5); fr1 = np.kron(fr, k5) & ~occ1
    out = []
    for blocked in (((st0 != 0) if mode == "forbid" else (st0 == 1)), (st0 != 0)):
        fine = (np.kron(blocked, k20) & ~fr1) | occ1
        f = Field(np.zeros((NX, NY), bool))
        f.d = distance_transform_edt(~fine) * RES - RES * math.sqrt(2)
        f.d[0, :] = f.d[-1, :] = f.d[:, 0] = f.d[:, -1] = -1.0
        out.append(f)
    frac = fr.reshape(NX, 4, NY, 4).mean((1, 3))
    stc = np.where((frac >= 0.5) & (st0 == 2), 0, st0).astype(np.int8)
    return out[0], out[1], stc


def fly_sense(st0, goal_c, goal_r, mode, est_model, seed, T_end=60.0):
    dt = SENSE_DT
    rng = np.random.default_rng(seed)
    boxes = truth_boxes(); b2 = boxes[:, :, :2]
    layer = np.zeros((NXF, NYF))               # log-odds of the drone's own 5 cm occupancy layer
    pl, field, anyf = plan(st0, goal_c, goal_r, mode)
    res = dict(seed=seed, replans=0, outcome=None, arrive_t=None, contact_xy=None, min_gap=np.inf, final_d=None)
    if pl["status"] != "FOUND":
        res["outcome"] = "refused_at_start"; return res
    sd, xy, vp = reference(pl, anyf, 2.0, 1.0)
    pf = sx.PathFollower(sd, xy, vp, Z_FLY, look=0.08)
    q = EstQuad(VEH, N=1, dt=dt)
    p0 = np.array([[xy[0, 0], xy[0, 1], Z_FLY]]); q.reset(p=p0)
    est = Estimator(1, rng, est_model, p0)
    sig = np.zeros(1); every = int(round(1 / (SENSE["rate_hz"] * dt)))
    stopping, hold, t_stop = False, None, 0.0
    heading = math.atan2(xy[min(5, len(xy) - 1), 1] - xy[0, 1], xy[min(5, len(xy) - 1), 0] - xy[0, 0])
    track = []
    for k in range(int(T_end / dt)):
        t = k * dt
        pe, ve = est.pe, est.ve
        if stopping:          # v2 (22:09): brake along the current path (speed cap 0) instead of jumping to a hold point
            sig = pf.project(pe[:, :2], sig)
            P, V, A = pf.reference(pe, ve, sig, vcap=np.zeros(1))
        else:
            sig = pf.project(pe[:, :2], sig)
            P, V, A = pf.reference(pe, ve, sig)
            goal = np.array([[xy[-1, 0], xy[-1, 1], Z_FLY]])
            if sd[-1] - sig[0] < 0.5:
                P, V, A = goal, np.zeros((1, 3)), np.zeros((1, 3))
        pp = q.p.copy()
        q.step_est(P, V, A, pe, ve)
        est.update(q.p, q.v, pp)
        if k % 2 == 0:
            gap = float(c.gap_to_boxes(q.p, boxes, R_DRONE)[0]); res["min_gap"] = min(res["min_gap"], gap)
            dper = float(dist_person(q.p)[0]); spd = float(np.linalg.norm(q.v[0]))
            if gap < 0:
                res.update(outcome="contact", contact_xy=[round(float(q.p[0, 0]), 2), round(float(q.p[0, 1]), 2)],
                           final_d=dper, t_end=t); break
            if res["arrive_t"] is None and dper <= GOAL_R and spd < 2.0:
                res["arrive_t"] = round(t, 2)
            if not stopping and np.linalg.norm(est.pe[0, :2] - xy[-1]) < 0.05 and np.linalg.norm(est.ve[0]) < 0.2:
                res.update(final_d=dper, t_end=t); break
        if k % 50 == 0:
            track.append([round(float(q.p[0, 0]), 2), round(float(q.p[0, 1]), 2)])
        if k % every == 0:
            if not stopping:
                tx = np.interp(sig[0], sd, pf.tg[:, 0]); ty = np.interp(sig[0], sd, pf.tg[:, 1])
                heading = math.atan2(ty, tx)
            new = scan(layer, q.p[0, :2], est.pe[0, :2], heading, b2, rng)
            if new and not stopping:
                # v2 (22:09): the first 0.3 m ahead needs radius + 5 cm, the rest needs R_CLEAR (the replan start
                # may already sit closer than R_CLEAR to a wall; v1 re-triggered there and stalled at doors)
                i0 = min(int(np.searchsorted(sd, sig[0])), len(sd) - 1)
                rem = xy[i0::3]; srem = sd[i0::3] - sd[i0]
                nr = srem < 0.3
                if path_hits(rem[nr], new) < R_DRONE + 0.05 or path_hits(rem[~nr], new) < R_CLEAR:
                    stopping, hold, t_stop = True, est.pe.copy(), t
        if stopping and (np.linalg.norm(est.ve[0]) < 0.2 or t - t_stop > 1.5):
            res["replans"] += 1
            fb, anyf, stc = sensed_fields(st0, layer, mode)
            pl, field, _ = plan(stc, goal_c, goal_r, mode, field=fb, start=tuple(est.pe[0, :2]))
            if pl["status"] != "FOUND":
                res.update(outcome="refused_in_flight", reason=pl.get("reason"), final_d=float(dist_person(q.p)[0]), t_end=t)
                break
            sd, xy, vp = reference(pl, anyf, 2.0, 1.0)
            pf = sx.PathFollower(sd, xy, vp, Z_FLY, look=0.08); sig = np.zeros(1); stopping = False
    if res["outcome"] is None:
        if res.get("t_end") is None:
            res.update(outcome="timeout", final_d=float(dist_person(q.p)[0]))
        else:
            res["outcome"] = "success" if res["arrive_t"] is not None else "stopped_far"
    if res["outcome"] in ("contact",) or res["arrive_t"] is None:
        pass
    res["min_gap"] = round(res["min_gap"], 3)
    res["track"] = track if seed % 50 == 0 else None
    return res


def run_sense(case_i, N):
    name, mode, ek = SENSE_CASES[case_i]
    fn, sides, pmode = MAPS[name]
    m = np.load(os.path.join(OUT, fn))
    st, goal, info = three_state(m, sides, pmode)
    em = EST_SRC if ek == "source" else EST
    t0 = time.time(); rows = []
    for d in range(N):
        r = fly_sense(st, (goal["x"], goal["y"]), goal["radius_m"] + GOAL_R, mode, em, 5000 + 100 * case_i + d)
        rows.append(r)
        print(case_i, d, r["outcome"], r["arrive_t"], r["replans"], r["contact_xy"], round(time.time() - t0, 1), flush=True)
        json.dump(dict(case=dict(map=name, unknown=mode, drift=em["drift"], drift_status=em["status"]), rows=rows),
                  open(os.path.join(OUT, f"chain_sense_part{case_i}{SFX_M}.json"), "w"), default=float)     # after every draw
    json.dump(dict(case=dict(map=name, unknown=mode, drift=em["drift"], drift_status=em["status"]), rows=rows),
              open(os.path.join(OUT, f"chain_sense_part{case_i}{SFX_M}.json"), "w"), default=float)


def merge_sense():
    out = dict(created=time.strftime("%Y-%m-%d %H:%M"), sensor=SENSE, speeds="slow: 2 m/s cap, 1 m/s near non-free cubes",
               dt_s=SENSE_DT, success_rule="true centre within 0.5 m of true person box, speed < 2 m/s, no contact",
               realism=("the depth sensor is simulated by ray casting on the true wall and person boxes from the TRUE pose; "
                        "that is the sensor model. The drone places the returns with its ESTIMATED pose. Still taken from the "
                        "simulator: attitude and body rate in the controller, sensor heading along the path (yaw not modelled), "
                        "perfect ray returns apart from 2 cm range noise (no multipath, glass, smoke or dust), replan compute time zero"),
               version=("v2 (22:09): onboard layer on 5 cm cells, log-odds needs 2 net hits, brake along the path on a "
                        "new obstacle, replan from the estimated position when slower than 0.2 m/s or after 1.5 s. "
                        "v1 (20 cm cells, jump-to-hold stop) gave 0 deliveries in 80 partial draws (44 at margin 0.10 m, 36 at 0.15 m) (contacts and in-flight refusals)"),
               cases={})
    for i, sfx in [(i, sfx) for sfx in ("", "_margin0.15") for i in range(len(SENSE_CASES))]:
        fp = os.path.join(OUT, f"chain_sense_part{i}{sfx}.json")
        if not os.path.exists(fp):
            continue
        d = json.load(open(fp)); rows = d["rows"]; n = len(rows)
        oc = [r["outcome"] for r in rows]
        at = [r["arrive_t"] for r in rows if r["outcome"] == "success"]
        places = {}
        for r in rows:
            if r["contact_xy"]:
                kx = (round(r["contact_xy"][0] * 4) / 4, round(r["contact_xy"][1] * 4) / 4); places[kx] = places.get(kx, 0) + 1
        key = f"{d['case']['map']}, unknown {d['case']['unknown']}, drift {d['case']['drift'] * 100:.1f} %, margin {'0.15' if sfx else '0.10'} m"
        ok = [r for r in rows if r["arrive_t"] is not None and r["outcome"] != "contact"]      # the success rule
        at = [r["arrive_t"] for r in ok]
        out["cases"][key] = dict(case=d["case"], n=n, delivered=len(ok),
                                 delivered_note="arrived within 0.5 m of the true person below 2 m/s and never touched anything; "
                                                "includes flights that later refused or timed out while hovering there",
                                 success_clean_stop=oc.count("success"), contact=oc.count("contact"),
                                 refused_at_start=oc.count("refused_at_start"), refused_in_flight=oc.count("refused_in_flight"),
                                 timeout=oc.count("timeout"), stopped_far=oc.count("stopped_far"),
                                 arrived_then_contact=sum(1 for r in rows if r["outcome"] == "contact" and r["arrive_t"] is not None),
                                 contacts_at_person=sum(1 for r in rows if r["contact_xy"] and r["final_d"] is not None and r["final_d"] < 0.2),
                                 median_arrival_s=round(float(np.median(at)), 2) if at else None,
                                 replans_median=float(np.median([r["replans"] for r in rows])),
                                 replans_max=int(max(r["replans"] for r in rows)),
                                 contact_places_m=[dict(x=a, y=b, n=v) for (a, b), v in sorted(places.items(), key=lambda t: -t[1])],
                                 min_gap_true_m_median=round(float(np.median([r["min_gap"] for r in rows])), 3), rows=rows)
        print(key, {k: v for k, v in out["cases"][key].items() if k not in ("rows", "case")}, flush=True)
    json.dump(out, open(os.path.join(OUT, "chain_sense.json"), "w"), indent=1, default=float)



if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "check":
        check()
    elif cmd == "lowdb":
        lowdb_sensitivity()
    elif cmd == "sense":
        run_sense(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 50)
    elif cmd == "sense_merge":
        merge_sense()
    else:
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 50)
