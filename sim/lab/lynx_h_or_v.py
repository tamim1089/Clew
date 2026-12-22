"""Lynx: H against V from 22.5 m. CALCULATED, 2.44 and 3.2 GHz, nothing traced. V = field upright (along the block's vertical holes), H = field lying (across them).
Floor and ground: flat half space (tile 5.5, concrete 5.24, garden soil 3.5, loss 0.3). Block wall: block_shape's hollow block; the H case is a new TM solve (inverse rule), straight on; climbing angle taken from an even slab."""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); import block_shape as B
F = (2.4e9, 2.44e9, 2.48e9, 3.15e9, 3.2e9, 3.25e9); E0 = B.E0; db = lambda x: 20 * np.log10(np.abs(x) + 1e-9)
def tm(L, f, period=.2, N=12):
    """as block_shape.layers, field across the webs"""
    k0 = 2 * np.pi * f / B.C0; m = np.arange(-N, N + 1); K = 2 * np.pi * m / period / k0; I = np.eye(len(m)); kz = np.sqrt(1 - K ** 2 + 0j); kz = np.where(kz.imag < 0, -kz, kz); V0 = np.diag(kz); S = [0 * I, I + 0j, I + 0j, 0 * I]
    def star(A, Bm): X = np.linalg.solve(I - A[3] @ Bm[0], np.c_[A[2], A[3] @ Bm[1]]); n = len(I); Y = Bm[0] @ X[:, :n]; return [A[0] + A[1] @ Y, A[1] @ (Bm[1] + Bm[0] @ X[:, n:]), Bm[2] @ X[:, :n], Bm[3] + Bm[2] @ X[:, n:]]
    for t, cells in L:
        d = np.arange(-2 * N, 2 * N + 1); c = np.zeros(len(d), complex); ci = c.copy(); a = 0.
        for w, e in cells: s = w * np.sinc(d * w) * np.exp(-2j * np.pi * d * (a + w / 2)); c += e(f) * s; ci += s / e(f); a += w
        T = (m[:, None] - m[None]) + 2 * N; E, Ei = c[T], ci[T]
        q2, W = np.linalg.eig(np.linalg.solve(Ei, I - np.diag(K) @ np.linalg.solve(E, np.diag(K)))); q = np.sqrt(q2 + 0j); q = np.where(q.imag < 0, -q, q); V = Ei @ W * q; X = np.diag(np.exp(1j * k0 * q * t))
        A = np.linalg.solve(W, I) + np.linalg.solve(V, V0); Bq = np.linalg.solve(W, I) - np.linalg.solve(V, V0); Ai = np.linalg.inv(A); M = X @ Bq @ Ai @ X @ Bq; D = np.linalg.inv(A - M); r = D @ (X @ Bq @ Ai @ X @ A - Bq); tr = D @ X @ (A - Bq @ Ai @ Bq); S = star(S, [r, tr, tr, r])
    return S[0][N, N], S[2][N, N]
def te(L, f): return B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f)
chk = [(.2, [(1., B.eps(5., .03))])]; assert abs(abs(tm(chk, 2.4e9)[1]) - abs(te(chk, 2.4e9)[1])) < 1e-6, "TM and TE must agree for an even slab straight on"
def block(pol, **k):
    L = B.hollow(**k); r, t = zip(*[(tm if pol == "H" else te)(L, f) for f in F]); r, t = np.abs(r), np.abs(t)
    return [10 * np.log10((x[s] ** 2).mean()) for x in (t, r) for s in (slice(0, 3), slice(3, 6))]          # passage 2.4, 3.2; echo 2.4, 3.2
def fres(eps, graze, pol):
    s, c = np.sin(graze), np.cos(graze); q = np.sqrt(eps - c * c); return (s - q) / (s + q) if pol == "H" else (eps * s - q) / (eps * s + q)
def slabT(ang, pol, e=5.2 + .25j, t=.2, f=2.44e9):          # climbing ray through an upright wall: V lies in the plane of incidence (TM), H across it (TE)
    s, c = np.sin(ang), np.cos(ang); n = np.sqrt(e - s * s); r = (e * c - n) / (e * c + n) if pol == "V" else (c - n) / (c + n); q = np.exp(2j * np.pi * f / B.C0 * n * t); return (1 - r * r) * q / (1 - r * r * q * q)
print("hollow block, dB (straight on): passage 2.4 | 3.2 | echo 2.4 | 3.2")
d = []
for name, k in (("plaster both sides", {}), ("bare", dict(plaster=0)), ("thin webs", dict(web=.025)), ("damp, eps 6.5", dict(c=B.eps(6.5, .1), p=B.eps(6., .1)))):
    v, h = block("V", **k), block("H", **k); d.append([h[0] - v[0], h[1] - v[1]]); print(f"  {name:20s} V {np.round(v, 1)}  H {np.round(h, 1)}")
d = np.array(d); print("  passage H minus V, one way: 2.4 GHz", np.round(d[:, 0], 1), "| 3.2 GHz", np.round(d[:, 1], 1))
print("climbing angle, even slab, H minus V one way, dB:", {a: round(float(db(slabT(np.radians(a), 'H')) - db(slabT(np.radians(a), 'V'))), 1) for a in (5, 10, 16)})
print("\nfloor corner (one floor and one face touch), H minus V, two-way echo, dB; inside floor tile | concrete, outside ground (facade corner) soil")
for h in (2.3, 2.8, 4.5, 6., 8.):
    row = []
    for dep in (3, 6, 10):
        R = 22.5 + dep; g = np.arctan(h / R); face = lambda p: db(fres(5.2 + .25j, np.pi / 2 - g, p))
        t = db(fres(5.5 + .3j, g, "H")) - db(fres(5.5 + .3j, g, "V")) + face("H") - face("V"); c = db(fres(5.24 + .4j, g, "H")) - db(fres(5.24 + .4j, g, "V")) + face("H") - face("V")
        go = np.arctan(h / 22.5); out = db(fres(3.5 + .3j, go, "H")) - db(fres(3.5 + .3j, go, "V"))
        row.append(f"{dep:2d} m in ({np.degrees(g):4.1f} deg): {t:+5.1f} | {c:+5.1f} | soil {out:+5.1f} | against facade {t - out:+5.1f}")
    print(f"  {h} m: " + " ;; ".join(row))
print("\nperson: mean two-way gain from the floor bounce (direct + one floor touch each way, phases averaged), H minus V, dB; chest 1.0 (sitting) / 1.3 (standing)")
for h in (2.3, 2.8, 4.5, 6., 8.):
    out = []
    for dep in (3, 6, 10):
        for z in (1.0, 1.3):
            g = np.arctan((h + z) / (22.5 + dep)); f = lambda p: 10 * np.log10(1 + abs(fres(5.5 + .3j, g, p)) ** 2) * 2
            out.append(f"{dep} m {f('H') - f('V'):+.1f}")
    print(f"  {h} m:", " | ".join(out[::2]))
print("\nray height at the garden wall (20 m), straight to a 1 m target 3/6/10 m in:", {h: [round(h - (h - 1) * 20 / (22.5 + d), 2) for d in (3, 6, 10)] for h in (2.3, 2.8, 4.5, 6., 8.)})
