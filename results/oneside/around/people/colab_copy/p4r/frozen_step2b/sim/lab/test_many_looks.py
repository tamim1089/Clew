"""Self-check of many_looks.py on made-up dots: a wall seen by two looks stays whole, an echo that moves goes, a short piece goes."""
import os; os.environ.setdefault("VILLA", "G21"); os.environ.setdefault("HARD", "1")
import numpy as np, many_looks as M
row = lambda a, b, y: np.c_[np.arange(a, b, 0.05), np.full(len(np.arange(a, b, 0.05)), y), np.full(len(np.arange(a, b, 0.05)), 2.6)]
A = np.vstack([row(0, 6, 4.0), row(0, 6, 7.0)]); B = np.vstack([row(4, 8, 4.03), row(0, 6, 8.2), row(9, 9.3, 2.0)]); C = np.vstack([row(9, 9.3, 2.0)])
ys = lambda d: sorted(set(np.round(d[:, 1], 0).tolist())); d = M.fuse([A, B, C], 1, 1.0, 0.2); w = d[np.abs(d[:, 1] - 4) < 0.2]
assert ys(d) == [4.0], ys(d); assert w[:, 0].min() < 0.1 and w[:, 0].max() > 7.8, (w[:, 0].min(), w[:, 0].max())
assert ys(M.fuse([A, B, C], 2, 0)) == [2.0, 4.0]; assert ys(M.fuse([A, B, C], 1, 0)) == [2.0, 4.0, 7.0, 8.0]; print("many_looks self-check ok")
# fuse() hands thin() marks at cell centres; on cell edges rounding would send every second mark to the wrong cell
row = lambda a, b, y, r=row: r(a + 0.025, b, y)
t = np.vstack([row(0, 5, 4.0), row(0, 5, 3.75), row(0, 5, 6.0)]); assert sorted(set(np.round(M.thin(t, "deep")[:, 1], 2).tolist())) == [4.0, 6.0]; s = np.vstack([row(0, 5, 4.0), row(2, 2.5, 4.25)]); assert set(np.round(M.thin(s, "support")[:, 1], 2)) == {4.0}; print("thin self-check ok")
