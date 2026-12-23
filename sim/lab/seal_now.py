"""Seal, run-now tests. `seal_now.py sums` for P9.3.19 and P9.5.10; `pane` for P9.2.15 and P9.2.16; `seal_now.py tones FILE MODE` for P8.9.5 (MODE full, plain, aligned). Nothing is written to disk."""
import sys, numpy as np
db = lambda x: 10 * np.log10(x)

def sums():
    # P9.3.19. All levels assumed: source dB SPL at 1 m, person 3 m from source and 3 m from the opening, echo area 0.5 m2, mass law for a 4 mm pane (10 kg/m2)
    for name, src, noise, secs in (("middle case", 45, 35, 60), ("best case", 60, 25, 600)):
        person = src - 20 * np.log10(3); back = person + db(.5 / (4 * np.pi * 9))
        for f in (125, 500, 1000):
            for opening, area, R in (("closed 4 mm pane 1.5 m2", 1.5, 20 * np.log10(10 * f) - 47), ("open gap 5 cm by 1 m", .05, 0.)):
                out = db(area) - R - db(2 * np.pi * 22 ** 2); echo = back + out; direct = person + out
                gain = db(100 * secs)   # 100 Hz of usable band
                print(f"{name} {f} Hz {opening}: echo at 22 m {echo:.0f} dB, night noise {noise}, after {secs} s {echo - noise + gain:.0f} dB; echo under direct {direct - echo:.0f} dB")
    # P9.5.10. Upper bound of the change of a two-point ground resistance R when something of impedance Z lies across two points: R / Z (reciprocity, foot voltage at most the full voltage)
    R = 500.
    for f in (100, 1000):
        Z = 1 / (2 * np.pi * f * 50e-12)   # two shoe soles of 100 pF in series
        print(f"shoes, {f} Hz: person {Z / 1e6:.1f} Mohm, change at most {100 * R / Z:.4f} %")
    print(f"control, bare wet feet 3000 ohm: change at most {100 * R / 3000:.0f} %")

def pane():
    # P9.2.15 and P9.2.16: mass law R = 20 log10(m f) - 47 dB, crossed twice (in and out). m assumed: block wall 250 kg/m2, 4 mm glass 10 kg/m2
    for f in (50, 125, 500, 1000):
        a, b = (2 * (20 * np.log10(m * f) - 47) for m in (250, 10))
        print(f"{f} Hz: echo under direct sound, block {a:.0f} dB, closed 4 mm pane {b:.0f} dB")

def tones(f, mode):
    load = np.load
    class Z(dict):
        files = property(lambda s: list(s))
    def patched(p, *a, **k):
        q = load(p, *a, **k)
        if not str(p).endswith("_aim.npz"): return q
        z = Z({n: q[n] for n in q.files}); H = z["H_hollow"].copy(); fr = z["freqs"]
        if mode not in ("full", "half"):
            tau = 0.
            if mode == "aligned":   # turn by the path to the house middle, 6 m behind the face, before filling
                tx, rx = z["tx"].astype(float), z["rx"].astype(float); tau = (np.sqrt(((rx - tx) ** 2)[:, [0, 2]].sum(1) + (2 * float(z["dist"])) ** 2) + 12.)[:, None] / 299792458.
            turn = np.exp(2j * np.pi * fr * tau); G = H * turn
            G[:, 1:-1:2] = (G[:, :-2:2] + G[:, 2::2]) / 2
            H = (G / turn).astype(np.complex64)
        z["H_hollow"] = H
        if mode == "half":   # keep every second place in each row of places (same heights, same sender to receiver offset)
            tx, rx = z["tx"].astype(float), z["rx"].astype(float); ax = int(np.argmax(np.ptp((tx + rx)[:, :2], 0))); groups = {}
            for i in range(len(tx)): groups.setdefault((round(tx[i, 2], 2), round(rx[i, 2], 2), *np.round(rx[i, :2] - tx[i, :2], 2)), []).append(i)
            keep = sorted(j for g in groups.values() for j in sorted(g, key=lambda i: tx[i, ax])[::2])
            print("places", len(tx), "->", len(keep), "rows", len(groups))
            for n in ("H_hollow", "tx", "rx"): z[n] = z[n][keep]
        return z
    np.load = patched
    sys.path[:0] = ["sim", "sim/lab"]
    import crane_far_v4 as v4
    import io; v4.V.open = lambda p, m='r', *a, **k: io.StringIO() if 'w' in m else open(p, m, *a, **k)   # the scorer's main() writes far_lines_*.json, which other tests read: keep it off the disk
    v4.V.main([f])
    for w, d, n in v4.BOTH: print(f"wrong {(w - n) / (d - n) if d - n else 0:.2f} of {(d - n) * .1:.1f} m")

if sys.argv[1] == "sums": sums()
elif sys.argv[1] == "pane": pane()
else: tones(sys.argv[2], sys.argv[3])
