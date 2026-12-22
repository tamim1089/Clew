"""Specular (mirror and corner) echoes of villa G502 by the image method, for the upper floor. CALCULATED, no measurement.
Flat sheets only: walls, slabs, ground, hung ceilings, garden walls, neighbours, windows, doors, metal ducts and units.
Each block wall is the simulator's even slab (not hollow), loss and permittivity from the villa file. Field kept as a
vector: at every bounce and crossing it is split in the two Fresnel parts, so upright (V) and level (H) antennas differ.
Left out: edges (diffraction), scatter from furniture, hollow cavities, curved things.
Antenna: the scans' own pattern, 8 dBi, beam hpbw, back lobe fb dB down. H(f) is normalised to boresight like the scans.
Use as a module: scene(), echoes(), profile(). Run a self check: python sim/lab/upstairs_image.py"""
import os, sys, math, itertools
os.environ.setdefault("HARD", "1"); os.environ.setdefault("SIDE", "west"); os.environ.setdefault("VILLA", "G502")
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import numpy as np, villa as V
from scipy.signal.windows import blackmanharris
from scipy.special import fresnel as _fr

C0, E0 = 299792458.0, 8.8541878128e-12
F = np.linspace(1.6e9, 4.8e9, 401)
K = 2 * np.pi * F / C0
FQ = F[::5]                                   # sheet strengths vary slowly: solved on 81 tones, then stretched to 401
KQ = 2 * np.pi * FQ / C0
FC = 3.2e9


def mat(name, **kw):
    """(complex permittivity per tone, thickness m, kind)"""
    g = FQ / 1e9
    if name in ("out", "bnd", "in", "nb"):
        k = "out" if name == "nb" else name
        eps = V.HB_EPS * V.EPSF.get(k, 1.0); sig = V.HB_SIG.get(k, V.hb_sigma(FC)) * (FQ / FC) ** V.HB_D
        t = V.INT_T if name == "in" else V.EXT_T
    elif name == "rc":
        e, s, t = V.CUSTOM["rc"]; eps, sig = e, s + 0 * FQ
    elif name == "ground":
        eps, sig, t = 15 * g ** -0.1, 0.035 * g ** 1.63, None
    elif name == "gyps":
        eps, sig, t = 2.73, 0.0085 * g ** 0.9395, 0.0125
    elif name == "wood":
        eps, sig, t = 2.0, V.CUSTOM["door_wood"][1] + 0 * FQ, 0.04
    elif name == "coat":
        return (None, 1.0e-3, "coat")
    elif name == "metal":
        return (None, 0.002, "metal")
    else:
        raise KeyError(name)
    return (eps - 1j * sig / (2 * np.pi * FQ * E0), t, name)


class Sheet:
    """Axis-aligned rectangle: plane axis k (0 x, 1 y, 2 z) at c; u, v are the other two axes in order."""
    __slots__ = ("name", "k", "c", "u0", "u1", "v0", "v1", "m", "holes", "rc_u", "rc_v", "tag")

    def __init__(self, name, k, c, u0, u1, v0, v1, m, holes=(), rc_u=(), rc_v=(), tag=""):
        self.name, self.k, self.c, self.u0, self.u1, self.v0, self.v1 = name, k, float(c), float(u0), float(u1), float(v0), float(v1)
        self.m, self.holes, self.rc_u, self.rc_v, self.tag = m, list(holes), list(rc_u), list(rc_v), tag

    def inside(self, u, v):
        return self.u0 <= u <= self.u1 and self.v0 <= v <= self.v1

    def material(self, u, v):
        """material at a point of the sheet, None for an open hole"""
        for a, b, c, d, m in self.holes:
            if a <= u <= b and c <= v <= d:
                return m
        if any(a <= u <= b for a, b in self.rc_u) or any(a <= v <= b for a, b in self.rc_v):
            return "rc"
        return self.m


