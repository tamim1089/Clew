"""Rule C exactly as frozen (crane_far_v4.py: same limit, lane rules, face gate, colour), for files whose two antenna rows are not 2.3 and 2.8 m. Only the floor sign differs. Simulated. Truth only scores.
Floor sign, from the file's own two heights za < zb, floors 0 to 3.5 and 3.5 to 7 m (assumed): a wall's nearest point to an antenna at z is z clipped to its floor, so its echo reads e(z) = (z - clip)^2 / 2D too deep.
  A ground wall should read e(za) - e(zb) deeper from the low row. Hawk's 0.035 m at 2.3 / 2.8 is carried to other heights by the ratio of the ground-to-upstairs separation, on top of the ground value. Nothing is fitted; at 2.3 / 2.8 it is 0.035 exactly.
  python sim/lab/crane_far_high.py <far20 front file> [more files]        one line per file
  python sim/lab/crane_far_high.py check <2.3/2.8 files>                  same drawn lines and floor tags as the frozen code?"""
import sys, io, contextlib, inspect; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
V, T, S = F.V, F.V.T, F.V.S; FROZEN = T.floor_of; H = 3.5

def rows_of(d):
    z, n = np.unique(np.round(d["tx"][:, 2], 2), return_counts=True); return tuple(sorted(float(x) for x in z[np.argsort(n)[-2:]]))

def extra(z, lo, hi, D): return (z - min(max(z, lo), hi)) ** 2 / (2 * D)

def limit(za, zb, D):
    sep = lambda a, b: (extra(a, H, 2 * H, D) - extra(b, H, 2 * H, D)) - (extra(a, 0, H, D) - extra(b, 0, H, D))
    return extra(za, 0, H, D) - extra(zb, 0, H, D) + T.SIGN * sep(za, zb) / sep(2.3, 2.8)

code = inspect.getsource(FROZEN)
for a, b in (("def floor_of(f, q, M):", "def floor_high(f, q, M):"), ("for z in (2.3, 2.8):", "for z in rows_of(np.load(f)):"),
             ('got[0] - got[1] >= SIGN else', 'got[0] - got[1] >= limit(*rows_of(np.load(f)), float(np.load(f)["dist"]) + from_face(q, p)) else')):
    assert code.count(a) == 1, a; code = code.replace(a, b)
ns = dict(T.__dict__, rows_of=rows_of, limit=limit); exec(code, ns); floor_high = ns["floor_high"]

def one(f):
    with contextlib.redirect_stdout(io.StringIO()):
        q, M = V.face(f); law = V.heard(f)[3]; a = V.score(q, M, ("ground", "up")); m = V.score(q, M, ("ground", "up"), 1.)
        tags = floor_high(f, q, M); fl = []
        for floor, label in (("ground", "ground"), ("up", "upstairs")):
            z = V.score(q, [x for x, t in zip(M, tags) if t == label], (floor,)); fl.append(z[0] / max(z[1], 1))
    za, zb = rows_of(np.load(f))
    print(f"{q['h']} {za}/{zb} m: face {law:+.1f} dB{'' if q['heard'] else ' NOT HEARD'} | shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m, wrong {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m | moved 1 m {m[0] / max(m[1], 1):.2f} | ground {fl[0]:.2f}, upstairs {fl[1]:.2f} (floor limit {limit(za, zb, 27.) * 100:.1f} cm)", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "check":
        for f in sys.argv[2:]:
            with contextlib.redirect_stdout(io.StringIO()): q, M = V.face(f); a, b = FROZEN(f, q, M), floor_high(f, q, M)
            print(f"{q['h']} {rows_of(np.load(f))}: {len(M)} lines (same face, lines and score code), floor tags differ on {sum(x != y for x, y in zip(a, b))}")
            one(f)
    else:
        for f in sys.argv[1:]: one(f)
