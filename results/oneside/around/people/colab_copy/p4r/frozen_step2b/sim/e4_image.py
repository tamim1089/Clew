"""E4, E7, E8, E9 and the people layer, all from one E3 data set (one ray trace, many questions).

Echo data = H(building) - H(ground only). The ground-only response is what each truck measures
on open flat ground (its own antenna coupling plus ground bounce), so subtracting it is a
calibration a real system can do. Back-projection follows plan 5.7. Scores follow plan 5.1/11
on a 20 cm cube grid, one horizontal slice per floor.

Usage (desktop, ~/clew): python sim/e4_image.py e4 | e7 | e8 | people | e9 | all
"""
import os, sys, json, time
import numpy as np
from scipy.ndimage import distance_transform_edt, binary_dilation, label
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import building as B

C = 299792458.0
IN = os.path.expanduser("~/clew/e3")
# CLEW_DET=1: use the deterministic-solver data (bldgD, emptyD; no ray-sampling noise), results in e4D
DET = os.environ.get("CLEW_DET") == "1"
SFX = os.environ.get("CLEW_SFX", "D" if DET else "")     # data-set suffix: "", "D", "DF" (diffraction)
OUT = os.path.expanduser(f"~/clew/e4{SFX}")
os.makedirs(OUT, exist_ok=True)
ER, D_EXT = 5.24, 0.25
PIX = 0.10                                    # image pixel (m); scored on 20 cm cubes
XE = np.arange(-0.6, 12.6 + 1e-9, PIX); YE = np.arange(-0.6, 8.6 + 1e-9, PIX)
XC = 0.5 * (XE[:-1] + XE[1:]); YC = 0.5 * (YE[:-1] + YE[1:])
CUBE = 0.20
XE2 = XE[::2]; YE2 = YE[::2]
THR_DB = -12.0                                 # wall threshold, fixed before scoring (a priori)
NFFT = 2048
# Amplitude part of wall compensation: every path to an inside point crosses the 25 cm outer
# wall twice; plan 5.2 formula at 2 GHz gives 14.2 dB + 2 x 0.7 dB surface = 15.6 dB per crossing.
AMP_DB = 31.2
AMP_START, AMP_RAMP = 0.30, 0.20     # start 30 cm inside the wall line so its own sidelobes stay low
FLOOR_OF = {1.5: 0, 4.5: 1}


def load(z, case):
    d = np.load(os.path.join(IN, f"data_{z}_{case}.npz"))
    return {k: d[k] for k in d.files}


def pair_list(txs, rxs, sides, mode):
    """mode 'intra': transmitter and receiver on the same truck; 'multi': also adjacent trucks."""
    pairs = []
    for t in range(len(txs)):
        for r in np.nonzero(np.isin(rxs, sides))[0]:
            if txs[t] not in sides:
                continue
            same = txs[t] == rxs[r]
            adj = (txs[t] - rxs[r]) % 4 in (1, 3)
            if same or (mode == "multi" and adj):
                pairs.append((r, t))
    return np.array(pairs)


def profiles(H, freqs, pairs, clock=None, txs=None, rxs=None):
    """Baseband range profiles g[pair, n] with a Hann window. Optional clock offsets per truck (s)."""
    h = H[pairs[:, 0], pairs[:, 1], :] * np.hanning(len(freqs))[None, :]
    if clock is not None:
        dt = clock[txs[pairs[:, 1]]] - clock[rxs[pairs[:, 0]]]
        h = h * np.exp(-2j * np.pi * freqs[None, :] * dt[:, None])
    g = np.fft.ifft(h, NFFT, axis=1).astype(np.complex64)
    return g


# Openings in the outer walls (doors, windows) are visible from outside (truck cameras, lidar),
# so they are treated as known: a leg through an opening gets no wall delay and no wall gain.
OPENINGS = [(w["name"], d0, d1) for w in B.WALLS if w["name"] in ("south", "north", "west", "east")
            for d0, d1 in w["doors"]]
AMP_LEG_DB = AMP_DB / 2


