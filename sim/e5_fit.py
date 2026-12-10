"""E5: refine wall positions by matching simulated signals to the 'measured' E3 data (plan 5.10,
option 6), derivative-free (coordinate descent) instead of gradients.

Simplification, stated in the log: the wall layout (which walls exist, their doors) is given;
only the five ground-floor inner wall positions are unknown. Start: positions read from the E4
image. Each candidate move re-simulates the building in Sionna (16 transmitters, every 2nd
receiver, z = 1.5 m) and compares range-profile magnitudes with the measured data.

Usage (desktop, ~/clew): python sim/e5_fit.py
"""
import os, sys, json, time, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import building as B
import e3_scene as E3
import e4_image as E4

# CLEW_DET=1: deterministic data (bldgD, emptyD) and a deterministic model with the same rays, so the
# loss has no ray-sampling noise (the first E5 runs were spoiled by it)
DET = os.environ.get("CLEW_DET") == "1"
OUT = os.path.expanduser("~/clew/e5D" if DET else "~/clew/e5")
SIM = dict(batch=1, depth=5, rays=2 * 10 ** 4, deterministic=True) if DET else dict(batch=8, depth=5, rays=10 ** 5)
Z = 1.5
FIT = ["g_y3.5", "g_y5.0", "g_x5.0", "g_x4.0", "g_x6.5"]
STEPS = [-0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15]
SWEEPS = 2


def e4_estimates(img):
    a = np.abs(img); est = {}
    for w in B.WALLS:
        if w["name"] not in FIT:
            continue
        along = E4.XC if w["axis"] == "x" else E4.YC
        perp = E4.YC if w["axis"] == "x" else E4.XC
        sel = (along > w["a"] + 0.2) & (along < w["b"] - 0.2)
        for d0, d1 in w["doors"]:
            sel &= ~((along > d0 - 0.1) & (along < d1 + 0.1))
        win = np.abs(perp - w["at"]) <= 0.6                     # search window around the wall
        # image is indexed [x, y]
        if w["axis"] == "x":                                    # wall at fixed y: average over x
            prof = a[sel, :][:, win].mean(0)
        else:                                                   # wall at fixed x: average over y
            prof = a[:, sel][win, :].mean(1)
        est[w["name"]] = float(perp[win][np.argmax(prof)])
    return est


def model_walls(pos):
    ws = copy.deepcopy(B.WALLS)
    for w in ws:
        if w["name"] in pos:
            w["at"] = pos[w["name"]]
    return ws


def main():
    os.makedirs(OUT, exist_ok=True)
    meas_b, meas_e = (E4.load(Z, "bldgD"), E4.load(Z, "emptyD")) if DET else (E4.load(Z, "bldg"), E4.load(Z, "empty"))
    tsel = np.arange(0, meas_b["H"].shape[1], 4); rsel = np.arange(0, meas_b["H"].shape[0], 2)
    tx, rx = meas_b["tx"][tsel], meas_b["rx"][rsel]
    txs, rxs = meas_b["txs"][tsel], meas_b["rxs"][rsel]
    freqs = meas_b["freqs"]
    pairs = E4.pair_list(txs, rxs, [0, 1, 2, 3], "multi")
    Hm = (meas_b["H"] - meas_e["H"])[np.ix_(rsel, tsel)]
    gm = np.abs(E4.profiles(Hm, freqs, pairs))
    He_sub = meas_e["H"][np.ix_(rsel, tsel)]
    img = np.load(os.path.join(os.path.expanduser("~/clew/e4"), f"img_z{Z}_multi_phys.npy"))
    pos = e4_estimates(img)
    true = {w["name"]: w["at"] for w in B.WALLS if w["name"] in FIT}
    err0 = {k: round(abs(pos[k] - true[k]) * 100, 1) for k in FIT}
    print("E4 estimates", pos, "errors cm", err0, flush=True)
    cache = {}

    def loss(p):
        key = tuple(round(p[k], 3) for k in FIT)
        if key in cache:
            return cache[key]
        xml = E3.build(walls=model_walls(p), tag="fit")
        H, _ = E3.sim_batched(xml, Z, tx, rx, **SIM)  # no people in model
        g = np.abs(E4.profiles(H - He_sub, freqs, pairs))
        L = float(np.sum((g - gm) ** 2) / np.sum(gm ** 2))
        cache[key] = L
        return L

    if CHECK:   # is the loss lowest at the true layout? (people absent from the model, present in the data)
        found = json.load(open(os.path.join(OUT, "long", "e5.json")))["history"][-1]["pos"]
        res = {n: loss(q) for n, q in (("true", true), ("e4_start", pos), ("long_fit", found))}
        print("loss check", res, flush=True)
        json.dump(res, open(os.path.join(OUT, "loss_check.json"), "w"), indent=1)
        return
    t0 = time.time(); hist = [dict(pos=dict(pos), loss=loss(pos))]
    for sweep in range(SWEEPS):
        for name in FIT:
            base = pos[name]; best = (hist[-1]["loss"], base)
            for s in STEPS:
                if s == 0:
                    continue
                p = dict(pos); p[name] = round(base + s, 3)
                L = loss(p)
                if L < best[0]:
                    best = (L, p[name])
            pos[name] = best[1]
            hist.append(dict(pos=dict(pos), loss=best[0], moved=name))
            print(sweep, name, pos[name], f"loss {best[0]:.4f}", f"{time.time()-t0:.0f} s", flush=True)
    err1 = {k: round(abs(pos[k] - true[k]) * 100, 1) for k in FIT}
    out = dict(walls=FIT, true=true, error_before_cm=err0, error_after_cm=err1,
               mean_error_before_cm=round(float(np.mean(list(err0.values()))), 1),
               mean_error_after_cm=round(float(np.mean(list(err1.values()))), 1),
               loss_before=hist[0]["loss"], loss_after=hist[-1]["loss"], moves_tested=len(cache),
               seconds=round(time.time() - t0, 1), history=hist,
               simplification="wall layout given; positions of 5 ground-floor inner walls fitted; people absent from the model")
    json.dump(out, open(os.path.join(OUT, "e5.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "history"}, indent=1))


CHECK = False
if __name__ == "__main__":
    CHECK = len(sys.argv) > 1 and sys.argv[1] == "check"
    if len(sys.argv) > 1 and sys.argv[1] == "long":          # second run: wider steps, more sweeps
        SWEEPS = 4
        STEPS = [round(0.05 * k, 2) for k in range(-6, 7)]
        OUT = os.path.join(OUT, "long"); os.makedirs(OUT, exist_ok=True)
    main()
