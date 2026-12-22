"""Owl: what does irregular breathing cost, and what does a longer stay buy? The traced bodies and my detector both take breathing as one
steady sine. Resting breathing changes from breath to breath (rate CV about 21 %, Tobin 1988, J Appl Physiol 65:309, abstract).
One pixel, breathing only (no sway: a lying person), the same echo in every window, the detector's own rule and its own level for each case.
Printed: echo energy needed to be found half the time, in dB, against steady breath in one 120 s window at each place.
Usage, from the repo root: python sim/lab/people_owl_breath.py docs/debate/agents/people/geo"""
import sys
import numpy as np
sys.path.insert(0, "sim/lab")
import people_owl_still as M

T, N, K, n = 120, 1500, M.K_of(120), int(120 * M.FS)


def records(rng, places, windows, cv):
    """[places, windows, K, N] patterns of unit energy a window: N people, one unbroken breathing record a place"""
    dur, t = windows * T, np.arange(windows * n) / M.FS
    hz = rng.uniform(.2, .33, N) * (1 + .03 * rng.standard_normal(N))
    out = np.empty((places, windows, K, N), np.float32)
    for p in range(places):
        ncyc = int(dur) + 8
        per = (1 / hz)[:, None] * np.clip(1 + cv * rng.standard_normal((N, ncyc)), .4, 1.8)          # each breath its own length
        amp = np.clip(1 + (.33 if cv else 0) * rng.standard_normal((N, ncyc)), .3, 2)               # and its own depth
        start, shift = np.cumsum(per, 1) - per, rng.random(N) * per[:, 0]
        x = np.empty((N, len(t)))
        for i in range(N):
            k = np.searchsorted(start[i], t + shift[i], side="right") - 1
            x[i] = amp[i, k] * np.sin(2 * np.pi * (t + shift[i] - start[i, k]) / per[i, k])
        x /= np.sqrt((x ** 2).mean(1, keepdims=True))
        for w in range(windows):
            out[p, w] = M.pat(x[:, w * n:(w + 1) * n], K).T / np.sqrt(n)
    return out


def use_prior(cv):
    """the detector's expected shares, from steady breath (as it is) or from irregular breath; half slow noise as before"""
    M._W.pop(T, None); M._P.pop(T, None)
    if cv:
        rng, rows, t = np.random.default_rng(3), [], np.arange(n) / M.FS
        for f in M.RATES:
            b = np.empty((200, n))
            for i in range(200):
                per = (1 / f) * np.clip(1 + cv * rng.standard_normal(150), .4, 1.8)
                start = np.cumsum(per) - per
                s = rng.random() * per[0]
                k = np.searchsorted(start, t + s, side="right") - 1
                b[i] = np.sin(2 * np.pi * (t + s - start[k]) / per[k])
            p = 0
            for x in (b, M.slow(rng, 200, n)):
                x = x - x.mean(1, keepdims=True)
                x = x / np.linalg.norm(x, axis=1, keepdims=True)
                p = p + .5 * (M.pat(x, K) ** 2).mean(0)
            rows.append(p)
        M._P[T] = np.array(rows)


def found(sig, noise, e, level):
    L = 0
    for p in range(sig.shape[0]):
        for w in range(sig.shape[1]):
            L = L + M.mix(M.raw((np.sqrt(e) * sig[p, w] + noise[p, w]).astype(np.complex64), T))
    return float(np.mean(M.lse(L, 0) - np.log(len(M.RATES)) > level))


def need_db(sig, noise, level):
    lo, hi = -6.0, 36.0
    for _ in range(8):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if found(sig, noise, 10 ** (mid / 10), level) >= .5 else (mid, hi)
    return (lo + hi) / 2


# (label, places, 120 s windows a place)
for label, places, windows in (("2 min, 2 places", 2, 1), ("8 min, 4 places", 4, 2), ("16 min, 4 places", 4, 4), ("1 hour, 2 places", 2, 15)):
    rng = np.random.default_rng(places * 100 + windows)
    ph = np.exp(2j * np.pi * rng.random((places, 1, 1, N)))
    nz = M.noise(rng, K, places * windows * N).reshape(K, places, windows, N).transpose(1, 2, 0, 3)
    recs = {cv: records(rng, places, windows, cv) * ph for cv in (0, .2)}
    one = records(rng, places, 1, 0) * ph
    for prior in (0, .2):
        use_prior(prior)
        lv = {w: M.level_at(*M.null_samples([(T, list(range(places * w)), False)], (), 9000), 6.9e-8)[0] for w in {1, windows}}
        if not prior:
            ref = need_db(one, nz[:, :1], lv[1])
        row = " | ".join(f"breath CV {cv}: {need_db(recs[cv], nz, lv[windows]) - ref:+.1f} dB" for cv in recs)
        print(f"BREATH | {label:17s} | detector expects {'irregular' if prior else 'steady   '} breath | {row} | level {lv[windows]:.1f}", flush=True)
use_prior(0)
