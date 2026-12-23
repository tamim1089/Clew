"""One officer walking one side of the furnished villa (milestone M1 data), Sionna RT 2.2.1 on CPU.

The chest panel is 45 cm wide and 40 cm tall. To keep one ray trace per transmitter, transmitters
sit every 0.40 m along the walk on the panel's top and bottom edge rows, receivers every 5 cm on the
same rows, and only transmitter-receiver pairs that fit inside one panel (|dx| <= 0.45 m, same pass)
are kept. Two passes: chest (rows at z 1.1 and 1.5 m) and raised (z 1.8 and 2.2 m).
The walk runs from x = -3 to 18 m at y = -3 m, 1 m outside the 2.5 m boundary wall.

Band 1.6 to 4.8 GHz, 401 points (8 MHz steps: 37.5 m unambiguous path). Path amplitudes come from
Sionna at the band centre (3.2 GHz); delays are exact plus the slab group delay Sionna leaves out.

Usage: python sim/walk.py speed | run <case>   case = A_bnd, B_bnd, A_nob (frame A/B, boundary on/off)
"""
import os, sys, time, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast_sum
import villa as V
from e3_scene import write_ply, box_quads

ROOT = V.ROOT
DATA = os.environ.get("SCENE_DIR") or os.path.join(ROOT, "data", "oneside")      # processes that run side by side each need their own folder: they write the wall files again and again and would read each other's house
F0, F1, NF = *(float(x) * 1e9 for x in os.environ.get("BAND", "1.6,4.8").split(",")), 401      # BAND=0.5,1.5: the low band, which passes two block walls with 30 dB less loss (calculated, sim/lab/claude_two_walls.py)
FREQS = np.linspace(F0, F1, NF)
FC = (F0 + F1) / 2
C0 = 299792458.0
PASSES = {"chest": (1.1, 1.5), "raised": (1.8, 2.2)}
if os.environ.get("PASSES"):                      # e.g. PASSES="mast3:3.0,3.4;mast5:4.6,5.0" for a raised mount
    PASSES = {k: tuple(float(z) for z in v.split(",")) for k, v in (p.split(":") for p in os.environ["PASSES"].split(";"))}
TX_DX, RX_DX, PANEL_W = 0.40, 0.05, 0.45
X0, X1 = -3.0, 18.0
ITU_T = {"itu_wood": 0.03, "itu_chipboard": 0.018, "itu_metal": 0.002, "itu_marble": 0.03,
         "itu_glass": 0.006, "itu_concrete": 0.20}
REFR = 4
COUPLING_RESIDUAL_DB = -40.0
# Antenna element: "iso" (first runs) or "tr38901" (3GPP patch: 8 dBi, 65 deg beam, 30 dB front to back).
# With tr38901, H is divided by sqrt(8 dBi x 6 dBi) when saved, so the imager's noise model (EIRP P_INST at
# boresight, receive gain G_RX = 6 dBi) is unchanged: transmit power drops to keep the EIRP at the limit and the
# receive pattern replaces the flat 6 dBi.
ELEMENT = os.environ.get("ELEMENT", "iso")
YAW_DEG = float(os.environ.get("YAW", "0"))
# Sionna RT 2.2.1 PathSolver: diffraction defaults to False and edge_diffraction does nothing without it
# (checked with inspect.signature on 2026-12-13). Walks before that date ran with no diffraction at all.
DIFFRACTION = os.environ.get("DIFFRACTION", "1") == "1"      # panel turned toward +x (walking direction) by this angle, degrees
PERT = tuple(float(v) for v in os.environ.get("PERTURB", "0,0,1").split(","))   # facade shift m, boundary shift m, eps factor
ELEMENT_SCALE = 1.0 if ELEMENT == "iso" else 1.0 / np.sqrt(10 ** 0.8 * 10 ** 0.6)


def antennas():
    tx, rx = [], []
    for pname, rows in PASSES.items():
        for z in rows:
            tx += [(x, V.WALK_Y, z, pname) for x in np.arange(X0, X1 + 1e-9, TX_DX)]
            # receivers sit half a step off the transmitters: no Tx and Rx share a spot, as on a real panel
            rx += [(x, V.WALK_Y, z, pname) for x in np.arange(X0 + RX_DX / 2, X1 + 1e-9, RX_DX)]
    if V.OUT and V.WALK_Y > V.BOUNDARY_Y:         # G401 on, in the front garden: the walk ends in front of the side garden walls
        tx, rx = [[p for p in q if .25 - V.GAPS["west"] - 1e-9 <= p[0] <= 14.75 + V.GAPS["east"] + 1e-9] for q in (tx, rx)]
    return tx, rx


def quad_x(s0, s1, at, z0, z1):
    return [(s0, at, z0), (s1, at, z0), (s1, at, z1), (s0, at, z1)]


def quad_y(s0, s1, at, z0, z1):
    return [(at, s0, z0), (at, s1, z0), (at, s1, z1), (at, s0, z1)]


HARD = bool(os.environ.get("HARD"))
if HARD:
    import villa_hard as VH
FB_DB = float(os.environ.get("FB_DB", "30"))    # front-to-back ratio of the antenna; tr38901 has 30 dB, cheap wideband ones less
# block loss per metre grows by this much (nepers per metre per Hz); used as an imaginary delay in the hard villas
BLOCK_SLOPE = (V.hb_sigma(F1) - V.hb_sigma(F0)) * 376.73 / 2 / np.sqrt(V.HB_EPS) / (F1 - F0)


