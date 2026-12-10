"""D1: 6-DoF flight of a straight 60 m dash and brake, and emergency stops from 10 and 33 m/s.

Run: python3 drone/d1.py  ->  results/drone/d1.json, results/drone/d1.png
Vehicle: 21.00 recommended (0.75 kg, TWR 4.8 loaded). The 8.6 baseline is run too.
"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import common as c
import sixdof as sx

W_SMOOTH = 0.15        # reference re-timed with a 0.15 s moving average (about the 110-210 ms re-point time, 21.1)
MARGIN = 0.60          # reference uses 60% of the ideal level-flight limits: about 28 m/s2, the plan's 3 g (section 7).
                       # 0.85 overshot 2.2 m; 0.5/0.6/0.7 tested, see LOG.md
Z = 1.2


def dash(veh, L=60.0, vmax=33.0, dt=5e-4):
    s = np.linspace(0, L, 6001)
    vp = c.speed_profile(s, np.full(len(s), vmax),
                         lambda u: MARGIN * c.a_horiz_max(veh, u),
                         lambda u: MARGIN * c.a_horiz_max(veh, u, braking=True))
    t_ref, st, vt, at = c.time_param(s, vp, dt)
    t_ref, st, vt, at = c.smooth_timing(t_ref, st, W_SMOOTH)
    k0 = int(np.argmax(st > st[0] + 1e-3))                 # reference starts moving here
    t_ref_motion = (int(np.argmax(st > L - 1e-3)) - k0) * dt
    full = c.speed_profile(s, np.full(len(s), vmax), lambda u: c.a_horiz_max(veh, u),
                           lambda u: c.a_horiz_max(veh, u, braking=True))
    hold = int(2.0 / dt)
    st = np.r_[st, np.full(hold, L)]; vt = np.r_[vt, np.zeros(hold)]; at = np.r_[at, np.zeros(hold)]
    P, V, A = sx.line_reference(st, vt, at, np.array([0, 0, Z]), [1, 0, 0])
    q = sx.Quad(veh, N=1, dt=dt); q.reset(p=[[0, 0, Z]])
    log = np.zeros((len(st), 8))
    for k in range(len(st)):
        q.step(P[k:k + 1], V[k:k + 1], A[k:k + 1])
        tilt = math.degrees(math.acos(np.clip(q.R[0, 2, 2], -1, 1)))
        log[k] = [k * dt, *q.p[0], q.v[0, 0], tilt, P[k, 0], V[k, 0]]
    x, vx = log[:, 1], log[:, 4]
    settled = np.where((np.abs(x - L) > 0.3) | (np.abs(vx) > 0.3))[0]
    t_settle = (settled[-1] + 1 - k0) * dt if len(settled) else 0.0
    err = np.linalg.norm(log[:, 1:4] - P, axis=1)
    res = dict(ref_time_s=round(float(t_ref_motion), 2), pointmass_full_limits_s=round(c.profile_time(s, full), 2),
               settle_time_s=round(t_settle, 2), peak_speed_mps=round(float(vx.max()), 1),
               overshoot_m=round(float(x.max() - L), 2), max_track_err_m=round(float(err.max()), 2),
               max_alt_dev_m=round(float(np.abs(log[:, 3] - Z).max()), 2), max_tilt_deg=round(float(log[:, 5].max()), 1))
    return res, log


def stop_test(veh, v0, dt=5e-4):
    """Cruise at v0 for 0.6 s, then command the fastest stop the reference allows."""
    R0 = sx.Quad.trim_R(np.array([[v0, 0, 0]]), veh["m"], veh["CdA"])
    q = sx.Quad(veh, N=1, dt=dt); q.reset(p=[[0, 0, Z]], v=[[v0, 0, 0]], R=R0)
    n_cruise = int(0.6 / dt)
    xr, vr = 0.0, v0
    log = []; t_cmd_k = n_cruise; x_cmd = None
    for k in range(n_cruise + int(3.0 / dt)):
        if k < n_cruise:
            ar = 0.0
        else:
            if x_cmd is None:
                x_cmd = q.p[0, 0]
            ar = -MARGIN * c.a_horiz_max(veh, vr, braking=True) if vr > 0 else 0.0
        vr = max(vr + ar * dt, 0.0); xr += vr * dt
        if vr == 0.0:
            ar = 0.0
        q.step(np.array([[xr, 0, Z]]), np.array([[vr, 0, 0]]), np.array([[ar, 0, 0]]))
        log.append([k * dt, q.p[0, 0], q.v[0, 0]])
    log = np.array(log)
    after = log[t_cmd_k:]
    d_stop = float(after[:, 1].max() - x_cmd)
    i_rest = np.argmax(after[:, 2] < 0.2)
    return dict(v0=v0, stop_dist_m=round(d_stop, 2), time_to_02mps_s=round(float(i_rest * dt), 2)), log, x_cmd


def ser(a, step=20):
    """Every 20th sample (10 ms), rounded, for redrawing figures from the JSON."""
    return np.round(np.asarray(a, float)[::step], 4).tolist()


def main():
    out = {"choices": {"reference_margin": MARGIN, "reference_smoothing_s": W_SMOOTH, "dt_s": 5e-4, "motor_tau_s": c.TAU_MOTOR,
                       "extra_delay_s": c.DELAY, "position_loop": "PD wp=5 rad/s zeta 0.9 + accel feed-forward + drag comp",
                       "attitude_loop": "tilt-first attitude PD wa=18 rad/s zeta 0.9 at 2 kHz, yaw rate damping only (INDI not modelled)"},
           "vehicles": {}}
    d0 = json.load(open(os.path.join(c.RES, "d0.json")))
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    for name, veh in c.VEHICLES.items():
        r, log = dash(veh)
        stops = {}
        for v0 in (10.0, 33.0):
            sr, slog, xc = stop_test(veh, v0)
            sr["d0_model_m"] = d0["vehicles"][name][f"stop_from_{int(v0)}"]["model_m"]
            k0 = int(0.6 / 5e-4)
            sr["series_every_10ms"] = dict(distance_from_stop_cmd_m=ser(slog[k0:, 1] - xc), speed_mps=ser(slog[k0:, 2]))
            stops[int(v0)] = sr
            if name == "recommended_21.00":
                k0 = int(0.6 / 5e-4)
                ax[2].plot(slog[k0:, 1] - xc, slog[k0:, 2], label=f"6-DoF from {int(v0)} m/s")
                ax[2].axvline(sr["d0_model_m"], ls="--", lw=0.8, color="k")
        dash_series = dict(t_s=ser(log[:, 0]), speed_mps=ser(log[:, 4]), ref_speed_mps=ser(log[:, 7]),
                           tilt_deg=ser(log[:, 5]), along_track_err_m=ser(log[:, 1] - log[:, 6]),
                           height_err_m=ser(log[:, 3] - Z), x_m=ser(log[:, 1]))
        out["vehicles"][name] = dict(dash_60m=r, stops=stops, dash_series_every_10ms=dash_series)
        if name == "recommended_21.00":
            ax[0].plot(log[:, 0], log[:, 7], "k--", lw=1, label="reference")
            ax[0].plot(log[:, 0], log[:, 4], label="6-DoF")
            ax0b = ax[0].twinx(); ax0b.plot(log[:, 0], log[:, 5], color="tab:red", lw=0.8)
            ax0b.set_ylabel("tilt from vertical (deg)", color="tab:red")
            ax[1].plot(log[:, 0], log[:, 1] - log[:, 6], label="along-track error")
            ax[1].plot(log[:, 0], log[:, 3] - Z, label="height error")
    ax[0].set(xlabel="time (s)", ylabel="speed (m/s)", title="60 m dash and brake, 0.75 kg, TWR 4.8")
    ax[0].legend(loc="upper right", fontsize=8)
    ax[1].set(xlabel="time (s)", ylabel="error (m)", title="tracking error in the dash"); ax[1].legend(fontsize=8)
    ax[2].set(xlabel="distance from stop command (m)", ylabel="speed (m/s)",
              title="emergency stops (dashed: D0 model distance)"); ax[2].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(c.RES, "d1.png"), dpi=110)
    c.save_json("d1.json", out)
    print(json.dumps({k: dict(dash_60m=v["dash_60m"], stops={s: {kk: vv for kk, vv in r.items() if kk != "series_every_10ms"} for s, r in v["stops"].items()}) for k, v in out["vehicles"].items()}, indent=1))


if __name__ == "__main__":
    main()
