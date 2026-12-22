"""Crow: a 95 % range over houses (draw whole houses again), and a check of it on made-up tables with a known true share.
Use: from crow_boot import by_house; low, high = by_house([(found, total), ...])
Run this file to see how often the range holds the truth. Each made-up house has its own share (beta, mean 0.5, spread sd) and `n` people."""
import numpy as np
def by_house(rows, draws=2000, rng=np.random.default_rng(1)):
    a = np.array(rows, float); i = rng.integers(0, len(a), (draws, len(a))); s = a[i, 0].sum(1) / a[i, 1].sum(1)
    return float(np.quantile(s, .025)), float(np.quantile(s, .975))
if __name__ == "__main__":
    rng = np.random.default_rng(2); print("share of 1000 made-up runs whose 95 % range holds the true share 0.50 (should be 0.95); mean width")
    for sd in (0.05, 0.15):
        k = 0.25 / sd ** 2 - 1; a = 0.5 * k
        for houses in (2, 5, 12, 20, 50):
            r = []
            for _ in range(1000):
                n = 6; p = rng.beta(a, a, houses); lo, hi = by_house(list(zip(rng.binomial(n, p), [n] * houses))); r.append((lo <= .5 <= hi, hi - lo))
            r = np.array(r); print(f"  house spread sd {sd:.2f}, {houses:2d} houses: holds {r[:, 0].mean():.2f}, width {r[:, 1].mean():.2f}")
