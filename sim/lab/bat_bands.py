"""Bat: which legal band hears a sitting person behind the outer wall and one inner wall? Calculated on the drawn blocks of G501 to G508; nothing measured.
Assumed: antennas with the same 6 dBi gain in every band (so they grow with wavelength), body echo the same in every band, chest 3 mm end to end, receiver noise figure 6 dB in every band,
the unit 1 m out, still wall echo -54 dB at 2.44 GHz (Claude P6), still echo at the person's distance 30 to 36 dB under it only where the range cell is under 2 m.
Then aperture (wavelength squared) and breathing phase (1 / wavelength squared) cancel for the person, and aperture and shake phase cancel for the still echo.
Usage: PYTHONPATH=sim:sim/lab python sim/lab/bat_bands.py [villa ...]"""
import os, sys
os.environ.update(HARD="1", VILLA="G502"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, hollow, block_shape as B, villa as V
C = 299792458.0; damp = float(V.HARD_INFO.get("damp_db", 0.0)); BINS = 10*np.log10(.45*120); N0 = 10*np.log10(1.38e-23*290*10**.6/(1e-6*10**.6*120))
#        name, lowest, highest Hz, e.i.r.p. W, share of time
BANDS = (("433 MHz, 10 mW e.r.p. 10 %", 433.05e6, 434.79e6, 16.4e-3, .1), ("865-868 MHz, 25 mW e.r.p. 1 %", 865e6, 868e6, 41e-3, .01),
         ("869.4-869.65 MHz, 500 mW e.r.p. 10 %", 869.4e6, 869.65e6, .82, .1), ("2400-2483.5 MHz, 25 mW e.i.r.p.", 2400e6, 2483.5e6, 25e-3, 1.), ("5725-5875 MHz, 25 mW e.i.r.p.", 5725e6, 5875e6, 25e-3, 1.))
def solve(L, per, fs, N=6):
    v = np.array([B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, per, 0.0, N=N) for f in fs]); return v[:, 0], v[:, 1]
pw = lambda z: 10*np.log10(np.mean(np.abs(z)**2))
villas = sys.argv[1:] or [f"G50{i}" for i in range(1, 9)]
res = {b[0]: [] for b in BANDS}
for v in villas:
    W = {}
    for kind in ("out", "in"):
        L, p = hollow.draw(kind, v, damp if kind == "out" else 0.0); per = p["period"]
        W[kind] = dict(ref=pw(solve(L, per, np.linspace(1.6e9, 4.8e9, 65))[1]), R244=pw(solve(L, per, np.linspace(2.4e9, 2.4835e9, 7))[0]))
        for n, lo, hi, *_ in BANDS:
            R, T = solve(L, per, np.linspace(lo, hi, 7)); W[kind][n] = (pw(R), pw(T))
    for n, lo, hi, eirp, duty in BANDS:
        wall = 2*(W["out"][n][1] + W["in"][n][1]); rel = wall - 2*(W["out"]["ref"] + W["in"]["ref"]); P = 10*np.log10(eirp*duty/1e-6); cell = C/(2*(hi-lo)); fc = (lo+hi)/2
        out_still = -54 + 20*np.log10(2.44e9/fc) + W["out"][n][0] - W["out"]["R244"]; need = {}
        for goal, short in (("half", 13.6), ("9in10", 22.2)):
            row = []
            for under in ((30, 36) if cell < 2 else (0, 0)):
                for mm in (.1, .01):
                    r = out_still - under + 20*np.log10(4*np.pi*mm*1e-3/(C/fc)) - BINS
                    room = 10**((N0 + rel - short)/10) - 10**((N0 - P)/10)
                    row.append(r - 10*np.log10(room) if room > 0 else np.nan)
            need[goal] = row
        res[n].append((-wall, P + rel, need, P, cell, out_still))
def f(a): return "cannot (noise)" if np.all(np.isnan(a)) else f"{np.nanmedian(a):.0f}"
for n, lo, hi, eirp, duty in BANDS:
    x = res[n]; wall = [q[0] for q in x]; gn = [q[1] for q in x]; lam = C/((lo+hi)/2); beta = 4*np.pi*1.5e-3/lam
    print(f"{n}\n  walls both ways {np.median(wall):.0f} dB (range {min(wall):.0f} to {max(wall):.0f}); wavelength {100*lam:.1f} cm, chest swing {beta:.3f} rad; energy in 120 s {eirp*duty*120:.3g} J, {x[0][3]:+.0f} dB on today")
    print(f"  noise only gain over today {np.median(gn):+.0f} dB (range {min(gn):+.0f} to {max(gn):+.0f}); villas of {len(x)} with 13.6 dB: {sum(g >= 13.6 for g in gn)}, with 22.2 dB: {sum(g >= 22.2 for g in gn)}; range cell {x[0][4]:.1f} m; still echo {np.median([q[5] for q in x]):.0f} dB")
    for goal in ("half", "9in10"):
        for j, mm in ((0, .1), (1, .01)):
            vals = [np.nanmean([q[2][goal][j], q[2][goal][j+2]]) if not np.isnan(q[2][goal][j]) else np.nan for q in x]
            ok = [a for a in vals if not np.isnan(a)]
            print(f"    {goal}, shake {mm} mm: remove {np.median(ok) if ok else float('nan'):.0f} dB of it (middle of {len(ok)} villas where power is enough; range {min(ok) if ok else 0:.0f} to {max(ok) if ok else 0:.0f})")
if len(villas) == 8:
    L, p = hollow.draw("in", "G502", 0.0)
    for N in (6, 10): print(f"check, G502 inner wall at 5.8 GHz with {N} orders: {pw(solve(L, p['period'], np.linspace(5.725e9, 5.875e9, 7), N)[1]):.2f} dB one way")
