"""Lever test: the villa's own Wi-Fi router as a light source inside the house.

A source inside the house reflects off walls at right angles to the walk (side walls) toward the street, which
no antenna outside can make happen by itself. Each such reflection looks, from outside, like a copy of the
router mirrored in that wall (an image source). The wall is the perpendicular bisector of router and copy.

Simulation (Sionna RT 2.2.1, the furnished villa with boundary wall): router at ROUTER, 160 MHz channel at
5.17 to 5.33 GHz, 129 tones. The officer's 16-element panel (2.5 cm spacing, 40 cm) records one packet every
40 cm of walking at z = 1.3 m. Each packet gets a random phase and timing offset (unknown router clock).

Processing:
  1. per packet, find the direct path (earliest strong arrival) and reference every element to its phase at
     the centre frequency; the offsets cancel, and a delay error d only leaves a phase 2 pi (f - fc) d
  2. router position from the direct-path phase across each packet's 16 elements (coherent per packet,
     power across packets)
  3. image of copies: back-project relative delays |S - r| - |A - r| over a plan grid, coherent over all
     packets (made possible by step 1)
  4. walls: each strong copy S gives the bisector plane of A and S; keep planes that run along x or y
     (villa walls are at right angles: the Manhattan-world prior, Coughlan and Yuille 1999)

Usage: python sim/wifi_inside.py
"""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import villa as V
import walk as W
from oneside import wall_extra

ROOT = V.ROOT
OUT = os.path.join(ROOT, "data", "wifi")
C0 = 299792458.0
FC = 5.25e9
FREQS = np.linspace(5.17e9, 5.33e9, 129)
ROUTER = (4.0, 4.4, 1.8)          # majlis, near its back wall, on a shelf (assumed placement)
EL, PACKET = 16, 0.40


def materials(sc, objs, fc):
    from sionna.rt import RadioMaterial, ITURadioMaterial
    made = {}
    for name, o in objs.items():
        key = (o["mat"], o["t"])
        if key not in made:
            m, t = o["mat"], o["t"]
            if m == "hollow_block":
                made[key] = RadioMaterial(f"hb_{t}", thickness=t, relative_permittivity=V.HB_EPS, conductivity=V.hb_sigma(fc))
            elif m in V.CUSTOM:
                e, s, _ = V.CUSTOM[m]; made[key] = RadioMaterial(f"{m}_{t}", thickness=t, relative_permittivity=e, conductivity=s)
            else:
                made[key] = ITURadioMaterial(f"{m}_{t}", m.replace("itu_", ""), thickness=t)
        sc.get(name).radio_material = made[key]


def simulate(depth=6, rays=10 ** 6):
    import mitsuba as mi
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    xml, objs = W.build("A_bnd")
    sc = load_scene(xml, merge_shapes=False); materials(sc, objs, FC); sc.frequency = FC
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    sc.add(Transmitter(name="ap", position=mi.Point3f(*ROUTER)))
    xs = np.arange(-3.0, 18.0 - PACKET + 1e-9, PACKET)
    rx = np.array([(x0 + e * 0.025, V.WALK_Y, 1.3) for x0 in xs for e in range(EL)])
    for i, p in enumerate(rx):
        sc.add(Receiver(name=f"r{i}", position=mi.Point3f(*map(float, p))))
    t0 = time.time()
    paths = PathSolver()(sc, max_depth=depth, samples_per_src=rays, los=True, specular_reflection=True,
                         refraction=True, edge_diffraction=False, synthetic_array=True)
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a = np.asarray(a).reshape(len(rx), -1); tau = np.asarray(tau).reshape(len(rx), -1)
    k = np.abs(a) > 0
    H = np.zeros((len(rx), len(FREQS)), np.complex64)
    for i in range(len(rx)):
        H[i] = (a[i, k[i]][None, :] * np.exp(-2j * np.pi * (FREQS[:, None] - FC) * tau[i, k[i]][None, :])).sum(1)
    print(f"traced {len(rx)} receivers in {time.time() - t0:.0f} s, paths {int(k.sum())}", flush=True)
    os.makedirs(OUT, exist_ok=True)
    np.savez(os.path.join(OUT, "wifi.npz"), H=H, rx=rx, npk=len(xs))
    return H, rx, len(xs)


