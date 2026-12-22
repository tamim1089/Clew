"""How strong is the echo of a body that moves 2.5 mm rms in any level direction, from each place, and with sender and receiver at two places? Simulated. No detector here: the picture at the true spot (0.5 m around) over the mean of the empty picture.
Usage: VILLA=G41 FLOOR=0 T=60 python people_v4_cover.py   -> /content/out/results/oneside/around/people/v4/cover_<villa>_<floor>.npz"""
import people_v4 as Q
import numpy as np, torch, os, time
def main():
    vi, fl = Q.PA.NAME, int(Q.E_("FLOOR", 0)); H = Q.House4(vi, fl); f = H.f; S, n = f.ns, f.np; t0 = time.time(); d = np.arange(-.45, .46, .15); X, Y = np.meshgrid(d, d); R = np.zeros((2, n, S, S), np.float32); E = np.zeros((2, n, S, S), np.float32)
    w0 = np.c_[np.zeros(1), np.zeros(1), np.full(1, 1.2 + fl * 3.5)]; mu = float((H.samp(H.prof(H.noise(400)), H.tables(np.r_[f.body[:20]], 0, 0)).sum(1).abs() ** 2).mean()); k = 2 * 2.5e-3 / np.sqrt(2)
    for c, db in enumerate((-7, -15)):
        am = H.amp0 * 10 ** (db / 20)
        for p in range(n):
            b = p + c * n; g = [f.g(s, b)[:, 0] for s in range(S)]; w = np.c_[X.ravel() + f.P[p, 0], Y.ravel() + f.P[p, 1], np.full(X.size, f.body[b, 2])]
            for i in range(S):
                for j in range(i, S):
                    D = torch.stack([(g[i][x][H.pi] * g[j][0][H.pj] + g[i][0][H.pi] * g[j][x][H.pj]) * am * k for x in (1, 2)]); R[c, p, i, j] = R[c, p, j, i] = float(((H.samp(H.prof(D), H.tables(w, i, j)).sum(1).abs() ** 2).sum(0) / mu).max()); E[c, p, i, j] = E[c, p, j, i] = float((D.abs() ** 2 / ft2(H.sig)).sum())
        print(vi, fl, c, f"{time.time() - t0:.0f} s", flush=True)
    o = os.environ.get("COVEROUT", "/content/out/results/oneside/around/people/v4/s3"); os.makedirs(o, exist_ok=True); np.savez(f"{o}/cover_{vi}_{fl}.npz", R=R, E=E, P=f.P, stops=np.array([(Q.SIDES.index(a), q) for a, q in f.stops]), T=Q.T, switches=f.sw)          # R[kind, spot, sender place, receiver place]
ft2 = lambda s: torch.tensor(2 * np.asarray(s) ** 2, dtype=torch.float32, device=Q.dev)
if __name__ == "__main__": main()
