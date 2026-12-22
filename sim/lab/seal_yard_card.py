"""Seal: G502 east walk at 1.0 m with the full yard and the things no scene had, each echo labelled by what its path touched (ten_tests.md, run 2).
One trace per version. The tracer keeps the object id of every bounce, so the labelled parts are summed from the same paths (hook on hollow.sums).
Same settings and fixes as sim/lab/neon_p5p6_lowrows.py (2026-12-22); rows 0.5, 0.8, 1.2, 1.5 and 2.0 m; garden walls, neighbours, gates and the car across the street stay.
  python sim/lab/seal_yard_card.py full      officer's body moves with the antenna
  python sim/lab/seal_yard_card.py curtain   same, plus a 2.0 x 2.2 m absorbing sheet 0.15 m behind the antenna
  python sim/lab/seal_yard_card.py tiny      laptop check: one metal plate, two senders, one row
Output: $OUT (default /content/neon_out/yard)/yard_G502_east_<mode>.npz and .txt. Levels are against the outer wall's echo. Simulated.
Small things come out 17 to 25 dB too loud here, so "not seen" counts and "seen" stays open. Labelled parts hold echoes that bounce or bend on the object, not the shadow it casts."""
import os, sys, time, json, gc, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
MODE = sys.argv[1] if len(sys.argv) > 1 else "full"; assert MODE in ("full", "curtain", "tiny")
VILLA, SIDE, DIST = "G502", "east", 1.0
RAYS = int(os.environ.get("RAYS", "200000" if MODE == "tiny" else "2000000"))
OUT = os.environ.get("OUT", "/tmp/seal_yard" if MODE == "tiny" else "/content/neon_out/yard"); os.makedirs(OUT, exist_ok=True)
ROWS = (1.2,) if MODE == "tiny" else (0.5, 0.8, 1.2, 1.5, 2.0)
os.environ.update(VILLA=VILLA, HARD="1", SIDE=SIDE, DIST_M=str(DIST), FB_DB="40", ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
                  JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1", RAY_PASS="0.8", RAYS=str(RAYS),
                  SPEC_TABLE="16777216" if MODE == "tiny" else "134217728", MAX_PATHS="2097152" if MODE == "tiny" else "8388608", TX_PER_TRACE="1", BODIES="ellipsoid")
os.environ.pop("NOPEOPLE", None)
if MODE == "tiny": os.environ.update(HOLLOW_CARD="0", HOLLOW_OTHERS="0")
if os.environ.get("SHORT_TEST") == "1": os.environ.update(HOLLOW_CARD="0", SPEC_TABLE="16777216", MAX_PATHS="2097152")
import villa as V
import walk_hollow as K
import around_hollow as A
import hollow
from e3_scene import write_ply, box_quads
import drjit as dr, mitsuba as mi
from sionna.rt import register_antenna_pattern
from sionna.rt.antenna_pattern import PolarizedAntennaPattern

V.DIST = DIST; K.FB_DB = 40.0; K.YAW_DEG = A.YAW[SIDE]; K.BODIES = "ellipsoid"
def v_pat(theta, phi):                                          # the scans' antenna: 65 degree beam, 40 dB front to back
    phi = phi + dr.pi; phi -= dr.floor(phi / (2 * dr.pi)) * 2 * dr.pi; phi -= dr.pi; b = 65 / 180 * dr.pi
    cut = dr.minimum(12 * ((theta - dr.pi / 2) / b) ** 2, 40.0) + dr.minimum(12 * (phi / b) ** 2, 40.0)
    return mi.Complex2f(dr.sqrt(dr.power(10.0, (8.0 - dr.minimum(cut, 40.0)) / 10)), 0)
register_antenna_pattern("clew_fb40", lambda *, polarization, polarization_model="tr38901_2": PolarizedAntennaPattern(v_pattern=v_pat, polarization=polarization, polarization_model=polarization_model))
K.element = lambda: "clew_fb40"

W, D = 15.0, V.OUT["depth"]; XA = W + DIST                      # east: house wall x = 15, antennas at x = 16, garden wall at x = 17.08
GX = W + V.OUT["gap"]["east"]; FY = -V.OUT["gap"]["front"]; BY = D + V.OUT["gap"]["back"]
V.CUSTOM.update(palm=(20.0, 0.5, 0.25), pvc=(3.0, 0.005, 0.004), rf_absorber=(1.15, 0.06, 0.4))      # guesses; the sheet reflects about -16 to -25 dB and passes about -35 dB (hand, slab formula)

# ---- the things. name: (group, material, quads). Sizes and places are GUESSES unless a note says otherwise.
box = box_quads
def sheet_z(x0, x1, y0, y1, z): return [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]]
def prism(x, y, r, h, n=8):
    p = [(x + r * np.cos(2 * np.pi * i / n), y + r * np.sin(2 * np.pi * i / n)) for i in range(n)]
    return [[(*p[i], 0.0), (*p[(i + 1) % n], 0.0), (*p[(i + 1) % n], h), (*p[i], h)] for i in range(n)]