def scene(upper=True, ground=True, ceilings=True, ducts=True):
    """All sheets of the villa as the simulator builds them (even slabs)."""
    S = []
    door_boxes = {f["name"]: f for f in V.FURNITURE if f.get("cls") == "door"}
    for w in V.WALLS:
        outer = w["name"] in ("facade", "back", "west", "east")
        k = 1 if w["axis"] == "x" else 0
        z0w, z1w = w["z"]
        if not upper and z0w > 1:
            continue
        holes = [(a, b, z0, z1, "coat" if m in ("coat", "lowe") else "glass") for a, b, z0, z1, m in w.get("windows", [])]
        floors = [0.0, 3.5] if outer else [z0w]
        for i, (a, b) in enumerate(w["doors"]):
            box = door_boxes.get(f"door_{w['name']}_{i}")
            if outer:
                holes.append((a, b, 0.0, V.DOOR_TOP, "wood" if box is None or box["mat"] != "itu_metal" else "metal"))
            else:
                holes.append((a, b, z0w, z0w + V.DOOR_TOP, ("metal" if box["mat"] == "itu_metal" else "wood") if box else None))
        S.append(Sheet(w["name"], k, w["at"], w["a"], w["b"], z0w, z1w, "out" if outer else "in", holes,
                       w.get("rc_s", []), [tuple(q) for q in w.get("rc_z", [])], "outer" if outer else "inner"))
    bh = V.BOUNDARY_H
    gates = [(a, b, 0.05, min(2.09, bh - 0.02), "metal") for a, b in V.BOUNDARY.get("doors", [])]
    S.append(Sheet("garden_front", 1, V.BOUNDARY["at"], -4.0, 19.0, 0.0, bh, "bnd", gates, tag="garden"))
    for w in V.BEHIND:
        k = 1 if w["axis"] == "x" else 0
        tag = "neighbour" if w["name"].startswith("next") else ("garden" if w["name"].startswith("plot") or w["name"] == "behind_garden" else "street")
        S.append(Sheet(w["name"], k, w["at"], w["a"], w["b"], w["z"][0], w["z"][1], "bnd" if tag == "garden" else "nb", tag=tag))
    D = next(w["at"] for w in V.WALLS if w["name"] == "back")
    for s in V.SLABS:
        if not upper and s["z"] > 4:
            continue
        x0, x1, y0, y1 = s["rects"][0]
        holes = []
        if s.get("hole"):
            a, b, c, d = s["hole"]; holes.append((a, b, c, d, None))
        S.append(Sheet(s["name"], 2, s["z"], x0, x1, y0, y1, "rc", holes, tag="slab"))
    if ceilings:
        for i, q in enumerate(V.CEILINGS):
            xs = [p[0] for p in q]; ys = [p[1] for p in q]; z = q[0][2]
            if upper or z < 3.5:
                S.append(Sheet(f"ceil{i}", 2, z, min(xs), max(xs), min(ys), max(ys), "gyps", tag="ceiling"))
    for f in V.FURNITURE:
        if f.get("cls") == "duct" and ducts or f.get("cls") in ("unit", "car"):
            x0, x1, y0, y1, z0, z1 = f["box"]
            for k, c, u0, u1, v0, v1 in ((0, x0, y0, y1, z0, z1), (0, x1, y0, y1, z0, z1), (1, y0, x0, x1, z0, z1),
                                         (1, y1, x0, x1, z0, z1), (2, z0, x0, x1, y0, y1), (2, z1, x0, x1, y0, y1)):
                S.append(Sheet(f["name"], k, c, u0, u1, v0, v1, "metal", tag=f["cls"]))
    if ground:
        S.append(Sheet("ground", 2, 0.0, -30.0, 45.0, -30.0, 45.0, "ground", tag="ground"))
    return S


_M = {}


def material(name):
    if name not in _M:
        if name == "glass":
            g = FQ / 1e9
            _M[name] = (6.31 - 1j * 0.0036 * g ** 1.3394 / (2 * np.pi * FQ * E0), 0.006, "glass")
        else:
            _M[name] = mat(name)
    return _M[name]


_F = {}


def fresnel(name, cos, level=False):
    """(R_te, R_tm, T_te, T_tm) on the 81 coarse tones for a sheet of this material at incidence cos (to the normal). T has the air path taken out."""
    cos = max(round(float(cos), 3), 1e-3)
    if (name, cos) not in _F:
        _F[name, cos] = _fresnel(name, cos)
    return _F[name, cos]


