"""Can an up-and-down stack of antennas hear a wall by its ceiling corner, at an angle no outside object can fake?
CALCULATED with upstairs_image.py on G502. The stack is 13 places, 5 cm apart (0.6 m), monostatic pairs, delay and sum
in range and elevation. For each wall: its own echo and the outside-only echo, both at (a) level, the usual way, and
(b) its corner with the ceiling slab, seen upward. dB against the outer wall's own level echo at the same range rule.
Usage: python upstairs_elev.py <side> <floor 0|1> [a=1.0] [pol=HH] [mid height=1.0] [pitch up deg=25]"""
import os, sys, time, math
os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502")
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import numpy as np, upstairs_image as U, villa as V

side, floor = sys.argv[1], int(sys.argv[2])
a = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
pol = sys.argv[4] if len(sys.argv) > 4 else "HH"
z0 = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
up = float(sys.argv[6]) if len(sys.argv) > 6 else 25.0
NH, DZ = 13, 0.05
T = time.time()
S = U.scene()
seqs = U.sequences(S, side)
house, length, D = U.side_frame(side)
k = dict(west=0, east=0, front=1, back=1)[side]
pre = "g_" if floor == 0 else "f_"
walls = [w for w in V.WALLS if w["name"].startswith(pre) and w["axis"] == ("y" if k == 0 else "x") and (not os.environ.get("ONLY") or w["name"] in os.environ["ONLY"].split(","))]
inner = {w["name"] for w in V.WALLS if w["name"] not in ("facade", "back", "west", "east")}
behind = {s.name for s in S if s.tag in ("neighbour", "garden", "street", "car", "unit")}
ceil_z = 3.5 if floor == 0 else 7.0
dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1)
outer = next(s for s in S if s.name == dict(front="facade").get(side, side))
zs = z0 + (np.arange(NH) - (NH - 1) / 2) * DZ
taper = np.hanning(NH + 2)[1:-1]; taper = taper / taper.sum()

# the wall list with depths and where along the side they stand
todo = []
for w in walls:
    dep = (w["at"] if side == "west" else 15 - w["at"] if side == "east" else w["at"] if side == "front" else D - w["at"])
    lo, hi = max(w["a"], 0.6), min(w["b"], length - 0.6)
    if hi - lo < 0.5 or dep > 9.5:
        continue
    todo.append((w, dep, np.linspace(lo + 0.25, hi - 0.25, int(os.environ.get("NP", "3")))))

res = {}
ref = []
for w, dep, xs in todo:
    cells = dict(level=(a + dep + dO, 0.0),
                 corner=(math.hypot(a + dep + dO, ceil_z - z0), math.degrees(math.atan2(ceil_z - z0, a + dep + dO))))
    acc = {(kind, cat): [] for kind in cells for cat in ("own", "out", "all")}
    for s in xs:
        if any(u0 - 0.1 <= s <= u1 + 0.1 for u0, u1 in w["doors"]):
            continue
        H = {c: np.zeros((NH, len(U.F)), complex) for c in ("own", "out", "all")}
        for i, z in enumerate(zs):
            t = house(s - 0.05, a, z); r = house(s + 0.05, a, z)
            _, got = U.echoes(t, r, side, S, seqs, pol, pitch=-up)
            for names, ln, h in got:
                H["all"][i] += h
                nin = [n for n in names if n in inner]
                if not nin:
                    H["out"][i] += h
                elif set(nin) == {w["name"]} and not (set(names) & behind):
                    H["own"][i] += h
        for kind, (r0, th0) in cells.items():
            rr = r0 + np.arange(-0.15, 0.151, 0.025); th = np.radians(th0 + np.arange(-2.0, 2.01, 1.0))
            for cat, Hc in H.items():
                prof = [np.fft.ifft(Hc[i] * U.WIN, n=U.NFFT) for i in range(NH)]
                B = np.zeros((len(th), len(rr)), complex)
                for i, z in enumerate(zs):
                    for j, t_ in enumerate(th):
                        L = 2 * (rr - (z - z0) * math.sin(t_))
                        q = L / U.DL; q0 = np.floor(q).astype(int); f = q - q0
                        B[j] += taper[i] * ((1 - f) * prof[i][q0] + f * prof[i][q0 + 1]) * np.exp(2j * np.pi * U.F[0] * L / U.C0)
                acc[kind, cat].append(np.abs(B).max() * (a + dep) / a)
        # reference: the outer wall, straight and level, same stack
        t = house(s - 0.05, a, z0); r = house(s + 0.05, a, z0)
        Ho, _ = U.echoes(t, r, side, [outer], [(outer,)], pol, pitch=-up)      # nothing in front of it, so that dB means the same everywhere
        if outer.material(s, z0) == "out":
            ref.append(abs(U.range_profile(Ho, np.array([2 * a]))[0]))
    res[w["name"]] = (dep, {kk: (np.median(v) if v else np.nan) for kk, v in acc.items()}, cells["corner"])
ref = float(np.median(ref)) if ref else 1.0
print(f"{side} floor {floor}, {a} m out, stack {zs[0]:.2f} to {zs[-1]:.2f} m, {pol}, tilted {up:.0f} deg up; outer wall {20 * math.log10(ref):.0f} dB")
for n, (dep, v, (rc, th)) in res.items():
    lv = lambda kk: 20 * math.log10(v[kk] / ref + 1e-12)
    print(f"  {n:12s} {dep:5.2f} m | level: own {lv(('level', 'own')):5.0f}, outside {lv(('level', 'out')):5.0f} -> {lv(('level', 'own')) - lv(('level', 'out')):+4.0f} | corner at {th:4.1f} deg, range {rc:5.2f}: own {lv(('corner', 'own')):5.0f}, outside {lv(('corner', 'out')):5.0f} -> {lv(('corner', 'own')) - lv(('corner', 'out')):+4.0f} dB")
print(f"  [{time.time() - T:.0f} s]")
