"""How many bodies can be seen, against the number of places? Uses cover_<villa>_<floor>.npz (echo over noise at the true spot, person -7 dBsm, 60 s a place unless noted). Simulated.
Time enters as energy: twice the listening gives twice the echo over noise. Usage: python people_v4_places.py <files>"""
import sys, numpy as np
for fn in sys.argv[1:]:
    Z = np.load(fn); R = Z["R"][0]; T = float(Z["T"]); S = R.shape[1]; n = len(R); mono = R[:, range(S), range(S)]; bi = R.copy(); bi[:, range(S), range(S)] = 0; side = Z["stops"][:, 0]; print(f"{fn}: {n} spots, {S} places, {T:.0f} s; strongest place per spot, 1 in 10 / middle:", np.quantile(mono.max(1), [.1, .5]).round(0))
    def greedy(x, m, need, lim):
        """Places one after the other, each time the one that helps most (bodies counted up to `need` places)."""
        got = np.zeros(n); out = []
        for _ in range(m): g = [(np.minimum(got + (x[:, j] >= lim), need).sum() + 1e-3 * np.log1p(x[:, j]).mean(), j) for j in range(x.shape[1]) if j not in out]; j = max(g)[1]; out.append(j); got += x[:, j] >= lim
        return out
    even = lambda m: np.unique(np.round((np.arange(m) + .5) * S / m - .5).astype(int))
    for lim in (25, 60):
        for f in (1, 2, 4):
            x = mono * f; print(f" limit {lim}, {T * f:.0f} s a place:", "; ".join(f"{m} places ({m * T * f / 60:.0f} min) even >=1 {np.mean((x[:, even(m)] >= lim).any(1)):.2f} >=2 {np.mean((x[:, even(m)] >= lim).sum(1) >= 2):.2f}, chosen >=2 {np.mean((x[:, greedy(x, m, 2, lim)] >= lim).sum(1) >= 2):.2f}" for m in (10, 16, 24, S) if m <= S))
        u = np.array([np.r_[mono[i], bi[i][np.triu_indices(S, 1)]] for i in range(n)]); print(f" limit {lim}: two units, both sides at once: best single pair of places sees", max((np.mean((np.c_[mono[:, a], mono[:, b], bi[:, a, b]] >= lim).any(1)), a, b) for a in range(S) for b in range(a)), "| sender and receiver apart is stronger than the better of the two alone in", np.mean([[bi[i, a, b] > max(mono[i, a], mono[i, b]) for a in range(S) for b in range(a)] for i in range(n)]).round(3))
    q = mono.max(1); w = np.argsort(q)[:5]; print(" weakest spots:", [(Z["P"][k].round(1).tolist(), q[k].round(0), "two places apart", bi[k].max().round(0)) for k in w])