def element():
    """Name of the antenna pattern, registering the version with a weaker front-to-back ratio when FB_DB is set."""
    if ELEMENT != "tr38901" or FB_DB == 30:
        return ELEMENT
    import drjit as dr, mitsuba as mi
    from sionna.rt import register_antenna_pattern
    from sionna.rt.antenna_pattern import PolarizedAntennaPattern

    def v(theta, phi):                            # v_tr38901_pattern with FB_DB in place of 30 dB
        phi = phi + dr.pi; phi -= dr.floor(phi / (2 * dr.pi)) * 2 * dr.pi; phi -= dr.pi; b = 65 / 180 * dr.pi
        cut = dr.minimum(12 * ((theta - dr.pi / 2) / b) ** 2, FB_DB) + dr.minimum(12 * (phi / b) ** 2, FB_DB)
        return mi.Complex2f(dr.sqrt(dr.power(10.0, (8.0 - dr.minimum(cut, FB_DB)) / 10)), 0)
    register_antenna_pattern("clew", lambda *, polarization, polarization_model="tr38901_2":
                             PolarizedAntennaPattern(v_pattern=v, polarization=polarization, polarization_model=polarization_model))
    return "clew"


BODIES = os.environ.get("BODIES", "box")        # "ellipsoid": people and cat as head, torso and leg ellipsoids (Ram et al. 2010)
WALK_MOVE = os.environ.get("WALK_MOVE")          # metres the walker P2 moves along x between frames (villa.py default 0.05)


def ellipsoid_faces(c, ax, nlon=16, nlat=10):
    """Closed triangulated ellipsoid, centre c, semi-axes ax: quads between latitude rings, triangles at the poles."""
    th = np.linspace(0, np.pi, nlat + 1); ph = np.linspace(0, 2 * np.pi, nlon + 1)
    P = lambda i, j: tuple(float(v) for v in np.asarray(c) + np.asarray(ax) * [np.sin(th[i]) * np.cos(ph[j]), np.sin(th[i]) * np.sin(ph[j]), np.cos(th[i])])
    out = []
    for i in range(nlat):
        for j in range(nlon):
            if i == 0:
                out.append([P(0, 0), P(1, j + 1), P(1, j)])
            elif i == nlat - 1:
                out.append([P(i, j), P(i, j + 1), P(nlat, 0)])
            else:
                out.append([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)])
    return out


def body_parts(b, cls):
    """Ellipsoids (centre, semi-axes) filling a person's or cat's box: standing (tall box), lying (long box) or cat."""
    x0, x1, y0, y1, z0, z1 = b; cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    L, W, H = x1 - x0, y1 - y0, z1 - z0
    if cls == "animal":                                   # body and head along x
        return [((x0 + 0.42 * L, cy, z0 + 0.55 * H), (0.32 * L, 0.45 * W, 0.35 * H)),
                ((x1 - 0.11 * L, cy, z0 + 0.78 * H), (0.11 * L, 0.11 * L, 0.11 * L))]
    if H >= L:                                            # standing: legs, torso, head along z
        return [((cx - 0.09, cy, z0 + 0.25 * H), (0.07, 0.07, 0.25 * H)), ((cx + 0.09, cy, z0 + 0.25 * H), (0.07, 0.07, 0.25 * H)),
                ((cx, cy, z0 + 0.66 * H), (0.45 * L, 0.45 * W, 0.16 * H)), ((cx, cy, z1 - 0.065 * H), (0.065 * H, 0.065 * H, 0.065 * H))]
    return [((x0 + 0.25 * L, cy - 0.08, cz), (0.25 * L, 0.07, 0.4 * H)), ((x0 + 0.25 * L, cy + 0.08, cz), (0.25 * L, 0.07, 0.4 * H)),
            ((x0 + 0.66 * L, cy, cz), (0.16 * L, 0.45 * W, 0.45 * H)), ((x1 - 0.065 * L, cy, cz), (0.065 * L, 0.065 * L, 0.45 * H))]


