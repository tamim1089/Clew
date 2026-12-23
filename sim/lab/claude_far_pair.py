"""Facing pair: the street side and the back side of one house, both from 20 m, read together. Rule C on each side with its limit 8 dB lower, then only what both sides put within 0.3 m of the same place is drawn.
Fixed on 2026-12-23 before any back scan of G501, G503, G504, G505 existed. Simulated. Truth only scores. These houses have been seen from the street side, so this is a look and no exam.
  python sim/lab/claude_far_pair.py over G502 [more houses]      'over' = file ending, use - for none"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
V, R = F.V, F.R; BOTH = ("ground", "up"); LOWER, NEAR_M, LANE = 8., .3, .15

def side(h, s, end, lower):
    f = f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10{end}.npz"
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f)
    ok, _, _, law = V.heard(f); M = [(k, p) for k, p in R.lines(q, "C", q["lim"] - lower) if not V.unseen_depth(q, V.from_face(q, p))] if ok else []
    return q, M, law

def agree(qa, A, qb, B, shift=0.):
    """pieces of A that B also has; the place drawn is the middle of the two"""
    if not A or not B: return []
    ub, pb = np.array([qb["u"][k] for k, _ in B]), np.array([p for _, p in B]) + shift; out = []
    for k, p in A:
        n = np.nonzero((np.abs(ub - qa["u"][k]) <= LANE) & (np.abs(pb - p) <= NEAR_M))[0]
        if len(n): out.append((k, (p + pb[n[np.argmin(np.abs(pb[n] - p))]]) / 2))
    return out

def line(name, q, M):
    a, m = V.score(q, M, BOTH), V.score(q, M, BOTH, 1.); print(f"   {name:34s} shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m, wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m, walls moved 1 m {m[0] / max(m[1], 1):.2f}", flush=True)
    return a[0] / max(a[1], 1), a[2] / a[3] if a[3] else 0.

if __name__ == "__main__":
    end = "" if sys.argv[1] == "-" else "_" + sys.argv[1]; good = 0
    for h in sys.argv[2:]:
        qa, A, la = side(h, "front", end, 0); qb, B, lb = side(h, "back", end, 0); print(f"{h}: face street side {la:+.1f} dB, back side {lb:+.1f} dB against the mirror law")
        line("street side alone", qa, A); line("back side alone", qb, B); line("both agree, same limit", qa, agree(qa, A, qb, B))
        A, B = side(h, "front", end, LOWER)[1], side(h, "back", end, LOWER)[1]; both = agree(qa, A, qb, B); s, w = line("both agree, limit 8 dB lower (MAIN)", qa, both)
        c = [len(agree(qa, A, qb, B, x)) for x in (-2., -1., 1., 2.)]; print(f"   control: pieces that agree {len(both)}, with the back side moved -2, -1, 1, 2 m: {c}"); good += s >= .3 and w <= .3 and np.mean(c) <= len(both) / 3
    print(f"{good} of {len(sys.argv) - 2} houses reach 0.30 shown, 0.30 wrong or less and pass the control")
