"""People detector v2: change image with receiver noise, a threshold fixed from no-motion scans,
one detection per blob, and two-truck layouts. All results are simulated (Sionna deterministic
ray tracing, bldgD and breathD, plus complex white receiver noise drawn here).

Frames per floor scan:
  (a) breathing:  frame 1 = bldgD + noise, frame 2 = breathD + noise (people moved 5 mm)
  (b) no motion:  frame 1 = bldgD + noise, frame 2 = bldgD + new noise
Change image = image former applied to frame 2 - frame 1. Image formers: back-projection
(same maths as e4_image._bp_chunk, comp 'phys') and the mirror model (same maths as
e10_specular._family, comp 'phys'), both rewritten here with a seed axis so the geometry is
computed once for all noise seeds. The self-check proves they equal the originals.

Both formers are linear in the data, so one noise image per seed serves both cases and all noise
levels: case (a) = image(D) + s * image(n), case (b) = s * image(n).

Threshold (fixed before any breathing case is scored): image magnitude / per-pixel noise rms
(rms over K_MAP noise-only seeds, smoothed), maximum over the building footprint; the threshold
is the largest such maximum over K_CAL further no-motion scans, so 0 of K_CAL calibration scans
alarm (target about 1 false alarm per 21 floor scans). Scored on K_TEST fresh seeds.

Usage (desktop ~/clew): python sim/people2.py check | run [layouts...]
"""
import os, sys, json, time
import numpy as np
from scipy.ndimage import label, binary_dilation, gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("CLEW_DET", "1")
import e4_image as E
import e10_specular as S
import building as B

OUT = os.path.expanduser("~/clew/people2")
NPROC = int(os.environ.get("CLEW_NPROC", "8"))
BLK = 256                                       # pairs per block (also the noise RNG unit)
K_MAP, K_CAL = 10, 20                           # noise seeds: noise map, threshold
K_TEST = int(os.environ.get("CLEW_KTEST", "20"))  # fresh noise seeds for scoring (same seeds for cases a and b)
HIT_M = 0.5                                     # a detection within 0.5 m of the box centre is a hit
ASSOC_M = 0.3                                   # blobs closer than 2 x 0.3 m are one detection
LAYOUTS = {"S+N": ((0, 2), "intra"), "S+E": ((0, 1), "multi"), "all4": ((0, 1, 2, 3), "multi")}

# Receiver noise per measurement (one frequency step, one Tx-Rx pair, one frame), from plan 5.4:
# noise = kTB + NF = -174 dBm/Hz + 40 dB (10 kHz) + 6 dB = -128 dBm; receive antenna 10 dBi.
# Sionna H uses isotropic antennas, so received power = EIRP + 10 dBi + 20 log10 |H|.
# sigma_H^2 = noise / (EIRP * Gr).
NOISE_DBM, GR_DBI = -128.0, 10.0
SNR_LEVELS = {                                  # name: EIRP (dBm)
    "plan_example_EIRP+10dBm": 10.0,            # source: plan 5.4 worked example, 0 dBm + 10 dBi
    "US_legal_EIRP-11dBm": -11.0,               # source: plan 5.4, -41.3 dBm/MHz over 1 GHz
    "stress_EIRP-31dBm": -31.0,                 # assumed: 20 dB below legal, to find where it breaks
}


def sigma_h(eirp_dbm):
    return float(10 ** ((NOISE_DBM - eirp_dbm - GR_DBI) / 20))


# ---------- grids: detection only inside the building footprint (outline seen by truck cameras)
BX = np.nonzero((E.XC > 0) & (E.XC < 12))[0]; BY = np.nonzero((E.YC > 0) & (E.YC < 8))[0]
XB, YB = E.XC[BX], E.YC[BY]                     # 120 x 80 pixels of 10 cm
XC2 = 0.5 * (E.XE2[:-1] + E.XE2[1:]); YC2 = 0.5 * (E.YE2[:-1] + E.YE2[1:])
MX = np.nonzero((XC2 > 0) & (XC2 < 12))[0]; MY = np.nonzero((YC2 > 0) & (YC2 < 8))[0]
XM, YM = XC2[MX], YC2[MY]                       # 60 x 40 cubes of 20 cm

_W = {}                                         # shared with forked workers