def _fresnel(name, cos):
    eps, t, kind = material(name)
    n1 = np.ones_like(FQ, dtype=complex)
    if kind == "metal":
        return -n1, n1, 0 * n1, 0 * n1
    if kind == "coat":
        T = 10 ** (-float(V.HARD_INFO.get("glass_db", 30.0)) / 20) * n1
        return -0.97 * n1, 0.97 * n1, T, T
    s2 = 1 - cos ** 2
    n = np.sqrt(eps - s2)
    rte = (cos - n) / (cos + n)
    rtm = (eps * cos - n) / (eps * cos + n)
    if t is None:                                   # half space: ground
        return rte, rtm, 0 * n1, 0 * n1
    q = np.exp(-1j * KQ * t * n)
    air = np.exp(1j * KQ * t * cos)
    out = []
    for r in (rte, rtm):
        d = 1 - r * r * q * q
        out.append((r * (1 - q * q) / d, (1 - r * r) * q / d * air))
    return out[0][0], out[1][0], out[0][1], out[1][1]


def pattern(d, bore, up, hpbw, fb):
    """amplitude gain relative to boresight for direction d (unit), antenna looking along bore with up"""
    right = cr(bore, up)
    x, y, z = float(d @ bore), float(d @ right), float(d @ up)
    th = math.degrees(math.acos(max(-1.0, min(1.0, z)))) - 90.0
    ph = math.degrees(math.atan2(y, x))
    cut = min(12 * (th / hpbw) ** 2, fb) + min(12 * (ph / hpbw) ** 2, fb)
    return 10 ** (-min(cut, fb) / 20)


def pol_vectors(d, bore, up, pol):
    """unit field direction of the antenna for direction d: theta-hat (V) or phi-hat (H) of the antenna frame"""
    right = cr(bore, up)
    x, y, z = d @ bore, d @ right, d @ up
    ph = math.atan2(y, x); th = math.acos(max(-1.0, min(1.0, z)))
    if pol == "V":
        v = (math.cos(th) * math.cos(ph)) * bore + (math.cos(th) * math.sin(ph)) * right - math.sin(th) * up
    else:
        v = -math.sin(ph) * bore + math.cos(ph) * right
    return v / np.linalg.norm(v)


def cr(a, b):
    return np.array((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))


def split(k_in, n):
    """s and p unit vectors for a wave along k_in on a sheet with normal n"""
    s = cr(k_in, n)
    ns = math.sqrt(s @ s)
    if ns < 1e-9:
        s = cr(k_in, np.array((1.0, 0, 0)) if abs(n[0]) < 0.9 else np.array((0, 1.0, 0))); ns = math.sqrt(s @ s)
    s = s / ns
    return s, cr(s, k_in)


AX = np.eye(3)
OTHER = {0: (1, 2), 1: (0, 2), 2: (0, 1)}


def _k(v):
    """share of a half plane up to v (Fresnel units), complex: 0 at -inf, 1 at +inf, 1/2 at the edge"""
    S_, C_ = _fr(np.clip(v, -30, 30))
    return (0.5 + 0.5j) * ((C_ + 0.5) - 1j * (S_ + 0.5))


def cover(sh, x, k, d1, d2):
    """how much of the Fresnel zone at point x the rectangle fills, per tone (1 = endless sheet, Kirchhoff, paraxial)"""
    u, v = OTHER[sh.k]; out = 1.0
    for ax, lo, hi in ((u, sh.u0, sh.u1), (v, sh.v0, sh.v1)):
        s = np.sqrt(2 * (1 / d1 + 1 / d2) * FQ / C0 * max(1 - k[ax] ** 2, 1e-4))
        a, b = (lo - x[ax]) * s, (hi - x[ax]) * s
        if a.max() < -8 and b.min() > 8:
            continue
        out = out * (_k(b) - _k(a))
    return out


def near(sh, x, d1, d2, zones=2.5):
    """is x within a few Fresnel zones of the rectangle?"""
    u, v = OTHER[sh.k]
    du = max(sh.u0 - x[u], 0.0, x[u] - sh.u1); dv = max(sh.v0 - x[v], 0.0, x[v] - sh.v1)
    r = math.sqrt(0.19 * d1 * d2 / (d1 + d2))        # Fresnel radius at 1.6 GHz
    return du <= zones * r and dv <= zones * r


