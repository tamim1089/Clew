"""Beaver: scorer for doorways and furniture in raw low-row scans. Everything it reads is SIMULATED.
Written on 2026-12-22 before the five-version scan arrived (predictions: docs/debate/agents/things/predictions.md).

Raw file: H_hollow (pairs, tones), tx, rx in the side's frame (along the wall, -distance, height), freqs, dist.
Names: <dir>/raw_hollow_<villa>_<side>_low_<version>.npz, versions v1_base, v2_no_furn, v3_doors_open, v4_people, v5_cat_shoe.

  things_score.py images G502        one picture per raw file (cached), starts no new one that would pass 55 s: run until it says ALL DONE
  things_score.py score  G502        doors, furniture, wrong marks, controls, and the checks that need two versions
  things_score.py selftest           made-up data with a known answer
Options: --dir folder, --tag low, --sides east,west, --file side:version=path (repeat), --cache folder, --tmp folder (selftest)

Method, one version at a time (this is all an officer would have):
  noise of 1 microwatt added; focusing through the outer wall (backprojection, two row groups combined by power).
  Doors (true walls given): echo strength along the true wall line; a doorway window scores by how much weaker it is inside than beside it.
  Furniture: the part of the raw data that is the same at every position along the wall is taken out (median over positions, per antenna
  pair shape), the rest is focused, and marks are the places that stand out from their surroundings. Marks = as many as there are pieces.
Checks with two versions (NOT available in the field) say whether an echo is in the data at all."""
import os, sys, time, json, hashlib
import numpy as np
from scipy.ndimage import maximum_filter, median_filter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "docs", "debate", "agents", "things")
C0, T_OUT, EPS_OUT, T0 = 299792458.0, 0.20, 3.15, time.time()
VERSIONS = ("v1_base", "v2_no_furn", "v3_doors_open", "v4_people", "v5_cat_shoe")
ZPIX = (0.4, 0.9, 1.4)                        # picture heights for furniture
ZWALL = ((0.5, 0.65, 0.8), (1.2, 1.35, 1.5))  # mirror heights of the two row groups, for wall lines
DELTA = np.arange(-0.10, 0.101, 0.02)         # depth search around a true wall (delay model is not exact)
DU, DD, DMAX = 0.05, 0.05, 6.5
NOISE = "noise"
# the people, cats and shoes as sim/lab/neon_p5p6_lowrows.py places them in the G502 versions v4 and v5
LIVING = {("G502", "v4_people"): [("standing", (4.72, 5.12, 1.09, 1.34)), ("sitting", (11.80, 12.25, 7.15, 7.55)), ("lying", (0.37, 2.07, 3.63, 3.98))],
          ("G502", "v5_cat_shoe"): [("cat", (6.30, 6.75, 9.90, 10.05)), ("cat west", (1.80, 2.25, 7.00, 7.15)), ("shoes", (1.90, 2.20, 7.53, 7.83))]}


def forbid(villa):
    if villa.startswith("G") and villa[1:].isdigit() and 401 <= int(villa[1:]) <= 440:
        sys.exit("villas G401 to G440 are the final exam: not opened here")


# ---------------------------------------------------------------- the house (truth)
def house_from_villa(villa):
    forbid(villa)
    os.environ["VILLA"] = villa; os.environ["HARD"] = "1"
    sys.path[:0] = [os.path.dirname(HERE), HERE]
    import villa as V
    D = float(V.OUT["depth"]); W = float(V.OUT["width"])
    walls = []
    for w in V.WALLS:
        if w["z"][0] > 0.1 or w.get("grp") != "in":
            continue
        doors = [(float(a), float(b), "shut" if any(f["name"] == f"door_{w['name']}_{k}" for f in V.FURNITURE) else "open") for k, (a, b) in enumerate(w["doors"])]
        walls.append(dict(name=w["name"], axis=w["axis"], at=float(w["at"]), a=float(w["a"]), b=float(w["b"]), doors=doors))
    pieces = [dict(name=f["name"], cls=f["cls"], box=[float(q) for q in f["box"]]) for f in V.FURNITURE
              if f["cls"] not in ("door", "duct", "unit", "gate", "car") and f["box"][4] < 2.5]
    openings = {}
    for w in V.WALLS:
        side = {"facade": "front", "back": "back", "west": "west", "east": "east"}.get(w["name"])
        if side:
            openings[side] = [(float(a), float(b)) for a, b in w.get("doors", [])] + [(float(q[0]), float(q[1])) for q in w.get("windows", []) if q[2] < 2.5]
    return dict(villa=villa, W=W, D=D, walls=walls, pieces=pieces, openings=openings)


def side_geom(H, side):
    """length along the wall, depth of the house from this side, wall axis, depth of a wall line, and house (x, y) of a point (u, d)"""
    W, D = H["W"], H["D"]
    L, deep = (W, D) if side in ("front", "back") else (D, W)
    axis = "x" if side in ("front", "back") else "y"
    place = dict(west=lambda at: at, east=lambda at: W - at, front=lambda at: at, back=lambda at: D - at)[side]
    house = dict(west=lambda u, d: (d, u), east=lambda u, d: (W - d, u), front=lambda u, d: (u, d), back=lambda u, d: (u, D - d))[side]
    return L, deep, axis, place, house