def leg_comp(ax, ay, px, py, comp, z):
    """Extra apparent path (m) and gain (dB) for one leg from an outside antenna to pixels."""
    shape = np.broadcast(ax, px).shape
    if comp == "none":
        return np.zeros(shape, np.float32), np.zeros(shape, np.float32)
    dx, dy = px - ax, py - ay
    with np.errstate(divide="ignore", invalid="ignore"):
        tx = np.where(dx > 0, (0 - ax) / dx, np.where(dx < 0, (12 - ax) / dx, -np.inf))
        ty = np.where(dy > 0, (0 - ay) / dy, np.where(dy < 0, (8 - ay) / dy, -np.inf))
        L = np.hypot(dx, dy)
        via_x = tx > ty                                  # enters through a wall at fixed x
        cos = np.where(via_x, np.abs(dx), np.abs(dy)) / L
        t_in = np.where(via_x, tx, ty)
        cx, cy = ax + t_in * dx, ay + t_in * dy          # crossing point on the footprint edge
    through = np.zeros(shape, bool)
    if z < B.DOOR_TOP:
        for name, d0, d1 in OPENINGS:
            if name == "south":
                through |= ~via_x & (dy > 0) & (cx >= d0) & (cx <= d1)
            elif name == "north":
                through |= ~via_x & (dy < 0) & (cx >= d0) & (cx <= d1)
            elif name == "west":
                through |= via_x & (dx > 0) & (cy >= d0) & (cy <= d1)
            elif name == "east":
                through |= via_x & (dx < 0) & (cy >= d0) & (cy <= d1)
    inside = (px > 0) & (px < 12) & (py > 0) & (py < 8)
    solid = inside & ~through
    e = np.where(solid, D_EXT * (np.sqrt(ER - (1 - cos ** 2)) - cos), 0).astype(np.float32)
    g = np.zeros(shape, np.float32)
    if comp in ("amp", "amp_nodoor"):
        d_in = np.minimum.reduce([px, 12 - px, py, 8 - py]) + 0 * ax
        ramp = np.clip((d_in - AMP_START) / AMP_RAMP, 0, 1)
        g = np.where(solid, AMP_LEG_DB * ramp, 0).astype(np.float32)
    if comp == "amp_nodoor":                       # drop legs through a known opening (door leak)
        g = np.where(inside & through, -200.0, g).astype(np.float32)
    return e, g


_BP = {}                                      # inputs shared with forked workers (copy-on-write)
NPROC = int(os.environ.get("CLEW_NPROC", "8"))


def _bp_chunk(bounds):
    s0, s1 = bounds
    a = _BP; g, freqs, pairs, tx, rx, comp, z = (a[k] for k in ("g", "freqs", "pairs", "tx", "rx", "comp", "z"))
    f0, df = freqs[0], freqs[1] - freqs[0]
    PX, PY = np.meshgrid(XC, YC, indexing="ij"); px = PX.ravel()[None, :]; py = PY.ravel()[None, :]
    img = np.zeros(px.shape[1], np.complex128)
    for s in range(s0, s1, 256):
        pr = pairs[s:min(s + 256, s1)]; T = tx[pr[:, 1]]; R = rx[pr[:, 0]]
        tax, tay = T[:, :1], T[:, 1:2]; rax, ray = R[:, :1], R[:, 1:2]
        dz_t = 0.0; dz_r = (R[:, 2:3] - T[:, 2:3])      # receivers sit 15 cm lower
        et, gt = leg_comp(tax, tay, px, py, comp, z)
        er_, gr = leg_comp(rax, ray, px, py, comp, z)
        L = (np.sqrt((px - tax) ** 2 + (py - tay) ** 2 + dz_t ** 2)
             + np.sqrt((px - rax) ** 2 + (py - ray) ** 2 + dz_r ** 2) + et + er_)
        tau = L / C
        pos = tau * df * NFFT                           # fractional index into g
        i0 = np.floor(pos).astype(np.int64); w = (pos - i0).astype(np.float32)
        i0 = np.clip(i0, 0, NFFT - 2)
        gg = g[s:s + len(pr)]
        rows = np.arange(len(pr))[:, None]
        val = gg[rows, i0] * (1 - w) + gg[rows, i0 + 1] * w
        img += (val * np.exp(2j * np.pi * f0 * tau) * 10 ** ((gt + gr) / 20)).sum(0)
    return img


