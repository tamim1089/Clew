"""Does the frequency shape test survive real walls? Simulated echoes (small copies of G501), with ripple, antenna errors, noise and damp put on afterwards. Low antenna rows.
Per place: the four band levels of a real wall or of a loud copy, dB, and the outer wall's own level there. Put on per house (same for all places of a house):
 ro, rg, ri = reflection of outer, garden or neighbour, and inner wall; to = once through the outer wall; e = antenna error (in every echo, the outer wall's too); ex = the same but different at each place.
 copy by way of the garden wall or neighbour: outer x other x outer, so +2 ro + rg; copy that never touches the outer wall (sent or heard through the back): only +rn;   wall: +2 to + ri;   outer wall: + ro
Yardstick flat: echo minus outer. Yardstick squared: echo minus 2 x outer (the simulator's own mean shape of the outer echo, which is the antenna, is known and taken out).
Score: chance that a wall has the higher tilt than a copy, per place; ONE threshold for all houses (walls and copies of 300 made-up houses in one pot). Second score 'shape': distance of the four levels from the yardstick."""
import os, sys, io, contextlib; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, block_shape as B
s = open("sim/lab/colour2.py").read(); a = "lv[ix,j]>=max(lv[ix,j-1],lv[ix,j+1])))"; assert s.count(a) == 1; s = s.replace(a, "lv[ix,j]>=max(lv[ix,j-1],lv[ix,j+1]), db[ix,j], TOP[ix]))"); a = "A=A/np.maximum("; assert s.count(a) == 1; s = s.replace(a, "TOP=20*np.log10(A[:,np.abs(d)<.2].max(1)+1e-15); A=A/np.maximum(")
buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(s)
print("\n".join(l for l in buf.getvalue().split("\n") if "told apart" in l)[:420]); U = np.array([1.5, .5, -.5, -1.5]) / 2.5; rng = np.random.default_rng(1)
low = [r for r in R if r[1] == "low"]; WMIN = float(os.environ.get("WMIN", -90)); KIND = os.environ.get("KIND", "wall"); W = [r for r in low if r[2].startswith(KIND) and r[6] > WMIN]; K = [r for r in low if r[2].startswith("copy") and r[6] > -65]
side = {n: {q[0]: 0 for q in low} for n in "a"}["a"]; REF = {q: np.median([r[9] for r in low if r[0] == q], 0) for q in side}                       # known shape of antenna and distance
import villa as V
def direct(r): g = V.GAPS[r[0]]; a_ = V.DISTS[r[0]]; n = V.OUT["neighbours"].get(r[0], {}).get("d", 1e9); return min(abs(r[4] - (n - a_ - .17)), 9) < .02      # neighbour heard through the back only
w, k = np.array([r[8] for r in W]), np.array([r[8] for r in K]); wo, ko = (np.array([r[9] - REF[r[0]] for r in Q]) for Q in (W, K)); dr = np.array([direct(r) for r in K]); nb = np.array(["neighbour" in r[2] for r in K])
cen = lambda v: v - v.mean(-1, keepdims=True)
def auc2(a, b): b = np.sort(b); return float((np.searchsorted(b, a, "left") + np.searchsorted(b, a, "right")).mean() / 2 / len(b))
def trial(draw, houses=300, ex=0., noise=None, e=0., known=False):
    """draw() -> ro, rg, rn, ri, to (four values each, dB)"""
    T = {q: ([], []) for q in ("flat", "squared", "flat, shape", "squared, shape")}; own = {q: [] for q in ("flat", "squared")}
    for _ in range(houses):
        ro, rg, rn, ri, to = draw(); er = rng.normal(0, e, 4); wx, kx = rng.normal(0, ex, w.shape), rng.normal(0, ex, k.shape); oth = np.where(nb[:, None], rn, rg); wl, cl = w + 2 * to + ri - ro, k + np.where(dr[:, None], oth - ro, ro + oth)      # relative to the outer wall; the antenna error falls out
        if noise is not None: z = lambda v: 20 * np.log10(abs(10 ** (v / 20) + 10 ** (noise / 20) * (rng.normal(size=v.shape) + 1j * rng.normal(size=v.shape)) / 2 ** .5)); wl, cl = z(wl), z(cl)
        wl, cl = wl + wx, cl + kx; sw, sc = wl - (wo + ro + er), cl - (ko + ro + er)
        if known: sc = sc - oth; sw = sw - rg
        for n, p, q in (("flat", wl, cl), ("squared", sw, sc)):
            T[n][0].append(p @ U); T[n][1].append(q @ U); own[n].append(auc2(p @ U, q @ U)); T[n + ", shape"][0].append(cen(p).std(-1)); T[n + ", shape"][1].append(cen(q).std(-1))
    return {n: auc2(np.concatenate(a), np.concatenate(b)) for n, (a, b) in T.items()}, {n: np.mean(np.array(v) < .75) for n, v in own.items()}