def _noise(cfg, k, j, n):
    """Unit difference noise for seed k, pair block j: n2 - n1, each CN(0, 1) per (pair, freq)."""
    rng = np.random.default_rng([cfg, k, j])
    a = rng.standard_normal((2, 2) + n).astype(np.float32)
    return ((a[1, 0] + 1j * a[1, 1]) - (a[0, 0] + 1j * a[0, 1])).astype(np.complex64) / np.sqrt(2)


def _prof(h, nf):
    return np.fft.ifft(h * np.hanning(nf)[None, :], E.NFFT, axis=1).astype(np.complex64)


def _bp_geom(T, R, freqs, comp, z):
    """Back-projection weights for one pair block on the footprint pixels (as e4_image._bp_chunk)."""
    f0, df = freqs[0], freqs[1] - freqs[0]
    PX, PY = np.meshgrid(XB, YB, indexing="ij"); px = PX.ravel()[None, :]; py = PY.ravel()[None, :]
    tax, tay = T[:, :1], T[:, 1:2]; rax, ray = R[:, :1], R[:, 1:2]
    dz_r = R[:, 2:3] - T[:, 2:3]
    et, gt = E.leg_comp(tax, tay, px, py, comp, z)
    er_, gr = E.leg_comp(rax, ray, px, py, comp, z)
    L = np.sqrt((px - tax) ** 2 + (py - tay) ** 2) + np.sqrt((px - rax) ** 2 + (py - ray) ** 2 + dz_r ** 2) + et + er_
    tau = L / E.C
    pos = tau * df * E.NFFT
    i0 = np.floor(pos).astype(np.int64); w = (pos - i0).astype(np.float32)
    i0 = np.clip(i0, 0, E.NFFT - 2)
    ph = np.exp(2j * np.pi * f0 * tau) * 10 ** ((gt + gr) / 20)
    idx = np.arange(len(T))[:, None] * E.NFFT + i0
    return idx, ((1 - w) * ph).astype(np.complex64), (w * ph).astype(np.complex64)


def _mir_geom(T, R, freqs, comp, z, fam):
    """Mirror-model weights for one pair block and one wall family (as e10_specular._family)."""
    f0, df = freqs[0], freqs[1] - freqs[0]
    if fam == "h":
        offs = np.arange(-0.30, 8.30 + 1e-9, S.STEP); along_e = E.XE; a, b = 1, 0
    else:
        offs = np.arange(-0.30, 12.30 + 1e-9, S.STEP); along_e = E.YE; a, b = 0, 1
    nb = len(along_e) - 1
    o = offs[None, :]
    at, ar = T[:, a:a + 1], R[:, a:a + 1]
    bt, br = T[:, b:b + 1], R[:, b:b + 1]
    same = np.sign(at - o) == np.sign(ar - o)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (o - ar) / ((o - at) + (o - ar))
        bs = br + t * (bt - br)
        sx, sy = (bs, o + 0 * bs) if fam == "h" else (o + 0 * bs, bs)
        ok = same & (bs >= along_e[0]) & (bs < along_e[-1]) & np.isfinite(bs)
        sx = np.where(ok, sx, 6.0); sy = np.where(ok, sy, 4.0)
        et, gt = E.leg_comp(T[:, :1], T[:, 1:2], sx, sy, comp, z)
        er, gr = E.leg_comp(R[:, :1], R[:, 1:2], sx, sy, comp, z)
        dz = R[:, 2:3] - T[:, 2:3]
        L = np.hypot(sx - T[:, :1], sy - T[:, 1:2]) + np.sqrt((sx - R[:, :1]) ** 2 + (sy - R[:, 1:2]) ** 2 + dz ** 2) + et + er
        pos = L / E.C * df * E.NFFT
        i0 = np.clip(np.floor(pos).astype(np.int64), 0, E.NFFT - 2); w = pos - np.floor(pos)
        ph = np.exp(2j * np.pi * f0 * L / E.C) * 10 ** ((gt + gr) / 20)
        ib = np.clip(((np.where(ok, bs, 0) - along_e[0]) / E.PIX).astype(np.int64), 0, nb - 1)
    cell = (ib * len(offs) + np.arange(len(offs))[None, :])[ok]
    rows = np.broadcast_to(np.arange(len(T))[:, None], ok.shape)[ok]
    gi = rows * E.NFFT + i0[ok]
    return gi, ((1 - w) * ph)[ok].astype(np.complex64), (w * ph)[ok].astype(np.complex64), cell, nb * len(offs)


