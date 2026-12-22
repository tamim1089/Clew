"""Does the frozen raw echo rule find walls by the echo or by habit of the house generator? Simulated, plain profiles, no band inputs, each villa left out in turn, pass 2, aim 0.05. Nothing in lines4_echo.py is changed.
  full      as frozen (must give the known score)
  a         no radar: learns only on own depth and the distances to garden and neighbour copy
  b         moved echo: rule and limits of 'full'; in the scored villa all echo inputs are moved along depth by 1.5 to 4 m, round and round between the outer walls (0.4 m there stays); own depth and copy distances stay. Counted against the true walls and against the walls moved the same way.
  c         own depth and copy distances taken out before learning
Usage: python lines4_echo_habit.py <folder of features> <out json>"""
import sys; fo, out = sys.argv[1:3]; sys.argv = [sys.argv[0], fo, out, "none"]
from lines4_echo_curve_lib import *
c = [n for n in E.columns() if not n.endswith(E.BAND)]; assert len(c) == D["G502"][1]["x"][0].shape[-1]; geo = np.array([n.split(" ", 1)[1] in ("own depth", "to garden copy", "to neighbour copy") for n in c]); half = len(c) // 2; assert geo.sum() == 6 and geo[:half].sum() == 3
u = D["G502"][1]["x"][0]; assert np.allclose(u[0, :, c.index("near own depth")], np.minimum((np.arange(u.shape[1]) + .5) * E.DY, D["G502"][0]["DEPTH"] - (np.arange(u.shape[1]) + .5) * E.DY), atol=.01), "column names do not fit"
keep = lambda k: {v: (H, {a: (q[a][0][..., k], *q[a][1:]) for a in "xy"}) for v, (H, q) in D.items()}
def moved_echo(v, rng):
    """Features with the echo moved, and the true walls moved the same way"""
    H, q = D[v]; n = {}; T = {}
    for a in "xy":
        X = q[a][0]; ny = X.shape[1]; S = H["DEPTH"] if a == "x" else H["W"]; at = (np.arange(ny) + .5) * E.DY; first = (at <= S / 2)[None, :, None]; A, B = np.where(first, X[..., :half], X[..., half:]), np.where(first, X[..., half:], X[..., :half])
        i = np.flatnonzero((at >= .4) & (at <= S - .4)); k = int(rng.uniform(1.5, 4.) / E.DY) * int(rng.choice([-1, 1])); src = np.arange(ny); src[i] = np.roll(i, k); A, B = A[:, src], B[:, src]; Z = np.concatenate([np.where(first, A, B), np.where(first, B, A)], -1); Z[..., geo] = X[..., geo]; n[a] = (Z, *q[a][1:]); lo, L = i[0] * E.DY, len(i) * E.DY; T[a] = [[(t - lo + k * E.DY) % L + lo, s] for t, s in H["T"][a]]
    return n, T
full = Run(D); tr = {v: tuple(others(v)) for v in NAMES4}; P = {v: (v, full.two(tr[v], v)) for v in NAMES4}; f = report("full rule", P, D); S, M = table(P, D); lim = {v: pick(S, P, v, .05) for v in NAMES4}
for nm, k in (("a no radar", geo), ("c no depth inputs", ~geo)): N = keep(k); r = Run(N); report(nm, {v: (v, r.two(tr[v], v)) for v in NAMES4}, N)
tot = np.zeros((3, 2, 4))
for d in range(3):
    for v in NAMES4:
        n, T2 = moved_echo(v, np.random.default_rng([500 + d, int(v[1:])])); H = D[v][0]; p1 = E.guess(full.m1[tr[v]], n); q = E.second(n, p1, H); g = [E.guess(m, q) for m in full.m2[tr[v]]]; p = {a: np.where(np.array(H["zone"][a])[None], 0, np.mean([h[a] for h in g], 0)).astype(np.float32) for a in "xy"}
        w = W.solve(R.House(H["W"], H["DEPTH"]), p, lim[v]); J[f"b {d} {v}"] = [lim[v], w]
        for j, T in enumerate((H["T"], T2)): tot[d, j] += np.array([*map(float, Q.Y.score(w, T))]) - [0, 0, C.twice(w), 0]
    a, b = tot[d]; print(f"b moved echo, draw {d}: drawn {a[2]:.0f} m | TRUE walls shown {a[0] / a[1]:.3f}, wrong {a[3] / max(a[2], 1e-9):.3f} | MOVED walls shown {b[0] / b[1]:.3f}, wrong {b[3] / max(b[2], 1e-9):.3f}", flush=True)
a, b = tot.sum(0); print(f"b all three draws: TRUE walls shown {a[0] / a[1]:.3f}, wrong {a[3] / max(a[2], 1e-9):.3f} | MOVED walls shown {b[0] / b[1]:.3f}, wrong {b[3] / max(b[2], 1e-9):.3f} | full rule {f[.05][0]:.3f}, half of it {f[.05][0] / 2:.3f}"); json.dump(J, open(out, "w"), default=float); print(f"{time.time() - t0:.0f} s")
