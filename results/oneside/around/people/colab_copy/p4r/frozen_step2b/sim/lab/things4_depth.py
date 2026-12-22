"""Depth of a found piece read directly where the scan at right angles must show it: at the corner nearest both radars, along the piece's own side. Practice, simulated. Usage: python things4_depth.py <store>"""
import sys
import numpy as np, things4 as T4
DX = .1


def read(C, f, least=6.0, floor=-57.0):
    """(depth m, contrast dB) or None. Tried at depths within 0.25 m of the corner, strongest taken."""
    s = f["side"]; best = None
    for q in C["M"]:
        if q == s or "back" not in (s, q): continue
        if s != "back": at, x, d = C["DEPTH"] - f["b"], (f["own"] if s == "west" else C["W"] - f["own"]), (1 if s == "west" else -1)              # the back scan walks along x
        else: at, x, d = (f["a"] if q == "west" else C["W"] - f["b"]), C["DEPTH"] - f["own"], -1                                                 # a side scan walks along y, the piece lies toward the street
        for e in np.arange(-.25, .26, .05):
            p = T4.level(C, q, at + e, T4.FOOT, .08); i = int(np.floor(x / DX)); n = len(p); idx = [i + d * k for k in range(-6, 34)]; r = np.array([p[k] if 0 <= k < n else -60. for k in idx]); r = np.convolve(np.r_[r[0], r, r[-1]], (.25, .5, .25), "valid"); top = np.median(r[7:10])
            if top < floor: continue
            j = 8
            while j < len(r) - 1 and (r[j + 1] >= top - 6 or (j < len(r) - 2 and r[j + 2] >= top - 6)): j += 1
            c = top - r[j + 2:j + 6].mean() if j + 2 < len(r) else 0; c0 = top - r[0:4].mean()
            if c >= least and c0 >= least and (best is None or top > best[2]): best = ((j - 6 + 1) * DX, float(min(c, c0)), float(top))
    return best


if __name__ == "__main__":
    CS = T4.load(sys.argv[1]); T = T4.table(CS.values())
    for least in (4., 6., 9., 12.):
        E = []; n = bad = 0
        for v, C in CS.items():
            for f in T4.faces(C, T):
                i = T4.owner(C, f)
                if i < 0 or C["truth"]["pieces"][i]["name"] == "stairs": bad += read(C, f, least) is not None; continue
                n += 1; g = read(C, f, least); b = C["truth"]["pieces"][i]["box"]; d = b[3] - b[2] if f["side"] == "back" else b[1] - b[0]
                if g and .25 < g[0] < 3.3: E.append((abs(g[0] - d), abs(.6 - d), C["truth"]["pieces"][i]["name"], round(g[0], 1), round(d, 1)))
        print(f"contrast over {least:.0f} dB: read on {len(E)} of {n} real faces, error {np.median([e[0] for e in E]):.2f} m (fixed 0.6 m there {np.median([e[1] for e in E]):.2f}), mean {np.mean([min(e[0], 1.5) for e in E]):.2f} against {np.mean([min(e[1], 1.5) for e in E]):.2f}", E and sorted(e[2:] for e in E) if least == 9 else "")