def _work(blocks):
    a = _W
    hD, pairs, tx, rx, freqs, comp, z, K, cfg, methods = (a[k] for k in
        ("hD", "pairs", "tx", "rx", "freqs", "comp", "z", "K", "cfg", "methods"))
    nf = len(freqs); out = {}
    for j in blocks:
        s0, s1 = j * BLK, min((j + 1) * BLK, len(pairs))
        pr = pairs[s0:s1]; T = tx[pr[:, 1]]; R = rx[pr[:, 0]]
        geo = {}
        if "bp" in methods:
            geo["bp"] = _bp_geom(T, R, freqs, comp, z)
            out.setdefault("bp", np.zeros((K + 1, geo["bp"][1].shape[1]), np.complex128))
        if "mirror" in methods:
            for fam in ("h", "v"):
                geo[fam] = _mir_geom(T, R, freqs, comp, z, fam)
                out.setdefault("mir_" + fam, np.zeros((K + 1, geo[fam][4]), np.complex64))
        for k in range(K + 1):                  # k = 0: noise-free difference; k >= 1: unit noise seed k-1
            h = hD[s0:s1] if k == 0 else _noise(cfg, k - 1, j, (s1 - s0, nf))
            g = _prof(h, nf).ravel()
            if "bp" in geo:
                idx, a0, a1 = geo["bp"]
                out["bp"][k] += (g[idx] * a0 + g[idx + 1] * a1).sum(0)
            for fam in ("h", "v"):
                if fam in geo:
                    gi, a0, a1, cell, n = geo[fam]
                    v = g[gi] * a0 + g[gi + 1] * a1
                    out["mir_" + fam][k] += np.bincount(cell, v.real, n) + 1j * np.bincount(cell, v.imag, n)
    return out


def images(hD, pairs, tx, rx, freqs, z, K, cfg, comp="phys", methods=("bp", "mirror"), nproc=None):
    """Complex change images for the noise-free difference hD (index 0) and K unit-noise seeds.
    Returns dict: 'bp' (K+1, 120*80) on the footprint pixels, 'mir_h'/'mir_v' raw mirror cells."""
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    nproc = NPROC if nproc is None else nproc
    _W.update(hD=hD, pairs=pairs, tx=tx, rx=rx, freqs=freqs, comp=comp, z=z, K=K, cfg=cfg, methods=methods)
    nblk = (len(pairs) + BLK - 1) // BLK
    groups = [list(range(i, nblk, nproc)) for i in range(min(nproc, nblk))]
    if nproc > 1 and len(groups) > 1:
        with ProcessPoolExecutor(len(groups), mp_context=mp.get_context("fork")) as ex:
            parts = list(ex.map(_work, groups))
    else:
        parts = [_work(g) for g in groups]
    return {k: sum(p[k] for p in parts) for k in parts[0]}


def mirror_map(ah, av):
    """|mirror cells| of both families -> 20 cm cube map on the footprint (e10_specular.to_cube_map)."""
    nh = (len(E.XE) - 1, len(np.arange(-0.30, 8.30 + 1e-9, S.STEP)))
    nv = (len(E.YE) - 1, len(np.arange(-0.30, 12.30 + 1e-9, S.STEP)))
    hv = {"h": (np.abs(ah).reshape(nh), 0.5 * (E.XE[:-1] + E.XE[1:]), np.arange(-0.30, 8.30 + 1e-9, S.STEP)),
          "v": (np.abs(av).reshape(nv), 0.5 * (E.YE[:-1] + E.YE[1:]), np.arange(-0.30, 12.30 + 1e-9, S.STEP))}
    return S.to_cube_map(hv)[np.ix_(MX, MY)]


# ---------- detection
def noise_map(mags, cell_m):
    """Per-pixel noise rms from noise-only magnitude images (n, nx, ny), smoothed over ~0.3 m."""
    return np.sqrt(gaussian_filter(np.mean(mags ** 2, 0), 0.3 / cell_m, mode="nearest"))


