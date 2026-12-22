"""E10: walls as mirrors (specular imaging). Same data, same scoring as E4.

Back-projection treats every pixel as a point that scatters in all directions, so each echo is spread
over an ellipse through the whole building. A flat wall does not scatter: it reflects like a mirror,
so a pair (T, R) sees a wall line only at one point, where the mirror image of T, the wall and R line up.
Interior walls run parallel or perpendicular to the outer walls (Lagunas, Amin, Ahmad, Najar,
J. Electronic Imaging 22(2) 2013). So for every candidate line y = y0 (and x = x0) each pair gives one
echo at one specular point: pairs x lines work instead of pairs x pixels, and an echo can only land
where a flat wall could have made it.

Run: python sim/e10_specular.py [run|check]   (data set chosen like e4_image: CLEW_DET / CLEW_SFX)
"""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e4_image as E

STEP = 0.02                      # offset step of candidate wall lines (m); range resolution is ~7.5 cm
OUT = E.OUT + ("/gated" if os.environ.get("CLEW_GATE", "1") == "1" else "")


def _family(g, T, R, freqs, comp, z, fam, coherent=True):
    """Specular image for one wall orientation. fam 'h': lines y = y0, 'v': lines x = x0.
    Returns |sum| on a grid (along-wall 10 cm bins x offsets STEP) plus the coordinates."""
    f0, df = freqs[0], freqs[1] - freqs[0]
    if fam == "h":
        offs = np.arange(-0.30, 8.30 + 1e-9, STEP); along_e = E.XE; a, b = 1, 0
    else:
        offs = np.arange(-0.30, 12.30 + 1e-9, STEP); along_e = E.YE; a, b = 0, 1
    nb = len(along_e) - 1
    acc = np.zeros(nb * len(offs), np.complex128 if coherent else np.float64)
    o = offs[None, :]
    for s in range(0, len(T), 512):
        Tt, Rr = T[s:s + 512], R[s:s + 512]
        at, ar = Tt[:, a:a + 1], Rr[:, a:a + 1]
        bt, br = Tt[:, b:b + 1], Rr[:, b:b + 1]
        same = np.sign(at - o) == np.sign(ar - o)                # both antennas on one side of the line
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (o - ar) / ((o - at) + (o - ar))                  # specular point splits by distance to line
        bs = br + t * (bt - br)                                   # its position along the line
        sx, sy = (bs, o + 0 * bs) if fam == "h" else (o + 0 * bs, bs)
        ok = same & (bs >= along_e[0]) & (bs < along_e[-1]) & np.isfinite(bs)
        sx = np.where(ok, sx, 6.0); sy = np.where(ok, sy, 4.0)   # park invalid points (masked below)
        et, gt = E.leg_comp(Tt[:, :1], Tt[:, 1:2], sx, sy, comp, z)
        er, gr = E.leg_comp(Rr[:, :1], Rr[:, 1:2], sx, sy, comp, z)
        dz = Rr[:, 2:3] - Tt[:, 2:3]
        L = np.hypot(sx - Tt[:, :1], sy - Tt[:, 1:2]) + np.sqrt((sx - Rr[:, :1]) ** 2 + (sy - Rr[:, 1:2]) ** 2 + dz ** 2) + et + er
        pos = L / E.C * df * E.NFFT
        i0 = np.clip(np.floor(pos).astype(np.int64), 0, E.NFFT - 2); w = pos - np.floor(pos)
        gg = g[s:s + 512]; rows = np.arange(len(Tt))[:, None]
        val = (gg[rows, i0] * (1 - w) + gg[rows, i0 + 1] * w) * np.exp(2j * np.pi * f0 * L / E.C) * 10 ** ((gt + gr) / 20)
        ib = np.clip(((bs - along_e[0]) / E.PIX).astype(np.int64), 0, nb - 1)
        idx = (ib * len(offs) + np.arange(len(offs))[None, :])[ok]
        v = val[ok]
        if coherent:
            acc += np.bincount(idx, v.real, acc.size) + 1j * np.bincount(idx, v.imag, acc.size)
        else:
            acc += np.bincount(idx, np.abs(v) ** 2, acc.size)
    img = np.abs(acc) if coherent else np.sqrt(acc)
    return img.reshape(nb, len(offs)), 0.5 * (along_e[:-1] + along_e[1:]), offs


