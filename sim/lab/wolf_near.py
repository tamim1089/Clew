"""Wolf: the rule 'drop a mark within D m of one 20 times stronger' (and the 1 m merge) on a case the test houses never had: a sitting or lying person near a standing one. Simulated. Uses only the `sum` runs of G501 and G502
(no echo folder, no pair field). A second person is placed 0.7, 1.5, 2.5 m away on paper: each keeps the mark strength it had alone (shadows and overlap at short range are not modelled)."""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import people_owl_ghost as G
def run(villa):
    for r in G.recs(f"sum/people_120_{villa}_*.jsonl"): yield villa, r
def take(pat):
    out = []
    for r in G.recs(pat):
        ok = [(m[0], m[1], sum(i["own"]), i["rate"]) for y, (m, i) in enumerate(zip(r["found"], r["info"])) if m[2] + r.get("low", 6) > 6.0 - 1e-9 and G.DE.W[0] + float(np.dot(G.DE.W[1:], G.DE.feat(m, dict(i, **r["full"][y]) if "full" in r else i, r["villa"])[1])) >= G.DE.KCUT]
        up, um = set(), {}
        for q, x, y in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(r["people"]) for y, m in enumerate(ok)):
            if q <= 1 and x not in up and y not in um: up.add(x); um[y] = x
        out.append((r, ok, um))
    return out
sets = {"G501 sum": take("sum/people_120_G501_*.jsonl"), "G502 sum": take("sum/people_120_G502_*.jsonl"), "G501 echo (posture known)": take("echo/own_G501_*.jsonl")}
pairs_rate, false_rate = [], []
for name, L in sets.items():
    st = {}; res = {"near": [0, 0], "merge": [0, 0], "none": [0, 0]}
    for r, ok, um in L:
        for y, x in um.items(): st.setdefault((r.get("post") or ["not recorded"] * 9)[x], []).append(ok[y][2])
        M3 = [(m[0], m[1], m[2]) for m in ok]
        for k, K in (("none", M3), ("merge", G.apply(M3, merge=True, D=None)), ("near", G.apply(M3, D=2.5))):
            a = G.score(r, K); res[k][0] += a[0]; res[k][1] += a[1]
        ys = list(um); pairs_rate += [abs(ok[i][3] - ok[j][3]) < .001 for n, i in enumerate(ys) for j in ys[n + 1:]]
        false_rate += [any(abs(m[3] - ok[y][3]) < .014 for y in um) for n, m in enumerate(ok) if n not in um and um]
    print(name, "| people found / false marks:", res, "| found marks:", {k: (len(v), round(float(np.median(v)), 1)) for k, v in st.items()})
    allm = [v for q in st.values() for v in q]
    print(f"   two found people of this set put side by side: the 20x rule deletes the weaker one in {100*np.mean([max(a,b) >= 20*min(a,b) for i,a in enumerate(allm) for b in allm[i+1:]]):.0f} % of pairs")
# single-body echoes (echo of one body alone, all places), by posture, G501 posture-known runs
own = {}
for r, ok, um in sets["G501 echo (posture known)"]:
    for x in range(len(r["people"])): own.setdefault(r["post"][x], []).append(sum(r["own"][x]))
for k in ("standing", "sitting", "lying"):
    print(f"body echo alone, {k:8s}: n {len(own[k])}, median {np.median(own[k]):.1f} | standing body at least 20x stronger (so 'near' deletes it at 0.7, 1.5 and 2.5 m): {100*np.mean([a >= 20*b for a in own['standing'] for b in own[k]]):.0f} % of pairs | same, only bodies with echo over 1: {100*np.mean([a >= 20*b for a in own['standing'] for b in own[k] if b > 1]):.0f} % (n {sum(b > 1 for b in own[k])})")
print(f"same breathing rate within one step (0.013 Hz): two real found people {sum(pairs_rate)}/{len(pairs_rate)}; a false mark and some found person on its floor {sum(false_rate)}/{len(false_rate)}")
# waveform test, 120 s at 4 Hz, the person model of the runs (sine 0.2 to 0.333 Hz, 3 % rate jitter and new start each place)
rng = np.random.default_rng(1); n = 480; t = np.arange(n) * .25; B = np.array([np.cos(np.pi * q * (np.arange(n) + .5) / n) for q in range(1, 97)]); B /= np.linalg.norm(B, axis=1)[:, None]
wave = lambda hz: B @ np.sin(2 * np.pi * hz * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28))
cn = lambda: (rng.standard_normal(96) + 1j * rng.standard_normal(96)) / np.sqrt(2)
d = slice(36, 96)          # cosines from 0.15 to 0.4 Hz
for places in (1, 4):
    for E in (10, 25, 50, 100):          # summed echo of the weak mark over the noise of one pattern, split over the places
        kill = {"copy": 0, "other person": 0}; N = 4000
        for who in kill:
            for _ in range(N):
                hz, hz2 = rng.uniform(.2, .333, 2); sh = ot = al = 0
                for p in range(places):
                    state = rng.bit_generator.state; s = wave(hz)[d]; s /= np.linalg.norm(s)
                    if who == "copy": w = s
                    else: w = wave(hz2)[d]; w = w / np.linalg.norm(w)
                    x = np.sqrt(E / places) * np.exp(1j * rng.uniform(0, 6.28)) * w + (rng.standard_normal(60) + 1j * rng.standard_normal(60)) / np.sqrt(2); a = abs(s @ x) ** 2; al += a; sh += a - 1; ot += (np.abs(x) ** 2).sum() - a - 59
                kill[who] += (2 * al > {1: 9.21, 4: 20.09}[places]) and sh > ot      # has the strong one's rhythm, and more of it than of anything else
        print(f"same-rhythm rule, {places} place(s), weak mark echo {E:3d}: deletes a true copy {100*kill['copy']/N:.0f} %, deletes a second person {100*kill['other person']/N:.0f} %")