def detect(z_img, thr, xs, ys, cell_m):
    """Pixels above thr; blobs closer than 2*ASSOC_M merged; one detection per blob at its peak."""
    mask = z_img > thr
    if not mask.any():
        return []
    r = max(1, int(round(ASSOC_M / cell_m)))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    lab, n = label(binary_dilation(mask, structure=(xx ** 2 + yy ** 2) <= r * r), structure=np.ones((3, 3)))
    dets = []
    for k in range(1, n + 1):
        m = mask & (lab == k)
        if not m.any():
            continue
        v = np.where(m, z_img, -np.inf); i, j = np.unravel_index(np.argmax(v), v.shape)
        dets.append(dict(x=round(float(xs[i]), 3), y=round(float(ys[j]), 3),
                         confidence_db=round(float(20 * np.log10(z_img[i, j] / thr)), 2)))
    return sorted(dets, key=lambda d: -d["confidence_db"])


def person(z):
    p = [q for q in B.PEOPLE if q["box"][4] <= z <= q["box"][5]][0]
    return 0.5 * (p["box"][0] + p["box"][1]), 0.5 * (p["box"][2] + p["box"][3])


REL_DB = E.THR_DB        # -12 dB, the a-priori wall rule; reused unchanged, not tuned on these data


def rel12(dets):
    """Second rule, added at 21:35 after the first S+N floor showed extra blobs from the person's own
    sidelobes at high SNR: keep only blobs within 12 dB of the strongest blob on that floor scan."""
    return [d for d in dets if d["confidence_db"] >= dets[0]["confidence_db"] + REL_DB] if dets else []


def summary(runs_a, runs_b):
    hit = [any(d["err_m"] <= HIT_M for d in da) for da in runs_a]
    err_top = [da[0]["err_m"] for da in runs_a if da]
    conf_top = [da[0]["confidence_db"] for da in runs_a if da]
    return dict(
        detection_rate=round(float(np.mean([len(da) > 0 for da in runs_a])), 3),
        hit_rate_0p5m=round(float(np.mean(hit)), 3),
        top_err_m_median=round(float(np.median(err_top)), 3) if err_top else None,
        top_err_m_p90=round(float(np.percentile(err_top, 90)), 3) if err_top else None,
        top_conf_db_median=round(float(np.median(conf_top)), 2) if conf_top else None,
        extra_dets_per_scan_a=round(float(np.mean([sum(d["err_m"] > HIT_M for d in da) for da in runs_a])), 3),
        false_alarms_per_scan_b=round(float(np.mean([len(x) for x in runs_b])), 3),
        scans_with_false_alarm_b=int(sum(len(x) > 0 for x in runs_b)))


