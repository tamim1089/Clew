"""Bat: 1) how wide must the ruler sweep be (traced far file, leak 19 dB stronger than in the file, 5 mm sway); 2) does the depth ruler alone rescue a tripod or guyed pole (made-up data of bat_shake.py, sideways not measured). Usage: python bat_sweep.py ruler | pole"""
import sys, numpy as np
if sys.argv[1] == "ruler":
    s = open("sim/lab/bat_ruler.py").read().split('if __name__ == "__main__":')[0].replace("+ L[c0]\n", "+ L[c0] * LK\n"); exec(s)
    # several pieces: band given as a list of (lo, hi)
    def cut(Y, g, band):
        i = np.flatnonzero(np.any([(F >= a) & (F <= b) for a, b in band], axis=0)); w = np.zeros(401)
        for a, b in band:
            j = np.flatnonzero((F >= a) & (F <= b)); w[j] = np.hanning(len(j) + 2)[1:-1] if len(band) == 1 else 1
        return np.fft.fft(np.fft.ifft(Y * w, N) * g)[..., :401][..., i], F[i]
    LK = 10 ** (19 / 20); G = 1e9
    cases = [(f"{n} MHz from 2.40 GHz", [(2.4 * G, 2.4 * G + n * 1e6)]) for n in (80, 160, 240, 320, 400, 560)]
    cases += [("3 pieces of 56 MHz across 400 MHz", [(2.4 * G + k * 172e6, 2.456 * G + k * 172e6) for k in range(3)]), ("4 pieces across 800 MHz", [(2.4 * G + k * 248e6, 2.456 * G + k * 248e6) for k in range(4)])]
    for name, band in cases:
        o = run(band, .005, "both")["front"]; print(f"{name:36s} front wall ruler: error mm middle {np.median(o):.2f}, 1 in 10 over {np.quantile(o, .9):.2f}, places over 0.5 mm {100 * np.mean(o > .5):.0f} %", flush=True)
else:
    s = open("sim/lab/bat_shake.py").read().split("\ndef rate(")[0].split('HOW = ("none"')[0]; exec(s)
    print("path change per mm of sideways motion, there and back: " + ", ".join(f"{a} deg {2 * np.sin(np.radians(a)):.2f} mm (as depth {np.sin(np.radians(a)):.2f} mm)" for a in (5, 15, 30)))
    for rms in (.0005, .001, .002, .005):
        SHAKE["pole"] = lambda r, rms=rms: tuple(slow(r, .02, 1, rms) for _ in "xy")
        for S0 in (63,):
            out = []
            for how, known in (("one ruler", False), ("basis", False), ("basis", True)):
                def one(r, person):
                    y, thp, ry, mx, _ = trial(r, "pole", S0, person=person); return stat(clean(y, thp, ry, mx if known else 0 * mx, how))
                r = np.random.default_rng(1); thr = np.quantile([one(r, False) for _ in range(40)], .95); r = np.random.default_rng(2); out.append(100 * np.mean([one(r, True) > thr for _ in range(40)]))
            print(f"pole sway {1000 * rms:3.1f} mm rms each way, 25 mW: depth ruler and shift back {out[0]:3.0f} % | depth ruler and fit-out {out[1]:3.0f} % | both directions and fit-out {out[2]:3.0f} %", flush=True)
