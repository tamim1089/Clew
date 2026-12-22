"""Calculation, not a detector run: the house's router sends, the radar's places only listen. Simulated paths, no new trace.
Router = one of the saved spots at 1.2 m (real places in rooms, traced to every outside place, so the direct signal is the traced one), at least 1 m from the person. Router to person: free space and 8 dB per inner wall without a door in the way (ASSUMED).
How strongly a body moves the echo is taken from the radar runs themselves: own (summed evidence at one place, 120 s) divided by what the radar equation gives for the same one-way strength.
Noise of a sample = receiver noise or the error of cheap channel data (EPS dB under the direct signal), whichever is larger, averaged over packets, tones and antennas; what is left after all averaging never gets lower than CANCEL dB under the direct signal (ASSUMED ranges)."""
import os, sys, json, glob, itertools
os.environ.update(HARD="1", NOPEOPLE="1"); os.environ.setdefault("VILLA", "G501")
import numpy as np, people_v3_decide as DE
sys.path.insert(0, "sim"); import importlib, villa as V
C0 = 299792458.; KTF = 1.380649e-23 * 290 * 10 ** .6; D = "results/oneside/around/people/v4/s3"; rng = np.random.default_rng(1); WALL = float(os.environ.get("WALL", 8)); T = 120.
E = np.array([0, 10, 20, 40, 80, 160, 1e30])
def walls(p, q, W):
    n = 0
    for w in W:
        if w["name"] in ("facade", "back", "west", "east") or w["z"][0] > 1.2 or w["z"][1] < 1.2 or w.get("grp") not in (None, "in", "int", "inner"): continue
        i = 1 if w["axis"] == "x" else 0; a, b = p[i] - w["at"], q[i] - w["at"]
        if a * b >= 0: continue
        x = p[1 - i] + (q[1 - i] - p[1 - i]) * a / (a - b)
        if w["a"] <= x <= w["b"] and not any(d[0] <= x - w["a"] <= d[1] or d[0] <= x <= d[1] for d in w["doors"]): n += 1
    return n
B = []          # bodies
for v in ("G501", "G502"):
    os.environ["VILLA"] = v; importlib.reload(V); Z = np.load(f"{D}/oneway/oneway_{v}_0.npz"); P = Z["P"]; grp = {w.get("grp") for w in V.WALLS}; Wn = [[walls(p, q, V.WALLS) for q in P] for p in P]; print(v, "groups", grp, "inner walls between spots, middle and most", np.median(np.array(Wn)[~np.eye(len(P), dtype=bool)]), np.max(Wn), file=sys.stderr)
    for f in sorted(glob.glob(f"{D}/echo/own_{v}_0*.jsonl")):
        for l in open(f):
            r = json.loads(l); ok = [m for y, (m, i) in enumerate(zip(r["found"], r["info"])) if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, dict(i, **r["full"][y]), v)[1])) >= DE.KCUT]; u, w_ = set(), set()
            for q, x, y in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(r["people"]) for y, m in enumerate(ok)):
                if q <= 1 and x not in u and y not in w_: u.add(x); w_.add(y)
            for x in range(4):
                pos = r["people"][x] if x < 3 else r["cat"]; k = int(np.argmin(np.hypot(*(P.round(2) - pos).T))); post = r["post"][x] if x < 3 else "cat"; B.append(dict(v=v, k=k, post=post, own=np.array(r["own"][x]), hit=x in u, h=int(post in ("lying", "cat"))))
    globals()[v] = (Z, Wn)
s = np.array([b["own"].sum() for b in B if b["post"] != "cat"]); hit = np.array([b["hit"] for b in B if b["post"] != "cat"]); rate = np.array([hit[(s >= a) & (s < b)].mean() for a, b in zip(E[:-1], E[1:])]); PF = lambda x: rate[np.clip(np.searchsorted(E, x, side="right") - 1, 0, 5)]; print("found per summed echo", rate.round(2), file=sys.stderr)
lam0 = C0 / 3.2e9; A0 = 10 ** -1.4 * 1e-6 * 10 ** .6 * T / 2 / KTF          # radar: energy over noise for one-way gain 1 and echo factor 1
def run(fc, pw, pps, Bw, ntone, tpk, nant, eps, cancel, idx=np.arange(32), hours=T, still=0.):
    out = {}; ratio = []; lam = C0 / fc; hi = int(fc > 4e9)
    for b in B:
        Z, Wn = globals()[b["v"]]; P = Z["P"]; g = Z["G"][hi, :, b["h"], b["k"]].mean(-1); g0 = np.maximum(Z["G"][0, :, b["h"], b["k"]].mean(-1), 1e-30); m = np.median((b["own"] / (g0 ** 2 * A0))[g0 > np.quantile(g0, .6)]) * (lam0 / lam) ** 2 * (lam0 / lam) ** 2 * 10 ** (-still / 10)          # echo factor: size of the body over wavelength squared, times movement in wavelengths squared
        for q in range(len(P)):
            d = np.hypot(*(P[q] - P[b["k"]]))
            if q == b["k"] or d < 1: continue
            gr = (lam / 4 / np.pi / d) ** 2 * 10 ** (-WALL * Wn[q][b["k"]] / 10); gd = np.maximum(Z["G"][hi, :, 0, q].mean(-1), 1e-30); mo = m * gr * g[idx]; di = gd[idx]; ratio += list(10 * np.log10(mo / di)[np.argsort(-mo / di)[:3]]); n = pps * hours
            snr = di * pw * tpk / ntone / KTF; samp = 10 ** (eps / 10) + 1 / snr; S = (mo / di) / (samp / (n * ntone * nant) + 10 ** (cancel / 10)); out.setdefault(b["post"], []).append(PF(S.sum()))
    return {k: round(float(np.mean(v)), 2) for k, v in out.items()}, np.quantile(ratio, [.1, .5, .9]).round(0)
print("radar itself, same floors:", {p: round(float(np.mean([b["hit"] for b in B if b["post"] == p])), 2) for p in ("standing", "sitting", "lying")}, {p: sum(b["post"] == p for b in B) for p in ("standing", "sitting", "lying", "cat")})
eight = np.array([2, 6, 11, 15, 19, 23, 26, 30])
for name, fc, pw, pps, Bw, nt, tp in (("5 GHz, idle 28.6 packets/s, 20 MHz", 5.2e9, .2, 28.6, 20, 52, 1e-4), ("5 GHz, beacons only 9.8/s, 20 MHz", 5.2e9, .2, 9.8, 20, 52, 3e-4), ("5 GHz, steady traffic 257/s, 80 MHz", 5.2e9, .2, 257, 80, 234, 1e-4), ("2.4 GHz, idle 28.6/s, 20 MHz", 2.44e9, .1, 28.6, 20, 52, 1e-4)):
    print(name)
    for eps, can in ((-20, -50), (-25, -60), (-30, -70), (-30, -80)):
        a, q = run(fc, pw, pps, Bw, nt, tp, 16, eps, can); b, _ = run(fc, pw, pps, Bw, nt, tp, 4, eps, can, eight, 3600.); c, _ = run(fc, pw, pps, Bw, nt, tp, 16, eps, can, still=6); print(f"  error {eps}, left over {can} dB: 32 places 2 min {a} | keeps still {c} | 8 units, 4 antennas, 60 min {b}")
    print("  moving part of the echo under the direct signal, best three places, dB 10/50/90 %", q)
