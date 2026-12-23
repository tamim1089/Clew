"""One extra depth correction d toward the man, same for every house. Marks in docs/debate/NIGHT.md (FRONT WALL DELAY MARK). Simulated, seen houses.
  slot.sh python sim/lab/raven_shift.py        two men, stored over scans, rule C
  slot.sh python sim/lab/raven_shift.py low    the low band G503 street file, Gemini's frozen reading"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
D = (0., .05, .06, .10, .15, .20, .27, .30, .35, .40, .45, .50)
if sys.argv[1:] == ["low"]:
    import neon_uhf_score as N
    with contextlib.redirect_stdout(io.StringIO()):
        f = "results/neon/raw_hollow_G503_front_far20_pole_back10_lf_z12_16.npz"; ok = N.V.heard(f)[0]; q = N.R.load(f); q["heard"] = ok
    base = N.R.lines
    for d in D:
        N.R.lines = lambda q_, rule, lim=None, cut=None: [(k, p - d) for k, p in base(q_, rule, lim)]
        r, g, u, m = (N.score_at_limit(q, -19., floors=fl, shift=s) for fl, s in ((("ground", "up"), 0.), (("ground",), 0.), (("up",), 0.), (("ground", "up"), 1.)))
        print(f"low d {d:.2f}: shown {r['hit'] / r['n_all']:.2f}, wrong {r['wrong_v4'] / max(r['judged'], 1):.2f} of {r['judged'] * .1:.1f} m, moved {m['hit'] / m['n_all']:.2f} | ground {g['hit'] / g['n_all']:.2f}, up {u['hit'] / u['n_all']:.2f}")
    sys.exit()
import crane_over as O
H = {}
with contextlib.redirect_stdout(io.StringIO()):
    for h in ("G501", "G502", "G503", "G504"):
        S = []
        for s in ("front", "back"): q = O.load(h, s); S.append((s, q, O.lines(q)))
        H[h] = S
for d in D:
    out = []; npass = 0; T = np.zeros(6)
    for h, S in H.items():
        sides = [(q, [(k, p - d if s == "front" else p + d) for k, p in M]) for s, q, M in S]
        a, m, g, u = O.union(sides), O.union(sides, shift=1.), O.union(sides, ("ground",)), O.union(sides, ("up",))
        sh, wr, mv = a[0] / a[1], a[2] / max(a[3], 1), m[0] / max(m[1], 1); ok = sh >= .3 and wr <= .3 and mv < .05; npass += ok; T += [a[0], a[1], a[2], a[3], m[0], m[1]]
        out.append(f"{h} {sh:.2f}/{wr:.2f}/{mv:.2f} (gf {g[0] / max(g[1], 1):.2f}, up {u[0] / max(u[1], 1):.2f}){' PASS' if ok else ''}")
    print(f"d {d:.2f}: " + " | ".join(out) + f" | all {T[0] / T[1]:.3f}/{T[2] / T[3]:.3f}/{T[4] / T[5]:.3f}, {npass} of 4", flush=True)
