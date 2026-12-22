"""Corner rule: keep a corner echo only if it is a tall wall corner on the first facing wall (simulated images).

Rule R1 (frozen 2026-12-16 20:08, fitted on villas A and B pole_new images, never run on G villas):
  1. take the corners the old CFAR step gives (sim/lab/pauli.corners_on_plan, unchanged);
  2. keep a corner only if no inner facing wall stands in front of it at that x (first facing wall only);
  3. keep it only if its level is at least L_MIN_DB over the local noise floor.
Constants: L_MIN_DB = 29.5 dB (pole rows 3.0 and 3.4 m, 1 uW, diffraction on). It is a level in one scan setup and
must be set again for any other antenna height or corrected scan.

Run (one villa per process):
  corner_rule.py selftest
  corner_rule.py score --villa A|B [--tag pole_new | --image X.npz [--noise X_noise.npz]] [--lmin 29.5] [--out DIR]
Image files: npz with dbl, odd, xs, ys (sim/lab/pauli.py image output); noise file defaults to <name>_noise.npz.
"""
import os, sys, json, argparse
import numpy as np

ROOT = "/home/hex/Clew"
OUT = os.path.join(ROOT, "results", "oneside", "corner_rule")
L_MIN_DB = 29.5
FIRST_ROW_ONLY = True
TOL = 0.15


def _mods(villa):
    if villa == "B":
        os.environ["VILLA"] = "B"
    sys.path.insert(0, os.path.join(ROOT, "sim")); sys.path.insert(0, os.path.join(ROOT, "sim", "lab"))
    import oneside as O, pauli as P, villa as V
    return O, P, V


def n_front(plan, x, y):
    """Inner facing walls (plan rows 0.5 m or more from the facade) in front of a corner at (x, y)."""
    return sum(1 for yw, x0, x1 in plan if yw >= 0.5 and yw < y - 0.3 and x0 - 0.2 <= x <= x1 + 0.2)


def apply_rule(corners, plan, lmin=L_MIN_DB, first_row=FIRST_ROW_ONLY):
    return [c for c in corners if c[2] >= lmin and (not first_row or n_front(plan, c[0], c[1]) == 0)]


def score_tol(walls, truth, tol=TOL):
    """Same as pauli.score with a tolerance argument: found = true side-wall length drawn, false = drawn length not true."""
    tot = sum(s1 - s0 for _, s0, s1 in truth); cov = ghost = 0.0
    for x0, ya, yb in walls:
        ov = sum(max(0.0, min(yb, s1) - max(ya, s0)) for a, s0, s1 in truth if abs(a - x0) <= tol)
        cov += ov; ghost += (yb - ya) - ov
    drawn = sum(yb - ya for _, ya, yb in walls)
    return dict(found=round(cov / tot, 3), false=round(ghost / max(drawn, 1e-9), 3), truth_m=round(tot, 2), drawn_m=round(drawn, 2))


def first_row(plan, x):
    rows = [yw for yw, x0, x1 in plan if yw >= 0.5 and x0 - 0.2 <= x <= x1 + 0.2]
    return min(rows) if rows else None


def baselines(plan, truth, P, k, trials=20000, seed=1):
    """Blind guesses scored the same way. random: k corners at random x on the first facing wall (5 cm grid, 1 to 14 m).
    grid5: a side wall at x = 5 and x = 10 (the 5 m column grid). dense: one at every 0.3 m."""
    rng = np.random.default_rng(seed)
    xs = np.arange(1.0, 14.0 + 1e-9, 0.05); xs = np.array([x for x in xs if first_row(plan, x) is not None])
    f = fl = 0.0; ok = 0
    for _ in range(trials):
        x = rng.choice(xs, k, replace=False) if k <= len(xs) else xs
        c = [(float(v), first_row(plan, v)) for v in x]
        s = score_tol(P.side_walls(c, plan), truth)
        f += s["found"]; fl += s["false"]; ok += (s["found"] > 0.5 and s["false"] < 0.5)
    g = [(x, first_row(plan, x)) for x in (5.0, 10.0)]
    d = [(float(x), first_row(plan, x)) for x in np.arange(1.0, 14.0 + 1e-9, 0.3) if first_row(plan, x) is not None]
    return dict(random_k=k, random_mean_found=round(f / trials, 3), random_mean_false=round(fl / trials, 3),
                random_share_passing_mark=round(ok / trials, 4),
                grid5=score_tol(P.side_walls(g, plan), truth), dense_0p3=score_tol(P.side_walls(d, plan), truth))


