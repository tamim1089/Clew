# Side walls from polarimetry. A vertical corner (two walls meeting) bounces the echo twice, which flips the sign of HH
# against VV; a flat face, a box or a person bounces once and keeps HH and VV in phase (Pauli split, Cloude and Pottier
# 1996). So |HH - VV|^2 marks corners and |HH + VV|^2 marks single faces. Each corner on a facing wall found by the plan
# search implies a side wall from the facing wall in front of it to the corner.
# Run: pauli.py image <walk case> <out tag> A|B (walk saved with POL=VH: H is (pair, [VV, HH], freq))
#      pauli.py score <out tag> A|B             (corners on the plan-search walls, scored against the true side walls)
import os, sys, json
sys.path.insert(0, "/home/hex/Clew/sim")
if len(sys.argv) > 3 and sys.argv[1] == "score" and sys.argv[3] == "B":
    os.environ["VILLA"] = "B"
import numpy as np
import oneside as O

DATA, RES = O.DATA, O.RES


def plan_of(villa):
    pm = json.load(open(os.path.join(RES, f"plan_map_{villa}_nomult.json")))["ground from chest+mast3"]["best_plan"]
    return [(0.0, 0.0, 15.0)] + [tuple(w) for w in pm["walls"]] + [(pm["depth"], 0.0, 15.0)]


def image(case, tag, villa, z_pass=tuple(float(z) for z in os.environ.get("ZPASS", "1.1,1.8").split(",")), step=0.05):
    """Only rows within 0.15 m of the plan-search walls are imaged: step 8 (plan search) runs before step 9."""
    H, tx, rx, f = O.load(case)
    assert H.ndim == 3 and H.shape[1] == 2, "needs a POL=VH walk"
    # facade statics: block, glass or opening per x, read from the facade's own VV echo (as in oneside.m2); corners are
    # seen only obliquely, so their rays often cross the facade windows, and a 0.2 m block delay there shifts the image
    O.STATICS["A_bnd"], _ = O.facade_statics(H[:, 0], tx, rx, f, "A_bnd")
    if os.environ.get("NOISEONLY"):                          # same noise draw process, no echoes: the floor of each image
        H = np.zeros_like(H)
    rng = np.random.default_rng(9)
    xs = np.arange(-0.5, 15.5 + 1e-9, step)
    ys = np.unique(np.round(np.concatenate([np.arange(yw - 0.15, yw + 0.151, step) for yw, *_ in plan_of(villa)[1:]]), 3))
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    dbl = np.zeros(X.size); odd = np.zeros(X.size)
    for zlo in z_pass:
        m = O.pass_mask(tx, rx, zlo)
        t, r = tx[m], rx[m]; sid = O.stretch_ids(t, r)
        pts = np.stack([X.ravel(), Y.ravel(), np.full(X.size, zlo + 0.2)], 1)
        Pq = []
        for q in range(2):                                   # same noise level on each channel, drawn independently
            Hn = O.add_noise(H[m, q], f, O.t_eq(tx, m), rng)[0]
            Pq.append(O.profiles(Hn, f))
        dL = Pq[0][1]
        for sv in np.unique(sid):
            k = sid == sv
            vv = O.bp_points(Pq[0][0][k], dL, f[0], t[k], r[k], pts, O.walls_known("A_bnd"))
            hh = O.bp_points(Pq[1][0][k], dL, f[0], t[k], r[k], pts, O.walls_known("A_bnd"))
            dbl += np.abs(hh - vv) ** 2 / 2; odd += np.abs(hh + vv) ** 2 / 2
        if os.environ.get("STOPS"):                            # add the people protocol's 10 s stops every 3 m (oneside.STOPS)
            for x0 in O.STOPS:
                ms = m & O.stop_pairs(tx, rx, x0)
                if ms.sum() < 4:
                    continue
                tp = O.STOP_S * 128 / 8 / ms.sum()              # the whole stop: walls and corners do not move
                Ps = [O.profiles(O.add_noise(H[ms, q], f, tp, rng)[0], f) for q in range(2)]
                vv = O.bp_points(Ps[0][0], Ps[0][1], f[0], tx[ms], rx[ms], pts, O.walls_known("A_bnd"))
                hh = O.bp_points(Ps[1][0], Ps[1][1], f[0], tx[ms], rx[ms], pts, O.walls_known("A_bnd"))
                dbl += np.abs(hh - vv) ** 2 / 2; odd += np.abs(hh + vv) ** 2 / 2
        print(f"pass {zlo}: {len(np.unique(sid))} stretches", flush=True)
    np.savez(os.path.join(DATA, f"pauli_{tag}.npz"), dbl=dbl.reshape(X.shape), odd=odd.reshape(X.shape), xs=xs, ys=ys)