def backproject(g, freqs, pairs, tx, rx, comp="phys", z=1.5, nproc=None):
    """Delay-and-sum on the 10 cm grid; pair blocks run on `nproc` CPU cores (forked workers)."""
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    nproc = NPROC if nproc is None else nproc
    if os.environ.get("CLEW_GPU") == "1" and nproc > 1:          # nproc=1 keeps the CPU reference path
        import bp_gpu
        return bp_gpu.backproject_gpu(g, freqs, pairs, tx, rx, comp, z, sys.modules[__name__])
    _BP.update(g=g, freqs=freqs, pairs=pairs, tx=tx, rx=rx, comp=comp, z=z)
    step = 256 * max(1, len(pairs) // (256 * nproc * 4))
    blocks = [(s, min(s + step, len(pairs))) for s in range(0, len(pairs), step)]
    if nproc > 1 and len(blocks) > 1:
        with ProcessPoolExecutor(nproc, mp_context=mp.get_context("fork")) as ex:
            img = sum(ex.map(_bp_chunk, blocks))
    else:
        img = sum(_bp_chunk(b) for b in blocks)
    return img.reshape(len(XC), len(YC))


def bpcheck():
    """Self-check: parallel back-projection equals the single-core one; prints the speed-up."""
    import time
    d = echo_data(1.5)
    pairs = pair_list(d["txs"], d["rxs"], [0, 1, 2, 3], "intra")[::4]
    g = profiles(d["H"], d["freqs"], pairs)
    t0 = time.time(); a = backproject(g, d["freqs"], pairs, d["tx"], d["rx"], nproc=1); t1 = time.time()
    b = backproject(g, d["freqs"], pairs, d["tx"], d["rx"]); t2 = time.time()
    err = float(np.abs(a - b).max() / np.abs(a).max())
    gpu = os.environ.get("CLEW_GPU") == "1"
    print(f"bpcheck: {len(pairs)} pairs, 1 core {t1 - t0:.1f} s, {'GPU' if gpu else str(NPROC) + ' cores'} "
          f"{t2 - t1:.1f} s, rel diff {err:.1e}")
    assert err < (1e-3 if gpu else 1e-9), err                   # GPU runs in float32


def to_cubes(img):
    a = np.abs(img)
    a = a[: (a.shape[0] // 2) * 2, : (a.shape[1] // 2) * 2]
    return a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).max((1, 3))


def truth(z):
    return B.wall_mask_dilated(z, XE2, YE2, cells=0)


def score(pred, true):
    """Plan 5.1 metrics on the 20 cm grid. Distances in metres."""
    d_to_true = distance_transform_edt(~true) * CUBE
    d_to_pred = distance_transform_edt(~pred) * CUBE if pred.any() else np.full(true.shape, 99.0)
    near = pred & (d_to_true <= 1.0)
    out = dict(
        wall_error_cm=round(float(d_to_true[near].mean() * 100), 1) if near.any() else None,
        missed_frac=round(float((d_to_pred[true] > 0.30).mean()), 3),
        ghost_frac=round(float((d_to_true[pred] > 0.30).mean()), 3) if pred.any() else 0.0,
        iou_strict=round(float((pred & true).sum() / max((pred | true).sum(), 1)), 3),
        pred_cells=int(pred.sum()), true_cells=int(true.sum()))
    out["meets_5_1"] = bool(out["wall_error_cm"] is not None and out["wall_error_cm"] < 30
                            and out["missed_frac"] < 0.05 and out["ghost_frac"] < 0.10)
    return out


def amp_gain():
    PX, PY = np.meshgrid(XC, YC, indexing="ij")
    d_in = np.minimum.reduce([PX, 12 - PX, PY, 8 - PY])           # distance inside the footprint
    ramp = np.clip((d_in - AMP_START) / AMP_RAMP, 0, 1)
    return 10 ** (AMP_DB * ramp / 20)


LOCAL_DB, LOCAL_WIN, FLOOR_DB = -6.0, 11, -45.0     # local rule, chosen after the first E4 pass


def walls_from_image(img, thr_db=None, rules=True, rule="global"):
    """rule 'global': wall if within thr_db (default -12) of the image maximum (fixed a priori).
    rule 'local': wall if within thr_db (default -6) of the strongest cube within ~1 m (11 cubes),
    and above -45 dB of the maximum. The local rule was chosen after E4 showed that inner walls
    sit ~34 dB below the outer walls; its scores are optimistic for this one building."""
    from scipy.ndimage import maximum_filter
    a = to_cubes(img); db = 20 * np.log10(a / a.max() + 1e-12)
    if rule == "global":
        pred = db > (THR_DB if thr_db is None else thr_db)
    else:
        loc = 20 * np.log10(a / (maximum_filter(a, size=LOCAL_WIN) + 1e-30) + 1e-12)
        pred = (loc > (LOCAL_DB if thr_db is None else thr_db)) & (db > FLOOR_DB)
        db = np.where(db > FLOOR_DB, loc, -30.0)
    if rules:
        # building rule (plan 5.10 option 1): walls are straight runs; drop blobs shorter than 0.6 m
        lab, n = label(pred)
        for k in range(1, n + 1):
            ii, jj = np.nonzero(lab == k)
            if max(np.ptp(ii), np.ptp(jj)) * CUBE < 0.6:
                pred[lab == k] = False
    return pred, db


def echo_data(z):
    b, e = load(z, "bldg" + SFX), load(z, "empty" + SFX)
    return dict(H=b["H"] - e["H"], tx=b["tx"], rx=b["rx"], txs=b["txs"], rxs=b["rxs"], freqs=b["freqs"], z=z)


def image(d, sides=(0, 1, 2, 3), mode="multi", comp="phys", clock=None, H=None):
    pairs = pair_list(d["txs"], d["rxs"], list(sides), mode)
    g = profiles(d["H"] if H is None else H, d["freqs"], pairs, clock, d["txs"], d["rxs"])
    return backproject(g, d["freqs"], pairs, d["tx"], d["rx"], comp, d["z"]), len(pairs)


def save_fig(name, panels, titles, suptitle, true_masks=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    n = len(panels)
    fig, axs = plt.subplots(1, n, figsize=(4.6 * n, 3.6), squeeze=False)
    for k, (ax, p, t) in enumerate(zip(axs[0], panels, titles)):
        ext = [XE2[0], XE2[-1], YE2[0], YE2[-1]] if p.shape[0] == len(XE2) - 1 else [XE[0], XE[-1], YE[0], YE[-1]]
        im = ax.imshow(p.T, origin="lower", extent=ext, cmap="magma", vmin=-30 if p.min() < -1 else None, vmax=0 if p.min() < -1 else None)
        if true_masks is not None and true_masks[k] is not None:
            ax.contour(0.5 * (XE2[:-1] + XE2[1:]), 0.5 * (YE2[:-1] + YE2[1:]), true_masks[k].T.astype(float),
                       levels=[0.5], colors="c", linewidths=0.6)
        ax.set_title(t, fontsize=8); ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
        fig.colorbar(im, ax=ax, fraction=0.03)
    fig.suptitle(suptitle, fontsize=9); fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=110); plt.close(fig)


def e4():
    res = {}
    for z in (1.5, 4.5):
        d = echo_data(z); true = truth(z); panels, titles, masks = [], [], []
        for mode in ("intra", "multi"):
            for comp in ("none", "phys", "amp"):
                fn = os.path.join(OUT, f"img_z{z}_{mode}_{comp}.npy")
                t0 = time.time()
                if os.path.exists(fn):
                    img = np.load(fn); npairs = len(pair_list(d["txs"], d["rxs"], [0, 1, 2, 3], mode))
                else:
                    img, npairs = image(d, mode=mode, comp=comp); np.save(fn, img)
                dt = time.time() - t0
                for rule in ("global", "local"):
                    tag = f"{mode}_{comp}_{rule}"
                    pred, db = walls_from_image(img, rule=rule)
                    s = score(pred, true); s.update(pairs=npairs, seconds=round(dt, 1))
                    # threshold sweep, reported for transparency (the scored threshold is fixed a priori)
                    ths = (-6, -9, -12, -15, -18, -21) if rule == "global" else (-3, -6, -9, -12)
                    s["sweep"] = {str(th): score(walls_from_image(img, th, rule=rule)[0], true) for th in ths}
                    res[f"z{z}_{tag}"] = s
                    panels.append(db); masks.append(true)
                    titles.append(f"z={z} {tag}\nerr {s['wall_error_cm']} cm, missed {s['missed_frac']}, ghost {s['ghost_frac']}")
                    print(z, tag, {k: s[k] for k in ("wall_error_cm", "missed_frac", "ghost_frac", "iou_strict")}, f"{dt:.1f}s", flush=True)
        save_fig(f"e4_z{z}.png", panels, titles, f"E4 back-projection, floor slice z={z} m (dB, simulated); cyan = true walls", masks)
    json.dump(res, open(os.path.join(OUT, "e4.json"), "w"), indent=1)


def e7():
    res = {}
    combos = {"1:S": (0,), "2:S+E": (0, 1), "2:S+N": (0, 2), "3:S+E+N": (0, 1, 2), "4:all": (0, 1, 2, 3)}
    for z in (1.5, 4.5):
        d = echo_data(z); true = truth(z); panels, titles = [], []
        for name, sides in combos.items():
            img, npairs = image(d, sides=sides, mode="multi", comp="phys")
            pred, db = walls_from_image(img); s = score(pred, true); s["pairs"] = npairs
            res[f"z{z}_{name}"] = s; panels.append(db)
            titles.append(f"{name}: err {s['wall_error_cm']} cm\nmissed {s['missed_frac']}, ghost {s['ghost_frac']}")
            print(z, name, {k: s[k] for k in ("wall_error_cm", "missed_frac", "ghost_frac")}, flush=True)
        save_fig(f"e7_z{z}.png", panels, titles, f"E7 sides test, z={z} m (simulated)", [true] * len(panels))
    json.dump(res, open(os.path.join(OUT, "e7.json"), "w"), indent=1)


def e8():
    res = {}
    rng = np.random.default_rng(8)
    z = 1.5; d = echo_data(z); true = truth(z)
    # incoherent baseline: each truck imaged alone (one clock), magnitudes added; immune to offsets
    inc = sum(np.abs(image(d, sides=(k,), mode="intra", comp="phys")[0]) for k in range(4))
    s_inc = score(walls_from_image(inc)[0], true)
    res["incoherent_per_truck"] = s_inc
    for sig_ps in (0, 10, 30, 100, 300, 1000):
        runs = []
        for seed in range(int(os.environ.get("CLEW_SEEDS", "2"))):   # random clock draws per sigma
            clock = rng.normal(0, sig_ps * 1e-12, 4)
            img, _ = image(d, mode="multi", comp="phys", clock=clock)
            runs.append(score(walls_from_image(img)[0], true))
        res[f"coherent_{sig_ps}ps"] = dict(
            wall_error_cm=[r["wall_error_cm"] for r in runs], missed_frac=[r["missed_frac"] for r in runs],
            ghost_frac=[r["ghost_frac"] for r in runs], meets_5_1=[r["meets_5_1"] for r in runs])
        print(sig_ps, res[f"coherent_{sig_ps}ps"], flush=True)
    print("incoherent", s_inc)
    json.dump(res, open(os.path.join(OUT, "e8.json"), "w"), indent=1)


def people(snr_db=(None, 60.0, 40.0)):
    """Breathing: difference of two snapshots 5 mm apart, back-projected; peak = person.
    Noise: complex Gaussian per frequency sample, snr_db below the rms building echo (None = none)."""
    res = {}
    rng = np.random.default_rng(6)
    for z in (1.5, 4.5):
        # deterministic-solver pair (see e3_scene.gen_people); falls back to the first data set
        det = os.path.exists(os.path.join(IN, f"data_{z}_bldgD.npz"))
        b, br = (load(z, "bldgD"), load(z, "breathD")) if det else (load(z, "bldg"), load(z, "breath"))
        d = dict(tx=b["tx"], rx=b["rx"], txs=b["txs"], rxs=b["rxs"], freqs=b["freqs"], z=z)
        D = br["H"] - b["H"]
        ref = np.sqrt(np.mean(np.abs(b["H"] - load(z, "empty")["H"]) ** 2))   # rms building echo
        true_p = [p for p in B.PEOPLE if p["box"][4] <= z <= p["box"][5]][0]
        cx = 0.5 * (true_p["box"][0] + true_p["box"][1]); cy = 0.5 * (true_p["box"][2] + true_p["box"][3])
        for nr in snr_db:
            sd = 0.0 if nr is None else ref * 10 ** (-nr / 20)
            Dn = D + sd * (rng.normal(size=D.shape) + 1j * rng.normal(size=D.shape)).astype(np.complex64) / np.sqrt(2)
            img, _ = image(dict(d, H=Dn), mode="multi", comp="phys")
            a = np.abs(img); i, j = np.unravel_index(np.argmax(a), a.shape)
            err = float(np.hypot(XC[i] - cx, YC[j] - cy))
            peak_to_median_db = float(20 * np.log10(a.max() / np.median(a)))
            res[f"z{z}_snr{nr}"] = dict(found_xy=[round(float(XC[i]), 2), round(float(YC[j]), 2)],
                                         true_xy=[cx, cy], error_m=round(err, 2),
                                         peak_to_median_dB=round(peak_to_median_db, 1),
                                         detected=bool(err < 0.5))
            if nr is None:
                db = 20 * np.log10(a / a.max() + 1e-12)
                save_fig(f"people_z{z}.png", [db], [f"breathing difference image z={z}: found {res[f'z{z}_snr{nr}']['found_xy']}, true [{cx}, {cy}]"],
                         "People layer: snapshot difference (5 mm chest motion), simulated", [truth(z)])
            print(z, nr, res[f"z{z}_snr{nr}"], flush=True)
    json.dump(res, open(os.path.join(OUT, "people.json"), "w"), indent=1)


def layered(gate_margin=0.5, comps=("phys", "amp"), tag="", zs=(1.5, 4.5)):
    """Plan 5.3 layer by layer: layer 1 = outer walls from the normal image (intra, delay comp, -12 dB).
    Layer 2 = each same-truck echo cut off just after that truck's own outer wall (time gate), imaged
    again with delay compensation ('phys') or delay + wall-loss gain ('amp'); the -12 dB rule then runs
    relative to the strongest point more than 0.45 m inside the walls. Map = layer 1 or layer 2."""
    res = {}
    face = {0: (1, -D_EXT / 2), 1: (0, 12 + D_EXT / 2), 2: (1, 8 + D_EXT / 2), 3: (0, -D_EXT / 2)}
    inner10 = ((XC > 0.45) & (XC < 11.55))[:, None] & ((YC > 0.45) & (YC < 7.55))[None, :]
    xc2 = 0.5 * (XE2[:-1] + XE2[1:]); yc2 = 0.5 * (YE2[:-1] + YE2[1:])
    inner20 = ((xc2 > 0.45) & (xc2 < 11.55))[:, None] & ((yc2 > 0.45) & (yc2 < 7.55))[None, :]
    for z in zs:
        d = echo_data(z)
        pairs = pair_list(d["txs"], d["rxs"], [0, 1, 2, 3], "intra")
        f1 = os.path.join(OUT, f"img_z{z}_intra_phys.npy")
        img1 = np.load(f1) if os.path.exists(f1) else image(d, mode="intra", comp="phys")[0]
        pred1, db1 = walls_from_image(img1)
        g = profiles(d["H"], d["freqs"], pairs)
        T = d["tx"][pairs[:, 1]].copy(); R = d["rx"][pairs[:, 0]].copy(); side = d["txs"][pairs[:, 1]]
        assert np.all(side == d["rxs"][pairs[:, 0]])    # intra pairs only: one truck per pair
        Rm = R.copy()
        for sd, (j, c) in face.items():               # mirror the receiver in its truck's outer wall face
            k = side == sd; Rm[k, j] = 2 * c - R[k, j]
        cut = np.linalg.norm(T - Rm, axis=1) + 2 * D_EXT * np.sqrt(ER) + gate_margin
        path = np.arange(NFFT) * C / ((d["freqs"][1] - d["freqs"][0]) * NFFT)
        g[path[None, :] < cut[:, None]] = 0
        true = truth(z); ti = true & inner20           # inner-wall cubes only
        dp1 = distance_transform_edt(~pred1) * CUBE
        for comp2 in comps:
            img2 = backproject(g, d["freqs"], pairs, d["tx"], d["rx"], comp=comp2, z=z)
            np.save(os.path.join(OUT, f"img_z{z}_layer2_{comp2}.npy"), img2)
            pred2, db2 = walls_from_image(np.where(inner10, img2, 0))
            pred2 &= inner20
            pred = pred1 | pred2
            r = score(pred, true)
            dp = distance_transform_edt(~pred) * CUBE if pred.any() else np.full(true.shape, 99.0)
            r["inner_missed_frac"] = round(float(np.mean(dp[ti] > 0.30)), 3)
            r["inner_missed_frac_layer1_only"] = round(float(np.mean(dp1[ti] > 0.30)), 3)
            r["layer1"] = score(pred1, true)
            res[f"z{z}_{comp2}"] = r
            save_fig(f"layered{tag}_z{z}_{comp2}.png", [db1, db2],
                     ["layer 1 (normal image)", f"layer 2 ({comp2}): {r['wall_error_cm']} cm / missed {r['missed_frac']} / ghost {r['ghost_frac']}"],
                     f"Layer by layer, z={z} m (simulated)", [true, true])
            print(z, comp2, r, flush=True)
    json.dump(res, open(os.path.join(OUT, f"layered{tag}.json"), "w"), indent=1)


def rti_solve(T, R, y, lam_w=0.10, alpha=None, alpha_scale=0.1):
    """Shadow-mode image (plan 5.8): ellipse weights per link, Tikhonov roughness penalty, on the 20 cm grid."""
    xc2 = 0.5 * (XE2[:-1] + XE2[1:]); yc2 = 0.5 * (YE2[:-1] + YE2[1:])
    GX, GY = np.meshgrid(xc2, yc2, indexing="ij"); gx = GX.ravel(); gy = GY.ravel()
    dline = np.hypot(R[:, 0] - T[:, 0], R[:, 1] - T[:, 1])
    W = np.zeros((len(y), gx.size), np.float32)
    for k in range(0, len(y), 512):
        sl = slice(k, k + 512)
        d1 = np.hypot(gx[None] - T[sl, :1], gy[None] - T[sl, 1:2])
        d2 = np.hypot(gx[None] - R[sl, :1], gy[None] - R[sl, 1:2])
        W[sl] = ((d1 + d2) < dline[sl, None] + lam_w) / np.sqrt(dline[sl, None])
    nx, ny = GX.shape
    # roughness Q: differences between neighbouring cubes
    idx = np.arange(gx.size).reshape(nx, ny)
    rows = [np.stack([idx[:-1].ravel(), idx[1:].ravel()], 1), np.stack([idx[:, :-1].ravel(), idx[:, 1:].ravel()], 1)]
    Q = np.zeros((sum(len(r) for r in rows), gx.size), np.float32); q = 0
    for r in rows:
        Q[np.arange(q, q + len(r)), r[:, 0]] = 1; Q[np.arange(q, q + len(r)), r[:, 1]] = -1; q += len(r)
    WtW = W.T @ W; QtQ = Q.T @ Q
    a = alpha if alpha is not None else alpha_scale * np.trace(WtW) / np.trace(QtQ)
    x = np.linalg.solve(WtW + a * QtQ, W.T @ y).reshape(nx, ny)
    return x, a


def people_rti():
    """Breathing change imaged with shadow mode instead of back-projection: per link between trucks,
    y = change power / still power (dB), then the same ellipse weights and smoothing as E9 (set before
    seeing these data). Peak = person. Deterministic data only."""
    res = {}
    for z in (1.5, 4.5):
        b, br = load(z, "bldgD"), load(z, "breathD")
        tx, rx, txs, rxs = b["tx"], b["rx"], b["txs"], b["rxs"]
        ri, ti = np.nonzero(rxs[:, None] != txs[None, :])
        ps = np.mean(np.abs(b["H"][ri, ti]) ** 2, -1)
        pdiff = np.mean(np.abs(br["H"][ri, ti] - b["H"][ri, ti]) ** 2, -1)
        # second try (after the first, dB-based one failed): linear change power for every link, so links
        # with no change (they miss the person) count as evidence too, as in variance-based RTI
        # (Wilson and Patwari 2011); and the peak is searched inside the building only
        ok = ps > 0
        y = pdiff[ok] / ps[ok]; y = y / y.max()
        x, a = rti_solve(tx[ti[ok]], rx[ri[ok]], y)
        xc2 = 0.5 * (XE2[:-1] + XE2[1:]); yc2 = 0.5 * (YE2[:-1] + YE2[1:])
        inside = ((xc2 > 0) & (xc2 < 12))[:, None] & ((yc2 > 0) & (yc2 < 8))[None, :]
        i, j = np.unravel_index(np.argmax(np.where(inside, x, -np.inf)), x.shape)
        p = [q for q in B.PEOPLE if q["box"][4] <= z <= q["box"][5]][0]
        cx = 0.5 * (p["box"][0] + p["box"][1]); cy = 0.5 * (p["box"][2] + p["box"][3])
        err = float(np.hypot(xc2[i] - cx, yc2[j] - cy))
        np.save(os.path.join(OUT, f"people_rti_z{z}.npy"), x)
        res[f"z{z}"] = dict(found_xy=[round(float(xc2[i]), 2), round(float(yc2[j]), 2)], true_xy=[cx, cy],
                            error_m=round(err, 2), detected=bool(err < 0.5), links=int(ok.sum()),
                            peak_to_median=round(float(x.max() / (np.median(np.abs(x)) + 1e-12)), 1))
        save_fig(f"people_rti_z{z}.png", [x], [f"breathing change, shadow mode: found {res[f'z{z}']['found_xy']}, true [{cx}, {cy}]"],
                 "People layer by shadow mode (simulated)", [truth(z)])
        print(z, res[f"z{z}"], flush=True)
    json.dump(res, open(os.path.join(OUT, "people_rti.json"), "w"), indent=1)


def e7n():
    """E7 again, same-truck pairs: each truck's image either added as is (complex) or first scaled to its
    own maximum and added as magnitudes, so one bright truck cannot push the others under the rule."""
    res = {}
    combos = {"1:S": [0], "2:S+E": [0, 1], "2:S+N": [0, 2], "3:S+E+N": [0, 1, 2], "4:all": [0, 1, 2, 3]}
    for z in (1.5, 4.5):
        d = echo_data(z)
        per = {sd: image(d, sides=[sd], mode="intra", comp="phys")[0] for sd in range(4)}
        true = truth(z)
        for name, sides in combos.items():
            raw = sum(per[sd] for sd in sides)
            nrm = sum(np.abs(per[sd]) / np.abs(per[sd]).max() for sd in sides)
            res[f"z{z}_{name}"] = dict(raw=score(walls_from_image(raw)[0], true),
                                       normalised=score(walls_from_image(nrm)[0], true))
            print(z, name, {k: {kk: v[kk] for kk in ("wall_error_cm", "missed_frac", "ghost_frac")}
                            for k, v in res[f"z{z}_{name}"].items()}, flush=True)
    json.dump(res, open(os.path.join(OUT, "e7n.json"), "w"), indent=1)


def e9(alpha=None, lam_w=0.10, alpha_scale=0.1, tag=""):
    """Shadow mode (plan 5.8) from opposite and diagonal truck pairs, fused with echo (5.9)."""
    res = {}
    for z in (1.5, 4.5):
        b, e = load(z, "bldg"), load(z, "empty")
        tx, rx, txs, rxs = b["tx"], b["rx"], b["txs"], b["rxs"]
        ri, ti = np.nonzero(rxs[:, None] != txs[None, :])          # links between different trucks
        pb = np.mean(np.abs(b["H"][ri, ti]) ** 2, -1); pe = np.mean(np.abs(e["H"][ri, ti]) ** 2, -1)
        ok = (pb > 0) & (pe > 0)
        y = 10 * np.log10(pe[ok] / pb[ok])                        # dB lost to the building
        s = dict(ri=ri, ti=ti)
        R = rx[s["ri"][ok]]; T = tx[s["ti"][ok]]
        x, a = rti_solve(T, R, y, lam_w, alpha, alpha_scale)
        np.save(os.path.join(OUT, f"rti{tag}_z{z}.npy"), x)
        # fusion in log-odds (plan 5.9): echo strength above threshold adds, shadow loss adds
        img = np.load(os.path.join(OUT, f"img_z{z}_multi_phys.npy"))
        _, db = walls_from_image(img)
        true = truth(z)
        L_echo = np.clip((db - THR_DB) / 6.0, -2, 4)               # +1 per 6 dB above the -12 dB rule
        xr = (x - np.median(x)) / (np.percentile(x, 95) - np.median(x) + 1e-9)
        L_shadow = np.clip(2.0 * (xr - 0.5), -2, 2)
        fused = L_echo + L_shadow
        pred_f = fused > 0.0
        lab, n = label(pred_f)
        for k in range(1, n + 1):
            ii, jj = np.nonzero(lab == k)
            if max(np.ptp(ii), np.ptp(jj)) * CUBE < 0.6:
                pred_f[lab == k] = False
        pred_s = xr > 0.5
        res[f"z{z}"] = dict(lines=int(len(y)), alpha=float(a),
                            echo_only=score(walls_from_image(img)[0], true),
                            shadow_only=score(pred_s, true), fused=score(pred_f, true))
        save_fig(f"e9{tag}_z{z}.png", [db, 20 * np.log10(np.maximum(xr, 1e-3)), fused],
                 ["echo (dB)", "shadow mode attenuation (rel., log)", "fused log-odds"],
                 f"E9 shadow + echo, z={z} m (simulated)", [true, true, true])
        print(z, {k: (v if not isinstance(v, dict) else {kk: v[kk] for kk in ("wall_error_cm", "missed_frac", "ghost_frac")}) for k, v in res[f"z{z}"].items()}, flush=True)
    json.dump(res, open(os.path.join(OUT, f"e9{tag}.json"), "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = {"e4": e4, "e7": e7, "e8": e8, "people": people, "e9": e9, "layered": layered, "people_rti": people_rti, "e7n": e7n, "bpcheck": bpcheck,
            "layered_nodoor": lambda: layered(comps=("amp_nodoor",), tag="_nodoor")}
    for j in (jobs if sys.argv[1] == "all" else [sys.argv[1]]):
        t0 = time.time(); jobs[j](); print(f"== {j} done in {time.time()-t0:.0f} s", flush=True)