def walls_of(H, side):
    L, deep, axis, place, _ = side_geom(H, side)
    return [dict(w, depth=place(w["at"])) for w in H["walls"] if w["axis"] == axis and 0.2 < place(w["at"]) < deep - 0.2]


# ---------------------------------------------------------------- data
def noise_sigma(tx, nf):
    P_INST, G_RX, NF_DB, KT = 1e-6, 10 ** 0.6, 6.0, 1.380649e-23 * 290          # the budget of sim/oneside.py and of the P1 test
    span = np.ptp(tx[:, 0]) + 0.4
    t_tone = (128 / 8 / 1.2) / (len(tx) / span) / nf
    return float(np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST * G_RX)))


def load(path, seed, only_noise=False):
    q = np.load(path)
    key = "H_hollow" if "H_hollow" in q.files else "H"
    H = q[key].astype(np.complex64); tx = q["tx"].astype(np.float32); rx = q["rx"].astype(np.float32); f = q["freqs"].astype(float)
    a = float(q["dist"])
    rng = np.random.default_rng(seed)
    s = noise_sigma(tx, len(f))
    n = ((rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * s / np.sqrt(2)).astype(np.complex64)
    return dict(H=n if only_noise else H + n, tx=tx, rx=rx, f=f, a=a)


def remove_same_everywhere(S):
    """Take out what is the same at every position along the wall: median over positions for each antenna pair shape."""
    H, tx, rx = S["H"], S["tx"], S["rx"]
    key = np.stack([np.round(rx[:, 0] - tx[:, 0], 3), np.round(tx[:, 2], 3), np.round(rx[:, 2], 3)], 1)
    _, g = np.unique(key, axis=0, return_inverse=True)
    out = H.copy()
    for k in range(g.max() + 1):
        i = np.flatnonzero(g == k)
        if len(i) >= 5:
            out[i] -= (np.median(H[i].real, 0) + 1j * np.median(H[i].imag, 0)).astype(np.complex64)
    return out


def compress(H, f):
    """Range profiles: P[pair, n] at two-way path length n * dL, with the first tone's phase left to the caller."""
    w = np.hanning(len(f) + 2)[1:-1]; w = (w / w.mean()).astype(np.float32)
    nfft = 4096
    P = np.fft.ifft(H * w[None, :], n=nfft, axis=1) * (nfft / len(f))
    return P.astype(np.complex64), C0 / (nfft * (f[1] - f[0])), float(f[0])


def focus_column(Ps_in, dL, f0, tx, rx, a, u, d, z, mask):
    """Coherent sum at the points (u, d[i], z[i]) over the pairs in mask, one result per profile array in Ps_in (same geometry).
    d, z: flat arrays of the points of one column."""
    d = d.astype(np.float32); z = z.astype(np.float32)
    mid = 0.5 * (tx[:, 0] + rx[:, 0])
    aper = np.clip(0.6 * (a + d), 0.5, 2.0).astype(np.float32)
    sel = np.flatnonzero(mask & (np.abs(mid - u) < aper.max()))
    if not len(sel):
        return [np.zeros(len(d), np.complex64) for _ in Ps_in]
    T, R = tx[sel], rx[sel]
    off = np.abs(mid[sel] - np.float32(u))[:, None] / aper[None, :]
    wgt = np.where(off < 1, np.cos(np.float32(np.pi / 2) * off) ** 2, np.float32(0))     # taper by distance of the pair's middle from the point
    Y = (np.float32(a) + d)[None, :]
    L = np.float32(0)
    for ant in (T, R):
        leg = np.sqrt((ant[:, 0:1] - np.float32(u)) ** 2 + Y ** 2 + (ant[:, 2:3] - z[None, :]) ** 2)
        c = Y / leg
        L = L + leg + np.float32(T_OUT) * (np.sqrt(np.float32(EPS_OUT - 1) + c * c) - c)   # extra path through the outer wall
    idx = L / np.float32(dL)
    i0 = np.clip(idx.astype(np.int32), 0, Ps_in[0].shape[1] - 2); fr = idx - i0
    w = wgt * np.exp(1j * (np.float32(2 * np.pi * f0 / C0) * L)); norm = np.maximum(wgt.sum(0), 1e-9)
    flat = sel[:, None] * Ps_in[0].shape[1] + i0
    out = []
    for P in Ps_in:
        v = P.ravel()[flat] * (1 - fr) + P.ravel()[flat + 1] * fr
        out.append(((w * v).sum(0) / norm).astype(np.complex64))
    return out


def groups(tx, rx):
    lo = (tx[:, 2] < 1.0) & (rx[:, 2] < 1.0)
    hi = (tx[:, 2] >= 1.0) & (rx[:, 2] >= 1.0)
    if not lo.any() or not hi.any():          # files with one row group only (e.g. rows 2.0 and 2.3): use everything twice
        lo = hi = np.ones(len(tx), bool)
    return (lo, hi)


def picture(S, H, side, Hs, H_bg=None):
    """Furniture pictures (groups, heights, u, d) of H and of H_bg, and the wall lines of this side from H."""
    P, dL, f0 = compress(H, S["f"])
    Pb = compress(H_bg, S["f"])[0] if H_bg is not None else None
    L, deep, *_ = side_geom(Hs, side)
    u = np.arange(0.0, L + 1e-9, DU); d = np.arange(0.05, min(deep - 0.15, DMAX) + 1e-9, DD)
    G = groups(S["tx"], S["rx"])
    dd, zz = np.meshgrid(d, ZPIX, indexing="ij")
    img = np.zeros((2, len(ZPIX), len(u), len(d)), np.complex64); img_bg = img.copy()
    Ps = [P] if Pb is None else [P, Pb]
    for i, ui in enumerate(u):
        for g in (0, 1):
            v = focus_column(Ps, dL, f0, S["tx"], S["rx"], S["a"], ui, dd.ravel(), zz.ravel(), G[g])
            img[g, :, i] = v[0].reshape(len(d), len(ZPIX)).T
            img_bg[g, :, i] = v[-1].reshape(len(d), len(ZPIX)).T
    walls = {}
    for w in walls_of(Hs, side):
        uw = np.arange(w["a"], w["b"] + 1e-9, DU)
        val = np.zeros((2, 3, len(uw), len(DELTA)), np.complex64)
        for g in (0, 1):
            ddw, zzw = np.meshgrid(w["depth"] + DELTA, ZWALL[g], indexing="ij")
            for i, ui in enumerate(uw):
                v = focus_column([P], dL, f0, S["tx"], S["rx"], S["a"], ui, ddw.ravel(), zzw.ravel(), G[g])[0]
                val[g, :, i] = v.reshape(len(DELTA), 3).T
        walls[w["name"]] = (uw, val)
    return u, d, img, img_bg, walls


def outer_ref(S, side, Hs):
    """Level of the outer wall at its own face (0 dB reference of all pictures of this side)."""
    P, dL, f0 = compress(S["H"], S["f"])
    L, *_ = side_geom(Hs, side)
    G = groups(S["tx"], S["rx"])
    vals = []
    for ui in np.arange(1.0, L - 1.0, 0.25):
        if any(a - 0.3 < ui < b + 0.3 for a, b in Hs["openings"].get(side, [])):
            continue
        for g in (0, 1):
            d = np.arange(-0.05, 0.051, 0.01)
            v = focus_column([P], dL, f0, S["tx"], S["rx"], S["a"], ui, d, np.full(len(d), ZWALL[g][1]), G[g])[0]
            vals.append(np.abs(v).max() ** 2)
    return float(np.median(vals))


# ---------------------------------------------------------------- files and cache
def find_files(args, Hs):
    opt = dict(dir=os.path.join(ROOT, "results", "neon"), tag="low", sides="east,west,front,back", cache=os.path.join(OUT_DIR, "cache"))
    files = {}
    it = iter(args)
    for x in it:
        if x == "--file":
            k, p = next(it).split("=", 1); side, ver = k.split(":"); files[(side, ver)] = p
        elif x.startswith("--"):
            opt[x[2:]] = next(it)
    if not files:
        for side in opt["sides"].split(","):
            for ver in VERSIONS:
                p = os.path.join(opt["dir"], f"raw_hollow_{Hs['villa']}_{side}_{opt['tag']}_{ver}.npz")
                if os.path.exists(p):
                    files[(side, ver)] = p
    return files, opt


def cache_path(opt, villa, side, ver):
    return os.path.join(opt["cache"], f"{villa}_{opt['tag']}_{side}_{ver}.npz")


def make_one(path, side, ver, Hs, out, only_noise=False):
    seed = int(hashlib.sha1(f"{side}{ver}{only_noise}".encode()).hexdigest()[:8], 16)
    S = load(path, seed, only_noise)
    u, d, img, img_bg, walls = picture(S, S["H"], side, Hs, remove_same_everywhere(S))
    ref = outer_ref(load(path, seed), side, Hs)
    data = dict(u=u, d=d, img=img, img_bg=img_bg, ref=ref, src=os.path.abspath(path), mtime=os.path.getmtime(path))
    for name, (uw, val) in walls.items():
        data[f"uw_{name}"] = uw; data[f"w_{name}"] = val
    os.makedirs(os.path.dirname(out), exist_ok=True)
    np.savez(out + ".tmp.npz", **data); os.replace(out + ".tmp.npz", out)


def images(Hs, args):
    files, opt = find_files(args, Hs)
    if not files:
        sys.exit("no raw files found in " + opt["dir"])
    jobs = [(s, v, p, False) for (s, v), p in sorted(files.items())]
    jobs += [(s, NOISE, p, True) for (s, v), p in sorted(files.items()) if v == "v1_base"]
    last = 0.0
    for side, ver, path, only_noise in jobs:
        out = cache_path(opt, Hs["villa"], side, ver)
        if os.path.exists(out):
            z = np.load(out)
            if str(z["src"]) == os.path.abspath(path) and float(z["mtime"]) == os.path.getmtime(path):
                continue
        if last and time.time() - T0 + last > 55:
            print("time budget: run the same command again"); return False
        t = time.time(); make_one(path, side, ver, Hs, out, only_noise); last = time.time() - t
        print(f"picture {side} {ver}: {last:.1f} s", flush=True)
    print("ALL DONE")
    return True


# ---------------------------------------------------------------- scoring
def db10(x):
    return 10 * np.log10(np.maximum(x, 1e-30))


def wall_strength(val, group=None):
    """(group, height, u, delta) complex -> strength along u: mean power over heights and groups, best depth."""
    p = np.abs(val) ** 2
    p = p[group:group + 1] if group is not None else p
    return p.mean((0, 1)).max(-1)


def contrast(uw, s, a, b, w):
    """dB beside the window [a, b] minus dB inside it. Flanks: 0.1 to 0.6 m beyond each end, on the wall, outside other doorways."""
    sdb = db10(s)
    inside = (uw > a + 0.1) & (uw < b - 0.1)
    flank = (((uw > a - 0.6) & (uw < a - 0.1)) | ((uw > b + 0.1) & (uw < b + 0.6))) & (uw >= w["a"]) & (uw <= w["b"])
    for d0, d1, _ in w["doors"]:                # a doorway is not wall: it may not serve as the wall beside another window
        if abs(d0 - a) > 1e-6 or abs(d1 - b) > 1e-6:
            flank &= ~((uw > d0 - 0.05) & (uw < d1 + 0.05))
    if inside.sum() < 2 or flank.sum() < 4:
        return None
    return float(np.median(sdb[flank]) - np.median(sdb[inside]))


def solid_windows(w, width, openings):
    out = []
    for u0 in np.arange(w["a"] + 0.2, w["b"] - 0.2 - width + 1e-9, 0.1):
        if any(u0 < d1 + 0.3 and u0 + width > d0 - 0.3 for d0, d1, _ in w["doors"]):
            continue
        if any(u0 < o1 + 0.2 and u0 + width > o0 - 0.2 for o0, o1 in openings):
            continue
        out.append((float(u0), float(u0 + width)))
    return out


def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return None
    return float(np.mean([(np.sum(neg < p) + 0.5 * np.sum(neg == p)) / len(neg) for p in pos]))


def door_test(Hs, side, Z, ver, group=None):
    """Per doorway: its contrast, the share of solid places of the same wall that score lower, and the same for the doorway moved 1.5 m."""
    out = []
    ops = Hs["openings"].get(side, [])
    for w in walls_of(Hs, side):
        if not w["doors"] or f"uw_{w['name']}" not in Z.files:
            continue
        uw = Z[f"uw_{w['name']}"]; s = wall_strength(Z[f"w_{w['name']}"], group)
        for k, (d0, d1, state) in enumerate(w["doors"]):
            st = "open" if ver == "v3_doors_open" else state
            c = contrast(uw, s, d0, d1, w)
            if c is None:
                continue
            neg = [x for x in (contrast(uw, s, a, b, w) for a, b in solid_windows(w, d1 - d0, ops)) if x is not None]
            moved = []
            for sh in (1.5, -1.5):
                a, b = d0 + sh, d1 + sh
                if a >= w["a"] + 0.1 and b <= w["b"] - 0.1 and not any(a < e1 + 0.2 and b > e0 - 0.2 for e0, e1, _ in w["doors"]):
                    x = contrast(uw, s, a, b, w)
                    if x is not None:
                        moved.append(x)
            out.append(dict(side=side, wall=w["name"], door=k, depth=round(w["depth"], 2), width=round(d1 - d0, 2), state=st,
                            contrast=c, share=auc([c], neg), solid=len(neg), moved=[auc([m], neg) for m in moved],
                            behind_opening=bool(any(d0 < o1 and d1 > o0 for o0, o1 in ops))))
    return out


def marks_from(Z, Zn, side, Hs):
    """Places that stand out in the background-removed picture, strongest first: (stand-out dB, u, d, level dB re outer wall)."""
    u, d = Z["u"], Z["d"]
    P = (np.abs(Z["img_bg"]) ** 2).mean((0, 1))
    noise = np.median((np.abs(Zn["img_bg"]) ** 2).mean((0, 1)), 0) if Zn is not None else np.zeros(len(d))
    ring = np.ones((int(round(2.0 / DU)) + 1, int(round(1.0 / DD)) + 1), bool)
    c0, c1 = ring.shape[0] // 2, ring.shape[1] // 2
    h0, h1 = int(round(0.3 / DU)), int(round(0.2 / DD))
    ring[c0 - h0:c0 + h0 + 1, c1 - h1:c1 + h1 + 1] = False
    Pdb = db10(P)
    stand = Pdb - median_filter(Pdb, footprint=ring, mode="reflect")
    top = (stand == maximum_filter(stand, size=(int(round(0.5 / DU)) + 1, int(round(0.35 / DD)) + 1))) & (Pdb > db10(noise)[None, :] + 10)
    ref = float(Z["ref"])
    out = []
    for i, j in zip(*np.nonzero(top)):
        if d[j] < 0.5 and any(o0 - 0.2 < u[i] < o1 + 0.2 for o0, o1 in Hs["openings"].get(side, [])):
            continue                                                      # outer windows and doors are seen by eye
        out.append((float(stand[i, j]), float(u[i]), float(d[j]), float(db10(P[i, j] / ref))))
    return sorted(out, reverse=True)


def merge_marks(per_side, Hs, off=0.3):
    """Marks of all sides in house coordinates (face point, and box middle 0.3 m behind it), no two middles within 0.4 m."""
    cand = []
    for side, L in per_side.items():
        *_, house = side_geom(Hs, side)
        for sc, u, d, lev in L:
            cand.append(dict(score=sc, side=side, u=u, d=d, level=lev, face=house(u, d), mid=house(u, d + off)))
    cand.sort(key=lambda m: -m["score"])
    kept = []
    for m in cand:
        if all(np.hypot(m["mid"][0] - k["mid"][0], m["mid"][1] - k["mid"][1]) >= 0.4 for k in kept):
            kept.append(m)
    return kept


def match(marks, pieces, mode="mid", shift=(0.0, 0.0)):
    """One mark per piece, strongest first. mid: box middles within 0.4 m. foot: face point within 0.4 m of the footprint."""
    used, hits = set(), {}
    for n, m in enumerate(marks):
        best = None
        for k, p in enumerate(pieces):
            if k in used:
                continue
            x0, x1, y0, y1 = p["box"][0] + shift[0], p["box"][1] + shift[0], p["box"][2] + shift[1], p["box"][3] + shift[1]
            if mode == "mid":
                dist = np.hypot(m["mid"][0] - (x0 + x1) / 2, m["mid"][1] - (y0 + y1) / 2)
            else:
                dist = np.hypot(max(x0 - m["face"][0], 0, m["face"][0] - x1), max(y0 - m["face"][1], 0, m["face"][1] - y1))
            if dist <= 0.4 and (best is None or dist < best[0]):
                best = (dist, k)
        if best:
            used.add(best[1]); hits[n] = best[1]
    return hits


def near_wall(m, Hs, tol=0.25):
    x, y = m["face"]
    for w in Hs["walls"]:
        at, a, b = w["at"], w["a"], w["b"]
        dist = np.hypot(x - at, max(a - y, 0, y - b)) if w["axis"] == "y" else np.hypot(y - at, max(a - x, 0, x - b))
        if dist <= tol:
            return True
    return False


def furniture_report(Hs, marks, label):
    N = len(Hs["pieces"])
    top = marks[:N]
    lines = {}
    for mode, text in (("mid", "box middle within 0.4 m "), ("foot", "face on the footprint   ")):
        h = match(top, Hs["pieces"], mode)
        luck = np.mean([len(match(top, Hs["pieces"], mode, s)) for s in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))])
        lines[mode] = dict(found=len(h), of=N, marks=len(top), wrong=len(top) - len(h), luck=round(float(luck), 1),
                           names=[Hs["pieces"][k]["name"] for k in h.values()])
        print(f"  {label:13s} {text}: {len(h):2d} of {N} found, {len(top) - len(h):2d} of {len(top)} marks wrong; "
              f"same marks, pieces moved 1.5 m: {luck:.1f} found | {', '.join(lines[mode]['names'])}")
    print(f"                {sum(near_wall(m, Hs) for m in top)} of {len(top)} marks lie within 0.25 m of a true wall line")
    for th in (10.0, 15.0):
        sel = [m for m in marks if m["score"] >= th]
        h = match(sel, Hs["pieces"], "mid")
        print(f"                marks standing {th:.0f} dB out: {len(sel)}, of them on a piece {len(h)}")
        lines[f"over{int(th)}"] = dict(marks=len(sel), found=len(h))
    return lines


