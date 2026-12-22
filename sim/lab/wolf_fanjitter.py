"""Wolf combo: a breathing person (0.23 Hz) and a fan in the same cell, 120 s at 4 looks a second. Fan: blade line at 12.5 Hz and shaft line at 4.17 Hz (250 rpm, 3 blades), amplitude set against the person's moving part. Regular looks against looks at random moments inside each 0.25 s slot. Calculated, no noise, no radar model."""
import numpy as np
rng = np.random.default_rng(1); N = 480; f = np.arange(.08, .75, 1 / 240)
for fan_db in (0, 10, 20):
    for jit in (False, True):
        ratio = []
        for trial in range(200):
            t = np.arange(N) * .25 + (rng.uniform(0, .25, N) if jit else 0); br = .23 + rng.uniform(-.03, .03)
            a = np.exp(1j * .5 * np.sin(2 * np.pi * br * t + rng.uniform(0, 6.3))); a -= a.mean(); ap = np.sqrt((np.abs(a) ** 2).mean())
            A = ap * 10 ** (fan_db / 20); fan = A * (np.exp(1j * (2 * np.pi * 12.5 * t + rng.uniform(0, 6.3))) + np.exp(1j * (2 * np.pi * (25 / 6) * t + rng.uniform(0, 6.3)))) / np.sqrt(2)
            E = np.exp(-2j * np.pi * np.outer(f, t)); E2 = np.exp(2j * np.pi * np.outer(f, t)); P = lambda x: np.abs(E @ x) ** 2 + np.abs(E2 @ x) ** 2
            p = P(a - a.mean()); q = P(fan - fan.mean()); ratio.append(10 * np.log10(p.max() / q.max()))
        print(f"fan {fan_db:2d} dB over the person, {'random moments' if jit else 'regular looks '}: person's line over the fan's strongest in the breathing band, middle {np.median(ratio):6.1f} dB, 1 in 10 worst {np.quantile(ratio, .1):6.1f} dB")
# second route: with a look time spread evenly over 0.25 s a line at f keeps |sinc(0.25 f)|^2 of itself as a line, the rest becomes a flat floor of 1/N per bin
for fr in (4.17, 12.5): print(f"line at {fr} Hz: left as a line {20*np.log10(abs(np.sinc(.25*fr))):.0f} dB, flat floor {-10*np.log10(N):.0f} dB per bin")