THINGS = {
    "car_front":  ("car_front", "itu_metal", box(10.3, 14.8, -1.75, -0.10, 0.3, 1.5)),          # 4.5 x 1.65 x 1.2 m body, squeezed into the 1.8 m front yard
    "car_back":   ("car_back", "itu_metal", box(8.0, 12.5, 12.2, 14.0, 0.3, 1.5)),
    "shade_front": ("shade_front", "itu_metal", sheet_z(10.0, 17.0, -1.75, -0.05, 2.5)),        # metal sheet; a car shade product lists 2.3 m clearance (search summary, not opened)
    "shade_side": ("shade_side", "itu_metal", sheet_z(15.05, 17.0, 7.0, 11.0, 2.5)),
    "posts":      ("posts", "itu_metal", [q for x, y in ((10.1, -1.7), (16.9, -1.7), (16.9, 7.0), (16.9, 11.0)) for q in box(x - .05, x + .05, y - .05, y + .05, 0, 2.5)]),
    "palm_front": ("palms", "palm", prism(15.4, -1.35, 0.25, 3.5)),                            # date palm trunk 40 to 60 cm (search summary)
    "palm_back":  ("palms", "palm", prism(15.6, 12.2, 0.25, 3.5)),
    "drain_pipes": ("pipes_plastic", "pvc", box(15.0, 15.11, 0.30, 0.41, 0, 7.0) + box(15.0, 15.11, 11.0, 11.11, 0, 7.0)),
    "ac_line":    ("pipe_metal", "itu_metal", box(15.0, 15.05, 6.0, 6.05, 0, 3.0)),
    "ac_units":   ("ac_units", "itu_metal", box(15.25, 15.6, 2.0, 2.9, 0.1, 0.8) + box(15.25, 15.6, 8.0, 8.9, 0.1, 0.8)),
    "gas":        ("gas_cylinders", "itu_metal", prism(15.3, 10.3, 0.16, 1.2) + prism(15.3, 10.7, 0.16, 1.2)),
    "ledge":      ("balcony_ledge", "itu_concrete", box(15.0, 15.8, 3.0, 7.0, 3.35, 3.5)),
    "pilasters":  ("pilasters", "itu_concrete", [q for y in (1.0, 4.0, 7.0, 10.0) for q in box(GX - .25, GX - .10, y - .2, y + .2, 0, 1.95)]),
    "shed":       ("shed", "itu_metal", box(15.3, 16.9, 12.6, 14.6, 0, 2.3)),
    "shield":     ("team_shield", "itu_metal", [[(16.0, -0.95, 0.4), (16.55, -0.95, 0.4), (16.55, -0.95, 1.6), (16.0, -0.95, 1.6)]]),
}
MATES = [dict(name="y_mate_front", box=(16.1, 16.5, -1.45, -1.20, 0, 1.75), cls="human", move=(0, 0, 0)), dict(name="y_mate_back", box=(16.1, 16.5, 11.90, 12.15, 0, 1.75), cls="human", move=(0, 0, 0))]
def officer(y): return [f for c, ax in K.body_parts((XA + .35 - .125 + (.15 if MODE == "curtain" else 0), XA + .35 + .125 + (.15 if MODE == "curtain" else 0), y - .2, y + .2, 0, 1.75), "human") for f in K.ellipsoid_faces(c, ax)]
def curtain(y): return [[(XA + .15, y - 1.0, 0.0), (XA + .15, y + 1.0, 0.0), (XA + .15, y + 1.0, 2.2), (XA + .15, y - 1.0, 2.2)]]

V.PEOPLE[:] = []; V.SHOES[:] = []
if MODE == "tiny":                                              # one plate behind the antennas, facing the house: path by hand 1.0 + 1.9 + 1.9 + 1.0 = 5.8 m, depth 1.9 m
    THINGS = {"plate": ("plate", "itu_metal", [[(16.9, 2.4, 0.6), (16.9, 3.6, 0.6), (16.9, 3.6, 1.8), (16.9, 2.4, 1.8)]])}; MATES = []
else:
    V.PEOPLE[:] = MATES + [dict(name="y_officer", box=(16.2, 16.5, -.2, .2, 0, 1.75), cls="human", move=(0, 0, 0))]
    if MODE == "curtain": THINGS["curtain"] = ("curtain", "rf_absorber", curtain(0.0))
