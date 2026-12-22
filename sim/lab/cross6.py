"""Method 6, step 1: send on one side of the villa, receive on the opposite side. Full field from above (fdtd2.c). Does the first arrival tell the number of inner walls on the straight line? Simulated, no radar scan, plan used on purpose.
Usage: python cross6.py run <air|shut|open|none> <sender number,...> <out folder> | python cross6.py table <folder>"""
import os, sys, time, ctypes, glob; os.environ.setdefault("VILLA", "G502"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from scipy.special import hankel2
assert os.environ["VILLA"] in ("G501", "G502"); C = 299792458.; H = float(os.environ.get("CELL", ".01")); F = np.linspace(1e9, 2e9, 201); O = V.OUT; W, D = O["width"], O["depth"]; G, A = V.GAPS, V.DISTS; Z = 1.6; ME = (1., 200.)
wood = V.CUSTOM["door_wood"]; OUT, INN, BND = [(V.HB_EPS * V.EPSF.get(k, 1.), float(V.HB_SIG[k])) for k in ("out", "in", "bnd")]; RC = (5.24, .196); GL = lambda h: (1., 61 / 377 / h)      # concrete 28 dB through 0.2 m, coated pane 30 dB in one cell
SEND = [("front", x) for x in (1.5, 4.5, 7.5, 10.5, 13.5)] + [("west", y * D) for y in (.13, .38, .62, .87)] + [("back", x) for x in (3., 6., 9., 12., 14.5)] + [("east", y * D) for y in (.06, .25, .50, .75)]      # 0 to 8: step 1; 9 to 17 added by the lead 2026-12-22 13:20 for the judge
def place(s, u): return dict(front=(u, -A["front"]), back=(u, D + A["back"]), west=(-A["west"], u), east=(W + A["east"], u))[s]
RECV = [(s, u) for s in ("front", "back", "west", "east") for u in np.arange(.25, (W if s in ("front", "back") else D) - .1, .25)]; OPP = dict(front="back", west="east")
def bodies(kind):
    """(material, x0, x1, y0, y1), later ones overwrite"""
    L = []; put = lambda ax, at, a, b, t, m, o=0.: L.append((m, a, b, at + o, at + o + t) if ax == "x" else (m, at + o, at + o + t, a, b)); g = .2; x0, x1, y0, y1 = -G["west"], W + G["east"], -G["front"], D + G["back"]
    for ax, at, a, b in (("x", y0 - g, x0 - g, x1 + g), ("x", y1, x0 - g, x1 + g), ("y", x0 - g, y0 - g, y1 + g), ("y", x1, y0 - g, y1 + g)): put(ax, at, a, b, g, BND)
    for a, b in V.BOUNDARY["doors"]: put("x", y0 - g, a, b, g, (1., 0.)); put("x", y0 - g, a, b, 2 * H, ME)
    for w in V.WALLS:
        if not w["z"][0] <= Z < w["z"][1]: continue
        out = w["grp"] == "out"; t = w["t"]; at = w["at"] - (t if out and w["at"] > 1 else 0 if out else t / 2)
        if not out and kind == "none": continue
        put(w["axis"], at, w["a"], w["b"], t, OUT if out else INN)
        for a, b in w["rc_s"] if out else []: put(w["axis"], at, a, b, t, RC)
        for q in w["windows"]:
            if q[2] < Z < q[3]: put(w["axis"], at, q[0], q[1], t, (1., 0.)); put(w["axis"], at, q[0], q[1], H, GL(H), t / 2)
        for a, b in w["doors"]:
            put(w["axis"], at, a, b, t, (1., 0.))
            if out: put(w["axis"], at, a, b, 2 * H, ME, t / 2)
            elif kind == "shut": put(w["axis"], at, a, b, round(wood[2] / H) * H, wood[:2], t / 2)
    return L
def solve(eps, sig, s, rx, T):
    L = ctypes.CDLL(os.environ.get("FDTD", "sim/lab/fdtd2.so")); dt = .95 * H / C / 2 ** .5; nt = int(T / dt); t = np.arange(nt) * dt; src = (np.exp(-((t - 2.4e-9) / .6e-9) ** 2) * np.cos(2 * np.pi * 1.5e9 * (t - 2.4e-9))).astype(np.float32); f = lambda q: q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); g = lambda q: q.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); ix, iy = [np.ascontiguousarray(rx[:, k], np.int32) for k in (0, 1)]; rec = np.zeros((len(rx), nt), np.float32)
    L.run(0, *eps.shape, nt, ctypes.c_double(H), ctypes.c_double(dt), f(eps), f(sig), 20, int(s[0]), int(s[1]), f(src), len(rx), g(ix), g(iy), f(rec)); return np.stack([rec @ np.exp(-2j * np.pi * q * t) for q in F], 1), 20 * np.log10(np.abs(rec[:, -200:]).max() / np.abs(rec).max())
