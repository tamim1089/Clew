"""Is the real echo louder than the visible shell explains? Real house = hollow blocks (REAL_hollow), shell = bare_house.py. Simulated. Written before any shell scan was home.
Level per row (2.0/2.3 m and 2.9/3.2 m) as in both_rows.py: outer wall's pattern, dB under the middle of the plain outer wall of the SAME scan, plus 20 log((a + D) / a), middle over 1.5 m along the wall. Excess = real minus the shell's loudest within 0.10 m of the depth, shell never under -70 dB.
JUDGED version 'mean': mean excess of both rows. Beside it: main, high, weaker. A line is drawn where the real echo (mean, or weaker, of the rows' levels) is a peak in depth and the excess is over the limit.
shown = metres of true wall facing the side with a line within 0.20 m. wrong = share of drawn metres with no true wall within 0.30 m; lines within 0.30 m of a doorway's line are in neither. Every side by itself. Same places for all versions.
Usage: VILLA=G502 python sim/lab/bare_house_score.py none fair_slab errors_slab fair_hollow [SIDES=west,east]"""
import both_rows as R; from both_rows import *
P = "results/oneside/around/profile_shell/"; SD = os.environ.get("SIDES", "west,east,back,front").split(","); ROWS = ("main", "high"); FLOOR = -70.
def level2(fn, side, row, wins):
    q = np.load(fn); z, x, d, f, a = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, V.DISTS[side]; assert abs(float(q["dist"]) - a) < .01, (fn, float(q["dist"]), a)
    L = 15. if side in ("back", "front") else Dp; lo = z.max(1) < 2.5 if row == "main" else z.min(1) > 2.5; assert lo.sum() == 3; S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f); o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); wi = [u for u in o["windows"] if u[2] - .2 < z.max() and u[3] + .2 > z.min()]; ins = (x > .6) & (x < L - .6); plain = ins & ~near(x, wi, .5) & ~near(x, o["doors"], .5); tell = ins & ~near(x, o["doors"], .3)
    T0 = outer(S, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG)
    M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1) + 20 * np.log10((a + G) / a)[None]; M[~tell] = np.nan
    M = np.stack([np.nanmedian(M[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan) for i in range(len(x))]); M[~tell] = np.nan; return x, G, M
def gates(side, x):                                       # place, depth of doorways in inner walls that face the side
    ax = "x" if side in ("back", "front") else "y"; return [(near(x, w["doors"], .3), place[side](w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]
def label(side, i, D, x, G):
    """What stands at a wrong line: furniture (a true thing), copy OF an inner wall by garden wall or neighbour, known copy of the outer wall, else 'other'."""
    ax = 0 if side in ("back", "front") else 2; a, g = V.DISTS[side], V.GAPS[side]; n = (V.OUT["neighbours"].get(side) or {}).get("d"); W_ = [place[side](w["at"]) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ("x" if ax == 0 else "y") and w["a"] - .75 < x[i] < w["b"] + .75]
    for f in V.FURNITURE:
        b = f["box"]; 
        if b[4] < 3.4 and f["cls"] not in ("door", "unit", "gate", "car") and b[ax] - .75 < x[i] < b[ax + 1] + .75 and min(abs(place[side](q) + dO - D) for q in b[2 - ax:4 - ax]) < .30: return "furniture"
    if any(abs(p + dO + c - D) < .30 for p in W_ for c in [g, 2 * g - a] + ([n - a, n] if n else [])): return "copy of an inner wall"
    return "copy of the outer wall" if any(abs(c - D) < .20 for c in [g, 2 * g - a, 2 * g] + ([n - a, n, 2 * n - a] if n else [])) else "other"
def run(shell):
    LV = {}
    for s in SD:
        for r in ROWS:
            x, G, M = level2(f"{P}REAL_hollow_{v}_{s}.npz", s, r, None); B = np.full(M.shape, FLOOR)
            if shell != "none": k, w = shell.rsplit("_", 1); xs, Gs, B = level2(f"{P}SHELL_{k}_{w}_{v}_{s}.npz", s, r, None); assert np.allclose(xs, x) and np.allclose(G, Gs)
            B = np.maximum(maximum_filter1d(np.nan_to_num(B, nan=-999.), 2 * int(.10 / DG) + 1, axis=1), FLOOR); LV[s, r] = (x, G, M, M - B)
    tot = sum(truth(s, LV[s, "main"][0])[0].sum() for s in SD) * .1; TT = np.arange(-10, 45, .5); out = {}
    for ver in ("mean", "main", "high", "weaker"):
        C = {}; Q = []
        for s in SD:
            x, G = LV[s, "main"][:2]; A = [LV[s, r] for r in ROWS]; M, E = ((np.mean([q[2] for q in A], 0), np.mean([q[3] for q in A], 0)) if ver == "mean" else (np.minimum(A[0][2], A[1][2]), np.minimum(A[0][3], A[1][3])) if ver == "weaker" else (LV[s, ver][2], LV[s, ver][3])); Q.append((s, x, G, E, peaks(M) & (np.nan_to_num(np.mean([q[2] for q in A], 0), nan=-999.) > -900), *truth(s, x)))
        for sh in (0., 1.5, 2.5, 4., -1.5):
            c = []
            for T in TT:
                t = np.zeros(3)
                for s, x, G, E, pk, has, at in Q:
                    h, dr, wr = lines(E, pk, T, has, at, G, sh); on = pk & (np.nan_to_num(E, nan=-999.) > T); i, j = np.nonzero(on)
                    if len(i):
                        tr = np.array([has[:, a] for a in i]); far = np.where(tr, np.abs(at[:, i].T + sh - G[j][:, None]), 9.).min(1) > .30; door = np.zeros(len(i), bool)
                        for m, p in gates(s, x): door |= m[i] & (np.abs(p + .15 + sh - G[j]) < .35)
                        wr -= (far & door).sum() * .1; dr -= (far & door).sum() * .1
                    t += (h, dr, wr)
                c.append(t)
            C[sh] = np.array(c)
        def best(A, w): sh, dr, wr = A.T; ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0); return (sh[ok].max() / tot) if ok.any() else 0.
        sh, dr, wr = C[0.].T; low = (wr / np.maximum(dr, 1e-9))[dr >= 2]; print(f"  {ver:7s} " + "  ".join(f"{best(C[0.], w):.2f}" for w in (.5, .2, .1, .05)) + f"   | least wrong share with 2 m drawn {low.min() if len(low) else np.nan:.2f} | walls moved, 0.50 / 0.20: " + " ".join(f"{np.mean([best(C[s], w) for s in C if s]):.2f}" for w in (.5, .2)))
        if ver == "mean":
            print("     curve, excess over dB: " + "  ".join(f"{T:.0f}: {h / tot:.2f} shown {w_ / max(d_, 1e-9):.2f} wrong ({d_:.0f} m)" for T, (h, d_, w_) in zip(TT[::6], C[0.][::6]) if d_ > 0)); ok = (wr <= .5 * np.maximum(dr, 1e-9)) & (dr > 0); T = TT[np.flatnonzero(ok)[np.argmax(sh[ok])]] if ok.any() else TT[np.argmin(np.where(dr >= 5, wr / np.maximum(dr, 1e-9), 9))]; n = {}
            for s, x, G, E, pk, has, at in Q:
                i, j = np.nonzero(pk & (np.nan_to_num(E, nan=-999.) > T)); h, d_, w_ = lines(E, pk, T, has, at, G); print(f"     at {T:.1f} dB {s:5s}: {h:.1f} of {has.sum() * .1:.1f} m shown, {d_:.1f} m drawn, {w_:.1f} m wrong before doorways")
                for a, b in zip(i, j):
                    if not (has[:, a] & (np.abs(at[:, a] - G[b]) <= .30)).any(): k = label(s, a, G[b], x, G); n[k] = n.get(k, 0) + .1
            print("     wrong metres by what stands there:", {k: round(q, 1) for k, q in sorted(n.items(), key=lambda q: -q[1])})
    return tot
if __name__ == "__main__":
    for sh in sys.argv[1:]: print(f"{v} {','.join(SD)} | shell: {sh} | shown at a wrong share of at most 0.50 / 0.20 / 0.10 / 0.05, best limit", flush=True); t = run(sh); print(f"  ({t:.1f} m of wall, each side counted)")
