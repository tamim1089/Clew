"""Bee: how well can stored echo profiles tell a right plan from a nearly right one? Simulated scans (hollow blocks, ground floor), no new tracing.
Reuses plan_library.py's fit (mean evidence at the depths where the plan's inner walls must appear). Practice villas G501 to G505 only.
Usage: VILLA=G502 python sim/lab/bee_plan.py"""
import os, sys, time
src = open("sim/lab/plan_library.py").read(); head = src.split("def show")[0]; loop = "R = {}" + src.split("\nR = {}")[1].split('show("raw, four sides", R)')[0]
exec(head); exec(loop)
rng = np.random.default_rng(1); f0 = fit(true, R); t = time.time(); lib = [(fit(P_, R), n, P_) for n, P_ in C if n != "mirror"]; dt = (time.time() - t) / len(lib)
F = np.array([q[0] for q in lib]); ok = F > -90; sd = F[ok].std(); best = F[ok].max()
W = lambda ax: 15. if ax == "y" else Dp          # walls of axis y run across the width (15 m)
def ed(i, d): q = list(true); a, at, p, b, dr = q[i]; q[i] = (a, at + d, p, b, dr); return q
def share(plans): v = np.array([fit(p, R) for p in plans]); v = v[v > -90]; return np.mean(v > f0), np.median(np.abs(v - f0))
n = len(true)
print(f"{v} walls {n} | true fit {f0:.2f} dB | best of {ok.sum()} rivals {best:.2f} | margin {f0 - best:+.2f} | rival sd {sd:.2f} | rank {1 + (F > f0).sum()} | {1000 * dt:.1f} ms per plan")
for d in (.1, .3, .7, 1.5):
    s, m = share([ed(i, sg * d) for i in range(n) for sg in (-1, 1)]); print(f"{v} one wall moved {d} m: edited plan beats the true one in {100 * s:.0f} %, median change {m:.2f} dB")
s, m = share([true[:i] + true[i + 1:] for i in range(n)]); print(f"{v} one wall removed: beats true {100 * s:.0f} %, change {m:.2f} dB")
add = []
for k in range(200):
    a = "xy"[rng.integers(2)]; L = rng.uniform(3, 6); p = rng.uniform(0, max((Dp if a == "x" else 15.) - L, .1)); add.append(true + [(a, rng.uniform(1.5, (15. if a == "x" else Dp) - 1.5), p, p + L, [])])
s, m = share(add); print(f"{v} one made-up wall added: beats true {100 * s:.0f} %, change {m:.2f} dB")
for k in (.95, 1.05): print(f"{v} scale {k}: change {fit([(a, at * k, p * k, b * k, [(u * k, w * k) for u, w in dr]) for a, at, p, b, dr in true], R) - f0:+.2f} dB")
mx = [(a, 15 - at if a == "x" else at, p if a == "x" else 15 - b, b if a == "x" else 15 - p, dr if a == "x" else [(15 - w, 15 - u) for u, w in dr]) for a, at, p, b, dr in true]
my = [(a, Dp - at if a == "y" else at, p if a == "y" else Dp - b, b if a == "y" else Dp - p, dr if a == "y" else [(Dp - w, Dp - u) for u, w in dr]) for a, at, p, b, dr in true]
for nm, p in (("mirrored left-right", mx), ("mirrored front-back", my)): g = fit(p, R); print(f"{v} {nm}: fit {g:.2f} ({g - f0:+.2f}), rank among rivals {1 + (F > g).sum()}")
num = np.array([len(q[2]) for q in lib]); print(f"{v} corr(number of walls, fit) over rivals {np.corrcoef(num[ok], F[ok])[0, 1]:+.2f}")
# length-weighted score: a long list of matching places counts more than a short one (penalty against lucky small plans)
def cnt(P_): return sum(len(R[s][0]) for s in R for q in P_ if q[0] == ("x" if s in ("back", "front") else "y"))
Z = lambda f, P_: (f - np.nanmedian(np.concatenate([R[s][2].ravel() for s in R]))) * np.sqrt(cnt(P_))
z0 = Z(f0, true); print(f"{v} length-weighted rank {1 + sum(Z(q[0], q[2]) > z0 for q in lib if q[0] > -90)}")
for s in R: g0 = fit(true, {s: R[s]}); G_ = [fit(q[2], {s: R[s]}) for q in lib]; print(f"{v} side {s} alone: rank {1 + sum(g > g0 for g in G_)} of {len(G_) + 1}")
