"""Mole: wall / doorway / can't tell for each 0.3 m of a found wall, from 20 m outside the garden wall. Simulated data. FROZEN before any far file was opened.
  mole_far.py run  <villa> <west|east>   finds up to 4 wall lines in the far20_pole file and calls every 0.3 m; uses far20_low too if it is there
  mole_far.py score <villa> <west|east>  the same calls against the truth (run is done first)
Two rules. R-low (needs far20_low): drop = how much the low rows (1.2, 1.5 m, through the garden wall) fall below the pole rows, against the 75th percentile
of that difference on the line. drop >= 6 dB doorway, < 4 wall, between can't tell. R-pole (pole file only): the same with 2.3 m as low and 2.8 m as high,
limits 3 and 1.5 dB (calculated: an open door is -4 dB at 2.3 m and 0 at 2.8 m). In both: high-row echo 10 dB under its own 75th percentile = can't tell."""
import sys, os, json, hashlib, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "sim"]
mode, villa, side = sys.argv[1:4]
C = 299792458.0; SCR = "/tmp/claude-1000/s/314614984985/scratchpad/molefar"; os.makedirs(SCR, exist_ok=True)
CELL = 0.3; DU = 0.075; HALF = 6.0; EXTRA = 0.13          # one-way extra path of the outer block, m
U = np.arange(DU / 2, 26, DU)


def rows(tag):
    """{antenna height: (|image| over (depth behind the house face, along))}"""
    p = f"results/neon/raw_hollow_{villa}_{side}_{tag}.npz"
    if not os.path.exists(p): return {}
    cache = f"{SCR}/{villa}_{side}_{tag}.npz"
    if os.path.exists(cache):
        z = np.load(cache); return {float(k): z[k] for k in z.files}
    import things_score as T
    S = T.load(p, 1); H, tx, rx, f = S["H"], S["tx"], S["rx"], S["f"]; dist = S["a"]
    u = U[U < tx[:, 0].max() + 1.0]; d = DEPTH
    N = 8192; df = f[1] - f[0]; prof = np.fft.ifft(H, N, axis=1) * N; step = C / (df * N)          # path length per bin; phase referred to f[0]
    out = {}
    for h in np.unique(np.round(tx[:, 2], 2)):
        img = np.zeros((len(d), len(u)), np.complex64); wsum = np.zeros(len(u))
        for i in np.flatnonzero(np.abs(tx[:, 2] - h) < 0.01):
            mid = (tx[i, 0] + rx[i, 0]) / 2; near = np.flatnonzero(np.abs(u - mid) < HALF)
            if not len(near): continue
            w = np.cos(np.pi / 2 * np.abs(u[near] - mid) / HALF) ** 2
            y = (dist + d)[:, None]
            L = np.sqrt((u[near][None] - tx[i, 0]) ** 2 + y ** 2) + np.sqrt((u[near][None] - rx[i, 0]) ** 2 + y ** 2)
            L = L + 2 * EXTRA * (1 + (h < 2.0)) * L / (2 * y)                                      # under 2 m the garden wall is crossed too
            q = L / step; k = q.astype(int); a = q - k
            v = prof[i][k % N] * (1 - a) + prof[i][(k + 1) % N] * a
            img[:, near] += (w * v * np.exp(2j * np.pi * f[0] * L / C)).astype(np.complex64); wsum[near] += w
        out[float(h)] = np.abs(img) / np.maximum(wsum, 1e-9)
    np.savez_compressed(cache, **{str(k): v.astype(np.float32) for k, v in out.items()})
    return out


DEPTH = np.arange(0.8, 14.0, 0.025)
pole = rows("far20_pole"); low = rows("far20_low")
assert pole, "no pole file"
hp = sorted(pole)
E = np.maximum(pole[hp[0]], pole[hp[-1]])
n_u = E.shape[1]; u = U[:n_u]
score = np.percentile(E, 70, axis=1); floor = np.median(score)
lines = []
for i in np.argsort(score)[::-1]:
    if score[i] < 1.3 * floor or len(lines) == 4: break
    if all(abs(DEPTH[i] - DEPTH[j]) >= 1.0 for j in lines): lines.append(int(i))
print(f"{villa} {side}: rows pole {hp}, low {sorted(low)}; wall lines found at {[round(float(DEPTH[i]), 2) for i in lines]} m behind the house face")

calls = []
for i in sorted(lines):
    def cells(img):                       # best of the depths within 0.1 m, mean power per 0.3 m cell
        p = (img[max(i - 4, 0):i + 5] ** 2).max(0); n = int(u[-1] // CELL)
        return np.array([10 * np.log10(p[(u >= k * CELL) & (u < (k + 1) * CELL)].mean() + 1e-30) for k in range(n)])
    if low:
        hi = np.max([cells(pole[h]) for h in hp], axis=0); lo = np.mean([cells(low[h]) for h in low], axis=0); T1, T2, rule = 6, 4, "R-low"
    else:
        hi = cells(pole[hp[-1]]); lo = cells(pole[hp[0]]); T1, T2, rule = 3, 1.5, "R-pole"
    r = lo - hi; r = np.array([np.median(r[max(k - 1, 0):k + 2]) for k in range(len(r))])
    weak = hi < np.percentile(hi, 75) - 10
    drop = np.percentile(r[~weak], 75) - r
    for k in range(len(r)):
        calls.append((float(DEPTH[i]), float((k + 0.5) * CELL), "?" if weak[k] else "door" if drop[k] >= T1 else "wall" if drop[k] < T2 else "?"))
    print(f"  line {DEPTH[i]:5.2f} m ({rule}):", "".join(dict(door="D", wall="#")[c] if c != "?" else "." for _, _, c in calls[-len(r):]))
json.dump(calls, open(f"{SCR}/{villa}_{side}_calls.json", "w"))

if mode == "score":
    os.environ.update(VILLA=villa, HARD="1")
    import doors5_vol as T5
    t = T5.truth(); n = {(a, b): 0 for a in ("door", "wall", "none") for b in ("door", "wall", "?")}
    walls = [(w["at"] if side == "west" else 15.0 - w["at"], w) for w in t["walls"] if w["axis"] == "y"]
    for d, x, c in calls:
        near = [(dd, w) for dd, w in walls if abs(dd - d) < 0.3 and w["a"] <= x <= w["b"]]
        if not near: n["none", c] += 1; continue
        is_door = any(q["axis"] == "y" and abs(q["at"] - w["at"]) < 0.1 and q["a"] <= x <= q["b"] for _, w in near for q in t["doors"])
        n["door" if is_door else "wall", c] += 1
    for a in ("door", "wall", "none"):
        tot = sum(n[a, b] for b in ("door", "wall", "?"))
        print(f"truth {a:5s}: {tot:3d} cells of 0.3 m | called doorway {n[a,'door']}, wall {n[a,'wall']}, can't tell {n[a,'?']}")
    print("true wall depths from this side:", sorted({round(d, 2) for d, _ in walls}))
    D = sum(n["door", b] for b in ("door", "wall", "?")); W = sum(n["wall", b] for b in ("door", "wall", "?"))
    sd = n["door", "door"] / max(D, 1); sw = n["wall", "door"] / max(W, 1)
    print(f"doorway cells found {sd:.2f}, solid wall called doorway {sw:.2f}; kill line (found < 0.30 or solid > 0.20 or found < 2 x solid): {'DEAD' if sd < .3 or sw > .2 or sd < 2 * sw else 'holds'}")
print("sha256 of this script", hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16])
