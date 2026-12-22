"""Sum of the paths written by fill_paths.py per depth and per kind of chain, in dB below the outer wall's echo. Simulated. Usage: fill_sum.py <file.pkl> [...]"""
import sys, pickle, numpy as np
KINDS = ["garden wall first or last (through the antenna's back)", "garden wall only in between", "ground, no garden wall", "outer wall and its windows only", "inner wall or furniture in the chain"]
def kind(c):
    b = [q.replace("edge ", "") for q in c.split(" > ")]; g = ["wall_bnd" in q or "next" in q or "wall_out_n" in q for q in b]
    if g[0] or g[-1]: return 0
    if any(g): return 1
    if any(q.startswith("ground") for q in b): return 2
    if all(q.startswith(("wall_out", "win", "rc_out", "door_out", "grille", "col")) for q in b): return 3
    return 4
for f in sys.argv[1:]:
    R = pickle.load(open(f, "rb")); xs = sorted({r[0] for r in R}); B = [(.4, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)]; print(f); M = np.zeros((len(xs), 5, len(B))); I = []
    for i, x in enumerate(xs):
        Q = [r for r in R if r[0] == x]; top = max(r[2] for r in Q)
        for r in Q:
            for j, (lo, hi) in enumerate(B):
                if lo <= r[1] < hi: M[i, kind(r[3]), j] += 10 ** ((r[2] - top) / 10)
        for r in sorted((r for r in Q if r[3].startswith("wall_in_x") and " > " not in r[3] and "edge" not in r[3]), key=lambda r: r[1])[:3]:
            near = [(q[2] - top, q[3]) for q in Q if abs(q[1] - r[1]) < .15 and kind(q[3]) != 4]; I.append((x, r[1], r[2] - top, 10 * np.log10(sum(10 ** (q[0] / 10) for q in near) + 1e-20), 10 * np.log10(sum(10 ** (q[0] / 10) for q in near if kind(q[1]) > 1) + 1e-20)))
    d = lambda v: 10 * np.log10(np.median(v, 0) + 1e-12); print(f"{'median over places, dB':56s}" + "".join(f"{lo:4.1f}-{hi:<3g}" for lo, hi in B))
    for k in range(5): print(f"{KINDS[k]:56s}" + "".join(f"{v:7.0f} " for v in d(M[:, k])))
    print("real inner walls, one clean bounce: place, depth, level | all false echoes within 0.15 m | those left without a garden wall"); [print(f"   {a:5.1f} {b:5.2f} m {c:5.0f} dB | {e:5.0f} dB | {g:5.0f} dB") for a, b, c, e, g in I]
