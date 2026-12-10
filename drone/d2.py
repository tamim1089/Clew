"""D2: fly the indoor path through the fake building with the 6-DoF model.

Run: python3 drone/d2.py  ->  results/drone/d2.json, results/drone/d2.png
Path: results/e6/path.json "waypoints" if it exists, else A* on the TRUE building
(labelled "planned on true map, not the E6 map"). A 40 m outside dash is added in front.
"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import common as c
import sixdof as sx

Z = 1.2
MARGIN = 0.60                   # share of ideal level-flight acceleration used by the reference (D1 test)
A_IN = 12.0                     # acceleration cap below the indoor speed cap (m/s2), guess
LOOK = 0.08                     # curvature look-ahead (s)
A_LAT = 15.0                    # corner acceleration (m/s2). Plan section 7 says 30; 30 gave 0.35 m deviation and wall contact (sweep in LOG.md)
R_CORNER = 0.5                  # corner radius (m), plan section 7
V_IN_CAP = 12.0                 # indoor cap (m/s), choice in 10-15 (21.00)
DOOR_CASES = {"doors_3mps_21.10": 3.0, "doors_5mps": 5.0, "doors_8mps_21.7": 8.0}
START_OUT = (2.5, -43.0)


# path cases: the E6 path file if present (it is planned on the TRUE map with 0.3 m inflation, see its picked_note),
# and my own A* path on the true map with 0.33 m inflation for comparison
PATH_CASES = {"e6_path": dict(inflate=None, allow_e6=True), "own_astar_inflate_0.33": dict(inflate=0.33, allow_e6=False)}


def a_plan(veh, u, braking=False):
    """Planned acceleration: MARGIN of the vehicle limit, and at most A_IN below the indoor cap,
    because speed changes between doors 1-2 m apart are faster than the ~150 ms force swing."""
    a = MARGIN * c.a_horiz_max(veh, u, braking=braking)
    return min(a, A_IN) if u <= V_IN_CAP + 1e-6 else a


def get_path(bld, inflate=0.33, allow_e6=True):
    p = os.path.join(c.ROOT, "results", "e6", "path.json")
    if allow_e6 and os.path.exists(p):
        d = json.load(open(p))
        wp = [tuple(w[:2]) for w in d["waypoints"]]
        src = "E6 map path (results/e6/path.json)"
    else:
        _, wp, _ = c.plan_building_path(bld, inflate=inflate)
        src = f"planned on true map, not the E6 map (A* 10 cm grid, inflate {inflate} m)"
    if wp[0][1] > START_OUT[1] + 1:
        wp = [START_OUT] + [tuple(w) for w in wp]
    return wp, src


def build_reference(veh, wp, doors, v_door, dt):
    s, xy, kap = c.round_corners(wp, r_max=R_CORNER)
    vlim = np.where(xy[:, 1] < -0.5, 33.0, V_IN_CAP)
    vlim = np.minimum(vlim, np.where(kap > 0, np.sqrt(A_LAT / np.maximum(kap, 1e-9)), 1e9))
    for d in doors:
        near = np.hypot(xy[:, 0] - d[0], xy[:, 1] - d[1]) < 0.5
        vlim[near] = np.minimum(vlim[near], v_door)
    vp = c.speed_profile(s, vlim, lambda u: a_plan(veh, u), lambda u: a_plan(veh, u, True), v0=1.0)   # 1 m/s so the follower starts
    t, st, vt, at = c.time_param(s, vp, dt)
    t, st, vt, at = c.smooth_timing(t, st, 0.15)
    P, V, A = sx.path_reference(t, st, vt, at, s, xy, kap, Z)
    k0 = int(np.argmax(st > st[0] + 1e-3))
    return s, xy, vp, t, P, V, A, k0 * dt


def fly_follow(veh, s, xy, vp, dt, T_end=12.0, look=0.08):
    """Path-following flight (see sixdof.PathFollower). Stops when the end is reached and speed < 0.3 m/s."""
    pf = sx.PathFollower(s, xy, vp, Z, look=look)
    q = sx.Quad(veh, N=1, dt=dt)
    q.reset(p=[[xy[0, 0], xy[0, 1], Z]])
    sig = np.zeros(1); X = []; R = []
    goal = np.array([[xy[-1, 0], xy[-1, 1], Z]]); zero = np.zeros((1, 3))
    for k in range(int(T_end / dt)):
        sig = pf.project(q.p[:, :2], sig)
        if s[-1] - sig[0] < 0.5:          # goal capture: hold the end point (speed preview reads 0 near the end)
            P, V, A = goal, zero, zero
        else:
            P, V, A = pf.reference(q.p, q.v, sig)
        q.step(P, V, A)
        X.append([*q.p[0], *q.v[0]]); R.append(P[0] if s[-1] - sig[0] >= 0.5 else
                                               np.r_[np.interp(sig, s, xy[:, 0]), np.interp(sig, s, xy[:, 1]), Z])
        if np.linalg.norm(q.p[0] - goal[0]) < 0.05 and np.linalg.norm(q.v[0]) < 0.2:
            break
    return np.array(R), np.array(X), q.radius


def fly(veh, P, V, A, dt, hold=1.0):
    n_hold = int(hold / dt)
    P = np.vstack([P, np.repeat(P[-1:], n_hold, 0)])
    V = np.vstack([V, np.zeros((n_hold, 3))]); A = np.vstack([A, np.zeros((n_hold, 3))])
    q = sx.Quad(veh, N=1, dt=dt)
    q.reset(p=[P[0]])
    X = np.zeros((len(P), 6))
    for k in range(len(P)):
        q.step(P[k:k + 1], V[k:k + 1], A[k:k + 1])
        X[k] = [*q.p[0], *q.v[0]]
    return P, X, q.radius


def main():
    dt = 5e-4
    bld = c.load_building()
    veh = c.VEHICLES["recommended_21.00"]
    doors = c.door_centres(bld, Z)
    boxes = c.boxes_at_z(bld, Z)
    out = {"vehicle": "recommended_21.00", "paths": {},
           "choices": dict(margin=MARGIN, a_lat=A_LAT, a_indoor_cap=A_IN, r_corner=R_CORNER, indoor_cap=V_IN_CAP, drone_radius_m=veh["radius"], look_curvature_s=LOOK, look_speed_s=0.15, arrival="within 0.3 m of goal and under 2 m/s", door_zone="0.5 m around each door centre"),
           "cases": {}}
    fig = plt.figure(figsize=(14, 6))
    axm = fig.add_axes([0.04, 0.08, 0.55, 0.86]); axv = fig.add_axes([0.66, 0.55, 0.32, 0.38])
    axg = fig.add_axes([0.66, 0.08, 0.32, 0.36])
    for b in boxes:
        axm.add_patch(Rectangle(b[0][:2], *(b[1][:2] - b[0][:2]), color="0.35"))
    p1 = bld["people"][0]["box"]
    axm.add_patch(Rectangle((p1[0], p1[2]), p1[1] - p1[0], p1[3] - p1[2], color="tab:green"))
    axm.text(p1[1] + 0.1, p1[3], "P1", color="tab:green")
    styles = {"e6_path": "-", "own_astar_inflate_0.33": ":"}
    plot_cases = {"e6_path__doors_3mps_21.10", "e6_path__doors_8mps_21.7", "own_astar_inflate_0.33__doors_3mps_21.10"}
    for pname, pc in PATH_CASES.items():
      wp, src = get_path(bld, pc["inflate"] or 0.33, allow_e6=pc["allow_e6"])
      if pname == "e6_path" and not src.startswith("E6"):
          continue
      goal = np.array([*wp[-1], Z])
      out["paths"][pname] = dict(source=src, waypoints=[list(map(float, w)) for w in wp])
      for dname, vd in DOOR_CASES.items():
        name = f"{pname}__{dname}"
        s, xy, vp, t, P, V, A, t0 = build_reference(veh, wp, doors, vd, dt)
        P, X, rad = fly_follow(veh, s, xy, vp, dt, look=LOOK)
        Pf = P; t0 = 0.0
        tt = np.arange(len(Pf)) * dt
        dist_goal = np.linalg.norm(X[:, :3] - goal, axis=1); spd = np.linalg.norm(X[:, 3:], axis=1)
        arrived = np.where((dist_goal < 0.3) & (spd < 2.0))[0]      # handover rule: under 2 m/s near the person (21.00, 21.9)
        t_arr = float(arrived[0] * dt - t0) if len(arrived) else None
        inside = X[:, 1] > -1.0
        gaps = c.gap_to_boxes(X[inside, :3], boxes, rad)
        gaps_ref = c.gap_to_boxes(np.c_[xy, np.full(len(xy), Z)], boxes, rad)
        err = np.linalg.norm(X[:, :3] - P, axis=1)          # cross-track (reference = nearest path point)
        k_out = np.argmax(X[:, 1] > 0.0)
        out["cases"][name] = dict(
            door_speed_mps=vd, path_length_m=round(float(s[-1]), 2), reference_time_s=round(c.profile_time(s, vp), 2),
            mission_time_s=t_arr and round(t_arr, 2), time_at_front_door_s=round(float(k_out * dt - t0), 2),
            indoor_time_s=t_arr and round(t_arr - (k_out * dt - t0), 2),
            peak_speed_outside_mps=round(float(spd[X[:, 1] < -1].max()), 1),
            peak_speed_inside_mps=round(float(spd[X[:, 1] > 0.2].max()), 1),
            min_gap_flown_m=round(float(gaps.min()), 3), min_gap_reference_m=round(float(gaps_ref.min()), 3),
            contact=bool(gaps.min() < 0), track_err_rms_m=round(float(np.sqrt((err[X[:, 1] > -1] ** 2).mean())), 3),
            track_err_max_m=round(float(err[X[:, 1] > -1].max()), 3), tracking="path following, curvature look-ahead %.2f s, speed look-ahead 0.15 s" % LOOK)
        gi = c.gap_to_boxes(X[:, :3], boxes, rad)
        q = slice(None, None, 20)                                     # every 10 ms
        out["cases"][name]["series_every_10ms"] = dict(
            t_s=np.round(tt[q], 3).tolist(), x_m=np.round(X[q, 0], 3).tolist(), y_m=np.round(X[q, 1], 3).tolist(),
            z_m=np.round(X[q, 2], 3).tolist(), speed_mps=np.round(spd[q], 3).tolist(),
            gap_to_true_walls_m=np.round(gi[q], 3).tolist())
        qs = slice(None, None, max(1, len(s) // 600))
        out["cases"][name]["plan"] = dict(s_m=np.round(s[qs], 3).tolist(), x_m=np.round(xy[qs, 0], 3).tolist(),
                                          y_m=np.round(xy[qs, 1], 3).tolist(), planned_speed_mps=np.round(vp[qs], 3).tolist())
        tag = "E6 path" if pname == "e6_path" else "own A* path"
        lab = f"{tag}, doors {vd:.0f} m/s: " + (f"{t_arr:.2f} s" if t_arr else "no arrival") + (", CONTACT" if gaps.min() < 0 else "")
        m_in = X[:, 1] > -3.5
        if name not in plot_cases:
            continue
        axm.plot(X[m_in, 0], X[m_in, 1], lw=1.3, ls=styles[pname], label=lab)
        axv.plot(tt, spd, lw=1, label=lab)
        axg.plot(tt, np.minimum(gi, 1.0), lw=1, label=lab)
        if pname == "e6_path" and dname == "doors_3mps_21.10":
            axm.plot(*np.array(wp)[1:].T, "k+", ms=8, label="E6 path corners")
    axm.set(xlim=(-0.8, 12.8), ylim=(-3.5, 8.7), aspect="equal", xlabel="x (m)", ylabel="y (m)",
            title=f"D2 top view at z = {Z} m (grey: true walls)")
    axm.legend(loc="lower right", fontsize=8)
    axv.set(xlabel="time (s)", ylabel="speed (m/s)", title="speed, 40 m dash then indoors"); axv.grid(alpha=.3)
    axv.legend(fontsize=8)
    axg.set(xlabel="time (s)", ylabel="gap to nearest true wall (m, capped at 1)", title="clearance (drone radius 0.15 m)")
    axg.axhline(0, color="r", lw=0.8); axg.grid(alpha=.3)
    fig.savefig(os.path.join(c.RES, "d2.png"), dpi=110)
    out["walls_true_z1.2"] = [[list(map(float, b[0][:2])), list(map(float, b[1][:2]))] for b in boxes]
    c.save_json("d2.json", out)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("series_every_10ms", "plan")} for k, v in out["cases"].items()}, indent=1))


if __name__ == "__main__":
    main()
