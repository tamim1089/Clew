"""E5 started from discovered walls (review points 73 to 76).

The first E5 started next to the true wall positions and was handed the wall list and the doors.
Here the start comes from the E10 mirror image seen by two trucks (south and north sides only):
  - straight runs of wall cubes in the E10 map (walls_runs) become wall segments: position, extent,
    and gaps up to 1.2 m inside a segment become door openings;
  - the four outer walls and their door are taken as known (trucks see them by camera and lidar);
  - interior walls are assumed brick, 12 cm thick (assumed values, they happen to match the model);
  - first-floor interior walls are left out of the model (the fit is for the ground floor only;
    the z = 4.5 m runs are listed in layout.json but not used);
  - the floor slab is modelled without the stair hole, because the hole is interior layout.
The true interior layout is used only for scoring and for the reference loss.

Fit: E5's short run unchanged (each wall moved by -15..15 cm in 5 cm steps, 2 sweeps, coordinate
descent), on the south+north data only: transmitters every 4th, receivers every 2nd, pairs with
transmitter and receiver on the same truck. People are in the data and absent from the model.

Usage (desktop, ~/clew): CLEW_DET=1 python sim/e5_from_e10.py [layout|fit|refs]
  layout: discovery and geometry scores only (CPU, seconds); fit: the Sionna fit (GPU);
  refs: loss diagnostics on the true layout (which walls carry the loss, 1 cm scan of one wall).
"""
import os, sys, json, time, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import building as B
import e4_image as E4

DET = os.environ.get("CLEW_DET") == "1"
OUT = os.path.expanduser("~/clew/e5_from_e10")
MAPS = os.environ.get("CLEW_MAPS", os.path.expanduser("~/clew/e4D"))
SIM = dict(batch=1, depth=5, rays=2 * 10 ** 4, deterministic=True) if DET else dict(batch=8, depth=5, rays=10 ** 5)
Z = 1.5
SIDES = [0, 2]                     # 0 = south, 2 = north (e3_scene.truck_rows)
STEPS = [-0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15]    # E5 short run
SWEEPS = 2
INSET = 0.4                        # same inset as e10_specular.walls_layered
DOOR_MAX = 1.2                     # gap inside a segment up to this length = door opening (m)
SNAP = 0.7                         # wall end this close to an outer wall line is extended to it (m)
OUTER = [w for w in B.WALLS if w["name"] in ("south", "north", "west", "east")]
FULL_SLABS = [dict(name="slab1", z=3.0, t=B.SLAB_T, mat="concrete", rects=[(0, 12, 0, 8)]),
              dict(name="roof", z=6.0, t=B.SLAB_T, mat="concrete", rects=[(0, 12, 0, 8)])]
XC2 = 0.5 * (E4.XE2[:-1] + E4.XE2[1:]); YC2 = 0.5 * (E4.YE2[:-1] + E4.YE2[1:])
INSIDE = ((XC2 > INSET) & (XC2 < 12 - INSET))[:, None] & ((YC2 > INSET) & (YC2 < 8 - INSET))[None, :]


