"""Bat: radar on a shaking platform 20 m outside the garden wall. MADE-UP DATA, one range cell, 3.2 GHz, one antenna. Person 27 m away (5 m inside) breathing.
The ruler: the outer wall face (gated 22.1 m) reads the platform's motion towards the house; a house corner at 19 degrees reads a second direction. Levels: claude_far_sums.py.
Ways tried: none; one ruler (move every look back by the wall's reading); two rulers (move back along the person's own direction); basis (fit out, for every direction, what a still thing would look like under the measured motion, then look at what is left).
Usage: python bat_shake.py"""
import os, sys, numpy as np
lam = 299792458 / 3.2e9; k = 4 * np.pi / lam; fs, T = 20, 120; n = fs * T; t = np.arange(n) / fs; f = np.fft.rfftfreq(n, 1 / fs); band = (f >= .15) & (f <= .5); wide = (f >= .1) & (f <= 2)
def slow(r, lo, hi, rms):
    X = (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))) * ((f >= lo) & (f < hi)); x = np.fft.irfft(X, n); return x * rms / x.std()
# motion of the antenna, x along the house, y towards it, m rms. Man: body sway 2.5 to 8 mm (Santos and Duarte 2016, as in our people code) plus hand. Drone: DJI RTK hover +-10 cm (maker's spec), taken as 4 cm rms.
SHAKE = dict(tripod=lambda r: (np.zeros(n), np.zeros(n)),
             man=lambda r: tuple(slow(r, .02, 1, .006) + slow(r, 1, 8, .001) for _ in "xy"),
             drone=lambda r: tuple(slow(r, .02, 1, .04) + slow(r, 1, 8, .003) for _ in "xy"))
# person over noise in 120 s, dB (claude_far_sums); ruler noise per look, m: wall face about 48 dB a look at 1 microwatt, corner taken 20 dB weaker
RADIO = {"1 uW": 17, "25 mW": 63, "1 W": 77}
def u(th): return np.sin(th), np.cos(th)
phi = np.radians(19)
TRIAL = {}
def trial(r, plat, S0, person=True, clutter_db=20., ncl=6, bounce=False, dz_on=False, corner_db=-20., sync=0., rerr=0., aerr=0.):
    dx, dy = SHAKE[plat](r); thp = np.radians(r.uniform(-10, 10)); br = .0025 * np.sin(2 * np.pi * r.uniform(.2, .33) * t + r.uniform(0, 6.3))
    disp = lambda th: dx * np.sin(th) + dy * np.cos(th)
    y = np.zeros(n, complex)
    if person: y += np.exp(-1j * k * (disp(thp) + br) + 1j * r.uniform(0, 6.3))
    dz = SHAKE[plat](r)[0] if dz_on else 0 * t
    for th in np.radians(r.uniform(-35, 35, ncl)):
        d = disp(th)
        if bounce: d = .5 * (d + disp(np.radians(r.uniform(-70, 70))))          # out one way, back another
        if dz_on: el = np.radians(r.uniform(-8, 8)); d = d * np.cos(el) + dz * np.sin(el)
        y += 10 ** (clutter_db / 20) / np.sqrt(ncl) * np.exp(-1j * k * d + 1j * r.uniform(0, 6.3))
    sig = np.sqrt(n / 10 ** (S0 / 10)); y += sig / np.sqrt(2) * (r.standard_normal(n) + 1j * r.standard_normal(n))
    snr = 10 ** ((48 + S0 - 17) / 10); ry = dy + r.standard_normal(n) / np.sqrt(2 * snr) / k; rc = disp(phi) + r.standard_normal(n) / np.sqrt(2 * snr * 10 ** (corner_db / 10)) / k
    mx = (rc - ry * np.cos(phi)) / np.sin(phi)
    if aerr: mx = (disp(phi + np.radians(aerr)) - ry * np.cos(phi)) / np.sin(phi) + (mx - (rc - ry * np.cos(phi)) / np.sin(phi))
    if rerr: mx = mx + slow(r, .02, 3, rerr); ry = ry + slow(r, .02, 3, rerr)
    if sync: y = y * np.exp(1j * slow(r, .02, 2, sync))
    TRIAL['mz'] = dz + r.standard_normal(n) / np.sqrt(2 * snr / 100) / k          # third ruler: a level edge (roof line, ground) reads up and down
    return y, thp, ry, mx, (dx, dy)
