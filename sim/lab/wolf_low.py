"""Wolf: somebody moving inside, 0.5 to 1.5 GHz against 2.4 GHz, from 20 m. SIMULATED (card), nothing measured. Same one-way method as wolf_exact.py.
  python3 -u sim/lab/wolf_low.py       card, under 10 min: writes results/neon/wolf_people/low.txt as it goes
  python3 sim/lab/wolf_low.py dry      laptop: wall settings of G501 and G503 in both bands, and the report on made-up fields, no trace
Block walls: sim/walk.py keeps the conductivity fitted at 3.2 GHz whatever BAND says, so here each block wall group gets the conductivity at which the traced slab loses what
the hollow-block solver (sim/hollow.py) gives over the band's tones. Both bands the same way. Concrete, glass, doors: the tracer's own."""
import os, sys, time, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import wolf_exact as X
BANDS = {"0.5-1.5 GHz": (np.linspace(.5e9, 1.5e9, 13), 1.0e9, "0.5,1.5"), "2.4 GHz": (X.F.copy(), 3.2e9, "1.6,4.8")}          # tones, scene frequency of the tracer, BAND
WORK = f"{X.M.WORK}/low"; POWERS = (("1 microwatt", 1e-6), ("25 mW", .025)); NEED = 10.0


def use(band):
    X.F = X.M.F = BANDS[band][0]; X.M.FC = BANDS[band][1]


def slab_t2(sig, eps, t, f):
    n = np.sqrt(eps - 1j * sig / (2 * np.pi * f * 8.854e-12)); g = (1 - n) / (1 + n); d = 2 * np.pi * f * t * n / X.C0
    return abs((1 - g * g) * np.exp(-1j * d) / (1 - g * g * np.exp(-2j * d))) ** 2


def walls(V, villa, band):
    """Sets V.HB_SIG for the band; returns text with the one-way loss asked and got."""
    import hollow as H
    tones, fc, _ = BANDS[band]; out = []
    for g in ("bnd", "out", "in"):
        L, p = H.draw(g, villa, V.HARD_INFO.get("damp_db", 0.)); _, t = H.layers_many(L, tones, p["period"], [0.], 6); want = float(np.mean(np.abs(t[:, 0]) ** 2))
        thick = .2 if g != "in" else .1; eps = V.HB_EPS * V.EPSF.get(g, 1.0); lo, hi = 0.0, 3.0
        for _k in range(50):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if slab_t2(mid, eps, thick, fc) > want else (lo, mid)
        V.HB_SIG[g] = lo; out.append(f"{g} {-10 * np.log10(want):.1f}/{-10 * np.log10(slab_t2(lo, eps, thick, fc)):.1f}")
    return f"one-way wall loss dB asked/set ({band}, {villa}): " + ", ".join(out)


def piece(band, *rest):
    use(band); old = X.M.house
    def house(fl, seed):
        PP, stops = old(fl, seed); print(walls(PP.V, os.environ["VILLA"], band), flush=True); PP.W.BLOCK_SLOPE = 0.0; return PP, stops
    X.M.house = house; X.piece(*rest)


