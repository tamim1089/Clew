"""Runs the frozen ant_wall_switch.py unchanged and adds, for every score, shown minus the shown of random lines of the same lengths. Simulated. Run: ... ant_wall_excess.py <G5xx>"""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
src = open("sim/lab/ant_wall_switch.py", "rb").read(); assert hashlib.sha256(src).hexdigest().startswith("0bb19f63f3517d99"), "frozen script changed"
import numpy as np, crane_factory as F
real_score = F.score; COUNT = [0]
def score(u, v, A, walls, T, m):
    if F.C.on_at.__name__ == "<lambda>": return real_score(u, v, A, walls, T, m)          # the frozen script's own random-lines loop
    r = real_score(u, v, A, walls, T, m); on = F.C.on_at(A, T) & m[:, None]; lines = []
    for j in range(on.shape[1]):
        k = np.flatnonzero(on[:, j])
        if len(k): lines += [len(g) for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1)]
    rng = np.random.default_rng(5); keep = F.C.on_at; got = []
    for _ in range(100):
        o = np.zeros_like(on)
        for n in lines: i = rng.integers(0, len(u) - n + 1); o[i:i + n, rng.integers(0, len(v))] = True
        F.C.on_at = lambda a, t, o=o: o; got.append(real_score(u, v, A, walls, T, m)[0])
    F.C.on_at = keep; COUNT[0] += 1; print(f"  score #{COUNT[0]}: shown {r[0]:.2f}, random lines of the same lengths {np.mean(got):.2f}, excess {r[0] - np.mean(got):+.2f}, {r[2]:.1f} m"); return r
F.score = score
exec(compile(src, "sim/lab/ant_wall_switch.py", "exec"), {"__name__": "__main__"})
