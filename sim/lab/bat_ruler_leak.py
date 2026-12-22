"""Bat: added after bat_ruler.py's run (not frozen beforehand): the same test with the sender's leak into the receiver made stronger, because the traced file has it only 4 dB over the wall. The leak does not move with the sway."""
import numpy as np
s = open("sim/lab/bat_ruler.py").read().split('if __name__ == "__main__":')[0]
assert s.count("+ L[c0]\n") == 1; s = s.replace("+ L[c0]\n", "+ L[c0] * LK\n"); exec(s)
for db in (0, 19, 30):
    LK = 10 ** (db / 20)
    for bname, band in (("1.6 to 4.8 GHz", (1.6e9, 4.8e9)), ("2.3 to 2.7 GHz", (2.3e9, 2.7e9)), ("2.40 to 2.48 GHz", (2.4e9, 2.48e9))):
        o = run(band, .005, "both")
        print(f"leak {db:2d} dB stronger | {bname:17s} 5 mm | " + " | ".join(f"{k} {np.median(v):.2f} ({np.quantile(v, .9):.2f}) {100 * np.mean(v > .5):.0f} %" for k, v in o.items()), flush=True)
