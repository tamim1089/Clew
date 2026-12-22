"""P2 check, independent of the ray tracer: a full wave solver in two dimensions (vertical field, everything endless in height). House wall 20 cm, yard wall 20 cm, antennas between them, an absorbing screen of width W close behind the antennas. Simulated.
Yard echo = run with yard wall minus run without. Compares it with and without the screen, and with the Fresnel calculation for a strip. Band 1.6 to 3.2 GHz.
Screen: 10 cm foam with rising loss, metal at its back. TILT = degrees, so that its own echo leaves sideways. EDGE = metres of foam that stick out past the metal on each side (soft edge). FOAM = thickness.
WALL=1.63 adds an inner wall of 10 cm there and prints its echo next to the yard remainder.
Run: python claude_p2_fdtd.py <antenna distance> <yard wall distance> <W> [<W> ...]"""
import os, sys, time, ctypes, subprocess, tempfile, numpy as np; from scipy.special import fresnel; from scipy.signal import hilbert
C0, E0, M0 = 299792458., 8.854e-12, 4e-7 * np.pi; H = .006; DT = .68 * H / C0; a, g = float(sys.argv[1]), float(sys.argv[2]); Wd = [float(q) for q in sys.argv[3:]]; SP = 60; back = .08
def fresnel_strip(W):
    F = np.linspace(1.6e9, 3.2e9, 121); win = np.hanning(123)[1:-1]; lam = C0 / F; d1, d2, d3 = 2 * a, 2 * (g - a), 2 * a; h = W / 2
    one = lambda D: (lambda s: (s[1] + 1j * s[0]) * 2 / (1 + 1j))(fresnel(h * np.sqrt(2 / (lam * D)))); u, w = np.polynomial.legendre.leggauss(500); u, w = u * h, w * h; P = .5 * (u[:, None] ** 2 / d1 + (u[:, None] - u[None]) ** 2 / d2 + u[None] ** 2 / d3); A, b, c = 1 / d1 + 1 / d2, 1 / d2, 1 / d2 + 1 / d3
    AB = np.array([w @ np.exp(1j * k * P) @ w / (2 * np.pi * 1j / k / np.sqrt(A * c - b * b)) for k in 2 * np.pi * F / C0]); T = 1 - one(1 / (1 / d1 + 1 / (d2 + d3))) - one(1 / (1 / (d1 + d2) + 1 / d3)) + AB
    z = np.arange(-.2, 3., .01); return 20 * np.log10(np.abs((T * win)[None] * np.exp(-4j * np.pi * F[None] * z[:, None] / C0) @ np.ones(121)).max() / win.sum())
HERE = os.path.dirname(os.path.abspath(__file__)); so = os.path.join(tempfile.mkdtemp(), "f.so"); subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", so, os.path.join(HERE, "claude_fdtd.c")], check=True); LIB = ctypes.CDLL(so); EDGE, FOAM, WALL, TILT = (float(os.environ.get(k, v)) for k, v in (("EDGE", "0"), ("FOAM", ".1"), ("WALL", "0"), ("TILT", "0")))
def run(yard, W, wall=False):
    X, Y = max(5., W + 2.4), g + .3 + .25 + max(.5, WALL + .4); nx, ny = int(X / H) + 2 * SP, int(Y / H) + 2 * SP; yy = (np.arange(ny) - SP) * H - (g + .3); xx = (np.arange(nx) - nx // 2) * H; e = np.ones((nx, ny), np.float32); s = np.zeros((nx, ny), np.float32)   # house face at y = 0
    m = (yy >= 0) & (yy < .2); e[:, m] = 4.; s[:, m] = .03
    if wall: m = (yy >= WALL) & (yy < WALL + .1); e[:, m] = 4.; s[:, m] = .03
    if yard: m = (yy <= -g) & (yy > -g - .2); e[:, m] = 4.; s[:, m] = .03
    if W: # u along the screen, v behind its front, turned by TILT degrees round its middle
        t = np.deg2rad(TILT); A, B = xx[:, None], yy[None] + a + back + abs(np.sin(t)) * W / 2; u, v = A * np.cos(t) - B * np.sin(t), -B * np.cos(t) - A * np.sin(t); f = (np.abs(u) <= W / 2) & (v >= 0) & (v < FOAM); s[f] = (.03 / FOAM * (v / FOAM) ** 2)[f]; s[(np.abs(u) <= W / 2 - EDGE) & (v >= FOAM) & (v < FOAM + .02)] = 1e5
    d = np.zeros((nx, ny), np.float32); r = (np.arange(SP, 0, -1) / SP) ** 3 * .12
    for q in (d, d[::-1], d.T, d.T[::-1]): q[:SP] = np.maximum(q[:SP], r[:, None])
    L = s * DT / (2 * e * E0) + d * DT / (2 * E0); Q = d * DT / (2 * E0); K = [np.ascontiguousarray(q, np.float32) for q in ((1 - L) / (1 + L), DT / (E0 * e * H) / (1 + L), (1 - Q) / (1 + Q), DT / (M0 * H) / (1 + Q))]
    i0 = nx // 2; j0 = int(np.argmin(np.abs(yy + a))); n = int((2 * (a + g) + 2.2) / C0 / DT); t0, tw = 1.6e-9, .42e-9; t = np.arange(n) * DT - t0; src = (np.exp(-(t / tw) ** 2) * np.sin(2 * np.pi * 2.4e9 * t)).astype(np.float32); rec = np.array([(i0 + int(.1 / H)) * ny + j0], np.int32); out = np.zeros((n, 1), np.float32); F_ = [np.zeros((nx, ny), np.float32) for _ in range(3)]; P = lambda q: q.ctypes.data_as(ctypes.c_void_p)
    LIB.run(nx, ny, n, *map(P, F_), *map(P, K), i0 * ny + j0, P(src), 1, P(rec), P(out)); return t * C0 / 2 - a, out[:, 0].astype(float)
db = lambda y: 20 * np.log10(np.abs(hilbert(y)) + 1e-30)
if __name__ == "__main__":
    print(f"antennas {a} m from the house, yard wall {g} m, soft edge {EDGE} m, foam {FOAM} m, tilt {TILT:.0f} degrees. PREDICTION for a strip: " + "  ".join(f"{W} m: {fresnel_strip(W):.0f} dB" for W in Wd), flush=True); T = time.time(); base = None
    for W in [0.] + Wd:
        z, y1 = run(True, W); z, y0 = run(False, W); D, O = db(y1 - y0), db(y0); k = (z > g - .12) & (z < g + .8); kb = np.abs(z - (g - a)) < .15; o = O[np.abs(z) < .15].max(); v = D[k].max(); base = v if base is None else base; gh = (z > a - .1) & (z < a + .45); tx = ""
        if W == 0: free = y0
        else: tx = f" | the screen's own echo {db(y0 - free)[gh].max() - o:.0f} dB near {a:.2f} m"
        if WALL: I = db(run(False, W, True)[1] - y0); kw = np.abs(z - WALL - .2) < .3; tx += f" | inner wall {WALL} m deep {I[kw].max() - o:.0f} dB"
        print(f"  screen {W} m: yard echo {v - o:.0f} dB against the house wall ({v - base:+.0f} dB), at {z[k][D[k].argmax()]:.2f} m{tx}  [{time.time() - T:.0f} s]", flush=True)
