"""Full wave 2D check of the ceiling corner idea. SIMULATED. Vertical slice of G502 through y = 3 m, seen from the east.
u = metres into the house from the face of the east wall, z = height. Electric field along the facade (horizontal
polarisation), so every wall and slab here is what the field sees in 3D if it runs on along y. Omni line sources (no
antenna pattern: the yard behind gets the full wave, which is the hard case). Kernel: claude_fdtd.c (Claude).
Usage: python upstairs_fdtd2d.py <g|u> <full|bare|fullgrid|baregrid> <first source> <last source+1>
...grid = metal T-bar strips (24 mm, every 0.6 m, running along the facade) under the hung ceilings.
atcopy = the ground inner wall moved to 2.08 m deep, where the garden wall's mirror image lands (bare is the clutter).
fullhard/barehard = worst ceiling we could think of: metal grid, AC duct beside the wall, pipe and cable tray under the
slab, and our own balcony slab (out to u = -1.1) above the antennas.
yard = ground, garden wall and neighbour without our house: the direct wave and the echoes from straight behind, which
a real antenna with a weak back lobe does not receive. Subtracted from the clutter.     13 sources, 5 cm apart, u = -1.0
g = stick at 0.7 to 1.3 m, u = stick at 3.9 to 4.5 m. full = with the inner walls, bare = without them.
Saves the 13 received traces of each source in the scratch folder given by OUT."""
import ctypes, math, os, subprocess, sys, tempfile, time
import numpy as np

C0, E0, M0 = 299792458.0, 8.854e-12, 4e-7 * math.pi
HS = dict(g=0.006, u=0.007)                       # cell size per stack
SP = 60
OUT = os.environ.get("OUT", "/tmp")
ZS = dict(g=np.round(1.0 + (np.arange(13) - 6) * 0.05, 3), u=np.round(4.2 + (np.arange(13) - 6) * 0.05, 3))
UA = -1.0
# G502 materials (villa constants): relative permittivity, conductivity S/m at about 2.4 GHz
OUTB, INB, BND = (3.5 * 0.891, 0.101), (3.5 * 1.089, 0.0785), (3.5 * 0.878, 0.097)
CONC, SOIL, BOARD = (5.24, 0.092), (13.8, 0.146), (2.73, 0.019)
# only what can arrive by the time of the corner echoes: ground stick 30 ns (9 m of path), upper stick 50 ns
BOX = dict(g=(-2.7, 2.7, -0.4, 4.0), u=(-4.6, 4.0, -0.4, 7.3))
T_END = dict(g=30e-9, u=36e-9)                  # upper stick: only the 2.98 m wall fits in this


