"""E3: fake building in Sionna RT 2.2.1, radar data from four truck sides.

Walls are single planes at the wall centre line with an ITU material and a slab thickness
(Sionna's thin-slab model). Trucks drive 3 m from each side. Each truck has a sparse row of
transmitters (1 m apart) and a dense row of receivers (5 cm apart), so one ray trace per
transmitter serves every receiver. One antenna row per floor (z = 1.5 m and 4.5 m).

Output per (height, case): e3/data_<z>_<case>.npz with H[rx, tx, f] (complex channel response,
1 to 3 GHz), positions and side labels. Cases: 'bldg' (building, people still),
'breath' (people moved 5 mm), 'empty' (ground only, the free-space reference for shadow mode).

Usage (desktop, ~/clew): python sim/e3_scene.py build | test | gen
"""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import building as B

OUT = os.path.expanduser("~/clew/e3")
SCN = os.path.join(OUT, "scene")
F0, F1, NF = 1.0e9, 3.0e9, 401                 # 5 MHz steps: 60 m unambiguous path length
FREQS = np.linspace(F0, F1, NF)
STANDOFF = 3.0
HEIGHTS = [1.5, 4.5]
RX_DZ = -0.15                                  # receiver row 15 cm below transmitter row


def write_ply(path, quads):
    verts, faces = [], []
    for q in quads:
        b = len(verts); verts += list(q); faces += [(b, b + 1, b + 2)] if len(q) == 3 else [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    v = np.asarray(verts, "<f4")
    fdt = np.dtype([("n", "u1"), ("i", "<i4", (3,))])
    fa = np.zeros(len(faces), fdt); fa["n"] = 3; fa["i"] = faces
    hdr = ("ply\nformat binary_little_endian 1.0\n"
           f"element vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\n"
           f"element face {len(fa)}\nproperty list uchar int vertex_indices\nend_header\n")
    with open(path, "wb") as f:
        f.write(hdr.encode()); f.write(v.tobytes()); f.write(fa.tobytes())


def box_quads(x0, x1, y0, y1, z0, z1):
    return [[(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
            [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
            [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
            [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
            [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]


def build(walls=None, tag="true"):
    """Write meshes + XML. `walls` lets E5 pass moved walls. Returns the XML path."""
    walls = B.WALLS if walls is None else walls
    d = os.path.join(SCN, tag); os.makedirs(os.path.join(d, "meshes"), exist_ok=True)
    groups = {}
    for w in walls:
        key = (w["mat"], w["t"])
        for s0, s1, z0, z1 in B.wall_pieces(w):
            if w["axis"] == "x":
                q = [(s0, w["at"], z0), (s1, w["at"], z0), (s1, w["at"], z1), (s0, w["at"], z1)]
            else:
                q = [(w["at"], s0, z0), (w["at"], s1, z0), (w["at"], s1, z1), (w["at"], s0, z1)]
            groups.setdefault(key, []).append(q)
    for s in B.SLABS:
        for x0, x1, y0, y1 in s["rects"]:
            groups.setdefault((s["mat"], s["t"]), []).append(
                [(x0, y0, s["z"]), (x1, y0, s["z"]), (x1, y1, s["z"]), (x0, y1, s["z"])])
    g = 15.0
    groups[("medium_dry_ground", 1.0)] = [[(-g, -g, 0), (12 + g, -g, 0), (12 + g, 8 + g, 0), (-g, 8 + g, 0)]]
    xml = ['<scene version="2.1.0">']
    for k, ((mat, t), quads) in enumerate(groups.items()):
        write_ply(os.path.join(d, "meshes", f"g{k}.ply"), quads)
        xml.append(f'<bsdf type="itu-radio-material" id="m{k}"><string name="type" value="{mat}"/>'
                   f'<float name="thickness" value="{t}"/></bsdf>')
        xml.append(f'<shape type="ply" id="g{k}_{mat}"><string name="filename" value="meshes/g{k}.ply"/>'
                   f'<boolean name="face_normals" value="true"/><ref id="m{k}" name="bsdf"/></shape>')
    for p in B.PEOPLE:
        write_ply(os.path.join(d, "meshes", f"{p['name']}.ply"), box_quads(*p["box"]))
    xml.append("</scene>")
    path = os.path.join(d, "building.xml")
    open(path, "w").write("\n".join(xml))
    return path


def truck_rows(z):
    """Transmitter and receiver positions with side labels 0=S,1=E,2=N,3=W."""
    s = STANDOFF; tx, txs, rx, rxs = [], [], [], []
    lines = [(0, (-s, -s), (12 + s, -s)), (1, (12 + s, -s + 1), (12 + s, 8 + s - 1)),
             (2, (12 + s, 8 + s), (-s, 8 + s)), (3, (-s, 8 + s - 1), (-s, -s + 1))]
    for side, a, b in lines:
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); u = (b - a) / L
        for t in np.arange(0, L + 1e-9, 1.0):
            tx.append([*(a + t * u), z]); txs.append(side)
        for t in np.arange(0, L + 1e-9, 0.05):
            rx.append([*(a + t * u), z + RX_DZ]); rxs.append(side)
    return np.array(tx), np.array(txs), np.array(rx), np.array(rxs)


X_WALLS = sorted({w["at"] for w in B.WALLS if w["axis"] == "x"})
Y_WALLS = sorted({w["at"] for w in B.WALLS if w["axis"] == "y"})
EPS = {"concrete": 5.24, "brick": 3.91}


def wall_delay(verts, inter, tx):
    """Extra path (m) each path picks up inside walls: sum over refractions of
    t * (sqrt(er - sin^2) - cos), the slab group delay that Sionna's thin-slab model leaves out.
    verts [D, rx, tx, P, 3], inter [D, rx, tx, P], tx [ntx, 3]."""
    D = inter.shape[0]
    extra = np.zeros(inter.shape[1:], np.float32)
    prev = np.broadcast_to(tx[None, :, None, :], verts.shape[1:]).astype(np.float32)
    for d in range(D):
        v = verts[d]; u = v - prev
        ref = inter[d] == 4
        on_slab = (np.abs(v[..., 2] - 3.0) < 2e-3) | (np.abs(v[..., 2] - 6.0) < 2e-3)
        dx_w = np.min(np.abs(v[..., 1:2] - np.array(X_WALLS)), -1)      # distance to x-wall planes (y = at)
        dy_w = np.min(np.abs(v[..., 0:1] - np.array(Y_WALLS)), -1)
        on_x = ~on_slab & (dx_w < 2e-3); on_y = ~on_slab & ~on_x & (dy_w < 2e-3)
        ext_x = on_x & ((np.abs(v[..., 1]) < 2e-3) | (np.abs(v[..., 1] - 8) < 2e-3))
        ext_y = on_y & ((np.abs(v[..., 0]) < 2e-3) | (np.abs(v[..., 0] - 12) < 2e-3))
        L = np.linalg.norm(u, axis=-1) + 1e-12
        cos = np.where(on_slab, np.abs(u[..., 2]), np.where(on_x, np.abs(u[..., 1]), np.abs(u[..., 0]))) / L
        t = np.where(on_slab, B.SLAB_T, np.where(ext_x | ext_y, B.EXT_T, B.INT_T))
        er = np.where(on_slab | ext_x | ext_y, EPS["concrete"], EPS["brick"])
        e = t * (np.sqrt(er - (1 - cos ** 2)) - cos)
        extra += np.where(ref & (on_slab | on_x | on_y), e, 0).astype(np.float32)
        prev = np.where((inter[d] > 0)[..., None], v, prev)
    return extra


def cfr_from_paths(paths, tx, freqs, fc, patch=True):
    """H[rx, tx, f] = sum_paths a * exp(-j2 pi (f - fc) (tau + dtau)), a from cir() (carrier phase included).
    With patch=False this equals Sionna's own cfr evaluated at the baseband offsets f - fc (test())."""
    # cir() gives the baseband coefficients that Sionna's own cfr() sums (paths.a differs by a
    # per-path phase factor; checked 10 Dec 2026, own sum vs cfr rel. error 2e-6)
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a = np.asarray(a); nrx, ntx = a.shape[0], a.shape[2]
    a = a.reshape(nrx, ntx, -1)
    tau = np.asarray(tau).reshape(nrx, ntx, -1)
    valid = np.asarray(paths.valid.numpy()).reshape(nrx, ntx, -1).astype(bool)
    if patch:
        inter = np.asarray(paths.interactions.numpy()).reshape(-1, nrx, ntx, tau.shape[-1])
        verts = np.asarray(paths.vertices.numpy()).reshape(-1, nrx, ntx, tau.shape[-1], 3)
        dtau = wall_delay(verts, inter, tx) / 299792458.0
    else:
        dtau = np.zeros_like(tau)
    m = valid & (np.abs(a) > 0)
    link = np.broadcast_to((np.arange(nrx)[:, None] * ntx + np.arange(ntx)[None, :])[..., None], m.shape)[m]
    am, tm, dm = a[m].astype(np.complex64), tau[m], dtau[m]
    H = np.zeros((nrx * ntx, len(freqs)), np.complex64)
    f = freqs[None, :]
    for s in range(0, len(am), 40000):
        sl = slice(s, s + 40000)
        # cir()'s a already carries exp(-j2pi fc tau) (measured 12 Dec 2026: angle(a) = -2pi fc tau to 1e-3 rad), so only
        # the offset from the carrier is applied here; the old (f * tau) form added the carrier phase a second time
        c = am[sl, None] * np.exp(-2j * np.pi * (f - fc) * (tm[sl, None] + dm[sl, None])).astype(np.complex64)
        np.add.at(H, link[sl], c)
    return H.reshape(nrx, ntx, len(freqs)), (float(np.mean(dtau[m] > 0)) if patch else 0.0)


def simulate(xml, z, people_shift=None, empty=False, tx=None, rx=None, depth=3, rays=10**6,
             diffraction=False, freqs=FREQS, walls_tag="true", patch=True, check=False,
             deterministic=False, edge_diffraction=False, scattering=0.0):
    import mitsuba as mi
    from sionna.rt import (load_scene, PlanarArray, Transmitter, Receiver, PathSolver,
                           SceneObject, RadioMaterial)
    scene = load_scene(xml, merge_shapes=False)
    if empty:
        scene.edit(remove=[n for n in list(scene.objects) if "ground" not in n])
    elif people_shift is not None:
        human = RadioMaterial("human", relative_permittivity=50.0, conductivity=1.5, thickness=0.25)
        objs = []
        for p in B.PEOPLE:
            objs.append(SceneObject(fname=os.path.join(os.path.dirname(xml), "meshes", f"{p['name']}.ply"),
                                    name=p["name"], radio_material=human))
        scene.edit(add=objs)
        if people_shift:
            for p in B.PEOPLE:
                o = scene.get(p["name"]); o.position = o.position + mi.Point3f(0, people_shift, 0)
    scene.frequency = 2.0e9
    if scattering > 0:                      # diffuse scattering share of reflected energy (all materials)
        for o in scene.objects.values():
            o.radio_material.scattering_coefficient = scattering
    scene.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    if tx is None:
        tx, _, rx, _ = truck_rows(z)
    for i, p in enumerate(tx):
        scene.add(Transmitter(name=f"tx{i}", position=mi.Point3f(*map(float, p))))
    for i, p in enumerate(rx):
        scene.add(Receiver(name=f"rx{i}", position=mi.Point3f(*map(float, p))))
    t0 = time.time()
    # deterministic=True: without it two runs of the same scene differ by ~0.1% (ray sampling),
    # which is the same size as a 5 mm breathing change (measured 10 Dec 2026)
    paths = PathSolver(deterministic=deterministic)(scene, max_depth=depth, samples_per_src=rays, los=True,
                         specular_reflection=True, refraction=True, diffuse_reflection=scattering > 0,
                         diffraction=diffraction, edge_diffraction=edge_diffraction, synthetic_array=True)
    H, frac = cfr_from_paths(paths, np.asarray(tx, np.float32), freqs, scene.frequency, patch=patch)
    if check:
        Hs = np.asarray(paths.cfr(frequencies=mi.Float(freqs - float(np.asarray(scene.frequency).ravel()[0])), normalize_delays=False, out_type="numpy"))
        Hs = Hs.reshape(len(rx), len(tx), len(freqs))
        H0, _ = cfr_from_paths(paths, np.asarray(tx, np.float32), freqs, scene.frequency, patch=False)
        print(f"check: own sum vs Sionna cfr rel. error {np.linalg.norm(H0 - Hs) / np.linalg.norm(Hs):.2e}; "
              f"paths with wall delay {frac:.2f}; patched vs unpatched rel. diff "
              f"{np.linalg.norm(H - H0) / np.linalg.norm(H0):.2f}", flush=True)
    t1 = time.time()
    return H, t1 - t0


def test():
    xml = build()
    tx, txs, rx, rxs = truck_rows(1.5)
    H, dt = simulate(xml, 1.5, people_shift=0.0, tx=tx[:8], rx=rx, depth=5, rays=10**5, check=True)
    print(f"tx=8 rx={len(rx)} depth=5: {dt:.2f} s", flush=True)


def sim_batched(xml, z, tx, rx, batch=8, **kw):
    Hs, tt = [], 0.0
    for b in range(0, len(tx), batch):
        H, dt = simulate(xml, z, tx=tx[b:b + batch], rx=rx, **kw); Hs.append(H); tt += dt
    return np.concatenate(Hs, axis=1), tt


def gen(depth=5, rays=10**5):
    xml = build()
    meta = {}
    for z in HEIGHTS:
        tx, txs, rx, rxs = truck_rows(z)
        for case, kw in [("bldg", dict(people_shift=0.0)), ("breath", dict(people_shift=0.005)),
                         ("empty", dict(empty=True))]:
            H, dt = sim_batched(xml, z, tx, rx, depth=depth, rays=rays, **kw)
            np.savez(os.path.join(OUT, f"data_{z}_{case}.npz"), H=H, tx=tx, txs=txs, rx=rx, rxs=rxs,
                     freqs=FREQS)
            meta[f"{z}_{case}"] = dict(seconds=round(dt, 2), shape=list(H.shape), depth=depth, rays=rays)
            print(z, case, f"{dt:.1f} s", H.shape, flush=True)
    json.dump(meta, open(os.path.join(OUT, "gen_meta.json"), "w"), indent=1)


def gen_people(depth=5, rays=10**5):
    """Still and breathing cases with a deterministic solver, for the people layer."""
    xml = build()
    for z in HEIGHTS:
        tx, txs, rx, rxs = truck_rows(z)
        for case, shift in (("bldgD", 0.0), ("breathD", 0.005)):
            # deterministic mode needs ~86 kB per ray per TX (measured: 34 GB for 4 TX x 1e5 rays); 1 TX x 2e4 rays fits in 8 GB (5e4 did not)
            H, dt = sim_batched(xml, z, tx, rx, batch=1, depth=depth, rays=2 * 10**4, people_shift=shift, deterministic=True)
            np.savez(os.path.join(OUT, f"data_{z}_{case}.npz"), H=H, tx=tx, txs=txs, rx=rx, rxs=rxs, freqs=FREQS)
            print(z, case, f"{dt:.1f} s", flush=True)


def gen_b2(depth=5):
    """Held-out building 2 (run with CLEW_BLDG=2): same deterministic settings as bldgD, own scene folder."""
    assert B.WALLS[4]["name"] == "g_y3.0", "set CLEW_BLDG=2"
    xml = build(tag="b2")
    for z in HEIGHTS:
        tx, txs, rx, rxs = truck_rows(z)
        H, dt = sim_batched(xml, z, tx, rx, batch=1, depth=depth, rays=2 * 10**4, people_shift=0.0, deterministic=True)
        np.savez(os.path.join(OUT, f"data_{z}_bldgB2D.npz"), H=H, tx=tx, txs=txs, rx=rx, rxs=rxs, freqs=FREQS)
        print(z, "bldgB2D", f"{dt:.1f} s", flush=True)


def gen_scatter(depth=5):
    """Ground floor, edge diffraction on, diffuse scattering coefficient CLEW_SCATTER (to find where E10 breaks).
    Writes data_1.5_bldgDS<coef x 100>.npz; pair it with emptyDF (ground only, so scattering cannot change it)."""
    xml = build(); z = 1.5; sc = float(os.environ["CLEW_SCATTER"])
    tx, txs, rx, rxs = truck_rows(z)
    H, dt = sim_batched(xml, z, tx, rx, batch=1, depth=depth, rays=2 * 10**4, diffraction=True, edge_diffraction=True,
                        scattering=sc, deterministic=True, people_shift=0.0)
    np.savez(os.path.join(OUT, f"data_{z}_bldgDS{round(sc * 100)}.npz"), H=H, tx=tx, txs=txs, rx=rx, rxs=rxs, freqs=FREQS)
    print(z, "scatter", sc, f"{dt:.1f} s", flush=True)


def gen_empty_det(depth=5):
    """Ground-only case with the deterministic solver, to pair with bldgD (E4 and E5 without ray noise)."""
    xml = build()
    for z in HEIGHTS:
        tx, txs, rx, rxs = truck_rows(z)
        H, dt = sim_batched(xml, z, tx, rx, batch=1, depth=depth, rays=2 * 10**4, empty=True, deterministic=True)
        np.savez(os.path.join(OUT, f"data_{z}_emptyD.npz"), H=H, tx=tx, txs=txs, rx=rx, rxs=rxs, freqs=FREQS)
        print(z, "emptyD", f"{dt:.1f} s", flush=True)


def gen_diffraction(depth=5):
    """Ground floor again with edge diffraction on (door frames, wall ends, corners), deterministic."""
    xml = build(); z = 1.5
    tx, txs, rx, rxs = truck_rows(z)
    # edge_diffraction covers free edges (wall ends, door frames); scattering 0.3 is a lead to verify
    # (Degli-Esposti et al., IEEE TAP 2007 report coefficients of roughly 0.2 to 0.5 for building walls)
    sc = float(os.environ.get("CLEW_SCATTER", "0.3"))
    for case, kw in (("bldgDF", dict(people_shift=0.0)), ("emptyDF", dict(empty=True))):
        H, dt = sim_batched(xml, z, tx, rx, batch=1, depth=depth, rays=2 * 10**4, diffraction=True,
                            edge_diffraction=True, scattering=sc if case == "bldgDF" else 0.0,
                            deterministic=True, **kw)
        np.savez(os.path.join(OUT, f"data_{z}_{case}.npz"), H=H, tx=tx, txs=txs, rx=rx, rxs=rxs, freqs=FREQS)
        print(z, case, f"{dt:.1f} s", flush=True)


def gen_shadow(depth=5, rays=10**5):
    """Shadow mode: links between trucks on different sides, deeper paths (more walls crossed)."""
    xml = build()
    for z in HEIGHTS:
        tx, txs, rx, rxs = truck_rows(z)
        Hb, dtb = sim_batched(xml, z, tx, rx, depth=depth, rays=rays, people_shift=0.0)
        He, dte = sim_batched(xml, z, tx, rx, depth=depth, rays=rays, empty=True)
        ri, ti = np.nonzero(rxs[:, None] != txs[None, :])
        np.savez(os.path.join(OUT, f"shadow_{z}.npz"), Hb=Hb[ri, ti], He=He[ri, ti], ri=ri, ti=ti,
                 tx=tx, rx=rx, txs=txs, rxs=rxs, freqs=FREQS)
        print("shadow", z, f"{dtb:.1f}+{dte:.1f} s", len(ri), flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"build": build, "test": test, "gen": gen, "shadow": gen_shadow, "people": gen_people, "emptyD": gen_empty_det, "diffraction": gen_diffraction, "b2": gen_b2, "scatter": gen_scatter}[sys.argv[1]]()
