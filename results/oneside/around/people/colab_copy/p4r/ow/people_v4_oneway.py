"""One-way power gain from every outside place to every body spot (heights 1.2 and 0.2 m), mean over tones near 4.7 GHz (and over all tones) and over the 8 antennas of each row; from the stored paths, no card. Simulated. Also the straight-line distance and the strongest single path, to check the scale against free space."""
import os, numpy as np, people_v4 as Q, sys
v, f = os.environ["VILLA"], int(os.environ.get("FLOOR", 0)); H = Q.Field(v, f); n = len(H.stops); hi = np.flatnonzero(Q.F > 4.4e9)[::8]; al = np.arange(0, len(Q.F), 16); G = np.zeros((2, n, 2, H.np, 2)); D = np.zeros((n, 2, H.np)); M = np.zeros((n, 2, H.np)); N = np.zeros((n, 2, H.np))
for i in range(n):
    for b in range(2 * H.np):
        sl = H.rows(i, b); D[i, b // H.np, b % H.np] = np.linalg.norm(H.ant[i].mean(0) - H.body[b])
        if sl.stop > sl.start: a = np.abs(H.a[sl]) ** 2; M[i, b // H.np, b % H.np] = a.max(); N[i, b // H.np, b % H.np] = H.n[sl][a.argmax()]
        g = (H.g(i, b)[0, 0].abs() ** 2).numpy(); G[0, i, b // H.np, b % H.np] = g[:8][:, al].mean(), g[8:][:, al].mean(); G[1, i, b // H.np, b % H.np] = g[:8][:, hi].mean(), g[8:][:, hi].mean()
np.savez(os.environ["OUTG"], G=G, D=D, M=M, N=N, P=H.P, stops=np.array([(Q.SIDES.index(a), q) for a, q in H.stops]), ant=np.array(H.ant), switches=H.sw); print("done", v, f, "gain all tones dB", 10 * np.log10(np.quantile(G[0].max(-1), [.1, .5, .9])).round(1))
