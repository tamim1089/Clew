"""Bonus Signal Test (from Task 2.2 finding!): Dielectric-Dispersion Spectral Tilt (Helium 3 Idea #2).
Checks whether high-band minus low-band echo power (band 3 [4.0-4.8 GHz] minus band 0 [1.6-2.4 GHz],
and full 4-band linear slope) separates:
  - 0-crossing exterior echoes (outer wall + garden/ground/neighbour copies)
  - 2-crossing true interior walls
  - empty background / moved-wall 2.5 m control
Uses profile_hollow S(pair, x, d, 4) across G502, G503 (dev) and G504, G505 (unseen val),
PLUS checks G502 profile_shell (hollow vs slab!).
Note: remember the simulator trap! Even slab H is flat over band to 0.1 dB; check BOTH hollow and slab!
Usage: OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_spectral_tilt.py
"""
import os, sys, json
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np

PROF_H = "results/oneside/around/profile_hollow"
PROF_S = "results/oneside/around/profile_shell"
VILLAS = ["G502", "G503", "G504", "G505"]
SIDES = ("west", "east", "back", "front")


def load_villa(v):
    os.environ["VILLA"] = v
    import importlib
    if "villa" in sys.modules:
        import villa as V; importlib.reload(V)
    else:
        import villa as V
    return V


def auc(pos, neg):
    pos = np.asarray(pos); neg = np.sort(np.asarray(neg))
    if not len(pos) or not len(neg): return np.nan
    return float((0.5 * (np.searchsorted(neg, pos) + np.searchsorted(neg, pos, "right")) / len(neg)).mean())


def tilt_from_S(S, z, x, d, V, side):
    """Per-(x, d) high-minus-low band power (dB) on main+high rows."""
    # S shape (6, Nx, Nd, 4)
    P = np.mean(np.abs(S.astype(np.complex128)) ** 2, axis=0)  # (Nx, Nd, 4)
    # Band powers in dB (add small floor)
    b0 = 10.0 * np.log10(P[:, :, 0] + 1e-30)
    b3 = 10.0 * np.log10(P[:, :, 3] + 1e-30)
    tilt = b3 - b0  # negative = high freq attenuated more!
    # Also total power (for loud peak selection)
    ptot = 10.0 * np.log10(P.mean(axis=2) + 1e-30)
    return tilt, ptot


