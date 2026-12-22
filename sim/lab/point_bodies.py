"""People and the cat as point scatterers coupled to the radar through Sionna one-way channels (simulated).

Why: Sionna RT returns the image of an infinite mirror from any flat facet it hits (sigma = pi d^2 whatever the facet
size; measured 2026-12-14: a 0.1 m and a 1 m metal plate at 3 m both give +14.5 dBsm). Mesh bodies therefore echo 20
to 50 dB too strong. Here the house stays in Sionna (walk.py with NOPEOPLE=1, tag _house) and each body part becomes
one point scatterer with the geometric-optics ellipsoid RCS (Ram et al. 2010 used the same split: primitive-based
human, wall from a field solver). The body echo of radar pair (t, r) is the bistatic radar equation written with
Sionna's one-way channels, which already hold lambda / (4 pi d), the walls and the multipath:

    H_body(t, r, f) = sum_p  Gamma * sqrt(4 pi sigma_p) / lambda_c * h(p -> t, f) * h(p -> r, f) * exp(j 2 pi f 2 s_p / c)

sigma_p is the ellipsoid RCS for the direction from the part to the pair, s_p how far the specular point on the
ellipsoid sits in front of its centre toward the radar, Gamma the skin reflection coefficient. Limits: the aspect is
taken along the direct line (multipath arriving from other directions sees the same sigma); the RCS is the optical
formula, while legs and the cat are only 1 to 3 wavelengths across; parts do not shadow each other.

Usage: python sim/lab/point_bodies.py selftest
       python sim/lab/point_bodies.py run        # walk_{A,B,C}_bnd_hyb.npz from walk_A_bnd_house.npz
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("NOPEOPLE", "1")
os.environ.setdefault("ELEMENT", "tr38901")
import numpy as np
import villa as V
import walk as W

C0 = 299792458.0
LAMC = C0 / W.FC
EPS_SKIN = 37.5 - 10.4j          # dry skin near 3 GHz (Gabriel et al. 1996, approx.; eps'' = sigma / (omega eps0), sigma 1.74 S/m)
GAMMA = (1 - np.sqrt(EPS_SKIN)) / (1 + np.sqrt(EPS_SKIN))     # normal incidence, |Gamma|^2 = 0.53
HOUSE = os.environ.get("HOUSE_TAG", "_house")
OUT = os.environ.get("OUT_TAG", "_hyb")
MOVE = os.environ.get("WALK_MOVE", "0.3")
DEPTH = int(os.environ.get("DEPTH1", "6"))
RAYS = int(os.environ.get("RAYS1", "200000"))
CHUNK = int(os.environ.get("RX_CHUNK", "640"))


def parts(frame):
    """(target, centre, semi-axes) for every body part in frame A, B or C, moved as walk.build moves the boxes."""
    out = []
    for p in V.PEOPLE:
        b = np.array(p["box"], float)
        if frame in "BC" and "move" in p:
            dx, dy, dz = p["move"]
            if MOVE and p["name"].startswith("P2"):
                dx = float(MOVE)
            k = 2 if frame == "C" else 1
            b += [k * dx, k * dx, k * dy, k * dy, k * dz, k * dz]
        out += [(p["name"], np.array(c, float), np.array(ax, float)) for c, ax in W.body_parts(b, p["cls"])]
    return out


def ellipsoid_rcs(ax, u):
    """Optical-region RCS (m^2) of an ellipsoid with semi-axes ax along x, y, z seen from unit direction u, and the
    distance (m) of its specular point in front of the centre (the support function)."""
    q = (ax[None] ** 2 * u ** 2).sum(-1)
    return np.pi * np.prod(ax) ** 2 / q ** 2, np.sqrt(q)


def one_way(xml, objs, src, pos, shifts=None):
    """Sionna one-way channel h[frame, source, position, f] from point sources (iso, V) to radar positions (the
    panel's element and orientation), built as walk.run_window builds two-way channels. shifts[g, j] moves source j
    for frame g without retracing: each path's length changes by -u.shift, u its departure direction (first order;
    error |shift|^2 / (2 L1), 0.002 rad for 3 cm at 1 m). One trace for all frames means a path the tracer missed is
    missed in every frame, so it cannot show up as motion."""
    shifts = np.zeros((1, len(src), 3)) if shifts is None else np.asarray(shifts, float)
    import mitsuba as mi
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    import ray_share, edge_fix, seam_rays, seams             # as in walk.run_window, since 2026-12-22 08:55
    h = np.zeros((len(shifts), len(src), len(pos), len(W.FREQS)), np.complex64); n_paths = 0
    for c0 in range(0, len(pos), CHUNK):
        rxw = pos[c0:c0 + CHUNK]
        sc = load_scene(xml, merge_shapes=False); W.materials(sc, objs); sc.frequency = W.FC
        sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
        sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=W.ELEMENT, polarization="V")
        ori = mi.Point3f(float(np.radians(90.0 - W.YAW_DEG)), 0.0, 0.0)
        for i, p in enumerate(src):
            sc.add(Transmitter(name=f"t{i}", position=mi.Point3f(*map(float, p))))
        for i, p in enumerate(rxw):
            sc.add(Receiver(name=f"r{i}", position=mi.Point3f(*map(float, p)), orientation=ori))
        axis_id = {"x": 1, "y": 0, "z": 2}
        idmap = {sc.get(n).object_id: (o["t"], o["eps"], axis_id[o["axis"]])
                 for n, o in objs.items() if o["eps"] is not None and o["axis"] is not None}
        paths = PathSolver()(sc, max_depth=DEPTH, samples_per_src=RAYS, los=True, specular_reflection=True,
                             refraction=True, diffuse_reflection=False, diffraction=W.DIFFRACTION,
                             edge_diffraction=W.DIFFRACTION, synthetic_array=True)
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        nr, ns = len(rxw), len(src)
        a = np.asarray(a).reshape(nr, ns, -1); tau = np.asarray(tau).reshape(nr, ns, -1)
        valid = np.asarray(paths.valid.numpy()).reshape(nr, ns, -1).astype(bool)
        inter = np.asarray(paths.interactions.numpy()).reshape(-1, nr, ns, tau.shape[-1])
        verts = np.asarray(paths.vertices.numpy()).reshape(-1, nr, ns, tau.shape[-1], 3)
        objects = np.asarray(paths.objects.numpy()).reshape(-1, nr, ns, tau.shape[-1])
        a = seams.apply(a[:, :, None], inter, verts, objects, tau, valid, xml, sc, list(objs))[:, :, 0]
        dtau = W.slab_delay(objects, inter, verts, np.asarray(src, np.float32), idmap) / C0
        m = valid & (np.abs(a) > 0); n_paths += int(m.sum())
        print(f"  chunk {c0 // CHUNK + 1} of {-(-len(pos) // CHUNK)}: {len(src)} sources, {int(m.sum())} paths", flush=True)
        df = (W.FREQS - W.FC)[None, :]
        for i in range(nr):
            for j in range(ns):
                k = m[i, j]
                if k.any():
                    v1 = np.where((inter[0, i, j, k] != 0)[:, None], verts[0, i, j, k], np.asarray(rxw[i], np.float32)[None])
                    u = v1 - np.asarray(src[j])[None]; u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-12
                    base = a[i, j, k][:, None] * np.exp(-2j * np.pi * df * (tau[i, j, k] + dtau[i, j, k])[:, None])
                    for g in range(len(shifts)):
                        h[g, j, c0 + i] = (base * np.exp(2j * np.pi * W.FREQS[None, :] * (u @ shifts[g, j])[:, None] / C0)).sum(0)
    return h, n_paths


def body_term(pl, h, it, ir, tx, rx, f):
    """Sum over parts of the two-way point-scatterer echo for every pair (bistatic radar equation, see module doc)."""
    H = np.zeros((len(it), len(f)), np.complex64)
    mid = (tx + rx) / 2
    for p, (_, c, ax) in enumerate(pl):
        d = mid - c[None]; u = d / np.linalg.norm(d, axis=1, keepdims=True)
        sig, s = ellipsoid_rcs(ax, u)
        g = GAMMA * np.sqrt(4 * np.pi * sig) / LAMC
        H += (g[:, None] * h[p, it] * h[p, ir] * np.exp(2j * np.pi * f[None, :] * 2 * s[:, None] / C0)).astype(np.complex64)
    return H * W.ELEMENT_SCALE


def selftest():
    """Free space, colocated pair at distance d from a sphere of radius a: |H|^2 must equal the radar equation
    sigma lambda^2 / ((4 pi)^3 d^4) with sigma = pi a^2 |Gamma|^2 (the ELEMENT_SCALE gain is taken out)."""
    d, a = 5.0, 0.2
    f = W.FREQS
    hfs = (LAMC / (4 * np.pi * d) * np.exp(-2j * np.pi * f * d / C0))[None, None, :]   # (part, position, f)
    pl = [("s", np.zeros(3), np.array([a, a, a]))]
    tx = rx = np.array([[0.0, -d, 0.0]])
    H = body_term(pl, hfs, np.array([0]), np.array([0]), tx, rx, f) / W.ELEMENT_SCALE
    want = np.pi * a * a * abs(GAMMA) ** 2 * LAMC ** 2 / ((4 * np.pi) ** 3 * d ** 4)
    got = float(np.mean(np.abs(H) ** 2))
    assert abs(10 * np.log10(got / want)) < 1e-3, (got, want)
    sig, s = ellipsoid_rcs(np.array([0.3, 0.1, 0.1]), np.array([[1.0, 0, 0], [0, 1.0, 0]]))
    assert np.allclose(sig, [np.pi * 0.01 ** 2 / 0.3 ** 2, np.pi * 0.3 ** 2]) and np.allclose(s, [0.3, 0.1])
    for fr in "ABC":
        tot = {}
        for n, c, ax in parts(fr):
            tot[n] = tot.get(n, 0) + ellipsoid_rcs(ax, np.array([[0, -1.0, 0]]))[0][0] * abs(GAMMA) ** 2
        if fr == "A":
            print("body RCS seen from the walk (broadside, modelled): " + ", ".join(f"{n} {10*np.log10(v):.1f} dBsm" for n, v in tot.items()))
    print(f"|Gamma|^2 skin = {abs(GAMMA)**2:.3f}; free-space radar equation reproduced to 1e-3 dB; selftest ok")


def run():
    t0 = time.time()
    d = np.load(os.path.join(W.DATA, f"walk_A_bnd{HOUSE}.npz"))
    Hh, tx, rx, f = d["H"], d["tx"].astype(np.float64), d["rx"].astype(np.float64), d["freqs"]
    pos, inv = np.unique(np.round(np.concatenate([tx, rx]), 3), axis=0, return_inverse=True)
    inv = inv.ravel(); it, ir = inv[:len(tx)], inv[len(tx):]
    xml, objs = W.build("A_bnd")
    assert not any(n.startswith("live_P") or n.startswith("live_cat") for n in objs), "house scene still has people"
    print(f"house {Hh.shape}, {len(pos)} radar positions, depth {DEPTH}, rays {RAYS}", flush=True)
    PA = parts("A"); walker = np.array([n.startswith("P2") for n, _, _ in PA])
    PL = {fr: parts(fr) for fr in "ABC"}
    sh = np.array([[c - c0 for (_, c, _), (_, c0, _) in zip(PL[fr], PA)] for fr in "ABC"])
    sh[:, walker] = 0                                           # the walker is traced again in each frame
    # Each one-way trace is cached on disk as soon as it ends, so a run stopped at the assembly step (2026-12-14: the
    # three-row run was stopped for low memory there, 12 GB resident) restarts without tracing again.
    import hashlib
    src_A = np.array([c for _, c, _ in PA]); src_w = np.array([c for fr in "BC" for (nm, c, _) in PL[fr] if nm.startswith("P2")])
    hsh = hashlib.md5(pos.tobytes() + src_A.tobytes() + src_w.tobytes() + np.asarray(sh).tobytes()
                      + open(xml, "rb").read() + repr(sorted(objs.items())).encode()   # scene file and its wall materials
                      + repr((HOUSE, DEPTH, RAYS, getattr(W, "DIFFRACTION", None), W.FC, getattr(W, "ELEMENT", None), len(W.FREQS))).encode()).hexdigest()[:10]
    cA, cW = (os.path.join(W.DATA, f"pb_cache_{k}{OUT}_{hsh}.npy") for k in ("hA", "hW"))   # any change of geometry, positions or trace settings retraces
    def save(path, arr):                                       # write then rename, so a killed save leaves no half file
        np.save(path + ".part.npy", arr); os.replace(path + ".part.npy", path)
    if os.path.exists(cA):
        hA = np.load(cA); print(f"one-way trace, frame A positions: loaded {cA}", flush=True)
    else:
        hA, n = one_way(xml, objs, src_A, pos, sh); hA = hA.astype(np.complex64); save(cA, hA)
        print(f"one-way trace, frame A positions: {len(PA)} parts, {n} paths, {time.time() - t0:.0f} s", flush=True)
    if os.path.exists(cW):
        hW = np.load(cW); print(f"one-way trace, walker in B and C: loaded {cW}", flush=True)
    else:
        hW, n = one_way(xml, objs, src_w, pos); hW = hW.astype(np.complex64); save(cW, hW)
        print(f"one-way trace, walker in B and C: {len(src_w)} parts, {n} paths, {time.time() - t0:.0f} s", flush=True)
    nw = int(walker.sum())
    import gc, drjit as dr
    gc.collect(); dr.flush_malloc_cache()                       # hand the tracer's memory cache back before assembly
    for g, fr in enumerate("ABC"):
        h = hA[g].copy()
        if fr != "A":
            h[walker] = hW[0][(g - 1) * nw:g * nw]
        Hb = body_term(PL[fr], h, it, ir, tx, rx, f)
        out = os.path.join(W.DATA, f"walk_{fr}_bnd{OUT}.npz")
        np.savez(out, H=(Hh + Hb).astype(np.complex64), tx=d["tx"], rx=d["rx"], freqs=f, Hbody=Hb.astype(np.complex64),
                 parts=np.array([[*c, *ax] for _, c, ax in PL[fr]]), part_names=np.array([nm for nm, _, _ in PL[fr]]))
        e = 10 * np.log10(np.mean(np.abs(Hb) ** 2) / np.mean(np.abs(Hh) ** 2))
        print(f"frame {fr}: body/house energy {e:.1f} dB -> {out}", flush=True)


if __name__ == "__main__":
    selftest() if sys.argv[1] == "selftest" else run()
