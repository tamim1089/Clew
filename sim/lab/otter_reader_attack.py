"""Otter: attack on Raven's frozen reader (imported unchanged). Seen houses G501 to G504 only. SIMULATED, a look."""
import sys, io, os, contextlib, pickle, time; sys.path[:0] = ["sim", "sim/lab"]
sys.argv = sys.argv[:1]
src = open("sim/lab/raven_reader.py").read().split("files = [x for x")[0]; ns = {}; exec(src, ns)
import numpy as np
O = ns["O"]; t0 = time.time(); H = ("G501", "G502", "G503", "G504"); P = "/tmp/claude-1000/s/314614984985/scratchpad/otter_q.pkl"
Q = pickle.load(open(P, "rb")) if os.path.exists(P) else {}
for h in H:
    if h not in Q:
        if time.time() - t0 > 55: break
        with contextlib.redirect_stdout(io.StringIO()): Q[h] = [O.load(h, s) for s in ("front", "back")]
        pickle.dump(Q, open(P, "wb"))
if len(Q) < 4: sys.exit(f"loaded {list(Q)}, run again")
def lines(q, margin, win, one, off):
    k = (margin, win, one)
    ns.update(MARGIN=margin, WIN=win, ONE=one, OFFSET=off); return ns["read"](q)
C = {}
def raw(h, margin, win, one=.3):                       # lines at offset 0; an offset only slides them
    k = (h, margin, win, one)
    if k not in C: C[k] = [lines(q, margin, win, one, 0.) for q in Q[h]]
    return C[k]
def score(h, margin, win, off, one=.3, shift=0., mirror=False):
    S = []
    for q, M in zip(Q[h], raw(h, margin, win, one)):
        n = len(q["u"]); S.append((q, [((n - 1 - k) if mirror else k, p + (off if q["flip"] else -off)) for k, p in M]))
    return np.array(O.union(S, shift=shift) if shift else O.union(S), float)
def rate(a): return a[0] / a[1], a[2] / max(a[3], 1)
def tally(rows):
    T = sum(rows); s, w = rate(T); return f"shown {s:.3f} wrong {w:.3f}, {sum(rate(a)[0] >= .3 and rate(a)[1] <= .3 for a in rows)} of {len(rows)} pass"
def total(F, *a, **k): return tally([score(h, *a, **k) for h in F])
