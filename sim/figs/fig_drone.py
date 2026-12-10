"""Drone figures. D2: the flown tracks through the ground-floor doors, to scale, for the E6 path and the planner's
own A* path (33 cm inflation) at 3, 5 and 8 m/s door speed; points where the drone body touches a true wall are
marked and the drone (15 cm radius) is drawn at its closest point. D3: one dot per run, 300 runs per variant,
filled where the run touched a wall. Data: results/drone/d2.json, d3.json."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import matplotlib.pyplot as plt

d2 = json.load(open(os.path.join(P.ROOT, "results/drone/d2.json")))
R = d2["choices"]["drone_radius_m"]
LS = {3.0: "-", 5.0: (0, (4, 2)), 8.0: (0, (1, 1.5))}
cap = []

fig = plt.figure(figsize=(S.COL2, 3.0))
inside = lambda x, y: (x > 0) & (x < 12) & (y > 0) & (y < 8)
pts = np.concatenate([np.c_[c["series_every_10ms"]["x_m"], c["series_every_10ms"]["y_m"]] for c in d2["cases"].values()])
pts = pts[inside(pts[:, 0], pts[:, 1])]
x0, x1 = pts[:, 0].min() - 0.6, pts[:, 0].max() + 0.6; y0, y1 = 2.4, pts[:, 1].max() + 0.5
for n, (path, col, name) in enumerate((("e6_path", S.SOFT, "(a) E6 path, 30 cm from walls"),
                                       ("own_astar_inflate_0.33", S.ACCENT, "(b) Own A* path, 33 cm from walls"))):
    ax = fig.add_axes([0.065 + n * 0.49, 0.14, 0.44, 0.70])
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.set_anchor("W")
    P.plan(ax, 1.5, step=P.step_for(ax, 0.03), seed=n)
    gaps = []
    for k, c in d2["cases"].items():
        if not k.startswith(path + "__"):
            continue
        s = c["series_every_10ms"]; x = np.array(s["x_m"]); y = np.array(s["y_m"]); g = np.array(s["gap_to_true_walls_m"])
        v = float(c["door_speed_mps"]); gaps.append((v, float(c["min_gap_flown_m"])))
        ax.plot(x, y, c=col, ls=LS[v], lw=1.0, zorder=5)
        hit = g < 0
        ax.plot(x[hit], y[hit], "x", c=S.INK, ms=4, mew=0.9, zorder=7)
        i = int(np.argmin(g))
        if v == 3.0 or g[i] < 0:
            ax.add_patch(plt.Circle((x[i], y[i]), R, fc="none", ec=S.INK, lw=0.8, zorder=6))
    gaps.sort()
    desc = ", ".join(f"{g * 100:.1f}".replace("-", "−") for v, g in gaps)
    ax.text(0.0, 1.04, f"{name}\nclosest {desc} cm at 3, 5, 8 m/s", transform=ax.transAxes, va="bottom", linespacing=1.3)
    ax.set_xticks(np.arange(np.ceil(x0), x1, 1.0)); ax.set_yticks([3, 4, 5, 6])
    ax.set_xticks(np.arange(np.ceil(x0), x1, 2.0))
    P.ruler(ax, x=True, y=(n == 0), xlabel="East (m)", ylabel="North (m)" if n == 0 else None)
    if n == 0:
        c3 = d2["cases"][f"{path}__doors_3mps_21.10"]["series_every_10ms"]; g3 = np.array(c3["gap_to_true_walls_m"])
        i = int(np.argmin(g3))
        P.lab(ax, "drone body (15 cm\nradius) in the wall", (c3["x_m"][i] + R * 0.7, c3["y_m"][i] - R * 0.7),
              (c3["x_m"][i] + 0.9, 4.12), ha="left", va="center")
e6 = sorted((float(c["door_speed_mps"]), float(c["min_gap_flown_m"])) for k, c in d2["cases"].items() if k.startswith("e6_path__"))
ow = min(float(c["min_gap_flown_m"]) for k, c in d2["cases"].items() if k.startswith("own_astar"))
touch = [v for v, g in e6 if g < 0]
P.title(fig, f"E6 path grazes a wall at {' and '.join(f'{v:.0f}' for v in touch)} m/s; wider A* keeps {ow * 100:.0f} cm",
        "Door speed: solid 3 m/s, dashed 5 m/s, dotted 8 m/s. Black ×: drone body inside a true wall. Circle: drone at its closest point.")
P.foot(fig, f"Simulated flight ({d2['vehicle']}), 10 ms steps, ground floor at 1.2 m. Gap = distance from the drone body to the nearest true wall.")
cap.append(("d2_door_speed", S.save(fig, "d2_door_speed"),
            "Flown tracks through the ground-floor doors, to scale. The E6 path (30 cm from walls on the true map) brings the 15 cm drone body "
            + ", ".join(f"{g * 100:.1f} cm from a wall at {v:.0f} m/s" for v, g in e6)
            + f" (negative = contact). The planner's own A* path with 33 cm inflation keeps at least {ow * 100:.1f} cm at all three speeds. Simulated."))

# --- D3: unit chart, one dot per run
d3 = json.load(open(os.path.join(P.ROOT, "results/drone/d3.json")))
cases = [k for k in d3["cases"]]
var_names = list(d3["cases"][cases[0]]["variants"].keys())
NICE = {"control_no_map_error": "control, no map error", "map_trusted_no_dodge": "map trusted, no dodge",
        "tilt_only": "tilt only", "canted_15deg": "canted 15°", "co2_gas": "CO2 gas"}
fig = plt.figure(figsize=(S.COL2, 3.6))
COLS, ROWS = 30, 10                                          # 300 runs as a 30 x 10 block of dots
for ci, case in enumerate(cases):
    for vi, vn in enumerate(var_names):
        v = d3["cases"][case]["variants"][vn]
        runs = np.array(d3["cases"][case]["per_run"][vn]["contact"], bool)
        assert int(v["runs"]) == COLS * ROWS == len(runs) and runs.sum() == int(v["contacts"])
        ax = fig.add_axes([0.16 + ci * 0.42, 0.70 - vi * 0.155, 0.38, 0.12])
        ax.set_xlim(-0.8, COLS - 0.2); ax.set_ylim(-0.8, ROWS - 0.2); ax.set_aspect("equal"); ax.set_anchor("W")
        i = np.arange(COLS * ROWS); xx, yy = i % COLS, ROWS - 1 - i // COLS
        hit = runs                                            # real run order
        ax.scatter(xx[~hit], yy[~hit], s=2.2, facecolors="none", edgecolors=S.INK, linewidths=0.4)
        ax.scatter(xx[hit], yy[hit], s=2.6, c=S.ACCENT, linewidths=0)
        ax.axis("off")
        ax.text(COLS + 0.6, (ROWS - 1) / 2, f"{v['contacts']}", ha="left", va="center")
        if ci == 0:
            ax.text(-1.6, (ROWS - 1) / 2, NICE.get(vn, vn), ha="right", va="center")
    spd = case.split("_")[1].replace("mps", "")
    fig.text(0.16 + ci * 0.42, 0.86, f"({'ab'[ci]}) Door speed {spd} m/s", va="bottom")
V = lambda case, vn: int(d3["cases"][case]["variants"][vn]["contacts"])
P.title(fig, f"Without a dodge {V(cases[0], 'map_trusted_no_dodge') / 300:.0%} of runs hit a wall; tilt gets "
             f"{V(cases[0], 'tilt_only') / 300:.0%} at 3 m/s",
        "Each dot is one run with the doors shifted at random; red = the drone touched a wall. Number: runs with contact.")
ch = d3["choices"]
P.foot(fig, f"Simulated, {ch['runs']} runs per variant, doors shifted up to {ch['shift_m']} m from the map, seed {ch['seed']}.")
cap.append(("d3_contact_rate", S.save(fig, "d3_contact_rate"),
            "One dot per run, 300 runs per variant: " + "; ".join(
                f"{case}: " + ", ".join(f"{NICE.get(vn, vn)} {d3['cases'][case]['variants'][vn]['contacts']}" for vn in var_names)
                for case in cases) + ". Simulated."))
with open(os.path.join(S.OUT, "captions_drone.md"), "w") as fh:
    for name, _, c in cap:
        fh.write(f"- {name}.png: {c}\n")
print([c[1] for c in cap])