def score_config(z, layout, methods=("bp", "mirror")):
    sides, mode = LAYOUTS[layout]
    b, br = E.load(z, "bldgD"), E.load(z, "breathD")
    pairs = E.pair_list(b["txs"], b["rxs"], list(sides), mode)
    hD = (br["H"][pairs[:, 0], pairs[:, 1]] - b["H"][pairs[:, 0], pairs[:, 1]]).astype(np.complex64)
    tx, rx, freqs = b["tx"], b["rx"], b["freqs"]
    del b, br
    K = K_MAP + K_CAL + K_TEST
    cfg = int(z * 10) * 10 + list(LAYOUTS).index(layout)
    t0 = time.time()
    raw = images(hD, pairs, tx, rx, freqs, z, K, cfg, methods=methods)
    dt = time.time() - t0
    cx, cy = person(z)
    res = {}
    for meth in methods:
        if meth == "bp":
            cimg = raw["bp"].reshape(K + 1, len(XB), len(YB)); xs, ys, cm = XB, YB, E.PIX
            mag = lambda c: np.abs(c)
        else:
            nh = raw["mir_h"].shape[1]
            cimg = np.concatenate([raw["mir_h"], raw["mir_v"]], 1)      # (K+1, cells h + cells v), complex
            xs, ys, cm = XM, YM, E.CUBE
            mag = lambda c: mirror_map(c[:nh], c[nh:])
        n_img = cimg[1:]
        nm = noise_map(np.stack([mag(n_img[k]) for k in range(K_MAP)]), cm)
        cal_max = [float((mag(n_img[K_MAP + k]) / nm).max()) for k in range(K_CAL)]
        thr = max(cal_max)                                              # fixed here, before scoring (a)
        D_img = mag(cimg[0])
        i, j = np.unravel_index(np.argmax(D_img), D_img.shape)
        r = dict(threshold_z=round(thr, 3), calibration_max_z=[round(v, 2) for v in cal_max],
                 noise_free_peak_xy=[round(float(xs[i]), 2), round(float(ys[j]), 2)],
                 noise_free_peak_err_m=round(float(np.hypot(xs[i] - cx, ys[j] - cy)), 3),
                 true_xy=[cx, cy], pairs=int(len(pairs)), image_seconds=round(dt, 1), levels={})
        for lev, eirp in SNR_LEVELS.items():
            s = sigma_h(eirp)
            peak_snr_db = float(20 * np.log10((D_img / (s * nm)).max()))   # noise-free change peak / noise rms
            runs_a, runs_b = [], []
            for k in range(K_MAP + K_CAL, K):
                da = detect(mag(cimg[0] + s * n_img[k]) / (s * nm), thr, xs, ys, cm)
                db = detect(mag(n_img[k]) / nm, thr, xs, ys, cm)
                for d in da:
                    d["err_m"] = round(float(np.hypot(d["x"] - cx, d["y"] - cy)), 3)
                runs_a.append(da); runs_b.append(db)
            r["levels"][lev] = dict(sigma_H=s, noise_free_peak_snr_db=round(peak_snr_db, 1), n_test=K_TEST,
                                    all_blobs=summary(runs_a, runs_b),
                                    rel12=summary(*[[rel12(x) for x in rr] for rr in (runs_a, runs_b)]),
                                    runs_a=runs_a, runs_b=runs_b)
            L = r["levels"][lev]["all_blobs"]; L2 = r["levels"][lev]["rel12"]
            print(z, layout, meth, lev, "rel12 extra/scan", L2["extra_dets_per_scan_a"], "rel12 hit", L2["hit_rate_0p5m"], "peak snr", r["levels"][lev]["noise_free_peak_snr_db"], {k: L[k] for k in ("detection_rate", "hit_rate_0p5m",
                  "top_err_m_median", "top_err_m_p90", "top_conf_db_median", "extra_dets_per_scan_a",
                  "false_alarms_per_scan_b")}, flush=True)
        r["threshold_db_over_noise_rms"] = round(float(20 * np.log10(thr)), 2)
        res[meth] = r
        print(z, layout, meth, "thr", round(thr, 2), "noise-free peak", r["noise_free_peak_xy"], "err", r["noise_free_peak_err_m"], f"{dt:.0f}s", flush=True)
    return res


PRIMARY_LEVEL = "US_legal_EIRP-11dBm"
RULE = os.environ.get("CLEW_RULE", "all_blobs")   # rel12 can drop a true person (S+E, floor 2), so the file keeps all blobs


def write_detections(allres, path, layout="S+N"):
    """detections.json: test seed 0 of the breathing case, primary noise level, chosen method per floor."""
    out = []
    for z in (1.5, 4.5):
        key = f"z{z}_{layout}"
        if key not in allres:
            continue
        cands = allres[key]
        meth = max(cands, key=lambda m: (cands[m]["levels"][PRIMARY_LEVEL][RULE]["hit_rate_0p5m"], m == "bp"))
        lev = cands[meth]["levels"][PRIMARY_LEVEL]; L = lev[RULE]
        rad = L["top_err_m_p90"]
        dets = lev["runs_a"][0]
        for rank, d in enumerate(rel12(dets) if RULE == "rel12" else dets, 1):
            out.append(dict(floor_z=z, x=d["x"], y=d["y"], confidence_db=d["confidence_db"], rank_on_floor=rank,
                            within_12db_of_top=bool(d["confidence_db"] >= dets[0]["confidence_db"] + REL_DB),
                            radius_m=max(rad, 0.075) if rad is not None else None, layout=layout,
                            method={"bp": "backprojection_change", "mirror": "mirror_model_change"}[meth],
                            noise=PRIMARY_LEVEL, rule=RULE, status="simulated", seed=0))
    json.dump(out, open(path, "w"), indent=1)
    return out


