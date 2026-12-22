"""Owl: people found by radios standing 20 m outside the garden wall. Calculated from the saved simulated echoes of 324 bodies and 108 cats
(G501, G502; traced 1.6 to 3.3 m from the house). No far trace. Nothing measured.

Far echo of a body seen from a side = its echo at the near place that looks through the same patch of wall, times (R_near/R_far)^4, the
antenna pattern both ways, and the garden wall (25 dB through it two ways, or over it by a knife edge, whichever is stronger). Breathing
depth is recomputed for the far direction. Radio gain is counted against the traced radio (-30 dBm radiated, 6 dBi receive).
The detector is my one-pixel copy (people_owl_still.py), held to the same per-spot chance of a false alarm on noise for every plan.
Shake of the unit is taken as removed (tripod, or Bat's two-ruler fit). Ghosts, movers outside, Wi-Fi and windows are not modelled.

Usage, from the repo root (slot.sh each): python sim/lab/people_owl_far.py <geo dir> <out dir> levels | run <gain dB> <height m>"""
import sys, json, time
import numpy as np
sys.path.insert(0, "sim/lab")
import people_owl_still as M, people_owl_moves as OM, people_owl_budget as PB

SIDES = ("front", "back", "west", "east")
NRM = {"front": (0, 1), "back": (0, -1), "west": (1, 0), "east": (-1, 0)}
OUT, WALL_H, THROUGH, LAM = 20.0, 2.0, 25.0, 0.122          # metres outside the garden wall, its height, its two-way loss dB, wavelength
BEAM = 35.0                                                  # 3 dB width of the far panel, degrees (about 14 dBi)
TRIALS = 30
# plan: windows of (seconds, far positions listened at the same time). Positions 0..3 = front, back, west, east.
PLANS = {"one unit 2 min": [(60, [0]), (60, [1])], "one unit 8 min": [(120, [i]) for i in range(4)], "one unit 16 min": [(240, [i]) for i in range(4)],
         "two units 2 min": [(120, [0, 1])], "two units 8 min": [(240, [0, 1]), (240, [2, 3])], "two units 16 min": [(480, [0, 1]), (480, [2, 3])]}
RATES = {"standing": (0, 0), "sitting": (9.6, 0), "lying": (3, 8), "cat": (0, 0)}


def knife(v):
    return 0.0 if v <= -0.78 else 6.9 + 20 * np.log10(np.sqrt((v - 0.1) ** 2 + 1) + v - 0.1)


def far_bodies(height):
    B = M.bodies()
    for b in B:
        g = PB.GEO[b["v"]]; d, D = g["DISTS"], g["DEPTH"]
        x, y = b["pos"][0], b["pos"][1]
        z = b["fl"] * 3.5 + (0.2 if b["post"] == "lying" else 1.2)
        zn = b["fl"] * 3.5 + 1.3
        near = PB.places(b["v"])
        amp, units, loss = np.zeros(4), np.zeros((4, 2)), np.zeros(4)
        for s, side in enumerate(SIDES):
            unit = {"front": (7.5, -(OUT + d["front"])), "back": (7.5, D + OUT + d["back"]), "west": (-(OUT + d["west"]), D / 2), "east": (15 + OUT + d["east"], D / 2)}[side]
            along = 0 if side in ("front", "back") else 1
            depth = {"front": y, "back": D - y, "west": x, "east": 15 - x}[side]
            full = OUT + d[side] + depth
            c = b["pos"][along] + (unit[along] - b["pos"][along]) * depth / full               # where the far line crosses the face
            p = min((i for i, pl in enumerate(near) if pl[2] == side), key=lambda i: abs(near[i][0][along] - c))

            def path(a, za, beam=None):
                dx, dy, dz = x - a[0], y - a[1], z - za
                if beam is None:                                                                   # the traced element (65 deg)
                    g = PB.element_db(dx, dy, dz, NRM[side])
                else:                                                                              # a panel of that 3 dB width, same 8 dBi reference
                    bx, by = NRM[side]
                    phi = np.degrees(np.arctan2(dx * by - dy * bx, dx * bx + dy * by)); el = np.degrees(np.arctan2(dz, np.hypot(dx, dy)))
                    g = 8 - min(12 * (phi / beam) ** 2 + 12 * (el / beam) ** 2, 30)
                return np.sqrt(dx * dx + dy * dy + dz * dz) ** -4 * 10 ** (2 * g / 10)
            zw = height + (z - height) * OUT / full                                            # height of the line at the garden wall
            v = (WALL_H - zw) * np.sqrt(2 * full / (LAM * OUT * (full - OUT)))
            loss[s] = max(0.0, -10 * np.log10(10 ** (-2 * knife(v) / 10) + 10 ** (-THROUGH / 10)))
            amp[s] = b["amp"][p] * path(unit, height, BEAM) / path(near[p][0], zn) * 10 ** (-loss[s] / 10)
            units[s] = unit
        sway = b["msw"][0]
        m = OM.modulation(b, units)
        b["amp"], b["msw"], b["mbr"], b["loss"] = amp, np.full(4, sway), np.maximum(m - sway, 0), loss
    return B


def found(B, plan, level, gain_db, seed=11):
    gain = np.full(4, 10 ** (gain_db / 10))
    out = {}
    for post, rates in RATES.items():
        hit, floor = [], []
        for i, b in enumerate(B):
            if b["post"] != post:
                continue
            r = np.random.default_rng([seed, i])
            win = [(T, *M.draw(r, b, T, p, TRIALS, gain, rates=rates), False) for T, p in plan]
            hit.append((M.statistic(M.evidence(win, ())) > level).mean()); floor.append(b["fl"])
        hit, floor = np.array(hit), np.array(floor)
        out[post] = round(float(hit.mean()), 2); out[post + " ground"] = round(float(hit[floor == 0].mean()), 2)
    return out


def main():
    t0 = time.time()
    outdir, job = sys.argv[2], sys.argv[3]
    alpha = json.load(open(f"{sys.argv[1]}/still/cal.json"))["alpha"]
    if job == "levels":
        lv = {}
        for name, plan in PLANS.items():
            T, W = M.null_samples([(t, p, False) for t, p in plan], (), 9000)
            lv[name] = M.level_at(T, W, alpha)[0]
            print(name, "level", round(lv[name], 2), f"{time.time() - t0:.0f} s", flush=True)
        json.dump(lv, open(f"{outdir}/levels.json", "w"))
        return
    gain_db, height = float(sys.argv[4]), float(sys.argv[5])
    want = sys.argv[6].split(",") if len(sys.argv) > 6 else list(PLANS)
    levels = json.load(open(f"{outdir}/levels.json"))
    B = far_bodies(height)
    people = [b for b in B if b["post"] != "cat"]
    print("garden-wall loss dB, median of each person's best side: " + ", ".join(
        f"{p} {np.median([b['loss'].min() for b in people if b['post'] == p]):.0f}" for p in ("standing", "sitting", "lying")), flush=True)
    for name in want:
        res = found(B, PLANS[name], levels[name], gain_db)
        print(f"gain {gain_db:+.0f} dB, height {height} m | {name:17s} | all floors " + " ".join(f"{k} {res[k]:.2f}" for k in RATES)
              + " | ground floor " + " ".join(f"{k} {res[k + ' ground']:.2f}" for k in RATES) + f" | {time.time() - t0:.0f} s", flush=True)
        json.dump(res, open(f"{outdir}/far_{gain_db:.0f}_{height}_{name.replace(' ', '_')}.json", "w"))


if __name__ == "__main__":
    main()