def build(case):
    """Write PLY meshes and the scene XML. Returns (xml path, object table name -> (mat, t, eps, axis))."""
    frame, bnd = case[0], case.endswith("bnd")
    # one folder per scene variant: runs in parallel read their meshes from disk window by window
    ext = bool(os.environ.get("EXTERIOR"))       # outside-only scene: ground, boundary wall, facade with windows, columns
    variant = ("_nocol" if os.environ.get("NO_COLUMNS") else "") + ("_nogr" if os.environ.get("NO_GROUND") else "") + ("_ext" if ext else "") + ("_v" + os.environ["VILLA"] if os.environ.get("VILLA") else "") + (f"_pert{PERT[0]}_{PERT[1]}_{PERT[2]}" if PERT != (0.0, 0.0, 1.0) else "") + ("_ell" if BODIES == "ellipsoid" else "") + ("_nop" if os.environ.get("NOPEOPLE") == "1" else "") + (f"_wm{WALK_MOVE}" if WALK_MOVE else "") + ("_hard" + os.environ.get("HARD_OFF", "").replace(",", "-") if HARD else "")
    d = os.path.join(DATA, "scene_" + case + variant); os.makedirs(os.path.join(d, "meshes"), exist_ok=True)
    objs = {}

    def add(name, quads, mat, t, eps=None, axis=None, grp=None):
        if ext and not name.startswith(("wall_", "win_", "columns", "ground")):
            return                                    # the street-side model holds only what is seen from outside
        write_ply(os.path.join(d, "meshes", name + ".ply"), quads)
        objs[name] = dict(mat=mat, t=t, eps=eps, axis=axis, grp=grp)

    walls = [w for w in V.WALLS if (w["name"] == "facade" or not ext)] + ([V.BOUNDARY] if bnd else [])
    if PERT != (0.0, 0.0, 1.0):                   # model error test: facade and boundary moved, block permittivity scaled
        walls = [dict(w, at=w["at"] + (PERT[0] if w["name"] == "facade" else PERT[1] if w["name"] == "boundary" else 0.0)) for w in walls]
    groups = {}
    if HARD:                                      # block and concrete parts share one plane; each wall group has its own block
        for w in walls + V.BEHIND:
            q = quad_x if w["axis"] == "x" else quad_y; c = VH.cells(w, V.FLOOR, V.DOOR_TOP)
            for kind, L in c.items():
                groups.setdefault((kind, w["grp"], w["axis"], w["t"]), []).extend(q(s0, s1, w["at"], z0, z1) for s0, s1, z0, z1 in L)
            for s0, s1, z0, z1, m in V.windows(w):
                groups.setdefault(("win_" + m, w["axis"]), []).append(q(s0, s1, w["at"], z0, z1))
        for k in [k for k in groups if len(k) == 4]:
            kind, g, axis, t = k; quads = groups.pop(k)
            if quads and kind == "block":
                add(f"wall_{g}_{axis}_{t:.2f}", quads, "hollow_block", t, V.HB_EPS * V.EPSF.get(g, 1.0) * PERT[2], axis, g)
            elif quads:
                add(f"rc_{g}_{axis}", quads, "rc", V.CUSTOM["rc"][2], V.CUSTOM["rc"][0], axis)
        if V.CEILINGS:
            add("ceilings", V.CEILINGS, "itu_plasterboard", 0.0125, 2.73, "z")
        walls = []
    for w in walls:
        q = quad_x if w["axis"] == "x" else quad_y
        key = ("bnd" if w["name"] == "boundary" else w["axis"], w["t"])
        groups.setdefault(key, []).extend(q(s0, s1, w["at"], z0, z1) for s0, s1, z0, z1 in V.wall_pieces(w))
        for s0, s1, z0, z1, m in V.windows(w):
            groups.setdefault(("win_" + m, w["axis"]), []).append(q(s0, s1, w["at"], z0, z1))
    for (a, b), quads in groups.items():
        if a.startswith("win_"):
            m = a[4:]
            add(f"win_{m}_{b}", quads, m, V.CUSTOM[m][2] if m in V.CUSTOM else ITU_T[m])
        else:
            axis = "x" if a == "bnd" else a
            add(f"wall_{a}_{b:.2f}", quads, "hollow_block", b, V.HB_EPS * PERT[2], axis)   # PERTURB scales the delay too (before 2026-12-16 it scaled only reflection and loss)
    slabq = []
    for s in V.SLABS:
        x0, x1, y0, y1 = s["rects"][0]
        if s["hole"]:
            hx0, hx1, hy0, hy1 = s["hole"]
            rects = [(x0, hx0, y0, y1), (hx1, x1, y0, y1), (hx0, hx1, y0, hy0), (hx0, hx1, hy1, y1)]
        else:
            rects = [(x0, x1, y0, y1)]
        slabq += [[(a, c, s["z"]), (b, c, s["z"]), (b, e, s["z"]), (a, e, s["z"])] for a, b, c, e in rects]
    add("slabs", slabq, V.CONCRETE, V.SLAB_T, 5.24, "z")
    colq = []
    for x, y in V.COLUMNS:
        colq += box_quads(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 7.0)
    if colq and not os.environ.get("NO_COLUMNS"):                          # diagnostic switch: scene without columns
        add("columns", colq, "itu_concrete", 0.15, 5.24, None)   # two faces crossed: 0.3 m in total
    st = V.STAIRS; stq = []
    for i in range(st["n"]):
        y0 = st["y0"] + i * st["run"]
        stq += box_quads(st["x"][0], st["x"][1], y0, y0 + st["run"], i * st["rise"], (i + 1) * st["rise"])
    add("stairs", stq, "itu_concrete", 0.05, 5.24, None)
    g = 25.0
    if not os.environ.get("NO_GROUND"):                           # diagnostic switch: scene without ground
        add("ground", [[(-g, -g, 0), (15 + g, -g, 0), (15 + g, 12 + g, 0), (-g, 12 + g, 0)]], "itu_medium_dry_ground", 1.0)
    for f in V.FURNITURE:
        m = f["mat"]
        add("furn_" + f["name"], box_quads(*f["box"]), m, V.CUSTOM[m][2] if m in V.CUSTOM else ITU_T[m])
    for p in V.PEOPLE + V.SHOES:
        if os.environ.get("NOPEOPLE") == "1" and p.get("cls") in ("human", "animal"):
            continue                                              # house only: people added later as point scatterers
        b = np.array(p["box"], float)
        if frame in "BC" and "move" in p:
            dx, dy, dz = p["move"]
            if WALK_MOVE and p["name"].startswith("P2"):
                dx = float(WALK_MOVE)
            k = 2 if frame == "C" else 1                  # frame C: one more step of the same motion (multi-lag differencing)
            b += [k * dx, k * dx, k * dy, k * dy, k * dz, k * dz]
        m = p.get("mat", "human")
        if BODIES == "ellipsoid" and p.get("cls") in ("human", "animal"):
            add("live_" + p["name"], [f for c, ax in body_parts(b, p["cls"]) for f in ellipsoid_faces(c, ax)], m, V.CUSTOM[m][2])
        else:
            add("live_" + p["name"], box_quads(*b), m, V.CUSTOM[m][2])
    xml = ['<scene version="2.1.0">',
           '<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>']
    for name in objs:
        xml.append(f'<shape type="ply" id="{name}"><string name="filename" value="meshes/{name}.ply"/>'
                   f'<boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>')
    xml.append("</scene>")
    p = os.path.join(d, "scene.xml"); open(p, "w").write("\n".join(xml))
    json.dump(objs, open(os.path.join(d, "objects.json"), "w"), indent=0)
    return p, objs