def fig(layout="S+N", lev=PRIMARY_LEVEL):
    """Change images of test seed 0 (case a, noise level lev), both floors and both formers, in dB above
    the fixed threshold, with the true person box, the walls (grey) and the rel12 detections."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 9})
    sides, mode = LAYOUTS[layout]; K = K_MAP + K_CAL + 1; s = sigma_h(SNR_LEVELS[lev])
    fig_, axs = plt.subplots(2, 2, figsize=(8.0, 6.0), constrained_layout=True)
    for row, z in enumerate((1.5, 4.5)):
        b, br = E.load(z, "bldgD"), E.load(z, "breathD")
        pairs = E.pair_list(b["txs"], b["rxs"], list(sides), mode)
        hD = (br["H"][pairs[:, 0], pairs[:, 1]] - b["H"][pairs[:, 0], pairs[:, 1]]).astype(np.complex64)
        tx, rx, freqs = b["tx"], b["rx"], b["freqs"]; del b, br
        raw = images(hD, pairs, tx, rx, freqs, z, K, int(z * 10) * 10 + list(LAYOUTS).index(layout))
        p = [q for q in B.PEOPLE if q["box"][4] <= z <= q["box"][5]][0]["box"]
        for col, meth in enumerate(("bp", "mirror")):
            if meth == "bp":
                c = raw["bp"].reshape(K + 1, len(XB), len(YB)); xs, ys, cm = XB, YB, E.PIX; mag = np.abs
            else:
                nh = raw["mir_h"].shape[1]; c = np.concatenate([raw["mir_h"], raw["mir_v"]], 1)
                xs, ys, cm = XM, YM, E.CUBE; mag = lambda v: mirror_map(v[:nh], v[nh:])
            nm = noise_map(np.stack([mag(c[1 + k]) for k in range(K_MAP)]), cm)
            thr = max(float((mag(c[1 + K_MAP + k]) / nm).max()) for k in range(K_CAL))
            zi = mag(c[0] + s * c[K]) / (s * nm)
            dets = detect(zi, thr, xs, ys, cm)
            ax = axs[row, col]
            im = ax.imshow(20 * np.log10(zi / thr).T, origin="lower", extent=[0, 12, 0, 8], cmap="viridis", vmin=-10, vmax=40)
            ax.contour(XC2, YC2, E.truth(z).T.astype(float), levels=[0.5], colors="0.6", linewidths=0.5)
            ax.contour(xs, ys, (zi / thr).T, levels=[1.0], colors="w", linewidths=0.8)
            ax.add_patch(plt.Rectangle((p[0], p[2]), p[1] - p[0], p[3] - p[2], fill=False, ec="r", lw=1.4))
            for k, d in enumerate(dets, 1):
                ax.plot(d["x"], d["y"], "x", color="orange", ms=7, mew=1.6)
                ax.annotate(f"{k}: {d['confidence_db']:.0f} dB", (d["x"], d["y"]), xytext=(4, 4), textcoords="offset points", color="orange", fontsize=8)
            name = {"bp": "back-projection", "mirror": "mirror model"}[meth]
            ax.set_title(f"z = {z} m, {name}", fontsize=9)
            ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
    fig_.colorbar(im, ax=axs, shrink=0.7, label="change image, dB above the fixed threshold")
    fig_.suptitle(f"Breathing change, {layout} trucks, {lev}, seed 0 (simulated)\n"
                  "red box: true person, white line: fixed threshold, x: detection (rank: dB over threshold), grey: walls", fontsize=9)
    fig_.savefig(os.path.join(OUT, f"people2_{layout}.png"), dpi=150)
    print("figure written", flush=True)


def solo(z=4.5, layout="S+N", lev=PRIMARY_LEVEL):
    """Which person makes which blob? Ray-trace one person at a time (the other removed from the scene),
    still and moved 5 mm, with the deterministic solver and the same settings as e3_scene.gen_people.
    Then image each single-person change with the same noise seeds and threshold as the main run."""
    import e3_scene as S3
    xml = os.path.join(S3.SCN, "true", "building.xml"); assert os.path.exists(xml), xml
    tx, txs, rx, rxs = S3.truck_rows(z)
    allp = list(B.PEOPLE); res = {}
    sides, mode = LAYOUTS[layout]; pairs = E.pair_list(txs, rxs, list(sides), mode)
    freqs = S3.FREQS; K = K_MAP + K_CAL + 1; s = sigma_h(SNR_LEVELS[lev])
    for p in allp:
        fn = os.path.join(OUT, f"solo_{z}_{p['name']}.npy")
        if not os.path.exists(fn):
            B.PEOPLE[:] = [p]                     # e3_scene.simulate reads B.PEOPLE: only this person present
            try:
                H0, t0 = S3.sim_batched(xml, z, tx, rx, batch=1, depth=5, rays=2 * 10**4, people_shift=0.0, deterministic=True)
                H1, t1 = S3.sim_batched(xml, z, tx, rx, batch=1, depth=5, rays=2 * 10**4, people_shift=0.005, deterministic=True)
            finally:
                B.PEOPLE[:] = allp
            np.save(fn, (H1 - H0)[pairs[:, 0], pairs[:, 1]].astype(np.complex64))
            print(z, p["name"], f"ray tracing {t0:.0f} + {t1:.0f} s", flush=True)
        hD = np.load(fn)
        raw = images(hD, pairs, tx, rx, freqs, z, K, int(z * 10) * 10 + list(LAYOUTS).index(layout))
        for meth in ("bp", "mirror"):
            if meth == "bp":
                c = raw["bp"].reshape(K + 1, len(XB), len(YB)); xs, ys, cm = XB, YB, E.PIX; mag = np.abs
            else:
                nh = raw["mir_h"].shape[1]; c = np.concatenate([raw["mir_h"], raw["mir_v"]], 1)
                xs, ys, cm = XM, YM, E.CUBE; mag = lambda v: mirror_map(v[:nh], v[nh:])
            nm = noise_map(np.stack([mag(c[1 + k]) for k in range(K_MAP)]), cm)
            thr = max(float((mag(c[1 + K_MAP + k]) / nm).max()) for k in range(K_CAL))
            dets = detect(mag(c[0] + s * c[K]) / (s * nm), thr, xs, ys, cm)
            res[f"z{z}_{layout}_{meth}_only_{p['name']}"] = dict(threshold_z=round(thr, 3), detections=dets)
            print(z, meth, "only", p["name"], "thr", round(thr, 2), dets, flush=True)
    fn = os.path.join(OUT, "solo.json")
    old = json.load(open(fn)) if os.path.exists(fn) else {}
    old.update(res); json.dump(old, open(fn, "w"), indent=1)


def check():
    """Asserts: (1) batched formers equal the e4/e10 originals; (2) a synthetic point change is found
    within one pixel; (3) pure noise gives no detection at a threshold set from other noise seeds."""
    b = E.load(1.5, "bldgD"); br = E.load(1.5, "breathD")
    txs, rxs = b["txs"], b["rxs"]
    pairs = E.pair_list(txs, rxs, [0, 2], "intra")[::24]
    hD = (br["H"][pairs[:, 0], pairs[:, 1]] - b["H"][pairs[:, 0], pairs[:, 1]]).astype(np.complex64)
    freqs, tx, rx = b["freqs"], b["tx"], b["rx"]
    raw = images(hD, pairs, tx, rx, freqs, 1.5, 0, 0)
    del b, br
    g = E.profiles(hD[:, None, :], freqs, np.c_[np.arange(len(pairs)), np.zeros(len(pairs), int)])
    ref = E.backproject(g, freqs, pairs, tx, rx, "phys", 1.5, nproc=1)[np.ix_(BX, BY)].ravel()
    e1 = float(np.abs(raw["bp"][0] - ref).max() / np.abs(ref).max())
    T, R = tx[pairs[:, 1]], rx[pairs[:, 0]]
    refh = S._family(g, T, R, freqs, "phys", 1.5, "h")[0].ravel()
    refv = S._family(g, T, R, freqs, "phys", 1.5, "v")[0].ravel()
    # with S+N only, the vertical-line family is empty (specular points fall on the truck lines)
    e2 = max(float(np.abs(np.abs(raw[k][0]) - r).max() / max(r.max(), 1e-30)) for k, r in (("mir_h", refh), ("mir_v", refv)))
    print(f"check 1: batched bp vs e4 rel diff {e1:.1e}; batched mirror vs e10 rel diff {e2:.1e}")
    assert e1 < 1e-4 and e2 < 1e-4, (e1, e2)
    # (2) synthetic point change at a pixel centre, free space, S+N pairs, comp 'none'
    x0, y0 = XB[54], YB[34]
    P = E.pair_list(txs, rxs, [0, 2], "intra")[::6]
    Tp, Rp = tx[P[:, 1]], rx[P[:, 0]]
    L = np.hypot(x0 - Tp[:, 0], y0 - Tp[:, 1]) + np.sqrt((x0 - Rp[:, 0]) ** 2 + (y0 - Rp[:, 1]) ** 2 + (Rp[:, 2] - Tp[:, 2]) ** 2)
    hpt = (1e-6 * np.exp(-2j * np.pi * freqs[None, :] * L[:, None] / E.C)).astype(np.complex64)
    K = K_MAP + K_CAL + 10
    rp = images(hpt, P, tx, rx, freqs, 1.5, K, 999, comp="none", methods=("bp",))
    cimg = rp["bp"].reshape(K + 1, len(XB), len(YB))
    a = np.abs(cimg[0]); i, j = np.unravel_index(np.argmax(a), a.shape)
    print(f"check 2: synthetic point at ({x0:.2f}, {y0:.2f}) found at ({XB[i]:.2f}, {YB[j]:.2f})")
    assert abs(XB[i] - x0) <= E.PIX + 1e-9 and abs(YB[j] - y0) <= E.PIX + 1e-9
    # (3) noise map from K_MAP seeds, threshold from K_CAL seeds (as in run), then 10 fresh seeds.
    # Expected false-alarm rate on a fresh scan is 1/(K_CAL+1) = 4.8 %, so 3 or more in 10 fails (p ~ 1 %).
    nm = noise_map(np.abs(cimg[1:1 + K_MAP]), E.PIX)
    thr = max(float((np.abs(cimg[k]) / nm).max()) for k in range(1 + K_MAP, 1 + K_MAP + K_CAL))
    s = float(np.abs(cimg[0]).max() / nm.max()) / 30.0       # point peak 30 x noise rms (29.5 dB)
    fresh = range(1 + K_MAP + K_CAL, K + 1)
    fa = [len(detect(np.abs(cimg[k]) / nm, thr, XB, YB, E.PIX)) for k in fresh]
    pt = [detect(np.abs(cimg[0] + s * cimg[k]) / (s * nm), thr, XB, YB, E.PIX) for k in fresh]
    print(f"check 3: threshold {thr:.2f} x noise rms; false alarms on 10 fresh noise scans {fa}; "
          f"detections with the point {[len(p) for p in pt]}")
    assert sum(fa) <= 2, fa
    assert all(p and abs(p[0]["x"] - x0) <= 0.1 + 1e-9 and abs(p[0]["y"] - y0) <= 0.1 + 1e-9 for p in pt)
    # the point's own sidelobes plus noise can add a weak blob (first check run: 2 blobs in a scan whose
    # noise alone gave none); the rel12 rule must reduce every point scan to one detection
    print(f"check 3: rel12 detections with the point {[len(rel12(p)) for p in pt]}")
    assert all(len(rel12(p)) == 1 for p in pt)
    print("check ok")


def run(layouts=("S+N", "S+E", "all4")):
    os.makedirs(OUT, exist_ok=True)
    fn = os.path.join(OUT, "people2.json")
    allres = json.load(open(fn)) if os.path.exists(fn) else {}
    for layout in layouts:
        for z in (1.5, 4.5):
            allres[f"z{z}_{layout}"] = score_config(z, layout)
            json.dump(allres, open(fn, "w"), indent=1)
            write_detections(allres, os.path.join(OUT, "detections.json"))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "solo":
        solo(float(sys.argv[2]) if len(sys.argv) > 2 else 4.5)
    elif sys.argv[1] == "fig":
        fig(*sys.argv[2:])
    elif sys.argv[1] == "detections":
        write_detections(json.load(open(os.path.join(OUT, "people2.json"))), os.path.join(OUT, "detections.json"))
    else:
        run(tuple(sys.argv[2:]) or ("S+N", "S+E", "all4"))