V.FURNITURE.extend(dict(name="y_" + n, cls="yard", mat=m, box=(0, 1, 0, 1, 0, 1)) for n, (g, m, q) in THINGS.items())
os.environ["VILLA"] = f"{VILLA}_yard_{MODE}"; xml, objs = K.build("A_bnd"); os.environ["VILLA"] = VILLA
mesh = lambda name: os.path.join(os.path.dirname(xml), "meshes", name + ".ply")
for n, (g, m, q) in THINGS.items(): write_ply(mesh("furn_y_" + n), q)
GROUP = {"furn_y_" + n: g for n, (g, m, q) in THINGS.items()}
if MODE != "tiny": GROUP.update(live_y_mate_front="team_bodies", live_y_mate_back="team_bodies", live_y_officer="officer_body")
for name in objs:                                              # the villa's own units, gates and street car keep their own labels
    if name.startswith("furn_gate"): GROUP[name] = "gates"
    elif name.startswith("furn_behind_car"): GROUP[name] = "street_car"
    elif name.startswith("furn_ac_unit"): GROUP[name] = "villa_ac_units"
NAMES = sorted(set(GROUP.values())) + ["house_only", "yard_walls_only", "plain_garden_wall", "corner_front", "corner_back", "neighbour"]

PARTS = []                                                      # filled by the hook, one entry per trace
_sums = hollow.sums
def sums(Wk, sc, objs_, xml_, n, a, tau, inter, objects, verts, start):
    u, out = _sums(Wk, sc, objs_, xml_, n, a, tau, inter, objects, verts, start)
    bounce = (inter > 0) & (inter != Wk.REFR); v = verts; ids = {name: int(sc.get(name).object_id) for name in objs_}
    home = (v[..., 0] > -.05) & (v[..., 0] < W + .05) & (v[..., 1] > -.05) & (v[..., 1] < D + .05)
    masks = {g: np.zeros(len(n), bool) for g in NAMES}
    for name, g in GROUP.items(): masks[g] |= (bounce & (objects == ids[name])).any(0)
    block = np.isin(objects, [ids[k] for k, o in objs_.items() if o["mat"] == "hollow_block"]) & bounce
    at = lambda axis, val: (block & (np.abs(v[..., axis] - val) < .13)).any(0)
    out_any = (bounce & ~home).any(0); touched = np.any([masks[g] for g in GROUP.values()], 0) if GROUP else np.zeros(len(n), bool)
    masks["house_only"] = ~out_any & ~touched; masks["yard_walls_only"] = out_any & ~touched
    masks["corner_front"] = at(0, GX) & at(1, FY); masks["corner_back"] = at(0, GX) & at(1, BY)
    masks["plain_garden_wall"] = at(0, GX) & ~masks["corner_front"] & ~masks["corner_back"] & ~touched
    masks["neighbour"] = (bounce & (v[..., 0] > 18.5)).any(0)
    part = {}
    for g, m in masks.items():
        if m.any():
            q = np.flatnonzero(m)
            part[g] = _sums(Wk, sc, objs_, xml_, n[q], a[q], tau[q], inter[:, q], objects[:, q], verts[:, q], start[q])
    PARTS.append(part)
    return u, out
hollow.sums = sums
if MODE == "tiny" or os.environ.get("SHORT_TEST") == "1":       # the hollow wall table takes over 90 s on one core; labels and depth do not need it: plain slab walls here
    hollow.ratios = lambda Wk: {k: (np.ones((len(Wk.FREQS), len(hollow.ANG))),) * 2 for k in hollow.KINDS}

ys = np.arange(-0.5, D + 0.5, K.TX_DX); yr = np.arange(-0.5 + K.RX_DX / 2, D + 0.5, K.RX_DX)
if MODE == "tiny": ys = np.array([2.8, 3.2])
SHORT_TEST = os.environ.get("SHORT_TEST") == "1"                # laptop only: two senders, one row, plain slab walls, to see that every step runs
if SHORT_TEST: ys, ROWS = np.array([1.1, 5.1]), (1.2,)
T, R, H = [], [], {g: [] for g in ["all"] + NAMES}; t0 = time.time(); done = 0
for z in ROWS:
    for y in ys:
        t = [(y, -DIST, z)]; r = [(q, -DIST, z) for q in yr if abs(q - y) <= K.PANEL_W]
        if MODE != "tiny":
            write_ply(mesh("live_y_officer"), officer(y)); hollow._S.pop("live_y_officer", None); hollow._S.pop("furn_y_curtain", None)      # they moved: hollow.py caches their faces by name
            if MODE == "curtain": write_ply(mesh("furn_y_curtain"), curtain(y))
        th, rh = A.to_house(SIDE, t), A.to_house(SIDE, r); before = len(PARTS)
        K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, RAYS)
        assert len(PARTS) == before + 1, "the hook did not see this trace"
        full = K.H_HOLLOW[:, 0]                                  # receivers x tones, one sender
        T += t * len(r); R += r; H["all"].append(full.copy())
        rows = np.flatnonzero(np.abs(np.array(rh)[:, 0] - th[0][0]) <= K.PANEL_W)      # the order sums() numbers them in
        for g in NAMES:
            x = np.zeros_like(full)
            if g in PARTS[-1]:
                u, o = PARTS[-1][g]; x[rows[u]] = o[:, 0]
            H[g].append(x)
        PARTS[-1] = None; done += 1
        if done % 10 == 0 or MODE == "tiny": print(f"  {MODE}: {done}/{len(ROWS) * len(ys)} senders, {time.time() - t0:.0f} s", flush=True)
