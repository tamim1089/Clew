"""D3: map-error Monte Carlo on the D2 course. Tilt-only vs canted rotors vs CO2 gas kicks.

Run: python3 drone/d3.py  ->  results/drone/d3.json, results/drone/d3.png

Each run: one of the two interior doors on the path is really 0.30 m off along its wall
(random door, random side). The drone detects the true door when its distance to the door
centre drops below R (random 1.5 to 4.0 m), acts after a latency (random 20 to 60 ms), then
shifts its path by the error and caps speed at 3 m/s through the door (21.10 rule), braking at
the D2 indoor rate (12 m/s2). Path: my own A* path on the true map (0.33 m inflation). Planned speeds are scaled by a random 0.8 to 1.0. Contact = the 0.15 m radius
sphere touches a true wall. Numbers are MODELLED; the ranges are GUESSES within 21.3 and 21.6.
"""
import json, math, os
import multiprocessing as mp
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import common as c
import sixdof as sx
import d2

N_RUNS = 300
DT = 5e-4
Z = 1.2
SHIFT = 0.30
V_DOOR_SAFE = 3.0
DOOR_ZONE = 0.6                 # half-length of the slow zone and of the shifted path piece (m)
RAMP = 1.0                      # path shift ramps in over this length before the zone (m)
SEED = 7

VARIANTS = {
    "control_no_map_error": None,                         # control: door where the map says; course flyable?
    "map_trusted_no_dodge": None,                         # baseline: never reacts
    "tilt_only": dict(kind="none", F_max=0.0, tau=0.01, delay=0.0, impulse=np.inf, thrust_eff=1.0, extra_mass=0.0),
    # 15 deg canted hexarotor: 0.15 g instant sideways (21.00, 21.3), 27 ms to half force (21.3) -> tau 39 ms,
    # lift x cos 15, +70 g (21.3 est.). Same total installed thrust as the quad (choice).
    "canted_15deg": dict(kind="canted", F_max=None, tau=0.039, delay=0.0, impulse=np.inf,
                         thrust_eff=math.cos(math.radians(15)), extra_mass=0.070),
    # CO2 pod: about 9 N per nozzle (21.3), force in 2 to 5 ms (valve ~1 ms + 1.5 ms rise), 12 g cartridge
    # ~7 N s (8.5, 21.3), +55 g (21.3 est. 40-70 g). Fires only while a dodge is active.
    "co2_gas": dict(kind="gas", F_max=9.0, tau=0.0015, delay=0.001, impulse=7.0, thrust_eff=1.0, extra_mass=0.055),
}


def door_crossings(s, xy, bld):
    """Arc length where the path crosses each interior door it uses, with wall name and along-wall axis."""
    out = []
    for w in bld["walls"]:
        if w["name"] not in ("g_y3.5", "g_y5.0"):
            continue
        for a, b in w["doors"]:
            yy = xy[:, 1] - w["at"]
            idx = np.where(np.sign(yy[:-1]) != np.sign(yy[1:]))[0]
            for i in idx:
                if a - 0.2 <= xy[i, 0] <= b + 0.2:
                    out.append(dict(wall=w["name"], s=float(s[i]), x=float(xy[i, 0]), door=(a, b)))
    return out


