"""Wolf, RULE 2 for the far people run. Frozen before any card result was seen. Rule 1 (wolf_people_far.py score) is scored first, unchanged; this only removes marks from its list.
A  one rhythm, one person: taking the marks strongest first, a mark is dropped if its slow series matches a stronger kept mark's: per place |<c1,c2>|/(|c1||c2|) over the 96 patterns, averaged with the weaker mark's energy as weight, above COH.
C  take each person out of the picture: at the strongest mark, subtract from every place exactly what one point there would put in every other cell (its own rhythm and phase, per place), then look again. CB = C then B.
B  two opposite units only: a mark is kept only if the front unit's own map AND the back unit's own map each reach HALF of that unit's threshold within 1.5 m of it.
Usage: python wolf_rule2.py merge | run <folder with slim_*.npz> <rule1.jsonl> <rule2.jsonl> (resumable, until DONE) | table <rule2.jsonl>
COH = 0.80 and HALF = 0.5 are fixed here, chosen from the merge sum and before any traced path was opened."""
import os, sys, json, numpy as np, wolf_people_far as W
COH, HALF = 0.80, 0.5
def merge(trials=4000):
    """Two different real people: how often would rule A call them one? Motion alone (breathing + sway, linear echo), 3 places of 160 s (8 minutes a unit) and two units = 6 places. CALCULATED."""
    rng = np.random.default_rng(5); out = {}
    for seconds, places in ((40, 3), (160, 3), (160, 6)):
        n = int(seconds * 4); t = np.arange(n) / 4; B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, int(np.ceil(.8 * seconds)) + 1)]); B /= np.linalg.norm(B, axis=1)[:, None]; fr = np.fft.rfftfreq(n, .25); shape = np.where(fr > 0, 1 / np.maximum(fr, .05), 0) * (fr < .5)
        def slow(): x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * shape, n); return x / x.std()
        for pair in (("standing", "standing"), ("sitting", "sitting"), ("lying", "lying")):
            hit = 0
            for _ in range(trials // 4):
                ppl = []
                for po in pair:
                    rms = W.SWAY[rng.integers(len(W.SWAY))][0] if po == "standing" else .7 * np.exp(.42 * rng.standard_normal()) if po == "sitting" else 0; ppl.append((rng.uniform(.2, .33), np.clip(rng.normal(3.1, 1.1), .8, 6), rms))
                num = den = 0
                for _p in range(places):
                    c = [B @ (np.sin(2 * np.pi * hz * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28)) * pp / 2 + slow() * rms) for hz, pp, rms in ppl]; e = np.linalg.norm(c[1]) ** 2; num += e * abs(c[0] @ c[1]) / np.linalg.norm(c[0]) / np.linalg.norm(c[1]); den += e
                hit += num / den > COH
            out[f"{seconds} s x {places} places, two {pair[0]}"] = round(hit / (trials // 4), 3)
    for k, v in out.items(): print(f"merged by mistake: {v:.3f}  ({k})")
def run(folder, rule1, out):
    B = W.patterns(); shape = (len(B), 2, 16, len(W.F)); done = {(r["villa"], r["draw"]) for r in map(json.loads, open(out))} if os.path.exists(out) else set(); R1 = [json.loads(l) for l in open(rule1)]
    for r1 in R1:
        v, k = r1["villa"], r1["draw"]
        if (v, k) in done: continue
        S = W.load(f"{folder}/slim_{v}.npz"); D = float(max(S["P"][:, 1].max() + .8, 11)); gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(.2, D, .4)); cells = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]; N = len(S["ant"]); pool = np.load(f"{rule1}.pool_{v}.npz")["pool"]
        side = [int(S["stops"][st][0]) for st in range(N)]; places = {u: [st for st in range(N) if side[st] in s] for u, s in W.UNITS.items()}
        thr = {}
        for h, name in enumerate(W.HEIGHT):
            for u, use in places.items():
                r = np.random.default_rng(81); thr[name, u] = float(np.quantile([np.mean([pool[st, r.integers(20), h] for st in use], 0).max() for _ in range(400)], .99))          # as rule 1
        bod = W.draw(S, v, k, True); C = {}; maps = {}; X = {}; G = []
        for st in range(N):
            r = np.linalg.norm(cells[:, None] - S["ant"][st][None], axis=2) + .25; path = [np.array([r[:, i + 8 * q] + r[:, j + 8 * q] for i in W.TX for j in W.RX]) for q in (0, 1)]
            A = [np.exp(2j * np.pi / W.C0 * W.F[None, :, None] * path[q][:, None, :]).astype(np.complex64).reshape(16 * len(W.F), -1) for q in (0, 1)]
            G.append(A)
            y = sum((W.echo(S, st, p, b, B) for b, p in bod), np.zeros(shape, np.complex64)); cy, cn = ([x[:, q].reshape(len(B), -1) @ A[q] for q in (0, 1)] for x in (y, W.noise_of([79, int(v[1:]), k, st], shape)))
            for P, Wt in W.POWER.items():
                for T_ in W.MINUTES:
                    s = np.float32(W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / Wt) * np.sqrt(W.T / (T_ * 60 / 3))); c = [cy[q] / s + cn[q] for q in (0, 1)]
                    for h, rows in W.HEIGHT.items():
                        x = sum(c[q] for q in rows); X[P, T_, h, st] = x.astype(np.complex64); maps.setdefault((P, T_, h), np.zeros((N, len(cells)), np.float32))[st] = (np.abs(x) ** 2).sum(0) / (len(rows) * 16 * len(W.F) * len(B))
                        for key, marks in r1["res"].items():
                            p_, t_, h_, u = key.split("|")
                            if (p_, int(t_.split()[0]), h_) == (P, T_, h) and st in places[u]:
                                for m, (mx, my) in enumerate(marks): C[key, m, st] = x[:, int(np.argmin((cells[:, 0] - mx) ** 2 + (cells[:, 1] - my) ** 2))].copy()
        res = {}
        for key, marks in r1["res"].items():
            P, T_, h, u = key.split("|"); T_ = int(T_.split()[0]); m_ = maps[P, T_, h]; use = places[u]
            E = [sum(float(np.linalg.norm(C[key, m, st]) ** 2) for st in use) for m in range(len(marks))]; keep = []
            for m in np.argsort(E)[::-1]:
                same = False
                for s_ in keep:
                    num = sum(abs(np.vdot(C[key, s_, st], C[key, m, st])) / np.linalg.norm(C[key, s_, st]) / np.linalg.norm(C[key, m, st]) * np.linalg.norm(C[key, m, st]) ** 2 for st in use); same |= num / E[m] > COH
                if not same: keep.append(int(m))
            def both(m):
                near = np.hypot(cells[:, 0] - marks[m][0], cells[:, 1] - marks[m][1]) <= 1.5
                return all(m_[places[s]].mean(0)[near].max() >= HALF * thr[h, s] for s in ("front", "back"))
            clean = []
            if u in ("opposite", "neighbouring"):
                rows = W.HEIGHT[h]; left = {st: X[P, T_, h, st].copy() for st in use}; norm = len(rows) * 16 * len(W.F) * len(B)
                while len(clean) < 6:
                    e = sum((np.abs(left[st]) ** 2).sum(0) for st in use) / len(use) / norm; i = int(e.argmax())
                    if e[i] <= thr[h, u]: break
                    clean.append([round(float(cells[i, 0]), 1), round(float(cells[i, 1]), 1)])
                    for st in use:
                        g = sum(G[st][q][:, i].conj() @ G[st][q] for q in rows); left[st] -= np.outer(left[st][:, i] / g[i], g).astype(np.complex64)
            def seen_by_both(x, y_):
                near = np.hypot(cells[:, 0] - x, cells[:, 1] - y_) <= 1.5
                return all(m_[places[s_]].mean(0)[near].max() >= HALF * thr[h, s_] for s_ in ("front", "back"))
            res[key] = dict(C=clean, CB=[q for q in clean if u != "opposite" or seen_by_both(*q)], A=[marks[m] for m in sorted(keep)], B=[x for m, x in enumerate(marks) if u != "opposite" or both(m)], AB=[marks[m] for m in sorted(keep) if u != "opposite" or both(m)])
        open(out, "a").write(json.dumps(dict(villa=v, draw=k, people=r1["people"], res=res, rule1=r1["res"])) + "\n"); print(v, k, flush=True)
    print("DONE")