def stat(z):
    P = np.abs(np.fft.fft((z - z.mean()) * np.hanning(n))) ** 2; Pm = P[:len(f)] + P[-np.arange(len(f))]          # both signs of each frequency
    return Pm[band].max() / np.median(Pm[wide])
def clean(y, thp, ry, mx, how):
    if how == "none": return y
    if how == "one ruler": return y * np.exp(1j * k * ry)
    back = np.exp(1j * k * (mx * np.sin(thp) + ry * np.cos(thp)))
    if how == "two rulers": return y * back
    vec = [(np.sin(th), np.cos(th)) for th in np.radians(np.linspace(-50, 50, 101))]
    if how == "basis+": vec = [(a, b) for a in np.linspace(-.8, .8, 25) for b in np.linspace(.3, 1, 11)]          # also every out-one-way-back-another path
    if how == "three rulers": A = np.stack([np.exp(-1j * k * ((mx * np.sin(th) + ry * np.cos(th)) * np.cos(el) + TRIAL["mz"] * np.sin(el))) for th in np.radians(np.linspace(-50, 50, 51)) for el in np.radians(np.linspace(-12, 12, 9))], 1)
    else: A = np.stack([np.exp(-1j * k * (mx * a + ry * b)) for a, b in vec], 1)
    U, s, _ = np.linalg.svd(A, full_matrices=False); U = U[:, s > 1e-3 * s[0]]; return (y - U @ (U.conj().T @ y)) * back

def rate(plat, S0, how, m=40, **kw):
    r = np.random.default_rng(1); thr = np.quantile([stat(clean(*trial(r, plat, S0, person=False, **kw)[:4], how)) for _ in range(m)], .95)
    r = np.random.default_rng(2); return 100 * np.mean([stat(clean(*trial(r, plat, S0, **kw)[:4], how)) > thr for _ in range(m)])
if os.environ.get("ATTACK"):
    CASES = [("as first run", {}), ("still things 40 dB over him", dict(clutter_db=40.)), ("still things 50 dB over him", dict(clutter_db=50.)),
             ("20 still directions", dict(ncl=20)), ("half bounce paths", dict(bounce=True)), ("platform also moves up and down", dict(dz_on=True)),
             ("corner echo 40 dB under the wall", dict(corner_db=-40.)), ("corner 60 dB under the wall", dict(corner_db=-60.)),
             ("two clocks drift 0.01 rad", dict(sync=.01)), ("two clocks drift 0.1 rad", dict(sync=.1)),
             ("ruler wrong by 0.1 mm", dict(rerr=.0001)), ("ruler wrong by 0.5 mm", dict(rerr=.0005)), ("ruler wrong by 2 mm", dict(rerr=.002)), ("corner angle wrong by 2 deg", dict(aerr=2.)),
             ("up and down, with a third ruler", dict(dz_on=True))]
    name, kw = CASES[int(os.environ["ATTACK"])]
    for plat in ("man", "drone"):
        for radio in ("25 mW", "1 W"):
            if "third" in name: print(f"{name:34s} {plat:5s} {radio:5s} three rulers {rate(plat, RADIO[radio], 'three rulers', **kw):3.0f} %", flush=True); continue
            print(f"{name:34s} {plat:5s} {radio:5s} basis {rate(plat, RADIO[radio], 'basis', **kw):3.0f} % | basis+ {rate(plat, RADIO[radio], 'basis+', **kw):3.0f} %", flush=True)
    sys.exit()
HOW = ("none", "one ruler", "two rulers", "basis")
for plat in SHAKE:
    for radio, S0 in RADIO.items():
        out = []
        for how in HOW:
            r = np.random.default_rng(1); empty = [stat(clean(*trial(r, plat, S0, person=False)[:4], how)) for _ in range(60)]; thr = np.quantile(empty, .95)
            r = np.random.default_rng(2); got = [stat(clean(*trial(r, plat, S0)[:4], how)) > thr for _ in range(60)]; out.append(f"{how} {100 * np.mean(got):3.0f} %")
        print(f"{plat:6s} {radio:6s} person found (5 % false): " + " | ".join(out), flush=True)
r = np.random.default_rng(3)
for plat in ("man", "drone"):
    for radio, S0 in RADIO.items():
        y, thp, ry, mx, (dx, dy) = trial(r, plat, S0)
        print(f"{plat} {radio}: shake left, mm rms: towards house {1000 * np.std(ry - dy):.3f}, along house {1000 * np.std(mx - dx):.3f} (before {1000 * dy.std():.0f} and {1000 * dx.std():.0f})")