GATE = os.environ.get("CLEW_GATE", "1") == "1"


def gate_ground(g, T, R, freqs):
    """Cut the outer walls' ground-bounce echoes out of each range profile before imaging.
    A wave can go antenna -> ground -> outer wall -> antenna (or the reverse, or ground on both legs).
    That path is longer than the direct wall echo, so the imager puts it 1 to 3 m inside the building
    (seen as a ring of false lines on the first floor, antennas 4.5 m up). The outer walls and the
    ground are known from outside (truck lidar), so the delays are predicted by mirror images:
    mirror the transmitter in the ground (z -> -z) and in the wall plane. Window: from 0.15 m before
    the front-face path to 1.3 m after it (the back-face echo of 25 cm concrete arrives ~1.1 m later).
    Fixed after two failed tries: (1) only the single ground bounce is cut; a ground-wall-ground path is
    geometrically impossible here and its predicted length equals the direct wall echo, so cutting it
    deleted the outer walls; (2) the mirror plane is the wall's centre line, where Sionna's thin-slab walls
    reflect (one pair checked: wall echo at 6.00 m, ground bounce at 10.69 m = sqrt(6^2 + 8.85^2));
    (3) the window starts 0.3 m early (the Hann-windowed 2 GHz pulse is about +-0.3 m wide)."""
    df = freqs[1] - freqs[0]
    g = g.copy()
    walls = (("y", 0.0, -1), ("y", 8.0, 1), ("x", 0.0, -1), ("x", 12.0, 1))   # axis, plane, outside sign
    n = np.arange(E.NFFT)[None, :]
    for ax, c, sgn in walls:
        k = 1 if ax == "y" else 0
        sel = ((T[:, k] - c) * sgn > 0) & ((R[:, k] - c) * sgn > 0)   # both antennas outside this wall
        if not sel.any():
            continue
        Tg = T.copy(); Tg[:, k] = 2 * c - T[:, k]; Tg[:, 2] = -Tg[:, 2]   # mirrored in wall and ground
        for L in (np.linalg.norm(Tg - R, axis=1),):
            i_lo = ((L - 0.30) / E.C * df * E.NFFT)[:, None]; i_hi = ((L + 1.3) / E.C * df * E.NFFT)[:, None]
            g[(n >= i_lo) & (n <= i_hi) & sel[:, None]] = 0
    return g


def to_cube_map(hv):
    """Max over both families of every specular-image cell that falls in each 20 cm cube."""
    nx, ny = len(E.XE2) - 1, len(E.YE2) - 1
    m = np.zeros((nx, ny))
    for fam, (img, along, offs) in hv.items():
        A, O = np.meshgrid(along, offs, indexing="ij")
        X, Y = (A, O) if fam == "h" else (O, A)
        ix = np.clip(((X - E.XE2[0]) / E.CUBE).astype(int), 0, nx - 1)
        iy = np.clip(((Y - E.YE2[0]) / E.CUBE).astype(int), 0, ny - 1)
        np.maximum.at(m, (ix.ravel(), iy.ravel()), img.ravel())
    return m


def walls(m, thr_db=E.THR_DB):
    """Same a-priori rule as E4: wall if within 12 dB of the strongest cube; runs shorter than 0.6 m dropped."""
    db = 20 * np.log10(m / m.max() + 1e-12)
    pred = db > thr_db
    lab, n = E.label(pred)
    for k in range(1, n + 1):
        ii, jj = np.nonzero(lab == k)
        if max(np.ptp(ii), np.ptp(jj)) * E.CUBE < 0.6:
            pred[lab == k] = False
    return pred, db


