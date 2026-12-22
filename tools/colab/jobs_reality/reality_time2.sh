rm -rf /content/ct3; mkdir -p /content/ct3/data/oneside; cp -r /content/clew/sim /content/ct3/sim; cp /content/clew/data/oneside/hollow_G503_hollow.npz /content/ct3/data/oneside/ 2>/dev/null; cd /content/ct3/sim
cat > walk.py <<'EOF_RD'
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
DATA = os.path.join(ROOT, "data", "oneside")
F0, F1, NF = 1.6e9, 4.8e9, 401
FREQS = np.linspace(F0, F1, NF)
FC = 3.2e9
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


def rim_marks():
    """What was switched on, read from the module itself, for the scan file"""
    X = sys.modules.get("hollow_rims"); return dict(edge_tones=int(bool(X and X.H_ON[0])), hollow_rims=int(bool(X and X.ON[0])))


def run_split(scene_xml, objs, txw, rxw, depth, rays):
    """run_window for a scan: a few senders at a time, same result layout (receivers, senders, ...)."""
    import gc, drjit as dr; edge_tones_on()
    k = TX_PER_TRACE or len(txw); q = []
    for i in range(0, len(txw), k):
        q.append(patient(run_window, scene_xml, objs, txw[i:i + k], rxw, depth, rays)); gc.collect(); dr.flush_malloc_cache()      # give the card's memory back, other scans run beside this one
    return np.concatenate([h for h, _ in q], 1), sum(n for _, n in q)


def run_window(scene_xml, objs, txw, rxw, depth, rays, edge_diffraction=True):
    import mitsuba as mi
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    import ray_share                                         # as many rays through a wall as back from it, since 2026-12-22 08:39; RAY_SHARE=0 = the library's own choice
    import seam_rays                                         # no edge echo from seams inside a flat wall or where an edge touches a surface, since 2026-12-22 08:50; SEAM_RAYS=0 = the library's way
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
    room = MAX_PATHS or int(rays) + 1000000
    while True:
        paths = PathSolver()(sc, max_depth=depth, samples_per_src=rays, los=False, specular_reflection=True,
                             refraction=True, diffuse_reflection=False, diffraction=DIFFRACTION, edge_diffraction=edge_diffraction and DIFFRACTION,
                             synthetic_array=True, seed=SEED, max_num_paths_per_src=room)
        want = int(np.max(np.array(SBCandidateGenerator._counted)))
        if want < room or os.environ.get("PATH_RETRY", "1") == "0": break
        print(f"path list full: a transmitter wants {want:,} paths, room for {room:,}; traced again", flush=True); del paths; room = int(want * 1.1) + 1000
    PATH_COUNT.append((want, room))
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a = np.asarray(a); nrx, ntx = len(rxw), len(txw)
    npol = 2 if POL == "VH" else 1                         # POL=VH: element 0 is V, element 1 is H, same rays for both
    a = a.reshape(nrx, npol, ntx, npol, -1)
    a = np.stack([a[:, q, :, q] for q in range(npol)], -2)  # co-pol only: (nrx, ntx, pol, path) = VV, HH
    tau = np.asarray(tau).reshape(nrx, ntx, -1)
    valid = np.asarray(paths.valid.numpy()).reshape(nrx, ntx, -1).astype(bool)
    inter = np.asarray(paths.interactions.numpy()).reshape(-1, nrx, ntx, tau.shape[-1])
    verts = np.asarray(paths.vertices.numpy()).reshape(-1, nrx, ntx, tau.shape[-1], 3)
    objects = np.asarray(paths.objects.numpy()).reshape(-1, nrx, ntx, tau.shape[-1])
    import seams                                            # seams inside a flat wall are not edges, since 2026-12-22 08:50; SEAMS=0 = as before
    a = seams.apply(a, inter, verts, objects, tau, valid, scene_xml, sc, list(objs))
    dtau = slab_delay(objects, inter, verts, np.asarray([p[:3] for p in txw], np.float32), idmap) / C0
    if HARD:                                       # metres of block crossed, as an imaginary delay
        blk = np.zeros(max(o.object_id for o in sc.objects.values()) + 2)
        for n, o in objs.items():
            blk[sc.get(n).object_id] = o["t"] if o["mat"] == "hollow_block" else 0.0
        through = np.where(inter == REFR, blk[np.clip(objects.astype(np.int64), 0, len(blk) - 1)], 0.0).sum(0)
        dtau = dtau - 1j * BLOCK_SLOPE / (2 * np.pi) * through
    H = np.zeros((nrx, ntx, npol, NF), np.complex64)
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
    n_paths = int(m.sum())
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
    pairs_H, pairs_tx, pairs_rx = [], [], []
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
        print(f"{case} window {wi} {pname} x={a:.1f}: tx {len(tw)} rx {len(rw)} paths {n} "
              f"elapsed {time.time() - t0:.0f} s", flush=True)
    out = os.path.join(DATA, f"walk_{case}{os.environ.get('TAG', '')}.npz")
    np.savez(out, H=(np.array(pairs_H) * ELEMENT_SCALE).astype(np.complex64), tx=np.array(pairs_tx, np.float32),
             rx=np.array(pairs_rx, np.float32), freqs=FREQS, depth=depth, s_fix=os.environ.get("S_FIX", "1"), edge_mix=os.environ.get("EDGE_MIX", "0"), joints=os.environ.get("JOINTS", "0"), rim_pairs=os.environ.get("RIM_PAIRS", "0"), **rim_marks(), rays=rays, paths_wanted=np.array(PATH_COUNT), element=ELEMENT, diffraction=DIFFRACTION, edge_fix=os.environ.get("EDGE_FIX", "1"), seams=os.environ.get("SEAMS", "1"), ray_share=f"{os.environ.get('RAY_SHARE', '1')} gamma {os.environ.get('RAY_GAMMA', '0')} pass {os.environ.get('RAY_PASS', '0.5')}", spec_table=SPEC_TABLE, window=WINDOW, seed=SEED, perturb=PERT, fb_db=FB_DB, hard=json.dumps(V.HARD_INFO))
    print(f"{case} done: {len(pairs_H)} pairs, {npth} paths, {time.time() - t0:.0f} s -> {out}", flush=True)


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    if sys.argv[1] == "speed":
        d, r = int(sys.argv[2]), int(sys.argv[3])
        run("A_bnd", depth=d, rays=r, only={5})
    elif sys.argv[1] == "run":
        run(sys.argv[2], depth=int(os.environ.get("DEPTH", 8)), rays=int(os.environ.get("RAYS", 20000)))
EOF_RD
cat > walk_hollow.py <<'EOF_RD'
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
DATA = os.path.join(ROOT, "data", "oneside")
F0, F1, NF = 1.6e9, 4.8e9, 401
FREQS = np.linspace(F0, F1, NF)
FC = 3.2e9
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


def rim_marks():
    """What was switched on, read from the module itself, for the scan file"""
    X = sys.modules.get("hollow_rims"); return dict(edge_tones=int(bool(X and X.H_ON[0])), hollow_rims=int(bool(X and X.ON[0])))


def run_split(scene_xml, objs, txw, rxw, depth, rays):
    """run_window for a scan: a few senders at a time, same result layout (receivers, senders, ...)."""
    import gc, drjit as dr; edge_tones_on()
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
    room = MAX_PATHS or int(rays) + 1000000
    while True:
        paths = PathSolver()(sc, max_depth=depth, samples_per_src=rays, los=False, specular_reflection=True,
                             refraction=True, diffuse_reflection=False, diffraction=DIFFRACTION, edge_diffraction=edge_diffraction and DIFFRACTION,
                             synthetic_array=True, seed=SEED, max_num_paths_per_src=room)
        want = int(np.max(np.array(SBCandidateGenerator._counted)))
        if want < room or os.environ.get("PATH_RETRY", "1") == "0": break
        print(f"path list full: a transmitter wants {want:,} paths, room for {room:,}; traced again", flush=True); del paths; room = int(want * 1.1) + 1000
    PATH_COUNT.append((want, room))
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a = np.asarray(a); nrx, ntx = len(rxw), len(txw)
    npol = 2 if POL == "VH" else 1                         # POL=VH: element 0 is V, element 1 is H, same rays for both
    a = a.reshape(nrx, npol, ntx, npol, -1)
    a = np.stack([a[:, q, :, q] for q in range(npol)], -2)  # co-pol only: (nrx, ntx, pol, path) = VV, HH
    tau = np.asarray(tau).reshape(nrx, ntx, -1)
    valid = np.asarray(paths.valid.numpy()).reshape(nrx, ntx, -1).astype(bool)
    inter = np.asarray(paths.interactions.numpy()).reshape(-1, nrx, ntx, tau.shape[-1])
    verts = np.asarray(paths.vertices.numpy()).reshape(-1, nrx, ntx, tau.shape[-1], 3)
    objects = np.asarray(paths.objects.numpy()).reshape(-1, nrx, ntx, tau.shape[-1])
    import seams                                            # seams inside a flat wall are not edges, since 2026-12-22 08:50; SEAMS=0 = as before
    a = seams.apply(a, inter, verts, objects, tau, valid, scene_xml, sc, list(objs))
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
EOF_RD
cat > joints.py <<'EOF_RD'
"""Where two different sheets meet in one plane (pane or shut door in a wall): one rim path with (T_b - T_a)(d1 + d2) + (R_a - R_b)(d3 + d4), inside the library's edge formula, at the true angle, both polarisations. Replaces the factor (R_a - R_b) / R_a of seams.py for these places; everything else in seams.py stays.
Adding both rims is wrong on the lit side (sim/lab/joint_check.py, 2D moment method). a is the stronger reflector; if the path came from the rim of b, the signs are turned so that the result is the same.
The neighbour is looked up per path (Planes of seams.py) and handed to the formula in si.dp_dv, which the library does not use: eps, sigma / (2 pi f eps0), thickness (minus = own sheet is the weaker one, 0 = air).
OFF by default: JOINTS=1 or switch(1). Needs EDGE_MIX=2. Import after edge_mix, s_fix, seam_rays."""
import inspect, os, textwrap, numpy as np
import drjit as dr, mitsuba as mi, edge_mix, seams
import sionna.rt.radio_materials.radio_material as _m, sionna.rt.path_solvers.field_calculator as _f, sionna.rt.path_solvers.path_solver as _p
ON = [False]; _S = {}; COUNT = dict(edge=0, joint=0, weak=0); C, FC = _m.RadioMaterial, _f.FieldCalculator


def table(sc):
    """Planes, sheet number per object id, material per sheet, R straight on: straight from the scene"""
    val = lambda v: round(float(np.asarray(v.numpy() if hasattr(v, "numpy") else v).ravel()[0]), 7); f = val(sc.frequency); P, sheets, own = [], {}, {}
    kept = _S.setdefault("rect", {})                          # flat faces per shape, kept by the shape's own points: a moved or new body is worked out again
    for o in sc.objects.values():
        m = o.radio_material; own[int(o.object_id)] = n = sheets.setdefault((val(m.relative_permittivity), val(m.conductivity), val(m.thickness)), len(sheets)); q = o.mi_mesh; v = np.array(q.vertex_positions_buffer()).reshape(-1, 3).astype(float); k = v.tobytes(); kept[k] = kept.get(k) or seams.rectangles(v, np.array(q.faces_buffer()).reshape(-1, 3)); P += [(*r, n) for r in kept[k]]
    t = CardPlanes(seams.Planes(P), own, np.array(list(sheets)), np.array([seams.reflection(*q, f) for q in sheets]), 2 * np.pi * f * 8.8541878128e-12)
    return t


class CardPlanes:
    """Planes.around of seams.py on the card, in double precision, so that the answers are the same number for number"""
    def __init__(s, G, own, mat, R, w):
        I, D = mi.Int32, dr.float64_array_t(mi.Float); s.D = D; s.ax = []
        for ax, (at, T) in G.ax.items():
            x = [t[0] for t in T]; y = [t[1] for t in T]; m = [t[2] for t in T]; cut = lambda L: np.r_[0, np.cumsum([v.size for v in L])[:-1]].astype(np.int32); num = lambda L: np.array([len(v) for v in L], np.int32)
            s.ax.append((ax, D(at), len(at), D(np.concatenate(x)), I(cut(x)), I(num(x)), D(np.concatenate(y)), I(cut(y)), I(num(y)), I(np.concatenate([v.ravel() for v in m]).astype(np.int32)), I(cut(m)), max(num(x).max(), num(y).max(), len(at))))
        ids = np.array(sorted(own)); s.ids = I(ids.astype(np.int32)); s.nid = len(ids); s.of = I(np.array([own[i] for i in ids], np.int32)); R = np.asarray(R); s.Rr, s.Ri = D(R.real.copy()), D(R.imag.copy()); s.mat = [mi.Float(v.astype(np.float32)) for v in (mat[:, 0], mat[:, 1] / w, mat[:, 2])]

    @staticmethod
    def find(v, off, n, p, most, right):
        """np.searchsorted inside the piece [off, off + n) of v, per point"""
        lo, hi = mi.Int32(0) + dr.zeros(mi.Int32, dr.width(p)), mi.Int32(n) + dr.zeros(mi.Int32, dr.width(p))
        for _ in range(int(np.ceil(np.log2(most + 1))) + 1):
            on = lo < hi; mid = (lo + hi) // 2; q = dr.gather(type(v), v, off + mid, on); up = on & ((q <= p) if right else (q < p)); lo = dr.select(up, mid + 1, lo); hi = dr.select(on & ~up, mid, hi)
        return lo

    def around(s, p):
        r = [dr.full(mi.Int32, -1, dr.width(p[0])) for _ in range(4)]
        for ax, at, na, x, ox, nx, y, oy, ny, m, om, most in s.ax:
            q = p[ax]; u, v = [p[k] for k in range(3) if k != ax]; i = dr.zeros(mi.Int32, dr.width(q))
            if na > 1: i = dr.clip(s.find(at, 0, na, q, most, False), 1, na - 1); i -= dr.select(q - dr.gather(s.D, at, i - 1) < dr.gather(s.D, at, i) - q, 1, 0)
            ok = dr.abs(q - dr.gather(s.D, at, i)) < seams.TOL; o1, n1, o2, n2, o3 = (dr.gather(mi.Int32, k, i) for k in (ox, nx, oy, ny, om)); X = [s.find(x, o1, n1, u + e, most, True) for e in (-seams.E, seams.E)]; Y = [s.find(y, o2, n2, v + e, most, True) for e in (-seams.E, seams.E)]
            g = [dr.gather(mi.Int32, m, o3 + a * (n2 + 1) + b, ok) for a in X for b in Y]; full = ok & (g[0] >= 0) & (g[1] >= 0) & (g[2] >= 0) & (g[3] >= 0)
            r = [dr.select(full, a, b) for a, b in zip(g, r)]
        return r