def run_villa(v):
    V = load_villa(v)
    Dp = V.OUT["depth"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    place = dict(west=lambda q: q, east=lambda q: 15.0 - q, back=lambda q: Dp - q, front=lambda q: q)
    near = lambda xv, U, m: np.any([(xv > u[0] - m) & (xv < u[1] + m) for u in U] + [np.zeros(len(xv), bool)], 0)

    t_outer, t_copy, t_wall, t_wall_loud, t_mov = [], [], [], [], []
    for side in SIDES:
        scan_name = "boom" if side == "front" else side
        q = np.load(f"{PROF_H}/{v}_{scan_name}.npz")
        S, z, x, d = q["S"], q["z"].astype(float), q["x"].astype(float), q["d"].astype(float)
        a, g = V.DISTS[side], V.GAPS[side]
        nb = V.OUT["neighbours"].get(side); n = nb["d"] if nb else None
        L = 15.0 if side in ("back", "front") else Dp
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
        ins = (x > 0.6) & (x < L - 0.6)
        tell = ins & ~near(x, o["doors"], 0.3)
        hm = float(z[z.max(1) < 2.5].mean()) if (z.max(1) < 2.5).any() else float(z.mean())

        tilt, ptot = tilt_from_S(S, z, x, d, V, side)
        # Outer wall ref (d near 0)
        j0 = np.argmin(np.abs(d - 0.0))
        out_p = float(np.median(ptot[tell, j0]))
        t_outer.extend(tilt[tell, j0].tolist())
        # Relative tilt: subtract median outer-wall tilt on THIS side!
        # (Removes any antenna/side frequency response bias automatically!)
        ot_med = float(np.median(tilt[tell, j0]))
        trel = tilt - ot_med
        prel = ptot - out_p

        ax = "x" if side in ("back", "front") else "y"
        FW = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == ax]
        has = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) for w, p in FW]) if FW else np.zeros((0, len(x)), bool)
        P_ = np.array([p for w, p in FW]) if FW else np.zeros(0)
        order = np.array([(has & (P_[:, None] < p - 0.02)).sum(0) for p in P_]) if FW else np.zeros((0, len(x)), int)
        at = P_[:, None] + dO + dI * order if FW else np.zeros((0, len(x)))

        # Exterior copy depths (0 outer crossings)
        cds = [g, 2 * g - a, 2 * g, np.sqrt(a * a + hm * hm) - a, np.sqrt((a + g) ** 2 + hm * hm) - a]
        if n is not None: cds += [n - a, n, 2 * n - a]
        if v == "G502" and side == "back": cds.append(6.48)
        for cd in cds:
            if cd < 0.55 or cd > d[-1] - 0.5: continue
            jw = np.abs(d - cd) <= 0.12
            if not jw.any(): continue
            nw = tell.copy()
            for wi in range(len(has)):
                nw &= ~(has[wi] & (np.abs(at[wi] - cd) < 0.40))
            if nw.sum() < 10: continue
            idx = np.flatnonzero(nw)
            for i in idx:
                jj = np.flatnonzero(jw)[np.argmax(prel[i, jw])]
                if prel[i, jj] > -55.0:
                    t_copy.append(float(trel[i, jj]))

        # True inner wall pixels (and loud ones!)
        for wi in range(len(has)):
            for i in np.flatnonzero(has[wi] & tell):
                jw = np.abs(d - at[wi, i]) <= 0.15
                if not jw.any(): continue
                jj = np.flatnonzero(jw)[np.argmax(prel[i, jw])]
                t_wall.append(float(trel[i, jj]))
                if prel[i, jj] > -42.0:
                    t_wall_loud.append(float(trel[i, jj]))
                # Moved-wall +2.5 m control
                jm = np.abs(d - (at[wi, i] + 2.5)) <= 0.15
                if jm.any() and (at[wi, i] + 2.5) < (Dp if side in ("back", "front") else 15.0) - 0.6:
                    jjm = np.flatnonzero(jm)[np.argmax(prel[i, jm])]
                    t_mov.append(float(trel[i, jjm]))

    return {
        "villa": v,
        "outer_med_raw_dB": round(float(np.median(t_outer)), 2),
        "copy_med_rel_dB": round(float(np.median(t_copy)), 2) if t_copy else None,
        "wall_med_rel_dB": round(float(np.median(t_wall)), 2) if t_wall else None,
        "wall_loud_med_rel_dB": round(float(np.median(t_wall_loud)), 2) if t_wall_loud else None,
        "mov25_med_rel_dB": round(float(np.median(t_mov)), 2) if t_mov else None,
        "auc_wall_vs_copy_neg": round(auc(-np.array(t_wall), -np.array(t_copy)), 3),
        "auc_loud_vs_copy_neg": round(auc(-np.array(t_wall_loud), -np.array(t_copy)), 3) if t_wall_loud else None,
        "auc_mov25_vs_copy_neg": round(auc(-np.array(t_mov), -np.array(t_copy)), 3),
        "counts": {"copy": len(t_copy), "wall": len(t_wall), "wall_loud": len(t_wall_loud), "mov": len(t_mov)},
    }


def check_slab_vs_hollow_G502():
    """Compare G502 profile_shell REAL_hollow vs SHELL_fair_hollow vs SHELL_fair_slab outer wall tilt."""
    out = {}
    for prefix in ("REAL_hollow", "SHELL_fair_hollow", "SHELL_fair_slab"):
        ts = []
        for s in SIDES:
            q = np.load(f"{PROF_S}/{prefix}_G502_{s}.npz")
            P = np.mean(np.abs(q["S"].astype(np.complex128)) ** 2, axis=0)
            j0 = np.argmin(np.abs(q["d"] - 0.0))
            tl = 10 * np.log10(P[:, j0, 3] + 1e-30) - 10 * np.log10(P[:, j0, 0] + 1e-30)
            ts.extend(tl.tolist())
        out[prefix] = round(float(np.median(ts)), 2)
    return out


if __name__ == "__main__":
    print("=== Spectral Tilt (band 3 [4.0-4.8 GHz] minus band 0 [1.6-2.4 GHz], rel to outer wall) ===")
    print("G502 outer-wall raw tilt (hollow vs slab):", check_slab_vs_hollow_G502())
    print(f"  {'villa':>5} | {'out_raw':>7} {'copy':>6} {'wall':>6} {'w_loud':>6} {'mov25':>6} | {'AUC_w':>5} {'AUC_ld':>6} {'AUC_m25':>7} | counts")
    res = {}
    for v in VILLAS:
        r = run_villa(v); res[v] = r
        print(f"  {v:>5} | {r['outer_med_raw_dB']:7.2f} {r['copy_med_rel_dB']:6.2f} {r['wall_med_rel_dB']:6.2f} {str(r['wall_loud_med_rel_dB']):>6} {r['mov25_med_rel_dB']:6.2f} | {r['auc_wall_vs_copy_neg']:5.3f} {str(r['auc_loud_vs_copy_neg']):>6} {r['auc_mov25_vs_copy_neg']:7.3f} | {r['counts']}")
    with open("results/neon/spectral_tilt_results.json", "w") as f:
        json.dump({"g502_outer_hollow_vs_slab": check_slab_vs_hollow_G502(), "villas": res}, f, indent=2)
    print("Saved results/neon/spectral_tilt_results.json")
