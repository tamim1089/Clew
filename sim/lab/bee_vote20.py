"""Bee: plan vote, sampler and random-move search on the 20 m front scans (unseen G501, G504; practice G502). Stored scans, no ray tracing, simulated.
Maps and score are bee_farplan.py's. The true plan is never in the list. Usage: VILLA=G501 python sim/lab/bee_vote20.py"""
import os, sys, time
v = os.environ["VILLA"]; side = "front"; sys.argv = ["x", side, f"results/neon/raw_hollow_{v}_front_far20_pole_back10.npz"]
exec(open("sim/lab/bee_farplan.py").read().split("for label, S in")[0])
exec("def seg(" + open("sim/lab/ant_plan.py").read().split("def seg(")[1].split("\nimport os")[0]); near = B.near
import villa_gen as VG
S = {side: (u, G_, E)}; plans = [p for n, p in C if n != "mirror"]; t0 = time.time()
for n in range(3000, 6000):
    if time.time() - t0 > 20 or len(plans) >= 1200: break
    q = VG.make(n); plans.append(plan(q["WALLS"][4:], q["OUT"]["depth"]))
F = np.array([fit(p, S) for p in plans]); ok = F > -90; plans = [p for p, k in zip(plans, ok) if k]; F = F[ok]
cells = [(at, t) for at in np.arange(.75, Dp - .7, .25) for t in np.arange(0, 14.51, .5)]
def has(P_, c): at, t = c; m = t + .25; return any(q[0] == "x" and abs(q[1] - at) <= .3 and q[2] <= m <= q[3] and not any(a <= m <= b for a, b in q[4]) for q in P_)
H = np.array([[has(p, c) for c in cells] for p in plans], float); T = np.array([has(true, c) for c in cells])
def share(n): w = np.exp((F[:n] - F[:n].max()) / 1.0); return (w / w.sum()) @ H[:n]
V0, Vw = H.mean(0), share(len(plans))
G = np.asarray(G_); Ev = []
for at, t in cells:
    i = (u >= t) & (u < t + .5); j = np.abs(G - at) <= .15; x = E[np.ix_(i, j)]; x = np.where(np.isfinite(x), x, -999.)
    Ev.append(np.mean(x.max(1)) if x.size else -999.)
pct = np.argsort(np.argsort(Ev)) / len(Ev)
def right(s, k):
    drawn, out = [], []
    for i in np.argsort(-s, kind="stable"):
        at, t = cells[i]
        if any(abs(c[1] - t) < .25 and abs(c[0] - at) < .6 for c in drawn): continue
        drawn.append(cells[i]); out.append(T[i])
        if len(out) == k: break
    return .5 * sum(out)
print(f"{v} front, {len(plans)} plans, truth left out; {len(cells)} half-metre pieces, {100 * T.mean():.1f} % on a true facing wall")
for name, s in (("vote, no radar", V0), ("vote weighted by radar", Vw), ("radar echo alone", pct)): print(f"  {name:24s} right of 5 m drawn {right(s, 10):.1f} m, of 10 m drawn {right(s, 20):.1f} m")
print("  weight of radar against habit (0 = habit only), right m of 10 m drawn: " + ", ".join(f"{l:.2f}: {right((1 - l) * V0 + l * pct, 20):.1f}" for l in (0, .25, .5, .75, 1)))
for lo, hi in ((.2, .4), (.4, .6), (.6, .8), (.8, 1.01)):
    m = (Vw >= lo) & (Vw < hi); print(f"  pieces shown at {int(lo * 100)} to {min(int(hi * 100), 100)} %: {m.sum()}, of them real {100 * T[m].mean() if m.any() else 0:.0f} %")
print("  stop rule, largest change of any piece's share when 200 more plans are added: " + ", ".join(f"{n}: {np.abs(share(n + 200) - share(n)).max():.2f}" for n in (200, 400, 600, 800) if n + 200 <= len(plans)))
rw = lambda p: sum(.5 for c, k in zip(cells, T) if k and has(p, c))
k = np.argsort(-F); print(f"  truth: fit {fit(true, S):.2f} dB, best sampled {F.max():.2f} dB; true facing pieces {.5 * T.sum():.1f} m; best plan holds {rw(plans[k[0]]):.1f} m, ten best median {np.median([rw(plans[i]) for i in k[:10]]):.1f} m, any plan median {np.median([rw(p) for p in plans]):.1f} m")
rng = np.random.default_rng(7); cur = [list(q) for q in true]; best = fit(cur, S); start = best; t1 = time.time(); steps = 0
while time.time() - t1 < 20 and steps < 3000:
    steps += 1; new = [list(q) for q in cur]; i = rng.integers(len(new)); r = rng.integers(3)
    if r == 0: new[i][1] += rng.choice([-.5, -.25, .25, .5])
    elif r == 1 and len(new) > 3: del new[i]
    else: a = "x"; L = rng.uniform(3, 6); p = rng.uniform(0, 15 - L); new.append([a, rng.uniform(1.5, Dp - 1.5), p, p + L, []])
    f = fit(new, S)
    if f > best: cur, best = new, f
print(f"  random-move search from the true plan, {steps} moves: fit {start:.2f} -> {best:.2f} dB, true facing pieces kept {rw(cur):.1f} of {rw(true):.1f} m, walls {len(true)} -> {len(cur)}")
