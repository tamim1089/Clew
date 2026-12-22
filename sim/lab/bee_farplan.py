"""Bee: bee_plan.py's "can echoes tell a right plan from a wrong one" tests on ONE side scanned from 20 m, next to the same side at 1.0 m. Simulated, stored scans.
Maps at 20 m are crane_far_score.py's (face echo delay taken out, rows of the file together), made plan_library's way: level minus the middle level within 1.5 m of depth.
Usage: VILLA=G502 python sim/lab/bee_farplan.py west results/neon/raw_hollow_G502_west_far20_pole.npz   (practice house)"""
import os, sys
side, path = sys.argv[1:3]
exec(open("sim/lab/bee_plan.py").read().split("rng = np.random")[0])
crane = open("sim/lab/crane_far_score.py").read().split("def draw(rule")[0]; g = dict(__name__="crane_far"); exec(crane, g)
u, dv, deep, flip, A0, Az, z0, gd = g["one"](path, v, side)
M = np.where(Az > -900, Az, np.nan); h = int(1.5 / .03)
base = np.array([[np.nanmedian(m[max(0, j - h):j + h + 1]) if np.isfinite(m[max(0, j - h):j + h + 1]).any() else np.nan for j in range(len(dv))] for m in M])
G_ = R[side][1]; E = np.array([np.interp(G_, dv[::-1] if flip else dv, (M - base)[k][::-1] if flip else (M - base)[k], left=np.nan, right=np.nan) for k in range(len(u))]) if not flip else None
assert not flip, "only west and front are wired"
E = wide(E); E[E < -900] = np.nan
for label, S in (("1.0 m", {side: R[side]}), ("20 m", {side: (u, G_, E)})):
    rng = np.random.default_rng(1); f0 = fit(true, S); F = np.array([fit(P_, S) for n, P_ in C if n != "mirror"]); ok = F > -90; n = len(true)
    ed = lambda i, d: [(a, at + d, p, b, dr) if k == i else (a, at, p, b, dr) for k, (a, at, p, b, dr) in enumerate(true)]
    def share(plans):
        q = np.array([fit(p, S) for p in plans]); q = q[q > -90]; return 100 * np.mean(q > f0), 100 * np.mean(q == f0), np.median(np.abs(q - f0))
    print(f"{v} {side} {label}: true fit {f0:.2f} dB | rank {1 + (F > f0).sum()} of {ok.sum() + 1} | best wrong {F[ok].max() - f0:+.2f} dB | rival sd {F[ok].std():.2f} dB")
    ax = "x" if side in ("front", "back") else "y"; mine = [i for i in range(n) if true[i][0] == ax]
    for d in (.1, .3, .7, 1.5): a, _, m = share([ed(i, sg * d) for i in mine for sg in (-1, 1)]); print(f"  wall moved {d} m: beats true {a:.0f} %, median change {m:.2f} dB ({2 * len(mine)} tries)")
    a, _, m = share([true[:i] + true[i + 1:] for i in mine]); print(f"  wall removed: beats true {a:.0f} %, change {m:.2f} dB ({len(mine)} tries)")
    add = []
    for k in range(200):
        L = rng.uniform(3, 6); p = rng.uniform(0, max((Dp if ax == "x" else 15.) - L, .1)); add.append(true + [(ax, rng.uniform(1.5, (15. if ax == "x" else Dp) - 1.5), p, p + L, [])])
    a, _, m = share(add); print(f"  made-up wall added: beats true {a:.0f} %, change {m:.2f} dB (200 tries)")
    print("  scale 0.95 / 1.05: change " + " / ".join(f"{fit([(a, at * k, p * k, b * k, [(s * k, t * k) for s, t in dr]) for a, at, p, b, dr in true], S) - f0:+.2f} dB" for k in (.95, 1.05)))
    mx = [(a, 15 - at if a == "y" else at, p if a == "y" else 15 - b, b if a == "y" else 15 - p, dr if a == "y" else [(15 - t, 15 - s) for s, t in dr]) for a, at, p, b, dr in true]
    my = [(a, Dp - at if a == "x" else at, p if a == "x" else Dp - b, b if a == "x" else Dp - p, dr if a == "x" else [(Dp - t, Dp - s) for s, t in dr]) for a, at, p, b, dr in true]
    for nm, p in (("mirrored left-right", mx), ("mirrored front-back", my)): q = fit(p, S); print(f"  {nm}: {q - f0:+.2f} dB against the truth, rank {1 + (F > q).sum()} among rivals")
    num = np.array([len(q) for n_, q in C if n_ != "mirror"]); print(f"  corr(number of walls, fit) over rivals {np.corrcoef(num[ok], F[ok])[0, 1]:+.2f}")