def image_path(tx, rx, seq):
    """bounce points and length for the sheet sequence, or None"""
    img = [tx]
    for sh in seq:
        p = img[-1].copy(); p[sh.k] = 2 * sh.c - p[sh.k]; img.append(p)
    pts = []; a = rx
    for i in range(len(seq), 0, -1):
        sh, b = seq[i - 1], img[i]
        den = b[sh.k] - a[sh.k]
        if abs(den) < 1e-12:
            return None
        t = (sh.c - a[sh.k]) / den
        if not 1e-6 < t < 1 - 1e-6:
            return None
        x = a + t * (b - a)
        u, v = OTHER[sh.k]
        d2 = float(np.linalg.norm(x - rx)); d1 = max(float(np.linalg.norm(img[-1] - rx)) - d2, 0.05)
        if not near(sh, x, max(d1, 0.05), max(d2, 0.05)) or (sh.inside(x[u], x[v]) and sh.material(x[u], x[v]) is None):
            return None
        pts.append(x); a = x
    return pts[::-1], float(np.linalg.norm(img[-1] - rx))


def path_field(tx, rx, seq, pts, L, sheets, bore, up, pol_t, pol_r, hpbw, fb):
    """complex H(f) of one path: antennas, bounces, crossings, spreading"""
    nodes = [tx] + pts + [rx]
    d0 = nodes[1] - nodes[0]; d0 = d0 / np.linalg.norm(d0)
    d1 = nodes[-2] - nodes[-1]; d1 = d1 / np.linalg.norm(d1)
    g = pattern(d0, bore, up, hpbw, fb) * pattern(d1, bore, up, hpbw, fb)
    if g < 1e-4:
        return None
    E = np.outer(np.ones(len(FQ)), pol_vectors(d0, bore, up, pol_t)).astype(complex)       # (coarse tones, 3)
    lens = [float(np.linalg.norm(nodes[i + 1] - nodes[i])) for i in range(len(nodes) - 1)]; done = 0.0
    for i in range(len(nodes) - 1):
        a, b = nodes[i], nodes[i + 1]; dv = b - a; lv = np.linalg.norm(dv); k = dv / lv
        # sheets crossed on this leg
        for sh in sheets:
            den = dv[sh.k]
            if abs(den) < 1e-12:
                continue
            t = (sh.c - a[sh.k]) / den
            if not 1e-6 < t < 1 - 1e-6:
                continue
            x = a + t * dv
            u, v = OTHER[sh.k]
            r1 = max(done + t * lv, 0.05); r2 = max(L - r1, 0.05)
            if not near(sh, x, r1, r2):
                continue
            m = sh.material(min(max(x[u], sh.u0), sh.u1), min(max(x[v], sh.v0), sh.v1))
            if m is None:
                continue
            cos = abs(k[sh.k]); _, _, tte, ttm = fresnel(m, max(cos, 1e-3), sh.k == 2)
            A = cover(sh, x, k, r1, r2)
            s, p = split(k, AX[sh.k])
            Es = E @ s; Ep = E @ p
            E = np.outer(Es * (1 - (1 - tte) * A), s) + np.outer(Ep * (1 - (1 - ttm) * A), p)
            if np.abs(E).max() < 1e-5:
                return None
        done += lv
        if i < len(seq):
            sh = seq[i]; x = nodes[i + 1]; u, v = OTHER[sh.k]; m = sh.material(min(max(x[u], sh.u0), sh.u1), min(max(x[v], sh.v0), sh.v1))
            if m is None:
                return None
            cos = abs(k[sh.k]); rte, rtm, _, _ = fresnel(m, max(cos, 1e-3), sh.k == 2)
            s, p = split(k, AX[sh.k])
            kn = k.copy(); kn[sh.k] = -kn[sh.k]
            p_out = cr(s, kn)
            Es = E @ s; Ep = E @ p
            C = cover(sh, x, k, max(done, 0.05), max(L - done, 0.05))
            E = np.outer(Es * rte * C, s) + np.outer(Ep * rtm * C, p_out)
            if np.abs(E).max() < 1e-5:
                return None
    er = pol_vectors(d1, bore, up, pol_r)
    a = E @ er
    a = np.interp(F, FQ, a.real) + 1j * np.interp(F, FQ, a.imag)
    return a * g * (C0 / (4 * np.pi * F * L)) * np.exp(-1j * K * L)