def reference(H, rng, snr_db=30.0):
    """Packets with unknown phase and timing; reference each to its direct path at the centre frequency."""
    npk = len(H) // EL; Hr = np.zeros_like(H); tau_d = np.zeros(npk)
    sig = np.sqrt(np.mean(np.abs(H) ** 2))
    for g in range(npk):
        s = slice(g * EL, (g + 1) * EL)
        Hg = H[s] * np.exp(1j * rng.uniform(0, 2 * np.pi)) * np.exp(-2j * np.pi * (FREQS - FC) * rng.uniform(0, 200e-9))[None, :]
        Hg = Hg + sig * 10 ** (-snr_db / 20) * (rng.standard_normal(Hg.shape) + 1j * rng.standard_normal(Hg.shape)) / np.sqrt(2)
        nfft = 4096; prof = np.fft.ifft(Hg * np.hanning(len(FREQS)), n=nfft, axis=1)
        p = np.abs(prof).sum(0); dt = 1 / (nfft * (FREQS[1] - FREQS[0]))
        k0 = int(np.argmax(p > 0.5 * p.max()))               # earliest arrival within 6 dB of the strongest
        k0 = k0 + int(np.argmax(p[k0:k0 + 8]))
        td = k0 * dt
        z = np.exp(2j * np.pi * (FREQS - FC) * td)[None, :]
        ref = (Hg * z).sum(1)[EL // 2]                        # centre element, phase at fc of the direct arrival
        Hr[s] = Hg * z * np.exp(-1j * np.angle(ref)); tau_d[g] = td
    return Hr


def router_fix(Hr, rx, grid):
    """Router position from the direct-path phase across each packet's elements (coherent per packet)."""
    npk = len(Hr) // EL; score = np.zeros(len(grid))
    walls = [(V.BOUNDARY_Y, V.BND_T, V.HB_EPS), (0.0, V.EXT_T, V.HB_EPS)]
    for g in range(npk):
        s = slice(g * EL, (g + 1) * EL); r = rx[s]
        L = np.linalg.norm(grid[None, :, :] - r[:, None, :], axis=-1) + wall_extra(r[:, None, :], grid[None, :, :], walls)
        Lc = L[EL // 2]
        v = (Hr[s] * np.exp(2j * np.pi * (FREQS - FC) * 0)[None, :]).mean(1)      # value at fc after referencing
        score += np.abs((v[:, None] * np.exp(2j * np.pi * FC * (L - Lc[None, :]) / C0)).sum(0)) ** 2
    return score


def copies(Hr, rx, A, grid, coherent=True):
    """Image of router copies: back-projection of delays relative to the direct path."""
    walls = [(V.BOUNDARY_Y, V.BND_T, V.HB_EPS), (0.0, V.EXT_T, V.HB_EPS)]
    LA = np.linalg.norm(A[None, :] - rx, axis=1) + wall_extra(rx, np.broadcast_to(A, rx.shape), walls)
    acc = np.zeros(len(grid), np.complex128) if coherent else np.zeros(len(grid))
    npk = len(Hr) // EL
    for g in range(npk):
        s = slice(g * EL, (g + 1) * EL); r = rx[s]
        LS = (np.linalg.norm(grid[None, :, :] - r[:, None, :], axis=-1)
              + wall_extra(r[:, None, :], grid[None, :, :], walls))
        dL = LS - LA[s][:, None]                                           # [EL, grid]
        ph = np.exp(2j * np.pi * FREQS[None, None, :] * dL[:, :, None] / C0)  # [EL, grid, f]
        v = np.einsum("ef,egf->g", Hr[s], ph)
        if coherent:
            acc += v
        else:
            acc += np.abs(v) ** 2
    return np.abs(acc) ** 2 if coherent else acc


def main():
    H, rx, npk = simulate() if not os.path.exists(os.path.join(OUT, "wifi.npz")) else (
        lambda d: (d["H"], d["rx"], int(d["npk"])))(np.load(os.path.join(OUT, "wifi.npz")))
    rng = np.random.default_rng(5)
    Hr = reference(H, rng)
    gx, gy = np.meshgrid(np.arange(0.2, 15.0, 0.1), np.arange(0.3, 12.0, 0.1), indexing="ij")
    g_in = np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, ROUTER[2])], 1)
    sc = router_fix(Hr, rx, g_in)
    A = g_in[np.argmax(sc)]
    print("router truth", ROUTER, "estimate", A.round(2), "error m", round(float(np.linalg.norm(A[:2] - np.array(ROUTER[:2]))), 2))
    gx2, gy2 = np.meshgrid(np.arange(-12.0, 27.0, 0.1), np.arange(0.0, 26.0, 0.1), indexing="ij")
    g2 = np.stack([gx2.ravel(), gy2.ravel(), np.full(gx2.size, ROUTER[2])], 1)
    out = {"status": "simulated", "router_truth": ROUTER, "router_est": A.tolist(),
           "router_err_m": float(np.linalg.norm(A[:2] - np.array(ROUTER[:2])))}
    t0 = time.time()
    I = copies(Hr, rx, A, g2, coherent=True).reshape(gx2.shape)
    print(f"copies image {time.time() - t0:.0f} s", flush=True)
    np.savez(os.path.join(OUT, "copies.npz"), I=I, x=gx2[:, 0], y=gy2[0], A=A, router_map=sc.reshape(gx.shape),
             rx=gx[:, 0], ry=gy[0])
    from scipy.ndimage import maximum_filter
    mx = maximum_filter(I, size=9); pk = np.argwhere((I == mx) & (I > I.max() * 10 ** (-25 / 10)))
    planes = []
    for i, j in pk:
        S = np.array([gx2[i, j], gy2[i, j]]); d = S - A[:2]
        if np.linalg.norm(d) < 0.6:
            continue
        ang = np.degrees(np.arctan2(abs(d[1]), abs(d[0])))
        mid = (S + A[:2]) / 2
        kind = "x-plane (side wall)" if ang < 10 else ("y-plane (facing wall)" if ang > 80 else "diagonal (rejected)")
        planes.append(dict(copy=S.round(2).tolist(), level_db=round(float(10 * np.log10(I[i, j] / I.max())), 1),
                           kind=kind, wall_at=round(float(mid[0] if ang < 10 else mid[1]), 2)))
    planes.sort(key=lambda p: -p["level_db"])
    out["planes"] = planes[:30]
    for p in planes[:30]:
        print(p)
    json.dump(out, open(os.path.join(ROOT, "results", "oneside", "wifi_inside.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