def scene(stack, walls, grid=False, g_at=1.58, hard=False, yard=False):
    u0, u1, z0, z1 = BOX[stack]
    H = HS[stack]
    nx, ny = int(round((u1 - u0) / H)) + 2 * SP, int(round((z1 - z0) / H)) + 2 * SP
    uu = u0 + (np.arange(nx) - SP) * H + H / 2
    zz = z0 + (np.arange(ny) - SP) * H + H / 2
    e = np.ones((nx, ny), np.float32)
    s = np.zeros((nx, ny), np.float32)

    def box(a, b, c, d, m):
        i = (uu >= a) & (uu < b)
        j = (zz >= c) & (zz < d)
        e[np.ix_(i, j)] = m[0]
        s[np.ix_(i, j)] = m[1]

    box(-99, 0.0, -99, 0.0, SOIL)                                   # ground outside
    if yard:
        box(0.0, 99, -99, 0.0, SOIL)
        box(-2.28, -2.08, 0.0, 1.96, BND)
        box(-4.35, -4.15, 0.0, 7.0, OUTB)
        return uu, zz, e, s
    box(0.0, 99, -99, 0.0, CONC)                                    # floor slab of the house
    box(-2.28, -2.08, 0.0, 1.96, BND)                               # garden wall
    box(-4.35, -4.15, 0.0, 7.0, OUTB)                               # neighbour house
    box(0.0, 0.2, 0.0, 7.0, OUTB)                                   # our east wall (no window at y = 3)
    for c, d in ((2.964, 3.5), (6.464, 7.0)):
        box(0.0, 0.2, c, d, CONC)                                   # ring beams in it
    box(0.2, 6.38, 3.3, 3.5, CONC)                                  # first floor slab, stair hole beyond 6.38
    box(8.0, 99, 3.3, 3.5, CONC)
    box(0.2, 99, 6.8, 7.0, CONC)                                    # roof slab
    for zc in (2.763, 6.263):
        box(0.2, 99, zc, zc + 0.0125, BOARD)                        # hung ceilings
        if grid:
            for x in 0.8 + 0.6 * np.arange(9):
                box(x, x + 0.024, zc - 0.008, zc, (1.0, 1e7))          # metal ceiling grid bar
    if hard:
        METAL = (1.0, 1e7)
        box(1.10, 1.50, 2.80, 3.05, METAL)                          # AC duct above the hung ceiling, beside the wall
        box(1.51, 1.55, 3.24, 3.28, METAL)                          # water pipe under the slab, at the wall
        box(0.55, 0.75, 3.27, 3.29, METAL)                          # cable tray
        box(-1.10, 0.0, 3.30, 3.50, CONC)                           # balcony slab of our own house
    if walls:
        box(g_at, g_at + 0.10, 0.0, 3.3, INB)                       # g_y_street0 (moved for atcopy)
        box(2.93, 3.03, 3.5, 6.8, INB)                              # f_y_street1
        box(5.53, 5.63, 3.5, 6.8, INB)                              # f_y_street2
    return uu, zz, e, s


def solve(stack, case, first, last):
    walls, grid, hard = case.startswith('full') or case == 'atcopy', case.endswith(('grid', 'hard')), case.endswith('hard')
    here = os.path.dirname(os.path.abspath(__file__))
    so = os.path.join(tempfile.mkdtemp(dir=OUT), "f.so")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", so, os.path.join(here, "claude_fdtd.c")], check=True)
    lib = ctypes.CDLL(so)
    uu, zz, e, s = scene(stack, walls, grid, 2.08 if case == 'atcopy' else 1.58, hard, case == 'yard')
    H = HS[stack]
    DT = 0.68 * H / C0
    nx, ny = e.shape
    d = np.zeros((nx, ny), np.float32)
    r = (np.arange(SP, 0, -1) / SP) ** 3 * 0.25
    for q in (d, d[::-1], d.T, d.T[::-1]):
        q[:SP] = np.maximum(q[:SP], r[:, None])
    L = s * DT / (2 * e * E0) + d * DT / (2 * E0)
    Q = d * DT / (2 * E0)
    K = [np.ascontiguousarray(q, np.float32) for q in ((1 - L) / (1 + L), DT / (E0 * e * H) / (1 + L), (1 - Q) / (1 + Q), DT / (M0 * H) / (1 + Q))]
    del d, L, Q
    n = int(T_END[stack] / DT)
    t = np.arange(n) * DT
    src = (np.exp(-((t - 1.4e-9) / 0.36e-9) ** 2) * np.sin(2 * np.pi * 2.4e9 * (t - 1.4e-9))).astype(np.float32)
    i0 = int(np.argmin(np.abs(uu - UA)))
    idx = np.array([i0 * ny + int(np.argmin(np.abs(zz - z))) for z in ZS[stack]], np.int32)
    P = lambda q: q.ctypes.data_as(ctypes.c_void_p)
    T = time.time()
    for k in range(first, last):
        F = [np.zeros((nx, ny), np.float32) for _ in range(3)]
        out = np.zeros((n, len(idx)), np.float32)
        lib.run(nx, ny, n, *map(P, F), *map(P, K), int(idx[k]), P(src), len(idx), P(idx), P(out))
        np.save(os.path.join(OUT, f"fd_{stack}_{case}_{k}.npy"), out[::2])
        print(f"source {k} at z {ZS[stack][k]:.2f}: {time.time() - T:.0f} s ({nx} x {ny} cells, {n} steps)", flush=True)
        if time.time() - T > 30:                                    # keep each run short
            break
    os.remove(so)


if __name__ == "__main__":
    solve(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