def materials(scene, objs):
    from sionna.rt import RadioMaterial, ITURadioMaterial
    made = {}
    for name, o in objs.items():
        key = (o["mat"], o["t"], o.get("grp"))
        if key not in made:
            m, t = o["mat"], o["t"]
            if m == "hollow_block":
                g = o.get("grp")
                made[key] = RadioMaterial(f"hb_{t}_{g}", thickness=t, relative_permittivity=V.HB_EPS * V.EPSF.get(g, 1.0) * PERT[2], conductivity=V.HB_SIG.get(g, V.hb_sigma(FC)))
            elif m in V.CUSTOM:
                e, s, _ = V.CUSTOM[m]
                made[key] = RadioMaterial(f"{m}_{t}", thickness=t, relative_permittivity=e, conductivity=s)
            else:
                made[key] = ITURadioMaterial(f"{m}_{t}", m.replace("itu_", ""), thickness=t)
        scene.get(name).radio_material = made[key]


def slab_delay(objects, inter, verts, tx, idmap):
    """Extra path (m) inside thick slabs for each path: t*(sqrt(eps - sin^2) - cos) per refraction."""
    D = inter.shape[0]
    extra = np.zeros(inter.shape[1:], np.float32)
    prev = np.broadcast_to(tx[None, :, None, :], verts.shape[1:]).astype(np.float32)
    tt = np.zeros(max(idmap) + 2, np.float32); ee = np.ones_like(tt); ax = np.full(len(tt), -1)
    for oid, (t, e, a) in idmap.items():
        tt[oid], ee[oid], ax[oid] = t, e, a
    for k in range(D):
        v = verts[k]; u = v - prev
        oid = np.clip(objects[k].astype(np.int64), 0, len(tt) - 1)
        ok = (inter[k] == REFR) & (ax[oid] >= 0)
        L = np.linalg.norm(u, axis=-1) + 1e-12
        cos = np.abs(np.take_along_axis(u, np.clip(ax[oid], 0, 2)[..., None], -1)[..., 0]) / L
        e = tt[oid] * (np.sqrt(np.maximum(ee[oid] - (1 - cos ** 2), 1e-6)) - cos)
        extra += np.where(ok, e, 0).astype(np.float32)
        prev = np.where((inter[k] > 0)[..., None], v, prev)
    return extra


# Slots per transmitter in Sionna's duplicate-path table, and metres of walk traced together. Measured 2026-12-16 on villa A,
# x 5 to 7 m, rows 3.0 and 3.4 m: 2.0 m windows with 16e6 slots still lost echoes (-17 dB off every bigger table), while
# 0.2 m windows with 16e6 or 160e6 slots agree to -30 dB and run 3 times faster.
SPEC_TABLE = int(float(os.environ.get("SPEC_TABLE", "134217728")))      # 64e6 until 2026-12-22 09:58: with 2.5 million paths it dropped real echoes at random (difference -45 dB at an echo of -39); scans use 268435456 (sim/lab/spec_cmp.py)
# Paths kept per transmitter, for all its receivers together. The library's default is 1e6 and it drops the rest without a word: with 2 million rays and 50 receivers the garden wall echo
# was missing on long stretches (found 2026-12-22 09:36, sim/lab/copy_missing.py, sim/lab/path_cap.py). PATH_COUNT keeps what every window wanted to store. A window with a full list is traced again with room
# for all (PATH_RETRY=0 = keep the cut one, for tests only).
MAX_PATHS = int(float(os.environ.get("MAX_PATHS", "0")))      # 0 = rays + 1e6: 4 million rays wanted 4.6 million paths, 8 million 7.0 million (G501, 72 receivers)
PATH_COUNT = []
WINDOW = float(os.environ.get("WINDOW", "0.2"))
UNION = int(os.environ.get("UNION", "1"))                  # turns per window with other random numbers, see run_window; needs AIM
JOIN = UNION > 1 or os.environ.get("EVEN") == "1"            # EVEN=1: bounce and pass equally likely when a ray looks for paths (aim_rays.py)
SEED = int(os.environ.get("SEED", "42"))                   # Sionna's own default
POL = os.environ.get("POL", "V")                         # "VH" saves H as (pair, [VV, HH], freq)


