"""Beaver: each piece's own echo from 20 m, from Badger's stored paths (G502 west, one window, 2 senders, 36 receivers, aimed 8e6 rays), with and without
Hawk's small-face factor (sim/small_faces.py). SIMULATED, no new trace.   python sim/lab/beaver_furn_paths.py <scene.xml of the far G502 west scan>
Own echo = the paths that bounce (mirror or edge) on the piece. Levels in dB against the house front face's own echo at the same pair; the best pair counts.
rest = everything else arriving at the same delay (walls, ground, other pieces) at that pair; piece over rest at its best pair."""
import os, sys, json
import numpy as np

sys.path[:0] = ["sim", "sim/lab"]
import small_faces

FC = 3.2e9
z = np.load("results/neon/badger_far_paths.npz")
names, freqs, tx, rx = [str(q) for q in z["names"]], z["freqs"].astype(float), z["tx"].astype(float), z["rx"].astype(float)
i, j, k, o, v, a, tau = (z[f"aim 42|{q}"] for q in ("rx", "tx", "k", "o", "v", "a", "tau"))
ntx, nrx, D = len(tx), len(rx), k.shape[1]

# dense arrays, one row of paths per sender and receiver, as run_window hands them to small_faces
pair = i * ntx + j
slot = np.zeros(len(a), int)
for p in np.unique(pair):
    slot[pair == p] = np.arange((pair == p).sum())
n = slot.max() + 1
A = np.zeros((nrx, ntx, 1, n), complex); A[i, j, 0, slot] = a
inter = np.zeros((D, nrx, ntx, n), np.int64); verts = np.zeros((D, nrx, ntx, n, 3), np.float32); valid = np.zeros((nrx, ntx, n), bool)
inter[:, i, j, slot] = k.T; verts[:, i, j, slot] = v.transpose(1, 0, 2); valid[i, j, slot] = True
xml = sys.argv[1]
meshes = list(json.load(open(os.path.join(os.path.dirname(xml), "objects.json"))))
B = small_faces.apply(A.copy(), inter, verts, valid, tx, rx, xml, meshes, FC)
small = B[i, j, 0, slot]

C0 = 299792458.0
win = np.hanning(len(freqs) + 2)[1:-1]
T = np.arange(0.0, 37.47 / C0, 1.0 / (4 * (freqs[-1] - freqs[0])))                    # delays over one range period, 4 per resolution cell
DFT = (np.exp(2j * np.pi * np.outer(T, freqs - freqs[0])) * win[None, :] / win.sum()).astype(np.complex64)
members = {p: np.flatnonzero(pair == p) for p in np.unique(pair)}
PH = {p: np.exp(-2j * np.pi * np.outer(freqs - FC, tau[m])).astype(np.complex64) for p, m in members.items()}     # tones by paths, one per pair


def profile(p, sel, amp):
    """complex range profile of the paths of pair p picked by sel (True/False over that pair's paths)"""
    return DFT @ (PH[p][:, sel] @ amp[members[p][sel]].astype(np.complex64))


face_objs = [names.index(q) for q in names if q.startswith(("wall_out", "rc_out", "win_coat"))]
one = ((k != 0).sum(1) == 1) & (k[:, 0] == 1) & np.isin(o[:, 0], face_objs)          # one mirror bounce on the outer face
face = {p: np.abs(profile(p, one[m], a)).max() for p, m in members.items() if one[m].any()}
total = {label: {p: profile(p, np.ones(len(members[p]), bool), amp) for p in face} for label, amp in (("before", a), ("after", small))}
print(f"paths {len(a)}, pairs {len(members)}, pairs with a face echo {len(face)}; small-face factor touched {int((np.abs(small - a) > 1e-12 * np.abs(a)).sum())} paths")
rows = []
for q in [m for m in names if m.startswith("furn_")]:
    hit = ((o == names.index(q)) & ((k == 1) | (k == 8))).any(1)
    if not hit.any():
        continue
    got = {}
    for label, amp in (("before", a), ("after", small)):
        level, over = [], []
        for p in face:
            sel = hit[members[p]]
            if not sel.any():
                continue
            mine = profile(p, sel, amp); t = int(np.abs(mine).argmax())
            level.append(20 * np.log10(np.abs(mine[t]) / face[p] + 1e-12))
            over.append(20 * np.log10(np.abs(mine[t]) / (np.abs(total[label][p][t] - mine[t]) + 1e-30) + 1e-12))
        got[label] = (max(level), max(over), float(np.percentile(over, 50)), len(level)) if level else (-999.0, -999.0, -999.0, 0)
    mirror = ((o == names.index(q)) & (k == 1)).any(1).sum()
    rows.append((got["after"][0], q[5:], got["before"][0], got["after"][1], got["after"][2], got["after"][3], int(hit.sum()), int(mirror)))
