"""Extra rows for bare_house_score.py (frozen, not changed), version 'mean' only: one limit for all sides; limit chosen on the other sides; metres and separate walls behind each figure; figure without the strongest wall. Simulated.
Usage: VILLA=G502 [SIDES=west] python sim/lab/bare_house_walls.py fair_slab errors_slab fair_hollow [detail]"""
import bare_house_score as B; from bare_house_score import *
NAME = dict(none="no shell", fair_slab="visible shell, frame and blocks known", errors_slab="visible shell with an officer's errors", fair_hollow="best case: exact, hollow blocks"); TT = np.arange(-10, 45, .5)
def load(shell):
    Q = {}
    for s in SD:
        A = []
        for r in ROWS:
            x, G, M = level2(f"{P}REAL_hollow_{v}_{s}.npz", s, r, None); S = np.full(M.shape, FLOOR)
            if shell != "none": k, w = shell.rsplit("_", 1); S = level2(f"{P}SHELL_{k}_{w}_{v}_{s}.npz", s, r, None)[2]
            A.append((M, np.maximum(maximum_filter1d(np.nan_to_num(S, nan=-999.), 2 * int(.10 / DG) + 1, axis=1), FLOOR)))
        M = np.mean([a[0] for a in A], 0); E = np.mean([a[0] - a[1] for a in A], 0); ax = "x" if s in ("back", "front") else "y"
        Q[s] = dict(x=x, G=G, M=M, S=np.mean([a[1] for a in A], 0), E=E, pk=peaks(M), names=[w["name"] for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax], tr=truth(s, x))
    return Q
def at(q, s, T):                                          # hits per wall and place, drawn, wrong (doorways out)
    has, pos = q["tr"]; on = q["pk"] & (np.nan_to_num(q["E"], nan=-999.) > T); i, j = np.nonzero(on); hit = np.zeros(has.shape, bool)
    if not len(i): return hit, 0., 0.
    D = q["G"][j]; dist = np.where(has[:, i].T, np.abs(pos[:, i].T - D[:, None]), 9.); far = dist.min(1) > .30; door = np.zeros(len(i), bool)
    for m, p in gates(s, q["x"]): door |= m[i] & (np.abs(p + .15 - D) < .35)
    for n in range(len(has)): hit[n, i[dist[:, n] <= .20]] = True
    return hit, (len(i) - (far & door).sum()) * .1, (far & ~door).sum() * .1
if __name__ == "__main__":
    for shell in [a for a in sys.argv[1:] if a != "detail"]:
        Q = load(shell); R_ = {s: [at(Q[s], s, T) for T in TT] for s in SD}; tot = {s: Q[s]["tr"][0].sum() * .1 for s in SD}; print(f"{v} {','.join(SD)} | {NAME[shell]} | {sum(tot.values()):.1f} m of wall, each side counted")
        def pick(ss, w, skip=()):
            b = (0., None)
            for k in range(len(TT)):
                h = sum(R_[s][k][0][n].sum() * .1 for s in ss for n in range(len(Q[s]["names"])) if (s, n) not in skip); d = sum(R_[s][k][1] for s in ss); wr = sum(R_[s][k][2] for s in ss)
                if skip: d -= sum(R_[s][k][0][n].sum() * .1 for s, n in skip)
                if d > 0 and wr <= w * d + 1e-9 and h > b[0]: b = (h, k)
            return b
        for w in (.5, .2):
            h, k = pick(SD, w)
            if k is None: print(f"  at {w:.2f} wrong: no limit reaches it"); continue
            L = sorted(((R_[s][k][0][n].sum() * .1, s, n) for s in SD for n in range(len(Q[s]["names"])) if R_[s][k][0][n].any()), reverse=True); st = (L[0][1], L[0][2]); T0 = sum(tot.values()); left = T0 - Q[st[0]]["tr"][0][st[1]].sum() * .1; h2, _ = pick(SD, w, (st,))
            print(f"  at {w:.2f} wrong, one limit {TT[k]:.1f} dB for all: {h / T0:.2f} shown = {h:.1f} m on {len({Q[s]['names'][n] for _, s, n in L})} separate walls ({', '.join(f'{Q[s]['names'][n]} from {s} {m:.1f} m' for m, s, n in L)}); without {Q[st[0]]['names'][st[1]]} from {st[0]}, limit chosen again: {h2 / left:.2f} = {h2:.1f} of {left:.1f} m")
            if len(SD) > 1:
                o = []; H = D_ = W_ = 0.
                for s in SD:
                    _, k2 = pick([q for q in SD if q != s], w)
                    if k2 is None: o.append(f"{s} no limit"); continue
                    hit, d, wr = R_[s][k2]; H += hit.sum() * .1; D_ += d; W_ += wr; o.append(f"{s} {hit.sum() * .1 / tot[s]:.2f} shown {wr / d if d else 0:.2f} wrong ({d:.1f} m drawn, {TT[k2]:.1f} dB)")
                print(f"     limit from the other three sides: {'; '.join(o)}; together {H / T0:.2f} shown {W_ / D_ if D_ else 0:.2f} wrong")
        if "detail" in sys.argv:
            for s in SD:
                q = Q[s]; has, pos = q["tr"]
                for n, nm in enumerate(q["names"]):
                    r = [(q["E"][i, j], q["M"][i, j], q["S"][i, j]) for i in np.flatnonzero(has[n]) for J in [np.flatnonzero(q["pk"][i] & (np.abs(q["G"] - pos[n, i]) <= .20))] if len(J) for j in [J[np.argmax(q["E"][i, J])]]]; print(f"     {s} {nm}: {has[n].sum() * .1:.1f} m, with a peak {len(r) * .1:.1f} m" + (f"; excess 10/50/90 % {np.percentile([a[0] for a in r], (10, 50, 90)).round(0)}, real {np.median([a[1] for a in r]):.0f}, shell {np.median([a[2] for a in r]):.0f} dB" if r else ""))
                fw = [(q["E"][i, j], q["M"][i, j], q["S"][i, j], q["x"][i], q["G"][j]) for i, j in zip(*np.nonzero(q["pk"] & (q["E"] > 14))) if not (has[:, i] & (np.abs(pos[:, i] - q["G"][j]) <= .30)).any()]; b = {}
                for e, m, sh, x_, D in fw: b.setdefault(round(D * 5) / 5, []).append((e, m, sh, x_))
                for D, r in sorted(b.items(), key=lambda t: -len(t[1]))[:8]: r = np.array(r); print(f"     {s} line without a wall, depth {D:.1f} m: {len(r) * .1:.1f} m between {r[:, 3].min():.1f} and {r[:, 3].max():.1f} m, excess {np.median(r[:, 0]):.0f}, real {np.median(r[:, 1]):.0f}, shell {np.median(r[:, 2]):.0f} dB")
