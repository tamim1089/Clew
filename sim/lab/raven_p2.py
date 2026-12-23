"""Stored aimed G502 scans, simulated. Modes: rpca <side> | err <side> <mm>. Copy level at the garden depth on wall-free lanes, and crane_far_v4 score."""
import sys
args = sys.argv[1:]; mode, side = args[0], args[1]; sys.argv = ["x", "-", side]
exec(open("sim/lab/raven_p1.py").read().split('if mode == "mean":')[0].replace("mode, side = sys.argv[1], sys.argv[2]", "mode = '-'"))
with quiet(): import raven_rank3 as R3, raven_remove as M_
def rpca(M, it=60):
    lam = 1 / np.sqrt(max(M.shape)); n2 = np.linalg.norm(M, 2); Y = M / max(n2, np.abs(M).max() / lam); mu = 1.25 / n2; S_ = np.zeros_like(M)
    shr = lambda x, t: x * np.maximum(1 - t / (np.abs(x) + 1e-30), 0)
    for k in range(it):
        U, s, Vt = np.linalg.svd(M - S_ + Y / mu, full_matrices=False); Lw = (U * np.maximum(s - 1 / mu, 0)) @ Vt
        S_ = shr(M - Lw + Y / mu, lam / mu); E = M - Lw - S_; Y = Y + mu * E; mu *= 1.3
        if np.linalg.norm(E) < 1e-5 * np.linalg.norm(M): break
    return Lw, int((np.maximum(s - 1 / mu * 1.3, 0) > 0).sum())
def split(path):
    z, X, G, A, L, f, keys = M_.read(path); e = np.arange(-12., 9., .04); B = np.exp(-2j * np.pi * np.outer(f, e) / M_.C0); sel = (e >= .5) & (e <= 12.)
    op = B[:, sel] @ np.linalg.solve(B.conj().T @ B + 2. * np.eye(len(e)), B.conj().T)[sel]; R = (G / A[:, None]) @ op.T; T = np.zeros_like(G); ranks = []
    for k in sorted(set(keys)):
        m = np.array([q == k for q in keys])
        if m.sum() < 10: continue
        T[m], r = rpca(R[m]); ranks.append(r)
    z["H_hollow"] = (X - A[:, None] * T * np.exp(-2j * np.pi * f * L[:, None] / M_.C0)).astype(np.complex64); print("ranks taken", ranks[:8]); return z
if args[0] == "rpca":
    p = save(split(src), "s"); print(f"P2.7.10 {side} low rank part off: {level(p)}; {score(p)[2]}")
else:
    mm = float(args[2]); z = dict(np.load(src)); P = np.round(np.r_[z["tx"], z["rx"]].astype(float), 3); u, inv = np.unique(P, axis=0, return_inverse=True)
    moved = np.r_[z["tx"], z["rx"]].astype(float) + np.random.default_rng(1).normal(0, mm * 1e-3, u.shape)[inv.ravel()]; n = len(z["tx"]); z["tx"], z["rx"] = moved[:n].astype(np.float32), moved[n:].astype(np.float32)
    p = save(z, "j") if mm else src; print(f"P2.9.11 {side} {mm:g} mm, then 3 patterns off: {level(save(R3.remove(p)[0], 'r'))}")