def walls_layered(m, thr_db=E.THR_DB, inset=0.4):
    """Layer 1: global rule (finds the outer walls, which trucks also see by camera and lidar).
    Layer 2: cubes more than `inset` inside the outer wall line, same rule against their own maximum.
    Rule fixed at 21:30 on 10 Dec 2026, before it was scored."""
    p1, db = walls(m, thr_db)
    xc = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc = 0.5 * (E.YE2[:-1] + E.YE2[1:])
    inside = ((xc > inset) & (xc < 12 - inset))[:, None] & ((yc > inset) & (yc < 8 - inset))[None, :]
    p2, db2 = walls(np.where(inside, m, 0.0), thr_db)
    return p1 | (p2 & inside), np.where(inside, db2, db)


def runs(m, n=3):
    """Strength of straight runs: grey opening with a line of n cubes (0.6 m, the plan's shortest wall)
    along x and along y, keep the larger. A compact blob (a person, a corner flash) shorter than 0.6 m
    in both directions is removed; a wall keeps its strength. Designed at 21:35 after the first E10 score."""
    from scipy.ndimage import grey_opening
    return np.maximum(grey_opening(m, size=(n, 1)), grey_opening(m, size=(1, n)))


def walls_runs(m, thr_db=E.THR_DB, inset=0.4):
    return walls_layered(runs(m), thr_db, inset)


def run(zs=tuple(float(v) for v in os.environ.get("CLEW_ZS", "1.5,4.5").split(",")), variants=(("multi", "amp", True), ("multi", "phys", True), ("intra", "amp", True),
                                  ("multi", "amp", False))):
    res = {}
    for z in zs:
        d = E.echo_data(z); true = E.truth(z)
        for mode, comp, coh in variants:
            t0 = time.time()
            pairs = E.pair_list(d["txs"], d["rxs"], [0, 1, 2, 3], mode)
            g = E.profiles(d["H"], d["freqs"], pairs)
            T, R = d["tx"][pairs[:, 1]], d["rx"][pairs[:, 0]]
            if GATE:
                g = gate_ground(g, T, R, d["freqs"])
            hv = {f: _family(g, T, R, d["freqs"], comp, z, f, coh) for f in ("h", "v")}
            m = to_cube_map(hv); pred, db = walls_runs(m)
            dt = time.time() - t0
            key = f"z{z}_{mode}_{comp}_{'coh' if coh else 'pow'}"
            res[key] = dict(E.score(pred, true), seconds=round(dt, 1), pairs=len(pairs))
            np.save(f"{OUT}/spec_{key}.npy", m)
            print(key, res[key], flush=True)
            if (mode, comp, coh) == variants[0]:
                E.save_fig(f"spec_z{z}.png", [db, np.where(pred, 0.0, -30.0)],
                           [f"specular image ({mode}, {comp}), dB", "walls (0.6 m runs, layered, -12 dB)"],
                           f"E10 walls as mirrors, z={z} m (simulated)", [true, true])
    json.dump(res, open(f"{OUT}/e10.json", "w"), indent=1)


