"""People: does one person sending and the other listening at another place help? Recount from the coverage files of step 2 (people_v4_cover.py, R = echo of a breathing-size movement over the empty picture, 60 s a place, signal only). Simulated, corners of edges missing. 32 spots on 4 floors.
Limits as in step 2: two looks with 25 or more; or a sum of 60 or more for 32 looks, raised with the root of the number of looks so that empty places stay equally unlikely.
A stop: two people stand 120 s at two places. Alone = each hears only their own sender. Pair = each also hears the other one's (needs a common clock and receivers that take both senders at once)."""
import numpy as np, glob
F = [np.load(f) for f in sorted(glob.glob("results/oneside/around/people/v4/s3/cover_G50[12]_[01].npz"))]
def partner(st, i, turn=0):
    """Place on the opposite side at the same height along the wall, or `turn` places farther"""
    s, q = st[i]; o = {0: 1, 1: 0, 2: 3, 3: 2}[int(s)]; J = np.flatnonzero(st[:, 0] == o); J = J[np.argsort(abs(st[J, 1] - q), kind="stable")]; return J[min(turn, len(J) - 1)]
def count(kind, looks, t):
    two, tot, n = [], [], 0
    for b in F:
        R = b["R"][kind] * t / 60.; Q = looks(R, b["stops"]); n = Q.shape[1]; two += list((Q >= 25).sum(1) >= 2); tot += list(Q.sum(1) >= 60 * np.sqrt(n / 32))
    return np.mean(two), np.mean(tot), n, len(two)
own = lambda R, st: R[:, range(len(st)), range(len(st))]
def pairs(turns):
    def g(R, st):
        P = sorted({tuple(sorted((i, int(partner(st, i, k))))) for i in range(len(st)) for k in turns}); return np.concatenate([own(R, st), np.stack([R[:, i, j] for i, j in P], 1)], 1)
    return g
def every(R, st): i, j = np.triu_indices(len(st), 1); return np.concatenate([own(R, st), R[:, i, j]], 1)
if __name__ == "__main__":
    print("order of the sides in the files: 0, 1 opposite each other and 2, 3 opposite each other (checked by equal place lists)", [np.unique(b["stops"][:, 0], return_counts=True)[1].tolist() for b in F])
    for kind, name in ((0, "person -7 dBsm"), (1, "turned away or small -15 dBsm")):
        print(name)
        for t, what, g in ((120, "alone, 32 places, 120 s", own), (240, "alone, 240 s", own), (120, "pair opposite, 120 s", pairs((0,))), (240, "pair opposite, 240 s", pairs((0,))), (120, "pair with 3 opposite places, 120 s each", pairs((0, 2, 4))), (120, "every pair (upper limit)", every)):
            a, s, n, m = count(kind, g, t); print(f"  {what:42s} looks {n:3d}: two looks {a:.2f}, sum {s:.2f}  of {m} spots")
    r = np.concatenate([np.stack([own(b["R"][0], b["stops"]).max(1), np.array([[b["R"][0][p, i, partner(b["stops"], i)] for i in range(32)] for p in range(8)]).max(1)], 1) for b in F]); print("best own look and best opposite look, middle over spots, 60 s:", np.round(np.median(r, 0), 1), "| opposite better at", int((r[:, 1] > r[:, 0]).sum()), "of", len(r))
