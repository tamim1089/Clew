"""Shut doors by the echo's shape. A 10 cm block wall echoes twice, front face and about 0.19 m deeper its back face; a thin door echoes weaker and has no echo at that depth. Needs scans of walk_slab.py (front and back faces). Simulated.
profile(): along a known wall line, coherent sum of the pairs within 0.6 m of each spot, at depths around the line. For every 0.1 m: front strength (dB against the wall's own median) and back against front (dB).
Usage: VILLA=G41 HARD=1 python shut_doors.py <scan.npz> [<scan.npz> ...]      prints the two numbers for doorway and wall stretches of every true wall (practice: uses the true wall lines)"""
import os, sys
import numpy as np, villa as V
C0 = 299792458.0; OUT = 0.2 * (np.sqrt(3.5) - 1)                                                # extra path of one pass through the outer wall
HALF, STEP = float(os.environ.get("HALF", 0.6)), 0.1; DZ = np.arange(-.15, .45, .02)


def profile(z, depth, far):
    """(rows, spots, depths) of |image| along the line at this depth in the side's own frame."""
    H, tx, rx, f = z["H"], z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; k = 2 * np.pi * f / C0; w = np.hanning(len(f)); mid = (tx[:, 0] + rx[:, 0]) / 2; u = np.arange(.05, far, STEP); out = []
    for a, b in sorted({(round(p, 2), round(q, 2)) for p, q in zip(tx[:, 2], rx[:, 2])}):
        s = (abs(tx[:, 2] - a) < .01) & (abs(rx[:, 2] - b) < .01); I = np.zeros((len(u), len(DZ)))
        for i, x in enumerate(u):
            g = np.flatnonzero(s & (abs(mid - x) < HALF))
            if len(g) < 5: continue
            h = H[g] * w
            for n, d in enumerate(DZ):
                P = np.array([x, depth + d, (a + b) / 2]); r = np.linalg.norm(tx[g] - P, axis=1) + np.linalg.norm(rx[g] - P, axis=1) + 2 * OUT; I[i, n] = abs((h * np.exp(1j * np.outer(r, k))).sum())
        out.append(I)
    return u, np.array(out)


def features(I):
    """Front face = the depth where most spots peak (one per row pair); back = the best of 0.14 to 0.24 m behind it. Both in dB, median over the row pairs."""
    fr, bk = [], []
    for M in I:
        n0 = int(np.argmax(np.median(M[:, DZ < .12], 0))); F = M[:, max(n0 - 2, 0):n0 + 3].max(1); q = (DZ > DZ[n0] + .14) & (DZ < DZ[n0] + .24); B = M[:, q].max(1); fr.append(20 * np.log10(F / np.median(F) + 1e-9)); bk.append(20 * np.log10(B / (F + 1e-30) + 1e-9))
    return np.median(fr, 0), np.median(bk, 0), DZ[n0]


def true_lines(side):
    """Depth and side-frame stretches of the ground-floor inner walls this side faces: (name, depth, [(from, to, kind)])."""
    W = 15.0; D = next(w["at"] for w in V.WALLS if w["name"] == "back"); leaf = {}; out = []
    for q in V.FURNITURE:
        if q["name"].startswith("door_g_"): leaf.setdefault("_".join(q["name"].split("_")[1:-1]), []).append(q["box"])
    for w in V.WALLS:
        if not w["name"].startswith("g_") or w["axis"] != ("x" if side == "back" else "y"): continue
        i = 0 if w["axis"] == "x" else 1; shut = lambda a, b: any(l[2 * i] < (a + b) / 2 < l[2 * i + 1] and l[3 - 2 * i] - l[2 - 2 * i] < .1 for l in leaf.get(w["name"], [])); at = dict(west=w["at"], east=W - w["at"], back=D - w["at"])[side]
        out.append((w["name"], at, w.get("a"), w.get("b"), [(a, b, "shut" if shut(a, b) else "open") for a, b in w["doors"]]))
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        z = np.load(p); side = next(s for s in ("west", "east", "back") if s in str(z["side"])); far = 15.0 if side == "back" else next(w["at"] for w in V.WALLS if w["name"] == "back")
        for name, d, a, b, doors in true_lines(side):
            if d > 8.5: continue
            u, I = profile(z, d, far); F, B, off = features(I); inside = (u > (a or 0) + .3) & (u < (b or far) - .3); solid = inside & ~np.any([(u > p - .3) & (u < q + .3) for p, q, _ in doors] or [np.zeros(len(u), bool)], 0)
            print(os.environ["VILLA"], z["side"], name, f"depth {d:.2f} (peak {off:+.2f}) | solid wall: front {np.median(F[solid]):+.1f}, back/front {np.median(B[solid]):+.1f} (10 to 90 %: {np.percentile(B[solid], 10):+.1f} to {np.percentile(B[solid], 90):+.1f})", *[f"| {t} door {p:.1f}-{q:.1f}: front {np.median(F[(u > p + .15) & (u < q - .15)]):+.1f}, back/front {np.median(B[(u > p + .15) & (u < q - .15)]):+.1f}" for p, q, t in doors], flush=True)
