"""Plan vote: 200 plans vote on where inner walls are, weighted by radar fit; does it beat one picked plan, radar alone, or a vote with no radar? True plan left out of the list. Simulated, G501 to G505 ground floor, raw scans. Settings fixed before the first run (softmax at 1 dB, 0.5 m pieces, 0.25 m steps, 0.3 m tolerance), nothing tuned.
Usage: python sim/lab/ant_vote.py CACHEDIR [other] (after ant_cache.py and ant_plan.py; "other" = plans of the second generator villa_wide, stretched to the outline)"""
import sys, pickle, numpy as np
src = open("sim/lab/ant_plan.py").read(); exec(src[src.index("def near"):src.index("def seg")])
exec(src[src.index("def stretch"):src.index("hp = f")]); OTHER = sys.argv[2:] == ["other"]
AX = dict(back="x", front="x", west="y", east="y"); TOT = {}
for v in ("G501", "G502", "G503", "G504", "G505"):
    d = pickle.load(open(f"{sys.argv[1]}/ant_{v}.pkl", "rb")); true, C, Dp = d["true"], d["C"][:200], d["Dp"]
    if OTHER: C = [q for q in (stretch(h, Dp) for h in pickle.load(open(f"{sys.argv[1]}/ant_H.pkl", "rb"))[:200]) if len(q[1]) >= 3]
    f = np.array([fit(d, q) for _, q in C]); w = np.exp((f - f.max()) / 1.0); w /= w.sum()
    cells = [(a, at, t) for a, A, L in (("x", Dp, 15.), ("y", 15., Dp)) for at in np.arange(.75, A - .7, .25) for t in np.arange(0, L - .49, .5)]
    E = []
    for a, at, t in cells:
        e = [x for s in d["R"] if AX[s] == a for _, _, q in walls(d, [(a, at, t, t + .5, [])], d["R"][s], (a, s)) for x in q]; E.append(np.mean(e) if len(e) > 3 else np.nan)
    E = np.array(E); pct = np.full(len(E), 0.); ok = np.isfinite(E); pct[ok] = np.argsort(np.argsort(E[ok])) / ok.sum()
    def has(P_, c): a, at, t = c; m = t + .25; return any(q[0] == a and abs(q[1] - at) <= .3 and q[2] <= m <= q[3] and not any(u[0] <= m <= u[1] for u in q[4]) for q in P_)
    H = np.array([[has(q, c) for c in cells] for _, q in C], float); V0 = H.mean(0); Vw = w @ H; T = np.array([has(true, c) for c in cells])
    score = {"radar alone": np.where(ok, pct, -1), "vote, no radar": V0, "vote weighted by radar": Vw, "weighted vote x own echo": Vw * pct}
    print(f"{v}: {len(cells)} pieces, on a true wall {T.mean():.3f} of them")
    for name, s in score.items():
        drawn = []; out = []
        for i in np.argsort(-s, kind="stable"):                  # greedy, no second line within 0.6 m of a drawn piece
            a, at, t = cells[i]
            if any(c[0] == a and abs(c[2] - t) < .25 and abs(c[1] - at) < .6 for c in drawn): continue
            drawn.append(cells[i]); out.append(T[i])
            if len(out) == 40: break
        r10, r20 = sum(out[:20]) * .5, sum(out[:40]) * .5; TOT.setdefault(name, []).append((r10, r20)); print(f"  {name:28s} right of 10 m drawn: {r10:4.1f} m   of 20 m drawn: {r20:4.1f} m")
print("sum over 5 villas, m right of 50 m and 100 m drawn")
for n, x in TOT.items(): print(f"  {n:28s} {sum(a for a, _ in x):5.1f}   {sum(b for _, b in x):5.1f}")
