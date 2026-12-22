"""Bat: a sitter's shifts heard beside a swinging fan. Each look minus the look one swing earlier; a short burst standing out of the record means someone moved. Calculated, same echo model and noise as bat_machine.py."""
import numpy as np, contextlib, io, re
src = open("sim/lab/bat_machine.py").read().split("def X(F)")[0]; exec(src)          # models only, not the run
def shifts(r, T):
    """Poisson, 10 an hour: the body settles 3 to 15 cm off over 1 to 2 s. Returns path change in m and the count."""
    t = np.arange(int(T * FS)) / FS; d = np.zeros(len(t)); n = r.poisson(10 * T / 3600)
    for t0 in r.uniform(0, T, n):
        u = np.clip((t - t0) / r.uniform(1, 2), 0, 1); d += r.choice([-1, 1]) * r.uniform(.03, .15) * (.5 - .5 * np.cos(np.pi * u))
    return d, n
def burst(x):
    lags = range(6 * FS, 16 * FS + 1); e = [np.mean(np.abs(x[L_:] - x[:-L_]) ** 2) for L_ in lags]
    # the swing period: the lag with the least left over (median over 5 s blocks, so a shift does not steer it)
    best = min(lags, key=lambda L_: np.median(blocks(np.abs(x[L_:] - x[:-L_]) ** 2)))
    b = blocks(np.abs(x[best:] - x[:-best]) ** 2); return b.max() / np.median(b)
def blocks(p): m = 2 * FS; k = len(p) // m; return p[:k * m].reshape(k, m).mean(1)
def draw(kind, T, r):
    sig = sigma(r.uniform(12, 30)); n = int(T * FS); x = 30 + sig * (r.standard_normal(n) + 1j * r.standard_normal(n)); moved = 0
    if "fan" in kind: x = x + fan(r, T) * np.exp(1j * r.uniform(0, 6.3))
    if "curtain" in kind: x = x + curtain(r, T) * np.exp(1j * r.uniform(0, 6.3))
    if "person" in kind:
        d, moved = shifts(r, T); x = x + person(r, T) * np.exp(-1j * K * d + 1j * r.uniform(0, 6.3))
    return x, moved
for T in (120, 480, 900):
    r = np.random.default_rng(5); cut = np.quantile([burst(draw("fan", T, r)[0]) for _ in range(150)], .95)
    print(f"--- {T // 60} minutes, cut {cut:.1f} times the usual left-over")
    for kind, seed in (("fan", 31), ("fan+person", 32), ("fan+curtain", 33), ("curtain", 34)):
        r = np.random.default_rng(seed); hit = []; mv = []
        for _ in range(150):
            x, m = draw(kind, T, r); hit.append(burst(x) > cut); mv.append(m)
        hit, mv = np.array(hit), np.array(mv)
        extra = f"; of those who shifted at least once {100 * hit[mv > 0].mean():.0f} %; shifted at all {100 * (mv > 0).mean():.0f} %" if "person" in kind else ""
        print(f"{kind:12s} said person {100 * hit.mean():5.1f} %{extra}")