def show(name, *a, **o): A, w_ = trial(*a, **o); print(f"{name:62s} " + "  ".join(f"{A[n]:.2f}" for n in A) + f"   | houses under 0.75 with a threshold of their own: {100 * w_['flat']:3.0f} %, {100 * w_['squared']:3.0f} %", flush=True)
Z = np.zeros(4); rip = lambda x: rng.normal(0, x, 4)
def ripple(o, g, i=0., thr=.5): return lambda: ((ro := rip(o)), rip(g), rip(g), rip(i), -thr * ro)
if __name__ == "__main__":
    SHORT = os.environ.get("SHORT")
    if SHORT:
        _s = show
        def show(n, *a, **o):
            if any(q in n for q in ("nothing", "2 dB on all walls", "5 dB on all walls", "2 dB on garden", "1 dB on garden", "3 dB on garden", "0.5 dB per part, different", "1 dB per part, the", "noise at -70", "calculated", "each its own", "that, with")): _s(n, *a, **o)
    print(len(W), "wall places,", len(K), "loud copy places,", int(dr.sum()), "of them by the neighbour without the outer wall\n" + " " * 58 + "tilt: flat, squared; shape: flat, squared")
    lw, lk = np.array([r[6] for r in W]), np.array([r[6] for r in K]); print("levels, middle: walls", round(float(np.median(lw)), 1), "copies", round(float(np.median(lk)), 1), "dB; told apart by loudness alone:", round(auc2(-lw, -lk), 2))
    show("nothing added", lambda: (Z,) * 5)
    for x in (1, 2, 3, 5): show(f"ripple {x} dB on all walls", ripple(x, x, x))
    for x in (1, 2, 3, 5): show(f"ripple {x} dB on the outer wall only", ripple(x, 0))
    for x in (1, 2, 3, 5): show(f"ripple {x} dB on garden wall and neighbour only", ripple(0, x))
    for x in (.5, 1): show(f"antenna error {x} dB per part, the same at all places", lambda: (Z,) * 5, e=x)
    for x in (.5, 1): show(f"antenna error {x} dB per part, different at each place", lambda: (Z,) * 5, ex=x)
    for x in (-70, -60, -55): show(f"noise at {x} dB under the outer wall", lambda: (Z,) * 5, noise=x)
    sl = lambda s: B.curve([(.2, [(1., lambda f: 3.5 * .91 + 1j * s * (f / 3.2e9) ** .268 / (2 * np.pi * f * B.E0))])]); t0, t1 = B.parts(sl(.117)[1]), B.parts(sl(.175)[1]); td = t1 - t0; print("damp: once through changes by", np.round(td, 1), "dB")
    show("outer wall 1.5 times as damp", lambda: (Z, Z, Z, Z, td)); show("the same, noise at -70 dB", lambda: (Z, Z, Z, Z, td), noise=-70)
    for x in (1, 2, 3): show(f"ripple {x} dB on all, error 0.5 same + 0.5 by place, noise -70", ripple(x, x, x), e=.5, ex=.5, noise=-70); show(f"   and garden wall and neighbour measured on site", ripple(x, x, x), e=.5, ex=.5, noise=-70, known=True)
    P = []                                                            # calculated hollow blocks
    for _ in range(60):
        c = B.eps(rng.uniform(4.5, 7), rng.uniform(.03, .1)); per = rng.choice([.133, .2]); L = B.hollow(shell=rng.uniform(.028, .045), web=rng.uniform(.028, .045), period=per, plaster=rng.uniform(.01, .025), c=c, p=B.eps(rng.uniform(3.5, 5), .04)); F0 = B.F; B.F = F0[::8]
        r, t = (np.interp(F0, B.F, v.real) + 1j * np.interp(F0, B.F, v.imag) for v in B.curve(L, per)); B.F = F0; P.append((B.peaks(r), B.peaks(t)))
    r0, g0 = B.peaks(sl(.117)[0]), 0; t0 = B.peaks(sl(.117)[1]); P = np.array(P); c_ = lambda v: v - v.mean(); sd = lambda v: np.std(v - v.mean(-1, keepdims=True)); print("60 calculated hollow blocks: ripple (standard deviation of a band part) reflection", round(float(sd(P[:, 0])), 1), "dB, once through", round(float(sd(P[:, 1])), 1), "dB, largest minus smallest part, middle", round(float(np.median(np.ptp(P[:, 0], axis=1))), 1))
    pick = lambda: P[rng.integers(len(P))]
    def real(same=False):
        def f(): o, g, n = pick(), pick(), pick(); g = o if same else g; return c_(o[0] - r0), c_(g[0]), c_(n[0]), 0 * Z, c_(o[1] - t0)
        return f
    show("calculated hollow blocks, each wall its own", real()); show("   garden wall the same block as the outer wall", real(True)); show("   each its own, garden wall and neighbour measured on site", real(), known=True); show("   that, with error 0.5 + 0.5 dB and noise at -70 dB", real(), known=True, e=.5, ex=.5, noise=-70)
