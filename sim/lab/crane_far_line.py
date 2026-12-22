"""Is a long line at one depth still there in another scan? Share of lanes with a depth peak within 0.25 m of it, and its level against the face. The wrap follows each file's own tone step. Simulated.
  ... crane_far_line.py 1.0 <file> [file]"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, crane_far_c as R
from scipy.ndimage import maximum_filter1d
d0 = float(sys.argv[1])
for f in sys.argv[2:]:
    q = R.load(f); A = q["Az"]; j = np.abs((q["deep"] - q["v"] if q["flip"] else q["v"]) - d0) <= .25
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); top = np.where(pk, A, -999.)[:, j].max(1); df = np.diff(np.load(f)["freqs"][:2])[0]
    print(f"{q['side']} {q['kind']}: repeats every {299792458. / (2 * df):.2f} m | at {d0:.2f} m: peak in {np.mean(top > -900):.0%} of lanes, over {R.C_LIMIT:.0f} dB in {np.mean(top > R.C_LIMIT):.0%}, median {np.median(top[top > -900]) if (top > -900).any() else float('nan'):.1f} dB")