def _runs_1d(v, nmin=3):
    """Start and end index (inclusive) of runs of True of at least nmin cells."""
    out, i, n = [], 0, len(v)
    while i < n:
        if v[i]:
            j = i
            while j + 1 < n and v[j + 1]:
                j += 1
            if j - i + 1 >= nmin:
                out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def discover(m, floor_z, prefix):
    """Wall segments from an E10 cube map. Returns interior walls in building.WALLS format."""
    import e10_specular as T
    pred = T.walls_runs(m)[0] & INSIDE
    # each cube goes to the direction of its longer run, so a thick band along x does not also
    # read as many short walls along y
    hl, vl = np.zeros(pred.shape, int), np.zeros(pred.shape, int)
    for j in range(pred.shape[1]):
        for i0, i1 in _runs_1d(pred[:, j], 1):
            hl[i0:i1 + 1, j] = i1 - i0 + 1
    for i in range(pred.shape[0]):
        for j0, j1 in _runs_1d(pred[i, :], 1):
            vl[i, j0:j1 + 1] = j1 - j0 + 1
    horiz = pred & (hl >= vl)
    walls = []
    for axis in ("x", "y"):                  # 'x': wall along x at fixed y (rows of the map)
        q = horiz if axis == "x" else (pred & ~horiz).T  # q[along, perp]
        along_c, perp_c = (XC2, YC2) if axis == "x" else (YC2, XC2)
        mm = m if axis == "x" else m.T
        runs = []                            # (perp index, i0, i1, strength)
        for j in range(q.shape[1]):
            for i0, i1 in _runs_1d(q[:, j]):
                runs.append([j, i0, i1, float(mm[i0:i1 + 1, j].sum())])
        # greedy lines: the row with the most run length takes the runs within one row of it
        while runs:
            tot = {}
            for r in runs:
                tot[r[0]] = tot.get(r[0], 0) + r[2] - r[1] + 1
            j0 = max(tot, key=lambda k: (tot[k], -k))
            take = [r for r in runs if abs(r[0] - j0) <= 1]
            runs = [r for r in runs if abs(r[0] - j0) > 1]
            w_ = np.array([r[3] for r in take]); pos = float(np.sum(w_ * perp_c[[r[0] for r in take]]) / w_.sum())
            iv = sorted((along_c[r[1]] - E4.CUBE / 2, along_c[r[2]] + E4.CUBE / 2) for r in take)
            merged = [list(iv[0])]
            for a, b in iv[1:]:
                if a <= merged[-1][1] + 1e-9:
                    merged[-1][1] = max(merged[-1][1], b)
                else:
                    merged.append([a, b])
            segs = [[merged[0]]]                 # gaps <= DOOR_MAX stay inside one segment as doors
            for p in merged[1:]:
                if p[0] - segs[-1][-1][1] <= DOOR_MAX:
                    segs[-1].append(p)
                else:
                    segs.append([p])
            lim = 12.0 if axis == "x" else 8.0
            for s in segs:
                a, b = s[0][0], s[-1][1]
                a = 0.0 if a < SNAP else a       # walls meet the outer wall (building rule)
                b = lim if b > lim - SNAP else b
                doors = [(round(s[k][1], 2), round(s[k + 1][0], 2)) for k in range(len(s) - 1)]
                walls.append(dict(name=f"{prefix}_{axis}{len(walls)}", axis=axis, at=round(pos, 3),
                                  a=round(a, 2), b=round(b, 2), z=floor_z, t=B.INT_T, mat="brick",
                                  doors=doors, cells=int(sum(r[2] - r[1] + 1 for r in take))))
    return walls


class Layout:
    """Temporarily swap building.WALLS / SLABS so building and e3_scene use a candidate layout."""
    def __init__(self, walls, slabs=None):
        self.w, self.s = walls, slabs
    def __enter__(self):
        self.ow, self.os_ = B.WALLS, B.SLABS
        B.WALLS = [{k: v for k, v in w.items() if k != "cells"} for w in self.w]
        if self.s is not None:
            B.SLABS = self.s
    def __exit__(self, *a):
        B.WALLS, B.SLABS = self.ow, self.os_


def raster(walls, z=Z):
    with Layout(walls):
        return B.wall_mask_dilated(z, E4.XE2, E4.YE2, cells=0)


def geo(pred, true):
    """e4_image.score on the whole floor and on interior cubes only (outer walls are given)."""
    return dict(floor=E4.score(pred, true), interior=E4.score(pred & INSIDE, true & INSIDE))


def nearest_true(w):
    """Scoring only: offset (cm) to the closest true ground-floor interior wall of the same axis
    whose extent overlaps; None if none within 1 m."""
    best = None
    for t in B.WALLS:
        if t["axis"] != w["axis"] or t["name"] in ("south", "north", "west", "east") or t["z"] != w["z"]:
            continue
        if min(t["b"], w["b"]) - max(t["a"], w["a"]) <= 0:
            continue
        d = abs(t["at"] - w["at"])
        if d <= 1.0 and (best is None or d < best[1]):
            best = (t["name"], d)
    return None if best is None else dict(true_wall=best[0], offset_cm=round(best[1] * 100, 1))


