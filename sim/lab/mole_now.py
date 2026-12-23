"""Mole: does the change between the 2.3 and 2.8 m pole rows mark true doorways? G502 west and front, aimed far20 scans, simulated. Truth only scores.
Kill (written first, agents/mole/check.md): pooled AUC < 0.70, or AUC under 9 in 10 of the shifted-doorway placements."""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R, crane_far_score as S, crane_far_v3
T = "/tmp/claude-1000/s/314614984985/scratchpad"
def row(f, h):
    d = dict(np.load(f)); k = (np.round(d["tx"][:, 2], 1) == h) & (np.round(d["rx"][:, 2], 1) == h)
    d.update(H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k])
    p = f"{T}/mole_{int(h*10)}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p, **d)
    q = R.load(p); os.remove(p); return q
def pairs(dv, door):
    a, b = dv[door], dv[~door]
    return ((a[:, None] > b[None]).sum() + .5 * (a[:, None] == b[None]).sum(), a.size * b.size)
shifts = np.arange(0.3, 30, 0.2); 
for low in (2.3,):
    total = np.zeros((len(shifts) + 1, 2)); print(f"== drop = row 2.8 minus row {low} m")
    for side in ("west", "front"):
        f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"
        a, b = row(f, low), row(f, 2.8); u, v = a["u"], a["v"]; assert np.allclose(u, b["u"]) and np.allclose(v, b["v"])
        for w in S.walls_of("G502", side):
            lanes = np.where((u > w["a"]) & (u < w["b"]))[0]; near = np.abs(v - w["at"]) <= .15
            if not len(lanes) or not near.any() or not w["doors"]: continue
            dv = b["Az"][lanes][:, near].max(1) - a["Az"][lanes][:, near].max(1); x = u[lanes]; L = w["b"] - w["a"]
            for i, s in enumerate([0.] + list(shifts)):
                if s >= L - .3: continue
                door = np.zeros(len(x), bool)
                for d0, d1 in w["doors"]:
                    door |= ((x - s - w["a"]) % L + w["a"] >= d0) & ((x - s - w["a"]) % L + w["a"] <= d1)
                if door.any() and (~door).any(): total[i] += pairs(dv, door)
            real = np.zeros(len(x), bool)
            for d0, d1 in w["doors"]: real |= (x >= d0) & (x <= d1)
            if real.any() and (~real).any():
                n, m = pairs(dv, real)
                print(f"{side} wall at {w['at']:.2f}: {real.sum()} doorway lanes, {(~real).sum()} blank; median drop doorway {np.median(dv[real]):.1f} dB, blank {np.median(dv[~real]):.1f} dB, AUC {n/m:.2f}")
    auc = total[:, 0] / np.maximum(total[:, 1], 1); ctl = auc[1:][total[1:, 1] > 0]
    print(f"POOLED AUC {auc[0]:.2f} | {len(ctl)} shifted placements: median {np.median(ctl):.2f}, share below the true one {np.mean(ctl < auc[0]):.2f}")
import villa as V
shut = sorted(x["name"] for x in V.FURNITURE if x["name"].startswith("door_"))
print("== doors present as shut leaves in the scene list:", shut[:6], len(shut))
for side in ("west", "front"):
    q = R.load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"); M = R.lines(q, "C")
    G = S.walls_of("G502", side); U = S.walls_of("G502", side, True); on = lambda W, k, p: any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] - p) <= .3 for w in W)
    both = sum(on(G, k, p) and on(U, k, p) for k, p in M); g = sum(on(G, k, p) and not on(U, k, p) for k, p in M); up = sum(on(U, k, p) and not on(G, k, p) for k, p in M); no = len(M) - both - g - up
    print(f"{side}: {len(M)*.1:.1f} m drawn: ground only {g*.1:.1f}, both floors {both*.1:.1f}, upstairs only {up*.1:.1f} ({up/len(M):.2f}), no wall {no*.1:.1f}")
for side in ("west", "front"):
    for w in S.walls_of("G502", side):
        if w["doors"] and abs(w["at"] - {"west": 13.37, "front": 8.03}[side]) < .1 or (side == "west" and abs(w["at"] - 11.34) < .1 and w["doors"]):
            print(f"{side} {w['name']} at {w['at']:.2f}: doors", [("shut" if f"door_{w['name']}_{i}" in shut else "open") for i in range(len(w["doors"]))])
    q = R.load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"); M = R.lines(q, "C"); G = S.walls_of("G502", side); U = S.walls_of("G502", side, True)
    for m in (0., 1.0, 2.5):
        on = lambda W, k, p, s: any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] + s - p) <= .3 for w in W)
        print(f"  {side} control, upstairs walls moved {m} m: upstairs only {np.mean([on(U, k, p, m) and not on(G, k, p, 0) for k, p in M]):.2f}")
