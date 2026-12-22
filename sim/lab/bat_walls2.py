"""Bat: what one inner wall costs a person's echo, fitted from Owl's saved per-place echoes (simulated), and whether 1.0 m + 8 receivers brings deep people back.
Fit, per body and standing place: log10(echo) = body offset - b*log10(distance) + element gain - w*(walls crossed) - d*(door gaps crossed), straight lines in plan view.
Body offsets are removed, so the wall cost comes from the same body seen from places with more or fewer walls. Usage: python sim/lab/bat_walls2.py <dir with G501.json G502.json>"""
import sys; sys.path.insert(0, "sim/lab")
import numpy as np, people_owl_budget as O
B, FL = O.load(); S, h, w = O.curve(B); PO = ("standing", "sitting", "lying")
rows = []
for i, b in enumerate(B):
    z = b["fl"] * O.F1 + (0.2 if b["post"] == "lying" else 1.2); za = b["fl"] * O.F1 + 1.3
    for k, (a, nrm, side) in enumerate(O.places(b["v"])):
        dx, dy, dz = b["pos"][0] - a[0], b["pos"][1] - a[1], z - za; r = np.sqrt(dx*dx + dy*dy + dz*dz)
        n, nd = O.walls_between(b["v"], b["fl"], b["pos"], a)
        rows.append((i, k, 10*np.log10(b["own"][k] + 1e-12), np.log10(r), n, nd, b["own"][k]))
R = np.array(rows, float)
def fit(mask, cols):
    X = R[mask][:, cols]; y = R[mask, 2] - 0; ids = R[mask, 0].astype(int)
    Xd = X.copy(); yd = y.copy()
    for j in np.unique(ids):
        m = ids == j; Xd[m] -= X[m].mean(0); yd[m] -= y[m].mean()
    return np.linalg.lstsq(Xd, yd, rcond=None)[0]
for p in PO + ("all",):
    m = np.array([p == "all" or B[int(i)]["post"] == p for i in R[:, 0]]) & (R[:, 6] > 0.01)
    c = fit(m, [3, 4, 5])
    print(f"{p}: per inner wall {c[1]:+.1f} dB (there and back), per door gap {c[2]:+.1f} dB, distance exponent {c[0]/10:+.1f}, links used {m.sum()} of {sum((p=='all' or B[int(i)]['post']==p) for i in R[:,0])}")
# median echo of a link against walls crossed, at similar distance
for n in (0, 1, 2, 3):
    m = (R[:, 4] == n) & (10**R[:, 3] > 5) & (10**R[:, 3] < 10)
    if m.sum(): print(f"links 5 to 10 m with {n} inner walls: {m.sum()}, median echo {10*np.log10(np.median(R[m,6])+1e-12):.1f} dB (threshold units)")
# share found, by walls to the nearest place
def nwall(b):
    pl = O.places(b["v"]); p = b["pos"]; q = min(pl, key=lambda q: np.hypot(q[0][0]-p[0], q[0][1]-p[1])); return sum(O.walls_between(b["v"], b["fl"], p, q[0]))
NW = [min(nwall(b), 2) for b in B]; DG = [O.dist_gain(b["v"], b["fl"], b["pos"], b["post"], 1.0) for b in B]
print("expected share found by walls to the nearest place (logistic fit of these runs)")
for p in PO:
    for n in (0, 1, 2):
        I = [i for i, b in enumerate(B) if b["post"] == p and NW[i] == n]
        a = np.mean([O.P(S[i], w) for i in I]); c = np.mean([O.P((B[i]["own"]*DG[i]).sum()*10**0.9, w) for i in I])
        need = 10*np.log10(10**(-w[0]/w[1]) / max(np.median([(B[i]["own"]*DG[i]).sum()*10**0.9 for i in I]), 1e-3))
        print(f"  {p:8s} {n}{'+' if n==2 else ' '} walls n={len(I):3d}: as run {a:.2f}, 1 m + 8 rx {c:.2f}, median body still short {need:+.1f} dB for half")
print("share of body-to-place links 4 to 9 m long that hear anything (echo over 0.01 threshold units), by inner walls crossed")
for p in PO:
    out = []
    for n in (0, 1, 2, 3):
        m = np.array([B[int(i)]["post"] == p for i in R[:, 0]]) & ((R[:, 4] == n) if n < 3 else (R[:, 4] >= 3)) & (10**R[:, 3] > 4) & (10**R[:, 3] < 9)
        mean = R[m, 6].mean()
        out.append(f"{n}{'+' if n==3 else ''} walls {np.mean(R[m,6] > 0.01):.3f} of {m.sum()}, mean echo {10*np.log10(mean+1e-12):.1f} dB")
    print(" ", p, "; ".join(out))
