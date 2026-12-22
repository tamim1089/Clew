"""Score people_v4_sum.py: limit on the total evidence from the empty houses only (highest of all empty floors + 0.5), then the same limit on the occupied floors. Simulated. A mark within 1.0 m of a person, paired one to one, counts as found; a mark within 1.0 m of the cat is the cat; the rest is false.
Usage: python people_v4_sumscore.py <T> <places> [folder]"""
import sys, json, glob, numpy as np, people_v3_decide as DE
T, n = sys.argv[1], sys.argv[2]; R = sys.argv[3] if len(sys.argv) > 3 else "results/oneside/around/people/v4/s3/sum"; read = lambda c: [json.loads(l) for g in (f"{c}_p{n}_{T}_*", f"{c}_{T}_*" if n == "32" else "-") for f in sorted(glob.glob(f"{R}/{g}.jsonl")) for l in open(f)]
def ci(k, m):
    """95 % range of a share (Wilson)"""
    if not m: return (0, 1)
    p, z = k / m, 1.96; c = (p + z * z / 2 / m) / (1 + z * z / m); h = z * np.sqrt(p * (1 - p) / m + z * z / 4 / m / m) / (1 + z * z / m); return round(float(max(c - h, 0)), 2), round(float(min(c + h, 1)), 2)
E = np.sort([r["top"] for r in read("empty")])
if not len(E): sys.exit("no empty houses for this case yet")
b = np.std(E) * np.sqrt(6) / np.pi; a = E.mean() - .5772 * b; tail = lambda q: a - b * np.log(-np.log(1 - q)); lim = max(E[-1] + .5, 6.)          # marks under 6.0 were not stored by people_v4_sum.py (LOW)
print(f"{T} s x {n} places: {len(E)} empty floors = {len(E) / 2:.0f} houses, total evidence 50 / 99 / 100 %: {np.quantile(E, .5):.1f} / {np.quantile(E, .99):.1f} / {E[-1]:.1f}; limit used {lim:.1f} (no empty house over it: at most {300 / (len(E) / 2):.1f} in 100, 95 % sure); fitted tail for 1 in 100 houses {tail(.005):.1f}, 1 in 1000 {tail(.0005):.1f}")
PO = ('standing', 'sitting', 'lying')
def score(r, lim, kind):
    M = [(f[0], f[1]) for f, i in zip(r["found"], r["info"]) if f[2] + r["low"] > lim and (not kind or DE.W[0] + float(np.dot(DE.W[1:], DE.feat(f, i, r["villa"])[1])) >= DE.KCUT)]; P = r["people"]; d = sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(P) for y, m in enumerate(M)); u, w = set(), set()
    for q, x, y in d:
        if q <= 1 and x not in u and y not in w: u.add(x); w.add(y)
    rest = [m for y, m in enumerate(M) if y not in w]; cat = [m for m in rest if np.hypot(m[0] - r["cat"][0], m[1] - r["cat"][1]) <= 1]; far = [m for m in rest if m not in cat]; near = sum(bool(P) and min(np.hypot(p[0] - m[0], p[1] - m[1]) for p in P) <= 2 for m in far); po = r.get('post') or [''] * len(P); return (len(u), len(P), len(far), near, int(bool(cat)), int(bool(far))) + tuple(v for q in PO for v in (sum(po[x] == q for x in u), po.count(q)))
for c in ("people-11", "people-8", "people", "cat"):
    Q = read(c)
    if not Q: continue
    print('  movement:', {r.get('move', 'old') for r in Q}, 'bodies dBsm:', {r.get('body', -8) for r in Q})
    for kind in (True, False):
        for l in (lim, 25., 60., 150.):
            s = np.array([score(r, l, kind) for r in Q]); k = s.sum(0); m = len(Q); print(f"  {c:10s} {'called a person' if kind else 'any mark       '} limit {l:5.1f}: found {k[0]}/{k[1]}" + (f" = {k[0] / k[1]:.3f} {ci(k[0], k[1])}" if k[1] else "") + f" | false marks {k[2]} on {k[5]} of {m} floors ({k[3]} within 2 m of a person) = {2 * k[2] / m:.2f} per house of two floors | cat {k[4]} of {m}" + (" | " + ", ".join(f"{q} {k[6 + 2 * i]}/{k[7 + 2 * i]}" for i, q in enumerate(PO)) if k[7:12:2].sum() else ""))