def label(x, y, V, truth):
    for a, s0, s1 in truth:
        if abs(a - x) <= 0.25 and s0 - 0.2 <= y <= s1 + 0.2:
            return "true corner"
    for w in V.WALLS:
        if w["axis"] == "x" and abs(w["at"] - y) < 0.06 and w["z"][0] == 0:
            for d0, d1 in w["doors"]:
                if min(abs(x - d0), abs(x - d1)) <= 0.4 or d0 <= x <= d1:
                    return "door jamb"
    st = V.STAIRS
    if st["x"][0] - 0.3 <= x <= st["x"][1] + 0.3 and y < 5.3:
        return "stairs"
    for xc, yc in V.COLUMNS:
        if abs(x - xc) <= 0.5 and abs(y - yc) > 1.0:
            return "same x as a column"
    for f in V.FURNITURE:
        b = f["box"]
        if b[4] >= 3.5:
            continue
        dx = max(b[0] - x, 0, x - b[1]); dy = max(b[2] - y, 0, y - b[3])
        if (dx * dx + dy * dy) ** .5 <= 0.5:
            return "furniture"
    return "other"


def fine_peaks(d, nf, plan, P, V, truth, w=6, floor_db=3.0):
    """Every local maximum (+-0.3 m) of |HH-VV|^2 over the noise floor above floor_db, with features and a geometry label."""
    xs, ys = d["xs"], d["ys"]; out = []
    for yw, x0, x1 in plan:
        if yw < 0.5:
            continue
        j = np.abs(ys - yw) <= 0.15
        fl = P.local_floor(nf["dbl"][:, j].max(1), 20)
        L = 10 * np.log10(d["dbl"][:, j].max(1) / fl); O_ = 10 * np.log10(d["odd"][:, j].max(1) / fl)
        for k in range(len(xs)):
            if 0.8 <= xs[k] <= 14.2 and L[k] > floor_db and L[k] >= L[max(0, k - w):k + w + 1].max():
                out.append(dict(x=round(float(xs[k]), 2), y=yw, level_db=round(float(L[k]), 1), odd_minus_dbl_db=round(float(O_[k] - L[k]), 1),
                                on_plan=bool(x0 <= xs[k] <= x1), first_row=n_front(plan, xs[k], yw) == 0,
                                label=label(float(xs[k]), yw, V, truth)))
    return out


def run_score(villa, tag="pole_new", image=None, noise=None, lmin=L_MIN_DB, out=OUT):
    O, P, V = _mods(villa)
    import numpy as np
    if image:
        d = np.load(image); nf = np.load(noise or image.replace(".npz", "_noise.npz")); name = os.path.basename(image)[:-4]
    else:
        d = np.load(os.path.join(O.DATA, f"pauli_{tag}_{villa}.npz")); nf = np.load(os.path.join(O.DATA, f"pauli_{tag}_{villa}_noise.npz")); name = f"{tag}_{villa}"
    plan = P.plan_of(villa)
    truth = [(a, s0, s1) for a, s0, s1 in O.perp_truth(1.5) if 0.3 < a < 14.7]
    c0, thr = P.corners_on_plan(d["dbl"], nf["dbl"], d["xs"], d["ys"], plan)
    c1 = apply_rule(c0, plan, lmin)
    cls = {}
    for c in c0:
        cls[str(c[:2])] = label(c[0], c[1], V, truth)
    # false drawn length per class (before)
    fl = {}
    for c in c0:
        w = P.side_walls([c], plan)[0]
        ov = sum(max(0.0, min(w[2], s1) - max(w[1], s0)) for a, s0, s1 in truth if abs(a - w[0]) <= TOL)
        k = cls[str(c[:2])]; fl[k] = round(fl.get(k, 0.0) + (w[2] - w[1]) - ov, 2)
    res = dict(status="simulated", villa=villa, scan=name, lmin_db=lmin, cfar_threshold_db=thr,
               before=dict(corners=c0, **score_tol(P.side_walls(c0, plan), truth)),
               after=dict(corners=c1, **score_tol(P.side_walls(c1, plan), truth)),
               before_pauli_score=P.score(P.side_walls(c0, plan), truth),
               false_length_m_by_class_before=fl, labels_before=cls,
               baselines_for_k_after=baselines(plan, truth, P, max(len(c1), 1)),
               baselines_for_k_before=baselines(plan, truth, P, len(c0)),
               peaks=fine_peaks(d, nf, plan, P, V, truth))
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, f"score_{name}.json"), "w"), indent=1)
    return res