def run_variant(name, lat, base, rng_state):
    rng = np.random.default_rng(rng_state)
    veh = c.VEHICLES["recommended_21.00"]
    s, xy, vprof, tangent, kappa, crossings, boxes_static, wall_boxes = base
    N = N_RUNS
    k_door = rng.integers(0, len(crossings), N)
    sign = rng.choice([-1.0, 1.0], N)
    R_det = rng.uniform(1.5, 4.0, N)
    lat_t = rng.uniform(0.020, 0.060, N)
    scale = rng.uniform(0.8, 1.0, N)
    s_door = np.array([crossings[k]["s"] for k in k_door])
    door_xy = np.array([[crossings[k]["x"], 3.5 if crossings[k]["wall"] == "g_y3.5" else 5.0] for k in k_door])
    delta = SHIFT * sign                                        # true door offset along x (both walls run along x)
    if name == "control_no_map_error":
        delta = np.zeros(N)
    if lat is not None and lat["kind"] == "canted":
        lat = dict(lat); lat["F_max"] = 0.15 * (veh["m"] + lat["extra_mass"]) * c.G
    q = sx.Quad(veh, N=N, dt=DT, lat=lat)
    p0 = np.c_[np.full(N, xy[0, 0]), np.full(N, xy[0, 1]), np.full(N, Z)]
    q.reset(p=p0)
    pf = sx.PathFollower(s, xy, vprof, Z, look=0.08)
    sig = np.zeros(N)
    detected = np.zeros(N, bool); t_det = np.full(N, np.nan); active = np.zeros(N, bool)
    acc_b = d2.a_plan(veh, 5.0, True)
    min_gap = np.full(N, np.inf); contact = np.zeros(N, bool)
    on_wall = {wn: np.array([crossings[kk]["wall"] == wn for kk in k_door]) for wn in wall_boxes}
    t_cross = np.full(N, np.nan)
    c_xy = np.full((N, 2), np.nan); c_ds = np.full(N, np.nan)        # where the first contact happened
    reacts = name not in ("map_trusted_no_dodge", "control_no_map_error")
    s_stop = max(cr["s"] for cr in crossings) + 1.0          # stop 1 m past the last door; the goal is not needed
    nsteps = int(8.0 / DT)
    for k in range(nsteps):
        t = k * DT
        # project onto the SHIFTED path: take the current shift off first, otherwise the follower
        # chases its own offset along a diagonal leg (first run: tilt-only touched walls in 99% of runs)
        sh0 = np.where(active, delta * np.clip((DOOR_ZONE + RAMP - np.abs(sig - s_door)) / RAMP, 0, 1), 0.0)
        sig = pf.project(q.p[:, :2] - np.c_[sh0, np.zeros(N)], sig)
        if reacts:      # detection on the true door, then latency
            dist_door = np.hypot(q.p[:, 0] - door_xy[:, 0], q.p[:, 1] - door_xy[:, 1])
            newly = (~detected) & (dist_door < R_det) & (sig < s_door)
            t_det[newly] = t; detected |= newly
            active = detected & (t >= t_det + lat_t)
        # speed cap: random scale always; after reaction, brake to 3 m/s through the door zone
        vcap = np.interp(sig, s, vprof) * scale
        ahead = s_door - DOOR_ZONE - sig
        v_allow = np.where(ahead > 0, np.sqrt(V_DOOR_SAFE ** 2 + 2 * acc_b * np.maximum(ahead, 0)), V_DOOR_SAFE)
        vcap = np.where(active & (sig < s_door + DOOR_ZONE), np.minimum(vcap, v_allow), vcap)
        vcap = np.maximum(vcap, 0.3)
        P, V, A = pf.reference(q.p, q.v, sig, vcap=vcap)
        # after reaction the path is shifted by the door error near the door
        d_s = np.abs(sig - s_door)
        wgt = np.clip((DOOR_ZONE + RAMP - d_s) / RAMP, 0, 1)
        P[:, 0] += np.where(active, delta * wgt, 0.0)
        q.step(P, V, A, gas_on=active & (sig < s_door + DOOR_ZONE))
        newc = np.isnan(t_cross) & (sig >= s_door); t_cross[newc] = t
        if k % 4 == 0:
            g = c.gap_to_boxes(q.p, boxes_static, q.radius)
            for wname, wb in wall_boxes.items():
                shift_x = np.where(on_wall[wname], delta, 0.0)
                off = np.c_[shift_x, np.zeros(N), np.zeros(N)][:, None, :]
                mn = wb[None, :, 0, :] + off; mx = wb[None, :, 1, :] + off
                pp = q.p[:, None, :]
                dd = np.maximum(np.maximum(mn - pp, 0), pp - mx)
                g = np.minimum(g, np.sqrt((dd ** 2).sum(-1)).min(1) - q.radius)
            first = (g < 0) & ~contact
            c_xy[first] = q.p[first, :2]; c_ds[first] = sig[first] - s_door[first]
            min_gap = np.minimum(min_gap, g); contact |= g < 0
        if np.all(sig >= s_stop):
            break
    warn = np.where(detected, (t_cross - t_det - lat_t), np.nan)        # time from reaction to door crossing
    res = dict(runs=N, contacts=int(contact.sum()), contact_rate=round(float(contact.mean()), 3),
               min_gap_median_m=round(float(np.median(min_gap)), 3),
               warning_lt_250ms_share=round(float(np.nanmean(warn < 0.25)), 3) if np.isfinite(warn).any() else None,
               gas_used_Ns_mean=round(float(q.imp.mean()), 2) if lat is not None and lat["kind"] == "gas" else None)
    per_run = dict(contact=contact.tolist(), min_gap=np.round(min_gap, 3).tolist(),
                   warn=np.round(np.nan_to_num(warn, nan=-1), 3).tolist(), k_door=k_door.tolist(), sign=sign.tolist(),
                   R=np.round(R_det, 2).tolist(), scale=np.round(scale, 3).tolist(),
                   contact_xy=np.round(np.nan_to_num(c_xy, nan=-99), 2).tolist(),
                   contact_s_past_door_m=np.round(np.nan_to_num(c_ds, nan=-99), 2).tolist())
    return res, per_run