def corner(tx, rx, v, h, sheets, bore, up, pol_t, pol_r, hpbw, fb):
    """A wall v and a floor or ceiling h meeting at a right angle: one retro path through the corner line (both bounce
    orders together). Returns (length, H) or None."""
    if h.k != 2 or v.k == 2:
        return None
    m = 1 - v.k                                    # axis along the corner
    z = h.c
    above = tx[2] > z                              # looking down at a floor corner, or up at a ceiling corner
    wz0, wz1 = v.v0, v.v1
    if above and not (wz1 > z + 0.02 and wz0 <= z + 0.02) or not above and not (wz0 < z - 0.02 and wz1 >= z - 0.02):
        return None
    if (tx[v.k] - v.c) * (rx[v.k] - v.c) <= 0:
        return None
    C = np.zeros(3); C[v.k] = v.c; C[2] = z; C[m] = 0.5 * (tx[m] + rx[m])
    if not (v.u0 - 0.05 <= C[m] <= v.u1 + 0.05) or not h.inside(C[0], C[1]):
        return None
    if h.material(C[0], C[1]) is None or v.material(C[m], z + (0.05 if above else -0.05)) is None:
        return None
    T2 = tx.copy(); T2[v.k] = 2 * v.c - T2[v.k]; T2[2] = 2 * z - T2[2]
    L = float(np.linalg.norm(rx - T2))
    d0 = C - tx; l0 = np.linalg.norm(d0); d0 = d0 / l0
    d1 = C - rx; l1 = np.linalg.norm(d1); d1 = d1 / l1
    g = pattern(d0, bore, up, hpbw, fb) * pattern(d1, bore, up, hpbw, fb)
    if g < 1e-4:
        return None
    E = np.outer(np.ones(len(FQ)), pol_vectors(d0, bore, up, pol_t)).astype(complex)
    for leg, (a_, b_, k_) in enumerate(((tx, C, d0), (C, rx, -d1))):
        lv = np.linalg.norm(b_ - a_)
        for sh in sheets:
            if sh is v or sh is h:
                continue
            den = b_[sh.k] - a_[sh.k]
            if abs(den) < 1e-12:
                continue
            t = (sh.c - a_[sh.k]) / den
            if not 1e-6 < t < 1 - 1e-3:
                continue
            x = a_ + t * (b_ - a_)
            u_, w_ = OTHER[sh.k]
            r1 = max((0 if leg == 0 else l0) + t * lv, 0.05); r2 = max(L - r1, 0.05)
            if not near(sh, x, r1, r2):
                continue
            mt = sh.material(min(max(x[u_], sh.u0), sh.u1), min(max(x[w_], sh.v0), sh.v1))
            if mt is None:
                continue
            _, _, tte, ttm = fresnel(mt, abs(k_[sh.k]))
            A = cover(sh, x, k_, r1, r2)
            s_, p_ = split(k_, AX[sh.k]); Es = E @ s_; Ep = E @ p_
            E = np.outer(Es * (1 - (1 - tte) * A), s_) + np.outer(Ep * (1 - (1 - ttm) * A), p_)
        if leg == 0:                              # the two bounces at the corner
            k = d0.copy()
            for sh, x_ in ((v, C), (h, C)):
                mt = sh.material(min(max(x_[OTHER[sh.k][0]], sh.u0), sh.u1), min(max(x_[OTHER[sh.k][1]] + (0 if sh is h else (0.05 if above else -0.05)), sh.v0), sh.v1))
                if mt is None:
                    return None
                rte, rtm, _, _ = fresnel(mt, abs(k[sh.k]))
                s_, p_ = split(k, AX[sh.k]); kn = k.copy(); kn[sh.k] = -kn[sh.k]; p_o = cr(s_, kn)
                Es = E @ s_; Ep = E @ p_
                if sh is v:                       # the wall goes on past the corner in the mirrored picture: cover it as endless there
                    w2 = Sheet(sh.name, sh.k, sh.c, sh.u0, sh.u1, -1e3 if above else sh.v0, sh.v1 if above else 1e3, sh.m)
                else:
                    w2 = sh
                Cv = cover(w2, x_, k, L / 2, L / 2)
                E = np.outer(Es * rte * Cv, s_) + np.outer(Ep * rtm * Cv, p_o)
                k = kn
    er = pol_vectors(d1, bore, up, pol_r)
    a = E @ er
    if np.abs(a).max() < 1e-5:
        return None
    a = np.interp(F, FQ, a.real) + 1j * np.interp(F, FQ, a.imag)
    return L, a * g * (C0 / (4 * np.pi * F * L)) * np.exp(-1j * K * L)