def selftest():
    """Synthetic image: flat wall at y = 5 (odd ridge), one true corner at x = 6 (32 dB), one door with two jamb peaks at
    x = 2 and x = 3 (15 dB each) and a column-like ghost at x = 9 (22 dB). The rule must keep the corner and drop the rest."""
    xs = np.arange(-0.5, 15.5 + 1e-9, 0.05); ys = np.round(np.arange(4.85, 5.15 + 1e-9, 0.05), 3)
    rng = np.random.default_rng(3)
    nz = 1.0 + 0.1 * rng.standard_normal((len(xs), len(ys)))
    def peak(x0, db, wd=0.12):
        return (10 ** (db / 10)) * np.exp(-0.5 * ((xs - x0) / wd) ** 2)[:, None] * np.ones((1, len(ys)))
    dbl = nz + peak(6.0, 32.0) + peak(2.0, 15.0) + peak(3.0, 15.0) + peak(9.0, 22.0)
    plan = [(0.0, 0.0, 15.0), (5.0, 0.0, 15.0), (12.0, 0.0, 15.0)]
    sys.path.insert(0, os.path.join(ROOT, "sim")); sys.path.insert(0, os.path.join(ROOT, "sim", "lab"))
    import pauli as P
    # corners_on_plan reads the plan rows from ys; the y = 12 row is empty noise in this test
    ys2 = np.round(np.concatenate([ys, np.arange(11.85, 12.15 + 1e-9, 0.05)]), 3)
    full = np.concatenate([dbl, nz], 1); noise = np.concatenate([nz, 1.0 + 0.1 * rng.standard_normal((len(xs), 7))], 1)
    full = np.concatenate([dbl, 1.0 + 0.1 * rng.standard_normal((len(xs), 7))], 1)
    c0, thr = P.corners_on_plan(full, noise, xs, ys2, plan)
    c1 = apply_rule(c0, plan)
    xs0 = sorted(round(c[0], 1) for c in c0); xs1 = [round(c[0], 1) for c in c1]
    assert 6.0 in xs0 and any(2.0 <= x <= 3.0 for x in xs0) and 9.0 in xs0, f"old step should draw corner, a jamb and the ghost, got {xs0} (it keeps one peak per 2 m)"
    assert xs1 == [6.0], f"rule should keep only the corner at 6.0, got {xs1}"
    # first-row guard: the same 32 dB corner on the back wall (second facing wall) is dropped
    assert apply_rule([(6.0, 12.0, 32.0)], plan) == [], "second-row corner must be dropped"
    # tolerance function agrees with pauli.score
    truth = [(6.0, 0.0, 3.6), (6.0, 4.6, 5.0)]
    w = [(6.0, 0.0, 5.0)]
    assert abs(score_tol(w, truth)["found"] - P.score(w, truth)["found"]) < 1e-9
    print("selftest ok: old step drew", xs0, "-> rule keeps", xs1, "(synthetic, simulated)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["selftest", "score"])
    ap.add_argument("--villa", default="A"); ap.add_argument("--tag", default="pole_new")
    ap.add_argument("--image"); ap.add_argument("--noise"); ap.add_argument("--lmin", type=float, default=L_MIN_DB)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    if a.mode == "selftest":
        selftest()
    else:
        r = run_score(a.villa, a.tag, a.image, a.noise, a.lmin, a.out)
        print(json.dumps({k: r[k] for k in ("villa", "scan", "lmin_db", "before", "after", "false_length_m_by_class_before",
                                             "baselines_for_k_after", "baselines_for_k_before")}))