print(f"receivers y {rx[:, 1].min():.2f} to {rx[:, 1].max():.2f} m at z {sorted(set(np.round(rx[:, 2], 2).tolist()))}, senders y {sorted(set(np.round(tx[:, 1], 2).tolist()))}")
print(f"{'piece':22s} {'dB vs face, old':>15s} {'small faces':>11s} {'over rest best':>14s} {'median':>7s} {'pairs':>5s} {'paths':>6s} {'mirror':>6s}")
for after, q, before, over, med, npair, npath, mirror in sorted(rows, reverse=True):
    print(f"{q:22s} {before:15.1f} {after:11.1f} {over:14.1f} {med:7.1f} {npair:5d} {npath:6d} {mirror:6d}")

# the same comparison in a focused picture of this window, at each piece's own spot (its box from the scene mesh, 0.2 m margin, three heights)
def box(q):
    b = open(os.path.join(os.path.dirname(xml), "meshes", q + ".ply"), "rb").read(); h = b[:b.index(b"end_header\n")].decode()
    v = np.frombuffer(b, "<f4", 3 * int(h.split("element vertex ")[1].split()[0]), len(h) + 11).reshape(-1, 3)
    return v.min(0), v.max(0)


def picture(P, pix):
    """focus the range profiles P {pair: complex profile} at the pixels: sum over pairs of P(t) exp(2 pi j f0 t), t = the pixel's own delay"""
    img = np.zeros(len(pix), complex)
    for p, v in P.items():
        rxi, txi = p // ntx, p % ntx
        t = ((np.linalg.norm(pix - tx[txi], axis=1) + np.linalg.norm(pix - rx[rxi], axis=1)) / C0)
        u = t % (1.0 / (freqs[1] - freqs[0]))                                            # the profile repeats every 1 / tone step
        img += (np.interp(u, T, v.real, period=1.0 / (freqs[1] - freqs[0])) + 1j * np.interp(u, T, v.imag, period=1.0 / (freqs[1] - freqs[0]))) * np.exp(2j * np.pi * freqs[0] * t)
    return np.abs(img)


def grid(lo, hi, m=0.2, step=0.04):
    ax = [np.arange(lo[i] - m, hi[i] + m + 1e-9, step) for i in (0, 1)]
    X, Y = np.meshgrid(ax[0], ax[1], indexing="ij"); z = np.linspace(lo[2], hi[2], 3)
    return np.array([[x, y, h] for h in z for x, y in zip(X.ravel(), Y.ravel())])


face_P = {p: profile(p, one[members[p]], a) for p in face}
face_img = picture(face_P, grid(np.array([0.0, 6.3, 2.3]), np.array([0.1, 7.1, 2.8]))).max()
print(f"\nfocused, this window only; the face's own peak = 0 dB")
print(f"{'piece':22s} {'dB vs face':>10s} {'over rest':>9s} {'over strongest':>14s} {'tight':>6s} {'depth':>6s} {'along':>11s}")
foc = []
for q in [m for m in names if m.startswith("furn_")]:
    hit = ((o == names.index(q)) & ((k == 1) | (k == 8))).any(1)
    mine = {p: profile(p, hit[members[p]], small) for p in face if hit[members[p]].any()}
    if not mine:
        continue
    lo, hi = box(q); pix = grid(lo, hi)
    A = picture(mine, pix); n = int(A.argmax())
    R = picture({p: total["after"][p] - mine.get(p, 0) for p in face}, pix)
    tight = grid(lo, hi, m=0.05)                                                     # the same with 5 cm margin, so a wall just outside the piece does not count
    At = picture(mine, tight); Rt = picture({p: total["after"][p] - mine.get(p, 0) for p in face}, tight)
    foc.append((20 * np.log10(A[n] / face_img + 1e-12), q[5:], 20 * np.log10(A[n] / (R[n] + 1e-30) + 1e-12), 20 * np.log10(A[n] / (R.max() + 1e-30) + 1e-12), 20 * np.log10(At.max() / (Rt.max() + 1e-30) + 1e-12), lo, hi))
for lev, q, over, strict, tighter, lo, hi in sorted(foc, reverse=True):
    print(f"{q:22s} {lev:10.1f} {over:9.1f} {strict:14.1f} {tighter:6.1f} {lo[0]:6.1f} {lo[1]:5.1f}-{hi[1]:4.1f}")