BASES = {}


def _job(job):
    case, vn = job
    res, per = run_variant(vn, VARIANTS[vn], BASES[case], SEED)
    return case, vn, res, per


def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n; d = 1 + z * z / n
    ctr = (p + z * z / (2 * n)) / d; half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(max(0, ctr - half), 3), round(min(1, ctr + half), 3))


def main():
    bld = c.load_building()
    veh = c.VEHICLES["recommended_21.00"]
    # choice: own A* path (true map, 0.33 m inflation). The E6 path grazes a wall by 1 cm even with no
    # map error (D2), which would mix two effects in the contact rate.
    wp, src = d2.get_path(bld, 0.33, allow_e6=False)
    wp = [w for w in wp if w[1] > -10]          # indoor course only: start 3 m outside the front door, at rest
    doors = c.door_centres(bld, Z)
    out = {"path_source": src, "choices": dict(runs=N_RUNS, shift_m=SHIFT, R_detect_m=[1.5, 4.0], latency_s=[0.02, 0.06],
                                               speed_scale=[0.8, 1.0], door_speed_after_detect=V_DOOR_SAFE, seed=SEED),
           "cases": {}}
    boxes_all = [b for b in bld["boxes"] if b["min"][2] <= Z <= b["max"][2]]
    boxes_static = np.array([[b["min"], b["max"]] for b in boxes_all if b["name"] not in ("g_y3.5", "g_y5.0")])
    wall_boxes = {wn: np.array([[b["min"], b["max"]] for b in boxes_all if b["name"] == wn]) for wn in ("g_y3.5", "g_y5.0")}
    for case, vd in {"doors_3mps_21.10": 3.0, "doors_5mps": 5.0}.items():
        s, xy, kap = c.round_corners(wp, r_max=d2.R_CORNER)
        vlim = np.full(len(s), d2.V_IN_CAP)
        vlim = np.minimum(vlim, np.where(kap > 0, np.sqrt(d2.A_LAT / np.maximum(kap, 1e-9)), 1e9))
        for d in doors:
            near = np.hypot(xy[:, 0] - d[0], xy[:, 1] - d[1]) < 0.5
            vlim[near] = np.minimum(vlim[near], vd)
        # governor profile: no start constraint (the governor itself speeds up from rest)
        vprof = c.speed_profile(s, vlim, lambda u: d2.a_plan(veh, u), lambda u: d2.a_plan(veh, u, True), v0=1.0)
        tg = np.c_[np.gradient(xy[:, 0], s), np.gradient(xy[:, 1], s)]
        tg /= np.linalg.norm(tg, axis=1, keepdims=True)
        hd = np.unwrap(np.arctan2(tg[:, 1], tg[:, 0])); kappa = np.gradient(hd, s)
        crossings = door_crossings(s, xy, bld)
        base = (s, xy, vprof, tg, kappa, crossings, boxes_static, wall_boxes)
        out["cases"][case] = {"door_crossings": crossings, "variants": {}}
        BASES[case] = base
    jobs = [(case, vn) for case in out["cases"] for vn in VARIANTS]
    with mp.get_context("fork").Pool(4) as pool:                # one process per (door case, vehicle)
        done = {(cs, vn): (res, per) for cs, vn, res, per in pool.map(_job, jobs)}
    for case in out["cases"]:
        for vn in VARIANTS:
            res, per = done[(case, vn)]                       # same seed: same random scenarios for every vehicle
            res["contact_rate_95ci"] = wilson(res["contacts"], res["runs"])
            if vn == "control_no_map_error":
                harmful = np.zeros(N_RUNS, bool)
            if vn == "map_trusted_no_dodge":
                harmful = np.array(per["contact"])            # runs where trusting the map hits a wall
            hc = np.array(per["contact"])[harmful]
            res["harmful_runs"] = int(harmful.sum())
            res["contacts_in_harmful_runs"] = int(hc.sum())
            res["contact_rate_harmful_runs"] = round(float(hc.mean()), 3) if harmful.any() else None
            res["contact_rate_harmful_95ci"] = wilson(int(hc.sum()), int(harmful.sum()))
            per["harmful"] = harmful.tolist()
            out["cases"][case]["variants"][vn] = res
            out["cases"][case].setdefault("per_run", {})[vn] = per
            print(case, vn, res, flush=True)
    c.save_json("d3.json", out)
    # figure
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    names = list(VARIANTS.keys()); xs = np.arange(len(names))
    for j, (case, cd) in enumerate(out["cases"].items()):
        r = [cd["variants"][n]["contact_rate"] for n in names]
        lo = [cd["variants"][n]["contact_rate"] - cd["variants"][n]["contact_rate_95ci"][0] for n in names]
        hi = [cd["variants"][n]["contact_rate_95ci"][1] - cd["variants"][n]["contact_rate"] for n in names]
        ax[0].bar(xs + (j - 0.5) * 0.38, r, 0.38, yerr=[lo, hi], capsize=3, label=f"planned door speed {case.split('_')[1]}")
    ax[0].set_xticks(xs, [n.replace("_", " ") for n in names], fontsize=8)
    ax[0].set(ylabel=f"share of {N_RUNS} runs with wall contact", title="D3: one door 30 cm off its mapped place")
    ax[0].legend(fontsize=8); ax[0].grid(axis="y", alpha=.3)
    cd = out["cases"]["doors_5mps"]["per_run"]
    for n in names[2:]:
        w = np.array(cd[n]["warn"]); g = np.array(cd[n]["min_gap"]); h = np.array(cd[n]["harmful"])
        ax[1].scatter(w[h], g[h], s=8, label=n.replace("_", " "))
    ax[1].axhline(0, color="r", lw=0.8); ax[1].axvline(0.25, color="k", ls="--", lw=0.8)
    ax[1].set(xlabel="time from reaction to door crossing (s)", ylabel="smallest gap to a true wall (m)",
              title="harmful-side runs, planned door speed 5 m/s (dashed: 250 ms)")
    ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(c.RES, "d3.png"), dpi=110)


if __name__ == "__main__":
    main()