def sides_test(zs=(1.5, 4.5), comp=os.environ.get("CLEW_COMP", "amp")):
    """Two trucks only: which two sides? Same data (all four sides were simulated), same rule (walls_runs).
    Truth is the whole floor, so walls a layout cannot see count as missed. 'all4 (2 trucks moved)'
    is the four-side result, which two trucks can collect by driving to the other sides (twice the time)."""
    opts = {"S": (0,), "S+N": (0, 2), "E+W": (1, 3), "S+E": (0, 1), "S+W": (0, 3), "N+E": (2, 1),
            "all4": (0, 1, 2, 3)}
    res = {}
    for z in zs:
        d = E.echo_data(z); true = E.truth(z)
        for name, sd in opts.items():
            for mode in ("intra", "multi"):
                if mode == "multi" and name in ("S", "S+N", "E+W"):
                    continue                                  # no neighbouring trucks, so multi = intra
                t0 = time.time()
                pairs = E.pair_list(d["txs"], d["rxs"], list(sd), mode)
                g = E.profiles(d["H"], d["freqs"], pairs)
                T, R = d["tx"][pairs[:, 1]], d["rx"][pairs[:, 0]]
                if GATE:
                    g = gate_ground(g, T, R, d["freqs"])
                hv = {f: _family(g, T, R, d["freqs"], comp, z, f) for f in ("h", "v")}
                m = to_cube_map(hv); pred, _ = walls_runs(m)
                key = f"z{z}_{name}_{mode}" + ("" if comp == "amp" else f"_{comp}")
                res[key] = dict(E.score(pred, true), pairs=len(pairs), seconds=round(time.time() - t0, 1))
                np.save(f"{OUT}/spec2_{key}.npy", m)
                print(key, {k: res[key][k] for k in ("wall_error_cm", "missed_frac", "ghost_frac", "pairs", "seconds")},
                      flush=True)
    json.dump(res, open(f"{OUT}/e10_sides" + ("" if comp == "amp" else f"_{comp}") + ".json", "w"), indent=1)


def walls_two(m_sum, m_fused, thr_db=E.THR_DB, inset=0.4, use_runs=True):
    """Layer 1: outer walls from the per-truck images added (each truck sees its own near wall).
    Layer 2: interior from the two-truck agreement image (geometric mean), -12 dB of its own maximum,
    measured along 0.6 m straight runs. Corrected 21:45: the first try applied the agreement image to the
    outer walls as well, which removed them (each outer wall is seen strongly by one truck only)."""
    p1, _ = walls(m_sum, thr_db)
    xc = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc = 0.5 * (E.YE2[:-1] + E.YE2[1:])
    inside = ((xc > inset) & (xc < 12 - inset))[:, None] & ((yc > inset) & (yc < 8 - inset))[None, :]
    p2, _ = walls(np.where(inside, runs(m_fused) if use_runs else m_fused, 0.0), thr_db)
    return p1 | (p2 & inside)


def walls_cfar(m_sum, m_fused, k_db=6.0, win=11, floor_db=-25.0, inset=0.4):
    """Like walls_two, but the interior threshold is local (CFAR, as in radar detection; Nezirovic thesis,
    TU Delft 2010, in docs/research/methods-radar.md): a cube is wall if its agreement value is k_db above
    the median of the win x win cubes around it (11 cubes = 2.2 m) and above floor_db of the interior max,
    measured on 0.6 m straight runs. Rule written 21:53 on 10 Dec 2026 after seeing that two or three hot
    spots 25 dB above the rest set the global -12 dB threshold on the ground floor; constants not tuned."""
    from scipy.ndimage import median_filter
    p1, _ = walls(m_sum)
    xc = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc = 0.5 * (E.YE2[:-1] + E.YE2[1:])
    inside = ((xc > inset) & (xc < 12 - inset))[:, None] & ((yc > inset) & (yc < 8 - inset))[None, :]
    r = np.where(inside, runs(m_fused), 0.0)
    med = median_filter(r, size=win, mode="constant")
    p2 = (r > med * 10 ** (k_db / 20)) & (r > r.max() * 10 ** (floor_db / 20))
    return p1 | (p2 & inside)


def walls_pct(m_sum, m_fused, thr_db=E.THR_DB, pct=99.0, inset=0.4):
    """walls_two with the interior threshold taken from the 99th percentile of interior values instead of the
    maximum, so a few hot spots cannot set it. Cause seen 21:55 on 10 Dec 2026: on the ground floor the
    open door in the south outer wall (x 2.0 to 3.0 m) lets echoes skip the 31 dB wall loss, and the inner
    wall right behind it outshines the rest. Last rule tried on this building; written before scoring."""
    p1, _ = walls(m_sum)
    xc = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc = 0.5 * (E.YE2[:-1] + E.YE2[1:])
    inside = ((xc > inset) & (xc < 12 - inset))[:, None] & ((yc > inset) & (yc < 8 - inset))[None, :]
    r = np.where(inside, runs(m_fused), 0.0)
    ref = np.percentile(r[inside], pct)
    return p1 | ((r > ref * 10 ** (thr_db / 20)) & inside)