def load_cache(opt, villa, sides):
    Z = {}
    for side in sides:
        for ver in VERSIONS + (NOISE,):
            p = cache_path(opt, villa, side, ver)
            if os.path.exists(p):
                Z[(side, ver)] = np.load(p)
    return Z


def score(Hs, args):
    files, opt = find_files(args, Hs)
    sides = sorted({s for s, _ in files}, key=("east", "west", "front", "back").index)
    Z = load_cache(opt, Hs["villa"], sides)
    have = sorted({v for _, v in Z if v != NOISE}, key=VERSIONS.index)
    res = dict(villa=Hs["villa"], sides=sides, versions=have, files={f"{s}:{v}": p for (s, v), p in files.items()}, doors={}, furniture={})
    N = len(Hs["pieces"])
    print(f"villa {Hs['villa']}, sides {sides}, versions {have}. Simulated data, 1 microwatt noise added. Ground floor pieces: {N}")

    print("\nDOORS (true walls given). share = share of solid places on the same wall that score lower; 0.5 is a coin toss")
    tables = {}
    noisy = [NOISE] if any((s, NOISE) in Z for s in sides) else []
    for ver in [v for v in ("v1_base", "v3_doors_open") if v in have] + noisy:
        state_as = "v1_base" if ver == NOISE else ver
        rows = [r for s in sides if (s, ver) in Z for r in door_test(Hs, s, Z[(s, ver)], state_as)]
        tables[ver] = rows
        for r in rows:
            r2 = {g: next((x["share"] for x in door_test(Hs, r["side"], Z[(r["side"], ver)], state_as, g)
                           if x["wall"] == r["wall"] and x["door"] == r["door"]), None) for g in (0, 1)}
            r["share_low"], r["share_high"] = r2[0], r2[1]
            moved = ", ".join(f"{m:.2f}" for m in r["moved"]) or "none fits"
            fmt = lambda x: "-" if x is None else f"{x:.2f}"
            print(f"  {ver:13s} {r['side']:5s} {r['wall']:12s} {r['state']:4s} {r['width']:.2f} m at {r['depth']:5.2f} m: {r['contrast']:+5.1f} dB, share {fmt(r['share'])} "
                  f"(rows 0.5/0.8: {fmt(r2[0])}, 1.2/1.5: {fmt(r2[1])}; {r['solid']} solid places), moved 1.5 m: {moved}"
                  + ("  [behind an outer window or door]" if r["behind_opening"] else ""))
    pool = {}
    for ver, rows in tables.items():
        for side in list(sides) + ["all looks"]:
            sel = [r for r in rows if side in ("all looks", r["side"]) and r["share"] is not None]
            for st in ("open", "shut"):
                v = [r["share"] for r in sel if r["state"] == st]
                if v:
                    pool[f"{ver}|{side}|{st}"] = (float(np.mean(v)), len(v))
        near = {}
        for r in rows:
            key = (r["wall"], r["door"])
            if r["share"] is not None and (key not in near or r["depth"] < near[key]["depth"]):
                near[key] = r
        for st in ("open", "shut"):
            v = [r["share"] for r in near.values() if r["state"] == st]
            if v:
                pool[f"{ver}|nearest side|{st}"] = (float(np.mean(v)), len(v))
    print("  pooled (mean share; doorway looks):")
    for k, (v, n) in pool.items():
        print(f"    {k.replace('|', ' '):34s} {v:.2f} ({n})")
    moved_all = [m for v in ("v1_base", "v3_doors_open") for r in tables.get(v, []) for m in r["moved"]]
    if moved_all:
        print(f"    control, doorway places moved 1.5 m: {np.mean(moved_all):.2f} ({len(moved_all)})")
    if "v1_base" in tables and "v3_doors_open" in tables:
        pairs = []
        for r in tables["v3_doors_open"]:
            s = next((x for x in tables["v1_base"] if (x["side"], x["wall"], x["door"]) == (r["side"], r["wall"], r["door"]) and x["state"] == "shut"), None)
            if s:
                pairs.append((r["side"], r["wall"], r["contrast"], s["contrast"]))
        for side, wall, o, s in pairs:
            print(f"  open against shut, {side} {wall}: open {o:+.1f} dB, shut {s:+.1f} dB -> {'open higher' if o > s else 'WRONG ORDER'}")
        if pairs:
            a = auc([p[2] for p in pairs], [p[3] for p in pairs])
            right = int(sum(o > s for *_, o, s in pairs))
            print(f"  open against shut: same doorway in the right order {right} of {len(pairs)}; any open against any shut {a:.2f}")
            res["open_vs_shut"] = dict(same_door=[right, len(pairs)], any=a)
    res["doors"] = tables
    res["doors_pooled"] = pool

    print("\nFURNITURE (one version at a time; no truth used except the outer openings)")
    for ver in have + noisy:
        per = {s: marks_from(Z[(s, ver)], None if ver == NOISE else Z.get((s, NOISE)), s, Hs) for s in sides if (s, ver) in Z}
        marks = merge_marks(per, Hs)
        res["furniture"][ver] = furniture_report(Hs, marks, ver)
        res["furniture"][ver]["top"] = [dict(score=round(m["score"], 1), side=m["side"], x=round(m["mid"][0], 2), y=round(m["mid"][1], 2), level=round(m["level"], 1)) for m in marks[:N]]
        live = LIVING.get((Hs["villa"], ver))
        if live:
            lv = [dict(name=n, box=list(b) + [0, 1]) for n, b in live]
            h = match(marks[:N], lv, "foot")
            print(f"                marks on a person, cat or shoe: {[lv[k]['name'] for k in h.values()]}")

    # ---------------- two versions: is the echo in the data at all (not possible in the field)
    print("\nWITH TWO VERSIONS (not possible in the field): echo of each piece = 'as it is' minus 'no furniture'")
    res["pieces"] = {}
    for side in sides:
        if (side, "v1_base") not in Z or (side, "v2_no_furn") not in Z:
            continue
        a, b, zn = Z[(side, "v1_base")], Z[(side, "v2_no_furn")], Z.get((side, NOISE))
        u, d = a["u"], a["d"]; ref = float(a["ref"])
        diff = (np.abs(a["img"] - b["img"]) ** 2).mean((0, 1))
        clut = (np.abs(a["img_bg"]) ** 2).mean((0, 1))
        noise = (np.abs(zn["img"]) ** 2).mean((0, 1)) if zn is not None else None
        L, deep, axis, place, house = side_geom(Hs, side)
        for p in Hs["pieces"]:
            x0, x1, y0, y1 = p["box"][:4]
            d0, d1 = sorted((place(x0 if axis == "y" else y0), place(x1 if axis == "y" else y1)))
            u0, u1 = (y0, y1) if axis == "y" else (x0, x1)
            iu = (u >= u0 - 0.1) & (u <= u1 + 0.1); jd = (d >= d0 - 0.15) & (d <= min(d0 + 0.3, d1 + 0.15))
            if not iu.any() or not jd.any():
                continue
            e = np.max(diff[np.ix_(iu, jd)])
            c = np.median(clut[np.ix_((u >= u0 - 1.5) & (u <= u1 + 1.5), jd)])
            r = dict(side=side, depth=round(float(d0), 2), echo_db=round(float(db10(e / ref)), 1),
                     over_noise=None if noise is None else round(float(db10(e / np.median(noise[:, jd]))), 1), over_clutter=round(float(db10(e / c)), 1))
            old = res["pieces"].get(p["name"])
            if old is None or r["depth"] < old["depth"]:
                res["pieces"][p["name"]] = r
    for n, r in sorted(res["pieces"].items(), key=lambda q: -q[1]["echo_db"]):
        print(f"  {n:20s} {r['side']:5s} face {r['depth']:5.2f} m: {r['echo_db']:6.1f} dB against the outer wall, {r['over_noise']} dB over noise, {r['over_clutter']:+.1f} dB over the clutter of one scan")

    print("\nSHADOW: the wall behind a piece, 'no furniture' minus 'as it is', dB along the piece's width")
    res["shadow"] = {}
    for side in sides:
        if (side, "v1_base") not in Z or (side, "v2_no_furn") not in Z:
            continue
        a, b = Z[(side, "v1_base")], Z[(side, "v2_no_furn")]
        L, deep, axis, place, house = side_geom(Hs, side)
        for w in walls_of(Hs, side):
            if f"uw_{w['name']}" not in a.files:
                continue
            uw = a[f"uw_{w['name']}"]
            sa, sb = wall_strength(a[f"w_{w['name']}"]), wall_strength(b[f"w_{w['name']}"])
            for p in Hs["pieces"]:
                x0, x1, y0, y1 = p["box"][:4]
                d_far = max(place(x0 if axis == "y" else y0), place(x1 if axis == "y" else y1))
                u0, u1 = (y0, y1) if axis == "y" else (x0, x1)
                sel = (uw > u0 + 0.05) & (uw < u1 - 0.05)
                sel &= ~np.any([(uw > e0 - 0.2) & (uw < e1 + 0.2) for e0, e1, _ in w["doors"]] + [np.zeros(len(uw), bool)], 0)
                if d_far < w["depth"] - 0.02 and sel.sum() >= 3:
                    sh = float(np.median(db10(sb[sel]) - db10(sa[sel])))
                    res["shadow"][f"{side}:{p['name']}->{w['name']}"] = round(sh, 1)
                    print(f"  {side:5s} {p['name']:16s} in front of {w['name']:12s}: {sh:+5.1f} dB")

    print("\nDOOR LEAF and LIVING THINGS (two versions, not possible in the field): echo of the difference, dB against the outer wall / over noise")
    for side in sides:
        L, deep, axis, place, house = side_geom(Hs, side)
        if (side, "v1_base") not in Z:
            continue
        a = Z[(side, "v1_base")]; ref = float(a["ref"]); zn = Z.get((side, NOISE))
        if (side, "v3_doors_open") in Z:
            b = Z[(side, "v3_doors_open")]
            for w in walls_of(Hs, side):
                if not w["doors"] or f"w_{w['name']}" not in a.files:
                    continue
                uw = a[f"uw_{w['name']}"]; diff = wall_strength(a[f"w_{w['name']}"] - b[f"w_{w['name']}"])
                for d0, d1, _ in w["doors"]:
                    sel = (uw > d0 + 0.1) & (uw < d1 - 0.1)
                    e = np.median(diff[sel])
                    n = np.median(wall_strength(zn[f"w_{w['name']}"])[sel]) if zn is not None else np.nan
                    print(f"  {side:5s} shut leaf in {w['name']:12s} at {d0:.2f} m: {db10(e / ref):6.1f} / {db10(e / n):+5.1f}")
        for ver in ("v4_people", "v5_cat_shoe"):
            if (side, ver) not in Z:
                continue
            b = Z[(side, ver)]
            u, d = a["u"], a["d"]; diff = (np.abs(b["img"] - a["img"]) ** 2).mean((0, 1))
            noise = (np.abs(zn["img"]) ** 2).mean((0, 1)) if zn is not None else np.full_like(diff, np.nan)
            i, j = np.unravel_index(np.argmax(diff), diff.shape)
            x, y = house(u[i], d[j])
            print(f"  {side:5s} {ver}: strongest change {db10(diff[i, j] / ref):6.1f} / {db10(diff[i, j] / np.median(noise[:, j])):+5.1f} at x {x:.2f} y {y:.2f}")
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, f"score_{Hs['villa']}_{opt['tag']}.json")
    json.dump(res, open(out, "w"), indent=1)
    print("\nwritten", out, f"({time.time() - T0:.0f} s)")


