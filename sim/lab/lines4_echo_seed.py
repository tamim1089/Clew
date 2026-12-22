"""Rule or rays? Same side scanned twice with another seed. Simulated. Rule and features untouched (lines4_echo.py).
A true place is missed when its chance is not above that of 95 % of the empty places on the same side (nearer side = the scanned side).
Usage: CLEAN=1 python lines4_echo_seed.py <profile folder> <folder with the second look> <scan villa> <side> <villa to learn from> ..."""
import os, sys, tempfile, numpy as np, lines4_echo as E
prof, two, v, side, learn = *sys.argv[1:5], sys.argv[5:]; name = E.SCANS[side][0]; ax = next(a for a, q in E.AX.items() if side in q); dB = lambda q: 10 * np.log10(np.maximum(q, 1e-30))
A, B = (np.load(f"{p}/{v}_{name}.npz") for p in (prof, two)); assert np.allclose(A["d"], B["d"]) and np.allclose(A["z"], B["z"]) and A["S"].shape == B["S"].shape
(a, _), (b, _) = E.wide(A["S"], A["x"]), E.wide(B["S"], B["x"]); d = A["d"]; print(f"{v} {side}, two seeds. Error of ONE look = half the power of the difference, against the echo itself")
for r in ("low", "high"):
    m = (A["z"][:, 0] >= E.ROWS[r][0] - .01) & (A["z"][:, 1] <= E.ROWS[r][1] + .01)
    for lo, hi in ((-.2, .2), (1, 4), (4, 10)): k = (d >= lo) & (d < hi); print(f"  {r} row, {lo} to {hi} m deep: error {dB((np.abs(a - b)[m][:, :, k] ** 2).sum() / 2) - dB((np.abs(a)[m][:, :, k] ** 2).sum()):.1f} dB")
H = E.house(v); tmp = tempfile.mkdtemp(); [os.symlink(os.path.abspath(f"{two if f == f'{v}_{name}.npz' else prof}/{f}"), f"{tmp}/{f}") for f in os.listdir(prof) if f.startswith(v + "_") and f.endswith(".npz")]
F = {u: E.features(prof, u, E.house(u)) for u in learn}; q1, q2 = E.features(prof, v, dict(H)), E.features(tmp, v, dict(H)); D = H["DEPTH"] if ax == "x" else H["W"]
All = list(F.values()) + [q1, q2]; seen = np.all([np.isfinite(q[c][0]).any((0, 1)) for q in All for c in "xy"], 0)
for q in All:
    for c in "xy": q[c][0][..., ~seen] = np.nan
c = E.columns(); Tr = [E.only(q) if not E.WITH else q for q in F.values()]; P1, P2 = (E.chances(Tr, E.only(q) if not E.WITH else q)[ax] for q in (q1, q2)); X1, Y, O, dep, _ = q1[ax]; X2 = q2[ax][0]; own = (np.arange(Y.shape[1]) + .5) * E.DY; near = np.broadcast_to((own <= D / 2) if side in ("front", "west") else (own > D / 2), Y.shape)
print("cleaned" if E.CLEAN else "as scanned", "| with shape distance" if E.WITH else "| without band features", "| learned on", learn)
for t, lo, hi in (("under 4 m", 0, 4), ("4 m and deeper", 4, 99), ("all", 0, 99)):
    T = near & (Y == 1) & (dep >= lo) & (dep < hi); N = near & (Y == 0) & (dep >= lo) & (dep < hi)
    if T.sum() < 5: print(f"  {t}: {T.sum()} true places, too few"); continue
    s = [P[T] > np.percentile(P[N], 95) for P in (P1, P2)]; j = [c.index(f"near {r} level") for r in ("low", "high")]; dl = [np.sqrt(np.mean((X1[T][:, k] - X2[T][:, k]) ** 2)) for k in j]
    miss = ~s[0]; print(f"  {t}: {T.sum()} true places, found by look 1 {s[0].mean():.2f}, look 2 {s[1].mean():.2f}, both {(s[0] & s[1]).mean():.2f}, neither {(~s[0] & ~s[1]).mean():.2f} | of the {miss.sum()} missed by look 1, look 2 finds {s[1][miss].mean() if miss.any() else np.nan:.2f} | level differs by {dl[0]:.1f} dB low row, {dl[1]:.1f} dB high row")
    if os.environ.get('LIST'):
        i, y = np.nonzero(T); run = lambda m: ', '.join(f'{(p + .5) * E.PC:.1f}/{np.mean([dep[p, q] for q in y[m][i[m] == p]]):.1f}' for p in np.unique(i[m])) or 'none'
        if t != 'all': print(f'     only in look 1 {np.mean(s[0] & ~s[1]):.2f}, only in look 2 {np.mean(~s[0] & s[1]):.2f} | places along/deep in m, only 1: {run(s[0] & ~s[1])} | only 2: {run(~s[0] & s[1])}')