def walls_line(m_sum, m_fused, seg=5, off=(3, 6), k_db=6.0, floor_db=-25.0, inset=0.4):
    """Line test against the diffuse floor (written 21:58 on 10 Dec 2026 after diffuse scattering filled the
    interior with ghosts; constants set once, before scoring on any data set). A wall is a straight line, while
    diffuse echoes spread over an area. For walls along x: average the agreement image over seg cubes (1 m)
    along x; the floor is the median of that average 3 to 6 cubes (0.6 to 1.2 m) to either side in y; keep
    cubes k_db above the floor, above floor_db of the interior maximum, and at a local peak across the line
    (so a wall is one cube thick). Same for walls along y. Outer walls come from the summed image as before."""
    from scipy.ndimage import uniform_filter1d
    p1, _ = walls(m_sum)
    xc = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc = 0.5 * (E.YE2[:-1] + E.YE2[1:])
    inside = ((xc > inset) & (xc < 12 - inset))[:, None] & ((yc > inset) & (yc < 8 - inset))[None, :]
    r = np.where(inside, m_fused, 0.0)
    det = np.zeros_like(inside)
    for along in (0, 1):                                   # 0: wall runs along x; 1: along y
        across = 1 - along
        L = uniform_filter1d(r, seg, axis=along, mode="constant")
        sh = lambda k: np.roll(L, k, axis=across)
        floor = np.median(np.stack([sh(k) for a in range(off[0], off[1] + 1) for k in (a, -a)]), axis=0)
        peak = (L >= sh(1)) & (L >= sh(-1))
        det |= (L > floor * 10 ** (k_db / 20)) & (L > L[inside].max() * 10 ** (floor_db / 20)) & peak
    return p1 | (det & inside)


def fused_test(zs=None, comps=("phys", "amp")):
    """Each truck images on its own clock (E8: no shared clock needed). A wall line counts only where both
    opposite trucks see it: per wall direction, the image is the geometric mean of the two opposite trucks'
    images (south and north for walls along x, east and west for walls along y). A multi-bounce ghost lands
    in different places for the two trucks and is suppressed; a real wall seen from both faces stays.
    Idea: multi-view fusion of single-view layouts (JEIT 2013, doi 10.3724/SP.J.1146.2012.01056, abstract only).
    Rule fixed at 21:42 on 10 Dec 2026 before scoring. Layouts: S+N (two parked trucks), all4 (two trucks moved)."""
    res = {}
    zs = zs or [float(v) for v in os.environ.get("CLEW_ZS", "1.5,4.5").split(",")]
    for z in zs:
        d = E.echo_data(z); true = E.truth(z)
        for comp in comps:
            img = {}
            for side in range(4):
                pairs = E.pair_list(d["txs"], d["rxs"], [side], "intra")
                g = E.profiles(d["H"], d["freqs"], pairs)
                T, R = d["tx"][pairs[:, 1]], d["rx"][pairs[:, 0]]
                if GATE:
                    g = gate_ground(g, T, R, d["freqs"])
                img[side] = {f: _family(g, T, R, d["freqs"], comp, z, f) for f in ("h", "v")}
            for name, fams in (("S+N", {"h": (0, 2)}), ("all4", {"h": (0, 2), "v": (1, 3)})):
                hv = {}; hs = {}
                used = sorted({s_ for ab in fams.values() for s_ in ab})
                for f in ("h", "v"):                               # per-truck magnitudes added (layer 1)
                    hs[f] = (sum(img[s_][f][0] for s_ in used), img[0][f][1], img[0][f][2])
                m_sum = to_cube_map(hs)
                for f, (a, b) in fams.items():
                    A, B_ = img[a][f], img[b][f]
                    hv[f] = (np.sqrt(A[0] * B_[0]), A[1], A[2])
                if "v" not in hv:                                  # S+N: walls along y from the same two trucks
                    hv["v"] = (np.sqrt(img[0]["v"][0] * img[2]["v"][0]), img[0]["v"][1], img[0]["v"][2])
                m = to_cube_map(hv)
                for rule, pred in (("sum_global", walls(m_sum)[0]), ("sum_runs", walls_runs(m_sum)[0]),
                                   ("two_layer", walls_two(m_sum, m)), ("two_layer_noruns", walls_two(m_sum, m, use_runs=False)), ("cfar", walls_cfar(m_sum, m)), ("pct99", walls_pct(m_sum, m)), ("line", walls_line(m_sum, m))):
                    key = f"z{z}_{name}_{comp}_{rule}"
                    res[key] = E.score(pred, true)
                    print(key, {k: res[key][k] for k in ("wall_error_cm", "missed_frac", "ghost_frac")}, flush=True)
                np.save(f"{OUT}/fused_z{z}_{name}_{comp}.npy", m); np.save(f"{OUT}/sum_z{z}_{name}_{comp}.npy", m_sum)
    json.dump(res, open(f"{OUT}/e10_fused.json", "w"), indent=1)