def start_layout():
    m0 = np.load(os.path.join(MAPS, "spec2_z1.5_S+N_intra.npy"))
    m1 = np.load(os.path.join(MAPS, "spec2_z4.5_S+N_intra.npy"))
    g = discover(m0, (0, 3), "g"); f = discover(m1, (3, 6), "f")
    import e10_specular as T
    e10_pred = T.walls_runs(m0)[0]
    return g, f, e10_pred


def layout_report():
    true = E4.truth(Z)
    g, f, e10_pred = start_layout()
    walls0 = copy.deepcopy(OUTER) + g                 # first-floor interior walls not modelled
    rep = dict(e10_map=geo(e10_pred, true), start_layout=geo(raster(walls0), true),
               true_layout_raster=geo(raster(B.WALLS), true),
               outer_only=geo(raster(copy.deepcopy(OUTER)), true),
               ground_walls=[dict(w, nearest=nearest_true(w)) for w in g],
               first_floor_runs_not_used=f)
    return rep, walls0, g


def main(mode):
    do_fit = mode in ("fit", "refs")
    os.makedirs(OUT, exist_ok=True)
    rep, walls0, g = layout_report()
    print(json.dumps({k: rep[k] for k in ("e10_map", "start_layout", "true_layout_raster", "outer_only")}, indent=1))
    for w in g:
        print(w["name"], w["axis"], w["at"], (w["a"], w["b"]), w["doors"], w["cells"], nearest_true(w))
    if not do_fit:
        json.dump(rep, open(os.path.join(OUT, "layout.json"), "w"), indent=1)
        return
    import e3_scene as E3
    true = E4.truth(Z)
    meas_b, meas_e = (E4.load(Z, "bldgD"), E4.load(Z, "emptyD")) if DET else (E4.load(Z, "bldg"), E4.load(Z, "empty"))
    tsel = np.arange(0, meas_b["H"].shape[1], 4); rsel = np.arange(0, meas_b["H"].shape[0], 2)
    tsel = tsel[np.isin(meas_b["txs"][tsel], SIDES)]; rsel = rsel[np.isin(meas_b["rxs"][rsel], SIDES)]
    tx, rx = meas_b["tx"][tsel], meas_b["rx"][rsel]
    txs, rxs = meas_b["txs"][tsel], meas_b["rxs"][rsel]
    freqs = meas_b["freqs"]
    pairs = E4.pair_list(txs, rxs, SIDES, "intra")
    Hm = (meas_b["H"] - meas_e["H"])[np.ix_(rsel, tsel)]
    gm = np.abs(E4.profiles(Hm, freqs, pairs))
    He_sub = meas_e["H"][np.ix_(rsel, tsel)]
    print(f"S+N subset: {len(tsel)} transmitters, {len(rsel)} receivers, {len(pairs)} pairs", flush=True)
    FIT = [w["name"] for w in g]
    fixed = [w for w in walls0 if w["name"] not in FIT]
    base_g = {w["name"]: w for w in g}
    cache = {}

    def walls_at(pos):
        out = copy.deepcopy(fixed)
        for n in FIT:
            w = copy.deepcopy(base_g[n]); w["at"] = pos[n]; out.append(w)
        return out

    def loss_layout(walls, slabs, tag):
        with Layout(walls, slabs):
            xml = E3.build(walls=B.WALLS, tag=tag)
        H, _ = E3.sim_batched(xml, Z, tx, rx, **SIM)          # no people in the model
        gg = np.abs(E4.profiles(H - He_sub, freqs, pairs))
        return float(np.sum((gg - gm) ** 2) / np.sum(gm ** 2))

    def loss(p):
        key = tuple(round(p[k], 3) for k in FIT)
        if key not in cache:
            cache[key] = loss_layout(walls_at(p), FULL_SLABS, "fit10")
        return cache[key]

    t0 = time.time()
    if mode == "refs":
        # diagnostics with the true layout (reference only, never used to build or move the start):
        # which true walls carry the loss gap, and is the loss smooth in one wall's position?
        tw = [w for w in B.WALLS if w["z"] != (3, 6)]
        abl = {f"true_without_{n}": loss_layout([w for w in tw if w["name"] not in n.split("+")], FULL_SLABS, "abl10")
               for n in ("g_x5.0+g_x4.0+g_x6.5", "g_y3.5", "g_y5.0")}
        print("ablations", abl, flush=True)
        scan = []
        for y in np.round(np.arange(4.85, 5.151, 0.01), 3):
            ws = copy.deepcopy(tw)
            for w in ws:
                if w["name"] == "g_y5.0":
                    w["at"] = float(y)
            scan.append(dict(at=float(y), loss=loss_layout(ws, FULL_SLABS, "scan10")))
            print("scan g_y5.0", y, f"{scan[-1]['loss']:.7f}", flush=True)
        json.dump(dict(ablations=abl, scan_true_layout_g_y5=scan, seconds=round(time.time() - t0, 1),
                       note="true ground-floor walls, slab without stair hole, S+N same-truck pairs, people absent from model"),
                  open(os.path.join(OUT, "refs.json"), "w"), indent=1)
        return
    ref = dict(true_walls_true_slab=loss_layout(B.WALLS, None, "ref10a"),
               true_walls_full_slab=loss_layout(B.WALLS, FULL_SLABS, "ref10b"),
               outer_only_full_slab=loss_layout(copy.deepcopy(OUTER), FULL_SLABS, "ref10c"),
               true_ground_walls_full_slab=loss_layout([w for w in B.WALLS if w["z"] != (3, 6)], FULL_SLABS, "ref10d"))
    print("reference losses", ref, f"{time.time()-t0:.0f} s", flush=True)
    pos = {w["name"]: w["at"] for w in g}
    hist = [dict(pos=dict(pos), loss=loss(pos), geo=geo(raster(walls_at(pos)), true))]
    print("start loss", hist[0]["loss"], f"{time.time()-t0:.0f} s", flush=True)
    for sweep in range(SWEEPS):
        for name in FIT:
            b0 = pos[name]; best = (hist[-1]["loss"], b0)
            for s in STEPS:
                if s == 0:
                    continue
                p = dict(pos); p[name] = round(b0 + s, 3)
                L = loss(p)
                if L < best[0]:
                    best = (L, p[name])
            pos[name] = best[1]
            hist.append(dict(pos=dict(pos), loss=best[0], moved=name, geo=geo(raster(walls_at(pos)), true)))
            print(sweep, name, pos[name], f"loss {best[0]:.5f}", "interior err/miss/ghost",
                  [hist[-1]["geo"]["interior"][k] for k in ("wall_error_cm", "missed_frac", "ghost_frac")],
                  f"{time.time()-t0:.0f} s", flush=True)
    final = walls_at(pos)
    out = dict(rep, data=dict(sides="south+north", transmitters=int(len(tsel)), receivers=int(len(rsel)),
                              pairs=int(len(pairs)), mode="intra", det=DET, sim=SIM),
               fitted_walls=FIT, start_pos=hist[0]["pos"], end_pos=pos,
               end_nearest={w["name"]: nearest_true(w) for w in final if w["name"] in FIT},
               loss_before=hist[0]["loss"], loss_after=hist[-1]["loss"], loss_reference=ref,
               geo_before=hist[0]["geo"], geo_after=hist[-1]["geo"], moves_tested=len(cache),
               seconds=round(time.time() - t0, 1), steps=STEPS, sweeps=SWEEPS, history=hist,
               tested=[dict(pos=dict(zip(FIT, k)), loss=v) for k, v in cache.items()],
               known="four outer walls with their door; interior walls brick 12 cm (assumed); slab without stair hole",
               not_modelled="people (in data, not in model)")
    json.dump(out, open(os.path.join(OUT, "e5.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("loss_before", "loss_after", "loss_reference", "geo_before", "geo_after",
                                          "moves_tested", "seconds")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "layout")
