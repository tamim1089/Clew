"""P2: what does an absorbing screen behind the antennas leave of the mirrored yard? Full wave solver in three dimensions, made for one GPU (cupy; without it the same kernel compiled with gcc on one core). Simulated, no ray tracer, so any number of bends round the screen is in it.
Scene: house wall 20 cm (eps 4), yard wall 20 cm of finite height, ground (eps 5), a pair of vertical dipoles that cancels backwards and a matching pair of probes 10 cm beside it, screen = foam 10 cm with rising loss and metal at its back, 8 cm behind the antennas, centred on the antennas.
Yard echo = run with yard wall minus run without it. Printed: with and without the screen, the screen's own echo, an inner wall for comparison.
Run on the GPU:  python claude_p2_fdtd3d.py <antenna distance> <yard wall distance> <yard wall height> <screen width> [<width> ...]
OFFX, OFFZ = middle of the screen beside and above the antennas, metres. DOWN=1: the screen reaches down to the ground, but for a slit of GAP metres (0.05; 0 = closed). SAVE=file.npz keeps the traces.
Small check on a laptop: SMALL=1 python claude_p2_fdtd3d.py 0.3 0.6 1.0 0.4   (coarse cells, only shows that it runs and that the check passes)"""
import os, sys, time, math, numpy as np
try:
    import cupy as cp; cp.zeros(1); dev = "GPU"
