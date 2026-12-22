"""Solver strength of a free sheet end (edge_table.py) against the tracer's edge formula, tone by tone, and the table test at the check angles. Simulated.
The grid is a little slower than free space, by direction: taken out with the wave number of the grid (at 4.8 GHz and 3 m about 24 degrees along an axis)."""
import sys, os, glob, numpy as np; sys.path[:0] = ["sim", "sim/lab"]; os.environ.setdefault("VILLA", "G501"); os.environ.setdefault("HARD", "1")
import hollow_rims as X, edge_table as E
C, F, h = E.C, E.F, .0025; dt = .95 * h / C / 2 ** .5; K0 = 2 * np.pi * F / C; DIR = E.OUT; w = np.hanning(len(F)); I0 = int(abs(F - 3.2e9).argmin())


SECOND = os.environ.get("SECOND") == "1"; DIR2 = DIR.replace("edge_table", "edge_second"); MORE, CHECK2 = (-12, -8, -4, 4, 7), (-10, -6, 6, 9)      # second test of the 10 cm wall, 2026-12-22 13:38
angles = lambda n: sorted(set(E.TABLE) - {0} | set(MORE)) if SECOND and n == "in10" else sorted(E.TABLE)
def path(n, m, a): p = f"{DIR}/ft_{n}_{m}_{a}.npz"; return p if os.path.exists(p) or not SECOND else f"{DIR2}/ft_{n}_{m}_{a}.npz"


def kgrid(th):
    """wave number of the solver's grid in direction th from the y axis"""
    want = (np.sin(np.pi * F * dt) / (C * dt)) ** 2; k = K0.copy()
    for _ in range(6): f = lambda q: (np.sin(q * np.sin(th) * h / 2) ** 2 + np.sin(q * np.cos(th) * h / 2) ** 2) / h ** 2; k = k - (f(k) - want) / ((f(k * 1.0001) - f(k)) / (k * .0001))
    return k


def full(n, m, a):
    """solver strength straight back: mean of the receivers 3 degrees to both sides; also all four receivers"""
    q = np.load(path(n, m, a)); r, th = np.hypot(q["a"], q["y"]), np.arctan2(q["a"], -q["y"]); D = q["D"] * np.exp(1j * ((kgrid(th[0]) - K0) * r[0] + np.array([(kgrid(t) - K0) * s for t, s in zip(th[1:], r[1:])]))); return D[1:3].mean(0), D, th, r


def tracer(n, m, a, r0=1.5, r=1.5, da=0., only32=True):
    """the tracer's formula: R of 3.2 GHz, T of every tone"""
    e, s, t = E.sheet(n); al, be = np.radians(a), np.radians(a + da); fi, fo = np.pi / 2 + al, np.pi / 2 + be; S, M = X.SM(np.full(len(F), fo), np.full(len(F), fi), K0 * r0 * r / (r0 + r)); q = X.slab(e, s / (2 * np.pi * F * 8.8541878128e-12), t, abs(np.cos(al)), K0); R, T = (q[0], q[2]) if m == 0 else (q[1], q[3])
    if only32: R = R[I0]
    return S * (1 - T), M * R, np.exp(-1j * np.pi / 4) / (4 * np.sqrt(2 * np.pi * K0))


def delta(n, m, a, tone=True):
    """solver minus formula. At 0 degrees the solver has the mirror taken off, so only the receivers in front of the sheet count (-8 and -3 degrees), each against the formula for its own place"""
    f = lambda x, da: (lambda q: -(q[0] + q[1]) * q[2])(tracer(n, m, x, da=da)); D = full(n, m, a)
    return D[0] - f(a, 0.) if a else np.mean([D[1][i] - f(-.001, E.OFF[i]) for i in (0, 1)], 0)