def run(band, villa, seed, say):
    out = f"{WORK}/{BANDS[band][2].replace(',', '_')}_{villa}_{seed}.npz"; log = out + ".log"; t0 = time.time()
    env = dict(os.environ, **X.BIG, **X.CUTS[0][1], WOLF_VILLA=villa, BAND=BANDS[band][2])
    r = subprocess.run([sys.executable, "-u", "-W", "ignore", __file__, "piece", band, "0", str(seed), "1,4", "2.3,4.5", str(X.SPOTS[0]), out], env=env, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    if r.returncode or not os.path.exists(out): say(f"{band} {villa} seed {seed} FAILED: " + " / ".join(open(log).read().strip().splitlines()[-3:])[-300:]); return None
    if seed == 42: say(next((q for q in open(log).read().splitlines() if q.startswith("one-way wall")), "wall line missing"))
    say(f"{band} {villa} seed {seed} traced, {time.time() - t0:.0f} s"); return np.load(out)


def secs(db, watts):
    """Listening time for NEED dB over noise, from the value at 1 microwatt and 10 s."""
    return 10 * 10 ** ((NEED - db) / 10) * 1e-6 / watts


def show(t):
    return "never (no path)" if t > 1e20 else f"{t:.2g} s" if t < 600 else f"{t / 60:.0f} min" if t < 36000 else f"{t / 3600:.0f} h"


def report(band, villa, A, B, say):
    use(band); share, mid = X.gate(A["G"], B["G"]); ok = share >= .95; got = []
    say(f"{band} {villa} GATE (noise-free, no power or time in it): {share:.2f} of tones within 1 dB between seeds (need 0.95): {'PASS' if ok else 'FAIL, not counted'}")
    for spot in range(len(A["P"])):
        both = np.minimum(X.snr(A["G"], spot), X.snr(B["G"], spot))[:3]; best = both.max(1); x, y = A["P"][spot]
        for c, nm in enumerate(("walking", "one 5 cm shift", "breathing")):
            say(f"{band} {villa} spot ({x:.1f}, {y:.1f}) {nm}: " + "; ".join(f"{pn} needs {show(secs(best[c], w))}" for pn, w in POWERS) + " (best of 4 antenna positions, 10 dB over noise, one antenna pair)")
        got.append(best)
    return got if ok else []


def summary(res, say):
    for band, rows in res.items():
        if not rows: say(f"{band}: no house passed the gate"); continue
        b = np.array(rows)
        for c, nm in enumerate(("walking", "one 5 cm shift", "breathing")):
            for pn, w in POWERS:
                t = secs(b[:, c], w); say(f"SUM {band}, {pn}, {nm}: {int((t <= 10).sum())} of {len(t)} spots within 10 s, {int((t <= 480).sum())} within 8 min; middle spot needs {show(np.median(t))}, worst {show(t.max())}")


def head(say):
    say("The 2.4 GHz strength test was run at 25 mW and 8 minutes per place. SIMULATED, G501 and G503 ground floor (seen houses), two places 20 m outside the garden wall, antennas 2.3 and 4.5 m.")
    say("Times are a noise sum only: they assume the whole listening time adds up (a walking person does not stay put), and have no wall echo, shake, other transmitter or false mark. Listening at all 4 antenna positions takes 4 times as long; 16 antenna pairs would take a quarter.")
    say("Body -11 dBsm: sourced at 2.4 GHz only as one person (Piuzzi in Cavagnaro 2015), ASSUMED at 1 GHz. Same antenna gain in both bands, -14 dB antenna term, 6 dB noise figure. 25 mW at 0.5 to 1.5 GHz is not licence-free.")


def main():
    os.makedirs(WORK, exist_ok=True); log = open(f"{X.M.WORK}/low.txt", "w"); t0 = time.time(); last = 100.0
    def say(x): print(x, flush=True); log.write(x + "\n"); log.flush()
    head(say); res = {b: [] for b in BANDS}
    for villa in ("G501", "G503"):
        for band in BANDS:
            got = []
            for seed in (42, 43):
                if time.time() - t0 + last > 570: say(f"NOT DONE for time: {band} {villa} seed {seed}"); break
                t1 = time.time(); got.append(run(band, villa, seed, say)); last = time.time() - t1
            if len(got) == 2 and all(q is not None for q in got): res[band] += report(band, villa, *got, say)
    summary(res, say); say(f"done in {time.time() - t0:.0f} s")


def dry():
    for villa in ("G501", "G503"):
        for band in BANDS:
            code = f"import sys; sys.path[:0]=['sim','sim/lab']; import wolf_low as L, villa as V; print(L.walls(V, {villa!r}, {band!r}))"
            print(subprocess.run([sys.executable, "-W", "ignore", "-c", code], env=dict(os.environ, VILLA=villa, HARD="1"), capture_output=True, text=True, check=True).stdout.strip())
    rng = np.random.default_rng(1); q = dict(G=(rng.standard_normal((4, 30, len(X.MOVES), 13)) * (1 + 0j)) * 1e-6, P=np.zeros((3, 2))); res = {}
    head(print)
    for band in BANDS: res[band] = report(band, "made-up", q, q, lambda s: None)
    summary(res, print)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "piece": piece(*sys.argv[2:])
    elif mode == "dry": dry()
    else: main()
