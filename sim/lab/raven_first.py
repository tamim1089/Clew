"""Front rooms only: what share of inner wall is a first wall, and today's rule scored on first walls. Mark in docs/debate/NIGHT.md (FRONT ROOMS ONLY). G506 to G508: plans only, no scan.
  slot.sh python sim/lab/raven_first.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
import crane_over as O
R = O.R; U = np.arange(.5, 14.5, .1)
def first(P, k, depth):     # places of a lane that are first for the front man or the back man
    m = P[k]; return sorted({min(m), max(m)}) if m else []
def walls(h):
    with contextlib.redirect_stdout(io.StringIO()): W = R.S.walls_of(h, "front") + R.S.walls_of(h, "front", True)
    return W
tot = np.zeros(8)
for h in ("G501", "G502", "G503", "G504", "G506", "G507", "G508"):
    W = walls(h); out = []
    for n, fl in enumerate(("ground", "up")):
        P = R.places(dict(u=U, W=O.walls(dict(W=W), (fl,))), 0.); a = sum(map(len, P)); b = sum(len(first(P, k, 0)) for k in range(len(U)))
        fr = sum(bool(m) for m in P); tot[2 * n:2 * n + 2] += [a, b]
        out.append(f"{fl} {a * .1:.1f} m: first for street or back {b / max(a, 1):.2f} (street alone {fr / max(a, 1):.2f}), behind for both {1 - b / max(a, 1):.2f}")
    print(f"{h}: " + " | ".join(out), flush=True)
print(f"all seven: ground first {tot[1] / tot[0]:.2f}, upstairs first {tot[3] / tot[2]:.2f}, both floors {(tot[1] + tot[3]) / (tot[0] + tot[2]):.2f}")
T = np.zeros(6); npass = 0
for h in ("G501", "G502", "G503", "G504"):
    S = []
    with contextlib.redirect_stdout(io.StringIO()):
        for s in ("front", "back"): q = O.load(h, s); S.append((s, q, O.lines(q)))
    q0 = S[0][1]; firm = []; deep = 0
    for s, q, M in S:
        best = {}
        for k, p in M:
            d = p if s == "front" else -p
            if k not in best or d < best[k][0]: best[k] = (d, p)
        firm.append((q, [(k, p) for k, (d, p) in best.items()])); deep += len(M) - len(best)
    def run(shift):
        F = {fl: R.places(dict(q0, W=O.walls(q0, (fl,))), shift) for fl in ("ground", "up")}; All = R.places(q0, shift)
        out = {}
        for fl, P in F.items():
            pl = [(k, z) for k in range(len(q0["u"])) for z in first(P, k, 0)]
            out[fl] = (sum(any(j == k and abs(z - p) <= .2 and not O.strip(q, z - shift) for q, M in firm for j, p in M) for k, z in pl), len(pl))
        pool = []
        for q, M in firm:
            new = []
            for k, p in M:
                near = [z for z in All[k] if abs(z - p) <= .3]; st = 2 if any(not O.strip(q, z - shift) for z in near) else 1 if near else 0
                fw = [z for fl in F for z in first(F[fl], k, 0)]
                behind = bool(not near and fw and min(fw) + .3 < p < max(fw) - .3)
                if not any(j == k and abs(r - p) <= .3 for j, r, *_ in pool + new): new.append((k, p, st, behind))
            pool += new
        return out, sum(e[2] == 0 for e in pool), sum(e[2] != 1 for e in pool), sum(e[2] == 0 and e[3] for e in pool)
    o, wr, judged, wb = run(0.); m = run(1.)[0]
    hit = sum(v[0] for v in o.values()); n = sum(v[1] for v in o.values()); mv = sum(v[0] for v in m.values()) / max(sum(v[1] for v in m.values()), 1)
    sh, w = hit / n, wr / max(judged, 1); ok = sh >= .3 and w <= .3 and mv < .05; npass += ok; T += [hit, n, wr, judged, wb, deep]
    print(f"{h} front rooms only: shown {sh:.2f} of {n * .1:.1f} m (ground {o['ground'][0] / max(o['ground'][1], 1):.2f}, up {o['up'][0] / max(o['up'][1], 1):.2f}), wrong {w:.2f} of {judged * .1:.1f} m firm (of the wrong, {wb * .1:.1f} of {wr * .1:.1f} m lie between the two first walls), moved {mv:.2f}; 'not sure' {deep * .1:.1f} m{' PASS' if ok else ''}")
print(f"all four: shown {T[0] / T[1]:.3f}, wrong {T[2] / T[3]:.3f} of {T[3] * .1:.1f} m; {npass} of 4")
