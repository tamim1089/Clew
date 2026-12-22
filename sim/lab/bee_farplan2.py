"""Bee: two more plan tests from 20 m on G502, west and front pole together (bee_farplan.py's maps and score, frozen 992ea713). Simulated. Usage: VILLA=G502 python sim/lab/bee_farplan2.py"""
import sys, io, contextlib
S = {}
for side_ in ("west", "front"):
    sys.argv = ["x", side_, f"results/neon/raw_hollow_G502_{side_}_far20_pole.npz"]
    ns = dict(__name__="f"); exec(open("sim/lab/bee_farplan.py").read().split("for label, S in")[0], ns); S[side_] = (ns["u"], ns["G_"], ns["E"])
globals().update({k: ns[k] for k in ("fit", "true", "C", "np")})
rv = [p for n, p in C if n != "mirror"]; F = np.array([fit(p, S) for p in rv]); f0 = fit(true, S); ok = F > -90
print(f"both sides: true {f0:.2f} dB, rank {1 + (F > f0).sum()} of {len(rv) + 1}; spread between rivals {F[ok].std():.2f} dB")
d = [fit(true[:k] + [(a, at, p, b, [x for j, x in enumerate(dr) if j != n])] + true[k + 1:], S) - f0 for k, (a, at, p, b, dr) in enumerate(true) for n in range(len(dr))]
print(f"one doorway closed: {len(d)} cases, change {min(d):+.2f} to {max(d):+.2f} dB")
r = [fit(true[:k] + true[k + 1:], S) - f0 for k in range(len(true))]; print(f"one wall removed: {sum(x > 0 for x in r)} of {len(r)} beat the truth, median change {np.median(np.abs(r)):.2f} dB")