def sequences(sheets, side, max_order=4):
    """candidate bounce orders for one side: single, wall+level, wall+wall, wall+wall+wall and the mirrored feet"""
    k = dict(west=0, east=0, front=1, back=1)[side]
    vert = [s for s in sheets if s.k == k and s.m != "metal" or s.k == k and s.tag in ("unit", "car")]
    flat = [s for s in sheets if s.k == 2 and s.tag in ("slab", "ground", "ceiling")]
    outer = next(s for s in sheets if s.name == dict(front="facade").get(side, side))
    behind = [s for s in vert if s.tag in ("neighbour", "garden", "street")]
    ground = [s for s in flat if s.tag == "ground"]
    seqs = [(s,) for s in vert + flat]
    for v in vert:
        for h in flat:
            if v.name != h.name:
                seqs.append((v, h))               # floor and ceiling corners: one retro path each, see corner()
    for a, b in itertools.permutations(vert, 2):
        if abs(a.c - b.c) > 0.05:
            seqs.append((a, b))
    for b in behind:
        seqs += [(outer, b, outer), (b, outer, b)]
    for w in vert:
        if w.tag == "inner":
            seqs.append((w, outer, w))
    if max_order >= 4:
        for b in behind:
            for h in ground:
                seqs += [(outer, b, h, outer), (outer, h, b, outer)]
    return seqs


def echoes(tx, rx, side, sheets, seqs, pol="VV", bore=None, up=None, hpbw=65.0, fb=20.0, keep=None, pitch=0.0):
    """H(f) summed over the paths of one pair. keep(seq) chooses paths (own wall, outside only...)."""
    inward = dict(west=np.array([1.0, 0, 0]), east=np.array([-1.0, 0, 0]), front=np.array([0, 1.0, 0]), back=np.array([0, -1.0, 0]))[side]
    if bore is None:
        c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))     # pitch > 0 looks down
        bore = c * inward + np.array([0, 0, -s]); up = s * inward + np.array([0, 0, c])
    tx = np.asarray(tx, float); rx = np.asarray(rx, float)
    H = np.zeros(len(F), complex); got = []
    for seq in seqs:
        if keep is not None and not keep(seq):
            continue
        if len(seq) == 2 and seq[1].k == 2 and seq[0].k != 2:
            r = corner(tx, rx, seq[0], seq[1], sheets, bore, up, pol[0], pol[1], hpbw, fb)
            if r is not None:
                H += r[1]; got.append((tuple(s.name for s in seq), r[0], r[1]))
            continue
        r = image_path(tx, rx, seq)
        if r is None:
            continue
        pts, L = r
        h = path_field(tx, rx, seq, pts, L, sheets, bore, up, pol[0], pol[1], hpbw, fb)
        if h is None:
            continue
        H += h; got.append((tuple(s.name for s in seq), L, h))
    return H, got


WIN = blackmanharris(len(F)); WIN = WIN / WIN.mean()
NFFT = 4096
DL = C0 / (NFFT * (F[1] - F[0]))


def range_profile(H, L):
    """complex echo at path lengths L (m), from H(f) on the 401 tones"""
    P = np.fft.ifft(H * WIN, n=NFFT)
    i = L / DL; i0 = np.floor(i).astype(int) % NFFT; w = i - np.floor(i)
    return ((1 - w) * P[i0] + w * P[(i0 + 1) % NFFT]) * np.exp(2j * np.pi * F[0] * L / C0)


def side_frame(side):
    D = next(w["at"] for w in V.WALLS if w["name"] == "back")
    length = 15.0 if side in ("front", "back") else D

    def house(s, u, z):
        """s along the side, u metres outside the wall, z height"""
        return dict(front=np.array([s, -u, z]), back=np.array([s, D + u, z]), west=np.array([-u, s, z]), east=np.array([15.0 + u, s, z]))[side]
    return house, length, D


