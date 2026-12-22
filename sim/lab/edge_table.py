"""Echo of the free end of one sheet from the full field solver, as a table for the edge repair (2026-12-22, simulated). Two dimensions, one sheet per table.
The sheet fills a < 0, 0 < y < t; its end is at a = 0. Sender 1.5 m from the edge point (0, 0) at angle alf from the normal: a = r sin(alf), y = -r cos(alf); alf < 0 is in front of the sheet. Receivers on the same circle, 3 and 8 degrees to both sides.
Strength D: field = field of the sender at the edge * D * exp(-jkr) / sqrt(r). For alf < 0 (and 0) the same sheet without end is taken off, so D there is the edge plus nothing of the mirror.
run <sheet> <mode> <alf>: one run, file OUT/ft_<sheet>_<mode>_<alf>.npz.  list: all runs in order.  Mode 0: field along the edge, 1: across.
Table angles and check angles were fixed before the first run."""
import os, sys, time, ctypes, numpy as np
C = 299792458.; F = np.linspace(1.6e9, 4.8e9, 401); R0 = 1.5; OFF = np.array([-8., -3., 3., 8.]); OUT = os.environ.get("OUT", "results/oneside/around/profile/edge_table")
TABLE = (-75, -60, -45, -30, -15, 0, 10, 20, 30, 40, 50, 60, 70, 80, 88); CHECK = (-37, 25, 55)
SHEETS = ("wood2", "in10", "out20", "wood3", "wood4")


def sheet(n):
    """eps, sigma, thickness: numbers of the tracer (field_cases.py prints them with 'mats')"""
    import json; return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "edge_table_mats.json")))[n]


def solve(eps, sig, mode, h, dt, nt, src, s, rx, ry):
    L = ctypes.CDLL(os.environ.get("FDTD", "sim/lab/fdtd2.so")); f = lambda q: q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); g = lambda q: q.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); rec = np.zeros((len(rx), nt), np.float32)
    L.run(mode, *eps.shape, nt, ctypes.c_double(h), ctypes.c_double(dt), f(eps), f(sig), 20, s[0], s[1], f(src), len(rx), g(rx), g(ry), f(rec)); return rec


def run(name, mode, alf):
    t0 = time.time(); e, s_, t = sheet(name); h = .0025; dt = .95 * h / C / 2 ** .5; T = (24e-9 if t < .05 else 30e-9); nt = int(T / dt); tt = np.arange(nt) * dt; src = (np.exp(-((tt - 1.2e-9) / .22e-9) ** 2) * np.cos(2 * np.pi * 3.2e9 * (tt - 1.2e-9))).astype(np.float32)
    ang = np.radians(np.r_[alf, alf + OFF]); pa, py = R0 * np.sin(ang), -R0 * np.cos(ang); A0, A1 = min(pa.min(), -.6) - .25, max(pa.max(), .3) + .25; Y0, Y1 = min(py.min(), 0) - .25, max(py.max(), t) + .35
    nx, ny = round((A1 - A0) / h), round((Y1 - Y0) / h); a, y = A0 + np.arange(nx) * h, Y0 + np.arange(ny) * h; ia, iy = np.rint((pa - A0) / h).astype(np.int32), np.rint((py - Y0) / h).astype(np.int32); q = lambda: np.ones((nx, ny), np.float32)
    def body(end): eps, sig = q(), 0 * q(); w = np.ix_(a < end - h / 2, (y >= -h / 2) & (y < t - h / 2)); eps[w] = e; sig[w] = s_; return solve(eps, sig, mode, h, dt, nt, src, (int(ia[0]), int(iy[0])), ia[1:].copy(), iy[1:].copy())
    one = body(0.); full = body(99.) if alf <= 0 else None; free = solve(q(), 0 * q(), mode, h, dt, nt, src, (int(ia[0]), int(iy[0])), ia[1:].copy(), iy[1:].copy())
    x = one - (full if alf <= 0 else free); W = np.exp(-2j * np.pi * np.outer(F, tt)); X, X0 = x @ W.T, free @ W.T; from scipy.special import hankel2
    ga, gy = A0 + ia * h, Y0 + iy * h; k = 2 * np.pi * F / C; d = np.hypot(ga[1:] - ga[0], gy[1:] - gy[0]); src_ = X0[3] / hankel2(0, k * d[3]) * np.sqrt(2 / (np.pi * k)) * np.exp(1j * np.pi / 4); r = np.hypot(ga, gy)
    D = X / src_ * np.sqrt(r[0] * r[1:])[:, None] * np.exp(1j * k * (r[0] + r[1:, None])); late = 20 * np.log10(abs(x[:, -200:]).max() / abs(x).max())
    os.makedirs(OUT, exist_ok=True); np.savez(f"{OUT}/ft_{name}_{mode}_{alf}.npz", D=D, a=ga, y=gy, F=F, late=late, eps=e, sig=s_, t=t); print(f"{name} mode {mode} angle {alf}: {nx * ny / 1e6:.1f} million cells, {nt} steps, left {late:.0f} dB, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "run": run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else: [print(s, m, x) for s, m in (("in10", 0), ("out20", 0), ("wood4", 0), ("in10", 1), ("out20", 1), ("wood4", 1), ("wood2", 0), ("wood2", 1), ("wood3", 0), ("wood3", 1)) for x in TABLE + CHECK if not os.path.exists(f"{OUT}/ft_{s}_{m}_{x}.npz")]      # 12:59: door leaves are boxes of two 2 cm skins, 4 cm thick, so wood4 is what doors need
