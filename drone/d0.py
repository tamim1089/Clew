"""D0: paper numbers for the 8.6 baseline and the 21.00 recommended vehicle.

Run: python3 drone/d0.py  ->  results/drone/d0.json and a printed table.
Every number is MODELLED from the formulas in plan 8.4, 21.1 and 21.2 unless marked.
"""
import math
import numpy as np
import common as c

G = c.G
T_SWITCH_IN, T_SWITCH_OUT = 0.06, 0.20   # time lost per speed-up-to-brake switch (s): 21.1 est. 60 ms indoors;
                                          # outdoors a ~135 deg pitch reversal, 21.1: 157 deg takes 207 ms
T_REACT = {10: 0.17, 33: 0.20}            # delay + force re-point before braking (s), 21.1 (88 deg 173 ms, 157 deg 207 ms)
A_PLAN = 30.0                              # plan section 7 braking/turning acceleration (m/s2)
R_CORNER = 0.5                             # corner radius (m), plan section 7 and 21.1 door turn
V_IN_CAP = 12.0                            # indoor speed cap (m/s), choice inside the 10-15 range of 21.00
V_DOOR = {"doors_3mps_21.10": 3.0, "doors_8mps_21.7": 8.0}


def accel_dir(n, uz, plain=True):
    """Best acceleration (in g) along a unit direction with upward part uz (21.2 formula).
    plain=True: thrust cannot point below the horizon (plain quadrotor)."""
    a = -uz + math.sqrt(uz ** 2 + n ** 2 - 1)
    if plain and uz < 0:
        a = min(a, 1.0 / abs(uz))      # thrust horizontal at most: net down part is gravity only
    return a


def stop_distance(v, v0):
    """Distance from the stop command to rest: reaction time at speed, then full braking with drag."""
    d = v0 * T_REACT[int(v0)]
    s, dt = v0, 1e-4
    while s > 0:
        a = c.a_horiz_max(v, s, braking=True)
        d += s * dt; s -= a * dt
    return d


def dash_to(v, vmax=33.0):
    """Time and distance to reach vmax from rest with drag (level flight)."""
    s, x, t, dt = 0.0, 0.0, 0.0, 1e-4
    while s < vmax:
        a = c.a_horiz_max(v, s)
        if a <= 0:
            return None, None
        s += a * dt; x += s * dt; t += dt
    return t, x


def count_switches(v):
    dv = np.sign(np.diff(v)); dv = dv[dv != 0]
    return int(np.sum((dv[:-1] > 0) & (dv[1:] < 0)))


def mission(v, s, xy, kap, doors, v_door, physics=True):
    """Outside dash + indoor path. Returns time (s) with switch penalties, and pieces."""
    vlim = np.full(len(s), V_IN_CAP)
    outside = xy[:, 1] < -0.5
    vlim[outside] = 33.0
    with np.errstate(divide="ignore"):
        vlim = np.minimum(vlim, np.where(kap > 0, np.sqrt(A_PLAN / np.maximum(kap, 1e-9)), 1e9))
    for d in doors:
        near = np.hypot(xy[:, 0] - d[0], xy[:, 1] - d[1]) < 0.5
        vlim[near] = np.minimum(vlim[near], v_door)
    if physics:
        acc = lambda u: c.a_horiz_max(v, u)
        brk = lambda u: c.a_horiz_max(v, u, braking=True)
    else:
        acc = brk = lambda u: A_PLAN
    vp = c.speed_profile(s, vlim, acc, brk)
    t = c.profile_time(s, vp)
    sw = count_switches(vp)
    # the first switch happens outside (big pitch reversal), the rest indoors
    pen = (T_SWITCH_OUT + max(sw - 1, 0) * T_SWITCH_IN) if sw else 0.0
    t_out = c.profile_time(s[outside | (np.arange(len(s)) == 0)], vp[outside | (np.arange(len(s)) == 0)])
    return dict(time_s=round(t + pen, 2), time_no_switch_s=round(t, 2), switches=sw,
                switch_penalty_s=round(pen, 2), peak_mps=round(float(vp.max()), 1),
                outside_s=round(t_out, 2)), vp


def worked_82(v, physics):
    """Plan 8.2 worked example: 60 m outside, then 4 straight 8 m legs with 3 corners inside."""
    poly = [(0, -60), (0, 0), (0, 8), (8, 8), (8, 16), (16, 16)]
    # first leg inside is 0 -> 8; outside is y<0. Corners 90 deg, radius 0.5 m.
    s, xy, kap = c.round_corners(poly, r_max=R_CORNER)
    xy = xy.copy()
    vlim = np.where(xy[:, 1] < -0.5, 33.0, 15.0)
    vlim[np.abs(xy[:, 1]) < 0.3] = np.minimum(vlim[np.abs(xy[:, 1]) < 0.3], 5.0)   # pass the opening at 5 m/s (8.2)
    vlim = np.minimum(vlim, np.where(kap > 0, np.sqrt(A_PLAN / np.maximum(kap, 1e-9)), 1e9))
    if physics:
        acc = lambda u: c.a_horiz_max(v, u); brk = lambda u: c.a_horiz_max(v, u, braking=True)
    else:
        acc = brk = lambda u: A_PLAN
    vp = c.speed_profile(s, vlim, acc, brk)
    sw = count_switches(vp)
    pen = (T_SWITCH_OUT + max(sw - 1, 0) * T_SWITCH_IN) if sw else 0.0
    return round(c.profile_time(s, vp) + pen, 2)


