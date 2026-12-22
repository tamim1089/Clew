"""Exact in-memory one-way channel gain extraction from data/oneside/colab_home/p4s3.tgz
and exact people_v4_router.py calculation for G501 & G502 (both ground floor 0 and upper floor 1).
Zero GPU, pure NumPy, single core, reads .tgz strictly in memory via tarfile + io.BytesIO.
"""
import os, sys, io, json, glob, tarfile, importlib, time
import numpy as np

os.environ.update(HARD="1", NOPEOPLE="1")
ROOT = "/home/hex/Clew"
sys.path.insert(0, f"{ROOT}/sim/lab")
sys.path.insert(0, f"{ROOT}/sim")

import people_v3_decide as DE
import villa as V

C0 = 299792458.0
F = np.linspace(1.6e9, 4.8e9, 401)
FC = 3.2e9
F1 = 3.5
SIDES = ("front", "back", "west", "east")
KTF = 1.380649e-23 * 290.0 * 10 ** 0.6
T = 120.0
TGZ = f"{ROOT}/data/oneside/colab_home/p4s3.tgz"
ECHO_DIR = f"{ROOT}/results/oneside/around/people/v4/s3/echo"
OUT_DIR = f"{ROOT}/results/neon"
os.makedirs(OUT_DIR, exist_ok=True)


def fill_antennas(I, a, tau, verts, n, fac, P, ant, fl):
    """Exact NumPy replica of people_v4.Field.fill."""
    have = sorted(set((I[:, 1] % 8).tolist()))
    A = np.array(ant)
    if len(have) == 8:
        return I, a, tau, verts, n, fac
    body = np.r_[
        np.c_[P, np.full(len(P), 1.2 + fl * F1)],
        np.c_[P, np.full(len(P), 0.2 + fl * F1)],
    ]
    out = []
    for j in range(8):
        near = min(have, key=lambda q: abs(q - j))
        k = np.flatnonzero(I[:, 1] % 8 == near)
        J = I[k].copy()
        J[:, 1] += j - near
        p = A[I[k, 0], I[k, 1]]
        p2 = A[J[:, 0], J[:, 1]]
        v = np.where((n[k] > 0)[:, None], verts[k, 0], body[I[k, 2]])
        u = v - p
        u = u / np.linalg.norm(u, axis=1)[:, None]
        R = tau[k].real * C0
        d = np.linalg.norm(p + R[:, None] * u - p2, axis=1) - R
        out.append((
            J,
            a[k] * np.exp(-2j * np.pi * FC * d / C0) * R / (R + d),
            tau[k] + d / C0,
            verts[k],
            n[k],
            fac[k],
        ))
    return tuple(np.concatenate([o[q] for o in out]) for q in range(6))