# ---------------------------------------------------------------- made-up data with a known answer
def selftest_house():
    walls = [dict(name="t_y1", axis="y", at=13.4, a=0.0, b=8.0, doors=[(3.0, 4.2, "shut")]),
             dict(name="t_y2", axis="y", at=11.5, a=8.0, b=11.4, doors=[(9.6, 10.4, "shut")])]
    pieces = [dict(name="fridge", cls="metal", box=[14.05, 14.45, 1.2, 2.0, 0.0, 1.8]),       # face 0.55 m deep from the east
              dict(name="washer", cls="metal", box=[13.85, 14.25, 6.3, 6.9, 0.0, 0.9])]       # face 0.75 m deep
    return dict(villa="SELFTEST", W=15.0, D=11.4, walls=walls, pieces=pieces, openings={"east": []})


def make_up(Hs, ver, seed, a=1.0, side="east"):
    """Physical optics: outer wall, inner walls with doorways (and leaves), piece faces, floor mirror. Pairs as in the real scan."""
    from scipy.special import fresnel
    f = np.linspace(1.6e9, 4.8e9, 401)
    T, R = [], []
    end = Hs["D"] + 1.5
    for rows in ((0.5, 0.8), (1.2, 1.5)):
        for zt in rows:
            for zr in rows:
                for x in np.arange(-0.5, end - 1.0, 0.4):
                    for x2 in np.arange(-0.475, end - 1.0, 0.05):
                        if abs(x2 - x) <= 0.45:
                            T.append((x, -a, zt)); R.append((x2, -a, zr))
    T, R = np.array(T), np.array(R)
    mid = 0.5 * (T[:, 0] + R[:, 0]); zm = 0.5 * (T[:, 2] + R[:, 2]); dx = R[:, 0] - T[:, 0]; dz = R[:, 2] - T[:, 2]
    k = 2 * np.pi * f / C0
    L_side, deep, axis, place, house = side_geom(Hs, side)

    def F1(x1, x2, xs, r):                       # share of a mirror echo from the strip x1..x2, (pairs, tones)
        s = 2.0 / np.sqrt(np.outer(r, C0 / f))
        S1, C1 = fresnel((np.clip(x1, -60, 60) - xs)[:, None] * s); S2, C2 = fresnel((np.clip(x2, -60, 60) - xs)[:, None] * s)
        return ((C2 - C1) - 1j * (S2 - S1)) / (1 - 1j)

    def face(gam, d, u1, u2, z0, z1, through=True):
        r = a + d
        legs = np.sqrt((dx / 2) ** 2 + (dz / 2) ** 2 + r * r)
        c = r / legs
        extra = 2 * T_OUT * (np.sqrt(EPS_OUT - 1 + c * c) - c) if through else 0.0 * legs
        thru = 0.04 if through else 1.0          # amplitude, two ways through the outer wall (-28 dB)
        L = 2 * legs + extra
        H = (gam * thru * F1(u1, u2, mid, legs) * F1(z0, z1, zm, legs) / L[:, None]) * np.exp(-1j * np.outer(L, k))
        if z0 < 0.02:                            # floor-face corner
            rc = np.sqrt(legs ** 2 + zm ** 2); Lc = 2 * rc + extra
            H += (2 * -0.5 * gam * thru * F1(u1, u2, mid, rc) * F1(z0, z1, 0 * zm, rc) / Lc[:, None]) * np.exp(-1j * np.outer(Lc, k))
        return H

    H = face(-0.35, 0.0, -20, 20, -0.01, 3.5, through=False)
    for w in walls_of(Hs, side):
        H = H + face(-0.35, w["depth"], w["a"], w["b"], 0.0, 3.5)
        for d0, d1, state in w["doors"]:
            H = H - face(-0.35, w["depth"], d0, d1, 0.0, 2.1)
            if state == "shut" and ver != "v3_doors_open":
                H = H + face(-0.12, w["depth"], d0, d1, 0.0, 2.09)
    if ver != "v2_no_furn":
        for p in Hs["pieces"]:
            x0, x1, y0, y1, z0, z1 = p["box"]
            H = H + face(-1.0, min(place(x0), place(x1)), y0, y1, z0, z1)
    H = (H * 7.5e-3).astype(np.complex64)        # scale so the outer wall is about as strong as in the real files
    return dict(H_hollow=H, tx=T.astype(np.float32), rx=R.astype(np.float32), freqs=f, side=side, dist=a)


def selftest(args):
    Hs = selftest_house()
    base = args[args.index("--tmp") + 1] if "--tmp" in args else os.path.join(OUT_DIR, "selftest")
    cache = os.path.join(base, "cache"); os.makedirs(cache, exist_ok=True)
    for ver in ("v1_base", "v2_no_furn", "v3_doors_open"):
        p = os.path.join(base, f"raw_hollow_SELFTEST_east_low_{ver}.npz")
        if not os.path.exists(p):
            if time.time() - T0 > 25:
                print("run again"); return
            np.savez(p, **make_up(Hs, ver, 1))
            print("made", ver, f"({time.time() - T0:.0f} s)", flush=True)
    opts = ["--dir", base, "--cache", cache, "--sides", "east"]
    if time.time() - T0 > 20 or not images(Hs, opts):
        print("run again"); return
    if time.time() - T0 > 40:
        print("run again for the score"); return
    score(Hs, opts)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("images", "score", "selftest"):
        sys.exit(__doc__)
    if sys.argv[1] == "selftest":
        selftest(sys.argv[2:])
    else:
        villa = sys.argv[2]; forbid(villa)
        Hs = house_from_villa(villa)
        (images if sys.argv[1] == "images" else score)(Hs, sys.argv[3:])