def main():
    bld = c.load_building()
    raw, poly, grid = c.plan_building_path(bld)
    poly = [(2.5, -43.0)] + poly           # 40 m outside dash ends at (2.5, -3), then the indoor path
    s, xy, kap = c.round_corners(poly, r_max=R_CORNER)
    doors = c.door_centres(bld, 1.2)
    out = {"choices": {"T_react_s": T_REACT, "t_switch_in_s": T_SWITCH_IN, "t_switch_out_s": T_SWITCH_OUT,
                       "a_plan_mps2": A_PLAN, "corner_radius_m": R_CORNER, "indoor_cap_mps": V_IN_CAP,
                       "path": "40 m dash from (2.5,-43) + A* on TRUE map (inflate 0.25 m), planned on true map, not the E6 map",
                       "path_length_m": round(float(s[-1]), 2)},
           "vehicles": {}}
    for name, v in c.VEHICLES.items():
        n = c.n_of(v); W = v["m"] * G
        t33, x33 = dash_to(v)
        D33 = c.drag(v, 33.0)
        r = dict(
            mass_kg=v["m"], payload_kg=v["payload"], T_max_N=round(v["T_max"], 1), TWR_loaded=round(n, 2),
            TWR_empty=round(v["T_max"] / ((v["m"] - v["payload"]) * G), 2),
            accel_g=dict(up=round(n - 1, 2), up45=round(accel_dir(n, math.sqrt(.5)), 2),
                         sideways=round(math.sqrt(n * n - 1), 2), down45_plain=round(accel_dir(n, -math.sqrt(.5)), 2),
                         down_plain=1.0),
            top_speed_mps=round(c.v_top(v), 1),
            at_33mps=dict(drag_N=round(D33, 1), tilt_deg=round(math.degrees(math.atan2(D33, W)), 1),
                          thrust_needed_N=round(math.hypot(W, D33), 1),
                          thrust_share=round(math.hypot(W, D33) / v["T_max"], 2)),
            to_33mps=dict(time_s=round(t33, 2), dist_m=round(x33, 1)),
            to_100kmh_s=round(dash_to(v, 27.78)[0], 2),   # Agilicious measured 1.01 s (plan 3, 8.4)
            stop_from_10=dict(model_m=round(stop_distance(v, 10.0), 2),
                              plan_3g_m=round(10 ** 2 / (2 * A_PLAN), 2)),
            stop_from_33=dict(model_m=round(stop_distance(v, 33.0), 1),
                              plan_3g_m=round(33 ** 2 / (2 * A_PLAN), 1)),
            worked_8_2=dict(plan_rule_s=worked_82(v, False), physics_s=worked_82(v, True), plan_text_s=7.0),
            building_mission={},
        )
        for dk, vd in V_DOOR.items():
            m_plan, _ = mission(v, s, xy, kap, doors, vd, physics=False)
            m_phys, vp = mission(v, s, xy, kap, doors, vd, physics=True)
            r["building_mission"][dk] = dict(plan_rule=m_plan, physics=m_phys)
        out["vehicles"][name] = r
    c.save_json("d0.json", out)
    # printed table
    print(f"path length {out['choices']['path_length_m']} m (40 m outside + indoor)")
    hdr = ["", *out["vehicles"].keys()]
    rows = [
        ("mass kg", lambda r: r["mass_kg"]), ("TWR loaded", lambda r: r["TWR_loaded"]),
        ("up / side / down g", lambda r: f'{r["accel_g"]["up"]} / {r["accel_g"]["sideways"]} / 1.0'),
        ("top speed m/s", lambda r: r["top_speed_mps"]),
        ("tilt at 33 m/s deg", lambda r: r["at_33mps"]["tilt_deg"]),
        ("0-33 m/s s, m", lambda r: f'{r["to_33mps"]["time_s"]}, {r["to_33mps"]["dist_m"]}'),
        ("0-100 km/h s (Agil. 1.01)", lambda r: r["to_100kmh_s"]),
        ("stop 10 m/s m (model/3g)", lambda r: f'{r["stop_from_10"]["model_m"]} / {r["stop_from_10"]["plan_3g_m"]}'),
        ("stop 33 m/s m (model/3g)", lambda r: f'{r["stop_from_33"]["model_m"]} / {r["stop_from_33"]["plan_3g_m"]}'),
        ("8.2 example s (rule/phys)", lambda r: f'{r["worked_8_2"]["plan_rule_s"]} / {r["worked_8_2"]["physics_s"]}'),
        ("building, doors 3 m/s", lambda r: f'{r["building_mission"]["doors_3mps_21.10"]["plan_rule"]["time_s"]} / {r["building_mission"]["doors_3mps_21.10"]["physics"]["time_s"]}'),
        ("building, doors 8 m/s", lambda r: f'{r["building_mission"]["doors_8mps_21.7"]["plan_rule"]["time_s"]} / {r["building_mission"]["doors_8mps_21.7"]["physics"]["time_s"]}'),
    ]
    print(" | ".join(hdr))
    for lab, f in rows:
        print(lab, "|", " | ".join(str(f(r)) for r in out["vehicles"].values()))


if __name__ == "__main__":
    main()
