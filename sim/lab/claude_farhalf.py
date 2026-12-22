"""P1/P2: from each side look only at the FAR half of the house. Raw scans, nothing subtracted, no outside model. Simulated.
Every inner wall lies in the far half of exactly one side, so every wall counts once. Level = mean of both rows, dB under the outer wall, corrected for distance.
shown = metres of true wall with a mark within 0.20 m. wrong = share of drawn metres with no true wall within 0.30 m (furniture and doorway lines count as wrong).
Run: VILLA=G502 HARD=1 SIDE=west PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/claude_farhalf.py folder prefix"""
import both_rows as R_; import bare_house_score as B; from bare_house_score import *
F_, PR = sys.argv[1], sys.argv[2]; half = {"near": lambda G, W_: G < W_ / 2, "far": lambda G, W_: G >= W_ / 2, "all": lambda G, W_: G > 0}; TT = np.arange(-65, 0, 1.)
LV = {}
for s in ("west", "east", "back", "front"):
    q = [level2(f"{F_}/{PR}{v}_{s}.npz", s, r, None) for r in ("main", "high")]; LV[s] = (q[0][0], q[0][1], np.mean([u[2] for u in q], 0))
for nm, fn in half.items():
    for sh in (0., 2.5, -1.5):
        c = np.zeros((len(TT), 3)); tot = 0; per = {}
        for s, (x, G, M) in LV.items():
            W_ = Dp if s in ("back", "front") else 15.; k = fn(G, W_); has, at = truth(s, x); has = has & fn(at, W_); tot += has.sum() * .1; A = np.where(k[None], M, np.nan); pk = peaks(M) & k[None]; per[s] = [lines(A, pk, T, has, at, G, sh) for T in TT]; c += np.array(per[s])
        h, d, w = c.T; sr = w / np.maximum(d, 1e-9); best = lambda u: max([a for a, b, e in zip(h / tot, sr, d) if b <= u and e > 0], default=0.)
        print(f"{v} {nm:4s} half{' (walls moved %+.1f m)' % sh if sh else ''}: {tot:.1f} m | shown at wrong up to 0.50/0.20/0.10: {best(.5):.2f}/{best(.2):.2f}/{best(.1):.2f}" + ("" if sh else " | fixed limits: " + "  ".join(f"{T:.0f} dB {h[i] / tot:.2f} shown {sr[i]:.2f} wrong ({d[i]:.0f} m)" for i, T in enumerate(TT) if T in (-50, -45, -40, -35, -30))), flush=True)
        if not sh and nm == "far":
            i = int(np.flatnonzero(TT == -45)[0]); print("     at -45 dB per side: " + "  ".join(f"{s} {p[i][0]:.1f} m shown, {p[i][1]:.1f} drawn, {p[i][2]:.1f} wrong" for s, p in per.items()))
