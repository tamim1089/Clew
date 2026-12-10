"""Check: does Sionna RT's thin-slab model add the extra delay a real wall adds (plan 5.3)?

One 25 cm concrete plane at x = 5 m, transmitter at x = 0, receiver at x = 10 m, no ground.
Physics says the pulse arrives as if the path were 10 + 0.25*(sqrt(5.24)-1) = 10.322 m.
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e3_scene import write_ply
import mitsuba as mi
from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver

C = 299792458.0
d = os.path.expanduser("~/clew/e3/slabcheck"); os.makedirs(d, exist_ok=True)
write_ply(os.path.join(d, "slab.ply"), [[(5, -20, -20), (5, 20, -20), (5, 20, 20), (5, -20, 20)]])
xml = ('<scene version="2.1.0"><bsdf type="itu-radio-material" id="m"><string name="type" value="concrete"/>'
       '<float name="thickness" value="0.25"/></bsdf><shape type="ply" id="slab">'
       '<string name="filename" value="slab.ply"/><boolean name="face_normals" value="true"/>'
       '<ref id="m" name="bsdf"/></shape></scene>')
open(os.path.join(d, "slab.xml"), "w").write(xml)
freqs = np.linspace(1e9, 3e9, 401)
out = {}
for f_c in (1.5e9, 2.0e9, 2.5e9):
    scene = load_scene(os.path.join(d, "slab.xml"))
    scene.frequency = f_c
    scene.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.add(Transmitter(name="tx", position=mi.Point3f(0, 0, 0)))
    scene.add(Receiver(name="rx", position=mi.Point3f(10, 0, 0)))
    paths = PathSolver()(scene, max_depth=2, refraction=True, specular_reflection=True)
    tau = np.asarray(paths.tau.numpy()).ravel()
    a = paths.a; a = (np.asarray(a[0].numpy()) + 1j * np.asarray(a[1].numpy())).ravel()
    H = np.asarray(paths.cfr(frequencies=mi.Float(freqs), normalize_delays=False, out_type="numpy")).ravel()
    N = 1 << 16; g = np.fft.ifft(H * np.hanning(len(H)), N)
    t = np.arange(N) / (N * (freqs[1] - freqs[0]))
    k = np.argmax(np.abs(g)); peak_m = t[k] * C
    # group delay from the phase slope of H over the band (robust to sidelobes)
    ph = np.unwrap(np.angle(H)); gd = -np.polyfit(2 * np.pi * freqs, ph, 1)[0]
    out[f"{f_c/1e9}GHz"] = dict(path_tau_m=[round(float(x) * C, 4) for x in tau if x > 0],
                               path_a_abs=[float(abs(x)) for x in a if abs(x) > 0],
                               peak_path_length_m=round(float(peak_m), 4),
                               group_delay_path_m=round(float(gd * C), 4))
out["physics_expected_m"] = round(10 + 0.25 * (np.sqrt(5.24) - 1), 4)
json.dump(out, open(os.path.join(d, "slabcheck.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
