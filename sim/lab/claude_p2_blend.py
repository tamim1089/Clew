"""P2: how good must the screen be? Simulated scans at 1.0 m with the yard (none) and without it (noext), blended: H = noext + drop * (none - noext). drop is what the screen leaves of the yard, in dB, the same for every tone and yard object.
own = echo of the screen itself against everything it sees, delayed by the way from the antennas to the house, back to the screen (8 cm behind them) and out again. That makes a false wall 1.08 m deep and a weak copy of the inside.
Same scorer and noise as claude_p1_score4.py. Usage: PAIRS=west python claude_p2_blend.py <drop dB>:<own dB> ...   (99 = none left)"""
import os, sys, tempfile
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, neon_hood_reconstruct as H
D = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; T = tempfile.mkdtemp()
def blend(s, kind):
    dr, ow = map(float, kind.split(":")); a, b = np.load(D % (s, "none")), np.load(D % (s, "noext")); f = b["freqs"]; q = {k: b[k] for k in b.files}
    h = b["H_hollow"] + (10 ** (-dr / 20) if dr < 99 else 0) * (a["H_hollow"] - b["H_hollow"]); q["H_hollow"] = h * (1 + (10 ** (-ow / 20) if ow < 99 else 0) * np.exp(-2j * np.pi * f * 2 * (float(b["dist"]) + .08) / 299792458.)[None])
    p = f"{T}/raw_hollow_G502_{s}_blend.npz"; np.savez(p, **q); _, x, d, M, _ = H.focus_side_fullband(p, "G502", s); os.remove(p); return x, d, M
if __name__ == "__main__":
    for k in sys.argv[1:]: S4.score(blend, k)
