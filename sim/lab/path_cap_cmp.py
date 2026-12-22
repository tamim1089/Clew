"""Did the limit of paths per transmitter change a scan? Compares windows traced by path_cap.py: limit 1e6 against room for all, next to a control (room for all, two seeds). Simulated.
Usage: python sim/lab/path_cap_cmp.py [folder]"""
import sys, glob, os, collections, numpy as np
F = sys.argv[1] if len(sys.argv) > 1 else "results/oneside/around/stand/cap"; R = {}
for f in glob.glob(F + "/*.npz"):
    p = os.path.basename(f)[:-4].split("_"); q = np.load(f); R[tuple(p)] = (q["H"], q["t"], q["r"], q["want"])
def prof(H, t, r, d=np.arange(-.5, 16, .03)):
    """Amplitude against depth behind the outer wall, all antenna pairs under 0.6 m apart, added with the right path length."""
    f = np.linspace(1.6e9, 4.8e9, H.shape[-1]); w = np.hanning(len(f) + 2)[1:-1]; D = -float(t[0][1]); out = []
    for j, a in enumerate(t):
        for i, b in enumerate(r):
            if abs(a[0] - b[0]) > .3: continue
            o = np.hypot(a[0] - b[0], a[2] - b[2]); out.append(np.exp(2j * np.pi * np.outer(np.sqrt(o * o + 4 * np.maximum(d + D, 0) ** 2), f) / 299792458.) @ (w * H[i, j]))
    return d, np.array(out)
if __name__ == "__main__":
    print("dB below the outer wall echo: level of the full trace | lost by the limit | control, two seeds (rms over pairs, per depth part)")
    for k in sorted(R):
        v, side, x, z, rays, share, cap, seed = k
        if float(rays) != 4e6 or int(cap) < 2e6 or seed != "42": continue
        a, b, c = R[k], next((R[q] for q in R if q[:6] == k[:6] and q[7] == "42" and int(q[6]) == 1000000), None), next((R[q] for q in R if q[:7] == k[:7] and q[7] == "43"), None)
        if b is None or c is None: print(k, "run missing"); continue
        d, A = prof(*a[:3]); _, B = prof(*b[:3]); _, C = prof(*c[:3]); w0 = np.sqrt((np.abs(A[:, np.abs(d) < .2]) ** 2).mean(0).max()); L = lambda Q, m: 20 * np.log10(np.sqrt((np.abs(Q[:, m]) ** 2).mean()) / w0 + 1e-12)
        print(f"{v} {side} x {x} z {z} wanted {int(a[3][0]):,}: " + "  ".join(f"{lo}-{hi} m {L(A, (d >= lo) & (d < hi)):.0f}|{L(A - B, (d >= lo) & (d < hi)):.0f}|{L(A - C, (d >= lo) & (d < hi)):.0f}" for lo, hi in ((0, .5), (.5, 2), (2, 4), (4, 7), (7, 10), (10, 15))))
