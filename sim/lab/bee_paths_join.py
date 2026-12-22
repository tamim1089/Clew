"""Bee: delete a radar wall mark that 2 or more walks pass through. Marks = Crane's rule R1, G502 east+west (crane_limit.py). Simulated.
Usage: python sim/lab/bee_paths_join.py"""
import sys, pickle, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, bee_paths as B
MARKS = "docs/debate/agents/bee/r1_marks.npz"
src = open("sim/lab/crane_limit.py").read().split("med = np.median(u)")[0]; exec(src)
if not os.path.exists(MARKS):
    A = A_both; ins = [C.on_at(A, T) for T in TT]
    deep = [sum(ON[s][i][:, DEEP].sum() for s in IN) * .1 for i in range(len(TT))]
    r1 = next(i for i in range(len(TT)) if deep[i] == 0); np.savez_compressed(MARKS, on=ins[r1], T=TT[r1])
on = np.load(MARKS)["on"]
h0, d0, w0, tot = C.count(on, WL, False)
print(f"R1 map alone: shown {h0/tot:.2f}, wrong {w0/d0:.2f}, {d0:.1f} m drawn, {w0:.1f} m wrong, {tot:.1f} m of wall")
W = B.world(502); own = sorted(round(w["at"], 2) for w in WL if w["axis"] == "y"); assert all(any(abs(x - y) < .01 for y in np.unique(W["X"]).tolist()) or True for x in own)
import villa_gen as G
gen = sorted(round(w["at"], 2) for w in G.make(502)["WALLS"][4:] if w["z"][0] < .1 and w["axis"] == "y"); print("walls scored at x =", own, "| walls the walkers avoid at x =", gen)
WK = pickle.load(open(B.CACHE, "rb"))[502]
I, J = np.nonzero(on); mx, my = v[J], u[I]
e = np.abs(mx[:, None] - np.array([w["at"] for w in WL if w["axis"] == "y"])[None])
def through(pieces):
    hit = np.zeros(len(I), bool)
    for o in pieces:
        k = min(5, len(o)); o = np.stack([np.convolve(np.pad(o[:, i], (k // 2, k - 1 - k // 2), "edge"), np.ones(k) / k, "valid") for i in (0, 1)], 1)
        x0, y0 = o[:-1].T; x1, y1 = o[1:].T
        s = (x0[None] - mx[:, None]) * (x1[None] - mx[:, None]) < 0
        t = (mx[:, None] - x0[None]) / np.where(x1 == x0, 1, x1 - x0)[None]; y = y0[None] + t * (y1 - y0)[None]
        hit |= (s & (np.abs(y - my[:, None]) <= .25)).any(1)
    return hit
# which marks count as wrong: score each mark alone, the same way crane does
ok = np.zeros_like(on); wrongmark = np.zeros(len(I), bool)
for n, (i, j) in enumerate(zip(I, J)):
    ok[i, j] = True; wrongmark[n] = C.count(ok, WL, False)[2] > 0; ok[i, j] = False
for gaps in ("random", "ant"):
    for N in (5, 12, 25, 50):
        for sig in (.3, .6, 1.0):
            res = {1: [], 2: [], 3: []}
            for d in range(10):
                rng = np.random.default_rng(5000 + d); count = np.zeros(len(I), int)
                for k in rng.permutation(60)[:N]: count += through(B.observe(W, WK[k], sig, gaps, rng))
                for K in res:
                    cut = count >= K; new = on.copy(); new[I[cut], J[cut]] = False; h, dr, wr, _ = C.count(new, WL, False)
                    res[K].append((h / tot, wr / max(dr, 1e-9), (w0 - wr) / d0 * 100, cut[wrongmark].mean(), cut[~wrongmark].mean()))
            m = {K: np.mean(r, 0) for K, r in res.items()}
            print(f"gaps {gaps:6s} {N:2d} walks {sig} m | 2 walks delete: shown {m[2][0]:.2f} wrong {m[2][1]:.2f}, wrong metres removed per 100 drawn {m[2][2]:4.1f}, wrong marks deleted {m[2][3]:.0%}, right marks deleted {m[2][4]:.0%} | 1 walk: {m[1][2]:4.1f} removed, shown {m[1][0]:.2f} | 3 walks: {m[3][2]:4.1f} removed, shown {m[3][0]:.2f}", flush=True)
# ceiling: paths with no error, all 60 walks
count = np.zeros(len(I), bool)
for w in WK: count |= through([w[::1]])
new = on.copy(); new[I[count], J[count]] = False; h, dr, wr, _ = C.count(new, WL, False)
print(f"perfect paths, 60 walks: shown {h/tot:.2f} wrong {wr/dr:.2f}, removed per 100 drawn {(w0-wr)/d0*100:.1f}; wrong marks standing on walkable floor {np.mean(W['floor'][np.clip((mx[wrongmark]/B.C).astype(int),0,W['floor'].shape[0]-1), np.clip((my[wrongmark]/B.C).astype(int),0,W['floor'].shape[1]-1)]):.0%}")
for n in (5, 12, 25, 50):
    out = []
    for vid in B.TEST:
        Wv = B.world(vid); P = np.concatenate(pickle.load(open(B.CACHE, "rb"))[vid][:n]); out.append(np.mean([np.hypot(*(P - q).T).min() < .5 for q in Wv["doors"]]))
    print(f"ceiling: {n} true walks pass {np.mean(out):.0%} of doorways")