def neighbours(paths):
    P = _S["table"]; n, D = paths.buffer_size, paths.depth_dim_size; at = dr.compress(paths._interaction_types.array == 8); out = [dr.zeros(mi.Float, n) for _ in range(3)]
    if dr.width(at):
        p = [P.D(dr.gather(mi.Float, v.array, at)) for v in (paths.vertices_x, paths.vertices_y, paths.vertices_z)]; ids = mi.Int32(dr.gather(mi.UInt, paths._shapes.array, at)); k = P.find(P.ids, 0, P.nid, ids, P.nid, False); k = dr.minimum(k, P.nid - 1); s = dr.select(dr.gather(mi.Int32, P.ids, k) == ids, dr.gather(mi.Int32, P.of, k), -1)
        q = P.around(p); hit = (q[0] >= 0) & ((q[0] == s) | (q[1] == s) | (q[2] == s) | (q[3] == s)); R = lambda j: (dr.gather(P.D, P.Rr, j, hit), dr.gather(P.D, P.Ri, j, hit)); o = R(s); b = q[0]; far = dr.full(P.D, -1., dr.width(at))
        for c in q: z = R(c); d = dr.hypot(z[0] - o[0], z[1] - o[1]); more = hit & (d > far); far = dr.select(more, d, far); b = dr.select(more, c, b)
        z = R(b); weak = dr.hypot(*o) < dr.hypot(*z); i = mi.UInt(at) // D
        for c, (v, sign) in enumerate(zip(P.mat, (1, 1, -1))): w = dr.gather(mi.Float, v, b, hit); dr.scatter(out[c], dr.select(weak, sign * w, w), i, hit)
        COUNT["edge"] += dr.width(at)
        if COUNT.get("tell", 0): COUNT["joint"] += int(dr.count(hit)[0]); COUNT["weak"] += int(dr.count(hit & weak)[0])
    r = mi.Vector3f(*out); dr.eval(r); return r


def install():
    if _S.get("done"): return
    _S["done"] = True; t = inspect.getsource(_m).split("\n"); a = next(i for i, l in enumerate(t) if l.startswith("    def _diffraction_matrix(")); b = next(i for i in range(a + 2, len(t)) if t[i].startswith(("    def ", "    @"))); s = textwrap.dedent("\n".join(t[a:b]))
    more = [(q, r.replace("PASS", "1.")) for q, r in edge_mix.SWAP] + [("r_tm_n *= reduction", """r_tm_n *= reduction
    free_ = dr.dot(n0_local, nn_local) < -0.999; nb = si.dp_dv; has_ = free_ & (nb.z != 0.); eta_b = mi.Complex2f(dr.select(has_, nb.x, 1.), dr.select(has_, -nb.y, 0.))
    rb_te, rb_tm, tb_te, tb_tm = itu_coefficients_single_layer_slab(dr.abs(dr.dot(ki_local, n0_local)), eta_b, dr.select(has_, dr.abs(nb.z), 0.), wavelength)
    rb_te = dr.select(has_, rb_te, mi.Complex2f(0.)); rb_tm = dr.select(has_, rb_tm, mi.Complex2f(0.)); tb_te = dr.select(has_, tb_te, mi.Complex2f(1.)); tb_tm = dr.select(has_, tb_tm, mi.Complex2f(1.))
    lit_ = dr.dot(ki_local, n0_local) * dr.dot(ko_local, n0_local) < 0.; sg_s = dr.select(has_ & (nb.z < 0.) & lit_, -1., 1.); sg_r = dr.select(has_ & (nb.z < 0.) & ~lit_, -1., 1.)
    r_te_0 = (r_te_0 - rb_te) * sg_r; r_tm_0 = (r_tm_0 - rb_tm) * sg_r; r_te_n = (r_te_n - rb_te) * sg_r; r_tm_n = (r_tm_n - rb_tm) * sg_r""")]
    for q, r in more: assert s.count(q) == 1, f"edge formula changed: {q}"; s = s.replace(q, r)
    for q, r in (("1. - one_ * t_te_0.real", "sg_s * (tb_te.real - t_te_0.real)"), ("1. - one_ * t_tm_0.real", "sg_s * (tb_tm.real - t_tm_0.real)"), ("-one_ * t_te_0.imag", "sg_s * (tb_te.imag - t_te_0.imag)"), ("-one_ * t_tm_0.imag", "sg_s * (tb_tm.imag - t_tm_0.imag)")): assert s.count(q) == 1, q; s = s.replace(q, r)
    exec(compile(s, "joints", "exec"), _m.__dict__); C._joined = _m.__dict__.pop("_diffraction_matrix"); C._mixed_before = C._diffraction_matrix
    src = textwrap.dedent(inspect.getsource(getattr(FC, _S["name"]))); q = "si.dn_dv = si.to_local(wedges.nn)"; assert src.count(q) == 1
    pad = " " * (len([l for l in src.split("\n") if q in l][0]) - len([l for l in src.split("\n") if q in l][0].lstrip())); exec(compile(src.replace(q, q + "\n" + pad + "si.dp_dv = JOINT_[0]"), "joints_f", "exec"), _f.__dict__); return


def _name():
    return next(n for n, f in vars(FC).items() if inspect.isfunction(f) and "si.dn_dv = si.to_local(wedges.nn)" in inspect.getsource(f))


def switch(on):
    on = bool(on)
    if on and not _S.get("done"):
        _S["name"] = _name(); _S["plain"] = getattr(FC, _S["name"]); _f.__dict__["JOINT_"] = [None]; install(); _S["new"] = _f.__dict__.pop(_S["name"]); _S["ss"] = FC._diffraction_compute_s_s_prime; _S["solve"] = _p.PathSolver.__call__; _S["w"] = seams.weights
        def ss(self, paths, *a):                                 # called at every touch of the field loop with the same paths: look the neighbours up once per solve
            if _S.get("nb") is None or _S["nb_n"] != paths.buffer_size: _S["nb"], _S["nb_n"] = neighbours(paths), paths.buffer_size; COUNT["looked"] = COUNT.get("looked", 0) + 1
            COUNT["asked"] = COUNT.get("asked", 0) + 1; _f.JOINT_[0] = _S["nb"]; return _S["ss"](self, paths, *a)
        def solve(self, scene, *a, **k):
            _S["table"] = table(scene); _S["nb"] = None; r = _S["solve"](self, scene, *a, **k); _S["nb"] = None; _f.JOINT_[0] = None; return r
        def weights(G, R, sheet, points): w, weak = _S["w"](G, R, sheet, points); w[(w != 0) & (w != 1)] = 1 + 1e-9; return w, weak    # not exactly 1: seams.py still takes out the twin of the weaker sheet
        _S["on"] = (ss, solve, weights)
    if on: _S["mix"] = C._diffraction_matrix; C._diffraction_matrix = C._joined; setattr(FC, _S["name"], _S["new"]); FC._diffraction_compute_s_s_prime, _p.PathSolver.__call__, seams.weights = _S["on"]
    elif ON[0]: C._diffraction_matrix = _S["mix"]; setattr(FC, _S["name"], _S["plain"]); FC._diffraction_compute_s_s_prime, _p.PathSolver.__call__, seams.weights = _S["ss"], _S["solve"], _S["w"]
    ON[0] = on


if os.environ.get("JOINTS") == "1": switch(True)
EOF_RD
cat > hollow_rims.py <<'EOF_RD'
"""H_hollow at edges. hollow.py treats an edge as a reflection (strength times R hollow / R solid). An edge needs (Tb - Ta) S + (Ra - Rb) M with the values of its own sheet a and of the neighbour b in the same plane (air at a free rim), S = d1 + d2, M = d3 + d4 (half plane). Simulated.
Here every edge touch is multiplied by [(Tb' - Ta') S + (Ra' - Rb') M] / [(Tb - Ta) S + (Ra - Rb) M]: below as Sionna used it at 3.2 GHz (joints.py), above with the tables of hollow.py at every tone. S and M come from the path's points and stay at 3.2 GHz, as in H.
Written out per path the factor is c0 + c1 rTa(f) + c2 rRa(f) + c3 rTb(f) + c4 rRb(f), so the card only looks up tables. Near a zero of the lower part the factor is capped (CAP), counted in COUNT.
Approximate: a box corner is taken as one rim of the face found first; field upright or level as sent (POL), without the turns on the way; tables of block walls hold for the field along the wall, as in hollow.py.
CORNERS[0] = True: past the far corner of a box or of two walls the wave crosses two sheets, so Ta becomes Ta Tc there. This one also changes H at 3.2 GHz.
OFF by default: HOLLOW_RIMS=1 or switch(W, True), W = the walk module. Needs JOINTS=1, HOLLOW=1, card loop. With HOLLOW_TABLE=solid all ratios are 1 and the factor is 1."""
import inspect, os, textwrap, numpy as np
from scipy.special import fresnel
import hollow as Q, seams, villa as V                          # joints is imported later: walk.py must load its repairs in its own order
C0 = Q.C0; CAP = 30.; _H = {}; COUNT = dict(edges=0, joint=0, capped=0, no_face=0, small=0, corners=0, both=0, seconds=0.); CORNERS = [False]; ON = [False]; _S = {}; DELAY = [False]      # DELAY: solid table, but T of the own slab with walk.py's delay and loss slope at every tone (repair of H itself)


def F(x):
    s, c = fresnel(np.sqrt(2 * x / np.pi)); return 2j * np.sqrt(x) * np.exp(1j * x) * np.sqrt(np.pi / 2) * ((.5 - c) - 1j * (.5 - s))


def SM(phi, phip, kL):
    """d1 + d2 and d3 + d4 of a half plane (n = 2) without the common factor"""
    def two(b):
        o = 0
        for g in (1, -1): N = np.round((b + g * np.pi) / (4 * np.pi)); psi = (np.pi + g * b) / 4; psi = np.where(abs(np.sin(psi)) < 1e-6, psi + 1e-6, psi); o = o + F(kL * 2 * np.cos(2 * np.pi * N - b / 2) ** 2) / np.tan(psi)
        return o
    return two(phi - phip), two(phi + phip)


def slab(eps, sig_w, t, c, k):
    """Sionna's slab at one tone: r_te, r_tm, t_te, t_tm. c = cosine to the normal, sig_w = sigma / (w eps0)"""
    e = eps - 1j * sig_w; n = np.sqrt(e - 1 + c * c); q = np.exp(-1j * k * t * n); o = []
    for r in ((c - n) / (c + n), (e * c - n) / (e * c + n)): d = 1 - r * r * q * q; o.append((r * (1 - q * q) / d, (1 - r * r) * q / d))
    return o[0][0], o[1][0], o[0][1], o[1][1]


def tables(W, o, block, TT, solid, flat=0):
    """Places in TT of (ratio T, ratio R) for one sheet; the ratio of T is against the value at 3.2 GHz alone, because walk.py puts no slab delay on an edge"""
    f = W.FREQS; df = f - W.FC; key = ("rim", block, o["mat"], o["t"], o["eps"] if o["axis"] else None, solid, DELAY[0], None if solid else id(Q.ratios(W)), W.HARD, flat)
    if key not in _S:
        s = np.sin(np.radians(Q.ANG)); c = np.cos(np.radians(Q.ANG)); one = np.ones((len(Q.ANG), len(f)), np.complex64)
        if solid and DELAY[0]: _S[key] = (passage(W, o["t"], o["eps"], o["axis"], block).T.astype(np.complex64), one.copy())
        elif solid: _S[key] = (one, one)
        elif block: r = Q.ratios(W)[block]; i = np.argmin(abs(df)); R0, T0 = r[4], r[5]; _S[key] = ((r[3] / T0[i][None]).T.astype(np.complex64), r[0].T)
        elif not Q.OTHERS or not (o["mat"] in V.CUSTOM or o["mat"].startswith("itu_")): _S[key] = (one, one)
        else:
            r, t = Q.sheet(W, o, flat)
            if o["eps"] is not None and o["axis"] is not None: t = t * passage(W, o["t"], o["eps"], o["axis"], False)
            _S[key] = (t.T.astype(np.complex64), r.T)
    out = []
    for x in _S[key]:
        j = next((q for q in range(len(TT)) if TT[q] is x), None)
        if j is None: j = len(TT); TT.append(x)
        out.append(j)
    return out


