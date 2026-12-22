"""Mole: two door-state tests on G502 east low rows. Kill lines are in docs/debate/agents/mole/open_or_shut.md, written before the scans.
  python mole_open_shut.py gone  v1_base.npz v3_doors_open.npz   (leaf there / leaf taken out: what changes behind the doorway)
  python mole_open_shut.py flash swung.npz 30                    (one look: does the swung leaf's mirror flash stand out)"""
import sys
import numpy as np
import things_score as S

D, A0, A1 = 1.629, 4.31, 5.72          # g_y_street0: depth behind the east wall, doorway along the walk (m)


def load(p):
    R = S.load(p, 1); P, dL, f0 = S.compress(R["H"], R["f"]); return R, P, dL, f0


def gone(p1, p3):
    R, P1, dL, f0 = load(p1); R3, P3, _, _ = load(p3)
    assert np.allclose(R["tx"], R3["tx"]) and np.allclose(R["rx"], R3["rx"])
    d = np.arange(D + 0.5, D + 2.01, 0.03); Z = (0.6, 1.0, 1.4); dd, zz = np.meshgrid(d, Z, indexing="ij"); mask = np.ones(len(R["tx"]), bool)
    u = np.arange(0.5, 11.01, 0.1)
    e = np.array([np.mean(np.abs(np.subtract(*S.focus_column([P1, P3], dL, f0, R["tx"], R["rx"], R["a"], ui, dd.ravel(), zz.ravel(), mask))) ** 2) for ui in u])
    door = (u >= A0) & (u <= A1)
    other = (u < 3.3) | ((u > 6.8) & (u < 10.0))      # stretches in front of inner wall, away from the doorway and the outer door
    print(f"change behind doorway over change elsewhere along the wall: {10 * np.log10(np.median(e[door]) / np.median(e[other])):+.1f} dB (dead under +10 dB)")


def flash(p, deg):
    R, P, dL, f0 = load(p); tx, rx, a = R["tx"], R["rx"], R["a"]
    t = np.radians(float(deg)); w = 1.39
    along = np.array([np.cos(t), -np.sin(t)])          # (u, depth) from hinge to free edge; the walk is at depth -a
    nrm = np.array([np.sin(t), np.cos(t)])

    def energy(hinge_u):
        h = np.array([hinge_u, D])
        T = tx[:, :2].astype(float).copy(); Q = rx[:, :2].astype(float).copy()
        T[:, 1] = -a; Q[:, 1] = -a                     # raw files keep (x along wall, minus distance, height)
        Ti = T - 2 * ((T - h) @ nrm)[:, None] * nrm    # mirror image of the sender in the leaf plane
        v = Ti - Q; k = ((Q - h) @ nrm) / np.where(np.abs(v @ nrm) < 1e-9, 1e-9, -(v @ nrm))
        X = Q + k[:, None] * v                          # reflection point
        s = (X - h) @ along
        ok = (k > 0) & (k < 1) & (s > 0) & (s < w)
        if ok.sum() < 20:
            return np.nan
        T3 = np.c_[Ti, tx[:, 2]]; Q3 = np.c_[Q, rx[:, 2]]
        L = np.linalg.norm(T3 - Q3, axis=1)
        for end in (T, Q):
            c = (X[:, 1] + a) / np.linalg.norm(X - end, axis=1)
            L = L + S.T_OUT * (np.sqrt(S.EPS_OUT - 1 + c * c) - c)
        i = np.clip((L / dL).astype(int), 0, P.shape[1] - 2); j = np.flatnonzero(ok)
        val = P[j, i[j]] * np.exp(2j * np.pi * f0 / S.C0 * L[j])
        mid = X[j] @ np.array([1.0, 0.0]); order = np.argsort(mid); val = val[order] * L[j][order]
        blocks = [val[b:b + 40] for b in range(0, len(val) - 39, 40)] or [val]     # add in step over short stretches, then add power
        return float(np.mean([np.abs(b.mean()) ** 2 for b in blocks]))

    u = np.arange(1.0, 9.01, 0.1); e = np.array([energy(q) for q in u]); true = energy(A0); good = np.isfinite(e)
    print(f"leaf at {deg} deg: fake hinge places that beat the true one: {100 * np.mean(e[good] > true):.0f} % (dead over 10 %); best at u = {u[good][np.argmax(e[good])]:.1f} m, true {A0}")


if __name__ == "__main__":
    dict(gone=gone, flash=flash)[sys.argv[1]](*sys.argv[2:])
