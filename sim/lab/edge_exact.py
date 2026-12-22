"""Does Sionna RT's edge echo (with or without sim/edge_fix.py) agree with the EXACT answer for a perfectly conducting half plane? Simulated, free space.
Exact: Macdonald's solution for a point source, total / free = I(m) -+ image part, I(m) = integral from -inf to m of H1(kR + t^2) / sqrt(t^2 + 2kR) dt; minus for the field along the edge, plus across it.
Metal sheet x > 0 in the plane y = 0, its edge is the z axis (TILT turns the edge in the plane). Sender at angle A0 (90 = straight in front of the face), receivers all around the edge, both faces.
Usage: EDGE_FIX=0|1 python edge_exact.py      prints the error of the total field, in units of the free field over the unfolded way s + s'"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facet_edges as E, numpy as np, tempfile
from scipy.special import hankel2
if os.environ.get("EDGE_FIX") == "2": import edge_full
K = 2 * np.pi * E.FC / E.C0


def part(rho0, rho, z, ang):
    """Half plane term for angle difference ang, relative to exp(-jkR1)/R1"""
    R = np.sqrt(rho0 ** 2 + rho ** 2 - 2 * rho0 * rho * np.cos(ang) + z * z); R1 = np.hypot(rho0 + rho, z); m = 2 * np.sqrt(K * rho0 * rho / (R1 + R)) * np.cos(ang / 2)
    # contour turned by -45 degrees beyond the real part, so that the integral converges
    def tail(a): t = np.linspace(0, 9, 6001); s = a + t * np.exp(-.25j * np.pi); f = hankel2(1, K * R + s * s) / np.sqrt(s * s + 2 * K * R); return np.trapezoid(f, t) * np.exp(-.25j * np.pi)
    full = 2 * tail(0); I = tail(-m) if m < 0 else full - tail(m); return I / full * np.exp(-1j * K * (R - R1)) * R1 / R


def sheet(tilt, mat, th, twist, L=30):
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); q = [(0, -L), (L, -L), (L, L), (0, L)]; v = [(c * a + s * b, 0, -s * a + c * b) for a, b in q]; v = v[::-1] if twist else v; m = tempfile.mkdtemp()
    open(f"{m}/p.ply", "w").write("ply\nformat ascii 1.0\nelement vertex 4\nproperty float x\nproperty float y\nproperty float z\nelement face 2\nproperty list uchar int vertex_indices\nend_header\n" + "".join("%f %f %f\n" % a for a in v) + "3 0 1 2\n3 0 2 3\n")
    open(f"{m}/s.xml", "w").write(f'<scene version="2.1.0"><bsdf type="itu-radio-material" id="mat"><string name="type" value="{mat}"/><float name="thickness" value="{th}"/></bsdf><shape type="ply" id="p"><string name="filename" value="{m}/p.ply"/><boolean name="face_normals" value="true"/><ref id="mat" name="bsdf"/></shape></scene>')
    return f"{m}/s.xml"


def run(a0, phis, s0, s1, dz, pol, tilt=0, mat="metal", th=.01, twist=False, los=True):
    """Total field per receiver from the paths that belong to this edge, relative to exp(-jkR1)/R1; also the number of edge paths"""
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); turn = lambda x, y, z: [float(c * x + s * z), float(y), float(-s * x + c * z)]
    sc = E.load_scene(sheet(tilt, mat, th, twist), merge_shapes=False); sc.frequency = E.FC; sc.tx_array = sc.rx_array = E.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization=pol)
    P = lambda r, a, z: turn(r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), z); sc.add(E.Transmitter("t", P(s0, a0, 0)))
    for i, a in enumerate(phis): sc.add(E.Receiver(f"r{i}", P(s1, a, dz)))
    p = E.PathSolver()(sc, max_depth=1, samples_per_src=1000000, los=los, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, diffraction_lit_region=True, synthetic_array=True, seed=1)
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); n = len(phis); a = np.asarray(a).reshape(n, -1); tau = np.asarray(tau).reshape(n, -1); it = np.asarray(p.interactions.numpy()).reshape(n, -1); R1 = np.hypot(s0 + s1, dz); free = E.C0 / E.FC / (4 * np.pi * R1)
    k = (abs(a) > 0) & ((it != 8) | (abs(tau * E.C0 - R1) < 2e-3)); return (a * k).sum(1) / free * np.exp(1j * K * R1), ((it == 8) & k).sum(1), (a * (k & (it != 8))).sum(1) / free * np.exp(1j * K * R1)


def exact(a0, phis, s0, s1, dz, pol, tilt=0):
    """What receiver reads. Across the edge the receiver's own unit vector points the other way than the wave's, also on the direct way, so a minus for all. Tilted edge: sender's field split along and across the edge."""
    g, q = np.radians(phis), np.radians(a0); A = np.array([part(s0, s1, dz, b - q) for b in g]); B = np.array([part(s0, s1, dz, b + q) for b in g]); D, N = A - B, A + B
    if tilt == 0: return D if pol == "V" else -N
    return D, N


if __name__ == "__main__":
    phis = np.arange(7.5, 360, 7.5); name = dict(zip("012", ("library", "corrected", "full")))[os.environ.get("EDGE_FIX", "0")]; T = {}
    for a0 in (30, 50, 90, 130, 170, 230):
        for dz, tw in ((0, False), (0, True), (3, False)):
            for pol in "VH":
                ex = exact(a0, phis, 3., 2., dz, pol); got, n, geo = run(a0, phis, 3., 2., dz, pol, twist=tw); T.setdefault((pol, dz, tw), []).append((abs(got - ex), abs(geo - ex), n))
    for (pol, dz, tw), r in T.items():
        e, e0, n = (np.concatenate([q[i] for q in r]) for i in range(3)); print(f"{name:9}, field {'along ' if pol == 'V' else 'across'} the edge, height step {dz} m, {'back ' if tw else 'front'}: error mean {e.mean():.3f}, 95 % {np.percentile(e, 95):.2f}, largest {e.max():.2f}; edges off {e0.mean():.3f}, {e0.max():.2f}; {len(e)} places, {int((n == 0).sum())} without an edge path", flush=True)
    # tilted edge: sender and receiver 0.1 deg apart in front of the sheet, moved across the edge; field split into along (cos t) and across (sin t). Direct way left out on both sides.
    for tilt in (0, 30, 45, 90):
        o = []
        for x in (-1., -.5, -.25, -.1, -.03, .03, .1, .25, .5, 1.):
            r = float(np.hypot(x, 3)); a = np.degrees(np.arctan2(3, x)); D, N = exact(a, np.array([a + .1]), r, r, 0, "V", 1); t = np.radians(tilt); d = part(r, r, 0, np.radians(.1)); fr = np.exp(-1j * K * (2 * r * np.sin(np.radians(.05)) - 2 * r)) / np.sin(np.radians(.05))
            got, n, _ = run(a, np.array([a + .1]), r, r, 0, "V", tilt=tilt, los=False); o.append((x, got[0], np.cos(t) ** 2 * (D[0] - fr) - np.sin(t) ** 2 * (N[0] - fr)))
        print(f"{name:9}, edge tilted {tilt:2} deg, echo back: (place, simulated, exact)", " ".join(f"({x:+.2f}, {abs(g):.2f}, {abs(e):.2f})" for x, g, e in o), f"mean error {np.mean([abs(g - e) for _, g, e in o]):.3f}", flush=True)