def geometry(W, sc, objs, xml, n, a, inter, objects, verts, start):
    """All that does not depend on the tables: faces, angles, S, M, neighbours and the coefficients. Worked out once per window, used for H and H_hollow"""
    import joints; assert joints.ON[0], "hollow_rims needs JOINTS=1"
    kind = inter == 8; p = np.flatnonzero(kind.any(0)); d = kind[:, p].argmax(0)
    if not len(p): return None
    last = inter.shape[0]; e = np.arange(len(p)); on_ = inter[:, p] > 0; Y = verts[:, p].astype(float); v = Y[d, e]; before = np.where((d > 0)[:, None], Y[d - 1, e], start[p]); rx = _S["rx"][n[p]]; m = d + 1 < last; m[m] = on_[d[m] + 1, e[m]]; nxt = np.where(m[:, None], Y[np.minimum(d + 1, last - 1), e], rx)
    s1 = np.zeros(len(p)); s2 = np.zeros(len(p)); prev = start[p].astype(float)
    for q in range(last):
        on = on_[q]; w = Y[q]
        if not on.any(): break                                     # touches fill the slots from the front
        g = np.sqrt(((w - prev) ** 2).sum(1)); s1 += np.where(on & (q <= d), g, 0); s2 += np.where(on & (q > d), g, 0); prev = np.where(on[:, None], w, prev)
    s2 += np.linalg.norm(rx - prev, axis=1); ki = v - before; ko = nxt - v; ki /= np.linalg.norm(ki, axis=1, keepdims=True); ko /= np.linalg.norm(ko, axis=1, keepdims=True)
    names = {int(sc.get(k).object_id): k for k in objs}; G, Rn, own = seams.scene_planes(xml, sc, list(objs)); P = dict(seams._scene["P"]); w0 = 2 * np.pi * float(np.asarray(sc.frequency).ravel()[0]) * 8.8541878128e-12; mat = np.zeros((len(Rn), 3)); val = lambda x: float(np.asarray(x.numpy() if hasattr(x, "numpy") else x).ravel()[0])
    for k in {own[k]: k for k in objs}.values(): m = sc.get(k).radio_material; mat[own[k]] = val(m.relative_permittivity), val(m.conductivity), val(m.thickness)
    ids = objects[d, p].astype(np.int64); N, E, I = np.zeros((3, len(p), 3)); ok = np.zeros(len(p), bool); best = np.full(len(p), .006); N2, I2 = np.zeros((2, len(p), 3)); tie = np.zeros(len(p), bool)
    order = np.argsort(ids, kind="stable"); uid, first = np.unique(ids[order], return_index=True)
    for i, j in zip(uid, np.split(order, first[1:])):               # rim of the own sheet nearest to the edge point: outward side, direction of the edge, normal
        r = np.array(P[names[int(i)]], float).reshape(-1, 6)
        for ax in np.unique(r[:, 0]).astype(int):
            q = r[r[:, 0] == ax][:, 1:, None]; o = [x for x in range(3) if x != ax]; y = v[j]; off = abs(y[None, :, ax] - q[:, 0]); u, z = y[None, :, o[0]], y[None, :, o[1]]; inn = (off < .004) & (u > q[:, 1] - .004) & (u < q[:, 2] + .004) & (z > q[:, 3] - .004) & (z < q[:, 4] + .004)
            f_, k = np.nonzero(inn); u, z = y[k, o[0]], y[k, o[1]]; q = q[f_, :, 0]; far = np.stack([abs(u - q[:, 1]), abs(u - q[:, 2]), abs(z - q[:, 3]), abs(z - q[:, 4])]); g = far.argmin(0); far = far.min(0) + off[f_, k]      # only the few faces that hold the point
            w = np.lexsort((f_, far, k)); w = w[np.r_[True, np.diff(k[w]) > 0]] if len(w) else w; near = np.full(len(j), 9.); e = np.zeros(len(j), int); near[k[w]] = far[w]; e[k[w]] = g[w]; b = near < best[j] - 1e-4; t_ = ~b & ok[j] & (near < best[j] + 1e-3)
            for g in range(4): h = j[t_ & (e == g)]; N2[h] = I2[h] = 0; N2[h, ax] = 1; I2[h, o[g // 2]] = 1 - 2 * (g % 2); tie[h] = True          # the other face of a box on the same line
            for g in range(4): h = j[b & (e == g)]; N[h] = E[h] = I[h] = 0; N[h, ax] = 1; I[h, o[g // 2]] = 1 - 2 * (g % 2); E[h, o[1 - g // 2]] = 1; ok[h] = True
            best[j[b]] = near[b]
    COUNT["no_face"] += int((~ok).sum()); k_ = np.flatnonzero(ok); p, d, v, ki, ko, s1, s2, ids, N, E, I, N2, I2, tie = (x[k_] for x in (p, d, v, ki, ko, s1, s2, ids, N, E, I, N2, I2, tie))
    if not len(p): return None
    dot = lambda x, y: (x * y).sum(1); lit1, lit2 = dot(ki, I2) > 0, dot(ki, I) > 0; w = (tie & ~lit1 & lit2)[:, None]; N, N2, I, I2 = np.where(w, N2, N), np.where(w, N, N2), np.where(w, I2, I), np.where(w, I, I2); both = tie & lit1 & lit2      # a face is lit when the wave goes into the side where the other face is
    N *= -np.sign((ki * N).sum(1) + 1e-12)[:, None]; phip = np.arctan2(-dot(ki, N), -dot(ki, I)) % (2 * np.pi); phi = np.arctan2(dot(ko, N), dot(ko, I)) % (2 * np.pi); sb2 = np.maximum(1 - dot(ki, E) ** 2, 1e-6); k0 = 2 * np.pi * W.FC / C0; S, M = SM(phi, phip, k0 * s1 * s2 / (s1 + s2) * sb2)
    z = np.array([0, 0, 1.]); el = np.cross(ki, z); el /= np.linalg.norm(el, axis=1, keepdims=True) + 1e-9; el = np.cross(el, ki) if W.POL[0] == "V" else el
    te = np.cross(ki, N); q = np.linalg.norm(te, axis=1, keepdims=True); te = np.where(q > 1e-4, dot(el, te / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; soft = np.clip(dot(el, E) ** 2 / sb2, 0, 1); c = np.abs(dot(ki, N)); sh = 1 - 2 * soft
    sheet_of = np.zeros(len(ids), int); uid, w = np.unique(ids, return_inverse=True); sheet_of[:] = np.array([own[int(i)] for i in uid])[w]; q = G.around(v); jt = (q[:, 0] >= 0) & (q == sheet_of[:, None]).any(1); b_ = np.where(jt, q[np.arange(len(q)), np.abs(Rn[q] - Rn[sheet_of][:, None]).argmax(1)], -1); jt &= b_ != sheet_of; b_[~jt] = -1
    def RT(sh_): m_ = mat[sh_]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], c, k0); return te * r[2] + (1 - te) * r[3], sh * (te * -r[0] + (1 - te) * r[1])
    Ta, Ra = RT(sheet_of); Tb, Rb = RT(np.maximum(b_, 0)); Tb = np.where(jt, Tb, 1.); Rb = np.where(jt, Rb, 0.); weak = jt & (np.abs(Rn[sheet_of]) < np.abs(Rn[np.maximum(b_, 0)])); lit = dot(ko, N) > 0; S = np.where(weak & lit, -S, S); M = np.where(weak & ~lit, -M, M)
    low = (Tb - Ta) * S + (Ra - Rb) * M; size = (abs(Tb - Ta) * abs(S) + abs(Ra - Rb) * abs(M)); COUNT["small"] += int((abs(low) < .05 * size).sum()); A = np.stack([np.where(jt, 0, S), -Ta * S, Ra * M, np.where(jt, Tb * S, 0), -Rb * M]); tab = np.where(jt, b_, -1)
    if both.any():                                                 # both faces lit: rim_pairs.py has added the two rims, so the factor is for their sum; places 3 and 4 hold the second face
        h = np.flatnonzero(both); n2 = -N2[h] * np.sign(dot(ki[h], N2[h]) + 1e-12)[:, None]; f1 = np.arctan2(-dot(ki[h], n2), -dot(ki[h], I2[h])) % (2 * np.pi); f2 = np.arctan2(dot(ko[h], n2), dot(ko[h], I2[h])) % (2 * np.pi); S2, M2 = SM(f2, f1, (k0 * s1 * s2 / (s1 + s2) * sb2)[h]); x = np.cross(ki[h], n2); q = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(q > 1e-4, dot(el[h], x / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]
        m_ = mat[sheet_of[h]]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], np.abs(dot(ki[h], n2)), k0); T2 = w * r[2] + (1 - w) * r[3]; R2 = sh[h] * (w * -r[0] + (1 - w) * r[1]); A[0, h] += S2; A[3, h] = -T2 * S2; A[4, h] = R2 * M2; low[h] += (1 - T2) * S2 + R2 * M2; tab[h] = sheet_of[h]; COUNT["both"] += len(h)
    low = np.where(abs(low) < 1e-6 * size + 1e-12, 1e-6 * size + 1e-12, low); C = A / low
    # second face of a box or of a wall corner behind the own sheet: past the corner the wave crosses both (CORNERS)
    tc = np.full(len(p), -1); cc = np.abs(dot(ki, I))
    if CORNERS[0]:
        tc = np.where(~jt & (dot(ki, I) < -1e-3), cover(G, v - .01 * N, np.abs(I).argmax(1)), -1); m = tc >= 0
        if m.any():
            m_ = mat[tc[m]]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], cc[m], k0); x = np.cross(ki[m], I[m]); q = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(q > 1e-4, dot(el[m], x / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; Tc = np.zeros(len(p), complex); Tc[m] = w * r[2] + (1 - w) * r[3]; C = np.concatenate([C, (np.where(m, C[1] * Tc, 0))[None]]); C[1] = np.where(m, 0, C[1]); COUNT["corners"] += int(m.sum())
    if len(C) == 5: C = np.concatenate([C, np.zeros((1, len(p)), complex)])
    COUNT["edges"] += len(p); COUNT["joint"] += int(jt.sum()); _S["last"] = dict(p=p, d=d, S=S, M=M, low=low, s1=s1, s2=s2, sb=np.sqrt(sb2), jt=jt, C=C, soft=soft)
    return p, d, v, N, I, ids, (tab, both), tc, c, cc, C, names, own


def cover(G, p, axis):
    """Sheet number of the plane of this axis that holds the point, -1 where there is none"""
    r = np.full(len(p), -1)
    for ax, (at, T) in G.ax.items():
        j = np.flatnonzero(axis == ax)
        if not len(j): continue
        x = p[j, ax]; i = np.abs(x[:, None] - at[None]).argmin(1); ok = np.abs(x - at[i]) < seams.TOL; u = np.delete(p[j], ax, 1)
        for k in np.unique(i[ok]): g = ok & (i == k); a, b, m = T[k]; r[j[g]] = m[np.searchsorted(a, u[g, 0], "right"), np.searchsorted(b, u[g, 1], "right")]
    return r


def factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT):
    """depth of the edge, path numbers, table places (5, edge), angles to the own and to the second face, coefficients (6, edge)"""
    key = (len(n), inter.shape, int(n[0]) if len(n) else 0, int(n[-1]) if len(n) else 0, W.POL, CORNERS[0])
    if _S.get("geo_key") != key: _S["geo"] = geometry(W, sc, objs, xml, n, a, inter, objects, verts, start); _S["geo_key"] = key      # emptied when a new window starts
    if _S["geo"] is None: return None
    p, d, v, N, I, ids, (b_, both), tc, c, cc, C, names, own = _S["geo"]
    # tables: own sheet by object, neighbour by one object of that sheet; block walls by group and place, as in hollow.py
    solid = Q.MODE == "solid"; D = V.OUT["depth"] if V.OUT else max(w["at"] for w in V.WALLS if w["name"] == "back"); home = (v[:, 0] > -.05) & (v[:, 0] < 15.05) & (v[:, 1] > -.05) & (v[:, 1] < D + .05); T = np.zeros((5, len(p)), int); rep = {}; level = (np.abs(N[:, 2]) > .5).astype(int); lev2 = (np.abs(I[:, 2]) > .5).astype(int)
    for i, k in names.items(): rep.setdefault(own[i], k)
    for z_, who, lv in ((0, ids, level), (2, b_, np.where(both, lev2, level)), (4, tc, lev2)):      # one look-up per sheet, place and position, not per path
        g = np.flatnonzero(who >= 0)
        if not len(g): continue
        u, w = np.unique(who[g] * 4 + 2 * home[g] + lv[g], return_inverse=True); q = []
        for x in u: k = names[int(x // 4)] if z_ == 0 else rep[int(x // 4)]; o = objs[k]; t = o.get("grp") or "in"; q.append(tables(W, o, (("nb" if t == "out" and not (x & 2) else t) if o["mat"] == "hollow_block" else None), TT, solid, int(x & 1)))
        T[z_:min(z_ + 2, 5), g] = np.array(q).T[:5 - z_, w]
    ang = lambda x: np.degrees(np.arccos(np.clip(x, 0, 1))); return p, d, T, (ang(c), ang(cc), ang(np.where(both, cc, c))), C


def rim(got, N, TT):
    """What the card loop needs per path: edge or not, angle place and weight, tables, coefficients, second angle"""
    R = [np.full(N, -1), np.zeros(N, int), np.zeros(N, np.float32), np.zeros((5, N), int), np.zeros((6, N), complex), None]
    if got:
        p, d, T, (an, a2, a3), C = got; put = lambda x: np.clip(x / (Q.ANG[1] - Q.ANG[0]), 0, len(Q.ANG) - 1.001); x = put(an); R[0][p] = d; R[1][p] = x.astype(int); R[2][p] = x - x.astype(int); R[3][:, p] = T; R[4][:, p] = C; y3 = put(a3); mid = sum(C[h + 1] * TT_at(TT, T[h], x if h < 2 else y3) for h in range(4)) + C[0]; R.append((np.zeros(N, int), np.zeros(N, np.float32))); R[6][0][p] = y3.astype(int); R[6][1][p] = y3 - y3.astype(int)
        if np.abs(C[5]).any(): y = put(a2); i2, w2 = np.zeros(N, int), np.zeros(N, np.float32); i2[p] = y.astype(int); w2[p] = y - y.astype(int); R[5] = (i2, w2); mid = mid + C[5] * TT_at(TT, T[0], x) * TT_at(TT, T[4], y)
        COUNT["capped"] += int((abs(mid) > CAP).sum())
    return R


def hook(W):
    """One wrapper round run_window, put in once and never taken out: keeps the places of senders and receivers per pair and empties the kept geometry. So switch and switch_H work in any order"""
    if getattr(W.run_window, "_rims", False): return
    old = W.run_window
    def window(xml, objs, txw, rxw, *k, **o):
        t, r = (np.array([q[:3] for q in x], float) for x in (txw, rxw)); same = np.array([q[3] for q in rxw])[:, None] == np.array([q[3] for q in txw])[None]; i, j = np.nonzero((abs(r[:, None, 0] - t[None, :, 0]) <= W.PANEL_W) & same); _S["rx"] = r[i]; _S["geo_key"] = _S["sc"] = None; _H.update(tx=t[j], xml=xml); return old(xml, objs, txw, rxw, *k, **o)
    window._rims = True; W.run_window = window; seams.scene_planes = kept_planes


def switch(W, on=True):
    if on and "card" not in _S:
        s = inspect.getsource(Q.card); q = "        dr.eval(re, im_)\n"; assert s.count(q) == 1
        s = s.replace(q, """        if (RIM[0][c] >= 0).any():                                      # edges: c0 + sum of c * table
            on = g(RIM[0][c], I, np.int32) >= 0; y = g(RIM[2][c]); i_ = g(RIM[1][c], U, np.uint32); r = g(RIM[4][0, c].real); z = g(RIM[4][0, c].imag)
            i3 = g(RIM[6][0][c], U, np.uint32); y3 = g(RIM[6][1][c])
            for h in range(4):
                w_ = y if h < 2 else y3; j = (g(RIM[3][h, c], U, np.uint32) * na + (i_ if h < 2 else i3)) * nf + f; x1 = dr.lerp(dr.gather(F, tr, j, on), dr.gather(F, tr, j + nf, on), w_); x2 = dr.lerp(dr.gather(F, ti, j, on), dr.gather(F, ti, j + nf, on), w_); c1, c2 = g(RIM[4][h + 1, c].real), g(RIM[4][h + 1, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            if RIM[5] is not None:
                y2 = g(RIM[5][1][c]); i2 = g(RIM[5][0][c], U, np.uint32); look = lambda t, i, w: [dr.lerp(dr.gather(F, q_, (g(t, U, np.uint32) * na + i) * nf + f, on), dr.gather(F, q_, (g(t, U, np.uint32) * na + i) * nf + f + nf, on), w) for q_ in (tr, ti)]
                a1, a2 = look(RIM[3][0, c], i_, y); b1, b2 = look(RIM[3][4, c], i2, y2); x1, x2 = a1 * b1 - a2 * b2, a1 * b2 + a2 * b1; c1, c2 = g(RIM[4][5, c].real), g(RIM[4][5, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            big = dr.sqrt(r * r + z * z); cut = dr.minimum(1., CAP_ / dr.maximum(big, 1e-9)); r *= cut; z *= cut; re, im_ = dr.select(on, re * r - im_ * z, re), dr.select(on, re * z + im_ * r, im_)
""" + q); g = dict(vars(Q)); g.update(CAP_=CAP); exec(compile(s, "hollow_rims", "exec"), g); _S.update(card=g["card"], g=g, plain=Q.card, sums=Q.sums)
        def sums(*k): _S["args"] = k; return _S["sums"](*k)
        def card(a, tau, df, ev, i0, w1, TT, who, pairs, **o):
            import time; t0 = time.time(); W_, sc, objs, xml, n, _, _, inter, objects, verts, start = _S["args"]; N = len(tau); got = factors(W_, sc, objs, xml, n, a, inter, objects, verts, start, TT)
            RIM = rim(got, N, TT)
            if got: ev = ev.copy(); ev[got[1], got[0]] = -1
            _S["g"]["RIM"] = RIM; COUNT["seconds"] += time.time() - t0; return _S["card"](a, tau, df, ev, i0, w1, TT, who, pairs, **o)
        _S["new"] = (card, sums)
    if "card" in _S: Q.card, Q.sums = _S["new"] if on else (_S["plain"], _S["sums"]); hook(W)
    ON[0] = bool(on)


def kept_planes(xml, sc, names, _f=seams.scene_planes):
    """seams.scene_planes reads every material from the card; once per scene is enough, seams.py and this file ask for the same"""
    if _S.get("sc") is not sc or _S.get("sc_key") != (xml, len(names)): _S["planes"] = _f(xml, sc, names); _S["sc"], _S["sc_key"] = sc, (xml, len(names))
    return _S["planes"]


def TT_at(TT, t, x):
    """Table value at the middle tone and the nearest angle, for counting only"""
    o = np.zeros(len(t), complex)
    for q in np.unique(t): m = t == q; o[m] = TT[q][np.round(x[m]).astype(int), TT[q].shape[1] // 2]
    return o


def passage(W, t, eps, axis, block):
    """What walk.py itself puts on a wave through this sheet at every tone, against 3.2 GHz: (tone, angle). Asks walk.slab_delay and reads BLOCK_SLOPE, so both stay defined there only"""
    f = W.FREQS; df = (f - W.FC)[:, None]; x = np.zeros(len(Q.ANG))
    if eps is not None and axis is not None:
        a = np.radians(Q.ANG); v = np.zeros((1, 1, 1, len(a), 3), np.float32); v[..., 0] = np.cos(a); v[..., 1] = np.sin(a); one = np.ones((1, 1, 1, len(a)), int); x = np.asarray(W.slab_delay(one, one * W.REFR, v, np.zeros((1, 3), np.float32), {1: (t, eps, 0)})).ravel()
    return np.exp(-2j * np.pi * df * x / C0) * (np.exp(-W.BLOCK_SLOPE * df * t) if block and W.HARD else 1.)


def edge_tones(a, tau, FREQS, FC, n, tone_sums):
    """fast_sum.tone_sums with the right passage term at every edge: H itself. At FC nothing changes"""
    import time; t0 = time.time(); W, sc, objs, xml = (_H[k] for k in ("W", "sc", "objs", "xml")); inter, objects, verts, start = _H["paths"]; TT = []; mode = (Q.MODE, DELAY[0]); Q.MODE, DELAY[0] = "solid", True
    assert len(W.POL) == 1, "edge_tones: one polarisation at a time"
    try: got = factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT)
    finally: Q.MODE, DELAY[0] = mode
    if not got: return tone_sums(n, a, tau, FREQS, FC)
    p = got[0]; b = a.copy(); b[p] = 0; u, h = tone_sums(n, b, tau, FREQS, FC); o = np.argsort(p, kind="stable"); p = p[o]; who, back = np.unique(n[p], return_inverse=True); g = (np.arange(len(p)), got[1][o], got[2][:, o], tuple(x[o] for x in got[3]), got[4][:, o])
    _S["g"]["RIM"] = rim(g, len(p), TT); e = _S["card"](a[p], tau[p], FREQS - FC, np.full((1, len(p)), -1), np.zeros((1, len(p)), int), np.zeros((1, len(p)), np.float32), TT, back, len(who)); h = np.array(h); h[np.searchsorted(u, who)] += e; COUNT["seconds"] += time.time() - t0; return u, h


def switch_H(W, on=True):
    """Hooks into walk.run_window without a change of its text: EDGE_TONES. W = the walk module"""
    import fast_sum
    if on and "new" not in _H:
        if "card" not in _S: switch(W, True); switch(W, False)
        _H.update(W=W, keep=fast_sum.keep_first, sums=fast_sum.tone_sums, mat=W.materials)
        def mat(sc, objs): _H.update(sc=sc, objs=objs); return _H["mat"](sc, objs)
        def keep(n, tau, inter, objects, verts, *k): q = _H["keep"](n, tau, inter, objects, verts, *k); _H["paths"] = inter[:, q], objects[:, q], verts[:, q], _H["tx"][n[q]]; return q
        def sums(n, a, tau, f, fc, *k): return edge_tones(a, tau, f, fc, n, _H["sums"])
        _H["new"] = keep, sums, mat
    if "new" in _H:
        fast_sum.keep_first, fast_sum.tone_sums, W.materials = _H["new"] if on else (_H["keep"], _H["sums"], _H["mat"])
        hook(W)
    H_ON[0] = bool(on)


H_ON = [False]
EOF_RD
cat > hollow.py <<'EOF_RD'
"""A second answer from the same rays: H_hollow, the house with hollow blocks in place of even slabs. Simulated. Switched on with HOLLOW=1, needs FAST=1.
Each time a path meets a block wall (reflection, edge, passage), its strength is multiplied by table(tone, angle) / what the simulator used there. Four blocks per villa, drawn with a seed: outer walls, garden walls, inner walls, neighbours.
Table: sim/lab/block_shape.py, shells, webs, cavities and plaster solved in full, field along the webs, wave at an angle in the horizontal plane. Loss: the solver meets Stone's dry block (NISTIR 6055) within 1.5 dB with his geometry; the drawn blocks (60 to 65 % concrete) are 1.4 dB darker than his on average, 3.4 dB at 3.2 GHz (sim/lab/block_drawn.py); outside walls then get this villa's damp on top.
Left out: the beams a hollow block sends sideways (webs further apart than a wavelength), climbing waves (only the true angle to the wall counts), the change of the block pattern along the wall. An edge is treated as a reflection.
Every other sheet (doors, glass, wood, concrete, ceilings, slabs, furniture, bodies) gets its own reflection and passage at every tone from the slab formula, in place of the value at 3.2 GHz that the simulator uses, at the path's angle to the face it hit (field along the wall for upright faces, in the plane of incidence for level ones; straight on where no flat face is found). Materials of V.CUSTOM keep one conductivity over the band, ITU materials follow ITU-R P.2040. HOLLOW_OTHERS=0 leaves these sheets as in H.
HOLLOW_TABLE=solid uses the simulator's own slab as the table (H_hollow must equal H); =slab solves an even slab with the full solver."""
import os, sys, numpy as np, villa as V
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import block_shape as B
C0 = 299792458.0; ANG = np.arange(0, 81, 2.); MODE = os.environ.get("HOLLOW_TABLE", "hollow"); CARD = os.environ.get("HOLLOW_CARD", "1") != "0"; OTHERS = os.environ.get("HOLLOW_OTHERS", "1") != "0"; _T = {}; COUNT = dict(seconds=0.0, paths=0); KINDS = ("out", "bnd", "in", "nb"); _S = {}
RANGE = dict(share=(.60, .65), eps=(5.2, 6.5), loss=(.045, .07), plaster_eps=(3.5, 5.), plaster=(.010, .020), shell20=(.028, .042), period20=(.13, .20), shell10=(.020, .028), period10=(.13, .20))


def slab(eps, sig, d, f, fc, ang):
    """The simulator's slab: reflection and passage as at fc (Sionna), field along the wall. Shapes (tone, angle)"""
    e = eps - 1j * sig / (2 * np.pi * fc * 8.8541878128e-12); s = np.sin(np.radians(ang)); c = np.cos(np.radians(ang)); n = np.sqrt(e - s ** 2); r = (c - n) / (c + n); q = np.exp(-2j * np.pi * fc / C0 * d * n); R, T = r * (1 - q * q) / (1 - r * r * q * q), (1 - r * r) * q / (1 - r * r * q * q); return np.tile(R, (len(f), 1)), np.tile(T, (len(f), 1))


def draw(kind, villa, damp):
    """One block: list of layers and the period of the webs, with the numbers drawn"""
    r = np.random.default_rng([31, KINDS.index(kind), sum(ord(c) * 131 ** i for i, c in enumerate(villa))]); u = lambda k: float(r.uniform(*RANGE[k])); z = "10" if kind == "in" else "20"
    p = dict(kind=kind, t=.10 if kind == "in" else .20, eps=u("eps"), loss=u("loss"), plaster_eps=u("plaster_eps"), plaster=u("plaster"), shell=u("shell" + z), share=u("share"), period=u("period" + z), extra=0.)
    a = 2 * p["shell"] / p["t"]; p["web"] = (p["share"] - a) / (1 - a) * p["period"]      # webs as wide as the share of concrete asks for (a UAE maker lists 1,375 kg/m3 for a 20 cm hollow block)
    def L(x): return B.hollow(p["shell"], p["web"], p["period"], p["plaster"], B.eps(p["eps"], p["loss"] + x), B.eps(p["plaster_eps"], .03 + x), p["t"])
    lev = lambda x: np.mean([20 * np.log10(abs(B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L(x)], f, p["period"], N=6)[1])) for f in np.arange(1.6e9, 4.81e9, .1e9)])
    if damp and kind != "in":
        lo, hi, l0 = 0., .5, lev(0.)
        for _ in range(12): m = (lo + hi) / 2; lo, hi = (m, hi) if l0 - lev(m) < damp else (lo, m)
        p["extra"] = lo
    return L(p["extra"]), p


def ratios(W):
    """kind -> (reflection, passage) ratio, each (tone, angle); W = the walk module"""
    villa = os.environ["VILLA"].split("_")[0]; key = (villa, MODE)
    if key in _T: return _T[key]
    f, fc = W.FREQS, W.FC; file = os.path.join(W.DATA, f"hollow_{villa}_{MODE}.npz"); same = repr((RANGE, V.HB_SIG, V.EPSF, V.HARD_INFO.get('damp_db'), len(f), len(ANG), W.BLOCK_SLOPE)); import json
    if os.path.exists(file):                                        # solved once per villa, 50 s
        z = np.load(file)
        if str(z["same"]) == same: _T[key] = {k: tuple(z[f"{k}{i}"] for i in range(6)) for k in KINDS}; _T["info"] = json.loads(str(z["info"])); return _T[key]
    f2 = f[::2] if len(f) % 2 else f; out, info = {}, dict(range=RANGE)      # the range goes into the scan file: scans without "range" have the older, lighter blocks
    for k in KINDS:
        g = "out" if k == "nb" else k; t = .10 if k == "in" else .20; es, sg = V.HB_EPS * V.EPSF.get(g, 1.) * W.PERT[2], V.HB_SIG.get(g, V.hb_sigma(fc)); R0, T0 = slab(es, sg, t, f, fc, ANG)
        c, s = np.cos(np.radians(ANG)), np.sin(np.radians(ANG)); x = t * (np.sqrt(np.maximum(es - s ** 2, 1e-6)) - c); T0 = T0 * np.exp(-2j * np.pi * (f - fc)[:, None] * (x / C0 - 1j * W.BLOCK_SLOPE / (2 * np.pi) * t))      # delay and loss as walk.py puts them on
        if MODE == "solid": R, T = slab(es, sg, t, f, fc, ANG)[0], T0
        else:
            if MODE == "slab": L, per, tt = [(t, [(1., lambda q: es + 1j * sg * (V.hb_sigma(q) / V.hb_sigma(fc)) / (2 * np.pi * q * B.E0))])], .2, t
            else: L, info[k] = draw(k, villa, V.HARD_INFO.get("damp_db", 0.)); per = info[k]["period"]; tt = t + 2 * info[k]["plaster"]
            v = np.array([[B.layers([(d, [(w, e(q)) for w, e in cc]) for d, cc in L], q, per, a, N=6 if MODE != "slab" else 1) for a in ANG] for q in f2]).conj(); v[..., 1] *= np.exp(2j * np.pi * (f2 - fc)[:, None] * tt * c / C0)      # the way through the air is in the path already
            v = np.stack([[np.interp(f, f2, v[:, a, q].real) + 1j * np.interp(f, f2, v[:, a, q].imag) for a in range(len(ANG))] for q in (0, 1)]); R, T = v[0].T, v[1].T
        out[k] = ((R / R0).astype(np.complex64), (T / T0).astype(np.complex64), R, T, R0, T0)
    tmp = f"{file}.{os.getpid()}.tmp.npz"; np.savez(tmp, same=same, info=json.dumps(info), **{f"{k}{i}": x for k, v in out.items() for i, x in enumerate(v)}); os.replace(tmp, file)
    _T[key] = out; _T["info"] = info; return out


def sheet(W, o, level):
    """Ratios of one ordinary sheet, (tone, angle): right at every tone / as the simulator has it"""
    from sionna.rt.radio_materials.itu import ITU_MATERIALS_PROPERTIES as I
    f, fc, m, t = W.FREQS, W.FC, o["mat"], o["t"]
    if m in V.CUSTOM: e, g = V.CUSTOM[m][0] + 0 * f, V.CUSTOM[m][1] + 0 * f; e0, g0 = V.CUSTOM[m][:2]
    else: a, b, c, d = next(v for (lo, hi), v in I[m.replace("itu_", "")].items() if lo <= 1.6 and hi >= 4.8 or m == "itu_metal"); q = lambda x: (a * x ** b, c * x ** d); e, g = q(f / 1e9); e0, g0 = q(fc / 1e9)
    s, c_ = np.sin(np.radians(ANG)), np.cos(np.radians(ANG))
    def RT(e, g, x):
        z = (e - 1j * g / (2 * np.pi * x * 8.8541878128e-12))[:, None]; n = np.sqrt(z - s ** 2); r = (z * c_ - n) / (z * c_ + n) if level else (c_ - n) / (c_ + n); q = np.exp(-2j * np.pi * x[:, None] / C0 * t * n); k = 1 - r * r * q * q; return r * (1 - q * q) / k, (1 - r * r) * q / k
    R, T = RT(e, g, f); R0, T0 = RT(np.array([e0]), np.array([g0]), np.array([fc])); k = 2j * np.pi * (f - fc)[:, None] / C0; T = T * np.exp(k * t * c_)
    if o["eps"] is not None and o["axis"] is not None: T0 = T0 * np.exp(-k * t * (np.sqrt(np.maximum(o["eps"] - s ** 2, 1e-6)) - c_))       # walk.slab_delay puts this one on
    lim = lambda v: v * np.minimum(1, 30 / np.maximum(abs(v), 1e-9)); ok = abs(T0) > 1e-6; return lim(R / R0).astype(np.complex64), lim(np.where(ok, T / np.where(ok, T0, 1), 1)).astype(np.complex64)


def card(a, tau, df, ev, i0, w1, TT, who, pairs, block=16384):
    """The loop of sums() on the graphics card (or on Dr.Jit's processor version), single precision, small blocks so that it needs under 1 GB"""
    import drjit as dr, mitsuba as mi
    F, U, I = mi.Float, mi.UInt32, mi.Int32; nf, na = len(df), len(ANG); tab = np.stack(TT).astype(np.complex64); tr, ti = F(tab.real.ravel().copy()), F(tab.imag.ravel().copy()); step = df[1] - df[0]; res = np.zeros((pairs, a.shape[1], nf), np.complex128)
    for b in range(0, len(tau), block):
        c = slice(b, b + block); m = len(tau[c]); w0 = who[c]; lo = int(w0[0]); np_ = int(w0[-1]) - lo + 1; k = dr.arange(U, m * nf); p = k // nf; f = k - p * nf
        turn = tau[c].real * step; turn = turn - np.round(turn); t0 = tau[c].real * df[0]; t0 = t0 - np.round(t0)                                    # whole turns taken out in double precision
        g = lambda v, T=F, d=np.float32: dr.gather(T, T(np.ascontiguousarray(v).astype(d)), p)
        x = dr.fma(g(turn), F(f), g(t0)); x = -2 * dr.pi * (x - dr.round(x)); s, co = dr.sincos(x); im = np.imag(tau[c]) if np.iscomplexobj(tau) else np.zeros(m); amp = dr.exp(dr.fma(g(2 * np.pi * im * step), F(f), g(2 * np.pi * im * df[0]))); re, im_ = co * amp, s * amp
        for d in range(ev.shape[0]):
            if not (ev[d, c] >= 0).any(): continue
            q = g(ev[d, c], I, np.int32); on = q >= 0; j = (U(dr.maximum(q, 0)) * na + g(i0[d, c], U, np.uint32)) * nf + f; y = g(w1[d, c]); r = dr.lerp(dr.gather(F, tr, j, on), dr.gather(F, tr, j + nf, on), y); z = dr.lerp(dr.gather(F, ti, j, on), dr.gather(F, ti, j + nf, on), y); re, im_ = dr.select(on, re * r - im_ * z, re), dr.select(on, re * z + im_ * r, im_)
        dr.eval(re, im_)
        for pol in range(a.shape[1]):
            ar, ai = g(a[c, pol].real), g(a[c, pol].imag); o1, o2 = dr.zeros(F, np_ * nf), dr.zeros(F, np_ * nf); at = g(w0 - lo, U, np.uint32) * nf + f
            dr.scatter_reduce(dr.ReduceOp.Add, o1, re * ar - im_ * ai, at); dr.scatter_reduce(dr.ReduceOp.Add, o2, re * ai + im_ * ar, at); dr.eval(o1, o2); res[lo:lo + np_, pol] += (o1.numpy() + 1j * o2.numpy()).reshape(np_, nf)
    return res


def others(W, sc, objs, xml, inter, objects, verts, start, ev, an, TT):
    """Add tables and angles for all sheets that are not block walls"""
    import seams
    names = {int(sc.get(k).object_id): k for k, o in objs.items() if o["mat"] != "hollow_block"}; prev = start.astype(float)
    if _S.get("xml") != xml: _S.clear(); _S["xml"] = xml
    for d in range(inter.shape[0]):
        on = inter[d] > 0; v = verts[d]; u = v - prev; u = np.abs(u) / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-12)
        for i in np.unique(objects[d][on]):
            if int(i) not in names: continue
            k = names[int(i)]; o = objs[k]; m = np.flatnonzero(on & (objects[d] == i))
            if k not in _S: r = seams.rectangles(*seams.read_ply(os.path.join(os.path.dirname(xml), "meshes", k + ".ply"))); _S[k] = np.array(r, float).reshape(-1, 6)
            F = _S[k]; ax = np.full(len(m), -1); best = np.full(len(m), .01)
            for a_, at, u0, u1, v0, v1 in F:                         # nearest flat face that holds the point
                w = np.delete(v[m], int(a_), 1); far = np.maximum.reduce([abs(v[m, int(a_)] - at), u0 - w[:, 0], w[:, 0] - u1, v0 - w[:, 1], w[:, 1] - v1]); b = far < best; ax[b] = int(a_); best[b] = far[b]
            c = np.where(ax < 0, 1., u[m, np.maximum(ax, 0)])
            if o["mat"] in V.CUSTOM or o["mat"].startswith("itu_"):
                for level in (0, 1):
                    key = (o["mat"], o["t"], o["eps"] if o["axis"] else None, level); w = m[(ax == 2) == bool(level)]
                    if not len(w): continue
                    if key not in _S: _S[key] = [x.T for x in sheet(W, o, level)]
                    j = next((q for q in range(8, len(TT), 2) if TT[q] is _S[key][0]), None)
                    if j is None: j = len(TT); TT += _S[key]
                    ev[d, w] = j + (inter[d, w] == W.REFR)
            an[d, m] = np.degrees(np.arccos(np.clip(c, 0, 1)))
        prev = np.where(on[:, None], v, prev)


def sums(W, sc, objs, xml, n, a, tau, inter, objects, verts, start):
    """As fast_sum.tone_sums, with the ratios put on. inter, objects (depth, path), verts (depth, path, 3) in the house, start (path, 3): the sender"""
    import time; t0 = time.time(); Q = ratios(W); f = W.FREQS; D = V.OUT["depth"] if V.OUT else max(w["at"] for w in V.WALLS if w["name"] == "back"); w_ = {}
    for k, o in objs.items():
        if o["mat"] == "hollow_block": w_[int(sc.get(k).object_id)] = (o.get("grp") or "in", 0 if o["axis"] == "y" else 1)      # axis y = wall along y, so it faces x
    ids = np.array(sorted(w_)); gr = np.array([("out", "bnd", "in").index(w_[i][0]) for i in ids]); face = np.array([w_[i][1] for i in ids]); num = np.full(len(n), -1); prev = start.astype(float); ev = np.full((inter.shape[0], len(n)), -1, int); an = np.zeros((inter.shape[0], len(n)))
    for d in range(inter.shape[0]):
        on = inter[d] > 0; u = verts[d] - prev; j = np.clip(np.searchsorted(ids, objects[d].astype(np.int64)), 0, len(ids) - 1); hit = on & (ids[j] == objects[d]); v = verts[d]
        home = (v[:, 0] > -.05) & (v[:, 0] < 15.05) & (v[:, 1] > -.05) & (v[:, 1] < D + .05); g = np.where((gr[j] == 0) & ~home, 3, gr[j]); back = inter[d] != W.REFR; ev[d] = np.where(hit, 2 * g + ~back, -1)
        an[d] = np.degrees(np.arccos(np.clip(np.abs(u[np.arange(len(n)), face[j]]) / (np.linalg.norm(u, axis=1) + 1e-12), 0, 1))); prev = np.where(on[:, None], v, prev)
    TT = [Q[k][q].T for k in KINDS for q in (0, 1)]
    if OTHERS and MODE != "solid": others(W, sc, objs, xml, inter, objects, verts, start, ev, an, TT)
    u_, s = np.unique(n, return_index=True); e = np.r_[s[1:], len(n)]; out = np.zeros((len(u_), a.shape[1], len(f)), np.complex128); df = f - W.FC
    e_ = ev[ev >= 0]; k_ = COUNT.setdefault("events", {}); hit_ = int((inter > 0).sum()); k_["block walls"] = k_.get("block walls", 0) + int((e_ < 8).sum()); k_["other sheets"] = k_.get("other sheets", 0) + int((e_ >= 8).sum()); k_["left as in H"] = k_.get("left as in H", 0) + hit_ - len(e_)
    x = np.clip(an / (ANG[1] - ANG[0]), 0, len(ANG) - 1.001); i0 = x.astype(int); w1 = (x - i0).astype(np.float32); who = np.repeat(np.arange(len(u_)), e - s)
    if CARD: out = card(a, tau, df, ev, i0, w1, TT, who, len(u_)); COUNT["seconds"] += time.time() - t0; COUNT["paths"] += len(n); return u_, out
    for b in range(0, len(n), 2000):
        c = slice(b, b + 2000); P = np.exp(-2j * np.pi * tau[c][:, None] * df).astype(np.complex128)
        for d in range(inter.shape[0]):
            for q in np.unique(ev[d, c]):
                if q >= 0: m = np.flatnonzero(ev[d, c] == q); y = w1[d, c][m, None]; P[m] *= TT[q][i0[d, c][m]] * (1 - y) + TT[q][i0[d, c][m] + 1] * y
        w0 = who[c]; st = np.flatnonzero(np.r_[True, np.diff(w0) > 0])
        for pol in range(a.shape[1]): out[w0[st], pol] += np.add.reduceat(P * a[c, pol, None], st, axis=0)
    COUNT["seconds"] += time.time() - t0; COUNT["paths"] += len(n); return u_, out
EOF_RD
cat > lab/around_hollow.py <<'EOF_RD'
"""Walk along the west, east and back of the house as well as the street. Everything is simulated.
trace <side>: the over-the-wall pass of night.sh (1.8 m from the wall, rows 2.0/2.3 and 2.55/2.8), moved to another side. Plot walls
  stand 2.0 m from the house on all sides, as high as the garden wall in front (assumed setback; no neighbour house behind them).
  Saved in the side's own frame, x' along the wall and y' into the house, so surface_spray.py maps it unchanged:
  west x'=y, y'=x;  east x'=y, y'=W-x;  back x'=x, y'=D-y.
<side> may end in: foot (rows 0.35/0.65: a sofa or bed faces them, and doorways are gaps), low (rows 1.5/1.8, below the door tops), up (the usual rows 3.5 m higher, a drone at the upper floor),
  upfoot (rows 3.85/4.15: foot height on the upper floor),
  real (as the plain pass, plus windows in the west, east and back walls and a neighbour's house front 2 m behind each plot wall).
Usage: VILLA=G41 python sim/lab/around.py trace west"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, villa as V
W = 15.0; DIST = V.DIST; GAPS = V.GAPS; YAW = dict(west=90.0, east=-90.0, back=180.0, front=0.0); ROWS = {"": ((2.0, 2.3), (2.55, 2.8)), "low": ((1.5, 1.8),), "up": ((5.5, 5.8), (6.05, 6.3)), "foot": ((0.35, 0.65),), "upfoot": ((3.85, 4.15),)}; ROWS[""] = ((2.0, 2.3), (2.9, 3.2)) if V.OUT else ROWS[""]; ROWS["real"] = ROWS["slab"] = ROWS[""]     # new villas since 2026-12-22 08:55: the upper row stands above the garden wall, whose copies fade there (sim/lab/height_fade.py)
ROWS["lowslab"] = ROWS["low"]; ROWS["footslab"] = ROWS["foot"]
DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")


def to_house(side, p):
    """Side frame (n, 2+) to house frame."""
    p = np.array(p, float); x, y = p[:, 0].copy(), p[:, 1].copy()
    p[:, 0], p[:, 1] = dict(west=(y, x), east=(W - y, x), back=(x, DEPTH - y), front=(x, y))[side]
    return p


def split(name):
    kind = next((k for k in ("lowslab", "footslab", "slab", "upfoot", "low", "up", "real", "foot") if name.endswith(k)), ""); return name[:len(name) - len(kind)], kind


def trace(name):
    side, kind = split(name)
    if kind.endswith("slab"): import walk_slab as K                  # walls with a front and a back face (walk_slab.py)
    else: import walk_hollow as K
    h = V.HARD_INFO["garden_wall_m"]
    base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
    if V.OUT: assert os.environ.get("SIDE") == side or os.environ.get("DIST_M"), "G401 on: set SIDE=" + side + ", the standing distance belongs to the side"
    if V.OUT: assert kind != "real", "G401 on have windows and neighbours in every scan"      # and their garden walls come from villa_real.py
    else: V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=DEPTH + 2), dict(base, name="plot_e", axis="y", at=W + 2, a=-1.9, b=DEPTH + 2),
                 dict(base, name="plot_b", axis="x", at=DEPTH + 2, a=-2.0, b=W + 2)]
    if kind == "real":                                             # openings drawn with their own seed, so the rest of the villa is unchanged
        r = np.random.default_rng([2026, 12, 22, int(os.environ["VILLA"][1:])])
        for w in V.WALLS:
            if w["name"] in ("west", "east", "back"):
                L = w["b"] - w["a"]; n = int(r.integers(2, 4)); win = []
                for z0 in (1.0, 4.5):
                    for k in range(n):
                        wd = float(r.uniform(0.8, 2.0)); a = float(r.uniform(L * k / n + 0.3, L * (k + 1) / n - 0.3 - wd)); win.append((round(a, 3), round(a + wd, 3), z0, z0 + 1.2, "coat"))
                w["windows"] = win
        far = dict(base, z=(0, 7.0), grp="out")
        V.BEHIND += [dict(far, name="next_w", axis="y", at=-4.0, a=-2.0, b=DEPTH + 4), dict(far, name="next_e", axis="y", at=W + 4, a=-2.0, b=DEPTH + 4), dict(far, name="next_b", axis="x", at=DEPTH + 4, a=-4.0, b=W + 4)]
    os.environ["VILLA"] += "_around_" + name + os.environ.get("OUTX", "")                       # own mesh folder: runs side by side must not share files
    K.YAW_DEG = YAW[side]; xml, objs = K.build("A_bnd"); H, T, R = [], [], []; HH = []; t0 = time.time()
    WIN = float(os.environ.get("WIN", "0.4"))                      # metres of walk traced in one go
    end = (W if side in ("back", "front") else DEPTH) + 1.5
    for rows in ROWS[kind]:
        tx = [(x, -DIST, z) for z in rows for x in np.arange(-1.5, end, K.TX_DX)]; rx = [(x, -DIST, z) for z in rows for x in np.arange(-1.5 + K.RX_DX / 2, end, K.RX_DX)]
        if V.OUT: lo, hi = [V.GAPS[q] - .25 for q in (("west", "east") if side in ("back", "front") else ("front", "back"))]; tx, rx = [[p for p in q if -lo - 1e-9 <= p[0] <= end - 1.5 + hi + 1e-9] for q in (tx, rx)]      # the walk ends in front of the garden walls round the corner
        for a in np.arange(-1.5, end, WIN):
            if os.environ.get("ONLYX") and not float(os.environ["ONLYX"].split(",")[0]) <= a < float(os.environ["ONLYX"].split(",")[1]): continue      # short test run
            t = [p for p in tx if a - 1e-9 <= p[0] < a + WIN - 1e-9]; r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]      # only receivers that a pair uses (until 2026-12-22 10:05 also 0.4 m more, traced for nothing)
            if not t: continue
            th, rh = to_house(side, t), to_house(side, r)
            open(os.path.join(K.DATA, f"progress_{name}_{os.environ['VILLA'].split('_')[0]}.txt"), 'w').write(f"rows {rows} at {a:.1f} of {end:.1f} m after {time.time() - t0:.0f} s\n")
            h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(os.environ.get("RAYS", "200000")))
            for i, q in enumerate(r):
                for j, p in enumerate(t):
                    if abs(q[0] - p[0]) <= K.PANEL_W: H.append(h_[i, j]); T.append(p); R.append(q); HH += [K.H_HOLLOW[i, j]] if K.H_HOLLOW is not None else []
    villa = os.environ["VILLA"].split("_")[0]; out = os.path.join(K.DATA, f"walk_A_bnd_h_{name}_v{villa}{os.environ.get('OUTX', '')}.npz")
    more = {}
    if HH: import hollow, json; more = dict(H_hollow=(np.array(HH) * K.ELEMENT_SCALE).astype(np.complex64), hollow=json.dumps(hollow._T.get('info', {})), hollow_table=hollow.MODE); print('hollow', hollow.COUNT, 'paths wanted at most', max(p[0] for p in K.PATH_COUNT))
    np.savez(out + ".tmp.npz", **more, H=(np.array(H) * K.ELEMENT_SCALE).astype(np.complex64), tx=np.array(T, np.float32), rx=np.array(R, np.float32), freqs=K.FREQS, side=name, edge_fix=os.environ.get("EDGE_FIX", "1"), edge_mix=os.environ.get("EDGE_MIX", "0"), joints=os.environ.get("JOINTS", "0"), rim_pairs=os.environ.get("RIM_PAIRS", "0"), **K.rim_marks(), seams=os.environ.get("SEAMS", "1"), rays=int(os.environ.get("RAYS", "200000")), ray_share=f"{os.environ.get('RAY_SHARE', '1')} gamma {os.environ.get('RAY_GAMMA', '0')} pass {os.environ.get('RAY_PASS', '0.5')}", dist=DIST, fb_db=K.FB_DB, paths_wanted=np.array(K.PATH_COUNT), spec_table=K.SPEC_TABLE, s_fix=os.environ.get('S_FIX', '1'), tx_per_trace=K.TX_PER_TRACE, status="simulated")
    os.replace(out + ".tmp.npz", out); print(f"{villa} {name} {len(H)} pairs {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "trace": trace(sys.argv[2])
    else:                                                          # selftest: a point 1 m inside each outer wall lands where it should
        assert np.allclose(to_house("west", [[3, 1]]), [[1, 3]]) and np.allclose(to_house("east", [[3, 1]]), [[14, 3]]) and np.allclose(to_house("back", [[3, 1]]), [[3, DEPTH - 1]]); assert split("westlow") == ("west", "low") and split("back") == ("back", ""); print("selftest ok")
EOF_RD
cd /content/ct3; cat > kp.py <<'EOF_RD'
import cProfile, pstats, runpy, sys
sys.path[:0] = ["sim", "sim/lab"]; sys.argv = ["kh.py"]; p = cProfile.Profile(); p.enable()
try: runpy.run_path("/content/cap/kh.py", run_name="__main__")
except SystemExit: pass
p.disable(); import hollow_rims as X; print("RIMS", X.COUNT); s = pstats.Stats(p); s.sort_stats("cumulative").print_stats("hollow_rims|joints|hollow.py|fast_sum|seams")
EOF_RD
cat > sim/lab/hr_slow.py <<'EOF_RD'
"""H_hollow at edges. hollow.py treats an edge as a reflection (strength times R hollow / R solid). An edge needs (Tb - Ta) S + (Ra - Rb) M with the values of its own sheet a and of the neighbour b in the same plane (air at a free rim), S = d1 + d2, M = d3 + d4 (half plane). Simulated.
Here every edge touch is multiplied by [(Tb' - Ta') S + (Ra' - Rb') M] / [(Tb - Ta) S + (Ra - Rb) M]: below as Sionna used it at 3.2 GHz (joints.py), above with the tables of hollow.py at every tone. S and M come from the path's points and stay at 3.2 GHz, as in H.
Written out per path the factor is c0 + c1 rTa(f) + c2 rRa(f) + c3 rTb(f) + c4 rRb(f), so the card only looks up tables. Near a zero of the lower part the factor is capped (CAP), counted in COUNT.
Approximate: a box corner is taken as one rim of the face found first; field upright or level as sent (POL), without the turns on the way; tables of block walls hold for the field along the wall, as in hollow.py.
CORNERS[0] = True: past the far corner of a box or of two walls the wave crosses two sheets, so Ta becomes Ta Tc there. This one also changes H at 3.2 GHz.
OFF by default: HOLLOW_RIMS=1 or switch(W, True), W = the walk module. Needs JOINTS=1, HOLLOW=1, card loop. With HOLLOW_TABLE=solid all ratios are 1 and the factor is 1."""
import inspect, os, textwrap, numpy as np
from scipy.special import fresnel
import hollow as Q, seams, villa as V                          # joints is imported later: walk.py must load its repairs in its own order
C0 = Q.C0; CAP = 30.; _H = {}; COUNT = dict(edges=0, joint=0, capped=0, no_face=0, small=0, corners=0, both=0, seconds=0.); CORNERS = [False]; ON = [False]; _S = {}; DELAY = [False]      # DELAY: solid table, but T of the own slab with walk.py's delay and loss slope at every tone (repair of H itself)


def F(x):
    s, c = fresnel(np.sqrt(2 * x / np.pi)); return 2j * np.sqrt(x) * np.exp(1j * x) * np.sqrt(np.pi / 2) * ((.5 - c) - 1j * (.5 - s))


def SM(phi, phip, kL):
    """d1 + d2 and d3 + d4 of a half plane (n = 2) without the common factor"""
    def two(b):
        o = 0
        for g in (1, -1): N = np.round((b + g * np.pi) / (4 * np.pi)); psi = (np.pi + g * b) / 4; psi = np.where(abs(np.sin(psi)) < 1e-6, psi + 1e-6, psi); o = o + F(kL * 2 * np.cos(2 * np.pi * N - b / 2) ** 2) / np.tan(psi)
        return o
    return two(phi - phip), two(phi + phip)


def slab(eps, sig_w, t, c, k):
    """Sionna's slab at one tone: r_te, r_tm, t_te, t_tm. c = cosine to the normal, sig_w = sigma / (w eps0)"""
    e = eps - 1j * sig_w; n = np.sqrt(e - 1 + c * c); q = np.exp(-1j * k * t * n); o = []
    for r in ((c - n) / (c + n), (e * c - n) / (e * c + n)): d = 1 - r * r * q * q; o.append((r * (1 - q * q) / d, (1 - r * r) * q / d))
    return o[0][0], o[1][0], o[0][1], o[1][1]


def tables(W, o, block, TT, solid, flat=0):
    """Places in TT of (ratio T, ratio R) for one sheet; the ratio of T is against the value at 3.2 GHz alone, because walk.py puts no slab delay on an edge"""
    f = W.FREQS; df = f - W.FC; key = ("rim", block, o["mat"], o["t"], o["eps"] if o["axis"] else None, solid, DELAY[0], None if solid else id(Q.ratios(W)), W.HARD, flat)
    if key not in _S:
        s = np.sin(np.radians(Q.ANG)); c = np.cos(np.radians(Q.ANG)); one = np.ones((len(Q.ANG), len(f)), np.complex64)
        if solid and DELAY[0]: _S[key] = (passage(W, o["t"], o["eps"], o["axis"], block).T.astype(np.complex64), one.copy())
        elif solid: _S[key] = (one, one)
        elif block: r = Q.ratios(W)[block]; i = np.argmin(abs(df)); R0, T0 = r[4], r[5]; _S[key] = ((r[3] / T0[i][None]).T.astype(np.complex64), r[0].T)
        elif not Q.OTHERS or not (o["mat"] in V.CUSTOM or o["mat"].startswith("itu_")): _S[key] = (one, one)
        else:
            r, t = Q.sheet(W, o, flat)
            if o["eps"] is not None and o["axis"] is not None: t = t * passage(W, o["t"], o["eps"], o["axis"], False)
            _S[key] = (t.T.astype(np.complex64), r.T)
    out = []
    for x in _S[key]:
        j = next((q for q in range(len(TT)) if TT[q] is x), None)
        if j is None: j = len(TT); TT.append(x)
        out.append(j)
    return out


def geometry(W, sc, objs, xml, n, a, inter, objects, verts, start):
    """All that does not depend on the tables: faces, angles, S, M, neighbours and the coefficients. Worked out once per window, used for H and H_hollow"""
    import joints; assert joints.ON[0], "hollow_rims needs JOINTS=1"
    kind = inter == 8; p = np.flatnonzero(kind.any(0)); d = kind[:, p].argmax(0)
    if not len(p): return None
    v = verts[d, p].astype(float); X = np.concatenate([start[None].astype(float), verts.astype(float)]); before = X[d, p]; last = inter.shape[0]; rx = _S["rx"][n[p]]; nxt = rx.copy(); m = d + 1 < last; m[m] = inter[d[m] + 1, p[m]] > 0; nxt[m] = verts[d[m] + 1, p[m]]
    s1 = np.zeros(len(p)); s2 = np.zeros(len(p)); prev = start[p].astype(float)
    for q in range(last): on = inter[q, p] > 0; w = verts[q, p].astype(float); g = np.linalg.norm(w - prev, axis=1); s1 += np.where(on & (q <= d), g, 0); s2 += np.where(on & (q > d), g, 0); prev = np.where(on[:, None], w, prev)
    s2 += np.linalg.norm(rx - prev, axis=1); ki = v - before; ko = nxt - v; ki /= np.linalg.norm(ki, axis=1, keepdims=True); ko /= np.linalg.norm(ko, axis=1, keepdims=True)
    names = {int(sc.get(k).object_id): k for k in objs}; G, Rn, own = seams.scene_planes(xml, sc, list(objs)); P = dict(seams._scene["P"]); w0 = 2 * np.pi * float(np.asarray(sc.frequency).ravel()[0]) * 8.8541878128e-12; mat = np.zeros((len(Rn), 3)); val = lambda x: float(np.asarray(x.numpy() if hasattr(x, "numpy") else x).ravel()[0])
    for k in {own[k]: k for k in objs}.values(): m = sc.get(k).radio_material; mat[own[k]] = val(m.relative_permittivity), val(m.conductivity), val(m.thickness)
    ids = objects[d, p].astype(np.int64); N, E, I = np.zeros((3, len(p), 3)); ok = np.zeros(len(p), bool); best = np.full(len(p), .006); N2, I2 = np.zeros((2, len(p), 3)); tie = np.zeros(len(p), bool)
    for i in np.unique(ids):                                        # rim of the own sheet nearest to the edge point: outward side, direction of the edge, normal
        r = np.array(P[names[int(i)]], float).reshape(-1, 6); j = np.flatnonzero(ids == i)
        for ax in np.unique(r[:, 0]).astype(int):
            q = r[r[:, 0] == ax][:, 1:, None]; o = [x for x in range(3) if x != ax]; y = v[j]; off = abs(y[None, :, ax] - q[:, 0]); u, z = y[None, :, o[0]], y[None, :, o[1]]; inn = (off < .004) & (u > q[:, 1] - .004) & (u < q[:, 2] + .004) & (z > q[:, 3] - .004) & (z < q[:, 4] + .004)
            far = np.stack([abs(u - q[:, 1]), abs(u - q[:, 2]), abs(z - q[:, 3]), abs(z - q[:, 4])]); e = far.argmin(0); f_ = np.where(inn, far.min(0) + off, 9.); w = f_.argmin(0); k = np.arange(len(j)); near = f_[w, k]; b = near < best[j] - 1e-4; e = e[w, k]; t_ = ~b & ok[j] & (near < best[j] + 1e-3)
            for g in range(4): h = j[t_ & (e == g)]; N2[h] = I2[h] = 0; N2[h, ax] = 1; I2[h, o[g // 2]] = 1 - 2 * (g % 2); tie[h] = True          # the other face of a box on the same line
            for g in range(4): h = j[b & (e == g)]; N[h] = E[h] = I[h] = 0; N[h, ax] = 1; I[h, o[g // 2]] = 1 - 2 * (g % 2); E[h, o[1 - g // 2]] = 1; ok[h] = True
            best[j[b]] = near[b]
    COUNT["no_face"] += int((~ok).sum()); k_ = np.flatnonzero(ok); p, d, v, ki, ko, s1, s2, ids, N, E, I, N2, I2, tie = (x[k_] for x in (p, d, v, ki, ko, s1, s2, ids, N, E, I, N2, I2, tie))
    if not len(p): return None
    dot = lambda x, y: (x * y).sum(1); lit1, lit2 = dot(ki, I2) > 0, dot(ki, I) > 0; w = (tie & ~lit1 & lit2)[:, None]; N, N2, I, I2 = np.where(w, N2, N), np.where(w, N, N2), np.where(w, I2, I), np.where(w, I, I2); both = tie & lit1 & lit2      # a face is lit when the wave goes into the side where the other face is
    N *= -np.sign((ki * N).sum(1) + 1e-12)[:, None]; phip = np.arctan2(-dot(ki, N), -dot(ki, I)) % (2 * np.pi); phi = np.arctan2(dot(ko, N), dot(ko, I)) % (2 * np.pi); sb2 = np.maximum(1 - dot(ki, E) ** 2, 1e-6); k0 = 2 * np.pi * W.FC / C0; S, M = SM(phi, phip, k0 * s1 * s2 / (s1 + s2) * sb2)
    z = np.array([0, 0, 1.]); el = np.cross(ki, z); el /= np.linalg.norm(el, axis=1, keepdims=True) + 1e-9; el = np.cross(el, ki) if W.POL[0] == "V" else el
    te = np.cross(ki, N); q = np.linalg.norm(te, axis=1, keepdims=True); te = np.where(q > 1e-4, dot(el, te / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; soft = np.clip(dot(el, E) ** 2 / sb2, 0, 1); c = np.abs(dot(ki, N)); sh = 1 - 2 * soft
    sheet_of = np.array([own[int(i)] for i in ids]); q = G.around(v); jt = (q[:, 0] >= 0) & (q == sheet_of[:, None]).any(1); b_ = np.where(jt, q[np.arange(len(q)), np.abs(Rn[q] - Rn[sheet_of][:, None]).argmax(1)], -1); jt &= b_ != sheet_of; b_[~jt] = -1
    def RT(sh_): m_ = mat[sh_]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], c, k0); return te * r[2] + (1 - te) * r[3], sh * (te * -r[0] + (1 - te) * r[1])
    Ta, Ra = RT(sheet_of); Tb, Rb = RT(np.maximum(b_, 0)); Tb = np.where(jt, Tb, 1.); Rb = np.where(jt, Rb, 0.); weak = jt & (np.abs(Rn[sheet_of]) < np.abs(Rn[np.maximum(b_, 0)])); lit = dot(ko, N) > 0; S = np.where(weak & lit, -S, S); M = np.where(weak & ~lit, -M, M)
    low = (Tb - Ta) * S + (Ra - Rb) * M; size = (abs(Tb - Ta) * abs(S) + abs(Ra - Rb) * abs(M)); COUNT["small"] += int((abs(low) < .05 * size).sum()); A = np.stack([np.where(jt, 0, S), -Ta * S, Ra * M, np.where(jt, Tb * S, 0), -Rb * M]); tab = np.where(jt, b_, -1)
    if both.any():                                                 # both faces lit: rim_pairs.py has added the two rims, so the factor is for their sum; places 3 and 4 hold the second face
        h = np.flatnonzero(both); n2 = -N2[h] * np.sign(dot(ki[h], N2[h]) + 1e-12)[:, None]; f1 = np.arctan2(-dot(ki[h], n2), -dot(ki[h], I2[h])) % (2 * np.pi); f2 = np.arctan2(dot(ko[h], n2), dot(ko[h], I2[h])) % (2 * np.pi); S2, M2 = SM(f2, f1, (k0 * s1 * s2 / (s1 + s2) * sb2)[h]); x = np.cross(ki[h], n2); q = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(q > 1e-4, dot(el[h], x / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]
        m_ = mat[sheet_of[h]]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], np.abs(dot(ki[h], n2)), k0); T2 = w * r[2] + (1 - w) * r[3]; R2 = sh[h] * (w * -r[0] + (1 - w) * r[1]); A[0, h] += S2; A[3, h] = -T2 * S2; A[4, h] = R2 * M2; low[h] += (1 - T2) * S2 + R2 * M2; tab[h] = sheet_of[h]; COUNT["both"] += len(h)
    low = np.where(abs(low) < 1e-6 * size + 1e-12, 1e-6 * size + 1e-12, low); C = A / low
    # second face of a box or of a wall corner behind the own sheet: past the corner the wave crosses both (CORNERS)
    tc = np.full(len(p), -1); cc = np.abs(dot(ki, I))
    if CORNERS[0]:
        tc = np.where(~jt & (dot(ki, I) < -1e-3), cover(G, v - .01 * N, np.abs(I).argmax(1)), -1); m = tc >= 0
        if m.any():
            m_ = mat[tc[m]]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], cc[m], k0); x = np.cross(ki[m], I[m]); q = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(q > 1e-4, dot(el[m], x / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; Tc = np.zeros(len(p), complex); Tc[m] = w * r[2] + (1 - w) * r[3]; C = np.concatenate([C, (np.where(m, C[1] * Tc, 0))[None]]); C[1] = np.where(m, 0, C[1]); COUNT["corners"] += int(m.sum())
    if len(C) == 5: C = np.concatenate([C, np.zeros((1, len(p)), complex)])
    COUNT["edges"] += len(p); COUNT["joint"] += int(jt.sum()); _S["last"] = dict(p=p, d=d, S=S, M=M, low=low, s1=s1, s2=s2, sb=np.sqrt(sb2), jt=jt, C=C, soft=soft)
    return p, d, v, N, I, ids, (tab, both), tc, c, cc, C, names, own


def cover(G, p, axis):
    """Sheet number of the plane of this axis that holds the point, -1 where there is none"""
    r = np.full(len(p), -1)
    for ax, (at, T) in G.ax.items():
        j = np.flatnonzero(axis == ax)
        if not len(j): continue
        x = p[j, ax]; i = np.abs(x[:, None] - at[None]).argmin(1); ok = np.abs(x - at[i]) < seams.TOL; u = np.delete(p[j], ax, 1)
        for k in np.unique(i[ok]): g = ok & (i == k); a, b, m = T[k]; r[j[g]] = m[np.searchsorted(a, u[g, 0], "right"), np.searchsorted(b, u[g, 1], "right")]
    return r


def factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT):
    """depth of the edge, path numbers, table places (5, edge), angles to the own and to the second face, coefficients (6, edge)"""
    key = (len(n), inter.shape, int(n[0]) if len(n) else 0, int(n[-1]) if len(n) else 0, W.POL, CORNERS[0])
    if _S.get("geo_key") != key: _S["geo"] = geometry(W, sc, objs, xml, n, a, inter, objects, verts, start); _S["geo_key"] = key      # emptied when a new window starts
    if _S["geo"] is None: return None
    p, d, v, N, I, ids, (b_, both), tc, c, cc, C, names, own = _S["geo"]
    # tables: own sheet by object, neighbour by one object of that sheet; block walls by group and place, as in hollow.py
    solid = Q.MODE == "solid"; D = V.OUT["depth"] if V.OUT else max(w["at"] for w in V.WALLS if w["name"] == "back"); home = (v[:, 0] > -.05) & (v[:, 0] < 15.05) & (v[:, 1] > -.05) & (v[:, 1] < D + .05); T = np.zeros((5, len(p)), int); rep = {}; level = (np.abs(N[:, 2]) > .5).astype(int); lev2 = (np.abs(I[:, 2]) > .5).astype(int)
    for i, k in names.items(): rep.setdefault(own[i], k)
    for z_, who in ((0, [names[int(i)] for i in ids]), (2, [rep.get(int(x), "") for x in b_]), (4, [rep.get(int(x), "") for x in tc])):
        who = np.array(who)
        for k in np.unique(who):
            if not k: continue
            for h, lv in ((True, 0), (False, 0), (True, 1), (False, 1)):                          # lv 1 = level sheet: hollow.py takes the other polarisation there
                m = (who == k) & (home == h) & ((level if z_ == 0 else lev2 if z_ == 4 else np.where(both, lev2, level)) == lv)
                if m.any(): o = objs[k]; g = o.get("grp") or "in"; T[z_:min(z_ + 2, 5), m] = np.array(tables(W, o, (("nb" if g == "out" and not h else g) if o["mat"] == "hollow_block" else None), TT, solid, lv))[:5 - z_, None]
    ang = lambda x: np.degrees(np.arccos(np.clip(x, 0, 1))); return p, d, T, (ang(c), ang(cc), ang(np.where(both, cc, c))), C


def rim(got, N, TT):
    """What the card loop needs per path: edge or not, angle place and weight, tables, coefficients, second angle"""
    R = [np.full(N, -1), np.zeros(N, int), np.zeros(N, np.float32), np.zeros((5, N), int), np.zeros((6, N), complex), None]
    if got:
        p, d, T, (an, a2, a3), C = got; put = lambda x: np.clip(x / (Q.ANG[1] - Q.ANG[0]), 0, len(Q.ANG) - 1.001); x = put(an); R[0][p] = d; R[1][p] = x.astype(int); R[2][p] = x - x.astype(int); R[3][:, p] = T; R[4][:, p] = C; y3 = put(a3); mid = sum(C[h + 1] * TT_at(TT, T[h], x if h < 2 else y3) for h in range(4)) + C[0]; R.append((np.zeros(N, int), np.zeros(N, np.float32))); R[6][0][p] = y3.astype(int); R[6][1][p] = y3 - y3.astype(int)
        if np.abs(C[5]).any(): y = put(a2); i2, w2 = np.zeros(N, int), np.zeros(N, np.float32); i2[p] = y.astype(int); w2[p] = y - y.astype(int); R[5] = (i2, w2); mid = mid + C[5] * TT_at(TT, T[0], x) * TT_at(TT, T[4], y)
        COUNT["capped"] += int((abs(mid) > CAP).sum())
    return R


def hook(W):
    """One wrapper round run_window, put in once and never taken out: keeps the places of senders and receivers per pair and empties the kept geometry. So switch and switch_H work in any order"""
    if getattr(W.run_window, "_rims", False): return
    old = W.run_window
    def window(xml, objs, txw, rxw, *k, **o):
        t, r = (np.array([q[:3] for q in x], float) for x in (txw, rxw)); same = np.array([q[3] for q in rxw])[:, None] == np.array([q[3] for q in txw])[None]; i, j = np.nonzero((abs(r[:, None, 0] - t[None, :, 0]) <= W.PANEL_W) & same); _S["rx"] = r[i]; _S["geo_key"] = None; _H.update(tx=t[j], xml=xml); return old(xml, objs, txw, rxw, *k, **o)
    window._rims = True; W.run_window = window


def switch(W, on=True):
    if on and "card" not in _S:
        s = inspect.getsource(Q.card); q = "        dr.eval(re, im_)\n"; assert s.count(q) == 1
        s = s.replace(q, """        if (RIM[0][c] >= 0).any():                                      # edges: c0 + sum of c * table
            on = g(RIM[0][c], I, np.int32) >= 0; y = g(RIM[2][c]); i_ = g(RIM[1][c], U, np.uint32); r = g(RIM[4][0, c].real); z = g(RIM[4][0, c].imag)
            i3 = g(RIM[6][0][c], U, np.uint32); y3 = g(RIM[6][1][c])
            for h in range(4):
                w_ = y if h < 2 else y3; j = (g(RIM[3][h, c], U, np.uint32) * na + (i_ if h < 2 else i3)) * nf + f; x1 = dr.lerp(dr.gather(F, tr, j, on), dr.gather(F, tr, j + nf, on), w_); x2 = dr.lerp(dr.gather(F, ti, j, on), dr.gather(F, ti, j + nf, on), w_); c1, c2 = g(RIM[4][h + 1, c].real), g(RIM[4][h + 1, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            if RIM[5] is not None:
                y2 = g(RIM[5][1][c]); i2 = g(RIM[5][0][c], U, np.uint32); look = lambda t, i, w: [dr.lerp(dr.gather(F, q_, (g(t, U, np.uint32) * na + i) * nf + f, on), dr.gather(F, q_, (g(t, U, np.uint32) * na + i) * nf + f + nf, on), w) for q_ in (tr, ti)]
                a1, a2 = look(RIM[3][0, c], i_, y); b1, b2 = look(RIM[3][4, c], i2, y2); x1, x2 = a1 * b1 - a2 * b2, a1 * b2 + a2 * b1; c1, c2 = g(RIM[4][5, c].real), g(RIM[4][5, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            big = dr.sqrt(r * r + z * z); cut = dr.minimum(1., CAP_ / dr.maximum(big, 1e-9)); r *= cut; z *= cut; re, im_ = dr.select(on, re * r - im_ * z, re), dr.select(on, re * z + im_ * r, im_)
""" + q); g = dict(vars(Q)); g.update(CAP_=CAP); exec(compile(s, "hollow_rims", "exec"), g); _S.update(card=g["card"], g=g, plain=Q.card, sums=Q.sums)
        def sums(*k): _S["args"] = k; return _S["sums"](*k)
        def card(a, tau, df, ev, i0, w1, TT, who, pairs, **o):
            import time; t0 = time.time(); W_, sc, objs, xml, n, _, _, inter, objects, verts, start = _S["args"]; N = len(tau); got = factors(W_, sc, objs, xml, n, a, inter, objects, verts, start, TT)
            RIM = rim(got, N, TT)
            if got: ev = ev.copy(); ev[got[1], got[0]] = -1
            _S["g"]["RIM"] = RIM; COUNT["seconds"] += time.time() - t0; return _S["card"](a, tau, df, ev, i0, w1, TT, who, pairs, **o)
        _S["new"] = (card, sums)
    if "card" in _S: Q.card, Q.sums = _S["new"] if on else (_S["plain"], _S["sums"]); hook(W)
    ON[0] = bool(on)


def TT_at(TT, t, x):
    """Table value at the middle tone and the nearest angle, for counting only"""
    o = np.zeros(len(t), complex)
    for q in np.unique(t): m = t == q; o[m] = TT[q][np.round(x[m]).astype(int), TT[q].shape[1] // 2]
    return o


def passage(W, t, eps, axis, block):
    """What walk.py itself puts on a wave through this sheet at every tone, against 3.2 GHz: (tone, angle). Asks walk.slab_delay and reads BLOCK_SLOPE, so both stay defined there only"""
    f = W.FREQS; df = (f - W.FC)[:, None]; x = np.zeros(len(Q.ANG))
    if eps is not None and axis is not None:
        a = np.radians(Q.ANG); v = np.zeros((1, 1, 1, len(a), 3), np.float32); v[..., 0] = np.cos(a); v[..., 1] = np.sin(a); one = np.ones((1, 1, 1, len(a)), int); x = np.asarray(W.slab_delay(one, one * W.REFR, v, np.zeros((1, 3), np.float32), {1: (t, eps, 0)})).ravel()
    return np.exp(-2j * np.pi * df * x / C0) * (np.exp(-W.BLOCK_SLOPE * df * t) if block and W.HARD else 1.)


def edge_tones(a, tau, FREQS, FC, n, tone_sums):
    """fast_sum.tone_sums with the right passage term at every edge: H itself. At FC nothing changes"""
    import time; t0 = time.time(); W, sc, objs, xml = (_H[k] for k in ("W", "sc", "objs", "xml")); inter, objects, verts, start = _H["paths"]; TT = []; mode = (Q.MODE, DELAY[0]); Q.MODE, DELAY[0] = "solid", True
    assert len(W.POL) == 1, "edge_tones: one polarisation at a time"
    try: got = factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT)
    finally: Q.MODE, DELAY[0] = mode
    if not got: return tone_sums(n, a, tau, FREQS, FC)
    p = got[0]; b = a.copy(); b[p] = 0; u, h = tone_sums(n, b, tau, FREQS, FC); o = np.argsort(p, kind="stable"); p = p[o]; who, back = np.unique(n[p], return_inverse=True); g = (np.arange(len(p)), got[1][o], got[2][:, o], tuple(x[o] for x in got[3]), got[4][:, o])
    _S["g"]["RIM"] = rim(g, len(p), TT); e = _S["card"](a[p], tau[p], FREQS - FC, np.full((1, len(p)), -1), np.zeros((1, len(p)), int), np.zeros((1, len(p)), np.float32), TT, back, len(who)); h = np.array(h); h[np.searchsorted(u, who)] += e; COUNT["seconds"] += time.time() - t0; return u, h


def switch_H(W, on=True):
    """Hooks into walk.run_window without a change of its text: EDGE_TONES. W = the walk module"""
    import fast_sum
    if on and "new" not in _H:
        if "card" not in _S: switch(W, True); switch(W, False)
        _H.update(W=W, keep=fast_sum.keep_first, sums=fast_sum.tone_sums, mat=W.materials)
        def mat(sc, objs): _H.update(sc=sc, objs=objs); return _H["mat"](sc, objs)
        def keep(n, tau, inter, objects, verts, *k): q = _H["keep"](n, tau, inter, objects, verts, *k); _H["paths"] = inter[:, q], objects[:, q], verts[:, q], _H["tx"][n[q]]; return q
        def sums(n, a, tau, f, fc, *k): return edge_tones(a, tau, f, fc, n, _H["sums"])
        _H["new"] = keep, sums, mat
    if "new" in _H:
        fast_sum.keep_first, fast_sum.tone_sums, W.materials = _H["new"] if on else (_H["keep"], _H["sums"], _H["mat"])
        hook(W)
    H_ON[0] = bool(on)


H_ON = [False]
EOF_RD
cp sim/hollow_rims.py new.py; for c in "0 0 new" "1 1 new" "1 1 old" "1 1 again"; do set -- $c; [ $3 = old ] && cp sim/lab/hr_slow.py sim/hollow_rims.py || cp new.py sim/hollow_rims.py; echo "== edge_tones $1 hollow_rims $2 $(date +%T)"
EDGE_TONES=$1 HOLLOW_RIMS=$2 SIDE=back ONLYX=8.8,9.2 OUTX=_kr$1$2$3 VILLA=G503 HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 RAY_PASS=0.8 RAYS=8000000 MAX_PATHS=8388608 SPEC_TABLE=268435456 HOLLOW=1 TX_PER_TRACE=1 PYTHONPATH=sim:sim/lab timeout 200 python3 -W ignore /content/cap/kh.py 2>&1 | grep -E "KH|Error"; done
python3 - <<'P'
import numpy as np, glob
f = lambda k: np.load(glob.glob(f"data/oneside/walk_A_bnd*vG503*kr{k}.npz")[0]); L = {k: f(k) for k in ("00new", "11new", "11old", "11again")}; print({k: L["11new"][k].tolist() for k in ("edge_tones", "hollow_rims")}, "H at 3.2 GHz, repair against none", round(20 * np.log10(np.linalg.norm(L["11new"]["H"][..., 200] - L["00new"]["H"][..., 200]) / np.linalg.norm(L["00new"]["H"][..., 200])), 1), "dB")
for n in ("H", "H_hollow"):
    for x, y in (("11new", "11old"), ("11new", "11again"), ("11new", "00new")): a, b = L[x][n], L[y][n]; print(n, x, "against", y, round(20 * np.log10(np.linalg.norm(a - b) / np.linalg.norm(a) + 1e-30), 1), "dB")
P
echo END