except Exception: cp = np; dev = "CPU"
C0, E0, M0 = 299792458., 8.854e-12, 4e-7 * math.pi; SMALL = os.environ.get("SMALL") == "1"
a, g, hy = map(float, sys.argv[1:4]); Ws = [float(q) for q in sys.argv[4:]]; FMAX = float(os.environ.get("FMAX", "3.2")) * 1e9; H = float(os.environ.get("CELL", C0 / FMAX / 2 / 7)) * (2.4 if SMALL else 1); DT = .55 * H / C0; F0, TW = FMAX * .72, .9 / FMAX; ZA = float(os.environ.get("ZA", "1.5" if not SMALL else ".4")); OFFX, OFFZ, DOWN = float(os.environ.get("OFFX", 0)), float(os.environ.get("OFFZ", 0)), os.environ.get("DOWN") == "1"; IN = float(os.environ.get("INNER", "1.63" if not SMALL else ".5")); SP = 14; GND = .3; GAP = float(os.environ.get("GAP", ".05")); SAVE = os.environ.get("SAVE")
LX = max(float(os.environ.get("LXMIN", "3.2")), max(Ws + [0]) + 1.4 + 2 * abs(OFFX)) if not SMALL else 1.2; TOP = min(max(hy, ZA + OFFZ + max(Ws + [0]) / 2) + .7, ZA + OFFZ + max(Ws + [0]) / 2 + 1.5) if not SMALL else 1.2   # a taller yard wall runs into the absorbing rim
BODY = """
  long q = i * (long)ny * nz + j * (long)nz + k, X = (long)ny * nz, Y = nz;
  if (part == 0) { if (i < nx - 1 && j < ny - 1 && k < nz - 1) { float b = db[q], a = 2.f * b / b0 - 1.f;
      Hx[q] = a * Hx[q] - b * ((Ez[q + Y] - Ez[q]) - (Ey[q + 1] - Ey[q]));
      Hy[q] = a * Hy[q] - b * ((Ex[q + 1] - Ex[q]) - (Ez[q + X] - Ez[q]));
      Hz[q] = a * Hz[q] - b * ((Ey[q + X] - Ey[q]) - (Ex[q + Y] - Ex[q])); } }
  else if (i > 0 && j > 0 && k > 0) { float a = ca[q], b = cb[q];
      Ex[q] = a * Ex[q] + b * ((Hz[q] - Hz[q - Y]) - (Hy[q] - Hy[q - 1]));
      Ey[q] = a * Ey[q] + b * ((Hx[q] - Hx[q - 1]) - (Hz[q] - Hz[q - X]));
      Ez[q] = a * Ez[q] + b * ((Hy[q] - Hy[q - X]) - (Hx[q] - Hx[q - Y])); }
"""
ARG = "float *Ex, float *Ey, float *Ez, float *Hx, float *Hy, float *Hz, const float *ca, const float *cb, const float *db, float b0, int nx, int ny, int nz, int part"
if cp is not np:
    K = cp.RawKernel('extern "C" __global__ void st(' + ARG + ") { long id = blockIdx.x * (long)blockDim.x + threadIdx.x; if (id >= (long)nx * ny * nz) return; int k = id % nz, j = (id / nz) % ny, i = id / ((long)ny * nz);" + BODY + "}", "st")
    def step_(F, ca, cb, db, b0, sh, part): n = sh[0] * sh[1] * sh[2]; K((-(-n // 256),), (256,), (*F, ca, cb, db, np.float32(b0), *map(np.int32, sh), np.int32(part)))
else:
    import ctypes, subprocess, tempfile
    d_ = tempfile.mkdtemp(); open(d_ + "/k.c", "w").write("#include <xmmintrin.h>\nvoid st(" + ARG + ") { _mm_setcsr(_mm_getcsr() | 0x8040); for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++) {" + BODY + "} }"); subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", d_ + "/k.so", d_ + "/k.c"], check=True); LIB = ctypes.CDLL(d_ + "/k.so")
    def step_(F, ca, cb, db, b0, sh, part): LIB.st(*(q.ctypes.data_as(ctypes.c_void_p) for q in (*F, ca, cb, db)), ctypes.c_float(b0), *map(int, sh), part)
def run(yard, W, inner=False):
    Y0 = -(g + .35); nx, ny, nz = int(LX / H) + 2 * SP, int(((IN or .1) + .5 - Y0) / H) + 2 * SP, int((TOP + GND) / H) + 2 * SP; x = (np.arange(nx) - nx // 2) * H; y = (np.arange(ny) - SP) * H + Y0; z = (np.arange(nz) - SP) * H - GND; f4 = np.float32
    e = np.ones((nx, ny, nz), f4); s = np.zeros((nx, ny, nz), f4); m = (y >= 0) & (y < .2); e[:, m] = 4.; s[:, m] = .03
    if inner: m = (y >= IN) & (y < IN + .1); e[:, m] = 4.; s[:, m] = .03
    if yard: b = np.ix_(np.ones(nx, bool), (y <= -g) & (y > -g - .2), z < hy); e[b] = 4.; s[b] = .03
    e[:, :, z < 0] = 5.; s[:, :, z < 0] = .02
    if W:
        i, k, v = np.abs(x - OFFX) <= W / 2, (z <= ZA + OFFZ + W / 2) & (z > GAP) & (DOWN | (z >= ZA + OFFZ - W / 2)), -y - a - .08; m = (v >= 0) & (v < .1); s[np.ix_(i, m, k)] = (.3 * (v[m] / .1) ** 2)[None, :, None]; s[np.ix_(i, (v >= .1) & (v < .1 + 2.1 * H), k)] = 1e5
    d = np.zeros((nx, ny, nz), f4); r = (np.arange(SP, 0, -1) / SP) ** 3 * 4 * E0 * C0 / (H * SP)
    for ax, n in enumerate((nx, ny, nz)): q = np.zeros(n); q[:SP] = r; q[-SP:] = r[::-1]; d = np.maximum(d, q.reshape([-1 if t == ax else 1 for t in range(3)])).astype(f4)
    L = s * DT / (2 * e * E0) + d * DT / (2 * E0); ca, cb = cp.asarray((1 - L) / (1 + L), f4), cp.asarray(DT / (E0 * e * H) / (1 + L), f4); b0 = DT / (M0 * H); db = cp.asarray(b0 / (1 + d * DT / (2 * E0)), f4); del e, s, d, L
    F = [cp.zeros((nx, ny, nz), f4) for _ in range(6)]; Ez = F[2]; i0, j0, k0 = nx // 2, int(np.abs(y + a).argmin()), int(np.abs(z - ZA).argmin()); i1 = i0 + max(1, round(.1 / H)); n = int((2 * (a + g) + 2.2) / C0 / DT); out = cp.zeros((n, 2), f4); t0 = 3.6 * TW; mb = max(1, round(.02 / H)); lag = mb * H / C0; pulse = lambda t: math.exp(-(t / TW) ** 2) * math.sin(2 * math.pi * F0 * t)   # the rear one repeats the front one later and upside down: silent backwards, deaf from behind
    for step in range(n):
        for part in (0, 1): step_(F, ca, cb, db, b0, (nx, ny, nz), part)
        t = step * DT - t0; Ez[i0, j0, k0] += pulse(t); Ez[i0, j0 - mb, k0] -= pulse(t - lag); out[step, 0] = Ez[i1, j0, k0]; out[step, 1] = Ez[i1, j0 - mb, k0]
    out = (cp.asnumpy(out) if cp is not np else out).astype(float); T = np.arange(n) * DT; out = out[:, 0] - np.interp(T - lag, T, out[:, 1], left=0.); return (T - t0) * C0 / 2 - a, out, nx * ny * nz * n
def lev(y):
    n = len(y); w = np.zeros(n); w[0] = 1; w[1:(n + 1) // 2] = 2; return 20 * np.log10(np.abs(np.fft.ifft(np.fft.fft(y) * w)) + 1e-30)
if __name__ == "__main__":
    T = time.time(); base = None; KEPT = {}; print(f"{dev}, cell {H * 1000:.1f} mm, band to {FMAX / 1e9} GHz, antennas {a} m from the house at {ZA} m height, yard wall {g} m away and {hy} m high", flush=True)
    for W in [0.] + Ws:
        z, y1, n = run(True, W); _, y0, _ = run(False, W); D, O = lev(y1 - y0), lev(y0); k = (z > g - .12) & (z < g + .9); o = O[np.abs(z) < .15].max(); v = D[k].max(); assert np.isfinite(v) and np.abs((y1 - y0)[z < g - 2 * a - .3]).max() < 1e-4 * np.abs(y0).max(), "yard echo arrives before it can"
        if W == 0: free, base = y0, v; tx = f" | inner wall {IN} m deep {lev(run(False, 0., True)[1] - y0)[np.abs(z - IN - .2) < .3].max() - o:.0f} dB" if IN else ""
        else: gh = (z > a - .1) & (z < a + .45); tx = f" | the screen's own echo {lev(y0 - free)[gh].max() - o:.0f} dB"
        KEPT[f"yard_{W}"], KEPT[f"none_{W}"], KEPT["z"] = (y1 - y0).astype(np.float32), y0.astype(np.float32), z
        if SAVE: np.savez_compressed(SAVE, **KEPT)
        w1, w2 = (z > g - .12) & (z < g + .24), (z >= g + .24) & (z < g + 1.2); tx += f" | at the wall's own depth {D[w1].max() - o:.0f} dB, 0.24 to 1.2 m behind it {D[w2].max() - o:.0f} dB at {z[w2][D[w2].argmax()]:.2f} m"
        print(f"screen {W} m: yard echo {v - o:.0f} dB against the house wall ({v - base:+.0f} dB), at {z[k][D[k].argmax()]:.2f} m{tx}  [{time.time() - T:.0f} s, {n / 1e9:.0f} billion cell steps a run]", flush=True)