def tone_sum(a, t, block=20):
    """Sum of paths at every tone: a (pol, path), t (path,) -> (pol, NF). The tones are evenly spaced, so the phase of tone
    block*m + k is a product of a block phase and a step phase; 41 exponentials per path replace 401, same answer.
    An imaginary part of t makes a path fade with frequency (block loss grows from 1.6 to 4.8 GHz)."""
    t = t.astype(np.complex128 if np.iscomplexobj(t) else np.float64); df = FREQS[1] - FREQS[0]
    co = np.exp(-2j * np.pi * np.outer(t, FREQS[0] - FC + df * block * np.arange(-(-NF // block))))
    fi = np.exp(-2j * np.pi * np.outer(t, df * np.arange(block)))
    return np.stack([((aq[:, None] * co).T @ fi).reshape(-1)[:NF] for aq in a])


DEDUPE = os.environ.get("DEDUPE", "1") == "1"
FAST = os.environ.get("FAST", "1") == "1"                 # 0 = the slower loops used until 2026-12-22 07:30, kept as a check


def place_at_once(sc, txw, rxw, ori):
    """Sionna writes antenna positions into its arrays one device at a time (18 s of a 127 s scan). Here the same arrays are filled in one go."""
    import mitsuba as mi, drjit as dr
    slow = sc._endpoints
    def fast(devices, array, synthetic_array, return_velocities):
        d = list(devices); w = {"t": txw, "r": rxw}.get(d[0].name[0]) if d else None
        if not synthetic_array or return_velocities or array is None or array.array_size != 1 or w is None or len(w) != len(d): return slow(devices, array, synthetic_array, return_velocities)
        P = np.asarray([q[:3] for q in w], np.float32); n = len(d)
        R = mi.Point3f(*(mi.Float(P[:, c].copy()) for c in range(3))), mi.Point3f(*(dr.full(mi.Float, float(v), n) for v in ori)), dr.zeros(mi.Point3f, n)
        dr.make_opaque(*R)                                    # stored arrays as in Sionna; fixed numbers would compile every kernel anew
        return *R, None
    sc._endpoints = fast


def drop_copies(tau, inter, objects, verts):
    """Indices of one pair's paths with repeats removed: same delay within 0.1 mm, same surfaces in the same order and
    every bounce point within 5 mm. tau (path,), inter and objects (depth, path), verts (depth, path, 3)."""
    o = np.argsort(tau, kind="stable"); keep = np.ones(len(o), bool)
    for lag in range(1, min(6, len(o))):
        a, b = o[:-lag], o[lag:]
        same = (np.abs(tau[b] - tau[a]) * C0 < 1e-4) & (inter[:, a] == inter[:, b]).all(0)
        same &= ((objects[:, a] == objects[:, b]) | (inter[:, a] == 0)).all(0)
        same &= ((np.abs(verts[:, a] - verts[:, b]).max(-1) < 5e-3) | (inter[:, a] == 0)).all(0)
        keep[lag:] &= ~same
    return np.sort(o[keep])


TX_PER_TRACE = int(os.environ.get("TX_PER_TRACE", "1"))      # senders traced together in a scan: the path list is reserved for all of them at once, so fewer need less memory; rays are per sender either way


def patient(f, *k, tries=40, pause=15):
    """Call f again when the card has no memory left at that moment, because other jobs share it. Same seed, so the same numbers. Any other error stops the scan as before."""
    import gc, time, traceback, drjit as dr
    for n in range(tries):
        try: return f(*k)
        except Exception as e:
            t = "".join(traceback.format_exception(e)).lower()
            if n == tries - 1 or not (any(q in t for q in ("out of memory", "out_of_memory", "could not allocate"))): raise
            t = None; del e
        print(f"no memory on the card, try {n + 2} in {pause} s", flush=True); MEMORY_WAITS.append(n); gc.collect(); dr.flush_malloc_cache(); time.sleep(pause)


MEMORY_WAITS = []


def edge_tones_on():
    """Edges with the right passage term at every tone (sim/hollow_rims.py): EDGE_TONES for H, HOLLOW_RIMS for H_hollow. On for every scan since 2026-12-22 11:05; a direct call of run_window does not have them"""
    import hollow_rims as X; W = sys.modules[__name__]; two = os.environ.get("HOLLOW") == "1" and os.environ.setdefault("HOLLOW_RIMS", "1") != "0"; one = os.environ.setdefault("EDGE_TONES", "1") != "0"
    if (X.ON[0], X.H_ON[0]) != (two, one): X.switch(W, two); X.switch_H(W, one)      # in this order: switch_H goes around the window that switch puts in


def short_bounces(on):
    """Echoes that bounce twice in a corner (wall and ground, wall and ceiling). The library drops a path when the piece between two bounces is under 1 cm (MIN_SEGMENT_LENGTH), and with sender and
    receiver at the same height and the same distance that piece is exactly zero, so all pairs of equal height lost these echoes. Limit 0.1 mm here, and run_split traces with the senders 2 mm
    lower and the receivers 2 mm higher (the sum of the heights, and with it the length of these paths, stays)."""
    import sionna.rt.path_solvers.image_method as M; M.MIN_SEGMENT_LENGTH = 1e-4 if on else 1e-2; SHORT[0] = bool(on)


SHORT = [False]


def rim_marks():
    """What was switched on, read from the module itself, for the scan file"""
    X = sys.modules.get("hollow_rims"); return dict(edge_tones=int(bool(X and X.H_ON[0])), hollow_rims=int(bool(X and X.ON[0])), short_bounces=int(SHORT[0]), small_faces=int(bool("small_faces" in sys.modules and sys.modules["small_faces"].ON and sys.modules["small_faces"].COUNT["small"])), short_edges=int(bool("short_edges" in sys.modules and sys.modules["short_edges"].ON and sys.modules["short_edges"].COUNT["edge"])))


def run_split(scene_xml, objs, txw, rxw, depth, rays):
    """run_window for a scan: a few senders at a time, same result layout (receivers, senders, ...)."""
    import gc, drjit as dr; edge_tones_on(); short_bounces(os.environ.get("SHORT_BOUNCES", "1") != "0")
    if SHORT[0]: up = lambda q, u: (q[0], q[1], q[2] + u, *q[3:]); txw = [up(q, -.002) for q in txw]; rxw = [up(q, .002) for q in rxw]
    k = TX_PER_TRACE or len(txw); q = []; two = []; global H_HOLLOW
    for i in range(0, len(txw), k):
        q.append(patient(run_window, scene_xml, objs, txw[i:i + k], rxw, depth, rays)); two.append(H_HOLLOW); gc.collect(); dr.flush_malloc_cache()      # give the card's memory back, other scans run beside this one
    H_HOLLOW = None if two[0] is None else np.concatenate(two, 1)      # joined along the senders, as H
    return np.concatenate([h for h, _ in q], 1), sum(n for _, n in q)


H_HOLLOW = None


def run_window(scene_xml, objs, txw, rxw, depth, rays, edge_diffraction=True):
    import mitsuba as mi
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    import ray_share                                         # as many rays through a wall as back from it, since 2026-12-22 08:39; RAY_SHARE=0 = the library's own choice
    import seam_rays                                         # no edge echo from seams inside a flat wall or where an edge touches a surface, since 2026-12-22 08:50; SEAM_RAYS=0 = the library's way
    if os.environ.get("AIM"): import aim_rays                # most rays at the house, for scans from 20 m, since 2026-12-22 23:26; not set = the library's way
    import s_fix                                             # right distance from an edge to the target when something is touched after the edge, since 2026-12-22 10:12; S_FIX=0 = the library's own way
    import edge_fix                                          # right sign for the mirror part of edge echoes, since 2026-12-22 08:15; EDGE_FIX=0 = the library's own formula
    os.environ.setdefault("EDGE_MIX", "2"); import edge_mix   # edges of sheets that let waves through, thin slab form, on since 2026-12-22 10:36; EDGE_MIX=0 = the library's form with edge_fix's sign
    os.environ.setdefault("JOINTS", "1"); import joints       # pane or shut door in the plane of a wall: one rim with the differences of the two sheets, on since 2026-12-22 10:45; JOINTS=0 = seams.py's factor
    os.environ.setdefault("RIM_PAIRS", "1"); import rim_pairs   # both rims of a box corner count, on since 2026-12-22 10:45; RIM_PAIRS=0 = the library keeps one
    # Sionna drops duplicate specular chains with a hash table of 1e6 slots per transmitter; two different chains in
    # one slot lose the second one for good (its own comment says so). A bigger table stops that loss.
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = SPEC_TABLE
    if not hasattr(SBCandidateGenerator, "_counted"):
        _shoot = SBCandidateGenerator._shoot_and_bounce
        def counted(self, *k, **q): _shoot(self, *k, **q); SBCandidateGenerator._counted = k[7]          # k[7] = paths_counter_per_source
        SBCandidateGenerator._shoot_and_bounce = counted; SBCandidateGenerator._counted = None
    sc = load_scene(scene_xml, merge_shapes=False)
    materials(sc, objs)
    sc.frequency = FC
    pat = element()
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization=POL)
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization=POL)
    ori = mi.Point3f(float(np.radians(90.0 - YAW_DEG)), 0.0, 0.0)   # boresight +x turned to +y; YAW turns it toward +x
    for i, p in enumerate(txw):
        sc.add(Transmitter(name=f"t{i}", position=mi.Point3f(*map(float, p[:3])), orientation=ori))
    for i, p in enumerate(rxw):
        sc.add(Receiver(name=f"r{i}", position=mi.Point3f(*map(float, p[:3])), orientation=ori))
    if FAST: place_at_once(sc, txw, rxw, (np.radians(90.0 - YAW_DEG), 0.0, 0.0))
    axis_id = {"x": 1, "y": 0, "z": 2}
    idmap = {sc.get(n).object_id: (o["t"], o["eps"], axis_id[o["axis"]])
             for n, o in objs.items() if o["eps"] is not None and o["axis"] is not None}
    # los=False: the panel's own Tx-to-Rx leakage is a fixed hardware term, measured once in open air and
    # subtracted; a residual of COUPLING_RESIDUAL_DB of the free-space leakage is added back below (assumed)
    room = MAX_PATHS or int(rays) + 1000000; nrx, ntx = len(rxw), len(txw); npol = 2 if POL == "VH" else 1      # POL=VH: element 0 is V, element 1 is H, same rays for both
    many = []
    for turn in range(UNION):                                # UNION=1 as before. More: the same window with other random numbers, all paths found by any turn count once (keep_first below drops the repeats)
        if UNION > 1: import aim_rays; aim_rays.turn(turn, SEED)
        while True:
            paths = PathSolver()(sc, max_depth=depth, samples_per_src=rays, los=False, specular_reflection=True,
                                 refraction=True, diffuse_reflection=False, diffraction=DIFFRACTION, edge_diffraction=edge_diffraction and DIFFRACTION,
                                 synthetic_array=True, seed=SEED + 1000 * turn, max_num_paths_per_src=room)
            want = int(np.max(np.array(SBCandidateGenerator._counted)))
            if want < room or os.environ.get("PATH_RETRY", "1") == "0": break
            print(f"path list full: a transmitter wants {want:,} paths, room for {room:,}; traced again", flush=True); del paths; room = int(want * 1.1) + 1000
        PATH_COUNT.append((want, room))
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        a = np.asarray(a).reshape(nrx, npol, ntx, npol, -1)
        a = np.stack([a[:, q, :, q] for q in range(npol)], -2)  # co-pol only: (nrx, ntx, pol, path) = VV, HH
        tau = np.asarray(tau).reshape(nrx, ntx, -1)
        many.append((a, tau, np.asarray(paths.valid.numpy()).reshape(nrx, ntx, -1).astype(bool), np.asarray(paths.interactions.numpy()).reshape(-1, nrx, ntx, tau.shape[-1]),
                     np.asarray(paths.vertices.numpy()).reshape(-1, nrx, ntx, tau.shape[-1], 3), np.asarray(paths.objects.numpy()).reshape(-1, nrx, ntx, tau.shape[-1]),
                     np.asarray(paths.primitives.numpy()).reshape(-1, nrx, ntx, tau.shape[-1]) if JOIN else None))
    a, tau, valid, inter, verts, objects = many[0][:6] if not JOIN else (np.concatenate([m[k] for m in many], -2 if k == 4 else -1) for k in range(6))
    if JOIN: prims = rim_pairs._S["prims"] = np.concatenate([m[6] for m in many], -1); valid = fast_sum.drop_repeats(tau, valid, inter, verts, objects, prims)      # before seams and rims: they add up neighbours and must see each edge once
    del many
    import seams                                            # seams inside a flat wall are not edges, since 2026-12-22 08:50; SEAMS=0 = as before
    a = seams.apply(a, inter, verts, objects, tau, valid, scene_xml, sc, list(objs))
    import short_edges                                      # edges shorter than the zone they need are weaker than endless ones, since 2026-12-23 00:20; SHORT_EDGES=0 = the library's way
    a = short_edges.apply(a, inter, verts, valid, np.asarray([q[:3] for q in txw], float), np.asarray([q[:3] for q in rxw], float), scene_xml, list(objs), float(np.asarray(sc.frequency).ravel()[0]))
    import small_faces                                      # a mirror bounce on a face smaller than the zone is weaker than on a wall, SMALL_FACES=0 = the library's way
    a = small_faces.apply(a, inter, verts, valid, np.asarray([q[:3] for q in txw], float), np.asarray([q[:3] for q in rxw], float), scene_xml, list(objs), float(np.asarray(sc.frequency).ravel()[0]))
    dtau = slab_delay(objects, inter, verts, np.asarray([p[:3] for p in txw], np.float32), idmap) / C0
    if HARD:                                       # metres of block crossed, as an imaginary delay
        blk = np.zeros(max(o.object_id for o in sc.objects.values()) + 2)
        for n, o in objs.items():
            blk[sc.get(n).object_id] = o["t"] if o["mat"] == "hollow_block" else 0.0
        through = np.where(inter == REFR, blk[np.clip(objects.astype(np.int64), 0, len(blk) - 1)], 0.0).sum(0)
        dtau = dtau - 1j * BLOCK_SLOPE / (2 * np.pi) * through
    H = np.zeros((nrx, ntx, npol, NF), np.complex64)
    global H_HOLLOW; H2 = np.zeros_like(H) if os.environ.get("HOLLOW") == "1" else None
    m = valid & (np.abs(a) > 0).any(-2)
    rx_pos = np.asarray([p[:3] for p in rxw], dtype=np.float64)
    tx_pos = np.asarray([p[:3] for p in txw], dtype=np.float64)
    rx_pass = np.asarray([p[3] for p in rxw])
    tx_pass = np.asarray([p[3] for p in txw])
    eligible = (np.abs(rx_pos[:, None, 0] - tx_pos[None, :, 0]) <= PANEL_W
                ) & (rx_pass[:, None] == tx_pass[None, :])
    rows, cols = np.nonzero(eligible)
    if FAST and len(rows):                                    # all pairs together, same numbers up to rounding (sim/fast_sum.py)
        n, k = np.nonzero(m[rows, cols]); i, j = rows[n], cols[n]
        if DEDUPE:
            q = fast_sum.keep_first(n, tau[i, j, k], inter[:, i, j, k], objects[:, i, j, k], verts[:, i, j, k]); n, i, j, k = n[q], i[q], j[q], k[q]
        u, h = fast_sum.tone_sums(n, a[i, j, :, k], tau[i, j, k] + dtau[i, j, k], FREQS, FC); H[rows[u], cols[u]] = h
        if os.environ.get("HOLLOW") == "1":                   # the same rays with hollow blocks (sim/hollow.py); H is not touched
            import hollow
            u, h = hollow.sums(sys.modules[__name__], sc, objs, scene_xml, n, a[i, j, :, k], tau[i, j, k] + dtau[i, j, k], inter[:, i, j, k], objects[:, i, j, k], verts[:, i, j, k], np.asarray([p[:3] for p in txw], float)[j]); H2[rows[u], cols[u]] = h
    for i, j in () if FAST else zip(rows, cols):
        k = np.flatnonzero(m[i, j])
        if len(k):
            if DEDUPE:
                k = k[drop_copies(tau[i, j, k], inter[:, i, j, k], objects[:, i, j, k], verts[:, i, j, k])]
            # Sionna's coefficients already include the phase at the carrier frequency.
            H[i, j] = tone_sum(a[i, j][:, k], tau[i, j, k] + dtau[i, j, k])
    # Bound the temporary pair-by-frequency arrays for wider scan windows.
    for start in range(0, len(rows), 256):
        i = rows[start:start + 256]
        j = cols[start:start + 256]
        dd = np.linalg.norm(rx_pos[i] - tx_pos[j], axis=1)[:, None]
        leakage = (10 ** (COUPLING_RESIDUAL_DB / 20) * C0 / (4 * np.pi * FREQS * dd)
                   * np.exp(-2j * np.pi * FREQS * dd / C0)).astype(np.complex64)
        H[i, j] += leakage[:, None, :]
        if H2 is not None: H2[i, j] += leakage[:, None, :]
    n_paths = int(m.sum())
    H_HOLLOW = None if H2 is None else H2[:, :, 0] if npol == 1 else H2      # read by the caller right after run_window
    return (H[:, :, 0] if npol == 1 else H), n_paths


def windows(tx, rx, width=None):
    width = width or WINDOW
    for pname in PASSES:
        for a in np.arange(X0, X1 + 1e-9, width):
            tw = [p for p in tx if p[3] == pname and a - 1e-9 <= p[0] < a + width - 1e-9]
            rw = [p for p in rx if p[3] == pname and a - PANEL_W - 1e-9 <= p[0] <= a + width + PANEL_W + 1e-9]
            if tw:
                yield pname, a, tw, rw


def run(case, depth=8, rays=20000, only=None):
    xml, objs = build(case)
    tx, rx = antennas()
    pairs_H, pairs_tx, pairs_rx = [], [], []; pairs_2 = []
    t0 = time.time(); npth = 0
    for wi, (pname, a, tw, rw) in enumerate(windows(tx, rx)):
        if only is not None and wi not in only:
            continue
        H, n = run_split(xml, objs, tw, rw, depth, rays)
        npth += n
        for i, r in enumerate(rw):
            for j, t in enumerate(tw):
                if abs(r[0] - t[0]) <= PANEL_W and r[3] == t[3]:
                    pairs_H.append(H[i, j]); pairs_tx.append(t[:3]); pairs_rx.append(r[:3])
                    if H_HOLLOW is not None: pairs_2.append(H_HOLLOW[i, j])
        print(f"{case} window {wi} {pname} x={a:.1f}: tx {len(tw)} rx {len(rw)} paths {n} "
              f"elapsed {time.time() - t0:.0f} s", flush=True)
    out = os.path.join(DATA, f"walk_{case}{os.environ.get('TAG', '')}.npz")
    more = {}
    if pairs_2: import hollow; more = dict(H_hollow=(np.array(pairs_2) * ELEMENT_SCALE).astype(np.complex64), hollow=json.dumps(hollow._T.get('info', {})), hollow_table=hollow.MODE)
    np.savez(out, **more, H=(np.array(pairs_H) * ELEMENT_SCALE).astype(np.complex64), tx=np.array(pairs_tx, np.float32),
             rx=np.array(pairs_rx, np.float32), freqs=FREQS, depth=depth, s_fix=os.environ.get("S_FIX", "1"), edge_mix=os.environ.get("EDGE_MIX", "0"), joints=os.environ.get("JOINTS", "0"), rim_pairs=os.environ.get("RIM_PAIRS", "0"), **rim_marks(), rays=rays, paths_wanted=np.array(PATH_COUNT), element=ELEMENT, diffraction=DIFFRACTION, edge_fix=os.environ.get("EDGE_FIX", "1"), seams=os.environ.get("SEAMS", "1"), ray_share=f"{os.environ.get('RAY_SHARE', '1')} gamma {os.environ.get('RAY_GAMMA', '0')} pass {os.environ.get('RAY_PASS', '0.5')}", spec_table=SPEC_TABLE, window=WINDOW, seed=SEED, perturb=PERT, fb_db=FB_DB, hard=json.dumps(V.HARD_INFO))
    print(f"{case} done: {len(pairs_H)} pairs, {npth} paths, {time.time() - t0:.0f} s -> {out}", flush=True)


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    if sys.argv[1] == "speed":
        d, r = int(sys.argv[2]), int(sys.argv[3])
        run("A_bnd", depth=d, rays=r, only={5})
    elif sys.argv[1] == "run":
        run(sys.argv[2], depth=int(os.environ.get("DEPTH", 8)), rays=int(os.environ.get("RAYS", 20000)))