T = np.array(T, np.float32); R = np.array(R, np.float32)
H = {g: (np.concatenate(v) * K.ELEMENT_SCALE).astype(np.complex64) for g, v in H.items()}
F = K.FREQS; C0 = K.C0

# ---- read-out. 1: range profile (mean over pairs), depth = path / 2 - 1.0 m. 2: the wall map's own focusing, level against the outer wall of the FULL scan.
n_ = 8192; win = np.hanning(len(F)); L = np.arange(n_) * C0 / (n_ * (F[1] - F[0]))
prof = {g: np.sqrt((np.abs(np.fft.ifft(v * win, n=n_, axis=1)) ** 2).mean(0)) * n_ / win.sum() for g, v in H.items()}
ref_p = prof["all"][(L > 1.8) & (L < 2.3)].max()
np.savez_compressed(f"{OUT}/yard_G502_east_{MODE}_raw.npz", H_all=H["all"], tx=T, rx=R, freqs=F) if MODE != "tiny" else None
lines = [f"{MODE}: {len(T)} pairs, {RAYS} rays, trace {time.time() - t0:.0f} s. Levels in dB against the outer wall echo. Simulated.",
         "group | strongest echo at depth 1 to 8 m (range profile) | at depth m"]
k = (L / 2 - DIST >= 1) & (L / 2 - DIST <= 8)
for g in ["all"] + NAMES:
    p = prof[g][k]; i = int(p.argmax()); lev = 20 * np.log10(p[i] / ref_p + 1e-12)
    lines.append(f"{g:18s} | {lev:7.1f} | {L[k][i] / 2 - DIST:5.2f}" if p[i] > 0 else f"{g:18s} |  no path |")
print("\n".join(lines), flush=True)
maps = {}
if MODE != "tiny":
    src = open(os.path.join(HERE, "neon_hood_reconstruct.py")).read()
    old = 'ref_amp = float(np.median(v_out[close_p])) if close_p.any() else float(np.median(v_out[plain_p]))'; assert old in src
    ns = {"__name__": "focus", "__file__": os.path.join(HERE, "neon_hood_reconstruct.py")}; exec(compile(src.replace(old, old + '\n    ref_amp = REF[0] or ref_amp; REF[0] = ref_amp'), "focus", "exec"), ns)
    ns["REF"] = [None]
    lines += ["", "group | strongest spot of the wall map, depth 1 to 8 m (map adds 20 log(1 + depth)) | depth m | along the walk y m | metres of walk within 3 dB of it"]
    for g in ["all"] + NAMES:                                    # "all" first: it sets the outer wall reference for every group
        if not np.abs(H[g]).any(): continue
        tmp = f"{OUT}/tmp_focus.npz"; np.savez(tmp, H_hollow=H[g], tx=T, rx=R, freqs=F, dist=DIST)
        _, xc, ds, M, _ = ns["focus_side_fullband"](tmp, VILLA, SIDE, add_thermal_noise=False); os.remove(tmp)
        maps[g] = M.astype(np.float16); j = (ds >= 1) & (ds <= 8); A_ = np.where(np.isfinite(M[:, j]), M[:, j], -999.0)
        if A_.max() < -900: continue
        ix, jd = np.unravel_index(A_.argmax(), A_.shape)
        lines.append(f"{g:18s} | {A_[ix, jd]:7.1f} | {ds[j][jd]:5.2f} | {xc[ix]:5.1f} | {0.1 * (A_[:, jd] > A_[ix, jd] - 3).sum():4.1f}")
        print(lines[-1], flush=True)
np.savez_compressed(f"{OUT}/yard_G502_east_{MODE}.npz", L=L[L < 30].astype(np.float32), groups=np.array(list(prof)), prof=np.array([prof[g][L < 30] for g in prof], np.float32),
                    ref_p=ref_p, map_groups=np.array(list(maps)), maps=np.array(list(maps.values()), np.float16), rays=RAYS, mode=MODE, things=json.dumps({n: (g, m) for n, (g, m, q) in THINGS.items()}))
open(f"{OUT}/yard_G502_east_{MODE}.txt", "w").write("\n".join(lines) + "\n")
print(f"DONE {MODE} in {time.time() - t0:.0f} s -> {OUT}", flush=True)