def compute_oneway_from_npz(data_bytes, fl):
    """Exact NumPy replica of people_v4_oneway.py on a single paths_<villa>_<floor>.npz."""
    Z = np.load(io.BytesIO(data_bytes), allow_pickle=False)
    P = Z["P"]
    stops = [(SIDES[int(a)], float(q)) for a, q in Z["stops"]]
    ant = Z["ant"]
    I = Z["I"].astype(np.int64)
    a_ = Z["a"]
    tau_ = Z["tau"]
    v_ = Z["verts"]
    n_ = Z["n"]
    fa_ = Z["fac"]
    tones = Z["tones"]
    nspot = len(P)
    nstop = len(stops)
    sw = str(Z["switches"])

    I, a_, tau_, v_, n_, fa_ = fill_antennas(I, a_, tau_, v_, n_, fa_, P, ant, fl)
    key = (I[:, 0] * 2 * nspot + I[:, 2]) * 16 + I[:, 1]
    o = np.argsort(key, kind="stable")
    key = key[o]; I = I[o]; a_ = a_[o]; tau_ = tau_[o]; fa_ = fa_[o]; n_ = n_[o]

    body = np.r_[
        np.c_[P, np.full(nspot, 1.2 + fl * F1)],
        np.c_[P, np.full(nspot, 0.2 + fl * F1)],
    ]

    # Tones used in people_v4_oneway.py
    hi_idx = np.flatnonzero(F > 4.4e9)[::8]
    al_idx = np.arange(0, len(F), 16)
    sub_idx = np.unique(np.concatenate([al_idx, hi_idx]))
    f_sub = F[sub_idx]
    is_al = np.isin(sub_idx, al_idx)
    is_hi = np.isin(sub_idx, hi_idx)

    # Interpolate fac onto f_sub
    x = np.interp(f_sub, tones, np.arange(len(tones)))
    f0 = np.minimum(x.astype(int), len(tones) - 2)
    fw = (x - f0).astype(np.float32)

    G = np.zeros((2, nstop, 2, nspot, 2), dtype=np.float64)
    D = np.zeros((nstop, 2, nspot), dtype=np.float64)
    M = np.zeros((nstop, 2, nspot), dtype=np.float64)
    N_touch = np.zeros((nstop, 2, nspot), dtype=np.float64)

    for st in range(nstop):
        st_ant_mean = ant[st].mean(0)
        for b in range(2 * nspot):
            h_idx = b // nspot
            s_idx = b % nspot
            D[st, h_idx, s_idx] = np.linalg.norm(st_ant_mean - body[b])
            k0 = (st * 2 * nspot + b) * 16
            i0, i1 = np.searchsorted(key, [k0, k0 + 16])
            if i1 <= i0:
                continue
            aa = a_[i0:i1]
            M[st, h_idx, s_idx] = float((np.abs(aa) ** 2).max())
            N_touch[st, h_idx, s_idx] = float(n_[i0:i1][np.argmax(np.abs(aa) ** 2)])
            tt = tau_[i0:i1]
            ff = fa_[i0:i1][:, f0] * (1.0 - fw) + fa_[i0:i1][:, f0 + 1] * fw
            W = aa.astype(np.complex128)[:, None] * np.exp(-2j * np.pi * tt.astype(np.complex128)[:, None] * (f_sub - FC)) * ff.astype(np.complex128)
            ants_k = I[i0:i1, 1]
            H16 = np.zeros((16, len(f_sub)), dtype=np.complex128)
            np.add.at(H16, ants_k, W)
            pwr = (np.abs(H16) ** 2)
            G[0, st, h_idx, s_idx, 0] = pwr[:8, is_al].mean()
            G[0, st, h_idx, s_idx, 1] = pwr[8:, is_al].mean()
            G[1, st, h_idx, s_idx, 0] = pwr[:8, is_hi].mean()
            G[1, st, h_idx, s_idx, 1] = pwr[8:, is_hi].mean()

    return dict(G=G, D=D, M=M, N=N_touch, P=P, stops=np.array([(SIDES.index(a), q) for a, q in stops]), ant=ant, switches=sw, f_al=F[al_idx], f_hi=F[hi_idx])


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
    t0 = time.time()
    print("=== Step 1: Extracting exact one-way gains G from p4s3.tgz IN MEMORY ===")
    oneway = {}
    with tarfile.open(TGZ, "r:gz") as tf:
        for v in ("G501", "G502"):
            for fl in (0, 1):
                name = f"p4s3/paths_{v}_{fl}.npz"
                data = tf.extractfile(tf.getmember(name)).read()
                res = compute_oneway_from_npz(data, fl)
                oneway[(v, fl)] = res
                np.savez(f"{OUT_DIR}/oneway_{v}_{fl}.npz", **res)
                G = res["G"]
                D = res["D"]
                # Compare to free-space at 3.2 GHz and 4.6 GHz
                fspl_32 = (C0 / 3.2e9 / (4 * np.pi * D)) ** 2
                fspl_46 = (C0 / 4.6e9 / (4 * np.pi * D)) ** 2
                g_32 = G[0].mean(-1)
                g_46 = G[1].mean(-1)
                loss_32 = -10 * np.log10(np.maximum(g_32 / fspl_32, 1e-30))
                loss_46 = -10 * np.log10(np.maximum(g_46 / fspl_46, 1e-30))
                print(
                    f"  {v} fl={fl}: P={len(res['P'])} spots | "
                    f"G_all (3.2 GHz) max-over-spot dB 10/50/90% = {np.round(10*np.log10(np.maximum(G[0].max(-1), 1e-30)), 1) if False else np.round(10*np.log10(np.quantile(G[0].max(-1), [.1,.5,.9])), 1)} | "
                    f"best-stop G_all(1.2m) dB 10/50/90% = {np.round(10*np.log10(np.quantile(g_32[:,0,:].max(0), [.1,.5,.9])), 1)} | "
                    f"best-stop G_hi(1.2m) dB 10/50/90% = {np.round(10*np.log10(np.quantile(g_46[:,0,:].max(0), [.1,.5,.9])), 1)} | "
                    f"excess loss vs FSPL (all links, 1.2m) 3.2/4.6 GHz med = {np.median(loss_32[:,0]):.1f}/{np.median(loss_46[:,0]):.1f} dB"
                )
    print(f"Extraction finished in {time.time() - t0:.1f} s\n")

    print("=== Step 2: Loading echo records for G501 & G502 (floors 0 & 1) ===")
    wall_counts = {}
    for v in ("G501", "G502"):
        os.environ["VILLA"] = v
        importlib.reload(V)
        for fl in (0, 1):
            P = oneway[(v, fl)]["P"]
            Wn = [[count_inner_walls(p, q, V.WALLS, 1.2 + fl * F1) for q in P] for p in P]
            wall_counts[(v, fl)] = np.array(Wn)
            offdiag = np.array(Wn)[~np.eye(len(P), dtype=bool)]
            print(f"  {v} fl={fl}: inner walls between spots med={np.median(offdiag):.1f}, max={offdiag.max()}")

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
    print(f"\nLoaded {len(B)} bodies ({sum(b['post']!='cat' for b in B)} people, {sum(b['post']=='cat' for b in B)} cats)")
    print("Empirical P(found | summed echo) bins [0,10,20,40,80,160,inf]:", rate.round(3))
    print("Counts per posture:", {p: sum(b["post"] == p for b in B) for p in ("standing", "sitting", "lying", "cat")})
    print("Radar itself (all 108 floors):", {p: round(float(np.mean([b["hit"] for b in B if b["post"] == p])), 3) for p in ("standing", "sitting", "lying", "cat")})

    # Audit A0 & m calibration against first-principles physics
    lam0 = C0 / 3.2e9
    A0 = 10 ** -1.4 * 1e-6 * 10 ** 0.6 * T / 2 / KTF
    m_by_post = {}
    for b in B:
        Z = oneway[(b["v"], b["fl"])]
        g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
        sel = g0 > np.quantile(g0, 0.6)
        m = np.median((b["own"] / (g0 ** 2 * A0))[sel])
        m_by_post.setdefault(b["post"], []).append(m)
    print("\n=== Step 3: Calibration Audit of m = own / (g0^2 * A0) at 3.2 GHz ===")
    print(f"A0 = {A0:.3e} ({10*np.log10(A0):.1f} dB)  [note: omits 4pi/lam0^2 = {4*np.pi/lam0**2:.1f} (+{10*np.log10(4*np.pi/lam0**2):.1f} dB), which cancels with (lam0/lam)^2]")
    for p in ("standing", "sitting", "lying", "cat"):
        arr = np.array(m_by_post[p])
        q = np.quantile(arr, [0.1, 0.5, 0.9])
        # Convert to effective sigma_eff * (4pi*dr/lam0)^2 by dividing by 4pi/lam0^2
        # For sigma = -11 dBsm (0.0794 m^2), implied dr_rms = lam0/(4pi) * sqrt(m / (sigma * 4pi/lam0^2))
        sigma_ref = 10 ** (-1.1 if p != "cat" else -1.5)
        dr_implied_mm = 1e3 * (lam0 / (4 * np.pi)) * np.sqrt(q[1] / (sigma_ref * 4 * np.pi / lam0 ** 2))
        print(f"  {p:8s}: m 10/50/90% = {np.round(10*np.log10(np.maximum(q, 1e-30)), 1)} dB | implied 1-axis dr_rms at {'-11' if p!='cat' else '-15'} dBsm = {dr_implied_mm:.2f} mm")

    # Compare router calc: exact people_v4_router.py (note: 2.4 GHz uses G[0] at 3.2 GHz in original draft!)
    def run_router(fc, pw, pps, Bw, ntone, tpk, nant, eps, cancel, wall_db=8.0, idx=np.arange(32), hours=T, still=0.0, use_fl=None):
        out = {}
        ratio = []
        lam = C0 / fc
        hi = int(fc > 4e9)
        for b in B:
            if use_fl is not None and b["fl"] != use_fl:
                continue
            Z = oneway[(b["v"], b["fl"])]
            Wn = wall_counts[(b["v"], b["fl"])]
            P = Z["P"]
            g = Z["G"][hi, :, b["h"], b["k"]].mean(-1)
            g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
            m = np.median((b["own"] / (g0 ** 2 * A0))[g0 > np.quantile(g0, 0.6)]) * (lam0 / lam) ** 2 * (lam0 / lam) ** 2 * 10 ** (-still / 10)
            for q in range(len(P)):
                d = np.hypot(*(P[q] - P[b["k"]]))
                if q == b["k"] or d < 1:
                    continue
                gr = (lam / 4 / np.pi / d) ** 2 * 10 ** (-wall_db * Wn[q][b["k"]] / 10)
                gd = np.maximum(Z["G"][hi, :, 0, q].mean(-1), 1e-30)
                mo = m * gr * g[idx]
                di = gd[idx]
                ratio += list(10 * np.log10(np.maximum(mo / di, 1e-30))[np.argsort(-mo / di)[:3]])
                n = pps * hours
                snr = di * pw * tpk / ntone / KTF
                samp = 10 ** (eps / 10) + 1 / snr
                S = (mo / di) / (samp / (n * ntone * nant) + 10 ** (cancel / 10))
                out.setdefault(b["post"], []).append(PF(S.sum()))
        return {k: round(float(np.mean(v)), 3) for k, v in out.items()}, np.quantile(ratio, [0.1, 0.5, 0.9]).round(1)

    eight = np.array([2, 6, 11, 15, 19, 23, 26, 30])
    profiles = [
        ("5 GHz, idle 28.6 pps, 20 MHz", 5.2e9, 0.2, 28.6, 20, 52, 1e-4),
        ("5 GHz, beacons 9.8 pps, 20 MHz", 5.2e9, 0.2, 9.8, 20, 52, 3e-4),
        ("5 GHz, steady 257 pps, 80 MHz", 5.2e9, 0.2, 257, 80, 234, 1e-4),
        ("2.4 GHz, idle 28.6 pps, 20 MHz", 2.44e9, 0.1, 28.6, 20, 52, 1e-4),
    ]
    print("\n=== Step 4: Exact people_v4_router.py Results (BOTH floors 0 & 1, WALL=8 dB) ===")
    for name, fc, pw, pps, Bw, nt, tp in profiles:
        print(f"\n[{name}]")
        for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
            a, q = run_router(fc, pw, pps, Bw, nt, tp, 16, eps, can)
            b_res, _ = run_router(fc, pw, pps, Bw, nt, tp, 4, eps, can, idx=eight, hours=3600.0)
            c_res, _ = run_router(fc, pw, pps, Bw, nt, tp, 16, eps, can, still=6.0)
            print(f"  eps={eps:3d}, can={can:3d} dB | 32p 2m: {a} | still(-6dB): {c_res} | 8u 4ant 60m: {b_res}")
        print(f"  mo/di top-3 places dB (10/50/90%): {q}")

    print("\n=== Step 5: Floor-by-Floor Breakdown (5 GHz idle 28.6 pps, 20 MHz, 32p 2m, WALL=8 dB) ===")
    for fl in (0, 1):
        print(f"  Floor {fl}:")
        for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
            a, q = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, eps, can, use_fl=fl)
            print(f"    eps={eps:3d}, can={can:3d}: {a} | mo/di={q}")

    print("\n=== Step 6: Ground Floor Only (matches original router.py scope, 5 GHz idle & steady) ===")
    for name, fc, pw, pps, Bw, nt, tp in [profiles[0], profiles[2], profiles[3]]:
        print(f"  {name} (fl=0):")
        for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
            a, q = run_router(fc, pw, pps, Bw, nt, tp, 16, eps, can, use_fl=0)
            print(f"    eps={eps:3d}, can={can:3d}: {a} | mo/di={q}")

    print("\n=== Step 7: Inner-Wall Loss Sensitivity (5 GHz idle 28.6 pps, 20 MHz, eps=-25, can=-60 & eps=-30, can=-80) ===")
    for wdb in (0.0, 4.0, 8.0, 12.0):
        a1, q1 = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -25, -60, wall_db=wdb)
        a2, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -30, -80, wall_db=wdb)
        print(f"  WALL={wdb:4.1f} dB | (-25,-60): {a1} | (-30,-80): {a2} | mo/di={q1}")

    print("\n=== Step 8: Decoupling CSI Error vs Direct-Cancellation Floor (5 GHz idle 28.6 pps, 20 MHz) ===")
    for eps in (-20, -25, -30):
        for can in (-50, -60, -70, -80):
            a, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, eps, can)
            print(f"  eps={eps:3d}, can={can:3d}: {a}")

    print("\n=== Step 9: Same-frequency Check — Monostatic Radar Gain vs Router Gain (dB) ===")
    # Direct comparison of S_router / own_radar per body (taking median over router spots)
    for fc, name in ((5.2e9, "5.2 GHz"), (2.44e9, "2.44 GHz")):
        hi = int(fc > 4e9)
        lam = C0 / fc
        pw = 0.2 if hi else 0.1
        nt = 52
        tp = 1e-4
        pps = 28.6
        gains_by_post = {}
        for b in B:
            if b["post"] == "cat":
                continue
            Z = oneway[(b["v"], b["fl"])]
            Wn = wall_counts[(b["v"], b["fl"])]
            P = Z["P"]
            g = Z["G"][hi, :, b["h"], b["k"]].mean(-1)
            g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30)
            m = np.median((b["own"] / (g0 ** 2 * A0))[g0 > np.quantile(g0, 0.6)]) * (lam0 / lam) ** 4
            own_sum = max(b["own"].sum(), 1e-9)
            for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
                for q in range(len(P)):
                    d = np.hypot(*(P[q] - P[b["k"]]))
                    if q == b["k"] or d < 1:
                        continue
                    gr = (lam / 4 / np.pi / d) ** 2 * 10 ** (-8.0 * Wn[q][b["k"]] / 10)
                    gd = np.maximum(Z["G"][hi, :, 0, q].mean(-1), 1e-30)
                    mo = m * gr * g
                    di = gd
                    snr = di * pw * tp / nt / KTF
                    samp = 10 ** (eps / 10) + 1 / snr
                    S = ((mo / di) / (samp / (pps * T * nt * 16) + 10 ** (can / 10))).sum()
                    gains_by_post.setdefault((eps, can, b["post"]), []).append(10 * np.log10(max(S, 1e-12) / own_sum))
        print(f"  {name} idle 28.6 pps (Delta S_router vs own_radar, dB, median [10%, 90%]):")
        for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
            parts = []
            for p in ("standing", "sitting", "lying"):
                qq = np.quantile(gains_by_post[(eps, can, p)], [0.1, 0.5, 0.9])
                parts.append(f"{p}: {qq[1]:+.1f} [{qq[0]:+.1f},{qq[2]:+.1f}]")
            print(f"    ({eps:3d},{can:3d}): " + " | ".join(parts))

    # Also compute Thermal-noise-limited router upper bound (eps=-999, can=-999)
    a_th, _ = run_router(5.2e9, 0.2, 28.6, 20, 52, 1e-4, 16, -200, -200)
    a_th_st, _ = run_router(5.2e9, 0.2, 257, 80, 234, 1e-4, 16, -200, -200)
    print(f"\n=== Thermal-noise-only ceiling (eps=-inf, can=-inf, 32p 2m) ===")
    print(f"  5 GHz idle 28.6 pps 20 MHz: {a_th}")
    print(f"  5 GHz steady 257 pps 80 MHz: {a_th_st}")

    # Also check exact people_v4_router.py direct call ratio for 2.4 GHz using 3.2 GHz vs 4.6 GHz
    print(f"\nTotal runtime: {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
