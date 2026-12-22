"""Bat: frozen rule "breathes AND shifts in 16 minutes" (docs/debate/agents/bat/shift_rule.md). Calculated: bat_movers_card's motion tables, one antenna pair, one tone 3.2 GHz, straight path, noise as bat_machine.py.
Usage: python bat_shift.py            the calculation
       python bat_shift.py score slow.npz   false shifts on the card run's echoes"""
import os, sys, numpy as np
FS = 4
def shift(x, block, side):
    m = block * FS; k = len(x) // m; b = x[:k * m].reshape(k, m); level = b.mean(1); wob = np.median(np.sqrt((np.abs(b - level[:, None]) ** 2).mean(1)))
    D = max(abs(level[i:i + side].mean() - level[max(0, i - side):i].mean()) for i in range(1, k)); return D / (wob + 1e-30)
if len(sys.argv) > 1:
    z = np.load(sys.argv[2]); B = z["B"]
    for name in [q for q in z.files if q + "_scale" in z.files]:
        c = (z[name][..., 0] + 1j * z[name][..., 1]) * z[name + "_scale"]; hit = []          # [place, pattern, pair, cell]
        for pl in c:
            for p in range(2):
                e = (np.abs(pl[:, p]) ** 2).sum(0)
                if e.max() > 0: hit.append(shift(B.T @ pl[:, p, int(e.argmax())], 20, 2) > .5)
        if hit: print(f"{name:15s} false shift in {100 * np.mean(hit):3.0f} % of {len(hit)} place records")
    sys.exit()
os.environ["T"] = "960"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bat_movers_card as M
n, t, k = M.n, M.t, 2 * np.pi * 3.2e9 / M.C0; u = np.array([0., -1, 0])
pts = dict(s0_90=np.zeros((1, 3))); pts.update({q: np.zeros((1, 3)) for q in ("ceil", "stand", "curt", "dog", "cat", "plant")}); pts["dogw"] = np.array([[x, 0., 0.] for x in (-1., 0, 1)])
def thing(parts): return sum(p["M"] @ (10 ** (p["db"] / 20) * np.exp(1j * k * (2 * p["off"] @ u + 2 * p["q"]))) for p in parts)
def person(r, rate):
    q = M.breathing(r, .0031, r.uniform(.2, .33)); d = np.zeros(n); c = r.poisson(rate * M.T / 3600)
    for t0 in r.uniform(0, M.T, c): a = np.clip((t - t0) / r.uniform(1, 2), 0, 1); d += r.choice([-1, 1]) * r.uniform(.03, .15) * (.5 - .5 * np.cos(np.pi * a))
    return 10 ** (-11 / 20) * np.exp(1j * (k * 2 * (q + d) + r.uniform(0, 6.3))), c
def sigma(S):          # a 3.1 mm breathing sine stands S dB over the noise after 120 s
    w = np.hanning(120 * FS); return 10 ** (-11 / 20) * k * .0031 * w.sum() / 2 / 10 ** (S / 20) / np.sqrt(2 * (w ** 2).sum())
cases = [(q, None) for q in ("dog_asleep", "dog_walk")] if os.environ.get("DOGS") else [("sitter, 10 shifts an hour", 10), ("sleeper, 7 an hour", 7), ("sleeper, 3 an hour", 3), ("still person", 0)] + [(q, None) for q in ("swing_fan", "ceiling_fan", "curtain", "plant")]
for name, rate in cases:
    r = np.random.default_rng(41); hit, shifted = [], []
    for _ in range(300):
        if rate is not None: x, c = person(r, rate); shifted.append(c > 0)
        elif name == "dog_asleep": x = 10 ** (-11 / 20) * np.exp(1j * k * 2 * M.breathing(r, .008, r.uniform(.2, .45)))          # mover() keeps only 240 states, too few for 16 minutes
        else: x = thing(M.mover(name, r, pts))
        s = sigma(r.uniform(12, 30)); x = x + s * (r.standard_normal(n) + 1j * r.standard_normal(n)); hit.append(shift(x, 60, 3) > .5)
    hit = np.array(hit); extra = "" if rate is None else f"; shifted at all {100 * np.mean(shifted):3.0f} %"
    print(f"{name:28s} passes as shifting {100 * hit.mean():3.0f} %{extra}")
