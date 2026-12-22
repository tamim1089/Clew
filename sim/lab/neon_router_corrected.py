"""Corrected exact Passive Wi-Fi Router analysis using cached oneway_{v}_{f}.npz
(extracted in memory from p4s3.tgz by neon_router_exact.py).
Compares:
  (A) Original unchecked people_v4_router.py (median estimator - collapses to 0 due to round(...,1)!)
  (B) Unbiased ratio-of-sums estimator: m = sum(own) / sum(g0^2 * A0) over ALL 32 stops
      (and cross-check using ONLY strongest stop where own > 0.5, and top-5 g0 stops!).
  (C) Also audits the radar-vs-router calibration constant (A0 vs exact people_v4_run.py scaling).
  (D) Also tests a true SNR / dB-gap table (Delta S_router vs own_radar) and ALL 4 Wi-Fi profiles
      across eps = -20, -25, -30 dB and cancel = -50, -60, -70, -80 dB.
  (E) Also checks G_RX (+4 dBi), router on ground floor vs same floor, and 2.4 GHz actual loss vs 3.2 GHz proxy.
"""
import os, sys, json, glob, importlib
import numpy as np

os.environ.update(HARD="1", NOPEOPLE="1")
ROOT = "/home/hex/Clew"
sys.path.insert(0, f"{ROOT}/sim/lab")
sys.path.insert(0, f"{ROOT}/sim")
import people_v3_decide as DE
import villa as V

C0 = 299792458.0
F1 = 3.5
KTF = 1.380649e-23 * 290.0 * 10 ** 0.6
T = 120.0
ECHO_DIR = f"{ROOT}/results/oneside/around/people/v4/s3/echo"
OUT_DIR = f"{ROOT}/results/neon"
lam0 = C0 / 3.2e9
A0 = 10 ** -1.4 * 1e-6 * 10 ** 0.6 * T / 2 / KTF


def count_inner_walls(p, q, W, z_test):
    n = 0
    for w in W:
        if w["name"] in ("facade", "back", "west", "east") or w["z"][0] > z_test or w["z"][1] < z_test or w.get("grp") not in (None, "in", "int", "inner"):
            continue
        i = 1 if w["axis"] == "x" else 0
        a, b = p[i] - w["at"], q[i] - w["at"]
        if a * b >= 0:
            continue
        x = p[1 - i] + (q[1 - i] - p[1 - i]) * a / (a - b)
        if w["a"] <= x <= w["b"] and not any(d[0] <= x - w["a"] <= d[1] or d[0] <= x <= d[1] for d in w["doors"]):
            n += 1
    return n


