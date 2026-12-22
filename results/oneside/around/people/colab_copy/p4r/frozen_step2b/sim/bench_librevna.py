"""Bench check before buying: can a LibreVNA with two LP0965 antennas see a breathing person behind a 200 mm
hollow-block wall? (Kit 1 of docs/research/one-side/G_buy_list.md)

Scene (Sionna RT 2.2.1): a 6 x 3 m block wall (the villa's NIST-fitted material, 0.20 m) at y = 0.3 m;
antennas 0.3 m apart at y = 0, z = 1.2 m; a person (0.40 x 0.25 x 1.70 m, tissue) 2 m behind the wall;
a concrete floor and a second block wall 4 m behind the first (the far side of the room).
Frames: person at y, person moved 5 mm (one breath), and no person.

VNA model (LibreVNA spec sheet, read 2026-12-12): output 0 dBm below 2.94 GHz and -10 dBm above (assumed,
"maximum power drops with frequency"); S21 dynamic range at 10 Hz IF bandwidth and 0 dBm out 85 dB min /
105 dB typ (5 to 2940 MHz) and 50 / 60 dB above 2940 MHz, set there by port isolation (manual 3.3).
Below 2.94 GHz the floor is thermal and scales with IF bandwidth; above it a fixed leakage term at -50 / -60 dBc
sits in S21, and only its sweep-to-sweep drift (assumed) survives a difference between sweeps.
Antennas 6 dBi each (LP0965 datasheet). Trace jitter between sweeps (assumed) is applied to the whole S21.

Usage: python sim/bench_librevna.py
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import villa as V
from e3_scene import write_ply, box_quads

ROOT = V.ROOT
D = os.path.join(ROOT, "data", "bench")
C0 = 299792458.0
FC = 3.2e9


def scene(case):
    d = os.path.join(D, case); os.makedirs(os.path.join(d, "meshes"), exist_ok=True)
    objs = {"wall1": [[(-3, 0.3, 0), (3, 0.3, 0), (3, 0.3, 3), (-3, 0.3, 3)]],
            "wall2": [[(-3, 4.3, 0), (3, 4.3, 0), (3, 4.3, 3), (-3, 4.3, 3)]],
            "floor": [[(-6, -3, 0), (6, -3, 0), (6, 8, 0), (-6, 8, 0)]]}
    if case != "empty":
        dy = 0.005 if case == "B" else 0.0
        objs["person"] = box_quads(-0.2, 0.2, 2.3 + dy, 2.55 + dy, 0.0, 1.7)
    xml = ['<scene version="2.1.0"><bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/>'
           '<float name="thickness" value="0.03"/></bsdf>']
    for n, q in objs.items():
        write_ply(os.path.join(d, "meshes", n + ".ply"), q)
        xml.append(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/>'
                   f'<boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>')
    xml.append("</scene>"); p = os.path.join(d, "s.xml"); open(p, "w").write("\n".join(xml))
    return p, list(objs)


def channel(case, freqs, depth=6, rays=10 ** 6):
    import mitsuba as mi
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver, RadioMaterial, ITURadioMaterial
    xml, names = scene(case)
    sc = load_scene(xml, merge_shapes=False); sc.frequency = FC
    hb = RadioMaterial("hb", thickness=0.20, relative_permittivity=V.HB_EPS, conductivity=V.hb_sigma(FC))
    for n in ("wall1", "wall2"):
        sc.get(n).radio_material = hb
    sc.get("floor").radio_material = ITURadioMaterial("conc", "concrete", thickness=0.2)
    if "person" in names:
        sc.get("person").radio_material = RadioMaterial("human", thickness=0.25, relative_permittivity=50.0, conductivity=1.5)
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    sc.add(Transmitter(name="t", position=mi.Point3f(-0.15, 0.0, 1.2)))
    sc.add(Receiver(name="r", position=mi.Point3f(0.15, 0.0, 1.2)))
    p = PathSolver(deterministic=True)(sc, max_depth=depth, samples_per_src=rays, los=True, refraction=True,
                                       specular_reflection=True, synthetic_array=True)
    a, tau = p.cir(normalize_delays=False, out_type="numpy")
    a = np.asarray(a).ravel(); tau = np.asarray(tau).ravel(); k = np.abs(a) > 0
    # a holds exp(-j 2 pi FC tau); slab group delay inside the 0.2 m walls is not added here (bench, one wall)
    return (a[k][None, :] * np.exp(-2j * np.pi * (freqs[:, None] - FC) * tau[k][None, :])).sum(1), tau[k], np.abs(a[k])


def vna(H, freqs, spec, ifbw, jitter_deg, drift, rng, leak):
    """One measured S21 sweep (complex, linear) for channel H (iso antennas)."""
    g = 10 ** (12 / 20)                                   # two 6 dBi antennas
    pout_dbm = np.where(freqs < 2.94e9, 0.0, -10.0)
    dr10 = {"typ": 105.0, "min": 85.0}[spec]
    floor_dbm = -dr10 + 10 * np.log10(ifbw / 10)          # thermal floor, 0 dBm reference, at this IF bandwidth
    s = H * g
    n_rel = 10 ** ((floor_dbm - pout_dbm) / 20)           # noise relative to the stimulus, per point
    n = n_rel * (rng.standard_normal(len(freqs)) + 1j * rng.standard_normal(len(freqs))) / np.sqrt(2)
    up = freqs >= 2.94e9
    lk = np.where(up, leak * (1 + drift * (rng.standard_normal(len(freqs)) + 1j * rng.standard_normal(len(freqs))) / np.sqrt(2)), 0)
    ph = np.deg2rad(jitter_deg) * rng.standard_normal(len(freqs))
    return (s + lk) * np.exp(1j * ph) + n


def profile(S, freqs, band):
    m = (freqs >= band[0]) & (freqs <= band[1])
    nfft = 8192
    P = np.fft.ifft(S[m] * np.hanning(m.sum()), n=nfft)
    return P, C0 / (nfft * (freqs[1] - freqs[0]))


def main():
    os.makedirs(D, exist_ok=True)
    out = {"status": "modelled", "scene": "200 mm hollow block (NIST-fitted), person 2 m behind, antennas 0.3 m in front",
           "assumed": {"output_above_2.94GHz_dBm": -10, "leak_drift_rel": "see runs", "trace_jitter_deg": "see runs",
                       "breath_mm": 5, "sweep_s": "0.2 s for 201 points at 1 kHz IF bandwidth (lower bound)"},
           "runs": []}
    for npts in (201, 401):
        freqs = np.linspace(1.6e9, 4.8e9, npts)
        HA, tauA, aA = channel("A", freqs); HB, _, _ = channel("B", freqs); H0, _, _ = channel("empty", freqs)
        diff_true = HA - HB
        L_person = 0.15 + np.hypot(2.3, 1.2 - 1.0) * 2          # rough two-way path to the chest region
        for spec in ("typ", "min"):
            for jitter in (0.01, 0.1):
                for drift in (1e-3, 1e-2):
                    rng = np.random.default_rng(11)
                    leak_dbc = {"typ": -60.0, "min": -50.0}[spec]
                    leak = 10 ** (leak_dbc / 20) * np.exp(2j * np.pi * rng.random(npts))
                    for band_name, band in (("low 1.6-2.94", (1.6e9, 2.94e9)), ("high 2.94-4.8", (2.94e9, 4.8e9)),
                                            ("full 1.6-4.8", (1.6e9, 4.8e9))):
                        sig = []; noi = []
                        for rep in range(40):
                            SA = vna(HA, freqs, spec, 1e3, jitter, drift, rng, leak)
                            SB = vna(HB, freqs, spec, 1e3, jitter, drift, rng, leak)
                            SA2 = vna(HA, freqs, spec, 1e3, jitter, drift, rng, leak)
                            Pd, dL = profile(SA - SB, freqs, band); Pn, _ = profile(SA - SA2, freqs, band)
                            Pt, _ = profile(diff_true * 10 ** (12 / 20), freqs, band)
                            k = int(np.argmax(np.abs(Pt[: int(8.0 / dL)])))        # the true breathing bin
                            sig.append(np.abs(Pt[k]) ** 2); noi.append(np.abs(Pn[k]) ** 2)
                        snr1 = 10 * np.log10(np.mean(sig) / np.mean(noi))
                        nsw = int(10.0 / (npts / 1e3))                              # sweeps in 10 s at 1 kHz IFBW
                        snr10 = snr1 + 10 * np.log10(nsw / 2)
                        r = dict(points=npts, spec=spec, jitter_deg=jitter, leak_drift=drift, band=band_name,
                                 breath_bin_path_m=round(k * dL, 2), snr_one_sweep_db=round(snr1, 1),
                                 sweeps_in_10s=nsw, snr_10s_db=round(snr10, 1), detect_10s=bool(snr10 >= 13.0))
                        out["runs"].append(r); print(json.dumps(r), flush=True)
    # echo levels for the -10 dBm port limit
    g = 10 ** (12 / 20); Pin = 20 * np.log10(np.abs(HA * g).max())
    out["max_port_input_dBm_at_0dBm_out"] = round(float(Pin), 1)
    out["detect_rule"] = "13 dB after 10 s (Pfa about 1e-6 for one bin, Swerling 0; assumed)"
    os.makedirs(os.path.join(ROOT, "results", "oneside"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "results", "oneside", "bench_librevna.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
