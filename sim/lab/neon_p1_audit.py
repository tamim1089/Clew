"""Neon P1 Quantitative Audit: Missing vs Buried vs Lost-in-Processing on Repaired G502.

Uses verified post-11:40 files in results/oneside/around/profile_shell/:
  REAL_hollow_G502_{west,east,front,back}.npz
  SHELL_fair_hollow_G502_{west,east,front,back}.npz
"""
import os, sys, json, importlib
os.environ["HARD"] = "1"
os.environ["VILLA"] = "G502"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
import villa as V

def run_audit():
    ps_dir = "results/oneside/around/profile_shell"
    Dp = V.OUT["depth"]
    dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1.0)
    dI = 0.10 * (np.sqrt(V.HB_EPS * V.EPSF.get("in", 1.0)) - 1.0)
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)

    q0 = np.load(os.path.join(ps_dir, "REAL_hollow_G502_east.npz"))
    print("NPZ keys:", q0.files, {k: q0[k].shape for k in q0.files})

    # Inspect how bare_house_heard.py builds M from S!
    # In profile_shell npz: S has shape (n_rows?, nx, nd) or (n_sub, nx, nd)
    summary = []
    tot_m = 0.0; coh_heard_45 = 0.0; coh_heard_55 = 0.0; mv_heard_45 = 0.0; incoh_heard_3db = 0.0
    for side in ("west", "east", "front", "back"):
        qr = np.load(os.path.join(ps_dir, f"REAL_hollow_G502_{side}.npz"))
        qs = np.load(os.path.join(ps_dir, f"SHELL_fair_hollow_G502_{side}.npz"))
        Sr = qr["S"]; Ss = qs["S"]
        xc = qr["x"]; ds = qr["d"]
        # S has shape (6, nx, nd, 4) -> mean power across 6 height-pairs and 4 subbands
        P_diff = np.mean(np.abs(Sr - Ss) ** 2, axis=(0, 3))
        P_real = np.mean(np.abs(Sr) ** 2, axis=(0, 3))
        P_shel = np.mean(np.abs(Ss) ** 2, axis=(0, 3))

        # Normalize to outer-wall peak (d < 0.25 m)
        d_out = np.abs(ds) < 0.25
        if d_out.any():
            p0 = float(np.nanmedian(P_real[:, d_out].max(1)))
        else:
            p0 = float(np.nanpercentile(P_real, 99.5))
        db_diff = 10.0 * np.log10(P_diff / (p0 + 1e-30) + 1e-30)
        db_real = 10.0 * np.log10(P_real / (p0 + 1e-30) + 1e-30)
        db_shel = 10.0 * np.log10(P_shel / (p0 + 1e-30) + 1e-30)
        # Estimate thermal/numerical floor far from walls (or deep ds > 10 m)
        floor_db = float(np.nanmedian(db_diff[:, ds > (ds.max() - 1.5)]))

        ax = "x" if side in ("front", "back") else "y"
        place = dict(west=lambda u: u, east=lambda u: 15.0 - u, back=lambda u: Dp - u, front=lambda u: u)[side]
        FW = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == ax]
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
        L_side = 15.0 if side in ("front", "back") else Dp
        tell = (xc > 0.5) & (xc < L_side - 0.5) & ~near(xc, o.get("doors", []), 0.3)

        P_arr = np.array([p for w, p in FW])
        has = np.array([(xc > w["a"]) & (xc < w["b"]) & ~near(xc, w["doors"], 0) & tell for w, p in FW])
        ord_w = np.array([(has & (P_arr[:, None] < p - 0.02)).sum(0) for p in P_arr])
        at = P_arr[:, None] + dO + dI * ord_w

        print(f"\n=== SIDE {side.upper()} (p0={10*np.log10(p0+1e-30):.1f} dB, diff_floor={floor_db:.1f} dB) ===")
        s_tot = 0.0; s_coh45 = 0.0; s_coh55 = 0.0; s_incoh = 0.0; s_mv = 0.0
        for n_i, (w, p) in enumerate(FW):
            idx = np.flatnonzero(has[n_i])
            if not len(idx): continue
            d_vals, sh_vals, in_vals, mv_vals = [], [], [], []
            for i in idx:
                j0 = np.argmin(np.abs(ds - at[n_i, i]))
                win = slice(max(0, j0 - 4), min(len(ds), j0 + 5))
                pk_d = float(np.nanmax(db_diff[i, win]))
                pk_s = float(np.nanmax(db_shel[i, win]))
                pk_r = float(np.nanmax(db_real[i, win]))
                d_vals.append(pk_d); sh_vals.append(pk_s); in_vals.append(pk_r - pk_s)
                # Moved-wall +2.5 m control
                dm = at[n_i, i] + 2.5
                if dm < ds.max() - 0.2:
                    jm = np.argmin(np.abs(ds - dm))
                    mv_vals.append(float(np.nanmax(db_diff[i, max(0, jm-4):min(len(ds), jm+5)])))
            d_vals = np.array(d_vals); sh_vals = np.array(sh_vals); in_vals = np.array(in_vals)
            mv_vals = np.array(mv_vals) if mv_vals else np.array([-99.0])
            sinr = d_vals - sh_vals
            lm = len(idx) * (xc[1] - xc[0])
            c45 = (d_vals > -45.0).mean(); c55 = (d_vals > -55.0).mean(); ic3 = (in_vals > 3.0).mean()
            mv45 = (mv_vals > -45.0).mean()
            s_tot += lm; s_coh45 += c45 * lm; s_coh55 += c55 * lm; s_incoh += ic3 * lm; s_mv += mv45 * lm
            row = dict(side=side, wall=w["name"], depth=round(p, 2), ord=int(np.median(ord_w[n_i, idx])),
                       len_m=round(lm, 2), coh_med_db=round(float(np.median(d_vals)), 1),
                       shel_med_db=round(float(np.median(sh_vals)), 1),
                       sinr_med_db=round(float(np.median(sinr)), 1),
                       incoh_diff_db=round(float(np.median(in_vals)), 1),
                       coh45=round(float(c45), 3), coh55=round(float(c55), 3),
                       incoh3=round(float(ic3), 3), mv45=round(float(mv45), 3))
            summary.append(row)
            print(f"  {w['name']:12s} d={p:5.2f}m ord={row['ord']} L={lm:4.1f}m | coh={row['coh_med_db']:5.1f} dB, shell={row['shel_med_db']:5.1f} dB, SINR={row['sinr_med_db']:+5.1f} dB | incoh_dB={row['incoh_diff_db']:+5.1f} | coh>-45:{c45:.2f} >-55:{c55:.2f} (mv:{mv45:.2f}) incoh>3dB:{ic3:.2f}")
        tot_m += s_tot; coh_heard_45 += s_coh45; coh_heard_55 += s_coh55; incoh_heard_3db += s_incoh; mv_heard_45 += s_mv
        print(f"  SIDE TOTAL ({s_tot:.1f}m): coh>-45={s_coh45/max(s_tot,1e-9):.3f}, coh>-55={s_coh55/max(s_tot,1e-9):.3f}, mv>-45={s_mv/max(s_tot,1e-9):.3f}, incoh>3dB={s_incoh/max(s_tot,1e-9):.3f}")

    print(f"\nALL 4 SIDES ({tot_m:.1f}m seen-metres): coh>-45={coh_heard_45/tot_m:.3f}, coh>-55={coh_heard_55/tot_m:.3f}, mv>-45={mv_heard_45/tot_m:.3f}, incoh>3dB={incoh_heard_3db/tot_m:.3f}")
    with open("results/neon/neon_p1_audit.json", "w") as f:
        json.dump(summary, f, indent=2)

if __name__ == "__main__":
    run_audit()
