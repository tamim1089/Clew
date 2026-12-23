"""Bat: postures, sizes, breathing, shifting and hand movements from 20 m, scored on Wolf's stored people paths. No new trace. Simulated, G501 ground floor, 2.4 GHz 25 mW.
  python3 -u sim/lab/bat_card.py            card, from the repo root, after `wolf_far_people.py run`; restart safe (results/neon/bat_people.txt)
  python3 sim/lab/bat_card.py dry           laptop, made-up straight paths, no trace
Two looks from the street front only, 8 min, Wolf's detector (all slow patterns) with its own limit: 1 noise-only picture in 100 marks. Same 10 draws and 8 spots for every case.
Found = mark within 1.5 m. KILL, written before any run: under 0.50 found on the 2.3/2.8 m rows = not found by a pole; shifting or hand movement under 0.15 above the still sitter = waiting for it is dead.
Posture and size numbers are assumed. Body parts are moved on the two traced points, so blocking is that of the point."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import wolf_far_people as W

_parts = W.parts
def parts(b, c):
    if "parts" in b: return b["parts"](c, np.array([-c[1], c[0]]))
    return _parts({k: v for k, v in b.items() if k != "move"}, c)
W.parts = parts
def posture(low, z):          # trunk parts at a chest height z above the traced point (low 0: 1.2 m, low 1: 0.2 m)
    return lambda c, e: [(low, np.r_[c * .13, z], .6, 1.0, None), (low, np.r_[c * .08 + e * .1, z - .25], .3, .4, 0), (low, np.r_[c * .08 - e * .1, z + .25], .1, .4, 0)]

# rows, label, Wolf kind, changes
CASES = [("P6.2.6", "still sitter", "sitting", {}), ("P6.2.1", "standing", "standing", {}), ("P6.2.11 P6.2.14 P6.2.15", "lying on the back", "lying", {}),
    ("P6.1.3", "standing, sway 2.5 mm", "standing", dict(rms=(2.5, 1.2))), ("P6.1.3", "standing, sway 8 mm", "standing", dict(rms=(8., 4.))),
    ("P6.1.4", "sitter, 10 shifts an hour", "sitting", dict(steps=(10, 20.))), ("P6.1.5", "lying, 7 turns an hour", "lying", dict(steps=(7, 50.))),
    ("P6.2.7", "floor sitting", "sitting", dict(pose=(1, .3))), ("P6.2.9", "kneeling", "sitting", dict(pose=(0, -.3))), ("P6.2.10", "crouching", "sitting", dict(pose=(1, .4))),
    ("P6.2.12", "side lying", "sitting", dict(pose=(1, .15))), ("P6.2.13", "face down", "lying", dict(pose=(1, -.05), chest=2.0)), ("P6.2.17", "curled", "sitting", dict(pose=(1, .1), dbadd=-2.0)),
    ("P6.2.18", "tied sitter, no sway", "sitting", dict(rms=(0, 0))), ("P6.3.2", "breathing 3 mm", "sitting", dict(chest=3.0)), ("P6.3.5", "breathing 7 mm", "sitting", dict(chest=7.0)),
    ("P6.3.3", "child, 3.75 dB weaker", "sitting", dict(dbadd=-3.75)), ("P6.3.6", "large, 2.5 dB stronger", "sitting", dict(dbadd=2.5)), ("P6.3.7", "45 kg, 1.6 dB weaker", "sitting", dict(dbadd=-1.6)),
    ("P6.1.9", "typing, hands 2 cm", "sitting", dict(hand=20.)), ("P6.1.8", "gesturing, hands 5 cm", "sitting", dict(hand=50.)), ("P6.1.6", "forearm moving 10 cm", "sitting", dict(hand=100.))]

def slow(seed, n, mm):
    r = np.random.default_rng(seed); q = np.fft.rfftfreq(n, .25); x = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, .05), 0) * (q < .5), n); return x / x.std() * mm * 1e-3

def made(kind, ch, fl, spot, draw):
    """(body, extra body or None); the same base draw for every case of one kind"""
    b = W.body(np.random.default_rng([11, fl, spot, draw]), kind); b.update({k: v for k, v in ch.items() if k in ("rms", "chest")}); b["db"] += ch.get("dbadd", 0.0)
    if "pose" in ch:
        low, z = ch["pose"]; f = posture(low, z); chest = b["chest"]; b["parts"] = lambda c, e, f=f: [(q[0], q[1], q[2], q[3], chest if q[4] is None else q[4]) for q in f(c, e)]
    if "steps" in ch:
        per_h, mm = ch["steps"]; rms = b["rms"]; face = b["face"]; fc = np.r_[np.cos(face), np.sin(face), 0]; sd = np.r_[-np.sin(face), np.cos(face), 0]
        def move(t, seed=b["seed"]):
            r = np.random.default_rng(seed + 1); m = slow(seed + 2, len(t), rms[0])[:, None] * fc + slow(seed + 3, len(t), rms[1])[:, None] * sd
            for at in r.uniform(0, 120, r.poisson(per_h * 120 / 3600)): m = m + (t >= at)[:, None] * mm * 1e-3 * np.r_[np.cos(at), np.sin(at), 0]
            return m
        b["move"] = move
    extra = None
    if "hand" in ch:
        mm = ch["hand"]; seed = b["seed"]
        extra = dict(b, db=b["db"] - 10, parts=lambda c, e: [(0, np.r_[c * .25 + e * .1, -.6], 1.0, 0, 0)], move=lambda t: slow(seed + 4, len(t), mm)[:, None] * np.r_[1., 0, 0] + slow(seed + 5, len(t), mm * .7)[:, None] * np.r_[0, 0, 1.])
    return b, extra

def part(out, dry):
    def hook(g):
        import torch
        S, echo, maps, noise, sig, energy, ct, nc, places, gate = (g[k] for k in "S echo maps noise sig energy ct nc places gate".split())
        front = [p for p in places if p < 3]; PAIR = {"2.3/2.8 m": (0, 1), "4.5/6.0 m": (2, 3)}; Tm = 8; tops = {h: [] for h in PAIR}
        for _ in range(20 if dry else 200):
            cn = {p: maps(noise(), p) for p in front}
            for h, rows in PAIR.items(): tops[h].append(float((sum(energy(cn[p], rows) for p in front) / len(front)).max()))
        th = {h: float(np.quantile(v, .99)) for h, v in tops.items()}; nspot = len(S[0, 0, 42][3]); done = open(out).read() if os.path.exists(out) else ""; base = {}
        for rows_, label, kind, ch in CASES:
            if f"| {label} |" in done and label != "still sitter": continue
            hit = {h: np.zeros(nspot) for h in PAIR}; draws = 1 if dry else 10
            for spot in range(nspot):
                P = S[0, 0, 42][3][spot]; near = torch.hypot(ct[:, 0] - float(P[0]), ct[:, 1] - float(P[1])) <= 1.5; near[nc:] = False
                for d in range(draws):
                    b, extra = made(kind, ch, 0, spot, d); cs = {p: maps(echo(S[0, p, 42], spot, b) + (echo(S[0, p, 42], spot, extra) if extra else 0), p) for p in front}; cn = {p: maps(noise(), p) for p in front}
                    for h, rows in PAIR.items():
                        m = sum(energy([cs[p][q] / sig(Tm) + cn[p][q] for q in range(4)], rows) for p in front) / len(front); hit[h][spot] += float(m[near].max()) > th[h]
            for h in PAIR: hit[h] /= draws
            a = hit["2.3/2.8 m"]
            if label == "still sitter": base = {h: hit[h] for h in PAIR}
            if f"| {label} |" in done: continue
            verdict = ("found" if a.mean() >= .5 else "not found") + " by a pole"
            if "steps" in ch or "hand" in ch:
                still = base["2.3/2.8 m"]; gain = a.mean() - still.mean(); verdict += f"; {gain:+.2f} on the still sitter, higher at {int((a > still).sum())} of {nspot} spots: " + ("helps" if gain >= .15 else "dead")
            line = f"{rows_} | {label} | pole {a.mean():.2f}, mast {hit['4.5/6.0 m'].mean():.2f} | {verdict} | simulated G501, {draws} draws x {nspot} spots" + ("" if gate or dry else " | SEED TEST FAILED, do not quote")
            if still_full := (("steps" in ch or "hand" in ch) and base["2.3/2.8 m"].mean() > .85): line = line.replace(": dead", ": no room to gain, not settled")
            print(line, flush=True); open(out, "a").write(line + "\n")
        if "| ten people |" not in done:
            G = ct[:nc]; got = {h: [] for h in PAIR}; ghost = {h: [] for h in PAIR}
            for d in range(1 if dry else 10):
                who = [made("sitting" if i % 2 else "standing", {}, 0, i % nspot, 100 * d + i)[0] for i in range(10)]
                cs = {p: maps(sum(echo(S[0, p, 42], i % nspot, b) for i, b in enumerate(who)), p) for p in front}; cn = {p: maps(noise(), p) for p in front}
                for h, rows in PAIR.items():
                    m = (sum(energy([cs[p][q] / sig(Tm) + cn[p][q] for q in range(4)], rows) for p in front) / len(front))[:nc]; marks = []
                    while len(marks) < 20 and float(m.max()) > th[h]:
                        i = int(m.argmax()); marks.append(i); m = m * (torch.hypot(G[:, 0] - float(G[i, 0]), G[:, 1] - float(G[i, 1])) >= 1.5)
                    Q = S[0, 0, 42][3]; got[h].append(len(marks)); ghost[h].append(sum(all(float(torch.hypot(G[i, 0] - float(x), G[i, 1] - float(y))) > 1.5 for x, y in Q) for i in marks))
            c, f = np.mean(got["2.3/2.8 m"]), np.mean(ghost["2.3/2.8 m"])
            line = f"P6.3.19 | ten people | pole {c:.1f} marks, {f:.1f} of them on nobody; mast {np.mean(got['4.5/6.0 m']):.1f} | {'count holds' if abs(c - 10) <= 3 and f <= .39 else 'no count'} (pass: 7 to 13 marks, at most 0.39 false) | simulated G501, ten bodies on {nspot} spots, two share a spot"
            print(line, flush=True); open(out, "a").write(line + "\n")
    return hook

def dry():
    import tempfile, shutil
    w = tempfile.mkdtemp(); C0, F = W.C0, W.FC; P = np.array([(3.0, 3.0), (10.0, 6.0)])
    for seed in (42, 43):
        for p in range(3):
            A = np.array([(3 + 8 * p + .2 * j - .7, -22.0, z) for z in W.ROWS for j in range(8)]); body = np.r_[np.c_[P, [1.2, 1.2]], np.c_[P, [.2, .2]]]; I, a, tau, u = [], [], [], []
            for i in range(32):
                for k in range(4):
                    d = A[i] - body[k]; r = np.linalg.norm(d); I.append((p, i, k)); a.append(C0 / F / (4 * np.pi * r)); tau.append(r / C0); u.append(d / r)
            np.savez(f"{w}/slim_f0_p{p}_s{seed}.npz", I=np.array(I), a=np.array(a, np.complex64), tau=np.array(tau, np.complex64), fac=np.ones((len(I), 2), np.complex64), u=np.array(u, np.float32), ant=A, P=P)
    W.score(w, dry=True, hook=part(f"{w}/out.txt", True)); shutil.rmtree(w)

if __name__ == "__main__":
    if sys.argv[1:] == ["dry"]: dry()
    else: W.score(hook=part("results/neon/bat_people.txt", False))