def table(out):
    R = [json.loads(l) for l in open(out)]
    print(f"SIMULATED, {len(R)} house runs. Rule 1 against rule 2 (A rhythm, B two units, C subtract each found person).\n| power | minutes | height | units | rule | standing | sitting | lying | false marks a run |\n|---|---|---|---|---|---|---|---|---|")
    for key in R[0]["rule1"]:
        u = key.split("|")[3]
        if u not in ("opposite", "neighbouring"): continue
        for rule in ("1", "A", "B", "AB", "C", "CB"):
            if rule in ("B", "AB", "CB") and u != "opposite": continue
            got = {p: [] for p in (*W.POSTS, "cat")}; false = []
            for r in R:
                marks = r["rule1"][key] if rule == "1" else r["res"][key][rule]; used = set()
                for post, x, y in r["people"]:
                    near = sorted((np.hypot(m[0] - x, m[1] - y), i) for i, m in enumerate(marks) if i not in used and np.hypot(m[0] - x, m[1] - y) <= 1.5); got[post].append(bool(near)); used |= {near[0][1]} if near else set()
                false.append(len(marks) - len(used))
            print("| " + " | ".join(key.split("|")) + f" | {rule} | " + " | ".join(f"{np.mean(got[p]):.2f}" for p in W.POSTS) + f" | {np.mean(false):.2f} |")
if __name__ == "__main__": dict(merge=merge, run=run, table=table)[sys.argv[1]](*sys.argv[2:])