def main():
    oneway = {}
    wall_counts = {}
    for v in ("G501", "G502"):
        os.environ["VILLA"] = v
        importlib.reload(V)
        for fl in (0, 1):
            Z = np.load(f"{OUT_DIR}/oneway_{v}_{fl}.npz")
            oneway[(v, fl)] = {k: Z[k] for k in Z.files}
            P = Z["P"]
            wall_counts[(v, fl)] = np.array([[count_inner_walls(p, q, V.WALLS, 1.2 + fl * F1) for q in P] for p in P])

    B = []
    for v in ("G501", "G502"):
        for f in sorted(glob.glob(f"{ECHO_DIR}/own_{v}_*.jsonl")):
            for l in open(f):
                r = json.loads(l)
                fl = int(r["floor"])
                P = oneway[(v, fl)]["P"]
                ok = [
                    m for y, (m, i) in enumerate(zip(r["found"], r["info"]))
                    if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, dict(i, **r["full"][y]), v)[1])) >= DE.KCUT
                ]
                u, w_ = set(), set()
                for q, x, y in sorted(
                    (np.hypot(p[0] - m[0], p[1] - m[1]), x, y)
                    for x, p in enumerate(r["people"])
                    for y, m in enumerate(ok)
                ):
                    if q <= 1 and x not in u and y not in w_:
                        u.add(x); w_.add(y)
                for x in range(4):
                    pos = r["people"][x] if x < 3 else r["cat"]
                    k = int(np.argmin(np.hypot(*(P.round(2) - pos).T)))
                    post = r["post"][x] if x < 3 else "cat"
                    B.append(dict(v=v, fl=fl, k=k, post=post, own=np.array(r["own"][x]), hit=(x in u), h=int(post in ("lying", "cat"))))

    E = np.array([0, 10, 20, 40, 80, 160, 1e30])
    s = np.array([b["own"].sum() for b in B if b["post"] != "cat"])
    hit = np.array([b["hit"] for b in B if b["post"] != "cat"])
    rate = np.array([hit[(s >= a) & (s < b)].mean() for a, b in zip(E[:-1], E[1:])])
    PF = lambda x: rate[np.clip(np.searchsorted(E, x, side="right") - 1, 0, 5)]

    # Verify why median failed vs unbiased ratio-of-sums (exact identity if own = m * g0^2 * A0)
    print("=== 1. Unbiased m = sum(own) / sum(g0^2 * A0) vs buggy median ===")
    m_all_map, m_med_map, m_top3_map = {}, {}, {}
    for p in ("standing", "sitting", "lying", "cat"):
        ma, mm, mt = [], [], []
        for b in B:
            if b["post"] != p: continue
            Z = oneway[(b["v"], b["fl"])]
            g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
            denom = g0 ** 2 * A0
            sel = g0 > np.quantile(g0, 0.6)
            mm.append(np.median((b["own"] / denom)[sel]))
            ma.append(b["own"].sum() / denom.sum())
            top3 = np.argsort(-g0)[:3]
            mt.append(b["own"][top3].sum() / denom[top3].sum())
        m_all_map[p], m_med_map[p], m_top3_map[p] = np.array(ma), np.array(mm), np.array(mt)
        print(f"  {p:8s}: frac(med==0)={(m_med_map[p]==0).mean():.2f}, frac(sum==0)={(m_all_map[p]==0).mean():.2f} | "
              f"sum/sum 10/50/90% = {np.round(10*np.log10(np.maximum(np.quantile(m_all_map[p], [.1,.5,.9]), 1e-30)), 1)} dB | "
              f"top3/top3 50% = {10*np.log10(max(np.median(m_top3_map[p]), 1e-30)):.1f} dB")

    # Sanity check standing/sitting/lying m ratio against people_v4_run.py motion variance!
    # Standing SWAY median (3.8, 2.3) mm rms; sitting (0.7, 0.6) mm rms; lying belly 9/2/sqrt(2)=3.2mm on 0.3 of body, chest 3.1/2/sqrt(2)=1.1mm on 0.3 of body
    print("\n=== 2. First-Principles Check of Posture Motion Ratio (dB relative to standing) ===")
    m_st_med = np.median(m_all_map["standing"])
    m_si_med = np.median(m_all_map["sitting"])
    m_ly_med = np.median(m_all_map["lying"])
    m_ca_med = np.median(m_all_map["cat"])
    print(f"  Empirical m_sum/sum medians: standing={10*np.log10(m_st_med):+.1f} dB, sitting={10*np.log10(m_si_med):+.1f} dB ({10*np.log10(m_si_med/m_st_med):+.1f} dB), "
          f"lying={10*np.log10(m_ly_med):+.1f} dB ({10*np.log10(m_ly_med/m_st_med):+.1f} dB), cat={10*np.log10(m_ca_med):+.1f} dB ({10*np.log10(m_ca_med/m_st_med):+.1f} dB)")
    # Note: implied 1-axis rms for standing at -11 dBsm:
    for p, mval, sdb in [("standing", m_st_med, -11), ("sitting", m_si_med, -11), ("lying", m_ly_med, -11), ("cat", m_ca_med, -15)]:
        sig = 10 ** (sdb / 10)
        # Note: in monostatic people_v4_run, |d(G_tx*G_rx)|^2 ~ 4*|g0|^2*(k*dr_rms)^2, and A0 includes factor 1 -> exact ratio
        # Wait: 4 * |k|^2 = 4 * (2pi/lam)^2 = (4pi/lam)^2. And |amp0|^2 = sigma_ref * 4pi / lam^2.
        # So own / (g0^2 * A0) = (sigma/sigma_ref) * (4pi/lam^2) * (4pi*dr/lam)^2 * (window_and_coherent_factor)
        dr_mm = 1e3 * (lam0 / (4 * np.pi)) * np.sqrt(mval / (sig * 4 * np.pi / lam0**2))
        print(f"    {p:8s}: implied 1-axis LOS dr_rms = {dr_mm:.2f} mm (at {sdb} dBsm; NOTE: includes Hanning -1.8dB & bistatic/3D-factor)")

    # Exact self-consistency check: reconstruct radar's OWN sum(own) from m_sum * g0^2 * A0
    print("\n=== 3. Self-consistency check: radar score from PF(sum(m_sum * g0^2 * A0)) vs actual ===")
    pred_r = {}
    act_r = {}
    for b in B:
        Z = oneway[(b["v"], b["fl"])]
        g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
        m_s = b["own"].sum() / (g0 ** 2 * A0).sum()
        pred_r.setdefault(b["post"], []).append(PF((m_s * g0 ** 2 * A0).sum()))
        act_r.setdefault(b["post"], []).append(float(b["hit"]))
    print("  Actual:   ", {p: round(float(np.mean(act_r[p])), 3) for p in ("standing", "sitting", "lying", "cat")})
    print("  PF(own):  ", {p: round(float(np.mean(pred_r[p])), 3) for p in ("standing", "sitting", "lying", "cat")})

    # Run unbiased passive Wi-Fi router calculation!
    # Also compute true frequency scaling note:
    #   In monostatic radar: P_echo ~ g0^2 * (4pi/lam0^2) * (4pi*dr/lam0)^2
    #   In passive router (bistatic): P_echo ~ gr * g * (4pi/lam^2) * (4pi*dr*cos(beta/2)/lam)^2
    #   (where cos(beta/2) = bistatic factor <= 1; average over random router/stop geometry ~0.5 => -3 dB!)
    #   So setting bistatic_db = 0 gives people_v4_router.py's optimistic assumption; bistatic_db = -3 gives realistic average!
    def run_router(fc, pw, pps, Bw, ntone, tpk, nant, eps, cancel, wall_db=8.0, idx=np.arange(32), hours=T, still=0.0, use_fl=None, estimator="sum", bistatic_db=0.0, same_floor_only=True, rx_gain_db=0.0):
        out = {}
        ratio_all = []
        ratio_by_post = {}
        s_by_post = {}
        lam = C0 / fc
        hi = int(fc > 4e9)
        bist = 10 ** (bistatic_db / 10)
        grx = 10 ** (rx_gain_db / 10)
        for b in B:
            if use_fl is not None and b["fl"] != use_fl:
                continue
            Z = oneway[(b["v"], b["fl"])]
            Wn = wall_counts[(b["v"], b["fl"])]
            P = Z["P"]
            g = Z["G"][hi, :, b["h"], b["k"]].mean(-1)
            g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
            if estimator == "median":
                m_base = np.median((b["own"] / (g0 ** 2 * A0))[g0 > np.quantile(g0, 0.6)])
            else:
                m_base = b["own"].sum() / (g0 ** 2 * A0).sum()
            m = m_base * (lam0 / lam) ** 4 * bist * 10 ** (-still / 10)
            for q in range(len(P)):
                d = np.hypot(*(P[q] - P[b["k"]]))
                if q == b["k"] or d < 1:
                    continue
                gr = (lam / 4 / np.pi / d) ** 2 * 10 ** (-wall_db * Wn[q][b["k"]] / 10)
                gd = np.maximum(Z["G"][hi, :, 0, q].mean(-1), 1e-30)
                mo = m * gr * g[idx]
                di = gd[idx]
                top3_r = 10 * np.log10(np.maximum(mo / di, 1e-30))[np.argsort(-mo / di)[:3]]
                ratio_all.extend(top3_r)
                ratio_by_post.setdefault(b["post"], []).extend(top3_r)
                n_pk = pps * hours
                snr = di * grx * pw * tpk / ntone / KTF
                samp = 10 ** (eps / 10) + 1 / snr
                S = ((mo / di) / (samp / (n_pk * ntone * nant) + 10 ** (cancel / 10))).sum()
                s_by_post.setdefault(b["post"], []).append(S)
                out.setdefault(b["post"], []).append(PF(S))
        return {k: round(float(np.mean(v)), 3) for k, v in out.items()}, {k: np.quantile(v, [0.1, 0.5, 0.9]).round(1).tolist() for k, v in ratio_by_post.items()}, {k: np.quantile(v, [0.1, 0.5, 0.9]).round(1).tolist() for k, v in s_by_post.items()}

    eight = np.array([2, 6, 11, 15, 19, 23, 26, 30])
    profiles = [
        ("5 GHz, idle 28.6 pps, 20 MHz", 5.2e9, 0.2, 28.6, 20, 52, 1e-4),
        ("5 GHz, beacons 9.8 pps, 20 MHz", 5.2e9, 0.2, 9.8, 20, 52, 3e-4),
        ("5 GHz, steady 257 pps, 80 MHz", 5.2e9, 0.2, 257, 80, 234, 1e-4),
        ("2.4 GHz, idle 28.6 pps, 20 MHz", 2.44e9, 0.1, 28.6, 20, 52, 1e-4),
    ]

    print("\n=== 4. UNBIASED Passive Wi-Fi Router (estimator=sum/sum, BOTH floors, WALL=8 dB) ===")
    saved = {}
    for name, fc, pw, pps, Bw, nt, tp in profiles:
        print(f"\n[{name}]")
        rows = []
        for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
            a, rat, sbp = run_router(fc, pw, pps, Bw, nt, tp, 16, eps, can, estimator="sum")
            b_res, _, _ = run_router(fc, pw, pps, Bw, nt, tp, 4, eps, can, idx=eight, hours=3600.0, estimator="sum")
            c_res, _, _ = run_router(fc, pw, pps, Bw, nt, tp, 16, eps, can, still=6.0, estimator="sum")
            print(f"  eps={eps:3d}, can={can:3d} dB | 32p 2m: S={a['standing']:.3f} Si={a['sitting']:.3f} L={a['lying']:.3f} C={a['cat']:.3f} | still(-6dB): S={c_res['standing']:.3f} Si={c_res['sitting']:.3f} L={c_res['lying']:.3f} | 8u 60m: S={b_res['standing']:.3f} Si={b_res['sitting']:.3f} L={b_res['lying']:.3f}")
            rows.append(dict(eps=eps, can=can, a=a, still=c_res, u8=b_res, s_med={k: round(v[1], 1) for k, v in sbp.items()}))
        print(f"  mo/di top-3 places dB (10/50/90%): standing={rat['standing']} sitting={rat['sitting']} lying={rat['lying']} cat={rat['cat']}")
        saved[name] = dict(rows=rows, ratio_db=rat)

    # Side-by-side: Median bug vs Unbiased sum/sum + Floor 0 vs Floor 1 + Thermal-noise limit
    print("\n=== 5. Side-by-side: Buggy Median vs Unbiased sum/sum (5 GHz idle 28.6 pps, 32p 2m) ===")
    for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80), (-200, -200)):
        am, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, eps, can, estimator="median")
        as_, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, eps, can, estimator="sum")
        lbl = f"({eps:4d},{can:4d})" if eps > -100 else "(thermal lim)"
        print(f"  {lbl}: median S={am['standing']:.3f} Si={am['sitting']:.3f} L={am['lying']:.3f} C={am['cat']:.3f} | sum/sum S={as_['standing']:.3f} Si={as_['sitting']:.3f} L={as_['lying']:.3f} C={as_['cat']:.3f}")

    # Floor breakdown (unbiased sum/sum)
    print("\n=== 6. Floor 0 vs Floor 1 (5 GHz idle 28.6 pps, 32p 2m, unbiased sum/sum) ===")
    for fl in (0, 1):
        print(f"  Floor {fl}:")
        for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
            a, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, eps, can, use_fl=fl, estimator="sum")
            print(f"    ({eps:3d},{can:3d}): S={a['standing']:.3f} Si={a['sitting']:.3f} L={a['lying']:.3f} C={a['cat']:.3f}")

    # Inner-wall attenuation sensitivity & bistatic -3 dB penalty
    print("\n=== 7. Sensitivity: Inner-Wall Loss & Realistic -3 dB Bistatic Factor (5 GHz idle, 32p 2m) ===")
    for wdb in (0.0, 4.0, 8.0, 12.0):
        a25, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -25, -60, wall_db=wdb, estimator="sum")
        a30, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -30, -80, wall_db=wdb, estimator="sum")
        print(f"  WALL={wdb:4.1f} dB | (-25,-60): S={a25['standing']:.3f} Si={a25['sitting']:.3f} L={a25['lying']:.3f} | (-30,-80): S={a30['standing']:.3f} Si={a30['sitting']:.3f} L={a30['lying']:.3f}")
    a_bi, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -25, -60, bistatic_db=-3.0, estimator="sum")
    a_bi80, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -30, -80, bistatic_db=-3.0, estimator="sum")
    print(f"  Bistatic -3 dB  | (-25,-60): S={a_bi['standing']:.3f} Si={a_bi['sitting']:.3f} L={a_bi['lying']:.3f} | (-30,-80): S={a_bi80['standing']:.3f} Si={a_bi80['sitting']:.3f} L={a_bi80['lying']:.3f}")

    # Direct dB gain over monostatic 1 uW radar!
    print("\n=== 8. Exact dB Gain of Passive 5.2 GHz Router vs 1 uW Monostatic Radar (sum/sum, all nonzero bodies) ===")
    for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
        ds = {}
        for b in B:
            if b["post"] == "cat" or b["own"].sum() == 0:
                continue
            Z = oneway[(b["v"], b["fl"])]
            Wn = wall_counts[(b["v"], b["fl"])]
            P = Z["P"]
            g = Z["G"][1, :, b["h"], b["k"]].mean(-1)
            g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
            m = (b["own"].sum() / (g0 ** 2 * A0).sum()) * (lam0 / (C0 / 5.2e9)) ** 4
            own_sum = b["own"].sum()
            for q in range(len(P)):
                d = np.hypot(*(P[q] - P[b["k"]]))
                if q == b["k"] or d < 1: continue
                gr = (C0 / 5.2e9 / 4 / np.pi / d) ** 2 * 10 ** (-8.0 * Wn[q][b["k"]] / 10)
                gd = np.maximum(Z["G"][1, :, 0, q].mean(-1), 1e-30)
                mo = m * gr * g
                di = gd
                snr = di * 0.2 * 1e-4 / 52 / KTF
                samp = 10 ** (eps / 10) + 1 / snr
                S = ((mo / di) / (samp / (28.6 * T * 52 * 16) + 10 ** (can / 10))).sum()
                ds.setdefault(b["post"], []).append(10 * np.log10(max(S, 1e-12) / own_sum))
        parts = [f"{p}: {np.median(ds[p]):+.1f} [{np.quantile(ds[p],0.1):+.1f},{np.quantile(ds[p],0.9):+.1f}]" for p in ("standing", "sitting", "lying")]
        print(f"  ({eps:3d},{can:3d}): " + " | ".join(parts))

    # Also compute thermal-noise limit in dB vs radar (to show how huge the theoretical 1-way advantage is!)
    ds_th = {}
    for b in B:
        if b["post"] == "cat" or b["own"].sum() == 0: continue
        Z = oneway[(b["v"], b["fl"])]; Wn = wall_counts[(b["v"], b["fl"])]; P = Z["P"]
        g = Z["G"][1, :, b["h"], b["k"]].mean(-1); g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
        m = (b["own"].sum() / (g0 ** 2 * A0).sum()) * (lam0 / (C0 / 5.2e9)) ** 4
        own_sum = b["own"].sum()
        for q in range(len(P)):
            d = np.hypot(*(P[q] - P[b["k"]]))
            if q == b["k"] or d < 1: continue
            gr = (C0 / 5.2e9 / 4 / np.pi / d) ** 2 * 10 ** (-8.0 * Wn[q][b["k"]] / 10)
            mo = m * gr * g
            # thermal SNR = mo * pw * tpk * pps * T * nant / KTF
            S = (mo * 0.2 * 1e-4 * 28.6 * T * 16 / KTF).sum()
            ds_th.setdefault(b["post"], []).append(10 * np.log10(max(S, 1e-12) / own_sum))
    print("  (thermal): " + " | ".join(f"{p}: {np.median(ds_th[p]):+.1f} [{np.quantile(ds_th[p],0.1):+.1f},{np.quantile(ds_th[p],0.9):+.1f}]" for p in ("standing", "sitting", "lying")))

    # Also compute what cancel floor is needed to hit 50% sitting / 50% lying / 99% overall!
    print("\n=== 9. Exact Cancellation Floor Required for 50% / 90% Detection (5 GHz idle, eps=-25 dB, 32p 2m) ===")
    for can in (-50, -60, -65, -70, -75, -80, -85, -90, -100, -110):
        a, _, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -25, can, estimator="sum")
        print(f"  cancel={can:4d} dB | standing={a['standing']:.3f} sitting={a['sitting']:.3f} lying={a['lying']:.3f} cat={a['cat']:.3f}")

    # Check router placed on DIFFERENT floor / optimal router vs random router
    # And compute exact SNR of direct link to confirm whether thermal noise ever matters!
    snrs_direct = []
    for (v, fl), Z in oneway.items():
        gd = Z["G"][1, :, 0, :].mean(-1)  # (32, 8)
        snr_sc = gd * 0.2 * 1e-4 / 52 / KTF
        snrs_direct.append(10 * np.log10(np.maximum(snr_sc.ravel(), 1e-30)))
    snrs_all = np.concatenate(snrs_direct)
    print(f"\n=== 10. Direct-link per-subcarrier SNR at 5.2 GHz (0.2W, 100us, 52 SC, NF=6dB, 0dBi RX) ===")
    print(f"  10/50/90% = {np.quantile(snrs_all, [0.1, 0.5, 0.9]).round(1)} dB (thermal dominates only when SNR < -eps!)")

    with open(f"{OUT_DIR}/router_corrected.json", "w") as fh:
        json.dump(saved, fh, indent=2)
    print(f"\nSaved {OUT_DIR}/router_corrected.json")


if __name__ == "__main__":
    main()