def run(kind, ks, out):
    os.makedirs(out, exist_ok=True); m = round(4 / H); e = np.ones((m, m), np.float32); one = solve(e, 0 * e, (m // 2, m // 2), np.array([[m // 2 + round(1 / H), m // 2]]), 14e-9)[0][0] / hankel2(0, 2 * np.pi * F / C * round(1 / H) * H)
    X0, Y0 = -G["west"] - 1., -G["front"] - 1.; nx, ny = round((W + G["east"] + 1. - X0) / H), round((D + G["back"] + 1. - Y0) / H); eps, sig = np.ones((nx, ny), np.float32), np.zeros((nx, ny), np.float32); ix = lambda q, o: int(round((q - o) / H))
    for (ep, sg), a, b, c, d in [] if kind == 'air' else bodies(kind): q = np.s_[max(ix(a, X0), 0):max(ix(b, X0), ix(a, X0) + 1), max(ix(c, Y0), 0):max(ix(d, Y0), ix(c, Y0) + 1)]; eps[q] = ep; sig[q] = sg
    rx = np.array([(ix(p[0], X0), ix(p[1], Y0)) for p in (place(*r) for r in RECV)])
    for k in ks:
        t = time.time(); p = place(*SEND[k]); X, late = solve(eps, sig, (ix(p[0], X0), ix(p[1], Y0)), rx, 115e-9); np.savez(f"{out}/{kind}_{k}.npz", X=(X / one).astype(np.complex64), kind=kind, k=k, cell=H); print(f"{kind} sender {k} {SEND[k]}: {nx * ny / 1e6:.1f} million cells, left at the end {late:.0f} dB, {time.time() - t:.0f} s", flush=True)
def cells():
    """Grid cells of all places as run() rounds them -> senders, receivers (cell numbers)"""
    X0, Y0 = -G["west"] - 1., -G["front"] - 1.; ix = lambda q, o: int(round((q - o) / H)); f = lambda L: np.array([(ix(p[0], X0), ix(p[1], Y0)) for p in (place(*r) for r in L)]); return f(SEND), f(RECV)
def run_shared(out):
    """In air only the offset between sender and receiver counts: one run with the sender near a corner serves all places of this villa. Same grid, same source."""
    os.makedirs(out, exist_ok=True); t = time.time(); m = round(4 / H); e = np.ones((m, m), np.float32); one = solve(e, 0 * e, (m // 2, m // 2), np.array([[m // 2 + round(1 / H), m // 2]]), 14e-9)[0][0] / hankel2(0, 2 * np.pi * F / C * round(1 / H) * H)
    s, q = cells(); o = np.unique(np.concatenate([np.abs(q - p) for p in s]), axis=0); c = round(1.3 / H); nx, ny = o.max(0) + 2 * c; e = np.ones((nx, ny), np.float32); X, late = solve(e, 0 * e, (c, c), o + c, 115e-9); np.savez(f"{out}/airshared.npz", X=(X / one).astype(np.complex64), off=o); print(f"shared air run {os.environ['VILLA']}: {len(o)} offsets, {nx * ny / 1e6:.1f} million cells, left {late:.0f} dB, {time.time() - t:.0f} s", flush=True)
def air_of(folder, k):
    """Air run of sender k taken from the shared one, in the order of RECV"""
    q = np.load(f"{folder}/airshared.npz"); w = {tuple(o): i for i, o in enumerate(q["off"])}; s, rc = cells(); return q["X"][[w[tuple(o)] for o in np.abs(rc - s[k])]]
def check_shared(folder):
    d = np.arange(-.15, .85, .001); w = np.hanning(len(F) + 2)[1:-1]; E = np.exp(2j * np.pi * np.outer(F, d) / C); L = []; dl = []
    for k in range(9):
        own, sh = np.load(f"{folder}/air_{k}.npz")["X"], air_of(folder, k); m = np.array([r[0] != SEND[k][0] for r in RECV]); e = np.abs((sh[m] / own[m] * w) @ E) / w.sum(); L += list(20 * np.log10(e.max(1))); dl += list(100 * d[e.argmax(1)])
    L, dl = np.array(L), np.array(dl); print(f"shared against {9} own air runs, {len(L)} lines: level off by at most {np.abs(L).max():.3f} dB, delay by at most {np.abs(dl).max():.2f} cm -> {'PASS' if np.abs(L).max() <= .2 and np.abs(dl).max() <= 1 else 'FAIL'} (limits 0.2 dB, 1 cm)")
def line(p, q):
    """What the straight line meets: (inner walls, shut or open inner doors, seen from outside: column, window, steel door), cos to the first outer wall, clear = no wall end or door edge within 0.3 m"""
    n = d = bad = 0; clear = True
    for w in V.WALLS:
        if not w["z"][0] <= Z < w["z"][1]: continue
        i = 1 if w["axis"] == "x" else 0; at = w["at"]
        if (p[i] - at) * (q[i] - at) >= 0: continue
        u = p[1 - i] + (q[1 - i] - p[1 - i]) * (at - p[i]) / (q[i] - p[i])
        if not w["a"] - .3 < u < w["b"] + .3: continue
        inside = w["a"] < u < w["b"]; hit = lambda L: any(a <= u <= b for a, b, *_ in L); ends = [v for a, b in w["doors"] for v in (a, b)] + [w["a"], w["b"]]
        if w["grp"] == "out": bad += not inside or hit(w["rc_s"]) or hit([x for x in w["windows"] if x[2] < Z < x[3]]) or hit(w["doors"])
        else: clear &= min(abs(u - v) for v in ends) > .3; n += inside and not hit(w["doors"]); d += inside and hit(w["doors"])
    return n, d, bad, clear
def outer(c):
    """through the two outer walls at cosine c, extra to air"""
    er = OUT[0] - 1j * OUT[1] / (2 * np.pi * F * 8.8541878128e-12); s = np.sqrt(er - 1 + c * c); r = (c - s) / (c + s); k = 2 * np.pi * F / C; ph = np.exp(-1j * k * s * .2); return ((1 - r * r) * ph / (1 - r * r * ph ** 2) * np.exp(1j * k * c * .2)) ** 2
def first(X, X0, c):
    """-> level dB (distance and outer walls taken off), delay in m of air beyond the straight line and the outer walls"""
    y = X / X0 / outer(c)        # X0: same places, same grid, nothing but air, so the grid's own slowness cancels
    d = np.arange(-.15, .85, .005); w = np.hanning(len(F) + 2)[1:-1]; e = np.abs((y * w) @ np.exp(2j * np.pi * np.outer(F, d) / C)) / w.sum(); i = e.argmax(); return 20 * np.log10(e[i]), d[i]
def rows(folder, kind):
    o = []
    for f in sorted(glob.glob(f"{folder}/{kind}_[0-8].npz")):
        q = np.load(f); k = int(q["k"]); air = np.load(f"{folder}/air_{k}.npz")["X"]; s, u = SEND[k]; p = np.array(place(s, u))
        for (rs, v), X, X0 in zip(RECV, q["X"], air):
            if rs != OPP[s]: continue
            r = np.array(place(rs, v)); R = np.hypot(*(r - p)); c = abs((r - p)[1 if s == "front" else 0]) / R; o.append((k, v, *line(p, r), *first(X, X0, c)))
    return np.array(o, float)
def table(folder):
    rng = np.random.default_rng(1)
    for kind in ("none", "shut", "open"):
        T = rows(folder, kind)
        if not len(T): continue
        print(f"\n{dict(none='HOUSE WITHOUT INNER WALLS', shut='DOORS SHUT', open='DOORS OPEN')[kind]}: {len(T)} lines, {int((T[:, 4] > 0).sum())} of them through a column, window or outside door")
        for name, m in (("clear of these, no inner door on the line (MAIN)", (T[:, 4] == 0) & (T[:, 3] == 0)), ("same and no wall end or door edge within 0.3 m", (T[:, 4] == 0) & (T[:, 3] == 0) & (T[:, 5] == 1)), ("one inner door on the line", (T[:, 4] == 0) & (T[:, 3] == 1)), ("through column, window or outside door", T[:, 4] > 0)):
            print(" ", name); st = {}
            for n in range(6):
                q = T[m & (T[:, 2] == n)]
                if len(q): e = [np.std(q[:, 7] + rng.normal(size=len(q)) * s * 2 ** .5) for s in (.005, .03)]; st[n] = (len(q), q[:, 6].mean(), q[:, 6].std(), q[:, 7].mean(), q[:, 7].std(), *e); print(f"    {n} walls: {len(q):3d} lines | level {q[:, 6].mean():6.1f} dB, spread {q[:, 6].std():4.1f} | delay {100 * q[:, 7].mean():5.1f} cm, spread {100 * q[:, 7].std():4.1f} (5 mm error {100 * e[0]:.1f}, 3 cm {100 * e[1]:.1f})")
            for n in range(5):
                if n in st and n + 1 in st and min(st[n][0], st[n + 1][0]) >= 10 and kind != "none": a, b = st[n], st[n + 1]; print(f"      {n} against {n + 1}: level {abs(a[1] - b[1]) / max(a[2], b[2]):.1f} spreads apart, delay {abs(a[3] - b[3]) / max(a[4], b[4]):.1f}, with 5 mm {abs(a[3] - b[3]) / max(a[5], b[5]):.1f}, with 3 cm {abs(a[3] - b[3]) / max(a[6], b[6]):.1f} (pass: over 2)")
def alike(T, col):
    """How alike the errors of neighbouring receivers are (sender fixed): error = value minus the mean of all lines with the same count; correlation by shift. -> [(shift m, correlation, pairs)], first shift under 0.5"""
    m = (T[:, 4] == 0) & (T[:, 3] == 0); T = T[m]; e = T[:, col].copy()
    for n in set(T[:, 2]): e[T[:, 2] == n] -= T[T[:, 2] == n, col].mean()
    i, j = np.triu_indices(len(T), 1); same = T[i, 0] == T[j, 0]; i, j = i[same], j[same]; h = np.abs(T[i, 1] - T[j, 1]); v = (e ** 2).mean(); o = [(k * .25, (e[i] * e[j])[np.abs(h - k * .25) < .01].mean() / v, int((np.abs(h - k * .25) < .01).sum())) for k in range(1, 17) if (np.abs(h - k * .25) < .01).sum() >= 10]
    return o, next((q[0] for q in o if q[1] < .5), None)
def lengths(folder):
    print("\nERRORS OF NEIGHBOURING LINES (receiver moved, sender fixed; lines clear of outside things and inner doors): correlation by shift, over how many metres it stays above 0.5")
    for kind in ("none", "shut", "open"):
        T = rows(folder, kind)
        if len(T):
            for col, name in ((6, "level"), (7, "delay")): o, L = alike(T, col); print(f"  {kind:5s} {name}: under 0.5 from {L} m | " + " ".join(f"{h:.2f}m:{c:.2f}" for h, c, _ in o[:12]))
if __name__ == "__main__":
    if sys.argv[1] == "run": run(sys.argv[2], [int(k) for k in sys.argv[3].split(",")], sys.argv[4])
    elif sys.argv[1] == "shared": run_shared(sys.argv[2])
    elif sys.argv[1] == "check": check_shared(sys.argv[2])
    else: table(sys.argv[2]); lengths(sys.argv[2])