def pack(out):
    """table for sim/edge_tab.py: solver minus formula as the tone loop uses it (S, M, R and the common factor of 3.2 GHz, T of every tone), divided by the common factor. The tone loop has no factor 1/f for any path (plain wall checked 13:00), so none here"""
    o = dict(angles=np.array(sorted(E.TABLE), float), F=F)
    for n in E.SHEETS:
        for m in (0, 1):
            if all(os.path.exists(path(n, m, a)) for a in angles(n)):
                L = []; A = []
                for a in angles(n):
                    b = a if a else -.001; q = tracer(n, m, b); e, s, t = E.sheet(n); T = X.slab(e, s / (2 * np.pi * F * 8.8541878128e-12), t, abs(np.cos(np.radians(b))), K0)[2 + m]; S0, M0 = (x[I0] for x in X.SM(np.full(len(F), np.pi / 2 + np.radians(b)), np.full(len(F), np.pi / 2 + np.radians(b)), K0 * .75)); R = q[1][I0] / M0; tone = S0 * (1 - T) + M0 * R      # what the tone loop has; q[0] + q[1] is the same with S and M of every tone
                    L.append((delta(n, m, a) - (q[0] + q[1]) * q[2]) / -q[2][I0] - tone); A.append(L[-1] + S0 * (1 - T))
                o[f"{n}_angles"] = np.array(angles(n), float); o[f"{n}_{m}"] = np.array(L).astype(np.complex64); o[f"{n}_{m}_plus"] = np.array(A).astype(np.complex64)
    np.savez(out, **o); print("packed", [k for k in o if "_" in k])


if __name__ == "__main__":
    if sys.argv[1:2] == ["pack"]: pack(sys.argv[2]); sys.exit()
    db = lambda x: 10 * np.log10((abs(x * w) ** 2).sum() / (w ** 2).sum() + 1e-30)
    for n in E.SHEETS:
        for m in (0, 1):
            for a in sorted(E.TABLE + E.CHECK):
                if not os.path.exists(path(n, m, a)): continue
                D = full(n, m, a)[0]; s, M, c = tracer(n, m, a); o = f"{n} {m} {a:4d}  full {db(D):6.1f} dB"
                for nm, t in (("-S-M", -(s + M)), ("-S+M", -s + M)): t = t * c; g = (w * w * t.conj() * D).sum() / (w * w * abs(t) ** 2).sum(); o += f" | {nm} {db(t):6.1f} fit {abs(g):.2f} at {np.degrees(np.angle(g)):4.0f} rest {db(D - g * t):6.1f}"
                print(o)
    from scipy.interpolate import CubicSpline, PchipInterpolator
    old = lambda n, m, a: (lambda q: -(q[0] + q[1]) * q[2])(tracer(n, m, a if a else -.01)); print("\ncheck angles, not in the table: dB against the full field, limit 3 along, 5 across, 10 cm wall 3; nothing more than 2 dB worse than now")
    for n in E.SHEETS:
        for m in (0, 1):
            T = [a for a in angles(n) if os.path.exists(path(n, m, a))]
            if len(T) < len(angles(n)): continue
            dl = np.array([delta(n, m, a) for a in T])
            for a in E.CHECK + ((-8, 5) if not (SECOND and n == "in10") else CHECK2):
                if not os.path.exists(path(n, m, a)): continue
                D = full(n, m, a)[0]; now = db(old(n, m, a)) - db(D); o = f"{n} mode {m} angle {a:4d}: full {db(D):6.1f}  now {now:+5.1f}"
                for nm, ip in (("cubic", CubicSpline), ("straight", None)): x = np.array([np.interp(a, T, dl[:, i].real) + 1j * np.interp(a, T, dl[:, i].imag) for i in range(len(F))]) if ip is None else ip(np.array(T, float), dl)(a); N = old(n, m, a) + x; er = db(N) - db(D); lim = 3 if m == 0 or n == "in10" else 5; o += f" | {nm} {er:+5.2f} rest {db(N - D) - db(D):6.1f} {'pass' if abs(er) <= lim and abs(er) <= abs(now) + 2 else 'FAIL'}"
                print(o)
