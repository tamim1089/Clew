"""Bat: fan, curtain, fridge and officer against a breathing chest at 433.9 MHz. Point movers, free space, no walls, no noise. Calculated; every size of an object is an assumption, nothing measured."""
import os, sys
os.environ.update(HARD="1", VILLA="G502"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
lam = 3e8/433.9e6; A = np.array([0, -1., 1.5]); P0 = np.array([1., 3., 1.2]); T = 120.; rng = np.random.default_rng(1)
def echo(amp, pos): return amp*np.exp(-4j*np.pi*np.linalg.norm(pos - A, axis=-1)/lam)
def spec(y):
    w = np.hanning(len(y)); Y = np.fft.fft((y - y.mean())*w)/w.sum(); f = np.fft.fftfreq(len(y), T/len(y)); return f, np.abs(Y)
def band(y, lo=.1, hi=.6):
    f, Y = spec(y); m = (np.abs(f) >= lo) & (np.abs(f) <= hi); return Y[m].max()
def t_of(fs): return np.arange(int(T*fs))/fs
def chest(t): p = np.tile(P0, (len(t), 1)); p[:, 1] += .0015*np.sin(2*np.pi*.25*t); return echo(1.0, p)
def ceiling(rpm, jitter):
    def f(t):
        dt = t[1]-t[0]; w = np.cumsum(rng.standard_normal(len(t)))*np.sqrt(dt/T); speed = rpm/60*(1 + jitter*(w - w.mean())); th0 = 2*np.pi*np.cumsum(speed)*dt
        y = 0
        for b, a in enumerate((1.0, .9, 1.1)):
            th = th0 + 2*np.pi*b/3; pol = np.cos(th + np.pi/2)**2
            for r in (.2, .4, .6): y = y + echo(a/3*pol, np.stack([1. + r*np.cos(th), 3. + r*np.sin(th), np.full(len(t), 2.7)], 1))
        return y
    return f
def swing(t):
    th = np.radians(45)*np.sin(2*np.pi*t/10.0); return echo(1.0*np.ones(len(t)), np.stack([1. + .07*np.sin(th), 3. + .07*np.cos(th), np.full(len(t), 1.2)], 1))
def curtain(t):
    r = np.random.default_rng(5); n = len(t); q = np.fft.rfftfreq(n, T/n); x = np.fft.irfft(np.fft.rfft(r.standard_normal(n))*((q > .05) & (q < .4)), n); x = .02*x/x.std()
    p = np.tile([1., 3., 1.2], (n, 1)); p[:, 1] += x; return echo(10**(-9/20), p)
def fridge(t):
    p = np.tile([1., 3., 1.0], (len(t), 1)); p[:, 1] += 20e-6*np.sin(2*np.pi*48.3*t); return echo(10**(22/20), p)
for fs in (4, 128):
    ref = band(chest(t_of(fs)), .24, .26)
    print(f"looks {fs} a second: strongest line from 0.1 to 0.6 Hz, dB against the breathing line of a person at the same place")
    for rpm in (40, 60, 75, 90, 150, 225, 300, 350):
        print(f"  ceiling fan {rpm} rpm: " + ", ".join(f"speed wander {100*j:.0f} %: {20*np.log10(band(ceiling(rpm, j)(t_of(fs)))/ref):+.0f}" for j in (0, .01)))
    for n, fn in (("standing fan swinging every 10 s", swing), ("curtain in a draught, 2 cm", curtain), ("fridge casing 20 um at 48.3 Hz", fridge)):
        print(f"  {n}: {20*np.log10(band(fn(t_of(fs)))/ref):+.0f}")
t = t_of(128); f, Y = spec(ceiling(90, .01)(t)); r = band(chest(t), .24, .26)
print(f"ceiling fan 90 rpm, strongest line above 0.6 Hz: {20*np.log10(Y[np.abs(f) > .6].max()/r):+.0f} dB over the breathing line")
# officer behind the unit: straight back lobe (12 dB one way, measured antenna) against the bounce off our own front wall into the front lobe
import hollow, block_shape as B
for v in (f"G50{i}" for i in range(1, 9)):
    L, p = hollow.draw("out", v, 2.02); R = np.mean([abs(B.layers([(t_, [(w, e(x)) for w, e in c]) for t_, c in L], x, p["period"], 0.0, N=6)[0]) for x in (433.1e6, 433.9e6, 434.7e6)])
    for r_ in (20,):
        back = -24.0; bounce = 40*np.log10(R*1.0) - 40*np.log10((r_ + 2)/r_); tot = 10*np.log10(10**(back/10) + 10**(bounce/10))
        print(f"  {v}: front wall reflects {20*np.log10(R):.1f} dB; officer {r_} m back: rejection {-tot:.0f} dB in place of 24")