def local_floor(nrow, w):
    """Noise floor at each x: median of the noise-only corner image over +-w bins (edges of the walk carry more noise)."""
    return np.array([np.median(nrow[max(0, k - w):k + w + 1]) for k in range(len(nrow))])


def corners_on_plan(dbl, noise, xs, ys, plan, half_win=1.0, x_lim=(1.0, 14.0), margin_db=1.0):
    """Corner = local max of |HH-VV|^2 within +-half_win along a plan wall (rows within 0.15 m), whose level over the local
    noise floor beats every local max of the noise-only image on the same plan walls by margin_db (CFAR: the threshold
    comes from noise alone, so the noise-only run gives no corner). +-1.0 m because two side walls closer than the
    2.13 m room minimum (IRC R304.2) cannot both exist; 1.0 m from the end walls, whose outer corners are the house
    outline. Flat faces cancel in |HH-VV|^2 (simulated: total |HH-VV|^2 is 60 dB under |HH+VV|^2)."""
    w = int(round(half_win / (xs[1] - xs[0])))
    rows = []
    for yw, x0, x1 in plan:
        j = np.abs(ys - yw) <= 0.15
        if yw < 0.5 or not j.any():                                       # facade corners open away from the street
            continue
        fl = local_floor(noise[:, j].max(1), w)
        on = (xs >= max(x0, x_lim[0])) & (xs <= min(x1, x_lim[1]))
        rows.append((yw, dbl[:, j].max(1) / fl, noise[:, j].max(1) / fl, on))

    def peaks(v, on):
        return [k for k in np.where(on)[0] if v[k] >= v[max(0, k - w):k + w + 1].max()]
    thr = max(v[k] for _, _, v, on in rows for k in peaks(v, on)) * 10 ** (margin_db / 10)
    out = []
    for yw, s_, _, on in rows:
        for k in peaks(s_, on):
            if s_[k] >= thr:
                out.append((round(float(xs[k]), 2), yw, round(float(10 * np.log10(s_[k])), 1)))
    return out, round(float(10 * np.log10(thr)), 1)


def side_walls(corners, plan):
    """Each corner at (x, y) on a facing wall implies a side wall from the nearest facing wall in front of it at that x
    (the facade at y = 0 when none) to the corner."""
    walls = []
    for x, y, *_ in corners:
        front = [yw for yw, x0, x1 in plan if yw < y - 0.3 and x0 - 0.2 <= x <= x1 + 0.2]
        walls.append((x, max(front) if front else 0.0, y))
    return walls


def score(walls, truth):
    tot = sum(s1 - s0 for _, s0, s1 in truth); cov = ghost = 0.0
    for x0, ya, yb in walls:
        ov = sum(max(0.0, min(yb, s1) - max(ya, s0)) for a, s0, s1 in truth if abs(a - x0) <= 0.15)
        cov += ov; ghost += (yb - ya) - ov
    drawn = sum(yb - ya for _, ya, yb in walls)
    return dict(found=round(cov / tot, 3), ghost=round(ghost / max(drawn, 1e-9), 3), truth_m=round(tot, 2), drawn_m=round(drawn, 2))


if __name__ == "__main__":
    if sys.argv[1] == "image":
        image(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "score":
        tag, villa = sys.argv[2], sys.argv[3]
        d = np.load(os.path.join(DATA, f"pauli_{tag}.npz"))
        plan = plan_of(villa)
        truth = O.perp_truth(1.5)
        truth = [(a, s0, s1) for a, s0, s1 in truth if 0.3 < a < 14.7]          # inner side walls only
        nf = np.load(os.path.join(DATA, f"pauli_{tag}_noise.npz"))
        c, thr_db = corners_on_plan(d["dbl"], nf["dbl"], d["xs"], d["ys"], plan)
        w = side_walls(c, plan)
        res = dict(status="simulated", villa=villa, plan=plan, corners=c, threshold_db_over_floor=thr_db, side_walls=w, truth=truth, **score(w, truth),
                   rule="corner: local max of |HH-VV|^2 within +-1.0 m on a plan wall, over the noise floor by more than any "
                        "noise-only peak on the same walls plus 1 dB (CFAR), "
                        ">= 1.0 m from the end walls; side wall from the facing wall in front to the corner")
        print(json.dumps(res), flush=True)
        json.dump(res, open(os.path.join(RES, os.environ.get("OUT", f"pauli_{villa}") + ".json"), "w"), indent=1)