def profile(side, a, heights, sheets, seqs, keep=None, pol="VV", hpbw=65.0, fb=20.0, ds=0.2, pitch=0.0, dmax=10.0, dx=0.1, stretch=None, ref_out=True):
    """mean echo strength by depth, the way the maps do it: coherent over pairs at one place along the side, one height
    pair at a time. Returns depth grid, dB against the outer wall's own echo, corrected for distance like the maps."""
    house, length, D = side_frame(side)
    d = np.arange(-0.3, dmax, 0.02)
    if stretch is None:
        stretch = (0.6, length - 0.6)
    xs = np.arange(stretch[0], stretch[1] + 1e-9, ds)
    M = np.zeros((len(xs), len(d)))
    for i, s in enumerate(xs):
        acc = []
        for z1, z2 in heights:
            p = np.zeros(len(d), complex)
            for off in (-0.05, 0.05):
                t = house(s - off, a, z1); r = house(s + off, a, z2)
                H, _ = echoes(t, r, side, sheets, seqs, pol, hpbw=hpbw, fb=fb, keep=keep, pitch=pitch)
                p += range_profile(H, 2 * (a + d))
            acc.append(np.abs(p / 2) ** 2)
        M[i] = np.mean(acc, 0)
    ref = 1.0
    if ref_out:
        z = heights[0][0] if heights[0][0] < 2.9 else 2.0
        outer = next(s for s in sheets if s.name == dict(front="facade").get(side, side))
        vals = []
        for s in np.arange(1.0, length - 1.0, 0.5):
            t = house(s - 0.05, a, heights[0][0]); r = house(s + 0.05, a, heights[0][1])
            H, _ = echoes(t, r, side, sheets, [(outer,)], pol, hpbw=hpbw, fb=fb, pitch=pitch)
            u = 0.5 * (t[1 if side in ("west", "east") else 0] + r[1 if side in ("west", "east") else 0])
            zz = 0.5 * (heights[0][0] + heights[0][1])
            if outer.material(u, zz) == "out":
                vals.append(abs(range_profile(H, np.array([2 * a]))[0]))
        ref = np.median(vals) if vals else 1.0
    return xs, d, 10 * np.log10(M / ref ** 2 + 1e-30) + 20 * np.log10(np.maximum(a + d, 0.05))[None, :]


if __name__ == "__main__":
    S = scene()
    out = next(s for s in S if s.name == "east")
    # one wall, straight on: the image method must give slab reflection times spreading
    H, got = echoes([16.0, 3.0, 1.5], [16.0, 3.0, 1.5], "east", S, [(out,)], "VV")
    R = fresnel("out", 1.0, False)[0]; R = np.interp(F, FQ, R.real) + 1j * np.interp(F, FQ, R.imag)
    assert abs(abs(H[200]) / (abs(R[200]) * C0 / (4 * np.pi * F[200] * 2.0)) - 1) < 0.08, "mirror check: a big flat wall, straight on, gives slab reflection times spreading (edges ripple a few percent)"
    # a corner: wall and floor give one path, length from the image of the image
    flo = next(s for s in S if s.name == "slab1")
    seqs = sequences(S, "east")
    print("sheets", len(S), "bounce orders east", len(seqs))
    # G502 east from 1.83 m, one row 2.0 m: the maps found garden wall -25, neighbour -17, inner wall -34 dB
    import time; t0 = time.time()
    xs, d, M = profile("east", 1.83, [(2.0, 2.0)], scene(), seqs, pol="VV", ds=0.3, stretch=(1.0, 7.0))
    g, n = V.GAPS["east"], V.OUT["neighbours"]["east"]["d"]
    pk = lambda c: float(np.median(M[:, np.abs(d - c) <= 0.12].max(1)))
    dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1)
    print(f"model east 1.83 m row 2.0: garden wall {pk(g - dO):.0f}, neighbour {pk(n - dO):.0f}, neighbour by the back {pk(n - 1.83 - dO):.0f}, inner wall 1.63 m {pk(1.63):.0f} dB   (ray tracer, 2D diffraction and all: -25, -17, -27, -34)  [{time.time() - t0:.0f} s]")
