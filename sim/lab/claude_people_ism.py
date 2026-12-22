"""People heard with a second, strong and narrow radio: 2400 to 2480 MHz (11 tones, 8 MHz apart), 25 mW radiated, in place of 1 microwatt from 1.6 to 4.8 GHz. Simulated.
Same detector, bodies, places and paths as people_v4_sum.py; only the tones and the power change. GAIN = dB above 1 microwatt: 44 = the full 25 mW with a perfect radio, 30 and 20 = the same radio with a leftover of its own that eats the rest.
Not in it: walls that let 2.4 GHz through more easily than 3.2 GHz (the paths hold one value for all tones), wind, a moving radio, other senders in the band.
Usage: GAIN=30 and the variables of people_v4_sum.py, then: python claude_people_ism.py"""
import os, runpy, numpy as np, walk as W, oneside as O
W.FREQS = np.arange(2.400e9, 2.4805e9, 8e6); O.P_INST = 1e-6 * 10 ** (float(os.environ.get("GAIN", 44)) / 10)
print("tones", len(W.FREQS), W.FREQS[0] / 1e6, W.FREQS[-1] / 1e6, "MHz, power", O.P_INST, "W"); D = os.path.dirname(os.path.abspath(__file__))
import people_around as PA; assert len(PA.F) == len(W.FREQS), "the detector took the old tones"
runpy.run_path(next(p for p in (os.path.join(q, "people_v4_sum.py") for q in [D] + os.environ.get("PYTHONPATH", "").split(":")) if os.path.exists(p)), run_name="__main__")
