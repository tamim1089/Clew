"""Lynx: rule C frozen on a band with holes (UAE National Frequency Plan 2024: UAE 15 mobile, 2700-2900 radar, 4200-4400 altimeter, 2690-2700 no transmitting), with fewer tones, and in two pieces. Simulated.
Missing tones are zero on the 401 grid ("empty"), or filled: "sparse" = few echoes fitted to the kept tones (FISTA, l1), "gate" = Gerchberg-Papoulis, echoes kept only at path lengths 40 to 70 m.
  python sim/lab/lynx_holes.py <case> <villa> <side>     one line, appended to docs/debate/agents/lynx/holes_runs.txt; the cut copy is deleted after scoring"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C; warnings.filterwarnings("ignore")
case, villa, side = sys.argv[1], sys.argv[2], sys.argv[3]; low = case.endswith("_s50"); S_ = "/tmp/claude-1000/s/314614984985/scratchpad"
z = dict(np.load(f"results/neon/raw_hollow_{villa}_{side}_far20_pole.npz")); H, f = z["H_hollow"], z["freqs"]; F = f / 1e6
HOLES = ((1710, 1785), (1805, 1880), (1920, 2200), (2300, 2400), (2496, 2690), (2690, 2700), (2700, 2900), (3300, 3800), (4200, 4400))
legal = ~np.any([(F > a - 1) & (F < b + 1) for a, b in HOLES], 0)
two = ((F <= 2400) | ((F >= 3400) & (F <= 4200)))
rng = lambda s: np.isin(np.arange(401), np.random.default_rng(s).choice(401, 134, replace=False))
keep, fill = {"full": (np.ones(401, bool), None), "cut_empty": (legal, None), "cut_sparse": (legal, "sparse"), "cut_gate": (legal, "gate"),
              "step16": (np.arange(401) % 2 == 0, None), "step32": (np.arange(401) % 4 == 0, None), "third1": (rng(1), None), "third2": (rng(2), None), "third1_sparse": (rng(1), "sparse"), "third2_sparse": (rng(2), "sparse"),
              "two_empty": (two, None), "two_sparse": (two, "sparse"), "ends_empty": ((F <= 2400) | (F >= 4000), None)}[case.removesuffix("_s50")]
X = np.where(keep[None, :], H, 0).astype(np.complex64)
if fill:
    N = 2048; L = np.arange(N) / (N * (f[1] - f[0])) * 299792458.0          # path length of each delay bin; repeats every 37.5 m
    gate = (((L - 40) % 37.4741) <= 30) if fill == "gate" else None
    fwd = lambda x: np.fft.fft(x, axis=1)[:, :401]; back = lambda y: np.fft.ifft(y, n=N, axis=1) * N
    for a in range(0, len(X), 300):
        y = X[a:a + 300].astype(complex)
        if fill == "sparse":
            x = np.zeros((len(y), N), complex); v = x.copy(); t = 1.0; lam = (.003 if low else .02) * np.abs(back(y)).max(1, keepdims=True)
            for it in range(400 if low else 150):
                g = v + back(np.where(keep, y - fwd(v), 0)) / N; m = np.abs(g); xn = g * np.maximum(1 - lam / N / np.maximum(m, 1e-30), 0); tn = (1 + np.sqrt(1 + 4 * t * t)) / 2; v = xn + (t - 1) / tn * (xn - x); x, t = xn, tn
            model = fwd(x)
        else:
            model = y.copy()
            for it in range(100): model = fwd(np.where(gate, np.fft.ifft(np.where(keep, y, model), n=N, axis=1), 0))
        X[a:a + 300] = np.where(keep, y, model).astype(np.complex64)
z["H_hollow"] = X; d = f"{S_}/holes_{case}_{villa}_{side}"; os.makedirs(d, exist_ok=True); name = f"raw_hollow_{villa}_{side}_far20_polelynx.npz"; np.savez(f"{d}/{name}", **z)
try: q = C.load(f"{d}/{name}")
finally:
    os.remove(f"{d}/{name}"); os.rmdir(d); os.path.exists(f"{S_}/late_{name}") and os.remove(f"{S_}/late_{name}")
def one(DEEP):
    pl = lambda s=0.: [[x for x in m if x - s < DEEP] for m in C.places(q, s)]
    def score(M, s=0.):
        P = pl(s); got = {}
        for k, p in M: got.setdefault(k, []).append(p)
        n = sum(map(len, P)); hit = sum(any(abs(a - p) <= .2 for p in got.get(k, [])) for k, m in enumerate(P) for a in m)
        return hit / max(n, 1), float(np.mean([not any(abs(a - p) <= .3 for a in P[k]) for k, p in M])) if M else 0.
    M = [(k, p) for k, p in C.lines(q, "C") if p < DEEP]; s, w = score(M)
    return f"shown {s:.2f} wrong {w:.2f} drawn {len(M)*.1:4.1f} m, walls moved {score(M, 1.)[0]:.2f}"
line = f"{case:14s} {villa} {side:5s} tones {keep.sum():3d} | {one(99.)} | under 6 m: {one(6.)}"
print(line); open("docs/debate/agents/lynx/holes_runs.txt", "a").write(line + "\n")