def check():
    """Self-check on a synthetic mirror: one wall at y0 = 3.5 m seen by a row of antennas at y = -2 m."""
    xs = np.linspace(1, 11, 41); T = np.c_[xs, -2 + 0 * xs, 1.5 + 0 * xs]; R = T.copy()
    freqs = np.linspace(1e9, 3e9, 401)
    pairs = np.array([(r, t) for t in range(len(xs)) for r in range(len(xs))])
    Tp, Rp = T[pairs[:, 1]], R[pairs[:, 0]]
    L = np.hypot(Tp[:, 0] - Rp[:, 0], 2 * (3.5 + 2))                 # mirror path, free space
    H = np.zeros((len(xs), len(xs), len(freqs)), complex)
    H[pairs[:, 0], pairs[:, 1]] = np.exp(-2j * np.pi * freqs[None, :] * L[:, None] / E.C)
    g = E.profiles(H, freqs, pairs)
    img, along, offs = _family(g, Tp, Rp, freqs, "none", 1.5, "h")
    k = np.unravel_index(img.argmax(), img.shape)
    assert abs(offs[k[1]] - 3.5) <= STEP and 1 <= along[k[0]] <= 11, (offs[k[1]], along[k[0]])
    print(f"e10 check ok: peak at y0 = {offs[k[1]]:.2f} m (true 3.50), x = {along[k[0]]:.1f} m")


def speed(z=1.5):
    """Same pairs, one CPU core each: back-projection against the mirror method."""
    d = E.echo_data(z)
    pairs = E.pair_list(d["txs"], d["rxs"], [0, 1, 2, 3], "multi")
    g = E.profiles(d["H"], d["freqs"], pairs); T, R = d["tx"][pairs[:, 1]], d["rx"][pairs[:, 0]]
    t0 = time.time(); [_family(g, T, R, d["freqs"], "amp", z, f) for f in ("h", "v")]; t1 = time.time()
    E.backproject(g, d["freqs"], pairs, d["tx"], d["rx"], "amp", z, nproc=1); t2 = time.time()
    r = dict(pairs=len(pairs), mirror_s=round(t1 - t0, 1), backprojection_s=round(t2 - t1, 1))
    json.dump(r, open(f"{OUT}/e10_speed.json", "w")); print("speed", r, flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"run": run, "check": check, "speed": speed, "sides": sides_test, "fused": fused_test}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
